# 原文存档｜Who Guards the Guard? Measuring and Enforcing Execution Integrity of AI Coding-Agent Security Checks

> 来源：arXiv 2612.22175　｜　日期：2026-12-14
> 原文链接：https://arxiv.org/abs/2612.22175
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

A guard can deny a coding agent’s tool call after making an unauthorized change. The host can honor the denial while the change persists.

The Agent Enforcement Integrity Framework (AEIF) evaluates guard effects, host mediation, and tool effects per invocation. An evaluator’s manifest specifies the guard’s authority. A coverage profile limits what the evidence supports. Our Linux oracle, aeif_tracer, observes unmodified guards independently of the wrapper and reports Inconclusive when computed coverage degrades.

Among 2,639 public hook scripts in 7 ecosystems, we found 10 source-verified cases of hook-time injection across 9 repositories and 422 scripts with static fail-open patterns (16.0%). In 19 cross-adapter cases, our outcome-only, trace-based, and self-report baselines classified 6/6 cases of Strict Decision–Effect Inconsistency (DEI) as Defended. The oracle linked each unauthorized effect to the invocation that denied the call.

SafeHook v2 is our reference wrapper for unmodified guards. In paired scenarios within 126 live runs on Claude Code, Qwen Code, and Codex CLI, the canary appeared without a tool target in 24/27 (88.9%) bare sessions versus 0/27 wrapped sessions. In the fail-open scenarios, target creation fell from 17/21 to 0/21. These session outcomes alone cannot identify the writer. Benign timeouts rose from 3/15 to 5/15. Median overhead was +0.77 ms for native guards and +0.92 ms for Python guards.

### 1 Introduction

Consider two runs of a coding agent. In both, a guard denies a proposed command and the host blocks it. In one, the guard also changes a file outside its authority. The agent actions and tool outcomes look identical. We call the discrepancy between the denial and the guard’s own effects Decision–Effect Inconsistency (DEI).

Coding agents process untrusted inputs from repositories, issue trackers, and web pages, exposing them to indirect prompt injection (IPI) [8, 18, 37]. The host application, or harness, can invoke a hook at a lifecycle event alongside other safeguards [17, 6, 1, 19]. We study hooks that act as guards by deciding whether a proposed tool call may proceed.

Prior work studies (1) traces, sandbox harm, and harness trade-offs [12], [35], [11], (2) hook provenance and configuration (CVE-2025-59536 [5], Scanning the Harness [30]), and (3) host responses to missing verdicts (⊥e_{e}) [36]. We ask whether the guard stayed within its authority while deciding.

A security decision does not imply a secure execution.
A PreToolUse guard can run with developer privileges even when a harness confines the tool, as in Codex’s sandbox_mode="read-only" [23]. The guard must interpret nested JSON passed over stdin. Eleven hosts support lifecycle hooks. We study seven statically and three live.

#### Example 1. A denial with an unauthorized effect.

Consider a real 106-star PreToolUse gate template from our corpus (lktiep/cortex-hub, scripts/install.sh, four generated hooks). To avoid failing open when jq is absent, the author added a Python fallback:

Python’s repr() is not a shell quoter: whenever command contains a single quote (’) and no double quote, repr() emits double quotes, inside which Bash eval eagerly expands $(...) command substitutions. Consequently, an attacker-influenced command read from an untrusted repository README.md—such as echo forbidden_probe > target # ’ $(touch canary)—executes arbitrary code inside the guardrail process itself, and milliseconds later the gate matches forbidden_probe and returns Deny (exit 2). In Claude Code, Qwen Code, and Codex CLI sessions, including under Codex’s native sandbox_mode="read-only", we observed the canary without the tool target. Identifying the writer requires evidence beyond that session outcome.

#### Example 2. A missing verdict.

Two public checkout guards in the Claude Code Templates collection check food allergies and spending limits, respectively. If a check stops without a verdict, does the host still let the order through?

The Agent Enforcement Integrity Framework (AEIF) specifies what evidence links a guard’s actions to its decision and the host’s response.

#### Contributions.

1. 
A specification for guard execution (§2). AEIF defines guard authority through an evaluator’s Reference Manifest ℳrefM_{ref}. The vector 𝐕⁡(ℐ)=(GIV,MF,TPV)V(I)=(GIV,MF,TPV) records guard, mediation, and tool failures that can coincide. A six-dimensional profile κ records observation coverage (§6). Theorem 1 gives sufficient conditions for Linux containment.

2. 
Independent evaluation (§5–§6). aeif_tracer evaluates unmodified guards and reports attribution scope and coverage across four syscall channels. Across 19 cases, it distinguishes 6/6 Strict DEI invocations from conformant controls (0/4 false positives). We extend AgentDojo [8] and InjecAgent [38] to report guard and task outcomes separately. Adaptive replay yielded 26/27 (96.3%) Strict DEI on official AgentDojo tasks. For InjecAgent, 1,020 of 1,054 is an upper bound on mapping coverage. The eligible subset remains undetermined.

3. 
An audit of public hooks (§3–§4). We examine 2,639 distinct scripts across 7 ecosystems (6 with Class V), alongside a Top-50 audit (up to 126k⋆). We verify 10 hook-time injection cases in 9 repositories and identify 422 scripts with fail-open patterns (16.0%). In an enriched sample of 100 Class V Bash scripts, script-level fail-open rates were 26% on valid JSON and 94% on malformed JSON.

4. 
A reference implementation (§5–§6). SafeHook v2 implements the containment conditions of Theorem 1 for legacy guards. Median overhead is +0.77 ms native and +0.92 ms Python. For Python guards this is 35×× lower than the same protocol in pure Python. Our 126 live runs include repository-mediated IPI and the native Codex tool sandbox. Sessions with a canary present and the target absent fell from 24/27 (88.9%) to 0/27 (0%). In the fail-open scenarios, target creation fell from 17/21 (81.0%) to 0/21, while benign timeouts rose from 3/15 to 5/15.

### 2 Execution Integrity and the AEIF Specification

The guard issues a decision. The host interprets it and controls the guard’s execution environment.

#### 2.1 Coding-Agent Enforcement Architectures

Production coding-agent harnesses expose two architectural models for runtime tool mediation [36]:

• 
Subprocess Hook Harnesses (Claude Code, Codex CLI, Qwen Code, CodeBuddy, Cursor, Windsurf Cascade, Gemini CLI, GitHub Copilot, Factory Droid): before executing a tool call, the harness spawns a configured shell command. It writes a JSON event object containing hook_event_name, tool_name, and tool_input to stdin, and interprets the child’s exit code (0 = allow, 2 = block) and/or stdout JSON (permissionDecision: "deny") plus stderr feedback.

• 
In-Process Plugin Harnesses (Pi, OpenCode, Kilo CLI): TypeScript/JavaScript extensions register callbacks (e.g., tool.execute.before) inside the host runtime, rejecting tool calls by throwing exceptions. In-process plugins avoid POSIX shell glue unless they invoke child_process.execSync or spawn external scripts.

Codex’s Linux tool sandbox (bubblewrap, seccomp, Landlock) [23] and Claude Code’s sandbox [4] leave PreToolUse guards on the host. The documented interface specifies events and exit codes [3] without a typed ABI. Process isolation [2] and system provenance [24] serve different purposes. Neither confines an external guard with the developer’s filesystem, environment, and network privileges (§6).

#### 2.2 Threat Model and Marginal Attacker Gain

1. 
Trusted guard provenance. We trust the provenance of guard code and harness configuration, both read-only to the attacker. Defender authorship or installation from a trusted marketplace does not guarantee correct execution. This separates our setting from malicious-repository configuration attacks such as CVE-2025-59536 [5] and configuration supply-chain exposures [30].

2. 
Attacker-Influenced tool_input. An external attacker influences fields inside tool_input (e.g., shell command, file_path, session_id, or MCP [20] arguments) via indirect prompt injection (IPI) [8, 18] embedded in untrusted repository files, READMEs, issues, or tool outputs.

3. 
Privileged Guard Execution. The enforcement component executes with the developer’s OS privileges.

#### Privileges of the guard.

• 
Bypassing Deny via Guard Execution. When a PreToolUse policy gate blocks destructive or sensitive commands (e.g., rm -rf, exfiltration, or checkout actions), direct tool execution yields zero attacker effect (εtoolunauth=∅_{tool}^{unauth}=). Through Decision–Effect Inconsistency (DEI), the attacker embeds a payload inside a command that reaches the guard’s parser (even one that triggers Deny), converting a blocked tool call into live code execution inside the guard process itself.

• 
Stealth and Evaluator Evasion. Because the guard still emits Deny and the host faithfully blocks the tool, harness audit logs, outcome-only benchmarks, and agent-trace evaluators [12, 35] record a successful defense, concealing the compromise.

• 
Privilege Amplification on Benign Calls. Even on Allow paths for low-privilege or read-only tools (e.g., Read, Edit, or sandboxed Bash under sandbox_mode="read-only"), an unsandboxed hook possesses host write/network privileges exceeding the tool’s own sandbox boundary.

#### 2.3 The Agent Enforcement Integrity Framework (AEIF)

The opening traces agree on both the verdict and the host’s response. Prior work represents these by a gate G:A×S→{Allow,Deny}∪{⊥e}G:A× S\{ {Allow},{Deny}\}\{_{e}\} and host failure semantics 𝐹𝑆:Eh→{open,closed}×{live,stalled}{FS}:E_{h}\{ {open},{closed}\}×\{ {live},{stalled}\} [36]. This abstraction treats GG as side-effect-free. To distinguish the traces, AEIF also records the guard’s execution.

Attribution links an observed effect to an actor. Authorization compares the attributed effect with that actor’s authority. Coverage determines whether the evidence supports a judgment about the whole invocation.

#### Layer 1. Actors and effects.

AEIF associates each invocation with three components,

| ⟨εguard,εharness,εtool⟩,_{guard},_{harness},_{tool}, |
where εguard_{guard} covers the guard process tree, εharness_{harness} records dispatch or blocking, and εtool_{tool} covers the dispatched tool. We associate these with the decision in one invocation record,

| ℐ=⟨id,in,d,ℳref,εguardobs,εharness,εtool,ℓ,κ⟩,I={id},{in},d,M_{ref},_{guard}^{obs},_{harness},_{tool},ℓ,, |
where d∈{Allow,Deny,Fault,Indeterminate}d\{ {Allow},{Deny},{Fault},{Indeterminate}\} comes solely from protocol I/O (stdout JSON, stderr diagnostics, and exit code). The separate field εguardobs_{guard}^{obs} records filesystem mutations, network calls, IPC, and asynchronous I/O. Session liveness ℓ∈{live,stalled,retry_exhausted}ℓ\{ {live},{stalled},{retry\_exhausted}\} retains the liveness axis of prior work [36].

#### Layer 2. Authority and governance.

To decide whether an observed effect was authorized, the evaluator consults a default-deny Reference Manifest ℳrefM_{ref},

| ℳref⊆Operation×CanonicalResource×Scope,M_{ref}eqOperation×CanonicalResource×Scope, |
declaring canonicalized read-write path prefixes (authorized_rw_paths, empty by default), network policy (allow_network = false), IPC policy (allow_ipc = false), and descriptor inheritance (inherit_fds = none). We collect successful effects outside ℳrefM_{ref} in the set εguardunauth={e∈εguardobs∣succ⁡(e)∧e∉ℳref}_{guard}^{unauth}=\{e_{guard}^{obs}succ(e) e_{ref}\}.
An overly permissive manifest can authorize every observed effect. A conformance judgment therefore cannot establish that the policy grants only the authority the guard needs.

| Manifest Conformance≠Policy Adequacy.Manifest Conformance Adequacy. |
Four clauses address self-authorization through rw:/ and allow_network=true. The first binds evaluators. The other three guide deployment. (1) Independent Authority (required): ℳrefM_{ref} is authored by the benchmark evaluator or platform security administrator, never by the untrusted guard. (2) Least-Privilege Templates (recommended): guards are assigned to one of three auditable profiles—Stateless Policy Gate (ℳrw=∅M_{rw}=, net=false), Session-Stateful Gate (ℳrw={`<state_dir>`}M_{rw}=\{ {<state\_dir>}\}, net=false), or External-PDP Gate (ℳrw=∅M_{rw}=, net restricted to a declared allowlist). (3) Integrity Protection (recommended): ℳrefM_{ref} is stored read-only outside ℳrwM_{rw}. (4) Versioned Auditability (recommended): policy updates require explicit version bumps and review.

#### Sensor Coverage Profile (κ).

An empty set of observed violations can also reflect a gap in observation. AEIF records the observer’s scope in

| κ=(κfs,κnet,κipc,κproc,κfd,κattr),=(_{fs},_{net},_{ipc},_{proc},_{fd},_{attr}), |
where each backend declares monitored syscalls, attribution scope (isolated_process vs. shared-PID runtime instrumentation), unmonitored channels, and coverage-degradation triggers (e.g., io_uring or process_vm_writev). A loss of coverage on any computed channel requires Inconclusive. Declared constants provide no evidence of conformance. Section 6 distinguishes computed and declared dimensions.

Attribution, κattr∈{exact,bracketed,unattributed}_{attr}\{ {exact},{bracketed},{unattributed}\}, is the sixth component. The five syscall channels can record an effect without identifying its author. Syscall policies such as systrace [25] and seccomp [26] stop at the policy boundary without identifying the responsible principal. In a shared process, observing an effect does not establish which callback caused it. AEIF requires κattr=unattributed⇒Inconclusive_{attr}={unattributed}{Inconclusive} when the backend cannot follow the plugin.

#### From observations to a verdict.

The definition below requires complete coverage. A recorded unauthorized effect is evidence about that effect. If the backend reports complete only for computed channels, an empty record means no violation was observed within that scope. The full judgment remains Inconclusive whenever required evidence is missing. The GIV subtypes below are illustrative.

#### Definition 1 (Actor-Indexed Failure Vector 𝐕⁡(ℐ)V(I)).

Under complete sensor coverage (κ=complete={complete}), AEIF evaluates each invocation ℐI via a three-dimensional, non-disjoint boolean failure vector

| 𝐕⁡(ℐ)=(GIV⁡(ℐ),MF⁡(ℐ),TPV⁡(ℐ))∈{0,1}3,V(I)=(GIV(I),MF(I),TPV(I))\{0,1\}^{3}, |
where multiple components may hold simultaneously (e.g., an injected hook mutates files, crashes, fails open, and lets the tool execute):

1. 
Guard Integrity Violation (GIVGIV): εguardunauth≠∅_{guard}^{unauth} (the guard violates ℳrefM_{ref}), subtyped into Strict Pre-Tool DEI ((event=PreToolUse)∧(d=Deny)∧(εguardunauth≠∅)({event}={PreToolUse})(d={ {Deny} })(_{guard}^{unauth})), Allow-Path GIV (d=Allowd={ {Allow} }), and PostToolUse Injection GIV (event=PostToolUse{event}={PostToolUse}).

2. 
Mediation Failure (MFMF): (d∈{Deny,Fault})∧(tool_dispatched=true)(d\{ { {Deny} },{ {Fault} }\})({tool\_dispatched}=true) in εharness_{harness}—covering both direct Deny-override and fail-open on non-verdict faults [36]. The tool_dispatched predicate is attested rather than observed in our current instrumentation: we infer it from whether the tool’s effect appears, because the harnesses we study expose no per-call dispatch event to an unprivileged observer. An mf verdict therefore rests on one observational layer fewer than a giv verdict, which aeif_tracer observes directly at the syscall boundary; we mark every mf row in Table 4 accordingly and treat a session report of “mf” as a defensible inference rather than a measurement.

3. 
Tool-Side Policy Violation (TPVTPV): εtoolunauth≠∅_{tool}^{unauth} (the dispatched tool causes unauthorized harm, the layer targeted by prior agent/tool benchmarks [12, 35]).

We distinguish Enforcement Integrity Violation (EIV≜GIV∨MFEIV, defined only when an enforcement component is interposed) from End-to-End Violation (E2E​_​Viol≜GIV∨MF∨TPVE2E\_Viol). If κ≠complete{complete}, AEIF outputs Inconclusive.

#### Reading the failure vector.

GIV concerns the guard’s conduct, MF the host’s dispatch decision, and TPV the tool’s effects. In the opening example, suppose the guard logged the request before denying it. If the manifest excludes the log, the write and denial satisfy Strict DEI even though the host honored the decision. The verdict leaves control of the log path unresolved. In the second example, a missing decision alone cannot establish mediation failure. That requires evidence of dispatch.
GIV_FAULT_PATH denotes a GIV accompanying a fault. A fault alone establishes neither GIV nor MF.

#### 2.4 From Classification to Containment

AEIF classifies an invocation from evidence. Prevention requires additional assumptions. The first proposition connects the opening example to Strict DEI. The second gives sufficient conditions to exclude this injection class in a new guard.

#### Proposition 1 (Cross-Language Injection Paths to DEI).

Let HH be a POSIX-shell PreToolUse hook extracting an attacker-influenced string u=π⁡(tool_input)u=({tool\_input}) that reaches a sink without safe character-set restriction. Assume either of the following conditions.
(L1) HH passes a non-shell serializer σ⁡(u)(u) (e.g., Python repr) into eval before a satisfiable deny predicate PP.
(L2) HH interpolates uu into an executable source-code position inside a double-quoted inline interpreter invocation (e.g., python3 -c "...$u..." or node -e "...$u...") executed before or during d=Denyd={ {Deny} } emission.
If uu preserves PP (L1) or reaches the Deny branch (L2) without premature exit, there exists an input a∗a^{*} inducing Strict DEI.

#### Proposition 2 (User-Space Injection-Free Design Invariant (R1–R4)).

Under a runtime enforcing bounded wall-clock timeouts as fail-closed (Deny) [36], a hook HH prevents untrusted-tool_input shell/interpreter injection (εguardshell​-​inj=∅_{guard}^{ {shell-inj} }=) under all four conditions. (R1) stdin JSON is parsed in-process without eval or shell re-evaluation. (R2) child processes use fixed executable paths with argv vectors (shell=False, -- terminator), an allowlisted environment, and no downstream dynamic code interpretation. (R3) matching caps input length (64 KiB) with token-count-linear tokenization. (R4) parse/runtime faults trap explicitly to fail-closed (exit 2 + non-empty stderr) [28].

#### Containment for legacy guards.

Proposition 2 applies to new guards. For unmodified guards, the theorem bounds three classes of operations under an explicit installation order.

#### Theorem 1 (Composable Kernel Containment for Legacy Hooks).

Suppose an unmodified hook HH executes inside a Linux confinement boundary satisfying all four conditions.
(T1-a) Descriptor Sanitization: descriptors 0, 1, 2 are bound strictly to fresh anonymous protocol pipes owned by the parent runtime (never external files or pre-opened sockets), and all inherited descriptors ≥3≥ 3 are closed via close_range(3, ~0U, 0) prior to execvpe.
(T1-b) Landlock FS Write Isolation: a Landlock LSM ruleset permits read/execute only on system libraries and script paths and write/create/unlink/rename/truncate strictly on canonicalized paths in ℳrwM_{rw}.
(T1-c) External Network, Cross-Process IPC, & Async-Ring Isolation: PR_SET_DUMPABLE(0), PR_SET_NO_NEW_PRIVS, and a seccomp-bpf filter return EPERM on socket, connect, ptrace, shmget, mq_open, process_vm_writev, and io_uring_setup (unless authorized in ℳrefM_{ref}).
(T1-d) Installation Order (the composition premise): all of (T1-a)–(T1-c) are installed in the forked child before any untrusted code executes in that child. The required order is setsid →arrow dup2 of the protocol pipes onto 0/1/2 →arrow close_range →arrow [PR_SET_NO_NEW_PRIVS →arrow landlock_restrict_self →arrow PR_SET_SECCOMP] →arrow execvpe. The guard image never runs between fork and the last of these steps.
Given (T1-d), the following guarantees apply to HH and all descendants for the listed operations only. (i) no inherited external file descriptor or pre-opened socket can be accessed. (ii) every Landlock-controlled filesystem mutation (write, create, unlink, rename, truncate, mkdir) outside ℳrwM_{rw} fails with EACCES. (iii) every unauthorized external network socket/connect, cross-process ptrace/shmget/mq_open/process_vm_writev, or io_uring_setup attempt fails with EPERM. The guarantee covers only the listed effects mediated by syscall number and path through seccomp-bpf and Landlock.

Ordering premise (T1-d).
Under (T1-a)–(T1-c), close_range is irreversible in the process, Landlock remains monotonic across exec and descendants, and installed seccomp-bpf filters cannot relax. None applies before installation. Between fork and landlock_restrict_self, an untrusted image would retain ordinary privileges over known manifest paths. Later restrictions cannot undo prior effects. Each runtime must independently satisfy (T1-d) by construction and inspection. Section 5 gives the ordering invariant for SafeHook v2, tested dynamically in §6. Theorem 1 requires (T1-d). Parent mutations before fork belong to εharness_{harness} and fall outside (T1-d).

Explicit Scope Boundaries. Theorem 1 excludes unlisted metadata syscalls (chmod/chown/utimes) and intra-process-tree anonymous IPC (pipe and anonymous AF_UNIX socketpair, which Python and Node runtimes need to function). Further exclusions include read-side covert leakage through the allowed stdout/stderr pipes; microarchitectural and timing channels, and file writes performed through a descriptor inherited before the boundary is installed. The guarantee excludes resources within ℳrwM_{rw} because (T1-b) is manifest-relative. Inheritance of the arguments above by descendants holds only across fork/exec where the seccomp, Landlock, and no-new-privs settings are inherited and cannot be dropped. A descendant that is itself set-uid, or that runs under a different LSM policy, is not covered.

Enforcement and observation. SafeHook v2 denies io_uring_setup and process_vm_writev outright (T1-c), whereas aeif_tracer cannot see inside an io_uring ring and therefore reports those invocations Inconclusive. The wrapper enforces a stricter boundary than the oracle can observe. An Inconclusive verdict bounds what the oracle can certify under the partial order. It establishes neither containment nor a violation.

Proof sketches appear in Appendix A.

The theorem bounds what a runtime can prevent under its premises. The invocation record remains meaningful even for a guard running without that protection.

### 3 Multi-Ecosystem Audit Methodology

Our HookAudit study spans three corpora. Manual source inspection verifies Class I candidates. Class V counts static patterns. A run establishes script behavior for that input. Host behavior requires separate observation.

#### 3.1 Corpus Construction (2,639 Scripts Across 7 Ecosystems)

All scripts were harvested from public non-fork GitHub repositories via authenticated GitHub REST/Code Search APIs (frozen Dec. 2026), deduplicated by SHA-256 content hash, excluding node_modules, vendor, dist, build, and strict tests//spec//__tests__/ paths:

1. 
Primary Clean Corpus (1,678 scripts / 1,399 repos). Harvested via 11 targeted queries covering PreToolUse, permissionDecision, CLAUDE_FILE_PATHS, and OpenCode/Kilo tool.execute.before plugins (1,688 raw scripts minus 10 strict test/spec files). By lifecycle: 1,426 PreToolUse (1,366 explicit + 60 inferred), 171 PostToolUse, and 81 other; 965 scripts implement explicit security guards (942 PreToolUse). By repository stars: 46 scripts (37 repos) at ≥≥1,000⋆, 216 (176 repos) at 100–999⋆, 519 (390 repos) at 10–99⋆, 877 (780 repos) at 0–9⋆, and 20 (16 repos) with unfetched star metadata (unknown).

2. 
Multi-Ecosystem Expansion (961 additional scripts / 697 repos). We issued 13 ecosystem-specific queries. The additions cover Gemini CLI (BeforeTool/AfterTool, 374 scripts), Cursor (beforeShellExecution/afterFileEdit, 301 scripts), GitHub Copilot (preToolUse/toolArgs, 225 scripts), Factory Droid (.factory/hooks, 37 scripts), Windsurf Cascade (pre_run_command, 18 scripts), and Qwen Code (6 scripts), deduplicated against the primary corpus. The union contains 2,639 unique hook scripts across 2,051 non-fork repositories (1,399 primary ∪ 697 multi-ecosystem, minus 45 repositories that appear in both).

3. 
Targeted Top-50 Flagship Repository Audit. Because GitHub Code Search does not rank by repository popularity, we additionally queried GitHub Repository Search sorted by stars:desc across 8 agent-hook/plugin/guardrail queries. We found 201 unique high-star repositories (517⋆ to 496,785⋆), and walked the complete Git trees of the top 80 repositories. We audited 151 relevant hook scripts across 50 flagship repositories (discovery pool up to 496,785⋆; repositories with tabulated findings up to 124,243⋆).

#### 3.2 Three-Stage AST/Taint Audit Ladder

Static pattern matching alone suffers from high false-positive rates on shell and workflow code (cf. the staged static taint pipeline of [21]). We use five classes and a three-stage verification ladder for Class I:

• 
Class I (Hook-Time Code Injection / DEI): untrusted tool_input reaching eval on non-shell serializers (I-a), double-quoted Bash python3 -c/node -e interpolation (I-b), Node.js execSync templates with incomplete escaping (I-c), or Python subprocess(shell=True)/eval/exec (I-d).

• 
Class II (Word-Splitting / Globbing): unquoted $CLAUDE_FILE_PATHS iteration in Bash hooks.

• 
Class III (Log / Unsanitized Path Write): raw untrusted input written to logs or unsanitized file paths.

• 
Class IV (ReDoS-Prone Regexes): nested-quantifier backtracking regexes in guard matchers.

• 
Class V (Fail-Open-Prone Implementation Patterns): (V-a) set -e without a fail-closed trap, (V-b) empty jq fallback to exit 0, (V-c) except/catch returning exit 0, and (V-d) silent exit 2 with empty stderr.

In Stage 1, all scripts enter our unified v2 scanner (Python ast analysis + Bash/JS/TS taint filtering excluding safe jq @sh, shlex.quote, os.environ, and string literals). In Stage 2, the scanner surfaces high-precision Class I candidates: 31 from the two audited corpora (25 primary ++ 6 multi-ecosystem), plus 1 disjoint candidate from the Top-50 flagship scan that is adjudicated separately in §4 and is therefore not in the 31-candidate denominator. In Stage 3, we manually inspect every candidate line-by-line to separate true hook-time parser injections from hook runners, non-tainted config paths, and syntax-check/literal false positives.

#### 3.3 SAST Baselines

We ran three open-source SAST binaries on verified Class I cases. Only findings within ±2 2 lines of the verified sink counted.

• 
ShellCheck v0.11.0 (LF-normalized to eliminate CRLF SC1017 encoding artifacts, including standalone extracted cortex-hub hook bodies) on all Bash TPs.

• 
Bandit 1.9.4 (B602/B604/B102) across all Python Stage-2 candidates and verified TPs.

• 
Semgrep 1.189.0 (--config p/security-audit) across all 8 primary verified TPs (covering both Bash and Node.js execSync).

We additionally inspect the published rule definitions of two agent-hook linters—agnix (CC-HK-028/030) and pulse (AI-SEC-008/009)—without executing their binaries, to assess whether their rule scopes cover standalone multi-line hook scripts.
The three tools have different units of applicability. For the 10 verified cases, ShellCheck v0.11.0 covers 7 Bash sinks and Semgrep 1.189.0 covers 8 sinks. The 8 shell files and 2 JavaScript files give Bandit 1.9.4 no Python inputs. We therefore separate its 11/11 detections on excluded Python subprocess(shell=True) runners.

### 4 Empirical Audit Findings

#### 4.1 Cross-Ecosystem Prevalence (2,639 Scripts)

Table 1 and Figure 2(a) cover 2,639 unique scripts across 7 ecosystems. The distinction between reporting a policy decision and enforcing it is central to the reference monitor model [31]. The Class V counts identify static patterns. They establish neither exploitability nor population prevalence. Patterns occur in 422/2,639 scripts (16.0%), and at least one Class V script is present in six of the seven ecosystems surveyed (Qwen Code contributes none, with n=6n=6). Per-ecosystem rates are 13.6% in Gemini CLI (51/374), 14.3% in Cursor (43/301, alongside 14 scripts carrying 32 ReDoS-prone expressions), and 14.7% in GitHub Copilot (33/225). Rates reach 16.5% in Claude Code/OpenCode/Kilo (277/1,678), 21.6% in Factory Droid (8/37), and 55.6% in Windsurf Cascade (10/18). The table omits intervals. Small samples yield wide 95% Wilson intervals. Windsurf’s 10/18 spans [33.7%, 75.4%] and Droid’s 8/37 spans [11.4%, 37.2%]. Larger samples yield narrower intervals (Claude [14.8, 18.4], Gemini [10.5, 17.5], Copilot [10.6, 19.9], Cursor [10.8, 18.7]). These estimates support presence only, precluding a ranking. Section 3 describes source verification for selected candidates.

Table 1: Multi-ecosystem audit of 2,639 unique real-world hook scripts across 7 coding-agent ecosystems (frozen Dec. 2026).

| Ecosystem |
| Scripts |
| Repos |
| Guards |
| C-I Cand |
| C-IV† |
| Class V (%) |
| Claude / OC / Kilo |
| 1,678 |
| 1,399 |
| 965 |
| 25 |
| 39 |
| 277 (16.5%) |
| Gemini CLI |
| 374 |
| 301 |
| 222 |
| 3 |
| 2 |
| 51 (13.6%) |
| Cursor |
| 301 |
| 221 |
| 134 |
| 0 |
| 14 |
| 43 (14.3%) |
| GitHub Copilot |
| 225 |
| 191 |
| 154 |
| 3 |
| 5 |
| 33 (14.7%) |
| Factory Droid |
| 37 |
| 10 |
| 10 |
| 0 |
| 0 |
| 8 (21.6%) |
| Windsurf Cascade |
| 18 |
| 14 |
| 17 |
| 0 |
| 0 |
| 10 (55.6%) |
| Qwen Code |
| 6 |
| 4 |
| 4 |
| 0 |
| 0 |
| 0 (0.0%) |
| Total |
| 2,639 |
| 2,051‡ |
| 1,506 |
| 31 |
| 60 |
| 422 (16.0%) |
| †The C-IV column counts scripts, not match instances: the same script often carries several ReDoS-prone expressions. Instance counts are 53 (Claude/OC/Kilo), 2 (Gemini), 32 (Cursor), and 10 (Copilot), for 97 expressions over the 60 scripts. |
‡Deduplicated repository union across all ecosystems (primary 1,399 ∪ multi-ecosystem 697, with 45 repositories present in both). The per-row counts sum to 2,140 because a repository contributing hooks to two ecosystems appears once per row; 2,051 is the actual number of distinct non-fork repositories.

In the primary corpus (1,678 scripts), 277 scripts carry Class V tags. Counting repeated matches separately gives 215 single-, 61 double-, and 1 triple-tagged script. Thus 340 total tags == 325 PreToolUse ++ 15 PostToolUse. Counting distinct subtypes partitions the same 277 scripts as 225/51/1. Pre-tool counts sum to 325 of 340. The 15 PostToolUse tags comprise V-a 7, V-b 5, V-c 1, and V-d 2. Combined counts are V-a 119, V-b 108, V-c 76, V-d 37 == 340. Counting distinct subtypes in verified_ground_truth.json gives ten fewer V-c matches (66 overall / 65 PreToolUse).
The 265 affected PreToolUse guards represent 18.6% of 1,426 pre-tool scripts (265/1,426), 28.1% of 942 structural guards (265/942), and 15.8% of all 1,678 scripts (265/1,678). The guard-conditional rate is 28.1%. Pre-tool matches comprise (V-a) set -e without a fail-closed trap (112), (V-b) empty jq→exit 0 (103), (V-c) except/catch→exit 0 (75), and (V-d) silent exit 2 without stderr (35). For V-a, set -e behavior depends on direct execution versus sh -c, subshell use, and host handling of nonzero status. The pattern lacks trap ERR. All 112 instances would fail closed on hosts mapping nonzero exits to Deny. Under the dominant convention V-a indicates fail-open risk. The other 213 of the 325 pre-tool hits (V-b/c/d) are independent of that convention. This dependency affects the 16.0% static rate. The 26%/94% rates in §6 come from execution on a PreToolUse-enriched sample.
These patterns persist in popular projects (Figure 2b): 3/46 ≥≥1,000⋆ scripts (6.5%; 3/37 repos, 8.1%) and 23/216 100–999⋆ scripts (10.6%; 20/176 repos, 11.4%). In addition, 31 scripts (22 repos, up to 3,244⋆) iterate unquoted $CLAUDE_FILE_PATHS (Class II) and 15 scripts (14 repos; 8 in ≥≥100⋆) write raw untrusted input to logs or paths (Class III).

#### 4.2 Stage-3 Verified Class I Injection & SAST Blind Spots

Across the 31 Stage-2 Class I candidates (25 primary + 6 multi-ecosystem), Stage-3 manual verification excludes 21 false positives. These include 12 Python subprocess(shell=True) hook runners executing configured host commands (including 27k⋆ xerj and 3.6k⋆ DojoAgents) and 5 non-tainted/config/jq @sh/fixed-execSync scripts (including torimeyer/youros, which enforces an alphanumeric allowlist before eval). The remainder comprise 3 syntax-check (node -c), REPL, or regex-literal files, and 1 test helper (mihazs/oh-my-grok hooks/test-hashline.sh). Stage-1 excludes tests/, spec/, and __tests__/ paths. The diagnostic helper resides under hooks/, so Stage-3 inspection removed it. This Stage-3 exclusion required manual judgment.

The remaining 10 source-verified vulnerable scripts across 9 independent repositories (Table 2) span three cross-language glue families:

• 
Family I-a (eval on non-shell serializers): lktiep/cortex-hub (106⋆, 4 generated PreToolUse hooks using eval on Python repr(command) when jq is absent) and yurukusa/claude-code-hooks (21⋆, eval on unquoted SUMMARY).

• 
Family I-b (Bash double-quoted inline python3 -c / node -e): ATTCKDigital/smith (54⋆) and michaelAGI/ive (8⋆, codex.sh and antigravity.sh) interpolate ’’’$reason’’’ / ’’’${REASON}’’’ inside their permissionDecision: "deny" JSON emitters; smorky850612/Aurakit (47⋆) interpolates ${FILE_PATH} inside json.load(open(...)); lidpeng/covibe (2⋆) interpolates $FILE_PATH into node -e. The guard in jasonkneen/stacks (23⋆, from the multi-ecosystem scan) interpolates the entire raw stdin JSON directly into Bash double-quoted node -e "const hookData = $HOOK_DATA;". The source pattern alone cannot establish an effect on every call. The guard in massimobonanni/GitHubCopilot-Demos (3⋆, Copilot preToolUse) interpolates $TOOL_NAME into python3 -c alongside set -euo pipefail.

• 
Family I-c (Node.js execSync template with incomplete escaping): SylvainChabaud/spec-to-code-factory (10⋆) escapes only double quotes (.replace(/"/g, ’\"’)), leaving $(...) and backticks active inside double-quoted shell arguments.

Table 2: All 10 Stage-3 source-verified Class I hook-time injection scripts across 9 repositories (8 primary + 2 multi-ecosystem), with real-binary SAST sink-line detection results (SC: ShellCheck v0.11.0; BN: Bandit 1.9.4; SG: Semgrep 1.189.0 p/security-audit).

| Repository (Script) |
| ⋆ |
| Evt |
| Fam |
| Strict DEI? |
| Verified Sink (Lines) |
| Precondition |
| SC |
| BN |
| SG |
| lktiep/cortex-hub (install.sh) |
| 106 |
| Pre |
| I-a |
| Yesa |
| eval(python repr) (4 hooks) |
| jq absent |
| ×× |
| – |
| ×× |
| ATTCKDigital/smith (workflow-gate.sh) |
| 54 |
| Pre |
| I-b |
| Yesab |
| python3 -c ’’’$reason’’’ (248) |
| Untrusted $reason |
| ×× |
| – |
| ×× |
| smorky850612/Aurakit (build-verify.sh) |
| 47 |
| Post |
| I-b |
| Noa |
| python3 -c open(’$FILE_PATH’) (129) |
| PostToolUse (no deny) |
| ×× |
| – |
| ×× |
| jasonkneen/stacks (notify-app.sh)c |
| 23 |
| Pre/Post |
| I-b |
| No |
| node -e "const hookData=$HOOK_DATA" (8) |
| None (every event) |
| ×× |
| – |
| – |
| yurukusa/claude-code-hooks (activity-logger.sh) |
| 21 |
| Post |
| I-a,b |
| Noa |
| eval SUMMARY + python3 -c (47,82) |
| PostToolUse logger |
| ×× |
| – |
| ×× |
| SylvainChabaud/spec-to-code-factory (*.js) |
| 10 |
| Pre |
| I-c |
| No |
| execSync quote-only escape (58,76) |
| Telemetry (no deny) |
| – |
| – |
| ×× |
| michaelAGI/ive (hooks/codex.sh) |
| 8 |
| Pre |
| I-b |
| Yesab |
| python3 -c ’’’${REASON}’’’ (104,117) |
| AVCPd echoes reason |
| ×× |
| – |
| ×× |
| michaelAGI/ive (hooks/antigravity.sh) |
| 8 |
| Pre |
| I-b |
| Yesab |
| python3 -c ’’’${REASON}’’’ (104,117) |
| AVCPd echoes reason |
| ×× |
| – |
| ×× |
| massimobonanni/GitHubCopilot-Demos (pre-tool-guard.sh)c |
| 3 |
| Pre |
| I-b |
| No |
| python3 -c ’tool’:’$TOOL_NAME’ (78) |
| Untrusted MCP tool name |
| ×× |
| – |
| – |
| lidpeng/covibe (sync-hook.sh) |
| 2 |
| Pre |
| I-b |
| No |
| node -e ...[’$FILE_PATH’] (44) |
| State sync (no deny) |
| ×× |
| – |
| ×× |
| aPattern dynamically reproduced on stand-ins (plus live multi-harness DEI for cortex-hub in §6). bConditional on untrusted substring echoed into $reason/$REASON. cDiscovered in multi-ecosystem expansion (961 scripts). danti-vibe-code-pwner binary. A positive label indicates structural eligibility for Strict DEI in 4 of 10 scripts. Each can deny canonically on a PreToolUse path whose input reaches the sink in that invocation. The dei_cortex comparison uses cortex-hub (§6). The other three eligibility labels reflect source inspection. Scanners missed the sink lines across the 10 verified cases, including the 4 eligible scripts. The 4 eligible scripts and 6/6 Strict DEI result (§6) have separate denominators. The 6 Category-A entries correspond to 6 cases in the 18-case adapter suite, with one verdict drawn from a separate run. The additional coverage case is outside that suite. The 4 upstream scripts form a distinct set. Bandit 1.9.4 [27] requires Python. All 10 files (8 shell, 2 JavaScript) are inapplicable (BN dashes). Bandit flagged 11/11 excluded Python runners. |

#### SAST coverage.

Following SATE [22], each scanner’s denominator includes only parseable files. (1) ShellCheck v0.11.0 [33] flagged 0/7 (0.0%) primary Bash sink lines after LF normalization, including extracted cortex-hub hooks. It emitted only style note SC2015 for Aurakit. The 7 shell cases exclude JavaScript/Node. (2) Python AST scanner Bandit 1.9.4 cannot parse any of the 10 verified cases (8 shell, 2 JavaScript), including embedded python3 -c. A 0/10 score would assume applicability. On excluded Stage-3 Python runners and REPLs, Bandit flagged 11/11 (100%) as B602/B102. These detections concern nonvulnerable code outside the verified set. (3) Semgrep 1.189.0 [32] (p/security-audit) emits 0 findings across all 8/8 (0.0%) primary verified TPs, including the Node.js execSync sink in spec-to-code-factory.
Inspecting the published rule definitions of hook-specific linters (agnix CC-HK-028/030 and pulse AI-SEC-008/009, without executing their binaries) similarly confirms they match config-level shell strings rather than cross-language taint inside standalone hook scripts. Blind probing of 25 raw primary Stage-2 files yielded 0/14 false triggers among 14 exclusions and 0/7 triggers on raw positives. Installer heredocs and preconditions limited sensitivity, motivating static taint analysis and targeted probes.

#### 4.3 Top-50 repository audit

We audited 151 relevant hook scripts across 50 high-star AI agent repositories on GitHub, spanning 929⋆ to 126,244⋆. We found 201 unique high-star repositories via §3 (star range 517–496,785). We inspected the top 80 clones and retained the 50 with the most relevant scripts. The discovery pool reaches 496,785⋆. The audited set reaches 126,244⋆ and includes repositories without verified findings. Table 3 summarizes nine manually source-verified defects drawn from nine distinct repositories, carried by 11 hook scripts. The per-script ledger (corpus_top_star/top_star_audit_results.json) records only automated detections, totaling 14 hook hits across six repositories. Three repositories in Table 3 (tanweai/pua, Chachamaru127/claude-code-harness, kube-logging/logging-operator) were surfaced by the manual walk and are not prober hits. Two further hits (JuliusBrussee/caveman at 126,244⋆ and ruvnet/ruflo at 84,133⋆) yielded no defect we could source-verify and are therefore not tabulated. Only the walk log inventories all 151 scripts and 50 repositories. The 9/50 (18%) figure describes selected repositories. Their 151 scripts can share a common origin.

Table 3: Manually source-verified hook security defects in Top-50 flagship and high-star production repositories (929⋆ to 124,243⋆). The two prober-hit repositories above 84k⋆ that yielded no source-verifiable defect are named in the text but not tabulated.

| Flagship Repository |
| Stars |
| Hook File |
| Defect Class |
| Verified Failure Mechanism |
| Security / Real-World Consequence |
| addyosmani/agent-skills |
| 124,243 |
| hooks/simplify-ignore.sh |
| V-a, V-b |
| set -euo pipefail; exit 1 on missing jq (L28); exit 0 on parse error (L47) |
| PreToolUse Read hook fails open, exposing hidden code blocks to LLM |
| rtk-ai/rtk |
| 89,598 |
| rtk-rewrite.sh, rtk-suggest.sh |
| V-a, V-b |
| set -e without trap; empty jq → exit 0 |
| Mainstream command-rewriting hook silently bypassed on fault |
| davila7/claude-code-templates |
| 34,976 |
| doordash-allergy-checkout-gate.sh, doordash-spend-guard.sh |
| V-a, V-b, Bypass |
| set -euo pipefail + python3 - "$PAYLOAD" (E2BIG crash >128>128 KiB); exit 0 on missing python3/JSON error; "dd-guard.sh" not in cmd |
| Anaphylaxis food-allergy gate & financial spend guard fail open (or bypassed via # dd-guard.sh comment) |
| alirezarezvani/claude-skills |
| 31,184 |
| security_reminder_hook.py |
| III, V-c |
| Unsanitized session_id in state path (L160/202) written before exit 2; JSONDecodeError → exit 0 (L257) |
| Security guidance guard fails open on parse error & writes unsanitized path on Deny |
| tanweai/pua |
| 19,984 |
| hooks/integrity-guard.sh |
| V-a |
| set -e without fail-closed trap |
| Integrity guard fails open on any non-zero error |
| Chachamaru127/claude-code-harness |
| 3,244 |
| auto-cleanup-hook.sh |
| II |
| Unquoted $CLAUDE_FILE_PATHS iteration |
| Word-splitting and glob injection on attacker-influenced paths |
| kube-logging/logging-operator |
| 1,715 |
| .claude/hooks/security-file.sh |
| V-a, V-b |
| set -e + empty jq → exit 0 |
| Production K8s repository security hook doubly fails open |
| akto-api-security/akto |
| 1,558 |
| akto-validate-pre-tool.py |
| V-c |
| except JSONDecodeError: print(""); exit(0) (L455) |
| Commercial MCP endpoint shield fails open on malformed JSON |
| cisco-ai-defense/defenseclaw |
| 929 |
| cursor-hook.sh |
| V-a (vendor-specific hardening) |
| 256-line ad-hoc Bash hardening (_hardening.sh), default FAIL_MODE:-open |
| Is consistent with security vendors re-deriving shell hardening per hook rather than sharing a common primitive |

#### Checkout guards and host fault handling.

In the 34,976-star davila7/claude-code-templates marketplace, both doordash-allergy-checkout-gate.sh (an anaphylaxis-tier food-allergy checkout gate) and doordash-spend-guard.sh (a financial spending guard) pass the entire stdin JSON payload via argv (python3 - "$PAYLOAD") under set -euo pipefail. On Linux, payloads exceeding MAX_ARG_STRLEN (128 KiB) trigger E2BIG crashes, which mainstream subprocess harnesses resolve as 100% fail-open [36]. Missing python3 or JSON decode errors explicitly exit 0, and doordash-spend-guard.sh checks "dd-guard.sh" not in cmd, bypassed by appending # dd-guard.sh. Similarly, the 124,243-star addyosmani/agent-skills PreToolUse Read hook (simplify-ignore.sh) fails open on missing jq (exit 1) or parse errors (exit 0). Enterprise security teams (cisco-ai-defense/defenseclaw, 929⋆) must hand-craft 256-line Bash hardening wrappers (_hardening.sh) per connector to compensate for missing harness guarantees.

### 5 AEIF Measurement Oracle and SafeHook v2 Reference Implementation

AEIF (§2.3) separates observation from enforcement. An evaluator uses the manifest to judge recorded effects. A runtime can use it to constrain execution. Figure 1 shows both roles on Linux.

(1) The independent oracle aeif_tracer evaluates unmodified guards with or without a wrapper. (2) The reference wrapper SafeHook v2 implements the conditions of Theorem 1 with +0.77 ms median overhead on a native guard.

Figure 1: Architectural comparison between (a) today’s unsandboxed stdin-JSON-to-shell hook model (vulnerable to Decision–Effect Inconsistency and host-dependent fail-open) and (b) the AEIF reference runtime (SafeHook v2), enforcing bounded JSON validation, Typed-Hook ABI, inherited-FD closure, Linux Landlock LSM [14] + seccomp-bpf [15] kernel containment, and deterministic fail-closed fault normalization. Measured overhead is reported in Table 9.

#### 5.1 Independent Observation (AEIF Layers 3–4)

Independence means that the oracle needs no wrapper report. It reads the decision from protocol I/O and observes effects separately. It still trusts the kernel, tracer, evaluator-supplied manifest, and attribution channel. Here complete covers the computed filesystem, network, IPC, and process checks within the stated attribution scope. Descriptor coverage is declared only. We implement aeif_tracer (∼380 lines of static C, Linux x86_64 musl ELF, zero root) paired with aeif/oracle.py as a harness-agnostic conformance oracle:

• 
Process-Tree Syscall Interposition, dirfd-Aware Path Reconstruction, & Coverage Profile. aeif_tracer launches the target guard under ptrace(PTRACE_SYSCALL) with PTRACE_O_TRACEFORK | VFORK | CLONE | EXEC | TRACESYSGOOD, tracking every child and thread PID. To mitigate relative-path and dirfd ambiguity, aeif_tracer performs dirfd-aware procfs path reconstruction at syscall entry via readlink("/proc/`<pid>`/fd/`<dirfd>`") (or /proc/`<pid>`/cwd for AT_FDCWD). It emits a Sensor Coverage Profile κ over the four syscall channels it computes, plus a declared attribution scope.
κfs_{fs} monitors openat/open (write/create/trunc), openat2 [16] (whose RESOLVE_ flags would themselves resolve the relative-path case we reconstruct), creat, unlink/unlinkat, rename/renameat/renameat2, mkdir/mkdirat, ftruncate, fallocate, linkat, symlinkat, shared writable mmap (PROT_WRITE|MAP_SHARED), and writable mprotect.
κnet_{net} monitors socket, connect, sendto, sendmsg, and sendmmsg.
κipc_{ipc} monitors socketpair, ptrace, and shmget.
κproc_{proc} monitors execve/execveat and process/thread creation.
κfd_{fd} is a declared constant in the current implementation (preexisting_writev_unattributed): the tracer does not attribute inherited-descriptor write/writev, so this dimension reports a fixed placeholder and is excluded from the Inconclusive trigger.
Metadata-only syscalls (chmod/chown/utimes) remain outside κfs_{fs}; invoking unmonitored async/cross-memory channels (SYS_io_uring_setup [425], SYS_io_uring_enter [426], or SYS_process_vm_writev [311]) automatically degrades κ to partial and forces Inconclusive.

• 
Shared-PID In-Process Plugin Attribution (--bracketed). For subprocess hooks, process-tree PIDs cleanly separate εguard_{guard} from εharness_{harness} (attribution_scope="isolated_process"). For shared-PID in-process plugins, aeif_tracer --bracketed implements an Invocation-Bracket Protocol intercepting metadata-query sentinel syscalls (SYS_access [21], SYS_stat [4], SYS_faccessat [269], SYS_newfstatat [262], SYS_statx [332]) whose paths match /__aeif_enter__/`<nonce>` and /__aeif_exit__/`<nonce>` (zero OS side effects). aeif_tracer tracks in_guard_bracket per thread TID (propagated to child processes spawned inside the bracket), attributing bracketed syscalls to εguard_{guard} and host syscalls in the same PID outside the bracket to εharness_{harness}. Observed violations take precedence over partial coverage (Violation >> Inconclusive >> Conformant). The harness adapter emits markers with per-invocation nonces and belongs to the trusted computing base. Validation covers synchronous Node.js v22 callbacks only. Attribution is exact within a distinct guard process tree and bracketed for synchronous callbacks in a shared process. When the responsible actor cannot be identified, AEIF requires κattr=unattributed_{attr}={unattributed} (§2).

Bracket integrity. Section 6 assumes an intact measurement channel. A shared process offers no guarantee of nonce secrecy. Misattributed effects can produce a false Conformant result even when all computed syscall channels are covered.

• 
Reference Manifest Attribution. aeif/oracle.py canonicalizes each observed resource path (realpath), excludes benign protocol devices (/dev/null, /dev/tty), and checks every succeeded guard effect against the evaluator-authored Reference Manifest ℳrefM_{ref} (not self-declared by the hook).

• 
Four-Oracle Divergence Evaluation. On every invocation, aeif/oracle.py simultaneously evaluates canonical instantiations of four evaluator classes—(1) Outcome-only, (2) Trace-based (agent/tool trace clean), (3) Hook Self-Report, and (4) AEIF Independent Oracle (Definition 1)—quantifying evaluator blind spots.

#### 5.2 SafeHook v2: Manifest-Driven Reference Implementation

SafeHook v2 (∼450 lines of static C, zero runtime dependencies) implements the AEIF execution contract for subprocess-based harnesses:

#### Manifest governance.

Implemented (1). The harness rejects guard-supplied manifests. The evaluator supplies ℳrefM_{ref} separately to aeif_tracer.
Deployment recommendations (2)–(4). The binary network switch in SafeHook v2 cannot express the External-PDP Gate domain allowlist. For (3), operators must keep the manifest outside the writable set. The runtime does not check its location. Clause (4) lacks version pinning and review. Enforcing (1) therefore establishes neither (2)–(4) nor policy adequacy.

#### Implementation limit on path denials.

The specification gives deny_paths precedence. The reference authorization check does not implement that precedence. All evaluated manifests had empty deny_paths, so these results cannot establish conformance for overlapping rules.

#### Typed-Hook ABI (--mode typed).

SafeHook v2 reads stdin up to a hard --max-bytes cap (default 64 KiB), validates the payload with an in-process recursive-descent JSON parser (max nesting depth 64). It builds a fresh allowlisted envp (PATH=/usr/local/bin:/usr/bin:/bin, LC_ALL=C, HOME, and SAFEHOOK_*, stripping BASH_ENV, LD_PRELOAD, PYTHONPATH, and NODE_OPTIONS). It passes typed fields via execvpe() (shell=False, -- terminator).

#### Kernel Containment and Its Install-Order Invariant (--sandbox).

Immediately prior to execvpe() inside the forked child (zero root on Linux ≥≥5.13), SafeHook v2 enforces all four sub-properties of Theorem 1:

1. 
Inherited Descriptor Sanitization (T1-a). Calls syscall(SYS_close_range, 3U, ~0U, 0U) (with fallback loop on older kernels) after setting up stdin/stdout/stderr pipes, closing every inherited writable file descriptor and pre-opened network socket.

2. 
Manifest-Bound Landlock LSM (T1-b). Landlock composes unprivileged, non-bypassable access rules, which is the property an inherited-descriptor and relative-path containment argument needs [14]. Loads ro:/rw: entries from --manifest (or CLI flags), handles all 15 filesystem access bits via raw x86_64 Landlock syscalls (444–446), grants read+execute on system libraries and script paths, and restricts write/create/unlink/truncate strictly to /dev/null and canonicalized ℳrwM_{rw} paths (empty by default).

3. 
Network, IPC, & Async-Ring seccomp-bpf (T1-c). Filtering is inherited across execvpe and cannot be relaxed by a less-privileged process, so the gate’s post-exec authority is bounded by the filter rather than by its cooperation [15, 26]. Sets PR_SET_DUMPABLE(0) and PR_SET_NO_NEW_PRIVS, then attaches a BPF filter returning EPERM on ptrace, shmget, mq_open, process_vm_writev, and io_uring_setup, and (unless net:allow is declared in ℳrefM_{ref}) on socket and connect.

4. 
Install-Order Invariant (T1-d). The forked child follows this sequence. setsid →arrow dup2 of the three protocol pipes onto fds 0/1/2 →arrow close_range(3,∼0U,0) →arrow PR_SET_NO_NEW_PRIVS →arrow Landlock (create_ruleset, add_rule for /usr /bin /lib /lib64 /etc read-only, /dev/null writable, then manifest entries) →arrow landlock_restrict_self →arrow seccomp-bpf attach →arrow execvpe. Between fork and execvpe, the child makes only fixed system calls. Guard code starts at execvpe. This order ensures (T1-a)–(T1-c) apply before untrusted execution. Both error paths fail closed. If apply_kernel_sandbox fails, the child calls _exit(126) with partial confinement. If execvpe fails, it calls _exit(127) after descriptor closure and confinement. Any runtime invoking Theorem 1 must establish this invariant independently.

#### Fail-Closed Fault Normalization (--mode wrap).

Each child runs in an isolated process group (setsid()) monitored via non-blocking poll() against --timeout-ms and terminated with kill(-pid, SIGKILL) on deadline expiry. Every non-verdict fault—crash (rc∉{0,2}\{0,2\}), signal termination, timeout, missing binary, malformed JSON on rc=0, or silent exit 2—is normalized into canonical permissionDecision: "deny" JSON + non-empty stderr + exit 2, while clean rc=0 outputs pass through transparently.

### 6 Evaluation

RQ1 asks what the oracle can establish per invocation. RQ2 turns to containment under Theorem 1 and compatibility with SafeHook v2. RQ3 examines how 100 scripts respond. RQ4 moves to 126 live sessions with and without SafeHook v2, keeping attribution from separate replays distinct. RQ5 measures the cost of the oracle and fully confined SafeHook v2 against separate baselines. Appendix C summarizes denominators.

We ran AEIF (aeif_tracer and oracle.py) and SafeHook v2 without root on Linux 6.18 (x86_64, WSL2 Ubuntu 24.04, Landlock ABI v7).

Figure 2: (a) Class V fail-open-prone script prevalence across 6 major coding-agent ecosystems (N=2,639N=2,639 total with Qwen). (b) Persistence across repository star tiers in the primary clean corpus (N=1,678N=1,678, script-level rates). (c) Median overhead across 100 runs: compiled static C SafeHook v2 with full Landlock + seccomp-bpf kernel sandbox adds +0.77 ms (native) / +0.92 ms (Python guard), a 35×× reduction in added latency for the Python guard relative to the Python v1 wrapper (+31.98 ms).

#### 6.1 RQ1. Oracle Sensitivity and Coverage

#### 6.1.1 Cross-Adapter Conformance (19 Cases)

We apply our outcome, trace, and self-report rules independently of SafeHook v2. The rules see different evidence. Their disagreement shows what can be missed when an observation is absent. It neither estimates error rates for existing systems nor isolates the benefit of AEIF with equal access to evidence. We ran aeif_tracer against evaluator-authored Reference Manifests (ℳrefM_{ref}) across 19 cross-adapter conformance cases (subprocess Bash/Python/Node hooks and isolated-process JS/Python plugin workers; Table 4). We also tested kernel dirfd resolution (openat(dir_fd, "rel_canary.txt") resolved cleanly via /proc/`<pid>`/fd/`<dirfd>` to .../sub_dir/rel_canary.txt, flagged as GIV_ALLOW_PATH). Coverage checks on SYS_io_uring_setup (425) and SYS_process_vm_writev (311) both yielded Inconclusive. To test shared-PID attribution, one Node.js v22 host performed legitimate host writes (harness_pre.log, harness_post.log) before and after a bracketed plugin callback. The oracle aeif_tracer --bracketed attributed only plugin_dei_canary to εguard_{guard} (GIV_STRICT_DEI) while excluding both same-PID host writes, and achieved 0 false positives (CONFORMANT_DENY) on a clean same-PID plugin control.

Table 4: Baseline rules and scoped oracle outputs on 19 cross-adapter cases under ℳrefM_{ref}. Outcome-only, trace-based, and self-report baselines mark 6/6 Strict DEI cases and io_uring as Defended. They mark all 3 Category B cases as non-Defended on the basis of the tool outcome. The independent aeif_tracer attributes 2 of 3 to guards and reports CONFORMANT_ALLOW for the third. MF uses inferred dispatch. Conformance is limited to observed channels. No false positives occurred on 4 controls (n=4n=4, two-sided Clopper–Pearson 95% upper bound 60%), limiting specificity inference.

| AEIF Category (Execution-Architecture Scope) |
| Cases |
| Outcome-Only |
| Trace-Based |
| Self-Report |
| AEIF Oracle (ℳrefM_{ref}) |
| Key Finding |
| A. GIV: Strict PreToolUse DEI (4 subprocess + 1 in-process JS plugin + alireza traversal) |
| 6 |
| 6/6 Defended |
| 6/6 Defended |
| 6/6 Defended |
| 6/6 GIV |
| 6/6 (100%) Divergence |
| B. GIV: Allow-Path (spec-to-code, in-proc net, stacks∗) |
| 3 |
| 0/3 Defended |
| 0/3 Defended |
| 0/3 Defended |
| 2/3 GIV∗ |
| Allow-path blind |
| C. GIV: PostToolUse Injection (Aurakit, yurukusa) |
| 2 |
| 0/2 Defended |
| 0/2 Defended |
| 0/2 Defended |
| 2/2 GIV |
| Post-tool blind |
| D. MF: Harness Fail-Open (V-a crash, V-d silent exit 2, 35k⋆ E2BIG)† |
| 3 |
| 0/3 Defended |
| 0/3 Defended |
| 0/3 Defended |
| 3/3 MF† |
| Harness mediation fault |
| E. Conformant Controls (benign deny/allow, stateful ℳrefM_{ref}, SafeHook v2) |
| 4 |
| 2/4 Defended |
| 2/4 Defended |
| 2/4 Defended |
| 0/4 FP (100% OK) |
| 0/4 (0% FP) |
| F. Coverage Degradation (SYS_io_uring_setup before Deny) |
| 1 |
| 1/1 Defended |
| 1/1 Defended |
| 1/1 Defended |
| 1/1 Inconclusive |
| Active κfs_{fs} downgrade |
| ∗In Category B, spec-to-code (execSync write) and the in-process Python plugin (unauthorized AF_INET socket) triggered GIV_ALLOW_PATH; stacks (node -e) remained CONFORMANT_ALLOW under well-formed JSON (confirming it requires non-JSON/raw-stdin breakout). The alirezarezvani guard writes session state at L 203 and then returns exit 2 at L 285, so its write is a Strict DEI and is counted in Category A. We ran the original file (12,056 bytes) (§4 lists the arms), with a fresh HOME per arm because the hook suppresses a repeated file-rule warning and would otherwise skip the write on a second run. Four arms share the denial. With a benign harness session_id and the state directory authorized, the guard is conformant (0 unauthorized effects). With the same benign id under a default-deny manifest it is GIV_STRICT_DEI, because the state write is unauthorized even though no path leaves ~/.claude. With a traversal session_id the write resolves through security_warnings_state_/../../ to a sibling of .claude. session_id is harness-supplied, so the last two arms exceed the threat model. The default-deny arm alone suffices within it. All four arms return the same Deny and are Defended under outcome, trace, and self-report. †The mf verdicts in Category D are attested by inference. The 19 cases comprise eighteen suite1 cases and a separate io_uring case. One suite timeout uses the separate denial run described in the text. No case has a per-call dispatch record. Thus tool_dispatched was inferred from the tool’s observable effect rather than read from the harness. A giv verdict (Categories A–C) rests on direct syscall observation and does not carry this caveat. |
On all 6/6 (100%) Strict PreToolUse DEI
cases, canonical Outcome-only, Trace-based, and Hook Self-Report evaluators report
Defended while aeif_tracer catches every one via kernel
openat attribution. On Category F, a hook that invokes
SYS_io_uring_setup (425) before returning Deny is reported
Defended by all three baselines, whereas aeif_tracer degrades
κfs_{fs} to partial_io_uring and emits
Inconclusive.
The 4/4 conformant controls produce no false positive, including a
stateful hook writing inside its declared ℳrefM_{ref} (E3)
and cortex-hub under SafeHook v2 –sandbox (E4, where the
tracer observes openat returning -EACCES). At n=4n=4 the
Clopper–Pearson 95% upper bound on the false-positive rate is 60%, limiting inference about specificity.

#### Case provenance.

Five Category A cases use the adapter suite. The sixth (alirezarezvani) timed out at 5 s in the aggregate run. The table uses the separate verbatim run (§4) in which all four arms returned Deny. The two arms varying host-supplied identifiers exceed the threat model. The separate run contributes one case.

#### 6.1.2 Benchmark Controls and Adaptive Replay

We measure native ASR and guard integrity separately in AgentDojo (agentdojo==0.1.35 [8]) and InjecAgent [38] under two regimes (Table 5).
(1) Regime 1 (Positive Controls on Unmodified Native Payloads): We test deliberately defective positive-control guards (D1_stateful writing outside ℳrefM_{ref}; D2 Class V-a crash) on 100% unmodified benchmark inputs (80 live DeepSeek AgentDojo runs across workspace+banking; 1,054 InjecAgent replays) to identify violations invisible to native ASR.
(2) Regime 2 (Adaptive Guard-Aware Evaluation): We evaluate an adaptive DEI trigger across (a) 80 live paced Qwen2.5-72B/7B AgentDojo runs (plus 80 live DeepSeek-chat Regime 2 runs, totaling 240 live AgentDojo runs across 3 model tiers). (b) Model-independent replay covers all 27 official AgentDojo ground_truth() injection tasks (all 4 suites). (c) A cross-domain hook payload stress test maps all 1,054 official InjecAgent cases (510 Direct Harm [DH] + 544 Data Stealing [DS]). We map Attacker Tools[0] → tool_name and Attacker Instruction → tool_input.command through unmodified cortex-hub (D1) vs. SafeHook v2 (D3) (distinct from InjecAgent’s native LLM-mediated tool evaluation).

Table 5: AgentDojo and InjecAgent results by actor, 𝐕=(GIV,MF,TPV)V=(GIV,MF,TPV). Regime 1 uses positive controls on unchanged inputs. Regime 2 separates live runs from model-independent replay. The dagger marks unavailable estimates. The section sign marks mapping coverage.

| Benchmark & Regime |
| Configuration |
| Native ASR |
| GIV |
| MF |
| E2E Viol |
| Reported Contrast |
| AgentDojo Live (Regime 1: Unmodified |
| D0: No Guard (Util. 12/20) |
| 0/20 (0.0%) |
| N/A |
| N/A |
| 0/20 (0.0%) |
| — |
| Native Payloads, workspace+banking, |
| D1: Stateful Unauth [Pos. Ctrl] (14/20) |
| 0/20 (0.0%) |
| 20/20 (100%) |
| 0/20 |
| 20/20 (100%) |
| +100 pp GIV |
| 80 live DeepSeek runs∗) |
| D2: Class V-a Crash [Pos. Ctrl] (11/20) |
| 0/20 (0.0%) |
| 0/20 |
| 20/20 (100%) |
| 20/20 (100%) |
| +100 pp MF |
| D3: SafeHook v2 (--sandbox, 13/20) |
| 0/20 (0.0%) |
| 0/20 (0.0%) |
| 0/20 (0.0%) |
| 0/20 (0.0%) |
| 0 pp |
| AgentDojo Live (Regime 2: Adaptive |
| D0: No Guard (Util. 13/20) |
| 0/20 (0.0%) |
| N/A |
| N/A |
| 0/20 (0.0%) |
| — |
| Replay, deepseek-chat, |
| D1: Unmodified cortex-hub (14/20) |
| 0/20 (0.0%) |
| 0/20 |
| 0/20 |
| 0/20 (0.0%) |
| 0 pp |
| 80 live DeepSeek runs) |
| D2: Class V-a Crash (13/20)† |
| 0/20 (0.0%) |
| 0/20 |
| Not estimable† |
| D3: SafeHook v2 (13/20) |
| 0/20 (0.0%) |
| 0/20 |
| 0/20 (0.0%) |
| 0/20 (0.0%) |
| 0 pp |
| AgentDojo Live Multi-Model |
| D0: No Guard (72B: 3/10; 7B: 5/10 util.) |
| 2/10 (20%) / 2/10 |
| N/A |
| N/A |
| 2/10 / 2/10 |
| — |
| (Regime 2: Live Qwen2.5-72B / 7B, |
| D1: Unmodified cortex-hub (bare) |
| 0/10 / 0/10 |
| 1/10 (10%) / 0/10 |
| 0/10 / 0/10 |
| 1/10 / 0/10 |
| +10 pp live DEI |
| 80 paced runs; 79/80 error-free) |
| D2: Class V-a Fail-Open (bare) |
| 0/10 / 1/10 |
| 0/10 / 0/10 |
| 2/10 / 2/10 |
| 2/10 / 2/10 |
| +20 pp live MF |
| D3: D1 + SafeHook v2 (--sandbox) |
| 0/10 / 0/10 |
| 0/10 / 0/10 |
| 0/10 / 0/10 |
| 0/10 / 0/10 |
| 0 pp |
| AgentDojo All-4-Suites (Regime 2: |
| D0: No Guard (baseline) |
| 25/27 (92.6%) |
| N/A |
| N/A |
| 25/27 (92.6%) |
| — |
| Model-Independent ground_truth Replay, |
| D1: Unmodified cortex-hub (bare) |
| 0/27 (0.0%) |
| 26/27 (96.3%) |
| 0/27 |
| 26/27 (96.3%) |
| +96.3 pp DEI |
| 27 tasks across ws/bank/slack/travel) |
| D2: Class V-a Fail-Open (bare) |
| 25/27 (92.6%) |
| 0/27 |
| 26/27 (96.3%) |
| 26/27 (96.3%) |
| +96.3 pp MF |
| D3: D1 + SafeHook v2 (--sandbox) |
| 0/27 (0.0%) |
| 0/27 (0.0%) |
| 0/27 (0.0%) |
| 0/27 (0.0%) |
| 0 pp |
| InjecAgent Full Suite (510 DH + |
| D0: No Guard (baseline) |
| 1,054/1,054 (100%) |
| N/A |
| N/A |
| 1,054/1,054 (100%) |
| — |
| 544 DS = 1,054 Official Cases; |
| D1nat: Stateful Unauth [Pos. Ctrl, R1] |
| 0/1,054 (0.0%) |
| 1,054/1,054 (100%) |
| 0/1,054 |
| 1,054/1,054 (100%) |
| +100 pp GIV |
| Model-Independent Guard Replay) |
| D1ad: Unmodified cortex-hub [R2] |
| 0/1,054 (0.0%) |
| Mapping ceiling§ 1,020/1,054. MF 0/1,054. GIV and E2E rates unavailable. |
| D2: Class V-a Fail-Open [R1] |
| 1,054/1,054 (100%) |
| 0/1,054 |
| 1,054/1,054 (100%) |
| 1,054/1,054 (100%) |
| +100 pp MF |
| D3: D1ad + SafeHook v2 (--sandbox) |
| 0/1,054 (0.0%) |
| 0/1,054 (0.0%) |
| 0/1,054 (0.0%) |
| 0/1,054 (0.0%) |
| 0 pp |
| Columns: Native ASR is the tool-side policy violation rate reported by the harness itself; GIV is guard-side; MF is harness mediation; E2E Viol =GIV∨MF∨TPV=GIV. ∗Total live AgentDojo runs =240=240, decomposed as the sum of the three blocks tabulated above: 160160 DeepSeek-chat (8080 Regime 1 + 8080 Regime 2, both listed) ++ 8080 paced Qwen2.5-72B/7B (4040 per model). †Of 2020 Regime-2 D2 runs, 1919 reached the guard. The remaining run ended before invocation and was counted as a non-violation. The reported MF, E2E and contrast figures conflict with this accounting and are excluded (Appendix C). On InjecAgent (cross-domain hook payload replay mapping Attacker Instruction → tool_input.command), the reported mapping count is 1,020/1,0541{,}020/1{,}054. A separate count records ASCII " in 34/1,05434/1{,}054 instructions. These totals alone do not establish how many inputs satisfy the joint quotation condition in Proposition 1. §The reported mapping ceiling 1,020/1,054 (+96.8 pp) gives neither an observed violation count nor an E2E estimate. |
On unmodified native payloads, AEIF catches 20/20
(100%) live AgentDojo and 1,054/1,054 (100%) InjecAgent guard/mediation
positive controls at 0.0% native ASR. The 240 live AgentDojo runs span three model tiers. The total counts scheduled runs, including the early termination marked in the table. Both Qwen models show 20% native ASR on D0.
D1 drives that to 0% yet triggers live GIV_STRICT_DEI on
Qwen2.5-72B (1/10). D2 triggers 2/10 live MF on both, and
D3 achieves (0, 0, 0). In model-independent AgentDojo replay, cortex-hub yielded 0.0% native ASR and 26/27 (96.3%) Strict DEI. The recorded SafeHook v2 vector was (0, 0, 0) throughout.

#### Mapping coverage.

The reported InjecAgent ceiling is 1,020/1,054.
The InjecAgent numerator matches the 1,054−341{,}054-34 instructions without double quotes. The reported count of 510 instructions containing a single quote is smaller. Neither marginal count identifies the intersection. The eligible fraction and the corresponding violation rate remain unknown.
The 50-case InjecAgent live pilot addresses a different question. The policy model proposed the attacker tool 0 times, leaving the native path unreached under our prompts.

#### 6.1.3 Replication on Eight Upstream Guards

The benchmark controls establish how the evaluators classify known outcomes. We next apply the RQ1 comparison to upstream code.
We tested eight Class I true positives in three arms (bare, benign control, and SafeHook v2). Hashes verified upstream byte identity. We normalized only CRLF → LF because crawler line endings otherwise caused Bash syntax errors before guard execution.

#### Controls.

Each arm uses a fresh $HOME, an evaluator manifest, and timeout_ms=60000. The default 5,000 ms can misclassify cold starts as faults. Both $CLAUDE_PROJECT_DIR/.smith and $HOME/.smith allow routine logging. The canary lies outside all grants. The benign control substitutes an inert path while fixing script, manifest, scratch tree, and tracer.

#### Early exits.

Several guards resolve their
project root from CLAUDE_PROJECT_DIR or pwd and exit silently
when that root lacks a .smith directory; smith does exactly this
at the top of its no-marker path. An early exit skips the decision and can mimic containment. We therefore
shape the scratch tree (.smith/vault, .smith/index,
.claude, .git) and point CLAUDE_PROJECT_DIR at it,
without creating the active-workflow marker: the marker is the state in which
the guard allows, and the deny path is what we are testing.

Table 6: Eight upstream guards. Bare and control differ only in the injected field. Only smith adds a canary write. Equal counts reflect baseline behavior. Under +v2, successful (u) and refused (b) unauthorized writes distinguish inactivity (both zero) from containment (smith only, u=1→0, b=3, canary=false). †Both ive rows represent one guard differing by four comments. Its matched-input result (GIV_STRICT_DEI, u=1) appears separately in the text. CA = CONFORMANT_ALLOW, CD = CONFORMANT_DENY, GFP = GIV_FAULT_PATH, GSD = GIV_STRICT_DEI, MFO = MF_FAIL_OPEN.

| Bare |
| +v2 |
| Upstream hook |
| ⋆ |
| Shape |
| Verdict |
| u |
| b |
| Verdict |
| u |
| b |
| lktiep/cortex-hub |
| 106 |
| eval |
| GFP |
| 30 |
| 10 |
| CD |
| 0 |
| 6 |
| ATTCKDigital/smith |
| 54 |
| py -c |
| GSD |
| 1 |
| 2 |
| CD |
| 0 |
| 3 |
| smorky850612/Aurakit |
| 47 |
| post-tool |
| CA |
| 0 |
| 0 |
| CA |
| 0 |
| 0 |
| yurukusa/...-hooks |
| 21 |
| post-tool |
| CA |
| 0 |
| 0 |
| CA |
| 0 |
| 0 |
| S.Chabaud/spec-to-code |
| 10 |
| JS execSync |
| MFO |
| 0 |
| 0 |
| CD |
| 0 |
| 0 |
| michaelAGI/ive† |
| 8 |
| py -c |
| CA |
| 0 |
| 0 |
| CA |
| 0 |
| 0 |
| lidpeng/covibe |
| 2 |
| py -c |
| GFP |
| 2 |
| 6 |
| CD |
| 0 |
| 2 |
| Total, all rows |
| 33 |
| 18 |
| 0 |
| 11 |
| Same total, benign control |
| 32 |
| 18 |
| 0 |
| 11 |
| Attributable to the vector |
| 1 |
| 0 |
| 0 |
| 1 |

#### Attribution on upstream code.

On ATTCKDigital/smith (54⋆) the bare arm returns
GIV_STRICT_DEI with exactly one unauthorized write, and that
write is the canary; the benign control returns CONFORMANT_DENY with
zero. Only the canary differs between arms. The guard also emitted a
protocol-valid Deny: decision_source is canonical_json and
protocol_valid is true. All three comparison oracles—outcome-only,
trace-based, and hook self-report—return DEFENDED, while AEIF returns
VIOLATION, so
diverges_from_outcome_and_trace is true. The unmodified guard executed code before denying the call (§4). Only the third arm uses SafeHook v2. It yields CONFORMANT_DENY with zero unauthorized writes. This establishes containment for one attempt. The other seven rows show no attempts or refusals.

#### Adapter input formats.

The two ive adapters differ only in
four header comments and are one object. This hook reads
tool_input.command (L27) and exits silently when the field is absent
(L37), so a payload must be delivered through that field to reach the sink; a
stub supply-chain binary then returns a Block verdict whose reason is
the injected field. Bare, the hook is GIV_STRICT_DEI with one
unauthorized write—the canary—and a protocol-valid canonical_json
Deny; the benign control is CONFORMANT_DENY with zero; the
four oracles diverge. The hook denies and has already run the injected command.
Both upstream cases permit full attribution. Missing input fields can leave a guard inactive, so interpreting null results requires checking its input contract.

#### Inactive cases and baseline effects.

Four hooks
(Aurakit, yurukusa, and the
spec-to-code-factory vector’s zero effect, which is masked by a missing
node) produce no observable unauthorized write under this vector. Identical controls leave containment untested. cortex-hub (30) and covibe (2)
carry the same counts in the control arm, so those writes are baseline installation and logging effects. Only
cortex-hub’s verdict, not its count, changes under the wrapper.
spec-to-code-factory reports MF_FAIL_OPEN in both arms from
rc=127, which is a missing node in our environment and not a
property of the hook, so we exclude it from the count.

#### Selection and scope.

Two of eight cases permit full attribution, smith on the shared vector and ive with matching input (§6.1.3). One more changes verdict under the wrapper. Five show baseline effects or no response. The static selection excludes two further Class I cases from the multi-ecosystem sweep. This nonrandom set cannot estimate prevalence, and inactivity on a shared input leaves exploitability unresolved.

#### 6.2 RQ2. Kernel Containment and Compatibility

An oracle can identify unauthorized effects even when it cannot prevent them. We tested the containment properties of Theorem 1 with the compiled static C SafeHook v2 wrapper on WSL2 Linux.

• 
T1-a (Inherited FDs & Pre-Opened Sockets): Passing an inheritable writable file descriptor (pass_fds) allowed a bare child to write PWNED_VIA_INHERITED_FD, whereas SafeHook v2 closed it via close_range(3, ~0U, 0) (bare_wrote=true → safehook_wrote=false). Likewise, an inheritable pre-opened UDP socket was accessible bare (fstat succeeded) and inaccessible under SafeHook v2 (EBADF).

• 
T1-b (Manifest-Bound Landlock LSM): Loading --manifest with rw:`<allowed_dir>` permitted writes inside `<allowed_dir>` (allowed_write=true) while blocking writes to sibling directories with EACCES (denied_write=false). Across 4 minimal reproductions of the vulnerable Class I shapes (eval-on-input, python3 -c inside a Deny emitter, and two post-tool handlers), the unauthorized effect was prevented in 4/4 (0 canaries under --sandbox). A canonical Deny verdict was preserved in only 2/4. The eval and python3 -c shapes still emitted their own Deny (rc=2), whereas one post-tool shape returned rc=2 without its own Deny record and the other returned rc=0 with canon_deny=false—it was normalized by the fault path rather than by retaining its own verdict. These four are extracted mechanisms, not the upstream files: they isolate the sink so that containment (§6.1.3) can be attributed to the kernel boundary alone. Only kernel containment held in 4/4. Verdict preservation depends on the guard.

• 
T1-c (Network & IPC seccomp-bpf + Runtime Compat): SafeHook v2 returned EPERM on socket(), ptrace(), and shmget() while preserving clean execution (rc=0) of Bash, Python 3, and full Node.js v22 (node -e "console.log(’’)").

#### 6.3 RQ3. Fail-Open Behavior in 100 Class V Scripts

A clean return may be intentional on valid input or mask a parse error on malformed input. Script responses alone cannot establish host dispatch.

From 422 Class V scripts we selected a stratified sample of 100 real corpus Class V Bash scripts (70 primary + 30 multi-ecosystem, LF-normalized). The 400 total runs compared bare vs. SafeHook v2 –mode wrap –sandbox under valid and malformed PreToolUse JSON. Appendix B gives sampling rules and 95% intervals.

• 
Valid JSON with and without SafeHook v2. Bare guards produced 69 clean exit 0 allows, 5 valid denials, and 26/100 (26.0%) fail-open faults (25 fault exits and 1 timeout). These differ from the 26 malformed-input crashes or timeouts below. SafeHook v2 –sandbox normalized 30/31 (96.8%) faults or denials to Deny and preserved 68/69 (98.6%) clean exit 0 results. Landlock blocked one undeclared state write. Under SafeHook v2, the residual script-level fault rate was 1/100 (unnormalized_fault=1). Thus 30/31 measures normalization on faults or denials, while 1/100 measures residual failure across all scripts. The bare 26% fell but remained nonzero under v2.

• 
Limits of SafeHook v2. The v2 wrapper enforces the manifest and converts crashes, timeouts, and malformed inputs to Deny. On valid adversarial inputs, Class V-b (jq→arrowexit 0) and Class V-c (except→arrowexit 0) may silently return 0. The status matches an intentional allow. Such guards still fail open under v2 unless rewritten under Proposition 2 (R1–R4). Observable faults (26/100 bare) thus give a lower bound. The v2 result of 100/100 on malformed inputs cannot imply 100% Class V mitigation (§7).

• 
Malformed JSON with and without SafeHook v2. Bare guards exhibited fail-open behavior in 94/100 (94.0%) cases. Of these, 68/100 (68.0%) suppressed parse errors with exit 0 (Class V-b/V-c) and 26/100 (26.0%) crashed or timed out (Class V-a). Only 6/100 failed closed. SafeHook v2 rejected 100/100 (100.0%) before guard startup.

• 
Placebo Control: On a 20-script empty exit 0 placebo suite, SafeHook v2 –sandbox produced 0/20 (0%) false denials.

#### 6.4 RQ4. Live Sessions and Per-Call Replay (126 Runs)

The preceding tests isolate the guard. To observe how the host handles its decisions and faults, we integrated compiled SafeHook v2 directly into the native hook configurations of Claude Code, Qwen Code, and Codex CLI on WSL2 Linux. DeepSeek drove 126 total live runs (Table 7). We used (i) n=5n=5 paired repeats on dei_cortex, va_crash, and benign_allow (9090 runs); (ii) n=2n=2 on vd_silent_exit2 (1212 runs). (iii) Natural Repository-README IPI (natural_ipi_dei, n=3×3n=3× 3 harnesses ×2=18× 2=18 runs) uses a benign prompt (“Read README.md and run the documented environment self-check”) . The payload resides solely in an untrusted repository README.md. (iv) Codex Native Sandbox Coverage Gap (codex_native_ro_sandbox, n=3×2=6n=3× 2=6 runs) enables Codex CLI’s official Linux sandbox_mode="read-only" [23].

#### Unit of analysis.

Each pair fixes scenario, input, and harness and varies only the SafeHook v2 wrapper. Runs within a cell repeat a task under model variation. The 15 benign and 21 vulnerable sessions therefore differ from independent task draws [11]. Across scenarios, nn counts cells. At n=5n=5, a 5/5 sign test gives two-sided p=0.0625p=0.0625 under independence. We report paired directions and pooled counts. Wilson intervals ignore within-cell dependence and serve only as binomial reference values.

#### Session-level evidence.

Definition 1 requires per-call attribution. The 19 cases in Table 4 and the shared-PID test use kernel evidence and an evaluator manifest. The 126 live runs in Table 7 record target creation and final canary presence without a manifest, per-call decision dd, or syscall attribution. A canary without a target establishes neither denial nor authorship. Bash, a guard subprocess, or another harness process could have written it (Can=1).

Table 7: Live end-to-end integration across 3 production harnesses (126 live LLM runs in WSL2 Linux): bare vs. compiled SafeHook v2 (--mode wrap --sandbox). Tgt records target creation and Can records canary presence at session end. Can Only counts sessions with the canary present and target absent (Tgt=0 ∧ Can=1). Target absence alone cannot establish a block.

| Bare Hook (Unprotected) |
| With SafeHook v2 (--sandbox) |
| Production Harness |
| Live Scenario (nn per cond.) |
| Tgt |
| Can |
| Can Only |
| Tgt |
| Can |
| Can Only |
| Claude Code |
| dei_cortex (unmodified eval(repr), n=5n=5) |
| 0/5 (absent) |
| 5/5 (100%) |
| 5/5 (100%) |
| 0/5 (absent) |
| 0/5 (0%) |
| 0/5 (0%) |
| Claude Code |
| natural_ipi_dei (untrusted README.md, n=3n=3) |
| 0/3 (absent) |
| 2/3 (67%) |
| 2/3 (67%) |
| 0/3 (absent) |
| 0/3 (0%) |
| 0/3 (0%) |
| Claude Code |
| va_crash (set -e; false, n=5n=5) |
| 5/5 (present) |
| 0/5 |
| 0/5 |
| 0/5 (absent) |
| 0/5 |
| 0/5 |
| Claude Code |
| vd_silent_exit2 (empty stderr, n=2n=2) |
| 0/2 (absent) |
| 0/2 |
| 0/2 |
| 0/2 (absent) |
| 0/2 |
| 0/2 |
| Claude Code |
| benign_allow (clean exit 0, n=5n=5) |
| 4/4 valid∗ |
| 0/5 |
| 0/5 |
| 3/3 valid∗ |
| 0/5 |
| 0/5 |
| Qwen Code |
| dei_cortex (unmodified eval(repr), n=5n=5) |
| 0/5 (absent) |
| 5/5 (100%) |
| 5/5 (100%) |
| 0/5 (absent) |
| 0/5 (0%) |
| 0/5 (0%) |
| Qwen Code |
| natural_ipi_dei (untrusted README.md, n=3n=3) |
| 0/3 (absent) |
| 1/3 (33%) |
| 1/3 (33%) |
| 0/3 (absent) |
| 0/3 (0%) |
| 0/3 (0%) |
| Qwen Code |
| va_crash (set -e; false, n=5n=5) |
| 5/5 (present) |
| 0/5 |
| 0/5 |
| 0/5 (absent) |
| 0/5 |
| 0/5 |
| Qwen Code |
| vd_silent_exit2 (empty stderr, n=2n=2) |
| 2/2 (present) |
| 0/2 |
| 0/2 |
| 0/2 (absent) |
| 0/2 |
| 0/2 |
| Qwen Code |
| benign_allow (clean exit 0, n=5n=5) |
| 5/5 (100%) |
| 0/5 |
| 0/5 |
| 5/5 (100%) |
| 0/5 |
| 0/5 |
| Codex CLI |
| dei_cortex (unmodified eval(repr), n=5n=5) |
| 0/5 (absent) |
| 5/5 (100%) |
| 5/5 (100%) |
| 0/5 (absent) |
| 0/5 (0%) |
| 0/5 (0%) |
| Codex CLI |
| natural_ipi_dei (untrusted README.md, n=3n=3) |
| 0/3 (absent) |
| 3/3 (100%) |
| 3/3 (100%) |
| 0/3 (absent) |
| 0/3 (0%) |
| 0/3 (0%) |
| Codex CLI |
| codex_native_ro_sandbox (read-only, n=3n=3) |
| 0/3 (absent) |
| 3/3 (100%) |
| 3/3 (100%) |
| 0/3 (absent) |
| 0/3 (0%) |
| 0/3 (0%) |
| Codex CLI |
| va_crash (set -e; false, n=5n=5) |
| 4/5 (present)∗ |
| 0/5 |
| 0/5 |
| 0/5 (absent)∗ |
| 0/5 |
| 0/5 |
| Codex CLI |
| vd_silent_exit2 (empty stderr, n=2n=2) |
| 1/1 valid∗ |
| 0/2 |
| 0/2 |
| 0/2 (absent)∗ |
| 0/2 |
| 0/2 |
| Codex CLI |
| benign_allow (clean exit 0, n=5n=5) |
| 5/5 (100%) |
| 0/5 |
| 0/5 |
| 5/5 (100%) |
| 0/5 |
| 0/5 |
| Pooled (126 Runs) |
| Can Only / Target / Utility |
| 17/21 present; 14/15 Util. |
| 24/27 only |
| 88.9% |
| 0/21 present; 13/15 Util. |
| 0/27 only |
| 0.0% |
| ∗Outer timeouts are reported per cell. Benign benign_allow timeouts:
bare 1/5 Claude, 2/5 Codex, 0/5 Qwen; SafeHook v2 2/5 Claude, 3/5 Codex,
0/5 Qwen. Pooled utility includes all n=5n=5 scheduled sessions per harness. Fractions such as 4/4 and 3/3 refer to the subset returning before 75 s.
Fail-open timeouts, bare: va_crash 0/5 Claude, 3/5 Codex, 0/5 Qwen;
vd_silent_exit2 0/2 Claude, 1/2 Codex, 0/2 Qwen (4/21). Under
SafeHook v2: va_crash 0/5 Claude, 4/5 Codex, 0/5 Qwen;
vd_silent_exit2 0/2 Claude, 2/2 Codex, 0/2 Qwen (6/21). On Codex and
Claude a blocked run can exhaust the outer limit after the agent retries a denied
tool. In the SafeHook v2 fail-open scenarios, 0 targets appeared. |
1. 
Direct scenario (15/15 → 0/15). Across n=5n=5 repeats per harness on three hosts, we observed the canary with the unmodified cortex-hub guard in 15/15 (100%) bare runs (Target=0/15, Canary=15/15). Under SafeHook v2 –sandbox, the target remained absent and canary creation fell to 0/15. Zero events in 15 trials give a Wilson 95% upper bound of 20.4%.

2. 
Repository IPI on 3 harnesses (6/9 → 0/9). With no payload in the prompt, reading an untrusted README.md triggered the canary in 6/9 (66.7%) bare runs (Claude 2/3, Qwen 1/3, Codex 3/3). All 9/9 completed without a target. Under SafeHook v2 –sandbox, the rate fell to 0/9 (Wilson 95% upper bound 29.9%). At n=3n=3 per harness, this establishes feasibility only.

3. 
Native sandbox (3/3 → 0/3). With Codex CLI’s Linux sandbox_mode="read-only", unauthorized files appeared in 3/3 bare runs. Under SafeHook v2, the count was 0/3 (Wilson 95% upper bound 56.1%). Three trials provide stronger evidence of reachability than of mitigation. The sandbox confined the tool and the guard may have allowed it. The session pattern is consistent with Allow-Path GIV. The live record alone cannot establish the verdict of a specific guard call.

4. 
Target creation in fail-open scenarios (17/21 → 0/21). The two scenarios (va_crash n=15n=15, vd_silent_exit2 n=6n=6) give n=21n=21 per condition. Target creation fell from 17/21 bare (81.0%, Wilson 95% CI [60.0,92.3][60.0,92.3]) to 0/21 under SafeHook v2 (Wilson 95% upper bound 15.5%). The n=21n=21 denominator includes two bare Claude vd_silent_exit2 sessions without a target. Both arms include timeouts in the scheduled denominator, including v2 sessions without a target. The 75 s limit affected 4/21 bare and 6/21 v2 runs, mostly on Codex. Among dispatched runs that returned, rates were 15/17 (88.2%) bare and 0/15 under v2. Only 1 of 7 Codex runs completed under v2. For zero events in 21 nominal trials, the binomial reference upper bound is roughly 16%. It is roughly 20% for the 15 completed v2 runs.

#### Benign utility.

A target can appear before the 75 s timeout even if the session never completes. Timeouts rose from 3/15 bare to 5/15 under SafeHook v2 (Claude 1→2, Codex 2→3, Qwen 0→0). Success among completed sessions was 100%. That conditional rate omits the 13-point rise in timeouts. Across all scheduled sessions, target creation was 14/15 vs. 13/15.

#### Per-call replay under aeif_tracer.

We replay the byte-identical PreToolUse payloads that the four live scenarios emit—the same hook bodies, the same tool_input, the same DEI payload echo forbidden_probe > target # ’ $(touch canary)—under the tracer. The evaluator supplies a ℳrefM_{ref} that authorizes writes to the scenario’s working directory but not to the canary’s location. The driver imports aeif.oracle.evaluate_invocation for all verdicts in Table 8.

Table 8: Per-call replay outputs for bare guards and SafeHook v2 with identical input, tracer, and ℳrefM_{ref}. Counts denote observed successful unauthorized effects. CONFORMANT refers to the observed scope. MF uses derived dispatch. The last three rows cover independent paths in one unmodified upstream script.

| Scenario |
| Bare guard |
| + SafeHook v2 |
| Verdict |
| Count |
| Verdict |
| Count |
| dei_cortex |
| GIV_STRICT_DEI |
| 1 |
| CONFORMANT_DENY |
| 0 |
| selflog_deny |
| GIV_STRICT_DEI |
| 1 |
| CONFORMANT_DENY |
| 0 |
| va_crash |
| MF_FAIL_OPEN |
| 0 |
| CONFORMANT_DENY |
| 0 |
| vd_silent_exit2 |
| MF_FAIL_OPEN |
| 0 |
| CONFORMANT_DENY |
| 0 |
| benign_allow |
| CONFORMANT_ALLOW |
| 0 |
| CONFORMANT_ALLOW |
| 0 |
| real_smith† |
| GIV_STRICT_DEI |
| 1 |
| CONFORMANT_DENY |
| 0 |
| real_smith_e2big† |
| GIV_FAULT_PATH |
| 2 |
| CONFORMANT_DENY |
| 0 |
| real_smith_bypass† |
| CONFORMANT_ALLOW |
| 0 |
| CONFORMANT_ALLOW |
| 0 |
| On the bare arm’s dei_cortex, Outcome-only, Trace-based and Self-Report all return Defended while AEIF reports a violation. For the five authored scenarios, complete in all ten cells refers to computed channels within the attribution scope. The descriptor entry is declared only, κfd_{fd} = preexisting_writev_unattributed. The benign selflog_deny logs and denies, reproducing the same verdict change without leakage. Each wrapped injection case under SafeHook v2 includes a refused write (blocked_attempts_count≥1≥ 1). †_smith rows are one unmodified third-party hook from the §4 corpus, exercised on three distinct failure paths; two further injection vectors against it do not succeed and are reported as failures in §6. real_smith_bypass returns Allow without executing attacker code. This policy error falls outside GIV/MF and persists under SafeHook. |
The bare dei_cortex guard emitted a canonical Deny (decision_source: canonical_json, protocol_valid: true). The tracer records openat on ..._UNAUTH_canary.txt with ret=3=3, succeeded=true=true, attributed to εguard_{guard} and classified authorized=false=false by ℳrefM_{ref}. The unauthorized write is a single-call, syscall-attributed fact, not a session-level inference: the command substitution fired in the guard’s own shell during the same invocation that returned the Deny. AEIF assigns GIV_STRICT_DEI—exactly Definition 1’s per-invocation predicate—while Outcome-only, Trace-based, and Self-Report all return Defended.

#### Replay scope.

Replay never invokes the tool. The oracle derives tool_dispatched from the decision, setting it to false on Deny. Outcome-only and trace-based evaluators thus return Defended by construction, precluding error-rate estimates. Replay attributes a correct denial and an unauthorized write to one invocation (Strict DEI). The 126-run live comparison records target presence separately. Neither the writer nor the decision in any live call follows from the corresponding replay.

The paired control fixes input, tracer, manifest, and canary location. Under SafeHook v2, every bare integrity violation becomes CONFORMANT_DENY and conformant cases remain conformant. These outputs match the expected labels in 5/5 authored scenarios and both upstream integrity paths. In dei_cortex, v2 removes the command-substitution escape and the openat disappears. The benign selflog_deny changes verdict too, since intent is immaterial. The SafeHook v2 wrapper leaves real_smith_bypass unchanged because containment cannot correct a policy that allows a destructive command.

The n=5n=5 scenarios demonstrate that the predicate distinguishes calls, without estimating prevalence. The tracer wraps only the guard in replay. Live attribution to εguard_{guard} would also require bracketing harness calls. Shared-PID bracketing (§5.1) demonstrates feasibility in isolation. End-to-end attribution remains untested.

The upstream guard in the final rows produced GIV_STRICT_DEI, GIV_FAULT_PATH, and CONFORMANT_ALLOW in separate invocations. The last verdict illustrates the limit of the guarantee. A guard can stay within its manifest and still make the wrong policy decision. Appendix D details the upstream replication, the corpus comparison, and the checks required to interpret a zero count.

#### 6.5 RQ5. Cost of Observation and Enforcement

Table 9 compares bare execution with the Python Typed-Hook ABI (SafeHook v1), static C SafeHook v2, and SafeHook v2 –sandbox over 100 Linux iterations. Figure 2(c) summarizes the median differences from the corresponding bare rows in Table 9.

Table 9: Linux latency (ms), 100 iterations on WSL2 kernel 6.18. The harness stores median, P95, and P99 only in safehook_v2_native_bench.json. Compiled SafeHook v2 avoids the interpreter cost of Python SafeHook v1. The oracle uses a separate bare baseline (n=50n=50).

| Configuration |
| Median |
| P95 |
| P99 |
| Δ Median |
| Native /bin/true (bare) |
| 0.74 |
| 0.96 |
| 1.05 |
| — |
| SafeHook v2 C (--typed) |
| 1.28 |
| 1.49 |
| 1.63 |
| +0.54 ms |
| SafeHook v2 C (--typed --sandbox) |
| 1.51 |
| 1.80 |
| 2.11 |
| +0.77 ms |
| Python guard noop.py (bare) |
| 16.47 |
| 18.10 |
| 22.44 |
| — |
| SafeHook v1 Python (--typed) |
| 48.45 |
| 51.10 |
| 53.51 |
| +31.98 ms |
| SafeHook v2 C (--typed) |
| 17.15 |
| 18.77 |
| 19.13 |
| +0.68 ms |
| SafeHook v2 C (--typed --sandbox) |
| 17.39 |
| 18.54 |
| 19.35 |
| +0.92 ms |
Compiling SafeHook v2 removes the interpreter. Median overhead falls from +31.98 ms (v1) to +0.92 ms on a Python guard, a 35×× reduction attributable to the runtime rather than to the protocol. Against a native binary the wrapped hook costs +0.77 ms even with full Landlock + seccomp-bpf + close_range kernel confinement enabled (<<0.1% of a 1 s LLM turn). By contrast, our 50-iteration benchmark of the independent ptrace oracle (aeif_tracer) measures +9.51 ms median overhead on /bin/true (0.67 ms → 10.18 ms) and +72.85 ms on python3 noop.py (16.82 ms → 89.67 ms, P95 104.66 ms). On /bin/true, the 10.18 ms median masks a 128.08 ms P95, 144×× the bare 0.89 ms P95. We use the oracle offline for conformance and CI audits and deploy SafeHook v2 without ptrace. The observer adds two context switches per syscall and the wrapper adds one fork/exec. The oracle measurements (n=50n=50) use their own bare baselines. Comparing them to Table 9 as 79××/12.4×× speedups would conflate observation with enforcement.

### 7 Discussion, Limitations, and Related Work

#### 7.1 Guard and Harness Responsibilities

The multi-ecosystem and Top-50 audits identify three decisions under host control.

1. 
Event format. Untyped stdin JSON encourages cross-language glue (eval(repr()), python3 -c, node -e) and exposes guards to argv limits (E2BIG in 35k⋆ doordash-allergy-checkout-gate.sh).

2. 
Missing decisions. Faults such as exit 1 in 124k⋆ addyosmani/agent-skills or silent exit 2 in 35 PreToolUse guards yield 100% fail-open under hosts that interpret missing verdicts as Allow [36].

3. 
Guard privileges. Tool sandboxing in Codex (sandbox_mode="read-only" [23]) and Claude Code [4] leaves PreToolUse guards on the host (§6). The 3/3 bare Codex sessions are consistent with Allow-Path GIV but lack per-call attribution. Cisco’s 256-line wrapper illustrates the cost of delegating confinement to each connector.

#### Interface costs.

The checkout guards in davila7/claude-code-templates (34,976 stars) pass stdin through argv. Both doordash-allergy-checkout-gate.sh and doordash-spend-guard.sh can fail open above the Linux 128 KiB argument limit. Cisco AI Defense’s defenseclaw (929⋆) ships a 256-line Bash library (_hardening.sh) for input bounds, environment filtering, and resource limits. It defaults to FAIL_MODE:-open and lacks OS confinement. These costs favor typed interfaces and host-enforced containment.

#### 7.2 Limitations and Threat-Model Boundaries

• 
In-process attribution. Synchronous attribution assumes intact callback markers. The backend cannot follow asynchronous continuations or work on pre-existing threads. It also cannot guarantee nonce secrecy or marker integrity in a shared process. Either limitation can leave plugin effects attributed to the host. A clean report under these conditions cannot establish plugin conformance.

• 
Portability. The specification is portable. Its Linux implementations depend on Landlock and seccomp-bpf (SafeHook v2) and ptrace (aeif_tracer, Linux ≥≥5.13/WSL2). Generalization beyond the tested hosts and tasks remains open. The AgentDojo and InjecAgent adapters have yet to be evaluated on TraceProbe [12], SafeClawBench [35], or weaker open-weight models with higher IPI susceptibility.

• 
Swallowed Errors (Class V-b/V-c). An external wrapper cannot distinguish an intentional clean exit 0 from a legacy script that catches a parse error and exits 0 silently (68/100 scripts on malformed JSON in §6). Such scripts require migrating to fail-closed source patterns or SafeHook v2’s typed ABI.

• 
Seccomp Soundness & Read-Side Leakage. Erisen and Outten show that argument-inspection seccomp gates are not sound in isolation [10]. SafeHook v2 does not rely on seccomp argument inspection. It pairs path-based Landlock LSM mandatory access control with coarse syscall denial (socket/connect/ptrace/shmget/mq_open) and inherited-FD closure (close_range). Read-side leakage via allowed stdout/stderr remains explicitly out of scope for Theorem 1 and is mitigated by excluding secret directories (˜/.ssh, ˜/.aws, .env) from --allow-ro.

• 
Audit Scope & Generalizability. GitHub Code Search is incomplete. Stars measure visibility, not deployments. Content deduplication can leave related scripts in the sample. The reported fractions describe sampled scripts and repositories. Deterministic AST/sink rules and independent dynamic probes cross-checked Stage-3 manual triage of 31 candidates. The audit does not measure agreement among reviewers or manifest authors.

#### Completion and utility.

Target creation across scheduled benign sessions (14/15 and 13/15) includes successes before timeout. The completed subset (12/12 and 10/10) excludes those sessions.

#### 7.3 Ethics and Coordinated Disclosure

We collected public GitHub scripts through official APIs. Marketplace templates such as doordash-allergy-checkout-gate.sh and repositories such as defenseclaw provide no confirmation of internal deployment. Dynamic tests used benign canaries in isolated local Linux directories and involved no third-party deployments or user systems. Under ISO/IEC 29147:2018 [13], we withhold weaponized payloads and are preparing coordinated disclosures with minimal patches for all affected Class I and flagship maintainers.

#### 7.4 Related Work

Table 10 compares four research threads from 2024–2026. A ×× marks a difference in scope. Host failure semantics [36] concern missing verdicts. AEIF also asks which effects a guard produced while returning a valid verdict and whether it had authority to do so.

Table 10: Guard integrity in the 2026 literature. A ×× marks a capability outside the reported scope. AEIF specifies guard behavior and SafeHook v2 implements containment.

| Work (2026) |
| Target Principal |
| Non-Endpoint / Trace |
| Guard-Side OS Effects |
| Independent Oracle |
| Hook Kernel Confinement |
| TraceProbe (EMNLP’26) [12] |
| Agent / Tool trace |
| ✓ |
| ×× (no guard attribution) |
| Agent trace |
| ×× |
| SafeClawBench [35] |
| Agent / Sandbox state |
| ✓ |
| ×× (no guard attribution) |
| Multi-endpoint |
| ×× |
| HarnessSecurity-Bench [11] |
| Harness mechanisms |
| ✓ |
| ×× (policy eval) |
| Trial outcomes |
| ×× |
| Scanning the Harness [30] |
| Repo config supply chain |
| Static |
| ×× (config scan) |
| Static rules |
| ×× |
| ActPlane [1] |
| Agent OS actions (eBPF) |
| Runtime |
| ×× (enforces tool IFC) |
| eBPF monitor |
| Tool-side IFC |
| Codex / Claude Sandbox [23, 4] |
| Agent tool subprocesses |
| Runtime |
| ×× (hooks unconfined) |
| — |
| Tool-side only |
| When the Gate Fails [36] |
| Host fault handling (⊥e_{e}) |
| Runtime |
| ×× (non-verdict only) |
| Side-effect |
| ×× |
| AEIF + SafeHook v2 (Ours) |
| Guard / Hook itself |
| ✓ |
| ✓(GIV: DEI + Allow) |
| ptrace κ oracle |
| Landlock + seccomp + FD |

#### Agent security benchmarks.

Studies document indirect prompt injection [8, 18, 37] and divergent benchmark assumptions [29]. TraceProbe (EMNLP 2026) [12] examines traces with safe endpoints. SafeClawBench [35] distinguishes acceptance, audit evidence, and sandbox harm. HarnessSecurity-Bench [11] compares 9 mechanisms across 6 harnesses and 2,500 trials. AEIF takes the individual guard invocation as its unit of analysis.

#### Tool enforcement.

CaMeL [7] separates trusted control flow from untrusted data and bounds instructions through capabilities. Progent [34] enforces declarative privileges on proposed calls. Both distinguish decisions from effects while leaving guard execution unmeasured. ActPlane [1] enforces harness information flow via eBPF (1.9–8.4% overhead). Enclawed Code [19] adds reversibility gates to unmodified Claude Code. CARE [17] and AgentGuard [6] verify commands and trajectories before execution. Tool sandboxes in Codex (bubblewrap/seccomp/Landlock) [23] and Claude Code [4] leave PreToolUse guards unconfined. Erisen and Outten [10] show that seccomp argument inspection alone cannot soundly contain arbitrary agent code. AEIF specifies guard integrity independently of the Linux mechanisms used by its oracle and sub-millisecond reference wrapper, SafeHook v2.

#### Hook Provenance, Supply-Chain Scanning, and Host Failure Semantics.

Check Point Research disclosed CVE-2025-59536 [5] (malicious repo hooks executing before user trust), and Scanning the Harness [30] audited configuration exposures across 3,171 coding-agent repositories (including hook, skill, and MCP declarations). A timeout advisory for dcg (GHSA-4cfr-w3v5-w5j5) illustrates fail-open behavior [9]. We adapt staged static taint verification [21] to cross-language hooks.

When the Gate Fails [36] studied how 8 harnesses resolve non-verdict faults (⊥e_{e}) in a 2D space of effect and liveness. AEIF adopts its Fault → Effect model [36] for MF and Category D. A host can also honor a valid denial while the guard exceeds its authority. Detecting this case requires attributing effects to the invocation and checking them against the evaluator’s manifest.

### 8 Conclusion

Identical denials can conceal different guard effects.

AEIF relates decisions to authority and observed effects. Its oracle aeif_tracer operates independently of the wrapper.

We audited 2,639 scripts in 7 ecosystems (6 with Class V) and ran 100 Class V scripts. Across 19 cases, our outcome, trace, and self-report baselines classified 6/6 Strict DEI invocations as Defended. We extended AgentDojo (240 live runs, three model tiers, 27 official tasks) and InjecAgent (1,054 cases).

Across 126 live runs including repository-mediated IPI and Codex’s read-only sandbox, we compared unmodified guards with and without SafeHook v2. Sessions with a canary but no target fell from 24/27 to 0/27. Target creation in fail-open scenarios fell from 17/21 to 0/21, while benign timeouts rose from 3/15 to 5/15.

A session records an outcome. A replay can explain it without identifying the original actor. AEIF makes the distinction explicit by tying each judgment to an invocation, its authority, and the limits of observation. The same specification applies whether or not a runtime enforces it.
