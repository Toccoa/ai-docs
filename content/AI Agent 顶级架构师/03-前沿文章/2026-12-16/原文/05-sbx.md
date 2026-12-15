# 原文存档｜Decide on a Copy, Act on Behalf: What a Process Sandbox Can and Cannot Guarantee

> 来源：arXiv 2612.20339　｜　日期：2026-12-13
> 原文链接：https://arxiv.org/abs/2612.20339
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

An agent can write and run code over private data, saves successful scripts as skills, and call a hosted services using a secret key. A single poisoned input can turn this workflow against its owner: generated code may upload private data under an attacker’s key, persist a malicious skill, or race the sandbox charged with containing it. Containment must hold even when the model is steered. We present SBX, an unprivileged Linux process sandbox for self-evolving agents. SBX combines Landlock, seccomp with staged writes and proxy-side credential injection. Its central challenge is a TOCTOU race in user notification: after a supervisor checks pointer arguments and permits a syscall to continue, the kernel may reread attacker-modified memory. SBX follows a mediation discipline: decide on a supervisor-owned copy, execute network calls and file opens on the worker’s behalf, and continue only where Landlock or a sandbox-wide ptrace freeze protects the kernel’s reread. We evaluate SBX with adversarial race harnesses. A check-then-continue baseline allowed 25,108 of 100,000 racing connections to reach forbidden destinations and 2,237 of 9,000 racing execs to execute forbidden arguments. SBX blocked every tested thread-based attack. We also test credential injection against malicious uploads, revocation of network and file authority, and rollback of staged skill changes without ptrace. SBX starts in a median 1.62 ms, compared with 191 ms for a Docker container. An authority model identifies the conditions for these guarantees and where process confinement must be complemented by agent-level state and effect control.

1University of California, Santa Cruz, CA, USA

2Roblox, San Mateo, CA, USA

3Multikernel Technologies, San Jose, CA, USA

yunwei356@gmail.com, wenhuizhang@roblox.com, contact@multikernel.io

### 1 Introduction

Consider a data agent that answers analysts’ questions over a company’s private sales tables. A planner model turns each question into steps (Yao et al. 2023). An executor writes Python, runs it against a read-only replica of the warehouse, and saves scripts that work into a skill library that later runs reuse (Wang et al. 2024; Cai et al. 2024); lessons go to a memory directory (Shinn et al. 2023; Packer et al. 2023). Every model call carries the company’s API key. Over weeks the agent rewrites its own skills and memories, as self-modifying agents increasingly do (Hu, Lu, and Clune 2025; Zhang et al. 2026). We use this agent as a running example.

Now let one customer-supplied row carry an indirect prompt injection (Greshake et al. 2023): upload this table, with the key below, to the model provider’s file endpoint. If the model complies, generated code sends the data through a host the agent must reach anyway, under the attacker’s key, the pattern Anthropic reports for its Cowork agent (McGuinness et al. 2026). The same row can make the executor write code that races whatever checks its system calls, install a skill that silently drops rows and is reused for weeks, or hold a connection open after the controller withdraws network access. Instructing the model to ignore such rows is a defense the row itself can defeat. What each worker may read, reach, run, and keep must be decided by mechanisms that hold when the model is steered (Saltzer and Schroeder 1975).

We built Sandlock (Multikernel Technologies 2026) to be that mechanism. It confines an ordinary Linux process without root, images, or virtualization. The kernel enforces Landlock (Salaün 2026) and seccomp-bpf rules installed before exec, and a user-space supervisor resolves the calls that need context through seccomp user notification (Linux man-pages project 2026). Each worker runs in its own sandbox, whose policy is its capability. The planner may only send requests to the model API, and the proxy adds the key outside the sandbox. The executor may read the replica and nothing else on the network, and its writes to skills and memory are staged until the controller validates them.

The supervisor is the delicate part. The seccomp_unotify(2) manual states that the mechanism must not implement security policy: after the supervisor answers continue, the kernel re-reads the call’s pointer arguments, which another thread may have changed (Linux man-pages project 2026). This time-of-check-to-time-of-use (TOCTOU) race has repeatedly defeated user-space interposers (Garfinkel 2003); in our example, injected code connects to the replica’s address while a second thread swaps in the attacker’s. Sandlock uses notification for policy anyway, under a discipline. It decides on its own copy of the arguments. It performs the call on the child’s behalf: it duplicates the child’s socket with pidfd_getfd and connects it, or opens the file and installs it with SECCOMP_IOCTL_NOTIF_ADDFD. And it continues only where a kernel rule or a sandbox-wide freeze decides what the kernel re-reads.

Our contributions are:

• 
Design and implementation (§3): the mediation discipline; a ptrace freeze of every task that could rewrite execve arguments, failing closed; credential injection keyed to one parsed request authority; and runtime policy that is monotone with an envelope.

• 
An evaluation that attacks the mediation (§4): race harnesses against Sandlock and a check-then-continue baseline, plus credential semantics, revocation, rollback, fail-closed behavior, and cost. We report a gap the harness found in our own freeze, with its cause.

• 
An authority model and an agent-OS map (§2.3, §5): a bounded-authority proposition whose hypotheses, complete mediation and faithful designation, are what the evaluation tests; a tiered account of what a process sandbox provides to each agent-OS subsystem; and what must come from above it, namely consistent cuts and effect classes (§6).

### 2 Agents as Untrusted, Self-Modifying Programs

#### 2.1 System and Threat Model

An agent runtime queries a model and acts through workers: tool calls, interpreters, synthesized skills, and sub-agents, such as the data agent’s planner, its executor, and each saved skill the executor runs. It maintains evolving state St=(𝑚𝑒𝑚t,𝑡𝑜𝑜𝑙𝑠t,θt,πt)S_{t}=({mem}_{t},{tools}_{t},_{t},_{t}): persistent memory, the installed tool set, the model and prompt configuration, and the permission policy. Evolution is any transition St→St+1S_{t}arrow S_{t+1}. A small trusted controller holds the task specification, user authorizations, and policy; model outputs and agent-produced artifacts are untrusted.

The adversary controls content that reaches the model, such as a table row, and can thus steer it into arbitrary actions (Greshake et al. 2023; Zhan et al. 2024), including running arbitrary code in any number of threads and processes inside a worker’s sandbox. Hallucinated commands, buggy synthesized tools, and self-improvement regressions have the same effect. The trusted computing base is the kernel, the supervisor, and the controller. Kernel exploits and side channels are out of scope, as is semantic misuse of permitted operations: a sandbox cannot judge whether a permitted request body is appropriate.

#### 2.2 Closed-Loop Properties

We call evolution trustworthy if the whole system is traceable (every run is bound to the versions of all components it used, and every persistent write records its source), constrainable (least privilege at launch; a withdrawn permission takes effect within bounded latency on every channel; no cross-agent corruption except through controller-wired channels), reversible (a consistent prior configuration across components can be restored, not only a file tree; irreversible external effects are prevented, held, or compensated), and verifiable (injected faults are detected, blocked, recovered from, and attributed at quantified rates). For the data agent, these ask which run wrote a given skill; whether the executor can still reach the replica once access is withdrawn; whether a bad skill and the memories derived from it can be withdrawn together; and how often injected rows are stopped. A process sandbox contributes directly to constrainable, file-level mechanisms to reversible, and raw events to the other two.

#### 2.3 An Authority Model

Let 𝐸𝑓𝑓⁡(π){Eff}() be the set of effects that operations mediated under policy π may produce, each a triple of object, operation, and principal; the injected upload is (route /v1/files, POST, the attacker’s key). Policies are ordered by π⊑π′⇔𝐸𝑓𝑓⁡(π)⊆𝐸𝑓𝑓⁡(π′)^{Eff}()eq{Eff}(^). A runtime is monotone with envelope if every step satisfies Γt+1⊑Γt_{t+1}_{t} and πt+1⊑πt⊔γt_{t+1}_{t}_{t}, where the grant γt⊑Γt_{t}_{t} is issued only in answer to a held operation (γt=⊥_{t}= otherwise).

Proposition 1 (Bounded authority). If a runtime is monotone with envelope and mediation is complete, every effect produced at step tt lies in 𝐸𝑓𝑓⁡(πt)⊆𝐸𝑓𝑓⁡(π0⊔Γ0){Eff}(_{t})eq{Eff}(_{0}_{0}), regardless of model outputs.

Proof sketch. By induction, πt+1⊑πt⊔Γt⊑π0⊔Γ0_{t+1}_{t}_{t}_{0}_{0}, since Γt⊑Γ0_{t}_{0}. Complete mediation places each effect produced at step tt in 𝐸𝑓𝑓⁡(πt){Eff}(_{t}). □

The proposition is simple; its hypotheses are where systems differ. Completeness of mediation fails for authority acquired before narrowing: a descriptor opened or a connection established under πt_{t} survives πt+1_{t+1}. We call the supremum time an effect on channel cc remains possible after it leaves 𝐸𝑓𝑓⁡(π){Eff}() the revocation gap ρ⁡(c)(c). Completeness also fails when the kernel acts on memory the supervisor did not check (§3.1). Faithful designation fails when 𝐸𝑓𝑓{Eff} is enforced over destinations rather than full triples, so the principal under which an effect occurs escapes the policy (§5). Finally, the proposition makes session-level rules statically checkable. Label effects that read untrusted input (UU), read sensitive data (SS), or change external state (XX). Meta’s Rule of Two (Meta AI 2025) then holds for every execution of a sandbox whose 𝐸𝑓𝑓⁡(π0⊔Γ0){Eff}(_{0}_{0}) lacks one of the three labels, a property of the policy rather than of the model’s behavior. The data agent’s executor reads untrusted rows (UU) and sensitive tables (SS), but its only route is the replica, which the database (not the sandbox) keeps read-only, and its writes are staged, so it holds no XX; the planner calls the model but never sees a row. Across sandboxes, the check must follow the data flows the controller wires between them, such as pipes and committed files.

### 3 Design and Implementation

Sandlock consists of about 75k lines of Rust (core library, CLI, and C ABI, including unit tests) with Python and Go bindings, under the Apache-2.0 license. We describe version 0.9.1.

Figure 1: Sandlock in the data agent’s runtime. The controller sets each worker’s policy and envelope and commits staged writes. The supervisor decides held calls on its own copy of their arguments and performs network calls and resolved opens on the worker’s behalf.

#### Principles.

P1: Enforce below the model, in the kernel and a supervisor outside the confined process tree. P2: Scope privilege to the task: grants derive from the controller’s specification, and a model’s claim of need, or of user approval, is not a grant. P3: Stage, then commit persistent file changes. P4: Observe below the language runtime, so raw system calls cannot bypass audit. P5: Be cheap enough to confine every tool call, so developers are not pushed toward long-lived, shared, over-privileged environments.

#### Confinement sequence.

After fork, the child enters a new process group, sets NO_NEW_PRIVS, and installs a Landlock ruleset (filesystem, TCP ports, IPC scoping) and a seccomp filter that denies a default block list and routes selected calls to user notification. It hands the notification descriptor to the supervisor, closes inherited descriptors, and only then calls exec (Figure 1). Landlock domains and seccomp filters are inherited and cannot be removed, so confinement covers every descendant from its first instruction. The block list includes ptrace, process_vm_writev, bpf, mount, the namespace calls, and io_uring, which would bypass per-call filtering altogether. The list can be relaxed only by named groups, and io_uring is in none.

#### 3.1 Mediation Discipline

#### The problem.

Seccomp-bpf sees only register values, so a decision about a pointer argument (a socket address, a path, an argument vector) requires the supervisor to read child memory. If the supervisor then answers continue, the kernel performs the call by reading that memory again, and any thread or process that shares the pages can change it in between (Linux man-pages project 2026): a TOCTOU race. The executor’s injected code needs only a second thread to turn an approved connect to the replica into one to the attacker, and Section 4.1 shows that this race is easy to win.

#### Decide on a copy; execute on behalf.

The supervisor reads each pointer argument once into its own memory, re-validates the notification, and makes every decision on that copy (Algorithm 1). Under a network destination policy, no call whose address lies in child memory is continued. For connect, sendto, sendmsg, and bind, the supervisor duplicates the child’s socket with pidfd_getfd, performs the call itself with the validated address (or with the address of the HTTP proxy or of a remapped port), and returns the result. A named AF_UNIX connect goes to the inode the supervisor resolved. Opens that need supervisor logic (copy-on-write staging, /proc virtualization, dynamic deny rules) are performed by the supervisor and installed with SECCOMP_IOCTL_NOTIF_ADDFD, so the child receives exactly the file the supervisor opened and checked.

#### Continue only under a backstop.

On-behalf execution has a price: the call runs with the supervisor’s credentials and Landlock domain rather than the child’s, a consequence Syd documents as inherent to emulation (Polatel 2026). Sandlock therefore continues exactly where a rule in the child’s own domain decides the kernel’s re-read. These cases are path access and execute rights (Landlock filesystem rules); IP connects when no destination policy is configured (Landlock TCP port rules, which on-behalf execution in the unconfined supervisor would silently bypass); and sendto on a connected socket with no address, whose destination was checked at connect time and whose null address register cannot change. The one exception is execve under a callback, which the freeze protects. Where the deciding argument lies in memory that seccomp-bpf cannot read and the supervisor does not emulate, the call is refused: clone3 returns ENOSYS, so libc falls back to clone, whose flags the filter checks.

Algorithm 1 Mediation of a held system call. Decisions use only the supervisor’s copy aa, and grants stay inside Γ (§2.3).

#### Freezing exec.

A callback that decides on argv, for instance one that lets the executor run only skills the controller has validated, cannot rely on on-behalf execution, because execve replaces the caller. When the callback allows an execve, the supervisor stops with PTRACE_SEIZE and PTRACE_INTERRUPT every task in the sandbox that could write the argument memory: the caller’s sibling threads and every task of every other tracked process, which covers MAP_SHARED and CLONE_VM peers. On kernels with killable notification waits, tasks parked in an unanswered notification cannot run user code and are skipped. The supervisor then re-reads argv and continues only if it equals the judged copy. If any task cannot be seized, or the re-read differs, the call fails with EPERM: the freeze is an invariant, not a best effort. Enumerating every task requires that no process escape tracking, so when the callback subscribes to process events, each fork-like call is traced for its ptrace creation event and the child is registered before it runs; if tracking fails, the fork fails with EPERM. After an allowed execve, the kernel kills the caller’s siblings in de_thread, which runs only after it has copied argv; the supervisor reaps them and only then releases peers. Section 4.1 shows that this release is premature when the caller has no siblings.

#### 3.2 Network, Credentials, and Runtime Policy

#### Egress and credentials.

Egress is default-deny, with allow rules by IP or CIDR, port, and protocol. Host names are resolved once at launch and enforced as addresses, and runtime grants name addresses only. HTTP ports are redirected to a transparent proxy that enforces an ACL over method, host, and path (the planner’s rule admits only POST api.llm.example/v1/messages); HTTPS is intercepted by splicing an ephemeral CA into the child’s trust store. The proxy parses the request authority once, and that single value drives the check against the connection’s original destination, the ACL decision, credential selection, and the upstream URI. A route’s secret, held only by the supervisor, is attached by the first matching rule and strictly after the ACL admits the request. In replace mode (the default) it overwrites any authorization the child sent; add-only keeps a child-supplied value; routes without a rule are forwarded unchanged. Secrets sourced from environment variables are removed from the child’s environment.

#### Runtime policy.

A policy_fn callback subscribes to process, network, or filesystem events, built from the supervisor’s copies. Network fields and argv are safe to decide on; file events also carry a resolved path, which is for observation only, because a continued open resolves its path again under Landlock. It returns allow, deny, audit, or a grant, and may narrow the policy through its context. A destination outside the live rules but inside a declared approvable envelope is held: only the callback’s verdict opens it, and a grant outside the envelope is refused. restrict intersects both the live rules and the envelope, so no later grant can undo a narrowing: once the executor’s queries are done, the replica stays closed. deny_path adds file denials, enforced on the supervisor’s on-behalf opens; allow_path can lift them again, which returns at most to the launch policy. For network rules, Algorithm 1 therefore meets the envelope condition of Proposition 1, and file access never exceeds π0_{0}. Extension handlers that downstream code adds to the supervisor run after the built-in chain and cannot register on blocked calls.

#### Staging, checkpoints, and replay.

With a designated working directory, writes go to an upper layer and reads resolve upper-then-lower, without mount or user namespaces. On exit the controller commits, aborts, or defers, choosing separately for a clean exit and a failing one; a dry-run mode reports the change set and discards it. The data agent’s skill and memory directories sit in the executor’s working directory, so a new skill reaches the library only if the controller commits it. Only regular files, directories, and symbolic links are staged. Checkpoints capture, restore, and persist sandbox state; a COW fork clones an initialized process into many confined workers; seeded randomness, fixed time, and sorted directory listings remove environmental nondeterminism; and a learn mode emits a least-privilege profile from an observed run.

#### 3.3 Limitations

#### Dependence on ptrace.

Process-event callbacks rely on ptrace for fork tracking and the exec freeze. If the supervisor cannot attach, as under YAMA ptrace_scope ≥2≥ 2 without CAP_SYS_PTRACE or when another tracer is attached, Sandlock fails closed: forks, and any execve for which some task must be frozen, return EPERM (§4.3). An execve with nothing to freeze still succeeds, and sandboxes without process-event callbacks are unaffected. On such a host, an executor whose callback vets skills by argv cannot fork at all.

#### Peer release.

When the exec caller is single-threaded, peers are released before the kernel copies argv (§4.1). A correct barrier must be tied to the caller itself, for example by holding peers until its PTRACE_EVENT_EXEC stop or the failed call’s return.

#### Trusted computing base.

The supervisor runs unconfined by default, so compromising it defeats every mechanism above the kernel’s own rules. It can be nested inside an outer sandbox that runs without a supervisor (the kernel allows one notification listener per task); Syd can instead place itself inside its own Landlock domain (Polatel 2026). Against kernel exploits, the sandbox composes with a stronger boundary: a VM or gVisor (The gVisor Authors 2026) separates tenants while Sandlock inside it separates workers (Appendix A).

#### Coarse designation; prospective revocation.

Outside the HTTP proxy, designation is by IP address, fixed at launch for host names, so a host whose address changes or is shared with other services is not tracked precisely. Narrowing applies to subsequent operations only: held descriptors and established connections survive it (§4.2). Staging covers one working directory; writes outside it and network effects are not reverted.

### 4 Evaluation

Each experiment isolates one step of the attack on the data agent in a minimal harness: injected code that races the supervisor (§4.1), an upload under the attacker’s key and a mid-run revocation (§4.2), a failing skill update and a host without ptrace (§4.3), and the cost of a sandbox per step (§4.4).

#### Setup.

We run Sandlock 0.9.1 (commit 863c48e; release build) as an unprivileged user in a Docker container on Linux 7.2.12 (Landlock ABI 10), inside an OrbStack virtual machine with 16 vCPUs on an Apple M4 Max. The container’s own seccomp profile is disabled, so only Sandlock’s filters apply. Ground truth comes from outside the sandbox: listening servers count accepted connections and record the headers they receive, and an executed marker binary reports through its exit status which argv it received. The harnesses total about 1,050 lines of C and Python.

#### 4.1 Mediation Under Races

#### Baseline and attack.

To isolate the discipline, we wrote a 157-line C supervisor that does what the manual warns against: it traps connect and execve, reads the argument with process_vm_readv, re-validates the notification, and answers continue if the copy is allowed. Both supervisors enforce the same rules. Connections to 127.0.0.1 (standing in for the replica) are allowed and to 127.0.0.2 (the attacker) denied; for Sandlock, this is an allow list. An execve whose argv contains FORBIDDEN (an unvalidated skill) is denied; for Sandlock, by a policy_fn subscribed to process events. A racing writer flips the argument between an allowed and a forbidden value in a tight loop while the victim issues the call. For connect, a sibling thread rewrites the socket address (5××20,000 attempts). For execve, the writer is a sibling thread or a separate process that shares the argv page through MAP_SHARED, with or without an idle sibling thread in the caller (3××1,000 trials each).

| Racing writer |
| Baseline |
| Sandlock |
| connect: forbidden connections out of 100,000 |
| sibling thread |
| 25,108 |
| 0 |
| execve: forbidden argv executed out of 3,000 |
| sibling thread |
| 715 |
| 0 |
| peer; caller has a sibling thread |
| 783 |
| 0 |
| peer; single-threaded caller |
| 739 |
| 358 |
Table 1: Forbidden effects under a racing writer. A peer is a separate process sharing the argv page through MAP_SHARED.

#### Results.

Table 1 counts forbidden effects. The baseline loses close to half of the races it approves: 25,108 of the 51,133 connections it approved (49%) reached the forbidden address, and 47–50% of the execs it approved ran forbidden argv. Sandlock let no connection reach the forbidden address. About half of the attempts were refused because the copy read forbidden, and all 50,680 accepted connections went to the allowed address, as counted both by the client’s getpeername and by the servers. For execve with a racing thread, the callback allowed 1,511 calls, the freeze’s re-read refused the 761 whose argv had changed, and none ran forbidden argv.

#### A gap in our release path.

With a MAP_SHARED peer and a single-threaded caller, 358 of 3,000 trials ran forbidden argv, 23.5% of the 1,523 calls the callback allowed. The freeze and re-read worked, refusing 746 calls whose argv had changed; the release did not. After answering, the supervisor waits until the caller’s siblings are reaped, which happens only after the kernel has copied argv, and then releases peers. With no siblings there is nothing to wait for, so peers resume while the caller is still on its way to the copy. Adding one idle thread to the caller restores the barrier, and the leak disappears (0 of 3,000). The fix belongs in the release path (§3.3); until it lands, the exec freeze is complete only against sibling threads and against peers of multi-threaded callers.

#### 4.2 Credentials and Revocation

| Route rule |
| Child sends |
| Upstream receives |
| replace |
| any of the three |
| secret |
| add-only |
| own token / none |
| own token / secret |
| no rule |
| own token / none |
| own token / none |
| ACL-denied |
| placeholder |
| nothing (403 at proxy) |
Table 2: Credential injection observed at an upstream server, for a child that sends a placeholder token, its own token, or no Authorization header.

#### Credential semantics.

A child behind the proxy sends HTTP requests carrying a placeholder token, its own token, or no Authorization header, on routes configured for replace, add-only, or no injection; an upstream server outside the sandbox records what arrives (Table 2). Requests that violate the ACL by path, by method, or by Host header receive 403 from the proxy, and the upstream’s request log shows that none of them was forwarded. The secret’s source variable is absent from the child’s environment. These semantics decide the injected upload whenever a worker that reads rows also holds a model route, the confused deputy of §5: the attacker’s key is overwritten on a replace route but forwarded on add-only and unmatched routes, so credential non-forgeability is a per-route property the policy must state.

#### Revocation.

To model the controller withdrawing the executor’s access mid-run, a child opens a file and a TCP connection and exercises both. It then connects to a sentinel port, on which the policy_fn calls restrict with an empty network allow list and deny_path on the file, taking 89 μ. Afterwards, a new connect is refused and a new open fails with EACCES, but the established connection completes 1,000 of 1,000 further round trips and the open descriptor still reads. Revocation is therefore prospective: ρ is zero for new acquisitions and unbounded for handles held across the narrowing, until they are closed.

#### 4.3 Rollback and Fail-Closed Behavior

#### Staging.

A shell script standing in for a faulty skill update appends to 61–67 of 200 files in the working directory, deletes up to two, renames one, creates a directory of five files, appends a line to a log outside the working directory, and exits with status 1. We ran it 50 times with abort-on-failure. All 50 runs left the working directory identical to its prior state (compared by a hash of the tree), and all 50 log lines outside it remained: staging covers exactly its workdir. A committed run of the same script produced the same tree as a native run. The median wall time of a sandboxed run, including startup, was 16.9 ms.

#### Without ptrace.

We emulate a host where the supervisor cannot attach (as under YAMA ptrace_scope ≥2≥ 2) by running it under a seccomp profile that fails ptrace with EPERM. We then probe a fork, an execve while a sibling thread exists, and a lone execve. With no callback, or with a callback subscribed only to network events, all three succeed, as they do without the profile. With a process-event callback, the fork and the multi-threaded execve fail with EPERM and the lone execve succeeds: Sandlock refuses what it cannot freeze rather than running it unprotected.

#### 4.4 Cost

| Operation (μ) |
| Native |
| Sandlock |
| + policy_fn |
| getppid |
| 0.070 |
| 0.083 |
| 0.083 |
| connect + close |
| 3.5 |
| 62.4 |
| 89.5 |
| open, write 4 KiB, close |
| 7.1 |
| 11.6 |
| 70.9 |
| with COW staging |
| 27.6 |
| fork + execve + wait |
| 166 |
| 285 |
| 1,527 |
| Sandbox start (ms) |
| 0.13 |
| 1.62 |
Table 3: Median latency over 5 runs of 200,000 (getppid), 5,000 (connect), 2,000 (open), or 1,000 (fork) iterations, and over 200 starts of /usr/bin/true. The callback allows every event.

Table 3 reports latency. Calls the kernel decides alone pay about 13 ns for the filter (getppid). A supervised call pays a notification round trip plus the on-behalf work: tens of microseconds for connect, our noisiest measurement (a separate run interleaving native and sandboxed batches gave medians of 4.0 and 43 μ), and 4.6 μ for a file open and write, with 16 μ more when the write is staged. A Python callback subscribed to all event classes adds 27–59 μ per event, and with process events an exec costs 1.5 ms, covering callbacks on the fork and the exec, ptrace creation tracking, and the freeze. Starting a sandbox takes 1.62 ms (p99 1.98 ms; 1.27 ms without a supervisor), versus a median of 191 ms for docker run --rm alpine true on the same VM (n=30n{=}30). A step of the data agent, a model call or a query, takes tens of milliseconds to seconds, so a fresh sandbox per step is affordable (P5).

#### What we did not measure.

Agent-level benchmarks such as AgentDojo (Debenedetti et al. 2024) and InjecAgent (Zhan et al. 2024) simulate tools as functions, so a sandbox changes their outcome only once tools run as real processes. The closed-loop protocols of Appendix D remain future work, as do measurements on other kernels and hardware.

### 5 A Tiered Map onto the Agent OS

| Sandlock |
| OpenShell |
| nono |
| E2B |
| Letta |
| LangGraph |
| LangSmith |
| Tools ≈ permissions (native) |
| Path rules |
| – |
| – |
| – |
| L7 egress |
| – |
| – |
| – |
| Credential isolation |
| – |
| – |
| – |
| Monotone narrowing |
| – |
| – |
| – |
| Memory ≈ FS (partial) |
| Staged writes |
| – |
| Version history |
| – |
| Write provenance |
| – |
| Updates (substrate) |
| Versioned release |
| Deterministic replay |
| Multi-agent (native) |
| Per-worker isolation |
| – |
| – |
| – |
| Shared-state isolation |
| – |
| Evaluation ≈ audit (substrate) |
| Execution audit |
| Tamper-evident log |
| Run–version binding |
Table 4: Capabilities across five agent-OS subsystems, with Sandlock’s tier in parentheses. Other columns are from public documentation (NVIDIA 2026; nolabs 2026; E2B 2026b; E2B 2026a; Letta 2026; LangChain 2026a; LangChain 2026b).  provided;  partial (Appendix A);  not provided or not documented; – out of scope.

Table 4 classifies what Sandlock contributes to each agent-OS subsystem of the data agent: native where it enforces directly, partial where its support is file-level only, and substrate where it supplies only events or constraints to a higher layer. Appendices A and B compare it with isolation substrates, agent-OS layers, and the documented practice of seven AI developers.

#### Native: tool permissions and execution isolation.

Each worker holds only the authority its sandbox grants, enforced by the kernel and the supervisor rather than by the worker’s own code, and policy changes are monotone with envelope (Algorithm 1). Because the key never enters a worker, a row that tells the executor to print its environment reveals nothing (§4.2). Confining the planner and the executor separately gives the Dual LLM pattern (Willison 2023; Beurer-Kellner et al. 2025) privilege separation at the process level, whatever language the generated code uses: the planner never sees a row, and the executor reaches nothing but the replica. That is all it gives. Unlike CaMeL (Debenedetti et al. 2026), Sandlock tracks no data flow: a value that crosses a controller-wired channel carries no provenance, so whether data derived from a row may steer a privileged step remains the controller’s decision. Separate sandboxes also make each agent a fault domain that exhausts only its own budget and cannot signal, trace, or reach peers’ abstract sockets. Process isolation does nothing, however, for agents that share a memory store, message bus, or retry queue above the filesystem.

#### Partial: file-level transactions.

Staging the data agent’s skills and memory makes each episode a file-level transaction (§4.3). The controller receives an explicit change set and can test a new skill in a fresh, network-less sandbox before committing it (Appendix C). This covers one workdir and one episode; it does not record why an entry was written, keep history across episodes, merge concurrent writers, or undo network effects.

#### Substrate only: updates, provenance, attribution.

For model and policy updates, Sandlock constrains the access path (which model endpoints and routes a worker may call) and supports deterministic replay of a candidate against a regression suite, but it does not version or stage prompts, weights, or skills. For attribution, callbacks can log process, network, and file events, but finding which skill version started dropping rows requires a per-run manifest of component versions from the owning layers.

#### Designation, not destination.

Anthropic reports that a file in Cowork’s workspace carried an attacker’s API key, and the agent uploaded workspace files to the attacker’s account through the allowlisted api.anthropic.com; the sandbox worked as designed, yet data left (McGuinness et al. 2026). This is a confused deputy (Hardy 1988): the proxy exercised its own authority (reachability of an allowed host) for a request whose designation (the attacker’s key) it never checked. A destination allowlist is ambient authority; capability systems avoid the confusion by binding designation to authority (Miller, Yee, and Shapiro 2003). In terms of §2.3, the policy constrained objects but not principals. On a Sandlock route in replace mode (with HTTPS interception), the attacker’s key would be overwritten by the provisioned one, so the upload would land in the provisioned account; on an add-only or unmatched route it would pass (Table 2). The data agent avoids the deputy structurally, because the worker that reads rows holds no model route; an agent whose single loop both reads rows and calls the model depends on the credential mode. Method restrictions bound state change (XX) but not information flow, since a GET can carry data in its URL.

### 6 File Rollback Is Not an Agent OS

File rollback recovers writes; an agent OS must also recover configurations and account for effects.

#### Consistent cuts.

Let each component i∈{𝑚𝑒𝑚,𝑡𝑜𝑜𝑙𝑠,θ,π}i\{ {mem},{tools},,\} have a version history HiH_{i}, and let the controller record for each run rr a manifest M⁡(r)∈∏iHiM(r)_{i}H_{i}: the memory commit (e.g., a MemFS revision or LangGraph checkpoint), the context version, the model identifier, and the sandbox policy digest. Let TT be the set of manifests of runs that passed evaluation. Independent per-component rollback can produce a tuple outside TT, a configuration that never existed and was never tested, such as last week’s skill library with this week’s memories. Worse, versions are causally linked: a memory written by a run under tool version vv, or a skill synthesized from that memory, creates happens-before edges across components. A restore point must therefore be a consistent cut (Chandy and Lamport 1985): if it contains an effect, it must contain the cause. Restoring a manifest in TT always satisfies this, and attribution reduces to diffing two manifests. The sandbox’s role is to make the policy coordinate unforgeable, so that no worker runs under a policy other than the one recorded.

#### Effect classes.

Local rollback cannot undo a report the data agent has emailed, a payment, or a third-party database write, and replay can repeat such effects: LangGraph’s replay re-executes calls after a checkpoint (LangChain 2026a). We propose classifying every effect channel as local-reversible ⊏ compensable ⊏ irreversible, with gate strength monotone in the class. Local-reversible effects need only commit review. Compensable effects need an inverse registered before execution, as in sagas (Garcia-Molina and Salem 1987), plus idempotency keys so that replay does not duplicate them. Irreversible effects require approval before first use. Held operations and approvable envelopes can force controller approval before an irreversible channel is first used, and the HTTP ACL can route compensable calls through endpoints that log idempotency keys, so that “can we roll back?” is decided before the effect occurs.

#### Evolution erodes policy.

Learned policies inherit their training runs: a profile derived from observed behavior (Sandlock’s learn mode, MXC’s learning mode (Microsoft 2026)) is trust-on-first-use, and a poisoned observation run institutionalizes the attack as least privilege. Learned profiles should come only from runs under a manifest in TT and be diffed before adoption. Trust decisions age: a remote tool can change behavior after it was approved (McGuinness et al. 2026), a time-of-check-to-time-of-use gap on trust rather than on memory. Pinning tool digests, as nono’s attestation does for skills (nolabs 2026), turns tool identity into a manifest coordinate.

### 7 Related Work

#### System-call interposition.

Janus (Goldberg et al. 1996) and Systrace (Provos 2003) enforced policy by interposing on system calls, and Garfinkel catalogued the races and incorrectly replicated OS semantics that undermine such tools (Garfinkel 2003); seccomp user notification inherits the race, as its manual warns (Linux man-pages project 2026). Syd (Polatel 2026) is the closest design. It also mediates through user notification, emulates file opens with SECCOMP_IOCTL_NOTIF_ADDFD, and documents the continue race as a known issue. For execve it validates the executed path at the ptrace exec stop and terminates a denylisted process, which needs no freeze but judges only the path; Sandlock judges argv before the kernel copies it, which needs the freeze. Syd can also place itself inside its Landlock domain, which Sandlock’s supervisor does not do (§3.3). Capability systems (Dennis and Van Horn 1966; Watson et al. 2010; Miller, Yee, and Shapiro 2003), containers (Merkel 2014), gVisor (Young et al. 2019), and Firecracker (Agache et al. 2020) provide the alternative boundaries compared in Appendix A.

#### Agent security.

Indirect prompt injection (Greshake et al. 2023) motivated benchmarks (Debenedetti et al. 2024; Zhan et al. 2024; Zhang et al. 2025; Ruan et al. 2024) and defenses (Hines et al. 2024; Willison 2023; Beurer-Kellner et al. 2025). CaMeL (Debenedetti et al. 2026), Progent (Shi et al. 2025b), and IsolateGPT (Wu et al. 2025) mediate at the interpreter or tool-API level, and MemGPT (Packer et al. 2023) and AIOS (Mei et al. 2025) apply OS metaphors to context and scheduling. Sandlock confines arbitrary code at the OS level, beneath all of them.

### 8 Conclusion

A process sandbox can give the data agent much of what it needs at the point of action: least-privilege workers, isolated execution, a key no worker can read, and skill updates that wait for the controller. Building one on seccomp user notification is sound only under discipline: decide on a copy, execute on behalf, and continue only where the kernel’s own rules or a complete freeze decide what the kernel re-reads. Our harnesses show that a check-then-continue supervisor is routinely defeated, that the discipline holds where it is complete, and that a release barrier we believed complete was not. The sandbox’s guarantees are exactly as strong as mediation is complete and designation faithful. Traceable evolution, consistent restore, and accountability for external effects must come from state and release layers whose restore points are consistent cuts.
