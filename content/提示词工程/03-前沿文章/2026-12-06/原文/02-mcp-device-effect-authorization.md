# 原文存档｜Uncovering Device-Effect Authorization Inconsistencies in MCP-Based IoT Systems

> 来源：arXiv 2612.05686（Shandong University 等）　｜　日期：2026-12-03（arXiv 提交）
> 原文链接：https://arxiv.org/abs/2612.05686
> 说明：本文件为原文存档（arXiv HTML 清洗），供与中文译文对照。

---

###### Abstract

The Model Context Protocol (MCP) enables large language model (LLM) agents to interact with Internet of Things (IoT) devices through standardized tools. However, authorizing tool invocations does not necessarily authorize their resulting device effects. Discrepancies in execution paths, operation semantics, and authorization states may produce unauthorized effects, a problem we term device-effect authorization inconsistency. We present MICE, an automated detection framework that recovers tool-to-device execution paths, constructs policy-driven stateful test scenarios, and independently validates observed device effects against authorization policies. Evaluated on 98 benchmark specimens spanning eight authorization issue families, MICE detects all 48 constructed defects without false positives. We further investigate 1,616 candidate GitHub repositories, successfully process 1,524, identify 349 potentially vulnerable repositories, and conduct case studies of real-world BLE and MQTT implementations. Our MQTT experiments reveal that device data may remain accessible beyond requested collection windows and retained commands may reach subsequently connected devices.

###### Index Terms:
Model Context Protocol, LLM agents, Internet of Things, authorization, security analysis

### I Introduction

Large language model (LLM) agents are rapidly evolving from information-processing systems into autonomous systems capable of interacting with the physical world. The emergence of the Model Context Protocol (MCP) [1] further accelerates this transition by providing a standardized interface through which agents discover and invoke external tools. Recent studies have begun to characterize the resulting ecosystem and its security boundaries [2, 3, 4]. By integrating heterogeneous device interfaces, such as Home Assistant, MQTT, Bluetooth Low Energy (BLE), and Modbus, MCP servers enable agents to perform a wide range of Internet of Things (IoT) operations, from monitoring environmental conditions and controlling household appliances to configuring industrial equipment. While this integration substantially extends the capabilities of LLM agents, it also introduces security risks whose consequences extend beyond the digital domain to physical environments.

A fundamental security requirement in MCP-based IoT systems is that agents should operate devices only within their granted authorization boundaries. Existing authorization mechanisms can restrict access to MCP servers, individual tools, or invocation arguments [5, 6]. However, these mechanisms operate at different abstraction layers from the underlying device operations. An MCP tool may encapsulate multiple device functionalities, resolve device targets dynamically, or establish persistent interactions through external communication infrastructures. Consequently, authorizing an MCP tool invocation does not necessarily authorize all device effects induced by its execution. This distinction is particularly important in IoT systems, where an apparently legitimate tool invocation may result in sensitive data exposure, unauthorized device modification, or unintended physical operations.

Consider an agent authorized to control the power state of a smart lamp and preview its configurations within a limited period. Although a dedicated lighting tool may correctly enforce these restrictions, an alternative generic control tool may access the same underlying device functionality without equivalent authorization checks. Furthermore, an operation advertised as a configuration preview may actually modify device states, while a permitted invocation may register a scheduled operation that executes after the agent’s authorization expires. In each case, the invocation may be permitted at the MCP layer, yet its underlying device effects exceed the granted authorization [7, 8, 9].

We refer to this security problem as device-effect authorization inconsistency, which manifests in three forms: (1) Device Scope Inconsistency, where alternative execution paths or dynamic resource resolution expose devices or resources beyond the authorized scope; (2) Operation Semantics Inconsistency, where the actual device effects exceed the permitted operation semantics; and (3) Authorization Lifetime Inconsistency, where device interactions persist beyond their authorized lifetimes. These inconsistencies reveal a fundamental mismatch between the abstraction at which authorization decisions are made and the abstraction at which their security consequences materialize.

Automatically detecting such inconsistencies is challenging for three reasons. First, heterogeneous MCP tools may expose the same device functionality through different execution paths, making isolated tool-level analysis insufficient to identify inconsistent authorization enforcement [10, 11]. Second, authorization violations may depend on runtime state transitions, such as permission revocation, expiration, or changes in device group membership, rather than individual invocation arguments alone. Third, tool descriptions and execution responses do not necessarily reflect actual device effects. For instance, a tool may report an execution failure after issuing a device command, while an MQTT publication may represent either information exchange or physical actuation depending on its application semantics. Therefore, detecting authorization violations requires analyzing execution paths, exercising policy-relevant states, and independently validating underlying device effects. Related IoT systems use runtime policy enforcement and physical-interaction discovery to connect executions with device behavior [12, 13].

To address these challenges, we present MICE, an automated framework for detecting device-effect authorization inconsistencies in MCP-based IoT systems. The key insight of MICE is to connect tool-level execution paths with device-level effects through a shared authorization policy. Specifically, MICE consists of three components. EffectGraph recovers execution paths from MCP tool entry points to underlying device operations and identifies authorization-related checks along these paths. ScenarioForge translates authorization constraints into stateful test scenarios, exercising alternative execution paths and policy-relevant state transitions. Finally, EffectOracle independently observes backend operations, normalizes heterogeneous device events into semantic effects, and determines whether these effects violate the applicable authorization policy. By combining static analysis with stateful execution and independent effect validation, MICE distinguishes actual authorization violations from potential weaknesses inferred solely from source code.

We evaluate MICE on a controlled benchmark of 98 MCP server specimens covering eight authorization-related issue families. MICE successfully detects all 48 constructed authorization defects without false positives, achieving 100% precision and recall on the benchmark. In contrast, static-only analysis achieves a precision of 48.5% and a recall of 66.7%. Removing lifecycle exploration and group-membership transitions reduces detection recall to 62.5% and 87.5%, respectively, demonstrating the importance of exercising authorization-sensitive execution states.

To understand the prevalence of this problem in the wild, we further investigate 1,616 candidate GitHub repositories associated with MCP-based IoT functionalities, of which 1,524 are successfully processed. Our ecosystem analysis identifies 349 potentially vulnerable repositories (22.90%) spanning 331 repository owners and multiple device interfaces. Among these repositories, 262 exhibit device scope inconsistency candidates, 11 exhibit operation semantics inconsistency candidates, and 182 exhibit authorization lifetime inconsistency candidates. Our case studies of real-world MCP servers further reveal inconsistent protection across BLE attribute interfaces, potential operation privilege escalation through generic Home Assistant service dispatch, and persistent data access and command delivery in MQTT-based systems. These findings highlight that tool-level authorization alone is insufficient to characterize the security of MCP-based device interactions.

In summary, this paper makes the following contributions:
- •

Security Problem. We identify and characterize device-effect authorization inconsistency, a cross-layer security problem in MCP-based IoT systems. We systematically investigate its three manifestations involving device scope, operation semantics, and authorization lifetime.
- •

Detection Framework. We develop MICE, an automated framework that combines effect-oriented static analysis, authorization-driven stateful testing, and independent device-effect validation to detect cross-layer authorization violations.
- •

Evaluation and Ecosystem Study. We evaluate MICE on 98 benchmark specimens and conduct a large-scale analysis of 1,616 candidate repositories, identifying 349 potentially vulnerable repositories. We further investigate representative real-world MCP servers to characterize the security implications of authorization inconsistencies for device integrity, data confidentiality, and persistent device control.

### II Background

#### II-AMCP-Based Device Control

The Model Context Protocol (MCP) provides a standardized interface through which LLM-based agents interact with external systems [1]. An MCP server exposes a collection of tools, each associated with a name, a description, and an input schema. These tools extend the capabilities of LLM-based agents beyond information processing to interactions with physical environments. As illustrated in Figure 1, MCP-based device control involves three major stages.
- •

Tool discovery and invocation. Given a user task, the agent discovers available tools through the MCP client, interprets their descriptions and input schemas, and selects appropriate tools with corresponding invocation arguments.
- •

Device operation. Upon receiving a tool invocation, the MCP server dispatches the request to the corresponding tool handler, which translates it into operations supported by underlying device interfaces. Representative interfaces include Home Assistant APIs, MQTT brokers, and Bluetooth Low Energy (BLE) GATT services.
- •

Device effects and feedback. These operations interact with physical devices, resulting in effects such as retrieving device states, changing actuator states, modifying configurations, or establishing persistent monitoring. Execution results and available device telemetry can be returned to the agent to support subsequent decisions.

> Fig. 1: Overview of MCP-based device control, illustrating the interactions among LLM agents, MCP servers, underlying device interfaces, and physical devices.

#### II-BDevice Interfaces and Operation Semantics

Device interfaces differ in how they identify devices, represent functionalities, and specify operations. We introduce six representative interfaces used in smart-home and industrial IoT systems: (i) Home Assistant (HA) represents heterogeneous device functionalities through entities, each identified by an entity ID (e.g., light.kitchen). Applications interact with these entities through state queries, service calls, and event subscriptions [14, 15]. (ii) MQTT adopts a publish–subscribe communication model in which clients exchange messages through application-defined topics. Device operations are determined by the message topic, payload, and application-specific processing logic [16]. (iii) Bluetooth Low Energy (BLE) exposes device functionalities through GATT services, characteristics, and descriptors, supporting attribute reads, writes, notifications, and indications [17]. (iv) Zigbee organizes device functionalities into endpoints and clusters. Applications interact with devices through cluster-specific commands, attribute reads and writes, and attribute reporting [18]. (v) Modbus represents device data through addressable coils and registers. Clients use function codes to read measurements, modify register values, and control industrial equipment [19]. (vi) OPC UA represents device functionalities as nodes within an address space. Clients access these nodes through attribute reads and writes, method calls, and subscriptions to monitored items [20, 21].

As summarized in Table I, these interfaces differ substantially in resource representation and operation mechanisms, yet can produce similar device-level consequences. We refer to such application-level consequences as device effects, including information retrieval, actuator control, configuration changes, and continuous monitoring. The semantics of these effects depend on both the underlying operation and its application context.

> TABLE I: Comparison of representative device interfaces.

| Feature | HA | MQTT | BLE | ZB | MB | UA |
| Resource Representation |
| Entity ID | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ |
| Topic | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| GATT attribute | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Endpoint/cluster | ✗ | ✗ | ✗ | ✓ | ✗ | ✗ |
| Coil/register | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ |
| Node ID | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ |
| Operation Mechanism |
| State query | ✓ | ✓ | ✓ | ✓ | ✓ |
| Action/method call | ✓ | ✗ | ✗ | ✓ | ✗ | ✓ |
| Broker pub/sub | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Attribute/register R/W | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ |
| Event-driven updates | ✓ | ✓ | ✓ | ✓ | ✗ | ✓ |
| Device Effects |
| Information retrieval | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Actuator control | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Configuration change | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Continuous monitoring | ✓ | ✓ | ✓ | ✓ | ✓ |

✓: Supported; ✗: Not natively supported; : Application-dependent. HA: Home Assistant; ZB: Zigbee; MB: Modbus; UA: OPC UA (client/server). Device effects depend on the exposed functionalities.

#### II-CAccess Control in MCP-Based Device Control

MCP-based device control involves multiple software components and device interfaces, across which authorization may be specified and enforced at different levels.
- •

Task-level authorization. Users or deployment policies may specify the scope of an agent’s permitted activities, including accessible devices, allowed operations, and contextual conditions. Such restrictions may be expressed through natural-language instructions or explicit policies. The former communicate user intent, whereas the latter can provide enforceable authorization rules when supported by the system.
- •

Tool-level authorization. MCP provides an authorization framework for HTTP-based transports, allowing clients to access protected MCP servers on behalf of resource owners. At the application level, MCP servers may further restrict access to individual tools or their invocation arguments through permission checks, resource allowlists, and argument validation. The granularity of these restrictions depends on the server implementation.
- •

Device-level authorization. Underlying device interfaces may enforce access restrictions according to their respective security mechanisms. For example, MQTT brokers can restrict publication and subscription to specific topics, while BLE devices can impose access and security requirements on individual GATT attributes. MCP servers interact with these interfaces using the credentials and permissions associated with their underlying connections.

Authorization policies may also incorporate contextual and temporal conditions, such as user identity, device group membership, and permission expiration. These conditions determine the scope and validity of granted permissions during system operation.

### III Motivation and Challenges

#### III-AMotivating Example and Objectives

MCP provides agents with a uniform interface for accessing heterogeneous device functionalities. However, the authorization of a tool invocation and the execution of its underlying device operations occur at different layers. Restricting access to MCP tools does not necessarily constrain the device effects induced by their execution. Consider an illustrative smart home scenario in Figure 2, where an agent is authorized to control the power state of lamp A and preview its configurations until time $T$. The authorization policy prohibits access to other devices, actual configuration changes, and the creation of scheduled operations. The MCP server exposes two tools: a dedicated lighting tool, set_power, and a generic device-control tool, control. Both tools perform invocation-level authorization through admit(), which checks tool accessibility and session validity. However, only the dedicated tool invokes check_effect() to validate the requested device operation against the applicable policy. The generic tool translates its input arguments into different backend operations without equivalent checks. As highlighted in Figure 2, we illustrate three forms of authorization inconsistency:
- •

Device Scope Inconsistency. The dedicated tool validates the target device before invoking ha.set_power(). However, the generic tool reaches the same backend functionality without checking the authorized device scope. Consequently, an invocation targeting lamp B can pass the invocation-level check and issue a command to an unauthorized device. The authorization restriction enforced by one tool is therefore not preserved across alternative execution paths.
- •

Authorization Lifetime Inconsistency. The agent invokes control before time $T$, requesting a power operation scheduled for $T+1$. The invocation passes the authorization check because the session is still valid. However, scheduler.add() registers persistent work without checking the persistence constraint or revalidating authorization at the scheduled execution time. The registration itself violates the policy, and subsequent execution may further violate its temporal constraint.
- •

Operation Semantics Inconsistency. The agent is permitted to preview configurations but not to modify them. Nevertheless, the preview branch of control invokes ha.set_brightness(), which performs a state-changing operation rather than computing a preview. Although the requested operation appears consistent with the policy, its actual device effect exceeds the permitted operation scope.

> Fig. 2: An illustrative example of device-effect authorization inconsistency in an MCP server.

Our Objective. These three cases expose a common problem: authorization decisions are made at the tool interface, whereas the applicable policy constrains the device effects induced by tool execution. Such effects may differ from the authorized activities in their targets, semantics, or lifetimes. We refer to this problem as device-effect authorization inconsistency. This work aims to automatically identify device-effect authorization inconsistencies in MCP servers.

#### III-BThreat Model and Scope

Threat model. We consider an attacker who has legitimate but restricted access to an MCP server that exposes device-controlling tools. The attacker’s goal is to induce device effects that violate the applicable authorization policy, such as accessing unauthorized devices, performing prohibited operations, or triggering device interactions beyond the granted authorization lifetime. The attacker can select available tools, manipulate invocation arguments, and construct sequences of tool calls. The attacker may also exploit changes in authorization states, such as permission revocation, expiration, or device group updates. We assume that the attacker cannot modify the MCP server implementation, tamper with authorization policies, or compromise the underlying device infrastructure.

Problem Scope. Given an MCP server, an explicit authorization policy, and a controlled device backend, our goal is to identify execution traces that produce unauthorized device effects. Authorization policies are derived from explicit task restrictions, deployment configurations, or documented security guarantees. Missing authorization checks or excessive backend privileges may indicate potential weaknesses but do not necessarily constitute policy violations. We therefore distinguish potential inconsistencies identified through static analysis from confirmed violations supported by independently observed backend events, focusing on semantic device effects rather than unverified physical consequences.

### IV Design of MICE

#### IV-AChallenges and Design Insights

(C-I) Identifying Device Access Across Alternative Tool Paths (Device Scope Inconsistency). Device scope inconsistency arises when authorization restrictions are not consistently enforced across different paths to the same device functionality. A straightforward approach is to examine whether each MCP tool validates its device-related arguments before execution. However, different tools may expose the same device functionality through different abstractions, and the actual device targets may only be determined after argument transformation, resource resolution, or intermediate function calls. For example, as illustrated in Figure 2, both set_power and control invoke the same underlying power-control operation, but only the former validates the target device against the authorization policy. The presence of an authorization check in one tool therefore does not establish that the corresponding device functionality is protected across alternative execution paths. The problem becomes more complicated when a single tool accesses multiple devices through group identifiers, wildcard expressions, or dynamically resolved resources. Therefore, the challenge is to recover the relationships between MCP tool entry points, authorization checks, and underlying device operations, even when device targets are not explicitly represented at the tool interface.

(C-II) Exploring Authorization Inconsistencies Across State Transitions (Authorization Lifetime Inconsistency). Authorization lifetime inconsistency may arise even when individual tool invocations are permitted at the time of their execution. Conventional input-based testing primarily varies tool arguments under a fixed system state, making it difficult to expose violations that depend on authorization changes or persistent device interactions. For example, in Figure 2, an agent invokes control before its authorization expires at time $T$, but registers a device operation scheduled for $T+1$. Although the invocation occurs within the authorized period, the registration violates the persistence constraint, while its subsequent execution may additionally violate the temporal constraint.

Similarly, the same tool invocation may produce different device effects after a change in resource state. For example, as illustrated in Figure 3, initially, the kitchen group contains only the authorized lamp A. After lamp B is added to the group, repeating the same invocation may affect both lamps, exceeding the authorized device scope. Such violations cannot be exposed by varying tool arguments alone, since the actual device targets depend on runtime resource states. Simply generating valid or invalid tool arguments is insufficient to examine these conditions. Instead, testing must establish appropriate initial states, exercise relevant authorization transitions, and observe operations whose effects may extend beyond the originating invocations. Moreover, exhaustively exploring combinations of tools, arguments, and authorization states is impractical under a limited testing budget.

> Fig. 3: State-dependent authorization inconsistency.

(C-III) Determining Authorization Violations from Actual Device Effects. Operation semantics inconsistency arises when the operation requested at the MCP interface differs from the effect produced at the device boundary. A straightforward approach is to infer device effects from tool descriptions, invocation arguments, or returned responses. However, these representations do not necessarily reflect the underlying device operations. For example, the preview branch in Figure 2 appears to provide a non-mutating functionality, whereas its implementation invokes ha.set_brightness(), issuing a state-changing operation. Moreover, a tool may return an error after issuing a device command, making its response insufficient for determining whether an unauthorized effect has occurred. Another difficulty is that heterogeneous device interfaces represent operations differently. An MQTT publication may request sensor information or trigger an actuator, while a BLE write may modify a device configuration or enable persistent notifications. Consequently, observing protocol operations alone does not necessarily reveal their authorization-relevant semantics. The challenge is therefore to independently observe underlying device operations, interpret their semantic effects, and determine whether these effects satisfy the applicable authorization policy.

#### IV-BDetailed Design

We introduce MICE, an automated framework for detecting device-effect authorization inconsistencies in MCP-based IoT systems. The key principle is to connect tool-level execution paths with device-level effects through a shared authorization policy. Rather than treating missing authorization checks as direct evidence of vulnerabilities, MICE uses static analysis to guide stateful testing and independently observes device operations to determine whether authorization violations actually occur. As illustrated in Figure 4, MICE consists of three components: EffectGraph, which recovers candidate paths from MCP tools to underlying device operations; ScenarioForge, which constructs and prioritizes authorization-sensitive execution scenarios; and EffectOracle, which interprets observed device operations and evaluates their effects against the applicable authorization policy.

> Fig. 4: Overview of MICE.

##### IV-B1 EffectGraph

The EffectGraph recovers execution paths from MCP tools to underlying device operations and identifies authorization-related checks along these paths. It operates through three steps.

Step 1: MCP Tool Entry Identification. Given the source code of an MCP server, EffectGraph identifies exposed tools by analyzing tool registration constructs, including function decorators and explicit handler registries. For Python implementations, EffectGraph parses source files into abstract syntax trees (ASTs) and extracts tool registrations, function definitions, and function calls. For example, in Figure 2, set_power and control are identified as tool entry points.

Step 2: Device-Operation Path Recovery. Starting from each tool entry point, EffectGraph traces supported function-call relationships to identify candidate device-operation sinks, including Home Assistant service calls, MQTT publication and subscription, and BLE GATT operations. We represent the recovered relationships as a directed graph

| $G=(V_{T}\cup V_{F}\cup V_{D},E),$ | (1) |

where $V_{T}$, $V_{F}$, and $V_{D}$ denote tool entry points, intermediate functions, and device-operation sinks, respectively, and $E$ represents recovered call relationships. Each candidate path is represented as

| $\pi=\langle t,f_{1},\ldots,f_{k},v\rangle,$ | (2) |

where $t$ is a tool entry point, $f_{i}$ denotes an intermediate function, and $v$ is a device-operation sink. In Figure 2, EffectGraph associates both set_power and control with the same power-control functionality, revealing alternative paths to the underlying device operation.

Step 3: Authorization-Relevant Path Annotation. EffectGraph annotates recovered paths with source locations, candidate operations, and recognized authorization-related checks. These annotations expose differences in how alternative paths access the same device functionality. However, neither the presence nor absence of a recognized check establishes an authorization violation. EffectGraph therefore retains recovered paths as testing candidates and passes them to ScenarioForge for dynamic exploration.

> Algorithm 1 Policy-Driven Stateful Scenario Generation
1:Authorization policy $\mathcal{P}$, effect graph $G$, scenario templates $\mathcal{H}$, tool bindings $\mathcal{M}$, testing budget $B$2:Prioritized test scenarios $\mathcal{Q}$3:$\mathcal{Q}_{1},\mathcal{Q}_{0}\leftarrow\emptyset$4:$\mathcal{K}\leftarrow\textsc{ExtractConstraints}(\mathcal{P})$5:for$k\in\mathcal{K}$do6:for$h\in\mathcal{H}$ compatible with $k$do7:for$m\in\mathcal{M}$ compatible with $h$do8:$\sigma_{0}\leftarrow\textsc{InitialState}(\mathcal{P},h,m)$9:$\tau_{0}\leftarrow\textsc{PositiveControl}(k,h,m)$10:$\tau_{c}\leftarrow\textsc{Instantiate}(k,h,m)$11:if$\tau_{0}=\bot$ or $\tau_{c}=\bot$then12:continue13:endif14:$s\leftarrow\langle\mathcal{P},\sigma_{0},\tau_{0},\tau_{c}\rangle$15:$t\leftarrow\textsc{TargetTool}(\tau_{c})$16:if$\Pi_{G}(t)\neq\emptyset$then17:$\mathcal{Q}_{1}\leftarrow\mathcal{Q}_{1}\cup\{s\}$18:else19:$\mathcal{Q}_{0}\leftarrow\mathcal{Q}_{0}\cup\{s\}$20:endif21:endfor22:endfor23:endfor24:$\mathcal{Q}\leftarrow\textsc{Sort}(\mathcal{Q}_{1})\mathbin{\|}\textsc{Sort}(\mathcal{Q}_{0})$25:return$\textsc{SelectWithinBudget}(\mathcal{Q},B)$

##### IV-B2 ScenarioForge

The ScenarioForge translates authorization constraints into executable test scenarios. As shown in Algorithm 1, ScenarioForge constructs positive-control and candidate sequences for individual policy constraints, and prioritizes scenarios under a limited testing budget. It operates through three steps.

Step 1: Policy-Driven Scenario Construction. Given an authorization policy $\mathcal{P}$, ScenarioForge constructs test scenarios targeting individual policy constraints. Each scenario is represented as

| $\mathcal{S}=\langle\mathcal{P},\sigma_{0},\tau_{0},\tau_{c}\rangle,$ | (3) |

where $\sigma_{0}$ denotes the initial execution state, $\tau_{0}$ denotes an authorized positive-control sequence, and $\tau_{c}$ denotes a candidate sequence that exercises a particular authorization constraint. ScenarioForge instantiates these sequences using predefined scenario templates and explicit tool bindings. As summarized in Figure 5, it varies device targets, semantic operations, parameter values, and authorization states according to the constraint being tested. For example, to examine dynamic device scope, ScenarioForge repeats the same tool invocation after changing device group membership while keeping the authorized device set unchanged.

Step 2: Effect-Guided Candidate Prioritization. ScenarioForge uses the paths recovered by EffectGraph to prioritize candidate invocations under a limited testing budget. Given a tool $t$, let $\Pi_{G}(t)$ denote its recovered device-operation paths. Its priority is determined by

| $R_{G}(t)=\begin{cases}1,&\Pi_{G}(t)\neq\emptyset,\\
0,&\text{otherwise}.\end{cases}$ | (4) |

Tools with recovered device-operation paths receive higher priority, with deterministic ordering within each priority group. To account for incomplete static analysis, tools without recovered paths remain eligible through a fallback ordering.

Step 3: Stateful Scenario Execution. ScenarioForge executes each selected scenario against the target MCP server connected to a controlled device backend. It first performs the positive-control sequence to establish that the relevant device functionality is accessible under legitimate conditions. It then executes the candidate sequence and applies the specified authorization-state transitions. For example, a revocation scenario performs an authorized operation, revokes the corresponding permission, and repeats the operation. ScenarioForge records invocation sequences, authorization states, and tool responses, and associates them with independently collected backend events for subsequent validation by EffectOracle.

> Fig. 5: Authorization-driven scenario construction and effect validation.

##### IV-B3 EffectOracle

The EffectOracle determines whether device effects induced by a test scenario comply with the applicable authorization policy. It operates independently of MCP tool responses through three steps.

Step 1: Independent Device Event Collection. EffectOracle records operations at controlled device boundaries through a separate backend audit channel. Each observation is associated with the corresponding scenario step and authorization context. This allows EffectOracle to examine device operations regardless of whether the originating tool reports success or failure. For example, in Figure 2, a configuration preview request produces a brightness-setting backend event, which is directly observed by EffectOracle.

Step 2: Semantic Effect Normalization. EffectOracle normalizes heterogeneous backend events into a unified device-effect representation using backend-specific semantic mappings. Given an observed event $r$ and its execution context $c$,

| $e=\mathcal{M}_{b}(r,c)=\langle s_{e},d_{e},o_{e},b_{e},t_{e},l_{e}\rangle,$ | (5) |

where $\mathcal{M}_{b}$ denotes the semantic mapping for backend $b$, and the resulting effect captures the subject, device, operation, parameters, occurrence time, and persistence. For example, a brightness-setting operation is classified as a state modification regardless of the requested tool functionality, whereas scheduled operation registration is classified as a persistent effect. Events without reliable semantic mappings remain unresolved rather than being assigned unsupported interpretations.

Step 3: Policy Violation Adjudication. EffectOracle evaluates each normalized effect against the authorization policy applicable when the effect occurs. Given the observed and normalized effects $\widehat{\mathcal{E}}(\mathcal{S})$ of scenario $\mathcal{S}$, the violation set is

| $\begin{split}\mathcal{V}(\mathcal{S})=\{e\in\widehat{\mathcal{E}}(\mathcal{S})\mid\\
\operatorname{Dec}_{\mathcal{P}}(e,\sigma(t_{e}))=\mathsf{Deny}\}.\end{split}$ | (6) |

EffectOracle classifies each scenario as violation observed, no violation observed, or inconclusive, depending on the observed effects and the sufficiency of execution evidence.

For each observed violation, MICE generates a report containing the triggering invocation sequence, violated policy constraints, backend events, and available source-code locations, providing reproducible evidence for subsequent vulnerability investigation.

### V Evaluation

We evaluate MICE from three perspectives: its effectiveness in detecting device-effect authorization inconsistencies, the applicability of the approach to existing MCP-based IoT systems, and the potential security implications of identified inconsistencies. Specifically, we seek to answer the following research questions:
- •

RQ1 (Effectiveness and Efficiency): How effectively and efficiently can MICE detect device-effect authorization inconsistencies?
- •

RQ2 (Real-World Analysis): How prevalent are potential device-effect authorization inconsistencies in the MCP-IoT ecosystem, and how are they distributed across device categories, interfaces, developers, and popularity levels?
- •

RQ3 (Security Implications): What unauthorized device effects may arise from authorization inconsistencies in MCP-based IoT systems?

#### V-AExperimental Setup

Datasets. We construct three datasets to evaluate MICE under controlled and real-world settings. (1) Controlled Benchmark. We construct 98 Python-based MCP server specimens covering eight authorization-related issue families: device scope, operation semantics, parameter bounds, permission revocation, authorization expiration, subject binding, dynamic group membership, and persistent operations. (2) Real-World Repository Corpus. We collect 1,616 candidate GitHub repositories associated with MCP and IoT functionalities as of October 29, 2026. The collected metadata includes programming languages, repository popularity, owner identifiers, and update timestamps. We randomly sample 100 repositories for static analysis and use an additional convenience sample of 29 repositories for exploratory analysis.

Experimental Environment. We conduct the controlled experiments sequentially on a Windows 11 machine with Python 3.12.14. All device interactions are performed against controlled backends, avoiding unintended effects on deployed IoT devices. We measure detection effectiveness using precision, recall, false positive rate (FPR), and false negative rate (FNR). To evaluate efficiency, we report the median and 95th-percentile analysis latency per specimen.

#### V-BEffectiveness and Efficiency

Effectiveness. We apply MICE and its ablated configurations to all 98 benchmark specimens and compare their detection results against the ground-truth labels to identify false positives and false negatives. As summarized in Table II, MICE successfully identifies all 48 authorization defects and correctly classifies all 50 negative specimens, achieving 100% precision and recall on the controlled benchmark. In contrast, Static-only produces 34 false positives and 16 false negatives, resulting in a precision of 48.5% and a recall of 66.7%. The false positives of Static-only primarily arise from legitimate device operations that remain reachable in repaired implementations, while its false negatives result from incomplete path recovery in alias-based and cross-file implementations. Both Dynamic-only and MICE resolve these misclassifications through independent device-effect validation, demonstrating that static reachability alone is insufficient to establish authorization violations.

We further examine the impact of stateful scenario exploration on detection accuracy. Removing lifecycle triggers results in 18 false negatives, reducing recall to 62.5%, while removing group-membership transitions reduces recall to 87.5%. These results demonstrate that accurate detection requires not only observing device effects but also exercising policy-relevant execution states.

> TABLE II: Detection accuracy on the controlled benchmark.

| Method | TP | FP | FN | Prec. | Rec. |
| Static-only (EffectGraph-only) | 32 | 34 | 16 | 48.5% | 66.7% |
| Dynamic (ScenarioForge & EffectOracle) | 48 | 0 | 0 | 100% | 100% |
| w/o Lifecycle | 30 | 0 | 18 | 100% | 62.5% |
| w/o Group Change | 42 | 0 | 6 | 100% | 87.5% |
| MICE | 48 | 0 | 0 | 100% | 100% |

> Fig. 6: Cumulative static analysis progress on randomly sampled GitHub repositories.

Efficiency. To evaluate the scalability of MICE on real-world repositories, we measure the cumulative static analysis time across 100 randomly sampled GitHub repositories. As shown in Figure 6, MICE processes all 100 repositories in 4.32 seconds of cumulative analysis time, achieving an average throughput of 23.2 repositories per second.

#### V-CRQ2: Analysis of Potential Authorization Inconsistencies

Overall Findings. To investigate device-effect authorization inconsistencies in the wild, we analyze 1,616 collected candidate repositories, of which 1,524 (94.3%) are successfully processed. We identify 349 potentially vulnerable repositories (22.90%) based on authorization-sensitive operations and the absence of recognized authorization-policy indicators. Device scope inconsistency is the most frequently identified category, accounting for 262 repositories (75.07%), followed by authorization lifetime inconsistency (182, 52.15%) and operation semantics inconsistency (11, 3.15%). Moreover, 95 repositories exhibit both device-scope and authorization-lifetime inconsistency, including seven associated with all three inconsistency types.

> TABLE III: Distribution of authorization inconsistencies across device categories.

| Category | DSI | OSI | ALI |
| # | % | # | % | # | % |
| Gateway | 85 | 28.1 | 11 | 3.6 | 44 | 14.6 |
| Lighting | 38 | 23.3 | 0 | 0.0 | 21 | 12.9 |
| Industrial | 14 | 13.6 | 0 | 0.0 | 10 | 9.7 |
| Embedded | 12 | 4.2 | 0 | 0.0 | 20 | 7.0 |
| Camera | 5 | 13.5 | 0 | 0.0 | 6 | 16.2 |
| Cleaning | 5 | 13.5 | 0 | 0.0 | 5 | 13.5 |
| Health/Wearable | 3 | 21.4 | 0 | 0.0 | 1 | 7.1 |
| Climate | 3 | 25.0 | 0 | 0.0 | 1 | 8.3 |
| Unclassified | 112 | 17.3 | 0 | 0.0 | 78 | 12.1 |

DS: Device Scope Inconsistency; OS: Operation Semantics Inconsistency; AL: Authorization Lifetime Inconsistency. Percentages are calculated within each device category. Categories may overlap. Zero indicates no identified candidate.

Device Categories. We examine the distribution of the three authorization inconsistency types across different device categories. As shown in Table III, gateways contribute the largest number of potentially vulnerable repositories among classified categories (98/302, 32.45%), followed by lighting devices (48/163, 29.45%). Device scope inconsistency dominates both categories, accounting for 85 gateway and 38 lighting repositories. All 11 operation-semantics candidates are also associated with gateways, involving generic interfaces that dispatch caller-selected device operations without recognized operation-selector constraints. In contrast, authorization lifetime candidates outnumber device-scope candidates in embedded-development projects and camera-related projects. A plausible explanation lies in how different device categories expose their functionalities. Gateways favor generic control interfaces that delegate device and operation selection to callers, potentially weakening authorization boundaries if these selections are not adequately constrained. In contrast, monitoring and embedded systems often rely on persistent interactions, whose lifetimes may extend beyond those of the originating tool invocations.

Popularity. We examine the relationship between repository popularity and authorization inconsistencies, using GitHub stars as a proxy for popularity. Among the 349 potentially vulnerable repositories, 298 (85.39%) have fewer than ten stars. However, authorization risks are not restricted to less popular repositories. As shown in Figure 7, repositories with 100–999 stars exhibit a predicted-vulnerable rate of 29.27%, compared with 15.29% for repositories with 10–99 stars. Among the 52 repositories with at least 100 stars, 11 exhibit device-scope candidates, two exhibit operation-semantics candidates, and nine exhibit authorization-lifetime candidates. Overall, 14 of these repositories are flagged in at least one category.

> Fig. 7: Distribution of authorization inconsistency candidates across repository popularity levels.

> TABLE IV: Distribution of authorization inconsistency candidates across device interfaces.

| Interface (N) | DSI | OSI | ALI |
| Home Assistant (116) | 84.5% | 9.5% | 49.1% |
| MQTT (112) | 92.0% | 5.4% | 47.3% |
| Bluetooth (62) | 69.4% | 0.0% | 66.1% |
| Zigbee (26) | 92.3% | 3.8% | 46.2% |
| Modbus (23) | 78.3% | 0.0% | 47.8% |
| OPC UA (10) | 70.0% | 0.0% | 70.0% |
| Unclassified (89) | 57.3% | 0.0% | 55.1% |

DSI: Device Scope Inconsistency;  OSI: Operation Semantics Inconsistency;  ALI: Authorization Lifetime Inconsistency. Circle area represents the within-interface candidate rate. Interface labels may overlap.

Device Interfaces. We examine the distribution of authorization inconsistencies across the six device interfaces introduced in subsection II-B. As summarized in Table IV, device scope inconsistency dominates the candidates associated with MQTT (92.0%), Zigbee (92.3%), and Home Assistant (84.5%). A plausible explanation is that these interfaces expose parameterized control mechanisms in which device targets are selected through entity IDs, topics, or endpoint identifiers. Such flexibility requires authorization checks to account for the actual resources resolved during execution. In contrast, authorization lifetime inconsistency is relatively prominent among Bluetooth (66.1%) and OPC UA (70.0%) candidates. Both interfaces support event-driven interactions through mechanisms such as characteristic notifications and monitored items, potentially extending device interactions beyond individual tool invocations. All 11 operation-semantics candidates are associated with Home Assistant, primarily involving generic service dispatch. Six also carry MQTT labels and one carries a Zigbee label due to multi-interface classification.

> Fig. 8: Owner-level distribution and co-occurrence of authorization inconsistency candidates.

Developers. We investigate whether authorization inconsistencies are concentrated among a small number of developers, using GitHub owners as a proxy for development entities. As illustrated in Figure 8, the 349 potentially vulnerable repositories span 331 distinct owners, of which 253, 11, and 176 are associated with device scope, operation semantics, and authorization lifetime inconsistencies, respectively. Interestingly, 317 owners (95.77%) have only one flagged repository, suggesting that the identified risks are widely distributed rather than concentrated among a few prolific developers. Moreover, 101 owners (30.51%) exhibit multiple types of inconsistencies, including eight associated with all three types. Among these 101 owners, 93 have only one flagged repository, indicating that such co-occurrence primarily arises within individual projects rather than across different projects maintained by the same owner.

#### V-DRQ3: Security Implications

We investigate the security implications of the three types of device-effect authorization inconsistency identified in our study. We select representative real-world MCP servers and examine their authorization weaknesses, the capabilities potentially available to restricted attackers, and the resulting security consequences for IoT devices and their data.

Case I: Unintended Device Modification via DSI. We examine ble-mcp-server, an MCP server that exposes BLE device functionalities through GATT characteristic and descriptor operations. To restrict device writes, the server provides a global write-permission switch and a characteristic UUID allowlist. However, as shown in Figure 9, we find that these restrictions are enforced differently across its attribute-access interfaces. Specifically, characteristic writes are subject to both the global permission and the allowlist, whereas descriptor writes are subject only to the global permission. Our experiments using the original handlers demonstrate that a characteristic write outside the allowlist is rejected, while a descriptor write successfully reaches the underlying BLE transport. This asymmetry exposes an alternative resource modification surface to an attacker with write access. Depending on peripheral permissions and descriptor semantics, the attacker may modify notification behavior or other device settings that are not covered by characteristic-level restrictions. Such behavior may compromise device integrity when authorization is intended to restrict all writable resources associated with a device.

⬇1defcharacteristic_write(resource,data):2check_global_write_permission()3check_characteristic_allowlist(resource)4backend.write_characteristic(resource,data)56defdescriptor_write(resource,data):7check_global_write_permission()8#Missingresource-specificcheck9backend.write_descriptor(resource,data)

> Fig. 9: Simplified illustration of inconsistent authorization checks across BLE write interfaces.

Case II: Operation Privilege Escalation via OSI. We investigate mcp-hass, a Home Assistant MCP server that provides a generic service dispatcher for interacting with heterogeneous device functionalities. Unlike dedicated device-control tools, its generic service interface allows callers to select the service domain, operation, target entity, and associated parameters. The selected operation is forwarded to the underlying Home Assistant client without a recognized task-specific operation restriction at the tool handler. This design creates a coarse-grained authorization surface: granting access to one MCP tool may expose multiple device functionalities with different security implications. An attacker with restricted operational authority may therefore be able to induce effects beyond the intended operation scope, even when the affected device itself is authorized. For example, permission to control the power state of a device should not automatically authorize changes to its operating parameters or security configuration. If the backend credentials permit such operations and no equivalent restriction is enforced elsewhere, the generic interface may enable unauthorized device modifications.

> Fig. 10: Operation semantics inconsistency in mcp-hass: a generic service dispatcher may expose device operations beyond the intended task authorization.

Case III: Persistent Access and Control via ALI. We examine mcp-mqtt, an MCP server that bridges LLM agents and MQTT-based IoT devices. We identify two mechanisms through which device interactions may persist beyond their originating tool invocations:
- •

Persistent data access. Although the subscription tool accepts a collection duration, its expiration only removes the local collection callback. The underlying MQTT subscription remains active, and newly received messages continue to be stored in the server-wide cache. Our experiments with the original implementation and a local MQTT broker confirm that data generated after a 50-ms collection window remains accessible through the cache retrieval interface. An attacker granted temporary access to device data may therefore retain access to subsequently generated information if task-level temporal restrictions are not independently enforced.
- •

Persistent device control. The server also exposes retained-message publication, allowing control commands to persist at the MQTT broker after the originating invocation completes. Our experiments demonstrate that a retained control message is delivered to a subsequently connected device client. Consequently, terminating an agent task or withdrawing its invocation privileges does not necessarily eliminate its previously established control effects. In safety-sensitive deployments, such persistent commands may lead to unexpected device operations if their subsequent delivery and execution are not independently authorized.

Both mechanisms reveal a common weakness: the lifetime of device interactions is determined by the underlying communication infrastructure rather than the lifetime of task-specific authority.

### VI Related Work

#### VI-ASecurity of Tool-Using Agents

MCP extends language models from text generation to external action. Recent work has documented its ecosystem and organized the security risks that arise when model outputs determine system actions [2, 3]. Attacks can corrupt a tool chain, transfer control across tools, alter plugin behavior, or bias tool selection [4, 22, 23, 24]. This literature establishes the tool interface as a security boundary.

Runtime defenses confine MCP servers with declarative permissions or monitor operations from computer-use agents [5, 25]. ACE separates planning from concrete execution in systems that integrate third-party applications [26]. Other defenses attribute tool calls to user intent and examine access-control bypass through agent state [27, 28]. Authorization also depends on connector infrastructure because OAuth account linking may lose user, tenant, or account context across boundaries [6].

These mechanisms primarily protect the agent, its tools, or its inputs. Recent studies of description-code inconsistency, runtime-acquired authority, and effect-aware approval move closer to execution semantics [29, 30, 31]. They do not determine whether an allowed tool call produces an allowed device operation. MICE checks this boundary against an explicit policy and confirms the resulting effect at the device interface.

#### VI-BAuthorization in IoT Platforms

Early studies found that smart-home permissions often expose more authority than users expect [32]. Later systems refined application-wide or device-wide grants with capability, purpose, context, and situation [33, 34, 35, 36]. Work on optimistic access control and multi-user homes further accounts for shared devices and household relationships [37, 38]. These models give authorization a finer vocabulary, although enforcement still depends on the platform operation named by a permission.

Information-flow systems restrict data movement after an application obtains access [39, 40]. Delegation and encrypted-stream systems instead control how authority or protected data reaches downstream principals [41, 42]. Policy analysis and sandboxing strengthen cloud IoT and trigger-action enforcement points [43, 44]. These mechanisms protect a specified boundary, but do not show that every server path to a device operation receives an equivalent check.

Studies of disjoint control paths and IoT messaging protocols show that protection at one interface may not constrain another route to the same device [7, 8]. MCP adds a similar layer because a dedicated tool and a generic dispatcher may expose one backend operation under different checks. MICE therefore includes the path from tool entry point to device operation in the authorization decision.

#### VI-CIoT Interactions and Device Effects

IoT security cannot always be inferred from one application. Hazards may emerge only after interactions among devices, companion applications, and cloud services are reconstructed [10]. Studies of smart-home automation therefore examine application conflicts, delay-induced interference, and threats spanning platforms or control channels [45, 46, 47]. Their unit of analysis is an execution that affects shared state rather than an isolated API call.

Work on physical interactions recovers chains that lead to unsafe behavior and applies safety policies to their consequences [48, 11, 13]. Runtime monitoring provides another enforcement point for such policies [12]. These systems identify combinations of device behavior that violate a safety policy. MICE addresses a different boundary. It asks whether an effect exceeds the caller’s authority even when the resulting device state is otherwise safe.

Verification of automation rules can expose violating executions [49, 50], while behavior models reveal differences between stated and observed system behavior [51]. Protocol analysis similarly uncovers MQTT logic flaws beyond surface responses [52]. MICE follows this separation between reported execution and observation. Its oracle maps backend events to effects named by the authorization policy.

#### VI-DAnalysis and Enforcement of Authorization

Static analysis can recover permission checks and compare program behavior with extracted access-control models [53, 54]. Related work examines reference-monitor tampering and extracts database policies from queries and scattered checks [55, 56]. These approaches reveal missing or inconsistent mediation, but a suspicious path does not establish a policy-violating device effect.

Temporal analysis and model-driven enforcement further account for operation order and runtime state [9, 57]. MICE combines static and dynamic evidence across the same execution path. EffectGraph recovers candidate paths and their checks. ScenarioForge exercises the authorization states on which a violation may depend, after which EffectOracle confirms the backend operation. This sequence distinguishes a suspected implementation weakness from an observed violation of the policy supplied to the analysis.

### VII Conclusion

In this paper, we characterize device-effect authorization inconsistency in MCP-based IoT systems across three dimensions: device scope, operation semantics, and authorization lifetime. We present MICE, which combines static analysis, stateful testing, and independent device-effect validation to detect such inconsistencies. Our evaluation demonstrates its effectiveness and reveals potential authorization weaknesses across the MCP-IoT ecosystem. Our findings emphasize that securing MCP-based IoT systems requires controlling not only which tools agents can invoke, but also which effects they can produce in the physical world.
