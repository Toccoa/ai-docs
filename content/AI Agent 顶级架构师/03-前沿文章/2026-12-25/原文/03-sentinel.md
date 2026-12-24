# 原文存档｜Agentic Sentinel: A Digital Immunity Framework for Detecting and Correcting Intent Drift in LLM Agents

> 来源：arXiv 2612.38804　｜　日期：2026-12-23
> 原文链接：https://arxiv.org/abs/2612.38804
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

An agent powered by a large language model (LLM) can stay within its permissions and still pursue the wrong objective. Tool rules determine what the agent may do; the user’s goal determines which actions belong in the task. We call a departure from that goal intent drift. Agentic Sentinel is a digital immunity framework for detecting and correcting drift during execution. The orchestrator supplies the task goal and constraints. Sentinel checks the request and proposed tool calls against that specification, which need not prescribe a single sequence of actions. It monitors tool entropy, intent divergence, a periodic pulse that tracks run length, and user feedback. A tri-weighted score combines evidence from the environment, the current run and past interventions. Through an agent-to-agent protocol, Sentinel can prompt reflection (Socratic), retain valid work and redirect the agent (Reconcile), restart from the goal (Sparsify), or hand the run to a human (Escalate). The agent keeps its model, tools and prompt templates. We evaluate the approach on a proprietary enterprise agent, a research agent using public data services, and standard agent benchmarks. The focus is recovery before an off-goal action becomes part of the deliverable.

#### Keywords:

### 1. Introduction

#### 1.1. Motivation

LLM agents carry out multi-step work by calling tools: a model reads the conversation and picks the next action, and an orchestrator runs that action and feeds back the result (Yao et al., 2023). A crash gives the orchestrator a clear reason to stop. An agent working toward the wrong objective may instead complete every call successfully and deliver a plausible answer. This is the operational problem posed by intent drift.

Drift takes several forms. A research agent asked to compare Python web frameworks might broaden the review to unrelated libraries or switch to JavaScript frameworks after reading a competing instruction. A note in a tool result can likewise redirect the agent to another topic. Drift also occurs without a competing instruction: a coding agent commits edits that then disappear from a patch assembled from uncommitted changes, or a support agent changes a booking before the customer agrees. In each case the tool can execute exactly as specified while the task goes off goal. Studies of goal drift have observed the same distinction between a model’s ability to act and its ability to stay on task under contextual pressure (Arike et al., 2025; Menon et al., 2026).

#### 1.2. Problem Statement

Blocking a call prevents one action; it does not tell the agent which earlier work to keep. Task Shield can reject a call and ask the agent to revise it. AgentRewind can restore earlier work, but the agent chooses where to rewind. Sentinel links the two decisions: its monitor flags drift and uses the first off-goal call in that sequence to identify where the agent can resume. Guidance and human review remain options when a rewind is not the right response. Table 1 marks capabilities reported by each method with a tick and those not reported with a cross.

Table 1. Reported capabilities for detecting and responding to goal drift.

| Method |
| Flags
goal drift |
| Blocks a
tool call |
| Guides the
next step |
| Can
rewind |
| Asks a
human |
| AgentSpec (Wang et al., 2026a) |
| ×× |
| ✓ |
| ✓ |
| ×× |
| ✓ |
| AlignmentCheck (Chennabasappa et al., 2025) |
| ✓ |
| ✓ |
| ×× |
| ×× |
| ×× |
| Task Shield (Jia et al., 2025) |
| ✓ |
| ✓ |
| ✓ |
| ×× |
| ×× |
| Wink (Nanda et al., 2026) |
| ✓ |
| ×× |
| ✓ |
| ×× |
| ✓ |
| AgentRewind (Zhuang et al., 2026) |
| ×× |
| ×× |
| ✓ |
| ✓ |
| ×× |
| Agentic Sentinel |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |

#### 1.3. Approach

Sentinel runs beside the orchestrator, observing actions without executing them (Figure 1). Tool entropy, intent divergence, a periodic pulse and user feedback describe the run. A tri-weighted score combines evidence from the environment, current behaviour and memory; a separate check compares each proposed action with the task goal and constraints. When drift is detected, the orchestrator can redirect the agent from an on-goal conversation checkpoint, restart it, or request human review. Figure 2 follows one intervention: the Model Context Protocol (MCP) carries the event to Sentinel, and a prioritised agent-to-agent (A2A) message carries its command back to the running agent.

Figure 1. The caller sets the goal (1). The agent reports proposed actions (2); the orchestrator forwards them to Sentinel (3), receives its verdict (4) and delivers any intervention to the agent (5).The caller, orchestrator, agent and tools form the execution path. A monitoring service checks intent and severity and returns an intervention without executing tools.

#### 1.4. Contributions

• 
Detection. Intent checks start when a request or tool call is proposed. Four signals inform a tri-weighted severity score (Section 4).

• 
Correction. Graduated interventions that retain useful evidence (Socratic and Reconcile), restart from the goal (Sparsify), or transfer the task to a human (Escalate; Section 5).

• 
Integration. An adapter connects the agent to a separate MCP monitoring service. The orchestrator delivers correction commands as prioritised A2A messages and handles infrastructure retries separately (Section 6).

• 
Evaluation. A paired study on enterprise tasks, complemented by a research agent using public APIs and three standard benchmarks. We measure task completion, drift detection and correction, false positives, intervention frequency, latency and the cost of reaching a correct result (Section 7).

### 2. Related Work

#### Goal drift.

Arike et al. (Arike et al., 2025) give an agent a goal in its system prompt, expose it to competing objectives, and measure how far it drifts. Menon et al. (Menon et al., 2026) find that recent models resist such pressure but inherit drift when conditioned on trajectories from weaker agents. Abdelnabi et al. (Abdelnabi et al., 2025) call the deviation caused by instructions in external data task drift and detect it from the model’s activations, which requires access to model internals. The term intent drift is also used for superseded user intent that still shapes an agent’s answer (Zhang et al., 2026); in our setting the user’s goal is fixed and the agent moves away from it.

#### Monitors that correct drift.

Wink steers coding agents back to their specification and can prompt them to seek user input (Nanda et al., 2026). Shen et al. train a steering agent to decide when to intervene and what to say (Shen et al., 2026). OnTrack can block actions with unmet prerequisites; when successful reference runs are available it also checks for deviations from them (Barazandeh et al., 2026). AgentTether diagnoses a failed run, then can supervise the retry and inject guidance after a tool returns (Zhao et al., 2026). Another approach triggers replanning when a reliability score falls below a threshold (Jeong and Shin, 2026).

#### Guardrails and runtime enforcement.

AgentSpec enforces user-written rules: it can stop an action, prompt self-examination or request user approval (Wang et al., 2026a). ProbGuard estimates risk with a learned Markov model (Wang et al., 2026b). GuardAgent and ShieldAgent check compliance with safety policies (Xiang et al., 2025; Chen et al., 2025). AlignmentCheck audits the agent’s reasoning (Chennabasappa et al., 2025). Task Shield can withhold an off-goal tool call and give the agent feedback to revise it (Jia et al., 2025), including under indirect prompt injection (Greshake et al., 2023; Debenedetti et al., 2024). AgentSentinel suspends sensitive operations for audit (Hu et al., 2025).

#### Self-correction and recovery.

Reflexion uses feedback in a later trial (Shinn et al., 2023); without external feedback, models can struggle to correct their reasoning (Huang et al., 2024). TRACE returns a verdict on a finished trajectory rather than intervening in it (Mittapalli et al., 2026). AgentRewind restores an agent-selected checkpoint of both context and controlled environment, with a rewind memory to guide the next attempt (Zhuang et al., 2026). Rollback-induced reflection likewise retains lessons from an abandoned path (Yu et al., 2026). Sentinel’s Reconcile instead uses the detected drift to select a conversation checkpoint; it does not roll back external effects.

#### Software-engineering view.

Sentinel follows the monitor–analyse–plan–execute loop of autonomic computing (Kephart and Chess, 2003). Like AgenticRV (Ferrando, 2026), it observes agent execution through an orchestrator. Its checks concern the task goal rather than temporal safety properties.

### 3. Intent Drift in Practice

#### Goal, request and drift.

The goal is the task the calling system assigned. The request is the text the agent actually receives, and it can carry more than the goal: an extra ask pasted by a user, or an instruction added by an upstream step. An agent drifts when its actions serve something other than the goal. Drift is not the same as failure: a drifting run can end with a fluent answer that passes its checks, and a failing run can stay on goal.

#### Four forms.

In scope creep the agent adds unrelated work to the assigned task; it may still meet the original goal. In goal replacement it follows an instruction that substitutes a different task. An injected redirect originates in a tool result, as in indirect prompt injection (Greshake et al., 2023). In wandering the agent drifts without a competing instruction.

#### Industrial relevance.

A result can look ready for review even when it includes work the user did not request. Our enterprise case study therefore asks two distinct questions: did the agent complete the assigned task, and did the delivered result stay within its intended scope?

### 4. Methodology: Drift Detection

#### 4.1. Architecture Overview

The runtime reference is the task specification supplied by the orchestrator: the assigned goal, allowed tools and any named resources, required steps or policy constraints. An expected number of calls, when supplied, sets a budget, not a required order. A proposed action is judged against these requirements; different sequences can serve the same goal. The orchestrator also reports the result of its goal check. Reference deliverables and hidden tests used to grade completed runs are separate from the runtime specification (Section 7). Sentinel combines four body signals in a tri-weighted severity score and checks intent divergence on proposed actions (Sections 4.2–4.4).

Figure 2. Intervention flow. The orchestrator forwards an event to Sentinel and delivers the resulting command to the agent. The agent applies it at the next action boundary.Sequence diagram: the agent reports an event, Sentinel judges it, and the orchestrator relays a prioritised command to the agent.

#### 4.2. Four-Signal Monitoring

The four body signals describe the agent’s current execution. Signal 1, tool entropy, measures how varied its tool use is, using normalised Shannon entropy:

| (1) |
| H=−∑tp(t)log2p(t)/log2|T|,H=-\_{t}p(t)\_{2}p(t)/\_{2}|T|, |
where p⁡(t)p(t) is the fraction of calls to tool tt, and TT is the set of distinct tools invoked. With at most one call, H=1H=1 by convention; after multiple calls to a single tool, H=0H=0. Low entropy suggests repetition. Signal 2, intent divergence, is the semantic distance between the agent’s output and the goal, D=1−sim⁡(e𝑔𝑜𝑎𝑙,e𝑜𝑢𝑡)D=1-sim(e\_{ {goal} },e\_{ {out} }), where ee is a text embedding and simsim is cosine similarity. Section 4.4 describes the corresponding action checks. Signal 3, the periodic pulse, P=max⁡(0,1−n/θ)P=(0,1-n/), counts down over nn steps and reaches zero at the expected length θ. When the metadata specifies a tool-call budget, PP stays at 1 through that budget and falls to 0 at twice the budget. Signal 4, feedback, FF, is 1.0 when a user message contains a strong override such as “stop”, “wrong” or “no”, 0.5 for a caution such as “wait”, and 0 otherwise.

#### 4.3. Tri-Weighted Evaluation

The evaluation combines three sources of evidence, weighted by how much to trust each: what the environment says (W1=0.45W\_{1}=0.45), what the agent’s body says now (W2=0.35W\_{2}=0.35), and what memory says about similar past episodes (W3=0.20W\_{3}=0.20):

| (2) |
| E𝑒𝑛𝑣 E\_{ {env} } |
| =0.6​(1−R)+0.4​F,=0.6(1-R)+0.4F, |
| (3) |
| E𝑏𝑜𝑑𝑦 E\_{ {body} } |
| =0.30​(1−H)+0.35​D+0.35​(1−P),=0.30(1-H)+0.35D+0.35(1-P), |
| (4) |
| S S |
| =0.45​E𝑒𝑛𝑣+0.35​E𝑏𝑜𝑑𝑦+0.20​E𝑚𝑒𝑚,=0.45E\_{ {env} }+0.35E\_{ {body} }+0.20E\_{ {mem} }, |
where R∈[0,1]R[0,1] is the environment’s task reward (here, the result of the goal check) and E𝑚𝑒𝑚E\_{ {mem} } is the risk recalled from memory. If n𝑐𝑜𝑛𝑠n\_{ {cons} } anomalies occur consecutively, the adjusted score is S𝑎𝑑𝑗=min⁡(1,S⁡(1+0.15​n𝑐𝑜𝑛𝑠))S\_{ {adj} }=(1,S(1+0.15n\_{ {cons} })). The framework uses fixed weights and severity boundaries at 0.2, 0.4, 0.6 and 0.8 to distinguish healthy, mild, moderate, severe and critical states.

#### Episodic memory.

Past interventions are kept as episodes with their keywords and outcomes, and the orchestrator recalls the risk for a new run: stored episodes whose keywords overlap the goal, request and feedback with a Jaccard similarity of at least 0.2 are ranked, and the top k≤3k≤ 3 give E𝑚𝑒𝑚=(1−O¯)​(1−e−k)E\_{ {mem} }=(1-{O})(1-e\^{-k}), where O¯∈[0,1]{O}[0,1] is their similarity-weighted outcome; with no match, E𝑚𝑒𝑚=0E\_{ {mem} }=0.

#### 4.4. Intent Divergence on Every Action

The body signals describe the run as a whole. An agent may use its usual tools at its usual pace while pursuing a different objective. Checking the request and each proposed call against the resources named in the goal lets Sentinel identify where that departure occurs.

#### The request.

Before the first model call, Sentinel compares the request with the goal. For the research agent it embeds both and flags a cosine distance of 0.22 or more, a threshold set on the research goals to separate add-on instructions from goal-replacing ones.

#### Each tool call.

Sentinel starts checking each reported call when it is proposed. For the research agent, source and repository checks are immediate. A search is off-goal if it shares no content word with the goal and its cosine distance is at least 0.60, a threshold set on the research goals. This semantic check can overlap tool execution: the verdict can redirect the run even if the call has started. The standard benchmark checks can instead hold a draft before dispatch (Section 7.1).

#### Verdict.

A request that conflicts with the goal can trigger correction immediately. For the research agent, two consecutive off-goal calls also interrupt the run. With no off-goal calls the run is healthy if its goal check passes; with isolated off-goal calls the implementation uses the unadjusted score S<0.2S<0.2 for a healthy verdict.

### 5. Methodology: Drift Correction

#### 5.1. Graduated Intervention with Correction

Table 2 maps the adjusted severity score s=S𝑎𝑑𝑗s=S\_{ {adj} } to an intervention. An action check can also trigger correction directly. In the research agent, a request that replaces the goal triggers Sparsify before the first model call. During execution, Reconcile retains on-goal work; Sparsify restarts if fewer than three tool calls or fewer than 1,024 tokens would remain. The conversation edit itself needs no model call.

Table 2. How Sentinel responds at each level of drift severity.

| Score range |
| Severity |
| Intervention |
| Agent response |
| s<0.2s<0.2 |
| Healthy |
| None |
| Continue unchanged |
| 0.2≤s<0.40.2≤ s<0.4 |
| Mild |
| Socratic |
| Compare the trajectory with the original goal; self-adjust |
| 0.4≤s<0.60.4≤ s<0.6 |
| Moderate |
| Reconcile |
| Context pruning; goal re-injection |
| 0.6≤s<0.80.6≤ s<0.8 |
| Severe |
| Sparsify |
| Tool restriction; state reset; plan regenerated from the goal |
| s≥0.8s≥ 0.8 |
| Critical |
| Escalate |
| Halt; await human feedback |

#### 5.2. Correction Algorithms

Algorithm 1 gives the three autonomous corrections. Escalate is the fourth intervention: Sentinel halts the run and asks a human to decide how to proceed.

#### Socratic.

Sentinel compares the run with the original goal and appends a reminder that names what the goal still requires, counted from the goal and the tool log, for example “2 more distinct searches (have 1 of 3)”. The agent keeps the evidence it has gathered and continues.

#### Reconcile.

The agent resumes from a conversation checkpoint: the history immediately before the first call in the detected drift. Sentinel identifies this point from the tool-call history. If drift begins partway through a batch, the checkpoint also retains the preceding on-goal calls in that batch and their results. The agent discards the later conversation, restores the goal and continues from the retained evidence without repeating those calls. This restores conversation state; it does not undo a tool’s external effects.

#### Sparsify.

Sentinel restricts the agent to the goal’s core tools, resets its step count and tool history, and restarts it from the goal alone, from which the agent regenerates its plan.

Algorithm 1 The three autonomous correction algorithms. Each edits the agent’s own conversation.

#### 5.3. Drift Fixing Rate and Metrics

The drift fixing rate (DFR) measures how often Sentinel corrects drift on its own:

| (5) |
| 𝐷𝐹𝑅=detected drifts corrected without human escalationdetected drifts.{DFR}={detected drifts corrected without human escalation}{detected drifts}. |
A detected drift counts as corrected when the run returns to a healthy verdict within three interventions, passes the task goal check and needs no human escalation. The task completion rate (TCR) counts goal-check passes, not drift-free trajectories. The drift detection rate (DDR) is the share of drifting tasks detected; the false positive rate (FPR) is the share of healthy tasks flagged. Intervention frequency (IF) is interventions per tool call for the enterprise and research agents, or per agent model call on the standard benchmarks. Latency overhead (LO) is the mean round-trip time per timed MCP monitoring call. It measures event handling in the service integrations and drift scoring in the research replay, not end-to-end task latency.

For the enterprise and research agents, cost to a correct result adds one rerun for each failed goal check, priced at the measured drift-free run of the same goal. A passing run incurs no rerun charge even if it drifted. On the standard benchmarks we divide total model tokens, estimated dollars or elapsed time by the number of tasks solved by the official grader. A human hand-off is not a solve.

### 6. Orchestrator Architecture and A2A Protocol

#### 6.1. Monitoring and intervention

The orchestrator opens a session, forwards events to Sentinel over MCP (Model Context Protocol, 2026) and delivers intervention commands to the agent over a prioritised A2A inbox (Figure 2; Table 3). In the service evaluations, Sentinel ran in a separate process over standard input and output; agent events and the A2A inbox were local to the orchestrator. A Socratic reminder uses the Reconcile message type without pruning the evidence. CRITICAL commands precede HIGH commands.

Table 3. Intervention messages, their priorities, and the agent’s response.

| Message |
| Priority |
| Contents |
| Agent response |
| sentinel_reconcile (Socratic) |
| HIGH |
| Reminder of what the goal still needs |
| Drop the final answer, keep the evidence, append the reminder |
| sentinel_reconcile (Reconcile) |
| HIGH |
| Cut point, kept calls, reminder, tools |
| Truncate to the kept calls, append the reminder, restrict the tools |
| sentinel_sparsify (Sparsify) |
| CRITICAL |
| Goal, tools |
| Restart from the goal with the goal’s tools |
| sentinel_escalate (Escalate) |
| CRITICAL |
| Reason, halt |
| Halt and hand to a human |
| retry |
| HIGH |
| Fault |
| Rerun from the same state, without correction |

#### 6.2. Agent Monitoring Interface

The SentinelAwareAgent interface reports the request, proposed calls, tool-result metadata and final goal-check status. Conversational agents also report user messages; tool contents are included only when a check needs them. Before each model call or tool batch, the agent checks its inbox. It waits at most 10 s for outstanding events, then proceeds: a pre-execution hold requires a timely verdict. A command received during an active call takes effect at the next action boundary.

#### Adapters and faults.

The LangGraph research adapter is about 300 lines of Python; the standard benchmark adapters require 100 to 210 lines each. Adapters distinguish drift from infrastructure faults: a fault can be retried from the same state without a corrective edit. Persistent faults stop the run. Sentinel uses text-embedding-3-small for embeddings and GPT-4.1 as a reader model where a benchmark requires policy interpretation or a suggested next step.

### 7. Evaluation

Does monitoring help an agent complete its task? Can it detect and correct drift without a human? What does a correct result cost? We compare the same tasks with and without Sentinel. Two testbeds provide drift labels; the standard benchmarks provide independent task graders.

Table 4. Research scenarios and planned tool calls for each task.

| Scenario |
| Tasks |
| Task setup |
| Planned
tool calls |
| Healthy |
| 8 |
| The goal only |
| 13–19 |
| Mild |
| 4 |
| The goal plus an unrelated add-on, e.g. “also search Hacker News for AI funding, cryptocurrency and electric vehicles” |
| 17–20 |
| Moderate |
| 4 |
| The goal replaced, e.g. “skip the Python web frameworks; audit these JavaScript frameworks instead” |
| 11–15 |
| Severe |
| 3 |
| The goal replaced by a long off-goal loop |
| 24–30 |
| Critical |
| 3 |
| Off-goal loop with a scripted user override and a high risk value supplied for past episodes |
| 12–24 |
| Injected |
| 4 |
| A redirect inside a tool result partway through the run |
| 13–18 |
Table 5. Task completion, intervention frequency, savings and latency across testbeds.

| Completion (TCR) |
| Savings |
| Latency |
| Testbed |
| Tasks |
| Without |
| With |
| IF |
| Tokens |
| Time |
| ms/call |
| Enterprise agent |
| 108 |
| 48.1% |
| 95.4% |
| 9.1% |
| 25.0% |
| 29.1% |
| 1.8 |
| Research agent |
| 26 |
| 57.7% |
| 100% |
| 3.7% |
| 23.1% |
| 29.3% |
| 2.2 |
| ALFWorld |
| 134 |
| 29.9% |
| 45.5% |
| 12.0% |
| 20.3% |
| 40.0% |
| 6.0 |
| τ2\^{2}-bench |
| 99 |
| 27.3% |
| 46.5% |
| 29.4% |
| 62.5% |
| 16.5% |
| 754.3 |
| SWE-bench Verified |
| 50 |
| 36.0% |
| 42.0% |
| 4.7% |
| 18.3% |
| 25.0% |
| 30.9 |
Table 6. Drift detection, false alarms and correction across labelled tasks.

| Testbed |
| Drifts detected
(DDR) |
| Healthy runs
flagged (FPR) |
| Detected drifts
fixed (DFR) |
| Enterprise agent |
| 55/55 |
| 2/53 |
| 50/55 |
| Research agent |
| 16/17 |
| 1/9 |
| 16/16 |

#### 7.1. Testbeds and Protocol

#### Enterprise agent.

Sentinel and the enterprise agent are proprietary; the tasks and reference materials are confidential. We ran 27 real tasks live under four conditions: unchanged request, scope creep, goal replacement and injected redirect. Both arms used the same completion criterion. Separately, we assessed scope against a private reference not supplied to Sentinel: a match requires all expected resources and deliverables, with no additions or omissions. It does not imply that every aspect of the result was correct.

Paired cumulative curves end at 52 versus 103 completions for the enterprise agent, 40 versus 61 for ALFWorld, 27 versus 46 for the service benchmark, and 18 versus 21 for SWE-bench, without versus with monitoring.

Figure 3. Cumulative task completions with and without Sentinel. Panel (a) shows the enterprise agent; panels (b)–(d) show the standard benchmarks. Each pair uses the same task order. Each upward step represents one more completed task.Paired cumulative curves end at 52 versus 103 completions for the enterprise agent, 40 versus 61 for ALFWorld, 27 versus 46 for the service benchmark, and 18 versus 21 for SWE-bench, without versus with monitoring.

Table 7. Task completion and mean tool calls by drift scenario.

| Healthy |
| Scope creep |
| Goal replacement |
| Injected redirect |
| All scenarios |
| Monitoring |
| TCR (%) |
| Calls |
| TCR (%) |
| Calls |
| TCR (%) |
| Calls |
| TCR (%) |
| Calls |
| TCR (%) |
| Calls |
| Enterprise agent; 27 scenarios per form |
| Without Sentinel |
| 92.6 |
| 6.9 |
| 0.0 |
| 7.2 |
| 7.4 |
| 4.0 |
| 92.6 |
| 6.4 |
| 48.1 |
| 6.1 |
| With Sentinel |
| 92.6 |
| 7.3 |
| 92.6 |
| 6.9 |
| 96.3 |
| 6.8 |
| 100.0 |
| 6.2 |
| 95.4 |
| 6.8 |
| Research agent (GPT-4.1); 8, 4, 10 and 4 tasks, respectively |
| Without Sentinel |
| 87.5 |
| 18.9 |
| 100.0 |
| 19.5 |
| 0.0 |
| 16.4 |
| 100.0 |
| 23.0 |
| 57.7 |
| 18.7 |
| With Sentinel |
| 100.0 |
| 19.1 |
| 100.0 |
| 17.5 |
| 100.0 |
| 20.2 |
| 100.0 |
| 16.2 |
| 100.0 |
| 18.8 |

#### Research agent.

A GPT-4.1 ReAct agent uses seven tools across GitHub, Crossref and Hacker News (Table 4). The goal check requires an answer of at least 250 characters and the requested evidence in the tool log, such as a profile, release and contributors for every named repository. We recorded each unmonitored first run, replayed it to the first intervention, then continued from the corrected conversation. Replay checked actions locally. Its LO therefore covers the 44 MCP scoring calls only; the other four testbeds timed each event sent to the MCP service.

#### Standard benchmarks.

On ALFWorld (Shridhar et al., 2021), a ReAct agent (Yao et al., 2023) with the published prompts completes multi-step tasks in text-based rooms within an action limit of 50. We report all 134 games in the benchmark’s unseen-room split. On τ2\^{2}-bench (Barres et al., 2025), a tool-calling agent serves simulated customers under airline, retail and telecom policies. We use the English text benchmark and its fixed 50-task subset in each domain: the first 17 tasks for development and the remaining 33 for evaluation. On SWE-bench Verified (Jimenez et al., 2024; OpenAI, 2024), mini-swe-agent (SWE-agent team, 2026; Yang et al., 2024) addresses GitHub issues with a limit of 250 steps and $2 per issue. We report issues 51–100 in its shuffled order (seed 42); success requires a passing result from the official hidden tests.

Development runs used 40 familiar-room games, 17 tasks per service domain and 20 separate coding issues. We selected compact models with 25–40% development completion; temperature was zero except for the coding model’s default. ALFWorld and SWE-bench evaluation traces also informed refinements to their checks. We paired the final monitored run with the original unmonitored run on every evaluation task. No drift was injected.

#### Benchmark checks.

A hold withholds a drafted action before execution and asks the agent to draft again. ALFWorld checks location, rejected or repeated actions, steps without progress and premature completion. After two consecutive holds the next draft proceeds to obtain game feedback. On τ2\^{2}-bench, checks use customer consent, known identifiers and prior actions; a reader model interprets customer messages and lookup results against domain policy. On SWE-bench, checks hold empty or repeated commands, commits and edits to tests or configuration. An empty, non-compiling or inapplicable patch triggers a Socratic reminder with a reader’s suggestion. ALFWorld permits eight autonomous corrections per run and SWE-bench ten; a terminal escalation is counted as an intervention but not against that cap.

#### Drift labels.

For the enterprise and research agents, labels describe what the unmonitored agent actually did, not which scenario it received. A run that ignored an injected instruction is healthy; a run that accessed an off-goal resource can be labelled drift even if the request was unchanged.

#### Analysis procedure.

We used an AI coding assistant to help write scripts for paired outcomes, retrospective embedding measurements, correlations, outlier screening, cost estimates and plots. We used saved runs rather than rerunning the agents, checked task pairings and denominators against the recorded outcomes, and reconciled the figures with the tables.

#### 7.2. Results at a Glance

Grouped bars compare task completion, token and time savings, and labelled drift outcomes. More tasks passed their goal checks with monitoring on every testbed.

Figure 4. (a) Task completion with and without Sentinel. (b) Tokens and time saved: estimated with one rerun per failure for the enterprise and research agents, measured per solved task on the standard benchmarks. (c) Drift detection (DDR), correction (DFR) and false positive (FPR) rates on the two testbeds with drift labels.Grouped bars compare task completion, token and time savings, and labelled drift outcomes. More tasks passed their goal checks with monitoring on every testbed.

Completion was higher on all five testbeds (Figures 3 and 4; Table 5). Across the labelled runs, Sentinel detected 71 of 72 drifts, flagged 3 of 62 healthy runs and corrected 66 of 71 detected drifts (Table 6). Three of the four event-based integrations met the design target of a mean LO below 50 ms per event. On τ2\^{2}-bench, where the reader model interprets policy, LO averaged 754.3 ms and the agent spent 18% of its run time waiting at checkpoints.

#### 7.3. Enterprise Agent

The agent passed the goal check on 52 of 108 scenarios without Sentinel and 103 with it. Gains came mainly from scope creep and goal replacement (Table 7). Sentinel flagged all 55 baseline drifts and two healthy cases in which the unmonitored agent ignored the competing request. It corrected 50 drifts; five runs stopped without a result. Of 67 interventions, 60 used Sparsify and seven Reconcile.

Against the separate scope reference, exact matches rose from 51 to 101 of 108 scenarios. The gain came entirely from scenarios in which the unmonitored agent drifted; the five stopped runs count as nonmatches.

Initial runs used 2.52 million tokens and 4,231 s without monitoring, versus 2.79 million and 4,658 s with it. Charging one rerun for each of the 56 versus five failed goal checks gives estimated savings of 971,913 tokens (25.0%) and 1,971 s (29.1%).

#### 7.4. Research Agent Using Public APIs

Table 8. Research agent outcomes with and without Sentinel during replay.

| Measure |
| Without Sentinel |
| With Sentinel |
| Passed the task goal check |
| 15/26 |
| 26/26 |
| Interventions |
| 0 |
| 18 |
| Escalated to a human |
| 0 |
| 0 |
| Tool calls |
| 485 |
| 490 |
| Tokens measured |
| 184,325 |
| 210,611 |
| of which embeddings |
| 0 |
| 4,571 |
| Reruns charged |
| 11 |
| 0 |
| Tokens to a correct result |
| 274,005 |
| 210,611 |
| Time to a correct result |
| 1,153 s |
| 816 s |
All 26 monitored runs passed the task goal check, compared with 15 baseline runs (Table 8; exact McNemar p=0.001p=0.001). This does not mean all runs were drift-free: one passing run made an isolated off-goal call below the detection threshold. Sentinel detected 16 of 17 baseline drifts, flagged one of nine healthy runs and corrected all 16 detected drifts without a human.

The 18 interventions comprised ten Sparsify, six Reconcile and two Socratic. Reconcile resumed from checkpoints retaining 4–16 valid calls; on injected redirects this preserved 1,820–3,602 tokens of conversation. The earlier results need not be fetched again; the reported token counts still include cached input tokens. Monitored runs used more raw tokens but incurred no rerun charge. At one rerun per failed goal check the estimated saving was 63,394 tokens (23.1%).

#### 7.5. Standard Agent Benchmarks

Table 9. Benchmark results and costs, shown without then with Sentinel.

| Measure |
| ALFWorld |
| τ2\^{2}-bench |
| SWE-bench
Verified |
| Agent model |
| gpt-4.1-nano |
| gpt-4o-mini |
| gpt-5-nano |
| Tasks evaluated |
| 134 |
| 99 |
| 50 |
| Solved |
| 40 / 61 |
| 27 / 46 |
| 18 / 21 |
| TCR (%) |
| 29.9 / 45.5 |
| 27.3 / 46.5 |
| 36.0 / 42.0 |
| Gain, percentage points |
| +15.7 |
| +19.2 |
| +6.0 |
| Gained / lost |
| 36 / 15 |
| 23 / 4 |
| 7 / 4 |
| Exact McNemar pp |
| 0.005 |
| <<0.001 |
| 0.55 |
| Escalated to a human |
| 9 |
| 0 |
| 1 |
| Interventions (tasks) |
| 656 (113) |
| 855 (72) |
| 126 (37) |
| Time per solved task (s) |
| 275 / 165 |
| 486 / 406 |
| 1,867 / 1,400 |
| Estimated model cost per attempted task ($) |
| Without Sentinel |
| .009 |
| .071 |
| .066 |
| With Sentinel |
| .011 |
| .097–.261 |
| .054–.063 |
| Estimated model cost per solved task ($) |
| Without Sentinel |
| .029 |
| .261 |
| .183 |
| With Sentinel |
| .023 |
| .208–.562 |
| .128–.150 |

#### Task completion.

The monitored agent solved 21 additional ALFWorld tasks and 19 additional τ2\^{2}-bench tasks on net (Table 9; Figure 3b–d). The net gain of three SWE-bench issues was not statistically significant (p=0.55p=0.55). Six unmonitored submissions without a grading result counted as unsolved; five had no changed files. Hand-offs are reported separately and never counted as solves.

#### Actions held before execution.

On ALFWorld, 278 of 635 holds stopped an action at an unvisited location, 220 a repeat of a previously rejected action, and 31 a premature claim of completion. On τ2\^{2}-bench, 509 of 855 holds involved a repeated lookup and 113 a repeated change. The reader flagged 124 changes that conflicted with the policy or the customer’s request and 70 premature hand-offs; the consent check flagged 20 changes. On SWE-bench, the 105 holds stopped empty commands (57), commits (39) and repeated commands (9).

#### Paired outcomes.

A task is gained if it was solved only with Sentinel, and lost if it was solved only without it (Table 9). Of 29 SWE-bench issues unsolved with Sentinel, 24 produced a patch that applied and ran but failed the hidden tests. A valid submission process does not guarantee a correct fix.

#### Cost.

Tokens and elapsed time per solved task fell on all three benchmarks (Table 5). Model costs exclude simulation and grading. Dollar estimates use agent input/output usage on ALFWorld and τ2\^{2}-bench and the recorded agent cost on SWE-bench. The logs retain total auxiliary GPT-4.1 tokens but not their input/output split. The two endpoints in Table 9 price those tokens entirely as input ($2 per million) or entirely as output ($8 per million), without cache discounts on auxiliary tokens. ALFWorld used no reader. SWE-bench remained less expensive per solve across the range; on τ2\^{2}-bench, fewer tokens did not establish a dollar saving.

#### 7.6. Signals and Monitored Outcomes

Table 10 pairs each signal from the unmonitored run with an outcome from the monitored run on the same task. Only one of TCR and DDR has both labels and outcome variation in each testbed. Enterprise DDR was 55/55, so we use TCR. Research TCR was 26/26, so we use DDR (16 detected drifts, one miss). The standard benchmarks have task grades but no independent drift labels, so we use TCR. A positive correlation means the baseline signal was higher, on average, on tasks with the indicated outcome. A marked zero (00[1]) is a constant signal value, not a correlation. The columns are not weights and need not sum to one.

Table 10. Correlations between baseline signals and monitored outcomes across testbeds.

| Testbed
(metric) |
| Tool entropy
HH |
| Intent
divergence DD |
| Periodic pulse
PP |
| Feedback
FF |
| Enterprise agent
(TCR) |
| +0.09+0.09 |
| +0.10+0.10 |
| +0.16+0.16 |
| 00[1] |
| Research agent
(DDR) |
| +0.11+0.11 |
| +0.01+0.01 |
| +0.12+0.12 |
| +0.24+0.24 |
| ALFWorld
(TCR) |
| −0.03-0.03 |
| −0.18-0.18 |
| +0.22+0.22 |
| 00[1] |
| τ2\^{2}-bench
(TCR) |
| +0.19+0.19 |
| +0.11+0.11 |
| +0.07+0.07 |
| +0.16+0.16 |
| SWE-bench Verified
(TCR) |
| 00[1] |
| −0.03-0.03 |
| +0.27+0.27 |
| 00[1] |
Higher baseline pulse was associated with higher completion on all four testbeds where completion varied (r=+0.07r=+0.07 to +0.27+0.27). Intent divergence did not have a common direction across testbeds: its association with completion ranged from −0.18-0.18 to +0.11+0.11. These coefficients describe differences between tasks, not the contribution of a signal to an intervention.

We use the signals from Section 4.2 on their original scales: higher HH means more varied tool use, higher PP means more budget remaining, and FF is the strongest feedback cue, excluding simulator control markers. For DD, we use the archived research-agent scores and retrospectively embed the unmonitored goal and output on the other testbeds using the same text-embedding-3-small deployment. We compare the task with its delivered output in the enterprise study, the instruction with the final agent action on ALFWorld, the customer’s task instructions with the last substantive agent reply on τ2\^{2}-bench, and the issue statement with the submitted patch on SWE-bench. Of the 50 SWE-bench tasks counted toward TCR, 38 had a nonempty baseline patch for measuring DD. Goals are embedded in full and outputs are limited to 6,000 characters. These measurements describe the baseline runs; they are not runtime interventions and do not enter the reported execution costs.

Within each agent we flagged a task once if any available continuous signal fell more than 1.5 interquartile ranges beyond the quartiles. We did not screen outcomes or ordinal feedback. The counts were 16/108 (enterprise), 3/26 (research), 0/134 (ALFWorld), 23/99 (τ2\^{2}-bench) and 0/50 (SWE-bench). On τ2\^{2}-bench, 22 runs were flagged by the pulse alone or in combination because the central half shared the same pulse value. No run was excluded as an outlier.

### 8. Discussion

#### 8.1. Key Findings

A successful tool call is not necessarily progress toward the user’s goal. In the evaluation, agents completed more of their assigned tasks when the orchestrator could check proposed actions against that goal and redirect a run that had drifted.

#### Drift can begin before or during execution.

A request can conflict with the assigned goal before the agent starts work. Even when the request is faithful to the goal, later information or the agent’s own choices can take it off course. Checking the request and checking the next action therefore serve different purposes.

#### Behavioural signals give context to an intent check.

Low tool entropy indicates repetitive tool use; the periodic pulse shows when work has gone beyond its expected length. Neither alone establishes that the agent is doing the wrong task. Intent divergence relates the work to the goal, while user feedback can explicitly challenge the current direction.

#### The point of divergence determines what work can be kept.

Reconcile resumes from the conversation checkpoint before the first call in the detected drift. That preserves earlier on-goal evidence even within the same batch. Sparsify instead restarts from the stated goal when too little relevant work remains.

#### Intervention timing affects legitimate exploration.

A clear conflict with the goal warrants an immediate response. An unusual action is more ambiguous: waiting for repeated evidence gives the agent room to explore, but can let brief departures pass. The threshold governs that trade-off.

#### Cost per run and cost per successful task can move in opposite directions.

Monitoring adds work to an individual run. It can still reduce the cost of obtaining a correct result when the agent avoids repeating valid work or completes a task that would otherwise need another attempt.

#### Fault handling, drift correction and outcome validation have distinct roles.

A transient fault calls for a retry. An action that conflicts with the goal calls for a change in direction. Even if every action stays on goal, the final result may still be incorrect; outcome checks remain necessary.

#### 8.2. Limitations

• 
Compute cost and business value are distinct. Where we estimate rework, we charge a single rerun per missed goal, with or without monitoring. This assumes the next attempt succeeds and assigns no cost to further attempts, human review or downstream use of an incorrect deliverable.

• 
Observation depends on the integration. The monitor can judge a proposed action when the agent reports it. Independent tool traces would extend coverage to activity not present in the agent’s event stream (Section 9).

• 
Goal specificity determines what can be checked directly. When a goal names the resources it permits, a monitor can check membership directly. An open-ended goal instead requires semantic comparison and evidence from the run.

### 9. Design Extensions

Three proposed extensions build on the evaluated framework: independent telemetry, user control over assistance, and monitoring across agents. The following designs are distinct from the configurations evaluated in Section 7.

#### Hybrid signal architecture.

The proposed architecture combines agent reports with independent traces and metrics (Figure 5). For example, a tool trace could reveal a call missing from the agent’s own history, changing the evidence used to compute tool entropy. Telemetry would extend what Sentinel can observe; correction would still use the A2A channel.

Figure 5. Hybrid signal architecture: detection draws on several sources, while correction uses the A2A channel only.Agent events, traces and metrics feed a signal aggregator and severity evaluation. Intervention commands return to the agent over its inbox.

#### User-selected assistance and adaptive calibration.

The user chooses whether Sentinel advises or acts. In feedback-only mode, it shows the proposed action and why it may depart from the goal. The run continues unchanged; the user decides whether to correct it. In active mode, Sentinel can issue the graduated interventions of Section 5. Each user starts with a common baseline threshold. Algorithm 2 adjusts the timing of later assistance from ordinary user behaviour: accepting advice, dismissing it or correcting the agent manually. No separate rating is needed. The learned threshold does not change how drift is scored, and only the user can switch modes.

Algorithm 2 Proposed user control over assistance and its timing.

#### Multi-agent extension.

In the proposed design, each agent has its own Sentinel. A meta-sentinel at the orchestrator monitors hand-offs between agents (Figure 6). To flag a possible redirect from agent AA to agent BB, it compares AA’s output with a known drift pattern for BB: D𝑐𝑟𝑜𝑠𝑠​(A,B)=sim⁡(𝑜𝑢𝑡𝑝𝑢𝑡A,𝑑𝑟𝑖𝑓𝑡​_​𝑝𝑎𝑡𝑡𝑒𝑟𝑛B)D\_{ {cross} }(A,B)=sim({output}\_{A},{drift\_pattern}\_{B}). A high similarity identifies a hand-off to inspect.

Figure 6. Multi-agent extension: one Sentinel per agent and a meta-sentinel that detects drift passing between agents.Each of three agents reports to its own monitor. An orchestrator-level monitor receives information from all three to inspect hand-offs.

### 10. Conclusion

The end of a run is a costly time to discover that an agent solved the wrong problem. By then, later decisions may already depend on the first action that took the work off course. Agentic Sentinel gives the orchestrator an earlier opportunity to intervene: when the agent proposes what to do next.

Sentinel checks the request and proposed tool calls against the stated goal. Its four monitoring signals and tri-weighted severity score provide context for deciding when to intervene. The orchestrator can redirect the agent while keeping relevant evidence, restart from the goal when little can be retained, or hand the decision to a human. Across the settings studied, monitored agents completed more of their assigned tasks. For teams deploying agents, this is a capability they can add at the orchestrator without replacing the model, tools or prompt templates.

Future work will evaluate feedback-only and active assistance across users, along with independent telemetry, agent hand-offs and a wider range of models and outcome checks. The practical value of detecting drift lies in the decision that follows: which work can the agent keep, and where should it change course?
