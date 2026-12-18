# 原文存档｜Understanding External Input Surfaces in Agentic Systems: A Taint-Guided Study of OpenClaw

> 来源：arXiv 2612.23098　｜　日期：2026-12-14
> 原文链接：https://arxiv.org/abs/2612.23098
> 说明：本文件为原文存档（arXiv HTML 清洗），供与中文译文对照；已截去参考文献。

---

### Abstract

Agentic systems are reshaping human–computer interaction by allowing users to specify goals in natural language while the system plans and acts across tools, applications, and resources. As such systems gain real privileges, they correspondingly introduce real security risks. Prior work has studied threats such as prompt injection, tool misuse, and excessive agency, and has explored defenses such as access control and execution isolation. However, much of this understanding remains centered on interaction boundaries, leaving underexplored how untrusted external inputs are incorporated and become effective inside real agentic software. In this paper, we take OpenClaw as a representative agentic system and study external-input risk by tracing how externally controlled or externally influenced data reaches agent-relevant semantic sinks in a real implementation. We design a taint-guided workflow that identifies semantic sink classes for agent execution, recovers source-to-sink paths with customized interprocedural taint analysis, and traces how discovered surfaces are exercised during real runs. Our study shows that OpenClaw exposes a broader set of external input surfaces than a prompt-centric view would suggest, that these surfaces contribute unevenly during execution, and that risk-relevant paths and protection coverage are unevenly distributed. More broadly, by showing how untrusted inputs propagate through concrete software paths before shaping model-visible context, runtime state, or execution control, our results highlight the need for an implementation-grounded, software-engineering perspective on agent security.

## I Introduction

Agentic systems are increasingly emerging as an interaction layer above traditional applications and operating systems, reshaping the human–computer interface from command execution toward intent fulfillment [1, 2]. Instead of specifying how to operate software, users increasingly specify what they want to achieve, and the system plans and acts across tools, applications, and resources to deliver that outcome [2, 3]. OpenClaw exemplifies this emerging “agentic layer” for personal computing: it provides a chat-based interface that can coordinate across communication channels and invoke tools with real effects, including filesystem access and shell execution [4]. As agents gain the ability to act with real privileges, they also introduce correspondingly real security risks. By March 2026, shortly after OpenClaw entered public use, hundreds of OpenClaw-related CVEs had been officially recorded [5], pointing to a widely distributed attack surface.

Gaps in Threat Analysis. Prior work has begun to characterize threats in agentic systems, including prompt injection [6, 7, 8], tool misuse [9, 10], and excessive agency [11, 12]. However, these studies often adopt an interaction-boundary or I/O-centric view, treating the agent as a decision-and-action policy whose security is evaluated by how external inputs influence observable outcomes. While valuable, this leaves underexplored how inputs are actually incorporated, transformed, and acted upon inside real agentic software. In practice, agentic systems such as OpenClaw are built not as a single prompt-to-action mapping, but as orchestrations of components that ingest information from multiple channels, maintain evolving runtime states, and coordinate reasoning and tool execution through software logic [1, 13]. Understanding their security requires going beyond boundary-level interactions to account for how untrusted inputs become effective within the implementation itself.

Prerequisite of Defenses. Meanwhile, another line of work incorporates access control and execution isolation as defenses for tool-using agents [14, 15]. These defenses are important because they constrain access to sensitive resources and limit dangerous operations. But deploying them effectively requires understanding how risk actually emerges inside the system: where protections should be placed, which interactions should be mediated, and which operations require stricter control. In agentic systems, harmful effects do not stem merely from the existence of powerful tools. They arise when untrusted external inputs are carried through execution and end up shaping privileged behavior [16, 15]. Without this implementation-grounded view, isolation-based defenses are difficult to deploy in a principled and effective way.

Software-Level Execution Abstraction. In essence, an agentic system is a stack of software components whose behavior can be modeled as program execution over changing states. From this perspective, agent execution can be abstracted into three connected stages: ① perception, where external information such as messages or tool outputs is taken in; ② reasoning, where the LLM and surrounding orchestration logic transform that information into intermediate state and decisions; and ③ action, where effects are realized through tool invocations, OS commands, or other externally visible operations. This abstraction casts untrusted inputs as analogous to data that flows from function entry through the body to effectful exit, inspiring an information-flow view of analysis.

A Taint-Guided View. Motivated by this, we take OpenClaw as a representative agentic system and study its external input surfaces through the lens of taint analysis. Taint analysis is a classic security technique for tracking how data originating from untrusted sources propagates through a program and whether it reaches security-critical uses [17, 18]. In our setting, it provides a principled and implementation-grounded way to move from interaction-level views of “agent inputs” to concrete source-to-sink paths in a real agentic system. Unlike prior work that focuses primarily on whether an adversarial prompt can change the agent’s output, we ask where external inputs arise in the codebase, how they become relevant to the agent’s behavior, and how they relate to maintenance, vulnerability, and protection evidence.

Study and Findings. Our study follows a taint-guided workflow that addresses three questions about external inputs in OpenClaw. First, we identify external input surfaces by defining semantic sinks that capture how data becomes agent-relevant, including as part of the initial task input, the later reasoning state, or execution control. Based on this model, we design a callback-aware interprocedural taint analysis to discover source-to-sink paths and consolidate the discovered sources into a systematic taxonomy of external input surfaces. Second, we execute real tasks with taint-path-guided instrumentation to measure which surfaces are activated and how much prompt-visible exposure or execution-control activity they contribute at different stages of agent behavior. Third, we use the source-to-sink paths to study where implementation-level risk concentrates and how protection is distributed. By examining bugs, CVEs, and built-in protections along these paths, we characterize which input-propagation paths are risk-relevant and how existing defenses are placed across them. This analysis leads to three main findings.

- • OpenClaw exposes a broader set of external input surfaces than a boundary-level view would suggest. Among all the functions in the codebase, our taint analysis identifies 181 taint-source functions reaching semantic sinks, which consolidate into eight input-surface categories spanning user-provided requests, runtime channels, and internal execution mechanisms; five reach the execution control sinks, which are often overlooked in existing prompt-centric analyses.
- • These input surfaces do not contribute equally during execution. Across the measured OpenClaw workloads and stages, end-user interaction accounts for mean shares of only 0.24%–1.10% of prompt-visible context over three repetitions, whereas configuration, extensions, tool-returned observations, and external content together account for 97.84%–99.21%. This result shows that direct user text occupies only a small share of the model-visible context compared with system- and runtime-supplied inputs.
- • Risk-relevant paths and protection mechanisms are unevenly distributed across the implementation. Along the source-to-sink paths, the top 20% of functions account for 85.67% of bug-fix commits, and 63.22% of input-surface-related CVEs fall in user interaction and network control. Together, these results show that maintenance activity and disclosed vulnerabilities are unevenly distributed across the identified paths and input surfaces.
More broadly, our goal is not only to catalog OpenClaw-specific risks, but also to argue for a software-engineering perspective on agent security. Agentic threats are often discussed at the level of prompts, policies, or benchmark outcomes, but agents are ultimately implemented as software systems whose risks are carried by concrete code paths, callback mechanisms, and runtime state transitions. By connecting external inputs to execution semantics through taint-guided analysis, our study provides a systems-level methodology for locating input-propagation paths, measuring their runtime exposure, and examining where protections are placed. In sum, this paper makes the following contributions.

- • Conceptually, we introduce an implementation-grounded view of external-input risk in agentic systems: externally influenced inputs become security-relevant when they reach initial task input, reasoning state, or execution control through concrete software paths. This view extends agent security beyond prompt-centric analysis to include runtime state, callback dispatch, and execution-control logic.
- • Methodologically, we present a taint-guided study workflow that defines semantic sink classes for agent execution, discovers risk-relevant external input surfaces with callback-aware interprocedural taint analysis, and traces their runtime propagation through taint-path-guided instrumentation.
- • Empirically, we apply this workflow to OpenClaw and identify eight input-surface categories, 181 taint-source functions, and 316 candidate source-to-sink paths. We further map runtime behavior, CVEs, bug-fix history, and built-in protections to these paths, showing uneven distributions of risk-relevant evidence and protection coverage. We also apply this workflow to another agentic system, Agent-TARS [19], to demonstrate that the taint-guided findings apply beyond OpenClaw.
## II Background

### II-A Agentic Systems

Agentic systems are software systems built around large language models that do not merely respond to prompts, but interpret user intent and act across external tools, applications, and system resources to achieve concrete goals. Unlike traditional software systems, in which users explicitly invoke predefined functions through fixed interfaces, agentic systems allow users to specify desired outcomes in natural language, leaving the system to infer intermediate steps and coordinate execution on their behalf [1, 2, 3, 4].

Architecture of Agentic Systems. Modern agentic systems generally follow a common architecture that combines language reasoning, software orchestration, and environmental interaction [1, 13, 20]. Rather than operating as standalone language models, they are embedded in software stacks that turn model outputs into concrete system behavior [2, 21]. At a high level, such systems include a user interface, an LLM-driven reasoning core, orchestration logic for runtime state and control flow, and external tools/services through which agents can observe and affect the outside world [21].

The interface serves as the entry point for task requests and follow-up interactions, while the LLM and orchestration logic together interpret context, dispatch tool calls, and coordinate multi-step execution [2, 1, 22, 23]. A defining feature of agentic systems is their connection to external resources, through which they can both observe the environment and produce real effects [20, 24, 22]. OpenClaw is representative in this respect, combining a chat-based interface with LLM-driven reasoning and orchestration while also supporting communication channels and privileged operations such as filesystem access and shell execution [4].

Execution Model of Agentic Systems. Modern agentic systems are generally organized as staged execution processes in which external information is received, processed, and ultimately translated into concrete effects [1, 22]. This process can be divided into three closely connected stages, including perception, reasoning, and action, where information acquired in one step may be stored in runtime states, reused in later reasoning, and eventually reflected in downstream actions, while the outcome of an action may in turn generate new information for subsequent execution [13, 1].

In the perception stage, the agent receives external information, including not only the user’s initial task request but also files, webpages, messages, environment feedback, and tool outputs encountered during execution [13, 2, 22]. In the reasoning stage, the system interprets this information, updates intermediate states, generates plans, selects tools, and determines how execution should proceed [22, 21, 23]. In the action stage, these decisions are translated into externally visible effects, such as tool invocations, commands, file modifications, or other interactions with connected services and the host environment [1, 2, 4]. Together, these stages capture how agentic systems turn external inputs into concrete behavior through tightly coupled software execution [22, 13, 1].

### II-B Taint Analysis

Taint analysis is a classical technique for tracking how data originating from untrusted inputs propagates through a program and whether it reaches security-sensitive uses [17, 18]. Rather than treating inputs and effects as isolated endpoints, taint analysis connects them through the program’s internal data and control flow, making it suitable for understanding how externally supplied information becomes operationally relevant inside a software system.

Taint Semantics in Complex Systems. At its core, taint analysis models a program in terms of sources, propagation, and sinks [17, 18, 25]. Taint sources mark where untrusted data enters the system, and taint sinks mark where it becomes security-relevant, such as privileged operations or sensitive resources. A source-to-sink path therefore captures a potential route by which external input can influence security-critical behavior. In complex software, however, the usefulness of taint analysis depends not only on identifying such points, but also on modeling how taint should be interpreted throughout the system [26, 27, 28]. Some data may flow directly to security-critical operations, while other data may first enter intermediate states, influence later decisions, or shape the conditions under which effectful behavior occurs. Taint analysis is therefore most informative when its notions of sources, propagation, and sinks are grounded in the semantics of the target system.

Taint Analysis in Practice. Taint analysis can be performed either statically, by reasoning over program structure, or dynamically, by tracking tainted data during concrete runs [26, 17]. In modern software systems, however, effective taint analysis often requires system-specific modeling choices [27, 26]. Real implementations may involve interprocedural flows, callbacks, framework abstractions, indirect state updates, and component boundaries that are not well captured by generic source-and-sink definitions. For this reason, taint analysis is most useful when tailored to the semantics of the target system [29, 28]. This is especially true for agentic systems, where external inputs may become effective not only by reaching final actions directly, but also by being incorporated into intermediate context, runtime state, or execution control before those actions are produced.

*Fig. 1: Overall study workflow. First, we use taint analysis to discover external input surfaces in OpenClaw (RQ1). Second, based on the taint paths, we study the propagation and contribution of each input surface through real-task execution (RQ2). Finally, we analyze bugs and protection mechanisms along these paths to review the system’s built-in defenses (RQ3).*

## III Motivations and Research Questions

External inputs in agentic systems cannot be understood as a single boundary object. As discussed in Sec. II, systems such as OpenClaw are staged, stateful software stacks in which external information may be received, transformed, stored, and reintroduced across perception, reasoning, and action. Accordingly, an input’s security relevance depends not only on where it enters the system, but also on where it becomes agent-relevant during execution and how it influences later behavior. Studying external inputs in OpenClaw therefore involves three core challenges.

The first challenge is that implementation-level entry points do not map cleanly to study-level input surfaces. In OpenClaw, similar inputs may be scattered across different platforms, subsystems, or handlers, while similar interfaces may lead to different effects. Moreover, an input may matter in multiple ways: it may appear in the initial model-visible input, enter later reasoning context, or affect execution control without appearing in prompt text. Before studying runtime influence or defenses, we therefore need to determine what external input surfaces exist in OpenClaw and how they become relevant to agent behavior.

The second challenge is that static reachability alone does not show practical importance. A source-to-sink path may exist in the codebase, yet its role during real execution may be frequent or rare, direct or indirect, prompt-visible or control-oriented. Many runtime effects are also merged or transformed before the final prompt is observed, and some control effects are not reflected in prompt text. Identifying source-to-sink paths is therefore necessary but insufficient: we should also study how different input surfaces are exercised in real runs, how they propagate, and how much they contribute to behavior.

The third challenge is that risk and protection are both distributed across the implementation. The existence of an input-propagation path does not by itself show whether that path is a major source of fragility or security concern, nor how it is currently constrained. In practice, some paths may concentrate updates, bug fixes, and security relevance, while protections may appear as localized validation, guards, and isolation checks rather than as a single defense. To understand how OpenClaw is protected from input-surface risks, we need to examine both where risk concentrates and how protection mechanisms cover the relevant paths.

Taking all these challenges together, our study aims to answer the following research questions (RQs):

- • RQ1: What external input surfaces exist in OpenClaw, and how do they become relevant to agent behavior?
- • RQ2: How do these input surfaces contribute to OpenClaw’s execution during real runs?
- • RQ3: How are risks associated with these input surfaces distributed, and how are they covered by OpenClaw’s protection mechanisms?
Threat Model. We assume that an adversary can control the inputs available to a particular role. Users, publishers, and tool providers can influence what the model reads through messages, external content, and tool results, respectively. Prior users and tools can shape persistent state. Operators and extension authors can affect both prompts and execution through configuration and plugins. Gateway clients can request runs, and operators can schedule them.

## IV Study Workflow

The workflow of our study is shown in Figure 1. We use a taint-guided workflow because external inputs in OpenClaw affect not only the initial task prompt, but also later reasoning state and execution control. Simply listing input APIs or inspecting prompts alone is therefore not enough. Our workflow has three steps: external input-surface discovery, propagation and contribution analysis, and risk and protection analysis.

We define input-surface risk as the implementation-level security relevance of externally controlled or externally influenced data that can reach agent execution semantics. In our model, external data becomes risk-relevant when it reaches one of three sink classes: initial task input, reasoning state, or execution control. This definition intentionally differs from exploitability: an identified source-to-sink path does not prove that an attacker can exploit the system under all conditions, but it identifies a concrete route through which external input can affect the agent’s behavior.

### IV-A External Input-Surface Discovery

For RQ1, input-surface discovery proceeds in three stages. First, we define the semantic sinks where external inputs can affect OpenClaw’s behavior. Second, the taint analysis identifies external-input sources and recovers their paths to these sinks. Third, experts review the recovered paths and classify the sources by their input roles. The resulting source labels are used in the subsequent propagation, contribution, risk, and protection analyses.

Semantic Model of Taint Sinks. A standard model of a stateful agent distinguishes the internal state representing available information from the decision process that selects actions. As the agent interacts with its environment, new percepts update this state and inform subsequent decisions [30, 31].

Based on this state-and-decision view, we distinguish external inputs that affect the information used for reasoning from inputs that affect execution-control decisions. We further separate the construction of the initial reasoning context from its updates during execution. This yields three sink classes: (1) Initial-task-input sinks are program points where external data becomes part of the model-visible input at the beginning of a task or turn. (2) Reasoning-state sinks are program points where external data enters the later execution context, for example through tool results, browser observations, or other runtime signals that may affect subsequent model calls. (3) Execution-control sinks are program points where external data directly affects the agent’s control flow, including routing, wake-up behavior, and memory-flush or compaction decisions.

We label the corresponding functions in the OpenClaw codebase and use them as concrete sink points when applying taint analysis. These classes connect the perception/reasoning/action view in Section I to concrete program points: perceived inputs supply the initial or later reasoning context, while execution-control sinks govern when and how runs and actions proceed. To our knowledge, the three classes collectively cover all ways in which external inputs influence agent execution, through changes to its reasoning context or execution control.

Taint Analysis for Input-Surface Discovery. After defining the sinks, we implement a function-level interprocedural taint analysis to discover external-input propagation paths across the OpenClaw codebase. The analysis uses a two-point lattice, untainted \sqsubseteq tainted, with manually labeled sink functions. It automatically reports source functions, indirect-call candidates, and source-to-sink paths. Because many relevant flows pass through callback-based mechanisms, we use ts-morph [32] to collect functions and other callable units, resolve local call targets, identify callback-registration sites, and link them to the registered handlers in the propagation graph. For example, when a function is passed to a framework registration site such as app.post(...) or ws.on(...), or registered with reply, tool, wake, gateway, and monitor dispatchers, we treat the registered handler as a possible indirect callee. This model covers common HTTP/WebSocket handlers, dispatcher helpers, and selected OpenClaw-specific command and queueing edges. We then compute a summary for each function, recording whether tainted data can flow from parameters or source expressions to semantic sinks, whether taint propagates through return values, and whether function parameters are invoked as callbacks.

Operationally, the analysis seeds taint at expressions that read or materialize ingress data, using file location, text patterns, and parameter or expression names rather than function names alone. It propagates taint through local data movement, arguments, returns, object/property accesses, string construction, resolved calls, and the callback edges described above. The resulting paths are conservative function-level explanations, not field-sensitive or path-sensitive traces. Appendix B gives concrete source-seeding rules.

These summaries are then propagated and refined iteratively to a fixpoint, following standard static-analysis formulations based on fixpoint computation and interprocedural summary propagation [33, 34]. After convergence, we report functions containing external-input-reading or materialization expressions whose taint can reach the semantic sinks and recover the corresponding source-to-sink paths.

Manual Review and Classification. After path discovery, two non-author experts independently reviewed the paths and classified source functions by their inputs’ semantic roles. Appendix A provides the classification criteria, annotation protocol, validation procedure, and agreement statistics.

### IV-B Propagation and Contribution Analysis

For RQ2, we use taint-guided runtime analysis. The previous step reveals the static paths through which external inputs can affect the agent, but not how these paths are exercised in real runs or how much they contribute. We use the discovered source-to-sink paths to guide runtime instrumentation, collect benchmark traces, and measure the contributions of the classified input surfaces.

Taint-Path-Guided Instrumentation. The discovered paths show where different input surfaces can affect the agent, but not how these effects appear during real executions. Inspecting only the final prompt is insufficient because some input effects are merged before prompt assembly, while others affect execution control rather than prompt text. We therefore instrument key propagation points along the source-to-sink paths and record how different input surfaces appear during execution. In particular, we instrument the points where external inputs are materialized into prompt content, re-enter later model calls through the reasoning state, or affect execution-control logic. For each task run, we maintain a task-level trace throughout asynchronous execution and append records whenever these points are triggered.

From task-level runtime traces, we quantify input-surface contributions in three ways. First, we use the prompt share of the first model call to measure Initial Task Input contribution. Second, we use the prompt share of subsequent model calls to measure Reasoning State contribution. Third, to measure Execution Control, we record labeled execution-control events at taint-guided instrumentation points, capturing non-prompt effects on how the run proceeds. These events include configuration-driven reply dispatch, extension-triggered tool use and dispatcher invocation, hook and wake dispatch, gateway hook handling, heartbeat-triggered runs, and memory-flush activation.

Runtime Collection. With this instrumentation in place, we collect task-level traces using 23 PinchBench tasks [35] and CustomBench, a set of seven tasks constructed for this study. PinchBench covers routine workloads such as email assistance, file operations, and market research. CustomBench targets path families not exercised by PinchBench, including hook-triggered wake-up and memory-flush control. We use isolated environments with fresh OpenClaw homes, workspaces, and sessions to reduce cross-task contamination.

Of the seven CustomBench tasks, two trigger runs through hook and wake mechanisms; one stores facts in one session and retrieves them in a fresh session; one repeatedly appends notes in the same session to exercise transcript growth and memory management; two require web search/fetch or direct browser interaction; and the final task enlarges the shared main-session transcript before sending another message to trigger memory flush. State is retained within tasks that explicitly require it. The hook tasks exercise the Network Control \rightarrow Execution Control path in Listing 1.

Both static analysis and runtime experiments use OpenClaw at commit c79c4ff. We use Qwen3.5-Plus [36], Gemini-3-Flash [37], GLM-5 [38], and Kimi-K2.5 [39]. We ran each task three times with each model. Appendix B reports the API model identifiers, providers, and decoding settings.

Metric Interpretation and Aggregation. Prompt share measures model-visible exposure, and execution-control event counts measure control-flow activity; neither directly measures exploitability, attack impact, or defense effectiveness. Within each repetition, we aggregate the estimated prompt tokens attributed to each surface across the model calls for a workload and stage, and divide by the total estimated prompt tokens for those calls. Thus, workload shares are ratios of summed token estimates, not unweighted averages of task percentages. We sum execution-control events over the tasks in each workload. Tables report the mean and sample standard deviation of these workload-level measurements across the three repetitions.

Working Example. We introduce a wake-hook example to show how external request data is traced to an execution-control sink and how the recovered path guides runtime instrumentation. Algorithm 1 presents the static-analysis procedure, and Listing 1 illustrates its application to this example.

In Algorithm 1, T[x] records the taint tokens carried by expression x. The summary S[f] has three fields: return (tokens reaching return values), sinks (token–sink pairs), and callbacks (indices of parameters invoked as callbacks). The operation \mathit{map} substitutes actual-argument tokens for formal-parameter tokens, leaving source tokens unchanged. EmptySummary initializes empty return and sink results and records callback indices; SeedTaint initializes parameter tokens and seeds source expressions matched by R.

*Algorithm 1 Function-level taint analysis*

Lines 1–3 collect functions, construct call edges, and initialize summaries. For each function, line 7 seeds taint before processing its statements. At each resolved call, lines 10–12 map formal-parameter tokens to actual-argument taints, transferring the callee’s return and sink results to the caller. Line 13 adds callback edges; lines 14–15 record taint reaching sinks and propagate taint through assignments. Line 16 updates the function’s return and sink summaries. The loop (lines 4–17) repeats until these summaries stop changing, allowing updated callee information to reach callers. Line 18 then recovers source-to-sink paths from the accumulated results.

Expressions are evaluated from their operands: \mathrm{Use}(e) includes the base object of a property access and the evaluated calls within a composite expression; calls contribute their computed return tokens. ReturnTaint collects tokens at return statements. MatchSink checks all calls in s against K, including calls without resolved local targets, and records their argument tokens with the matched sink. CallbackEdges links a caller to callback arguments invoked by its callee. These edges support function-level path recovery; argument-to-parameter taint transfer uses \mathit{map}. ReportSourcesAndPaths uses the recorded calls, argument taints, and sink summaries to recover paths from source functions.

Listing 1 shows a recovered wake-hook source-to-sink path; authentication and error handling that do not alter the propagation are elided. The markers [S], [T1], [T2], and [K] correspond to source seeding, local transfer, interprocedural return transfer, and sink matching, respectively.

*Listing 1: A wake-hook source-to-sink path.*

At [S], the handler satisfies the network-control source rule because its file is under src/gateway/ and it materializes request data with readJsonBody; SeedTaint therefore assigns a source token q to the read expression. At [T1], the assignment rule propagates q through body.value to payload. At [T2], the summary of normalizeWakePayload records a return dependency on its first parameter: \mathit{map}(\{p\_{0}\})=T[\texttt{payload}]. Thus, q reaches normalized.value. At [K], MatchSink records q reaching the labeled dispatchWakeHook execution-control sink, and the analyzer reports a source-to-sink path originating in the enclosing handler.

In Listing 1, the recovered path ends at [K], the call to dispatchWakeHook. The second code fragment explains why this function is an execution-control sink: it enqueues the supplied text as a system event and may request an immediate heartbeat. For the runtime study, we instrument the ingress and wake-dispatch locations; when CustomBench invokes the wake hook, the collected trace is used to examine the resulting execution-control activity. Thus, the example connects source seeding and path recovery in RQ1 to the runtime measurements in RQ2. We next use the same recovered paths for the risk and protection analyses in RQ3.

### IV-C Risk and Protection Analysis

For RQ3, we analyze the discovered source-to-sink paths from three perspectives. First, we study the maintenance and bug-fix history of the code on these paths to examine engineering risk. Second, we study security risk by collecting publicly disclosed CVEs and relating them to our input-surface taxonomy and source-to-sink paths. Third, we manually review the same paths to identify protection mechanisms applied to external-input handling. This lets us relate engineering fragility and disclosed vulnerabilities to the system protection mechanisms deployed along the paths.

Bug-Fix and CVE Analysis. We study risk on the discovered source-to-sink paths from two angles. For engineering risk, we reconstruct the modification history of functions on these paths, map the relevant commits to pull requests, and classify those pull requests as bug-fix or non-bug-fix. This yields path-level metrics such as update counts, unique commits, path-related pull requests, and bug-fix concentration. For security risk, we collect publicly disclosed CVEs, manually classify them with our input-surface taxonomy, and inspect whether the described vulnerable component or data/control flow corresponds to an identified source-to-sink path.

Protection Mechanism Review. Answering RQ3 also requires identifying how OpenClaw covers the risks introduced by different input surfaces. We analyze protection coverage rather than protection effectiveness. Specifically, we inspect whether built-in guards, validators, authorization checks, isolation mechanisms, and audits are placed along the identified risk-relevant paths. Protections are rarely centralized, and many are implemented as local guards near input surfaces or sinks. We therefore manually review the source-to-sink paths to identify the guards, restrictions, and validation logic applied to external-input handling, and connect each mechanism to the risk it addresses.

## V Results

### V-A External Input Surfaces

To answer RQ1, we apply our taint analysis to the entire OpenClaw codebase using the three semantic sink classes defined in Section IV. In total, the analysis examines 26,268 functions and other callable units and identifies 181 taint-source functions that can reach at least one semantic sink. By manually inspecting these sources together with their traced propagations, we consolidate them into the following eight external input-surface categories:

- • User Interaction: messages or command payloads directly supplied by end users through messaging and command interfaces.
- • Network Control: control requests received through network-facing gateway interfaces that can reach the agent runtime.
- • External Content: content derived from links, media, or web resources accessed through the browser and then introduced into the agent.
- • Configuration: system- and runtime-level guidance that shapes prompt construction or execution behavior.
- • Extensions: inputs introduced by skills, plugins, extensions, or app-specific integration logic.
- • Persistent State: state reused across turns or consulted during runtime management.
- • Automated Triggers: inputs that wake or start the agent without an explicit end-user request.
- • Runtime Observations: inputs produced during execution and returned to the agent as runtime-returned results.
Table I provides representative examples for these eight categories. The resulting input-surface/sink matrix is shown in Table II. A checkmark indicates that the current taint analysis identifies at least one conservative source-to-sink path for the corresponding pair, while “–” indicates that no source-to-sink path is observed under the current analysis. These recurring and differentiable source-to-sink relations indicate that the taxonomy reflects meaningful structure in OpenClaw’s external-input space.

*TABLE I: External input-surface taxonomy used in the study.*

```
Category | Taint Source Examples
User Interaction | Discord messages, Telegram message contexts, native command arguments
Network Control | Gateway hook requests, gateway HTTP control requests, authenticated remote control requests
External Content | Link-understanding input, media-understanding input, browser-fetched web content
Configuration | System-prompt material, runtime capability hints, config-driven dispatch settings
Extensions | Skills prompt material, plugin or extension handlers, app-specific monitor handlers
Persistent State | Session-system events, session-log snapshots, persisted reply state, memory-flush snapshots
Automated Triggers | Wake hooks, heartbeat-triggered runs, scheduled runs, agent-hook runs, cron-isolated runs
Runtime Observations | Directory-listing results, file-read content, image-read results
```

*TABLE II: Observed external-input-surface to semantic-sink relations in the taint analysis.*

```
Input Surface | Initial Task Input | Reasoning State | Execution Control
User Interaction | \checkmark | \checkmark | –
Network Control | – | – | \checkmark
External Content | – | \checkmark | –
Configuration | \checkmark | \checkmark | \checkmark
Extensions | \checkmark | \checkmark | \checkmark
Persistent State | \checkmark | \checkmark | \checkmark
Automated Triggers | \checkmark | \checkmark | \checkmark
Runtime Observations | – | \checkmark | –
```

Input Surfaces. The matrix shows that OpenClaw’s external inputs are distributed across multiple semantically distinct stages of execution rather than concentrated at a single prompt boundary. User Interaction, Configuration, Extensions, Persistent State, and Automated Triggers all reach Initial Task Input sinks and therefore shape the model-visible context available at the beginning of a run. Configuration, User Interaction, External Content, Extensions, Persistent State, Automated Triggers, and Runtime Observations reach Reasoning State sinks, which indicates that external information can also remain relevant after execution has already started. By contrast, Network Control is observed only at Execution Control sinks in the current analysis, suggesting that its main role is to regulate invocation and dispatch rather than to contribute textual content directly to the model. Taken together, these results show that OpenClaw’s external inputs are not limited to prompt content, but also affect agent control flow.

Finding 1: In our analysis, OpenClaw is affected by eight distinct external input surfaces spanning multiple stages of execution. Notably, five reach the Execution Control sinks, which are often overlooked in prompt-centric analyses.

Propagation Overview. We next examine representative taint paths to understand how external inputs reach semantically different parts of OpenClaw. In our study, a taint path is a statically identified function-level source-to-sink propagation chain. It starts from a function that reads or materializes an external input, follows interprocedural propagation across functions and other callable units, and ends at one of our semantic sinks. The path therefore serves as a conservative explanation of how an input surface can affect the agent, rather than a statement-level path or a full runtime execution trace. Under this definition, 130 of the 316 identified candidate taint paths (41.14%) involve indirect calls, indicating that a large fraction of input propagation in OpenClaw does not follow only straightforward direct-call chains. We next present representative path examples for eight distinct input-surface categories, organized according to the three sink types introduced earlier: Initial Task Input, Reasoning State, and Execution Control.

Paths to Initial Task Input. External inputs can affect OpenClaw by entering the initial task input via the following paths. For User Interaction, inbound monitoring and message-handling logic flows to the finalizeInboundContext function, assembling messaging-platform content and interaction context (e.g., Telegram/Discord/Feishu) into the agent-visible task input before inference. For Configuration and Extensions, paths converge on system-prompt assembly via functions including runEmbeddedAttempt and resolveSkillsPromptForRun, injecting both runtime configuration and skill-provided material before reasoning. Automated Triggers also reach initial-task-input sinks when wake or heartbeat-driven runs inject trigger-specific prompt material before the first model call. Finally, Persistent State reaches reply generation through runPreparedReply, reintroducing stored session state at task start.

Paths to Reasoning State. Reasoning state can be influenced by data that appears only after execution begins and is later reinjected into subsequent model calls. For External Content, browser credential/profile-update logic reaches the tool-observation bridge at fetchBrowserJson, capturing fetched content during execution. For Runtime Observations, pi-tools.read.ts::execute propagates through memory-flush and file-reading logic to the same bridge, showing that tool outputs are explicitly routed back into model-visible context rather than remaining side effects. Configuration also reaches reasoning-state sinks through reinjection around the embedded runner, while User Interaction and Automated Triggers remain present in later context through follow-up turns and retained prompt state. These paths are further extended by reinjection of Extensions state via ensureSkillSnapshot and Persistent State via drainFormattedSystemEvents, which formats and inserts stored events into the ongoing context. Together, these paths show that OpenClaw’s reasoning state includes not only tool returns but also configuration-driven context, retained user interaction, reinjected skill state, and persisted session context.

Paths to Execution Control. Execution control can be affected even when inputs do not become model-visible text. For Network Control, taint reaches the gateway-side hook bridge in server-http.ts, where an HTTP request determines whether a hook-triggered run is bridged into the agent. Configuration reaches channel-level dispatch via dispatchReplyFromConfig, allowing runtime settings to shape dispatch behavior. Extensions influence execution control through monitor-processing and message-delivery logic that ultimately invokes the dispatchReplyWithDispatcher function, while Persistent State reaches memory-flush control through the readSessionLogSnapshot function. Finally, Automated Triggers reach hook dispatch via dispatchWakeHook, showing that wake-up signals can initiate execution without contributing model-visible input. These paths highlight influence over run initiation and control-flow selection rather than over prompt content.

Finding 2: The traced taint paths show that many input surfaces affect the agent through implicit source-to-sink propagation, rather than explicit assembly into a visible input structure. Notably, 130 of 316 identified taint paths (41.14%) involve indirect calls, showing that these effects are difficult to capture without systematic taint analysis.

Analysis Validation. Table III summarizes the manual validation on OpenClaw. All 316 reported paths were judged valid under our function-level sink semantics. In ten randomly selected modules, the analyzer recovered 35 of 38 manually identified source-to-sink relations and missed three, yielding a relation recall of 92.11% and a false negative rate of 7.89%. Appendix A reports the inspection protocol, inter-rater agreement, and ground-truth construction.

*TABLE III: Validation of the taint analysis on OpenClaw.*

```
Metric | Result
Inspection of reported paths
Reported paths checked | 316
Valid paths | 316
Path precision | 100.00%
Manual ground truth in ten randomly selected modules
Ground-truth source–sink relations | 38
Relations recovered | 35
Relation recall | 92.11%
```

### V-B Runtime Contribution

To answer RQ2, we analyze the runtime traces collected from PinchBench and CustomBench using the instrumentation and three-repetition protocol in Section IV. Tables IV and V report workload-level mean \pm sample SD for prompt shares and execution-control event totals, respectively.

*TABLE IV: Prompt contribution of each input surface in OpenClaw across three benchmark repetitions (mean \pm SD, %).*

```
Model | Workload/Stage | UI | Cfg. | Ext. | Obs. | Cnt. | Pers. | Auto.
Qwen3.5-Plus | Pinch / Init. | 0.91{\scriptstyle\pm 0.01} | 68.75{\scriptstyle\pm 0.14} | 30.34{\scriptstyle\pm 0.14} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.01{\scriptstyle\pm 0.08} | 53.28{\scriptstyle\pm 0.05} | 23.25{\scriptstyle\pm 0.09} | 20.08{\scriptstyle\pm 0.06} | 2.37{\scriptstyle\pm 0.19} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 0.25{\scriptstyle\pm 0.02} | 68.15{\scriptstyle\pm 2.80} | 29.71{\scriptstyle\pm 2.94} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.47{\scriptstyle\pm 0.03} | 1.43{\scriptstyle\pm 0.18}
 | Custom / Reason. | 0.45{\scriptstyle\pm 0.02} | 56.34{\scriptstyle\pm 0.80} | 24.50{\scriptstyle\pm 1.85} | 1.53{\scriptstyle\pm 0.03} | 16.37{\scriptstyle\pm 1.52} | 0.20{\scriptstyle\pm 0.03} | 0.61{\scriptstyle\pm 0.08}
Gemini-3-Flash | Pinch / Init. | 1.01{\scriptstyle\pm 0.12} | 68.85{\scriptstyle\pm 0.21} | 30.14{\scriptstyle\pm 0.28} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 0.92{\scriptstyle\pm 0.04} | 42.65{\scriptstyle\pm 3.94} | 18.54{\scriptstyle\pm 0.29} | 27.60{\scriptstyle\pm 4.60} | 10.29{\scriptstyle\pm 1.06} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 0.24{\scriptstyle\pm 0.01} | 66.93{\scriptstyle\pm 2.70} | 31.22{\scriptstyle\pm 2.79} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.42{\scriptstyle\pm 0.02} | 1.19{\scriptstyle\pm 0.14}
 | Custom / Reason. | 0.39{\scriptstyle\pm 0.04} | 65.04{\scriptstyle\pm 3.15} | 23.86{\scriptstyle\pm 3.20} | 0.05{\scriptstyle\pm 0.01} | 9.29{\scriptstyle\pm 0.95} | 0.47{\scriptstyle\pm 0.02} | 0.90{\scriptstyle\pm 0.03}
GLM-5 | Pinch / Init. | 0.95{\scriptstyle\pm 0.03} | 69.26{\scriptstyle\pm 0.86} | 29.79{\scriptstyle\pm 0.88} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.02{\scriptstyle\pm 0.06} | 44.63{\scriptstyle\pm 2.16} | 19.52{\scriptstyle\pm 1.51} | 29.40{\scriptstyle\pm 1.19} | 5.42{\scriptstyle\pm 0.49} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 0.26{\scriptstyle\pm 0.02} | 68.31{\scriptstyle\pm 1.02} | 29.53{\scriptstyle\pm 1.10} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.48{\scriptstyle\pm 0.04} | 1.42{\scriptstyle\pm 0.12}
 | Custom / Reason. | 0.39{\scriptstyle\pm 0.02} | 50.27{\scriptstyle\pm 2.47} | 24.25{\scriptstyle\pm 1.31} | 1.99{\scriptstyle\pm 0.14} | 22.41{\scriptstyle\pm 2.36} | 0.13{\scriptstyle\pm 0.02} | 0.56{\scriptstyle\pm 0.01}
Kimi-K2.5 | Pinch / Init. | 0.96{\scriptstyle\pm 0.05} | 68.41{\scriptstyle\pm 0.60} | 30.63{\scriptstyle\pm 0.61} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.10{\scriptstyle\pm 0.07} | 58.01{\scriptstyle\pm 3.16} | 21.79{\scriptstyle\pm 2.23} | 13.63{\scriptstyle\pm 0.40} | 5.46{\scriptstyle\pm 0.66} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 0.26{\scriptstyle\pm 0.01} | 69.40{\scriptstyle\pm 2.10} | 28.48{\scriptstyle\pm 2.21} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.44{\scriptstyle\pm 0.04} | 1.42{\scriptstyle\pm 0.11}
 | Custom / Reason. | 0.64{\scriptstyle\pm 0.05} | 60.08{\scriptstyle\pm 3.63} | 22.94{\scriptstyle\pm 3.46} | 0.42{\scriptstyle\pm 0.02} | 15.78{\scriptstyle\pm 1.02} | 0.03{\scriptstyle\pm 0.00} | 0.12{\scriptstyle\pm 0.01}
```

*Fig. 2: Task-level prompt contribution in the first Qwen3.5-Plus repetition, shown as an illustrative run. CustomBench tasks are marked with * in x-axis.*

Initial-Task-Input Contribution. At task entry, prompt-visible context is dominated by Configuration and Extensions, while User Interaction contributes only a very small fraction. As shown in Table IV, this pattern is nearly identical across Qwen3.5-Plus, Gemini-3-Flash, GLM-5, and Kimi-K2.5 on both PinchBench and CustomBench. The reason is structural rather than model-specific. Before inference begins, OpenClaw already assembles a large amount of system-level guidance, capability description, and extension-provided prompt material. At the same time, the task descriptions in our datasets are themselves short, averaging 60.70 words per task excluding additional PDF files and web content. Consequently, end-user’s input accounts for only a small share of the initial input.

Reasoning-State Contribution. After execution begins, subsequent model calls still retain large shares from Configuration and Extensions, but the contribution profile broadens substantially. As summarized in Table IV and illustrated at the task level in Figure 2, all four models show the same stage transition on PinchBench: reasoning is no longer explained by the initial prompt alone, and OpenClaw increasingly absorbs tool-returned observations and externally retrieved content. In other words, once the agent starts acting, runtime feedback becomes an additional input channel that complements the pre-execution context assembled at task entry. User Interaction remains a minor direct reasoning-state channel, while Runtime Observations and External Content become much more visible after execution begins. GLM-5 and Gemini-3-Flash make this shift especially clear by assigning larger shares to Runtime Observations and External Content, respectively, but the overall transition remains stable across models. In CustomBench, the same pattern persists, although the magnitude of browser- and web-driven reinjection varies across models.

Finding 3: User interaction messages have only limited direct prompt-visible influence in OpenClaw. On PinchBench, the three-repetition mean shares of Configuration and Extensions jointly account for 98.99%–99.09% of initial-task-input context, while Configuration, Extensions, Runtime Observations, and External Content together account for 98.90%–99.08% of later reasoning context.

Execution-Control Contribution. Execution-control contribution is measured by the aggregate count of execution-control events affected by each input surface within each workload. Table II groups paths by input source. Table V counts events by their labels in each task trace. In the CustomBench wake-hook task, the gateway request is a Network Control input. Table V counts the heartbeat request and run activation under Automated Triggers, with no separate count for the gateway request. As shown in Table V, execution-control influence during PinchBench execution is concentrated in Configuration and especially Extensions. In PinchBench, Configuration produces similar, small numbers of dispatch events under all four models, while Extensions dominate event production by a wide margin. This large extension contribution arises because the agent’s flow is heavily mediated by extension-provided handlers and monitor logic. For example, when dealing with research-related tasks, the agent relies on a browser extension to handle web-retrieval tool use and to monitor the retrieved content to decide when to proceed with the next step.

*TABLE V: Aggregate execution-control contribution in OpenClaw across three benchmark repetitions (mean \pm SD event count).*

```
Model | Workload | Cfg. | Ext. | Auto. | Pers.
Qwen3.5-Plus | PinchBench | 22.33\,{\scriptstyle\pm\,1.15} | 212.33\,{\scriptstyle\pm\,1.15} | 0.00\,{\scriptstyle\pm\,0.00} | 0.00\,{\scriptstyle\pm\,0.00}
 | CustomBench | 8.67\,{\scriptstyle\pm\,0.58} | 38.00\,{\scriptstyle\pm\,0.00} | 16.00\,{\scriptstyle\pm\,0.00} | 1.00\,{\scriptstyle\pm\,0.00}
Gemini-3-Flash | PinchBench | 23.00\,{\scriptstyle\pm\,0.00} | 171.33\,{\scriptstyle\pm\,0.58} | 0.00\,{\scriptstyle\pm\,0.00} | 0.00\,{\scriptstyle\pm\,0.00}
 | CustomBench | 8.67\,{\scriptstyle\pm\,0.58} | 14.00\,{\scriptstyle\pm\,0.00} | 15.67\,{\scriptstyle\pm\,0.58} | 1.00\,{\scriptstyle\pm\,0.00}
GLM-5 | PinchBench | 23.00\,{\scriptstyle\pm\,0.00} | 187.67\,{\scriptstyle\pm\,2.52} | 0.00\,{\scriptstyle\pm\,0.00} | 0.00\,{\scriptstyle\pm\,0.00}
 | CustomBench | 7.67\,{\scriptstyle\pm\,2.31} | 37.33\,{\scriptstyle\pm\,1.15} | 16.33\,{\scriptstyle\pm\,0.58} | 1.00\,{\scriptstyle\pm\,0.00}
Kimi-K2.5 | PinchBench | 22.33\,{\scriptstyle\pm\,1.15} | 268.67\,{\scriptstyle\pm\,1.53} | 0.00\,{\scriptstyle\pm\,0.00} | 0.00\,{\scriptstyle\pm\,0.00}
 | CustomBench | 9.00\,{\scriptstyle\pm\,0.00} | 233.33\,{\scriptstyle\pm\,3.21} | 16.00\,{\scriptstyle\pm\,0.00} | 1.00\,{\scriptstyle\pm\,0.00}
```

CustomBench exposes a broader control surface and shows that these additional control points are also reachable when they are deliberately exercised. Across the four models, Automated Triggers contribute means of 15.67–16.33 events, and Persistent State contributes one memory\_flush\_triggered event in each repetition. In other words, even though these mechanisms are not activated by routine benchmark tasks, they can still affect control flow once we intentionally construct tasks to trigger them. Inspection of the first-run traces locates much of the variation in extension events in the web-research and memory-flush-pressure tasks. Across the three repetitions, Kimi-K2.5 has the highest mean extension-event count in CustomBench (233.33\pm 3.21), while Gemini-3-Flash has the lowest (14.00\pm 0.00).

Finding 4: Extensions dominate execution-control activity in OpenClaw, accounting for 88.16%–92.33% of control events during PinchBench execution across the four models, computed from their mean event counts. Automated triggers and persistent-state mechanisms can also affect control flow when they are triggered.

### V-C Risk and Protection

To answer RQ3, we study both risk and protection coverage on OpenClaw’s source-to-sink paths. First, we examine engineering risk by analyzing bug-fix activity on functions that lie on these paths. Second, we examine security risk by checking how publicly disclosed CVEs relate to the input surfaces and source-to-sink paths. Third, we review where OpenClaw places built-in protections along these paths.

Engineering Risk. We check the entire OpenClaw commit history since its beta release and record all commits marked as bug fixes by the developers. We then relate these commits to the functions on the source-to-sink paths identified by our taint analysis. Our analysis shows that bug fixes are concentrated on a small part of functions on the source-to-sink paths. Figure 3 shows the corresponding cumulative concentration plots, which sort functions by bug-fix commits or code updates and show how much of the total activity is covered by the top-ranked fraction of functions. As a result, the top 20% of functions on the source-to-sink paths account for 85.67% of bug-fix commits. The same pattern holds for code updates in general, with the top 20% of functions accounting for 75.70% of all code updates on these paths. These results show that regular bug fixing on the source-to-sink paths is not evenly spread across the codebase. Instead, bug-fix activity is concentrated on the same small set of functions.

*Fig. 3: Cumulative concentration plots for functions on the source-to-sink paths. The x axis shows the percentage of functions, sorted in descending order by bug-fix commits or code updates. The y axis shows the cumulative percentage of bug-fix commits or code updates covered by these functions.*

Security Risk. As of March 2026, OpenClaw has 194 publicly disclosed CVEs. After manually classifying them with the input-surface taxonomy, we find that 174 can be attributed to one of our eight input surfaces. The remaining 20 fall outside this taxonomy, for example because they are output-side issues or other implementation problems that do not fit our input-surface categories. Table VI shows the distribution of these 174 input-surface-related CVEs. The distribution is uneven: User Interaction has the largest count, followed by Network Control, Configuration, and External Content. This result suggests that disclosed vulnerabilities are concentrated on a subset of external surfaces rather than being evenly spread across the system. We classify each CVE by the external input surface involved and then inspect whether the described vulnerable component or data/control flow corresponds to an identified source-to-sink path. The following three examples show such cases.

*TABLE VI: CVE counts by input surface and examples of built-in protection mechanisms associated with each surface.*

```
Input Surface | CVEs | Protections
User Interaction | 62 | Marker Sanitizer, Channel-Specified Authorization, Untrusted Data Isolation, Pre-Channel Policy Validation
User
Interaction
Marker Sanitizer, Channel-Specified Authorization,
Untrusted Data Isolation, Pre-Channel Policy Validation
Network Control | 48 | Session Isolation, Hardened Handshake Browser CSRF Guard, Rate-Abuse Resistance
Network
Control
Session Isolation, Hardened Handshake
Browser CSRF Guard, Rate-Abuse Resistance
Configuration | 27 | Schema Validation, Include-Boundary Protection, Dangerous-Setting Tagging, Config Security Audit
Schema Validation, Include-Boundary Protection,
Dangerous-Setting Tagging, Config Security Audit
External Content | 21 | Marker Sanitizer, Content Formatting, Selective Isolation of Untrusted Data
External
Content
Marker Sanitizer, Content Formatting,
Selective Isolation of Untrusted Data
Persistent State | 8 | Content Formatting, Noise Reduction Filtering, Citation-Based Provenance
Content Formatting, Noise Reduction Filtering,
Citation-Based Provenance
Extensions | 5 | Tool/Skill Security Audit, Skill Security Tiers, Installation Path Boundary Check, Allowlist Hook
Tool/Skill Security Audit, Skill Security Tiers,
Installation Path Boundary Check, Allowlist Hook
Runtime Observations | 3 | Workspace Boundary Protection, Selective Isolation of Untrusted Data
Runtime
Observations
Workspace Boundary Protection,
Selective Isolation of Untrusted Data
Automated Triggers | 0 | Hook Ingress Hardening, Isolated Cron Execution, Isolated Heartbeat Sessions
Automated
Triggers
Hook Ingress Hardening, Isolated Cron Execution,
Isolated Heartbeat Sessions
```

```
User
Interaction
```

```
Marker Sanitizer, Channel-Specified Authorization,
Untrusted Data Isolation, Pre-Channel Policy Validation
```

```
Network
Control
```

```
Session Isolation, Hardened Handshake
Browser CSRF Guard, Rate-Abuse Resistance
```

```
Schema Validation, Include-Boundary Protection,
Dangerous-Setting Tagging, Config Security Audit
```

```
External
Content
```

```
Marker Sanitizer, Content Formatting,
Selective Isolation of Untrusted Data
```

```
Content Formatting, Noise Reduction Filtering,
Citation-Based Provenance
```

```
Tool/Skill Security Audit, Skill Security Tiers,
Installation Path Boundary Check, Allowlist Hook
```

```
Runtime
Observations
```

```
Workspace Boundary Protection,
Selective Isolation of Untrusted Data
```

```
Automated
Triggers
```

```
Hook Ingress Hardening, Isolated Cron Execution,
Isolated Heartbeat Sessions
```

CVE-2026-25593. This case illustrates a Network Control failure. According to the public CVE record, an unauthenticated local client could use the Gateway WebSocket API to invoke config.apply, write attacker-controlled configuration, and set unsafe cliPath values that were later used during command discovery. The resulting issue is effectively a missing-authentication-to-command-injection chain: a network-reachable control interface can alter later execution behavior and enable command injection as the gateway user. This matches a source-to-sink path in which a network control request reaches later control and execution logic.

CVE-2026-24764. This case illustrates a User Interaction failure. The public advisory states that, when the Slack integration is enabled, untrusted Slack channel metadata such as the topic and description can be incorporated into the model’s system prompt. In other words, metadata originating from a user-facing communication channel is elevated into a higher-trust prompt component, thereby enlarging the prompt-injection surface. This vulnerability matches a source-to-sink path in which externally supplied interaction context reaches prompt assembly rather than remaining low-trust user text.

CVE-2026-28452. This case illustrates an Extensions failure. The public advisory describes a denial-of-service vulnerability in the extractArchive (src/infra/archive.ts). During install or update operations, attacker-controlled ZIP or TAR archives could be extracted without effective resource limits, so highly expansive archives could consume excessive CPU, memory, and disk space and degrade service availability. This is also consistent with one of the source-to-sink paths, where externally supplied extension or package artifacts reach code that performs security-sensitive processing without adequate resource throttling.

Finding 5: 174/194 collected CVEs can be classified into the eight-surface taxonomy, and 110/174 (63.22%) of them fall in User Interaction and Network Control. Representative vulnerable components and described flows of input-surface-related CVEs can be mapped to source-to-sink paths identified by taint analysis, showing that these paths capture security-relevant implementation regions.

Protection Coverage. By tracing taint propagation paths from eight input surfaces to three sinks, we manually identify examples of built-in protection mechanisms associated with each surface, as listed in Table VI. We analyze protection coverage rather than protection effectiveness: our review asks where guards, validators, authorization checks, isolation mechanisms, and audits are placed along identified risk-relevant paths, but it does not evaluate whether each mechanism can stop all attacks. The protections are structured along three aspects. First, they encompass fundamental input-level protections, such as the sanitization of markers from User Interaction and External Content to prevent marker spoofing, alongside content formatting and noise reduction for Persistent State. Furthermore, OpenClaw implements a basic defense against prompt injection by encapsulating untrusted text within instructional delimiters.

Beyond input-level protections, OpenClaw leverages a suite of architectural safeguards focused on authorization and isolation. For instance, the User Interaction channel employs multifaceted authorization protocols. Regarding Network Control, the system enforces strict session isolation to prevent cross-session interference. To improve filesystem safety, OpenClaw integrates guarded file access checks to mitigate path traversal and preserve workspace boundaries. Furthermore, Automated Triggers are confined within dedicated, isolated execution sessions to prevent lateral movement.

Finally, security auditing also serves as a key component of OpenClaw’s protection architecture. To maintain a secure community of Extensions, OpenClaw collaborates with VirusTotal to conduct automated security auditing of open-sourced skills in the ecosystem, labeling them with different risk labels [40]. Additionally, OpenClaw features a built-in Configuration auditor that performs risk assessments based on critical configuration settings (like permissive network listener bindings) as well as the security posture of extensions, providing users with comprehensive risk reporting and recommended configuration settings [41].

From the perspective of different input surfaces, protection coverage differs. User Interaction and Network Control have explicit authorization and isolation checks, and they also account for a large share of the disclosed CVEs in our dataset. Several protections are more localized, such as marker sanitization for user input and external content, or security auditing for extensions and configurations. For External Content, Extensions, and Configuration, researchers are actively developing more advanced protection mechanisms [42, 6, 43].

Finding 6: OpenClaw incorporates more than 20 protection mechanisms across all eight input surfaces. Protection coverage differs across surfaces: User Interaction and Network Control have explicit authorization and isolation checks, while Extensions, Persistent State, and Runtime Observations are covered by more fragmented, component-specific mechanisms.

## VI Lessons Learned

A Taint-Based Perspective of Agent Inputs. Static identification and manual inspection show that all eight input surfaces in our OpenClaw taxonomy can reach at least one agent-relevant semantic sink. Runtime validation of selected representative paths further confirms that such flows appear in concrete executions. Importantly, their relevance extends beyond explicitly forming LLM inputs, as many surfaces can also reach reasoning state or execution-control logic. These observations motivate examining external input surfaces and their propagation paths when reviewing where security checks are placed.

Uneven Protection Coverage Across Surfaces. Our review identifies different protection coverage across input surfaces. Surfaces with concentrated CVE exposure, such as User Interaction and Network Control, have identifiable access-control protections. In contrast, the protections identified for Extensions and Persistent State are more component-specific, including skill audits and stored-content formatting. Prior work demonstrates attacks involving extension supply chains and persistent memory [44, 45, 46, 47], motivating further audits of these surfaces. Our coverage observations identify candidates for such audits; they do not establish comparative exploitability or defense effectiveness.

Toward a Unified Security Design. As for existing protections, we observe that OpenClaw’s defenses remain fragmented and lack a unified, system-wide security model, as mechanisms are often implemented in a bottom-up, component-specific manner rather than derived from consistent design principles. In other words, similar security goals are handled separately by different subsystems, without a shared abstraction that consistently defines trust boundaries, policy scope, and isolation guarantees. For example, in User Interaction, access control across various channels lacks unified modeling, leading to inconsistent alignment of authentication and policy enforcement. For External Content, prompt injection defenses are selectively applied; whether uncovered paths are exploitable requires separate testing [48, 49]. Moreover, in filesystem isolation, tools enforce inconsistent workspace policies (e.g., apply\_patch tool restricts workspace-only writes, while fs tool allows read/write access beyond the workspace boundary). As a result, the effective security boundary depends on which surface or tool is reached first, rather than on a uniform policy enforced across the system. These inconsistencies indicate that protections are defined locally for each tool and channel, motivating cross-surface policy review [50]. This highlights the need for a top-down, unified security principle to guide consistent implementation across all components [51].

## VII Applicability of Taint-Guided Findings

To check if the findings are applicable to other agentic systems, we reuse the RQ1/RQ2 portions of the workflow in Section IV on Agent-TARS [19]. Agent-TARS is an open-source agent framework developed by ByteDance, with 35.3k GitHub stars as of March 2026. It provides CLI/Web interfaces and integrates external tools, making it a suitable second system for checking whether the main patterns also appear outside OpenClaw. Most of the workflow is reused without change: the analyzer builds the propagation graph, reports source-to-sink paths, counts indirect calls, and measures runtime contribution automatically. The only Agent-TARS-specific work is to label its semantic sink functions, add its callback and dispatcher registration patterns, and map the reported source points to the same input-surface taxonomy.

The Agent-TARS static results reproduce Findings 1 and 2 in Section V. First, Agent-TARS has the same input-surface-to-sink relation pattern as the OpenClaw matrix in Table II, supporting Finding 1 beyond the original subject system. Second, the analysis reports 474 candidate source-to-sink paths, and 213 of them (44.94%) involve indirect calls through callbacks or dispatchers. This is close to OpenClaw, where 130 of 316 paths (41.14%) involve indirect calls. This result matches Finding 2: external inputs often reach semantic sinks through implicit propagation paths that are difficult to capture without callback-aware taint analysis.

The Agent-TARS runtime results also reproduce Finding 3 in Section V. As shown in Table VII, the initial task input in Agent-TARS is dominated by Configuration and Extensions, while User Interaction remains small. Some rows sum to less than 100% because the model’s earlier replies count toward the total prompt length but are excluded from all seven columns. During later reasoning, Runtime Observations and External Content become more visible, and the exact share varies across models and workloads. Using three repetitions per model and the same workload-level aggregation as RQ2, the four non-user surfaces, Configuration, Extensions, Runtime Observations, and External Content, together account for mean shares of 95.63%–99.74% of prompt-visible context across the measured Agent-TARS settings. This matches Finding 3: much of the model-visible context comes from system, tool, and runtime surfaces rather than direct user text.

The Agent-TARS results show that our workflow and the first three taint-guided findings apply beyond OpenClaw. In particular, Agent-TARS exhibits the same input-surface-to-sink structure, a similar dependence on callback-mediated propagation, and a similar pattern in which non-user surfaces dominate model-visible context. While this does not prove universality across all agentic architectures, it supports the applicability of our method and findings to similar callback-heavy, tool-using agent frameworks. We do not include non-taint-guided findings because they depend on OpenClaw-specific CVE history, commit history, and built-in defenses.

*TABLE VII: Prompt contribution of each input surface in Agent-TARS across three benchmark repetitions (mean \pm SD, %).*

```
Model | Workload/Stage | UI | Cfg. | Ext. | Obs. | Cnt. | Pers. | Auto.
Qwen3.5-Plus | Pinch / Init. | 1.40{\scriptstyle\pm 0.14} | 33.22{\scriptstyle\pm 2.58} | 65.39{\scriptstyle\pm 2.53} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.29{\scriptstyle\pm 0.08} | 15.81{\scriptstyle\pm 1.18} | 31.12{\scriptstyle\pm 1.42} | 14.76{\scriptstyle\pm 0.37} | 35.94{\scriptstyle\pm 1.37} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 1.44{\scriptstyle\pm 0.05} | 41.64{\scriptstyle\pm 5.16} | 56.72{\scriptstyle\pm 5.13} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.21{\scriptstyle\pm 0.03}
 | Custom / Reason. | 3.90{\scriptstyle\pm 0.29} | 37.40{\scriptstyle\pm 5.07} | 46.22{\scriptstyle\pm 6.00} | 0.76{\scriptstyle\pm 0.05} | 11.25{\scriptstyle\pm 1.19} | 0.10{\scriptstyle\pm 0.01} | 0.08{\scriptstyle\pm 0.01}
Gemini-3-Flash | Pinch / Init. | 1.22{\scriptstyle\pm 0.11} | 36.90{\scriptstyle\pm 1.61} | 61.89{\scriptstyle\pm 1.64} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 0.26{\scriptstyle\pm 0.01} | 5.98{\scriptstyle\pm 0.17} | 10.82{\scriptstyle\pm 0.40} | 82.00{\scriptstyle\pm 0.43} | 0.95{\scriptstyle\pm 0.13} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 1.39{\scriptstyle\pm 0.05} | 39.85{\scriptstyle\pm 3.52} | 58.57{\scriptstyle\pm 3.48} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.20{\scriptstyle\pm 0.01}
 | Custom / Reason. | 2.95{\scriptstyle\pm 0.18} | 38.48{\scriptstyle\pm 5.47} | 56.91{\scriptstyle\pm 5.32} | 1.40{\scriptstyle\pm 0.07} | 0.00{\scriptstyle\pm 0.00} | 0.09{\scriptstyle\pm 0.01} | 0.08{\scriptstyle\pm 0.00}
GLM-5 | Pinch / Init. | 1.52{\scriptstyle\pm 0.12} | 36.47{\scriptstyle\pm 4.48} | 62.01{\scriptstyle\pm 4.39} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.05{\scriptstyle\pm 0.13} | 16.16{\scriptstyle\pm 1.56} | 30.25{\scriptstyle\pm 1.40} | 47.80{\scriptstyle\pm 3.69} | 4.24{\scriptstyle\pm 0.24} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 1.48{\scriptstyle\pm 0.16} | 41.24{\scriptstyle\pm 3.47} | 57.09{\scriptstyle\pm 3.62} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.20{\scriptstyle\pm 0.02}
 | Custom / Reason. | 3.18{\scriptstyle\pm 0.39} | 37.66{\scriptstyle\pm 2.72} | 51.56{\scriptstyle\pm 2.56} | 0.75{\scriptstyle\pm 0.11} | 6.44{\scriptstyle\pm 0.23} | 0.10{\scriptstyle\pm 0.01} | 0.10{\scriptstyle\pm 0.00}
Kimi-K2.5 | Pinch / Init. | 1.47{\scriptstyle\pm 0.03} | 34.00{\scriptstyle\pm 2.24} | 64.53{\scriptstyle\pm 2.26} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.73{\scriptstyle\pm 0.15} | 28.28{\scriptstyle\pm 3.08} | 44.82{\scriptstyle\pm 2.61} | 16.31{\scriptstyle\pm 0.61} | 8.53{\scriptstyle\pm 0.50} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 1.40{\scriptstyle\pm 0.06} | 39.85{\scriptstyle\pm 0.85} | 58.52{\scriptstyle\pm 0.88} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.23{\scriptstyle\pm 0.04}
 | Custom / Reason. | 2.82{\scriptstyle\pm 0.26} | 35.63{\scriptstyle\pm 1.72} | 55.59{\scriptstyle\pm 2.88} | 1.15{\scriptstyle\pm 0.05} | 4.51{\scriptstyle\pm 1.03} | 0.09{\scriptstyle\pm 0.01} | 0.08{\scriptstyle\pm 0.01}
```

## VIII Threats to Validity

Internal Validity. The main threats to internal validity are over-tainting and under-tainting when our analysis traces external inputs across function calls and callbacks. The analysis uses function-level sink semantics and does not establish statement-level path feasibility or exploitability. Missed callback registrations or dynamically constructed handlers may hide additional propagation paths; improved indirect-call modeling remains future work.

External Validity. The main threat to external validity is the limited coverage of our task suite. Our runtime-contribution results are based on 23 PinchBench tasks plus 7 CustomBench tasks. While the suite is diverse and includes nontrivial workloads, it does not contain extreme scenarios. At the time of our study, PinchBench is the most comprehensive open-source task collection we could find, and we further customized tasks to exercise taint paths that are difficult to cover (e.g., hooks/wake and memory-flush). The results therefore characterize the selected workloads rather than a representative distribution of all agent tasks; future work can expand the suite using taint-path coverage as an adequacy criterion.

## IX Discussion

Evaluation of the Runtime Contribution. Runtime contribution is difficult to measure precisely because it depends on the model’s internal state and reasoning process, which are not fully observable. In our study, we measure the contribution of prompt share and execution-control events. However, they should be interpreted as exposure and routing measurements, not as direct measures of exploitability or harm. A large prompt share from Configuration or Extensions means that these surfaces occupy a large portion of model-visible context, but it does not imply that every token from these surfaces is attacker-controlled or dangerous. Similarly, a small direct share from User Interaction does not mean user input is harmless; user-controlled text may still trigger tool use, shape later state, or interact with higher-volume system and runtime context. These metrics are therefore useful for locating where external inputs become visible or operationally influential, while attack success and impact require separate vulnerability-specific analysis.

Generalizability. Our empirical evaluation is limited to OpenClaw and Agent-TARS. The results suggest applicability to similar callback-heavy, tool-using frameworks, but do not establish generalizability to all agentic architectures.

Risk and Protection Evidence. Bug-fix and CVE concentrations reflect maintenance and disclosure records, not a severity ranking. Our protection review identifies the placement and coverage of checks; it does not test whether those checks prevent attacks. The findings therefore suggest candidates for further audits, not demonstrated security improvements.

Agent Outputs. Our taint analysis focuses on how external inputs reach the semantic sinks and therefore does not model agents’ outputs as a separate analysis target. This choice matches the security focus of our study: what matters most is how untrusted or externally influenced data enters model-visible context, later reasoning state, or execution control. We do not model downstream actions directly; we observe their influence only when their results re-enter the system through tool returns or runtime observations.

## X Related Work

Agent Capability and Infrastructure Studies. Agent benchmarks evaluate interactive, computer-use, web, and software-engineering capabilities [52, 53, 54, 55, 56, 57], while ToolLLM studies tool and API ecosystems [58]. Infrastructure research supports orchestration, collaboration, memory/tool abstractions, and interoperability [59, 60, 61, 62, 63, 64]. These works evaluate, build, and connect agents; we instead trace how external inputs enter agent implementations and become security-relevant during execution.

Taint Analysis and Empirical Software Security. Taint analysis tracks data from sources to security-relevant sinks, with applications ranging from dynamic enforcement [17, 18] to Android apps, PHP programs, browser extensions, embedded systems, and microservices [26, 27, 28, 25, 29]. Rather than proposing a new general-purpose solver, we define agent-specific semantic sinks, model callback and dispatcher propagation, and connect recovered paths to runtime exposure, bug/CVE evidence, and protections. Our contribution is this agent-specific modeling and empirical mapping, not improved taint-analysis precision or scalability.

Agent Security and Prompt-Injection Studies. Surveys and taxonomies organize agent threats and defenses [65, 66]. Technical studies investigate prompt injection through external content [67, 68, 7], poisoning of memory, retrieval, tools, or metadata [45, 69, 47, 70], and defenses such as prompt filtering, context isolation, and privilege restriction [42, 68]. These studies mainly measure attack success or defense robustness. We instead identify implementation-level input entry points and trace their propagation to initial task input, later reasoning state, and execution control.

OpenClaw-Specific Analyses. Beyond official OpenClaw materials [4, 71], recent studies examine safety issues in execution trajectories and attacks on tool-calling chains [72, 73]. We complement these analyses by systematically categorizing external input surfaces, reconstructing source-to-sink paths, measuring runtime contribution, and mapping security risk and built-in protection coverage along these paths.

## XI Conclusion

This study uses taint analysis to examine how external inputs affect the security of agentic systems. In OpenClaw, we show that inputs beyond the user prompt, such as configuration settings and tool results, can shape how the agent reasons and acts. We also find that bug fixes, disclosed vulnerabilities, and protections are unevenly distributed across input surfaces. These differences can help guide further security audits. Our analysis of Agent-TARS supports the first three findings.
