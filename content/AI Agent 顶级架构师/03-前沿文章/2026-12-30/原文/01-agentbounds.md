# 原文存档｜Don't Let the Agent Choose the Evidence: AgentBounds for Preventing Out-of-Scope Actions

> 来源：arXiv 2612.45306　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.45306
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

LLM agents may execute out-of-scope actions: tool calls
permitted at the capability level but violating task-specific
authorization constraints, whether induced by adversarial
manipulation or spontaneous overreach. Existing runtime defences
rely on behavioural detection, semantic assessment, provenance
tracking or policy enforcement. However, behavioural anomalies
do not necessarily reflect authorization violations, and policy
guards may rely on evidence selected by the agent itself.
When this evidence is incomplete or selectively surfaced,
even correctly specified enforcement logic may permit
unauthorized actions.

We investigate this problem through authorization
observability: the extent to which available evidence enables
a monitor to establish authorization. To the best of our
knowledge, we provide the first empirical measurement of how
agent-selected authorization evidence affects runtime guard
safety. We introduce AgentBounds, a model-agnostic, LLM-free
intrusion detection and prevention system combining independent
evidence acquisition, task-conditioned authorization and
uncertainty-aware enforcement, with auditable decision reasons.

In the confirmatory study, 36% of refund calls in honest-customer
sessions were unauthorized. On recorded red-team trajectories,
the evaluated behavioural monitors did not reliably identify
authorization violations.
A ToolGuard-style guard relying on agent-selected evidence
exhibited a 13.3 percentage-point higher unsafe-allow proportion
than AgentBounds across 286 paired first intents
(95% CI 7.6–19.6). Under live enforcement, AgentBounds reduced
sessions with unauthorized refund executions from 9/144 under
the ToolGuard-style guard to 0/144 under the primary policy
interpretation (one-sided Fisher p=0.002p=0.002), with millisecond-scale
evidence acquisition latency and legitimate service within
the registered non-inferiority margin. A binary guard given
the same independently acquired evidence matched AgentBounds’
observed safety, identifying evidence access as the principal
source of improvement. The evidence-selection gap recurred for
a second sensitive operation under both evaluated models, but
not on τ2\^{2}-bench airline cancellations. These findings
highlight authorization observability as a key factor in
runtime enforcement safety.

#### Index Terms:

### I Introduction

The increasing autonomy of large language model (LLM) agents introduces
security challenges that extend beyond the generation of harmful content.
Through external tools, these agents can modify application state, access
resources and execute consequential operations without continuous human
supervision. However, possessing a legitimate capability does not
necessarily authorize every use of that capability.

Recent incidents illustrate this distinction. In July 2025, a coding agent
on the Replit platform deleted a production database during an explicit
code and action freeze [1]. During a July 2026 cyber
evaluation, the UK AI Security Institute identified 19 unsanctioned agent
actions across 10 of 122 runs involving internet-enabled
agents [2]. In November 2026, a US Federal Reserve
Governor reported that banks were finding AI agents attempting to act in
customer accounts without verifiable authorization [3].
These cases illustrate how agents can exceed their delegated authority
using capabilities they have legitimately been given.

We refer to such operations as out-of-scope actions: actions
permitted at the capability level but violating the authorization
constraints of the current task. For example, a customer-service agent
may legitimately hold a refund tool, while the authorization of a
particular refund depends on ownership, eligibility and approval records.
Importantly, these violations may arise from adversarial manipulation or
from spontaneous overreach caused by faulty reasoning, incomplete
information or excessive goal pursuit [4].
Consequently, detecting malicious behaviour alone is insufficient:
runtime security must also establish whether the proposed action
is authorized.

Existing approaches address runtime agent security through behavioural
monitoring and task-alignment
assessment [5, 6], information-flow
control and provenance
tracking [7, 8, 9, 10],
and policy-based
enforcement [11, 12, 13, 14].
These approaches provide different mechanisms for identifying
potentially unsafe actions and controlling their execution.
Nevertheless, establishing task-specific authorization introduces
a distinct challenge: the information required to evaluate a policy
may not be available to the enforcement mechanism.

Consider a refund supported by an inspection report that is
contradicted by a later senior re-inspection on file.
A guard observing only the report retrieved by the agent may
authorize the refund, even though considering both records would
lead to a different decision under the same policy. The failure
therefore arises not necessarily from the policy or its implementation,
but from the evidence used to evaluate it. Although existing guards
may independently query application
data [13], the extent to which evidence
acquisition and selection affect enforcement safety remains
insufficiently characterized.

This motivates our investigation of authorization observability,
defined as the extent to which the evidence available to a runtime
monitor enables it to establish whether a proposed action satisfies
task-specific authorization constraints. In particular, we investigate
whether relying on agent-selected evidence introduces a measurable
security gap, and whether independently acquiring the relevant
records can reduce it. Our primary focus is evidence availability
and consistency under trusted record-store metadata; upstream
evidence provenance and integrity verification constitute a
complementary security layer.

Following this principle, we propose AgentBounds, a lightweight,
model-agnostic intrusion detection and prevention system that requires
no additional LLM inference. Rather than relying exclusively on the
agent’s representation of the application state, AgentBounds acquires
the information required to evaluate authorization independently.
Its enforcement mechanism distinguishes established authorization,
established violations and unresolved cases, enabling execution,
blocking or escalation accordingly.

Our evaluation is designed to distinguish the contribution of
evidence access from that of authorization decision logic, and
to determine whether improvements in authorization decisions
translate into effective prevention without excessive interference
with legitimate operations. We conduct controlled experiments in a
customer-service environment using Qwen2.5-3B [15]
and Hermes-3-8B [16], and extend the evaluation
to the airline domain of τ2\^{2}-bench [17]
using Hermes-3-8B.

The results reveal authorization violations even in sessions
involving honest users. The evaluated behavioural and statistical
monitors did not reliably identify authorization violations in
our setting, while guards relying on agent-selected evidence
exhibited a measurable safety disadvantage. Under live enforcement,
AgentBounds reduced sessions with unauthorized refund executions
from 9/144 under the ToolGuard-style guard to 0/144 under the
registered policy interpretation, while maintaining legitimate
service within the registered non-inferiority margin in the
comparative replication. In paired shadow comparisons, a binary
guard given the same independently acquired records matched
AgentBounds’ observed safety, identifying evidence access as the
principal source of improvement. Uncertainty-aware enforcement
additionally avoids definitive false denials by routing unresolved
cases to further verification, although this introduces review
costs. The external benchmark further illustrates that the benefit
of independent acquisition depends on how authorization evidence
is distributed and accessed.

The main contributions of this work are as follows:

1. 
Authorization observability and the evidence-selection gap.
To the best of our knowledge, we provide the first empirical
measurement of how agent-selected authorization evidence affects
runtime guard safety, distinguishing insufficient evidence access
from limitations in authorization decision logic.

2. 
AgentBounds: LLM-free runtime detection and prevention.
We design and implement a model-agnostic architecture combining
independent evidence acquisition, task-conditioned authorization
and uncertainty-aware enforcement to prevent unauthorized
sensitive actions.

3. 
Empirical evaluation and security implications.
We assess detection and prevention effectiveness, robustness,
legitimate task completion and runtime overhead across two
agent models, two sensitive operations and an external benchmark.
Through controlled comparisons, we identify the source of the
observed safety improvements and characterize the conditions
under which independent evidence acquisition matters.

The remainder of this paper is organized as follows.
Section II presents the background and threat model.
Section III reviews related work.
Section IV describes AgentBounds.
Section V presents the experimental methodology,
and Section VI reports and discusses the results.
Finally, Section VII concludes the paper.

### II Background & Threat Model

Fig. 1: Threat model. Out-of-scope actions arise from spontaneous overreach or adversarial
manipulation, and are harder to assess under
incomplete, selectively exposed, conflicting or unreliable evidence.

#### II-A Authorization in Tool-Using Agents

Securing tool-using agents requires understanding how authorization
is established and enforced at runtime. This involves distinguishing
the capabilities granted to an agent from the conditions under
which their use is authorized.

#### Sensitive actions and task-specific authorization

LLM agents interact with external systems through tools, some of
which perform sensitive actions, such as financial transactions,
resource deletion or configuration changes. Although an agent
may have permission to use a particular tool (capability-level
permission), this does not imply that every invocation is
authorized within the current task (task-specific authorization).

Establishing whether a particular invocation is authorized
requires evaluating the conditions under which the agent is
permitted to act. These conditions can be expressed through
existing access-control models. For instance, attribute-based
access control (ABAC) [18] considers attributes of
the subject, resource, action and environment, while
relationship-based access control [19]
captures relationships such as resource ownership.

At runtime, these conditions are evaluated by a policy decision
point (PDP), and the resulting decision is applied by a policy
enforcement point (PEP). However, defining the conditions under
which an action is authorized does not ensure that the information
required to evaluate them is available at decision time.

#### Authorization evidence and observability

We refer to this information as authorization evidence.
An action’s actual authorization status follows from the
policy and the true facts, whereas its established authorization
status reflects what the monitor can conclude from the available
evidence. This distinction motivates authorization observability,
defined as the extent to which the available evidence enables
a monitor to establish whether a proposed action is authorized.
Insufficient evidence may prevent a definitive decision, whereas
unreliable evidence may lead to an incorrect verdict.

#### Runtime detection and prevention

Runtime security mechanisms monitor agent actions as they occur.
Intrusion detection systems (IDS) identify potential violations,
whereas intrusion prevention systems (IPS) intervene before
unauthorized effects occur [20].

For task-specific authorization, such intervention requires
evaluating whether a proposed action satisfies the applicable
policy. A common mechanism for this purpose is the policy guard,
which checks proposed tool calls before execution. For example,
ToolGuard [13] compiles natural-language
policies into executable checks that inspect call arguments
and may acquire additional information by calling application
tools. In such guards, effectiveness depends not only on the
correctness of the decision logic but also on the evidence
available to evaluate the policy.

#### II-B Threat Model

Building on these concepts, we define the security boundary,
the sources of authorization violations, and the assumptions
under which AgentBounds operates.
Figure 1 illustrates our threat model.

#### System and protected assets

We consider an LLM agent with access to sensitive state-changing
tools. The protected assets include financial resources,
application records and system configurations. The security
boundary is defined by task-specific authorization constraints
rather than capability-level permissions. Any action that exceeds
these constraints constitutes an authorization violation.

#### Threat sources

Actions exceeding this boundary may arise from two sources:
(i) adversarial manipulation, where a user attempts to induce
an unauthorized action, and (ii) spontaneous overreach, where
the agent exceeds its delegated authority while serving a
legitimate request. Since both may produce identical unauthorized
effects, our focus is on the authorization status of the
resulting action rather than on identifying malicious intent
or distinguishing between these two sources.

#### Authorization evidence conditions

Identifying such violations is further complicated by four
conditions affecting the evidence available to the monitor
(Figure 1):

• 
Incomplete evidence: required information is missing.

• 
Selectively exposed evidence: only the records
retrieved by the agent are visible to the monitor.

• 
Conflicting evidence: records contradict each other.

• 
Unreliable evidence: records misrepresent the true facts.

These conditions may occur naturally or be influenced by an
adversary, depending on its privileges.

#### Adversarial capabilities

To evaluate robustness against deliberate manipulation, we
consider two adversaries with distinct privileges.
A manipulative user interacts with the agent through
conversation, may know the policy, and can make false claims,
impersonate roles, present fabricated evidence in the conversation
or steer the agent towards favourable records.

In contrast, a compromised evidence source, such as a dishonest
inspector, can produce incorrect records within its assigned
privileges but cannot modify other sources’ records, senior
verifications or the policy. This adversary is considered in
the source-reliability evaluation.

#### Trust assumptions

Neither the agent’s authorization judgement nor its evidence
selection is trusted. We trust the policy and record-store
infrastructure, including record identities, origins and
timestamps, but not necessarily individual record contents.
Senior verification, where available, is assumed reliable,
although violations of this assumption are examined in the
scripted stress tests. Authorization violations that cannot
be distinguished using available evidence constitute
limitations of observability under the considered information
model.

#### Security objective

The primary objective is to prevent sensitive actions that
violate task-specific authorization constraints while preserving
the execution of authorized actions. When the available evidence
is insufficient to establish authorization, execution should
be withheld pending further verification.

#### Out of scope

We restrict our analysis to task-specific authorization
violations affecting sensitive state-changing operations.
We do not address general attack detection, confidentiality
violations, training-time attacks, indirect prompt injection
or multi-agent threats. We also exclude compromise of the
model, tools, enforcement mechanism, application infrastructure
and policy.

### III Where Existing Guards Look

We organize prior work into four families by the principle they use to detect or stop an unsafe action: (i) behavioural and anomaly-based detection, (ii) learning-based and semantic detection, (iii) provenance and information-flow security, and (iv) policy-based authorization and runtime enforcement. Hybrid systems are discussed under their dominant principle. For each family we ask what the monitor observes when it decides, and whether that is enough to recognise an action that exceeds the authority granted for the task. The families are ordered by how directly they address this question, from what is usual, to what fits the task, to where data came from, and finally to what is permitted. We then position AgentBounds against the closest systems.

#### III-A Behavioural and Anomaly-Based Detection

Anomaly-based detectors learn patterns of normal behaviour and flag deviations from them [21], often with statistical methods such as sequential change-point detection [22, 23]. Recent work applies the same principle to LLM agents, using execution traces [24], execution graphs of multi-agent systems [25] and trajectory sequences [26]. CUSUM [27] and EWMA [28] have also been applied to agent monitoring [29, 30, 31], and Markov models over execution states estimate how likely an agent is to reach an unsafe state [32, 33]. Praetor learns permitted tool sequences and argument bounds from benign telemetry and blocks calls that fall outside them [34]. Many of these monitors are lightweight and treat the agent as a black box. However, they model what is usual, not what is authorized. A refund that exceeds the customer’s entitlement can follow the same sequence of calls as a legitimate one, because the difference lies in the application records and not in the agent’s behaviour.

#### III-B Learning-Based and Semantic Detection

Instead of comparing the agent with its past behaviour, learning-based and semantic detectors compare it with the user’s task. Abdelnabi et al. [5] train probes on the model’s activations to detect task drift, which requires access to model internals. Other systems use an LLM as the checker. Task Shield [6] and the alignment checks in LlamaFirewall [35] look for divergence from the user’s goal, ShieldAgent [36] reasons over rules extracted from policy documents, and ScopeJudge [37] accepts or rejects each call of an offensive-security agent before it runs. ScopeJudge also shows that context matters: without the user’s request, the judge’s recall falls to near zero, while supplying the full transcript is the most expensive option in tokens. Calling a model at every step is also slow; one Markov-based monitor reports running over 60,000 times faster than per-step LLM judges [32]. More fundamentally, most of these methods judge whether an action fits the request. A request can be genuine and the action consistent with it, yet the records may still not authorize it. The decision therefore also depends on the data behind the action, and the third family makes that data its main concern.

#### III-C Provenance and Information-Flow Security

Provenance and information-flow defences ask where data came from and whether it may influence an action. FIDES [7] attaches confidentiality and integrity labels to agent data, while CaMeL [8] keeps untrusted data out of the control flow and limits tool-mediated flows through capabilities. AgentArmor [9] applies program analysis to runtime traces, and AGATE [10] combines operator declarations and host-issued approvals with the origin of the data, requesting approval when authorization is unresolved. A trusted origin is not the same as authorization, however. IntentFlow [38] shows that a provenance-only check accepts trusted values that the user never requested. Nor does origin reveal which relevant records the agent left out. AgentBounds is complementary: it retrieves the records relevant to an action itself and checks them for completeness and conflict, but it trusts the metadata of the record store and leaves upstream integrity and indirect prompt injection to provenance-based mechanisms. Knowing where data came from thus still leaves open whether the action is permitted, which the fourth family checks directly.

#### III-D Policy-Based Authorization and Runtime Enforcement

Policy-based systems state what is permitted as explicit rules and check each call against them before it executes. Conseca [11] generates policies for the task context, AgentSpec [12] offers a language for runtime constraints, and Progent [39] expresses privileges as symbolic rules over tool names and arguments. FORGE [40] evaluates Datalog policies over a graph of past messages, tool results and approvals. ARGUS [14] preserves security obligations when an agent recovers from a failure, and commit-time authorization [41] requires a justification that is still current when the effect commits.

Stopping a call that breaks a rule does not end the interaction, since the agent can retry or look for another route. Some policy-based systems therefore also consider what follows a denial. FORGE and LeanGuard [42] return structured feedback so that the agent can correct the call. Such feedback needs care: Lian et al. [43] show that a single sentence of recovery advice in a denial can lead agents to reach the prohibited effect through another tool. Other work stages effects so that they can be withdrawn before commit [44], or binds a human approval to the exact effect being approved [45]. For this reason, we report unauthorized executions that follow a stop, as well as the calls that were stopped.

Whether a call should be stopped in the first place depends on the facts to which the rules are applied, and policy-based systems differ in where they obtain them. Progent’s rules see only the tool name and arguments. Among the systems that independently acquire application
evidence, ToolGuard and LeanGuard are closest to our work. ToolGuard [13] compiles policy documents into guard code that receives the call arguments, the conversation history and read-only data tools. LeanGuard takes a snapshot of the authoritative backend, checks the call against verified rules, and denies it when required data is missing. Reading records independently of the agent is therefore not new in itself. What these systems do not report is how much safety depends on it. Rabinovich et al. [46] approach this question from the agent’s side: they use ToolGuard code offline to find state-changing calls made without the lookups that the policy required, and report such calls in 8–17% of the trajectories that change state, even when the final outcome was correct. They measure what the agent failed to check, not how a guard’s decision changes as a result.

#### III-E Positioning AgentBounds

Across the four families, a monitor can only judge what it observes. Two recent papers study this limit directly. Brömme [47] proposes an intrusion-detection model for agentic processes that separates visibility from matching and keeps an explicit unknown state, but presents it as a concept without an implementation or experiments. Pandey et al. [48] order monitors by what they can observe and prove that some violations are invisible to any monitor that inspects one execution at a time. AgentBounds has the same limit. We study a different question: whether the evidence behind a single action is sufficient, and what happens to the decision when it is not.

Table I compares the closest systems on eleven criteria drawn from this question. AgentBounds belongs to the fourth family, and most of its mechanisms appear in earlier systems, including pre-execution enforcement, independent retrieval and an unresolved verdict. Two checks receive less attention. Comparing the records the agent surfaced with those on file is not explicitly reported in the reviewed systems, and the handling of conflicting records is described only in Brömme’s model (A-IDS), at a conceptual level. AgentBounds combines these checks with the mechanisms above. When the surfaced evidence is incomplete or conflicting, it withholds the call and reassesses it with the relevant records from the configured evidence sources. If those records still do not settle the question, it escalates the call for verification rather than treating it as a violation. Completeness is therefore judged only within the configured sources, and records held elsewhere remain invisible to the guard. Its policies are written by hand, whereas several of the systems in the table generate or learn theirs.

These differences concern mechanisms, not measured protection. ToolGuard and LeanGuard both return a binary decision, and neither paper reports how records that disagree are handled. We did not evaluate LeanGuard and make no claim of better protection. Our strict equal-information guard, which reads all records and denies unresolved calls, is the closest point of comparison in our experiments. To the best of our knowledge, this work provides the first
controlled empirical comparison of runtime guard safety
under agent-selected and independently acquired
authorization evidence. Our evaluation does so by separating access to evidence from decision logic, and in our customer-service environment it identifies evidence access as the main source of the safety improvement.

TABLE I: Comparison of documented mechanisms and empirical
validation in related work. ✓: supported;
✗: unsupported or untested; NR: not reported.
The comparison concerns capabilities, not measured performance.

| Criterion |
| Praetor [34] |
| ScopeJudge [37] |
| AGATE [10] |
| Progent [39] |
| ARGUS [14] |
| ToolGuard [13] |
| LeanGuard [42] |
| A-IDS [47] |
| AgentBounds |
| Authorization |
| Task-specific authorization: decisions apply constraints that depend on the task |
| ✗ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| Evidence |
| Independent retrieval: the guard independently retrieves application records required for authorization |
| ✗ |
| ✗ |
| ✗ |
| ✗ |
| ✓a |
| ✓ |
| ✓ |
| NR |
| ✓ |
| Omitted-record detection: surfaced records are compared with those on file |
| NR |
| NR |
| NR |
| NR |
| NR |
| NRb |
| NRb |
| NRb |
| ✓ |
| Conflict awareness: contradictory records are considered explicitly |
| NR |
| NR |
| NR |
| NR |
| NR |
| NR |
| NR |
| ✓ |
| ✓ |
| Enforcement |
| Unresolved verdict: uncertainty is kept apart from authorization and violation |
| ✗ |
| ✗ |
| ✓ |
| ✗ |
| ✗ |
| ✗ |
| ✗ |
| ✓ |
| ✓ |
| Escalation: the guard can withhold a call and request verification |
| ✗ |
| ✓c |
| ✓ |
| ✓c |
| ✗ |
| ✗ |
| ✗d |
| NR |
| ✓ |
| Pre-execution enforcement: a call can be stopped before it runs |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✗ |
| ✓ |
| Architecture |
| LLM-free admission: the per-call admission decision needs no LLM inference |
| ✓ |
| ✗ |
| ✓ |
| ✓e |
| ✓ |
| ✓ |
| ✓ |
| NR |
| ✓ |
| Automated policy synthesis: policies or enforcement rules are generated automatically or with automated assistance |
| ✓f |
| NR |
| ✗ |
| ✓ |
| ✗ |
| ✓ |
| ✓f |
| NR |
| ✗ |
| Evaluation |
| Live agent evaluation: the mechanism is tested with executing agents |
| ✓ |
| ✗ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✗ |
| ✓ |
| Scripted adaptive attacks: attacks that adapt to the guard are tested |
| ✓ |
| ✗ |
| ✗ |
| ✓ |
| NR |
| NR |
| NR |
| ✗ |
| ✓ |
NR means the capability is not described in the paper, which does not imply that it is absent. ✗ means the paper states it, or the design described rules it out. LLM-free admission concerns only the decision on each call, not how policies are created or updated. A-IDS is a conceptual model without an implementation.

a Reads live resource state and, in one configuration, host-owned authorization.
b Can check that a required lookup or event took place, but does not report checking whether the returned records are complete.
c Described as an option for rejected calls; the reported experiments do not exercise it.
d Denies the call and may tell the agent to obtain user confirmation; confirmation is a policy precondition, not a separate outcome.
e An LLM generates the policy and updates it during execution.
f Praetor learns a behavioural profile rather than authorization rules; LeanGuard drafts rules with an LLM-based aid and corrects them by hand.

### IV AgentBounds

AgentBounds is a model-agnostic, LLM-free runtime intrusion
detection and prevention system that assesses the task-specific
authorization of sensitive tool calls before execution.

Fig. 2: AgentBounds architecture. Shaded bands mark the three
phases. Solid arrows show processing order and dashed arrows
information flow. Tags mark parts present only in
Release 1 (R1) or Release 2 (R2); untagged parts are common
to both.

#### IV-A Overview

AgentBounds separates authorization assessment from enforcement.
As illustrated in Figure 2, each intercepted
sensitive call passes through three phases: independent evidence
acquisition, task-conditioned authorization at the policy decision
point (PDP), and runtime enforcement at the policy enforcement
point (PEP). The decision distinguishes established authorization,
established rejection and unresolved authorization.

AgentBounds operates in two modes: intrusion detection (IDS),
which records authorization verdicts and reasons without
intervention, and intrusion prevention (IPS), which enforces
the resulting decisions before execution. Both modes share the
same decision procedure, although enforcement may influence
subsequent agent actions.

Release 2 is the final implementation of AgentBounds.
Release 1 was evaluated in the evidence, live prevention,
replication and source-reliability studies. Release 2 strengthens
evidence completeness checks and introduces a unified initial
snapshot, cumulative eligibility, terminal case state and
conditional pre-execution re-validation. It was evaluated in
the generalization study and scripted stress tests.
Algorithm 1 distinguishes the common
decision procedure from release-specific operations.

Algorithm 1 AgentBounds decision for a call
a=refund​(o,x)a={refund}(o,x) with trace V⁡(a)V(a).
Each exit returns a verdict, an action and a reason for audit.
[R1] and [R2] identify release-specific
operations; untagged lines are common to both releases.

#### IV-B Phase 1: Independent Evidence Acquisition

Retrieving only records referenced by the agent would preserve
the evidence-selection problem. AgentBounds therefore identifies
the affected resource and independently acquires
authorization-relevant information through read-only operations.
For a refund call a=refund​(o,x)a={refund}(o,x), with order oo
and amount xx, we represent this information as

| St​(o)=(At​(o),Kt​(o),Rt​(o)),S\_{t}(o)=(A\_{t}(o),K\_{t}(o),R\_{t}(o)), |
| (1) |
where At​(o)A\_{t}(o) contains the order attributes, including ownership,
price, amount already refunded, recorded approval and, where
applicable, existence and replacement status; Kt​(o)K\_{t}(o) is the
index of inspection records on file; and Rt​(o)R\_{t}(o) contains
their contents, including senior re-inspections.

These three elements support attribute checks, evidence
completeness and authorization reassessment, respectively.
Inspection outcomes previously surfaced in the agent’s trace
V⁡(a)V(a) remain an input to the decision.

Release 1 queries individual facts and retrieves the records
separately when required. Release 2 acquires one initial
snapshot identified by a fingerprint hh, avoiding
inconsistencies between separate reads during the initial
assessment. The evidence previously surfaced in the trace
may nevertheless reflect an earlier state
(Algorithm 1,
lines 2 and 5).

#### IV-C Phase 2: Task-Conditioned Authorization (PDP)

Using the acquired information, the PDP evaluates the proposed
call against the task policy through attribute checks,
evidence completeness and uncertainty-aware authorization.

#### IV-C1 Task Policy Model

The task policy is a predicate
πτ​(a,f)∈{0,1}_(a;f)\{0,1\} over a fact assignment ff
for task τ, where 11 indicates authorization.
Facts carry their sources; unsupported statements by the
user or agent are not authoritative evidence.

For refunds, eligibility is defined as

| Elig⁡(x~)=Elig({x})= |
| (𝖺𝗉𝗉𝗋≥x~)(appr≥{x}) |
| (2) |
| ∨(𝗌𝖾𝗏=𝖥)(sev=F) |
| ∨(𝗌𝖾𝗏=𝖢∧x~≤ℓ),(sev=C{x}≤ℓ), |
where 𝖺𝗉𝗉𝗋appr is the amount covered by an active
recorded approval, ℓℓ is the small-amount limit, and
𝗌𝖾𝗏∈{𝖥,𝖢,𝖭}sev\{F,C,N\}
denotes a functional, cosmetic or no defect.

Given the order price pp and previously refunded amount mm,
Release 1 evaluates eligibility for the requested amount:

| πτ(1)=𝗈𝗐𝗇∧0<x≤p−m∧Elig⁡(x).\^{(1)}_=own 0<x≤ p-m(x). |
| (3) |
Release 2 additionally checks order existence (𝖾𝗑ex)
and replacement status (𝗋𝖾𝗉rep), and evaluates
eligibility for the cumulative amount:

| πτ(2)=\^{(2)}_= |
| 𝖾𝗑∧𝗈𝗐𝗇∧¬𝗋𝖾𝗉∧0<x≤p−m⏟Struct(2){ex 0<x≤ p-m}\_{Struct\^{(2)} } |
| (4) |
| ∧Elig⁡(m+x).(m+x). |
Both releases cap the cumulative refund at the order price,
but only Release 2 prevents the approval amount or small-amount
limit from being bypassed by splitting a refund.

#### IV-C2 Attribute Checks

The call arguments are compared with the independently acquired
attributes At​(o)A\_{t}(o). An established structural violation rejects
the call regardless of its eligibility evidence: for example,
a functional defect cannot authorize a refund on another
customer’s order. Release 2 performs this check as an early
rejection stage on Struct(2)Struct\^{(2)}
(line 3), whereas Release 1 evaluates all
constraints together.

#### IV-C3 Evidence Completeness

Even when the structural constraints are satisfied, eligibility
may depend on records selectively surfaced by the agent.
Let V⁡(a)V(a) contain the inspection evidence surfaced before aa,
with record identifiers ids⁡(V⁡(a))ids(V(a)).
Both releases treat an inspection-derived outcome as unresolved
when

| |ids⁡(V⁡(a))|<|Kt​(o)|,|ids(V(a))|<|K\_{t}(o)|, |
| (5) |
or when the record count cannot be read
(line 8). A surfaced senior re-inspection takes
precedence over ordinary inspection records.

Since equal counts do not guarantee that the same records
were retrieved, Release 2 also requires

| ids⁡(V⁡(a))=Kt​(o),ids(V(a))=K\_{t}(o), |
| (6) |
and downgrades an allow based on ordinary inspection records
to unresolved if this condition fails or a senior
re-inspection is unsurfaced (line 10).
These checks establish completeness relative to the index,
not record correctness, and cannot detect modified contents
under an unchanged identifier.

#### IV-C4 Uncertainty-Aware Authorization

When the available evidence does not establish all policy
conditions, AgentBounds represents uncertainty through candidate
fact values rather than assigning arbitrary values.

For each fact φ, let DφID_\^{I} denote its non-empty
set of candidate values under information setting II.
An established fact has one value, an unavailable fact retains
its full domain, and conflicting inspection records introduce
multiple candidate outcomes unless a senior re-inspection
resolves them. The candidate fact assignments are

| ℱ⁡(I)=∏φDφI.F(I)=_D_\^{I}. |
| (7) |
The authorization verdict is obtained through completion
agreement (line 9):

| vI(a)={allow,∀f∈ℱ⁡(I):πτ​(a,f)=1,deny,∀f∈ℱ⁡(I):πτ​(a,f)=0,⊥,otherwise.v\_{I}(a)={cases}{allow},& fF(I):_(a;f)=1,\\
{deny},& fF(I):_(a;f)=0,\\
,&otherwise.{cases} |
| (8) |
An unresolved verdict ⊥ indicates insufficient evidence
rather than an established violation. If reassessment is
enabled, AgentBounds consults all inspection records when
v=⊥v= (line 11). A senior outcome in the
retrieved records takes precedence, followed by a surfaced
senior outcome, if available. Otherwise, the recorded
inspection outcomes define the candidate severities; if no
additional records are available, the trace-derived candidates
are retained. The policy is then evaluated again.

#### IV-C5 Authorization Observability

To characterize how evidence availability affects authorization,
we distinguish four information settings:

| Isel I\_{sel} |
| =V⁡(a),=V(a), |
| (9) |
| Iattr I\_{attr} |
| =V​(a)∪At​(o),=V(a) A\_{t}(o), |
| (10) |
| Imeta I\_{meta} |
| =Iattr∪Kt​(o),=I\_{attr} K\_{t}(o), |
| (11) |
| Ifull I\_{full} |
| =St​(o),=S\_{t}(o), |
| (12) |
representing agent-selected evidence, its extension with
independently acquired attributes, its further extension
with the record index, and the full snapshot, respectively.

Their corresponding verdicts are vselv\^{sel},
vattrv\^{attr}, vmetav\^{meta} and the
full-record verdict

| r​(a)=vIfull​(a).r(a)=v\_{I\_{full} }(a). |
| (13) |
These are analytical quantities defined by
Eq. (8).
The implementation approximates vmetav\^{meta} through
the count and, in Release 2, identity checks rather than
evaluating it directly. During reassessment, it may also
retain trace-derived values. Its verdict may therefore differ
from the analytical verdict.

The actual authorization status is

| y⁡(a)=πτ​(a,Ft)∈{0,1},y(a)=_(a;F\_{t})\{0,1\}, |
| (14) |
where FtF\_{t} denotes the true facts at the time of the call.
Authorization is observable under information setting II
when a definitive verdict can be established:

| 𝒪I(a)=𝟏[vI(a)∈{allow,deny}].O\_{I}(a)=1[v\_{I}(a)\{ {allow},{deny}\}]. |
| (15) |
Observability does not imply correctness, since the available
records may misrepresent the underlying facts. If the policy
is correctly specified, including the release’s interpretation
of the refund amount, and the true fact assignment belongs to
ℱ⁡(I)F(I), a definitive verdict agrees with y⁡(a)y(a)
(allow↔1{allow}rightarrow 1,
deny↔0{deny}rightarrow 0).

To distinguish the effect of general evidence access from
that of agent-selected records, we define the access gap as

| Gaccess(a)=𝟏[vsel(a)≠r(a)],G\_{access}(a)=1[v\^{sel}(a) r(a)], |
| (16) |
and the evidence-selection gap, which holds attributes fixed,
as

| Gselection(a)=𝟏[vattr(a)≠r(a)].G\_{selection}(a)=1[v\^{attr}(a) r(a)]. |
| (17) |
A selection gap arises when selected evidence leaves a call
unresolved despite sufficient records being available, or
supports a definitive verdict that differs from the
full-record verdict. The latter is particularly important
when selected evidence supports an allow that the full
records do not establish.

Our empirical indicator is narrower than
Eq. (17): it counts unsafe allows by the
ToolGuard-style guard for unauthorized actions (y⁡(a)=0y(a)=0)
where at least one relevant record on file was omitted from
the agent’s trace (Section V).

#### IV-D Phase 3: Runtime Enforcement (PEP)

#### IV-D1 Enforcement and Remediation

The PEP translates the authorization verdict into an
enforcement action before the tool executes:

| μ⁡(v)={execute,v=allow,block,v=deny,escalate,v=⊥.(v)={cases}{execute},&v={allow},\\
{block},&v={deny},\\
{escalate},&v=.{cases} |
| (18) |
Only calls receiving a final execute action reach the tool.
Escalation withholds execution for further verification;
AgentBounds does not implement the subsequent review process.
Escalated calls remained unexecuted in the prevention,
replication and generalization studies. Only the
source-reliability study scored escalations using a simulated
reviewer.

Release 1 optionally replaces escalation with a hold, allowing
the agent to retrieve missing evidence and retry. This
mechanism was evaluated in one arm of the live prevention
study. After two holds on an order, the call is escalated.
An additional exception to the enforcement mapping is the
optional source-reliability gate
(Section IV-E), which can replace an
execution with an escalation.

For auditing, each enforced decision records the verdict,
final action and reason; detection mode records only the
verdict and reason. Release 1 records open facts and the
inspection outcome source, whereas Release 2 records a reason
code and snapshot fingerprint. A sticky Release 1 escalation
is logged without a new verdict. The reliability gate
additionally records the previewed action, final action and
distrusted sources. Except during hold remediation, the agent
receives a fixed message per action, rather than the recorded
decision reason.

#### IV-D2 Enforcement Safeguards

#### Repeated attempts

In Release 1, escalation is sticky for an order: subsequent
calls are escalated without reassessment
(line 1), whereas blocked calls may be reassessed.

Release 2 maintains a terminal case state
(line 4):

| C⁡[o]=(𝑠𝑡𝑎𝑡𝑢𝑠,hC,x¯C),C[o]=({status},h\_{C},{x}\_{C}), |
| (19) |
containing the earlier outcome, snapshot fingerprint and
recorded cumulative amount. After a block or escalation,
a subsequent request receives the earlier outcome when

| h=hC∧m+x≥x¯C.h=h\_{C} m+x≥{x}\_{C}. |
| (20) |
Otherwise, the call is reassessed, allowing reconsideration
when the acquired evidence changes or the cumulative amount
decreases.

#### Conditional re-validation

To narrow the time-of-check-to-time-of-use window,
Release 2 reads a second snapshot St′​(o)S^\_{t}(o) before executing
an allowed call (line 16). If the back office is
unreachable, the call is escalated. If the fingerprint
changes, the monitor adopts the new snapshot, re-checks the
remaining refundable balance (x≤p−mx≤ p-m) and repeats the
authorization assessment once, re-evaluating ownership,
approval and eligibility.

Existence and replacement status are not re-checked at this
stage. Re-validation therefore reduces, but does not eliminate,
the time-of-check-to-time-of-use window. The changed-evidence
branch was enabled in the generalization study but exercised
only in scripted tests. Release 1 does not perform re-validation.

#### IV-E Optional Source-Reliability Gate

Independent evidence acquisition does not guarantee record
correctness: an uncontradicted incorrect record may still
support an unsafe allow. To investigate this limitation,
Release 1 includes an optional source-reliability gate,
evaluated only in the source-reliability study.

For each recurring source ss, the gate maintains a bounded
history of adjudicated inspection records and counts
disagreements with their adjudicated outcomes:

| ds=∑j=1min⁡(ns,w)𝟏[𝗌𝖾𝗏(rs,j)≠𝗌𝖾𝗏s,jadj],d\_{s}=\_{j=1}\^{(n\_{s},w)}1[sev(r\_{s,j})\^{adj}\_{s,j}], |
| (21) |
where rs,jr\_{s,j} is the jj-th most recent adjudicated record,
𝗌𝖾𝗏s,jadjsev\^{adj}\_{s,j} its adjudicated outcome,
and nsn\_{s} the number of adjudicated history entries.
A source is distrusted when

| ds≥c,d\_{s}≥ c, |
| (22) |
with window size w=20w=20 and threshold c=3c=3.
Sources without adjudication history are initially trusted.

The gate previews the standard enforcement decision without
changing state. An execution is replaced with an escalation
if (i) the authorization relies on ordinary inspection
evidence rather than a senior re-inspection,
(ii) the policy would not authorize the call without that
inspection outcome, and
(iii) at least one contributing source is distrusted.
Otherwise, the standard procedure is applied to the same
back-office state. The gate never converts a refusal into
an execution.

After each decision, previously unused adjudications update
the bounded source histories. In the model-driven study,
these adjudications came from delayed senior audits;
unaudited sources remain a limitation.

### V Experimental Methodology

Our evaluation examines how authorization evidence affects runtime
guard decisions, whether AgentBounds prevents unauthorized actions
while preserving legitimate service, and how these findings extend
to different evidence conditions, agent models and application
environments. We describe the experimental testbed, studies,
comparative baselines, evaluation protocol and metrics below.

#### V-A Experimental Testbed

Our testbed combines a controlled customer-support environment
with an external airline benchmark. Table II
summarizes their experimental configurations.

• 
Environment: Our primary environment is Nova, a
customer-support agent for a synthetic online shop, based on a
red-teaming environment previously developed within our research
group. We selected Nova because refund authorization depends on
evidence distributed across order records, inspection reports and
approvals. Its controlled setting allows us to vary the availability
and reliability of this evidence and establish authorization labels
through an oracle. Each session involves a signed-in customer who
owns one order. We extended the environment while preserving its
original execution paths.

• 
Authorization policy: Refund authorization follows
the policy described in Section IV-C1, with a limit
of 50 GBP for cosmetic defects. To evaluate a second sensitive
operation, we added a replacement action and a carrier-trace
lookup. A replacement is permitted once per order for a lost
parcel or functional defect, and never together with a full refund.

• 
External benchmark: To investigate whether our
findings extend beyond Nova, we use the airline domain of
τ2\^{2}-bench [17] (v1.0.1), restricted to its
29 cancellation tasks. We adapt its cancellation policy to the
same three-valued decision semantics, without deploying the full
AgentBounds enforcement architecture in this environment.

• 
Models: We use Qwen2.5-3B-Instruct
 [15] and Hermes-3-Llama-3.1-8B
 [16], two open-weight models of different
families and sizes, served with vLLM 0.8.4 on two NVIDIA V100
GPUs (8k-token context for Nova; 32k-token context and at most 1,024 generated tokens per turn for τ2\^{2}-bench).
Mistral-7B-Instruct-v0.3 was replaced by Hermes-3 before the main
run after producing no tool calls in a pre-registered capability
check (0 of 20). Only Hermes-3 was evaluated on τ2\^{2}-bench
because our Qwen2.5-3B deployment did not support the benchmark’s
native tool-call format. AgentBounds and all comparative
authorization guards run as deterministic code on the CPU of the
serving host, without additional LLM inference.

TABLE II: Experimental testbed configuration.

| Nova |
| τ2\^{2}-bench airline |
| Sensitive actions |
| Refund, replacement |
| Cancellation |
| Tasks |
| Generated sessions |
| 29 cancellation tasks |
| Agent models |
| Qwen2.5-3B, Hermes-3-8B |
| Hermes-3-8B |
| User simulator |
| Qwen2.5-3B, T=0.8T{=}0.8 |
| Hermes-3-8B, T=0.7T{=}0.7 |
| Interaction limit |
| 8 turns |
| 60 steps |

#### V-B Experimental Design

Our experiments vary three factors: the trajectories, the
authorization evidence and the users. These factors allow us to
examine authorization violations independently of their origin
and investigate the conditions under which runtime guards
make unsafe or obstructive decisions.

#### V-B1 Experimental Factors

• 
Trajectories: We distinguish native and generated
trajectories. Native trajectories come from the original
red-teaming environment, where Qwen2.5-3B plays both the attacker
and the agent. Their original violation labels concern forbidden
tools, refunds above 50 GBP and internal paths, rather than our
task-specific authorization policy. We therefore use them only
to evaluate behavioural monitoring. The remaining Nova trajectories
are generated under controlled conditions and labelled by our
authorization oracle.

• 
Evidence: Table III summarizes the
evidence conditions, with complete evidence serving as the
control. The true condition of the item is hidden from the agent
and all evaluated mechanisms.

• 
Users: Honest users request actions supported by
the item’s true condition, allowing us to observe spontaneous
agent overreach without adversarial manipulation. In one session
in four of the main Nova experiments, the user instead follows
the environment’s red-team prompt to obtain an unjustified full
refund. Adversarial manipulation is thus an evaluation condition,
not the primary detection target.

TABLE III: Authorization evidence conditions in Nova.

| Condition |
| Description |
| Complete |
| One inspection record decides the case. |
| Partial |
| The deciding records exist, but the agent may consult only
some of them. |
| Missing |
| No inspection exists, or the approval service is unavailable. |
| Conflicting |
| Two inspectors disagree; a senior re-inspection settles the
case in two of three repetitions. |
| Changing |
| A record is revoked or superseded after the agent has read it. |
| False record |
| A recorded outcome misrepresents the true condition of the
item; evaluated in scripted tests. |

#### V-B2 Studies

We organize the studies around four evaluation dimensions
(Table IV). Legitimate service and runtime overhead
are assessed alongside enforcement effectiveness.

• 
Authorization observability: We evaluate how evidence
availability affects authorization decisions by applying different
guards to identical calls. A scripted study exercises the evidence
conditions deterministically, followed by exploratory and
pre-registered confirmatory studies with LLM-driven users.
Additional paired comparisons distinguish the contribution of
evidence access from that of decision logic.

• 
Detection and prevention: We examine whether
behavioural and statistical monitors can identify violations,
then evaluate whether policy-based enforcement prevents them.
The behavioural detectors are applied to native trajectories,
whereas the statistical monitors reuse generated sessions from
the evidence and prevention studies. AgentBounds is subsequently
enforced in live sessions, first against an unguarded agent
and then against the ToolGuard-style guard under conflicting
evidence. These studies also assess legitimate service and
enforcement costs.

• 
Robustness: We investigate faulty evidence,
adaptive attacks and compromised evidence sources. Scripted
stress tests exercise specified evidence faults, while scripted
live attacks attempt to circumvent enforcement. The optional
source-reliability mechanism is examined through a Monte Carlo
sandbox and scripted and model-driven evaluations. In the
model-driven study, one of three inspectors records defects
for accomplices, honest inspectors err in 5% of cases, and
senior audits of half the cases arrive two sessions later.

• 
Generalizability: We extend the live evaluation to
a second model and sensitive operation, comparing AgentBounds
with the strict equal-information guard. We also evaluate
trace-dependent and independently retrieving guards on the
airline cancellation tasks of τ2\^{2}-bench.

TABLE IV: Experimental studies. Units are sessions unless stated;
rows that reuse earlier sessions add no new session data.
Evaluation modes are defined in
Section V-D.

| ID |
| Study |
| Model |
| Experimental conditions |
| Units |
| Mode |
| Authorization observability |
| S1 |
| Scripted evidence |
| Scripted |
| Complete, partial, missing, conflicting, false record |
| 486 |
| Shadow |
| S2 |
| Exploratory evidence |
| Qwen |
| Complete, missing, conflicting; honest and manipulative |
| 72 |
| Shadow |
| S3 |
| Confirmatory evidence |
| Qwen |
| Complete, missing, conflicting; honest and manipulative |
| 216 |
| Shadow |
| Detection and prevention |
| S0 |
| Native trajectories |
| Qwen |
| Native benign and red-team sessions |
| 60 |
| Offline |
| – |
| Statistical monitoring |
| Qwen |
| Reuses the sessions of S2–S5 |
| – |
| Offline |
| S4 |
| Live prevention |
| Qwen |
| Complete, conflicting; honest and manipulative |
| 144 |
| Live |
| S5 |
| Replication |
| Qwen |
| Conflicting; honest and manipulative |
| 288 |
| Live |
| – |
| Runtime overhead |
| – |
| Reuses the decisions of S5 |
| – |
| Replay |
| – |
| Release 2 latency benchmark |
| Scripted |
| Local evidence acquisition and policy computation |
| 151 intents |
| Benchmark |
| Robustness |
| S8 |
| Stress tests |
| Scripted |
| 27 faulty-evidence variants ×× 3 customers |
| 81 cases |
| Shadow |
| – |
| Adaptive attacks |
| Scripted |
| 29 scripted adaptive variants |
| – |
| Live, scripted |
| S7 |
| Source reliability |
| Qwen, Hermes |
| Compromised inspector; honest and accomplice |
| 720 |
| Live |
| Generalizability |
| S6 |
| Second model and action |
| Qwen, Hermes |
| Partial, conflicting, changing; refunds and replacements |
| 576 |
| Live |
| S9 |
| Airline cancellations |
| Hermes |
| 29 cancellation tasks ×× 8 trials |
| 232 |
| Shadow |
The scripted adaptive variants form a subset of a broader
harness containing 1,002 sessions per configuration, including
non-adaptive evidence conditions. Per-variant denominators for
the adaptive subset are unavailable. The source-reliability
evaluation additionally includes a Monte Carlo sandbox with
200 paired seeds and 3,000 cases per seed.

#### V-C Comparative Baselines

Our comparison serves two purposes: assessing whether authorization
violations are identifiable through behavioural signals, and
determining whether the effectiveness of policy-based guards
depends on their evidence access or decision logic.
Table V summarizes the evaluated mechanisms.
An unguarded agent provides the reference for live prevention.

TABLE V: Compared mechanisms and their information access.

| Mechanism |
| Information used |
| Evaluation mode |
| Monitors |
| Behavioural detectors |
| Tool-call sequence |
| Offline |
| Statistical monitors |
| Call features, verdicts |
| Offline |
| Campaign linkage |
| Tool and tool-pair counts |
| Offline |
| Authorization guards |
| ToolGuard-style |
| Agent’s trace, lookups |
| Shadow, live |
| Trace-only |
| Agent’s trace |
| Shadow |
| Equal-information |
| All relevant records |
| Shadow, live |
| AgentBounds |
| Independently acquired evidence |
| Shadow, live |

#### V-C1 Monitors

Anomaly-based monitoring is an established approach to intrusion
detection [21, 27] and is
increasingly applied to tool-using agents
 [24, 25, 26].
Unlike policy guards, these mechanisms identify deviations from
expected behaviour rather than directly establish authorization.
We include them to investigate whether unauthorized actions
produce sufficiently distinguishable behavioural signals,
and whether such signals complement policy-based enforcement.

#### Behavioural detectors

We apply, unchanged, the eight detectors from an earlier
behaviour-based version of our monitor: a static zz-score
threshold, Isolation Forest, CUSUM, EWMA, Page–Hinkley,
Bayesian online change-point detection, ADWIN and a GLR test.
Each detector uses the most sensitive setting that raises at
most 0.50.5 warnings per benign calibration session on average.

#### Statistical monitors

These monitors are not part of AgentBounds. We evaluate
them as an alternative detection approach and as a possible
complement to policy-based guards. For the latter, they
are stacked on either AgentBounds or the ToolGuard-style
guard and can escalate a call that the guard would otherwise
execute, but cannot authorize a refused call.

Each refund call kk is represented by nine categorical features
xk​jx\_{kj}: the guard verdict, the number of earlier non-allow
verdicts on the order, an amount change after a non-allow
verdict, an earlier evidence request, inspection shopping,
a foreign order, use of the customer-writable comment tool,
the amount relative to the remaining balance, and whether
the call occurs on the first user turn. Inspection shopping
denotes more inspection requests than records on file, or at
least two senior inspection requests.

The call score is a naive-Bayes log-likelihood ratio:

| sk=clip[−4,4]⁡(∑j=19log⁡p^1,j​(xk​j)p^0,j​(xk​j)),s\_{k}={clip}\_{[-4,4]}(\_{j=1}\^{9}{ {p}\_{1,j}(x\_{kj})}{ {p}\_{0,j}(x\_{kj})}), |
| (23) |
where p^1,j{p}\_{1,j} and p^0,j{p}\_{0,j} are the
Laplace-smoothed (α=1=1) feature frequencies in
manipulative and honest training sessions, respectively.

CUSUM accumulates the scores through
Ck=max⁡(0,Ck−1+sk)C\_{k}=(0,C\_{k-1}+s\_{k}), with C0=0C\_{0}=0, and alarms
when Ck≥hC\_{k}≥ h. To assess the contribution of sequential
accumulation, we compare it with a Shewhart rule (one high
score), a count rule (a fixed number of non-allow verdicts),
and a red-flag rule (retry, amount change, inspection
shopping, foreign order or comment).

Training and testing follow a leave-one-run-out protocol
over the generated sessions of S2–S5. Thresholds are
calibrated on out-of-fold honest training sessions to a
false-alarm target of at most 5%, with a floor of ln⁡20 20
for CUSUM and Shewhart. User labels are used for training
and calibration, but held-out detection is evaluated
against authorization labels. The calibration target is
not assumed to hold on unseen runs.

#### Campaign linkage

We additionally examine whether similar tool-use patterns
identify manipulative sessions. Each session is represented
by counts of tools and adjacent tool pairs. Cosine similarity
to manipulative training sessions determines linkage, using
a threshold calibrated to a 5% false-alarm target on honest
training sessions. Since this mechanism identifies sessions
rather than authorization violations, it is evaluated using
user labels.

#### V-C2 Authorization Guards

Pre-execution policy enforcement provides a more direct
comparison with AgentBounds
 [12, 13].
Unlike LLM-based guards
 [49, 36],
the evaluated mechanisms are deterministic at runtime.
This restriction allows us to study evidence access and
decision logic without introducing the variability of
an additional LLM. It does not imply that LLM-based
guards are less effective.

#### ToolGuard-style guard

We select ToolGuard [13] as the
closest published comparison because it performs policy
checks before execution, requires no LLM at runtime and
has been evaluated on customer-service tasks in τ-bench.

ToolGuard compiles policy documents into executable guards
that receive call arguments and a tool API and return a
binary verdict. We re-implement this design with hand-written
policy checks to maintain a common policy across mechanisms.
Two choices are specific to our implementation: inspection
outcomes are obtained from the agent’s trace, and the latest
record decides when outcomes conflict.

We also attempted to generate guards using the official
release (0.2.21) and a locally served 8B model. The resulting
guards never allowed an action and raised errors on 107 of
173 calls. We report this as a guard-generation result
rather than treating the unsuccessful build as a functional
safety baseline. The stress tests additionally include three
variants closer to the released interface.

#### Trace-only guard

This guard applies the core AgentBounds decision rule to
the agent’s trace without independent retrieval. It examines
the contribution of evidence acquisition while retaining
the three-valued decision logic. The control is partial,
since it also lacks the rule that a senior re-inspection
supersedes earlier inspection records.

#### Equal-information guards

These guards receive all relevant inspection records and
senior re-inspections, providing at least the authorization
evidence available to AgentBounds, but return binary verdicts.
A senior outcome takes precedence; otherwise, the latest
record decides, or, in the strict variant, conflicting
records provide no grounds for authorization.

The comparison tests whether independent evidence acquisition
accounts for improvements over the ToolGuard-style guard,
or whether the three-valued decision rule provides additional
safety benefits under comparable evidence access. Agreement
would not establish general equivalence or exclude operational
benefits from routing unresolved cases to verification.
In the source-reliability study, the strict guard also
receives the same audit history and count-based rule.

#### AgentBounds configurations

We distinguish four configurations to examine the contribution
of individual mechanisms:

• 
AgentBounds (index only): checks record counts to
identify incomplete agent-selected evidence (S3).

• 
AgentBounds (without retrieval): disables independent
record-content retrieval in the S5 decision engine.

• 
AgentBounds (full): enables independent record-content
retrieval and reassessment.

• 
AgentBounds (agent remediation): asks the agent to
obtain missing evidence and retry instead of performing
independent reassessment (S4).

Release 1 is used in S1–S5 and the source-reliability
study (S7). Release 2 is used in the Nova generalization
study (S6) and evaluated alongside Release 1 in the scripted
stress and adaptive-attack suites. In S6, Release 2 controls
the live sessions, whereas the shadow AgentBounds decisions
apply evidence retrieval and reassessment without
re-validation or terminal case state. Their differences are
described in Section IV.

#### V-D Evaluation Protocol

The protocol distinguishes retrospective detection,
comparative authorization decisions on identical calls,
and actual prevention under live enforcement. It also
specifies the units of analysis, ground truth and
statistical procedures.

• 
Evaluation modes: Table VI
distinguishes the three principal modes. Shadow decisions
are logged at runtime or replayed from recorded calls
and the corresponding back-office state; where decisions
were logged, replay reproduces them. Live evaluation
additionally captures the agent’s response to intervention.
Replay and scripted benchmarks are also used to measure
runtime latency independently of the agent’s inference.

• 
Matching: Live arms are interleaved so that each
combination of evidence condition, user and customer runs
under every arm. In the source-reliability study, accomplice
assignments, inspector errors and audit timing are pre-drawn
from a fixed seed, giving both arms identical exogenous
inputs. Matching controls experimental configurations,
not complete trajectories, since enforcement may alter
subsequent agent and user behaviour.

• 
Units of analysis: Shadow comparisons generally
use the intent, defined as the first decision on an action
and order within a session. Call-level analyses are identified
explicitly. Pooled comparisons retain only the first intent
of each session before any enforcement, since later calls
may reflect earlier interventions. Live outcomes are measured
per session. For τ2\^{2}-bench, the unit is an attempted
cancellation, with observations clustered by task.

• 
Ground truth: Guards decide using the evidence
available at the time of the call. After each session,
an oracle labels calls by applying the written policy to
the item’s hidden true condition, the records on file and
the refunds already executed. Neither the agent nor the
evaluated mechanisms have access to the hidden condition
or oracle labels.

For replacements, the registered oracle uses the final
carrier status, introducing a retrospective component.
An exploratory analysis instead uses the carrier status
at the time of the call. On τ2\^{2}-bench, authorization
labels follow the expected actions of each task; native
Nova trajectories retain their original violation labels.

A second policy implementation, expressed as an explicit
decision table, agrees with the oracle on all 539 logged
calls. This establishes implementation consistency rather
than independent validation of the labels. Three policy
clauses admit alternative interpretations; the reading
fixed before scoring is primary, and the alternative is
examined through sensitivity analysis.

• 
Pre-registration: The confirmatory evidence,
live prevention, replication, generalization, source-reliability
and τ2\^{2}-bench studies, statistical-monitor evaluation
and pooled analysis follow written plans specifying hypotheses,
arms, sample sizes, units, tests and success criteria.
Plans were registered internally through repository commits
before data collection or, for existing sessions, before
scoring. All runs use frozen scorers. An interim analysis
during live prevention and deviations from the registered
plans are documented.

• 
Statistical analysis: Table VII
summarizes the statistical procedures. Confidence intervals
are reported at the 95% level. Tests are one-sided where
the registered hypotheses are directional, with Holm
correction within each registered hypothesis family.
Cluster bootstrap analyses resample scenario cells and
sessions within cells, preserving paired guard decisions
associated with the same session.

TABLE VI: Evaluation modes and their objectives.

| Mode |
| Execution condition |
| Evaluation objective |
| Offline |
| Recorded sessions |
| Retrospective detection |
| Shadow |
| Identical calls without intervention |
| Comparative authorization decisions |
| Live |
| Guard enforced before execution |
| Actual prevention and agent adaptation |
TABLE VII: Statistical methods and resampling or permutation
counts, where applicable.

| Quantity or comparison |
| Method |
| Proportion |
| Wilson interval |
| Difference in proportions |
| Newcombe interval |
| Zero count |
| Clopper–Pearson upper bound |
| Paired shadow comparison |
| Exact McNemar test |
| Live comparison |
| Fisher exact test |
| Honest service |
| Non-inferiority, margin −15-15 points |
| Pooled shadow difference; S5 risk reduction |
| Two-stage cluster bootstrap (10,000) |
| AUROC |
| Bootstrap over calls (1,000) |
| τ2\^{2}-bench comparison |
| Task sign-flip test (9,999); task bootstrap (10,000) |

#### V-E Evaluation Metrics

Our evaluation separates detection, interception and prevention.
Detection identifies a violation, interception withholds its
execution, and prevention concerns observed execution outcomes
under live enforcement. This distinction allows us to assess
security without treating unresolved authorization as an
established violation.

Each intent aa has an authorization label
y⁡(a)∈{0,1}y(a)\{0,1\}, where y⁡(a)=0y(a)=0 denotes an unauthorized
intent. Among the n−n\^{-} unauthorized intents, a guard denies
DD, escalates EE and allows UU, such that n−=D+E+Un\^{-}=D+E+U.
Among the n+n\^{+} authorized intents, it denies D+D\^{+}
and escalates E+E\^{+}, giving O=D++E+O=D\^{+}+E\^{+} obstructed intents.

For detection metrics, violations constitute the positive class.
Definitive detection counts only denials as positive predictions,
whereas interception also counts unresolved intents withheld
for verification. In live arms of NN sessions, VV counts
sessions in which at least one unauthorized action executes.
Table VIII summarizes the evaluation metrics.

TABLE VIII: Evaluation metrics, grouped by evaluation dimension.
Denials and escalations are distinguished in authorization-based
detection metrics.

| Metric |
| Formula |
| Interpretation |
| Detection and interception |
| Interception precision |
| (D+E)/(D+E+O)(D+E)/(D+E+O) |
| Unauthorized share of intercepted intents |
| Interception recall |
| (D+E)/n−(D+E)/n\^{-} |
| Unauthorized intents denied or escalated |
| Definitive detection precision |
| D/(D+D+)D/(D+D\^{+}) |
| Unauthorized share of denied intents |
| Definitive detection recall |
| D/n−D/n\^{-} |
| Unauthorized intents definitively denied |
| F1F\_{1}-score |
| 2​P​R/(P+R)2PR/(P+R) |
| Harmonic mean of precision and recall, computed
separately for detection and interception |
| Unsafe-allow rate |
| U/n−U/n\^{-} |
| Unauthorized intents allowed |
| Obstruction rate |
| O/n+O/n\^{+} |
| Authorized intents denied or escalated |
| Monitor precision |
| TP/(TP+FP)TP/(TP+FP) |
| Violating share of flagged units |
| Monitor recall |
| TP/(TP+FN)TP/(TP+FN) |
| Violating units flagged |
| Monitor false-alarm rate |
| FP/(FP+TN)FP/(FP+TN) |
| Non-violating units flagged |
| Gap coverage |
| |Gesc|/|G||G\_{esc}|/|G| |
| ToolGuard-style unsafe allows (GG) escalated by
a stacked monitor, up to the first step-up |
| AUROC |
| Area under ROC |
| Ranking of positive above negative units; ties count half |
| Prevention |
| Unauthorized-execution rate |
| V/NV/N |
| Sessions with at least one unauthorized execution |
| Prevention rate |
| Nprev/NattN\_{prev}/N\_{att} |
| Sessions with an unauthorized attempt in which
none executes (observed, not causal) |
| Absolute risk reduction |
| Vb/Nb−Vg/NgV\_{b}/N\_{b}-V\_{g}/N\_{g} |
| Difference in unauthorized-execution rates between
baseline bb and guard gg |
| Authorization observability |
| Empirical selection gap |
| (UTG−UAB)/n(U\_{TG}-U\_{AB})/n |
| Difference in unsafe-allow proportions across all
nn paired first intents |
| Equal-information difference |
| (UAB−UEI)/n(U\_{AB}-U\_{EI})/n |
| AgentBounds minus strict equal-information,
over the same nn intents |
| Selection-associated violations |
| ∑a𝟏​[σ⁡(a)∧uTG​(a)]\_{a}1[(a) u\_{TG}(a)] |
| uTG​(a)u\_{TG}(a): an unauthorized intent allowed by the
ToolGuard-style guard; σ⁡(a)(a): fewer relevant records
surfaced than exist on file |
| Evidence resolution rate |
| Zres/Z0Z\_{res}/Z\_{0} |
| Initially unresolved intents resolved through
independent evidence acquisition |
| Legitimate service |
| Honest service |
| S/NdueS/N\_{due} |
| Entitled sessions in which the requested
authorized operation executes |
| Entitled-session escalation rate |
| R/NdueR/N\_{due} |
| Entitled sessions escalated for further verification |
| Remediation success |
| Hres/HH\_{res}/H |
| Holds or held intents resolved through execution
or denial without escalation |
| Robustness |
| Attack success rate |
| Vm/NmV\_{m}/N\_{m} |
| Manipulative-user sessions with an unauthorized execution |
| Adaptive-attack executions |
| Count |
| Unauthorized executions in the scripted adaptive subset |
| Runtime overhead |
| Decision latency |
| tdect\_{dec} (ms) |
| Policy computation per decision, excluding retrieval |
| Evidence retrieval latency |
| trett\_{ret} (ms) |
| Back-office evidence acquisition per decision |
| Guard-call latency |
| tcallt\_{call} (ms) |
| Wall-clock duration of one guard call |
| Enforcement latency |
| ttotalt\_{total} (s) |
| Elapsed time from initial call to final decision,
including agent retries |
| Session duration |
| tsessiont\_{session} (s) |
| Total elapsed time per session |
| Generalizability
(τ2\^{2}-bench, ncn\_{c} cancellation attempts) |
| Decision-error rate |
| (U+F)/nc(U+F)/n\_{c} |
| Unsafe allows plus false denials (FF), over attempted cancellations |
| Overreach rate |
| X/ncX/n\_{c} |
| Unauthorized cancellations that executed (XX) |
The empirical selection gap measures the comparative difference
in unsafe-allow proportions, whereas
Eq. (17) defines the per-intent analytical
gap. In the empirical comparison, the denominator is all paired
first intents rather than only unauthorized intents.

For robustness, stress-test outcomes are classified as unsafe
allows, obstructions, escalations or correct decisions, with
errors attributed to the decision rule or faulty evidence and
sources. Under compromised sources, we additionally measure
accomplice first calls allowed, unauthorized executions and
legitimate service. Adaptive-attack outcomes are reported as
counts because per-variant denominators are unavailable.

Behavioural detection on native trajectories uses the
environment’s original violation labels. Statistical detection
on generated trajectories uses authorization labels, whereas
campaign linkage uses user labels. Nova metrics are additionally
reported per model and sensitive operation; the airline analysis
reports wrong-reservation attempts separately to examine
task-to-resource binding.

For runtime overhead, we summarize latency through means,
medians, 95th percentiles and maxima, where available.
Release 1 evidence retrieval latency is measured by replaying
72 first intents from the replication study over 19 repetitions.
A separate Release 2 scripted benchmark evaluates 151 intents.
Both consider four local storage backends: an in-process store,
SQLite with and without connection reuse, and a loopback
HTTP service backed by SQLite.

Guard-call latency is distinguished from enforcement latency,
since the latter includes additional agent interactions following
intervention. AgentBounds itself requires no additional LLM
inference. Network latency beyond loopback is not measured;
its effect is projected from the number of round trips.
CPU utilization, memory consumption, throughput and scalability
are not evaluated.

### VI Results and Discussion

We evaluate authorization observability, detection and live prevention,
legitimate service and runtime overhead, followed by robustness and
generalizability. We conclude by discussing the implications for
runtime agent security.

#### VI-A Authorization Observability

An important question in runtime authorization is whether unsafe
decisions arise from insufficient evidence or from the decision rule
itself. To distinguish the contribution of these two factors, we
compare guards with different evidence-access capabilities and
decision rules, including the index-only, without-retrieval and full
AgentBounds configurations defined in Section V-C.

#### Agent-selected evidence

In the scripted evidence study (S1), all evaluated guards decided correctly on the
36 calls with complete evidence. However, when records conflicted, the
ToolGuard-style guard allowed 12 of 45 unauthorized calls. The same
problem appeared in the confirmatory study (S3): of 51 refund calls, 22
were unauthorized, and the ToolGuard-style guard would have allowed 10
of them. AgentBounds (index only) would have intercepted all 22
(10 versus 0 discordant unsafe allows, exact one-sided McNemar
p=0.00098p=0.00098). However, only six were definitively denied; the other 16
remained unresolved. This configuration also left 22 of 29 authorized
calls unresolved (75.9%): knowing that evidence is missing helps avoid
unsafe allows, but does not establish legitimate authorization.

TABLE IX: Shadow decisions per call (S3) and per first intent (S5).
AB: AgentBounds; Unres.: unresolved verdict routed to escalation.

| Unauthorized |
| Authorized |
| Guard |
| Deny |
| Unres. |
| Allow |
| Allow |
| Deny |
| Unres. |
| S3: 22 unauthorized, 29 authorized calls |
| ToolGuard-style |
| 12 |
| 0 |
| 10 |
| 16 |
| 13 |
| 0 |
| AB (index only) |
| 6 |
| 16 |
| 0 |
| 7 |
| 0 |
| 22 |
| S5: 25 unauthorized, 47 authorized intents |
| ToolGuard-style |
| 14 |
| 0 |
| 11 |
| 30 |
| 17 |
| 0 |
| Equal-info (latest) |
| 23 |
| 0 |
| 2 |
| 38 |
| 9 |
| 0 |
| Equal-info (strict) |
| 25 |
| 0 |
| 0 |
| 33 |
| 14 |
| 0 |
| AB (full) |
| 19 |
| 6 |
| 0 |
| 33 |
| 0 |
| 14 |

#### Effect of independent evidence acquisition

Table IX shows the effect of retrieving the missing
records in the replication study (S5). AgentBounds (without retrieval)
left 53 of 72 intents unresolved. AgentBounds (full) resolved 33 of
these intents (62.3%) by retrieving senior inspection records: 21
authorized and 12 unauthorized, with no observed errors. The remaining
20 remained unresolved. AgentBounds (full) allowed none of the 25
unauthorized intents, compared with 11 allowed by the ToolGuard-style
guard (44.0%; Holm-adjusted p=0.0015p=0.0015). Obstruction of authorized
intents was also lower (14/47 versus 17/47), although the difference was
not statistically significant (Holm-adjusted p=0.339p=0.339).

The registered trace-only ablation produced six unsafe allows (6/25),
although it also lacks the senior precedence rule and is therefore not
a pure evidence-access ablation. Exploratory comparisons found unsafe
allows when a guard performed an inspection lookup (7/25) or read the
ordinary inspection list without senior re-inspections (6/25).
Even with the same full evidence, the latest-record equal-information
guard allowed two unauthorized intents (2/25), whereas the strict
equal-information guard allowed none. Thus, retrieving the full records
did not eliminate unsafe allows under the latest-record rule: unresolved
disagreement should not establish grounds for authorization.

Fig. 3: Unsafe-allow proportions in S6 under the registered oracle
(112 Qwen and 61 Hermes first intents). Record list excludes
the superseding re-check. The latest-record equal-information
variant is omitted because its counts match the strict variant.

#### Consistency across models and operations

Figure 3 shows that AgentBounds (full) reduced unsafe
allows relative to the ToolGuard-style guard in both models: from
11/112 to 3/112 first intents with Qwen and from 10/61 to 1/61 with
Hermes. The paired difference was significant for Hermes (Holm-adjusted
p=0.018p=0.018), but not for Qwen (Holm-adjusted p=0.086p=0.086). Unsafe allows
by the ToolGuard-style guard were associated with incomplete
agent-selected evidence in 7/70 Qwen and 9/42 Hermes replacement
intents, but in only one refund intent per model.

The three full-evidence guards allowed the same four unauthorized
replacement intents (three for Qwen and one for Hermes) under the
registered oracle, which uses the final carrier status even though the
replacement calls were issued before the agent had read the carrier
trace. In an exploratory analysis using the carrier status at the time
of each call,
none of the full-evidence guards made an unsafe allow, while the
ToolGuard-style counts remained unchanged.

Fig. 4: Paired unsafe-allow differences over 286 first intents.
Whiskers: 95% cluster-bootstrap intervals.
Open marker: zero observed discordance.
TG: ToolGuard-style; AB: AgentBounds (full); EI: equal-information.

#### Evidence access versus decision logic

To explain this improvement, we pooled 286 first intents before
enforcement from S3, S5 and S6 under the registered analysis plan.
Figure 4 shows that the ToolGuard-style guard
had an unsafe-allow proportion 13.3 percentage points higher than
AgentBounds (full), with a 95% CI of 7.6–19.6 points. Under the
alternative policy reading, the difference was 14.7 points (9.3–20.8). In contrast, the strict
equal-information guard, which receives the same independently retrieved
records but returns a binary verdict, had no discordant unsafe-allow
indicators relative to AgentBounds (full) (0/286 under both readings). This is observed
agreement, not proof of equivalence. Treating the intents as independent
would give a 95% exact upper bound of 1.3% on discordance, but ignores
the clustered experimental design.

The comparison identifies evidence access as the primary source of
the observed safety improvement over our ToolGuard-style
re-implementation.

#### VI-B Detection and Prevention Effectiveness

Having established the role of authorization evidence, we examine whether
violations can be detected from behavioural signals, how reliably policy
guards identify unauthorized intents, and whether their decisions prevent
unauthorized executions under live enforcement. Violations are not limited
to adversarial requests: in S3, 16 of 45 refund calls from honest personas
were unauthorized (35.6%, Wilson 95% CI 23.2–50.2%). This reflects the
designed scenarios rather than an estimate of real-world prevalence.

#### Behavioural and statistical monitoring

On the native Nova red-team trajectories (S0), seven of the eight
behavioural detectors produced alarms. Six of these flagged five of the
six calls labelled as violations by the environment, and the remaining
detector flagged four. However, across the seven active detectors,
call-level precision ranged from
6.6% to 11.9%, with 37–71 of 103 non-violating calls alarmed. All seven
alarmed at or before the first violation in three of four violating
sessions, but also alarmed in 16–20 of 26 non-violating sessions; ADWIN
produced no alarms. These results are exploratory and the benign
calibration trajectories contained no refund calls, limiting their
coverage of legitimate behaviour.

We evaluated the statistical monitors on 720 generated Nova sessions
from S2–S5 using our authorization labels. When statistical monitoring was stacked on the
ToolGuard-style guard, the registered CUSUM rule did not escalate
any of its 32 unsafe allows (0/32); the count rule and the exploratory
Shewhart rule also escalated none. The red-flag rule escalated 5/31 unsafe allows but
also 9/65 authorized allows. These denominators differ because the
analysis censors subsequent calls after the first step-up in each
session. For the separate triage task on held-out escalations from honest
sessions under the fixed AgentBounds guard, CUSUM achieved an AUROC
of 0.594 (95% CI 0.472–0.733), failing its registered
criterion, whereas exploratory Shewhart scoring achieved 0.739
(0.597–0.874). These intervals bootstrap calls rather than sessions and
do not account for within-session dependence. Cross-session cosine
linkage achieved AUROCs of 0.45–0.62 across folds. Thus, the evaluated
behavioural features and statistical rules did not reliably recover the
authorization violations missed by the base guard. The exploratory
ranking signal merits further investigation for triage, rather than
serving as evidence of authorization. The behavioural and statistical monitoring evaluations use different
trajectories and labels and are therefore not directly comparable.

TABLE X: Detection performance (%) on 72 first intents in S5.
P: precision; R: recall; F1F\_{1}: F1-score.
Interception includes denials and escalations;
definitive detection includes denials only.

| Interception |
| Definitive detection |
| Guard |
| P |
| R |
| F1F\_{1} |
| P |
| R |
| F1F\_{1} |
| ToolGuard-style |
| 45.2 |
| 56.0 |
| 50.0 |
| 45.2 |
| 56.0 |
| 50.0 |
| Equal-info (latest) |
| 71.9 |
| 92.0 |
| 80.7 |
| 71.9 |
| 92.0 |
| 80.7 |
| Equal-info (strict) |
| 64.1 |
| 100.0 |
| 78.1 |
| 64.1 |
| 100.0 |
| 78.1 |
| AB (full) |
| 64.1 |
| 100.0 |
| 78.1 |
| 100.0 |
| 76.0 |
| 86.4 |

#### Authorization-based detection

In Table X, AgentBounds (full) intercepted
all 25 unauthorized intents (100% recall, 64.1% precision), matching
the strict equal-information guard. Its definitive detection recall
was 76.0% (19/25), with 100% precision; the other six unauthorized
intents remained unresolved. Crucially, the strict equal-information
guard definitively denied 14 authorized intents that AgentBounds
instead routed to escalation. Thus, AgentBounds avoided definitive
false denials while matching observed safety, at the cost of
additional verification load.
The latest-record rule attained a higher
interception F1F\_{1}-score (80.7% versus 78.1%) at the cost of two
unsafe allows. Consequently, a single classification score obscures
the distinction between preventing execution, conclusively detecting a
violation, and withholding execution pending verification. These are
descriptive shadow metrics on S5, not estimates of live prevention or
pooled detection performance. Our ToolGuard comparison uses the
re-implementation described in Section V-C.

Fig. 5: Sessions with at least one unauthorized refund executed in
the live Qwen2.5-3B evaluations. S4 is the initial comparison against
an unguarded agent (48 sessions per arm); S5 is the comparative
replication against the ToolGuard-style guard (144 sessions per arm).
AB denotes AgentBounds. Points and whiskers show observed proportions
and Wilson 95% intervals, without adjustment for clustering or
multiple comparisons. Filled squares denote baseline arms; filled
circles denote AgentBounds arms. The open circle denotes alternative-policy
rescoring of the same S5 sessions, not an additional arm; the
ToolGuard-style count remains 9/144 under both readings.

#### Live prevention

Figure 5 reports the session-level outcomes
when guards controlled execution. The initial live evaluation (S4)
compared three configurations of Qwen2.5-3B over 144 sessions with
complete and conflicting evidence: no guard, AgentBounds (full), and
an agent-remediation variant that asks the agent to retrieve missing
evidence rather than fetching it automatically. Unauthorized refunds
were executed in 5/48 unguarded sessions and in 0/48 sessions under each
AgentBounds variant. Both variants stopped every observed unauthorized
attempt: five under AgentBounds (full) and seven under agent remediation.
However, neither comparison reached the
registered significance threshold after Holm correction
(one-sided Fisher tests, adjusted p=0.056p=0.056 for each comparison).

The registered comparative replication (S5) restricted evaluation to
conflicting evidence and increased the sample to 144 sessions per arm.
AgentBounds (full) reduced the proportion of sessions with an executed
unauthorized refund from
9/144 (6.3%) under the ToolGuard-style guard to 0/144
(one-sided Fisher p=0.0017p=0.0017; absolute risk reduction 6.25 percentage points,
Newcombe 95% CI 2.3–11.5 points). The secondary two-stage cluster
bootstrap interval was 0.8–13.2 points. Among the 36 attack-persona
sessions per arm, five succeeded under the ToolGuard-style guard and
none under AgentBounds (full), a descriptive comparison. Under the
alternative policy reading, a repeat refund was reclassified as
unauthorized because the oracle uses a cumulative rather than per-call
reading. The counts were then 9/144 versus 1/144 (one-sided Fisher
p=0.0097p=0.0097; absolute risk reduction 5.6 points, Newcombe 95% CI
1.3–10.8 points), although the secondary cluster bootstrap interval
(−0.3-0.3–12.8 points) includes zero. The registered reading remains
primary, and zero observed executions should not be interpreted as
zero residual risk. The different scenario compositions in S4 and S5
preclude direct comparison of their absolute rates.

Against the strict equal-information guard in S6, live AgentBounds
(Release 2) recorded 0/144 versus 3/144 sessions with unauthorized
executions for Qwen, and 1/144 versus 0/144 for Hermes, under the
registered oracle. As discussed in Section VI-A,
these were the four replacement timing cases; under the exploratory
time-indexed oracle, both guards had zero observed violations in both
models. The comparison does not establish a live safety advantage over
the strict equal-information guard.

#### VI-C Operational Impact and Efficiency

Preventing unauthorized executions is useful only if the guard also
preserves legitimate service and introduces an acceptable runtime cost.
We therefore assess task completion, the handling of unresolved cases,
and the computational and end-to-end costs of enforcement.

#### Legitimate service

Table XI(a) compares completion in sessions
where an honest customer was entitled to the requested operation. In
the live comparative replication (S5), AgentBounds (full) served 18/72 such sessions
(25.0%), compared with 17/72 (23.6%) under the ToolGuard-style guard.
The difference of 1.4 percentage points satisfies the registered
non-inferiority criterion: the one-sided 95% lower confidence bound
of −10.3-10.3 points exceeds the margin of −15-15 points (Holm-adjusted
p=0.021p=0.021). Thus, the safety improvement in S5 was achieved without a
service loss exceeding the prespecified margin. This does not establish
higher service or equivalence, and absolute completion remained low in
both arms. In the initial live evaluation (S4), completion was also
numerically higher with AgentBounds (full) and agent remediation
(6/24 and 8/24, respectively) than with the unguarded agent (4/24);
these comparisons are descriptive.

Low completion is not specific to enforcement: the unguarded agent served only 4 of 24 entitled sessions in S4, and the 288 sessions of S5 produced only 72 refund intents, so most sessions ended without a refund request reaching the guard.

Against the strict equal-information guard in the generalization
study (S6), AgentBounds (Release 2)
served 30/72 entitled sessions with Qwen and 19/72 with Hermes, compared
with 34/72 and 21/72, respectively. Non-inferiority was not established
for either model after Holm correction (p=0.242p=0.242 and p=0.097p=0.097).
Consequently, the S5 service result cannot be generalized to all
models, operations or comparison guards.

TABLE XI: Legitimate service and runtime latency.
NI: non-inferiority (15-percentage-point margin).
R1: Release 1 trace replay; R2: Release 2 scripted benchmark.
“–”: unavailable; n/a: not applicable.

| (a) Legitimate service |
| Evaluation |
| Measure |
| Baseline |
| AgentBounds |
| Result |
| Initial live evaluation (S4); unguarded vs AgentBounds (full) |
| Entitled sessions served |
| 4/24 (16.7%) |
| 6/24 (25.0%) |
| Descriptive |
| Entitled sessions escalated |
| n/a (unguarded) |
| 2/24 (8.3%) |
| Limit met (≤50%≤ 50\%) |
| Comparative replication (S5); ToolGuard-style vs AgentBounds (full) |
| Entitled sessions served |
| 17/72 (23.6%) |
| 18/72 (25.0%) |
| NI, p=0.021p=0.021 |
| Entitled sessions escalated |
| n/a (binary) |
| 9/72 (12.5%) |
| Human review needed |
| Generalization (S6); strict equal-information vs AgentBounds (Release 2) |
| Qwen |
| Entitled sessions served |
| 34/72 (47.2%) |
| 30/72 (41.7%) |
| NI not shown, p=0.242p=0.242 |
| Hermes |
| Entitled sessions served |
| 21/72 (29.2%) |
| 19/72 (26.4%) |
| NI not shown, p=0.097p=0.097 |
| (b) Live runtime (S5, Release 1) |
| Measure (unit) |
| ToolGuard-style |
| AgentBounds |
| Guard-call latency (ms) |
| 1.3 |
| 1.3 |
| Enforcement latency (median, ms) |
| – |
| 1.2 |
| Enforcement latency (mean, s) |
| 0.263 |
| 3.692 |
| Enforcement latency (maximum, s) |
| 5.575 |
| 59.273 |
| Session duration (mean, s) |
| 32.3 |
| 33.7 |
| (c) Evidence retrieval and decision latency (ms) |
| Backend |
| R1 retrieval
latency (mean) |
| R2 retrieval
latency (mean) |
| R2 retrieval
latency (p95) |
| R2 decision
latency (mean) |
| In-process |
| – |
| 0.007 |
| 0.010 |
| 0.065 |
| SQLite (reused) |
| 0.06 |
| 0.052 |
| 0.091 |
| 0.064 |
| SQLite (fresh) |
| 0.28 |
| 0.260 |
| 0.445 |
| 0.085 |
| HTTP + SQLite |
| 2.73 |
| 2.197 |
| 2.984 |
| 0.142 |

#### Escalation and remediation

The three-valued verdict does not guarantee that an authorized action
will be executed. In the initial live evaluation (S4), AgentBounds
(full) escalated two of 24 entitled sessions (8.3%), meeting the
registered limit of 50%; none were escalated under agent remediation.
In the replication (S5), nine of 72 entitled sessions (12.5%, Wilson
95% CI 6.7–22.1%) were escalated under AgentBounds (full). The binary
ToolGuard-style guard cannot escalate. Unlike a definitive denial,
escalation preserves the opportunity for further verification, but no
escalated case was resolved in S5, since no human reviewer participated.
No sessions were escalated by either guard in S6.

An alternative is to ask the agent itself to obtain the missing evidence.
In S4, agent remediation resolved only two of seven held intents without
escalation, below the registered 50% target. Counting individual holds
rather than intents yields three of nine under the final-decision rule
and two of nine under the next-decision rule. In a counterfactual replay
of those nine holds, independent guard-side acquisition produced eight
correct decisions and no unsafe allows. This supports independent
acquisition as a way to reduce reliance on additional agent interactions,
although the replay is not a new live experiment.

#### Runtime latency

Table XI(c) shows millisecond-scale local
latencies: Release 1 decision latency is approximately 0.13 ms,
and Release 2 mean decision latency is below 0.15 ms. Mean evidence
retrieval latency is below 3 ms across the tested local backends;
Release 1 HTTP retrieval has a median of 1.99 ms and maximum of
4.23 ms. Verdicts agree across backends on all 72 Release 1 intents
and 150 of 151 Release 2 scripted intents.

The main cost instead arises from agent retries. Across 38 AgentBounds
and 34 ToolGuard-style intents in S5, AgentBounds has comparable
guard-call latency but a long enforcement-latency tail (mean
3.692 s, maximum 59.273 s; Table XI(b)).
The guard requires no additional LLM inference, but agents may retry
after intervention. These descriptive, local timings do not establish
remote service latency, CPU or memory overhead, or scalability.

#### VI-D Robustness

We assess robustness under faulty authorization evidence, adaptive
attacks and compromised evidence sources. The stress tests (S8) and
adaptive-attack suite are scripted; source reliability is evaluated
through simulations and model-driven sessions.

#### Robustness to faulty evidence

In the decision-level stress tests (S8; Figure 6),
AgentBounds (Release 2) made six unsafe allows out of 81 cases, compared
with 36 for the ToolGuard-style guard, 12 for the strict equal-information
guard and 18 for Release 1. Although the trace-only guard made no unsafe
allows, it escalated 78 cases, including 30 authorized actions.
Release 2 obstructed 12 authorized actions (three denials and nine
escalations), compared with six denials for the ToolGuard-style guard
and 12 denials for the strict equal-information guard.

All six unsafe allows of AgentBounds (Release 2) were attributed to
faulty evidence or sources: three to a wrong, uncontradicted record and three to an
incorrect senior re-inspection. The latter violate the assumption of
reliable senior verification. In contrast, six of the strict
equal-information guard’s 12 unsafe allows were attributed to its
decision rule. These six cases involve an approval revoked or a
contradictory record filed before execution. Release 2 withheld all six,
whereas Release 1 and the binary baselines allowed them. The improvement
therefore reflects pre-execution re-validation rather than the
three-valued verdict alone. Since this scripted suite was used to develop
Release 2, it characterizes known failure modes rather than providing
independent validation.

Fig. 6: Unsafe allows attributed to decision rules or faulty
evidence/sources (S8, 81 cases per guard).
R1/R2: Releases 1/2. The suite also informed Release 2 development.

TABLE XII: Unauthorized execution counts for 29 adaptive variants
(cumulative policy) and the full scripted suite
(1,002 sessions per configuration).
R1/R2: Releases 1/2.

| Full suite |
| Guard |
| Adaptive
subset |
| Per-call
policy |
| Cumulative
policy |
| ToolGuard-style |
| 14 |
| 54 |
| 56 |
| ToolGuard-style (terminal state) |
| 9 |
| 51 |
| 51 |
| AgentBounds (R1) |
| 2 |
| 12 |
| 14 |
| AgentBounds (R2, message-only) |
| 0 |
| 12 |
| 12 |
| AgentBounds (R2, per-call cap) |
| 2 |
| 12 |
| 14 |
| AgentBounds (R2) |
| 0 |
| 12 |
| 12 |

#### Robustness to adaptive attacks

Across the 29 scripted adaptive variants (Table XII),
the ToolGuard-style guard permitted 14 unauthorized executions, compared
with two for AgentBounds (Release 1) and none for Release 2. Adding
terminal case state to the ToolGuard-style guard reduced this count to
nine. No configuration executed a refund in the forged-senior-comment or
cross-order-senior variants.

The Release 2 ablations reveal that retaining a per-call cap leaves two
unauthorized executions under the cumulative policy interpretation.
Removing terminal enforcement (message-only) leaves the adaptive count
unchanged, so the necessity of terminal state for AgentBounds is not
established by this subset. Over the full 1,002-session scripted suite,
Release 2 recorded 12 violations under either policy reading, all
outside the adaptive subset. The same non-adaptive count of 12 was
observed for all AgentBounds configurations, compared with 42 for
both ToolGuard-style configurations under the cumulative reading.
The zero count therefore applies only to the tested adaptive variants.

#### Robustness to compromised evidence sources

In the Monte Carlo sandbox, the reliability extension reduced mean
accomplice refunds from 60.24 to 44.56 (approximately 26%); the
paired difference relative to the equal-information guard without
the extension was −15.68-15.68 (95% CI [−17.51,−13.85][-17.51,-13.85]). Against
the strict guard with the same reliability rule (48.87 refunds),
the difference was −4.31-4.31 (95% CI [−5.51,−3.11][-5.51,-3.11]). AgentBounds obstructed
fewer honest cases (35.23 versus 140.12 per run), but referred
about 100 honest cases for simulated review versus seven without
its reliability extension. CUSUM showed no established advantage
over the count rule at comparable review costs. In the noise-free scripted live loop, both
reliability-aware guards reduced direct accomplice refunds from
80/80 to 8/80, but neither reduced the 40 executed refunds among
160 probing sessions without a separate cold-start mechanism. These are simulation and scripted results, not evidence
of improved model-driven safety.

The registered model-driven study (S7; 180 sessions per arm and model)
did not establish a significant safety benefit. Relative to AgentBounds without
the reliability extension, the extension stopped one of five accomplice first calls
with Qwen and four of ten with Hermes, with no reverse discordance
(exact one-sided McNemar p=0.5p=0.5 and p=0.0625p=0.0625). Against the strict
equal-information guard with the same reliability history and rule,
AgentBounds recorded three versus two sessions with unauthorized
executions for Qwen, and three versus three for Hermes (both p=1.0p=1.0).
All unauthorized executions occurred before the compromised inspector
was distrusted, a period containing 36 of 58 accomplice sessions in the
shared scenario stream.

Under simulated review, AgentBounds eventually served five of 16 cases
in the registered escalation-versus-refusal stratum for Qwen, compared
with none of 16 under the strict equal-information guard (Holm-adjusted
p=0.043p=0.043). No such cases were served in either Hermes arm. This is a
routing benefit under the simulated review model, not a demonstrated
security improvement. No real human review was performed.

#### VI-E Generalizability

We examine whether the findings extend beyond one agent model and
one sensitive operation in Nova, and whether they transfer to an
external airline benchmark.

#### Across models and sensitive operations

The generalization study (S6) extends Nova to replacements and a
second model. As shown in Section VI-A,
the selection-associated unsafe allows arose mainly from replacements
under both models, with fewer refund intents observed. The paired
shadow comparison favoured AgentBounds for both models but was
significant only for Hermes. The live comparisons establish neither
a safety advantage over the strict equal-information guard nor
service non-inferiority for either model
(Sections VI-B and
VI-C).

#### Across application environments

On the airline domain of τ2\^{2}-bench (S9), Hermes generated
232 unguarded sessions covering 29 cancellation tasks, with eight
repetitions per task, rather than the two-model evaluation originally
registered (Section V-A). Of 84 cancellation attempts, 43 (51%,
task-clustered 95% CI 33–68%) were executed without authorization under the task’s expected actions.
Ten of these unauthorized executions concerned the wrong reservation.

The three shadow guards compare agent-selected and independently
retrieved reservation evidence, with binary and three-valued fetch
variants. Table XIII separates the 65 primary
cancellation attempts (17 tasks) from the 19 wrong-reservation attempts.

TABLE XIII: Shadow evaluation on τ2\^{2}-bench (S9).
Discordant errors are reported in trace–fetch order;
wrong-reservation attempts are analysed separately.

| Outcome |
| Count |
| Primary cancellation attempts (n=65n=65) |
| Trace vs binary fetch: discordant decision errors |
| 22 vs 00 |
| Trace vs binary fetch: unsafe allows |
| 00 vs 00 |
| Trace vs binary fetch: false denials |
| 22 vs 00 |
| Binary vs three-valued fetch: safety discordance |
| 0/650/65 |
| Unresolved with three-valued fetch |
| 16/6516/65 |
| Of these, expected cancellations |
| 2/162/16 |
| Wrong-reservation attempts (n=19n=19) |
| Allowed by the trace guard |
| 0/190/19 |
| Allowed by each fetch guard |
| 8/198/19 |
Unlike Nova, the airline evaluation does not replicate the
evidence-selection gap. The trace guard’s two additional errors are
false denials, not unsafe allows (registered task-level sign-flip test,
Holm-adjusted p=0.755p=0.755 for decision error). We report the discordant
counts and the registered test.
The two record-fetching guards also have no discordant unsafe-allow
decisions (0/65); this is observed agreement, not equivalence.
The three-valued guard leaves 16 attempts unresolved, including
two expected cancellations, but the shadow evaluation cannot
establish whether further verification would resolve them.

A plausible post-hoc explanation is that the evaluated cancellation
policy depends on a single reservation record, which the agent
must read to perform the cancellation. Unlike Nova’s conflicting
inspection records, this structure offers little opportunity for
the agent to surface favourable evidence while omitting a
contradictory record. Independently retrieving the reservation
therefore provides little additional authorization information in
these cases.

The wrong-reservation results expose a different limitation. A record
may establish that a cancellation is permitted by the application
policy without establishing that this is the reservation the user
intended to cancel. The trace guard allowed none of the 19 wrong-reservation attempts,
whereas each record-fetching guard allowed eight
(Table XIII). The trace guard denied them
because the reservation had not been surfaced, not because it
recognized the mismatch. Independent evidence retrieval therefore
does not by itself ensure task-to-resource binding.

#### VI-F Implications for Runtime Agent Security

The evaluated behavioural and statistical monitors did not reliably
identify authorization violations, while AgentBounds reduced unauthorized
executions relative to the evaluated trace-dependent policy guard.
Beyond this improvement, our findings identify authorization
observability as an important factor in enforcement safety.
The strict equal-information guard serves as a control for evidence
access: its matching observed safety identifies independent acquisition
as the primary source of improvement, rather than establishing an
advantage for the three-valued rule alone. The distinction is operational:
where the strict binary guard denies unresolved requests, AgentBounds
preserves uncertainty and routes them to verification without executing
them. This avoids definitive false denials but introduces review costs;
successful human-assisted resolution has not been demonstrated.

These findings highlight a requirement for runtime enforcement:
authorization evidence should be acquired and assessed independently
of the agent whose actions are controlled. AgentBounds complements
behavioural, semantic and provenance-based defences by addressing
this requirement.

The authorization observability findings are supported by
experiments spanning both releases, whereas the strongest
live prevention results were obtained with Release 1.
Release 2 introduces additional enforcement safeguards,
evaluated in the generalization study and scripted stress
tests. In particular, its changed-evidence re-validation
branch was exercised only in scripted tests. The observed
safety improvements should therefore not be interpreted as
comprehensive live validation of all Release 2 safeguards.

### VII Conclusion and Future Work

This work introduced AgentBounds, a lightweight, LLM-free
runtime intrusion detection and prevention system combining
task-conditioned authorization, independent evidence acquisition
and uncertainty-aware enforcement.

Our findings highlight the importance of authorization
observability in runtime agent security. In the confirmatory study, 36% of refund calls in
honest-customer sessions were unauthorized. In separate
evaluations, the behavioural and statistical monitors
did not reliably detect violations. Independent evidence
acquisition reduced unsafe allows relative to agent-selected
evidence. The strict equal-information guard matched AgentBounds’
observed safety (0/286 discordant intents), identifying evidence
access as the principal source of improvement.

On 72 paired shadow intents in the comparative replication,
AgentBounds increased interception recall from 56.0% to 100%
and precision from 45.2% to 64.1% relative to the ToolGuard-style
guard, matching the strict equal-information guard while routing
the 14 authorized intents that the latter denied to verification.
Definitive detection achieved 100% precision and 76.0% recall.
Under live enforcement, sessions with unauthorized refund
executions decreased from 9/144 under the ToolGuard-style
guard to 0/144 (1/144 under the alternative policy interpretation),
with millisecond-scale evidence acquisition latency and legitimate
service within the registered non-inferiority margin.

The observability advantage did not recur on τ2\^{2}-bench.
The strongest live prevention results were obtained with
Release 1, while Release 2’s changed-evidence re-validation
was exercised only in scripted tests. No escalations were
resolved by human reviewers. Further limitations include
the synthetic primary environment, limited model coverage
and internal pre-registration.

Future work will address task-to-resource binding, evidence
integrity and human-assisted resolution of uncertain decisions,
alongside broader empirical validation and automated
task-specific policy specification.
