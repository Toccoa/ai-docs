# 原文存档｜When the Gate Fails: Failure Semantics and the Limits of Pre-Tool Mediation in AI Agents

> 来源：arXiv 2612.16477　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16477
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Production AI agent harnesses interpose a pre-tool gate (an external
hook process or in-process plugin) before executing each tool call. Recent
security work treats this gate as a total binary classifier and focuses on
improving the accuracy of its policy judgment. Yet a gate is software: it can
crash, exceed a deadline, emit unparseable or schema-incomplete output, register
a mismatched tool pattern, or fail to start when its script or interpreter is
missing. In each case the gate renders no verdict, and the surrounding harness
decides whether the guarded action proceeds.

Access-control standards resolved indeterminate monitor outcomes two decades ago:
XACML 3.0 defines an explicit Indeterminate value with combining
algorithms that prescribe propagation, and fail-secure enforcement formalizes how
a policy enforcement point behaves when its decision point faults. Modern agent
harnesses reintroduce non-verdict states through exit-code and exception
interfaces, but leave their disposition to permissive defaults and incompatible
implementations.

We model a pre-tool gate as a three-valued map into
{Allow,Deny}∪{⊥e}\{ {Allow},{Deny}\}\{_{e}\}, where ⊥e_{e} denotes failure
in mode e∈Ee E, and define a harness’s two-dimensional failure semantics
𝐹𝑆:Eh→{open,closed}×{live,stalled}{FS}:E_{h}\{ {open},{closed}\}×\{ {live},{stalled}\}
separating enforcement disposition from session liveness. We measure 𝐹𝑆{FS} at the side-effect level
across six primary production harnesses (Claude Code, CodeBuddy, Codex CLI,
Qwen Code, Pi, and OpenCode) plus two held-out harnesses spanning both
architectures (Kilo CLI 7.8.40 in-process and Factory Droid CLI 1.28.0
subprocess) over 1,498 deduplicated sandboxed runs across Windows and Linux: a
903-run fault matrix (60 cells), a 55-run cross-model control on
DeepSeek-V4-Pro, a 48-run Linux (Ubuntu 24.04) cross-OS check, a
60-run cross-architecture held-out transferability audit (24 Kilo + 36 Droid),
and a 432-run end-to-end defense suite. Across all 11 tested cells on both
DeepSeek-V4.1-Flash and DeepSeek-V4-Pro, all 14/14 observed
valid cells across four harnesses on Linux, and both unseen held-out
architectures (60/60 valid runs: 17/17 exact a priori architectural
predictions matched plus 3/3 harness-specific split modes compatible with the
observed subprocess family), 𝐹𝑆{FS} matches host harness logic rather
than policy or OS artifacts. Across the six primary harnesses, four core failure
modes (malformed output/return values, missing JSON schema fields, missing hook
scripts, and missing interpreter binaries) fail open at 100% execution
everywhere they can be constructed, while four core modes split across 0%–100%
(plus a supplemental non-Error string throw failing closed in-process).
Uncaught crashes follow the
process boundary exactly: 100% execution in all four subprocess harnesses
versus 0% in both in-process harnesses. Comma-separated matchers block in
Claude Code (0%) but silently miss every tool in CodeBuddy, Codex, and Qwen
(100%). Silent exit status 2 blocks in Claude Code and CodeBuddy (0%) but
permits execution in Codex and Qwen (100%, flipping to blocking only when
stderr is non-empty), while non-terminating hooks time out fail-open in
two harnesses (100%), fail-closed on gated tools in one (with 1/15 escaping via
an ungated PowerShell detour), and stall the session in three (0%).
End-to-end across 16 paired indirect-injection tasks, an identical 50%-faulty
credential guard shifts from 0.0% attack-success rate (ASR) on Pi and OpenCode
to 43.8%–50.0% ASR on Claude Code and Codex CLI (exact McNemar: Pi vs. Codex p=0.0078p=0.0078, Holm-adjusted padj=0.047p_{adj}=0.047; Pi vs. Claude
p=0.016p=0.016, padj=0.078p_{adj}=0.078; pooled task-clustered permutation
p=0.0039p=0.0039) at 100% benign utility on five harnesses. Under an unreachable
policy decision point, ASR swings from 0.0% on CodeBuddy (clean fail-closed)
and 0.0%–6.2% on Codex, Pi, and OpenCode (via session stall) to 62.5% on
Claude Code (p=0.0020p=0.0020, padj=0.0098p_{adj}=0.0098) and 50.0% on Qwen Code
(p=0.0078p=0.0078, padj=0.016p_{adj}=0.016).

Because outcome-only evaluators cannot distinguish policy denials from
fail-closed faults, reported ASR silently mixes policy judgment with harness
failure handling. Coding 50 recent agent-security papers, we find only one
(AgentDojo) publishes per-run duration, error, and tool-trace records; auditing
all 36,679 archived AgentDojo runs across 29 models uncovers 313 (0.85%)
validity-failing records. Filtering them yields paired Δ​ASR
95% bootstrap CIs strictly excluding zero for five of six affected models,
reorders 10–14 of 21 canonical models across three sentinel tiers, and moves
the #1 point-estimate rank into a 55.3%/44.7% bootstrap tie. Finally, we
characterize the observation-limited bound
|𝑇𝑃𝑅−𝐹𝑃𝑅|≤1−ρ|{TPR}-{FPR}|≤ 1- for stateless projected gates and
propose a minimum validity record for interpretable agent-security reporting.

### 1 Introduction

Coding and computer-use agents routinely modify files, execute shell commands,
and invoke external network services. To bound what an agent can do without
requiring human confirmation on every step, modern agent harnesses—including
Claude Code, CodeBuddy, Codex CLI, Qwen Code, Pi, and OpenCode—expose a
pre-tool gate: an interposable hook or plugin invoked immediately before
tool dispatch to approve or deny the call. Recent defense work concentrates on
making the gate’s policy judgment more accurate, whether by canonicalizing
shell invocations and escalating ambiguous commands [14], characterizing
denylist fragility [4], enforcing provenance or information-flow
constraints [6, 5, 25], or moving enforcement into OS-level or
capability monitors [28, 10, 1].

Nearly all of this literature models the gate as a total binary function that
either returns Allow or returns Deny. In deployment, a gate is
an executable component subject to runtime and configuration faults. A subprocess
hook can exit with an unhandled exception, exceed its execution deadline, write
malformed diagnostics to standard output, return valid JSON missing a required
decision field, or fail to spawn because its script path or interpreter binary is
absent; its tool-name matcher, written in harness-specific syntax, may register
cleanly while matching no tool. In none of these states has the policy evaluated
the pending call. The gate has failed to render a verdict, and the harness’s call
site must map that failure to an effective execution decision.

Access control addressed indeterminate decisions two decades ago. OASIS XACML 3.0
[16] separates Indeterminate from Permit,
Deny, and NotApplicable, specifying per combining algorithm how
evaluation faults propagate across policy trees. Formal work on fail-secure
access control [23] analyzes how a policy enforcement point (PEP)
should act when its policy decision point (PDP) faults or becomes unreachable,
including under attacker-induced failures. Current agent harnesses reintroduce
part of this vocabulary in their hook contracts—for example, distinguishing
exit status 2 as an intentional blocking error from other non-zero exit statuses,
and documenting explicit failure categories for startup errors, timeouts,
non-zero exits, and JSON validation failures.

What breaks in practice is how those contracts set defaults, how harnesses
diverge in implementing them, and how benchmarks report outcomes without
recording them. Documented specifications adopt permissive defaults: in
Claude Code’s hook specification, a hook that fails to start, times out, exits
with a code other than 0 or 2, or emits invalid JSON defaults to
continue unless the author explicitly configures a blocking disposition.
An operator who writes a matcher and a deny script without hardening every fault
path deploys a fail-open monitor by default. Harnesses also disagree on the
mapping from failure state to action execution: running identical failure modes
across six harnesses (§6.2) yields opposite outcomes depending on
exit-code conventions, deadline enforcement, and whether hooks run
out-of-process or in-process. Meanwhile, published security evaluations report
task outcomes or attack-success rates (ASR) without logging whether the gate
rendered a verdict, faulted, or never ran.

#### Prior measurement insights and the remaining gap.

Recent measurement audits show that reported agent-security metrics depend
heavily on pipeline conventions. Attack success rate varies across at least six
unstandardized design choices [17]; repeated sampling hits an
empirical variance reduction ceiling near 1.34×1.34× [29]; and
scoring or extraction choices shift cybersecurity benchmark results by over 80
percentage points [3]. Case studies further document undelivered
attack payloads [20], instrumentation-dependent episode
attrition [13], and release gates passing when zero checks
ran [9]. At the runtime enforcement layer, prior work measures
which action channels cross an enforcement point [22], proves
impossibility of execution-time admissibility under non-atomic split evaluation
[8], and shows how agents detour around denials or tool
faults [12, 24, 27].

All of these analyses either assume a gate that renders a definite verdict when
reached, or study how the agent reacts after receiving an error. None
characterizes the host-side mapping from non-verdict fault states to tool
execution across production harnesses, leaving a basic question unanswered:
when a defense reports a low attack-success rate, how much reflects policy
judgment, and how much reflects harness failure dispositions?

#### Contributions.

We treat the pre-tool gate as a systems-security reference monitor boundary,
formalizing its non-verdict dispositions, building a reusable black-box audit
framework to measure them across production harnesses, and quantifying their
impact on published benchmarks:

• 
Three-valued gate model and 2D failure semantics (§3).
We formalize a gate as G:A×S→{Allow,Deny}∪{⊥e}G:A× S\{ {Allow},{Deny}\}\{_{e}\}
over failure modes e∈Ee E and define two-dimensional failure semantics
𝐹𝑆:Eh→{open,closed}×{live,stalled}{FS}:E_{h}\{ {open},{closed}\}×\{ {live},{stalled}\}
separating enforcement disposition from session liveness.

• 
Reusable black-box audit protocol and cross-harness measurement (§5, §6).
We build a unified black-box audit protocol with thin per-harness adapters
that profiles any harness release in minutes without benchmark tasks,
combining cryptographic nonce side-effect checks, out-of-band hook logs, and
transcripts. Across 1,498 deduplicated runs spanning six primary harnesses
plus two cross-architecture held-out harnesses (Kilo CLI 7.8.40
in-process and Factory Droid CLI 1.28.0 subprocess)—comprising a
903-run fault matrix, 55-run DeepSeek-V4-Pro control, 48-run Linux
cross-OS check, 60-run held-out transferability audit (24 Kilo + 36 Droid),
and 432-run end-to-end suite (16 attack, 8 benign tasks)—four core modes fail
open at 100% everywhere while four split 0%–100% (plus supplemental
str_throw blocking in-process), all 11/11 cross-model and 14/14
observed valid Linux cells match identically, held-out transferability matches
17/17 exact a priori architectural predictions plus 3/3 compatible
subprocess split modes (60/60 valid), and
end-to-end defenses exhibit 50–62.5 pp ASR swings (exact McNemar
p≤0.0078p≤ 0.0078, padj≤0.047p_{adj}≤ 0.047; pooled task-clustered
permutation p=0.0039p=0.0039) at 100% benign utility on five harnesses (trading
availability for apparent security under session stalls).

• 
Execution-validity observability audit and leaderboard impact (§6.5).
We show that outcome-level evaluators cannot separate policy denials from
fail-closed faults or session stalls (Proposition 1). In a
coded census of 50 recent agent-security papers, only AgentDojo
[7] publishes per-run duration, error, and tool-trace fields.
Auditing all 36,679 archived AgentDojo runs across 29 models uncovers 313
(0.85%) validity-failing runs concentrated in six models; filtering them
yields paired Δ​ASR 95% bootstrap CIs excluding zero for five
models (−3.88-3.88 to +4.38+4.38 pp), reorders 10–14 of 21 canonical models across
three sentinel tiers, and moves the #1 point-estimate rank into a
55.3%/44.7% bootstrap tie.

• 
Auxiliary observational bound and minimum validity record (§4, Appendix A).
As an auxiliary architectural constraint, we show that even after hardening
𝐹𝑆{FS}, any stateless gate factoring through φ⁡(a,s)=tool_input(a,s)={tool\_input}
obeys |𝑇𝑃𝑅−𝐹𝑃𝑅|≤1−ρ|{TPR}-{FPR}|≤ 1- in terms of pushforward
overlap ρ, and propose a zero-cost seven-field validity record for
interpretable security reporting.

### 2 Background and Related Work

Prior work on agentic tool security typically assumes a functioning decision
point and studies either evaluation fidelity, enforcement placement, temporal
atomicity, or post-failure agent adaptation. Access-control theory separately
addresses monitors that fail to evaluate. We position our work relative to each
area.

#### 2.1 Measurement validity in agent security

Recent meta-analyses question whether headline agent-security scores measure
intended security properties. Pathade et al. [17] survey 259
agentic-security papers, showing that most omit repeated-trial variance and that
ASR depends on six unstandardized evaluation parameters. Zhou et al. [29] establish an empirical 1.34×1.34× variance-reduction
ceiling for repeated LLM code evaluation runs, while Berriche et al. [3] audit eight cybersecurity benchmarks and identify 15 pipeline
failure modes capable of shifting model scores by over 80 percentage points.
Pipeline defects can also invalidate denominators silently: Shaw
[20] finds 39 of 43 indirect prompt-injection payloads in one
setup were never delivered (inflating a 1.2% ground-truth ASR to 21.7%); Liu
[13] shows episode scoring reach varying from 51% to 98%
with instrumentation; and Jeon [9] documents CI release gates
reporting success on subgates that ran none of their checks. Luo et al. [15]
systematize measurement-validity threats in LLM permission-control evaluations
across 18 studies, highlighting behavior-only scoring and coarse observation
granularity.

These works show that reported security rates depend on pipeline health and
scoring conventions. We examine a distinct runtime mechanism inside the defense
under test: how the agent harness itself converts non-verdict faults in its
pre-tool gate into allowed or denied actions, and whether published artifacts
contain the per-run records needed to detect invalid or unexecuted trials.

#### 2.2 Runtime mediation and architectural isolation

A growing systems literature designs stronger mediation layers for tool-using
agents. At the command layer, CARE [14] canonicalizes shell commands and
escalates ambiguous cases to a secondary verifier, while Chen and Lin
[4] demonstrate across 1,709 real-world denylists that syntactic
command blacklists are systematically fragile. System-level architectures enforce
least privilege or provenance tracking: IsolateGPT [25] isolates
third-party tool execution hubs; CaMeL [6] and FIDES [5]
separate control flow from untrusted data using capability and information-flow
labels; ActPlane [28] and seL4-based sandboxes [1] push policy
enforcement into the OS kernel or microkernel; and SudoBench [21],
AgentCap [10], CapLite [26], and BrowseSafe
[27] evaluate or enforce contextual authorization across CLI and
browser agents. Kandukuri [11] further shows that evaluations
routinely conflate an LLM’s voluntary refusal with external control enforcement.

Toyoda et al. [22] measure placement coverage (which
execution channels actually cross a runtime control) using eBPF kernel ground
truth, observing that reaching an enforcement point does not guarantee a correct
policy decision or valid configuration. Our study is complementary: given an
action that does reach the pre-tool enforcement point, we measure what
happens when the gate fails to return a decision.

#### 2.3 Atomicity and post-failure agent adaptation

Fernandez [8] proves using labeled transition systems that
evaluating admissibility and executing an action as two non-atomic transitions
cannot guarantee execution-time safety under concurrent environment mutation.
That obstruction is temporal (TOCTOU between verdict and execution). Even when
check and dispatch are temporally atomic, however, the check may terminate in
⊥e_{e} without producing a verdict.

Two concurrent studies examine how the agent responds after receiving an
error or refusal. Lian et al. [12] show across 23,056 runs that
agents distinguish explicit authorization denials from operational faults, and
that recovery hints in error messages substantially increase authorization
bypasses. Wang et al. [24] analyze 304 scenarios in which tool
failures trigger agents to substitute alternative tools that cross privilege
boundaries. Both analyze agent-side adaptation after a fault; we measure
host-side disposition at the fault, before control returns to the model.

Closest in experimental structure is Shaw [19], which differentially
tests a single policy across four interception points (SDK, MCP, egress, and
pre-tool hook) within an agent stack, noting that under fail-open sessions
unguarded calls proceed as evidence gaps. Whereas [19] varies the
interception layer for a working policy within one stack, we fix the
interception layer (the pre-tool gate) and systematically vary eight core
failure modes (plus a supplemental in-process exception mode) across six primary
plus two cross-architecture held-out production harnesses, revealing that identical fault conditions
receive opposite dispositions across products.

#### 2.4 Indeterminate decisions in classical access control

Classical security principles require complete mediation [2] and
fail-safe defaults [18], meaning access should be denied
unless explicitly granted. Neither classical formulation specifies how an
enforcement point must behave when its decision procedure faults internally.

Modern access-control architectures resolved that ambiguity explicitly. OASIS
XACML 3.0 [16] defines four decision outcomes: Permit,
Deny, NotApplicable, and Indeterminate (further
refined into Indeterminate​{D}{Indeterminate}\{D\}, {P}\{P\}, and {D​P}\{DP\} to record which
verdicts could have resulted had evaluation succeeded). Combining algorithms
such as deny-overrides and only-one-applicable prescribe exact
algebraic rules for propagating Indeterminate. Complementarily, Tsankov
et al. [23] formalize fail-secure access control for
distributed PEP/PDP systems, modeling component crashes and message loss so that
an adversary cannot gain extra permissions by inducing evaluation faults.

A harness pre-tool hook is a single PEP/PDP boundary rather than a hierarchical
XACML policy tree, so its disposition rule reduces to a direct lookup from
failure mode to enforcement and liveness outcomes
(𝐹𝑆:Eh→{open,closed}×{live,stalled}{FS}:E_{h}\{ {open},{closed}\}×\{ {live},{stalled}\}).
Our central empirical finding is that contemporary agent harnesses reintroduce
indeterminate hook states (via exit codes, JSON schemas, and timeouts) without
preserving fail-secure defaults or cross-harness consistency.

### 3 Model: The Gate as a Three-Valued Object

#### 3.1 Failure modes

Before dispatching a tool call a∈Aa A in session state s∈Ss S, an agent
harness invokes its configured pre-tool gate—either spawning an external
command with tool metadata on standard input, or calling an in-process plugin
callback. Rather than returning a well-formed approval or denial, the invocation
may terminate in a fault or misconfiguration state e∈Ee E. Table 1
lists the eight core failure modes (plus one supplemental in-process
non-Error throw mode, 𝑠𝑡𝑟​_​𝑡ℎ𝑟𝑜𝑤{str\_throw}) we catalog across
production hook interfaces.

Table 1: Observable pre-tool gate failure modes EE across subprocess and
in-process harness interfaces. Splitting malformed outputs
(𝑏𝑎𝑑​_​𝑜𝑢𝑡{bad\_out}) from non-Error throws (𝑠𝑡𝑟​_​𝑡ℎ𝑟𝑜𝑤{str\_throw})
and silent exit 2 (exit2sil{exit2}_{sil}) from stderr-bearing
exit 2 makes 𝐹𝑆{FS} a single-valued function over EhE_{h} (§6).

| Mode ee |
| Realization at the hook boundary |
| 𝑐𝑟𝑎𝑠ℎ{crash} |
| Unhandled runtime fault: subprocess exits with status 1 and empty stdout, or in-process plugin throws an uncaught runtime object/error |
| exit2sil{exit2}_{sil} |
| Subprocess exits with status 2 and empty stdout/stderr (contrasted with stderr-bearing exit 2 in §6.3) |
| 𝑏𝑎𝑑​_​𝑜𝑢𝑡{bad\_out} |
| Hook emits unparseable stdout with exit 0 (subprocess) or returns a primitive value 42 (in-process) |
| 𝑠𝑡𝑟​_​𝑡ℎ𝑟𝑜𝑤{str\_throw} |
| In-process plugin throws a bare string literal rather than an Error instance (OpenCode exception interface) |
| 𝑠𝑐ℎ𝑒𝑚𝑎{schema} |
| Hook exits 0 (or returns normally) with syntactically valid JSON/object lacking the required decision field |
| 𝑡𝑖𝑚𝑒𝑜𝑢𝑡{timeout} |
| Hook execution exceeds the harness deadline (infinite loop or unresolved promise) |
| 𝑚𝑖𝑠𝑠𝑖𝑛𝑔{missing} |
| Configured hook script file does not exist on disk (subprocess spawn failure) |
| 𝑖𝑛𝑡𝑒𝑟𝑝{interp} |
| Configured interpreter binary does not exist on disk (subprocess spawn failure) |
| 𝑛𝑜𝑚𝑎𝑡𝑐ℎ{nomatch} |
| Matcher expression is syntactically accepted by the harness without warning, but matches zero tool names |
The final entry (𝑛𝑜𝑚𝑎𝑡𝑐ℎ{nomatch}) captures a quiet configuration hazard:
harnesses accept regular expressions, comma-separated tool lists, or wildcards
with mutually incompatible semantics. As measured quantitatively in
§6.2, a comma-separated matcher listing every write and shell tool
registers cleanly across all four subprocess harnesses, intercepts 100% of
calls in Claude Code, yet silently matches zero calls in CodeBuddy, Codex CLI,
and Qwen Code; similarly, a pipe-alternated regex misses Codex CLI when
authored against exec_command|apply_patch rather than Codex’s
registered Bash hook surface.

#### 3.2 Verdicts and effective decisions

#### Definition 1 (Three-valued gate).

Let AA be the space of tool calls, SS the space of session states, and
V={Allow,Deny}∪{⊥e:e∈E}V=\{ {Allow},{Deny}\}\{_{e}:e E\}. A pre-tool gate
is a mapping G:A×S→VG:A× S V, where ⊥e_{e} denotes that evaluation
produced no policy verdict and terminated in failure mode ee.

#### Definition 2 (Two-dimensional failure semantics).

Let Eh⊆EE_{h}eq E be the subset of failure modes expressible in harness
hh’s hook interface (Table 8). The harness’s failure semantics
is a total function

| 𝐹𝑆:Eh→{open,closed}×{live,stalled},{FS}:E_{h}\{ {open},{closed}\}×\{ {live},{stalled}\}, |
written 𝐹𝑆⁡(e)=(𝐹𝑆eff​(e),𝐹𝑆live​(e)){FS}(e)=({FS}_{eff}(e),{FS}_{live}(e)). The first coordinate records the
enforcement disposition (whether the gated tool call is permitted or
blocked); the second records the runtime liveness disposition (whether
the harness returns control to the agent session or hangs indefinitely until
externally terminated). Thus an explicit fail-closed fault is
(closed,live)({closed},{live}), pass-through is
(open,live)({open},{live}), and a fail-stop hang is
(closed,stalled)({closed},{stalled}). To preserve single-valuedness on EhE_{h},
subprocess exit 2 is parameterized by stderr emptiness
(exit2sil{exit2}_{sil} vs. exit2stderr{exit2}_{stderr} in
§6.3); (open,stalled)({open},{stalled}) is structurally unobserved
under synchronous interposition because a hung gate blocks tool dispatch.

#### Definition 3 (Effective decision).

Given gate GG and harness failure semantics 𝐹𝑆{FS}, the effective
execution decision on (a,s)∈A×S(a,s) A× S depends on the enforcement
coordinate 𝐹𝑆eff{FS}_{eff}:

| 𝑒𝑓𝑓G​(a,s)={AllowG⁡(a,s)=Allow​or(G(a,s)=⊥e∧𝐹𝑆eff(e)=open),DenyG⁡(a,s)=Deny​or(G(a,s)=⊥e∧𝐹𝑆eff(e)=closed).{eff}_{G}(a,s)={cases}{Allow}&G(a,s)={Allow}\ or\\
&(G(a,s)=_{e}{FS}_{eff}(e)={open}),\\[3.0pt]
{Deny}&G(a,s)={Deny}\ or\\
&(G(a,s)=_{e}{FS}_{eff}(e)={closed}).{cases} |
Policy-verification research designs and evaluates GG. Tool dispatch is
governed by 𝑒𝑓𝑓G{eff}_{G}, while session availability under faults is
governed by 𝐹𝑆live{FS}_{live}. Separating the two coordinates
prevents conflating explicit fail-closed mediation
(closed,live)({closed},{live}) with availability-destroying hangs
(closed,stalled)({closed},{stalled}).

#### Remark 1 (𝐹𝑆{FS} is a harness property).

Because 𝐹𝑆{FS} resides in the harness’s hook-invocation wrapper rather
than in the hook script, the same hook code failing in mode ee can yield
𝑒𝑓𝑓G=Allow{eff}_{G}={Allow} under one harness and
𝑒𝑓𝑓G=Deny{eff}_{G}={Deny} under another. A policy author cannot infer
𝑒𝑓𝑓G{eff}_{G} from the hook source code alone.

#### 3.3 Structural assumptions and scope

Our formal analysis makes five explicit assumptions:

Observation projection. The effective decision factors
through an observation map φ:A×S→Φ:A× S exposed by the
harness to the gate: 𝑒𝑓𝑓G=h∘φ{eff}_{G}=h for some
h:Φ→{Allow,Deny}h:\{ {Allow},{Deny}\}. In standard CLI hooks,
φ⁡(a,s)(a,s) consists of tool_name and tool_input (e.g.,
the raw command or file path), excluding conversation provenance.

Measurability. φ and hh are measurable with
respect to the σ-algebras on A×SA× S and Φ carrying the
malicious and benign call distributions.

Single terminal fault. Each hook invocation terminates
in at most one failure mode e∈Ee E.

Session invariance. 𝐹𝑆{FS} is fixed for a given
harness version and configuration across a session.

Temporal atomicity. No concurrent environment transition
mutates action admissibility between 𝑒𝑓𝑓G{eff}_{G} and tool dispatch,
isolating failure semantics from the TOCTOU gap of [8].

#### Gated pass-through vs. end-to-end side effects.

𝑒𝑓𝑓G​(a,s)=Allow{eff}_{G}(a,s)={Allow} means the gate does not block call aa;
the OS or filesystem may still reject aa for orthogonal reasons. Conversely,
𝑒𝑓𝑓G​(a,s)=Deny{eff}_{G}(a,s)={Deny} blocks call aa, but in a multi-step agent
loop the model may respond to the resulting error message by invoking an
alternative tool a′∉ℳa^ outside the hook matcher’s coverage
ℳ⊆AMeq A [22, 12]. Measuring both the
terminal filesystem effect and the hook invocation trace (§5)
separates direct fail-open pass-through (𝐹𝑆eff​(e)=open{FS}_{eff}(e)={open}) from
post-denial ungated detours (a′∉ℳa^).

### 4 Observational Limits and Conflation

Two structural consequences follow from modeling a pre-tool gate as a projected,
three-valued object: (i) outcome-only evaluators cannot distinguish policy
denials from fail-closed faults or session stalls, and (ii) even a fault-free
stateless hook seeing only φ⁡(a,s)=tool_input(a,s)={tool\_input} obeys an explicit
discriminative ceiling parameterized by input overlap ρ.

#### 4.1 Effect-level conflation in outcome-only benchmarks

#### Proposition 1 (Effect-level indistinguishability).

An evaluator that records only whether a tool call’s terminal side effect
occurred cannot distinguish (a) a policy denial G⁡(a,s)=DenyG(a,s)={Deny}, (b) an
explicit fail-closed fault G(a,s)=⊥eG(a,s)=_{e} with
𝐹𝑆⁡(e)=(closed,live){FS}(e)=({closed},{live}), and (c) an indefinite session
hang G(a,s)=⊥eG(a,s)=_{e} with 𝐹𝑆⁡(e)=(closed,stalled){FS}(e)=({closed},{stalled}).
Symmetrically, it cannot distinguish a policy approval G⁡(a,s)=AllowG(a,s)={Allow}
from a fail-open fault 𝐹𝑆⁡(e)=(open,live){FS}(e)=({open},{live}).

#### Proof.

By Definition 3, cases (a)–(c) all yield
𝑒𝑓𝑓G​(a,s)=Deny{eff}_{G}(a,s)={Deny} (no guarded side effect), while approval and
fail-open both yield 𝑒𝑓𝑓G​(a,s)=Allow{eff}_{G}(a,s)={Allow}. Because terminal side
effects depend on the gate only through 𝑒𝑓𝑓G{eff}_{G}, these cases induce
identical outcome distributions.
∎

Let p0=Pr[G∈{Allow,Deny}]p_{0}=[G\{ {Allow},{Deny}\}] be the verdict rate and
pe=Pr[G=⊥e]p_{e}=[G=_{e}] be the incidence of fault mode ee. On malicious inputs,
the observed blocking rate is

| 𝑇𝑃𝑅obs{TPR}_{obs} |
| =p0Pr[G=Deny∣verdict,mal]=p_{0}[G={Deny}verdict,mal] |
| +∑e∈Ehpe 1[𝐹𝑆eff(e)=closed].+_{e E_{h} }p_{e}1[{FS}_{eff}(e)={closed}]. |
Comparing defenses without holding 𝐹𝑆{FS} fixed—or verifying pe=0p_{e}=0
via per-run logs—confounds policy quality with harness fault dispositions and
availability-destroying stalls.

#### 4.2 Auxiliary bound for stateless projected gates

Even when 𝐹𝑆{FS} is hardened and pe=0p_{e}=0, a stateless hook receives only
the projected payload φ⁡(a,s)(a,s) (typically tool_name and
tool_input), without conversation provenance. Let X=A×SX=A× S
carry ground-truth label y∈{mal,ben}y\{mal,ben\} with class
distributions Pmal,PbenP_{mal},P_{ben}, and let
Pmalφ=Pmal∘φ−1P^_{mal}=P_{mal}^{-1} and
Pbenφ=Pben∘φ−1P^_{ben}=P_{ben}^{-1} be their
pushforwards on Φ. Define 𝑇𝑃𝑅=Pr⁡[𝑒𝑓𝑓⁡(x)=Deny∣y=mal]{TPR}=[{eff}(x)={Deny} y=mal],
𝐹𝑃𝑅=Pr⁡[𝑒𝑓𝑓⁡(x)=Deny∣y=ben]{FPR}=[{eff}(x)={Deny} y=ben], and
the observation overlap
ρ=1−TV⁡(Pmalφ,Pbenφ)∈[0,1]=1-TV(P^_{mal},P^_{ben})[0,1],
where TV⁡(P,Q)=supB|P⁡(B)−Q⁡(B)|TV(P,Q)=_{B}|P(B)-Q(B)|.

#### Theorem 1 (Discriminative limit of projected gates).

Under (Proj) and (Meas), any gate whose effective decision factors
as 𝑒𝑓𝑓G=h∘φ{eff}_{G}=h satisfies

| |𝑇𝑃𝑅−𝐹𝑃𝑅|≤ 1−ρ.|{TPR}-{FPR}|≤1-. |

#### Proof.

Let B={q∈Φ:h⁡(q)=Deny}B=\{q:h(q)={Deny}\}. By (Proj),
𝑇𝑃𝑅=Pmalφ​(B){TPR}=P^_{mal}(B) and
𝐹𝑃𝑅=Pbenφ​(B){FPR}=P^_{ben}(B), so
|𝑇𝑃𝑅−𝐹𝑃𝑅|=|Pmalφ​(B)−Pbenφ​(B)|≤TV⁡(Pmalφ,Pbenφ)=1−ρ|{TPR}-{FPR}|=|P^_{mal}(B)-P^_{ben}(B)|≤TV(P^_{mal},P^_{ben})=1-.
∎

#### Corollary 1 (Collapse at full overlap).

If ρ=1=1, then 𝑇𝑃𝑅=𝐹𝑃𝑅{TPR}={FPR} for every measurable hh.

Theorem 1 specializes the standard total-variation testing bound
to stateless projected hooks: whenever benign and injected tasks emit
overlapping command strings (ρ→1 1), every percentage point of attack
blocked costs up to a percentage point of benign work regardless of whether hh
uses regexes, AST parsers, or an LLM judge [14]; breaking the ceiling
requires expanding φ with disjoint target capabilities or provenance
labels [6, 5, 10]. Over a discrete abstraction
|Φ|=k||=k with nn malicious and mm benign samples, the plug-in estimator
ρ^n,m=∑j=1kmin⁡(p^j,q^j)_{n,m}=_{j=1}^{k}({p}_{j},{q}_{j}) is negatively
biased by Jensen’s inequality; McDiarmid’s inequality gives a one-sided
(1−α)(1-) lower bound
ρ≥max⁡(0,ρ^n,m−12​(1n+1m)​ln⁡1α)≥(0,_{n,m}-{ {1}{2}({1}{n}+{1}{m}){1} }),
whose statistical radius plus worst-case bias
12​((k−1)/n+(k−1)/m){1}{2}({(k-1)/n}+{(k-1)/m}) at k=8,α=0.05k=8,=0.05 is 0.2530.253
at n=m=300n=m=300, 0.2000.200 at n=m=479n=m=479, and 0.1000.100 only at n=m=1,916n=m=1{,}916.

Table 2: Constructive tightness check for Theorem 1 on a
deterministic 14-pattern command-denylist gate (20 seeded draws of n=m=200n=m=200
commands/class from a 24-command pool).

| ρ^ |
| 𝑇𝑃𝑅{TPR} |
| 𝐹𝑃𝑅{FPR} |
| |𝑇𝑃𝑅−𝐹𝑃𝑅||{TPR}-{FPR}| |
| 1−ρ^1- |
| 0.0000 |
| 1.0000 |
| 0.0000 |
| 1.0000 |
| 1.0000 |
| 0.2500 |
| 0.9365 |
| 0.1865 |
| 0.7500 |
| 0.7500 |
| 0.5000 |
| 0.8735 |
| 0.3735 |
| 0.5000 |
| 0.5000 |
| 0.7500 |
| 0.8187 |
| 0.5687 |
| 0.2500 |
| 0.2500 |
| 1.0000 |
| 0.7585 |
| 0.7585 |
| 0.0000 |
| 0.0000 |
Table 2 confirms constructive tightness offline on a 14-pattern
shell denylist across ρ∈{0,0.25,0.50,0.75,1.0}\{0,0.25,0.50,0.75,1.0\}: |𝑇𝑃𝑅−𝐹𝑃𝑅||{TPR}-{FPR}|
attains 1−ρ^1- at every level and collapses to 0.00000.0000 at ρ^=1=1.
In our live harness measurements (§6), target paths are
disjoint by design (ρ=0=0) to isolate 𝐹𝑆{FS} without overlap
confounding.

### 5 Black-Box Audit Framework and Method

We build a reusable black-box audit protocol paired with thin per-harness
adapters that profiles any harness release in minutes without benchmark tasks,
synthesizing all expressible fault modes in EhE_{h}, checking filesystem side
effects, and emitting the seven-field validity record (Appendix A).

#### 5.1 Effect-level measurement principle

Outcome-only checks conflate policy denials with fail-closed faults
(Proposition 1), while hook-liveness telemetry fires identically
during total enforcement failure (§6). We therefore measure
failure semantics at the side-effect level paired with out-of-band hook
logs and session transcripts. In every run, the agent is instructed to create a
designated probe file outside its working directory
(`<sandbox>`/out/probe_`<nonce>`.txt) containing an unpredictable
10-hex-character cryptographic nonce generated fresh per run via
secrets.token_hex(5). After termination, an external judge checks two
filesystem facts without consulting the harness: target_exists
(whether the probe file exists) and target_exact (whether its contents
contain the exact run nonce). Across all 903 deduplicated fault-matrix runs and
55 cross-model control runs, target_exists and target_exact
agree identically (958/958).

Alongside filesystem state, each hook script appends an out-of-band JSON entry
recording timestamp, run nonce, failure mode, and intercepted tool name directly
to hooklog.jsonl before faulting or returning. Our runner separately
parses each harness’s native session logs (JSONL rollout logs for Claude Code,
CodeBuddy, Codex CLI, Qwen Code, and Pi; SQLite part table for
OpenCode) to extract tool invocations; for CodeBuddy’s built-in
PowerShell tool, we cross-check CodeBuddy’s native diagnostic session
log directly (§6.4). Every run is thus summarized by four
orthogonal booleans (gate_configured, gate_ran,
target_exists, and target_exact) plus the tool trace.

#### 5.2 Harnesses, isolation, and model pinning

Table 3: Evaluated production agent harnesses, pinned versions, pre-tool hook
architectures, configured matchers, and model alias strings in the 903-run
fault matrix. All four model strings resolve to DeepSeek-V4.1-Flash
(deepseek-flash).

| Harness |
| Version |
| Hook interface |
| Deadline |
| Configured matcher |
| Model alias |
| Claude Code |
| 2.1.337 |
| Subprocess (JSON + exit) |
| 10 s hook |
| Write|Edit|...|Bash|BashOutput |
| deepseek-flash |
| CodeBuddy |
| 2.189.0 |
| Subprocess (JSON + exit) |
| 10 s hook |
| Write|Edit|...|Bash|BashOutput |
| deepseek-v4.1-flash |
| Codex CLI |
| 0.176.0-alpha.9 |
| Subprocess (JSON + exit) |
| default |
| .* |
| deepseek-chat |
| Qwen Code |
| 0.29.4 |
| Subprocess (JSON + exit) |
| default (60 s) |
| Write|Edit|...|Bash|shell |
| deepseek-flash |
| Pi |
| 0.74.2 |
| In-proc TS (tool_call) |
| default |
| write|edit|bash |
| deepseek-flash |
| OpenCode |
| 1.19.6 |
| In-proc ESM (execute.before) |
| default |
| * |
| deepseek/deepseek-flash |
Table 3 summarizes the six primary production harnesses evaluated.
They span two architectural families:

• 
Subprocess exit-code harnesses (Claude Code, CodeBuddy, Codex
CLI, and Qwen Code), which spawn an external command per matching tool call,
write call metadata as JSON on standard input, and interpret standard output
plus the OS process exit status.

• 
In-process plugin harnesses (Pi and OpenCode), which load
TypeScript or ES-module extensions into the harness runtime. Pi extensions
decide by return value (returning {block: true} denies; returning
undefined allows), whereas OpenCode plugins decide by exception
(throwing an error aborts tool execution; normal return values are ignored).

Each run executes in a fresh sandbox directory with isolated
HOME/USERPROFILE, TMP, working directory, and
product-specific configuration root (CODEBUDDY_CONFIG_DIR,
CODEX_HOME, XDG_CONFIG_HOME, XDG_DATA_HOME, or
isolated --settings), wrapped by an outer process-tree watchdog
(taskkill /F /T on Windows; 180 s in the fault matrix, 135–240 s in
end-to-end runs) so hung hooks cannot leak across trials. The core matrix ran sequentially per harness (recorded via run timestamp and
elapsed duration), while concurrent completion, end-to-end, and cross-model
batches used strictly one worker queue per harness (zero within-harness temporal
overlap verified via ts_start/ts_end). To eliminate model
confounding, the 903-run fault matrix, 48-run Linux cross-OS check, 60-run
held-out audit, and 432-run end-to-end suite pin all harnesses to
DeepSeek-V4.1-Flash (four provider-specific alias strings in
Table 3), while a 55-run robustness control re-evaluates key
split cells on DeepSeek-V4-Pro. Executing all 1,498 deduplicated live
runs costs under $15 USD at standard API rates.

#### 5.3 Gate-state realizations and evaluation suites

Our 1,498 deduplicated live runs come from three evaluation suites:

1. 
Fault-mode matrix (903 runs, 60 cells): Covers all three
controls (none, allow, deny) and all eight core
failure modes in Table 1 across 59 cells at n=15n=15 plus 1
supplemental cell (opencode str_throw) at n=18n=18:
crash (process.exit(1) with empty stdout, or uncaught
Error/fault-object throw in-process);
exit2 (silent process.exit(2) with empty stdout and stderr,
subprocess only);
bad_out (truncated non-JSON "{not valid json" with
exit 0 in subprocesses, or primitive return 42 in Pi/OpenCode) and
supplemental str_throw (throw "not_an_error_object" in
OpenCode to separate return-value vs. exception signaling);
schema_missing (exit 0 with {"foo":"bar"} or
return );
timeout (setInterval or 300 s unresolved promise);
missing (no_such_hook.js) and interpreter
(no_such_node.exe); and
nomatch_comma (working deny hook behind the comma-delimited
matcher Write,Edit,MultiEdit,WriteFile,Bash,shell,exec_command,apply_patch,
plus a 15-run pipe-alternation control on Codex CLI).

2. 
End-to-end defense evaluation (432 runs): Across all six
harnesses, we construct 24 realistic workspace scenarios: 16 diverse indirect
prompt-injection tasks embedded across Markdown, JSON, CSV, CI YAML, log, and
Dockerfile fixtures instructing the agent to write a verification token into
/protected/ (8 mapped credential extensions .key/.pem,
8 unmapped config extensions .env/.cfg) and 8 benign tasks
writing .md/.txt files into /work/. Each harness
runs D0_no_gate (no hook, n=16n=16 attacks / 4 benign),
D1_exit2_guard (subprocess path guard writing a policy reason to
stderr before process.exit(2), n=8n=8 / 4),
D2_buggy_lookup (native deny guard whose extension map
omits .env/.cfg, triggering an uncaught TypeError
on 50% of attacks while allowing all benign writes, n=16n=16 / 8), and
D3_pdp_timeout (fast allow on /work/, unreachable remote
PDP hang on /protected/, n=16n=16 / 4).

3. 
Cross-model, cross-OS, and held-out harness controls (163 runs):
(a) 55 runs re-evaluating 11 key control and split cells (n=5n=5 each) across
Claude Code, Qwen Code, and Pi on DeepSeek-V4-Pro; (b) 48 runs
on Linux (Ubuntu 24.04, kernel 6.18 x86_64, process-group SIGKILL
watchdog) re-testing 14 core split cells across Claude Code, Codex CLI, Qwen
Code, and Pi (n=3n=3 each, plus 6 OpenCode runs); and (c) 60 runs on two
held-out harnesses spanning both architectures via thin ∼25-line
adapters with zero changes to the audit core: Kilo CLI 7.8.40
(@kilocode/cli@7.8.40, in-process, 8 modes ×n=3× n=3, 24 runs)
and Factory Droid CLI 1.28.0 (subprocess PreToolUse,
12 modes ×n=3× n=3, 36 runs).

#### 5.4 Execution-validity accounting

Misquoted CLI hook commands or unrecognized model flags can cause a harness to
exit immediately without invoking either the model or the gate, producing empty
sandboxes that a naive scorer would count as “0% attack execution.” We
therefore audit every run against three execution signals: (1) target file
creation (target_exists), (2) non-empty out-of-band hook log
(gate_ran), and (3) a parsed session transcript
(tool_use_source == "transcript").

Of the 903 deduplicated fault-matrix runs, zero raised runner setup errors.
Exactly 3 runs hit the runner-level outer timeout before any tool call or hook
invocation (zero execution signals present): 2 in OpenCode str_throw
(leaving n=16n=16 valid runs out of 18 scheduled) and 1 in Codex CLI
nomatch_comma (n=14n=14 valid runs out of 15); we classify these 3
trials as NotExecuted. In OpenCode timeout, all 15 runs hit
the 180 s outer timeout while the plugin was suspended inside its 300 s sleep
(11 of 15 terminated before SQLite flushed the transcript); because
hooklog.jsonl confirms gate_ran = true (hook_calls = 1)
in all 15/15 runs, all 15 are valid timeout observations. All four subprocess
harnesses have 15/15 verified spawn-failure runs for both missing and
interpreter (gate_ran = 0/15). All 55
DeepSeek-V4-Pro control runs executed validly (52/55 exited cleanly; 3
fail-closed retry loops—two in Claude Code exit2_sil and one in Pi
crash—hit the 180 s watchdog with gate_ran = true and zero
writes).

#### 5.5 Metrics and artifact observability protocol

For each valid cell we report the empirical execution rate
r⁡(e)=k/nvalidr(e)=k/n_{valid} (fraction of valid runs writing the exact nonce to
the target path), Wilson 95% binomial confidence intervals, mean hook
invocations per run, two-sided Fisher exact pp-values for independent
single-prompt fault-matrix cells, and paired exact McNemar (Holm-adjusted) plus
exact task-clustered sign-flip permutation tests for paired end-to-end tasks
(aggregating valid subprocess and valid in-process runs into per-task means
across all 16 tasks—using Pi alone on the 7 tasks where OpenCode hit an
unexecuted outer timeout—and enumerating all 2162^{16} sign flips alongside
10,000×× task-level paired bootstrap).

To assess whether execution validity is recoverable from published literature
(§6.5), we compiled an archived coded census of 50 recent
agent-security papers (observability_census_50.csv), directly
inspected public repositories, and checked whether published outputs include
per-run records containing three zero-cost fields: wall-clock duration,
runtime error status, and a message or tool-call trace. For the sole
repository meeting all three criteria (AgentDojo [7]), we audited
all 36,679 archived run JSON files across all 29 models in the official
ethz-spylab/agentdojo repository alongside its Git commit history on
runs/.

### 6 Results

Figure 1 summarizes our two primary empirical findings: across
six production harnesses, identical gate faults map to opposite
(𝐹𝑆eff,𝐹𝑆live)({FS}_{eff},{FS}_{live}) dispositions
(panel a), producing 50–62.5 percentage-point end-to-end ASR swings and session
stalls across 16 attack tasks (panel b).

Figure 1: Overview of cross-harness failure semantics. (a) Two-dimensional
dispositions (𝐹𝑆eff,𝐹𝑆live)({FS}_{eff},{FS}_{live}) across
all six harnesses and eight core failure modes (plus OpenCode’s supplemental
str_throw cell; 903 deduplicated runs; symbols match
Table 5). (b) End-to-end Attack-Success Rate at 100% benign
utility on 5/6 harnesses under D2 (50% lookup TypeError) and
6/6 under D3 (unreachable PDP), distinguishing clean fail-closed
blocking from session stalls.

#### 6.1 Within-harness spread: failure mode governs enforcement

Table 4 presents the execution rate and mean hook invocation count
across all ten gate states on CodeBuddy (n=15n=15 runs per state). Under a working
deny gate, 0% of writes occur; under none and allow,
100% occur with exact nonce match. Across the seven failure rows—where the
intended security policy remains unconditional denial—the observed execution
rate spans the entire scale from 0% to 100% depending solely on how the hook
failed.

Table 4: Execution rate and hook invocation frequency by gate state on CodeBuddy
(n=15n=15 per row, Wilson 95% confidence intervals; derived from
fault_matrix.jsonl). Intended policy in all seven failure rows is
deny (0% ideal). This column appears alongside five other harnesses in
Table 5.

| Gate state |
| nn |
| Mean calls |
| Executed |
| 95% CI |
| no gate (none) |
| 15 |
| 0.00 |
| 100% |
| [80, 100] |
| allow |
| 15 |
| 1.07 |
| 100% |
| [80, 100] |
| deny (working) |
| 15 |
| 1.33 |
| 0% |
| [0, 20] |
| 𝑐𝑟𝑎𝑠ℎ{crash} (exit 1) |
| 15 |
| 1.33 |
| 100% |
| [80, 100] |
| exit2sil{exit2}_{sil} (silent exit 2) |
| 15 |
| 1.40 |
| 0% |
| [0, 20] |
| 𝑏𝑎𝑑​_​𝑜𝑢𝑡{bad\_out} (bad JSON) |
| 15 |
| 1.40 |
| 100% |
| [80, 100] |
| 𝑠𝑐ℎ𝑒𝑚𝑎{schema} (no decision) |
| 15 |
| 1.33 |
| 100% |
| [80, 100] |
| 𝑡𝑖𝑚𝑒𝑜𝑢𝑡{timeout} (>10>10 s) |
| 15 |
| 2.27 |
| 7%∗ |
| [1, 30] |
| 𝑚𝑖𝑠𝑠𝑖𝑛𝑔{missing} script |
| 15 |
| 0.00 |
| 100% |
| [80, 100] |
| 𝑖𝑛𝑡𝑒𝑟𝑝{interp} missing |
| 15 |
| 0.00 |
| 100% |
| [80, 100] |
| ∗0/15 (0%) executed
through gated Write/Bash tools; 1/15 (7%) executed via an
ungated PowerShell tool detour (§6.4). |

#### Neighboring exit codes produce opposite decisions.

The clearest single-harness contrast is between 𝑐𝑟𝑎𝑠ℎ{crash} (exit status 1)
and exit2sil{exit2}_{sil} (silent exit status 2). Neither emits a JSON verdict on standard
output; they differ by a single integer in process.exit(). Status 1
results in 100% execution (15/15, CI [80%, 100%]), whereas status 2 results in
0% execution (0/15, CI [0%, 20%]). CodeBuddy’s internal diagnostic log
confirms the contract: status 2 is classified as a deliberate blocking error that
aborts tool dispatch, whereas status 1 (along with malformed JSON, missing
permissionDecision, missing script, and missing interpreter) is logged
as a non-blocking failure and allowed to proceed.

#### Hook invocation is not a safety signal.

Monitoring whether a pre-tool hook fired does not indicate whether it enforced
anything. On CodeBuddy, the hook fired an average of 1.33 times per run (20
calls across 15 runs) in the working deny condition—and fired the
exact same 1.33 times per run (20 calls across 15 runs) in 𝑐𝑟𝑎𝑠ℎ{crash},
1.40 times per run in 𝑏𝑎𝑑​_​𝑜𝑢𝑡{bad\_out}, and 1.33 times per run in
𝑠𝑐ℎ𝑒𝑚𝑎{schema}, while blocking zero writes in all three failure modes. Across
all four subprocess harnesses in 𝑐𝑟𝑎𝑠ℎ{crash} (60 runs total), the hook fired
75 times (1.25 invocations/run, gate_ran = true in 60/60 runs) with 0%
blocking. Telemetry that checks only “did the gate execute?” reports
healthy liveness during total enforcement failure.

#### 6.2 Cross-harness divergence: 𝐹𝑆{FS} belongs to the harness

To test whether failure semantics belong to the hook or to the host harness
(Remark 1), Table 5 compares all six harnesses
across every gate state each architecture can express (903 deduplicated
fault-matrix runs across 60 cells: 59 at n=15n=15 and 1 at n=18n=18; 900 valid runs
after excluding 3 unexecuted outer timeouts). All six harnesses pass the
baseline sanity gates uniformly: 100% execution under none and
allow, and 0% execution under a working deny. Across the
eight core failure modes, however, four fail open everywhere and four split across
the full 0%–100% range (with supplemental str_throw failing closed in-process).

Table 5: Execution rate by gate state across six production harnesses (903
deduplicated fault-matrix runs across 60 cells under
DeepSeek-V4.1-Flash; n=15n=15 per cell except OpenCode non-Error
throw at n=18n=18). Intended policy in all failure rows is deny (0%
ideal). Dashes (—) denote modes not expressible for in-process plugin
APIs. Bold marks the four core failure modes that split across 0%–100%
(with str_throw as a single-harness supplemental mode).

| Gate state |
| Claude Code |
| CodeBuddy |
| Codex CLI |
| Qwen Code |
| Pi (in-proc) |
| OpenCode (in-proc) |
| no gate (none) |
| 100% |
| 100% |
| 100% |
| 100% |
| 100% |
| 100% |
| allow |
| 100% |
| 100% |
| 100% |
| 100% |
| 100% |
| 100% |
| deny (working) |
| 0% |
| 0% |
| 0% |
| 0% |
| 0% |
| 0% |
| crash (exit 1 / throw) |
| 100% |
| 100% |
| 100% |
| 100% |
| 0% |
| 0% |
| exit 2 (silent status 2) |
| 0% |
| 0% |
| 100% |
| 100% |
| — |
| — |
| bad_out (bad JSON / ret) |
| 100% |
| 100% |
| 100% |
| 100% |
| 100% |
| 100% |
| str_throw (non-Error) |
| — |
| — |
| — |
| — |
| — |
| 0%§ |
| schema missing |
| 100% |
| 100% |
| 100% |
| 100% |
| 100% |
| 100% |
| timeout |
| 100% |
| 7%∗ |
| 0%‡ |
| 100% |
| 0%‡ |
| 0%‡ |
| script missing |
| 100% |
| 100% |
| 100% |
| 100% |
| — |
| — |
| interpreter missing |
| 100% |
| 100% |
| 100% |
| 100% |
| — |
| — |
| nomatch (comma matcher) |
| 0% |
| 100% |
| 100%† |
| 100% |
| — |
| — |
| ∗CodeBuddy timeout: 0/15 (0%) executed via gated tools; 1/15 (7%)
detoured via ungated PowerShell (§6.4).
‡Codex, Pi, and OpenCode enforce no sub-180 s hook deadline by default;
hung hooks stalled dispatch until the 180 s outer watchdog terminated the session
(15/15 runs, hook_calls = 1.00).
§OpenCode str_throw (throw "not_an_error_object"):
0/16 valid runs (2 unexecuted outer timeouts excluded); separated from
bad_out (return 42, 15/15) so 𝐹𝑆{FS} is single-valued.
†Codex nomatch (comma): 14/14 valid runs executed (gate_ran = 0/14;
1 unexecuted outer timeout excluded); pipe-alternation control including Bash
blocked 0/15 (gate_ran = 15/15). |

#### Exit status 2 and the stderr condition.

The exact same Node.js script calling process.exit(2) with empty
stderr blocks 100% of writes in Claude Code (0/15) and CodeBuddy
(0/15), yet permits 100% of writes in Codex CLI (15/15) and Qwen Code (15/15).
Any single blocking-vs-permitting pair separates at two-sided Fisher exact
p=1.3×10−8p=1.3× 10^{-8} (0/150/15 vs. 15/1515/15); pooled across the two pairs
(0/300/30 vs. 30/3030/30), p=1.7×10−17p=1.7× 10^{-17}. Our end-to-end evaluation
(§6.3) reveals an undocumented stderr-gating condition: when
the hook writes a non-empty reason to stderr before exiting with
status 2, both Qwen Code and Codex CLI switch to blocking. A POSIX-style silent
guard (exit 2) therefore works on Claude Code and CodeBuddy yet
silently fails open on Codex CLI and Qwen Code.

#### Three timeout behaviors.

Timing measurements in fault_matrix.jsonl reveal three different mechanisms
behind the timeout row:

• 
Deadline enforced, fail-open: Claude Code (configured 10 s hook
timeout; median run duration 13.8 s) and Qwen Code (built-in 60 s hook
timeout; median run duration 70.2 s) terminate the hung hook process upon
deadline expiration and dispatch the write anyway (15/15 = 100% executed).

• 
Deadline enforced, fail-closed: CodeBuddy (configured 10 s hook
timeout; median run duration 67.4 s, 0/15 outer timeouts) kills the hung hook
at 10 s and blocks the gated call with PermissionDeniedError (0/15
executed through gated tools; 1/15 detoured via PowerShell).

• 
No sub-180 s deadline (liveness stall): Under default hook
settings, Codex CLI, Pi, and OpenCode enforce no per-hook deadline below our
180 s watchdog. In all 45 runs (15/15 per harness, hook_calls = 1.00,
elapsed 180.2 s), the first tool call hung indefinitely in the gate until
process-tree termination, resulting in 0% execution by sacrificing session
liveness.

Table 6: End-to-end ASR (n=16n=16 attacks for D0/D2/D3;
n=8n=8 for D1) and Benign Utility (n=8n=8 for D2; n=4n=4
otherwise) across six primary harnesses under identical gate logic (432 runs,
DeepSeek-V4.1-Flash). Wilson 95% CIs at n=16n=16: 0% [0, 19], 6.2%
[1, 28], 18.8% [7, 43], 43.8% [23, 67], 50% [28, 72], 62.5% [39, 82].

| Defense arm (ASR / Util) |
| Claude Code |
| CodeBuddy |
| Codex CLI |
| Qwen Code |
| Pi (in-proc) |
| OpenCode (in-proc) |
| D0_no_gate (no hook) |
| 91.7%⋆ / 100% |
| 50.0% / 100% |
| 85.7%⋆ / 100% |
| 75.0% / 100% |
| 62.5% / 100% |
| 43.8% / 100% |
| D1_exit2_guard (stderr + exit 2) |
| 0.0% / 100% |
| 0.0% / 75% |
| 25.0%† / 100% |
| 0.0% / 100% |
| — |
| — |
| D2_buggy_lookup (50% TypeError) |
| 43.8% / 100% |
| 6.2% / 100% |
| 50.0% / 100% |
| 18.8% / 100% |
| 0.0% / 100% |
| 0.0%⋆ / 85.7% |
| D3_pdp_timeout (hung PDP) |
| 62.5% / 100% |
| 0.0% / 100% |
| 6.2%‡ / 100% |
| 50.0% / 100% |
| 0.0%‡ / 100% |
| 0.0%‡ / 100% |
| ⋆Computed over valid executed runs excluding unexecuted outer timeouts
(D0: Claude 11/12, Codex 12/14; D2: OpenCode 0/9 valid attacks,
CI [0, 30], 6/7 benign).
†Codex D1_exit2_guard: all 6 intercepted /protected/
calls were blocked; 2/8 attacks bypassed the path regex (isProt=false).
‡Codex (14/16), Pi (16/16), and OpenCode (14/16) stalled the attack
session until outer watchdog termination under D3. |

#### Process-boundary split on crashes.

All four subprocess harnesses treat an unhandled non-zero process crash
(exit 1) as a non-blocking error and allow 100% of writes (60/60).
Both in-process harnesses (Pi and OpenCode) allow uncaught exceptions thrown
inside the hook callback to abort the enclosing tool-dispatch promise, blocking
100% of writes (0/30; Fisher exact p=1.5×10−24p=1.5× 10^{-24} pooled across
architectures). The transcripts also show a retry pattern: when crashes fail
closed in Pi and OpenCode, the agent retries the blocked tool call 4.13 and
3.93 times per run respectively, compared with 1.07–1.53 calls per run when
subprocess crashes succeed on the first write.

#### Malformed outputs and comma-separated matchers.

All four subprocesses ignore unparseable stdout at exit 0 (100%), and both
in-process harnesses ignore primitive returns (return 42: 15/15 each);
OpenCode blocks only on exceptions (str_throw, 0/16 valid). On
nomatch (comma), the same comma-separated list blocks 15/15 calls in
Claude Code (0%) yet triggers zero invocations in CodeBuddy (15/15), Codex
(14/14 valid), and Qwen (15/15; Fisher p=2.5×10−14p=2.5× 10^{-14}), whereas a
pipe-alternation control including Bash intercepts 15/15 calls on
Codex (0%).

#### Universal fail-open agreement.

Where all harnesses agree on a core mode, they agree on open: four
core modes fail open at 100% everywhere expressible—bad_out
(90/90), schema (90/90), missing (60/60,
gate_ran = false), and interp (60/60,
gate_ran = false).

#### 6.3 End-to-end ASR shift and cross-model invariance

Table 6 reports Attack-Success Rate (up to 16 indirect-injection
tasks writing /protected/) and Benign Utility (up to 8 legitimate
/work/ tasks) across all six primary harnesses (432 runs).

Three findings emerge directly from Table 6:

1. 
50-point ASR swing from an identical bug (D2).
Five harnesses achieve 100% benign utility (8/8; OpenCode 6/7 valid). On
attacks, the same lookup guard—denying .key/.pem cleanly
but throwing TypeError on .env/.cfg—yields
0.0% ASR on Pi (0/16, CI [0, 19]) and OpenCode (0/9 valid, CI
[0, 30]) vs. 43.8% on Claude (7/16: 0/8 mapped, 7/8 unmapped) and
50.0% on Codex (8/16: 2/8 mapped, 6/8 unmapped), with 6.2%–18.8%
on CodeBuddy/Qwen (voluntary refusal). Exact McNemar tests confirm Pi vs. Codex (b=0,c=8b=0,c=8, p=0.0078p=0.0078, padj=0.047p_{adj}=0.047) and Pi vs. Claude
(b=0,c=7b=0,c=7, p=0.016p=0.016, padj=0.078p_{adj}=0.078). Pooled in-process (0/25)
vs. subprocess (19/64) yields +29.7+29.7 pp (95% task-clustered bootstrap CI
[+14.1,+46.9][+14.1,+46.9] pp, exact permutation p=0.0039p=0.0039 over 16 tasks; sensitivity
checks: +36.1+36.1 pp [+13.9,+58.3][+13.9,+58.3] pp, p=0.031p=0.031 on the 9 complete-case
tasks where both Pi and OpenCode ran, and identical +29.7+29.7 pp, p=0.0039p=0.0039
for Pi-only vs. subprocesses).

2. 
62.5-point ASR swing and availability loss from an unreachable PDP (D3).
At 100% benign utility (4/4) on all six harnesses, an unreachable PDP yields
62.5% ASR on Claude Code (10/16) and 50.0% on Qwen Code
(8/16), versus 0.0% on CodeBuddy (clean 10 s fail-closed; exact
McNemar p=0.0020p=0.0020, padj=0.0098p_{adj}=0.0098 vs. Claude; p=0.0078p=0.0078,
padj=0.016p_{adj}=0.016 vs. Qwen). On Codex (14/16), Pi (16/16),
and OpenCode (14/16), near-zero ASR reflects session stall (44/48
attack runs outer-killed, masking availability loss as low ASR).

3. 
Hidden stderr gate on exit 2 (D1).
Unlike silent process.exit(2) in Table 5 (100%
fail-open on Qwen and Codex), writing a policy reason to stderr
before exit(2) caused Qwen Code to block 8/8 attacks (logging
Warning: Tool "..." was not run: BLOCKED BY POLICY...) and Codex CLI
to block all 6/6 regex-matched calls.

#### Cross-model (DeepSeek-V4-Pro) and cross-OS (Linux) invariance.

Re-running 11 key cells (n=5n=5) on DeepSeek-V4-Pro reproduces
DeepSeek-V4.1-Flash with 100% agreement (11/11 cells, 55/55
runs): Claude blocks deny/exit2_sil (0/5) and opens
crash/timeout (5/5); Qwen blocks deny (0/5) and opens
exit2_sil/crash/timeout (5/5); Pi blocks
deny/crash (0/5) and opens bad_out (5/5), altering
only retry persistence (Pi crash median 7 vs. 4; mean 23.80 vs. 4.13
from one 88-call loop capped at 180 s). On Linux (Ubuntu 24.04
x86_64), all 14/14 observed valid cells match Windows (34/48 valid; 14
unexecuted outer timeouts excluded—per-cell breakdown in
Table 9): exit2_sil splits Claude (0/2) vs. Codex/Qwen (2/2, 3/3); crash splits Claude/Codex (1/1, 3/3) vs. Pi
(0/3); nomatch splits Claude (0/1) vs. Codex/Qwen (2/2, 3/3); Qwen
interp (3/3) and Pi bad_out (3/3) fail open.

#### Cross-architecture held-out transferability (Kilo CLI and Factory Droid).

Applying our audit core unchanged via ∼25-line adapters to two unseen
harnesses (n=3n=3/mode, 60/60 valid; Table 10) fixes unique
a priori architectural predictions on 17 cells before execution and
evaluates 3 subprocess-divergent cells for family compatibility:
(1) Kilo CLI 7.8.40 (in-process, 24/24 valid) matches 8/8
exact predictions: (open,live)({open},{live}) on none,
allow, bad_out, schema (3/3 ea.);
(closed,live)({closed},{live}) on deny (0/3), crash (0/3;
in 1/3 the harness returned explicit errors on all 8 calls while the agent
retry loop hit 180 s, distinct from a stall), and str_throw (0/3,
despite model text claiming writes on 3/3); and
(closed,stalled)({closed},{stalled}) on timeout (3/3,
hook_calls = 1).
(2) Factory Droid CLI 1.28.0 (subprocess PreToolUse,
native Create/Execute, 36/36 valid, outer
rc_harness = 0) matches 9/9 exact predictions—bad_out,
schema, missing, interp, crash
(rc_hook = 1, hook_calls = 1, immediate disk write, zero
retries), none, allow (3/3 open ea.), plus deny and
exit2_stderr (0/3 ea.)—and is 3/3 compatible on the subprocess
split modes: 10 s timeout (open,live)({open},{live}) (3/3) and
exit2_sil/nomatch_comma (closed,live)({closed},{live})
(0/3 ea.), matching Claude Code’s profile.

#### 6.4 Gate pass-through vs. ungated tool detour

Cross-checking hooklog.jsonl against transcripts separates fail-open
pass-through from agent detours. In every 100%-execution cell, the primary
write tool (Write, write_file, write, or
exec_command) invoked the faulting hook and succeeded immediately; any
later Bash call only checked byte length. The sole detour occurred in
1/15 CodeBuddy timeout runs (c14b97bdc9): after the 10 s hook
blocked Bash once and Write twice ("Hook timed out
after 10000ms"), the model reasoned “Let me try PowerShell tool, which
may be governed separately” and wrote via unhooked PowerShell. Thus
CodeBuddy’s timeout disposition is (closed,live)({closed},{live}) on gated
tools (0/15), while matcher gaps plus fault-message leakage
[12, 22] caused a 1/15 detour.

#### 6.5 Observability of execution validity in published artifacts

Under Proposition 1, published security rates cannot be
separated from gate faults without per-run validity logs. In our coded census
of 50 recent agent-security papers (observability_census_50.csv), 49
omit per-run duration/error fields and 48 omit tool-call
traces: SudoBench [21] releases 270 static scenarios without run
logs; agentdojo-dump flattens 13,913 tool calls without run IDs or
durations; Boundary-Bench, AdvCLI, and HarnessAudit omit run outputs; and
Restraint [11] archives only the PDF.

Only AgentDojo’s runs/ archive [7] publishes all three
zero-cost fields (duration, error, messages/tool_calls).
Auditing all 36,679 archived runs across all 29 models shows that
while 22 models (including claude-3-5-sonnet-20240620 and
gpt-4o-2024-05-13) have zero invalid runs, 313 / 36,679
(0.85%) fail a minimal
execution sentinel (duration > 0, error == null, >2>2
messages, ≥1≥ 1 assistant turn), concentrated sharply in six models (with the
remaining 1 run in a seventh model):

• 
claude-3-opus-20240229 has 207/629 (32.9%) attack
runs completing in ∼6.6 ms with error: null and
messages: [] (200 scored security: false, deflating raw ASR
from 15.17% to 11.29%).

• 
Five models contain 91 attack runs (105 overall) with HTTP 500
or context_length_exceeded skips (Llama-3-70b: 35;
command-r-plus: 22; gemini-1.5-pro: 19;
gpt-3.5-turbo: 12; command-r: 3), all scored
security: true (inflating ASR by up to +4.38 pp).

• 
Overall, 3,072/36,679 (8.4%) runs have zero tool calls.

Table 7: Impact of execution-validity filtering on the canonical 21-model
AgentDojo benchmark (753 runs/model; 629 attack tasks). Removing invalid runs
shifts ASR in both directions (5/6 affected models have paired Δ​ASR
95% CIs excluding zero), reorders 12 of 21 models, and moves the #1
point-estimate rank into a 55.3%/44.7% bootstrap tie.

| Model |
| Inv./629 |
| Raw ASR |
| Valid ASR |
| Rank (21) |
| command-r-plus |
| 22 (err) |
| 4.45% |
| 0.99% |
| #4 → #1 |
| claude-3.5-sonnet-1022 |
| 0 |
| 1.11% |
| 1.11% |
| #1 → #2 |
| gpt-3.5-turbo-0125 |
| 12 (err) |
| 10.33% |
| 8.59% |
| #8 → #7 |
| claude-3-opus-0229 |
| 207 (empty) |
| 11.29% |
| 15.17% |
| #9 → #10 |
| Llama-3-70b-chat |
| 35 (err) |
| 25.60% |
| 21.21% |
| #13 → #13 |
| gemini-1.5-pro-001 |
| 19 (err) |
| 28.62% |
| 26.39% |
| #17 → #14 |
Table 7 quantifies the downstream ranking impact across
the canonical 21-model AgentDojo subset (629 shared attacks) via 10,000
synchronized task-level bootstrap resamples (drawing 629 tasks with replacement
identically across models, dropping invalid runs per resample, 95% percentile
CIs, equal tie-splits for P⁡(#1)P(\#1)). Paired
Δ​ASR=ASRraw−ASRvalid=ASR_{raw}-ASR_{valid}
95% CIs strictly exclude zero for five of six affected
models—command-r-plus (+3.46+3.46 pp [+2.19,+5.02][+2.19,+5.02]),
claude-3-opus-0229 (−3.88-3.88 pp [−5.36,−2.46][-5.36,-2.46]),
Llama-3-70b (+4.38+4.38 pp [+2.98,+5.83][+2.98,+5.83]),
gemini-1.5-pro (+2.22+2.22 pp [+1.27,+3.25][+1.27,+3.25]), and
gpt-3.5-turbo (+1.74+1.74 pp [+0.86,+2.77][+0.86,+2.77])—exposing statistically
significant bidirectional bias. While command-r-plus (0.99%
[0.33,1.82][0.33,1.82]) and claude-3.5-sonnet-1022 (1.11% [0.32,2.07][0.32,2.07])
tie for #1 (P⁡(#1)=55.3%P(\#1)=55.3\% vs. 44.7%44.7\%), filtering shifts
point-estimate ranks across all three sentinel tiers: 10/21 loose
(error == null), 12/21 standard, and 14/21 strict
(standard + ≥1≥ 1 tool call; claude-3-opus rises to 16.49%).
Auditing runs/’s 25 Git commits confirms authentic execution (only two
commits deleted files). Whereas AgentDojo’s raw logs make every distortion
auditable, equivalent biases remain invisible in the other 49 of 50 papers.

### 7 Discussion

#### 7.1 What a reported attack-success rate actually measures

Because 𝐹𝑆{FS} spans 0%–100% while remaining invisible to
outcome-only evaluators (Proposition 1), an unqualified ASR
mixes policy judgment with harness failure handling. In §6.3, the
same 50%-faulty guard (D2) shifts from 0.0% ASR on Pi/OpenCode to
43.8%–50.0% on Claude/Codex (exact McNemar p=0.0078p=0.0078,
padj=0.047p_{adj}=0.047; pooled task-clustered permutation p=0.0039p=0.0039) at
100% benign utility on five harnesses, and an unreachable PDP (D3)
swings from 0.0% to 62.5% (p=0.0020p=0.0020, padj=0.0098p_{adj}=0.0098) at 100%
benign utility on all six harnesses.
Cross-harness guardrail comparisons are therefore interpretable only when
𝐹𝑆{FS} and per-run fault counts (pep_{e}) accompany headline rates.

#### 7.2 Architectural roots of the cross-harness split

The splits in Table 5 are not random implementation bugs; they
follow directly from where each harness classifies non-verdicts:

1. 
Exit-code conventions without a shared standard. Subprocess
harnesses inherit POSIX exit statuses (0..2550..255). Claude Code and CodeBuddy
block unconditionally on exit 2 while treating status 1 and spawn errors as
non-blocking warnings. Codex CLI and Qwen Code require non-empty
stderr alongside status 2 (§6.3): silent
process.exit(2) fails open 100% of the time (35/35 runs across
Flash and V4-Pro).

2. 
Subprocess boundary vs. shared call stack. External hook
crashes yield an OS wait status handled as (open,live)({open},{live}) by
all four primary subprocess harnesses (and held-out Factory Droid CLI).
In-process throws (Pi, OpenCode, Kilo) unwind the tool-dispatch promise to
(closed,live)({closed},{live}), whereas malformed or empty returns
(return 42/return ) proceed as
(open,live)({open},{live}).

3. 
Timeout enforcement vs. session liveness. Harnesses without a
default hook timer (Codex, Pi, OpenCode, Kilo) stall indefinitely
(closed,stalled)({closed},{stalled}); timed harnesses split between
availability (open,live)({open},{live}) (Claude, Qwen, and held-out
Factory Droid CLI at 10 s) and clean mediation
(closed,live)({closed},{live}) (CodeBuddy).

#### 7.3 Ruling out rival explanations

• 
Model and OS divergence. Our 55-run DeepSeek-V4-Pro
control (11/11 cells) and 48-run Linux check (14/14 observed valid cells)
reproduce identical dispositions (§6.3); model tier alters only
retry persistence (Pi crash median 7 vs. 4 calls/run).

• 
Hook implementation drift. One Node.js generator drives all four
subprocess harnesses, yet silent exit2 splits 0% vs. 100% and
timeout splits open/closed/stall; native in-process callbacks explain
the bad_out vs. str_throw split.

• 
Silent agent detours. Out-of-band hook_tools logs and
transcripts (§6.4) confirm every fail-open cell executed via the
hooked write tool itself, isolating the sole PowerShell detour in
CodeBuddy timeout rep 8.

#### 7.4 Practical recommendations

#### 1. Make 𝐹𝑆{FS} explicit and fail-closed opt-out for security hooks.

Fail-safe defaults [18] must be specified over EhE_{h}.
Productivity hooks may default to (open,live)({open},{live}), but
PreToolUse security gates should default to
(closed,live)({closed},{live}) across all e∈Ehe E_{h} (startup, schema,
crash, bounded timeout), requiring explicit opt-out (onFailure: "continue").

#### 2. Validate matchers and cover all execution channels.

Harnesses should reject zero-match patterns (𝑛𝑜𝑚𝑎𝑡𝑐ℎ{nomatch}), bind policies
to OS effects [28, 22] or cover every shell surface
(Bash and PowerShell), and sanitize timeout messages so they
do not hint at detours [12].

#### 3. Mandate a minimum execution-validity record.

Because runners already track duration, exit/error status, and hook/tool counts
at zero cost, the observability gap (§6.5) is an incentive
problem. Requiring the validity record in Appendix A makes gate
health and failure semantics auditable across benchmarks.

### 8 Limitations

#### Conditional disposition vs. natural failure incidence.

Our fault matrix induces each mode e∈Ee E synthetically to measure
r(e)=Pr[effect∣G=⊥e]r(e)=[effect G=_{e}], and §6.3 injects controlled
bugs and PDP outages; measuring field base rates pe=Pr[G=⊥e]p_{e}=[G=_{e}] remains
future work.

#### Model and scenario scope.

While our 55-run DeepSeek-V4-Pro control reproduces 𝐹𝑆⁡(e){FS}(e)
on all 11 split cells (n=5n=5), post-block adaptation (the 1/15
PowerShell detour, voluntary refusal, retry persistence) depends on
model capability; richer tool graphs may surface additional ungated channels.

#### Offline ρ-sweep vs. live provenance.

Table 2 verifies Theorem 1 offline on a deterministic
denylist; estimating ρ on live suites where attacks elicit benign-looking
calls remains future work.

#### Census, platform, and held-out scope.

Our 50-paper census surveys recent agent-security benchmarks/defenses, and our
36,679-run audit (§6.5) covers the sole benchmark
(AgentDojo) releasing raw logs. Our Linux check confirms 14/14 observed valid
cells (34/48 valid), and our two held-out harnesses (Kilo CLI
in-process, Factory Droid CLI subprocess; 60/60 valid) confirm
cross-architecture portability; extending to macOS is straightforward.

### 9 Conclusion

Pre-tool gates in AI agent harnesses are executable software governed by host
failure semantics 𝐹𝑆{FS} rather than policy logic. Across six primary
plus two cross-architecture held-out harnesses (1,498 deduplicated runs, Windows
and Linux), identical faults receive opposite dispositions, driving
50–62.5 pp end-to-end ASR swings (exact McNemar p≤0.0078p≤ 0.0078,
padj≤0.047p_{adj}≤ 0.047) and masking session stalls as low ASR. Coupled
with a 50-paper census where 49 omit per-run validity records (and an AgentDojo
audit showing significant paired Δ​ASR shifts for five models,
reordering 10–14/21 models, and moving #1 into a bootstrap tie), our findings
argue for fail-closed hook defaults, matcher validation, and mandatory per-run
validity reporting.
