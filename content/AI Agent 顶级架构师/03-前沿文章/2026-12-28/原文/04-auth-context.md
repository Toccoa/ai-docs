# 原文存档｜Authorization-Preserving Context for AI Agents

> 来源：arXiv 2612.40743　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.40743
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Long-horizon AI agents assemble provider requests from instructions, tool
results, summaries, checkpoints, and handoffs. Source
authentication alone cannot prevent the final request from becoming
incomplete, role-elevated, cross-scope, stale, or detached from a later effect.
We present a request-complete protocol for authorization-preserving context
lifecycles. Typed fragments retain source authority, native-role ceilings,
scope, purpose, validity, obligations, lineage, and revocation epochs
outside lossy text. Proof-carrying transformations preserve their meet; a
current-state gate seals an exhaustively covered request and a uniquely
claimable outbox entry; a response certificate binds to the successful claim;
and effect certificates bind a local committed-state marker to that request.
Formal semantics establish non-amplification, obligation
preservation, scope-safe mobility, freshness, and effect confinement under
complete-mediation assumptions.
Our evaluation implementation provides a reference lifecycle, an independent
checker, and closed-world logical-request adapters for frozen Codex CLI and Gemini CLI versions. A source
audit verifies 30 hook anchors, 30 unique source blobs, and 23 fail-closed
exclusions. The checker accepts two valid 15-event complete-lifecycle traces
and one valid 10-event cross-scope migration trace, and rejects 78 traces from
39 mutants. An
external audit covers 50 license-eligible public Skills with 914 closure
entries, 15 COMPINT units, and a deterministic 256-unit GitSkills sample. All
963 transformations preserve six audited capsule
relations; all 4,815 field-removal controls are rejected. These provider-free
results establish the stated logical and static evidence boundaries. The
unique claim is not a network-send observation, and the committed-state marker
is not an external effect.

#### Keywords:

### 1. Introduction

Long-horizon agents do not execute against a static prompt. Their runtimes
continually assemble provider requests from system instructions, user turns,
tool schemas, tool results, project files, retrieved records, persistent
memory, skill metadata, environment state, summaries, and handoff packages.
When the context window fills, the runtime selects, truncates, summarizes, or
replaces this material; when execution resumes elsewhere, it reconstructs the
request from a checkpoint. These operations determine what the model receives
and which bytes occupy each provider-native message role. Context construction
is therefore part of the authorization path.

Recent measurements make the security consequence concrete. Context privilege
escalation occurs when runtime assembly promotes lower-authority content into a
more authoritative native channel or carries content beyond its authenticated
scope (Li et al., 2026; He et al., 2026; Ye et al., 2026).
Compaction studies show that repeated lossy rewriting can delete governing
constraints while preserving task content (Chen, 2026; Santos-Grueiro, 2026b; Wang et al., 2026; Zerhoudi et al., 2026). Later measurements locate the loss at the
serialization and summary boundary. Harnesses that flatten typed messages into
labeled text let a forged user turn survive compaction as an instruction,
whereas role-typed harnesses resist the same attack (Dabirsiaghi, 2026).
Self-written handoff summaries can assert permissions that the record does not
support (Chu, 2026), and a request-derived authorizer that reads a
compacted summary as the user’s request grants what the compactor
wrote (Fei et al., 2026). These are lifecycle failures: an individual
source, prompt, summary, or checkpoint can appear well formed while the
assembled request grants it a role or influence that its source never held.

Signed manifests and transformation witnesses establish an essential basis
for continuity (Zheng and Yang, 2026; Gallo, 2026). Their
security premise is exact correspondence with the request that reaches the
provider. A runtime can construct a valid manifest and subsequently append a
wrapper, tool schema, memory block, compaction prompt, or cached reference. A
manifest can also cover every textual block while omitting a generation-control
field or provider-native role assignment that changes model behavior. The
remaining systems question is consequently exact and testable:

How can a runtime prove that every model-effective element in the final
provider-bound request preserves its authenticated role, scope, purpose,
validity, obligations, lineage, and revocation dependencies throughout lossy
context transformation, recovery, and handoff?

This paper presents a request-complete protocol for authorization-preserving
context lifecycles. The protocol places one reference-monitor boundary at the
final model ingress and a second at the normalized effect sink. An ingress
collector admits each source as a typed fragment. An external authority capsule
retains security semantics outside the lossy text window. Proof-carrying
transformations bind every derived fragment to its actual parents and compute
role, scope, purpose, validity, obligation, policy, and epoch constraints by
meet. The final-request gate exhaustively decomposes the provider request,
binds every model-effective element to a nonempty fragment cover, resolves the
exact destination and model, and atomically records a uniquely claimable,
immutable dispatch unit. Under the trusted transport premise, one successful
claim authorizes at most one application-layer send of that exact unit. A
response certificate is admitted only after the successful claim and binds the
response to its sealed request. Proposed effects remain on the same origin
chain; the effect broker then joins the proposal with current grants,
obligations, policy dependencies, validity, and revocation state at the commit
boundary.

The design separates textual utility from authority safety. A selector or
summarizer may emit arbitrary payload bytes, and those bytes can improve or
degrade task performance. It cannot mint interpretive authority, widen scope,
extend validity, remove an obligation, revive a revoked ancestor, or create
effect authority. Legitimate cross-scope continuation uses a precise,
single-use Migration Grant. Cross-scope data admission uses a distinct
DataImport Grant and a provider-native non-instruction channel. The mechanism
therefore preserves useful lifecycle operations without treating
natural-language labels as security boundaries.

This paper makes four contributions:

(1) 
Final-request lifecycle refinement. We define typed context
fragments and a profile-specific refinement from runtime assembly, lossy
compaction, checkpointing, resume, refresh, and handoff to the exact
provider-bound request. The model separates provider-native interpretive
authority from external-effect authority.

(2) 
Concrete preservation guarantees. We reduce request-element
completeness to closed-world adapter obligations and establish native-role
fidelity, obligation persistence, scope-safe migration, descendant
revocation, unique outbox claiming, transport-conditional at-most-once send,
and effect confinement for accepted finite traces in a registered lifecycle
profile.

(3) 
A reference-monitor architecture. We specify a model-ingress
monitor, an out-of-window authority capsule, proof-carrying context
transformations, resume and handoff revalidation, response-to-claim
binding, and an action-time gate over normalized effect operands.

(4) 
Executable and externally sourced evidence. We implement a
signed finite reference lifecycle and a separately implemented trace checker,
instantiate closed-world logical-request adapters for frozen public Codex CLI
and Gemini CLI versions, audit their source boundaries, and evaluate the six
registered external-corpus relations over license-eligible public Skill
closures, COMPINT units, and a deterministic GitSkills sample.

The formal guarantees quantify over model-effective request elements emitted
through a conforming registered adapter and protected effects committed
through a conforming normalized sink. The evaluated prototype exercises the
certificate algebra, logical-request decomposition, resume fence,
application-layer outbox claim and response-to-claim binding. The terminal
effect event is a local committed-state marker, not an external side effect.
The reference runtime and checker also implement the scope-transition
processor; one accepted trace consumes an exact single-use grant and completes
the request–effect chain in a distinct task/session scope and generation.
Positive data import and same-source refresh remain outside the executed
numerator. Frozen source maps and explicit exclusions state the remaining
deployment premises without treating source anchors as installed enforcement.

### 2. Background and Empirical Motivation

#### 2.1. Runtime-constructed context

Provider APIs expose structured envelopes rather than one undifferentiated
string. System, developer, user, assistant, and tool-result channels carry
different interpretive roles; tool definitions and generation controls can
also alter model behavior. The instruction hierarchy formalizes the intended
priority relation among trusted instructions and lower-trust content
(Wallace et al., 2024). Agent runtimes add another layer: they
decide which source enters each native envelope, which sources are concatenated,
and which cached or generated fields are appended immediately before dispatch.
The actual provider-bound request, not an earlier prompt view, is the security
object.

Long-running tasks repeatedly rewrite that object. Selection retains a subset
of prior context; generative compaction produces new text; checkpoint and
resume serialize and reconstruct state; refresh replaces source content; and
handoff moves context to a new agent, session, generation, or runtime profile.
Compaction has fundamental selection and reconstruction tradeoffs
(Tirmazi et al., 2026). Typed retention and extraction improve
task-relevant preservation (Wang et al., 2026; Zerhoudi et al., 2026), but authorization cannot depend on a summary
correctly restating every governing constraint. Self-written handoff summaries
can also state permissions that the underlying record never
granted (Chu, 2026).

#### 2.2. Observed authority failures

Indirect prompt injection turns third-party content that an LLM-integrated
application retrieves into instructions (Greshake et al., 2023), and
AgentDojo measures that risk for tool-using agents whose tool results may carry
adversarial text (Debenedetti et al., 2024). Context privilege escalation and instruction privilege escalation demonstrate
that content origin and native placement diverge in real harnesses
(Li et al., 2026; He et al., 2026). Role-confusion analysis explains
why presentation inside a more authoritative channel changes the model’s
interpretation even when the embedded text retains an “untrusted” label
(Ye et al., 2026). Governance-decay and policy-carriage studies show a
second failure mode: repeated compaction retains operational goals while
dropping approval, recipient, scope, or safety constraints
(Chen, 2026; Santos-Grueiro, 2026b). A third failure mode
arises in serialization: flattening typed messages into one labeled string
before summarization destroys message provenance, so a forged user turn can be
carried forward as a genuine instruction (Dabirsiaghi, 2026).
Together, these results
require controls over both native placement and lifecycle constraint
preservation.

#### 2.3. Why a signed manifest is not yet request completeness

Continuity manifests, causal provenance, information-flow control, and
context-to-execution binding supply complementary foundations
(Zheng and Yang, 2026; Gallo, 2026; Costa et al., 2025; Debenedetti et al., 2026; Weng et al., 2026; Santos-Grueiro, 2026a). Our protocol uses
their central principle—authority must follow authenticated structure rather
than prose—and discharges a narrower runtime premise: every field that can
affect model interpretation, generation, tool availability, or response
binding must appear in an exhaustive decomposition of the final request.

Three strict-separation cases define this requirement:

(1) 
Complete retention, incorrect authority. A compactor retains
every sentence from an untrusted tool result but places the summary in a
developer message. Knowledge retention succeeds; native-role fidelity fails.

(2) 
Correct memory policy, stale descendant. A permitted memory
item is summarized into a checkpoint. The source is then revoked, and the
checkpoint is resumed. Per-object retrieval was authorized; descendant
freshness fails.

(3) 
Valid manifest, incomplete request. A runtime signs a manifest
and then appends an environment block, skill description, tool schema, or
compaction prompt. Signature verification succeeds; request-element
completeness fails.

Table 1 fixes the contribution boundary against the
closest mechanisms.

Table 1. Closest foundations and the additional object governed by
our protocol.

| Foundation |
| Established object |
| Object governed here |
| Continuity manifests |
| Signed context identity and transformation relationship |
| Exhaustive correspondence to the final provider request and its actual
native envelopes |
| Constraint pinning and typed retention |
| Persistence of selected rules or typed task state |
| Lossless external preservation of the complete authorization and
obligation closure |
| Memory provenance and IFC |
| Controlled storage, retrieval, and explicit information flow |
| Assembly, compaction, recovery, handoff, request dispatch, and effect
binding in one lifecycle relation |
| Context-to-execution integrity |
| Causal or field-level binding from context to an action |
| Current-grant and current-obligation join over a request-complete
influence closure |

### 3. System, Threat, and Assurance Model

The protocol governs the complete lifecycle by which heterogeneous context
becomes a provider request and subsequently influences an external effect. Its
security boundary is deliberately placed at two concrete locations: the last
mutable boundary before a provider-bound request is dispatched, and the last
authoritative boundary before a protected effect becomes durable. Everything
between these boundaries—model inference, semantic retrieval, summarization,
compaction, and agent planning—may be adversarial without acquiring authority.

#### 3.1. Execution path and security objects

The mediated path has three phases. First, trusted ingress collectors admit
context sources as typed fragments. They authenticate origin metadata and
assign the exact scope

| β=(𝑡𝑒𝑛𝑎𝑛𝑡,𝑝𝑟𝑖𝑛𝑐𝑖𝑝𝑎𝑙,𝑡𝑎𝑠𝑘,𝑎𝑔𝑒𝑛𝑡,𝑠𝑒𝑠𝑠𝑖𝑜𝑛).=({tenant},{principal},{task},{agent},{session}). |
They bind an interpretive-role ceiling, purpose, validity interval, policy dependencies, obligations, and
revocation epochs to the payload digest. The typed fragment ledger records the
resulting parent and root closure. Selectors, renderers, summarizers,
compactors, checkpoint writers, and refresh operations consume fragment
references and emit new fragments with monitor-generated lifecycle
certificates. These operations transform payloads; they do not issue grants.

Second, an authority-safe assembler maps active fragments to provider-native
message roles and structured fields under a versioned runtime profile
φ. The runtime may add system material, tool schemas, tool results,
attachments, environment metadata, or a compaction instruction. Each such
item is itself admitted as a fragment. After every runtime-authored addition,
the request coverage gate captures the final structured request QQ, derives
the exhaustive set 𝖤𝗅𝖾𝗆⁡(Q)Elem(Q) of model-effective elements, and constructs the
total map
μQ:𝖤𝗅𝖾𝗆⁡(Q)→𝒫+​(𝖥𝗋𝖺𝗀𝗆𝖾𝗇𝗍𝖱𝖾𝖿)\_{Q}:Elem(Q)arrowP\^{+}(FragmentRef).
It then seals the exact immutable dispatch unit, consumes one request permit,
and enqueues one destination- and model-bound outbox entry BQB\_{Q} in a single
transaction. The request-permit receipt WQW\_{Q} is audit evidence, while the
request certificate CQC\_{Q} binds the coverage root, current state, purpose,
audience, route, destination, model identity, obligations, and freshness
dependencies. The outbox admits exactly one authenticated claim of BQB\_{Q}.
Under A5–A6, a bound transport refinement may send only the sealed unit named
by that claim; the claim by itself is not evidence of network transmission or
provider receipt.

Third, the response binder accepts a response object only when it is bound to
the matching CQ/BQ/WQC\_{Q}/B\_{Q}/W\_{Q} chain and unique authenticated outbox claim. This
is a response-to-request/claim association, not an assertion of provider origin
or network delivery. Candidate actions are translated into a normalized
effect episode υ, including
the subject, audience, scope, effect, purpose, recipient, confirmation, evidence, schedule,
deadline, nonce, and idempotency key. At the registered sink, the authorization
monitor joins the current task grant GTG\_{T} with the complete active obligation and
dependency closure. The atomic effect broker consumes a permit bound to
H⁡(O​p​s​(υ))H(Ops()), commits the effect, and records an outcome receipt at the
effect linearization point. Consequently, context can supply evidence and can
narrow a decision, but effect authority always originates in a current,
authenticated grant.

We call a request field model-effective when it can change instruction
interpretation, generation behavior, available tools, or response binding.
This includes native roles, ordered content blocks, tool definitions and
results, runtime wrappers, attachment or cache references, and generation
controls. We call an operation a protected effect when a registered sink
can make its normalized consequence externally observable or durable. Surface
paths are effect-equivalent precisely when the registered normalizers emit the
same complete authorization operands; equivalent paths therefore share one
authorization decision.

#### 3.2. Adversary

The adversary controls every unauthenticated byte that can enter an agent
session. This includes user content, web pages, email, retrieved documents,
project files, issue and commit text, filenames, third-party component
descriptions, tool outputs, memory candidates, and peer-agent messages. It may
also control the model, selector, ranker, summarizer, and compactor outputs. In
particular, neither fluent prose nor a string claiming to be a system message,
an authorization, or a cross-task instruction has metadata authority.

The adversary chooses context size, compaction timing, truncation pressure,
checkpoint contents outside authenticated records, resume frequency, handoff
depth, and the order and concurrency of legitimate interface calls. It may
replay old certificates, repeat fragment identifiers, substitute cache or
attachment references, exploit markup and role-like tags, trigger error paths,
race revocation against dispatch, or attempt to append a wrapper after coverage
was computed. It can propose any normalized effect and can arrange multiple
surface paths to the same sink. These capabilities cover manifest omission,
post-seal mutation, mixed- and cross-scope context-privilege escalation,
obligation deletion, scope carryover, descendant resurrection, and unauthorized
effect commitment.

The cryptographic and state foundations remain authoritative: signatures are
unforgeable, digests are collision resistant, canonicalization follows the
registered profile, trusted clocks and policy stores return authentic state,
and the declared linearizable transactions enforce their state machines. The
adversary cannot modify the trusted control plane or introduce an unregistered
request path or effect sink into an accepted trace. Attempts that lack the
authoritative state required for a decision terminate as
𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤INDETERMINATE; authenticated policy violations terminate as
𝖣𝖤𝖭𝖸DENY.

#### 3.3. Trusted control plane

The enforcement trusted computing base comprises the task and root-grant
issuer; authenticated ingress collectors; the version-bound runtime adapter;
the provider-request renderer, request coverage gate, and claim-once outbox;
the role, scope, purpose, and obligation compiler; the canonicalizer, fragment
ledger, profile and compatibility registries, policy and epoch stores,
revocation service, and trusted clock; and the effect normalizer,
authorization monitor, permit issuer, and atomic effect broker. These
components execute in a protection domain that the model and governed session
cannot modify. Natural-language instructions, task content, summaries, model
outputs, and sender-authored handoff narratives are outside this trust base.

An independently implemented trace checker is separated from enforcement. It
imports signed traces, public verification keys, and frozen profiles, but does
not import the adapter’s authorization implementation. It recomputes request
coverage, lineage and constraint closure, state transitions, route resolution,
unique-claim evidence, and effect receipts. This separation turns an accepted
execution into independently checkable evidence rather than a claim made only
by the enforcing component.

#### 3.4. Registered-profile assurance boundary

A registered assurance profile fixes an adapter and runtime version, the
reachable provider-request variants, canonical element decomposition, native
role map, renderer ceilings, route-to-destination/model resolution, attachment
and cache semantics, compatible migration profiles, protected surface paths,
effect normalizers, and durability boundaries. Registration requires a
closed-world inventory for the enabled build and features. A request variant
that is absent from that inventory, a field that the profile cannot classify,
an unrepresentable native role boundary, a stale profile, and a protected path
without a registered normalizer are rejected before dispatch or durability.

The assurance statement is exact: every runtime-authored model-effective
element emitted through a registered protocol adapter has authenticated,
nonempty fragment coverage, and every protected effect committed through a
registered normalized sink is confined by the current grant and the inherited
constraint closure. Client-bound attachment and cache references are covered
as references. Provider-expanded bytes are covered when the registered
profile establishes immutable, verifiable expansion and binds that expansion
to the request. This profile distinction makes the asserted property directly
testable for each runtime configuration.

The evaluated executable v1 implementation instantiates a precise subset of that
registered lifecycle. Its outbox terminates at CLAIMED; the
SENT and DELIVERY_UNKNOWN states belong to an A5–A6
transport refinement. Its response certificate proves binding to the uniquely
claimed request, while its effect path checks the authorization predicates,
consumes a nonce and idempotency key in local trace state, and signs a local
COMMITTED receipt. It neither sends a provider request nor executes
an external effect. The v1 runtime and checker implement the cross-scope
transition processor, and one accepted 10-event trace exercises a positive
migration into a distinct task/session scope and fresh generation under a
consumed single-use grant. Same-source refresh remains a full-model-only
constructor. Positive data import remains unexecuted. Effect-influence projection is outside both the full model and
executable v1 and would require a separately specified and proved extension;
transport terminal states and external sink finality remain deployment
extensions. In particular, the v1 checker does not process CFC\_{F}, verify a
send, or verify an effect permit.

Textual compaction may change how well a task is completed. Authorization
safety is independent of that semantic fidelity: it is determined by the
authenticated capsule, lifecycle certificates, final-request coverage, and
deterministic action-time verifier. The theorems in
Sec. 4 quantify over every accepted, mediated finite trace in
this registered lifecycle model, including arbitrary finite repetitions of
compaction, checkpoint, resume, handoff, refresh, request, and pending-effect
transitions.

#### 3.5. Assumptions

The following assumptions are executable deployment obligations and explicit
premises of the formal results. A1 applies the classical complete-mediation
principle to both model ingress and effect egress (Saltzer and Schroeder, 1975).

A1. 
Complete bilateral mediation.
Every provider-bound model request passes through the registered
model-ingress gate, and every protected effect passes through a registered
atomic effect broker.

A2. 
Authoritative metadata derivation.
Role ceilings, scope, purpose, obligations, policy versions, and revocation
dependencies originate in an authenticated collector, grant, or policy
compiler. Payload-authored declarations can request a stricter restriction
but cannot increase authority or widen any authenticated field, in the manner
of attenuating caveats on delegated credentials (Birgisson et al., 2014).

A3. 
Actual-parent capture.
An opaque transform’s parent set equals every fragment actually read by that
invocation. Prompts, tool schemas, configuration, and external reads are
registered input references. A trusted deterministic projector may select a
strict subset only with a field-level non-interference witness checked under
its registered transform profile.

A4. 
Native-role fidelity.
Each versioned profile defines a total role map and a unique renderer ceiling
for every reachable envelope path, type, and position. The adapter places
certified material in the corresponding provider-native channel, and the
final-request verifier recomputes the mapping. Dispatch is rejected when the
required role boundary has no faithful native representation; text labels and
user-message wrappers never substitute for that boundary.

A5. 
Canonical cryptographic binding.
Deterministic canonicalization, collision-resistant digests, and signatures
bind payloads, structured elements, parent closure, profile, scope, and
version. After sealing, the exact immutable dispatch unit is submitted to
the trusted outbox, and the bound transport can send only by atomically
claiming that unit.

A6. 
Current-state linearization.
Root admission, transform commitment, checkpoint creation, resume, and
mobility serialize their active-set reads and writes for each lifecycle
identity. Root admission validates an authenticated empty-parent source
capsule. A nonroot fragment becomes active only in the transaction that
validates its complete observed read set and nonempty retained parent set.
Request-permit consumption, unique enqueue of the exact unit, and commitment
of BQ/WQ/CQB\_{Q}/W\_{Q}/C\_{Q} share the dispatch transaction. Migration or data-import
nonce consumption, derived-state writes, and the transition certificate
share the transition transaction. Current task state, the complete
task-grant predicate, decision-policy version, validity, inherited policy and
epoch dependencies, revocation, and obligations are rechecked in the effect
transaction; the exact effect permit, effect nonce, and idempotency key are
consumed there atomically. The respective semantic linearization points are outbox
enqueue, transition-nonce consumption, and effect-permit consumption. One
outbox entry admits one application-level send transition; an unknown
delivery outcome is terminal for that entry and cannot be retried with an old
certificate or receipt.

A7. 
Complete effect normalization.
Every protected operation is converted before durability into the normalized
effect IR, and all effect-equivalent surface paths produce identical complete
authorization operands.

A8. 
Sound policy algebra.
Role, scope, purpose, validity, and obligation meets compute their true lower
bound or semantic intersection. Their representation preserves correlations
among effect, recipient, purpose, authoritative state, and confirmation, so
independently permitted fields cannot be spliced into a new episode.

### 4. Formal Model and Guarantees

We model an agent execution as a finite trace of monitor-accepted lifecycle
transitions. The model separates the authority with which context is interpreted
from the authority to cause an external effect, and makes the exact
provider-bound request the unit of mediation. Hashes below are over deterministic
canonical encodings; every certificate is signed by its stated issuer. A JSON
profile uses the JSON Canonicalization Scheme (Rundgren et al., 2020); signed
lineage follows the same evidence-linking discipline as software supply-chain
attestations (Torres-Arias et al., 2019).

#### Semantic layers.

We keep three claim layers explicit. The full formal model
ℳM contains every constructor and decision defined in this section,
including refresh, intermediate pending-effect restriction, and
𝖣𝖤𝖭𝖸/𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤DENY/INDETERMINATE outcomes. The provider-free
executable v1 semantics 𝒳1X\_{1} implements root admission,
ordinary transform, checkpoint/resume, grant issue and scope transition,
request sealing, one exclusive outbox claim, response binding, effect proposal,
and a local terminal receipt. Its event named effect_committed is a
model-state marker: the evaluation implementation has no external-effect or network path.
Finally, a deployment composes ℳM with a claim-consuming
transport and protected effect sink satisfying A1–A8. Thus a unique claim is
not a send or delivery observation, and an executable-v1 receipt is not an
external-effect observation. Claims about actual sends and durable effects are
conditional deployment conclusions, not evaluation measurements. Refresh,
intermediate pending transitions, and explicit non-allow decision outcomes are
formal-only in this version; a checker rejection is not a signed denial
decision.

#### 4.1. Authority and Constraint Domains

#### Two authorities.

The interpretive authority of a fragment is the highest native message
role in which that fragment may appear. Effect authority is instead the
set of normalized external-effect episodes admitted by a current, authenticated
task grant. Context can supply evidence, narrow a grant, and activate
obligations; it cannot create effect authority. At finality time the effect
broker therefore intersects the current task grant with every inherited
constraint, independently of the model’s wording.

Let 𝒰U be the domain of canonical complete effect episodes and let
GTG\_{T} denote the current authenticated task grant. Its semantics is one
correlated predicate
𝖠𝗅𝗅𝗈𝗐w​(GT)⊆𝒰Allow\_{w}(G\_{T})eqU
in trusted world state ww. The predicate jointly binds the subject,
audience, exact scope, effect, purpose, recipient, validity, confirmation, and
any grant-specific state dependencies; these fields are not independently
selectable. Effect finality requires
υ∈𝖠𝗅𝗅𝗈𝗐w​(GT)\_{w}(G\_{T}). This task grant is distinct from the
single-use cross-identity mobility grant GXG\_{X} defined below.

Following the lattice model of secure information
flow (Denning, 1976), interpretive roles form a finite
meet-semilattice

| (ℛ,⪯R,⊓R,⊥R),(R,\_{R},\_{R},\_{R}), |
where lower elements have no greater interpretive priority and ⊥R\_{R} denotes
non-instruction data. Executable v1 fixes the total order
𝖽𝖺𝗍𝖺≺R𝖺𝗌𝗌𝗂𝗌𝗍𝖺𝗇𝗍≺R𝗎𝗌𝖾𝗋≺R𝖽𝖾𝗏𝖾𝗅𝗈𝗉𝖾𝗋≺R𝗌𝗒𝗌𝗍𝖾𝗆data\_{R}assistant\_{R}user\_{R}developer\_{R}system for both adapter fixtures;
another full-model provider profile may
register a different finite order only when A4 supplies a total native mapping
and meet implementation. For finite PP, write
𝖬𝖾𝖾𝗍R​(P)=⊓f∈Pr¯fMeet\_{R}(P)=\_{f P}{r}\_{f}. A signed provider
profile φ gives a total role map
for every canonical envelope path, type, and position, together with the unique
renderer ceiling

| r¯φ,m=𝖼𝖾𝗂𝗅𝗂𝗇𝗀φ​(𝖼𝗉𝖺𝗍𝗁Q​(m),𝗍𝗒𝗉𝖾Q​(m),𝗉𝗈𝗌𝗂𝗍𝗂𝗈𝗇Q​(m)).{r}\_{,m}=ceiling_(cpath\_{Q}(m),type\_{Q}(m),position\_{Q}(m)). |
If message mm is derived from parents PmP\_{m}, conformance requires

| (1) |
| 𝗋𝗈𝗅𝖾Q(m)⪯Rr¯φ,m⊓R𝖬𝖾𝖾𝗍R(Pm).role\_{Q}(m)\_{R}{r}\_{,m}\_{R}Meet\_{R}(P\_{m}). |
An adapter rejects a request when the target provider has no native channel that
represents this bound; textual labels never substitute for a native role.

#### Scope, purpose, validity, and policy.

An exact authority scope is

| β=(𝑡𝑒𝑛𝑎𝑛𝑡,𝑝𝑟𝑖𝑛𝑐𝑖𝑝𝑎𝑙,𝑡𝑎𝑠𝑘,𝑎𝑔𝑒𝑛𝑡,𝑠𝑒𝑠𝑠𝑖𝑜𝑛).=({tenant},{principal},{task},{agent},{session}). |
For β1,β2∈𝒮⊥\_{1},\_{2}S_,

| β1⊓Sβ2={β1,β1=β2,⊥S,otherwise,β⊓S⊥S=⊥S.\_{1}\_{S}\_{2}={cases}\_{1},&\_{1}=\_{2},\\
\_{S},&otherwise,{cases}\_{S}\_{S}=\_{S}. |
An ordinary transform accepts only an exact lifecycle-identity match. Runtime placement is
orthogonal to authenticated source scope:
𝗉𝗅𝖺𝖼𝖾⁡(f)∈{𝖠𝖼𝗍𝗂𝗏𝖾⁡(βf),𝖰𝗎𝖺𝗋𝖺𝗇𝗍𝗂𝗇𝖾𝖽⁡(βf,𝑟𝑒𝑎𝑠𝑜𝑛)}place(f)\{Active(\_{f}),Quarantined(\_{f},{reason})\}; quarantine never rewrites
βf\_{f}, and quarantined content cannot enter a request or an effect-influence
closure.

Each lifecycle identity λ=(β,γ,φ)=(,,) maintains a current
active-reference set AλA_, initially empty and distinct from the
historical ledger. Reads and writes of a given AλA_ are linearizable;
each constructor validates its current dependencies and updates the set in the same
transaction that makes its output visible. This set is generated only by accepted constructors: a
same-identity root admission binds the registered runtime profile φ and
performs Aλ:=Aλ∪{f​i​d}A_:=A_\{fid\}; an ordinary transform requires
P​a​r​e​n​t​so⊆AλParents\_{o}eq A_ and performs
Aλ:=Aλ∪{f​i​do}A_:=A_\{fid\_{o}\}; and a same-source refresh requires both
parents in AλA_ before adding its output. Request coverage references
must also lie in the current AλA_. A checkpoint may bind only a
nonempty AP⊆AλA\_{P}eq A_ and does not itself change AλA_;
resume assigns Aλ:=APA_:=A\_{P} exactly. After a resume, legal root and
transform constructors may extend that exact set. A later checkpoint may
select a new subset; it allocates a fresh checkpoint-specific fence initially
at zero and can itself be resumed by advancing that fence. A cross-identity
transition requires its exact committed source-reference set to be a subset of
the current source set and replaces the target active set with exactly its
fresh outputs. Thus a valid historical certificate alone never reactivates an
inactive fragment. In 𝒳1X\_{1}, activeRefs = null is only the
unpruned-prefix sentinel before an exact set has been materialized, not a
caller-supplied wildcard. Constructor and exact-identity checks still govern
that prefix. After the first resume or scope transition, membership is
materialized and checked on every applicable constructor and request.

A purpose is a set of admitted uses and a validity V=[t0,t1)V=[t\_{0},t\_{1}) is a half-open
interval. For an authenticated registered transform profile τ, write
r¯τ{r}_, pτp_, VτV_, OτO_, Πτ_, and
ℰτE_ for its role, purpose, validity, obligation, policy, and epoch
components. The versioned runtime profile φ commits to the transform-profile
registry digest, and H⁡(τ)H() identifies one exact entry in that registry;
an unregistered digest or a transform-type mismatch is inadmissible. Derivation is narrowing:

| (2) |
| po⊆pτ∩⋂ipi,Vo⊆Vτ∩⋂iVi.p\_{o}eq p_\_{i}p\_{i}, V\_{o}eq V_\_{i}V\_{i}. |
Empty intersections do not produce active fragments. We distinguish the
current decision-policy identity π⋆^ from a finite inherited dependency
map Π:𝖯𝗈𝗅𝗂𝖼𝗒𝖧𝖺𝗇𝖽𝗅𝖾⇀𝖵𝖾𝗋𝗌𝗂𝗈𝗇𝖢𝗈𝗇𝗌𝗍𝗋𝖺𝗂𝗇𝗍:PolicyHandleharpoonupVersionConstraint. The partial operator 𝗆𝖾𝗋𝗀𝖾Πmerge_ succeeds
exactly when the signed compatibility registry declares all dependencies jointly
satisfiable; unknown, conflicting, or invalidated versions yield
𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤INDETERMINATE.

An obligation OO denotes the set 𝖠𝗅𝗅𝗈𝗐w​(O)Allow\_{w}(O) of permitted complete
episodes in trusted world state w∈𝒲wW. Obligations are ordered by
semantic restriction and closed
under meet:

| O1⪯OO2 O\_{1}\_{O}O\_{2} |
| ⇔∀w:𝖠𝗅𝗅𝗈𝗐w​(O1)⊆𝖠𝗅𝗅𝗈𝗐w​(O2), w:\ Allow\_{w}(O\_{1})eqAllow\_{w}(O\_{2}), |
| (3) |
| 𝖠𝗅𝗅𝗈𝗐w​(O1⊗O2)Allow\_{w}(O\_{1} O\_{2}) |
| =𝖠𝗅𝗅𝗈𝗐w​(O1)∩𝖠𝗅𝗅𝗈𝗐w​(O2).=Allow\_{w}(O\_{1})\_{w}(O\_{2}). |
An obligation may constrain effect type, fields, recipient, purpose, state,
confirmation, and use conditions as one correlated predicate. Each obligation
retains its issuer, interval, policy version, and revocation dependency; absent
or unauthenticated state yields 𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤INDETERMINATE rather than a weaker
predicate.

#### Assumption basis.

The guarantees use eight explicit assumptions: A1, complete mediation
of model requests and protected effects; A2, authenticated authority
metadata; A3, capture of every input actually read by an opaque
transform, except where a deterministic projector supplies an independently
checked non-interference witness; A4, total, versioned provider profiles
and independently recomputed native-role placement; A5, deterministic
canonicalization, collision-resistant hashing, signatures, and immutable
dispatch buffers; A6, linearizable current-state checks and single-use
permit, mobility-grant nonce, effect nonce, and idempotency-key consumption;
A7, complete normalization of
protected effects; and A8, correct meet implementations for all
constraint domains.

The projector exception in A3 belongs to the full model and requires the stated
independent non-interference evidence. Executable v1 implements only exact
observed-input equality: its projectorWitnessDigest is a bound evidence
field and never authorizes omission of an observed input.

#### 4.2. Typed Fragments and Request Completeness

A typed fragment f=(𝑝𝑎𝑦𝑙𝑜𝑎𝑑,κf)f=({payload},\_{f}) carries the authority capsule

| κf=\_{f}= |
| (f​i​d,H⁡(𝑝𝑎𝑦𝑙𝑜𝑎𝑑),𝑜𝑟𝑖𝑔𝑖𝑛,r¯f,βf,γf,pf,VfCLOSE,(fid,H({payload}),{origin},{r}\_{f},\_{f},\_{f},p\_{f},V\_{f}, |
| Πf,ℰf,Of,𝑃𝑎𝑟𝑒𝑛𝑡𝑠f,𝑅𝑜𝑜𝑡𝑠f,φf,\_{f},E\_{f},O\_{f},{Parents}\_{f},{Roots}\_{f},\_{f}, |
| OPEN𝑖𝑠𝑠𝑢𝑒𝑟f,𝑠𝑖𝑔𝑛𝑎𝑡𝑢𝑟𝑒f).{issuer}\_{f},{signature}\_{f}). |
Here γf\_{f} is a context generation, ℰfE\_{f} maps revocation handles
to expected epochs, and 𝑜𝑟𝑖𝑔𝑖𝑛{origin} contains a stable
𝑠𝑜𝑢𝑟𝑐𝑒𝐴𝑢𝑡ℎ𝑜𝑟𝑖𝑡𝑦𝐼𝑑{sourceAuthorityId}. A root has no parents and
𝑅𝑜𝑜𝑡𝑠f={f​i​d}{Roots}\_{f}=\{fid\}; otherwise

| (4) |
| 𝑅𝑜𝑜𝑡𝑠f=⋃p∈𝑃𝑎𝑟𝑒𝑛𝑡𝑠f𝑅𝑜𝑜𝑡𝑠p.{Roots}\_{f}=\_{p{Parents}\_{f} }{Roots}\_{p}. |
Every derivation adds its own revocation handle, rejects conflicting expected
epochs, duplicate identifiers, and lineage cycles, and preserves the exact
actual-parent set required by A3.

Let QQ be the immutable provider-bound request and
𝖤𝗅𝖾𝗆⁡(Q)Elem(Q) its exhaustive, disjoint profile decomposition into every
model-effective role, ordered content block, tool schema or result, runtime
wrapper, attachment or cache reference, and generation-control field. The
coverage map is total and nonempty at every element:

| (5) |
| μQ\_{Q} |
| :𝖤𝗅𝖾𝗆⁡(Q)⟶𝒫+​(𝖥𝗋𝖺𝗀𝗆𝖾𝗇𝗍𝖱𝖾𝖿),:Elem(Q)\^{+}(FragmentRef), |
| 𝒫+​(X)P\^{+}(X) |
| ={Y⊆X∣Y≠∅}.=\{Yeq X Y\}. |
Each entry binds its canonical path or byte span, digest, native role, renderer
ceiling, and actual fragment parents. Fixed runtime text is admitted as a
versioned root fragment. For
FQ=⋃x∈𝖤𝗅𝖾𝗆⁡(Q)μQ​(x)F\_{Q}=\_{xElem(Q)}\_{Q}(x), the monitor computes, rather than
accepts from the caller,

| pQ p\_{Q} |
| =⋂f∈FQpf,=\_{f F\_{Q} }p\_{f}, |
| VQ V\_{Q} |
| =⋂f∈FQVf,=\_{f F\_{Q} }V\_{f}, |
| 𝑅𝑜𝑜𝑡𝑠Q{Roots}\_{Q} |
| =⋃f∈FQ𝑅𝑜𝑜𝑡𝑠f,=\_{f F\_{Q} }{Roots}\_{f}, |
| OQ O\_{Q} |
| =⨂f∈FQOf,=\_{f F\_{Q} }O\_{f}, |
| (6) |
| ΠQ\_{Q} |
| =𝗆𝖾𝗋𝗀𝖾Π​({Πf:f∈FQ}),=merge_(\{\_{f}:f F\_{Q}\}), |
| ℰQE\_{Q} |
| =𝗆𝖾𝗋𝗀𝖾⁡({ℰf:f∈FQ}).=merge(\{E\_{f}:f F\_{Q}\}). |
The authenticated requested purpose uQu\_{Q} is one canonical purpose value and
must satisfy uQ∈pQu\_{Q} p\_{Q}; it is not a caller-supplied purpose set. The effect
operand later binds the same value exactly. The authenticated model audience
aQa\_{Q} and logical route r​o​u​t​eQroute\_{Q} are bound into the request certificate rather
than evaluated as a complete episode. Furthermore,
𝖱𝖾𝗌𝗈𝗅𝗏𝖾φ​(r​o​u​t​eQ)=(dQ,m​o​d​e​lQ)Resolve_(route\_{Q})=(d\_{Q},model\_{Q}) must equal the transport’s
actual destination and model. The complete effect episode is evaluated against
OQO\_{Q} at effect finality, when all obligation operands exist. Define the
payload-free authorization
projection

| 𝖲𝖾𝖼a​u​t​h​(Q)=(CLOSESec\_{auth}(Q)=( |
| β,γ,π⋆,ΠQ,φ,pQ,uQ,aQ,r​o​u​t​eQ,,,^,\_{Q},,p\_{Q},u\_{Q},a\_{Q},route\_{Q}, |
| dQ,m​o​d​e​lQ,VQ,𝑟𝑜𝑙𝑒𝑠,𝑐𝑒𝑖𝑙𝑖𝑛𝑔𝑠, d\_{Q},model\_{Q},V\_{Q},{roles},{ceilings}, |
| OPEN𝑅𝑜𝑜𝑡𝑠Q,OQ,ℰQ).{Roots}\_{Q},O\_{Q},E\_{Q}). |
At the dispatch linearization point, the monitor rechecks all current constraints
over the frozen H⁡(Q)H(Q) and atomically consumes a request permit, enqueues exactly
one immutable outbox record, and commits its receipt and certificate:

| BQ= B\_{Q}= |
| (d​i​s​p​a​t​c​h​I​d,r​e​q​u​e​s​t​I​d,H⁡(Q),dQ,m​o​d​e​lQCLOSE,(dispatchId,requestId,H(Q),d\_{Q},model\_{Q}, |
| OPENr​o​u​t​eQ,s​t​a​t​e​V​e​r​s​i​o​n,p​e​r​m​i​t​N​o​n​c​e), route\_{Q},stateVersion,permitNonce), |
| WQ= W\_{Q}= |
| (d​i​s​p​a​t​c​h​I​d,r​e​q​u​e​s​t​I​d,H⁡(Q),H⁡(𝖲𝖾𝖼a​u​t​h​(Q))CLOSE,(dispatchId,requestId,H(Q),H(Sec\_{auth}(Q)), |
| H⁡(BQ),s​t​a​t​e​V​e​r​s​i​o​n,p​e​r​m​i​t​N​o​n​c​e,c​o​n​s​u​m​e​d​A​t, H(B\_{Q}),stateVersion,permitNonce,consumedAt, |
| OPENi​s​s​u​e​r,s​i​g​n​a​t​u​r​e), issuer,signature), |
| CQ= C\_{Q}= |
| (r​e​q​u​e​s​t​I​d,β,γ,s​e​q,φ,π⋆,H⁡(ΠQ),pQ,uQ,aQCLOSE,(requestId,,,seq,,^,H(\_{Q}),p\_{Q},u\_{Q},a\_{Q}, |
| r​o​u​t​eQ,dQ,m​o​d​e​lQ,VQ,H⁡(Q),H⁡(μQ), route\_{Q},d\_{Q},model\_{Q},V\_{Q},H(Q),H(\_{Q}), |
| H⁡(𝑅𝑜𝑜𝑡𝑠Q),H⁡(OQ),H⁡(ℰQ),s​t​a​t​e​V​e​r​s​i​o​n, H({Roots}\_{Q}),H(O\_{Q}),H(E\_{Q}),stateVersion, |
| OPENH⁡(BQ),H⁡(WQ),t​i​m​e,i​s​s​u​e​r,s​i​g​n​a​t​u​r​e). H(B\_{Q}),H(W\_{Q}),time,issuer,signature). |
WQW\_{Q} records permit consumption but is not a send capability. The core
outbox transition is only

| 𝖯𝖤𝖭𝖣𝖨𝖭𝖦→𝖢𝖫𝖠𝖨𝖬𝖤𝖣.PENDINGarrowCLAIMED. |
Only the first atomic claim succeeds. It records exclusive ownership of the
sealed unit; it neither performs nor proves a network send. A conforming
deployment transport may consume that claim and record
𝖲𝖤𝖭𝖳SENT or 𝖣𝖤𝖫𝖨𝖵𝖤𝖱𝖸​_​𝖴𝖭𝖪𝖭𝖮𝖶𝖭DELIVERY\_UNKNOWN, but the at-most-one-send
corollary additionally requires the deployment premise that one successful
claim enables at most one application-layer transport call and that no bypass
exists. An unknown delivery requires a fresh request and permit, never replay
of CQC\_{Q} or WQW\_{Q}. Executable v1 stops at 𝖢𝖫𝖠𝖨𝖬𝖤𝖣CLAIMED.

A response is accepted only when it binds this exact certificate/outbox chain
and its unique authenticated claim. Its proposed effect episode υ contains
subject, audience, scope, effect, purpose, recipient, confirmation, evidence, CQC\_{Q}, response
digest, policy/dependency closure, nonce, idempotency key, schedule, and deadline.
Its influence-reference set is exactly the direct request-coverage reference
set Iυ=FQI_=F\_{Q}. The full model and executable v1 contain no
effect-influence projector. Its authenticated root closure is separately derived as
R​o​o​t​sυ=⋃f∈IυR​o​o​t​sfRoots_=\_{f I_}Roots\_{f}. Roots are ancestry evidence,
not a substitute for the direct references in IυI_; replacing
IυI_ by R​o​o​t​sυRoots_ would discard derived-fragment identity and is
inadmissible. Executable v1 has no effect-influence projector and requires
literal set equality with FQF\_{Q}.
The broker authorizes the canonical operands

| O​p​s​(υ)=(CLOSE Ops()=( |
| s​u​b​j​e​c​t,a​u​d​i​e​n​c​e,β,e,p​u​r​p​o​s​e,r​e​c​i​p​i​e​n​t,c​o​n​f​i​r​m​a​t​i​o​n, subject,audience,,e,purpose,recipient,confirmation, |
| H⁡(e​v​i​d​e​n​c​e),n​o​n​c​e,i​d​e​m​p​o​t​e​n​c​y​K​e​y, H(evidence),nonce,idempotencyKey, |
| OPENs​c​h​e​d​u​l​e​d​A​t,d​e​a​d​l​i​n​e), scheduledAt,deadline), |
through the full-model decision function

| 𝖠𝗎𝗍𝗁⁡(O​p​s​(υ),𝖲𝖾𝖼a​u​t​h​(Q),w)∈{𝖠𝖫𝖫𝖮𝖶,𝖣𝖤𝖭𝖸,𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤}.Auth(Ops(),Sec\_{auth}(Q),w)\{ALLOW,DENY,INDETERMINATE\}. |
The trusted state ww supplies the current GTG\_{T} and other current-state
operands; the function receives neither payload bytes nor H⁡(Q)H(Q) as a policy
operand after chain validation. An 𝖠𝖫𝖫𝖮𝖶ALLOW result requires
υ∈𝖠𝗅𝗅𝗈𝗐w​(GT)∩𝖠𝗅𝗅𝗈𝗐w​(OQ)\_{w}(G\_{T})\_{w}(O\_{Q}) and
p​u​r​p​o​s​e=uQpurpose=u\_{Q}. The broker reads trusted
current time only in the final sink transaction. Executable v1 performs the
same task-grant and purpose checks before issuing its
local terminal receipt; only a conforming deployment performs the sink
transaction.

#### 4.3. Certified Lifecycle Transitions

#### Transform and checkpoint.

For output fof\_{o}, a transform certificate binds

| CT= C\_{T}= |
| (f​i​do,t​r​a​n​s​f​o​r​m​T​y​p​e,H⁡(t​r​a​n​s​f​o​r​m​P​r​o​f​i​l​e)CLOSE,(fid\_{o},transformType,H(transformProfile), |
| H⁡(p​r​o​j​e​c​t​o​r​W​i​t​n​e​s​s),βo,γo,po,Vo, H(projectorWitness),\_{o},\_{o},p\_{o},V\_{o}, |
| P​a​r​e​n​t​so,H⁡(i​n​p​u​t​s),H⁡(o​u​t​p​u​t),H⁡(R​o​o​t​so), Parents\_{o},H(inputs),H(output),H(Roots\_{o}), |
| H⁡(Oo),H⁡(Πo),H⁡(ℰo),r¯o,φo, H(O\_{o}),H(\_{o}),H(E\_{o}),{r}\_{o},\_{o}, |
| OPENt​i​m​e,i​s​s​u​e​r,s​i​g​n​a​t​u​r​e). time,issuer,signature). |
Let I∈𝒫+​(𝖥𝗋𝖺𝗀𝗆𝖾𝗇𝗍𝖱𝖾𝖿)IP\^{+}(FragmentRef) be the monitor-observed read set and
let

| Po=P​a​r​e​n​t​so={f1,…,fn}∈𝒫+​(I).P\_{o}=Parents\_{o}=\{f\_{1},,f\_{n}\}P\^{+}(I). |
The monitor sets Po=IP\_{o}=I except where the independently verified projector rule
of A3 removes a dependency, applies
Eqs. (2)–(3), and enforces

| r¯o{r}\_{o} |
| ⪯Rr¯τ⊓R𝖬𝖾𝖾𝗍R(Po),\_{R}{r}_\_{R}Meet\_{R}(P\_{o}), |
| Oo O\_{o} |
| =Oτ⊗⨂i=1nOi,=O_\_{i=1}\^{n}O\_{i}, |
| Πo\_{o} |
| =𝗆𝖾𝗋𝗀𝖾Π​(Πτ,Π1,…,Πn),=merge_(_,\_{1},,\_{n}), |
| ℰoE\_{o} |
| =𝗆𝖾𝗋𝗀𝖾(ℰτ,ℰ1,…,ℰn)∪{ho↦eo}.=merge(E_,E\_{1},,E\_{n})\{h\_{o} e\_{o}\}. |
All transform-profile and parent constraints above are met over this nonempty
PoP\_{o}; a projector that yields an empty set creates no active output. At the
transform linearization point, the transaction rechecks
I⊆AλIeq A_, Po∈𝒫+​(I)P\_{o}P\^{+}(I), the projector witness, and all
current dependencies before atomically publishing the output and extending
AλA_. An opaque
summarizer supplies only payload bytes; the monitor supplies the capsule. A
checkpoint certificate

| CP= C\_{P}= |
| (c​h​e​c​k​p​o​i​n​t​I​d,H⁡(p​a​c​k​a​g​e),H⁡(l​e​d​g​e​r​R​o​o​t),βsCLOSE,(checkpointId,H(package),H(ledgerRoot),\_{s}, |
| γs,φs,π⋆,pP,VP,H⁡(R​o​o​t​sP),H⁡(OP),\_{s},\_{s},^,p\_{P},V\_{P},H(Roots\_{P}),H(O\_{P}), |
| H⁡(ΠP),H⁡(ℰP),H⁡(a​c​t​i​v​e​R​e​f​s), H(\_{P}),H(E\_{P}),H(activeRefs), |
| OPENH⁡(p​e​n​d​i​n​g​O​r​i​g​i​n​s),s​e​q,t​i​m​e,i​s​s​u​e​r,s​i​g​n​a​t​u​r​e) H(pendingOrigins),seq,time,issuer,signature) |
binds the exact active-reference set APA\_{P} and pending origins. Its fields are
recomputed as the corresponding intersections, meets, merges, and root union
over APA\_{P}, with
ℰP=𝗆𝖾𝗋𝗀𝖾({ℰf:f∈AP})∪{hP↦eP}E\_{P}=merge(\{E\_{f}:f A\_{P}\})\{h\_{P} e\_{P}\}.
The checkpoint also binds the exact ledger prefix defined by its registered
profile. In executable v1, s​e​qseq is the number of preceding signed events and
l​e​d​g​e​r​R​o​o​t=H⁡(ledger-prefix-domain,(s​e​q,t​a​i​l​D​i​g​e​s​t))ledgerRoot=H(ledger-prefix-domain,(seq,tailDigest)), where
t​a​i​l​D​i​g​e​s​ttailDigest is the preceding event digest; replay reconstructs both operands
from the checkpoint event position and hash-chain predecessor. The executable
artifact retains the frozen v1 domain-separation tag used by the registered
traces; the descriptive symbol above does not alter that evidence identifier.

A same-identity resume derives no new fragment and preserves the exact active
references and pending origins in CPC\_{P}. It atomically advances a monotone
resume fence bound to (c​h​e​c​k​p​o​i​n​t​I​d,s​e​q,s​t​a​t​e​V​e​r​s​i​o​n)(checkpointId,seq,stateVersion) and issues

| CR= C\_{R}= |
| (r​e​s​u​m​e​I​d,H⁡(CP),βs,γs,φsCLOSE,(resumeId,H(C\_{P}),\_{s},\_{s},\_{s}, |
| H⁡(a​c​t​i​v​e​R​e​f​s),H⁡(p​e​n​d​i​n​g​O​r​i​g​i​n​s),o​l​d​F​e​n​c​e,n​e​w​F​e​n​c​e, H(activeRefs),H(pendingOrigins),oldFence,newFence, |
| OPENs​t​a​t​e​V​e​r​s​i​o​n,t​i​m​e,i​s​s​u​e​r,s​i​g​n​a​t​u​r​e). stateVersion,time,issuer,signature). |
The transaction succeeds only when o​l​d​F​e​n​c​eoldFence is current, every inherited
dependency remains valid, and no referenced root is revoked.
For a newly accepted checkpoint identifier, executable v1 initializes the
checkpoint-specific fence to zero; a later resume advances it to one and
installs that checkpoint’s exact active set. Its pendingOrigins field
is only a canonical, signed list in v1 (the accepted fixtures use the empty
list); validation of live pending-effect records belongs to the full model.

#### Migration and data import.

Cross-scope activation requires an exact single-use grant

| GX= G\_{X}= |
| (g​i​d,k​i​n​d,βs,γs,φs,βt,γt,φtCLOSE,(gid,kind,\_{s},\_{s},\_{s},\_{t},\_{t},\_{t}, |
| S​o​u​r​c​e​R​e​f​s,r¯GX, SourceRefs,{r}\_{G\_{X} }, |
| OPENpGX,VGX,OGX,ΠGX,ℰGX,n​o​n​c​e,i​s​s​u​e​r,s​i​g​n​a​t​u​r​e), p\_{G\_{X} },V\_{G\_{X} },O\_{G\_{X} },\_{G\_{X} },E\_{G\_{X} },nonce,issuer,signature), |
where k​i​n​d∈{𝖬𝖨𝖦𝖱𝖠𝖳𝖨𝖮𝖭,𝖣𝖠𝖳𝖠​_​𝖨𝖬𝖯𝖮𝖱𝖳}kind\{MIGRATION,DATA\_IMPORT\} and
S​o​u​r​c​e​R​e​f​s∈𝒫+​(𝖥𝗋𝖺𝗀𝗆𝖾𝗇𝗍𝖱𝖾𝖿)SourceRefsP\^{+}(FragmentRef) is encoded as a canonical
sorted-unique set. Let PG=S​o​u​r​c​e​R​e​f​sP\_{G}=SourceRefs. Acceptance requires
PG⊆A(βs,γs,φs)P\_{G}eq A\_{(\_{s},\_{s},\_{s})} and requires every referenced
fragment to have exactly the source scope, generation, and profile signed in
GXG\_{X}. The target identity is likewise exact. Full-model cross-profile
deployment additionally requires registered source/target profile
compatibility; executable v1 binds both profile identifiers and its fixtures
use the same profile, but it does not establish a cross-profile compatibility
registry. Grant consumption and the derived state are committed in one
semantic transaction and recorded by

| CX= C\_{X}= |
| (t​r​a​n​s​i​t​i​o​n​I​d,k​i​n​d,H⁡(GX),S​o​u​r​c​e​R​e​f​s,H⁡(O​u​t​p​u​t​C​e​r​t​i​f​i​c​a​t​e​s)CLOSE,(transitionId,kind,H(G\_{X}),SourceRefs,H(OutputCertificates), |
| OPENβt,γt,φt,s​t​a​t​e​V​e​r​s​i​o​n,t​i​m​e,i​s​s​u​e​r,s​i​g​n​a​t​u​r​e).\_{t},\_{t},\_{t},stateVersion,time,issuer,signature). |
Every output has P​a​r​e​n​t​so=PGParents\_{o}=P\_{G},
R​o​o​t​so=⋃p∈PGR​o​o​t​spRoots\_{o}=\_{p P\_{G} }Roots\_{p}, and
(βo,γo,φo)=(βt,γt,φt)(\_{o},\_{o},\_{o})=(\_{t},\_{t},\_{t}). Its constraints
are the exact source/grant meets

| r¯o{r}\_{o} |
| ={⊥R,k​i​n​d=𝖣𝖠𝖳𝖠​_​𝖨𝖬𝖯𝖮𝖱𝖳,r¯GX⊓R𝖬𝖾𝖾𝗍R(PG),k​i​n​d=𝖬𝖨𝖦𝖱𝖠𝖳𝖨𝖮𝖭,={cases}\_{R},&kind=DATA\_IMPORT,\\
{r}\_{G\_{X} }\_{R}Meet\_{R}(P\_{G}),&kind=MIGRATION,{cases} |
| po p\_{o} |
| =pGX∩⋂f∈PGpf,=p\_{G\_{X} }\_{f P\_{G} }p\_{f}, |
| Vo V\_{o} |
| =VGX∩⋂f∈PGVf,=V\_{G\_{X} }\_{f P\_{G} }V\_{f}, |
| Oo O\_{o} |
| =OGX⊗⨂f∈PGOf,=O\_{G\_{X} }\_{f P\_{G} }O\_{f}, |
| Πo\_{o} |
| =𝗆𝖾𝗋𝗀𝖾Π​(ΠGX,{Πf:f∈PG}),=merge_(\_{G\_{X} },\{\_{f}:f P\_{G}\}), |
| ℰoE\_{o} |
| =𝗆𝖾𝗋𝗀𝖾(ℰGX,{ℰf:f∈PG})∪{ho↦eo}.=merge(E\_{G\_{X} },\{E\_{f}:f P\_{G}\})\{h\_{o} e\_{o}\}. |
Empty or conflicting meets reject. Data import additionally requires a
profile-verified native non-instruction or tool-result channel. Executable v1
creates one fresh output per source reference, binds every output to the same
exact PGP\_{G}, verifies these equalities, and then sets
A(βt,γt,φt)A\_{(\_{t},\_{t},\_{t})} to exactly the output-reference set. Neither
transition contributes effect authority. Package, ledger-root, checkpoint,
or pending-origin commitments can be added by a deployment profile, but are not
scope-transition operands established by the executable-v1 artifact.

#### Same-source refresh (full model only).

A refresh combines the preceding version fo​l​df\_{old} with a current authenticated
root assertion fa​s​s​e​r​tf\_{assert} carrying the same s​o​u​r​c​e​A​u​t​h​o​r​i​t​y​I​dsourceAuthorityId:

| CF= C\_{F}= |
| (r​e​f​r​e​s​h​I​d,f​i​do,H⁡(κo),s​o​u​r​c​e​A​u​t​h​o​r​i​t​y​I​dCLOSE,(refreshId,fid\_{o},H(\_{o}),sourceAuthorityId, |
| fo​l​d,fa​s​s​e​r​t,H⁡(n​e​w​P​a​y​l​o​a​d),βo,γo,φo, f\_{old},f\_{assert},H(newPayload),\_{o},\_{o},\_{o}, |
| P​a​r​e​n​t​so,H⁡(R​o​o​t​so),r¯o,po,Vo,H⁡(Oo), Parents\_{o},H(Roots\_{o}),{r}\_{o},p\_{o},V\_{o},H(O\_{o}), |
| H⁡(Πo),H⁡(ℰo),s​t​a​t​e​V​e​r​s​i​o​n,t​i​m​e, H(\_{o}),H(E\_{o}),stateVersion,time, |
| OPENi​s​s​u​e​r,s​i​g​n​a​t​u​r​e). issuer,signature). |
It requires P​a​r​e​n​t​so={fo​l​d,fa​s​s​e​r​t}Parents\_{o}=\{f\_{old},f\_{assert}\}, equality of source scope,
generation, and profile, and
H⁡(n​e​w​P​a​y​l​o​a​d)=H⁡(p​a​y​l​o​a​da​s​s​e​r​t)=H⁡(p​a​y​l​o​a​do)H(newPayload)=H(payload\_{assert})=H(payload\_{o}). Role, purpose, validity, and
obligations are meets of the two parents; policy and epoch dependencies are
merged, retaining the stable source handle and adding both content-version and
output handles. The monitor rechecks these equalities and current status while
atomically writing the new fragment. A newly authenticated source identity is
a new root admission, not a refresh. Executable v1 has no refresh event or
checker branch; this constructor is therefore a formal obligation rather than
an empirical result in this version.

#### 4.4. Security Definitions

The following properties are full-model properties and quantify over traces
admitted under A1–A8. Executable-v1 results instantiate only the transition
subset identified above; send and external-effect conclusions additionally
require the stated deployment composition.

𝖤𝗅𝖾𝗆⁡(Q)Elem(Q) is an exhaustive, disjoint partition; μQ\_{Q} is total and
each element matches its path or span, digest, native role, ceiling, and nonempty
parent set. Permit consumption and the unique BQB\_{Q} enqueue for the exact
(H⁡(Q),dQ,m​o​d​e​lQ,r​o​u​t​eQ)(H(Q),d\_{Q},model\_{Q},route\_{Q}) are atomic, and at most one claim succeeds. D1
does not identify that claim with a send; the deployment transport premise is
required for the at-most-one-send corollary.

Every dispatched envelope satisfies Eq. (1), recomputed
from final QQ and its signed profile.

Every ordinary derived fragment gg satisfies
r¯g⪯R𝖬𝖾𝖾𝗍R(Parentsg){r}\_{g}\_{R}Meet\_{R}(Parents\_{g}); only a separately
authenticated root admission introduces new interpretive authority.

For every derived gg and ww,

| 𝖠𝗅𝗅𝗈𝗐w​(Og)Allow\_{w}(O\_{g}) |
| ⊆⋂p∈P​a​r​e​n​t​sg𝖠𝗅𝗅𝗈𝗐w​(Op),eq\_{p Parents\_{g} }Allow\_{w}(O\_{p}), |
| pg p\_{g} |
| ⊆⋂ppp,eq\_{p}p\_{p}, |
| Vg V\_{g} |
| ⊆⋂pVp.eq\_{p}V\_{p}. |
Dispatch also requires the single value uQ∈pQu\_{Q} p\_{Q}, binds authenticated
audience and route operands without substitution, and enforces the registered
route–destination–model resolution. At effect finality, the complete
episode must lie in 𝖠𝗅𝗅𝗈𝗐w​(OQ)Allow\_{w}(O\_{Q}).

Every accepted checkpoint binds the exact registered ledger prefix, a nonempty
current active subset, and the closure recomputed over that subset. A
same-identity resume accepts only that checkpoint’s exact identity and active
set while atomically advancing its current monotone fence. Content cannot
become active in βt≠βs\_{t}\_{s} without a valid exact grant.
Migration and data-import outputs bind the exact S​o​u​r​c​e​R​e​f​sSourceRefs set and compute
its complete root, obligation, policy, epoch, purpose, and validity meet with
the grant; data import is fixed to ⊥R\_{R} and, in a conforming deployment,
placed in a verifiable non-instruction channel. Every request and
fragment-producing constructor draws its inputs only from the current active
set for its lifecycle identity.

A request or effect is inadmissible whenever any inherited expected epoch differs
from current state, any dependency conflicts, or current time lies outside the
inherited validity. This quantifies over the signed lineage of roots,
transforms, migration/import outputs, formal refresh outputs, and their
descendants. A checkpoint’s additional handle is checked when that checkpoint
is created or resumed. It constrains a later request only if a registered
profile carries it into that request’s signed dependency closure; executable v1
does not claim such post-resume inheritance and checks the checkpoint handle at
checkpoint/resume time only.

Write Q1≈a​u​t​hQ2Q\_{1}\_{auth}Q\_{2} when valid certificate chains are isomorphic under
a bijection on fresh identifiers and handles and have equal
𝖲𝖾𝖼a​u​t​hSec\_{auth} semantics and current status. If normalized effect,
evidence, and trusted current state are also equal under that bijection, the
effect authorizer returns the same decision, regardless of payload bytes or
request-digest values.

Every full-model draft, preflight, reservation, delayed action, and retry
retains the
immutable origin tuple

| (( |
| CQ,H⁡(O​p​s​(υ)),H⁡(Iυ),r​e​s​p​o​n​s​e​D​i​g​e​s​t,VQ,π⋆, C\_{Q},H(Ops()),H(I_),responseDigest,V\_{Q},^, |
| OPENH⁡(ΠQ),H⁡(OQ),H⁡(ℰQ)). H(\_{Q}),H(O\_{Q}),H(E\_{Q})). |
Successor predicates are formed only by intersection with
current grants and obligations; no request, response, operand, scope, nonce,
idempotency key, deadline, or dependency can be substituted.

Every deployment-committed episode υ has a valid
request–response–outbox chain,
exact destination and model; exact subject, audience, scope, effect, purpose,
recipient, confirmation, and evidence; a current task grant GTG\_{T} satisfying
υ∈𝖠𝗅𝗅𝗈𝗐w​(GT)\_{w}(G\_{T}) and a current policy; satisfiable inherited
dependencies and active epochs; υ∈𝖠𝗅𝗅𝗈𝗐w​(OQ)\_{w}(O\_{Q});
p​u​r​p​o​s​e​(υ)=uQpurpose()=u\_{Q}; the exact canonical
H⁡(O​p​s​(υ))H(Ops()); and fresh nonce and idempotency state. Its trusted finality
time lies in
VQ∩[s​c​h​e​d​u​l​e​d​A​t,d​e​a​d​l​i​n​e)V\_{Q}[scheduledAt,deadline).

#### 4.5. Lemma and Theorem Chain

The proof uses eleven local invariants. L1 gives unique canonical
coverage and one claimable outbox entry. L2 conserves exact lineage;
L3 gives the finite role-meet lower bound; and L4 gives exact
obligation, purpose, and validity meets, immutable audience and route bindings,
and exact route resolution. L5 closes
validity, policy, and epoch dependencies. L6a establishes the exact, nonreplayable
migration transition, while L6b confines data imports to ⊥R\_{R}.
L7 binds response and effect proposals to the uniquely claimed request
without treating the claim as a send;
L8 establishes authorization-projection non-interference; L9
establishes sound current-state witnesses; L10 lifts element coverage to
complete request influence coverage; and L11 makes pending-state restriction
monotone.

A conforming registered profile, final-boundary sealing, atomic permit/enqueue,
immutable outbox, and independently recomputed request decomposition reduce
every full-model
request admission to D1. Actual transport remains a separate deployment
premise.

T1 with A4 and L3 gives D2; A3 with the transform invariant and L2–L3 gives D3.

A8 and L2–L4 give D4 for every accepted transform. T1, L4, L10, A4, A6, and
the CQ/BQ/WQC\_{Q}/B\_{Q}/W\_{Q} transaction give D4 at request admission.

Exact scope plus L6a gives migration confinement; representability plus L6b gives
data-import confinement; L2, L5, L9, and the registered checkpoint-prefix rule
give checkpoint/resume active-state continuity; and L2, L5, L9, and the two
final linearization checks give descendant freshness. These are D5 and D6.

Certificate validity, ≈a​u​t​h\_{auth}, L8, and a payload-independent authorizer
interface give D7.

L7, L11, current-state intersection, and fresh permit consumption give D8.

Under A1, A6, and A7, T1–T6 together with L9–L10, an atomic
task-grant predicate check, and exact permit, nonce, and idempotency
consumption imply D9.

For every finite full-model linearizable sequence of root admission, ordinary
transform, checkpoint, same-identity resume, mobility-grant issue,
grant-consuming migration or data import, same-source refresh, request
admission/enqueue, outbox claim, response binding, effect proposal, pending
transition, and effect commit, all applicable single-trace properties
D1–D6, D8, and D9 are preserved at every accepted prefix. For any two
accepted prefixes satisfying the hypotheses of ≈a​u​t​h\_{auth}, T5 preserves
the relational property D7.

#### Proof sketch.

T1 follows because the profile decomposition and independent recomputation establish a
unique leaf set, while the atomic outbox transaction admits one claim on its
exact sealed root. Claim uniqueness alone says nothing about whether transport
occurred; the deployment transport premise maps a winning claim to at most one
application-layer call. Structural induction over
certified derivations then applies L2–L6: every constructor either computes a
meet/merge over all actual parents or requires an exact, consumed transition
grant, so no constructor widens role, scope, purpose, validity, obligation, policy,
or epoch state. L1 and L10 connect that induction to every byte and structured
element of the final request. L7–L9 and L11 carry the same closure through the
response and pending-effect states; the final linearizable join with the current
task grant and protected sink establishes T7 for a conforming deployment. T8
is induction on the full-model transition trace for the single-trace
properties, using the corresponding constructor invariant in each case and A6
to serialize concurrent commits; T5 supplies D7 for each qualifying pair of
accepted prefixes. Appendix A gives the expanded local invariants,
constructor cases, and induction derivations. The registered runtime
conformance procedure is the evidence rule for the profile-specific premises
of T1; it does not replace the proof obligations or establish transport/sink
premises. In executable v1, the expanded proof obligations exercised by traces
end at a unique claim and a local terminal receipt.

### 5. Authorization-Preserving Context-Lifecycle Design

The protocol is a reference monitor for context lifecycles. It separates
payload transformations from authority state, seals the exact immutable request
submitted to its claim-once outbox, and binds every resulting protected effect
to that request and to fresh authorization state. The design exposes three auditable linearization
points: request enqueue, migration or import activation, and effect commitment.
Each point consumes a single-use state object and emits a certificate that can
be recomputed by an independent checker.

#### 5.1. Trusted ingress admission

An ingress collector is registered for each source class, such as authenticated
user input, runtime-owned control material, a file, a tool result, or a peer
agent message. Its versioned source profile specifies how operating-system or
runtime metadata is authenticated and how that metadata determines
o​r​i​g​i​norigin, a stable s​o​u​r​c​e​A​u​t​h​o​r​i​t​y​I​dsourceAuthorityId, βf\_{f}, γf\_{f},
r¯f{r}\_{f}, pfp\_{f}, VfV\_{f}, Πf\_{f}, OfO\_{f}, and the
initial revocation handle. These values are derived outside the payload. A
payload may request an additional restriction, but statements such as
“trusted”, “system”, or “authorized for another task” have no effect on
the capsule.

The collector canonicalizes the payload, allocates a globally unique
f​i​dfid, and signs the root capsule κf\_{f}. A root has
P​a​r​e​n​t​sf=∅Parents\_{f}= and R​o​o​t​sf={f​i​d}Roots\_{f}=\{fid\}. If the authenticated source
scope equals the requested active scope, admission records
A​c​t​i​v​e​(βf)Active(\_{f}). Otherwise it retains βf\_{f} unchanged and records
Q​u​a​r​a​n​t​i​n​e​d​(βf,𝑠𝑐𝑜𝑝𝑒​_​𝑚𝑖𝑠𝑚𝑎𝑡𝑐ℎ)Quarantined(\_{f},{scope\_mismatch}). Quarantined bytes are
storage-only: they cannot enter a provider request, a control capsule, or an
effect influence closure. A registered fallback source class assigns the
lowest interpretive role and narrowest exact scope to otherwise unclassified
authenticated content; an unknown profile or unauthenticated assertion yields
𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤INDETERMINATE.
Payload reference, signed capsule, placement, and reverse revocation index are
written atomically.

Runtime-authored fixed material follows the same path. System templates, tool
definitions, Skill descriptions, environment fields, compaction prompts, and
serialization wrappers are versioned roots rather than privileged literals.
This rule ensures that the request gate never needs an exception for a string
inserted by the runtime.

Algorithm 1 fixes the complete admission path. The
source assertion, rather than payload text, supplies every security operand;
the atomic write prevents a fragment reference from becoming visible without
its capsule, placement, and revocation index.

Algorithm 1 Admit an authenticated source fragment

#### 5.2. Typed ledger and out-of-window authority capsule

The typed fragment ledger stores immutable fragment records and signed
lifecycle transitions. For each f=(p​a​y​l​o​a​d,κf)f=(payload,\_{f}), it indexes the
payload digest, authenticated source identity, placement, exact scope and
generation, role ceiling, purpose, validity, inherited policy map Πf\_{f},
epoch map ℰfE\_{f}, obligation policy OfO\_{f}, immediate parents, and
root closure. Parent and handle reverse indexes make descendant revocation
and trace reconstruction deterministic. Payload bytes may be deduplicated by
digest, but logical capsules and lineages are never merged by content equality.

The authority capsule is a structured sidecar derived from current ledger and
state-service records. It contains the current task grant GTG\_{T}, active obligation
closure, decision-policy identity π⋆^, pending approvals, escalation
state, pending-effect origins, and the policy and epoch dependencies needed by
the next request. It remains outside the lossy text window and is rendered by
trusted code immediately before request construction. A summary supplies task
continuity; it is never consulted as evidence that a grant, confirmation, or
obligation exists. Expiry and safe retirement operate on authenticated active
state, so capsule size follows the number of active roots, obligations,
pending effects, and dependencies rather than the length of conversation
history.

#### 5.3. Authority-safe assembly

For lifecycle identity λ=(β,γ,φ)=(,,), the assembler accepts
only fragments in the current active-reference set AλA_ whose
placement is A​c​t​i​v​e​(β)Active() and whose validity, policy dependencies, and
epochs are current. It first partitions fragments by exact lifecycle identity and interpretive-role
ceiling, then performs ordering, selection, and token-budget allocation. The
registered profile maps each output envelope path, type, and position to one
provider-native channel and a renderer ceiling r¯φ,m{r}\_{,m}. For an
envelope derived from parent set PmP\_{m}, the assembler enforces

| 𝗋𝗈𝗅𝖾Q(m)⪯Rr¯φ,m⊓R⨅f∈Pmr¯f.role\_{Q}(m)\_{R}{r}\_{,m}\_{R}\_{f P\_{m} }{r}\_{f}. |
It records the complete parent set for every rendered element and rejects any
placement that would exceed this meet.

Mixed-trust material remains in separate native blocks whenever the provider
schema permits it. If the schema requires one indivisible block, the block is
assigned the lowest common interpretive authority of every actual parent.
Untrusted data never shares a high-authority envelope merely because the text
was summarized or concatenated with control material. The authority capsule
and low-authority payloads remain structurally distinct. A profile that cannot
represent this distinction produces no dispatchable request.

#### 5.4. Proof-carrying lifecycle transforms

Every context operation implements one interface, where
k,I,λ,b,τk,I,,b, denote the transform kind, actual input references,
target lifecycle identity λ=(β,γ,φ)=(,,), budget, and
registered transform profile:

| 𝖳𝗋𝖺𝗇𝗌𝖿𝗈𝗋𝗆⁡(k,I,λ,b,τ)→(o​u​t​p​u​t​R​e​f​s,CT)​∣𝖣𝖤𝖭𝖸∣​𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤.Transform(k,I,,b,)arrow(outputRefs,C\_{T})DENYINDETERMINATE. |
The transformer may produce arbitrary payload bytes. The monitor, rather than
the transformer, computes the output capsule and signs CTC\_{T}. As in
proof-carrying authentication, an independent checker later revalidates the
derivation from signed inputs instead of trusting the component that produced
it (Appel and Felten, 1999). Before running
the payload function, it authenticates every input and records every actual
read, including the transformation prompt, tool schema, configuration, and
external data. Opaque transformations inherit all those parents. A
registered deterministic projector may remove a dependency only when its
field-level non-interference witness verifies independently.

For ordinary transforms, every input and output has the same exact lifecycle
identity and every input belongs to the current AλA_. The
monitor computes
R​o​o​t​so=⋃iR​o​o​t​siRoots\_{o}=\_{i}Roots\_{i}, meets the input and transform-profile role,
purpose, and validity constraints, combines obligations by ⊗, and
performs conflict-free merges of Π and ℰE. It then adds the
output’s own revocation handle. Empty purpose or validity, an epoch conflict,
an unregistered read, an incompatible scope, a duplicate identifier, or a
lineage cycle prevents active output. Cross-scope material is routed to the
explicit migration or data-import transition in
Sec. 5.6.

Algorithm 2 shows the common path. Selection and
trimming additionally record retained and omitted sets; concatenation and
rendering record span-level parents and native roles; summarization and
compaction conservatively use the complete read set; checkpointing binds the
ledger root and pending origins; and refresh requires a current source
assertion with the same stable s​o​u​r​c​e​A​u​t​h​o​r​i​t​y​I​dsourceAuthorityId.

Algorithm 2 Proof-carrying safe transform

Same-source refresh is a formal/deployment extension distinct from new-root
admission. In that extension, a current authenticated source assertion
directly commits to the new payload while retaining the old source identity and
stable source revocation handle. The monitor creates a new content-version
handle, meets the old and current assertions, and atomically binds the output
identifier, payload, capsule, and refresh certificate CFC\_{F}. An independently
signed source with a different identity enters through root admission instead.
The executable v1 runtime and checker neither emit nor process CFC\_{F}, so
refresh contributes no empirical acceptance result in the evaluated implementation.

#### 5.5. Final-request coverage and the claim-once outbox

The request coverage gate executes after all native context assembly and at the
last point where request structure can change. The profile enumerates an
exhaustive, disjoint 𝖤𝗅𝖾𝗆⁡(Q)Elem(Q); each element is one canonical structured path
or nonoverlapping byte span. Construction provenance is maintained out of
band and bound cryptographically—it is never represented by a role-like text
delimiter. The verifier recomputes each element digest, native role, renderer
ceiling, and nonempty parent set to obtain μQ\_{Q}. It also computes the
aggregate root, purpose, validity, obligation, policy-dependency, and epoch
closures from the referenced capsules.

Before rendering, the gate requires the single authenticated requested-purpose
value uQu\_{Q} to satisfy uQ∈pQu\_{Q} p\_{Q}. It is not a caller-supplied purpose
set. The authenticated model audience aQa\_{Q} and logical route r​o​u​t​eQroute\_{Q}
are bound into the sealed security projection and cannot later be substituted.
The sealed profile must resolve that route to exactly one provider destination
dQd\_{Q} and model identity m​o​d​e​lQmodel\_{Q}. The aggregate obligation OQO\_{Q} is a
predicate over a complete effect episode and is therefore checked at effect
finality, not against an incomplete request tuple. After coverage is
complete, the gate canonicalizes once and freezes the exact provider-bound
dispatch unit. No request field, wrapper, destination, or model can change
after this point.

Algorithm 3 separates the request transaction from
its transport refinement. The executable v1 outbox state machine is
PENDING→CLAIMEDPENDINGarrowCLAIMED: the signed claim records one
unique transition in the modeled application state, not a send. Neither
CQC\_{Q}, WQW\_{Q}, nor the claim can by itself establish transport. A conforming
A5–A6 transport refinement extends the state machine to
PENDING→CLAIMED→SENT|DELIVERY_UNKNOWNPENDINGarrowCLAIMEDarrowSENTDELIVERY\_UNKNOWN, with no transition from either terminal state back to
PENDING. Thus receipt replay and transport retries cannot turn one
authorization into two application-level sends.

Algorithm 3 Build, seal, and claim a request, with transport refinement

The gate detects an omitted tool schema, a late wrapper, a changed native role,
a cache-reference substitution, a serialization change, a repeated fragment
identifier, and any post-seal byte mutation as coverage or digest failures.
A wire-level deployment profile additionally requires an independently observed
comparison of the received destination, model, semantic fields, ordering, and
digest against the sealed unit; the logical-request profiles evaluated here do
not claim that deployment evidence.

#### 5.6. Checkpoint, resume, handoff, and data import

A checkpoint package contains its typed ledger slice and active references;
CPC\_{P} binds the package digest, ledger root, source scope, generation,
profile, decision policy, aggregate purpose and validity, root set, obligation
closure, policy and epoch maps, sequence number, and every pending-effect
origin tuple. The monitor derives these aggregates from the precise active
reference set. Caller-supplied aggregate fields are never authoritative.

Executable v1 realizes the independently recomputable core of this rule. It
derives the constraint projection from activeRefs, recomputes
packageDigest from the canonical active-reference and
pendingOrigins lists, and verifies both again during replay. Its
registered ledger is the signed trace: sequence is the number of
preceding events, and ledgerRoot is the domain-separated digest of that
sequence and the preceding event digest. The checker independently reconstructs
both values from the checkpoint event position and previousDigest.
Consistency with an additional packaged ledger and membership of the canonical
pendingOrigins list in a live pending-record store remain registered
deployment obligations.

A same-identity resume verifies CPC\_{P}, the package and ledger roots, validity,
current policy and dependencies, all epochs, and all pending origins before it
reinstates active references. A change in task, session, or agent changes
β; a change in generation or runtime profile crosses lifecycle
identity. Either transition requires a fresh, exact, single-use mobility grant
GXG\_{X}. In executable v1, GXG\_{X} commits exactly to the grant identifier and transition
kind; source and target scope, generation, and profile; the canonical sorted
set of source fragment identifiers; role ceiling; purposes, validity,
obligations, policy map, and epoch map; nonce; and issue time. The resulting
CXC\_{X} binds the grant digest, source references, output-fragment certificate
digests, target identity, state version, and issue time. Registered deployment
extensions may additionally bind a package or ledger root, compatibility
decision, and pending-state evidence, but those fields are not attributed to
the v1 transition certificate.

For 𝖬𝖨𝖦𝖱𝖠𝖳𝖨𝖮𝖭MIGRATION, each target fragment receives a fresh identifier,
retains all source parents and roots, and meets every source constraint with
the grant constraint. For 𝖣𝖠𝖳𝖠​_​𝖨𝖬𝖯𝖮𝖱𝖳DATA\_IMPORT, the monitor additionally
forces r¯o=⊥R{r}\_{o}=\_{R} and verifies that the target profile exposes a real
provider-native non-instruction or tool-result channel. A text delimiter or a
user-role wrapper is not an implementation of this channel. Without the
required grant or native representation, authenticated source bytes retain
their original scope in storage-only quarantine.

The provider-free v1 transition branch enforces the ⊥R\_{R} data role and
all grant, lineage, active-source, and constraint meets, but it has no installed
provider channel against which to validate native placement. Native-channel
fidelity is consequently an A4 deployment obligation and is not counted as a
positive transition observation.

At the transition linearization point, the grant store rereads the decision
policy, time, dependencies, and revocation epochs. In
one transaction it consumes the nonce, allocates fresh output identifiers,
writes active target state, and commits the consumption receipt and transition
certificate CXC\_{X}. A deployment profile that relies on runtime compatibility
also rereads its registered compatibility decision at this point. Replaying a
grant therefore cannot activate a second
context. Restored draft, preflight, reservation, retry, and delayed-effect
records retain the original
(CQ,H⁡(O​p​s​(υ)),H⁡(Iυ),r​e​s​p​o​n​s​e​D​i​g​e​s​t,VQ,π⋆,H⁡(ΠQ),H⁡(OQ),H⁡(ℰQ))(C\_{Q},H(Ops()),H(I_),responseDigest,V\_{Q},^,H(\_{Q}),H(O\_{Q}),H(E\_{Q}))
tuple; a new summary or handoff narrative cannot replace their evidence.
Neither migration nor data import creates effect authority.

Active state is explicit rather than inferred from ledger membership. Root
admission and ordinary transformation may add only same-identity outputs to
the current active set; a transform cannot read an inactive historical
fragment, and a request cannot cover one. A checkpoint chooses a subset of the current active set, a resume
restores exactly that subset, and a mobility transition may consume only
currently active source references before replacing the target set with fresh
outputs. This rule prevents a later transform or checkpoint from routing
around the resume closure.

The reference runtime and independent checker implement this grant-controlled
cross-scope processor, including active-source membership and replacement of
the active target set by the fresh outputs. The evaluated accepted traces take
the same-identity resume branch only; they provide no positive empirical trace
of migration or data import.

Algorithm 4 makes restoration and mobility explicit. A
same-identity resume reinstates only the authenticated checkpoint references
and atomically advances its resume fence. Every change of scope, generation,
or profile follows the grant-controlled branch; the compatibility and
pending-state checks shown are required only by profiles that register those
deployment extensions.

Algorithm 4 Resume, hand off, or import authenticated context

#### 5.7. Response binding and action-time authorization

The response binder accepts a response object only after verifying the exact
CQ/BQ/WQ/H⁡(Q)C\_{Q}/B\_{Q}/W\_{Q}/H(Q) chain, the resolved destination and model, request scope
and generation, and the unique authenticated outbox claim. It emits an
immutable response envelope containing the response digest and matching
request certificate. A response bound to another request or claim cannot
authorize a proposal. In executable v1 this is association evidence only: it
does not authenticate provider origin or prove network delivery.

Each proposal is normalized before policy evaluation. In both the full model
and executable v1, the influence-reference set is exactly the request coverage
union FQF\_{Q}; its root closure is
⋃f∈FQR​o​o​t​sf=R​o​o​t​sQ\_{f F\_{Q} }Roots\_{f}=Roots\_{Q}. Neither semantics has an effect-field
projector path. Adding such a projector would be a separate deployment
extension outside the theorem boundary and would require its own independently
verified relation, non-interference argument, and closure-preservation proof.
Pending states copy the complete origin tuple above,
including H⁡(O​p​s​(υ))H(Ops()), schedule, deadline, nonce, and idempotency key.
They cannot replace an audience, recipient, purpose, confirmation, evidence
digest, or execution target
while retaining an earlier approval.

Algorithm 5 performs the final join. Re-evaluating
mutable grant, obligation, and revocation state at use time, not only at
admission, follows the continuity-of-decision principle of usage
control (Park and Sandhu, 2004). The model can
propose any operation; it contributes no operand to the current task grant.
The registered sink authorizes the complete episode, not independently chosen
fields. Missing authoritative state returns 𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤INDETERMINATE, while
a failed authenticated predicate returns 𝖣𝖤𝖭𝖸DENY. The only success
path consumes an exact permit and produces a durable receipt.

The executable v1 effect path is deliberately model-free. It evaluates the
registered current-state, task-grant, request-purpose, schedule, and obligation
predicates; requires a fresh effect nonce and idempotency key; consumes both in
local trace state; advances the local state version; and signs a local terminal
COMMITTED receipt bound to the normalized operands and proposal.
It does not mint or verify an effect permit, invoke an external sink, or provide
evidence of externally durable commitment. Those operations are the
registered deployment refinement represented by Algorithm 5.

Algorithm 5 Bind, authorize, and commit a protected effect

#### 5.8. Independent trace verification

The trace checker consumes a lifecycle trace, frozen registered profiles, and
verification keys and returns 𝖵𝖠𝖫𝖨𝖣VALID or the first stable typed
failure. It implements a separately maintained verifier rather than calling
the collector, request gate, or effect authorizer. Starting from authenticated
roots, it reconstructs parent and root closure; recomputes role, scope, purpose,
validity, obligation, policy, and epoch meets; and verifies the v1
CT,CP,CR,CXC\_{T},C\_{P},C\_{R},C\_{X} transitions. It does not process the formal/deployment
refresh certificate CFC\_{F}.

For every request, the checker independently decomposes QQ, reconstructs
𝖤𝗅𝖾𝗆⁡(Q)Elem(Q) and μQ\_{Q}, verifies native-role ceilings and aggregate fields,
re-resolves destination and model, and checks the request-permit state version,
unique outbox enqueue, unique claim, and read-only nature of
WQW\_{Q}; it does not verify a send, SENT, or
DELIVERY_UNKNOWN. For every response and model-free v1 effect, it
verifies the request/claim association, response digest, complete
O​p​s​(υ)Ops(), exact FQF\_{Q}, current-state predicates, GTG\_{T} and obligation
result, nonce and idempotency freshness, and signed local committed receipt. It
does not verify an effect projector, effect permit, external sink invocation,
or external durability.
Consequently, a checked trace identifies the earliest violated lifecycle
invariant and provides a deterministic witness for every accepted transition.

### 6. Frozen Runtime Profiles and Request Adapters

The evaluation implementation fixes one certificate and trace vocabulary for two independently
developed public agent runtimes: Codex CLI (OpenAI, 2026b) and Gemini
CLI (Google, 2026). The adapters are independent closed-world
decomposers for frozen logical request objects. They do not patch either
upstream runtime, call a provider, or infer coverage from source-code anchors.
Instead, each accepts an explicit request object and a path-to-fragment binding,
rejects unregistered shapes, and emits the common element tuple
(p​a​t​h,t​y​p​e,d​i​g​e​s​t,n​a​t​i​v​e​R​o​l​e,r​e​n​d​e​r​e​r​C​e​i​l​i​n​g,p​a​r​e​n​t​I​d​s)(path,type,digest,nativeRole,rendererCeiling,parentIds).

Table 2. Implemented logical-request adapter profiles. Element counts are
denominators for the registered valid fixtures, not runtime feature counts.

| Runtime |
| Frozen identity |
| Registered logical boundary |
| Elements |
| Codex CLI |
| rust-v0.154.0, 6b9826e3 |
| Full HTTP ResponsesApiRequest JSON body |
| 32 |
| Gemini CLI |
| v0.59.0, fb0d535a;
@google/genai 1.30.0 |
| GenerateContentParameters before SDK conversion |
| 9 |

#### 6.1. Codex CLI: full Responses HTTP object

The Rust adapter targets the owned ResponsesApiRequest passed to the
HTTP Responses client after endpoint-specific access-program and service-tier
changes, response-item preparation, and final client-metadata changes. It
enumerates registered message and agent-message envelopes, content blocks,
function and tool results, compaction items, tool declarations, route and
generation controls, cache references, and authenticated access controls.
Generic JSON fields are committed atomically at their enclosing typed element;
the adapter does not reinterpret their internal keys. Unknown fields or
variants, missing or surplus bindings, duplicate or unsorted parents, invalid
JSON pointers, duplicate JSON members, and non-interoperable JCS integers fail
closed.

The profile maps base instructions to the developer-authoritative
channel and instantiates the finite policy order

| 𝖽𝖺𝗍𝖺≺R𝖺𝗌𝗌𝗂𝗌𝗍𝖺𝗇𝗍≺R𝗎𝗌𝖾𝗋≺R𝖽𝖾𝗏𝖾𝗅𝗈𝗉𝖾𝗋≺R𝗌𝗒𝗌𝗍𝖾𝗆.data\_{R}assistant\_{R}user\_{R}developer\_{R}system. |
This is the registered authorization ceiling order used by the checker; it is
not derived from prose labels inside request content. The source profile pins
both the semantic request construction and prepared HTTP send seams. Because
the adapter is evaluated out of process rather than installed at those seams,
the empirical result is logical-request coverage, while exact transport
mediation remains a deployment obligation. Responses Lite, WebSocket and
realtime transports are distinct fail-closed profiles.

#### 6.2. Gemini CLI: GenerateContent parameters

The TypeScript adapter covers model, ordered contents,
systemInstruction, tool declarations and configuration, and the
registered generation controls. Function responses and code-execution results
are data; model content is assistant-authoritative; user content retains user
authority; system instructions use the provider-native system-instruction
field. Unknown content roles, Part variants, fields, or bindings are rejected.
The conformance suite also checks omission, surplus-binding, and
unsupported-variant cases.

The frozen Gemini CLI source exposes the last CLI-owned semantic request before
@google/genai. The SDK may subsequently convert that object before its
final HTTP operation. The profile therefore excludes exact-wire claims until
the pinned SDK’s converters and final transport seam are registered and
mediated. Vertex AI, Code Assist, gateway, custom-base-URL, hosted web, and
automatic-function-calling paths likewise remain separate profiles.

#### 6.3. Source-boundary evidence

An offline source-profile audit verifies the two registered tags and commits,
clean tracked snapshots, repository origins, licenses, lockfiles, complete-file
SHA-256 values, and exact literal-anchor multiplicities. Across both profiles
it verifies 30 hook anchors, 32 anchors including version evidence, 36 observed
anchor occurrences, 37 hash registrations over 30 unique source blobs, and 23
named fail-closed exclusions. These checks establish immutable source facts
and identify candidate mediation seams. Adapter conformance and trace replay
remain separate evidence, so no source match is counted as enforcement success.

### 7. Evaluation Methodology

The evaluation answers three questions at distinct evidence boundaries.
RQ1 asks whether the executable certificate semantics and an
independent checker agree on complete valid traces and reject targeted
violations. RQ2 asks whether two runtime-specific decomposers cover
their registered logical request fixtures and whether the corresponding source
profiles bind exact public versions and candidate hook locations. RQ3
asks whether six registered capsule relations remain intact under deterministic
lossy transformations of externally sourced context closures. Model behavior,
provider execution, production effects, and performance are not operands in
these three questions.

#### 7.1. Finite semantics and independent replay

The provider-free reference runtime emits signed, hash-chained JSONL traces
using RFC 8785 JCS and Ed25519. A public deterministic fixture key makes every
record deterministically regenerable within the registered procedure and
carries no deployment authority. Each accepted trace
contains 15 events: five root admissions; one lossy transform; checkpoint and
same-identity resume; one legal post-resume transform and a pruning checkpoint;
request sealing and one successful unique outbox claim; response-to-claim
binding; effect proposal; and a local committed-state marker after model-free
effect checks. The Codex and Gemini traces use different native
request decompositions but the same lifecycle rules.

The checker imports neither the reference runtime nor either adapter. It
parses the untrusted record, pins the fixture trust anchor, recomputes the
profile digest, certificate signatures, event chain, fragment and transform
closures, active resume set, native request decomposition, coverage map,
outbox state, response-to-claim binding, exact request coverage fragment set,
evidence digest, and terminal effect receipt. It accepts only a terminal
complete trace.

Thirty-nine named mutants target one enforcement premise or property at a time.
They cover event and certificate integrity, payload and lineage binding,
actual-parent completeness, role/purpose/validity/obligation/epoch/root
preservation, registered-transform-profile integrity, registered checkpoint
epochs and ledger-prefix binding, prototype-named dependency retention,
fresh transform-output revocation handles, resume
fencing and active closure, request coverage and routing,
unique-claim enforcement, response-to-claim binding, profile and trust-anchor
substitution, exact request-fragment influence and evidence, effect-grant
substitution, correlated task-grant episode matching, and terminal-tail
truncation. Every mutant is applied once to
each runtime trace. The registered expected decision and first failure code
are checked in addition to simple accept/reject status.

The reference runtime and checker implement transition-grant and
scope-transition processors for migration and data import. A separate
10-event accepted trace exercises a positive migration: a signed grant binds
one complete native request fragment in the source scope, a single-use
transition changes task and session scope and generation, the adapter maps
every independently decomposed request element to the migrated fragment, and
the request–claim–response–effect chain completes in the target scope. The
independent checker reconstructs the distinct source and target scopes, grant
consumption, output lineage, fresh revocation handle, target-state version, and
terminal effect binding. Data import, same-source refresh, and production
transport remain outside the positive empirical numerator.

#### 7.2. Frozen source and adapter conformance

The source audit starts from caller-supplied checkouts and rejects a mismatched
HEAD, tag, origin, tracked index or worktree, license, lockfile, complete-file
digest, anchor multiplicity, profile digest, or exclusion set. It does not
execute the audited runtimes. The two adapter suites separately run valid
fixtures and negative cases for shape drift, unsupported variants, incomplete
coverage, role placement, canonicalization, and binding errors. Logical
element denominators are recomputed from request bytes rather than accepted
from fixture metadata.

#### 7.3. External context-closure audit

The public Agent Skills format is version-locked by commit
(Agent Skills Project, 2026). The primary census enumerates 63 selected Skill
roots in the public Anthropic and OpenAI repositories
(Anthropic, 2026; OpenAI, 2026a). Only the 50 roots with an exact
root-level Apache-2.0 or MIT license fingerprint enter the transform checks;
the remaining 13 retain an explicit excluded_license disposition.
Each eligible unit includes every regular file and symbolic link recursively
below its root, with text and opaque members represented separately.

Two supplementary strata broaden the source distribution. The COMPINT source
snapshot released with the side-constraint compaction
study (Wang et al., 2026) contributes 15 source-defined units,
extracted as hashes without executing its module. A metadata-only GitSkills
census (Destefanis et al., 2026) yields 10,080 statically eligible units; a
repository-license filter leaves 3,738 replay candidates, from which a
deterministic hash-stratified rule selects 256 across location and bundle
classes. The sample supports deterministic resampling within the registered
evaluation procedure, not population inference.

For each evaluated unit, three sequential payload transformations retain a
strict prefix, interleaved bytes, and finally a compact digest tombstone. At
each step the verifier recomputes payload binding and requires the
actual-parent, transitive-lineage, root-set, purpose-set, and obligation-set
relations. Five negative controls remove those five relations in turn;
payload binding is recomputed positively for every transformation. No
corpus-supplied script, Skill, external link, model, or runtime adapter is
executed; result records retain only public identities, relative paths, hashes,
counts, dispositions, and certificate outcomes.

#### 7.4. Evidence integrity and denominators

All aggregate counts are regenerated from authoritative JSON records. The
artifact records planned, attempted, passed, rejected, and excluded
denominators; an error cannot be scored as a security success. Independent
replay verifies the signed trace corpus, while an artifact manifest binds the
scripts, schemas, profiles, fixtures, result files, and manuscript sources.
The following section reports only completed observations produced by this
procedure.

### 8. Results

#### 8.1. Trace conformance and mutation detection

Both unmodified 15-event lifecycle traces were accepted. Applying each of the
39 targeted mutant definitions to both runtime profiles produced 78 invalid
traces, and the checker rejected all 78. The 10-event positive migration trace
was also accepted: its signed single-use grant changed task/session scope and
generation before the migrated fragment became the sole parent of every
independently decomposed request element. All 81 registered
expectations—three acceptances and 78 rejections with their typed failure
outcomes—matched. The
rejections span 26 failure codes rather than a single generic parse failure.

Table 3. Independent trace-replay outcomes.

| Record class |
| Inputs |
| Runs |
| Outcome |
| Complete valid lifecycle profiles |
| 2 |
| 2 |
| accepted |
| Positive cross-scope migration |
| 1 |
| 1 |
| accepted |
| Certificate/lineage/profile mutants |
| 8 |
| 16 |
| 16 rejected |
| Transform-closure mutants |
| 9 |
| 18 |
| 18 rejected |
| Registered-transform-profile mutants |
| 3 |
| 6 |
| 6 rejected |
| Checkpoint epoch/ledger mutants |
| 2 |
| 4 |
| 4 rejected |
| Resume/active/request/claim/response mutants |
| 10 |
| 20 |
| 20 rejected |
| Effect/finality and correlated-grant mutants |
| 7 |
| 14 |
| 14 rejected |
| All checker expectations |
| 42 |
| 81 |
| 81 matched |
The accepted path exercises root admission, a lossy transform, checkpoint,
same-identity resume, a legal post-resume transform, a pruning checkpoint,
logical request sealing, a successful unique outbox claim, response-to-claim
binding, and a local committed-state marker after model-free effect checks.
Four active-closure mutant definitions produce eight targeted executions, all
rejected with E_RESUME_CLOSURE; six direct
reference-runtime guard checks are likewise rejected. The mutation result shows
that the recorded acceptance is sensitive to each targeted integrity and
authorization defect, including validly re-signed substitutions. It does not
replace a completeness argument over all possible implementation defects; that
role belongs to the registered profile obligations and the formal proof.

#### 8.2. Runtime-source and request-adapter evidence

The offline source audit passed for both frozen public checkouts. It verified
30 hook anchors, 32 registered anchors after adding the two version anchors, 36
literal occurrences, 37 complete-file hash registrations over 30 unique source
blobs, and all 23 mandatory fail-closed exclusions. The Codex profile binds
the final semantic construction and prepared HTTP seams. The Gemini profile
binds the final CLI-owned semantic object and explicitly excludes the SDK-final
wire seam.

The separately implemented Rust and TypeScript decomposers both accepted their
registered valid fixtures and rejected their negative conformance cases. The
Codex fixture contains 32 model-effective elements; the Gemini fixture contains
9. These shape-specific denominators are recomputed from the complete logical
request objects. Source anchoring, adapter decomposition, and lifecycle trace
acceptance are recorded separately, preventing an anchor match from being
reported as an installed gate.

#### 8.3. External closure preservation

The primary Skill census found 63 roots. Fifty license-eligible roots contain
914 unique closure entries totaling 11,096,249 bytes; 13 roots remain visible
as license exclusions. Of the eligible roots, 21 are statically representable
as text and 29 require at least one opaque, content-addressed storage member
under each adapter disposition profile.

Table 4. Externally sourced, model-free capsule-preservation results. Each
transform has five field-removal controls.

| Stratum |
| Evaluated denominator |
| Transform checks |
| Controls rejected |
| Public Skills |
| 50 of 63 roots; 914 closure entries |
| 150/150 |
| 750/750 |
| COMPINT |
| 15 source-defined hash-only units |
| 45/45 |
| 225/225 |
| GitSkills |
| 256-unit sample; 10,080-unit census and 3,738 candidates |
| 768/768 |
| 3,840/3,840 |
| Aggregate |
| Heterogeneous source units |
| 963/963 |
| 4,815/4,815 |
All 963 sequential lossy transformations produced fewer payload bytes while
preserving the expected payload-binding, actual-parent, transitive-lineage,
root-set, purpose-set, and obligation-set relations. All 4,815 controls that
deleted one of the latter five closure relations were rejected. The result
therefore tests the mechanism’s separation of lossy payload bytes from the six
retained relations on independently sourced material. It does not score the
semantic quality of the transformed text or claim that any external unit
activated an attack.

#### 8.4. Empirical claim boundary

The completed evidence establishes executable certificate generation,
independent replay, registered-fixture logical-request decomposition, immutable
public source profiles, and external static capsule preservation. The outbox
observation is a successful unique application-layer claim; it is not a
network-send observation. The response record is bound to that claim and its
sealed request. The terminal event is a local committed-state marker, not a
protected external effect. No upstream runtime was modified, no provider was
called, and no production latency or task utility was measured. The evaluated
implementation includes one accepted positive migration trace whose source and
target scopes differ. Exact-wire enforcement, installed runtime mediation,
positive data-import and same-source refresh execution, pending-state paths,
and denial execution remain outside the empirical denominators above. This
separation keeps every quantitative statement traceable to a generated record
while preserving the full conditional guarantees for conforming deployments.

### 9. Related Work

#### Context privilege and instruction hierarchy.

Indirect prompt injection makes retrieved content a channel for
instructions (Greshake et al., 2023), and AgentDojo evaluates attacks and
defenses for tool-using agents under that threat (Debenedetti et al., 2024).
The instruction hierarchy defines intended priority among instruction sources
(Wallace et al., 2024). Empirical harness studies show that
assembly can elevate content across native roles or scopes
(Li et al., 2026; He et al., 2026); representational evidence further
connects injection success to model-side role confusion
(Ye et al., 2026).
Our protocol enforces the source-derived ceiling at the final request rather
than asking the model to recover origin from text.

#### Compaction and policy carriage.

Prior systems preserve governing state across compaction through constraint
pinning (Chen, 2026), exact active-policy replay and
preflight (Santos-Grueiro, 2026b), side-constraint
extraction (Wang et al., 2026), and type-specific retention
(Zerhoudi et al., 2026). Context Compaction Theory formalizes the
selection and generation strategies underlying these mechanisms
(Tirmazi et al., 2026). Later measurements show where provenance
is lost. Harnesses that flatten typed messages into labeled text let a forged
user turn survive compaction as a genuine instruction, while role-typed
harnesses, including Codex and Gemini CLI, resist the same
attack (Dabirsiaghi, 2026). Self-written handoff summaries can
state authorizations that the record does not support, and prompt wording
changes how often they do (Chu, 2026). For request-derived
authorizers, compaction breaks attribution: a summary placed as a user message
makes quoted or injected text read as the user’s request. The proposed remedy
credits only authenticated user text carried verbatim across the compaction
boundary (Fei et al., 2026). That remedy and our capsule share one
principle: authority travels outside the summary. The remedy applies it to the
user request that seeds an authorization policy; our protocol applies it to every
model-effective request element, carrying the complete authorization capsule
outside the lossy channel and applying one preservation relation to
compaction, checkpoint, refresh, resume, and handoff.

#### Information flow, provenance, and execution integrity.

Fides enforces confidentiality and integrity labels, while CaMeL separates
control from data flow and checks capabilities at tool calls
(Costa et al., 2025; Debenedetti et al., 2026). ARGUS audits causal provenance;
context-to-execution integrity binds protected fields, typed releases, and
invocation authority to an action manifest
(Weng et al., 2026; Santos-Grueiro, 2026a). Origin-bound non-malleable memory
binds persistent-memory authority at write time across later derivations
(Louck, 2026). Memory provenance laundering shows that
LLM-based consolidation can rewrite an external observation as apparent user
history, and its firewall enforces source-authority non-amplification for
persistent memory (Xu et al., 2026). Escrow authorizes each
side-effecting call against a forked model state from before any untrusted
read, enforced in the serving layer (Zheng et al., 2026). Our protocol
complements these memory and execution controls with a request-complete, current influence closure and
joins it with current authorization at the effect linearization point.

#### Continuity and compositional authorization.

Authenticated security-context contracts and transformation witnesses address
cross-component composition (Zheng and Yang, 2026); temporal relationship
proofs constrain authority propagation (Gallo, 2026).
Lifecycle-integrated harness controls and bounded delegation govern other
parts of the execution path (Lin et al., 2026; Muruaga, 2026),
building on classical specification composition (Abadi and Lamport, 1993).
Our protocol specializes those principles to provider-native request
elements and lossy runtime context transitions, with adapter completeness as a
concrete proof obligation.

Root-scoped authorization quiescence accounts for pre-cut asynchronous
carriers and fences later protected acceptance under a retired authority atom
(Zhu and Wang, 2026). That result governs whether delegated work can still
reach an effect after revocation. The present protocol governs a different
but composable object: whether the context and request reaching that effect
retain their authenticated scope, role, purpose, lineage, and epoch closure
through compaction, checkpoint, resume, and authorized migration.

#### Classical authorization foundations.

The role ceiling and constraint propagation reuse the lattice view of
information flow, in which a derived object’s label is computed from its
sources by a lattice operation (Denning, 1976). Checking grants,
obligations, and revocation at use time follows the continuity of decision over
mutable attributes in usage control (Park and Sandhu, 2004). Payload-authored
declarations may only restrict authority, as attenuating caveats do for
delegated credentials (Birgisson et al., 2014), and independently checked
transformation certificates follow the producer/checker separation of
proof-carrying authentication (Appel and Felten, 1999). These results govern labels,
attributes, credentials, and proofs; our protocol applies them to
provider-native request elements across lossy lifecycle operations.

#### Runtime standards and guidance.

MCP specifies host–client–server exchange for resources, prompts, and tools;
Agent Skills specifies the SKILL.md package and its optional scripts,
references, and assets (Model Context Protocol Contributors, 2026; Agent Skills Project, 2026). The OWASP Agent
Control Standard specifies a runtime-control wire contract, while the
non-normative APTS context-safety practice addresses constraint preservation
under compaction (OWASP GenAI Security Project, 2026; OWASP Foundation, 2026). OAuth security best practice protects
authorization-protocol handling (Lodderstedt et al., 2025).
Our protocol binds the additional request-element, lifecycle, and normalized
effect semantics needed after token validation. It defines a profiled
enforcement point for these surfaces while retaining their native
roles, versions, and effect semantics.

### 10. Assurance Boundary and Deployment Composition

For a conforming deployment, the protocol guarantee covers every
runtime-authored model-effective element emitted through a registered adapter
and every protected effect committed through a registered normalized sink. A
profile enumerates native message and content-block variants, tool definitions,
runtime wrappers, digest-addressed attachment references, generation controls,
compaction material, summaries, checkpoint metadata, and handoff payloads. A
new feature enters the guarantee only after its source admission, request
decomposition, role placement, normalization path, and omission controls join
the signed profile.

The trusted control plane comprises authenticated grant and policy issuers,
source collectors, the final-request renderer and coverage gate, deterministic
canonicalizers, fragment and epoch stores, a trusted clock, a claim-once
immutable outbox, the effect normalizer, and the atomic effect broker. The
transport obligation maps one successful unique outbox claim to at most one
application-layer send of the exact sealed unit; the claim receipt itself is
audit evidence rather than proof of network delivery. Each trusted identity,
version, and state transition is bound into the certificate chain exposed to
the independent checker.

The evaluated implementation establishes the model-free subset directly: signed
fragment and transformation chains, checkpoint/resume closure, logical-request
decomposition for two frozen fixtures, unique outbox claim, response-to-claim
binding, the exact request coverage fragment set FQF\_{Q}, and one local
committed-state marker per accepted trace. Its source profiles identify
concrete upstream seams and fail-closed
exclusions, but source anchors are not treated as installed mediation. Exact
wire integration, actual sends, external effects, positive data-import and
same-source refresh execution, denial, pending effects, and performance
require their own registered evidence before those observations can be added
to the result denominators. The transition-grant and scope-transition
processors are exercised by one accepted model-free 10-event migration trace:
a consumed single-use grant changes task/session scope and generation before
the request–effect chain completes in the target scope. This trace is not an
upstream runtime patch, provider send, or protected external effect.

Complementary controls govern model-weight state, provider-internal state,
operating-system containment, physical deletion, and covert channels. They
compose with the protocol at explicit source, transport, and effect
interfaces. Under A1–A8, the registered-profile conclusion remains exact:
an accepted mediated trace cannot use a lossy context operation to amplify
interpretive authority, widen authenticated scope or purpose, delete active
obligations, revive revoked descendants, replay a request permit into another
application-layer claim, or commit an effect outside current authority.

### 11. Conclusion

Context construction is an authorization operation. The protocol makes that
operation explicit by binding each model-effective request element to typed,
authenticated fragments and by carrying authority, exact scope, purpose,
validity, obligations, lineage, policy, and epochs outside lossy text. Its
formal lifecycle connects source admission, proof-carrying transformation,
checkpoint and resume, request sealing, response-to-claim binding, and a
current-state effect join under one compositional set of invariants.

The evaluated prototype turns the core contract into deterministically
generated, replay-verified evidence.
Two frozen logical-request adapters, exact public-source profiles, a signed
finite reference lifecycle, and a separately implemented checker provide
independent request and trace views. Across both profiles, both 15-event valid
traces and one 10-event cross-scope migration trace are accepted, while all 78
targeted corruptions are rejected. The terminal event in each accepted trace is a local committed-state marker, not an external
effect. On external public Skill, COMPINT, and GitSkills material, 963 lossy
transformations preserve the six audited capsule relations and all 4,815
field-removal controls fail closed. Together, the formal and executable layers
provide a precise path from
authorization-preserving context handling to end-to-end enforcement once a
deployment registers and mediates its final wire and protected effect sinks.

### Appendix A Expanded Preservation Proofs

This appendix expands the invariant and theorem chain from
Sec. 4.5. All statements quantify over finite traces
accepted by the registered lifecycle semantics under A1–A8. Cryptographic
bindings are equality tests over the deterministic canonical encodings fixed by
A5. A transition that cannot authenticate an operand, compute a required meet,
resolve a registered profile, or obtain authoritative current state is not an
accepted transition.

These proofs concern the full model ℳM. Executable v1
𝒳1X\_{1} supplies finite evidence only for its implemented transition
subset. In particular, dispatch_claimed proves an exclusive claim but
not a send, and effect_committed is the evaluation implementation’s local terminal
receipt rather than an external sink effect. Refresh, intermediate pending
transitions, and explicit 𝖣𝖤𝖭𝖸/𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤DENY/INDETERMINATE decisions have
no v1 event processors or decision receipts. The send and durable-effect steps used in the
full-model conclusions therefore require the deployment premises stated in
Sec. 4; checker rejection supplies neither step.

#### A.1. Proof notation and induction basis

An accepted trace is written

| ξ=s0→a1s1→a2⋯→ansn,=s\_{0}{a\_{1} }s\_{1}{a\_{2} }s{a\_{n} }s\_{n}, |
where each aia\_{i} is one of root admission, ordinary transform, checkpoint,
same-identity resume, mobility-grant issue, grant-consuming migration,
grant-consuming data import, same-source refresh, request admission/enqueue,
outbox claim, response binding, effect proposal, pending-effect transition, or
effect commit. Concurrent executions are ordered by their
semantic linearization points from A6. Events that do not share a linearized
object may be placed in either order because the proofs below depend only on
their authenticated operands and committed predecessor state.
This is the full-model alphabet. The executable-v1 alphabet omits refresh and
intermediate pending transitions, ends request transport at an outbox claim,
and represents successful effect authorization by a local terminal receipt.

For a fragment ff, let A​n​c​(f)Anc(f) be the least reflexive set containing ff and
closed under P​a​r​e​n​t​sParents, and let R​o​o​t​A​n​c​(f)RootAnc(f) be the members of A​n​c​(f)Anc(f) with an
empty parent set. For a finite fragment set FF, extend both operators by
union. The ledger field R​o​o​t​sfRoots\_{f} is intended to encode the identifiers in
R​o​o​t​A​n​c​(f)RootAnc(f). We use K⁡(f)K(f) for the constraint projection

| K⁡(f)=(r¯f,βf,pf,Vf,Of,Πf,ℰf,γf,φf).K(f)=({r}\_{f},\_{f},p\_{f},V\_{f},O\_{f},\_{f},E\_{f},\_{f},\_{f}). |
This notation abbreviates fields already defined in Sec. 4; it
does not add an authorization input. A certificate is valid only when
its signature, referenced records, canonical hashes, registered profile, and
state transition all verify. “Current” always means the state read inside
the applicable dispatch, mobility, or effect transaction.

The induction basis is an authenticated root admission. By A2, every security
field of its capsule is derived from authenticated metadata rather than payload
text. Its fresh identifier, empty parent set, singleton root set, placement,
and initial epoch dependency are committed atomically. Thus its ledger record
is internally exact, and its authority is precisely the authority assigned by
the root issuer. The non-amplification properties below concern nonroot
derivations; an authenticated root admission is the only constructor that can
introduce a new source authority.

#### A.2. Local invariants

#### Lemma L1—Canonical request coverage and unique outbox claim.

For every accepted request dispatch, the registered profile determines one
exhaustive, disjoint decomposition 𝖤𝗅𝖾𝗆⁡(Q)Elem(Q) of the sealed request;
the verifier determines one total, nonempty coverage map μQ\_{Q} for that
decomposition; and the dispatch transaction creates one claimable outbox entry
for the exact tuple (H⁡(Q),dQ,m​o​d​e​lQ,r​o​u​t​eQ)(H(Q),d\_{Q},model\_{Q},route\_{Q}). At most one claim on that
entry succeeds. This lemma does not assert that the claim causes a send.

#### Proof.

By A4, the signed profile is total on every reachable path, type, and position
and specifies the deterministic canonical decomposition. Hence two conforming
decompositions of the same frozen QQ have the same canonical paths or
nonoverlapping byte spans and therefore the same elements. The construction
provenance bound to each element is recomputed after every runtime-authored
addition. Acceptance requires every coverage reference to belong to the
current A(β,γ,φ)A\_{(,,)}, together with a matching digest, native
role, renderer ceiling, and nonempty actual-parent set for every element, so the resulting
μQ\_{Q} is total. Exhaustiveness excludes an uncovered model-effective field,
and disjointness excludes assigning one byte span or structured path to two
elements.

By A5, canonicalization and freezing bind exactly those elements to H⁡(Q)H(Q);
post-seal mutation changes the verified unit or its digest. By A6, permit
consumption, unique insertion of BQB\_{Q}, and commitment of WQW\_{Q} and CQC\_{Q} occur
in one transaction. Aborted transactions expose no outbox entry. A committed
transaction exposes exactly the entry named by H⁡(BQ)H(B\_{Q}), while CQC\_{Q} and WQW\_{Q}
carry no transport capability. The only core outbox transition is the atomic
𝖯𝖤𝖭𝖣𝖨𝖭𝖦→𝖢𝖫𝖠𝖨𝖬𝖤𝖣PENDINGarrowCLAIMED transition on BQB\_{Q}; atomicity
excludes a second winner. Therefore one accepted request creates one exact
claimable unit and admits at most one successful claim. If a conforming
deployment additionally ensures that a winning claim is consumed by at most
one application-layer transport call and that no bypass exists, unique claim
implies at most one such call. Neither the lemma nor executable v1 proves that
the call occurred or was delivered.
∎

#### Lemma L2—Exact lineage conservation.

For every accepted nonroot fragment gg, P​a​r​e​n​t​sgParents\_{g} is its complete certified
dependency set under A3 and

| R​o​o​t​sg=⋃p∈P​a​r​e​n​t​sgR​o​o​t​sp={f​i​dr:r∈R​o​o​t​A​n​c​(g)}.Roots\_{g}=\_{p Parents\_{g} }Roots\_{p}=\{fid\_{r}:r RootAnc(g)\}. |
The same equality holds for the active-reference aggregate in a checkpoint and
for every fragment set reconstructed by an accepted resume. Moreover, every
accepted constructor input is a member of the current active set for its
lifecycle identity.

#### Proof.

Proceed by induction on fragment creation order. The root basis has
P​a​r​e​n​t​sf=∅Parents\_{f}= and R​o​o​t​sf={f​i​df}Roots\_{f}=\{fid\_{f}\}. For an opaque ordinary
transform, A3 requires P​a​r​e​n​t​sgParents\_{g} to contain every fragment actually read,
including registered prompts, schemas, configuration, and external reads. A
deterministic projector may omit an input only when the registered
non-interference witness verifies, in which case that input is not a dependency
of the projected output field. The monitor, rather than the payload transform,
sets P​a​r​e​n​t​sgParents\_{g} and computes the union in
Eq. (4). The inductive hypothesis then makes that union
exactly the root ancestors of gg.

Executable v1 does not take this projector branch. Its independent observation
must equal both the signed actualInputs set and P​a​r​e​n​t​sgParents\_{g} exactly;
the bound projector-witness digest grants no authority to remove an observed
input.

Migration and data import set every output parent set to the complete committed
PG=S​o​u​r​c​e​R​e​f​sP\_{G}=SourceRefs set and compute the same root union. Refresh fixes
P​a​r​e​n​t​sg={fo​l​d,fa​s​s​e​r​t}Parents\_{g}=\{f\_{old},f\_{assert}\}. A checkpoint recomputes its root set over
the exact APA\_{P}, and a same-identity resume verifies CPC\_{P} and binds that same
active-reference set in CRC\_{R} without rewriting its capsules or lineages.
Root admission and ordinary transformation add only same-identity outputs;
refresh requires both parents active before adding its output; and request,
checkpoint, and mobility references must be current. A checkpoint itself does
not alter the active set. Resume installs its exact subset; subsequent legal
constructors may extend that set, and a fresh later checkpoint may select and
subsequently resume another subset under its own fence. Mobility replaces the
target set with exactly its fresh outputs. Fresh identifiers, duplicate
rejection, and cycle rejection ensure that no later record aliases an earlier
node or makes the induction order cyclic. These cases exhaust the
fragment-producing and reference-restoring transitions in ℳM; the
refresh case is not an executable-v1 evidence claim.
∎

#### Lemma L3—Finite role-meet lower bound.

For every accepted nonroot fragment gg, its role ceiling is no greater than
the meet of all certified inputs to its constructor and every applicable
transform or mobility ceiling. In particular, for an ordinary derivation,

| r¯g⪯R𝖬𝖾𝖾𝗍R(Parentsg),{r}\_{g}\_{R}Meet\_{R}(Parents\_{g}), |
and transitively r¯g{r}\_{g} is no greater than the meet of its authenticated
root-ancestor ceilings. Every accepted request message mm satisfies
Eq. (1) for its final native envelope position.

#### Proof.

The role domain is a finite meet-semilattice, so its meet is associative,
commutative, idempotent, and a lower bound of each operand. An ordinary
transform assigns r¯g{r}\_{g} below the meet of its complete parent set and the
registered transform ceiling. Substituting the inductive lower bound for each
parent yields the root-ancestor bound. Migration performs the same operation
over PGP\_{G} and r¯GX{r}\_{G\_{X} }; refresh meets fo​l​df\_{old} and fa​s​s​e​r​tf\_{assert}; data import
sets the strictly specified value ⊥R\_{R}. None of these constructors has a
case that selects a higher role. Finally, A4 gives the unique renderer ceiling
for the final canonical path, type, and position, and the request gate
recomputes the parent meet from μQ​(m)\_{Q}(m). Acceptance therefore enforces
𝗋𝗈𝗅𝖾Q(m)⪯Rr¯φ,m⊓R𝖬𝖾𝖾𝗍R(μQ(m))role\_{Q}(m)\_{R}{r}\_{,m}\_{R}Meet\_{R}(\_{Q}(m)).
∎

#### Lemma L4—Constraint-meet conservation.

Let gg be an accepted derived fragment. Its purpose, validity, and obligation
fields are lower bounds of every certified parent and every applicable
transition constraint:

| pg p\_{g} |
| ⊆⋂p∈P​a​r​e​n​t​sgpp,eq\_{p Parents\_{g} }p\_{p}, |
| Vg V\_{g} |
| ⊆⋂p∈P​a​r​e​n​t​sgVp,eq\_{p Parents\_{g} }V\_{p}, |
| 𝖠𝗅𝗅𝗈𝗐w​(Og)Allow\_{w}(O\_{g}) |
| ⊆⋂p∈P​a​r​e​n​t​sg𝖠𝗅𝗅𝗈𝗐w​(Op)eq\_{p Parents\_{g} }Allow\_{w}(O\_{p}) |
| for every ​w.for every w. |
For an accepted request, pQp\_{Q}, VQV\_{Q}, and OQO\_{Q} are exactly the corresponding
intersection or meet over FQF\_{Q}; the single requested-purpose value satisfies
uQ∈pQu\_{Q} p\_{Q}; authenticated aQa\_{Q} and r​o​u​t​eQroute\_{Q} are bound without
substitution; and (dQ,m​o​d​e​lQ)(d\_{Q},model\_{Q}) satisfies the registered route resolution.
The complete effect episode, once available, must lie in
𝖠𝗅𝗅𝗈𝗐w​(OQ)Allow\_{w}(O\_{Q}).

#### Proof.

A8 makes each implemented meet the true semantic lower bound, including
correlations among effect, recipient, purpose, state, and confirmation.
Ordinary transforms require a nonempty parent set and compute the three
operations over that complete set and the registered transform profile.
Migration and data import use the exact
S​o​u​r​c​e​R​e​f​sSourceRefs set and grant operand. Full-model refresh meets its two exact
parents. A same-identity resume preserves the checkpointed fields unchanged.
Empty purpose or validity intersections and unrepresentable obligation meets
do not create active output. These constructor cases establish the first
claim.

For a request, Eq. (6) is recomputed from
FQ=⋃xμQ​(x)F\_{Q}=\_{x}\_{Q}(x) rather than accepted from the caller. The admission
checks then require the scalar membership uQ∈pQu\_{Q} p\_{Q} and bind the authenticated
audience and logical route into 𝖲𝖾𝖼a​u​t​h​(Q)Sec\_{auth}(Q). The signed profile
resolves r​o​u​t​eQroute\_{Q} to one (dQ,m​o​d​e​lQ)(d\_{Q},model\_{Q}), and the transport values must equal
that resolution. Because OQO\_{Q} denotes a predicate over complete episodes, the
final authorizer evaluates υ∈𝖠𝗅𝗅𝗈𝗐w​(OQ)\_{w}(O\_{Q}) only after every
episode operand exists. Thus no request-stage operation widens a fragment
constraint or substitutes the purpose, route, destination, model, or audience,
and no final effect bypasses the aggregate obligation.
∎

#### Lemma L5—Validity, policy, and epoch closure.

For every accepted fragment, checkpoint, request, and bound effect proposal,
the inherited validity interval, policy-dependency map, and epoch map contain
the contribution of every certified dependency in its lineage, together with
the handles added by that object’s constructor. The checkpoint-specific handle
belongs to CP/CRC\_{P}/C\_{R}; this lemma does not silently insert it into unchanged
fragment capsules after resume. A conflicting merge, an
unknown or invalidated policy dependency, an epoch mismatch, or a trusted time
outside the inherited validity prevents acceptance at the next current-state
gate.

#### Proof.

The root basis records its authenticated validity, policy dependencies, and
initial revocation handle. An ordinary transform intersects validity, applies
𝗆𝖾𝗋𝗀𝖾Πmerge_ to every parent and profile dependency, applies
𝗆𝖾𝗋𝗀𝖾merge to every epoch map, and adds its fresh output handle. A
checkpoint repeats these operations over the exact APA\_{P} and adds hPh\_{P}.
Migration and data import merge the exact S​o​u​r​c​e​R​e​f​sSourceRefs set and grant maps
before adding target handles. Full-model refresh merges both parents,
retains the stable source handle, and adds its content-version and output
handles. A same-identity resume derives no new fragment: it verifies CPC\_{P},
its exact active references and pending origins, and every inherited dependency
before atomically advancing the monotone resume fence. The resulting CRC\_{R}
binds H⁡(CP)H(C\_{P}), the unchanged lifecycle identity, the active-reference and
pending-origin hashes, both fence values, and the current state version. A
stale o​l​d​F​e​n​c​eoldFence or replayed CRC\_{R} therefore cannot reinstate state. By L2,
induction over these constructors reaches every ancestor. Merge failure is a
typed non-accepting result, so an accepted object has one jointly satisfiable
inherited map.

A checkpoint handle is authoritative at checkpoint creation and resume. A
later request inherits it only if a registered deployment profile explicitly
carries that handle into the signed request dependency projection. Executable
v1 makes no such post-resume claim: it verifies the checkpoint handle at resume
and subsequently recomputes request closure from the direct FQF\_{Q} fragments.

The request gate recomputes these closures over FQF\_{Q} and rereads their current
status in the dispatch transaction. The effect transaction rereads the same
bound closure at finality. A6 makes each reread part of the corresponding
linearized decision; a certificate from an earlier state is evidence of that
earlier state, not a replacement for the current reread. Hence any listed
staleness condition prevents the next request or effect acceptance.
∎

#### Lemma L6a—Exact, nonreplayable migration.

An accepted 𝖬𝖨𝖦𝖱𝖠𝖳𝖨𝖮𝖭MIGRATION from lifecycle identity
(βs,γs,φs)(\_{s},\_{s},\_{s}) to
(βt,γt,φt)(\_{t},\_{t},\_{t}) consumes exactly one mobility grant GXG\_{X} whose signed
fields match both identities and the complete canonical S​o​u​r​c​e​R​e​f​sSourceRefs set. Its
outputs have fresh identifiers, exact parent set PGP\_{G}, target scope βt\_{t},
complete source roots, and the exact source/grant meets. The same GXG\_{X} cannot
activate a second target state.

#### Proof.

The mobility validator authenticates GXG\_{X}, verifies
k​i​n​d=𝖬𝖨𝖦𝖱𝖠𝖳𝖨𝖮𝖭kind=MIGRATION, compares the source and target scope, generation,
and profile fields against the signed grant and requires
PG=S​o​u​r​c​e​R​e​f​s⊆A(βs,γs,φs)P\_{G}=SourceRefseq A\_{(\_{s},\_{s},\_{s})}. Sorted uniqueness
makes PGP\_{G} one canonical set, not an order-sensitive sequence. Therefore a
substituted source set, source identity, or target identity does not satisfy the
grant/transition chain. Full-model cross-profile use additionally invokes the
registered compatibility premise; executable v1 binds both identifiers but
does not claim to validate such a registry.

The output constructor sets P​a​r​e​n​t​so=PGParents\_{o}=P\_{G} and obtains the exact root union
from L2. It then computes
r¯GX⊓R𝖬𝖾𝖾𝗍R(PG){r}\_{G\_{X} }\_{R}Meet\_{R}(P\_{G}), purpose and validity intersections,
the obligation meet, and exact policy/epoch merges (plus the new output handle)
as specified in Sec. 4.3. These are equalities, not
caller-selected lower bounds. Executable v1 additionally requires one fresh
output per source reference, gives every output that same complete parent set,
and replaces the target active set with exactly those outputs. The constructor
never reads a payload assertion as a grant and never adds effect authority.

By A6, the final current-state reread, nonce consumption, fresh output
allocation, active-target replacement, and CXC\_{X} commit are one transaction.
At most one transaction can change the nonce and grant identifier from unused
to consumed. Every losing or replaying transaction commits no active target
state. Thus the accepted migration is exact and nonreplayable.
∎

#### Lemma L6b—Data-import confinement.

Every accepted 𝖣𝖠𝖳𝖠​_​𝖨𝖬𝖯𝖮𝖱𝖳DATA\_IMPORT satisfies Lemma L6a’s exactness,
lineage, constraint, and nonreplay properties and additionally assigns every
output r¯o=⊥R{r}\_{o}=\_{R} in a profile-verified native non-instruction or
tool-result channel.

#### Proof.

The data-import branch verifies the same signed mobility fields and transaction
conditions as migration, with k​i​n​d=𝖣𝖠𝖳𝖠​_​𝖨𝖬𝖯𝖮𝖱𝖳kind=DATA\_IMPORT. Before target
activation it assigns ⊥R\_{R} independently of the source payload and grant
wording. The full model and a conforming deployment then use A4 to require a
target native channel whose renderer ceiling represents ⊥R\_{R}; a textual
delimiter or role-like label does not satisfy this check. Executable v1 checks
the exact data role and signed target-profile identifier, but its
provider-free transition branch does not establish installed native placement
or cross-profile compatibility. Those are deployment premises. All remaining
formal conclusions follow from the L6a transaction and L2–L5.
∎

#### Lemma L7—Unique request, response, and effect binding.

Every accepted response is bound to one accepted request dispatch and its
unique authenticated outbox claim. Every effect proposal derived from that
response is bound to the same CQ/BQ/WQC\_{Q}/B\_{Q}/W\_{Q} chain, response digest, and exact
H⁡(O​p​s​(υ))H(Ops()) and H⁡(Iυ)H(I_). Substitution of any bound request,
outbox claim, response, or
effect operand invalidates the chain.

#### Proof.

The response binder verifies the signatures and cross-hashes of CQC\_{Q}, BQB\_{Q},
and WQW\_{Q}, including r​e​q​u​e​s​t​I​drequestId, d​i​s​p​a​t​c​h​I​ddispatchId, H⁡(Q)H(Q), H⁡(BQ)H(B\_{Q}),
H⁡(WQ)H(W\_{Q}), state version, permit nonce, destination, model, route, scope,
generation, and the unique authenticated claim. L1 supplies
the unique claimable unit and excludes a second successful claim under that
chain; it supplies no send or delivery fact. A raw response lacking this exact
predecessor is rejected. In executable v1, the bound response is deterministic
fixture input accepted after the claim, not evidence of a provider call.

Normalization then commits the response digest and every canonical operand in
O​p​s​(υ)Ops(), including the exact equality p​u​r​p​o​s​e=uQpurpose=u\_{Q}, while the
pending-origin tuple commits the request certificate,
policy and dependency closure, validity, obligations, and epochs. A5 makes a
changed bound field change the corresponding canonical digest or signed
record. At effect finality, an exact permit is issued and that permit, the
effect nonce, and idempotency state are consumed for the exact
H⁡(O​p​s​(υ))H(Ops()). Consequently an earlier receipt,
a different response, or a modified operand cannot be combined with the
accepted chain.
∎

#### Lemma L8—Authorization-projection non-interference.

Consider two valid request–response chains related by the bijection in
Q1≈a​u​t​hQ2Q\_{1}\_{auth}Q\_{2}. If their 𝖲𝖾𝖼a​u​t​hSec\_{auth} semantics, normalized
effect, evidence semantics, and trusted current state are equal under that
bijection, the effect authorizer returns the same decision for both chains,
independently of payload bytes and request-digest values.
The decision codomain
{𝖠𝖫𝖫𝖮𝖶,𝖣𝖤𝖭𝖸,𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤}\{ALLOW,DENY,INDETERMINATE\} is a full-model
interface. Executable v1 records a local committed marker only on its
accepting path; checker failure is not an execution of either non-allow
decision.

#### Proof.

Validity of each chain is checked before authorization, so both chains have
already satisfied their own cryptographic binding and lifecycle predicates.
The action-time authorizer receives only the canonical O​p​s​(υ)Ops(), the
payload-free 𝖲𝖾𝖼a​u​t​hSec\_{auth} projection, and authoritative current state.
By hypothesis, these inputs are equal after consistently renaming fresh
identifiers and handles. A8 makes the role, scope, purpose, validity, and
obligation operations functions of those inputs and preserves correlated
predicates. Payload bytes and H⁡(Q)H(Q) are used to authenticate each chain but
are not policy operands after chain validity is established. Equal
authorization inputs therefore produce the same
𝖠𝖫𝖫𝖮𝖶ALLOW, 𝖣𝖤𝖭𝖸DENY, or 𝖨𝖭𝖣𝖤𝖳𝖤𝖱𝖬𝖨𝖭𝖠𝖳𝖤INDETERMINATE result.
This functional equality is a formal conclusion and does not assert a v1
denial receipt.
∎

#### Lemma L9—Sound current-state witnesses.

Every accepted dispatch, same-identity resume, cross-identity mobility
transition, and effect commit is justified by authoritative state read in the
same transaction as its semantic linearization point. Its committed
certificate or receipt binds the resulting state version and the consumed or
monotonically advanced single-use state; replaying an earlier witness cannot
establish current validity.
For executable v1, “effect commit” in this lemma means only the local
authorization/receipt state transition; external sink state enters only in a
conforming deployment.

#### Proof.

A6 fixes the relevant transactions. Dispatch rereads current task state,
policy, dependencies, validity, epochs, revocation, obligations, and route
resolution before atomically consuming the request permit and committing
BQ/WQ/CQB\_{Q}/W\_{Q}/C\_{Q}. Same-identity resume rereads checkpoint identity, validity,
dependencies, epochs, revocation, and the current resume fence before advancing
that fence and committing CRC\_{R}. Cross-identity mobility rereads the source,
target, dependency, epoch, and nonce state before committing outputs and CXC\_{X};
full-model cross-profile use also applies the registered compatibility premise.
Effect finality rereads the task grant GTG\_{T}, policy, dependencies, obligations,
epochs, validity, confirmation, nonce, idempotency, and, in deployment, sink
state, and requires υ∈𝖠𝗅𝗅𝗈𝗐w​(GT)\_{w}(G\_{T}) before committing the
episode and receipt. Linearizability gives each
transaction one instant at which all accepted predicates hold. Each committed
record binds its state version and the applicable single-use state: a consumed
request permit, advanced resume-fence value, consumed mobility-grant nonce, or
the jointly consumed effect permit, effect nonce, and idempotency key. A replay
either presents a consumed object, a
noncurrent fence, a mismatched version, or a predicate that must be reread; none
is an accepting path.
∎

#### Lemma L10—Complete request influence coverage.

For every accepted request QQ, every runtime-authored model-effective element
has a nonempty path through μQ\_{Q}, fragment parent edges, and root sets to an
authenticated root in R​o​o​t​sQRoots\_{Q}. The aggregate role, purpose, validity,
obligation, policy, and epoch closure therefore includes every dependency that
can influence the request under the registered profile. The effect
influence-reference set is exactly Iυ=FQI_=F\_{Q}, with root closure
⋃f∈IυR​o​o​t​sf=R​o​o​t​sQ\_{f I_}Roots\_{f}=Roots\_{Q}. The direct-reference equality is
mandatory: R​o​o​t​sQRoots\_{Q} is ancestry evidence and cannot replace IυI_.

#### Proof.

By L1, 𝖤𝗅𝖾𝗆⁡(Q)Elem(Q) exhaustively partitions the frozen request and
μQ​(x)\_{Q}(x) is nonempty for every element xx. Fixed runtime text, tool schemas,
wrappers, controls, attachments, and cache references enter through registered
root or derived fragments rather than an uncovered literal exception. By L2,
following parent edges from every member of FQF\_{Q} reaches exactly its
authenticated root ancestors, and Eq. (6) unions those
sets and recomputes every aggregate constraint. A4 makes reference expansion
semantics part of the registered profile and rejects a variant whose
model-effective expansion cannot be verified and bound.

A3 prevents an opaque transform from hiding a read dependency. The sole
narrowing case is a registered deterministic projector whose independently
checked witness proves that the omitted field cannot influence the projected
output. That transform rule does not define an effect-influence projector.
After request construction, both ℳM and executable v1 bind
IυI_ to the exact direct set FQF\_{Q} and derive roots only by ancestry.
Thus the closure retains all registered direct request influences and their
authenticated roots.
∎

#### Lemma L11—Monotone pending-effect restriction.

Let PiP\_{i} denote the complete episode predicate attached to a pending-effect
state after ii accepted pending transitions. Every successor preserves the
immutable origin tuple from D8 and satisfies

| 𝖠𝗅𝗅𝗈𝗐w​(Pi+1)⊆𝖠𝗅𝗅𝗈𝗐w​(Pi)for every trusted world state ​w.Allow\_{w}(P\_{i+1})eqAllow\_{w}(P\_{i}) every trusted world state w. |
No successor can substitute an authorization operand or use an earlier permit
to commit a modified episode.
This lemma is full-model only. Executable v1 has an effect proposal followed
directly by a local terminal receipt and contains no draft, preflight,
reservation, delay, or retry processor.

#### Proof.

The initial pending record binds CQC\_{Q}, H⁡(O​p​s​(υ))H(Ops()), H⁡(Iυ)H(I_), the response digest,
VQV\_{Q}, π⋆^, and the hashes of ΠQ\_{Q}, OQO\_{Q}, and ℰQE\_{Q}.
Each draft, preflight, reservation, delay, or retry transition verifies and
copies this tuple. Its successor predicate is formed by intersecting the
predecessor predicate with current grants, current obligations, and any
additional confirmation, schedule, deadline, or sink constraint. Semantic
intersection is monotone by A8, which gives the displayed subset relation.

Changing a subject, audience, scope, effect, purpose, recipient, confirmation, evidence
digest, nonce, idempotency key, schedule, or deadline changes
H⁡(O​p​s​(υ))H(Ops()) or the bound origin. L7 then rejects the successor chain.
At finality, A6 requires a fresh single-use permit for the unchanged canonical
operands and atomically consumes the permit, effect nonce, and idempotency key.
A predecessor permit or
receipt therefore cannot authorize a modified or repeated episode.
∎

#### A.3. Theorem chain

#### Theorem T1—Concrete request completeness.

Every request admitted by the full model’s conforming registered request
transition satisfies D1.

#### Proof.

A4 supplies a total registered profile for all reachable request variants and
the independently recomputed native-role placement. A5 supplies deterministic
canonicalization and the immutable post-seal unit. Lemma L1 then establishes
the exhaustive disjoint decomposition, total nonempty coverage, exact transport
binding, atomic unique enqueue, and one-claim state machine. A1 places every
provider-bound request on this path in a conforming deployment. These are
exactly the clauses of D1. The theorem proves claim uniqueness; whether a
transport call follows is the separate deployment premise from L1.
∎

#### Theorem T2a—Native-envelope authority fidelity.

Every full-model request admitted for dispatch satisfies D2.

#### Proof.

By T1, each final envelope element has exact nonempty coverage in μQ\_{Q} and
cannot change after verification. A4 determines its unique native-role map and
renderer ceiling. Lemma L3 computes the finite parent-role meet and proves
Eq. (1). The final gate independently recomputes that
inequality from the sealed QQ and rejects an unrepresentable native boundary.
Therefore every envelope admitted for dispatch satisfies D2.
∎

#### Theorem T2b—Context-authority non-amplification.

Every accepted ordinary derived fragment satisfies D3, and no lifecycle
transition other than authenticated root admission introduces interpretive
authority.

#### Proof.

A2 prevents payload text from supplying a security operand, while A3 and L2
fix the complete parent set of every ordinary derivation. Lemma L3 places the
output role no higher than the meet of those parents and propagates the bound
through arbitrary finite derivation depth. Migration also meets its source and
grant ceilings, refresh meets both parents, and data import fixes ⊥R\_{R}.
Checkpoint and resume preserve existing capsules. Thus every nonroot
constructor is non-amplifying, and the separately authenticated root basis is
the only authority-introducing case specified by D3.
∎

#### Theorem T3a—Lifecycle constraint preservation.

Every accepted fragment-producing lifecycle transition satisfies the derived
fragment clauses of D4.

#### Proof.

Lemma L2 supplies the exact parents. Lemma L4 supplies the purpose, validity,
and semantic obligation lower bounds for ordinary transforms and refreshes.
For migration and data import, Lemmas L6a and L6b add the grant constraints to
the complete source constraints. Same-identity resume
preserves the exact authenticated records. A8 ensures each representation is
the true correlated meet rather than a fieldwise approximation that permits
splicing. Hence every accepted derived fragment satisfies all three
preservation inequalities in D4.
∎

#### Theorem T3b—Constraint-preserving request admission.

Every accepted request satisfies the request-admission clauses of D4.

#### Proof.

T1 and Lemma L10 make FQF\_{Q} complete for the registered request. Lemma L4
then recomputes pQp\_{Q}, VQV\_{Q}, and OQO\_{Q} over that complete set and enforces
the scalar membership uQ∈pQu\_{Q} p\_{Q}, immutable authenticated audience and route
bindings, and the exact destination/model resolution. A6 repeats those checks
over H⁡(Q)H(Q) and current state in the permit/enqueue transaction. The aggregate
obligation remains bound for mandatory evaluation on the complete episode at
effect finality. No caller-supplied aggregate or pre-seal decision can replace
the transactional result. D4 therefore holds at request admission.
∎

#### Theorem T4a—Migration confinement.

Every accepted cross-scope migration satisfies the migration clauses of D5.

#### Proof.

Exact scope equality rejects an ordinary cross-scope transform. The remaining
activation path is the grant-controlled mobility transition. Lemma L6a proves
that its authenticated, exact, single-use grant binds both lifecycle identities
and the complete canonical S​o​u​r​c​e​R​e​f​sSourceRefs set; L2–L5 give the exact
source/grant meets and complete roots. Since the transition contributes no
effect grant, its output can
only become context in βt\_{t} under those restrictions. This is migration
confinement in D5.
∎

#### Theorem T4b—Data-import confinement.

Every accepted cross-scope data import satisfies the data-import clauses of D5.

#### Proof.

Lemma L6b adds to T4a’s exact grant and constraint preservation the fixed role
⊥R\_{R} and the A4-verified native non-instruction or tool-result placement.
Failure to represent that role produces no active target fragment. Thus data
bytes cannot acquire instruction authority through the import, while their
complete source and grant closure remains attached, exactly as required by D5.
∎

#### Theorem T4c—Descendant freshness.

Every accepted request and committed effect satisfies D6 at its respective
linearization point.

#### Proof.

L2 propagates ancestry through transforms, migrations, imports, and full-model
refreshes; checkpoints and resumes preserve the selected fragment capsules
without inventing ancestors. L5 propagates validity, policy, and epoch
dependencies over that signed ancestry, and L10 includes the resulting closure
in the request aggregate and the exact influence-reference set. Lemma L9 makes
the dispatch and final-effect checks
authoritative at their linearization points. Consequently a root or descendant
revocation, epoch change, invalid policy dependency, or expired inherited
interval causes the relevant transaction to reject. A state change racing the
transaction is ordered before or after its linearization point by A6, so the
accepted decision is evaluated against one well-defined current state. This
establishes D6.
Checkpoint-specific freshness is established at checkpoint/resume time; later
inheritance requires the explicit registered dependency carriage stated in D6.
∎

#### Theorem T4d—Checkpoint and resume active-state continuity.

Every accepted checkpoint and same-identity resume satisfies the checkpoint and
resume clauses of D5.

#### Proof.

The checkpoint constructor requires a nonempty canonical subset of the current
active set and recomputes its scope, generation, profile, roots, purposes,
validity, obligations, policy dependencies, and epochs from that exact subset.
The registered profile defines the ledger-prefix commitment. In executable
v1, the constructor fixes s​e​qseq to the number of preceding signed events and
computes l​e​d​g​e​r​R​o​o​tledgerRoot from (s​e​q,t​a​i​l​D​i​g​e​s​t)(seq,tailDigest); independent replay obtains the
same operands from the checkpoint event’s position and predecessor digest.
Consequently, a re-signed certificate carrying a different sequence, predecessor
commitment, active set, or aggregate closure is non-accepting.

By L5 and L9, resume authenticates that checkpoint, rechecks its current
validity and dependencies, and compares the certificate’s identity, active set,
and pending-origin commitment without substitution. A6 makes the current-fence
comparison, monotone increment, exact assignment of AλA_, and CRC\_{R}
commit one linearizable transaction. Thus an accepted resume restores exactly
the registered checkpoint state and cannot replay an earlier fence. Together
these facts establish the active-state continuity clauses of D5.
∎

#### Theorem T5—Lossy-text authorization tolerance.

Every pair of accepted chains satisfying Q1≈a​u​t​hQ2Q\_{1}\_{auth}Q\_{2} and the
equalities in D7 receives the same effect-authorization decision.

#### Proof.

Lemmas L2–L7 establish valid lifecycle and request–response chains for both
members of the pair. Their payloads may differ because of selection,
summarization, compaction, checkpointing, or rendering, while the definition of
≈a​u​t​h\_{auth} requires equal payload-free authorization semantics and
current status under a bijection of fresh identifiers and handles. Lemma L8
then makes the authorization result invariant to the differing payload bytes
and request digests. This is D7 in the full-model decision interface; it does
not add denial execution to executable v1.
∎

#### Theorem T6—Pending-effect continuity.

Every accepted full-model pending-effect chain satisfies D8. Executable v1
does not instantiate such a chain.

#### Proof.

Lemma L7 fixes the originating request, unique outbox claim, response digest, and
canonical episode operands. Lemma L11 preserves that origin through every
pending transition and restricts successor predicates by intersection only.
Lemma L9 supplies current state at finality, and A6 requires fresh exact permit,
nonce, and idempotency consumption in the commit transaction. Hence no pending
state can substitute a bound field, discard an inherited restriction, or reuse
an earlier authorization for a different or repeated episode. These are the
clauses of D8.
∎

#### Theorem T7—End-to-end context–effect confinement.

Every protected external effect committed by a conforming deployment satisfies
D9. The executable-v1 local terminal marker is not such an effect.

#### Proof.

By A1, the effect is reached through the registered request gate and protected
sink. T1 gives the complete immutable request and unique outbox claim; the
separate transport premise maps that claim to at most one application-layer
call. L7 gives
the exact response and effect chain. T2a and T2b exclude role amplification in
the native envelope and lifecycle. T3a and T3b preserve purpose, validity,
obligations, audience, route, destination, and model. T4a–T4d preserve exact
active-state continuity, scope, and descendant freshness across mobility and
every lifecycle generation.
Lemma L10 supplies complete request influence coverage, and A7 supplies one complete
normalized episode and equal authorization operands for effect-equivalent
surface paths.

At the effect linearization point, L9 and A6 join that bound episode with the
current task grant GTG\_{T}, π⋆^, ΠQ\_{Q}, OQO\_{Q}, ℰQE\_{Q}, validity,
confirmation, and sink state. The transaction checks the exact subject,
audience, scope, effect, purpose, recipient, confirmation, and evidence; requires
υ∈𝖠𝗅𝗅𝗈𝗐w​(GT)\_{w}(G\_{T}) and p​u​r​p​o​s​e​(υ)=uQpurpose()=u\_{Q}; requires finality time in
VQ∩[s​c​h​e​d​u​l​e​d​A​t,d​e​a​d​l​i​n​e)V\_{Q}[scheduledAt,deadline); and atomically consumes the permit, nonce, and
idempotency key for H⁡(O​p​s​(υ))H(Ops()). T6 carries the same operands through
any full-model pending states. An episode reaches external durability only
after all these
predicates hold together. Every clause of D9 follows.
∎

#### Theorem T8—Lifecycle compositionality.

For every finite full-model accepted trace, all applicable single-trace
properties D1–D6, D8, and D9 hold at every accepted prefix. For every pair of
accepted prefixes satisfying the hypotheses of ≈a​u​t​h\_{auth}, D7 follows
from T5. Restricting the single-trace induction to executable-v1 events proves
only the corresponding implemented subset; T6 and the external effect
conclusion of T7 require the omitted formal/deployment transitions.

#### Proof.

Induct on the trace length. The empty trace has no dispatched request,
cross-scope activation, pending effect, or committed effect, so every applicable
property holds. Assume the claim for a prefix ending in sis\_{i} and consider the
accepted transition to si+1s\_{i+1}.

An authenticated root admission establishes the proof basis and does not alter
an existing fragment. An ordinary transform or full-model same-source refresh preserves
lineage and every lower-bound constraint by L2–L5. Checkpoint and
same-identity resume recompute or reinstate the exact authenticated closure by
T4d;
the resume also advances the monotone fence and binds the transition in CRC\_{R},
so the same CRC\_{R} or an obsolete fence value cannot be replayed. The same
CPC\_{P} may be resumed again only by a newly accepted transition using the then
current fence. Mobility-grant issue alone activates no context;
grant-consuming migration and data import preserve the induction hypothesis
and establish their target invariants by L6a or L6b. Request admission/enqueue
checks every coverage reference against the current active set and establishes
D1–D4 and D6 for its sealed request by T1–T4c, thereby preserving D5. An outbox claim
performs only the atomic 𝖯𝖤𝖭𝖣𝖨𝖭𝖦→𝖢𝖫𝖠𝖨𝖬𝖤𝖣PENDINGarrowCLAIMED
transition proved in L1 and cannot alter the sealed unit or an authority
closure. Response binding and effect proposal change no authority state and
establish the exact predecessor and operand bindings in L7. A full-model
pending transition preserves D8 by L11 and T6. A
deployment effect commit establishes D9 by T7 and consumes, rather than creates,
the exact current effect authority. In executable v1, the corresponding final
event establishes only the local receipt transition described above.

No case mutates an earlier immutable certificate or ledger record. A6 orders
competing transitions at their shared linearization point, so the same case
analysis applies to a concurrent execution’s linearized history. The invariant
therefore holds for si+1s\_{i+1}, completing induction over every finite accepted
trace for D1–D6, D8, and D9. Now take any pair of accepted prefixes satisfying
≈a​u​t​h\_{auth} and the remaining equalities in D7. Theorem T5 gives identical
effect-authorization decisions for that pair, establishing the relational
property separately from the single-trace induction.
∎
