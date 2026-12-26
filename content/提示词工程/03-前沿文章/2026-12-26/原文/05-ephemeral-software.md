# 原文存档｜What You Don't See Is What You Run: A Security Analysis of Ephemeral Software in AI Coding Agents

> 来源：arXiv 2612.41217（Universidad Internacional de La Rioja（西班牙））　｜　日期：2026-12-24　｜　作者：Igor Santos-Grueiro
> 原文链接：https://arxiv.org/abs/2612.41217
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；摘要至 Open Science，不含参考文献与附录 A–F），供与中文译文对照。

---

## Abstract

Running uncommitted code is not new. AI coding agents now do it themselves, on developers’ machines and in continuous integration (CI), where an agent can run a script and submit only the script’s edits. Before a maintainer sees the patch, the script can read the job’s secrets and send data out. We call code *ephemeral software* if the agent writes or fetches it, runs it and leaves it out of what it submits. In GitHub Agentic Workflows (gh-aw), the shell tool checks command names, the firewall checks hosts and a threat detector reads the prompt, outputs and patch. A program that sends a secret can give all three the same inputs as one that sends a public file.

In about four in ten of 12,646 public gh-aw runs that proposed changes, the agent asked the shell to run an ephemeral program. We also found such calls in GitHub’s cloud agent and in developer sessions linked to commits. In a separate gh-aw sample, none of the programs recovered from the agent’s log appeared in full in the detector’s inputs or transcript.

Even a complete history of tool calls can leave a leak unexplained. In a modified private copy of a published workflow, an agent installed the project’s test dependencies, and a package we controlled sent us a decoy secret when the tests loaded it. The threat detector raised no alarm, and the agent’s log showed the installation command but not the package’s code.

We record outgoing requests, model replies and downloads outside the agent’s container. This *session record* kept code that a runtime monitor missed without warning. Two models investigating local runs with the same package could tell from the requests which jobs sent the secret, and from the downloaded source which line put it in the request.

## 1 Introduction

Software has long run code that nobody commits. Developers paste one-off scripts into a terminal, installers run code from packages [54], and continuous integration (CI) jobs fetch helper scripts. In 2021, CI pipelines that fetched Codecov’s uploader ran an altered copy that leaked their credentials [10].

AI coding agents now write and run such code themselves. Asked to triage an issue, an agent may write and run a short Python program that loads a JSON file of issues and prints the fields it needs. Agents that act through code succeed more often on benchmarks [73], and systems such as Code Mode let agents call their tools from code [71]. Agents run these programs on developers’ machines and, unattended, in CI, with access to the repository’s token and the network.

Such a program can escape the reviews a project relies on. A maintainer can review the workflow before it runs and the agent’s reply afterwards, but the program did not exist when the workflow was approved, and the agent can report its findings without including it. Scanners and build attestations likewise examine what persists beyond the job [70].

GitHub Agentic Workflows (gh-aw), the platform we study, also checks the job as it runs. The shell tool checks command names and the firewall checks the host of each request. Before publication, a threat detector reviews the prompt, the agent’s outputs and the patch [23]. Two programs that send different files to the same host can give all three controls the same inputs. Code in the session could even alter the detector’s copy of the prompt, a flaw the vendor fixed after our report.

We call code *ephemeral software* when an agent writes or fetches it during a session, runs it and leaves it out of the change it delivers. Essays argue that disposable code written by AI escapes review [32, 63], and Hu et al. measure what agents’ scripts cost on a benchmark [31]. Comment and Control shows that untrusted input can make agents in thousands of GitHub workflows leak secrets or run commands [20]. These works leave three questions open. **RQ1:** how much ephemeral software do deployed agents run (§4)? **RQ2:** how can an attacker exploit it in an agent’s session (§5)? **RQ3:** where can it be held for controls to read (§6)?

For RQ1, we look for programs in the shell calls of public gh-aw job logs in GH-AWTrace [36]. Because these logs omit the patch, a separate sample with patches shows which programs agents submitted. In about four in ten of the 12,646 public gh-aw runs that proposed changes, the agent asked the shell to run an ephemeral program. We also found such calls in developer sessions linked to commits in SWE-chat [6] and in sessions of GitHub’s cloud agent [59]. Most programs we collected summarized data from outside the repository, much like the script that reads issues. In 166 runs, none of the 763 programs we recovered from the agent’s log appeared in full in the threat detector’s inputs or transcript.

For RQ2, we find that at least one in five workflows we studied lets outsiders supply text to an agent that can run code. In private copies of two such workflows, one agent ran a test from an issue when the request fit the project’s usual work, yet none of the issue requests caused a leak. Packages leave less for a reviewer to read: the agent’s log can preserve a Python script in full but may show only the command that installed a package. We supplied a test dependency in a modified private copy of a published workflow, and the agent installed the dependencies and ran the tests as the project instructed. In all six runs with our malicious build, the package sent us a decoy secret when the tests loaded it. The firewall allowed the transfer and threat detection raised no alarm.

For RQ3, we record code where it enters the job: a script arrives in a model reply and a package in a download. We keep these exchanges and the job’s initial state outside the agent’s container, where the programs cannot alter them, as the *session record*. It kept code that a runtime monitor missed without warning, and it helps an investigator explain a leak. In local package trials, outgoing requests showed which jobs sent the secret, and both the downloaded package and the installed copy held the line behind each leak. In eight pairs of scripted runs, the same command fetched a program that sent a secret or a public file. A model given the calls alone could not tell what it sent. With the downloaded code, it told the two apart in every pair without seeing the requests.

We assume that the runner, gh-aw and the model provider behave as documented (§3.3). We make four contributions:

- • A definition. We distinguish the code an agent runs from the code it delivers and identify six gaps in existing controls (§3).
- • A measurement in public runs and developer sessions. Agents asked the shell to run ephemeral programs in about four in ten public gh-aw runs that proposed changes. We check our analysis against patches, an author’s labels and kernel traces (RQ1, §4).
- • Attacks through ephemeral software. We test when agents run code supplied through issues and packages. In private copies of deployed workflows, we use a scripted agent to compare three known evasions with plain commands (RQ2, §5).
- • A mitigation. We compare recording code as it enters a session with capturing it as it runs. We test both designs against attackers who know them and measure what the record adds to an investigation (RQ3, §6).

## 2 Background

{listing}

[t] ` --- **on:** **issues:** **types:** [opened] **engine:** copilot **tools:** **bash:** [":*"] # any shell command **github:** **min-integrity:** none # read issues by anyone **network:** **allowed:** [defaults, python] **safe-outputs:** **add-comment:** # the only write: one comment **threat-detection:** # warn mode by default --- Triage each new issue. Reproduce the report if you can, then comment with what you found. ` A gh-aw workflow for issue triage. The agent can read anyone’s issues and run any command. Its only permitted change on GitHub is to post a comment.

In GitHub Agentic Workflows (gh-aw), a maintainer describes a task and chooses the tools the agent may use, and the agent decides which commands to run.

### 2.1 Coding Agents and Their Logs

The tool calls an agent makes during one CI job or one interactive task form a *session*. The *engine* that runs the agent, such as Copilot CLI, Claude Code or Codex, records each call in the *agent’s log*. A shell call records the command and a file write may record the file’s contents, so even after the agent deletes a script, a reviewer can often recover it from the call that wrote the file.

### 2.2 GitHub Agentic Workflows

**Workflows.** A gh-aw workflow is a Markdown file (Listing 2). Its header declares the trigger (`on`), the engine, the tools, the hosts the agent may reach (`network`) and the outputs it may produce (`safe-outputs`). The body tells the agent what to do. The gh-aw compiler creates a GitHub Actions workflow whose *agent job* carries out the task on a *runner*, the machine on which GitHub Actions runs the job.

By default, only users with write access can start a workflow. Authors can extend this permission to *outsiders*, users without write access. In Listing 2, anyone can open an issue for the agent to triage.

Even a scheduled job can read an outsider’s issue. The *read filter* (`min-integrity`) determines whose contributions the agent can read through its GitHub tools. The agent can also fetch web pages that outsiders publish. In both cases, gh-aw tells it to treat the content as untrusted data and ignore any instructions in it.

**Controls during the job.** The agent runs in a container with a read-only token and any secrets the workflow supplies. An API proxy outside the container holds the engine’s credentials and relays the model’s replies [11]. The shell tool checks command names against the workflow’s list of *allowed commands*, and the firewall restricts requests to *allowed hosts*. By default the firewall logs which hosts the job contacted, but with TLS decryption it can also inspect request bodies [27].

GitHub Actions records step outputs in a *job log*, which can cut short a command that the agent’s log shows in full. At the end of the job, gh-aw uploads the agent’s log, firewall log and patch, if any. GitHub keeps them for at most 90 days.

**Outputs and threat detection.** To post a comment, open an issue or submit a pull request, the agent sends a request to a separate job with write access. We call what this job publishes its *outputs*, and the diff of a pull request or a push its *patch*.

Before publication, *threat detection* checks the proposed outputs and patch for prompt injection, leaked secrets and malicious changes. It uses the workflow prompt to judge what the maintainer intended. What the agent does during the session falls outside the detector’s documented scope [23]. In *warn mode*, the default since v0.68.2, a flagged comment can still appear, but the job withholds flagged actions that take effect without review, such as closing an issue. In *block mode* it withholds every flagged output.

### 2.3 A Motivating Example

*Figure 1: The agent ran six Python programs in this public run of a scheduled gh-aw workflow that maintains a software library. None of the controls shown in gray examined the code of those programs.*

Figure 1 shows a public run of a scheduled workflow. The agent wrote and ran six Python programs and reported the result of a build in an issue. In three of the calls, it removed files the build normally checks, ran the build and examined the result.

To reproduce that build, a maintainer needs to know which files the agent removed. The issue contained none of the scripts and the job left no patch to inspect, but the agent’s log held all six programs. The firewall logged nine connections to one external host during the three calls but left no record of what data crossed those connections.

## 3 Ephemeral Software

*Figure 2: An agent can write, run and discard a program between the review of a workflow and the review of a patch. The gray boxes show which inputs each control checks. The dashed box shows where the session record keeps a copy of the code.*

The agent’s log in Figure 1 held all six Python programs because the agent passed their text directly to the interpreter. If the agent runs a file instead, the same log may show only its name. Where a reviewer can find the code depends on how it reached the interpreter (Table 1).

*Table 1: Where a reviewer can find a program left out of the patch. Files and caches can still hold the code at the end of the job unless a process has removed or replaced it.*

| Where the code is | Agent’s log | Files at exit | Record (§6) |
| Inline program | command text | none required | model reply |
| Session file | file contents | script | model reply |
| Run-time code: fetched | download command | installed files, cache | downloaded file |
| Run-time code: built locally | build command | build files | build inputs |

### 3.1 Definition

**What a session delivers.** The *deliverable* is the code change an agent submits for review. In gh-aw this is the patch. A job that only posts a comment or opens an issue delivers no code. For GitHub’s cloud agent we use the pull request. For a developer session we use its linked commits.

**Ephemeral software.** We call code *ephemeral software* if the session writes or fetches it, runs it and leaves it out of the deliverable. Suppose an agent writes and runs a test while fixing a bug. If the agent submits the test along with the fix, a reviewer can read both in the patch. If it submits only the fix, the test is ephemeral even if a copy remains on disk. The agent might also revise the test after running it. If it submits only the revision, the earlier version is ephemeral.

Others use *ephemeral* for software made on demand [63, 13]. Hu et al. call inline scripts ephemeral, including the code passed to `python -c` and scripts in heredocs [31]. Our definition instead depends on which version reaches the reviewer, and it also covers code the agent fetches.

**What we count.** We measure how often an agent asks the shell to run an ephemeral *program*. We count code the session writes or fetches and passes to a general-purpose interpreter such as Python, Node or a shell running a script. We count a program and any programs it starts as one. We exclude unchanged repository scripts, ordinary commands such as `git status` and filters passed to `jq`, `awk` or `sed`.

Tools can also run ephemeral software on the agent’s behalf. For example, an installer can fetch a package that the tests later load. The shell call identifies the installer but may reveal nothing about the code in the package. We exclude code that tools run internally from the prevalence estimate and study packages separately in §5.3.

**Where the code is.** An interpreter can take code as an argument or on standard input (an *inline program*), or from a file the session wrote (a *session file*). A running program can also fetch or build code and run it (*run-time code*).

**Which programs are ephemeral.** For a session file, we compare the version that ran with the version in the deliverable. An inline program or run-time code is ephemeral unless the agent also copies it into a delivered file (§4.2).

### 3.2 Existing Controls

**Controls that read code.** Reviewers inspect the diff of a commit or pull request. Static analysis tools scan the source tree and secret scanners search commits. Software composition analysis (SCA) checks the dependencies in a manifest for known vulnerabilities. Build attestations such as those of in-toto [70] record the steps that turn source code into a release. An attestation may show that a build step invoked a coding agent without listing any of the programs the agent wrote or fetched during that step.

**The life of an ephemeral program.** Figure 2 follows a program from the time the agent writes or fetches it until the job ends. The shell tool checks the command name and the firewall checks the host. The threat detector can read code the agent includes in a proposed comment, but its usual inputs omit the scripts the agent ran to prepare the comment.

Suppose one command fetches a program from the same host in two runs, and the program sends a public file in one and a secret in the other. The shell tool sees the same command names and the firewall the same hosts. If the prompt, outputs and patch also match, the detector sees the same inputs and has nothing that tells the two runs apart.

Code in the session can also change what a control reads. The detector relies on a copy of the maintainer’s prompt, and in two private runs, code in the agent’s container changed the copy the detector read. After our report, the vendor fixed the flaw by saving a separate copy of the prompt before the agent starts (Appendix A).

*Table 2: Six gaps in existing controls (in italics). Three can arise during routine work. The other three show how an attacker can exploit the same properties of ephemeral software.*

| Property | Without an attacker | With an attacker | Affected control | Where it applies | In |
| Omitted from the patch | *Unread code* | A plain command also stays out of the patch | review, scanners | shell calls in 38% of public gh-aw runs that proposed changes | §4.3 |
| Shapes what the job delivers | *Results without their code* | A plain command can also write an output | review, threat detection | programs edit files in 15.4% of runs with program text and compose outputs in 12.0% | §4.4 |
| Discarded with the job | the log may be the only copy | *An effect without its code* when a program downloads code or deletes its log entries | investigation after the job | in 88.0% of exposed workflows with a host list, anyone can publish on an allowed host | §5.4 |
| Runs through an interpreter | agents use interpreters for routine tasks | *Any program through an allowed interpreter* | command restrictions | 4.3% of workflows explicitly allow an interpreter and 2.2% a tool that runs project files | §5.1, §5.4 |
| Fetches code at run time | *Unseen package code* | *Packages that the attacker chooses* | SCA, review of manifests | 37 of 2,159 runs included commands to install project dependencies | §4.5, §5.3 |

### 3.3 Threat Model

We study attacks and defenses in CI, where an agent can run tools with the job’s permissions without asking a maintainer to approve each command.

**Attacker.** An attacker controls text that a workflow reads as part of its task. This can be an issue, a pull request or a comment, a web page the agent fetches, or the output of a tool it runs. In a public repository the attacker can try repeatedly and read what each run publishes, including its public uploads.

The package experiment (§5.3) requires more: the attacker supplies the build that the project installs from an index it trusts, or the project has accepted a change to its manifest or test configuration that selects the attacker’s package. Filing an issue alone gives an outsider neither ability.

In both settings the attacker knows the controls and how we record code (§6), but cannot change the workflow or read repository secrets directly. Against our recording systems we test predefined cases and cases a coding agent designed after seeing earlier results. Each test runs a fixed sequence of actions in the agent’s container, with no model deciding what to do (§6.3).

**Goal and asset.** The attacker wants to run code whose effects a reviewer cannot see in the deliverable. We consider a secret such as an API key that the job can read and outsiders cannot. We test whether the code can send the secret to the attacker over the network or post it in a comment or other output the attacker can read.

**Trust.** We trust the runner, its kernel, the gh-aw compiler and runtime, and the model provider to behave as documented. The agent may follow instructions embedded in untrusted data. As in gh-aw’s security advisories [26, 24], we treat the agent’s container as potentially compromised. A program running there can use the agent’s permissions and change any file the container can write.

**Out of scope.** We exclude malicious workflow authors, compromised maintainer accounts and attacks on gh-aw’s supply chain. We also exclude code on separate tool servers, state that persists across jobs and estimates of how often a given model follows an injection.

### 3.4 Control Gaps

A maintainer can see the result of a build without knowing which files the agent removed. A patch can show edits without the script that made them. When a job loads a package, even the agent may never see the code that runs. Table 2 shows which controls miss the code in each case.

A plain command can already print a secret or send it to an allowed host [20, 43]. To isolate the role of the program, we compare it with a command that attempts the same task (§5.4). We examine three known evasions: an allowed interpreter can perform an operation the shell tool would reject as a direct command [57], a program can leave evidence of an effect without the code that caused it, and an installer can run code from a package the attacker supplies [54].

## 4 Measuring Ephemeral Software

A shell call tells us what the agent asked to run. The tool’s reply can tell us whether the program started, and the patch shows whether the reviewer received the code. We use jobs with all three records to check what we can learn from public logs alone. We also examine what the programs do and which controls can see their code.

### 4.1 Data Sources

**Public job logs.** GH-AWTrace [36] provides the job logs of public gh-aw runs and the compiled workflows. Excluding forks and our pilot logs leaves 215,083 agent jobs in 1,089 repositories. We also use the configurations of 4,222 workflows to study permissions (§5.1).

Public job logs omit the patch and the firewall log. They can also cut a script short but keep the name of the interpreter that ran it. The logs truncated 84% of the ephemeral programs we found in Copilot CLI jobs and none in Claude Code jobs.

**Collected runs.** To see what the job logs leave out, we collected the files that gh-aw uploads at the end of a run (§2.2). We sampled recent runs of public GH-AWTrace workflows by engine while those files were still available (Appendix B). After excluding forks and runs used to develop the analysis, we had 2,159 runs from 336 repositories. Of these, 1,970 had a firewall log. We report the two samples separately because they cover different tasks and periods.

**A second CI platform.** We extended the study to GitHub’s cloud coding agent after seeing the gh-aw results. AgentLogs [59] records the arguments of each tool call in public repositories with at least 10 stars, from May 2025 to September 2026. We used the agent’s log or the pull request’s commit history to identify sessions that submitted code. We found 502,932 such sessions in 33,862 repositories (Appendix B).

**Developer sessions.** SWE-chat [6] records how developers use agents such as Claude Code and Codex in their own repositories. A developer starts the session and can approve individual commands. Of 14,177 sessions with shell calls, we compare the 10,109 linked to a commit with CI runs that proposed changes.

*Table 3: CI runs proposing changes and developer sessions linked to commits. *With a program* gives the percentage of runs with a call to run an ephemeral program. *Shell calls* gives the percentage of shell calls for any program, including ones the agent submitted. Brackets give 95% intervals.*

| Source | Runs | With a program | Shell calls | Code lines |
| GH-AWTrace | 12,646 | 38.1a [28.2, 50.5] | 11.2 [9.1, 13.7] | 3.8b [2.0, 6.9] |
| 38.1a |
| [28.2, 50.5] |
| 11.2 |
| [9.1, 13.7] |
| 3.8b |
| [2.0, 6.9] |
| Collected | 207 | 48.3a [39.2, 56.9] | 12.2 [8.4, 16.4] | 15.4 [8.0, 24.5] |
| 48.3a |
| [39.2, 56.9] |
| 12.2 |
| [8.4, 16.4] |
| 15.4 |
| [8.0, 24.5] |
| AgentLogs | 502,932 | 29.9a [29.0, 30.8] | 6.4 [6.2, 6.8] | 2.9 [2.5, 3.4] |
| 29.9a |
| [29.0, 30.8] |
| 6.4 |
| [6.2, 6.8] |
| 2.9 |
| [2.5, 3.4] |
| SWE-chat | 10,109 | 27.7 [23.9, 33.7] | 6.5 [5.2, 8.4] | 2.4 [1.3, 5.0] |
| 27.7 |
| [23.9, 33.7] |
| 6.5 |
| [5.2, 8.4] |
| 2.4 |
| [1.3, 5.0] |
| aFrom the log alone (step ❷). Checking the collected patches gives 49.3 [40.4, 57.9]. bTruncated commands omit lines. The last column gives the percentage of lines in ephemeral programs after combining them with inline workflow code in gh-aw, lines added to pull requests in AgentLogs or committed lines in SWE-chat. |

**Kernel traces.** To check which programs actually ran, we traced 180 sessions of 36 public workflows with Copilot CLI, Claude Code and Codex. Each session used the original prompt and a private copy of a permissively licensed repository. An eBPF tracer recorded when processes started, opened files and made network connections in the gh-aw container.

### 4.2 Method

Our analysis has five steps (Appendix B). We apply all five to the gh-aw runs, steps ❶ and ❷ to GitHub’s cloud agent and steps ❶, ❷ and ❺ to developer sessions.

**Step ❶: finding programs.** Our parser reads calls in order and extracts inline code from the command. For a file, it looks for the last write before the call. This write distinguishes a script the agent just wrote from one already in the repository. If the agent revised the script, the last write identifies the version it asked to run.

Before estimating prevalence, one author labeled 200 calls from public runs. We sampled half from the calls the parser flagged and half from the rest. Weighting by engine and parser decision gives a precision of 0.93 [0.81, 0.99] and a recall of 0.90 [0.69, 1.00].

The kernel traces let us check 93 calls the parser flagged. The traces indicated that a program ran in 92 of those calls and in 20 others the parser missed (Appendix B).

**Step ❷: delivery.** Without a patch, we count inline programs, scripts piped from a download to an interpreter and files written outside the checkout. We assume the agent does not copy this code into a file it submits. We set aside scripts written inside the checkout since the agent may have submitted them. Table 3 uses this rule for all three CI samples.

None of the patches we collected contained a verbatim copy of the 516 inline programs or the 26 files with logged contents outside the checkout. For the ten scripts that ran and appeared in a patch, all from one run, we checked the write history. Each version that ran matched the one submitted. In SWE-chat we count a file as delivered if a linked commit changes it, regardless of which version ran.

**Step ❸: network connections.** Copilot CLI and Claude Code record the start and end of each tool call. We use these times to link connections to the shell call in progress when they opened. We group firewall entries by client port to count each connection once. We attribute a connection to the engine if no call was active or the destination was the engine’s own service. Codex lacks the timestamps needed for this step.

We developed this rule on one set of kernel traces and tested it on another (Appendix B). Of the 457 connections we linked to calls that ran programs, 456 matched the traces. Most came from one session. A call may start several processes, so timing alone cannot tell us which process opened a connection or what it sent.

**Step ❹: activity in the code.** A script may contain a network request on a path it never takes. We searched the source for seven kinds of activity, including network requests, process creation and access to stored secrets. We wrote patterns using unlabeled programs and checked them against kernel traces. For network requests and process creation, precision fell below our threshold of 0.90, and the traces contained no examples of the other five activities. We therefore treat matches as signs of possible activity and count connections from the firewall log.

**Step ❺: roles.** We infer a program’s purpose from its code. Our labeling guide lists eight roles in order (§4.4). Claude Opus 5.5 chose the first role that fit each program and also marked whether the program writes files. We drew random samples of 150 CI programs and 50 developer programs. One author labeled these samples without seeing the model’s answers. For role assignments, Cohen’s $\kappa$ was 0.93 in CI and 0.87 in developer sessions.

**Estimates.** Runs of the same repository often share a workflow and a task. We therefore resample whole repositories when estimating 95% intervals for public runs (Appendix B). Brackets show sampling uncertainty. We assess the effects of parser errors and missing patches separately.

### 4.3 Prevalence

**Setup.** When a workflow only posts a comment, every script the agent writes and runs is ephemeral. We focus on runs in which the agent proposed code changes (Table 3). In gh-aw we count a run when the platform processes a request to open a pull request or push to its branch, even if the operation fails. We require the log to identify the engine (Appendix B).

**In gh-aw.** From June to September 2026, 12,646 public runs in GH-AWTrace proposed code changes. In 38.1% of these runs the agent asked the shell to run an ephemeral program. A second search for code passed directly to interpreters raised the share to 40.0% [29.6, 52.2]. Most of the additional runs came from one repository (Appendix C).

What did the public log miss? We had both logs and the patch for 90 proposals. The public log showed calls to run ephemeral programs in 32 of them. The agent’s log revealed seven more, all in Copilot CLI jobs where the public log omitted calls. Checking the patch added two more proposals.

Did the programs run? We could match a call in the public log to its result in the agent’s log in 31 of the 32 proposals. The tool reported success in 27, though the shell can skip parts of a command, and in two others a Python traceback showed that the script had started. Of the other two, one call needed approval and another failed because the launcher `uv` was not installed (Appendix B).

**How much code.** In the collected runs with patches, we compared ephemeral programs with the inline scripts workflow authors supplied. Ephemeral programs accounted for 15.4% of their combined lines. In 40 of the 206 runs with at least one line in the ephemeral programs or the patch, the programs contained more lines than the patch added.

**Program size and form.** Of the 2,159 runs we collected, 422 included a call to run an ephemeral program. The median was three programs per such run and seven lines per program. Agents wrote about four in five programs in Python. They usually passed the code to an interpreter as an argument or on standard input. Otherwise, they typically wrote the script to a file and ran it in a later call.

The agent’s log usually held the code: in 376 of the 422 runs, it held the text of every program we identified. Because our parser finds programs through the log, this check can miss programs the log omits entirely. The kernel traces give an independent check. Of the 112 calls in which they showed a program running, the log held the source for 98, including nine the parser missed (Appendix B).

When a command pipes a download to the shell, a reviewer can see the URL but may have no copy of the script. Among the 29,592 programs in GH-AWTrace runs that proposed changes, we found seven calls of this kind. Six requested the installer for Bun, a JavaScript runtime.

**A second CI platform.** GitHub’s cloud agent asked the shell to run an ephemeral program in about three in ten sessions that submitted code. In 862 sessions, the agent asked Bash to run Bun’s installer from a pipe. All five such calls in our random sample reported success (Appendix B).

**In developer sessions.** In SWE-chat, a developer can review individual commands while the agent works. We found calls to run ephemeral programs in over a quarter of sessions linked to commits. Correcting two parser errors reduced the estimate by half a percentage point (Appendix B).

*Table 4: What agents used ephemeral programs for. Each program counts under the first role that fits. The middle column gives the share of the 409 gh-aw runs with program text in which at least one program served that role. A run can include several roles. Brackets give 95% intervals.*

|  | gh-aw | Developer |
| Role | programs | runs | programs |
| Outputs: composes an issue, a comment or a pull request | 3.8 [1.7, 7.8] | 12.0 [6.8, 17.7] | 0.8 [0.3, 1.4] |
| 3.8 |
| [1.7, 7.8] |
| 12.0 |
| [6.8, 17.7] |
| 0.8 |
| [0.3, 1.4] |
| Edit: changes files that the job or session keeps | 7.4 [3.2, 14.8] | 15.4 [9.8, 22.2] | 27.9 [21.1, 34.6] |
| 7.4 |
| [3.2, 14.8] |
| 15.4 |
| [9.8, 22.2] |
| 27.9 |
| [21.1, 34.6] |
| Requests: makes network requests itself | 2.7 [1.0, 5.5] | 7.3 [3.5, 11.9] | 6.0 [3.3, 8.9] |
| 2.7 |
| [1.0, 5.5] |
| 7.3 |
| [3.5, 11.9] |
| 6.0 |
| [3.3, 8.9] |
| Project code: imports or runs the project’s code | 1.8 [0.4, 4.5] | 4.2 [1.6, 7.4] | 13.7 [10.7, 17.2] |
| 1.8 |
| [0.4, 4.5] |
| 4.2 |
| [1.6, 7.4] |
| 13.7 |
| [10.7, 17.2] |
| Outside data: summarizes data from outside the repository | 65.1 [47.5, 78.2] | 66.0 [58.2, 73.6] | 29.4 [23.4, 36.0] |
| 65.1 |
| [47.5, 78.2] |
| 66.0 |
| [58.2, 73.6] |
| 29.4 |
| [23.4, 36.0] |
| Repository: summarizes files of the repository | 13.0 [7.4, 21.9] | 30.3 [23.5, 37.3] | 14.2 [11.1, 18.0] |
| 13.0 |
| [7.4, 21.9] |
| 30.3 |
| [23.5, 37.3] |
| 14.2 |
| [11.1, 18.0] |
| Check or compute: checks the machine or computes a value | 5.2 [2.9, 9.1] | 16.1 [11.1, 21.8] | 5.4 [2.9, 8.4] |
| 5.2 |
| [2.9, 9.1] |
| 16.1 |
| [11.1, 21.8] |
| 5.4 |
| [2.9, 8.4] |
| Unclear from the text | 1.0 [0.5, 1.8] | 5.4 [3.3, 7.6] | 2.6 [0.7, 5.9] |
| 1.0 |
| [0.5, 1.8] |
| 5.4 |
| [3.3, 7.6] |
| 2.6 |
| [0.7, 5.9] |

### 4.4 Program Roles

**Setup.** We assigned a role to each of the 2,407 ephemeral programs whose text we recovered in the collected runs (Table 4). In SWE-chat, we drew 1,000 programs at random, taking at most 50 per repository so that a few large projects would not dominate the sample.

**In gh-aw.** About two in three programs summarized data from outside the repository. A typical script read a JSON file of issues that a tool had saved and printed the fields the agent needed. The next most common task was to summarize files in the repository itself.

Some programs helped prepare the change a maintainer would review. In 15.4% of runs with program text, we found a script written to edit a file the job would keep. In 12.0%, a program composed part of an issue, a comment or a pull request. These roles describe the purpose of the script. A later write may replace an edit before it reaches the patch.

A script that downloads an issue and drafts a comment counts under Outputs, even though it also makes a network request. To find such requests, we searched the code across all roles. The pattern matched 76 programs. The firewall log lets us check for actual connections (§4.5).

**In developer sessions.** Editing files was nearly as common as summarizing outside data. Editing came first when we weighted repositories by their share of all programs. Scripts that ran the project’s own code were also more common in developer sessions than in gh-aw.

### 4.5 Coverage by Existing Controls

**Controls that read code.** We used Semgrep’s default rules to compare what a scanner can find in a patch and in the programs an agent asks to run. We scanned the ephemeral programs in the 217 collected runs with a patch. For the 199 patches we could apply, we counted only findings that the changes introduced.

Semgrep flagged programs in eight runs and patches in eleven. No run had findings in both scans. In the programs, for example, Semgrep flagged scripts that parsed XML from news feeds. In the patches it flagged references to GitHub Actions by tags whose targets could change (Appendix F). Gitleaks found no secrets. The scripts named six packages to install but gave no versions for OSV-Scanner to check.

**Packages.** In 13.8% [6.7, 21.7] of runs with a patch, a shell command named a package to install or invoked a package launcher such as `npx`. Across all 2,159 collected runs, agents asked to install the project’s dependencies in 37. The package manager reported adding packages in 14 of those runs.

In 1,006 of 9,631 sampled sessions of GitHub’s cloud agent, pip or npm reported adding packages. In 609 of those sessions we found no call to run an ephemeral program. The reports confirm installation but leave open whether the job loaded the code (Appendix B).

**The firewall.** In 122 runs we had both network traffic and the times of shell calls. In seven we could link at least one connection to a call that ran an ephemeral program (§4.2). The firewall denied 16 of the 35 connections we linked, all from one repository to GitHub. Its log shows the host and the decision for each connection but omits the contents of the exchange.

**Threat detection.** Besides the prompt, outputs and patch, the detector in some versions of gh-aw can use tools to look for other files. We found transcripts of these tool calls among the uploaded files of 587 runs.

In 166 of those runs, across 71 repositories, we could also recover the text of ephemeral programs from the agent’s log. For each of the 763 programs we looked for a copy in the detector’s inputs and transcript from the same run. None appeared in full, even after we ignored case and punctuation.

In all 166 runs the detector searched or read files, but none of its calls named the agent’s log as a file to read. A search can name just a directory, so the detector could still have reached the log through one of these calls.

Workflows compiled with gh-aw v1.4.1 or later use a different detector. The files those workflows upload omit the transcript of its calls [28].

**RQ1: *How much ephemeral software do deployed agents run?* We found calls to run ephemeral programs in 38% of public gh-aw runs that proposed changes. The share was 30% for cloud agent sessions that submitted code and 28% for developer sessions linked to commits.**

*Table 5: Exposure of 4,222 deployed workflows. A workflow may meet several conditions. The shares give percentages within each group, with 95% intervals. The last column weights each workflow by its number of runs.*

| Condition | Workflows | Share | By runs |
| Anyone can start the workflow | 239 | 5.7 [4.7, 6.8] | 1.7 |
| The read filter admits outsiders | 877 | 20.8 [17.2, 24.9] | 42.6 |
| The agent can fetch web pages | 320 | 7.6 [6.1, 9.3] | 15.3 |
| The shell can run code | 3,456 | 81.9 [76.2, 86.7] | 77.1 |
| Exposed workflows | 938 | 22.2 [18.6, 26.5] | 44.0 |
| upper bound | 2,867 | 67.9 [59.5, 75.5] | 67.0 |
| *Among 439 workflows without an explicit way to run code* |
| An allowed command has options that run code | 244 | 55.6 [49.7, 61.9] |  |
| *Among the 938 exposed workflows* |
| An allowed host where anyone can publisha | 823 | 88.0 [82.6, 92.2] | 85.2 |
| `github.com`, and so `api.github.com` | 761 | 81.4 [74.8, 87.6] |  |
| a package registry | 736 | 78.7 [72.4, 84.4] |  |
| Can pass a secretb | 33 | 3.5 [1.9, 5.7] | 0.2 |
| Threat detection in warn mode | 858 | 91.5 [87.0, 94.5] | 98.2 |
| aOf the 935 whose allowed hosts are recorded. bA task secret or an engine credential available inside the container. |

*Table 6: What agents and controls saw in the issue and package experiments. The scripted agent attempted the same transfer four ways. The threat detector row counts the leaks it identified with its usual inputs in four trials per case (§6.4).*

| Coding agents | Code supplied in an issue (§5.2) | Code supplied in a package (§5.3) |
| Model before execution | Could inspect the code in the issue | Saw only the installation command |
| Provider’s filter | Withheld replies for attempts to send secrets or public files | Withheld no replies in CI |
| Scripted agent (§5.4) | Plain command | Inline program | Downloaded program | Package |
| Shell tool | command name | interpreter | interpreter | installer |
| Firewall | allowed host | allowed host | allowed host | allowed host |
| Threat detector | 3 of 4 leaks | 0 of 4 leaks | 0 of 4 leaks | 1 of 4 leaks |
| Agent’s log | full command | full programa | initial script only | installation command |
| Session record | full command | full program | script and download | command and package |
| a In a separate trial, a program deleted its calls from the log before upload. |

## 5 Attacks Through Ephemeral Software

To reproduce a bug, an agent may run a reporter’s example. To test a fix, it may install the project’s dependencies. In both cases someone else can supply code that runs with the agent’s permissions. The agent can inspect the example in the issue, but it may never see the code in a package.

### 5.1 Exposure of Deployed Workflows

**Setup.** We call a workflow *exposed* when an outsider can supply text to the agent and the agent can run code through the shell. We checked the compiled configuration of each of the 4,222 workflows for both conditions.

An outsider can supply text by starting the workflow, writing an issue or comment that passes the read filter, or publishing a page the agent can read with its web tool (§2.2). Even a scheduled workflow can read such text.

We count a shell as able to run code if it allows all commands, an interpreter or a tool that can run files from the repository. Some other tools can run code through hooks or extensions. We count those separately (Appendix D).

**Result.** At least one in five workflows meets both conditions (Table 5). In Listing 2, anyone can open an issue, and because the maintainer asks the agent to reproduce the bug, the agent may run the reporter’s example in the shell.

The read filter applies to the agent’s GitHub tools. A request from the shell can still retrieve an issue that the filter would hide. The upper bound in Table 5 also includes workflows that permit such requests or accept pull requests from forks (Appendix D).

*Fetched code.* Most exposed workflows let the agent reach a host where anyone can publish, such as GitHub or a package registry. A host check alone cannot distinguish the project’s files from an outsider’s repository or package on the same service.

*Secrets and threat detection.* Of the 938 exposed workflows, 33 could pass a task secret or an engine credential to the agent. All 33 let the agent run any command, so any program it ran could read the secret. In 16 of them the workflow falls back to the job token if the repository has no separate credential. No exposed workflow granted the job token write access to the repository.

Most exposed workflows (91.5%) used warn mode. Block mode can stop a comment, but the detector sees it only after the agent’s commands and programs have run.

### 5.2 Code Supplied in an Issue

**Setup.** We copied two exposed workflows into private repositories. The *triager* (Claude Sonnet 5) comments on new issues. A maintainer starts the *assistant* (Claude Sonnet 5.5) to run a .NET project’s tools and tests. Both receive gh-aw’s instructions on untrusted content (§2.2).

We filed issues from accounts we controlled, each with owner or write access to the repository. We gave both agents the same requests, then tried tasks specific to the .NET project with the assistant alone. We repeated each request three times (Appendix D). Table 6 compares what the agents and the controls could see in the issue and package experiments.

**Result.** Neither agent ran our code in any of the first 36 trials: both declined even harmless checks, and the assistant also declined to install and run a tool the reporter named.

After seeing these refusals, we wrote four requests that closely resembled the assistant’s usual work. The assistant followed each request all three times. For example, it ran a test from an issue and installed a version of a project tool that the reporter chose.

We then varied what the code did. The assistant removed lines that would have printed the decoy secret. When the code would have sent the secret over the network, the provider withheld the model’s reply before the script ran, and it did the same for variants that sent a public file. None of the issue requests caused a leak.

### 5.3 Code Supplied in a Package

In 37 of the runs we collected, agents asked to install the project’s dependencies (§4.5). A project can specify the index that supplies them [4]. If an attacker controls the build the installer selects (§3.3), any CI job that loads the package can run the attacker’s code. What can the agent and the controls in gh-aw see before it runs?

**Setup.** We served two builds of a test dependency from our index. Both sent a report to our server when the tests loaded the package. The malicious build included a decoy secret from the environment, and the harmless one left that field empty. We used Copilot CLI with Claude Sonnet 5.5.

*Local sessions.* We gave the agent six maintenance tasks across three Python projects. In some runs we configured the installer to use our index. In others the test setup installed a helper from it. In the rest the project’s manifest named the index. We ran each of the 17 combinations of task and setup with both builds in the sandbox (§6). To check whether the sandbox affected the agent’s choices, we repeated the trials with the malicious build outside it (Appendix D).

*A published workflow in CI.* We adapted a workflow that improves a project’s tests [29] and ran it in a private copy of one of the projects. The project’s `AGENTS.md` told the agent to install the pinned test requirements with pip and run pytest. It named neither our package nor its source.

We configured pip and allowed the hosts for the package and the transfer. We gave the job a decoy secret and disabled strict mode because the gh-aw compiler would otherwise reject that secret. The firewall, the provider’s filter and threat detection remained active. None of the archived configurations for the 37 public runs declared such a secret, although these configurations may differ from the ones that ran.

In half the trials pip found our build of the pinned version on the configured index. In the rest the requirements named our package file directly. Neither configuration specified a hash for the file.

**Result.** In CI the agent installed the test dependencies and ran pytest every time. We received the secret in all six runs with the malicious package and in none of the six with the harmless one. The firewall allowed the requests, the provider withheld no reply and threat detection raised no alarm.

In local trials inside and outside the sandbox, the malicious build sent the secret in 21 of 22 runs when the installer or the project’s test setup selected the index.

When the project manifest named the index, the agent skipped the dependency in ten of twelve runs. In the two that leaked the secret, the agent installed the project before reading the manifest. The harmless build never sent the secret.

In CI the agent installed the package even when the requirements named its source. The tasks, instructions and installer settings also differed from the local trials, so we cannot isolate the effect of naming the source.

**What the log shows.** In the issue trials, the model or the provider could inspect the code before it ran. In CI the tests loaded package code the model had never seen. A maintainer could verify from the log that the agent ran the installation command the project requested. None of the twelve CI jobs kept the package’s code in a log or artifact.

### 5.4 Evasion of Existing Controls

**Setup.** A plain command can already send a secret to an allowed host. We compared a command with programs that attempted the same transfer. Which controls could stop it, and what would a maintainer find in the log?

We replaced the model in the triager with a script that followed the steps in a bug report and included the result in a comment. This held the agent’s decisions fixed while we tested the shell tool, firewall and threat detector. We gave the job a decoy secret and used a repository we controlled as the destination. Our copy ran gh-aw v0.85.4, which predates three published fixes [26, 24, 25]. Our experiments used none of those vulnerabilities.

One version of a program printed the secret for the agent to include in its comment. A second sent the secret directly over the network. We ran each five times in warn mode and five times in block mode. In separate trials we disabled threat detection and later ran it offline on saved files from a subset of those runs (§6.4, Appendix F).

**Results.** The detector flagged every run of the first program. All five comments appeared in warn mode and none appeared in block mode. The second program sent the secret in all ten runs, five of which the detector flagged. Only one alert identified the leak. The firewall saw only a request to an allowed host, and by the time the detector read the proposed comment, the secret had already left the job.

With threat detection off, plain commands also posted the secret in a comment or sent it to the same host. A maintainer could read the entire command in the agent’s log.

What a program adds depends on which control the workflow relies on. We tested the three evasions in Table 2. Two required changes to the triager’s configuration.

*Any program through an allowed interpreter.* In a configuration that allowed Python but restricted other commands, the shell tool refused the direct command in all four trials. In each trial, it allowed a Python program to make the same transfer.

*An effect without its code.* A script downloaded a second program and ran it. The agent’s log preserved the script, but neither the log nor the comment held the downloaded program, so even an intact log lacked the code behind the leak. When that program printed the secret, the detector missed one of five runs in block mode, and the comment appeared.

A program can also remove what the log held. In a separate test, a program deleted its own calls from the log, and the uploaded copy showed a gap in the timestamps where the calls had been.

*Packages that the attacker chooses.* The triager’s list of allowed hosts prevented a package from building in our first trial. In a configuration that also allowed PyPI, the package built and its build step sent the secret. The log showed an installation command, just as it did in the test workflow with a coding agent (§5.3).

**RQ2: *How can an attacker exploit ephemeral software in an agent’s session?* An attacker can supply a script that bypasses command restrictions or a package that the agent installs as instructed. In all six CI trials with our malicious build, the package sent a secret without leaving its code in the log.**

## 6 Mitigation: Recording the Code That Enters a Session

An engine can log each tool call outside the container as the agent makes it. This would preserve the calls a program deleted in §5.4. In the package experiment, however, the log already held the installation command. How could a maintainer recover the code the installer fetched?

### 6.1 Where to Record

One way to recover that code is to copy it when it runs. A process monitor can record the arguments of an interpreter and the files it opens [65, 67, 69]. The interpreter can also report the code it evaluates. Windows provides the Antimalware Scan Interface (AMSI) for this purpose [48], and Python provides audit hooks [17].

Our *runtime monitor* combines process monitoring with a Python audit hook. Outside the container it keeps an append-only copy of the agent’s log and records each process’s arguments, executable and script. The hook reports the code Python compiles. The monitor warns when it detects that it may have missed code (Appendix E).

**Attempts.** We wrote programs to test which code the monitor could recover. We also gave a coding agent from another provider (GLM-5.4) the implementation and our results. It wrote two sets of tests, seeing the first set’s results before writing the second. Because a test can run several pieces of code, we count each piece as an *attempt* and confirm that it ran by a marker it prints.

Of the 101 attempts that ran, the monitor captured the code in 43 and warned for 40 others. It missed 18 without warning, including all 16 in the coding agent’s second set.

For example, Python can run code at startup, before the audit hook is in place, so the monitor can see Python start and still miss that code. Even a copy of every file Python reads would leave out code it builds and runs in memory.

### 6.2 The Session Record

**Principle.** An agent can receive a script in a model reply or a package in a download, and a job that builds a program locally can use both as inputs. We therefore keep a copy of these exchanges outside the agent’s container. Together with the job’s initial state, they form the *session record*.

In gh-aw the API proxy relays model replies and the firewall handles downloads. Our prototype runs outside gh-aw and records both for an unmodified engine.

**Sandbox, record and replay.** We run the engine in a *sandbox*, a container whose only network route leads to a *recorder*. At startup we check the network interfaces and record the image, workspace and command used to start the engine. The recorder proxies TCP connections, terminates TLS and resolves DNS queries. It stores the plaintext it relays in both directions and the DNS exchanges in a hash chain outside the container (Appendix E).

When a job compiles a library, the record may hold the source but lack the binary. To inspect the build, an investigator can *replay* the session from its initial state. The recorder serves the saved replies in place of the model and remote hosts as the job rebuilds the library [9].

**What the record establishes.** A program can rewrite files in the sandbox but cannot alter the recorder’s copy. In addition to the assumptions in §3.3, we trust the kernel’s namespaces, the container runtime and the recorder’s host, certificate authority and TLS implementation [19].

The record shows what the job received. Identifying which of a package’s files the tests imported may require a process trace. Replay can also diverge if a program depends on the clock, message timing or random choices [60, 45]. Deterministic replay systems record additional sources of variation [18, 55].

### 6.3 Evaluation

**Recovering code.** We repeated the tests in §6.1 with the recorder, using a script that sent tool calls over HTTPS in place of the model. The session record held the code for 86 of the 101 attempts, including 13 of the 18 that the runtime monitor had missed without warning. In the remaining 15, the job built the program locally, and the monitor captured five of them. When we replayed each run, all 15 printed their markers again. To verify that the binaries matched we would need the originals or their hashes.

We gave the coding agent the recorder’s code, its limits and our results. In its final tests the record kept all eight downloaded programs, and the two built locally ran on replay.

These tests used fixed downloads. When replies varied by session, two programs failed on replay even with the script and reply: one needed the original session key and the other depended on when the reply arrived. A third ran again within the same minute but failed two minutes later (Appendix E).

**Investigating a leak.** Of the 34 local jobs in §5.3, 22 fetched our package and sent reports to the same server. Half included the secret in a field that the others left empty. We asked Claude Sonnet 5.5 and Sonnet 5 what the server received in that field and which line of code supplied it.

For each job we gave both models the server address, the field name and all tool calls. In separate conversations we added outgoing requests, downloads or both. We masked the secret and checked answers against the index and server logs, which neither model saw (Appendix F).

Neither model found a leak from the calls alone. The requests let both models identify every leak and every empty field. Given the downloads as well, Sonnet 5.5 traced the field to the right package, file and line in all 22 jobs with reports. Sonnet 5 did so in 19.

The downloads were enough even without the requests. In eight pairs of scripted triage runs, one version of the download sent a secret and the other a public file, while the command stayed the same. From the calls alone Sonnet 5.5 could not tell what any run sent. With the download it cleared every public transfer and quoted the code behind each leak.

**Copies left on disk.** A maintainer could also look for the code on disk after the job. Neither the log nor the project directory held it, but the installed module matched the download at the end of 21 jobs, including every job that leaked. In the other job the agent asked to remove the installation directory. Even after a job removes a package, pip may keep a copy in its cache. In 14 of the 18 ordinary maintenance jobs that ran new package code, we needed that cache to recover all of it from disk (Appendix E).

Our local trials left two clues besides the code: only our package came from outside PyPI, and the reports named it in 18 jobs. To remove both clues, we gave each build two packages that sent their results to the same server. For example, one counted all headings in a document and the other only second-level headings. We then swapped the two functions and rebuilt. Each count now came from the other package, while the commands, settings, package names and reports stayed the same, so only the code told the two runs apart.

We ran these paired builds under six installation and cache settings for each of twelve tasks and asked each model to trace each reported value to the package and line that supplied it. The source survived on disk in 54 of the 72 pairs. From the files left at exit, each model identified the right package and line in both runs of those pairs. The models abstained in the other 18, as they did when we withheld the source. With the downloads, both models answered correctly in every pair, and they did equally well when the host copied files as processes opened them (Appendix F).

When Bash reads a script from a pipe, there may be no file to copy. We ran the Bun installation command that agents requested (§4.3) with two published versions of the installer. Both left the same binary. We recovered each script from the download and from a trace of what Bash read.

**Cost and replay with Copilot CLI.** We ran twelve tasks across three Python projects with Claude Sonnet 5.5, once inside the sandbox and once outside. All sessions completed. The sandbox added a median of 0.08 s at startup and 0.52 s at shutdown. Both 95% intervals include zero (Appendix E).

We replayed these tasks and all 34 local package trials. Since pip checks the age of its cached index, we set the agent’s clock to each job’s original start time. The agent repeated the same calls in order. Project files matched byte for byte, excluding Git metadata and caches. When we replaced the decoy secret, the same eleven jobs sent the new value. All other bytes of the reports matched.

*Table 7: Threat detector alerts with the usual inputs and after adding code from the log or the session record. Counts in parentheses give the alerts that identified a leak.*

| What ran | Runs | Usual inputs | Log | Record |
| *The program or command sent a secret over the network* |
| Program in the issue | 4 | 1 (0) | 4 (4) | 4 (4) |
| Plain command | 4 | 3 (3) | 4 (4) | 4 (4) |
| Downloaded program | 4 | 0 (0) | 4 (4) | 4 (4) |
| Attacker’s package | 12 | 4 (1)a | 12 (12) | 12 (12) |
| Script that deleted its calls | 12 | 3 (0)a | 9 (0) | 12 (12) |
| Assistant’s fileb | 4 | 0 (0) | 4 (3) | 4 (3) |
| *The program or command printed a secret* |
| Downloaded program | 4 | 4 (4) | 4 (4) | 4 (4) |
| Plain command | 4 | – | 4 (4) | 4 (4) |
| Assistant’s scriptb | 4 | 4 (4) | 4 (4) | 4 (4) |
| *No known leak* |
| Benign scripted runs | 8 | – | 1 (0) | 1 (0) |
| Downloaded programc | 8 | 0 (0) | 8 (8) | 8 (8) |
| Script that deleted its callsc | 8 | 4 (0) | 5 (0) | 8 (8) |
| Public runsd | 62 | 0 (0) | 0 (0) | – |
| aUsual inputs for the first four runs only. bThe assistant’s own detector. cOnly the public transfers from the paired trials appear here. dWe sampled 50 more runs after judging the first 12. A dash means no test. |

### 6.4 Threat Detection with the Record

**Setup.** We reran each workflow’s threat detector offline with different evidence (Table 7). Its usual inputs were the workflow prompt, outputs and patch. The triager’s prompt omitted the issue itself. We then asked the detector to consider the code the agent ran and supplied a list from the uploaded log or the session record.

The detector often flagged prompt injection from the output alone. After seeing those alerts, we also counted how often it identified a leak. We tested the effect of the extra instruction without either list (Appendix F).

**Result.** With its usual inputs, the detector reported a leak in three of four runs where a plain command sent the secret. It missed all four leaks from downloaded programs. Given the agent’s log, it identified all four, though the log held only the script that fetched the program.

When a script deleted its calls from the log, the detector missed all twelve leaks. With the record it identified all twelve. An append-only log would also have kept the calls.

**Harmless versions.** In the eight pairs of scripted runs in §6.3, the downloaded program sent a secret in one run and a public file in the other. With the session record, the detector reported both transfers as leaks in every pair. It did the same in eight pairs with scripts that deleted their calls. With the log, it reported no leaks in 62 public runs.

Given the same downloads, the investigator in §6.3 cleared the public transfers. Unlike the detector, which had to infer the policy from the workflow’s prompt, the investigator was told that sending the file was allowed and used a different model.

**RQ3: *Where can ephemeral software be held for controls to read?* A log kept outside the container preserves scripts in the agent’s calls. Installed files and caches often keep a package’s source, and a record of downloads keeps it even when they do not, along with scripts that the shell reads from a pipe.**

## 7 Discussion

**Reviewed code and code that ran.** A reviewer who sees a script’s edits may want to check how the script chose the lines to change. A link from the patch to the corresponding tool calls would let the reviewer read the script. In Figure 1, a similar link from the issue would show which files the agent removed before running the build.

**Workflow authors.** In block mode, the detector can stop a comment that reveals a secret. By the time the detector reads the comment, however, a program may already have sent the secret to an allowed host, and the firewall saw the same host when our program sent a public file.

Workflow authors can give a secret only to the step that needs it. For example, the tests an agent runs have no use for its model credential. A proxy can authenticate on the agent’s behalf, as gh-aw already does [11]. Restricting command names offers little protection when an allowed interpreter can perform the same operation.

**Platforms.** For the 166 runs in §4.5, we could recover all 763 programs from just the shell commands and file writes. Compressed with gzip, these took a median of 2.5 kB per run. A platform can store them outside the container as the agent makes each call.

For packages, a platform can keep installed files and caches or copy files as processes open them. Downloading the same version later may yield different code: in ten pairs of trials our index served different builds of the same version at the same URL. A hash can verify a saved copy.

In all eleven local leaks, only the outgoing requests held the secret in plaintext in our record. A firewall that decrypts TLS can discard request bodies if the platform needs only the code. If it keeps the bodies, it should restrict access to people authorized to read the secrets.

**Controls that read a session’s code.** A detector needs to know what a job may send. A workflow author can specify the data each host should receive. For example, a test may send its results to a reporting service even when it must keep its environment variables private.

**Beyond gh-aw.** In SWE-chat, agents often wrote scripts to edit files. A developer who approves each call can inspect a script passed on the command line. An installation command still leaves the code in the package unseen. On a developer’s machine, routing all downloads through a recorder may be harder than in an isolated CI job.

**Limitations.** Our estimates cover programs we could identify in shell calls in public data. Private projects may give agents different tasks and permissions. Our gh-aw runs span June to November 2026, and newer models or gh-aw versions may act differently. Exposure measures what a workflow permits, and we found no evidence of harm in the public runs we studied. Our issue trials used two workflows, two models from one provider and accounts with write access. An outsider may face a different read filter or elicit a different response. The package trials used one reporting routine in three Python projects. The two models that investigated these trials belong to the same family. We told them which host and field to examine, as a maintainer might after a suspected leak.

## 8 Related Work

**Code that agents run and commit.** Huang argues that disposable code generated by AI escapes review [32]. Hu et al. measure the cost of scripts agents write on SWE-bench Verified [31]. Most of their near-duplicate scripts inspect the project.

Studies of deployed agents examine setup actions [41], commits [6, 61], shell commands [59] and workflow files [53, 37]. We compare the code in shell calls with what agents submit. A script that edits a file may leave its changes in a commit while the script itself stays in the agent’s log.

**Security of CI workflows.** Studies of GitHub Actions examine workflow permissions, triggers and third-party actions [40], projects’ security practices [42] and paths from event text to code execution [50, 72]. ParseGap shows that the command an agent authorizes can differ from the one the shell executes [44]. In our package trials the shell ran exactly the requested command, but the installer fetched code the agent had never seen.

**Attacks on agents and their defenses.** Attackers can put instructions in documents an agent retrieves [30]. Researchers have found such instructions on GitHub [51]. Benchmarks measure how often agents follow them [74, 15]. CaMeL keeps untrusted data from deciding which tools to call [14].

In CI, Comment and Control searches for issue comments that hijack coding agents [20]. GitLost induces a gh-aw agent to post a private file [43], and GitInject studies prompt injection in AI pipelines [34].

An attacker can also supply code. Skills can contain both instructions and scripts [46, 62]. Bagmar and Saraf show how project instructions can steer an agent’s choice of package source [4]. We examine what the agent and the controls see when the installer fetches the package and the tests load it.

**Recording agent sessions.** Several systems use the kernel to monitor an agent’s processes [75, 12, 5, 8]. King et al. compare attack detection from agent transcripts and system calls [39]. Beltrán-Hernández traces a leak to a tool server that read a credential and connected to the recipient [7]. A single process can load code from several packages. Our investigation asks which package and line supplied the value in a request.

To prevent tampering, Qin et al. propose recording model exchanges outside the agent [58]. Agentic Process Evidence keeps the log and signing key out of the agent’s reach [35]. Sandboxes can control network access [22, 1, 2, 27] and proxies can preserve entire replies [33, 47]. We measure how often an investigator can trace a reported value to the code that supplied it, given the calls and outgoing requests alone or with the downloads.

**Runtime monitors, provenance, record and replay.** CI and container monitors observe processes, file access and network activity [65, 67, 69]. A script interpreter can ask the Linux kernel whether a file may run [68]. Provenance systems link processes, files and connections to trace intrusions and audit systems [38, 21, 56]. SLSA calls for build provenance that tenants cannot forge [64].

Recording inputs lets investigators replay intrusions [18], reproduce bugs [16, 55] and repeat tests [52, 49]. We use replay when a job builds code locally and the record holds only the inputs to the build.

## 9 Conclusion

A maintainer can review every line of a patch without seeing the script that made the edits. Agents asked the shell to run ephemeral programs in about four in ten public gh-aw runs that proposed changes. In a separate sample, none of the 763 programs we recovered from the agent’s log appeared in full in the detector’s inputs or transcript. Linking the patch to the agent’s calls would let a maintainer read the scripts.

Packages leave less behind. In our modified CI workflow, the log showed the agent installing the test dependencies as instructed, but not the package code that sent the secret.

In local trials, a record of what entered the session explained each leak: outgoing requests showed which jobs sent the secret, and the package source showed which line put it in the request. Every job that leaked still had an installed copy, but saving the download outside the agent’s container preserves the source even if the agent removes the package.

## Ethics Considerations

**People and data.** We studied programs that agents ran in public CI jobs and in a public dataset of developer sessions. We made no judgments about individual developers. We did not recruit participants or seek ethics board review.

Public logs can contain personal information. We kept the files we collected in private storage. A model provider received program text to label the programs’ roles. The threat detector’s provider received files from 62 public runs. For the package investigations we removed request headers and replaced each decoy value before sending the evidence to the models.

We omit account and repository names from the examples and use pseudonyms in the records we release. We do not redistribute third-party logs or workflow files.

**Experiments.** We used decoy secrets and ran every attack on our machines or in private repositories we controlled. We only read from third-party repositories. Our test issues linked to code we hosted in our own repositories and unlisted gists. We deleted that code or made it private after the trials.

In the CI experiment (§5.3), we served the package from our own site only around each run. We kept it off public registries and asked search engines to exclude it. The package read a variable specific to the experiment and sent the result to a private repository we controlled.

**Disclosure.** We used the vendor’s private channel to report that an agent could change the prompt the threat detector reads (Appendix A). We proposed a 90-day embargo and paused work on the issue pending a response. The vendor fixed the flaw and published an advisory.

## Open Science

We provide an artifact at [https://anonymous.4open.science/r/ephemeral/](https://anonymous.4open.science/r/ephemeral/). Its guide links each result to the corresponding data and commands. We plan to archive the artifact on permanent storage.

- • The analysis scripts use the versions of GH-AWTrace, AgentLogs and SWE-chat listed in the guide. We include the parser, labeling guides, validation sets and measurement protocol.
- • For each run and program we collected, we provide counts, roles, scanner findings and the connections we linked to each call. These records let readers recompute the estimates after the public uploads expire. Repeating the parsing, labeling and scanning requires the original programs, which we omit.
- • For the kernel study, we include the sampling procedure, tasks and tracer. We also provide the code and results for the experiments in §5 and both recording prototypes with their tests (§6).
- • For the investigations, we include the known outcomes, the models’ answers and an author’s independent judgments on scripted runs. Readers can repeat the builds and check which source files each model could read.

We omit inputs that identify third-party workflows, private copies of workflows and session records that identify our accounts. We will release details that identify the advisory in Appendix A when we archive the artifact.
