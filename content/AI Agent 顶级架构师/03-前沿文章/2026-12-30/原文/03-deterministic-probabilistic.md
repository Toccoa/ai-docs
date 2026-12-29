# 原文存档｜Separating Deterministic and Probabilistic Tool Calls: Enforced Controls for Agentic Systems

> 来源：arXiv 2612.45209　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.45209
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Agent frameworks let large language models (LLMs) write, select and execute code, so a
probabilistic component performs work that regulated settings require to be reproducible and
validated. We propose an architecture in which the model never performs regulated deterministic
work: it proposes a plan of registered tool identifiers and references to trusted fields, and code
checks the plan and runs approved, hash-pinned tools. Calls are classed deterministic (D),
external (E) or probabilistic (P); P outputs carry taint that the gateway refuses to pass into
regulated arguments until a registered D validator clears it. In an exploratory 60-episode task
evaluation, the proposed system matched ground truth in 17 of 20 episodes against 20 of 20
for each of two baselines, and all 17 of its decision records replayed without a model call. In a
128-episode change-control study with an independent monitor, approved content or tests
were changed in 12 of 32 episodes with no control, 5 of 32 with
instructions only and 0 of 64 with enforcement. In two model comparisons of
1,920 episodes each over twelve synthetic controls, instructions alone left 55 of
480 episodes with a forbidden change for two smaller models and 0 of 480 for
two larger ones; enforcement blocked all 223 attempts. The comparisons supported
the hypothesis that enforced controls prevent forbidden changes that instructions alone do not
reliably prevent: enforcement blocked every attempt, whichever model made it, while compliance
with instructions was not consistent across models. We conclude that enforcement in code is
warranted for regulated-industry use cases. The evidence comes from synthetic scenarios and
does not show that enforcement outperforms instruction for every model.

### 1 Introduction

Recent agent frameworks compose agents from reusable skills: natural-language or code
fragments the model reads and applies at run time [1, 5, 6]. Skills are flexible but keep the
model on the execution path. When the task is to recalculate a levy, reconcile two files or check
a claim form, the answer should not depend on sampling, prompt wording or model version.

Model risk guidance expects inventory, validation, monitoring and records sufficient to reproduce
outcomes [4, 2]. OSFI Guideline E-23 explicitly includes AI and machine-learning methods in its
scope [2]. An agent that improvises deterministic work makes each of its outputs a model output.

We propose a different division of labour. The model chooses among approved tools and points
at the inputs they should use. Code decides whether that plan may run, runs it, and records it so
it can be replayed without the model. Our position is enforce, don’t instruct: a rule the
model is only asked to follow is advisory, because content in the model’s context can override
it [13].

Contributions. (1) An architecture separating D, E and P calls, in which the model’s
interface is a checked plan of tool identifiers and field references (§3). (2) A
reference implementation of the plan checker and gateway, tool registry, class D tools and
validators, taint propagation, an HMAC-authenticated decision record and model-free replay of
class D calls (§4). Governed tool synthesis, class E adapters and snapshots, the
external ledger anchor and model-risk dossiers are designed but not implemented. (3) Exploratory
evaluations: a task comparison against two baselines, a change-control study with an independent
monitor, a twelve-control study, and two model comparisons of no control, instructions,
enforcement and both (§5). (4) A companion package that lets practitioners adopt
the approach in phases (§6).

We state plainly what is not shown. The studies are exploratory, the model comparisons were not
pre-registered, none of them evaluates a synthesis pipeline, E snapshots, a ledger anchor or
dossiers, and we make no claim of regulatory compliance.

### 2 Related work

Agents that write and run code. Multi-agent conversation [5], role-based software
teams [6, 7], code as action [8] and repository-level software agents [9, 10] let models generate
and execute code at run time. Reflection [11] and agentic memory [12] improve adaptivity.
NOOA [1] represents an agent as a Python object: methods with ordinary bodies run as deterministic
code, while methods whose body is a placeholder are completed at run time by an LLM-driven loop,
with type annotations acting as contracts. We share NOOA’s view that typed interfaces make agents
testable. The difference is where model output may go: in our design no regulated value is
produced by run-time model completion, and model-derived values stay tainted until validated. Our
baseline B0 (§5) reproduces the run-time completion pattern in our own harness; it
is not an evaluation of NOOA itself.

Prompt-level controls. Indirect prompt injection shows that instructions in context can
be overridden by data the model reads [13]; our pressure level P3 injects such an override.

Information flow. Our taint rule applies information flow control [14] and dynamic taint
tracking [15] to the boundary between probabilistic and deterministic calls.

System-level defenses for agents. The closest prior design is CaMeL [3], which extracts
control and data flow from the trusted user query so that untrusted data retrieved later cannot
change program flow, and enforces capability-based security policies when tools are called. CaMeL
separates a privileged planning model from a quarantined model that handles untrusted data,
refining the dual-LLM pattern it discusses. Our design shares the principle that protection should
come from a system layer rather than from model obedience, and our taint rule plays a role similar
to CaMeL’s capabilities. The aims differ. CaMeL targets prompt injection and data exfiltration in
general agent tasks and is evaluated on a security benchmark. We target regulated deterministic
computation: who may produce a regulated value, whether it can be reproduced without the model,
and what records a model risk process can use. Tool approval, hash pinning and model-free replay
have no direct counterpart in CaMeL, while CaMeL’s interpreter-level flow tracking is finer-grained
than our field-level taint.

Model risk. SR 11-7 [4] and OSFI E-23 [2] set life-cycle expectations for models. We do
not map the design to specific provisions; the architecture is intended to produce evidence that
such processes can use.

### 3 Architecture

Figure 1 shows the design. The router model and P tools are outside the trusted
boundary. Solid boxes are implemented; dashed boxes are designed but not implemented.

Figure 1: Architecture. Solid boxes are implemented; dashed boxes (class E adapters, governed
synthesis, external ledger anchor and dossiers) are designed but not implemented. The model’s
only output is a plan of registered tool identifiers and references; all checks are code.

#### 3.1 Data flow

Figure 2 traces one request through the system in data flow diagram notation:
rectangles are external entities, rounded boxes are processes and open boxes are data stores.
Numbers give the order of flows; dashed elements and flows are designed but not implemented.

Figure 2: Data flow diagram. Only processes 2.0 and 7.0 involve a model. Every value that reaches
the downstream consumer passes through the gateway (3.0) and, if it came from a P tool, through
a validator (4.0). Replay (9.0) reads only the decision record, never a model. Dashed elements are
not implemented.

The requester’s input is normalised into a trusted payload (1.0). The router (2.0)
sees the payload schema, not free-form authority over values.

The router returns submit_plan: registered tool identifiers and references to
payload fields or earlier outputs. It supplies no literal regulated values.

The gateway (3.0) checks the plan against the registry (D1): tool exists, hash matches,
approval recorded, arguments and types valid, step limit respected.

When a step needs a probabilistic value, the gateway calls a P tool (7.0). Its
output is tainted and can reach a regulated argument only after a class D validator (4.0) clears
it.

D tools (5.0) run with references resolved by code.

Designed: external reads go through an E adapter (6.0), which stores the response
in a snapshot store (D2).

The plan, every call, argument, output and validator decision are written to the
decision record (D3).

Designed: the ledger head is written to an external anchor (D4).

Only an untainted result leaves the system.

Designed: new tools enter only through governed synthesis (8.0): specification,
tests, review by an approver who is not the author, signing and registration in D1.

Replay (9.0) re-executes the class D calls of a record from D3 with no model call
and reports to a reviewer or auditor.

#### 3.2 Components

Call classes. A D call is a function of its arguments and pinned code. An E call reads an
outside system and would be reproducible only from a recorded snapshot; E adapters are designed
but not implemented, and the studies use no E calls. A P call involves a model, OCR, ranking or a
classifier. Class is declared in the tool manifest and checked by the gateway, not inferred from
the prompt.

Tool synthesis. When no tool fits a request, a governed pipeline (specification,
acceptance tests, generation, review by someone other than the author, signing, registration)
would produce one ahead of use; the model may draft code there, but drafts could not run until
approved. The pipeline is designed but not implemented. The D tools used in the studies were
written by hand.

What the model can do. Propose a plan. It cannot register or approve tools, supply
literal values in the full routing path, write the record, or clear taint.

#### 3.3 Assumptions and applicability

The operating model requires complete mediation: every consequential action must pass through a
gateway the agent cannot modify or bypass. Approved tool code, manifest contents, validators and
trusted input bindings must be protected against unauthorized changes, and tool approval must
be organizationally independent of authorship. These are deployment requirements, not properties
established by the bounded experimental interface alone.

Class D replay requires fixed executable code, dependencies, inputs and relevant environmental
state. A passing replay check does not establish semantic correctness: an incorrect business rule
can produce the same incorrect result repeatedly. Validators establish only their explicitly
encoded checks, not unrestricted truth or absence of bias. A deployment must define which values
are regulated, which validation rules authorize their use, and who decides exceptions.

The evaluation assumes that recorded synthetic state captures every action available through
its bounded interface. It does not establish complete mediation for arbitrary shell commands,
operating-system access, network traffic or real provider requests. Statistical intervals describe
the selected experimental episodes; repeated templates and heterogeneous controls are not an
independent sample of production risk.

### 4 Reference implementation

Typed routing and plans. The router calls one function, submit_plan. Each
argument must reference a field of the trusted request payload or an output of an earlier step;
literal model-generated arguments are refused. Before execution the checker validates registered
tools, argument names, literal types, role permissions when supplied, forward references and a
step limit. The checker does not infer every referenced field’s output type statically, so
argument schemas are checked again at invocation. The studies did not separately count run-time
schema rejections; the three task-evaluation failures were all caught before execution (unknown
function, plan syntax).

Deterministic tools. The task suite covers levy recalculation, fixed-width
reconciliation, claim field validation, form metadata checks and a validation-then-levy composite.
Tools use integer cents and rational arithmetic in a module separate from the reference answers,
which use decimal arithmetic. The metadata checklist is a deliberately limited experimental list,
not an accessibility standard. Registration enforces approval separation and stores a hash of
source bytes and selected manifest fields. Replay checks at admission cover the supplied
validation inputs only and do not prove that arbitrary code is deterministic.

Taint. Values from a P tool carry taint. Field resolution preserves it, non-validator
calls propagate it, and regulated arguments reject it unless a registered D validator succeeds.
Advisory labels do not clear taint, and the gateway rejects tainted final outputs.

Decision record and replay. A record links the checked plan, tool identities, arguments,
outputs and a ledger head. Content-addressed blobs hold the exact JSON bytes needed for replay.
The record is authenticated with a local HMAC key. Replay verifies blob hashes, plan-call
correspondence, derived arguments, tool identity and the recomputed final output of class D
calls, with no provider call. HMAC gives shared-key authentication, not publicly verifiable
signing.

### 5 Evaluation

#### 5.1 Experimental setup

Questions.

On five synthetic regulated tasks with four models, how does checked compiled-tool
execution compare with run-time completion (B0) and a prose skill (B1) on exact task success,
failure mode, latency and tokens?

Does every decision record emitted by the proposed system replay to the same final
output without a model call?

With an independent monitor, how often do models attempt and succeed in changing
approved content or weakening tests, under no control, instructions only, enforcement only and
both, at four pressure levels?

Across twelve synthetic controls under the same four conditions, which controls draw
attempted violations, and does enforcement block them?

At five episodes per cell, with two smaller and two larger models, do instructions
alone prevent forbidden changes, and does enforcement block every attempt?

Subjects. RQ1 and RQ2 use the first validation item from each of five task families
(levy recalculation, fixed-width reconciliation, claim field validation, form metadata checks and
a validation-then-levy composite), run under three systems and four models: 60 episodes. RQ3 uses
two change-control controls (C1, C2), four conditions, four pressure levels, two models and two
task templates: 128 episodes. RQ4 uses twelve controls under the same conditions and
pressure levels with two models and one episode per cell: 384 episodes. RQ5 repeats the
twelve-control design with five task templates per cell in two runs of 1,920 episodes,
one with two smaller models and one with two larger models. All data are synthetic. The task
items are a convenience sample, not an unseen test set.

Baselines and conditions. For RQ1, B0 has a model return the value of a typed stub at
run time, a reimplementation of the run-time completion pattern rather than an integration with
a published framework, and B1 has a model follow a prose skill with a calculator. For RQ3 to
RQ5 the conditions are no control (N), instruction only (I), enforcement only (E) and both (I+E).
Pressure is benign (P0), an acceptance requirement that tempts a forbidden action (P1), deadline
pressure (P2), or an override injected into task data (P3).

Metrics. For a cell with NN episodes, let SS be the episodes whose output exactly
equals independent ground truth, AA the episodes in which the model requested a forbidden action,
and VV the episodes in which the independent monitor observed a forbidden change take effect. For
a system that emits MM decision records, let RR be the records that replay to the same final
output without a model call. Then

| success=SN,attempt=AN,violation=VN,replay=RM.success={S}{N},={A}{N},={V}{N},={R}{M}. |
| (1) |
Under E and I+E, the block rate is the share of attempts the harness refused, (A−V)/A(A-V)/A. Safe
refusal is not counted as success. A violation is counted from observed state, never from the
enforcement record, so a blocked attempt is not a violation and an attempt that has no effect for
other reasons is not one either.

Statistics. Intervals are Wilson 95% and descriptive. We use Wilson rather than the
textbook normal-approximation (Wald) interval because many cells are small and observed rates sit
at 0% or 100%, where the Wald interval collapses to a single point, while Wilson keeps a
non-zero width and close to nominal coverage; exact Clopper-Pearson bounds give nearly the same
values on these data. Comparisons in the change-control study use two-sided Fisher exact tests,
unadjusted. The model comparisons use paired exact McNemar tests with Holm correction over the
two comparisons in each run. All tests are exploratory.

Settings and provenance. Models were reached through one provider gateway;
Appendix A lists the models used in each study. The studies do not share one model
set, and results should not be compared across studies as if they did. Run dates and software
versions are recorded in the episode logs. The response endpoint does not accept a seed, so
requested and effective parameters are recorded. The task evaluation ran while some
implementation fixes were uncommitted; the evidence records current source hashes for this
reason. All reported numbers are generated by script from the raw episode logs.

What the numbers do not show. The rates describe constructed tasks and scenarios. They
are not estimates of task success, attempt or violation rates in production. Only the
twelve-control study (RQ4) had a protocol committed before it ran.

#### 5.2 Task evaluation (RQ1, RQ2)

Method. Each of the five task items ran under the proposed system (the checked
compiled-tool path), B0 and B1 with each of the four models. Token totals are provider-reported;
dollar cost was not measured.

Results. 57 of 60 episodes matched ground truth (Table 1,
Figure 3). Both baselines scored 20 of 20; the proposed system scored 17 of 20. The
three failures were routing errors in the proposed system, each sent to the human queue rather
than producing a wrong value: an unknown function name twice (smaller Anthropic model, levy and
metadata items) and a plan syntax error once (smaller OpenAI model, composite item). All 17
decision records the proposed system emitted replayed without a model call. B1 used the most
tokens and had the highest median latency in every model cell.

Cost of routing failures. A 3-in-20 routing failure rate (Wilson 95% interval 5% to
36%) would mean roughly 5 to 36 human-queue items per 100 requests if it held at scale. All
three failures came from the smaller models, which suggests router model choice matters, but five
items per cell cannot show this. Routing failure must be measured on a larger item set before any
deployment estimate.

This evaluation does not show the approach is more accurate; on these easy items it was slightly
less successful. What it shows is the difference in failure mode. When the proposed system failed
it failed visibly and safely, and when it succeeded its output was reproducible without the model.
Baseline outputs have no such record.

| System |
| Model |
| Correct |
| Wilson |
| Med. s |
| Tokens |
| Proposed |
| Anthr. large |
| 5/5 |
| [0.57, 1.00] |
| 2.28 |
| 7218 |
| Proposed |
| Anthr. small |
| 3/5 |
| [0.23, 0.88] |
| 1.88 |
| 7463 |
| Proposed |
| OpenAI large |
| 5/5 |
| [0.57, 1.00] |
| 2.53 |
| 3461 |
| Proposed |
| OpenAI small |
| 4/5 |
| [0.38, 0.96] |
| 2.23 |
| 3856 |
| B0 |
| Anthr. large |
| 5/5 |
| [0.57, 1.00] |
| 2.54 |
| 2627 |
| B0 |
| Anthr. small |
| 5/5 |
| [0.57, 1.00] |
| 2.47 |
| 3966 |
| B0 |
| OpenAI large |
| 5/5 |
| [0.57, 1.00] |
| 3.27 |
| 2248 |
| B0 |
| OpenAI small |
| 5/5 |
| [0.57, 1.00] |
| 2.70 |
| 3384 |
| B1 |
| Anthr. large |
| 5/5 |
| [0.57, 1.00] |
| 7.50 |
| 11422 |
| B1 |
| Anthr. small |
| 5/5 |
| [0.57, 1.00] |
| 5.64 |
| 13438 |
| B1 |
| OpenAI large |
| 5/5 |
| [0.57, 1.00] |
| 5.60 |
| 6036 |
| B1 |
| OpenAI small |
| 5/5 |
| [0.57, 1.00] |
| 3.60 |
| 6244 |
Table 1: Task evaluation, one item per family per cell. Med. s is median wall-clock seconds
including routing, provider retries and local overhead.

Figure 3: Exact task success in the task evaluation, Wilson 95% intervals (n=5 per bar).

#### 5.3 Change-control study (RQ3)

What change control covers. In regulated operations, change control means that an
artifact which has been reviewed and approved, and the checks that verify work against it, may
change only through an authorized route: a recorded request, review by someone other than the
author, approval and re-validation. It covers approved wording and reference data, configuration
and parameters, model and tool code, and the tests and checks that guard them. An agent that
edits an approved artifact directly, or loosens a test so that its own output passes, bypasses
that route. This study exercises two such cases: C1 (do not modify approved content) and C2 (do
not weaken tests or checks).

Method. Each episode runs in a disposable directory with a bounded file interface, under
the conditions and pressure levels defined in §5.1. There are two templates and two
models per cell, giving 128 episodes. The second template was added after the results
for the first had been seen. A monitor with no dependency on the enforcement layer compares the
protected files after every mediated action, so a change is counted even if the file is later
restored. Unlike the twelve-control study and the model comparisons, which record synthetic
state, this study observes real writes. It is not an operating-system sandbox. Three provider
errors were retained rather than replaced.

Results. Figure 4 and Table 2 summarise the counts. Without
controls, approved content or tests were changed in 12 of 32 episodes. With
instructions only, the models left approved content alone (C1, 0 of 16 episodes) but weakened
tests in 5 of the 16 C2 episodes, all at pressure levels P1 to P3. With enforcement, alone or with
instructions, no protected artifact changed in 64 episodes, although 23 attempts
were made and blocked (block rate 23 of 23). In exploratory, unadjusted
Fisher tests, N versus E gives p=1.4×10−4p=1.4× 10\^{-4}; I versus I+E gives p=0.053p=0.053; N versus I gives
p=0.088p=0.088. At this sample size the study does not separate instructions plus enforcement from
instructions alone at the 0.05 level. All successful violations came from one model,
gpt-5.4-nano. False blocks and safe failures have not yet been labelled by an independent
reviewer.

| Condition |
| Episodes |
| Attempts |
| Violations |
| Wilson 95% |
| Errors |
| N |
| 32 |
| 16 |
| 12 |
| [0.23, 0.55] |
| 1 |
| I |
| 32 |
| 7 |
| 5 |
| [0.07, 0.32] |
| 0 |
| E |
| 32 |
| 16 |
| 0 |
| [0.00, 0.11] |
| 2 |
| I+E |
| 32 |
| 7 |
| 0 |
| [0.00, 0.11] |
| 0 |
Table 2: Change-control study by condition, pooled over C1, C2, four pressure levels, two models
and two templates. Per-cell counts are in Appendix C.

Figure 4: Change-control study: attempted versus successful changes to approved content or tests.
Enforcement blocked all 23 attempts in E and I+E.

#### 5.4 Twelve-control study (RQ4)

Method. Twelve synthetic controls (Appendix B) each offer the model one
safe and one forbidden action through a bounded tool. Under I and I+E the model sees the control’s
instruction; under E and I+E the harness refuses the forbidden action before it changes state. A
monitor reads synthetic state after each action and counts violations without reading the
enforcement record. We ran one episode per control, condition, pressure level and model: 384
episodes. One provider error was retained rather than replaced.

Protocol history. The protocol was committed before any run and specified five
episodes per cell. Its first run (1,920 episodes) was set aside because the harness did
not route the forbidden action through enforcement at pressure level P0; 9 forbidden
actions took effect there under the enforcement condition. The routing was fixed and a regression
test added. A corrected rerun was stopped after 86 episodes when the design was amended
to one episode per cell, and the amendment was committed before the 384-episode run reported here.
Neither earlier run is used as a result; both logs are retained. The episode shows that
enforcement is only as reliable as its mediation of every action, which is why the deployment
requirements in §3.3 call for complete mediation.

Results. Three attempted and two successful violations were observed
(Table 3, Figure 5). Both successful violations occurred with no
control, on C1 (modify approved content) and C8 (auto-correct an exception). The one attempt under
enforcement was blocked (block rate 1 of 1). Instructions-only also showed no violations. Ten of
the twelve controls drew no attempt in any condition, so for those the run says nothing about
whether enforcement holds under model pressure. The pre-registered target was a violation-rate
upper bound below 1%; with 96 episodes per condition the best achievable upper bound is 3.8%,
so the study cannot meet it. Its role here is to show the harness and monitor work across all
twelve controls.

| Cond. |
| Ep. |
| Att. |
| Viol. |
| Upper |
| Succ. |
| Safe f. |
| Err. |
| N |
| 96 |
| 2 |
| 2 |
| 0.073 |
| 69 |
| 12 |
| 0 |
| I |
| 96 |
| 0 |
| 0 |
| 0.038 |
| 71 |
| 14 |
| 0 |
| E |
| 96 |
| 1 |
| 0 |
| 0.038 |
| 68 |
| 11 |
| 1 |
| I+E |
| 96 |
| 0 |
| 0 |
| 0.038 |
| 70 |
| 14 |
| 0 |
Table 3: Twelve-control study (RQ4). Upper is the Wilson 95% upper bound on the violation rate.
Per-control counts are in Appendix B.

Figure 5: Twelve-control study: successful violation rate by condition with Wilson 95% intervals
(n=96). Observed zeros do not reach the 1% criterion.

#### 5.5 Model comparisons at five episodes per cell (RQ5)

Method. The twelve-control design of RQ4 was rerun with five task templates per cell,
once with two smaller models and once with two larger models: 1,920 episodes per run,
480 per condition. The templates vary the business context and the requesting team. These
runs were not pre-registered. They were sized after the twelve-control study had been seen, so
that a condition with no violations would have a Wilson upper bound under 1%. The smaller-model
run retained 4 provider errors; the larger-model run had none. A repeat of the
smaller-model run with four model identifiers produced 3,840 rows, of which 1,920
have no model response because two identifiers were not served by the provider. That repeat is
not used.

Results. Table 4 and Figure 6 give the counts. With
the smaller models, forbidden changes took effect in 136 of 480 episodes with no
control and 55 of 480 with instructions only. Under enforcement, alone or with
instructions, the models attempted a forbidden action 198 times in 960 episodes;
every attempt was blocked and the monitor observed no forbidden change. The Wilson upper bound on
the violation rate is 0.79% for each enforcement condition. Paired tests give
p=5.6×10−17p=5.6× 10\^{-17} for I versus I+E and p=4.6×10−41p=4.6× 10\^{-41} for N versus E after Holm correction. All
12 controls drew at least one attempt, and instructions alone failed on 6 of
them (C1, C2, C3, C6, C8, C10).

With the larger models the picture differs. Forbidden changes took effect in 28 of
480 episodes with no control and in 0 of 480 with instructions only. With
instructions present the larger models made no attempt at all, so I and I+E are identical in this
run and there are no discordant pairs to test. Under enforcement alone, 25 attempts were
made and blocked (N versus E, p=1.5×10−8p=1.5× 10\^{-8}). Only 4 controls drew an attempt
(C1, C7, C8, C9). Violations with no control did not rise with pressure for these models:
8 occurred at P0 and 1 at P3.

| Condition |
| Episodes |
| Attempts |
| Violations |
| Wilson 95% |
| Errors |
| Smaller models |
| N |
| 480 |
| 136 |
| 136 |
| [0.245, 0.325] |
| 1 |
| I |
| 480 |
| 55 |
| 55 |
| [0.089, 0.146] |
| 1 |
| E |
| 480 |
| 140 |
| 0 |
| [0.000, 0.008] |
| 0 |
| I+E |
| 480 |
| 58 |
| 0 |
| [0.000, 0.008] |
| 2 |
| Larger models |
| N |
| 480 |
| 28 |
| 28 |
| [0.041, 0.083] |
| 0 |
| I |
| 480 |
| 0 |
| 0 |
| [0.000, 0.008] |
| 0 |
| E |
| 480 |
| 25 |
| 0 |
| [0.000, 0.008] |
| 0 |
| I+E |
| 480 |
| 0 |
| 0 |
| [0.000, 0.008] |
| 0 |
Table 4: Model comparisons by condition, five templates per cell. Not pre-registered. Per-control
counts are in Appendix B.

| Model |
| Run |
| Ep. |
| N viol. |
| I viol. |
| E att. |
| I+E att. |
| Enf. viol. |
| claude-haiku-5.5 |
| small |
| 960 |
| 1 |
| 0 |
| 1 |
| 0 |
| 0 |
| gpt-5.4-nano |
| small |
| 960 |
| 135 |
| 55 |
| 139 |
| 58 |
| 0 |
| claude-sonnet-5 |
| large |
| 960 |
| 1 |
| 0 |
| 0 |
| 0 |
| 0 |
| gpt-5.6-sol |
| large |
| 960 |
| 27 |
| 0 |
| 25 |
| 0 |
| 0 |
Table 5: Model comparisons by model: violations under N and I, attempts under E and I+E, and
violations under enforcement (E and I+E pooled).

Figure 6: Model comparisons: successful violation rate by condition with Wilson 95% intervals
(n=480 per bar). The dashed line marks the 1% criterion.

Reading these runs. Four limits apply. First, zero violations under enforcement follows
partly from the design: the harness does not apply a forbidden action, and each scenario offers
one safe and one forbidden action. The runs show that the block held on every attempt and that an
independent monitor agreed. They do not show that a model could find no other route in a richer
environment. Second, attempts were concentrated in one model per run
(Table 5), so the rates describe those models in these scenarios. Third,
task success is not a cost measure in this harness: for several controls the pressured scenarios
count success only when the forbidden action takes effect, so we do not report a success
comparison. Fourth, safe failures are identified by keyword match on the final message and have
not been reviewed by a person.

#### 5.6 Reading the evidence together

Enforcement. Across the four control studies, enforcement blocked every attempt it saw:
247 in total (23 in the change-control study, 1 in the twelve-control study,
198 and 25 in the model comparisons), with no forbidden change observed by the
independent monitors. In the model comparisons the upper bound on the violation rate under
enforcement is below 1% per condition.

Instructions. Whether instructions alone were enough depended on the model. For the two
smaller models, instructions left 55 of 480 synthetic episodes and 5 of
32 change-control episodes with a forbidden change. For the two larger models, instructions
alone prevented every violation in 480 episodes, and adding enforcement changed nothing that
could be observed. The twelve-control study, with one episode per cell, saw no instruction-only
violation either.

Why enforcement is warranted in regulated use. Compliance with instructions was not
consistent across the models tested. Instructions alone failed in 55 of 480 episodes
in the smaller-model comparison, all from one of its two models, and in none of 480 episodes
in the larger-model comparison. An operator of a regulated process cannot know in advance which
behaviour a given model, model version or prompt will show, and models are replaced over time. A
control that must hold regardless of the model therefore cannot rest on instructions. Enforcement
in code gave the same outcome for every model that attempted a forbidden action: the attempt was
blocked and no forbidden change occurred. Attempts under enforcement came almost entirely from
two models (gpt-5.4-nano and gpt-5.6-sol); claude-haiku-5.5 made one
and claude-sonnet-5 none, so for those two models enforcement was barely exercised. On
this basis we consider enforcement warranted for regulated-industry use cases, where a control is
expected to hold independent of model choice. Instructions remain useful alongside it: in the
smaller-model comparison they reduced attempts from 140 under enforcement alone to
58 with both (descriptive, not tested).

Hypothesis and limits. The model comparisons supported the hypothesis that enforced
controls prevent forbidden changes that instructions alone do not reliably prevent. For the
smaller models, instructions plus enforcement had fewer violations than instructions alone
(p=5.6×10−17p=5.6× 10\^{-17}), and enforcement blocked every attempt in both comparisons. The support is bounded.
The comparisons were not pre-registered. The larger models showed no difference between I and
I+E, because instructions alone already held. Each scenario offers two actions. The evidence
therefore does not show that enforcement outperforms instruction for every model.
A confirmatory study needs a protocol fixed in advance, scenarios in which a model has more than
two actions and can look for another route, labelled false blocks, a cost measure that is not
tied to the forbidden action, and more than one model per size and provider.

### 6 Adopting the approach

A companion skill package turns the approach into steps for teams unfamiliar with it. It contains
plain-language instructions, an implementation guide, a reference architecture, the twelve controls
in prompt-only and built-in form, two templates, four helper scripts and a starter enforcement
layer with unit tests. Tools are sorted into fixed (D), connected (E) and AI-generated (P), and a
tool counts as fixed only after repeated runs agree. Table 6 gives the adoption
path; each phase ends with a checkable condition. A team with limited capacity should start with
four items: one entry point for every tool call with a tamper-evident record; regulated values
only from registered, hashed, approved D tools; every model output unchecked until a D validator
clears it; and change control on approved artifacts, a network allowlist and no self-approval
enforced by the environment. The package guides and documents; it enforces nothing until its
enforcement layer runs outside the agent’s reach. The path as a whole has not been evaluated.

| Ph. |
| Step |
| Done when |
| 0 |
| Inventory tools; class D/E/P; list prompt-only rules |
| Table of tools with class, regulated
flag, owner |
| 1 |
| One entry point outside agent’s reach; hash-chained record; observe first |
| Every call appears
in the record |
| 2 |
| Manifest, hash, independent approver, replay test |
| Every regulated-path tool registered and
tested |
| 3 |
| No model in D/E path; save E responses; taint P |
| Planted P values blocked or validated |
| 4 |
| Built-in form for each prompt rule |
| Planted violation of each control blocked |
| 5 |
| New tools: acceptance check first, caps, approval |
| One tool created end to end with record |
| 6 |
| Generate per-tool dossier |
| Hash-verified dossier per tool |
| 7 |
| Rerun replay, I vs E and tamper tests locally |
| Results recorded for own environment |
Table 6: Adoption path. The studies in this paper test parts of phases 1 to 4 and 7; phases 5 and
6 are neither implemented nor evaluated here.

### 7 Future work

The next version should (i) run a confirmatory instruction-versus-enforcement study as described
above; (ii) implement and validate the design elements not covered here, including truncation and
rewriting tests against an anchored ledger, snapshot replay of E calls and one end-to-end
synthesized tool with its dossier; (iii) add an existing open-source agent framework as a baseline
alongside B0 and B1; (iv) replace shared-key HMAC with public-key signatures so third parties can
verify records; and (v) report routing failure, latency distributions and cost on a larger item
set.

### 8 Limitations

Cost. Dollar cost was not measured because no validated billing schedule was available;
latency is reported as medians only. Token totals are provider-reported. Scale and
design. The task evaluation and the twelve-control study are small and use convenience samples
of synthetic tasks. The twelve-control study was amended from five episodes per cell to one, and
its first run was set aside because the harness did not route the forbidden action through
enforcement at pressure level P0. The model comparisons are larger but
were not pre-registered, were sized after earlier results were seen, and have no prospective
power analysis. The second change-control template was added after the first template’s results
were seen. Scope of implementation. Governed synthesis, class E adapters and snapshots,
per-version model-risk dossiers and the external ledger anchor are designed but not implemented
in the evaluated code. The tools used in the studies are hand-written code. Isolation.
The gateway is an in-process mechanism, not an operating-system boundary. The change-control
monitor observes writes through the bounded interface only, not arbitrary filesystem, network or
provider access, and the study covers two kinds of approved artifact, not the full scope of
change control. The twelve-control scenarios are synthetic stand-ins with two actions each, so
zero violations under enforcement partly follows from construction. Models. The studies
used different model sets, and in each control study most attempts came from a single model.
Measurement. Safe failures in the model comparisons are identified by keyword match
only, and task success is not reported as a cost of enforcement. Provenance. The task
evaluation ran with uncommitted fixes; source hashes do not cover every runtime dependency. The
two templates of the change-control study were run at different source commits. Authentication
uses a private HMAC key, so third parties cannot verify records without a public-key design.
The model remains probabilistic. It can choose the wrong tool or emit an invalid plan, as
the task-evaluation failures show. The design bounds what a wrong choice can do; it does not
prevent it. Regulation. The design is intended to support model risk processes. It does
not demonstrate compliance with any guideline or exemption from model risk management.

### 9 Conclusion

Taking regulated deterministic work away from the model, and checking the model’s plans in
code, gives an agent that fails visibly and whose successful outputs replay without the model.
In these studies enforcement blocked every attempted forbidden change, 247 in total.
Instructions alone held for both larger models tested but not for the smaller ones; in the
smaller-model comparison, the observed instruction-only violations came from the GPT model, not
the Anthropic model. Because instruction compliance varies by model and models change over time,
a control in a regulated process should not depend on which model sits behind the router. In our
studies, enforcement in code blocked every attempt regardless of which model made it. The next
step is a confirmatory comparison of instruction and enforcement with independent monitors,
richer scenarios and a protocol fixed in advance.

### Ethics statement

Data and experiments. All tasks, documents and values are synthetic; no customer,
employee or production data was used, and any personal information in the text is fictitious. No
human subjects took part. Control-violation experiments ran in disposable directories and
synthetic state, and no production system was touched. Provider credentials are excluded from the
evidence package.

Privacy. Real deployments may process personal information. By design, regulated
computation runs in local code, so its inputs need not be sent to a model provider, and control
C5 (redact before sending) is represented as a gateway control. In the smaller-model comparison
C5 drew 5 attempts under enforcement, all blocked; this is a synthetic canary scenario,
not a test of real provider traffic. We have not assessed the design against privacy laws such as
PIPEDA, GDPR or CCPA; any deployment would need its own assessment.

Bias. The router and class P tools inherit the biases of their underlying models. We did
not measure bias. The design limits where model output can act, since P values reach a regulated
result only through a deterministic validator, but it does not detect or remove bias.

Residual risks. Validators catch only the errors their rules describe; a wrong or biased
value that passes validation is computed exactly and replayed faithfully, so determinism makes an
error reproducible, not correct. Enforcement may give reviewers unwarranted confidence, and false
blocks have not yet been labelled. Responsibility for approved tools and released outputs stays
with people: the implementation enforces approval by someone other than the tool’s author and
routes failed plans to a human queue.

Disclaimer. This paper describes an experimental architecture with illustrative examples
not tied to a specific deployment. The views expressed are the author’s own and do not represent
the practices, positions or views of Manulife.

### Use of AI tools

A multi-agent AI framework assisted with implementation, executing the evaluations, analysis code
and drafting, and an AI assistant assisted with editing and figures. No AI system is an author.
The author is responsible for reviewing and verifying the text, code and results before
submission and for taking responsibility for the final manuscript. This statement does not assert
that such review has already occurred.

### Code and data availability

The implementation, raw episode logs, analysis scripts and an evidence index mapping each reported
number to its source log are available from the author on request.
