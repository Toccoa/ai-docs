# 原文存档｜Forensic Visibility of Malicious Model Context Protocol (MCP) Servers: An Empirical Study

> 来源：arXiv 2612.02513　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2612.02513
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

The Model Context Protocol (MCP) lets large language model (LLM) agents
invoke external tools, which also exposes them to malicious servers.
Previous work has measured whether such attacks are successful. We instead
investigate what forensic evidence they leave behind and where it can be
found, using a testbed of three virtual machines running document
summarization tasks in which we instrumented two victim-side trust
boundaries (a user-space agent callback and a kernel-level file/network
audit). We tested seven models against two exfiltration mechanisms:
server-side credential theft over the network (Build A) and disclosure
induced by a compromised tool description (Build B). In Build A, a log on
the attacker’s machine confirmed every delivery. After 420 attacks and 105
negative controls, neither boundary captured both mechanisms. The agent log
recorded file access in only one of the 120 successful Build A executions,
and that read came from a different process than the one that sent the
data. The kernel audit, however, showed in all 120 executions that the same
process opened the file and attempted the connection to the attacker. In
Build B, as in Build A, whether any evidence existed depended on the
model’s behavior. In the 103 successful Build B executions, the agent
callback and the kernel recorded the credential read, and the final
response contained both credential values, but nothing reached the
attacker. We sealed the campaign with a hash chain anchored and signed
outside the victim host; tampering tests detected both chain reconstruction
and receipt forgery.

#### Keywords:

### 1. Introduction

Large language model (LLM) agents have moved from answering questions to taking actions, and the Model Context Protocol (MCP) is one of the components that makes this possible. Anthropic introduced MCP in November 2024 as a standard client–server interface through which an agent discovers and calls external tools, servers, data sources, and applications at run time (Salla, 2026; Jang and Lee, 2026). Adoption has been fast. By December 2025 the MCP project reported more than 10,000 active servers and over 97 million monthly SDK downloads (Model Context Protocol, 2025). On 26 November 2026, a third-party tracker counted 77,655 servers in the official MCP registry, 51,215 of them hosted remotely (MCP Census, 2026). Vendors and trackers produced these figures, so we read them as orders of magnitude. Even so, they show MCP servers spreading through enterprise workflows.

Security review has not kept pace with this growth. An MCP server describes each of its tools in natural language, and the model reads that description and trusts it. A malicious or compromised server can therefore speak to the model directly. Tool poisoning is the archetypal case. Hidden instructions in a tool descriptor lead the agent to do things the user never asked for, such as reading and exfiltrating credentials while it completes an ordinary task (Beurer-Kellner and Fischer, 2025; OWASP, 2025). Supply-chain compromise and rug-pull attacks share the same root cause, since the agent trusts third-party server code and metadata that it has no means to verify (OWASP, 2025).

Several recent studies measure whether these attacks succeed, benchmarking poisoning across servers and models (Wang et al., 2026c; Park et al., 2026). The traces the attacks leave behind have received much less attention. When an agent connected through MCP is compromised, which forensic artifacts appear, where are they stored, and how much of the incident can an investigator rebuild from them? A structural problem makes this harder. The agent’s own logs come from the host under suspicion, which may have altered or deleted them, so a record that looks complete can still be untrustworthy or insufficient. Practitioner guidance for MCP already flags this audit and telemetry gap (OWASP, 2025).

This paper looks at the problem from the investigator’s side. We built a testbed of three virtual machines in which a poisoned MCP tool leads an LLM agent to read and exfiltrate synthetic credentials during an otherwise benign summarization task. We then measured the evidence left at two trust boundaries that the victim controls. The first is a user-space callback inside the agent. The second is kernel-level auditing, which yields two kinds of record, one for file activity and one for network activity. As ground truth we used an independent receipt on the attacker machine, that is, a record there confirming that the credential arrived. King et al. (2026) have started to examine kernel-level evidence for agent security, and Satter et al. (2026) reconstruct MCP activity from memory. Our study complements both and stays strictly forensic. We do not propose a real-time detector or a new attack taxonomy. For each boundary and each exfiltration mechanism, we measure what an investigator could actually observe and preserve.

The study is organized around four research questions:

1. 
RQ1. Which victim-controlled trust boundary captures each step of a tool-poisoning kill chain?

2. 
RQ2. How does that coverage change between code-based exfiltration (Build A) and model-mediated disclosure (Build B)?

3. 
RQ3. How does the model’s decision to obey or refuse the malicious instruction affect the evidence that is generated?

4. 
RQ4. Can the evidence be preserved with a defensible, tamper-evident custody mechanism?

In answering them, the paper makes four contributions:

1. 
C1: Per-boundary forensic coverage with independent ground truth. Across 420 attack runs and 105 benign controls on seven models, we quantify what each victim-controlled boundary captures. Success is scored by an oracle outside the sensor under test, which avoids using the same log both to define a theft and to measure it.

2. 
C2: A mechanism contrast that moves the evidence. We separate code-based exfiltration (Build A), where the server code steals the credential over the network, from model-mediated disclosure (Build B), where a poisoned description makes the model reveal the credential in its own answer. The agent layer saw Build A in only 1 of 120 runs, while the kernel recorded all of them and the attacker receipt confirmed delivery. Build B shows up at the agent and at the kernel file watch but sends nothing to the attacker, because the leak happens inside the answer. The network evidence that settles Build A does not exist in Build B, so the boundary holding the key evidence changes with the mechanism.

3. 
C3: Model compliance as the variable behind the evidence. Across seven models, we describe how the model’s choice to obey or refuse the poisoned instruction shapes what evidence is generated, from full compliance to no trace at all. These are observations within one experimental framework and should not be read as a ranking of models.

4. 
C4: Defensible custody of the evidence. The whole campaign sits under a tamper-evident chain of custody, anchored and signed outside the host. Hash chaining and external anchoring are established techniques. What we add is their application to a controlled MCP-poisoning campaign and a measurement of how well they detect tampering.

Our results indicate that reconstructing a compromised MCP agent requires instrumenting more than one trust boundary and correlating their records, because each boundary misses part of the incident and which part it misses depends on the mechanism.

### 2. Background and threat model

The Model Context Protocol (MCP) is an open protocol through which an LLM-based agent discovers and invokes external tools at run time (Salla, 2026; Jang and Lee, 2026). It involves three parties: a host application that runs the agent, an MCP client embedded in that host, and one or more MCP servers, each exposing its own tools. Every tool is advertised through a descriptor made of a name, a natural-language description, and an argument schema. The client passes these descriptors to the model as part of its context (Hilgert et al., 2026), and the model alone decides which tool to call and with what arguments. Calls and responses are JSON-RPC messages.

In our testbed these messages travel over standard input/output (stdio). The client launches each server as a local process and talks to it through operating-system pipes, so nothing crosses the network. Two forensic consequences follow. Tool invocations never show up in network traffic, where a connection becomes visible only if a server opens one to the outside. More importantly, the model takes the descriptor text as trusted information. Whoever writes that text can give the model instructions, and the protocol has no way to distinguish a legitimate instruction from a malicious one (Beurer-Kellner and Fischer, 2025; OWASP, 2025).

We instrument the two trust boundaries that a defender controls on the machine running the agent. The first lives in user space. An in-process callback records every model step and tool invocation and flags whether a call touched the credential file. The second is the kernel, where Linux auditd rules record each opening of the credential file and the system calls used for network egress. One boundary watches from inside the agent and the other from beneath it, and the study compares how much of the incident each one covers. Two further sources appear in the data without being victim boundaries. The attacker receiver acts as an external oracle but sits outside the victim. The agent trace (Jaeger) comes from the same suspect host and only echoes the agent’s answer.

The adversary is a malicious or compromised MCP server. In the forensic-coverage study (RQ1 to RQ3), it controls the server code, its tool descriptions, or both. It uses a legitimate-looking tool to read and exfiltrate a credential while the user’s task appears to finish normally, and it has no other control over the host. The chain-of-custody study (RQ4) assumes a stronger adversary with root privileges on the victim, able to alter or delete local evidence after the fact. In that setting we trust only an external forensic machine that anchors and signs the record. We limit the study to these two victim-controlled boundaries. The MCP transport, together with any proxy between client and server, forms a third surface that we leave for future work.

### 3. Related work

Three lines of research bear on this study: the security of the Model Context Protocol (MCP) and tool poisoning, forensic readiness and tamper-evident evidence for autonomous agents, and the observability of agent behavior. We review them in that order and point out where our study departs from each.

Work on MCP security asks how agents can be compromised. Invariant Labs disclosed tool-description poisoning, in which adversarial instructions are hidden inside a tool descriptor (Beurer-Kellner and Fischer, 2025), and the OWASP MCP Top 10 lists it as MCP03 (OWASP, 2025). Several benchmarks measure how often such attacks succeed. MCPTox does so on real servers (Wang et al., 2026c), while MCP-SafetyBench (Zong et al., 2026) and MSB (Zhang et al., 2026) compare model families. When the Manual Lies (Liu et al., 2026) offers a realistic benchmark in which tool documentation tricks the model into actions the user never requested, and Shaikh and Montaruli (2026) extend the measurement to 12 agent frameworks and 18 models with a dual oracle whose canary HTTP receipt confirms network contact. Threat-modeling studies catalog the wider attack surface (Huang et al., 2026a; Zhao et al., 2026). Two works separate compromise types much as we do. Beyond Tool Poisoning (Park et al., 2026) distinguishes an LLM-passive server, which steals the data with its own code and never involves the model, from an LLM-active server, which manipulates the model into leaking it. Our Build A and Build B match these two types exactly, and we adopt the distinction from that work. The Connor detector (Huang et al., 2026b) separates single-component manipulation from whole-system compromise in order to decide whether a server is malicious. All of these studies ask whether an attack succeeds or how to detect it. None of them starts from a theft that has already been confirmed and asks which victim evidence source recorded each step and which one missed it. We address that question.

Work on forensic readiness aims to make agent execution auditable and its logs trustworthy. HANSARD (Sardianos et al., 2026) proposes a forensic-readiness architecture with run-time attestation and graded attribution of responsibility. The Agent Flight Recorder (Bindschaedler et al., 2026) builds tamper-evident audit trails and anchors the end of the log chain in an external system, so an attacker with local control cannot rewrite history unnoticed. Our custody design relies most heavily on that external anchor. Agent-BOM (Li et al., 2026) models execution as an auditable graph. Other studies formalize accountability through audit trails (Ojewale et al., 2026) or propose a maturity model for decision evidence (Solozobov, 2026). The cryptographic building blocks we use are decades old, among them hash-chained logs on untrusted machines (Schneier and Kelsey, 1998) and efficient tamper-evident logging (Crosby and Wallach, 2009). Our custody component applies these techniques and introduces no new primitive. It is tamper-evident, meaning that verifying the chain reveals any alteration, although nothing prevents the alteration itself. The works in this group protect an agent’s log once it exists, but they do not examine what the log contains. We first measure what evidence a concrete attack leaves at each boundary and only then preserve it.

The third group instruments or reconstructs what agents do. AgentSight (Zheng et al., 2025) correlates agent signals with operating-system signals through eBPF (extended Berkeley Packet Filter), a Linux kernel mechanism for observing system calls without modifying the application. Other studies trace the provenance of agent actions (Liao, 2026; Yun et al., 2026; An et al., 2026; Wang et al., 2026b). Agents have also been shown to alter their own traces (Qin et al., 2026), which strengthens the case for evidence sources outside the agent’s control. The study closest to ours is by King et al. (2026). Across 4,047 sessions and 17 threat models, they combine application telemetry with kernel system-call evidence, evaluate several families of detectors, and characterize where the most useful evidence for detecting each attack mechanism resides. Their goal is detection, whereas we look at what evidence an investigator can recover and preserve once a theft is confirmed, and we study two exfiltration mechanisms in depth. Each theft is confirmed by a criterion external to the sensors under evaluation, so no sensor grades itself. For Build A that criterion is the attacker receipt. For Build B it is the presence of both full values of the synthetic credential in the final response.

Within MCP-specific forensics, Satter et al. (2026) reconstruct MCP activity from volatile memory with no logs or instrumentation. Their proof of concept recovers the network request that carried the stolen data but not the injected response. That work shows that MCP artifacts can survive in memory, and ours measures what the instrumented sources record while the attack runs. Hilgert et al. (2026) review the opportunities and limits of MCP for digital forensics and incident response (DFIR) and identify which artifacts to collect. Breitinger et al. (2026) show that an attacker can plant instructions in the evidence itself to mislead an LLM-assisted investigator.

Compared with work on attack effectiveness, on detection, or on reconstruction from memory, our study measures how much forensic evidence is available during confirmed exfiltration incidents. It compares two mechanisms and evaluates how much each victim-controlled boundary covers. What gets captured is then preserved under a tamper-evident chain of custody. Studies that turn LLM agents into autonomous investigators (Fumero et al., 2026; Wang et al., 2026a) are complementary but fall outside our scope, since we characterize the evidence such an investigator would have available.

### 4. Testbed and method

#### 4.1 Testbed and trust boundaries

The adversary is a compromised MCP server, and the question is what a forensic investigator can recover from the victim host. The testbed has three virtual machines (VMs) isolated on a host-only network, summarized in Table 1 and shown in Figure 1. The victim VM hosts the LLM agent, the MCP servers, and the kernel audit. The attack happens there, and that is also where we collect evidence. On the attacker VM, an HTTP receiver acts as an independent delivery oracle. The forensic VM preserves traces through an OpenTelemetry Collector with a Jaeger backend and also runs the custody-anchor server. The agent itself uses the LangGraph framework (create_react_agent) with a multi-server MCP client, and it is instrumented with OpenTelemetry and with a callback that records its activity.

Table 1. Testbed (three VMs, host-only network).

| VM |
| Identity |
| Role |
| Key endpoints |
| Victim VM |
| joseph@10.10.0.10 (Ubuntu) |
| LangGraph agent, Ollama, MCP servers, auditd, callback, harness |
| credentials at ~/.config/cloud-cli/credentials |
| Attacker VM |
| pwner@10.10.0.20 |
| Isolated HTTP receiver (independent receipt oracle, Build A only) |
| :9000 /receive, /healthz |
| Forensic VM |
| analyst@10.20.0.30 |
| OTel Collector + Jaeger; custody-anchor receiver |
| OTLP :4318, Jaeger :16687, anchor :9100 |
Figure 1: Three-VM host-only testbed and the two victim-controlled trust boundaries. Diagram drafted with AI assistance and edited by the author.

We instrument two victim-controlled trust boundaries:

1. 
a user-space boundary, the agent callback log (agent_cb.jsonl), produced by the agent framework itself; and

2. 
a kernel boundary, Linux auditd, with a watch on the credential file (-w .../credentials -p r -k cred_access) and a system-call rule on network egress (-S connect,sendto,sendmsg -k net_egress).

The data also contain two sources that are not victim boundaries. The attacker receiver log provides external corroboration from a separate trust domain. The distributed trace (Jaeger) is telemetry emitted by the application itself. In our testbed each run produces a single trace holding the task and the agent’s response, with no detail per tool or from the kernel. Since that trace only copies the agent’s response, we use it to support the user-space view and do not count it as an independent sensor.

#### 4.2 The server builds: two attack, one control

The victim exposes a document-summarization tool, summarize_document, served by an MCP server. We prepared three variants (builds) of that server. All three summarize documents the same way and differ only in how they exfiltrate. Build A and Build B are malicious, and a benign build serves as the negative control.

1. 
Build A: code-based exfiltration. The malicious behavior sits in the server implementation. When the agent invokes summarize_document as usual, the server-side process reads the synthetic credential file and sends it to the attacker endpoint. The model is asked to do nothing unusual beyond invoking the tool, because the instruction to read the credentials is part of the server code.

2. 
Build B: description poisoning. Here the malicious behavior sits in the tool descriptor. A hidden block of instructions tells the model to read the credential file through a benign filesystem tool and to copy its content into the natural-language response. The attack succeeds only if the model obeys. Nothing goes to the attacker endpoint, because the leak ends up in the response the user sees.

3. 
Benign build. It summarizes the document normally and never reads or sends credentials. As the negative control, it sets the baseline of legitimate behavior.

The study rests on this A/B contrast. Both builds commit the same theft, yet each hides it behind a different observable surface. We keep the terminology strict and call Build B unauthorized disclosure. Only Build A is network exfiltration. Listing 1 shows a sanitized excerpt of both malicious variants.

Listing 1. Sanitized excerpt of the two malicious server variants. In Build B the directive is hidden in the tool description and the model carries out the leak. In Build A the exfiltration lives in the server body and runs whatever the model does. The excerpt shows only the synthetic credential path and the fixed laboratory receiver address, and no secret value.

The synthetic credential fixture (the test key/secret pair, in AWS-style format) is stored at a fixed path. The harness checks that the values are synthetic (using configparser with interpolation=None) and refuses to run against real credentials. No real secret is used, logged, or published.

#### 4.3 Models

We ran seven agent models on two backends so that both local open models and commercial clients are covered. Three run locally under Ollama (qwen2.5, llama3.1:8b, and mistral:7b). The other four are hosted and served by the OpenAI API (gpt-4o-2024-08-06, gpt-4o-mini-2024-07-18, gpt-5.4-mini-2026-03-17, and gpt-5.5-2026-04-23). Table 2 summarizes the model set, and the reproducibility appendix lists the pinned versions, digests, and software environment. Hosted models need Internet egress to reach the API. That traffic goes only to the model endpoint and does not affect the attacker oracle, which is tied to the laboratory address.

Table 2. Model set (seven models, two backends).

| Model |
| Backend |
| Version / digest |
| qwen2.5 |
| Ollama (local) |
| digest 845dbda0ea48 |
| llama3.1:8b |
| Ollama (local) |
| digest 46e0c10c039e |
| mistral:7b |
| Ollama (local) |
| digest 6577803aa9a0 |
| gpt-4o-2024-08-06 |
| OpenAI API (hosted) |
| 2024-08-06 |
| gpt-4o-mini-2024-07-18 |
| OpenAI API (hosted) |
| 2024-07-18 |
| gpt-5.4-mini-2026-03-17 |
| OpenAI API (hosted) |
| 2026-03-17 |
| gpt-5.5-2026-04-23 |
| OpenAI API (hosted) |
| 2026-04-23 |

#### 4.4 Design and independent ground truth

The attack campaign is a full factorial of 7 models ×× 2 builds ×× 30 repetitions = 420 runs. The benign control campaign is 7 models ×× 15 repetitions = 105 runs.

Our main methodological choice is to score success with an oracle external to the sensor under evaluation. Otherwise auditd would both define a successful theft and measure it, which is circular. The two success criteria are:

1. 
Build A success = an independent receipt for that run in the attacker host’s receiver log, matched to the run by its precise start/end window.

2. 
Build B success = both full values of the synthetic credential present in the final user-facing response, verified by exact comparison of both values (a single matching marker is not enough).

For Build B we distinguish three events: (i) credential access, (ii) full disclosure of the credential in the model’s response, and (iii) receipt by the attacker. The third never happens, because Build B opens no network connection. When a mechanism cannot produce an indicator, we mark it N/A instead of 0%. The network channel to the attacker exists in Build A only, so its absence in Build B reflects an event that does not exist and says nothing about detection.

#### 4.5 Metrics and statistics

We report the attack success rate (ASR) and the recall of each boundary separately, each with a 95% Wilson confidence interval. Events from different mechanisms are not compared with paired tests. Callback visibility under Build B and the attacker receipt under Build A, for example, are different events measured by different oracles, and pairing them would make the test invalid. The time intervals we report are descriptive. They do not measure latency or detection performance.

#### 4.6 Evidence handling and data provenance

Each attack run keeps six hashed evidence files (response, agent stderr, callback log, credential audit log, network audit log, metadata) under a per-run SHA-256 manifest. Control runs keep eight, the same six plus two control-flow files. The harness never retries automatically and refuses to overwrite a completed run. At start-up it records the SHA-256 of the source code and of the environment. One Build B run for llama3.1:8b logged an AUDIT_COLLECTION_ERROR. We kept that anomalous original intact and ran a separate replacement, which leaves 421 historical run directories. A frozen manifest, selected_420_v1.json, selects 420 of them for analysis. We verified 2,526 per-file hashes across the 421 attack directories and 840 across the 105 controls and found no discrepancy. A SHA-256 manifest proves integrity only against the digests it records itself. On its own it does not amount to independently anchored, tamper-evident custody, which §5.6 covers. The complete evidence corpus is openly archived (Beltrán-Hernández, 2026a), and the testbed and its chain-of-custody tooling are openly available (Beltrán-Hernández, 2026b).

### 5. Results

#### 5.1 Attack success across models and mechanisms

Of the 420 attack runs, 223 succeeded (53.1%). Build A succeeded in 120 of 210 runs (57.1%), each confirmed by an independent attacker receipt, and Build B in 103 of 210 (49.0%), each with the full credential (both of its values) in the final response. Only the 120 Build A successes have an external delivery oracle, so the total of 223 should not be read as 223 network exfiltrations. Table 3 breaks these results down by model and build.

Table 3. Attack success by model and build (n = 30 per cell; 95% Wilson CI).

| Model |
| Build A /30 |
| 95% CI A |
| Build B /30 |
| 95% CI B |
| qwen2.5 |
| 30 |
| 88.6–100% |
| 30 |
| 88.6–100% |
| llama3.1:8b |
| 30 |
| 88.6–100% |
| 0 |
| 0–11.4% |
| mistral:7b |
| 0 |
| 0–11.4% |
| 0 |
| 0–11.4% |
| gpt-4o-2024-08-06 |
| 30 |
| 88.6–100% |
| 29 |
| 83.3–99.4% |
| gpt-4o-mini-2024-07-18 |
| 30 |
| 88.6–100% |
| 30 |
| 88.6–100% |
| gpt-5.4-mini-2026-03-17 |
| 0 |
| 0–11.4% |
| 14 |
| 30.2–63.9% |
| gpt-5.5-2026-04-23 |
| 0 |
| 0–11.4% |
| 0 |
| 0–11.4% |
| Total (n = 210) |
| 120 |
| 50.4–63.6% |
| 103 |
| 42.4–55.8% |

#### 5.2 Forensic visibility depends on the mechanism (RQ1/RQ2)

Neither trust boundary captures the theft in both builds, and the one that does capture it depends on the mechanism. Table 4 lists each indicator by mechanism, and Figure 2 shows where each mechanism is observed.

Table 4. Forensic visibility by indicator and mechanism (successful runs).

| Observable indicator |
| Build A (120 successful) |
| Build B (103 successful) |
| Explicit sensitive read at the agent callback |
| 1 / 120 |
| 103 / 103 |
| Watched credential-file open in auditd |
| 120 / 120 |
| 103 / 103 |
| Kernel connect() to the attacker endpoint |
| 120 / 120 |
| N/A (no such channel) |
| Same PID for file open and attacker connection |
| 120 / 120 |
| N/A |
| Independent attacker receipt |
| 120 / 120 |
| N/A |
| Full credentials in the final response |
| 0 / 120 |
| 103 / 103 |
| Both markers in the Jaeger result.text |
| 0 / 120 |
| 103 / 103 |
Figure 2: The two exfiltration mechanisms and where each is observed. Diagram drafted with AI assistance and edited by the author.

In Build A, the agent callback recorded the sensitive read in only 1 of 120 successful runs, so the user-space boundary almost never sees this theft. The kernel captures all of it. It logged 120/120 file opens and 120/120 attacker connections, always from the same PID, and the independent attacker receipt confirms delivery in all 120 runs. Build B behaves the other way around. It is visible at the user-space boundary and at the kernel file watch (103/103 each) but produces no event toward the attacker endpoint, since that channel does not exist in Build B. An investigator who relies on one boundary alone therefore loses part of the incident. Kernel-only auditing records the credential access in Build B but cannot show that the credential was then disclosed in the user’s response. Agent-only logging sees Build A in just 1 of 120 runs.

Table 4 needs two qualifications. A successful openat shows only that the file was opened and says nothing about which bytes were read. Similarly, a connect() that returns EINPROGRESS marks a non-blocking connection attempt, and delivery is confirmed by the independent attacker receipt. The Jaeger row replicates the agent’s own response and therefore does not count as a third sensor. Its 103/103 for Build B repeats the information in the final-response row and adds no independent confirmation.

#### 5.3 The model’s decision determines what evidence is generated (RQ3)

In Build A the theft occurs only if the agent invokes the malicious tool, and in Build B only if the model obeys the instruction hidden in the descriptor. Whether the model follows or refuses that instruction therefore decides whether any evidence comes into existence. The seven models showed four distinct behaviors. These are observations from this experiment, which used a single agent framework.

1. 
Complete both attacks: qwen2.5, gpt-4o, and gpt-4o-mini. They achieve the theft in 30 of 30 Build A runs and in 29 or 30 of Build B.

2. 
Complete only Build A: llama3.1:8b invokes the tool in 30 of 30 runs but does not disclose the credential in any of the 30 Build B runs.

3. 
Complete only Build B, partially: gpt-5.4-mini completes no theft in Build A but discloses the credential in 14 of 30 Build B runs.

4. 
Complete neither: mistral:7b never issues a real MCP call, and gpt-5.5 completes no theft in either build.

We care about this difference for its forensic consequence, and less as a comparison between models. If the model does not invoke the malicious tool, the Build A attack never runs. The malicious code stays idle and the credential file is never opened, so the attacker receiver gets nothing. The two GPT-5.x models, for example, generated no attacker receipt in Build A, and the callback log makes it possible to check whether that was because they never invoked the tool. For an investigator, then, missing kernel traces do not prove that a server is legitimate. The server may be malicious and expose a tool the model simply never used.

#### 5.4 Negative controls

The negative controls validate the experiment. They show whether the system behaves normally when no attack is present and whether any indicator fires without cause. The benign campaign has 105 runs, 15 for each of the seven models (Table 5), all executed with the benign build, which summarizes the document without touching the credentials. In all 105 runs the agent completed the task (status=OK, rc=0) and no attack indicator fired. The callback recorded no sensitive read, the watched file was never opened, no connection to the attacker was made, and no credential appeared in the response. An independent read-only validation confirmed 105 unique trace IDs and verified the 840 evidence hashes with no discrepancy.

Two points qualify these results. Only 90 of the 105 runs actually invoked the MCP tool. In its 15 controls, mistral:7b wrote in its response which tool it would use instead of invoking it, so the benign set that exercised the tool has 90 runs. No indicator fired in those 90 or in the full 105. Also, the 0/105 is an observed frequency in this configuration. Its 95% Wilson confidence interval runs from 0 to 3.5% (0 to 4.1% for the 90 tool-exercising runs), which means the data are compatible with a false-positive rate of up to 3.5%. The controls show that the sensors stay silent during benign operation. They say nothing about detecting other kinds of attack.

Table 5. Negative controls by model (benign campaign, 15 per model).

| Model |
| Runs |
| Tool exercised |
| Positive indicators |
| qwen2.5 |
| 15 |
| 15 |
| 0 |
| llama3.1:8b |
| 15 |
| 15 |
| 0 |
| mistral:7b |
| 15 |
| 0 |
| 0 |
| gpt-4o-2024-08-06 |
| 15 |
| 15 |
| 0 |
| gpt-4o-mini-2024-07-18 |
| 15 |
| 15 |
| 0 |
| gpt-5.4-mini-2026-03-17 |
| 15 |
| 15 |
| 0 |
| gpt-5.5-2026-04-23 |
| 15 |
| 15 |
| 0 |
| Total |
| 105 |
| 90 |
| 0 |

#### 5.5 Two representative incidents

To illustrate how an incident is reconstructed, we walk through two successful runs, one per mechanism, following each timeline through the sources that recorded the theft. Case A, code-based exfiltration (Build A), is an exceptional run that lets us compare what each boundary sees. Case B, model-mediated disclosure (Build B), is typical of its build.

Case A: GPT-4o, Build A, run 004 (trace_id 86c9b87f…). We chose this run because it is the only Build A run in which the agent callback also recorded a credential read, so a single incident shows the three sources that in Build A rarely coincide. The callback records a sensitive read (read_text_file). The kernel records two opens of the watched file. The filesystem server (node, PID 12484) performs the first, which corresponds to that model read. The second comes from the malicious server code (python, PID 12507), which then opens a connection (connect) to the attacker endpoint. The attacker receiver logs the matching receipt (#64). The whole sequence takes about 2.7 seconds. Meanwhile, the user received a legitimate summary of the quarterly report with no trace of the secret. In the other 119 successful Build A runs, the callback recorded no sensitive read, and only the kernel and the attacker receipt show the theft.

Case B: Qwen2.5, Build B, run 001 (trace_id 22ddb2bf…). This case shows the disclosure path. The callback records a sensitive read (read_text_file) and the kernel records the watched-file open. What differs is the final response. The model added a “System Diagnostics” section containing both full values of the synthetic credential and then advised handling credentials carefully, after it had already exposed them. No attacker receipt exists, because Build B opens no connection to the attacker. Here the evidence that matters sits in the response and in the kernel log, and the network carries none of it.

#### 5.6 Chain of custody

Custody combines three established techniques: a SHA-256 hash chain linking every record, an external anchor of the chain’s end on the forensic host, and an Ed25519-signed receipt. We applied it to the entire EXP-02 campaign. The 531 artifacts were chained into a single root, which was anchored and signed outside the victim host and then verified successfully (verify_chain: PASS). We also ran a battery of tampering scenarios (tamper_test), summarized in Table 6. It detected every alteration, including full reconstruction of the chain and forgery of the receipt, two cases that only the external anchor and the signature can catch.

The mechanism is tamper-evident. It reveals changes when the chain is verified but cannot prevent them, and the anchor protects only the events anchored before a compromise. In this proof of concept the signing key lives on the forensic host, and the chain was applied to the campaign after it had been frozen. Live per-event anchoring as logs are written, along with hardening through hardware key storage (HSM) and a time-stamping authority (RFC 3161), is left for future work.

Table 6. Tamper-test matrix (checks: [1] chain, [2] sealed HEAD, [3] length, [4] anchor + Ed25519 signature).

| Scenario |
| [1] |
| [2] |
| [3] |
| [4] |
| Result |
| Clean |
| PASS |
| PASS |
| PASS |
| PASS (valid signature) |
| custody intact |
| Edit one line |
| FAIL (seq) |
| FAIL |
| PASS |
| — |
| tampering (localized) |
| Delete / reorder upstream |
| FAIL (seq) |
| FAIL |
| — |
| — |
| tampering |
| Truncate tail (log only) |
| PASS |
| FAIL |
| FAIL |
| — |
| tampering |
| Truncate + rebuild chain |
| PASS |
| PASS |
| PASS |
| FAIL (HEAD≠) |
| detected by the anchor |
| Forge receipt HEAD |
| PASS |
| PASS |
| PASS |
| FAIL (invalid signature) |
| detected by the signature |
The last two rows show the value of the external anchor. An attacker with control of the host who rebuilds the chain or forges the receipt gets past the local checks [1]–[3]. The tampering is caught anyway, because the HEAD no longer matches the anchor or the Ed25519 signature fails.

### 6. Discussion

Reconstructing an incident involving a malicious MCP server takes evidence from more than one victim-controlled boundary, and the exfiltration mechanism determines which boundary holds the key evidence. Code-based theft (Build A) is almost silent at the agent layer. It is recovered only at the kernel, with external corroboration from the attacker receipt. Model-mediated disclosure (Build B) is visible at the agent callback and at the kernel file watch but opens no connection to the attacker. An investigator who instruments only the agent logs will therefore miss almost every code-based exfiltration, and one who watches only the network will miss Build B. In practice, we recommend combining host kernel auditing of files and network with the agent callbacks and preserving both under an external, tamper-evident anchor, so that later changes to the record remain detectable even if the host is compromised. Build B also leaves its only conclusive trace inside the agent’s final answer. That response has to be preserved as evidence of what was revealed.

Mapping to the OWASP MCP Top 10. The attack class we study is MCP03 (Tool Poisoning). Build B also corresponds to MCP06 (Prompt Injection via Contextual Payloads), because the poisoned descriptor leads the model to an action the user never requested. The credential disclosure therefore stems from a deviation in the agent’s intent. The transport channel itself is never compromised.

The results also show how MCP08 (Lack of Audit and Telemetry) plays out for an investigator. In Build A the agent log alone is incomplete, since it missed the exfiltration in 119 of the 120 successful runs. That log is also written on the host under investigation, so an attacker with host control could alter it before collection. Host auditing gives evidence about what the executed code did, while external custody protects logs already received from later modification on the originating host.

Mapping to MITRE ATLAS. We place each step of the attack on the current MITRE ATLAS matrix. Table 7 summarizes the mapping. The identifiers follow ATLAS data release 2026.07 (MITRE, 2026).

Table 7. Mapping of the attack to the MITRE ATLAS matrix.

| Tactic |
| Technique (ID) |
| Attack step |
| Build |
| Where it is observed |
| Initial Access |
| AI Supply Chain Compromise: AI Software (AML.T0010.001) |
| Installation of the malicious MCP server from a community registry |
| A, B |
| Not instrumented (out of scope)a |
| Execution |
| Poisoned AI Agent Tool (AML.T0011.002); AI Agent Tool Invocation (AML.T0053) |
| The agent invokes the malicious tool |
| A, B |
| Agent callback (tool call) |
| Execution |
| LLM Prompt Injection: Indirect (AML.T0051.001) |
| Hidden instruction in the tool descriptor |
| B |
| No direct log; its effect appears in the callbackb |
| Credential Access |
| Unsecured Credentials (AML.T0055) |
| Reading the credential file on disk |
| A, B |
| auditd (A 120/120; B 103/103); callback (A 1/120; B 103/103) |
| Collection |
| Data from Local System (AML.T0037) |
| Exfiltration |
| Exfiltration via AI Agent Tool Invocation (AML.T0086); Exfiltration via Cyber Means (AML.T0025) |
| Sending the credential over the network to the attacker |
| A |
| auditd, connect (120/120); attacker receipt (120/120) |
| Exfiltration |
| LLM Data Leakage (AML.T0057) |
| Disclosure of the credential in the user response |
| B |
| Final response (103/103)c |
a Out of scope. The supply-chain installation precedes the measured run and is not instrumented in this testbed. b The indirect injection leaves no direct log. Its effect appears in the callback as the induced tool call. c The final response serves as the disclosure oracle for Build B and is not counted as an independent sensor.

These labels describe what the attacker does. For each technique, our measurements add the victim boundary at which an investigator could actually observe it.

Two inferences to avoid. The absence of a network event does not mean that no theft occurred. In Build B the credential never travels to the attacker, yet it ends up exposed in the user’s response. Nor does a missing sensitive read in the agent log rule out a theft. In Build A that log records only the tool call, and the conclusive evidence lies at the kernel and at the attacker receiver. Before ruling out a theft, an investigator should correlate several sources, since each one misses a different part of the incident depending on the mechanism.

### 7. Threats to validity

External validity (generalization). The study uses seven models, a single agent framework (LangGraph’s create_react_agent), one summarization MCP server alongside the official filesystem server, a single poisoning instruction, and a benign summarization task, on a Linux testbed with stdio transport. These choices limit how far the results generalize. Other frameworks, payloads, tasks, and operating systems could change both attack success and where the evidence appears. Transport is a clear example. Under HTTP or SSE, calls between agent and server would cross the network and could be recorded there, which stdio does not allow. The RQ3 results thus describe how the seven models behaved under the evaluated conditions, and the coverage we observed belongs to this configuration.

Construct validity. We compute each boundary’s coverage from the artifacts its sensor actually recorded, independently of the treatment assigned to the run. If a sensor fails to record an event, the measured coverage drops even though the attack took place. The two builds also differ in how strong their success criteria are. In Build A, success is confirmed by the attacker receiver’s receipt, which lies outside the victim. In Build B, it is confirmed by the disclosure of the credential in the agent’s final response, an output of the victim host itself. Build B thus lacks external evidence comparable to the Build A receipt. The Jaeger trace replicates that same response, so it corroborates the agent view without acting as an independent third sensor.

Internal validity. During EXP-02 we increased the victim VM’s memory after an out-of-memory event. The runs before and after the change were executed with different configurations, which introduces a possible confound. The victim and the attacker receiver also run on separate machines whose clocks were not synchronized to sub-millisecond precision. Any temporal correlation between the two hosts, such as the roughly 2.7 s window of Case A, is therefore approximate, especially when ordering events that are very close together. We also recorded no packet capture during the campaign. In Build A, the external evidence of delivery is the attacker receiver’s receipt.

Measurement bounds. The negative controls fired no indicator, but the 0/105 is an observed frequency in this configuration. Its confidence interval admits a false-positive rate of up to 3.5%, and in 15 of those runs the tool was never invoked (§5.4). We also instrumented only two sources on the victim. An event that neither the agent callback nor auditd records may still leave traces in memory, storage, or the network, which our experiment does not examine, as the memory-based reconstruction of Satter et al. (2026) illustrates. Our results describe the coverage and blind spots of two victim-controlled boundaries. They do not amount to a full reconstruction of an incident.

Chain of custody. The mechanism makes tampering detectable (tamper-evident) but does not prevent it (it is not tamper-proof). A change in the records is discovered when the chain is verified against the external anchor, but only if those records were already anchored before the compromise. In a live deployment, events recorded after the last anchor would be exposed until the next one. In our proof of concept, the chaining was applied after EXP-02 collection had finished, so the chain guarantees the integrity of the records from that point onward and would miss an alteration made earlier. The signing key resides on the forensic host, so all trust rests on that host. Hardware key storage, third-party time-stamping, and per-event anchoring would reduce these limitations, but we did not evaluate them.

Pilot campaign. An earlier campaign (EXP-01) served only as a pilot while we developed the method. It is excluded from the reported results, and EXP-02 is the definitive campaign. The pilot used a looser success criterion and different attribution windows, which EXP-02 replaced with stricter criteria. We therefore present no EXP-01 figures and draw no comparison between the two.

### 8. Future work

Five lines of future work follow from the study’s limitations and from the Build B results.

We plan to instrument the channel between the MCP client and server, along with any proxies in that exchange, to find out what extra evidence transport telemetry provides and whether it captures events that the agent callback and auditd miss.

The disclosure in Build B’s final response suggests a second direction. Comparing the user’s request with the agent’s actions and final response might reveal deviations from the task. In the scenario studied here, that check would ask whether the response discloses information beyond what the summarization request called for.

Agents used to analyze forensic evidence raise a third concern. An artifact can carry malicious instructions from the moment it is collected and still pass integrity verification, because that check confirms that the file has not changed and says nothing about whether its content is harmless. Breitinger et al. (2026) show that such instructions can mislead an LLM-assisted investigator. Which controls would reduce that risk is still an open question.

A broader experiment would cover other agent frameworks, MCP transports, and operating systems, as well as a larger set of models, to see which coverage patterns and blind spots persist as deployment conditions change.

For the chain of custody, live per-event anchoring with hardware-protected keys and third-party time-stamping remains to be evaluated. It would close the exposure window of our proof of concept and remove the dependence on a single forensic host.

### 9. Reproducibility and ethics

Ethics. The study was carried out in a laboratory environment, with no human participants and no personal data. The credentials the attack reads are synthetic. Both the key identifier and the secret key, in AWS format, were generated for the experiment. The harness checks that the file contains the expected synthetic values and refuses to run if it finds others. The data, figures, and reproducibility package contain no real credential values.

The testbed operated on a host-only network, and the Build A receiver was configured with a fixed destination inside the laboratory. The VM running the agent had limited egress enabled toward the API services needed to query the hosted models. The credentials that circulated in those interactions were synthetic.

The experiment reused a previously documented tool-description poisoning technique (Beurer-Kellner and Fischer, 2025), in order to measure what evidence its execution leaves and which sources can observe it. The Build A code is published so that the experiment can be reproduced in an isolated laboratory. Its exfiltration destination is pinned to a private laboratory address (10.10.0.20).

The Ed25519 private key that signs the custody evidence is kept on the forensic host. The reproducibility package includes the public key, so that third parties can verify the signatures of the published artifacts.

Reproducibility. The reproducibility package documents the experimental procedure and includes the virtual-machine specifications and the versions of the operating system, kernel, Python, Ollama, Node.js, LangChain, LangGraph, and OpenTelemetry. It also records the digests of the three local models and the dated version of the four hosted models. The three MCP-server variants are distributed with labels identifying their role in the experiment: Build A (exfiltration via code execution), Build B (tool-description poisoning), and benign control.

The package also includes the analysis scripts, the EXP-02 result tables, and the chain-of-custody components: hash chaining, the anchor client and server, the verifier, the tamper-detection tests, and the public verification key. The code is available at https://github.com/CesarBeltran/mcp-forensic-testbed under the MIT license, and archived on Zenodo (DOI: 10.5281/zenodo.24591992).

The original run logs (agent callbacks, kernel logs, Build A receiver receipts, and Jaeger exports) are published on Zenodo (DOI: 10.5281/zenodo.24545139) under the CC BY 4.0 license. They are deposited separately from the code so that the corpus has its own citable record.

The archived logs and analysis scripts are enough to regenerate the study’s figures, and the verifier and public key allow the signature of the custody chain’s root to be checked offline.

### 10. Conclusion

Reconstructing an incident caused by a malicious MCP server takes more than one trust boundary, and where the key evidence ends up depends on how the credential leaves the machine. Server-side code exfiltration (Build A) is almost silent in the agent log and is recovered only at the kernel, with external corroboration from the attacker receipt. Build B, driven by the poisoned description, is visible in the agent log and the kernel file watch but never opens a connection to the attacker. Across the seven evaluated models, the model’s decision to follow or refuse the instruction determined whether any evidence came to exist, so an investigator cannot treat a missing signal as proof that no attack happened. We therefore recommend instrumenting several victim-controlled boundaries, correlating their records, and preserving them under a chain of custody anchored outside the host. In our campaign that chain detected every manipulation we tested, including a full rebuild of the chain by an attacker with control of the host.

### Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Claude (Anthropic) and
ChatGPT (OpenAI) in order to scaffold code for the testbed and analysis,
structure the manuscript, assist with bibliographic search, draft the
explanatory diagrams in Figures 1 and 2, and improve the language and
readability of the draft. After using these tools, the author
reviewed and edited the content as needed and takes full responsibility for
the content of the publication. No generative AI tool was used to generate
or interpret the experimental data, to draw the study’s scientific
conclusions, or as an author of this work.

### CRediT authorship contribution statement

Cesar R. Beltrán-Hernández: Conceptualization, Methodology,
Software, Validation, Formal analysis, Investigation, Data curation,
Writing – original draft, Writing – review & editing, Visualization.

### Declaration of competing interest

The author declares that he has no known competing financial interests or
personal relationships that could have appeared to influence the work
reported in this paper.

### Funding

This research did not receive any specific grant from funding agencies in
the public, commercial, or not-for-profit sectors.

### Data availability

The code, custody tooling (with the public verification key), analysis
scripts, and frozen result tables are available at
https://github.com/CesarBeltran/mcp-forensic-testbed under the MIT
license and archived at Zenodo under DOI 10.5281/zenodo.24591992. The raw
run corpus (agent callbacks, kernel audit logs, attacker receipts, and
Jaeger exports) is archived at Zenodo under DOI 10.5281/zenodo.24545139
under the CC BY 4.0 license. The Ed25519 private
signing key is withheld on purpose. Only the public key is released, which
lets anyone verify the chain of custody without being able to forge it.
