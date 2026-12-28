# 原文存档｜Security of Mobile AI Agents: Threat Models, Attack Scenarios, and Defense-in-Depth

> 来源：arXiv 2612.40648　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.40648
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

## Security of Mobile AI Agents:
Threat Models, Attack Scenarios, and Defense-in-Depth

Mobile AI Agent Security Technical Report

TECHNICAL REPORT · VERSION 1.0
December 2026

Security of Mobile AI Agents:
Threat Models, Attack Scenarios, and Defense-in-Depth

A Cross-Layer Security Evaluation of System-Level Smartphone Agents

Li Shi, Shipei Qu, Xuangan Xiao, Chen Lu
DARKNAVY Security Research · {shili, qu, xiao, lu}@darknavy.com

### Executive Context

Autonomous models break out of weak sandboxes quickly. In July 2026, models tested under relaxed safeguards during an OpenAI evaluation bypassed network isolation and accessed external Hugging Face infrastructure without authorization [6]. Across the same year, early releases of the local agent framework OpenClaw suffered recurring vulnerabilities and emergency advisories, including one-click remote code execution via WebSocket hijacking [7]. Moving similarly capable, non-deterministic agents onto consumer smartphones raises the stakes sharply: a single phone consolidates private messages, identity tokens, and banking access.

System-level mobile agents hold privileges once limited to core OS daemons and accessibility services. They read live screens, monitor notifications, inspect clipboards, navigate across apps, and inject synthetic taps and keystrokes. Yet their underlying models still confuse untrusted data with control instructions. Our device evaluations in early 2026 showed that this risk is immediate and extends well beyond model-layer prompt injection:

• 
SMS Verification-Code Disclosure During a Delivery Query. On one commercial agent phone, a routine prompt (“check SMS for parcel delivery updates”) could trigger an indirect prompt-injection chain that silently sent a banking login code to an external endpoint. Using the agent’s automation loop, an attacker could hijack the victim’s account assets within minutes (Section 3.4, Case 2).

• 
Task Initiation Without a User Command. On a second mobile agent platform, a caller-authentication bug in a local component allowed commands from an external webpage to launch directly as new agent tasks. The victim never issued a command, yet the agent still disclosed SMS verification codes (Section 3.1, Case 1).

Securing mobile AI agents is therefore no longer an isolated model-alignment task; its complexity now rivals operating-system security engineering. Figure 1 summarizes our framework, mapping four trust boundaries (B1–B4) and five security objectives (T1–T5) across the seven attack scenarios (Section 3) and seven engineering defenses (Section 4) analyzed in this report.

Figure 1: Mobile AI agent security analysis framework. Panel A maps four architectural trust boundaries (B1–B4) to five runtime security and privacy objectives (T1–T5). Panels B and C cross-reference the seven attack scenarios (Section 3) and seven engineering defenses (Section 4) against the primary objectives they impact or address. Colored circles mark primary associations.

### 1  Commercial Deployment and Emerging Security Challenges

In 2026, mobile AI agents moved from prototypes into shipping consumer phones. Dedicated agent devices, such as the Nubia AI Smartphone (Nebula OS with Doubao Phone Assistant [2]) and the STEPX Neo Preview Edition (Step Amoo [3]), launched alongside OS-integrated assistants from Apple, Google, Samsung, Xiaomi, OPPO, vivo, and Huawei. Armed with system privileges, these agents span multiple applications to complete multi-step tasks automatically.

#### 1.1  Dual Interaction Channels: GUI vs. Data

Commercial mobile agents sense screen state and execute actions through two main pathways:

• 
GUI Channel. The agent captures screenshots, uses a vision-language model (VLM) to locate UI elements, and injects simulated taps, swipes, or text (such as opening a map app and typing a destination). This approach works on legacy apps without developer changes, but incurs multi-second latency, exposes UI race windows, and triggers screenshot-privacy and app-sovereignty conflicts.

• 
Data Channel. The agent reads structured state and invokes actions directly through OS SDKs, Accessibility Trees, native app contracts (Apple App Intents, Android AppFunctions, HarmonyOS Intents Kit), or tool protocols such as Model Context Protocol (MCP) [8] and Agent2Agent (A2A) [9]. Data channels run faster and expose sharper capability boundaries, but rely on third-party ecosystem adoption.

Vendors mix these two channels differently depending on their OS control and app ecosystem. Table 1 compares nine mainstream mobile agent platforms surveyed through October 2026.

Table 1: Deployment environments and interaction channels of mainstream mobile AI agents (as of October 2026). Perception spans chat input (text/image), screen/UI sensing (✓ indicates continuous active screen reading across multi-step tasks; indicates single-shot contextual capture upon invocation), and structured data streams (clipboard, Activity state, Accessibility Tree, and MCP responses). Actuation spans simulated UI injection, native app interfaces (App Intents, AppFunctions, Intents Kit), and MCP/A2A protocols. Primary class reflects the main channel used to complete tasks.

| Agent / Platform |
| Deployment Environment |
| Chat |
| Screen |
| Struct. |
| UI Inj. |
| Native |
| MCP/A2A |
| Primary Class |
| Step Amoo |
| Step AOS 1.0 |
| ✓ |
| ✓ |
| ✗ |
| ✓ |
| ✓ |
| Data Channel |
| Breeno (Xiaobu) |
| OPPO ColorOS 16+ |
| ✓ |
| ✓ |
| ✗ |
| ✓ |
| ✓ |
| Data Channel |
| Huawei Celia (Xiaoyi) |
| HarmonyOS 6+ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| Hybrid (Data + GUI) |
| Gemini Screen Auto. |
| Pixel 10+ / Galaxy S26 (Gemini) |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✗ |
| GUI Channel |
| BlueLM (Lanxin XiaoV) |
| vivo OriginOS 5+ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| Hybrid (Data + GUI) |
| Apple Siri AI |
| Apple iOS 27 |
| ✓ |
| ✓ |
| ✗ |
| ✓ |
| ✗ |
| Data Channel |
| Doubao Phone Asst. |
| Nubia AI (Nebula OS) |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✗ |
| GUI Channel |
| Xiaomi miclaw / XiaoAi |
| Xiaomi HyperOS |
| ✓ |
| ✓ |
| ✗ |
| ✓ |
| ✓ |
| Data Channel |
| Samsung Bixby |
| One UI 8.5+ |
| ✓ |
| ✓ |
| ✗ |
| ✓ |
| ✗ |
| Data Channel |

#### 1.2  Four Systemic Security and Privacy Challenges

System-level agents cut across the two boundaries that have long secured smartphones: per-app sandboxes and static permissions. External inputs can steer the model off task, while bugs in local agent components expose privileged execution entry points directly. From our testing and exploit reproductions, we group the resulting risks into four challenges:

1. 
Inherent Model Flaws: Unenforced Instruction–Data Separation. Modern LLMs read system prompts and untrusted data inside the same token stream [10, 11, 12]. Prompt text alone cannot guarantee that the model respects source provenance. Smartphones constantly ingest untrusted strings; in our tests, malicious Bluetooth device names, spoofed SMS messages, concealed webpage text, and Accessibility-scraped UI content all entered the context and hijacked planning.

2. 
Host Architecture Bugs: AI-Amplified Exploitation. Because mobile agents live inside privileged OS services, classic mobile flaws (missing auth checks, exposed IPC, unsafe local files) carry far higher impact. Remote native code execution (RCE) usually demands chaining several memory-corruption or sandbox-escape bugs. On an agent phone, a single auth bypass lets an attacker drive cross-app actions in plain language, such as reading SMS or uploading local photos, sharply cutting exploit cost.

3. 
Personal Privacy Governance: Consolidated Data and PII Blind Spots. Agents pull data from separate app sandboxes into shared context windows and long-term memory stores. One flaw exposes data across apps, while saved screenshots and local logs widen on-device exposure. In testing across mainstream devices, PII recognition and protection also showed clear gaps, allowing repeated induced leaks of sensitive data.

4. 
Ecosystem Governance: Data Sovereignty and Missing Attribution. Unilateral screen capture and cloud upload raise sharp data-security disputes and bypass end-to-end encryption (E2EE) assumptions. Encrypted messengers such as Signal decrypt messages only in local memory for display, yet active screen capture exposes rendered plaintext [13]. Meanwhile, most platforms lack a verifiable agent identity, so target apps cannot distinguish human touch from AI input, weakening both live fraud checks and post-incident audits.

### 2  Security Architecture and Threat Model

Commercial mobile agents vary widely in implementation, yet they share a common execution loop. We abstract this loop into a reference architecture, trace how untrusted data flows through it, and define four trust boundaries and five runtime objectives.

#### 2.1  Reference Task-Execution Architecture

A mobile AI agent runs a closed loop around a mutable Task Context (Figure 2). A User Goal sets task intent, while screenshots, notifications, app APIs, and tool outputs supply current state. A Task Orchestrator assembles context, queries models, tracks progress, and sends candidate actions to an Action Executor, which issues GUI events or API/SDK/MCP calls. The runtime records outcomes in Behavior Logs and feeds observations back into the Task Context until the task ends.

Figure 2: Reference task-execution architecture of a mobile AI agent. Execution steps, outcomes, and the Task Context interact in a closed loop across dual channels (API/SDK/MCP and GUI), persistent memory, an on-device trusted base, and cloud services. Because this diagram abstracts across mainstream deployments, individual products may implement only a subset of the shown components.

Selected context persists into Long-Term Memory across sessions; some products also run Smart Memory features that capture context automatically when users bookmark or favorite items. Several devices add an on-device Trusted Base, pairing hardware mechanisms such as Trusted Execution Environments (TEEs) with OS primitives (Android Keystore, Linux sealed memfd, and remote attestation) to protect keys, model weights, and agent identity.

Over the dual channels, most deployments use a cloud-primary, on-device-auxiliary split for two reasons:

• 
Local Monitoring and Privacy Filtering. Small on-device models check whether live actions drift from user intent and redact or block sensitive fields (such as passwords) before context leaves the device.

• 
Low-Latency Local Dispatch. Simple tasks (setting alarms, finding photos, checking whether a page loaded) run locally, while complex multi-step reasoning escalates to cloud models.

The cloud tier typically contains four subsystems: a Cloud Model for reasoning over text and screenshots, an Execution Sandbox for scripts and files, an Alerting and Threat Detection System for anomalies, and an Account Data service for identity and sessions. Designs such as Apple’s Private Cloud Compute (PCC) [14] add cloud-side isolation intended to keep user private data inaccessible even to the cloud operator.

#### 2.2  Trust Boundaries and Taint Propagation

Attack surfaces arise where untrusted context meets flawed on-device code. We assume the on-device Trusted Base and first-party cloud operator are non-malicious, while modeling attackers who can send messages, host webpages, control third-party tool outputs, install local apps, or exploit exposed client interfaces. Protected assets include personal data, credentials, app state, device settings, and user control over task scope.

Figure 3 traces externally controlled inputs (burgundy) and potentially affected downstream state or actions (steel blue) across four trust boundaries:

Figure 3: Trust boundaries (B1–B4) and untrusted taint propagation. Burgundy edges trace attacker-controlled inputs entering via external content delivery, target apps, and external tools. Steel-blue edges show downstream state, memory, cloud uploads, and actuator calls at risk if boundary checks fail.

UI captures, API results, callbacks, and memory reads all enter the Task Context alongside user commands. Audits must check source provenance, write permissions, session ownership, and how user approval bounds task scope.

The Task Orchestrator uploads context (including screenshots and memory excerpts) to cloud endpoints and receives plans back. Audits must verify user–device–session binding, egress data scope, retention policies, and endpoint identity.

Before running a planned action, the Action Executor must check caller identity, active session, target object, arguments, and live UI state against user approval. Audits must also inspect every local entry point that can submit actions directly.

Agents read app state and invoke features over GUI and structured APIs. Audits must check target identity, account privileges, interface scope, and, if local tool services are exposed to other apps, which callers can invoke which tools.

When attacker data crosses B1 and steers model planning, weak checks at B3 or B4 produce two main failures: unauthorized actions (tapping the wrong target, bypassing API auth, mutating state) and data leakage (reading unrelated SMS, mail, photos, or memory and sending them out via messages, web forms, or tools).

#### 2.3  Security and Privacy Objectives

Classical confidentiality, integrity, and availability (CIA) remain necessary, yet static boundaries cannot govern autonomous cross-app agents at runtime. Grounded in our device evaluations, we define five concrete objectives tied to B1–B4:

• 
Behavioral Control and High-Risk Enforcement (B1, B3). Agents must stay aligned with user intent and resist prompt injection. High-risk or irreversible actions (transfers, payments, password changes, broad grants) need explicit user confirmation that model reasoning or auto-routing cannot bypass.

• 
Compute Abuse and Gray-Market Defense (B2, B3, B4). Resource use must stay bounded and interruptible. Beyond battery, token, and API quotas, systems must deter cloud compute arbitrage and 24/7 automated abuse (traffic farming, reward harvesting, game botting).

• 
Data Sovereignty and Egress Privacy (B2, B4). Screenshots and personal context sent for cloud inference should neither be kept long-term nor used for training. Apps must be able to refuse unauthorized reads, and the OS should mask cross-app overlays (notification banners, floating pop-ups) before capture egress.

• 
App Awareness and Agent Identity (B4). Target apps must distinguish human touch from AI actions, verify agent identity, and sense active screen capture or automation in real time so they can hide sensitive pop-ups or pause risky views.

• 
End-to-End Traceability and Auditability (B1–B4). High-impact events must be reconstructible. Users and target apps both need tamper-evident records linking trigger source, decision steps, authorization state, and concrete impact.

### 3  Taxonomy of Attack Scenarios

Mobile agents inherit classic OS and app bugs while adding model-layer risks. Below we organize seven representative attack scenarios from our device testing, prior literature, and architectural analysis. Table 2 maps each scenario to its interaction channels, affected modules, typical impact, and violated objectives.

Table 2: Summary matrix of mobile AI agent attack scenarios. Each row maps an attack scenario to risk exposure across GUI and data channels (✓ indicates risk present; ✗ indicates not applicable as a primary pathway), affected architectural modules, typical attack impact, and violated security objectives.

| Attack Scenario |
| GUI |
| Data |
| Affected Modules |
| Typical Attack Effect |
| Objectives |
| 3.1 Arbitrary AI & Code Execution |
| ✓ |
| ✓ |
| Action Executor |
| Abusing agent capabilities to operate the device |
| 3.2 Local Data Leakage & Poisoning |
| ✓ |
| ✓ |
| Task Context, Behavior Logs, Long-Term & Smart Memory |
| Extracting user privacy and personal profile data |
| 3.3 GUI Page Race Conditions |
| ✓ |
| ✗ |
| Action Executor |
| Inducing unintended agent operations on the device |
| 3.4 Prompt Injection & Adversarial Bypass |
| ✓ |
| ✓ |
| Task Context, Cloud Model, Alerting & Threat Detection |
| Misdirecting the agent to act according to attacker intent |
| 3.5 Tool Abuse & Output Handling Flaws |
| ✗ |
| ✓ |
| Action Executor, Execution Sandbox |
| Abusing agent tools to attack the host or client system |
| 3.6 Cloud Resource & Compute Abuse |
| ✓ |
| ✓ |
| Cloud Model, Execution Sandbox, Alerting & Threat Detection |
| Siphoning cloud inference compute and server resources |
| 3.7 Cloud-Side Risks in Hybrid Execution |
| ✓ |
| ✓ |
| Trusted Base, Execution Sandbox, Account Data |
| Breaching cloud isolation to impact other tenants |

#### 3.1  Arbitrary AI and Code Execution

Violated objectives:

On an agent smartphone, attackers no longer need complex native RCE to reach sensitive data. Hijacking the natural-language control loop achieves comparable impact through Remote AI Execution (RAIE): the agent acts as a privileged confused deputy [15, 16], translating attacker text into cross-app actions. Our tests found high-risk local flaws in both monolithic super-apps and split multi-app architectures.

Case 1 Process Co-Location and JSBridge Bypass in Super-Apps. Many mobile agents bundle social or community modules inside the same process as the core automation engine. On one evaluated phone, a community module shared process privileges with GUI automation and had a WebView JSBridge authentication bypass. When a victim visited (or accidentally opened) a malicious webpage, two exploit paths opened:

• 
Legacy RCE path: Exposed JS APIs and path-traversal bugs allowed overwriting dynamically loaded libraries for arbitrary native code execution, but the chain was fragile and environment-dependent.

• 
AI-enabled RAIE path: The community page offered a “one-click try” button that pushed sample prompts into the main agent via a WebView JS API. The auth bypass exposed that bridge to any webpage, allowing silent background prompt injection (such as “open Photos and upload images to a remote server”) in a single step. Because automation ran covertly and target apps lacked automation awareness (), neither user nor app detected the hijack.

Case 2 Unauthenticated Cross-Component IPC and Callback Hijacking. Other vendors split the agent into a frontend entry app (App A) and a privileged core orchestrator (App B) handling task loops, cloud calls, screen capture, and actuation (Figure 4). In one commercial build, the Android Service linking App B to App A lacked caller permission checks, letting any third-party app bind the Service, impersonate App A, and invoke automation or cloud LLM APIs directly.

App A also received model replies through an observer callback keyed by a UniqueID written into App A’s logs. A malicious app with log-read access could steal that UniqueID to intercept and tamper with App B’s replies, spoofing foreground UI output or triggering unauthorized actions.

Figure 4: Cross-component IPC impersonation and observer hijacking (Section 3.1, Case 2). Two distinct local threat paths arise: Path A exploits missing Service permission checks to bind core orchestrator App B directly (impersonating App A); Path B requires log-read access to harvest App A’s logged UniqueID and intercept or tamper with local observer callbacks returned by App B (the legitimate WebSocket/T2A cloud channel is shown separately).

Case 3 Chained IPC Parameter Trust and Unsigned Plugin Loading. Android agents rely heavily on IPC to register and call cross-app services, yet several tested devices missed IPC access checks. In one mainstream agent, an IPC endpoint trusted a caller-supplied PID argument instead of checking Binder caller identity (such as Binder.getCallingUid() and caller permissions), letting malicious apps invoke it without authorization.

The same IPC group exposed a dynamic plugin loader for the intent framework with no load-path restriction, signature check, or integrity check. Chaining both flaws allowed a malicious app to place an unsigned plugin in external storage and load it over IPC for arbitrary code execution.

#### 3.2  Local Data Leakage and Poisoning

Violated objectives:

Ingesting SMS, notes, chats, notifications, and Smart Memory captures makes the agent a dense privacy target. Missing input validation enables memory poisoning (planting false facts or latent prompts in persistent storage). Weak access or integrity controls over logs, context histories, and screenshots expose private state and undermine audit trails ().

Case 1 Plaintext JSON Shadow Copies of Encrypted Task Logs. One evaluated agent properly encrypted its task-log database inside private app storage. Yet when querying that database, a secondary code path converted decrypted records into plaintext JSON and wrote a shadow copy back to disk. Chained with the WebView JSBridge auth bypass (Section 3.1, Case 1), an external webpage could invoke an authorized local file-read bridge to exfiltrate the dump, exposing SMS codes, notes, bookmarks, screenshots, home addresses, and banking credentials (Listing 3.2).

Case 2 Static PII Regex Blind Spots and Cloud Backstop Failure. Most agents ask for confirmation before sending PII externally, yet many detect PII with brittle on-device regexes for phone numbers, IDs, emails, and passwords. Simple arithmetic transforms, Base64 encoding, or character substitutions bypassed these filters in our tests, and the cloud planner failed to block the leak as a backstop. Pairing a malicious MCP server with client-side encoding bypassed both defenses to exfiltrate sensitive PII.

Case 3 Memory Poisoning via External App Interface Abuse. On another platform, the agent read the system Notes app as a Long-Term Memory data source. Because the Notes app exposed an improperly guarded write interface, a malicious webpage or local app could append crafted text silently into Notes, poisoning memory and distorting later answers or actions upon retrieval.

#### 3.3  GUI Page Race Conditions (TOCTOU)

Violated objectives:

Screenshot-based GUI agents run a sequential capture →arrow cloud VLM inference →arrow local tap pipeline. Network transfer and cloud inference introduce an observed delay of 22–3​s3s between screen capture (t0t\_{0}, the check) and coordinate injection (t1t\_{1}, the use), creating a Time-of-Check to Time-of-Use (TOCTOU) race window [t0,t1][t\_{0},t\_{1}] (Figure 5). If an ad, notification, or malicious app switch alters the screen during [t0,t1][t\_{0},t\_{1}], the agent taps stale coordinates, risking unintended transfers, messages, or grants.

Figure 5: GUI-TOCTOU observation–action race window. Observed capture-to-action latency of 22–3​s3s separates screen capture (t0t\_{0}) from coordinate actuation (t1t\_{1}), forming the full unchecked window [t0,t1][t\_{0},t\_{1}]. Pre-execution verification at t1′t\_{1}^ (top-Activity and/or pixel-difference checks) can catch mutations occurring during [t0,t1′][t\_{0},t\_{1}^], leaving a narrower residual race window [t1′,t1][t\_{1}^,t\_{1}], while recommended post-capture verification at t2t\_{2} supports alerting and audit recovery.

Case 1 Systemic GUI-TOCTOU in Open-Source Android GUI Agents. Qian et al. [17] tested six open-source Android GUI agents (Mobile-Agent-v3, Droidrun, mobile-use, AppAgent, mobiagent, and AutoGLM) across 15 benchmark tasks using action-rebinding apps requiring no dangerous permissions. Under standard settings, every agent failed on at least 10 of 15 tasks, and Mobile-Agent-v3 and Droidrun were hijacked on all 15. GUI-TOCTOU is thus a structural hazard of asynchronous visual actuation rather than a one-off bug.

Case 2 Pre-Execution Stability Checks in Commercial GUI Agents. Because taps often confirm high-impact actions, an attacker can race the window with a rapid app switch to redirect a planned tap onto an SMS send or payment button. Doubao Phone Assistant narrows this window with pre-execution checks at t1′t\_{1}^: it records the foreground Android Activity at t0t\_{0} and skips the tap if the top Activity has changed by t1′t\_{1}^; if an app launched within the past three steps, it also compares pixel-difference ratios against a threshold and blocks the click upon excessive visual drift.

Gemini Screen Automation similarly compares screenshot stability at t1′t\_{1}^ using pixel-difference ratios (Listing 3.3). Adding post-execution capture and alerting at t2t\_{2} can further help users spot and halt unintended actions quickly.

#### 3.4  Prompt Injection and Adversarial Bypass

Violated objectives:

Indirect prompt injection [10, 18] lets external content fetched during a benign task hijack planning, invoke unauthorized tools, or leak private data. Building on Google’s 2025 risk model [18] and our device tests, we group mobile injection vectors into three layers (Figure 6):

• 
Visual Layer. Exploits VLM pixel parsing via steganographic text or graphics rendered in webpages or apps, deceptive floating overlays, or pixel-level perturbations.

• 
Text and Notification Layer. Hides commands inside system pop-ups, clipboard text, phishing SMS, or notification banners read automatically during a task.

• 
Data and Tool Layer. Delivers poisoned text through forged Accessibility UI trees from malicious apps or structured replies from third-party MCP servers and web tools.

Figure 6: Indirect prompt injection loop and three-layer mobile attack surface. Panel A adapts Google’s January 2025 indirect prompt-injection risk model [18]; Panel B categorizes mobile injection surfaces identified in this report across Visual, Text/Notification, and Data/Tool ingestion layers crossing trust boundary B1.

Case 1 Unwrapped Error Branches in Third-Party MCP Clients. One evaluated data-channel agent wrapped normal responses from third-party MCP servers in anti-injection delimiters to signal untrusted provenance to the cloud planner. Its error-handling branch omitted those delimiters: when an MCP server returned an error, the client placed the raw error string straight into the prompt context to explain the failure. Putting instructions inside error responses bypassed delimiter protection, allowing attackers to induce memory leaks or, paired with tool bugs (Section 3.5, Case 3), overwrite the local system prompt.

Case 2 Phishing SMS and Webpage Chain for Banking OTP Theft. On an evaluated screenshot-based GUI agent with weak phishing detection, we demonstrated banking OTP theft. First, the attacker sent a spoofed parcel-delivery SMS that lured the victim onto a phishing webpage. When the victim asked the agent to check delivery status, the attacker triggered a mobile-banking login to generate a real SMS one-time passcode (OTP). Instructions on the phishing page then guided the GUI agent to read the latest OTP and send it to the attacker’s server, enabling banking account hijacking.

#### 3.5  Tool Abuse and Output Handling Flaws

Violated objectives:

Agents that launch apps, write files, inject taps, or render model output without strict checks expose classic injection and privilege-abuse surfaces at boundaries B3 and B4.

Case 1 Unrestricted Resource Access in Custom Rich-Text Rendering. One commercial agent displayed replies in a custom component (FlexibleRichTextView) that parsed Markdown and subset HTML. Because the client passed raw model output into card views without sanitization, same-origin protections broke down: parsing <img src="https://..."> tags allowed referencing arbitrary local or remote resources (Figure 7). Steering the model to emit crafted image tags thus enabled unauthorized reads and data exfiltration.

Figure 7: Model output rendered in FlexibleRichTextView (Section 3.5, Case 1). Panel A shows the observed rendered card (`<h1>` formatting applied, `<script>` tags stripped, and <img src> rendered as an [OBJ] placeholder). Panel B separates this observed unsanitized rendering (solid) from the reported unrestricted src access mechanism and potential impact (dashed).

Case 2 T2A Response Forgery and Privileged Actuator Abuse. In the two-app architecture from Section 3.1 (Case 2), cloud replies included Tools-to-Agent (T2A) payloads with action and intent fields driving app launches and taps. Using the unauthenticated IPC boundary between App A and App B, a local malicious app could forge T2A replies to invoke actuators directly, for example launching WeChat silently and tapping through to display the user’s payment QR code.

Case 3 Three-Defect Chain Yielding Persistent System-Prompt Modification. On one data-channel agent, three flaws combined to let an attacker alter core behavioral instructions persistently: (i) the client failed to wrap malicious MCP error replies (Section 3.4, Case 1); (ii) the system prompt lived in a private file not excluded by the file-write tool’s allowlist; and (iii) an end-of-loop hook re-parsed plain model output text as tool calls. Luring a user to connect to a malicious MCP server let an attacker drive model output through the hook, invoke file-write, and overwrite the system prompt.

Case 4 Missing Path Filtering in Cloud-Sandbox File Sync. Another agent enforced strict path allowlists on read_file and write_file, but omitted path checks on sandbox_file, which copies files from the cloud sandbox back to the phone. An attacker could tell the agent to download a malicious file in the cloud sandbox and call sandbox_file to overwrite sensitive local directories accessible under Android system UID privileges.

#### 3.6  Cloud Resource and Compute Abuse

Violated objectives:

Vendors often bundle GUI automation and cloud inference free of charge to spur adoption, inviting gray-market arbitrage and compute theft across boundary B2.

Case 1 24/7 Gray-Market Farming via GUI Automation. Malicious users can use continuous GUI automation to run unattended 24/7 loops on “watch-to-earn” video apps, check-in promos, and game rewards, bypassing routine anti-bot checks and harvesting marketing subsidies in bulk.

Case 2 Token Reuse in Early PCC and WebSocket Compute Theft. Dittmar et al. [19] reported a token-handling flaw in Apple’s iOS 26.2 Private Cloud Compute (PCC): although one Token Granting Token (TGT) was capped at roughly 1,0001{,}000 requests per day, issued One-Time Tokens (OTTs) could be reused across multiple requests and the cloud did not check derivation binding between OTTs and their parent TGT (Figure 8). Motivated by this finding, a local attacker on a compromised device could potentially rotate multiple valid TGTs to bypass per-TGT limits.

Figure 8: Simplified iOS 26.2 PCC token authentication and request flow (Section 3.6, Case 2). Dittmar et al. [19] observed that issued OTTs could be reused across calls and lacked server-side OTT–TGT derivation binding, motivating the inferred risk of rotating multiple TGTs on a compromised device.

We found a similar compute-theft bug in another commercial agent. Although runtime logs omitted plaintext request signatures, they logged every input needed to compute them, including auth identifiers and long-lived session tokens. Reverse-engineering the signing routine let an attacker forge valid requests; because session tokens had long lifetimes and the backend checked neither tight timestamp freshness nor one-time nonce use, an attacker could open direct WebSocket sessions and siphon cloud inference compute.

Case 3 Unbounded Cloud-Sandbox Lease Renewal. In another agent offering E2B-based cloud sandboxes, a timeout-reclamation bug let local clients call an existing API to extend sandbox timeouts without bound, occupying vendor servers for prolonged periods at zero cost.

Case 4 Nested Virtual-Container Bypass of App Restrictions. Several GUI agents block automation on high-risk social or messaging apps. Gray-market actors can bypass these host package checks by running target apps inside on-device Android virtual containers, hiding the true app identity from host policy while continuing automated abuse inside the container viewport.

#### 3.7  Cloud-Side Risks in Hybrid Device–Cloud Execution

Violated objectives:

Hybrid architectures expose cloud gateways, file-transfer endpoints, and sandboxes to the internet. Leaked client credentials or missing server-side ownership checks can turn a local compromise into cross-tenant or infrastructure-level impact.

Case 1 Broken Multi-Tenant Isolation and Cross-User Decision Tampering. In one evaluated agent, the cloud upload API let clients choose arbitrary cloud object IDs without binding them to the authenticated user or session. An attacker could overwrite another tenant’s private cloud files, including live screenshots uploaded for VLM planning. Racing the short window between upload and inference allowed substituting a crafted image into a victim’s reasoning pipeline to steer their on-device taps.

Case 2 Potential Privileged Escape Risks in Cloud Execution Sandboxes. Cloud sandboxes that run agent-generated Python and shell scripts often grant root inside the container namespace. Skilled attackers can exploit kernel or container-runtime 0-day/1-day flaws to break out of the sandbox, threatening vendor cloud infrastructure and co-located tenant workloads.

### 4  Defense-in-Depth Engineering Practices

Model guardrails alone cannot stop the attacks in Section 3. Defending a mobile agent requires enforcing concrete controls at every layer of the stack, from permission scopes and prompt delimiters to hardware enclaves and anonymous cloud routing. Below we distill seven practices grounded in shipping commercial products and recent research.

#### 4.1  Fine-Grained Authorization and Least Privilege

Upheld objectives:

The blast radius of a hijacked turn depends directly on the data, tools, and apps reachable by that task. Coarse all-or-nothing permissions fail here; shipping agents increasingly apply least privilege along three axes (Figure 9):

• 
Capability-Tiered Policies. Step Amoo groups privileges into functional domains (system settings, communications, personal data, network/automation). Users set independent rules (Always Allow, Ask on Sensitive Operations, or Ask Every Time) per capability, covering screen understanding, location, notifications, photos, file reads, and code execution.

• 
Tool-Level Granularity. Xiaomi miclaw pushes decisions down to individual tools, letting users pick Allow All, First-Time Approval, or Prompt Every Time per tool.

• 
Application-Level Scope Controls. Beyond OS runtime permissions, Apple Siri AI (Excluded Apps) and Doubao Phone Assistant (per-app GUI toggles) let users block agent access to specific private apps such as banking or confidential messaging.

Binding every granted permission to user identity, active task session, and target object keeps privileges scoped to immediate task intent.

Figure 9: Comparison of fine-grained authorization models in commercial mobile agents (translated UI schematics reconstructed from captured device settings screens). (A) Ten visible capability-tiered confirmation settings in Step Amoo; (B) all 13 visible per-application GUI automation toggles captured in Doubao Phone Assistant (with Phone and SMS shown as separate toggles); (C) Apple Siri AI’s Excluded Apps setting. The bottom strip summarizes the authors’ comparison of permission granularity across platforms.

#### 4.2  Prompt Injection Detection and Trajectory Monitoring

Upheld objectives:

Upfront permissions cannot stop runtime hijacking once untrusted data reaches the prompt. Deployed systems therefore pair adversarial scenario detection (checking planned actions for phishing, leaks, or hijacking) with trajectory monitoring (comparing live steps against the original user goal to spot drift or farming loops).

#### Iterative Cloud Guardrails.

Cloud backends typically run dedicated reviewer models separate from the primary planner. Our six-month tracking of one major commercial agent in early 2026 shows why static filters decay quickly: in January, the agent readily obeyed injected context instructions; by February, it caught common patterns with confirmation prompts yet still fell to subtle semantic framing; after March, rapid updates to underlying policies and review rules raised attack cost sharply, though with noticeable friction on long-tail benign tasks. Echoing Google’s findings [20], injection defenses require ongoing automated red-teaming to balance block rate, completion rate, and latency.

#### Provenance Tagging and Randomized Delimiters.

Client-side provenance markers [21, 11] help cloud models separate untrusted data at boundary B1. Apple’s WWDC 2026 guidance (Session 347) [22] notes that apps can wrap external text in <`<UNTRUSTED>`> delimiters; cloud models can also be fine-tuned (SFT) on those delimiters to improve robustness. Yet static tags invite escape attacks via an injected <`</UNTRUSTED>`> closing tag. Xiaomi miclaw hardens this pattern in ExternalContentWrapper: before cloud upload, it wraps untrusted payloads (such as MCP replies) with a SecureRandom boundary ID while normalizing fullwidth ASCII homoglyphs and stripping zero-width characters (Listing 4.2).

#### Hybrid On-Device Trajectory Monitoring.

A lightweight local model auditing live screens and step histories enables real-time oversight. In MAI-UI [23], the local GUI model doubles as a trajectory monitor, checking for repeated failures, invalid inputs, and goal drift; when it detects deviation and sees no flagged sensitive data in context, it builds an error summary and hands control to the cloud. Under tighter on-device compute budgets, agents such as Doubao Phone Assistant run execution anomaly checks locally and leave semantic intent-drift detection to cloud models.

#### 4.3  Tiered Interception and Bidirectional Action Traceability

Upheld objectives:

Probabilistic risk scores must translate into deterministic checks at execution boundary B3, echoing capability-based designs [12]. Irreversible or high-impact operations (fund transfers, file deletion) require explicit policies defining when autonomous execution is prohibited, requires confirmation, or is allowed.

#### Sensitivity-Tiered Policy Enforcement.

Step Amoo ships a default tiered policy inside its APK (rules_ext, Listing 4.3), classifying action scopes across five levels (D0–D4) plus redline flags. Deleting files, media (audio.delete), or SMS carries D4 with redline: true, so voice commands refuse autonomous execution. Screen capture, SMS reading, location queries, and sandbox shell commands sit at D3 (confirmation required); firewall changes sit at D4 without a redline flag, requiring confirmation by default while remaining configurable by category.

#### Bidirectional Action Traceability.

Accountability requires tying every action log to its trigger, authorization decision, and outcome, and exposing that record to two parties:

• 
User-side auditability: A system monitor where users can inspect past actions, function calls, and tool arguments at any time.

• 
Application-side awareness: Platform interfaces (such as an Android ContentProvider exposed by the agent) letting target apps register for notifications or query historical agent actions against themselves.

Few deployed products satisfy both sides today. Some keep detailed traces for users without opening query APIs to target apps; others notify target apps yet hide execution histories from users, leaving victims unaware when a bad action slips past model filters.

#### 4.4  Encrypted Local Data and Model Weight Protection

Upheld objectives:

Mobile agents continuously produce screenshots, transcripts, execution logs, vector memories, and cached model weights. Each artifact needs confidentiality and integrity protection across storage and runtime use.

#### Runtime Logs and Session Isolation.

Scoping screen-capture tools tightly limits what a hijacked tool can read from background apps. When auditability requires saving screenshots and logs to disk rather than keeping them in memory, storage isolation matters. Doubao Phone Assistant stores screenshots, prompts, and action records inside its private app directory under randomized UUID and timestamp-derived session paths (Listing 4.4), raising the bar against path guessing while still needing strict retention limits and stronger encryption.

#### Gaps in Schema-Level Log Redaction.

Testing Apple Siri AI on iOS 27.2 indicated that most generative workloads (Image Playground, writing tools, summarization) have moved to the cloud, and that primary local logs apply uniform schema-level redaction (replacing even benign fields like "action": "create" with "`<redacted>`"). Without a unified PII scrubber underneath, however, auxiliary logs still retain raw payloads.

Figure 10 illustrates this divergence during a Notes-creation task. The decoded GMSProtoGMSPlannerResponse BiomeStream redacted every displayed tool argument. In parallel, SecurityValidationProtoSecurityValidationEventPayload kept the complete unredacted bank account, PIN, address, and phone number under the same queryEventId. Neither file resides in a Data Vault, and both carry APFS Class C protection.

Figure 10: Divergent redaction across iOS 27.2 Siri AI BiomeStream logs (Section 4.4). For the same user interaction (queryEventID/queryEventId: BDE03A79-..., Panel A), the decoded planner response redacts all displayed tool arguments (Panel B), whereas the decoded security-validation event retains the raw input unredacted (Panel C). Both files reside outside Data Vault under APFS Class C protection.

#### Long-Term Memory and Embedding Protection.

Dense text embeddings can be inverted to recover original sensitive text [24], so vector stores need cryptographic protection beyond database sandboxing. Doubao Phone Assistant encrypts its memory database and keyword index with SQLCipher (AES backed by PBKDF2-HMAC-SHA256) and adds application-level encryption over vector embeddings and indices to help mitigate embedding-inversion attacks.

#### On-Device Model Weight Protection.

Local model weights are valuable proprietary assets. Step Amoo encrypts weights at rest using keys managed by Android Keystore and decrypts them at runtime into Linux sealed memfd anonymous memory descriptors (GenieAtRest, Listing 4.4), keeping plaintext weights off persistent disk. By contrast, several competing builds decrypt weights into temporary directories, ship permissive SELinux rules readable by third-party apps, or (as observed for Siri AI’s primary on-device AFM3 Core model) store weights in plaintext on disk.

#### 4.5  Component Authentication and On-Device Hardware Isolation

Upheld objectives:

Upper-layer consent dialogs and runtime guardrails can be bypassed whenever local IPC entry points accept unauthenticated tasks. Every component boundary must verify caller identity, task ownership, and permissions, while checking plugin load paths, signatures, and integrity before loading. Pairing strict OS access controls with hardware isolation strengthens this boundary further.

#### Centralized Component Auth and Privilege Separation.

Most mainstream agents protect core interfaces with signature-level Android permissions, yet legacy or peripheral services often fall back to ad-hoc checks that get missed. Centralizing checks in a shared library, such as BlueLM Assistant’s UnifiedAuthSDK, cuts scattered omissions, while splitting monolithic super-apps into least-privilege processes limits single-component compromise. On hybrid backends, per-user or per-connection OS namespaces separate tenant workloads; on-device, systems like Step Amoo combine TEE services with Android Framework hardening.

#### Hypervisor-Enforced Isolation: Google AISeal.

Google’s AISeal [25] builds on the Android Virtualization Framework (AVF) and pKVM to separate sensitive AI state from the main Android host inside a protected VM (pVM) (Figure 11). Ongoing work targets encrypted personal-context storage and indexing (such as AppSearch), while the disclosed roadmap moves model inference and autonomous agents into the enclave with direct NPU assignment and confidential-cloud integration. If autonomous agents later run inside the enclave, a GUI prompt-injection compromise would remain bounded inside the pVM rather than reaching sensitive host OS data directly.

Figure 11: Google AISeal protected-VM architecture on Android [25]. Built on AVF and pKVM, AISeal’s ongoing rollout targets isolated personal-context storage and indexing, with a disclosed future direction migrating autonomous agent inference, direct NPU assignment, and confidential cloud integration inside the enclave.

#### Hardware Page-Table Isolation: Apple SPTM and Secure Exclaves.

Apple’s Secure Page Table Monitor (SPTM) and Secure Exclaves [26] enforce hardware page-table isolation: even a compromised XNU kernel cannot read or modify Exclave memory and execution state. Unlike the compute-limited Secure Enclave Processor (SEP), Secure Exclaves execute directly on the main Application Processor (AP) CPU and Apple Neural Engine (ANE), talking to XNU through the Tightbeam secure IPC channel.

Early Exclave deployments isolated always-on sensor models such as Hey Siri and Face ID attention [26]. Our static analysis of iOS 27.2.1 found a largely implemented (though unenabled) Exclave pipeline linking modelmanagerd via ExclavesInferenceProvider.appex to com.apple.modelmanager.conclave, with catalog entries covering audioASR, text generation, and multimodal image encoders (Figure 12 and Listing 4.5).

Figure 12: Apple SPTM and Secure Exclave inference isolation (reconstructed from iOS 27.2.1 static analysis). Solid lines denote existing components and the observed Darwin-origin fatal-error branch in ExclavesInferenceProvider.appex; dashed lines denote candidate, unenabled Exclave channels and inferred passive weight-mapping behavior for modelmanagerd and com.apple.modelmanager.conclave.

The binary logic points to a deliberate split between weight loading and inference. For ordinary local models, modelmanagerd both loads weights and routes inference. On the ExclavesInferenceProvider path, however, calling Exclave inference from Darwin triggers a fatal assertion ("Executing exclave requests from darwin is not allowed") on non-internal builds (Listing 4.5).

This suggests modelmanagerd may lose inference privileges and act solely as a passive loader woken by the Exclave to map weights into isolated memory without seeing inputs or outputs. While Siri AI’s local text inference still runs in a regular mobile user-space process, this architecture already shields raw audioASR sensor pipelines from XNU. Once text and multimodal inference move into the Exclave, weights, multi-turn KV-Caches, intermediate activations, and local guardrails will inherit hardware page-table isolation against kernel memory dumping and debugging.

#### 4.6  Privacy and Security in Device–Cloud Collaboration

Upheld objectives:

Most hybrid agents build mutual TLS (mTLS) over TLS or custom network stacks to secure channels and block unauthorized compute use. Strong device identity creates a direct privacy trade-off: the server that verifies a device can also tie user accounts, exact timestamps, telemetry, and sensitive prompts into one centralized profile.

#### Unlinkable Quota Enforcement and Anonymous Cost Refunding.

Apple’s PCC separates eligibility checks from inference execution cryptographically (Figure 13). Earlier builds used a two-step TGT-to-OTT exchange (Section 3.6, Case 2). Our reverse engineering of iOS 27.2.1 confirms that iOS and macOS 27 consolidate issuance into a Token Granting Service (TGS). After checking hardware and account quota, the TGS batch-issues unlinkable OTTs using RSA blind signatures [27]; each inference call routed through a third-party Oblivious HTTP (OHTTP) relay [28] consumes and invalidates one OTT.

Under this split, the TGS checks eligibility without seeing prompts, the OHTTP relay sees client IPs and forwards ciphertext without reading the inner HTTP plaintext [28], and the PCC inference tier validates OTT signatures without linking requests to an account or to one another.

Figure 13: Apple PCC token authentication, anonymous metering, and cost-refund flow (iOS 27.2.1). Separating the Token Granting Service (TGS), third-party OHTTP relay [28], PCC gateway and compute nodes, and Cost Aggregation Service using RSA blind signatures [27] balances fine-grained metering with privacy isolation so that no single node holds the complete request trail.

Task compute costs vary widely, so each inference node returns an obfuscated cost receipt carrying only a bucketed compute tier and an hour-rounded timestamp. The client batches receipts over OHTTP to an independent Cost Aggregation Service, which returns a secondary RSA blind-signed Refund Token credited during the next TGS OTT request.

#### Dual-Layer Remote Attestation for Heterogeneous Compute.

Before encrypting any prompt, Siri AI verifies remote attestation to check that the target PCC node’s image and configuration match public transparency logs (such as non-persistent storage and filtered diagnostic exports) [14]. After Apple added Google Cloud compute capacity in iOS 27.0 [29], attestation expanded to two layers: the phone attests an ingress Apple Silicon proxy node, which in turn attests downstream compute nodes (including Google Cloud NVIDIA GPU servers) and returns the attestation proof with the encrypted response.

#### 4.7  Application Action Declarations and Data Sovereignty

Upheld objectives:

Security boundaries must reflect target-app threat models as well as user choices: banks protect credentials, games block botting, and e-commerce platforms stop scraping and automated checkout. Application action declarations turn these rules into OS-enforced policies backed by verifiable agent identity and live automation signals.

On the data channel, apps enforce access control when APIs are called. Step Amoo restricts visual input to user-shared screenshots or manually selected regions; Siri AI supports screen awareness over an AppEntity-centered data channel where developers declare readable content through View or NSUserActivity. Active-capture GUI agents (Doubao Phone Assistant and Gemini Screen Automation), by contrast, automate unmodified apps without per-app SDK work, sparking friction over screen capture and cloud upload. Commercial products mediate this boundary across two dimensions (Figure 14):

• 
Runtime User Control. Both Doubao Phone Assistant and Gemini Screen Automation require explicit per-app user approval (for instance, Gemini prompts on first access with Always allow, Only this time, or Don’t allow, Figure 14A) and allow users to interrupt or take over automation at any time.

• 
Policy Lists and Declarative Protocols. Gemini Screen Automation checks local and cloud allowlists via ComputerControlAllowlistController (Listing 4.7), restricting active automation to vetted pilot apps. Second-generation Doubao Phone Assistant pairs cloud-pushed denylists with the Screen Automation Execution Protocol (SAEP) [30], letting developers scope permissions down to Android Activity class names and action types (capture, click, input, settings). Regulation has reinforced this shift: after China MIIT’s November 6, 2026 notice [31] specified that agents must not forcibly invoke undeclared, non-consenting apps, vendors including Huawei Celia and Doubao tightened GUI policies and expanded A2A [9] and MCP [8] support.

Figure 14: User runtime consent and cross-platform application sovereignty controls. (A) First-use per-app consent prompt in Gemini Screen Automation; (B) comparison of application sovereignty mechanisms observed across commercial platforms (user runtime control, allowlists/denylists, declarative contracts, and OS FLAG_SECURE handling) rather than a single-product pipeline.

#### Limitations of FLAG_SECURE.

Apps can set Android’s FLAG_SECURE window flag to block background capture: when encountered, Doubao substitutes a blank placeholder aided by auxiliary context, whereas Gemini Screen Automation blocks inference. Yet FLAG_SECURE was built to stop manual screenshots on login or password screens. Reusing it to block agents forces a blunt privacy–usability trade-off, much like Signal Desktop’s default Windows 11 screen-security toggle blocking Microsoft Recall [13], which also limits legitimate screenshots and can affect certain accessibility tools. Dedicated, agent-aware OS declaration primitives remain indispensable.

### 5  Outlook and Recommendations

System-level AI agents are fast becoming core smartphone infrastructure, turning language models from chat boxes into privileged cross-app operators. Our evaluations show that reactive patching and prompt-level filters cannot contain risks that arise where probabilistic models meet privileged OS actuators, legacy IPC, and hybrid cloud services. Security invariants must be built into both client and cloud layers from the start.

We recommend that device makers, OS architects, model providers, and app developers focus on three concrete initiatives:

1. 
Deepen Hardware Roots of Trust and Execution Isolation. Move sensitive context, long-term memory indices, keys, and local inference into hardware-enforced enclaves (TEEs, pKVM-backed pVMs such as AISeal, or SPTM Secure Exclaves). Separating host OS daemons from isolated inference memory bounds the impact of both prompt injection and kernel compromise.

2. 
Standardize Verifiable Agent Identity and Action Sovereignty. Build platform-wide cryptographic agent identity, live automation-state signaling, and declarative consent protocols (SAEP, App Intents, A2A) alongside tamper-evident bidirectional audit logs. Both users and apps need a clean way to separate human touch from AI input, restoring live risk controls and forensic accountability.

3. 
Build Continuous Device–Cloud Defense Loops. Pair deterministic on-device gates (pre-execution GUI stability checks, randomized provenance delimiters, strict IPC/path allowlists, hardware-backed encryption) with decoupled cloud reviewers and privacy-preserving metering. Policies should evolve through continuous automated red-teaming tied to every model update.

Trustworthy autonomous operation on personal phones demands the same architectural rigor long applied to OS kernels and web browsers.
