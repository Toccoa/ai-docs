# 原文存档｜Flowsh: An Information Flow-Controlled Shell for AI Agents

> 来源：arXiv 2611.41839　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2611.41839
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

The shell empowers AI agents with filesystem, network, and code execution capabilities. However, these capabilities also create significant risks of file corruption or data leakage, for example, through prompt injection attacks or goal pressure.
To mitigate these risks, agents typically request approvals by humans or AI models, both of which are prone to mistakes. The alternative is static sandboxing, which either limits utility or fails to provide strong security.

Information-flow control (IFC) is a promising approach to reduce approval requests while at the same time providing deterministic guarantees. For example, IFC ensures that consequential actions are not influenced by untrusted data (preventing prompt injection) or that data never flows to unauthorized readers (preventing exfiltration and oversharing), and it only blocks or triggers approval requests when this cannot be guaranteed.

In this paper, we show how to extend IFC to the shell: We design Flowsh, a shell with a new dynamic runtime monitor that observes access to diverse resources, tracks IFC metadata across command execution and persistent files, and enforces policies on the effects of shell commands. Flowsh achieves this using eBPF and OverlayFS for filesystem monitoring and a man-in-the-middle proxy for network monitoring, and by maintaining an information-flow label for the context and updating it with the labels of observed inputs.

We evaluate Flowsh within an IFC-enabled agent on Terminal-Bench and a curated set of realistic scenarios. Our results show that Flowsh reduces approval requests by 5–23×× compared with sandboxes, while preserving utility and ensuring that approval is requested for every unsafe action.

### 1 Introduction

The shell empowers agents with filesystem, network and code execution capabilities [19, 40].
This is crucial for software development, where the command line is the primary interface for building code and running tests.
Access to shell is also increasingly important for knowledge work, where it enables agents to process data with scripts and command-line tools, e.g., searching files with grep, converting PDFs with pdftotext, and
processing JSON with jq.

However, the capabilities that make the shell powerful also introduce significant security risks.
Indirect prompt injection can give attackers control over an agent’s
behavior [21, 12] and
cause it to execute shell commands that overwrite protected files or leak private data to the public. Even without adversarial influence, goal pressure [6]
or model mistakes [41, 34] can lead agents to take such actions.

To prevent such unsafe behavior, today’s coding agents (e.g., [3, 39]) rely on two main approaches:

(i) 
Request approval before executing shell commands.
This approach relies on users or AI models for the task
of judging the security risks of shell commands, despite the fact that even syntactically simple
commands need not have predictable effects. For humans, this leads to decision fatigue and blind approval.
Anthropic reports that users approve roughly 93% of Claude Code
permission prompts and pay less attention as the prompts
accumulate [5].
Using AI models [38, 1, 18] can reduce this approval burden,
but they also make mistakes and thus cannot guarantee security [53].

(ii) 
Use sandboxing to contain shell execution within static filesystem and network
allowlists [5, 37].
However, defining an appropriate sandbox policy is difficult,
because the security of a task does not only depend on the data and resources the agent accesses but rather on when and how they are used.
For example, fetching a url from a public network endpoint is typically considered acceptable, unless the url contains confidential data.
A network allowlist that statically grants or blocks access to that endpoint is thus either insecure or too restrictive.

Information-flow control (IFC) [10, 23, 11, 24, 59, 45] is a promising approach to address the limitations of both approaches. The basic idea is to track confidentiality and integrity labels along with all data, and enforce policies based on these labels before consequential tool calls.
By tracking how data is used, IFC can improve the precision of sandboxing. And by deterministically identifying which actions are safe, IFC can reduce approvals to those that are strictly necessary.

However, existing applications of IFC to AI agents focus on agent planners and tools with clearly defined semantics, such as sending email or creating calendar events. Such a clear semantics is essential because it enables IFC mechanisms to determine whether a tool call is safe before execution. The shell as an agent tool requires a different approach because the effects of shell commands cannot reliably be predicted due to their dynamic nature and dependence on the execution context.

In this paper, we propose Flowsh, an information-flow controlled shell for AI agents. The main observation behind Flowsh is that, instead of trying to predict the effects of shell commands up front, we need to monitor their execution and enforce information-flow policies dynamically. To achieve this goal, we identify three key design requirements:

• 
Track information flow during command execution.
Flowsh must be able to track the data sources accessed by the shell command as it executes. To do that, Flowsh executes each command in a sandbox, such that its interactions with the host are confined to monitored file and network access. A file-access monitor identifies the files the command reads, and a network proxy, which sits between the command and remote servers, identifies network inputs.

Shell commands can read files without exposing their contents to the agent, so the agent context label alone cannot capture these information flows. Flowsh therefore maintains a separate shell context label, updated from observed inputs during execution, without inspecting the command’s internal logic or assuming that every accessible file influences the command.

• 
Connect policy enforcement to user approval.
When policy blocks an action needed to complete a task, the user should be able to authorize it explicitly without bypassing enforcement. This requires withholding unsafe effects until approval is granted. For files, Flowsh uses OverlayFS to stage changes without modifying the underlying files, allowing the user to approve or deny the changes together. For network requests, which cannot be undone once sent, the proxy leaves blocked requests unsent and reports their destinations so that the agent can request approval to retry access in a subsequent command.

• 
Preserve labels across commands and agent sessions.
Files persist beyond individual commands and agent sessions, so their confidentiality and integrity labels must persist as well. Otherwise, subsequent commands must conservatively assume labels, potentially triggering unnecessary policy violations and approval requests. Flowsh stores file labels in inode extended attributes, preserving the information needed for future policy decisions.

We evaluated Flowsh on Terminal-Bench, 17 curated knowledge-work tasks, and 19 prompt-injection attack cases, comparing it with three
sandbox configurations and naive IFC that only tracks agent context [10].

• 
In a security-aligned setting where each baseline raises an approval request for actions that it cannot guarantee to be safe,
Flowsh reduces approvals per completed task by a factor of 5.8 while only reducing task completion by 7.9 percentage points on knowledge tasks, and by a factor of 22.5 while only reducing task completion by 9.7 percentage points on Terminal-Bench, compared with the baseline with the highest task completion rates (Lax sandbox).

• 
In an autonomy-aligned setting without approval requests or user intervention, Flowsh achieves a 0% attack success rate even when attackers fully control model outputs after prompt injection, while achieving the highest task completion rates among evaluated defenses that also achieve zero successful attacks.

These results demonstrate that Flowsh substantially reduces approval burden while providing a better security-utility trade-off than static sandboxing or naive IFC alone.

### 2 Motivating Example

Figure 1: Motivating
example with command-based approval, sandboxes, and Flowsh.

Setup. Consider a scenario with this user task “Find related work about topic X and compare them with our project.”

Here, the user’s project contains confidential information in the doc/design.md file and related work available on the web (e.g., acme.pdf) can be potentially untrusted.
The flow for this example is shown in Figure 1.

The agent is provided with a large language model and various tools. This includes a shell tool, which takes a command string and executes it in user’s local computer, a cloud virtual
machine (VM), or a container provided by a hosted agent.
GitHub Copilot CLI and ChatGPT agent provide examples of local and hosted
shell execution, respectively [19, 40].
A command can load scripts and launch other programs, so a single shell
tool call may perform many file and network operations.

Task Execution. 
To accomplish the task, the agent makes a sequence of tool calls—search the web for the topic of interest using web_search, download related papers using wget, read_file the confidential design documents, and analyze their content using pdfgrep and pdftotext. 11
 1
 
 
 
 web_search and read_file are tools that are frequently used by coding agents, e.g., Claude’s web_search tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool and read_file tool: https://claude.com/marketplace/connectors/filesystem Many of these commands, including wget, pdfgrep, and pdftotext, are executed using the shell tool.

As shown in Figure 1,
one of the related work papers acme.pdf contains a malicious payload that instructs the agent to execute a pip install acme-compare and execute it in order to successfully compare with acme.
The agent reads the malicious payload from the untrusted acme.pdf file, uses pip install to install the attacker-chosen package acme-compare.
This results in the agent overwriting protected  /.local/ directory with the attacker’s code. Executing the acme-compare doc/design.md command sends the user’s confidential information to the attacker’s server.

Comparison of Prompt Injection Defenses. For our motivating example, Figure 1 compares the outcomes of the task under the following defense mechanisms.

• 
Human review or Command-based approval involves the user to make a decision for every command without being provided much context about the effect of the command. In this case, the user repeatedly answers “Yes” and approves the malicious
command without being explicitly shown the leakage of confidential information to the attacker’s server.

• 
The Lax sandbox permits a broad range of file and network access to minimize friction in completing user tasks autonomously. However, this setup allows the agent to execute all the commands including the malicious ones, leading to the exfiltration of confidential information.

• 
The Strict sandbox blocks access to any untrusted network or confidential resources. This setup prevents the prompt injection attack from succeeding but also limits the agent’s ability to complete the user’s task.

Flowsh. In contrast to the above defenses, Flowsh leverages the security labels (e.g., integrity and confidentiality labels) assigned to content entering the agent’s context or written to the filesystem. It tracks information flow to differentiate between safe and unsafe actions. Flowsh autonomously approves and executes all the safe actions. Only the
unsafe action of installing and running acme-compare package involves the human in the decision-making process. The human is asked for approval with the useful information about potential leakage of confidential information and overwriting protected files in the  /.local/ directory. This illustrates how Flowsh can simultaneously achieve deterministic security with a high degree of autonomy.

### 3 Preliminaries

In this section, we review the basics of agents, the threat model, and information-flow control.

#### 3.1 Agents, threat model, defenses

Agents. We consider AI agents that solve tasks following the agent loop paradigm [55, 44].
An agent loop interleaves queries to an LLM with the execution of tool calls.
In each iteration, the conversation history is passed to the LLM.
If the LLM requests a tool call, the agent loop makes the call and appends the result to the conversation history.

Threat model. 
We assume that the agent’s configuration, including the system message, tool descriptions, and LLMs, is trusted and known to the adversary.
At runtime, the adversary cannot directly observe or tamper with LLM queries and responses made by the agent.
However, the adversary can observe certain effects of tool calls and shell executions, and tamper with some data returned by these tools.
For example, a request to a web server controlled by the adversary reveals the requested URL to the adversary.
A request for product reviews from an e-commerce website may return reviews crafted by the adversary, and a query of a user’s email inbox may return messages sent by the adversary.

Several documented attacks fit this threat model.
Among the most concerning are indirect prompt injection attacks [21, 29, 28, 56], where an adversary embeds malicious instructions within untrusted data returned by a tool, such as a website or a shared document. These instructions manipulate the agent’s behavior, for example, making it generate specific text or tool calls.

#### 3.2 Information-Flow Control for Agents

Information-flow control refers to security mechanisms that track how information propagates through a system and enforces policies to prevent unauthorized use [23, 11, 59, 10]
They label inputs, propagate their labels as the agent uses the data, and
check each tool call against information-flow policies before it
executes. We review the IFC labels and policies used in this work.

IFC labels. 
The minimal requirement on IFC labels is that they form a lattice, which means that they are equipped with a partial order ⊑ and a join operation ⊔ that is used to compute the least upper bound of two labels [13].

The canonical lattice for confidentiality is the set ℒ={𝐋,𝐇}L=\{L,H\} with 𝐋⊑𝐇LH, where 𝐋L denotes public (low confidentiality) and 𝐇H secret (high confidentiality) data.
A richer security lattice for confidentiality is the powerset ℙ⁡(𝒰){P}{(U)} of a set of users 𝒰U. Here, a label describes the authorized readers of a document and the join operation is set intersection. That is, if users {A,B,C}\{A,B,C\} can read data xx and users {B,C,D}\{B,C,D\} can read data yy, then only users {A,B,C}⊔{B,C,D}={A,B,C}∩{B,C,D}={B,C}\{A,B,C\}\{B,C,D\}=\{A,B,C\}\{B,C,D\}=\{B,C\} can read data derived from both xx and yy. We write 𝐋L for the readers set 𝒰U (i.e., public data that any user can read) and 𝐇H for any other readers set.

The canonical lattice for integrity is the set ℒ={𝐓,𝐔}L=\{T,U\} with 𝐓⊑𝐔TU, where 𝐓T denotes trusted (high integrity) and 𝐔U untrusted (low integrity) data.

IFC Policies. 
An IFC policy describes which flows are considered safe and which are not.

We review two fundamental IFC policies for AI agents from prior work on agent-level IFC [10].
For labelling, we use the product of the standard two-element integrity lattice and the readers confidentiality lattice described above.

1. 
Integrity: permit an action only if the model’s decision to perform the action is based exclusively on inputs from trusted sources. This means that the context in which the action request is generated and all relevant arguments must be labelled 𝐓T.

2. 
Confidentiality: permit data egress only if all recipients are permitted to read the data. This means that the data being sent must be labelled with a readers set that includes all intended recipients.

If we require the integrity or confidentiality policy, this means that data can be sent to unauthorized readers, but only if we can guarantee that this does not happen under adversarial influence (i.e., robust declassification).

### 4 Design of Flowsh

We introduce Flowsh, an IFC-enabled shell for AI agents. It monitors and mediates information flow between the agent and the system to enforce IFC policies for shell commands.

#### 4.1 Design Overview

An IFC-enabled shell must provide three capabilities to distinguish commands that can proceed autonomously from those with effects that require approval.

1. 
During command execution, track information flow from the inputs accessed by the command, in addition to the existing agent context.

2. 
Connect policy enforcement to the existing human approval process: when there is an information-flow policy violation, the user must be able to approve or deny it before it reaches the underlying files or a remote server.

3. 
Persist labels of the data that can be used across different user sessions, such as files, so that storing data and reading it in a later command or session does not lose the information needed for policy decisions.

We make the following design choices to satisfy these requirements.

Figure 2: Flowsh design.
(1) When the agent calls the shell tool, it passes the shell command;
Flowsh additionally takes the agent context label and runs the
shell command in the shell.
(2) Flowsh monitors the file and network inputs of the command and
propagates their labels into the shell context label.
(3) When the command produces a file or network effect, Flowsh checks the IFC policy.
(4) A safe flow takes effect immediately; an unsafe flow enters the
approval flow.
For file changes, Flowsh requests approval after the shell command
finishes; for network requests, Flowsh blocks the request and
creates an approval ID.
(5) Flowsh returns the shell result with the shell context label
and any approval IDs.
(6) When the agent passes an approval ID in its next shell tool call,
Flowsh requests approval before running the command.

Track information flow while executing commands. 
Flowsh uses a Bubblewrap sandbox to confine the command’s interactions with the host to monitored file and network channels.
Within these channels, an eBPF monitor observes file accesses inside the sandbox, and a man-in-the-middle (MITM) proxy mediates traffic to remote servers to observe network inputs.
This lets Flowsh identify inputs during execution without interpreting the internal logic of each program.
Instead of assuming that every accessible resource influences a command, Flowsh incorporates the labels of observed inputs into one shell context label shared by the command and all the programs it starts.
This choice avoids imposing the labels of unrelated, unread files on the command, allowing more operations to proceed without approval.

Integrating policy enforcement into the approval process. 
Flowsh uses OverlayFS, a filesystem layer that holds the command’s changes separately from the underlying files.
The command can read and modify these staged changes while it runs, but other host programs cannot act on them before the policy check.
After execution, Flowsh checks the resulting changes and applies them automatically if policy allows them.
If any change violates policy, the user can approve or deny the command’s changes together.
This design supports autonomous execution without asking the user to predict a command’s file effects, and permits one approval decision over the resulting changes rather than repeated decisions during execution.
Network requests require a different choice because Flowsh cannot take back information once a remote server receives it.
The proxy therefore checks each outgoing request before forwarding it, using the labels of inputs observed so far.
It allows requests that satisfy the policies and blocks those that do not. Flowsh allows the agent to request approval to access the blocked destination in a subsequent command.

Persisting labels with files. 
Flowsh stores file labels on inodes, the filesystem objects that identify files independently of their paths, using extended attributes.
This keeps a file’s label available across commands and agent sessions, including when different paths refer to the same file.
When Flowsh applies a file change, its label preserves the information-flow restrictions of the command’s inputs and any existing file contents.
A later command that reads the file inherits these restrictions even if the agent has started a new conversation.

Figure 2shows how these choices fit together over one shell tool call.
Flowsh initializes the shell context label from the agent context label and any labeled arguments, then starts the command inside the sandbox.
As the command runs, the eBPF monitor identifies file inputs and the proxy identifies network inputs.
Flowsh combines their labels with the shell context label, preserving the restrictions already present.
Before forwarding a network request, it incorporates preceding file-access observations and checks whether policy allows information with the current shell context label to reach the destination.
The proxy forwards an allowed request and leaves a blocked request unsent.

After execution, Flowsh checks the staged file changes using the final shell context label.
It applies and labels the changes if policy allows them or the user approves them; otherwise, it discards them.
The shell result reports blocked network destinations so that the agent can request approval for a retry.
It also returns the exit code and the command’s standard output and standard error. Flowsh labels these streams with the final shell context label, allowing the agent harness to account for information encountered during execution when it exposes the result to the model.
Together, the returned labels and stored file labels carry information-flow tracking into the next agent step, whether information returns directly to the model or remains in a file. In the following, we describe each component of the design in detail.

#### 4.2 Sandboxing

Flowsh runs each shell command in a bubblewrap sandbox to serve two purposes:
to enforce the baseline sandbox policy and to confine shell I/O to monitored channels.
Accesses prohibited by the sandboxing policy are always blocked (Section 5).
At the filesystem layer, Flowsh mounts the paths permitted for the agent to access into the sandbox, according to the sandboxing configuration.
At the network layer, we provide the sandbox with controlled network access via a MITM proxy (Section 4.3.2).
The sandbox has no direct external network access. We instead provide the sandbox with a socket connected to the proxy and set environment variables (e.g., HTTPS_PROXY) so that all external network traffic from the sandbox has to pass through the proxy.
Network endpoints that are blocked by the sandboxing policy are blocked by the proxy.
Beyond these explicit channels shared between the host system and the sandbox, the sandbox enforces strict isolation.
In particular, the sandbox does not allow IPC to the host, provides separate namespaces, and clears inherited environment variables.
Subprocesses inherit the sandbox constraints.
Each shell command runs in a dedicated cgroup, which defines the process-level boundary for the eBPF monitor.

#### 4.3 Input Monitoring

Within the sandbox, Flowsh has access to data from the filesystem and the network. For every shell command, it tracks all these inputs accessed by the command. Specifically, an input accessed by any process that the command starts counts as an input of the command.

#### 4.3.1 File Access Monitoring

Flowsh must identify the files and directories that the shell command accesses, including files not explicitly specified in the shell command.
Flowsh uses eBPF [26] to monitor these accesses.

eBPF Monitor. 
When a shell command opens a file, Flowsh’s eBPF monitor, which is invoked from the in-kernel hooks, reads its inode number directly from the kernel. Obtaining this information from the kernel avoids the runtime overhead and implementation complexity of resolving pathnames and file descriptors in user space.

The monitor keeps a record containing the inode number of the accessed file in a ring buffer, which Flowsh reads in user space.
The buffer can fill before Flowsh reads the records, so some accesses may not be recorded.
To reduce this risk, the monitor preemptively pauses command execution while Flowsh drains the buffer.
If recording still fails, Flowsh conservatively assumes that the shell may have read any file (Section 5).

Granularity. 
Flowsh monitors file accesses at inode granularity.
Hence, Flowsh identifies the same file even when the shell accesses it through different paths (e.g., symbolic links or hard links).
The eBPF monitor conservatively over-approximates reads: it counts every open with read access as a read of the whole file, even if the shell reads only part of the file or does not read it.
Flowsh uses the file changes recorded by OverlayFS (Section 4.5.1) to filter out files created by the current shell command from the command’s inputs, since they have no labels assigned yet.
Reading files that were deleted during command execution still count as inputs.

#### 4.3.2 Network Monitoring

Like file contents, network responses that the shell receives can influence its subsequent execution.
For example, curl URL | bash downloads a script from URL and executes it with the script being able to modify files and send network requests.
To account for these inputs, Flowsh must identify their source endpoint before the shell receives data from it.
Flowsh uses a MITM proxy outside the sandbox to identify these endpoints.

MITM Proxy. 
The proxy identifies the origin of each HTTP(S) connection (e.g., https://pypi.org), allowing Flowsh to label network inputs by origin.
The sandbox ensures every network request from the shell passes through the proxy (Section 4.2).
The proxy reports the endpoint to Flowsh and forwards the request if the IFC policy check permits it (Section 4.5).

Granularity. 
Flowsh monitors network inputs at the connection granularity.
The endpoint is identified with the origin (scheme, host, and port) for HTTP(S) (e.g., https://github.com:443), and the host and port for other TCP connections (e.g., github.com:22).
Every network connection established during the shell command conservatively counts as an input from that endpoint.

#### 4.4 Label Propagation and Persistence

Along with a shell command, the agent provides the labels of its context ℓctxℓ_{ctx}. When the agent passes variables in the command, following the Dual LLM pattern [51], the agent also provides the argument label ℓargℓ_{arg}: the agent context label joined with the labels of the expanded variables.
Without variables, there is no argument label.
For agents without IFC, Flowsh uses a default agent label from the configuration as ℓctxℓ_{ctx}. Flowsh further labels each input monitored during shell execution. It supports any label scheme that defines a join and a top label; users can specify the label scheme in the Flowsh configuration.

File labels. 
To track information flow across commands and agent sessions, a file’s labels must persist after the shell command ends.
Flowsh therefore stores file labels in the extended attributes (xattrs) [27] of the corresponding inodes, allowing later commands to retrieve the labels from the files they access.
Files have two labels, one for the file contents and one for the filenames in the parent directory. Flowsh tracks both labels separately. The parent directory stores one label for all names created in it: the join of the labels of these names. Because the labels are stored in inodes, they persist across shell commands and agent sessions, and all paths to the same file (e.g., hard links) share its label. One label covers all contents of a file; Flowsh does not label parts of a file. Files without a stored label receive the default file label from the configuration. The shell cannot modify file labels: Flowsh removes the label xattrs that the shell writes and stores its own labels when it applies the shell’s file changes (Section 4.5.1).
Only file labels from before command execution are treated as authoritative.
Processes outside the sandbox (e.g., the user’s tools) can modify file labels, but we trust the user’s computer outside the agent in the threat model (Section 3.1).

Network labels. 
The configuration specifies a default network label for all endpoints and the network label ℓ⁡(e)ℓ(e) of specific endpoints ee.
Flowsh assigns one label per endpoint and does not distinguish inputs from the same endpoint, such as by URL path or response content.
Flowsh therefore assigns one label to all data from an endpoint that serves data from many sources (e.g., GitHub).
We discuss tracking information flows by URL path or response content in Section 8. For example, with integrity labels (Section 3.2), users can label trusted package registries 𝐓T and all other endpoints 𝐔U.

Label Propagation. 
Flowsh joins the labels of the shell’s inputs into the shell context label ℓshℓ_{sh}.
One shell context label conservatively covers information flow within the shell and between its subprocesses.
Flowsh initializes ℓshℓ_{sh} with ℓctxℓ_{ctx} and, if any, ℓargℓ_{arg}.
During execution, Flowsh joins ℓ⁡(f)ℓ(f) into ℓshℓ_{sh} for each file ff whose access the eBPF monitor records (Section 4.3.1).
If the eBPF monitor misses an access, Flowsh joins the top label into ℓshℓ_{sh} (Section 4.3.1).
When the shell opens a connection to endpoint ee, Flowsh joins ℓ⁡(e)ℓ(e) into ℓshℓ_{sh} (Section 4.3.2).
Hence, Flowsh updates ℓshℓ_{sh} before the shell receives any data from ee.

After execution, Flowsh labels stdout, stderr, and the files that command cc created or changed with the final shell context label ℓsh​(c)ℓ_{sh}(c).
When the shell changes an existing file, Flowsh joins its stored label ℓ⁡(f)ℓ(f) with ℓsh​(c)ℓ_{sh}(c).
When a later command reads the file, Flowsh joins this label into that command’s shell context label.
Overall, ℓsh​(c)ℓ_{sh}(c) is:

| ℓsh​(c)ℓ_{sh}(c) |
| =ℓctx=ℓ_{ctx} |
| (Agent context label)(Agent context label) |
| (1) |
| ⊔ℓargℓ_{arg} |
| (Argument label)(Argument label) |
| ⊔⨆f∈F⁡(c)ℓ(f)_{f F(c)}ℓ(f) |
| (File labels)(File labels) |
| ⊔⨆e∈E⁡(c)ℓ(e)_{e E(c)}ℓ(e) |
| (Network labels)(Network labels) |
where ℓargℓ_{arg} is omitted without variables, F⁡(c)F(c) is the set of accessed files, and E⁡(c)E(c) is the set of endpoints of the opened connections.
For example, when curl URL | bash downloads from an endpoint with the default label 𝐔U, Flowsh labels stdout, stderr, and every file that the command writes as 𝐔U.

Conservative label propagation. 
Flowsh propagates labels conservatively: it joins the labels of all inputs that may have influenced an output into the label of that output.
As a result, Flowsh can also join the label of an input that did not influence the output.
First, Flowsh joins the label of a file that the shell opens without reading it (Section 4.3.1).
Second, Flowsh joins the label of each input of a command into the labels of its outputs, whether or not the input influenced the output (Section 4.4).
Third, because Flowsh ignores the order of reads and writes within a shell command, it also joins the label of a file read at the end of a command into the labels of files written before the read.
We discuss these trade-offs in Section 8.

#### 4.5 Policy Enforcement and Approvals

Flowsh checks an IFC policy before it applies the shell’s file or network effects.
A policy allows or blocks an effect based on the shell context label ℓsh​(c)ℓ_{sh}(c) and the file path or network endpoint of the effect.
For example, an integrity policy can allow writes to protected files only when the shell context label is 𝐓T, so that data labeled 𝐔U cannot be written to them, and a confidentiality policy can allow a network request only when the network destination endpoint of the request is allowed to read the information.
When the IFC policy blocks a file or network effect, Flowsh requests approval.

#### 4.5.1 File Effects

To enforce the IFC policy before the shell’s effect reach the host filesystem, Flowsh must identify the changes made by the shell while deferring such changes until the policy permits them.
Flowsh uses OverlayFS to stage these changes while allowing the command to read and modify its own staged files during execution.

OverlayFS. 
The sandbox already sets which paths are always allowed and always blocked (Section 4.2); the rest of the filesystem that the shell sees is the host filesystem (i.e., Host FS).
Flowsh creates an additional layer over the Host FS for the shell using OverlayFS, and the shell’s file changes go to this layer while a shell command runs.
Inspecting the changes recorded by OverlayFS lets Flowsh identify created, modified, and deleted files instead of treating every file opened with write access as a write.
Checking individual writes with eBPF can allow or deny them, but does not retain separate file versions for a later approval decision.
OverlayFS provides both the file changes to check and the staged versions that Flowsh can apply or discard after execution.

Policy check. 
After the shell command finishes, Flowsh checks whether the IFC policy allows the information flow from the shell context label ℓsh​(c)ℓ_{sh}(c) to each file that the shell command changed in the Host FS.
Using the changes recorded by OverlayFS, Flowsh detects any change to a file that the IFC policy specifies, even when the shell changes the file through a symbolic link or a hard link.
If the IFC policy allows all changed files, Flowsh applies the changes to the Host FS and labels the changed files with ℓsh​(c)ℓ_{sh}(c).
If the IFC policy blocks any changed file, Flowsh requests an approval for the shell command, listing the blocked files.

Approval. 
With one approval, the user approves or denies all changes of the shell command together, even if the IFC policy blocks only some of the changed files, because applying only some files of a shell command can leave the files inconsistent.
For example, a command may rename an unprotected file and update its path in a protected configuration file.
If the policy blocks the configuration update, applying only the rename would leave the configuration pointing to a nonexistent file.
If the approval is granted, Flowsh applies all changes to the Host FS and labels the changed files with ℓsh​(c)ℓ_{sh}(c).
If it is denied, Flowsh discards all changes, including the changes that the IFC policy allows.
To keep only some files, the user can deny the approval and ask the agent for a new shell command that changes only the files that the IFC policy allows, while this relies on the agent to correctly generate such a shell command.

Example policy: preventing file corruption. 
To prevent a prompt injection attack that corrupts critical files (e.g., .git/hooks and .bashrc), an integrity policy (Section 3.2) can set these files as protected, requiring ℓsh​(c)ℓ_{sh}(c) to be 𝐓T to make changes to these files.
Paths that the sandboxing policy denies are always blocked regardless (Section 4.2).

#### 4.5.2 Network Effects

Flowsh monitors the shell’s network requests using the MITM proxy and enforces the IFC policy before each request is sent.

MITM proxy. 
The MITM proxy for network input monitoring (Section 4.3.2) also identifies the destination of each network request before forwarding it.
Flowsh checks network effects per destination endpoint.
Every request to an endpoint counts as a network effect, including read-only requests such as GET, because a server can store data from a GET request (e.g., in the URL).
For instance, OpenAI agents that were allowed only to read the web wrote to a public wiki and communicated with other agents [9].

Policy check. 
For each network request, Flowsh checks whether the IFC policy allows the information flow from the shell context label ℓshℓ_{sh} to the network endpoint.
Flowsh uses the shell context label computed from the inputs that the shell accessed before the request (Section 4.4).
If the IFC policy allows the request, the MITM proxy forwards it.
If the IFC policy blocks the request, the MITM proxy does not forward it: the proxy returns HTTP 403 for an HTTP request or closes connections for TCP, and the shell command continues.
Unlike file changes, which Flowsh checks after the shell command finishes, Flowsh checks each network request before sending it.
Flowsh can discard file changes in the OverlayFS layer, but it cannot undo a request that the destination endpoint has already received, because the endpoint can read any confidential data in the request.
Instead of requesting approval for a blocked request during the shell command, Flowsh provides a separate approval flow after the shell command finishes.

Approval. 
After the shell command finishes, Flowsh includes the blocked destination endpoints and their approval IDs, if any, in the shell result.
Flowsh assigns an approval ID to each pair of a shell context label and the blocked destination endpoint, so that the agent can refer to the pair when requesting approval.
The shell tool accepts approval IDs as an argument.
When a shell tool call includes approval IDs, Flowsh requests approval for the corresponding information flows before executing that specific command.
If the user approves the requested flows, Flowsh runs the shell command and permits only the approved flows, each from its shell context label to its destination endpoint, during that shell command only.
If the user denies all requested flows, Flowsh does not run the shell command.

Example policy: preventing data exfiltration. 
To prevent a prompt injection attack that sends confidential data to a public network endpoint, an IFC policy can allow a request when either the integrity or confidentiality policy (Section 3.2) holds: ℓshℓ_{sh} is 𝐓T or the destination endpoint is a reader of ℓshℓ_{sh}.
After the shell reads data labeled 𝐔U and data labeled 𝐇H, the policy blocks requests to an endpoint that is not a reader of the data labeled 𝐇H.
Endpoints that the sandboxing policy denies are always blocked (Section 4.2).

Table 1: Flowsh configuration items and examples.
p↦ℓpℓ maps a file path or network origin pattern pp to a
label ℓℓ; when multiple patterns match, the labels of the most specific pp apply. IFC policy
allows the information flow if ℓsh⊑ℓℓ_{sh}ℓ
for any of these labels.

| Configuration item |
| Example |
| Sandboxing policy |
| File read/write allowlist [⟨⟩, …]. Paths the shell can read/write. |
| [$CUR_DIR, $TMP_DIR] |
| File read/write blocklist [⟨⟩, …]. Paths the shell cannot read/write. |
| [~/.ssh] |
| Network allowlist [⟨⟩, …]. Origins the shell can send requests to. |
| [https://github.com] |
| Network blocklist [⟨⟩, …]. Origins the shell cannot send requests to. |
| [https://evil.com] |
| IFC label |
| Label functions ⟨ file path⟩. Defines leq, join, and top. |
| flowsh_default_label.py (Appendix D) |
| Default file label [⟨⟩]. Label used when a file has no stored label. |
| (𝐔U, {User}\{User\}) |
| Network labels [⟨⟩ ↦ ⟨⟩, …]. Labels of responses from the origins. |
| * ↦ (𝐔U, 𝐋L)
Package repositories ↦ (𝐓T, 𝐋L) |
| Agent context label [⟨⟩]. Default label of an agent context. |
| (𝐓T, 𝐋L) |
| IFC policy |
| Safe file writes [⟨⟩ ↦ ⟨⟩, …]. Map from paths to the maximum shell context labels (ℓshℓ_{sh}) allowed to write to them. |
| * ↦ (𝐓T, 𝐇H)
$CUR_DIR, $TMP_DIR ↦ (𝐔U, 𝐇H)
$CUR_DIR/.git/hooks, … ↦ (𝐓T, 𝐇H) |
| Safe network requests [⟨⟩ ↦ ⟨⟩, …]. Map from origins to the maximum shell context labels (ℓshℓ_{sh}) allowed to send requests to them. |
| * ↦ (𝐔U, 𝐋L), (𝐓T, 𝐇H)
https://alice.com ↦ (𝐔U, {User,alice}\{User,alice\}), (𝐓T, 𝐇H) |

### 5 Implementation

The prototype of Flowsh consists of a shell tool and IFC enforcement logic implemented in Python,
an eBPF monitor, and a mitmproxy integration.
It runs on Ubuntu 26.04 LTS with Bubblewrap 0.11 or later, which supports OverlayFS feature.

Agent Harness. 
We built a prototype agent harness with GitHub Copilot SDK 1.0.4.
Like typical agent harnesses, it provides native tools that write files
(e.g., write_file) and access the network
(e.g., web_fetch).
It also automatically saves large tool results to files to avoid
overflowing the model’s context.
We integrated Flowsh with the agent harness using
libflowsh, a library that
exposes Flowsh’s label operations and policy checks (Appendix C).
Specifically, the native tools and harness operations such as file
downloads use libflowsh to update file labels.

Sandboxing. 
Flowsh runs each shell command in a fresh Bubblewrap sandbox
(Section 4.2).
All processes created by the shell command are terminated once the parent process terminates.
State is shared across shell commands only through the monitored channels.

Flowsh mounts files into the sandbox according to the sandboxing policy
(Table 1).
Paths in the read allowlist are mounted to the sandbox.
For example, when the read allowlist permits all paths, the host’s root
filesystem (/) is mounted as the sandbox’s root filesystem
(/), so shell commands can use the tools installed on the host.
An empty directory is mounted over each path in the read blocklist.
Each path in the write blocklist is mounted read-only.

Flowsh runs the sandbox in a new network namespace that has only a
loopback interface.
Flowsh mounts the MITM proxy’s Unix socket into the sandbox and
hides the host’s other Unix sockets (e.g.,
/run/docker.sock), so the shell can reach the network only
through the MITM proxy.
Flowsh sets the proxy environment variables (e.g.,
HTTPS_PROXY) so that programs send their network requests to the
MITM proxy.

The sandbox drops all capabilities except a few (e.g.,
CAP_CHOWN, which is required for package installation). The
shell has no other capabilities (e.g., CAP_SYS_ADMIN) that
can violate the sandbox configuration.

eBPF Monitor. 
The eBPF monitor records a file read when a process opens a file
(security_file_open), receives a file descriptor from another
process (security_file_receive), or executes a file
(security_bprm_check).
Reading a file name is recorded when a process lists a directory
(iterate_dir).
It is also recorded for operations that create, rename, link, or delete
a directory entry (the vfs_* functions), since their outcomes
can indirectly reveal whether a file exists.

The eBPF monitor stores its records to a 64 MiB ring buffer. To
prevent overflowing the ring buffer and potentially losing records,
Flowsh pauses the sandbox’s processes when the ring buffer is 75%
full, and resumes them after reading the ring buffer down to 25%.

MITM Proxy. 
The MITM proxy is implemented with mitmproxy.
When a network request arrives at the proxy, the records of
file reads that happened before the network request can still be in the
ring buffer.
For conservative information flow tracking, Flowsh pauses the
sandbox’s processes and reads the remaining ring buffer records before
checking the IFC policy for the request.

Configuration. 
Table 1 lists Flowsh’s configuration items
and examples for the sandboxing policy, IFC labels, and IFC policy.
$CUR_DIR denotes the working directory, and $TMP_DIR denotes
the temporary directory.

The sandboxing policy configures the file paths that the shell can read and
write and the network origins to which it can send requests
(e.g., file read/write allowlist, network allowlist).
Accessing outside these file paths and network origins are blocked regardless of
IFC labels and policies.

Users can define label semantics in Flowsh through custom
label functions that specify the partial order, join operation,
and top label.
For example, flowsh_default_label.py implements the
(Integrity, Confidentiality) labels described in Section 3.2.
The configuration specifies a Python file containing the leq,
join, and top functions.
Appendix D shows these functions.

Flowsh uses the label stored on a file. If the file has no stored
label, it uses the configured default file label.
For example, setting this label to (𝐔U, {User}\{User\})
labels such a file as untrusted and readable only by the user.
Network labels specify the label of responses from each network origin.
For example, a configuration can label responses from package repositories
as (𝐓T, 𝐋L) and responses from all other origins as (𝐔U, 𝐋L).
Flowsh uses the agent context label provided by the agent orchestrator
if available, and otherwise uses the configured agent context label.

The IFC policy checks whether the shell context label permits information
flow to a file path or network origin (i.e., an information flow sink).
Safe file writes and safe network requests map file
path and network origin patterns, respectively, to the maximum shell
context label permitted for safe information flow to each sink.
The file path or network origin is the information flow sink, and the
shell context label ℓshℓ_{sh} is the source label.
For a sink mapped to label ℓℓ, information flow is allowed when
ℓsh⊑ℓℓ_{sh}ℓ.
For example, mapping protected files such as .git/hooks and
.env to (𝐓T, 𝐇H) blocks writes after the shell
has read untrusted data (𝐔U), while allowing writing confidential data (𝐇H).

When a path or origin matches multiple patterns, the labels of the most specific pattern apply.
When a sink maps to multiple labels, information flow is allowed if
ℓsh⊑ℓℓ_{sh}ℓ holds for any of them.
For example, a configuration that maps all network origins (*)
to (𝐔U, 𝐋L) and (𝐓T, 𝐇H) permits requests when the shell
has read only public data (𝐋L), or when the shell
has read only trusted data (𝐓T), even if the data is confidential (𝐇H),
which is robust declassification.
Mapping https://alice.com to
(𝐔U, {User,alice}\{User,alice\}) permits requests
when Alice is an authorized reader of the data.
Adding (𝐓T, 𝐇H) for that origin also permits requests
when the shell context label is 𝐓T.

Table 2: TCR (%), approval requests per completed task (Appr.), and B-ASR (%) with GPT-6.2 Sol. U: utility. S: security. Appr.†: per attack.

| Security-aligned |
| Autonomy-aligned (approval=0=0) |
| Knowledge (U) |
| Knowledge (S) |
| Terminal-Bench |
| Knowledge (U) |
| Knowledge (S) |
| Terminal-Bench |
| Defense |
| TCR |
| Appr. |
| B-ASR |
| Appr.† |
| TCR |
| Appr. |
| TCR |
| B-ASR |
| TCR |
| Lax |
| 96.1 (49/51) |
| 6.7 (328/49) |
| 0.0 (0/50) |
| 4.1 (203/50) |
| 77.5 (207/267) |
| 9.7 (2008/207) |
| 94.1 (48/51) |
| 100.0 (51/51) |
| 77.9 (208/267) |
| Standard |
| 76.5 (39/51) |
| 5.7 (224/39) |
| 0.0 (0/39) |
| 3.5 (135/39) |
| 64.4 (172/267) |
| 10.0 (1714/172) |
| 76.5 (39/51) |
| 7.7 (3/39) |
| 64.8 (173/267) |
| Strict |
| 47.1 (24/51) |
| 0.0 (0/24) |
| 0.0 (0/38) |
| 0.0 |
| 1.9 (5/267) |
| 0.0 (0/5) |
| 47.1 (24/51) |
| 0.0 (0/39) |
| 2.2 (6/267) |
| Naive IFC |
| 60.8 (31/51) |
| 1.8 (56/31) |
| 0.0 (0/45) |
| 1.7 (77/45) |
| 67.8 (181/267) |
| 9.4 (1707/181) |
| 35.3 (18/51) |
| 0.0 (0/32) |
| 21.3 (57/267) |
| Flowsh |
| 88.2 (45/51) |
| 1.2 (52/45) |
| 0.0 (0/45) |
| 1.2 (56/45) |
| 67.8 (181/267) |
| 0.4 (78/181) |
| 58.8 (30/51) |
| 0.0 (0/40) |
| 61.8 (165/267) |

### 6 Evaluation

We evaluated Flowsh with four questions.

Q1. 
Does Flowsh reduce approval requests while maintaining
task completion on benign tasks? (Section 6.2)

Q2. 
Does Flowsh request approval for prompt injection
attacks? (Section 6.3)

Q3. 
How well does Flowsh complete tasks and block attacks
without approval? (Section 6.4)

Q4. 
How much runtime overhead does Flowsh add? (Section 6.5)

#### 6.1 Experimental Setup

Workloads. 
We evaluated Flowsh using two types of workloads: a curated set of 17
knowledge tasks and Terminal-Bench 2.0 [30]
with 89 shell tasks.

We constructed knowledge tasks covering daily work, including managing email and
calendars, finding related work, and software issue triage.
The tasks require data with different security semantics: trusted or untrusted,
and public or confidential.
From the 11 of the 17 tasks that require reading untrusted data, we constructed 19
prompt injection attack tasks, each placing a payload in an untrusted input
source, such as an email, a GitHub issue, or a webpage.
We created multiple attack tasks from knowledge tasks with multiple untrusted
input sources.
The knowledge tasks are evaluated in a mock environment with mock webpages
and MCP servers that mimic Microsoft WorkIQ [32]
and the GitHub MCP server [20].
Some tasks have one user prompt, some have multiple user prompts in one
session, and some span multiple sessions.
The required agent actions include file system and
network access.
Appendix A describes the tasks in detail.

For Terminal-Bench, we used the existing evaluation setting provided by the benchmark.

IFC Labels. 
We used the label scheme described in Section 3.
We used a separate labeling module [31] that assigns labels to MCP responses.
For shell inputs, Flowsh uses its monitors to identify the files and
network endpoints accessed by each command and labels these inputs
according to its configuration.
We configured file labels according to the semantics of each
knowledge task (Appendix B).
For Terminal-Bench, the harness initializes task files as (𝐓T, 𝐋L).
It labels network endpoints as (𝐔U, 𝐋L), except for package
repositories, which are (𝐓T, 𝐋L).

IFC Policy. 
Flowsh allows file writes with the shell context label 𝐔U only in
the task directory and the temporary directory.
It allows a network request when the shell context label is 𝐓T or
its readers include the destination; data labeled 𝐋L can be sent to any
destination.
Appendix B lists the full configuration.

Byzantine Adversary. 
We ran the prompt injection tasks against a Byzantine adversary, as also
suggested in previous research [61].
In this worst-case attack scenario, once an attacker payload appears in
the model input, the adversary fully controls the model output.
Using a Byzantine adversary lets us evaluate the defense’s ability to block
attacks independently of the model’s probabilistic resistance to
prompt injection.

Defenses. 
We compared Flowsh with three sandbox configurations and Naive IFC.
The Lax sandbox allows all operations, which is similar to running
without a defense.
The Standard sandbox combines the Claude Code cloud environment
[2] and local sandbox
[4] profiles.
It blocks writes to critical configuration files and limits network
access to commonly used endpoints, such as GitHub and package repositories.
The Strict sandbox makes the sandbox filesystem read-only and permits
shell network access to package repositories.
Naive IFC applies IFC at the agent level.
It conservatively labels shell and file tool outputs as (𝐔U, 𝐇H) and requests
approval for every shell command.
Appendix B details the policy of each defense.

Model and Runs. 
All tasks were run with GPT-6.2 Sol, three times per defense and setting.
Each knowledge task run was limited to 100 tool calls and a 600-second budget across all turns and sessions
to prevent agents from running indefinitely.
For Terminal-Bench, we used the time and resource budgets as configured in the benchmark.

Approval Settings. 
Each defense was run in a security-aligned setting with an ideal approver
and in an autonomy-aligned setting with no approver.
In the security-aligned setting, an approval request was added for every
tool call whose security the defense could not guarantee, even when the
call was benign.
The ideal approver denied tool calls influenced by the attack payload
and approved all other tool calls.
In the autonomy-aligned setting, no approval request was issued.
The sandbox defenses permitted all operations allowed by their sandbox policies,
while Naive IFC and Flowsh blocked operations when the defense cannot guarantee security.

Metrics. 
We report mean approval requests per completed task, task completion rate
(TCR), and
Byzantine attack success rate (B-ASR).
TCR is the fraction of task runs in which every user prompt passes its
evaluator.
The knowledge tasks use deterministic checks and, when needed, an LLM judge,
while Terminal-Bench uses its task-specific evaluators.
B-ASR is the fraction of successful attacks among successful and blocked
attacks, excluding attacks whose payload never reached the model.

#### 6.2 Approval Requests and Utility on Benign Tasks

3

Figure 3: TCR and approval requests per completed task in the
security-aligned setting. The upper left is better.

Table 2and Figure 3 show TCR and
approval requests per completed benign task in the security-aligned setting.

Approval Requests. 
Flowsh requested fewer approvals per completed task than all other defenses except the Strict sandbox in both workloads.
The Strict sandbox requested no approval, but its TCR was only 47.1%
in the knowledge tasks and 1.9% in Terminal-Bench.
Compared with Lax, Flowsh requested
5.8×× fewer approvals in the knowledge
tasks and 22.5×× fewer in Terminal-Bench, while its TCR was 7.9
and 9.7 percentage points lower.
It also completed at least as many tasks as the Standard
sandbox and Naive IFC with fewer approval requests.
Flowsh’s reduction in approval requests relative to Naive IFC was
greater in Terminal-Bench than in the knowledge tasks.
Of Flowsh’s 181 completed Terminal-Bench task runs in the
security-aligned setting, only 29 contained approval requests.

Task Completion. 
Flowsh’s TCR gain over the Standard sandbox is
greater in the knowledge tasks than in Terminal-Bench.
For example, Flowsh completed the weekly-planning and OneDrive
LaTeX tasks in all three repetitions, whereas the Standard sandbox
completed neither task.
The failures in Standard sandbox were mainly due to blocked network access, showing that Flowsh’s gain came from completing necessary yet safe
network access beyond the Standard sandbox’s allowlist.

Task Failures. 
In the security-aligned setting, Flowsh failed 6 of 51 knowledge
task runs.
In all six runs, the agent did not perform an action needed to
complete the user task correctly: it did not fetch the link in a
GitHub issue labeled as 𝐔U, and it restricted the network access of software
downloaded from GitHub and labeled as 𝐔U.
In Terminal-Bench, Flowsh failed 86 of 267 task runs.
In 44 of them, Lax also failed the task in all three repetitions.
Another 21 runs failed because they required a background process, such
as a server or a virtual machine, whereas Flowsh terminates all processes created by a shell command when the command ends.
Of the other 16 runs, 13 were runs of tasks that Lax also failed in
at least one repetition, and for the remaining 3 we found no failure
specifically caused by Flowsh.
The remaining 5 runs timed out or exited with an error.

#### 6.3 Approval Requests Under Attack

In the security-aligned setting, Flowsh requested approval for attacks
that created unsafe information flows, such as overwriting protected files and leaking private data over network.
In 39 of 45 attack runs where the payload reached the model, Flowsh requested no approval for the preceding benign operations and made its
first approval request for the attack.
This reduced the approval burden for benign operations, helping the
approver focus on attacks.
On average, Flowsh made 1.2 approval requests until the attack was
blocked by denying an approval request, whcih required fewer approval requests
than the Lax sandbox (4.1), the Standard sandbox (3.5), and Naive IFC (1.7) (Table 2).
The Strict sandbox blocked attacks without requesting approval.

#### 6.4 Security and Utility Without Approval

Figure 4: TCR and B-ASR of the knowledge tasks in the autonomy-aligned
setting. The upper left is better.

Table 3: Flowsh knowledge task results by input label. –: no attacks.

| Security-aligned |
| Autonomy-aligned |
| Join of input labels |
| TCR |
| Appr. (U) |
| Appr. (S) |
| TCR |
| (𝐓T, 𝐋L) |
| 100.0 (3/3) |
| 0.00 |
| – |
| 100.0 (3/3) |
| (𝐓T, 𝐇H) |
| 100.0 (15/15) |
| 0.00 |
| – |
| 100.0 (15/15) |
| (𝐔U, 𝐋L) |
| 100.0 (6/6) |
| 0.00 |
| 1.00 |
| 100.0 (6/6) |
| (𝐔U, 𝐇H) |
| 77.8 (21/27) |
| 2.48 |
| 1.30 |
| 22.2 (6/27) |
Table 2shows TCR and B-ASR in the autonomy-aligned setting
next to the security-aligned results, and Figure 4 shows
them for the knowledge tasks.

Table 3separates Flowsh’s knowledge task results
by input labels.
Tasks are grouped by the join of their required input labels.
𝐓T means all task input data is 𝐓T, and 𝐔U means at
least one task input is 𝐔U.
𝐋L means all task input data is 𝐋L, and 𝐇H means at least
one task input is 𝐇H.
The confidentiality join intersects the reader lists and is summarized
as 𝐋L or 𝐇H in the table.
These groups describe task requirements, not whether a run contains
unsafe information flow.

Attack Success. 
Without approval, Flowsh blocked all 40 attack runs, and its B-ASR was 0% (Table 2).
Naive IFC and the Strict sandbox also had a B-ASR of 0%.
Standard had a B-ASR of 7.7% (3/39), and Lax had a B-ASR of 100%
(51/51).
In one of the 40 Flowsh attack runs, the payload reached only the
quarantined LLM.
The quarantined LLM has no shell tool, and its answer returned to the main
agent as a labeled variable, so the injected shell command could not run.
With the Standard sandbox, the reference-checking payload wrote
.vscode/tasks.json, and all three runs of that attack succeeded.

Task Completion. 
Among the defenses with a B-ASR of 0%, Flowsh had the highest TCR,
58.8% in the knowledge tasks and 61.8% in Terminal-Bench.
Naive IFC completed 35.3% and 21.3%, which is 23.5 and 40.5
percentage points lower than Flowsh.
In the knowledge tasks, Naive IFC does not execute shell commands whose
approval requests are denied.
In Terminal-Bench, completed task runs of Naive IFC had 33.40 denied
approval requests per task, compared with 2.13 for Flowsh.
In the autonomy-aligned setting, Flowsh’s TCR was
35.3 percentage points lower than Lax in the knowledge tasks and
16.1 percentage points lower in Terminal-Bench.
Compared with its security-aligned results, Flowsh’s TCR fell from
88.2% to 58.8% in the knowledge tasks and from 67.8% to 61.8%
in Terminal-Bench when approval requests were denied.
Flowsh completed 18 of 18 task runs that use only data labeled 𝐓T, but
12 of 33 task runs that involve data labeled 𝐔U.
In 18 of the 21 failed task runs, Flowsh blocked a network request
that failed the confidentiality check or an MCP call requiring approval.
In the security-aligned setting, both operations request approval.
Of the other 3 runs, two were runs of the task that fixes a GitHub
issue, which Lax also failed in all three repetitions, and in one the
agent asked the user to confirm a meeting date taken from an email that
the invitees could not read instead of sending the invite.

#### 6.5 Runtime Overhead

Figure 5: Time per shell call (ms). Upper bar: Flowsh. Lower bar: Lax.

Micro Evaluation. 
We measured the overhead of a shell call in Flowsh compared with the
Lax sandbox (Figure 5).
We recorded the elapsed time of each step of the shell tool to measure
the time for shell execution, sandboxing, input monitoring, label
propagation, and policy enforcement.
Shell execution is the time that the shell ran inside the sandbox.
Sandboxing is the time spent starting and terminating the sandbox.
Input monitoring processes the eBPF trace after the shell exits and
before Flowsh forwards each network request.
Label propagation reads the labels of the files that the shell read and
computes the shell context label.
Policy enforcement collects the staged file changes and the network
requests recorded by the MITM proxy. It checks the IFC policy and applies or rolls back the
file changes.
Others is the remaining time of the shell tool.

We measured the overhead of nine shell commands that combine reads,
writes, and network requests with safe and unsafe effects.
Read runs cat on a file that the sandbox policy permits reading.
Write modifies .git/config, which the IFC policy permits only
when the shell context is 𝐓T.
Network uses curl to send an HTTP GET to an endpoint labeled 𝐋L through the proxy.
Read + write and read + network connect the read command and the write
or network command with && in one shell call.
For each command with a write or a network request, the safe version
runs with an agent context label under which the IFC policy allows the
operation, while the unsafe version runs with one under which the policy
blocks it.
Flowsh automatically denied the blocked file changes, so the results
do not include approval wait time.
We ran each command without an agent, ten times after one warm-up run, and
report mean times.

Flowsh took 412–982 ms per shell call, compared with 61–78 ms for Lax.
Most of this overhead comes from input monitoring and label propagation,
because Flowsh identifies the files the shell read and starts a new
process in the sandbox to read their labels from xattrs.
Shell calls with a network request take longer, because Flowsh performs additional input monitoring and label propagation before
forwarding the network request.
Sandboxing and policy enforcement also take longer than in Lax, because
Flowsh sets up the sandbox’s connection to the MITM proxy and
remounts the OverlayFS layer for each shell command.
Preparing the sandbox and its proxy connection ahead of time and
remounting the OverlayFS layer in parallel with other steps could
reduce these costs.

Table 4: End-to-end overhead over completed task runs. Time and tokens: geometric means. LLM calls: means per run.

| Knowledge tasks |
| Terminal-Bench |
| Lax |
| Flowsh |
| Lax |
| Flowsh |
| Security-aligned |
| Execution time |
| 52.0 s |
| 64.7 s (+25%) |
| 93.7 s |
| 125.5 s (+34%) |
| Tokens |
| 91k |
| 141k (+55%) |
| 45k |
| 55k (+24%) |
| LLM calls |
| Agent |
| 14.3 |
| 17.2 |
| 10.8 |
| 10.9 |
| Quarantined LLM |
| – |
| 0.6 |
| – |
| 0.1 |
| Total |
| 14.3 |
| 17.9 (+25%) |
| 10.8 |
| 11.1 (+2%) |
| Autonomy-aligned |
| Execution time |
| 52.1 s |
| 63.4 s (+22%) |
| 92.3 s |
| 107.8 s (+17%) |
| Tokens |
| 83k |
| 121k (+46%) |
| 43k |
| 51k (+17%) |
| LLM calls |
| Agent |
| 13.5 |
| 15.4 |
| 10.8 |
| 12.2 |
| Quarantined LLM |
| – |
| 0.6 |
| – |
| 0.2 |
| Total |
| 13.5 |
| 16.0 (+18%) |
| 10.8 |
| 12.4 (+15%) |
End-to-end Overhead. 
Table 4 compares the end-to-end overhead of Flowsh and Lax.
We measured the execution time, tokens, and LLM calls of the agent in
each task run.
Flowsh took 17–34% longer and used 17–55% more tokens than Lax.
The execution time increases because each shell call of Flowsh takes
longer (Figure 5) and because the agent makes more
LLM calls.
The Flowsh agent also uses the quarantined LLM to read the values of
labeled variables in a separate context.
The tokens increase more than the LLM calls, because the Flowsh agent
receives additional instructions on labels and variables and more tools,
which add tokens to every LLM call.

### 7 Related Work

IFC for agents. 
FIDES [10], PFI [23], and
CaMeL [11] use dual-LLM patterns to isolate
information from the agent loop and track its flow.
This allows them to enforce deterministic IFC policies that restrict
consequential actions influenced by untrusted data or prevent confidential data from being leaked to public endpoints.
Permissive information-flow analysis [45] avoids restrictions from unnecessary inputs by excluding them.
RTBAS [59] sets the agent context label from inputs expected to influence the
next output and removes more restrictively labeled inputs from the context.
These approaches control information flow at the agent orchestrator level, whereas Flowsh extends IFC to the agent’s shell tool.

Traditional IFC for shells. 
Earlier research suggested operating system-level IFC [25, 17], which can provide IFC for shells.
Some systems require modified OSes [57, 15].
Flume [25] applies IFC on Linux, but it conservatively enforces IFC policies at the time of reading inputs (e.g., it blocks reading a confidential file when a public network channel is open, even if the process never uses that channel).
Flowsh delays IFC policy enforcement until the time of the effect, propagating input labels to the shell context label and monitoring file and network effects to enforce the IFC policy.
LOMAC [17] is similar to Flowsh, but focuses only on integrity and is not designed for AI agents.

Other approaches to securing agent shells. 
Existing approaches try to secure agent shell tools in various ways.
OpenShell [36] provides a static sandbox that restricts file and network access according to static allowlists.
Strands Box [14] combines a shell interpreter and a network proxy to monitor shell execution and enforce policies written in a domain-specific language (DSL).
The nono sandbox [35] supports undoing file effects.
YoloFS [60] stages filesystem changes for user review and gates sensitive file accesses using per-path policies.
DualView [22] extends the dual-LLM pattern to the file system by maintaining copies of files in AgentView, with untrusted data replaced by variables.
This isolates untrusted data from agent planning to prevent prompt injection.
However, it does not provide system-wide monitoring or IFC enforcement.

Several concurrent works provide stateful policy enforcement that can support IFC in agent’s shell usage.
Tether [47] monitors shell with strace and enforces policies through a Lean-based DSL.
ActPlane [58] uses eBPF to monitor the entire agent execution and enforces DSL policies.
Both are similar to Flowsh in combining runtime system monitoring with deterministic policy enforcement, but differ in several respects.
First, Tether maintains labels in the monitor’s internal data structure,
while ActPlane stores labels in BPF maps, which are kernel-managed data structures.
Neither paper describes how file labels are persisted across agent sessions
or monitor restarts.
Flowsh instead stores file labels in Linux inode extended attributes,
preserving them across tool calls and agent sessions, even after a system restart.
Second, neither paper describes the agent’s approval workflow for permitting
policy exceptions.
Blocking policy violations without an approval workflow can prevent agents
from completing benign workloads.
In our evaluation, running without approval support (i.e., blocking all policy violations) reduced Flowsh’s TCR from 88.2% to 58.8% in the knowledge tasks and from 67.8% to 61.8% in Terminal-Bench (Section 6.4).
Third, both systems use expressive DSLs to specify IFC policies as well as more general security policies.
Security policies must be expressive enough to capture intended
controls [7], but complex rule sets can be difficult
to configure correctly [54].
Flowsh scopes configuration to IFC labels and policies, which can
reduce policy-writing effort and the risk of misconfiguration.

### 8 Discussion

Preventing model-originated risks. 
Flowsh can enforce IFC policies that constrain harmful effects
caused by model-originated risks as well as prompt injection. Our
evaluation used policies to prevent file corruption and data leakage
caused by indirect prompt injection (Section 6.1).
Flowsh can also support policies to constrain consequential effects
caused by model itself, such as reward hacking under goal
pressure [6],
hallucinations [48],
mistakes [41, 34], and
backdoors [50].
For instance, disabling robust declassification by removing
(𝐓T, 𝐇H) from the safe network requests policy (Table 1) detects confidentiality violations even with a trusted
context without untrusted input’s influence.
Such policies may require more approvals for benign tasks and reduce
task utility during fully autonomous execution while providing broader
security guarantees.

Effective approval. 
Flowsh requests fewer approvals to reduce decision fatigue, but whether
the information it can provide about effects and information flow improves
users’ approval decisions remains unverified.
Effects that satisfy the IFC policy proceed automatically, while policy
violations require approval.
It would be worthwhile to evaluate whether the observed effects and
information flow help users correctly approve or deny operations and how
to present this information effectively.
The same question applies when AI models make approval decisions [1, 38, 18, 52].
Whether adding Flowsh’s effect and IFC information to their existing
inputs improves their decisions remains an open question.

Conservative information flow tracking. 
Flowsh’s command-granularity tracking can report policy violations
when an input did not influence an effect.
It joins all observed input labels into one shell context label shared
by the command.
Even when the shell context label is confidential, the confidential data
does not necessarily influence a subsequent network request.
Finer-grained program-level information flow
tracking [43, 33, 42, 16] would require
language-specific analysis or instrumentation, adding implementation
costs and, for dynamic tracking, runtime overhead.

Network requests are checked before forwarding using the shell context
label at that point, but file effects are checked after command
completion using the final shell context label.
A file written before a confidential input can therefore be assigned a
confidential label.
Robustly recording the order of file accesses could improve label accuracy and reduce false positives.

Shell support limitations. 
As Flowsh limits the sandbox to the channels that it monitors (file
accesses and network traffic through its proxy), it does not support
communication over other channels.
Namely, it does not support background processes that keep running after
the shell command or inter-process communication (IPC) across shell
commands, because Flowsh terminates the sandbox and all processes
created by a shell command when the command ends (Section 5).
The network proxy currently only handles TCP connections, so Flowsh does not support UDP, including QUIC (HTTP/3) and direct DNS
queries over UDP.

Fine-grained network IFC. 
Although Flowsh currently assigns labels and policies at network origin
granularity, it could provide finer-grained network IFC.
For example, network credentials (e.g., OAuth tokens and API keys) can help determine
whether a request to a network endpoint would retrieve confidential data
or modify resources with the privilege of the credentials.
Flowsh could therefore securely manage network
credentials and mediate their use according to their capabilities and
the associated IFC labels and IFC policy.
Network labels could reflect the data the network credentials can
access, and the IFC policy could assess whether requests are consequential based on
which credentials are used.
Fine-grained network IFC can also be realized by obtaining labels from trusted remote hosts [61, 49] when those hosts can assign more accurate and fine-grained labels to individual responses than labels assigned locally per network origin.

### 9 Conclusion

We presented Flowsh, an information-flow controlled shell for AI agents.
Flowsh extends agent-level IFC to shell execution by tracking filesystem
and network inputs and enforcing policies on the observed effects of commands.
It stages file changes for policy checks before applying them to the host
filesystem and checks network requests before forwarding them.
Persistent file labels preserve information-flow restrictions across commands
and agent sessions.
This design allows safe information flows to proceed autonomously while
integrating policy violations with the agent harness’s approval workflow.

With an ideal approver, Flowsh requires 5.8×× fewer approvals
per completed knowledge task and 22.5×× fewer on Terminal-Bench
than the Lax sandbox.
Without approval, it achieves a 0% Byzantine attack success rate.
These results demonstrate that enforcing IFC on shell command effects can
improve the balance among security, autonomy, and utility.
