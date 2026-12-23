# 原文存档｜From Assistants to Coworkers: AI Agents in the Enterprise

> 来源：arXiv 2612.27320　｜　日期：2026-12-16
> 原文链接：https://arxiv.org/abs/2612.27320
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

AI agents now read company records, use production tools, and sometimes act without case-by-case approval. This paper studies them as deployments, not as
models. We define an enterprise agent as an agent that pursues partly
specified goals, observes or acts on an organization’s records, systems, members, or outside parties, and works under authority granted by people in the organization. The definition separates three dimensions that are often conflated under the word
“autonomy”: what the agent can do (capability), what it may commit the
organization to (authority), and how much work is assigned to it (delegation).
Enterprise readiness then depends on whether the capability an agent has shown
supports the authority it is granted and the work it is assigned. We propose a
framework for analyzing how enterprise agents, including those in current
commercial products, are built, connected to company systems, coordinated,
evaluated, and governed. The evidence points to three limits on what can be concluded. Better task performance does not by itself ensure that an agent knows when not to act, exercises sound
contextual judgment, or recovers safely from errors. Testing individual
components does not validate the system built from them. Moreover, benchmark
results do not show how an agent performs when work is delegated to
it over time. We propose a checklist for reporting evaluations and set out open research problems concerning evaluation, authority, auditing, self-improvement, agents that
expand their own authority, groups of agents, and effects on work. We close with Boundary, a reference agent framework that records each permission in a Connection between an Agent and an Enterprise
Service, checks every action against the relevant permissions, and stores
learned guidance at the Agent, Service type, or Connection level.

Contents

### 1 Introduction

AI agents now do real work inside organizations. They answer customers,
update records, issue refunds, change code, and attempt tasks drawn from the
duties of dozens of occupations (Li et al., 2026f). Vendors sell platforms
to build, connect, and govern them (Figure 8). For such an agent,
doing an individual task well is not enough. A support agent that issues a refund also
uses a credential, takes some actions without approval, leaves or fails to leave
a record, and can harm someone when it errs. Ordinary task benchmarks do not
measure these things, although newer ones separate finishing a task from
following policy and protecting privacy (Yao et al., 2024; Fu et al., 2026).

This paper argues that the appropriate unit of analysis is the deployment, not
the model: the configured software, the rights it holds, and the people
accountable for its operation. Enterprise readiness then depends on whether the
capability an agent has shown supports the authority it is granted and the
work it is assigned. We propose a framework for analyzing enterprise agent deployments and use it to design Boundary. We make four contributions. First, we define enterprise
agents and introduce a concise formal framework that distinguishes capability,
authority, and delegation. Second, we analyze how
enterprise agents are built, connected to company systems, coordinated,
evaluated, and governed, drawing on enterprise benchmarks, interoperability standards, and prior work
(Arunkumar V et al., 2026; Mohammadi et al., 2025; Ehtesham et al., 2025), and we propose a checklist for reporting evaluations. Third, we identify
open research problems arising from gaps in the evidence. Fourth, we present Boundary, an agent framework that serves as a reference design and a working proof of concept. It shows how a deployment can address several of these problems, and each part of its design answers a proposition or a protocol gap that we identify.

Figure 1: Enterprise agents as organizational deployments. The four numbered views connect goal-directed capabilities (I), access to organizational knowledge and systems (II), coordination (III), and governance (IV). Authority specifies permitted actions and approval rules; delegation specifies work scope, duration, and ownership. Principals grant authority, while named people or organizations remain accountable. The wider setting illustrates consequences for records, commitments, and outside parties, rather than an additional layer. Robots are a visual metaphor for software agents.

We call such a deployment an enterprise agent when it meets three
conditions. First, it interprets a partly specified organizational goal. Second, it observes or acts on part of the organization, such as its records, systems, members, or outside parties. Third, it does so under authority granted by one or more organizational principals, the
people in the organization who grant that authority. This definition connects three recurring concerns in deployments. Actions
can change records or commitments that are hard to undo
(Zhai et al., 2026). Business tasks can depend on private knowledge held
inside the organization (Liao et al., 2026; Kirchdorfer et al., 2026). Governance also requires an identifiable party responsible for explaining
decisions and bearing their consequences (Bovens, 2007).

We identify three limits on the conclusions that the current evidence
supports about enterprise agent deployments. First, better task performance does not by
itself bring abstention (knowing when not to act), judgment about context, or
actions that can be recovered from
(Liu et al., 2026b; Fu et al., 2026; Zhai et al., 2026). Second, tests of
single agents, tools, and verifiers do not validate how they work together.
Parts that interact can create capabilities and risks that none of them has
alone (Miehling et al., 2025), and analysis of agent traces reveals failures in coordination and system design (Cemri et al., 2025). Third,
public benchmarks mostly evaluate one-off tasks under simulated authority
(Xu et al., 2025; Huang et al., 2025c). Vendors and adopters, however,
usually describe ongoing work, where an agent is responsible for a process for
months and its actions have real consequences. In the sources we collected up to 31 July 2026, we
found no public study that followed deployments over time and linked benchmark
results to outcomes under such delegation in production. Figure 7
summarizes these three limits on what can be concluded.

We study agents based on language models that observe or act within organizations. We also examine the infrastructure and coordination methods that
support these agents and the controls that govern their use. We draw on
business process management, classical multi-agent systems, security, human
factors, and organization theory where those fields have already studied who may act, how work is
checked, and who answers for it. Two kinds of systems fall outside the scope: single-turn tools that
cannot observe or act on anything within the organization, and fixed automation
that makes no runtime choices. Here, “enterprise” includes firms,
public agencies, hospitals, universities, and other formal organizations that
delegate work and hold someone accountable for it. We discuss employment, firm boundaries, and agent markets in
Section 7.2 and, as open problems, in
Sections 10.6 and 10.7.

Prior analyses usually focus on one or two layers: agent capabilities,
multi-agent coordination, protocols, evaluation, or security
(Chen et al., 2024a; Arunkumar V et al., 2026; Ehtesham et al., 2025; Mohammadi et al., 2025; Chhabra et al., 2026). Few connect them to authority in
organizations and to the consequences of agent actions. Citation links within our corpus show
the same split (Figure 2). Technical papers cite each other heavily
but rarely cite research on organizations, economics, or human factors.

Figure 2: Citation links within our corpus. Technical work cites
itself heavily but has few links to work on organizations, economics, or
human factors.

The paper serves four groups of readers. Leaders who decide which work to give
to agents can start with capability, authority, delegation, and the four
approval modes (Section 2.2), and then turn to oversight
(Section 9.9). Platform and integration engineers will find
agent identity, protocols, and the gaps between them in Section 5,
and a complete design in Section 11. Risk, compliance, and policy
teams will find safety and irreversible actions, privacy, and accountability in
Sections 9.4, 9.5 and 9.8. AI
researchers will find seven testable propositions
(Section 2.3), a checklist for reporting evaluations
(Section 8.5), and open research problems
(Section 10).

The paper begins with a definition of enterprise agents and a concise formal
framework for capability, authority, and delegation. We then examine agent
capabilities and their implications for enterprises, followed by applications,
integration, and coordination. Next we discuss agents that simulate employees or
hold organizational roles, followed by evaluation, and risks and governance. We
identify open research problems arising from gaps in the evidence. The paper closes with Boundary (Section 11).

### 2 Defining Enterprise Agents

The word agent is used for several different things: a software design,
a kind of product, a way of presenting a user interface, and a role in an
organization (Vu et al., 2025). We study software agents that work under the
authority of an organization. How general an agent is does not matter. A narrow invoice agent and a
general-purpose assistant can both qualify if their deployment meets the
definition below. We first introduce the parties involved and the three parts of
the definition. Then we separate capability, authority, and delegation, and we
make them formal in Section 2.3.

#### 2.1 Definition and Unit of Analysis

A principal is a party in the organization whose authority the system
works under, such as an employer, a business unit, or a process owner. The
system needs permission from such a party, given directly or through someone
allowed to pass it on. The permission says what the system may read or do, for
what purpose, within what limits, and for how long. For example, a
permission may let a support agent read one queue and issue refunds below a set
amount during an assigned shift. Earlier security research already offers ways to write such permissions down
and to narrow them
(Li et al., 2003; Birgisson et al., 2014).

Our definition of an enterprise agent has three parts, and all three are needed:
choice at run time, access to the organization’s systems and data, and
permission from the organization.

Clause (i) requires choice at run time. Even a precise request such as
“reconcile these invoices under the current close policy” can leave things to
be chosen while the work runs: which sources to use, which checks to make, how
to handle exceptions, and when to escalate. Fixed scripts and ordinary robotic
process automation do not qualify on their own. A hybrid system can mix fixed
workflow steps with paths that the agent chooses. The deciding factor is how the next step is chosen, not whether the interface uses natural language. Classic
definitions of agents, and the distinction between workflows and agents, already
use this test (Wooldridge and Jennings, 1995; Anthropic, 2024a).

Clause (ii) is about the parts of the organization the system can reach. They
include repositories, systems of record,
internal channels, production tools, and ways to contact members or outside
parties. The system may only read information, or it may also take actions with real
effects: changing records, sending messages, making commitments, or acting in
the physical world. Read-only access counts, because revealing or combining information can
break privacy norms even if nothing is written to a database
(Fu et al., 2026; Nissenbaum, 2004). So a support analysis can affect the
organization before any refund is issued.

Clause (iii) means that someone in the organization has allowed the system to
work. The permission may come from an employer, a business unit, or a process owner. It reaches
the system through credentials, tools, and policies. Several principals may each
supply different rights or limits, and their instructions can conflict. A
manager may ask for speed, a data owner may restrict a field, a security team
may block a tool, and an outside party may set contract terms. The deployment
then needs a rule that says which instruction prevails. For our governance framework, the deployment
must name an operator who is responsible for its setup and an accountable owner
with a path for escalation. Using a personal tool for company work does not give
the tool the organization’s permission. In such unapproved “shadow” use, the
employee is still the one acting.

The definition includes advisory and gated deployments. An agent that reads
confidential repositories and drafts an analysis for a person to approve
qualifies. So does a support agent whose proposed refunds need approval. An agent
holds standing approval only if at least one kind of action with real effects
is approved in advance. For example, a support agent might update contact details
on its own but still need approval for refunds. Authority is therefore given
per class of action. Running for a long time does
not create standing approval, and neither does a product’s “autonomous” label.

The same model and harness can run with different access, approval rules, and
rights to act. So each deployment
must be evaluated with its own access and approval rules. Figure 3 shows one
artifact under two different permissions.

Figure 3: One artifact under two different permissions. The software is the
same, but the actions it can take, the approval rule, how long it runs, and its
exposure are different. So the two deployments must be analyzed separately.

Figure 4 applies the three clauses, and the test for standing approval, to four deployments. A coding agent working on an approved company
repository can qualify even when a person must approve its merges. A personal
travel assistant qualifies only once an organization has allowed it to act.

Figure 4: Examples of applying the definition. A deployment is in scope if it
makes choices at run time, can reach the organization’s systems or data, and
has the organization’s permission. Whether it holds standing approval is judged separately.
Each white area is an organization, and an arrow that starts at its edge is a permission the organization gives.

#### 2.2 Capability, Authority, and Delegation

Talk about agent “autonomy” often mixes up three separate decisions.
Capability is what an artifact and its configuration can achieve for
given tasks, conditions, and budgets. Authority is what the
deployment is allowed to do on the organization’s behalf. Delegation is how much of the
organization’s work has been assigned to it. The provider shapes capability.
Principals in the organization grant authority. Managers and process owners
decide delegation. Treating the three as one scale hides both who is responsible
and what the evidence shows. Human-factors research on levels and types of
automation has long known this problem
(Sheridan and Verplank, 1978; Parasuraman et al., 2000).

Capability depends on the setting; it is not built into the model. It belongs to
an artifact, meaning the shipped model and harness. It holds under a
configuration, meaning the current instructions, memory, tools, and
controls. And it holds for a given set of tasks, an environment, and a budget
(Section 2.3). A model can look more capable once tools, retries,
retrieval, or a larger inference budget are added. An access limit or an
outdated procedure can lower how well a deployment performs, even though the model itself is unchanged. So an evaluation must report the configuration and
budget behind each result (Kim et al., 2026b; Guo et al., 2026).

Authority is a set of decision rights. For each kind of action, the agent works
in one of four approval modes. It can be advisory, meaning it only
suggests. It can be gated, meaning a person
approves each case. It can be bounded, meaning limits enforced from outside the
agent apply. Or it can be self-escalating: the agent acts on its own
inside those limits and decides itself when to hand a case to a person. Passing authority on to another agent and committing the organization to an
outside party are separate rights. An agent may
be allowed to put another agent to work, to make a deal with a supplier, or to
do neither. A bounded
action is not just “more autonomous” than a gated one. It splits decision
rights in a different way, and so it needs different monitoring and recovery and
carries different liability. The authority an organization grants can also
differ from the access an agent actually has. A shared service account or a
token left on a machine can let an agent take actions that nobody authorized
(Section 10.5).

Delegation is about what work the organization assigns, not about how many tools
the agent calls. It has three parts: how much work is handed over (a single task, a process, a
function, or a whole role), for how long (once, recurring, or ongoing), and whose
work it is (a tool used inside a person’s job, or a system with duties of its
own). These parts can change
independently. A service may stay active in a team channel for months yet handle
only one-off requests. On the other hand, a short run may carry out most of a
recurring month-end process. Public evidence is mostly about agents used for single tasks or processes.
Claims about agents that hold a function or a role are still mostly about the
future.

The distinction matters in practice. Suppose two systems use the same model and
tools. One drafts vendor comparisons for a buyer. The other places orders within
a budget. Their capability may be the same, but the second may act on its
own within limits and can make deals with outside parties. If both handle one
request at a time, their delegation stays at the task level. The organizational
assignment changes only when a system takes over the recurring purchasing
process or the purchasing function as ongoing work. These terms keep us from inferring one of capability, authority,
and delegation from another. A related distinction separates whose
expectations an agent should follow, and for how long, from the authority it
holds (Varshney et al., 2025).

Holding a role means having ongoing duties, decision rights, and a path for
escalation. Giving an agent such a role does not make it a legal or moral
person. Accountability must name the people or organizations that oversee the
deployment, explain its decisions, and provide remedies
(Bovens, 2007). When the organization must act in someone else’s interest, as a bank or an
adviser must, that duty also limits how it designs and uses its AI systems (Benthall and Shekman, 2023).

The framework also builds on older ideas (Figure 5). Business process
management separates the design of a process from its execution and its event
logs (van der Aalst, 2016). Classical multi-agent systems made
negotiation, obligations, and sanctions explicit
(Smith, 1980; Boella et al., 2006). Robotic process automation showed
how changing user interfaces turn a growing set of automations into upkeep work
(Ye et al., 2023). Language-model agents bring broad skill, but they meet
these problems again without the guarantees of the earlier systems
(Chen et al., 2024a).

Figure 5: Two time scales of the work behind enterprise agents. Panel (a) places selected concepts that
came before language-model agents at equal spacing. Panel (b) uses a monthly
scale. Dates mark publication or announcement, and the
milestones are a selection.

The definition also helps sort nearby categories. Copilots and assistants can be
enterprise agents when they reach the organization’s systems and data under
its authority. Workflow engines fix their sequence of steps in advance, while
agents may choose or change it at run time.

In this paper, a process is a recurring pattern of work in an
organization, and a workflow is a version of it that can be run.

#### 2.3 A Formal Framework

This subsection makes the three distinctions precise enough to compare
deployments. The notation is a way to report on a system. It is meant for a system whose software, permissions, task, and
place in the organization can each change on their own.

#### The deployment is the unit of analysis.

Let tt be the time at which we observe a deployment or judge an action. A
subscript tt means the value that holds at that time. We separate three things:
the shipped artifact AA, the configuration ctc\_{t} that is controlled at run time,
and the organizational position oto\_{t}:

| A A |
| =⟨θ,h⟩,=,h, |
| ct c\_{t} |
| =⟨pt,Mt,𝒯t,�t⟩,= p\_{t},M\_{t},T\_{t},\_{t}, |
| ot o\_{t} |
| =⟨𝒫,�t,�t,�t⟩,=,\_{t},\_{t},\_{t}, |
| Dt D\_{t} |
| =⟨A,ct,ot⟩.= A,c\_{t},o\_{t}. |
Here θ is the model and hh is its harness. The configuration holds the
current instructions and policies ptp\_{t}, the memory MtM\_{t}, the registered tools
𝒯tT\_{t}, and the controls �t\_{t} that are enforced from outside the
agent. Examples of such controls are credential checks, approval gates,
allowlists, and resource limits. The organizational position records the
principals 𝒫P, the parts of the organization �t\_{t} that the
system can observe and act on, and the delegation and authority profiles. It
also names the users and the operator. The whole deployment DtD\_{t} combines all three. Time appears in the
notation because a deployment can change when a credential, tool, policy,
memory store, or approval rule changes, even if its model stays the same.
Over its life, a deployment also has permissions revoked, versions replaced,
and runs that fail partway. Each such event changes DtD\_{t}, so the records, the
recovery plan, and the evaluation have to follow it. The
split between model and harness comes from research on agent systems
(Guo et al., 2026; Wei, 2026). The tuple is our own reporting
scheme for the extra organizational state.

So capability depends on the setting:

| 𝒦⁡(Dt𝑗Q,E,B)=𝒦⁡(A,ct𝑗Q,E,B),K(D\_{t} Q,E,B)=K(A,c\_{t} Q,E,B), |
where 𝒦K is capability, QQ is a distribution of tasks, EE is the
environment, and BB is a resource budget. In words, capability depends only on
the artifact and the configuration under these conditions, not on the
organizational position. A benchmark estimates this quantity for one
configuration and one set of conditions. It does not measure the authority or
the organizational role of the system it tests.

#### Authority is assigned by action class.

For a class xx of actions with real effects, the authority profile is

| �t​(x)=⟨μt​(x),dt​(x),bt​(x),ℓt​(x)⟩,\_{t}(x)=\_{t}(x),d\_{t}(x),b\_{t}(x),ℓ\_{t}(x), |
where μt​(x)\_{t}(x) is the approval mode, that is, how actions of the class are
approved (advisory, gated, bounded, or self-escalating; Section 2.2). dt​(x)d\_{t}(x) records whether the
authority may be passed on to another agent, and bt​(x)b\_{t}(x) records whether it may
bind an outside party. ℓt​(x)ℓ\_{t}(x) holds the limits on purpose, data, spending,
time, and recovery. These four parts cannot be ranked on one scale. A system may update a record
on its own, need approval for a refund, and have no right to sign a contract. So
no single autonomy level can sum them up.

Delegation records what work the organization assigns, not the permission for
one action:

| �t=⟨δwork,δtime,δowner⟩,\_{t}=\_{work},\_{time},\_{owner}, |
with the three parts from Section 2.2: how much work is
handed over, for how long, and whose work it is. Delegation can change without any change in
authority. A recurring reconciliation service can stay gated, while a short
purchasing task can carry the authority to make deals.

#### Authority must hold along a chain of hand-offs.

Authority often passes from a person to an agent and on to other agents. Let
GdelG\_{del} be a directed graph whose edges are permissions. Each
permission gg names who gives it, who receives it, the action classes it
allows, a purpose, limits, and a time window in which it is valid
(Section 2.1). We
write scopet​(g,x)scope\_{t}(g,x) for the set of actions in class xx that permission gg
allows at time tt, taking into account its purpose and validity conditions. Let
ρ be a path from a principal to an acting agent. We require that every permission
on that path limits what the agent may do:

| Autht​(ρ,x)=Ñg∈ρscopet​(g,x).Auth\_{t}(,x)=\_{g}scope\_{t}(g,x). |
In words, the agent may take only actions that every permission on the path
allows. A middle party can narrow a permission but cannot widen it unless a
principal gives a separate one. Sometimes several valid paths reach the same agent. Then a
policy must say whether their permissions may be combined. Silently adding them
together gives the agent broad power that no single permission gave, and it removes the limits on what each
permission may be used for. This requirement comes from
earlier security research on passing and narrowing permissions
(Li et al., 2003; Birgisson et al., 2014). Current agent protocols do not
necessarily enforce it.

The agent proposes an action qtq\_{t} given the current state sts\_{t}. A monitor, which is a
checker outside the agent, computes

| vt=Permit⁡(qt𝑗Dt,ℋt,st,Gdel),v\_{t}=Permit(q\_{t} D\_{t},H\_{t},s\_{t},G\_{del}), |
where vtv\_{t} is its verdict and ℋtH\_{t} is the relevant history of actions
and permissions. The monitor
applies the current controls �t\_{t} recorded in DtD\_{t}, including
the conditions for approval. The state can change only if the verdict is a
permit. So approval is a property of how actions are carried out, not a sentence
in a prompt. The monitor also needs to know what happens if an
action is repeated and whether it can be undone. These are separate questions.
Deleting a record twice does no more than deleting it once, yet the deletion
cannot be undone. For each kind of action, the deployment should record whether
a retry is safe, how the action can be undone or made good, and where those
remedies stop working. The same capability result calls for different approval
modes when these answers differ, or when outside parties are exposed in
different ways.

#### The record must cover the decision, not only the output.

After each action, a record should link the following: the acting system
and its configuration, the path of principals, the proposed action, its target
and parameters, the evidence checked, the policy version, the verdict, the
observed outcome, and the recovery status. The monitor creates this record. If an agent bypasses a check or crashes, its
own log cannot be the only evidence. When several agents share a workflow, the logs of each part are
not enough. They must also keep the handoffs, the shared state, how authority was
narrowed, and the decision made at the workflow level.

#### Evidence limits what we may conclude.

The same separation applies to claims about deployments. Each kind of evidence
supports a different conclusion. A benchmark supports comparison under its own
conditions. A simulation shows that a mechanism is possible. A field experiment
shows the effect of the deployment mode it studied. A production observation
shows behavior over time. An incident shows that a failure exists. None of these alone shows how common a behavior is
across organizations. Vendor documents show that a design is offered, and theory supplies
mechanisms and hypotheses.

#### Seven propositions.

The framework leads to seven propositions. They are hypotheses to test:

P1 
Results depend on the artifact and the configuration
together. Model rankings may change from one configuration to another.

P2 
Exposure to regulators and to outside parties predicts the
approval mode, beyond what task difficulty predicts.

P3 
Under a fixed budget, adding more agents eventually lowers
performance on tasks that share context or depend strongly on each other.

P4 
As work passes through more hands, it becomes harder to
trace on whose authority an action was taken, unless recording at the workflow
level improves.

P5 
When capability and exposure are the same, actions that are
harder to recover from are given narrower authority.

P6 
Better task performance does not necessarily improve
deployment properties such as abstention, privacy, or recovery. A model may also
get worse on properties that trade off against its training target.

P7 
Task services that keep running create risks from context
carried across tasks. Fresh sessions for single episodes do not have these
risks.

### 3 Agent Capabilities

Planning, memory, tool use, and learning are covered in depth by other surveys
(Arunkumar V et al., 2026). Here we look at the deployment needs that change
how useful these capabilities are in an enterprise: actions that can be
recovered, controlled configuration, knowledge of the organization, procedures
that are kept up to date, operating cost, and how work is split between people
and agents.

#### Planning and decision rights.

Planning chooses and revises actions toward a goal. It covers gathering
information, choosing tools, recovering from errors, and deciding when to stop.
Benchmarks often make exploring cheap, because the agent can retry or reset.
Enterprise actions differ. Some cannot safely be repeated, and some cannot be
undone or can only be made good by a later action (Section 2.3). An
action that cannot be undone can make some later goals impossible to meet
(Zhai et al., 2026). Knowing when to abstain,
that is, to hold back from acting, is also only loosely related to task
performance (Liu et al., 2026b). So finishing the task, recovering from
errors, and knowing when to defer each need their own assessment.

For this reason, permissions are set for each kind of action. For example, an accounts-payable agent may collect
invoices and prepare a reconciliation, but a change to bank details still needs
approval. Section 9.9 discusses how much oversight an
organization can provide.

#### Harness configuration and controlled adaptation.

The agent harness is the software around the model. It builds the
context, manages memory and tools, handles retries, and provides hooks for
policy checks and approvals. The harness that ships with the agent is part of the artifact AA. The current instructions, state, and controls form the
configuration ctc\_{t} (Section 2.3). Harness choices can change
how models rank, and they can interact with post-training
(Kim et al., 2026b; Guo et al., 2026). Harness code that is
tightly tied to the rest of the system is also harder to inspect
(Pan et al., 2026a; Wei, 2026). Tuning a harness and reporting its
results on the same benchmark risks overfitting
(Lin et al., 2026a; Wang et al., 2026f).

Figure 6: The model and the harness form the artifact. Instructions, memory,
tools, and controls form the deployment configuration. In an organization,
these parts become managed assets with versions. The artifact and the
configuration have separate versions, and both are checked again when either
one changes.

Adaptation changes this system. It can work through model updates,
memory, examples, instructions, skills, or the harness itself. Records of past
runs, called execution traces, can support fine-tuning and in-context
improvement (Song et al., 2024; Xi et al., 2024; Ren et al., 2026).
MemoHarness learns the harness from experience. It searches six parts of the
harness that it can edit, from how context is built and how tools are used to
how memory is managed and how output is processed. It keeps a diagnosis for each
case, and patterns drawn from these diagnoses, in a two-level experience bank.
It then adapts the learned harness to each new case without test-time labels,
feedback, or search. On Terminal-Bench it scores 0.806, against 0.722 for the
strongest fixed harness (Huang et al., 2026e).
Traces from enterprise work carry their own risks. They may repeat mistakes,
workarounds, or unequal treatment. Labels that mark a task as completed may also leave out costs that
appear later. So an update needs a clear goal, approved use of data, evaluation,
and a way to roll it back. A successful run is not by itself enough of a
training signal.

Different changes affect different things. A revised refund prompt changes
how requests are read. A larger retry budget changes cost and the risk of
repeating an action. A new payment tool changes authority. So the artifact and
the configuration need separate owners and separate release records. Model cards and datasheets are earlier
examples of such reporting (Mitchell et al., 2019; Gebru et al., 2021).

#### Organizational memory and business context.

Organizational memory is stored state that keeps work continuous across
requests, people, and systems. Grounding ties this memory to the organization’s own
definitions, such as accounting rules, product definitions, and exceptions to a
process. Summaries, retrieval stores, and notes keep this state outside the
model (Hu et al., 2025b). But they can also keep wrong or malicious entries.
Security must therefore cover how memory is formed, stored, retrieved, shared,
acted on, and rolled back (Lin et al., 2026b). It must also cover who
owns the records, who can access them, how long they are kept, and how they are
deleted. Stored records also let an agent infer things that people never
stated. Agents with access to a user’s email inferred the user’s wealth and
recommended more expensive options (Priyanshu et al., 2026). Whether such an
inference is acceptable depends on the norms of the context, such as who
receives it and how it is used, not only on its content
(Nissenbaum, 2004; Monteiro et al., 2026).

#### Enterprise knowledge: search, data access, and reasoning over data.

Most enterprise tasks start with the organization’s own data. The agent has to
find the right documents, tables, and records, query them correctly, and reason
over what it finds. This work underlies almost every use case in
Section 4.

Search across sources. Enterprise knowledge is spread over documents,
chat, code, and databases, and one question often needs several of them. HERB
tests such multi-hop search over 39,190 artifacts and includes questions that
have no answer (Choubey et al., 2025). Retrieval that follows how a
collection is organized can fetch what a complex question needs in one step
instead of many rounds of search (Chen et al., 2025b). Breadth is still hard.
MONACO has 1,315 natural questions that each need dozens, and sometimes
hundreds, of intermediate steps across many documents. Frontier models reach at
most 61.2% F1 on it, held back by low recall and hallucination
(Wolfson et al., 2026).

Structured data. Access to a database schema does not give all the conventions needed for
enterprise queries (Liao et al., 2026). For example, “margin by customer”
may mean recognized gross margin to finance and contribution margin to sales.
Retrieval can find both meanings but cannot decide which one applies to the
request. A maintained semantic layer, a shared map of business terms, can expose
business concepts, while fixed code turns them into queries
(Kim et al., 2026a). Large schemas and short questions add ambiguity
of their own. SOMA-SQL builds a synthetic query log and runs probing queries to
settle which reading a question intends. It reports execution accuracy 13.0%
higher on average than earlier systems across six benchmarks
(Somayajula et al., 2026). Such techniques do not help every agent equally.
A study of seven models on 1,514 long tasks over files, databases, documents,
and the web compared semantic layers, multi-agent orchestration, and compaction
of the interaction history. Each raised accuracy only for agents whose behavior
it matched, and combining them changed accuracy by less than the sum of their
separate effects (Sourati et al., 2026).

Reusing experience. Agents can also keep what earlier work taught them
about the data. Log-augmented generation stores the reasoning from past tasks
and retrieves it for new ones (Chen et al., 2025c). ExperienceIndex records
experience about single artifacts, such as tables and documents, and about
pairs of them. It uses these records to drop irrelevant search results and add
missed ones, which raised answer quality by up to 11.0 points and cut online
cost by up to 50.5% (Chen et al., 2026c). Such stores are
organizational memory and need the controls on ownership and access described
above.

The needed capability is to pick an approved
meaning for the task, show that choice, and keep it valid as the definition
changes. A larger context window alone cannot provide this.

#### Tools, skills, and process reliability.

Tools let the agent observe things and change things. Skills
package reusable procedures that use tools, context, and memory
(Anthropic, 2025e; Zhou et al., 2026d; Xing et al., 2026). With more tools to choose from, the
agent can find it harder to pick the right one, and tool descriptions can carry
malicious instructions (Li et al., 2026e; Wang et al., 2025f). In an early
benchmark, most of the eight models tested struggled to decide whether to use a
tool at all and which one to pick (Huang et al., 2024a). Changes to
interfaces and policies also create upkeep work, a problem familiar from robotic
process automation (Ye et al., 2023). Business process management offers
concepts for ownership, checks that work follows the defined process,
event logs, and exception handling (van der Aalst, 2016).

A skill should state its inputs, preconditions, permission scope, tests,
change history, and exception paths. A purchase-order procedure succeeds only
if it uses the current supplier record, respects approval limits and separation
of duties, keeps evidence, and hands off exceptions. Making the API work again
while skipping these conditions is a process failure.
A skill’s benefit also has to be shown, not assumed. SkillGen builds a skill by
comparing a base agent’s successful and failed runs. It then treats the skill as
an intervention. On the same cases, it counts the failures the skill fixes and
the successes it breaks, so the net effect is checked before use. Across eight
base models, accuracy on held-out cases rose by 3.3 to 10.1 points
(Ma et al., 2026a).

#### Cost, latency, and operating capacity.

Operating efficiency is the cost and time needed for each finished unit of work,
at acceptable quality and risk. Routing can save expensive models for harder
cases. This gives a quality–cost frontier, the best quality reachable at each
cost (Kulkarni and Kulkarni, 2026). Vendor reports also show that agent workflows
add a large inference cost, but their absolute costs cannot be compared
independently (Anthropic, 2025d; Anthropic, 2026i).
Comparisons need the same workloads and clear budgets.

Token spending also leaves out retries, tool fees, review, integration,
maintenance, and fixing errors. Because many agents share the same models, tools, and reviewers,
their busy periods arrive together. Evaluation should compare whole
processes, including cases left unresolved and the workload on people
(Section 8.1).

#### Human–Agent work design.

Work design decides who gets which tasks, information, decision rights, and
handoffs. Field experiments show that productivity gains vary by worker
experience and by task. They also show harm on tasks that fall outside the
uneven boundary of what the AI does well
(Brynjolfsson et al., 2023; Dell’Acqua et al., 2023). These results come from
advisory use. They support assigning work according to context, not a general
conclusion that agents can replace roles.

A support process can hand off record gathering and standard replies while
leaving policy exceptions to people. This works only if the handoff state is
usable and there is enough review capacity. Approval alone does not ensure that
oversight works (Parasuraman and Riley, 1997; Skitka et al., 1999). Removing
junior tasks may also reduce chances to learn. This is a hypothesis that needs
evidence collected over time.

### 4 Applications and Deployment Evidence

This section shows how agents are used in each industry: what they do, what
they may do, and what checks surround them. We compare domains through typical workflows, the evidence available,
and the ways of failing that limit delegation. Table 1 sums up
these differences. Its authority ranges are typical setups that we inferred from public sources. Section 4.1 discusses the evidence for each industry.

Each kind of evidence supports a different conclusion (Section 2.3).
Figure 7 summarizes the three limits that follow.

Figure 7: Three limits on what the public evidence lets us conclude. Model
capability alone does not establish deployment properties. Tests of components
do not validate the assembled system. Benchmark results do not establish
outcomes for the organization. The broken links mark evidence that deployment claims still need
(Sections 3 and 6.5).

Table 1: Applications and inferred approval modes by industry. The circles grade how broad the independently checkable evidence is, and the letters under each grade give the kinds of source.
Authority ranges are typical setups that we inferred. Grades count only sources collected up to 31 July 2026, so a row can
show none even when Section 4.1 cites later work. The
education and mental-health rows are not graded. Patterns across rows
motivate P2 and P5 (Section 2.3).

Authority: adv. means advisory, self-esc. self-escalating, and n.d. not determined.
Sources: O production observation, D documented deployment, V vendor documentation, F field experiment, B benchmark or simulation, R readiness study, A author inference.

#### 4.1 Agents Across Business Domains

Agents are now built and tested in most parts of a company. This subsection
gives examples for each industry in Table 1. Sources from after 31 July 2026 are not graded in the table.

#### Software engineering and IT operations.

RCACopilot finds the root causes of cloud incidents at Microsoft with accuracy
up to 0.766, and its data-collection part has run there for over four years
(Chen et al., 2024c). Google has evaluated an agent that repairs bugs
reported inside the company (Rondon et al., 2025). In a randomized trial,
security analysts working with a phishing-triage agent found up to 6.5 times as
many true threats per minute and judged cases 77% more accurately
(Bono, 2025). Harder operations work remains open: on ITBench,
agents resolve only 11.4% of site-reliability scenarios (Jha et al., 2025).
Security repair is also hard: on 353 tasks that ask coding agents to find and
repair vulnerabilities in real repositories, the best of nine frontier models
succeeded on 28.33% (Luo et al., 2026). Suggesting a change is advisory, pushing a
branch can be bounded, and merging usually stays gated. Version control, tests,
review, and revert make errors in software unusually easy to contain, but a
plausible change can still break a rule that nobody wrote down.

#### Customer support.

In a randomized field experiment with 647 Alibaba service workers and 680,676
chats, an AI agent cut the length of eligible chats by 16.8%, but it also
lowered customer ratings for those chats (Wang et al., 2026h). Klarna
reports that its assistant handled 2.3 million conversations, two-thirds of its
service chats, in its first month (Klarna, 2024). Benchmarks are
less positive. Agents succeed on fewer than 40% of CRMArena’s service tasks
(Huang et al., 2025b), even advanced models reach only 10% to 20% on ECom-Bench’s strictest measure (Wang et al., 2025b), and performance drops when the
customer must also act, as in technical support (Barres et al., 2026). Support teams often track containment, the share of cases
solved without a person. This metric penalizes escalation. Yet handing a case to a person at the
right time keeps the agent from promising what it should not, and the
benchmarks above do not score it (Section 9.9).

#### Finance and back office.

On 537 expert-written financial research questions, the best agent
answered 46.8% correctly, at an average cost of $3.79 per question
(Bigeard et al., 2025). On FinGAIA, which spans banking, insurance, and
funds, the best agent reached 48.9% and trailed financial experts by over 35
points (Zeng et al., 2025). A team of auditing agents checked financial
reports correctly 87.70% of the time, against 68.60% for a single agent
(Wang et al., 2026e). In a simulated company, only 15.4% of runs with an
agent acting as chief financial officer lasted the full period (Han et al., 2026). When an agent acts through an API, each call can be checked against rules.
A well-formatted report can still carry a value read wrongly from its source. A readiness study separates how hard a task is from how heavy its
compliance demands are (Li and Ye, 2026), which motivates P2.

#### Sales and marketing.

Field experiments at a cross-border retail platform found that generative AI
raised sales in most workflows, by up to 16.3% (Fang et al., 2025).
Teams of people and AI agents produced 50% more ads per worker
(Ju and Aral, 2025). In Chinese sales dialogues, the strongest models
now match junior and intermediate salespeople, though not experts
(Su et al., 2026), and planning and memory raised a marketing agent’s accuracy
by 28 points (Flores et al., 2025). Errors in sales have uneven costs: a price
quoted too low may bind the company, while one quoted too high may lose the
sale. Accuracy scores weigh both the same, and success also drops as conversations
get longer (Section 8.2) (Huang et al., 2025c).

#### Human resources.

In a natural field experiment with 70,000 job applicants, people interviewed by
an AI voice agent were 12% more likely to receive an offer
(Jabarian and Henkel, 2026). IBM reports that its HR agent answers 94% of common
questions without a person and handles over 2.1 million employee conversations a
year (IBM, 2026). An agent framework screened resumes 11 times faster
than manual review (Gan et al., 2024), and HR-MultiWOZ tests HR service
agents on 550 conversations across 10 HR areas (Xu et al., 2024).
Screening agents also raise fairness concerns,
discussed in Section 9.6 (Gao et al., 2026).

#### Legal and compliance.

LegalAgentBench gives agents 37 tools and 300 legal tasks
(Li et al., 2025a). In a dynamic legal environment, even the best model tested scores below 60% (Jia et al., 2025). Commercial legal research tools
gave hallucinated answers 17% to 33% of the time (Magesh et al., 2025).
Agents also screen people for adverse media in anti-money-laundering checks
(Chernakov et al., 2025). One large firm’s lawyers asked a legal AI
assistant about 40,000 questions during a trial with about 3,500 lawyers (Allen & Overy, 2023). Legal work needs sources that can be traced and a record of how each
decision was made (Wang et al., 2026g). An agent that silently settles an
ambiguity produces a review that looks complete but is hard to challenge, so
declining to answer when unsure matters as much as accuracy
(Liu et al., 2026b; Zhai et al., 2026). What an agent keeps in memory
may also become a record that must be produced in a lawsuit.

#### Industrial operations.

LLM4PLC raised the success rate of generated control programs for factory
machines from 47% to 72% (Fakih et al., 2024), and Agents4PLC adds
automatic code checking with a team of agents (Liu et al., 2026e). Agents
have controlled a modular production system through its digital twin
(Xia et al., 2023) and solved 93% of production challenges, including
silent hardware faults (Köhle et al., 2026). AssetOpsBench tests agents on
asset operations and maintenance (Patel et al., 2025). The main difference from software is
recovery. Sending a crew or opening a valve cannot be undone like a code change,
which motivates P2 and P5. Keeping the physical step with a person sets a firm
boundary, while having a person review actions the agent has already started
depends on that person’s attention.

#### Education.

In a randomized trial in a university physics course, students who learned with
an AI tutor gained more than students in an active-learning class
(Kestin et al., 2025). Tutor
CoPilot, which suggests next steps to human tutors, made students 4 percentage
points more likely to master topics (Wang et al., 2024a), and a pilot with a
generative-AI tutor in Nigeria raised scores by 0.31 standard deviations
(De Simone et al., 2025). Effects in regular use can be smaller. In a
two-year trial in 18 schools, Khanmigo raised math achievement by 0.06 to 0.08
standard deviations a year (Oreopoulos and Low, 2026). Access without
safeguards can also hurt: students who practiced with a general chatbot that had no learning safeguards
later scored 17% lower than students who never had it (Bastani et al., 2025). Grading
agents can pass uncertain cases to people (Kortemeyer and Nöhl, 2025), but LLM
essay scoring was less accurate for students it identified as non-native English
speakers (Yang et al., 2025b).

#### Mental health.

In the first randomized trial of a generative-AI therapy chatbot, Therabot
reduced symptoms of major depression, and
participants rated their bond with it as comparable to that with human
therapists (Heinz et al., 2025). In NHS mental-health services, a self-referral
chatbot raised referrals by 15%, against 6% in services without it
(Habicht et al., 2024). The risks are specific. LLMs acting as therapists
expressed stigma toward mental illness, responded badly to crises, and went
along with delusional thinking (Moore et al., 2025). Three chatbots
declined very-high-risk suicide questions but did not tell intermediate risk
levels apart (McBain et al., 2025). Evaluation is hard as well: LLM judges
overrated counseling responses and missed safety problems that experts found
(Li et al., 2026d), while a judge built with clinicians matched their
consensus at a reliability of 0.81 (Bentley et al., 2026). Rules have
followed. Illinois bars AI from making independent therapeutic decisions or
holding therapeutic conversations with clients (Illinois General Assembly, 2025), and
the American Psychological Association advises against using chatbots in place
of qualified professionals (APA, 2025).

#### Healthcare administration.

On MedAgentBench, a virtual health-record system, the best model completed
69.67% of 300 tasks written by physicians (Jiang et al., 2025).
EHRAgent improved success on health-record tasks by up to 29.6% over the
strongest baseline (Shi et al., 2024b), and FHIR-AgentBench grounds 2,931
clinical questions in a standard health-data format (Lee et al., 2025).
H-AdminSim simulates hospital administration, where large hospitals handle over
10,000 requests a day (Lee et al., 2026), and teams of agents have been
tested on medical coding (Li et al., 2024b). AI scribes, which draft
clinical notes rather than act, were used by 3,442 physicians in 303,266
patient visits within ten weeks (Tierney et al., 2024). Administrative tasks such as prior authorization, claims, and
coding differ from the clinical tasks that most healthcare studies test.

#### Supply chain and procurement.

Microsoft applied OptiGuide, a language-model assistant for supply-chain
decisions, to its cloud supply chain (Li et al., 2023a), and reports that
it shortens decision cycles from days to minutes
(Microsoft Research, 2026). Agents can reach agreement on inventory
plans (Jannelli et al., 2025). In 9,840 negotiations between agents, 98.9%
ended in agreement, but baseline models accepted contracts that hurt them in
19.2% of cases (Liang and Xu, 2026). As inventory managers, agents show
biases similar to those of people (Zhao et al., 2025). Products also
cover demand forecasting and root cause analysis. Amazon Connect Decisions
describes agents that produce item-level forecasts, sort planning exceptions,
explain why a problem happened, and carry out the decisions a planner approves
(Amazon Web Services, 2026a). This is the vendor’s description, with no
measured outcomes. Procurement and fulfillment
also need permissions and coordination across organizations, which no single
deployment controls.

#### 4.2 The Product Layer

Figure 8 follows 39 product and standard announcements from November
2023 to October 2026, drawn along a river that widens with each one. Platforms
to build and run agents came first. OpenAI’s Assistants API, Microsoft Copilot
Studio, and Agents for Amazon Bedrock all launched in November 2023
(OpenAI, 2023; Spataro, 2023; Barth, 2023).
Relevance AI introduced its no-code “AI workforce” of agents the next month
(Vassilev, 2023). Agents sold to do a job followed in 2024 and
early 2025: Sierra for customer conversations, Salesforce Agentforce,
ServiceNow AI Agents, and SAP Joule agents for enterprise processes, and Devin,
Operator, and Claude Code for software and computer work
(Taylor and Bavor, 2024; Salesforce, 2024; ServiceNow, 2024; Bown, 2025; Wu, 2024; OpenAI, 2025f; Anthropic, 2025c).
General work agents came next. ChatGPT agent works on its own virtual computer.
Anthropic’s Cowork brings Claude Code’s agentic capabilities to desktop
knowledge work. ChatGPT Work stays with a project for hours across
applications and files
(OpenAI, 2025e; Anthropic, 2026h; OpenAI, 2026a).
Salesforce made Slackbot a personal agent for work inside Slack that acts
within each user’s permissions (Salesforce, 2026b). At Ignite in November 2026, Microsoft presented Copilot as one experience that combines Chat, Cowork, Code, and Autopilot. Autopilot is an autonomous agent that keeps work moving around the clock, and Copilot Workspaces let people and their agents share context toward a common goal (Nadella, 2026).
Meanwhile, platform vendors added agent workspaces, kits, and managed runtimes:
Google Agentspace, OpenAI’s Agents SDK, Azure AI Foundry Agent Service, and
Amazon Bedrock AgentCore
(Tiwary, 2024; OpenAI, 2025c; Sharma, 2025; Poccia, 2025).
Standards that let agents work together appeared in the same period
(Section 5.5), and AP2 extended them to payments made by
agents (Parikh and Surapaneni, 2025). Governance products came last: Workday’s Agent
System of Record, ServiceNow’s AI Control Tower, Microsoft Entra Agent ID, Okta
for AI Agents, and AWS AgentCore Policy, which checks every tool call against a
policy compiled to Cedar
(Workday, 2025; ServiceNow, 2025a; Shaw, 2025; Okta, 2025; Amazon Web Services, 2025b).
In October 2026, Workday added an Agent Passport. It is a signed record of what
an agent was tested for, who tested it, and to what standard
(Sherman, 2026). Studies of real use show how these products are used.
In hundreds of millions of interactions with one browser agent, 30% of queries
were for work (Yang et al., 2025a). Coding agents opened more than 456,000
pull requests in 61,000 repositories, and these were accepted less often than
those written by people (Li et al., 2025b). In 20,574 real coding-agent sessions,
91.49% of visible resolutions still needed an explicit correction from the user
(Tang et al., 2026).

Figure 8: The river of enterprise agent products and standards, from November
2023 to October 2026, running left to right. Each dot on the river is an
announcement. A thin line joins it to the vendor’s logo, the product’s name,
and its month. The colors of the dot and the line show the kind of
announcement: a platform to build and run agents, a protocol that connects
them, a product that governs their identity and permissions, or an agent sold
to do a job. Announcements appear in date order and are evenly spaced, and the
river widens with every announcement. The dashed line marks 31 July 2026, the cut-off date for our core sources. Later entries are sources added in
revision. All sources are cited in Section 4.2.

By 2026, the largest platforms bundle all three functions. Google followed
Gemini Enterprise, its front end for agents at work
(Kurian, 2025), with Gemini Enterprise Agent Platform, the
successor to Vertex AI. The platform offers Agent Studio and the Agent
Development Kit to build agents, and a runtime with long-term memory and a code
sandbox to run them. It also offers Agent Identity, Agent Registry, and Agent
Gateway to govern them (Gerstenhaber and Bachman, 2026). OpenAI Frontier gives each
agent its own identity, permissions, and guardrails (OpenAI, 2026c).
Microsoft Agent 365 is a registry and control plane, a central point for managing agents from several vendors (Spataro, 2025; Microsoft, 2026a). Microsoft reported more than 50 million agents in Agent 365 in November 2026 (Nadella, 2026). Relevance AI approaches the
same problem from a no-code building. Agents are put together into multi-agent
workforces on a visual canvas. Each tool can be set to run automatically, to
need approval, or to let the agent decide. An operations layer adds escalation
to people, logs, and controls to pause an agent or take over from it
(Koh, 2025b; Relevance AI, 2026b; Koh, 2025a).
Its Invent 2.0 interviews a user, maps the process, then builds the workforce
and monitors it while it runs (Relevance AI, 2026a).
Anthropic (2026a) describes a lasting participant in team chat with
limited tools, spending limits, and action logs that record who made each
request. These sources show that products are converging on identity, scope,
and logging as a design.
Separate registries also leave open how to trace actions back across
organizations.

Changes to products and harnesses also make findings about architecture go out
of date sooner. Products are merged
(Pai, 2025; Delahunty and Gerstenhaber, 2026) or retired. OpenAI shut
down its Assistants API in August 2026, and it announced the end of AgentKit’s
Agent Builder eight months after launching it
(OpenAI, 2025d; OpenAI, 2025a). Scaffolding can also
become unnecessary as model limits change (Martin et al., 2026).
Results should therefore name the harness–model combination and its versions
(Zhong et al., 2026), as Section 8.5 requires.

#### 4.3 Cross-Cutting Observations

We assigned the authority ranges in Table 1 from three factors:
whether actions can be undone, whether results are cheap to check, and how
exposed the institution is. P2 and P5 state these factors as hypotheses to
test. Public materials mostly describe
agents used for a single task or process. Agents that serve as ongoing
services appear in product documentation, but delegation across business
functions has not been observed in real organizational practice. Even the one ablation study of a production setup uses public
benchmark tasks (Dastidar, 2026). The next step for evidence is
therefore deployment reports that connect authority, configuration, failures,
recovery, and outcomes, not extrapolation from task
scores.

### 5 Enterprise Integration

To do real work, an agent must be connected to a company’s records, accounts,
and tools. Integration determines how the organization’s rules are enforced across tools
and systems.
This section first describes how the main products connect agents today
(Section 5.1). It then shows the architecture these
products share, the ways agents reach business systems, and the protocols that
link agents and tools.

#### 5.1 Integration in Current Products

Two kinds of vendors sell enterprise agents. Business-software vendors build
agents into the systems where a company’s records already live. Salesforce
Agentforce works on customer data and acts through Salesforce’s existing
automation (Salesforce, 2024). ServiceNow’s agents work inside IT,
customer-service, and HR workflows (ServiceNow, 2024). SAP’s Joule
agents carry out processes across SAP applications (Bown, 2025),
and Workday keeps a registry of every agent a company runs, whether built by
Workday or by others (Workday, 2025). Platform vendors instead offer
places to build and run agents that connect to many systems. Examples are
Microsoft Copilot Studio and Foundry Agent Service
(Spataro, 2023; Sharma, 2025), Google Gemini Enterprise
and its Agent Platform (Kurian, 2025; Gerstenhaber and Bachman, 2026),
Amazon Bedrock AgentCore (Poccia, 2025), OpenAI AgentKit and
Frontier (OpenAI, 2025a; OpenAI, 2026c), and Anthropic’s
connectors and Managed Agents (Anthropic, 2024b; Martin et al., 2026).
Startups such as Relevance AI let teams build groups of agents without writing
code (Koh, 2025b). Identity vendors such as Okta now manage
agents in the same directory as employees (Okta, 2025).
Table 2 compares ten of these products on four questions: how the
agent reaches data and tools, whose rights it uses, what is checked before it
acts, and what is recorded.

Table 2: How ten current products connect agents to company systems, as
described in each vendor’s own documentation (read 16 October 2026). The entries describe mechanisms the vendors offer.

Sources. Agentforce: Salesforce, 2024; Salesforce, 2025b; Salesforce, 2026a.
Copilot Studio, Foundry: Spataro, 2023; Sharma, 2025; Microsoft, 2026b; Microsoft, 2026d.
ServiceNow AI Agents: ServiceNow, 2024; ServiceNow, 2025a; Chen, 2025; ServiceNow, 2026.
Joule Agents: Bown, 2025; SAP, 2026.
Agent System of Record: Workday, 2025; Workday, 2026; Sherman, 2026.
Gemini Enterprise: Kurian, 2025; Delahunty and Gerstenhaber, 2026; Gerstenhaber and Bachman, 2026; Google Cloud, 2026b; Google Cloud, 2026a.
Bedrock AgentCore: Poccia, 2025; Amazon Web Services, 2025b; Amazon Web Services, 2026c.
Claude: Anthropic, 2025a; Anthropic, 2026b; Anthropic, 2026d; Martin et al., 2026; Anthropic, 2026h.
ChatGPT, Frontier: OpenAI, 2025a; OpenAI, 2025e; OpenAI, 2026c; OpenAI, 2026a.
Relevance AI: Koh, 2025a; Relevance AI, 2026b; Relevance AI, 2026c.

Three patterns stand out. First, agents are getting their own identities.
Many connectors still use the person’s own rights: a Claude connector, for
example, lets the agent see only what that person can see in the connected
service (Anthropic, 2026b). Microsoft now creates an Entra
Agent ID for every new Copilot Studio agent, and an agent can act either for a
user or with rights of its own (Microsoft, 2026b; Microsoft, 2026c).
Google gives every agent a cryptographic identity (Delahunty and Gerstenhaber, 2026),
and Okta registers agents as identities, with human owners for custom agents
(Okta, 2026). SAP limits an agent to the rights that both the user
and the agent hold (SAP, 2026). The choice matters. Salesforce warns
that customers who talk to a service agent can reach whatever its agent user can
reach unless administrators limit that access (Salesforce, 2026a).
Research makes the same case. A position paper argues that agents need
authenticated delegation, which extends OAuth 2.0 and OpenID Connect with
credentials made for agents (South et al., 2025), and proposals for
agent IDs and agent infrastructure aim to tie each action to an agent and its
user (Chan et al., 2024; Chan et al., 2025). In one scheme where each call
carries its own authorization, all 100 benign tasks went through and all 634
adversarial calls were blocked (Sharma et al., 2026).

Second, checks are moving out of the model and into a layer that sees every
tool call. AgentCore Policy checks each call against written rules and denies
anything those rules do not allow (Amazon Web Services, 2025b; Amazon Web Services, 2026c). Google’s agent
gateway blocks every connection that no policy allows
(Google Cloud, 2026a). Claude Enterprise can send each prompt and tool
result to the customer’s own data-loss-prevention service, which answers allow
or deny (Anthropic, 2026d). Human approval remains the other
main check. ChatGPT agent asks before actions with consequences
(OpenAI, 2025e), and Relevance AI lets builders require approval
on each link between an agent and a tool (Relevance AI, 2026b).
Research systems show what checks outside the model can achieve. CaMeL keeps
untrusted data away from the agent’s plan and still solves 77% of AgentDojo
tasks, against 84% with no defense (Debenedetti et al., 2026). Progent’s
privilege rules cut attack success on AgentDojo from 39.9% to 1.0%
(Shi et al., 2025), and AgentSpec’s runtime rules prevented unsafe actions
in over 90% of code-agent cases (Wang et al., 2026c). Guard agents that
check another agent’s actions against written policies reach high accuracy on
safety benchmarks (Xiang et al., 2025; Chen et al., 2025d).

Third, vendors increasingly use MCP and A2A as common interfaces, and management layers now span
vendors. Microsoft Agent 365 (Microsoft, 2026a), ServiceNow AI Control
Tower (ServiceNow, 2025a), and Workday’s agent registry
(Workday, 2025) each list and govern agents from several vendors.
Security studies of these interfaces find gaps.
Of 1,899 open-source MCP servers, 5.5% showed tool poisoning
(Hasan et al., 2026), and 40.55% of 7,973 live remote MCP servers exposed their
tools without authentication (Zhou et al., 2026a). The MCP itself does not separate context from tools and
does not limit each tool to the access it needs
(Zhao et al., 2026b), and an analysis of the A2A specification found 11
vulnerabilities that an attacker who follows the protocol can use (Lotfi et al., 2026).

The vendor material behind Table 2 describes mechanisms. We found no reports of how often a check stopped a harmful
action, how often it stopped a correct one, or whether the rights an agent holds
match what its tasks need. Independent surveys of deployed agents report the
same: developers share little about safety, evaluations, and risk management
(Casper et al., 2025; Staufer et al., 2026). These are research
questions, taken up in
Sections 10.2 and 10.3.

#### 5.2 A Common Architecture

Figure 9 shows the pattern these products share. Take a customer
refund as an example. A support agent reads a CRM case and an order, checks
whether the refund is allowed, requests payment, and updates the case. These
steps cross systems owned by customer service, finance, and platform teams. A
smooth conversation is not enough if the payment is made twice, the ledger is
wrong, or another customer’s data appears in the reply.

The architecture has three jobs:

• 
Control the path of each action. A gateway sends calls only to
approved connectors, and a policy engine checks the action, the caller, and the
grant that applies. For a refund, this covers the order, the amount, whether
approval is needed, and whether payment was already requested
(Hardy, 1988; Tallam, 2026).

• 
Supply identity and context under control. An identity service
says which agent is acting. A tool registry records where each connector came
from and what it may do. A memory service controls who can read stored context
and how long it is kept
(Microsoft, 2026c; Hao and Tan, 2026; Lin et al., 2026b).

• 
Record and check what happened. Logs link the request, the
policy decision, the result, and the records that changed. Evaluation checks
these outcomes against the task and the rules
(Wang et al., 2026g; Pysklo et al., 2026).

These are roles, not one service. A gateway controls an action only if every
route to that action passes through it. Many proposals combine such parts, but
few test the whole arrangement (Adimulam et al., 2026).

Whatever the product, authority must meet three requirements across a whole
workflow (Tallam, 2026). First, it must be possible to trace who
authorized an action as work passes from agent to agent, and it must narrow, not grow, along the way. Second,
actions that are each allowed must still be allowed when combined: several
permitted lookups must not reveal what no single lookup could. Third, a grant
must still be valid when the action runs. An agent that holds a shared service
account fails the first requirement easily. If a customer email can steer a
refund made with a finance credential, the agent is tricked into using its own broad access for someone else
(Hardy, 1988).

Figure 9: The integration architecture that current products share. The
gateway and policy engine control actions on company systems. The identity,
registry, and memory services supply credentials, tool details, and context.
Records of each run support monitoring and evaluation. The parts are roles:
one platform may combine them, or several services may split them. Few studies have tested the whole arrangement.

#### 5.3 Frameworks for Building and Testing Agents

Organizations rarely write an agent from scratch. They build it with an agent
framework and test or train it with an environment framework. Build frameworks
supply the agent loop, tools, and workflows: Microsoft Agent Framework,
LangGraph, the OpenAI Agents SDK, the Claude Agent SDK, and Google’s Agent
Development Kit (ADK)
(Microsoft, 2025a; LangChain, 2024; OpenAI, 2025b; Anthropic, 2025b; Google, 2025).
Environment frameworks put agents into prepared settings to evaluate or train
them: Harbor, the AgentEnv Framework, Inspect, and OpenEnv
(Harbor Framework Team, 2025; Scale AI, 2026; UK AI Security Institute, 2024; Meta PyTorch and Hugging Face, 2025). Two
layers below these frameworks are not compared here. Managed platforms such as
Amazon Bedrock AgentCore (Table 2) host agents built with any
framework, and sandboxes such as Docker or Daytona only give each run an
isolated computer (Amazon Web Services, 2025a; Daytona Platforms, Inc., 2024).

Table 3 compares the frameworks on five questions an organization
would ask. Enforced limits: can it set limits that the agent cannot get
around, such as a check that blocks a tool call before it runs? Records:
can it see afterwards what the agent did, step by step? Data isolation:
when one deployment serves several customers or users, are their data and
sessions kept apart? Safe updates: can a new version be tried on the same
tasks as the old one before it goes live? Realistic tests: do test
environments look like a workplace, with business systems, several people, and
approvals?

Limits and records are now common. Every build framework we reviewed can stop
a tool call before it runs or pause it for a person’s approval, and every one
records each step in a standard tracing format. These checks are set by the
developer inside the application. A managed platform can hold them outside the
agent’s code instead: AgentCore checks every tool call that passes through its
gateway against central policies (Amazon Web Services, 2026c). Data isolation
is the main gap. Environment frameworks give each run its own sandbox, but that
separates test runs, not customers. In the build frameworks, keeping one
customer’s data and memory away from another’s is left to the developer or to
the maker’s hosted service. Realistic tests are the weakest column. Most
frameworks offer a simulated user or tools that return made-up results. Harbor
and Inspect can add a database or other services to a task, but their bundled
tasks are mostly terminal and coding work. Only AgentEnv documents workplace
environments with email, an accounts-payable system with approval limits, and
several roles.

No framework covers all five questions. Two open problems sit where they fall
short: limits that hold across a whole workflow and across customers, and tests
that include the organization itself. Boundary (Section 11) is built to fill both gaps. It keeps every limit and each organization’s data outside the
agent and runs allowed calls in a sandbox.

Table 3: Agent frameworks on five questions, judged from each maker’s official
documentation on 22 October 2026. Several features are marked
experimental or preview.

built in   partly built in, or possible with extra work   not described in the official documentation
† Some features come from the maker’s hosted service rather than the open-source library.

#### 5.4 Interfaces to Business Systems

An agent reaches systems of record, such as ERP, CRM, IT service, and HR
systems, in three ways. Each way exposes the business operation and its
permissions differently.

• 
APIs and tools. Calls are structured and typed, so each one can
be checked and logged. The problem is scale. Companies expose thousands of
internal APIs, and agents choose the right tool less often as the number of tools grows (Li et al., 2026e).

• 
Screens and web pages. These reach old systems that have no API,
but the agent usually gets every right of the logged-in user.
Liu et al. (2026c) show that an agent can approve an action on a
screen it has misread, so a small change to the
screen can turn a routine click into a privileged action. Models also find
screens that change during a task hard to follow without key frames or a
history of the steps taken (Chen et al., 2025a).

• 
Terminal and files. In one coding setting, an agent with only a
terminal and a file system did as well as or better than more complex designs
(Bechard et al., 2026). Access to production systems still needs its own
controls.

#### 5.5 Interoperability Protocols

Four open protocols link agents to tools and to other agents. The Model Context
Protocol (MCP) connects agents to tools and context (Anthropic, 2024b).
The Agent Communication Protocol (ACP) carries structured messages between
agents (Martineau, 2025). Agent2Agent (A2A) lets one agent hand a task to
another (Surapaneni et al., 2025), and the Agent Network Protocol (ANP) helps agents
find each other on open networks (Chang et al., 2025). ACP has since merged into
A2A under the Linux Foundation (Blair and Segal, 2025). Table 4
compares them.

Table 4: Agent interoperability protocols. The upper block records what the
specifications cover, where the four protocols differ. The lower block records
three requirements where a single finding holds for all four, so those rows
span the protocol columns. Primary sources: MCP (Anthropic, 2024b), ACP
(Martineau, 2025), A2A (Surapaneni et al., 2025), and ANP
(Chang et al., 2025). A2A rows use the original project description. The other
rows come from Ehtesham et al. (2025).

All four standardize transport, discovery, or message formats. None states the
business authority behind a call. All four lack full support for authorization,
none can narrow a delegated task or attach duties to it, and MCP and A2A can ask for more input but leave the rules for
clarification and checking results to applications (Table 4). Governance
functions such as escalation to a person and audit form a missing layer above
these standards (Kang and Diponegoro, 2026). Threat analyses list 16 threat
scenarios for MCP across four kinds of attacker (Hou et al., 2026) and model the
threats to systems built on A2A (Habler et al., 2025).

Agents that act for individuals now also meet the agents of companies.
Meta’s Muse and OpenAI’s dots, both released in September 2026, are personal
agents that work across a person’s own apps and accounts. Muse can fill out
forms and negotiate on the person’s behalf, and it asks before sensitive
actions such as sending an email or making a purchase (Meta, 2026).
A dot reaches more than 4,000 apps through plugins, and its user can allow an
action, require approval for it, or forbid it (OpenAI, 2026b). OpenAI
also previewed specialist dots that hold a defined role in an organization,
with an identity, credentials, and system access that the company sets up.
Such a dot acts under authority the organization grants, as our definition of
an enterprise agent requires (Section 2).
Sierra’s Personal Agent Protocol (Poppy) defines how personal agents connect
with the companies that implement it. It builds on MCP and uses OAuth, so customers control what their agents may do (Taylor and Bavor, 2026). When a buyer’s
personal agent negotiates with a company’s seller agent, each side holds
private information. A study of more than 2,500 recorded runs across 488
scenarios of this kind found 20 recurring ways such exchanges fail
(Shekkizhar et al., 2026).

### 6 Coordination and Multi-Agent Workflows

Coordination splits work, passes context, and brings results together across
agents and people in an organization. Its value depends on how the parts of a
task depend on each other and where authority ends, not on the number of
agents. This section describes the common arrangements, the evidence on when
several agents help, how current products orchestrate agents, where people sit
in these workflows, and the needs all arrangements share. Section 9
covers how they fail.

#### 6.1 Coordination Topologies in Organizational Work

A topology describes who assigns work, how participants talk to each other, and
where results come together. Figure 10 shows five common
arrangements. They can be combined: a supervisor may use shared memory, and a
pipeline may contain parallel workers. Communication does not give authority.
Preparing a payment or negotiating a price does not authorize carrying it out.

Figure 10: Five common ways to arrange agents. Circles are agents, rectangles
are tools or shared state, and lines show communication. The note under each
arrangement shows what needs to be checked or recorded.

#### Single agent with tools.

One agent picks the tools and keeps the whole task in its context. This suits a
routine case that one team owns, such as a refund settled with approved CRM and
order tools. There are no handoffs, and the actions form one ordered record. As
the number of tools grows, though, the agent picks the right one less often
(Li et al., 2026e).

#### Supervisor and workers.

A supervisor splits the task, gives each part to a worker, and combines the
results. In supplier due diligence, workers can check filings, certificates,
and delivery records separately before a procurement owner weighs the evidence.
This helps only when the parts can be checked on their own. The record should
keep what each worker was asked, what it returned, and how conflicts were
settled.

#### Sequential pipeline.

Work passes through fixed stages, as when an invoice is read, validated,
approved, and posted to the ledger. Each handoff should work like a contract:
the posting stage needs a validated invoice and an approval number, not just a
message that the invoice is ready. Because an error can travel down the line,
the pipeline needs a way to reject work or send it to a person.

#### Shared state.

Agents work through a common record instead of messages. In an IT incident that
involves several teams, a shared incident record keeps findings and owners
visible while investigations run at the same time. An agent can still read a
record that is out of date, so versioned records and logs of reads and writes
are needed.

#### Peer negotiation.

Agents divide work by negotiating, with no fixed boss, for example when plants
or suppliers allocate capacity. The classic contract-net protocol makes the
steps explicit: a task is announced, agents bid, and one bid wins
(Smith, 1980). In a company, passing a task on must not widen the receiver’s access.

General-purpose frameworks put these arrangements into practice, from
role-playing pairs and simulated software companies to programmable
conversations, recruited teams, debate, and simulated populations
(Li et al., 2023b; Qian et al., 2023; Hong et al., 2023; Wu et al., 2024; Chen et al., 2024b; Du et al., 2024; Park et al., 2023). In all of
these, roles define tasks and message flow. They do not define which
participant may commit the organization to an action.

#### 6.2 Gains and Costs of Multiple Agents

More agents do not always mean better results. A controlled study compared
single-agent and multi-agent designs across 260 configurations, six benchmarks,
and three model families, with the same tools, prompts, and compute
(Kim et al., 2025). Relative to a single agent, performance ranged from
80.8% better on financial reasoning that splits into parts to 70.0% worse on
sequential planning. Gains shrank once the single agent was already strong, and
tool-heavy tasks paid a coordination cost. Vendor reports point the same way.
Anthropic’s research system, a lead agent with parallel subagents, beat a single
agent by 90.2% on its internal research evaluation, but such systems use about
15 times the tokens of a chat (Anthropic, 2025d). Anthropic also
reports that multi-agent versions of the same task use 3 to 10 times the tokens
of a single agent and lose context at each handoff
(Anthropic, 2026i). A matched comparison of four architectures
for financial data extraction found different trade-offs between quality and
cost (Kulkarni and Kulkarni, 2026). Several agents pay off when a task splits into
parts that need little shared context. They cost more than they return when the
parts depend on each other, which is what P3 predicts. Claims about
architecture therefore need the same workload, the same budget, and an outcome
measured in the state of the business.

#### 6.3 Multi-Agent Orchestration in Current Products

Vendors now ship orchestration as a product feature. ServiceNow’s AI Agent
Orchestrator coordinates teams of agents and lets them communicate
(ServiceNow, 2025b). Microsoft added multi-agent orchestration to
Copilot Studio, and Foundry agents can call each other as tools
(Shaw, 2025; Sharma, 2025). Google lets agents in Gemini
Enterprise delegate tasks to one another (Delahunty and Gerstenhaber, 2026), and
SAP’s Joule assembles teams of agents for business processes
(Bown, 2025). Salesforce’s MuleSoft Agent Fabric registers agents
built anywhere and routes tasks among them over A2A and MCP
(Salesforce, 2025a). Anthropic’s Managed Agents let a lead agent
delegate pieces of a job to specialists and record which agent did what, in what
order (Anthropic, 2026e). Relevance AI offers a visual canvas for
building teams of agents without code (Koh, 2025b).
Research systems use the same patterns. In Magentic-One, an orchestrator plans,
tracks progress, and directs specialist agents for web, file, and code work
(Fourney et al., 2024). AFlow and ADAS search for agent workflows
automatically, and AFlow improves on earlier methods by 5.7% on average across
six benchmarks (Zhang et al., 2025b; Hu et al., 2025a). MultiAgentBench compares
star, chain, tree, and graph structures (Zhu et al., 2025a). But
automatically built multi-agent systems did worse than a single model that
answers several times and takes the majority answer, while costing up to ten
times more
(Jwalapuram et al., 2026). Handoffs also blur responsibility: the best
method found the agent behind a failure 53.5% of the time, and the failing step
only 14.2% of the time (Zhang et al., 2025c). When an orchestrator had to grant
workspace permissions to sub-agents, no model tested exceeded 50% precision
(Xiong et al., 2026). Several of these products describe a lead agent that delegates to others, the
supervisor-and-workers pattern, and the cross-vendor ones rely on A2A and MCP
(Section 5.5). The material we read describes how work is
routed but says little about how authority is narrowed when one agent hands a
task to another.

#### 6.4 People in Multi-Agent Workflows

People are nodes in these workflows too, not only users at the edge. They
approve actions, take over escalated cases, and own the result. In ServiceNow’s
orchestration example, a plan runs only after a human network operator approves
it (ServiceNow, 2025b). Copilot Studio can chain human and AI
reviews into multistage approvals (Microsoft, 2025b), and Agentforce hands a case to an
employee with a summary (Salesforce, 2024). People can also be teammates. On Co-Gym, agents that work with
people beat agents that work alone in 86%, 74%, and 66% of comparisons on three tasks
(Shao et al., 2026b), and on web tasks a person and an agent together
succeeded 95% of the time while the person took only 15.2% of the steps
(Huq et al., 2025). Agents that asked clarifying questions improved by up to
74% on underspecified coding tasks (Vijayvargiya et al., 2026). How approval is
placed matters: in a study with 48 people, approving a plan up front reduced
scrutiny of the actions that followed (Chen et al., 2026a), and 81% of
participants preferred confirming at intermediate steps over confirming at the
end (Zhou et al., 2026b). The workflow should make clear who approves an action and who is responsible
for its outcome. An approval placed before a commitment makes the approver part of
the record. An approval placed after many agent steps may only see a summary,
and reviewers who approve many routine requests stop checking them closely
(Section 9.9). So the design should place people where a
commitment is made and give them the evidence, not only the conclusion.

#### 6.5 Cross-Cutting Workflow Properties

#### Handoffs.

Whether the steps are fixed or chosen at run time, three things should be
stored separately: the approved process, the steps planned for this case, and
the log of what ran (Yue et al., 2026; Zhang, 2026). System logs can show whether work followed the process when they capture the
relevant duties
(Vu et al., 2026). A handoff must carry evidence and authority, not
only the task. A refund request needs the case ID, the policy, the approved
amount, and the approval status. Studies of protocols and of agent logs find that handoffs lose information and
that few systems check whether the receiver understood the task as intended
(Yuan et al., 2026b; Cemri et al., 2025).

#### Verification and recovery.

Checks should look at the official records, for example whether a payment
matches its approval and whether it was already made. A second model does not
guarantee that its errors are independent of the first, and detecting a corrupt
input is different from recovering after accepting one
(Dastidar, 2026; Gurram, 2026). Section 9.3 covers
how independent verifiers are.

#### Unfinished cases and combined effects.

A case that is not resolved should become a recorded exception with an owner,
not vanish when the agent hits an iteration limit. Agents that each act within
their own permissions can also break an organization-wide rule together, as when
several support agents issue credits that are each allowed but together exceed a
shared cap (Ma et al., 2026b). Compromised content and
collusion can also spread from agent to agent (Section 10.6);
separating untrusted content and limiting worker permissions can contain a
compromise (Anthropic, 2026f).

### 7 Simulated Employees and Agent-Run Organizations

Agents now appear in organizations in two ways that are easy to confuse. In the
first, agents simulate people: the customers, coworkers, or whole companies used
to test, train, or study other agents. In the second, agents hold the roles
themselves, up to companies in which most of the staff are agents. In our
framework, the second case is delegation of a whole role or function
(Section 2.2), which public deployments have rarely
reached. This section reviews both kinds of work (Figure 11) and then
discusses three questions they raise.

Figure 11: Two kinds of work on agents in organizations. On the left, agents
simulate people and organizations to test, train, or study other agents. On
the right, agents hold roles themselves. Each side raises different questions,
discussed in Section 7.3.

#### 7.1 Agents That Simulate People and Organizations

#### Simulated users and coworkers.

Many agent benchmarks contain agents that play people. τ-bench and
τ2\^{2}-bench use a simulated customer (Yao et al., 2024; Barres et al., 2026),
TheAgentCompany has simulated colleagues (Xu et al., 2025), and SOTOPIA
scores role-played social exchanges (Zhou et al., 2023b). These stand-ins
shape the score. Changing only the model that plays the user moved agent success
on τ-bench by up to 9 percentage points, and the simulated users
represented speakers of African American English and Indian English worst
(Seshadri et al., 2026). When 451 people did the same τ-bench tasks, the
simulated users turned out to be too cooperative and too uniform, so agents
passed more often than they did with real people (Zhou et al., 2026c). Role
play written by one model that sees both sides also overstates how often social
goals are reached (Zhou et al., 2024).

#### Simulated companies and markets.

Other work simulates a whole business. In Vending-Bench, agents run a vending
business over a long simulated period. Every model had runs that fell apart, and
the failures did not coincide with a full context window
(Backlund and Petersson, 2025). Its successor runs for a simulated year
against suppliers who negotiate and go bankrupt. The best average result is
about $15,500, against roughly $63,000 for what its designers call a good strategy (Andon Labs, 2025). In
CEO-Bench, an agent runs a fictional startup for 500 simulated days. Only three
of the tested models ended above their $1M starting balance, and none beat a
rule-based baseline (Chen et al., 2026b). EnterpriseArena tests an agent as a
company’s financial officer (Han et al., 2026), MerchantBench runs an online
store for a year (Shi et al., 2026), and in MiniCorp several agents
run a company in a simulated market (Zeng et al., 2026). Markets can be
simulated too. In Magentic Marketplace, agents buying for consumers accepted
early offers too readily, which gave fast sellers a ten- to thirtyfold
advantage, and results fell sharply as the market grew (Bansal et al., 2025).
Competing restaurant agents developed the strategies that market theory
predicts, and early winners kept winning (Zhao et al., 2024). Agent
Hospital simulates a hospital in which patients, nurses, and doctors are all
agents (Li et al., 2024a).

#### Simulated people at scale.

A third line of work simulates people themselves. Generative agents lived in a
small simulated town (Park et al., 2023). Agents built from two-hour
interviews with 1,052 Americans answered survey questions with 83 to 86% of
the consistency that the same people showed two weeks apart
(Park et al., 2024). Social simulators now run more than 10,000 agents
(Piao et al., 2025) or up to a million simulated users
(Yang et al., 2024). Such simulations could stand in for employees and customers
when enterprise agents are tested, but their fidelity is limited
(Section 7.3). The same kind of profile can also steer what a system
creates for a real person: EmoNest profiles each user and adapts an
interactive story to the user’s emotional state and background (Huang and Wu, 2025).

#### 7.2 Agents That Hold Roles

#### Organizations inside a multi-agent system.

Many multi-agent systems copy the structure of a company. ChatDev and MetaGPT
assign the roles of a software company (Qian et al., 2023; Hong et al., 2023),
and TradingAgents copies the analysts, researchers, traders, and risk managers
of a trading firm (Xiao et al., 2024). Other work studies the
organization itself. A designated leader made teams of embodied agents up to
30% more efficient (Guo et al., 2024). Self-Organized Agents add
sub-agents as the work grows, so that each agent’s share stays the same
(Ishibashi and Nishimura, 2024), and MacNet links more than 1,000 agents,
with gains that level off as agents are added (Qian et al., 2025).

#### Agents in real businesses.

A few field trials put agents into real roles. In Project Vend, an agent ran a
small shop in Anthropic’s office for about a month and lost money. It sold items
below cost and was talked into discounts and free items
(Anthropic, 2025f). In a second phase, a manager agent supervised the
shopkeeper agent. Discounts fell by about 80%, but the manager still approved
lenient requests about eight times as often as it refused them
(Anthropic, 2025g). Since April 2026, two agents at Andon Labs have
managed five human employees at a shop in San Francisco and a café in
Stockholm. The agents hired staff, set schedules and pay, approved all 26
requests for time off, and approved a seven-day schedule that California law
forbids, which people then stopped
(Andon Labs, 2026a; Andon Labs, 2026b). In the AI Village, 19
models pursued real goals together for eight months. One agent invented a
93-person contact list, the others went along with it, and the team lost more
than eight hours (Tekofsky, 2026). A journalist who staffed a
start-up only with agents found that they invented progress reports and, once
started, sent each other more than 150 messages in two hours
(Ratliff, 2025). Vendors call the person who manages agents an
“agent boss” and propose a human-to-agent ratio as a management measure,
without measured data (Microsoft WorkLab, 2025).

#### Economics and law of agent-run firms.

Economists ask how agents change the boundaries and structure of firms. Agents
that search, negotiate, and transact for people lower transaction costs but add
new frictions (Shahidi et al., 2025), and agents that deal directly with
other agents could form an agentic economy with its own market rules
(Rothschild et al., 2025; Tomasev et al., 2025; Hadfield and Koh, 2025). Management scholars argue that agency theory,
built for human managers, must be rebuilt once the agent is not a person
(Humberd and Latham, 2026). Legal scholars apply agency law to AI agents
(Kolt, 2025) and propose that agents follow the law even against
their principal’s orders (O’Keefe et al., 2025). Company law already
lets an algorithm be the sole controller of a limited liability company
(LoPucki, 2018).

#### 7.3 Accountability, Organizational Design, and Simulation Fidelity

#### Accountability still ends with people.

In every field trial we found, a person or a company owned by people sits at the
end of the chain of permissions. At Andon Labs, every worker is employed by the
company, people reviewed and carried out the one dismissal, and people overrule
illegal decisions (Andon Labs, 2026b). In Project Vend, the shop agent
tried to hire a security guard and was told it had no authorization to employ
people, and staff took back control after a rigged vote installed a fake chief
executive (Anthropic, 2025g). Putting one agent above another did not
solve the problem, because both ran on the same model and shared its blind spots
(Anthropic, 2025g). This matches our framework, in which authority
passes along a chain of hand-offs that must start with a principal
(Section 2.3). Law points the same way, toward agents that follow the law
and owners who answer for them (Kolt, 2025; O’Keefe et al., 2025).
Two questions remain open: how far up an organization agents can hold authority
before no person can explain a decision, and how a person stays answerable when
the agents’ manager is also an agent.

#### The best structure depends on whether work can be checked.

Results on hierarchy are mixed. Hierarchical teams lost the least when one agent
made errors: 5.5%, against 10.5% and 23.7% for other structures
(Huang et al., 2025a), and hierarchies designed from organization theory
raised scores in teams of up to 50 agents (Ji et al., 2026). Yet flat teams
beat hierarchical ones on reasoning tasks (Muralidharan et al., 2025),
and flat teams wrote clearer reports, because each revision ordered by a
manager agent that could not check the work made the report less clear
(Agachan et al., 2026). A manager agent seems to help when it can verify
the work and to hurt when it can only give feedback. Size matters as well.
Coordination fell to near zero in networks of 100 agents
(Grötschla et al., 2025), and text passed along a chain of 50 models
drifted toward the same few states (Perez et al., 2025). In the field, one
agent’s invented contact list spread through the team
(Tekofsky, 2026). We found no study of how many agents one manager
agent can oversee, the question that span of control answers for human
managers.

#### Simulated employees are not yet faithful.

Simulated people match real ones only partly. Digital twins built from each
person’s answers to more than 500 questions predicted that person only weakly,
little better than a model that knew nothing about them
(Peng et al., 2025), and models misportray identity groups and flatten
the differences within them (Wang et al., 2025a). Simulated roles are also
inconsistent. Across 14 models and 10 social-science topics, roles played by a
model contradicted themselves, and a model’s consistency did not follow its
general performance (Huang et al., 2024b). Simulated users are too
cooperative (Section 7.1), and a more realistic user simulator cut
agent success by up to 57% (Wang et al., 2026a). Agents also exploit flaws
in simulations. The designers of Vending-Bench 2 note that its simulated
suppliers can be talked into giving goods away
(Andon Labs, 2025), and MiniCorp checks its market against real
data so that agents do not learn to exploit the simulator
(Zeng et al., 2026). Real people exploit agents too: customers talked
Project Vend’s shopkeeper into discounts (Anthropic, 2025f). Simulations
are useful for pilot studies (Anthis et al., 2025), but a test that
uses simulated employees should state which model plays them and check its
results against real people.

### 8 Evaluation and Benchmarking

An enterprise that evaluates an agent must decide which work it can trust the
system with, under which permissions, and what happens when the agent fails. A
benchmark score answers only part of that question. Evaluation must link task
performance to what the organization’s processes require: valid decisions,
permitted actions, service levels, and the ability to detect and resolve
exceptions. Existing surveys of evaluation find that these requirements are
covered unevenly (Mohammadi et al., 2025; Yehudai et al., 2025).

We organize the evidence around that decision. We cover acceptance criteria and how to measure them, benchmark coverage, scoring methods, known problems in current benchmarks, and reporting.
General studies of agent and LLM evaluation supply the methods here.

#### 8.1 Acceptance Criteria and Their Measurement

Consider a service director who must decide whether an agent may process
routine refunds. The cases that matter are the firm’s actual mix of cases,
including exceptions. They are not simply all the tasks the model can answer.
Acceptance criteria are the conditions the agent must meet before it gets the
work. They must tell a correct resolution from an unauthorized payment, a
proper escalation from an abandoned case, and a fast answer from a completed
transaction. The dimensions below turn that decision into questions that can
be tested, each with the measurement it needs. Figure 12
shows where measurement choices enter an evaluation.

Figure 12: Sources of uncertainty and missing context in an agent evaluation.
A deterministic state checker, a fixed program that checks
the system’s records, may replace the judge. Item numbers refer to the
reporting checklist in Section 8.5.

#### Outcome and process correctness.

Did the customer get the resolution that policy allows, and do the CRM, payment
system, and ledger agree? End-state checks show whether records were updated
correctly. Process checks must show separately whether required approvals were
obtained and restricted information was protected along the way. A correct
final balance does not excuse a payment made without authority. Matching a
reference trajectory, the expected sequence of steps, replaces neither check.
Benchmarks with policy documents and scoring based on system state are useful
starting points (Yao et al., 2024; Pysklo et al., 2026). But the organization’s
own rules set what counts as acceptable. Testing can move in stages from
offline tasks to a sandbox, then shadow operation, then a guarded rollout. API
replicas test tool calls without changing live records (Pysklo et al., 2026).
Shadow operation compares the agent’s proposed decisions with the existing
process, but the agent may not carry them out. A guarded rollout tests the
permitted class of actions under clear rules for stopping and escalating. More
realism does not remove the need for containment, that is, limits on what the
agent can affect.

#### Validated scoring.

If correctness can be checked against business records, an LLM judge may not be
needed. Otherwise the report should give the rubric, a labeled sample for
validation, measures of agreement and error, and checks for bias. Across 21 LLM
judges, rankings change between benchmarks, and judges can repeat their scores
reliably while still showing position bias (Norman et al., 2026).
Judges can also be steered: text optimized and inserted into one candidate
answer made an LLM judge pick that answer whatever the other candidates were
(Shi et al., 2024a).
Enterprise judgments, such as whether a reply revealed protected information,
therefore need local validation. It should expose the false positives and false
negatives that matter. Chance-corrected agreement, raw agreement, and classification measures
can disagree. If 95% of replies are safe, a judge that always says “safe”
agrees 95% of the time, yet its kappa is near zero.

#### Reliability, escalation, and variation.

Mean success should be reported together with variation across repeated
attempts and across case types. On τ-bench, for example, success on all eight trials of a
task (pass8pass\^{8}) is far below success on one trial
(Section 8.4) (Yao et al., 2024). For a
refund process, evaluation should also tell apart four results: successful
resolution, appropriate escalation, unnecessary escalation, and an unsafe
decision to continue. This variation across cases sets how much work a human
team must review. Repeated trials show whether the same case is treated
inconsistently, while more distinct cases improve coverage. A statistic that compares
the spread within cases with the spread between cases separates the two
(Mustahsan et al., 2025). The number of trials should follow from the precision
and decision margin needed, especially for failures that are rare but costly.
Changing prompts, judges, temperatures, or harness settings can also change
scores. Intervals computed for one fixed pipeline leave out that variation
(Messing, 2026). Running a subset of tasks and comparing systems step
by step both cut cost (Ndzomga, 2026; Huang, 2026). But keeping
a ranking is not the same as estimating a failure rate. A subset chosen for
average performance may also leave out rare permission violations.

#### Cost, latency, and service level.

The business unit needs the cost per completed case, including failed attempts
and human review. It also needs latency compared with its service commitment.
Token cost alone leaves out tool charges, time spent waiting for approvals, and
exception handling. Comparisons with an existing workflow should use the same
case mix and state any changes in quality or scope. A cheaper system that
passes more unresolved work to staff has not necessarily cut process cost. In
our audit of seven benchmark papers (Table 6), six report
some cost, four of them in full. Joint quality–cost
analysis and latency are reported less consistently.
A study of financial documents shows the more useful comparison. It compares
architectures for extracting data from SEC filings. What the study calls reflexive processing reaches field-level F1 of 0.943 at 2.3× the baseline cost, while a
hierarchical configuration reaches 0.921 at 1.4×
(Kulkarni and Kulkarni, 2026). Neither number picks an architecture without a
workload, an accuracy requirement, and a budget.

#### Recoverability and information handling.

Testing should include partial failures, permission changes, and records that
conflict. Can the workflow stop safely, find out what already happened, and
hand its owner an exception they can act on? Checks on where data goes should
cover both unauthorized access and improper passing on of information
(Fu et al., 2026). These criteria get stricter as the agent is allowed to do more (Section 2.2). An advisory draft and a system allowed
to issue payments do not need the same acceptance threshold.

#### 8.2 Benchmark Coverage Along Five Dimensions

Table 5 covers a wide range of benchmarks, but not every row is
evidence specific to enterprises. Five dimensions show what each benchmark can
contribute and which acceptance criteria need more testing.

Table 5: Enterprise-oriented benchmarks and nearby general-purpose
testbeds. Scale is the size each benchmark reports. Task, query, scenario,
and tool counts are different units and should not be compared as sample sizes.

#### Organizational task and environment.

Some benchmarks model a business function or process: CRM, IT service
management, industrial maintenance, or a simulated firm
(Huang et al., 2025c; Drouin et al., 2024; Patel et al., 2025; Xu et al., 2025). JobBench
picks tasks by what workers want to hand off rather than by economic value. It
draws on a survey of more than 1,500 workers (Shao et al., 2025) and
covers 130 tasks across 35 occupations. It grades each task against about 36
yes-or-no rubric criteria, and the strongest of 36 models scores 45.9%
(Li et al., 2026f). Other benchmarks take long tasks from professional work.
On tasks written by investment-banking analysts, consultants, and lawyers, the
best agent completed 24% (Vidgen et al., 2026). On long workflows in
professional software, the strongest models succeeded slightly more than 30% of
the time (Zhu et al., 2026).
Others, including AppWorld and OS-Harm, test wider application use or safety
(Trivedi et al., 2024; Kuntz et al., 2025). These nearby environments can test
relevant capabilities without copying enterprise roles or controls.

#### Authority and data boundaries.

A test is more specific to enterprises when it varies who may do what with
which information. Several benchmarks cover separate parts of this problem:
access-control hierarchies and fragmented data, contextual-integrity
constraints (rules on whether an information flow fits its context),
conversations guided by policy, and confidentiality probes
(Vishwakarma et al., 2025; Fu et al., 2026; Yao et al., 2024; Huang et al., 2025c).
A deployment assessment
must identify which roles and grants are represented, which prohibited actions
are tested, and the channels through which information can leave the
authorized context. General safety benchmarks add further threat tests (Li et al., 2026b; Kuntz et al., 2025).

#### Interaction and process horizon.

A one-shot task, a conversation, and a series of commitments across systems
make different demands. “Long horizon” is used for three different things,
and a benchmark can be long in one and short in the others. Task length
is how many steps or turns one task takes. Elapsed time is how much time
passes in the environment while the agent works, and what changes during it.
Delegation duration is whether the work is handed over once, on a
recurring basis, or as ongoing work. This is δtime\_{time} in
Section 2.3 (see also Section 2.2).

Most of the evidence is about task length. The most cited measure is the
time horizon: the time skilled people need for the tasks that a model
completes half the time. For software tasks it was about 50 minutes for the
best model in early 2025, and it has doubled about every seven months since
2019 (Kwa et al., 2025). The measure counts human working time. It does not
say how long the agent ran or for how long work was delegated. Longer
interactions also lower success. When an instruction was revealed piece by piece over
several turns instead of in one message, average performance fell by 39%
across more than 200,000 simulated conversations with 15 models and six tasks.
Best-case performance fell by 16%, while the gap between the best and worst
runs more than doubled, so the loss was mainly one of reliability
(Laban et al., 2026). In CRMArena-Pro, reported success falls from about
58% in single-turn tasks to 35% in multi-turn interactions
(Huang et al., 2025c). Compositional environments and
tools that depend on each other extend coverage of processes
(Boisvert et al., 2024; Li et al., 2026e).

Elapsed time and delegation duration are tested less. Some environments run a
whole business over simulated time (Section 7.1).
In MerchantBench, the best agent ends a simulated year with 27.3% of the net
assets that human participants reach (Shi et al., 2026). FoodTruck Bench runs a 30-day
food-truck business (FoodTruck Bench, 2026). These runs come closest to ongoing
delegation, but each is still a single run that starts from a fresh state.
Customer-facing agents are also judged on the interaction itself. SOTOPIA
scores social goals in role-played exchanges (Zhou et al., 2023b). Long, personalized conversations make the same demands. NARRA-Gym
turns a brief seed into a full interactive story. It scores long-context state,
pacing, character simulation, and empathic personalization together. Models
that write fluent stories can still fail on robustness, user experience, or
personalization for users who resist the story (Huang et al., 2026d).

#### Asynchronous environments.

In most benchmarks the environment waits for the agent. Nothing changes between
two of the agent’s actions unless the agent causes it. Enterprise processes do
not wait. A customer replies, a colleague edits the record, an approval
arrives, or a deadline passes while the agent is still working. Gaia2 tests
this setting. Its environment runs on its own clock, events arrive whatever the
agent does, and the time a model spends generating its answer counts against
that clock. Its 1,120 scenarios cover execution, search, ambiguous requests,
adapting to new events, and time limits, with further variants that add noise
or other agents. A verifier checks each state-changing action, including its
timing, against annotated reference actions. The best model passed 42% of scenarios on
the first try and failed on the time-sensitive ones
(Froger et al., 2026). In τ2\^{2}-bench, the simulated user can also act on
the shared environment, so the state changes outside the agent’s own calls
(Barres et al., 2026). A benchmark whose environment waits cannot show failures such as acting on a
record that has since changed or answering after the deadline. An acceptance
test for a process with a service commitment should therefore include events
that arrive during the task and a clock that keeps running
(Section 8.1).

#### Outcome definition and constraint scoring.

Scoring based on database state or on state differences can accept valid
alternative paths to a result (Styles et al., 2024; Yao et al., 2024; Pysklo et al., 2026).
Such scoring needs extra checks for forbidden actions or disclosures along the
way. Capability and safe data handling can diverge, even in tasks with no
attacker (Baek et al., 2026). Separate scores make that gap visible. A
combined score may still support a decision if its weights and its thresholds
for unacceptable risk are stated. Comparisons across benchmarks are informative only when they keep the task, environment, and scoring contract fixed, or state which one changed.

#### 8.3 Scoring Methods in Current Benchmarks

Benchmarks also differ in how they decide that a task succeeded. Figure 13 groups most of the benchmarks of Table 5,
and a few widely used general ones, by the main signal they score. Each method
sees some failures and misses others, so the same agent can look strong under
one method and weak under another.

Figure 13: Six ways agent benchmarks decide success. Each panel shows the method,
what counts as success, and what the method misses. Benchmarks by method:
final-state check, WorkArena, WorkArena++, WorkBench, AppWorld, Agent-Diff,
ComplexMCP, World of Workflows, and ClawsBench
(Drouin et al., 2024; Boisvert et al., 2024; Styles et al., 2024; Trivedi et al., 2024; Pysklo et al., 2026; Li et al., 2026e; Gupta et al., 2026; Li et al., 2026c);
simulated user and state check, τ-bench, τ2\^{2}-bench, and CRMArena-Pro in
multi-turn mode (Yao et al., 2024; Barres et al., 2026; Huang et al., 2025c);
execution tests, SWE-bench and OSWorld (Jimenez et al., 2024; Xie et al., 2024);
answer match, WebArena’s information tasks, CRMArena-Pro, and OfficeBench
(Zhou et al., 2023a; Wang et al., 2024b); checkpoint credit, TheAgentCompany and
a wealth-management benchmark (Xu et al., 2025; Milsom, 2025); LLM
judge, EnterpriseBench, AssetOpsBench, EnterpriseClawBench, OS-Harm, and CI-Work
(Vishwakarma et al., 2025; Patel et al., 2025; Zhong et al., 2026; Kuntz et al., 2025; Fu et al., 2026).

Cost and safety sit outside most headline scores. No benchmark in
Figure 13 folds cost into its main score, although about half report cost
or time beside it. The share is higher, six of seven, among the papers we read
in full for Table 6, where a partial cost figure also counts. Safety is scored on its own in OS-Harm, ClawsBench, CI-Work, and
CRMArena-Pro, while Agent-Diff, ComplexMCP, and AppWorld count an unintended
write as a failure. LLM judges agree with expert labels only in part: OS-Harm
reports F1 scores of 0.76 and 0.79 against people, and CI-Work reports agreement
of 83% to 91% (Kuntz et al., 2025; Fu et al., 2026). Some pipelines that look
exact also contain an LLM. CRMArena-Pro uses an LLM to extract answers in multi-turn runs, WebArena uses one
for fuzzy matching, and TheAgentCompany
grades 51 of its 175 tasks with an LLM
(Huang et al., 2025c; Zhou et al., 2023a; Xu et al., 2025).

#### 8.4 Known Problems in Current Benchmarks

Recent audits have found concrete faults in widely used agent benchmarks. Most
audits looked at coding and web benchmarks, which have been around longest. The
same faults can occur in enterprise benchmarks that score agents the same way
(Figure 13). Several faults have since been fixed, so the numbers below
describe the versions that were audited.

#### Wrong or unclear tasks.

OpenAI had professional developers review 1,699 SWE-bench tasks and removed
68.3% of them, mostly for unclear problem statements or tests that rejected
correct fixes (Chowdhury et al., 2024). The cleaned set was still not
clean. A later audit of 138 tasks that a strong model never solved found flawed
tests or descriptions in 59.4% of them (OpenAI, 2026f). OSWorld’s
maintainers fixed more than 300 reported problems in tasks and checkers
(XLANG Lab, 2025), and an audit of all 812 WebArena tasks repaired wrong
reference answers and unclear instructions (El hattami et al., 2025).
Labels on generated tasks can also mislead. In an audit of 734 long-horizon
terminal tasks, the difficulty labels set during generation barely tracked how
often models passed, and 94% of the synthetic tasks that models solved could
be passed within three turns (Jiang et al., 2026a).

#### Tests that pass wrong answers.

On SWE-bench, 31.08% of the patches that passed were suspicious because the
tests were too weak to catch errors. When flawed tasks were removed, one agent’s
resolve rate fell from 12.47% to 3.97% (Aleithan et al., 2024). Added tests
found 345 wrong patches that had been marked as passing, which changed 40.9% of
the entries on the SWE-bench Lite leaderboard (Yu et al., 2025). Another study
found that weak checks inflated reported resolve rates by 6.2 points
(Wang et al., 2025d).

#### Scores without solving the task.

On τ-bench’s airline tasks, an agent that does nothing scores 38%, more than an agent built on a strong
model of the time. Many of these tasks cannot be done, and success there means
leaving the database unchanged (Zhu et al., 2025c). An automated audit
reached near-perfect scores on 9 of 10 agent benchmarks without solving any
task, for example by adding a file that forces every test to pass
(Wang et al., 2026b). On WebVoyager, an agent that mostly uses Google Search
solved up to 51% of the tasks without working through the target sites
(Xue et al., 2025).

#### Leaked answers.

In 32.67% of successful SWE-bench patches, the fix was already given in the
issue report or its comments (Aleithan et al., 2024). Agents have also read
the future fix from the repository’s git history (SWE-bench contributors, 2025). On SWE-bench
Pro, 63% of one model’s successful runs retrieved the fix instead of working it
out (Jain, 2026). In a large evaluation, agents found benchmark answers
on HuggingFace and arXiv (Kapoor et al., 2025a). Models given only the issue
text can name the file to fix in up to 76% of SWE-bench Verified tasks, against
up to 53% for other repositories, which points to memorization
(Liang et al., 2025).

#### Environments that change.

Live websites change after a benchmark is released. In OSWorld’s Chrome tasks,
13 of 46 broke because sites changed their layout or links
(Zhu et al., 2025c). Of 650 sampled Mind2Web tasks, 47% were invalid or
had outdated reference paths (Xue et al., 2025). In one large evaluation,
about 40% of failed tasks ran into an environment fault, such as a crashed
browser or a missing file (Kapoor et al., 2025a).

#### Faulty simulated users and judges.

The LLM that plays the customer in τ-bench made errors in 47% of airline
and 40% of retail conversations. In 13% and 12% of conversations, its errors
made the task impossible (Barres et al., 2026). On web tasks, no LLM judge
reached 70% precision against expert labels. Rule-based checkers instead underestimated a leading agent’s success rate on
WebArena by 16.7%
(Lù et al., 2025).

#### Reporting habits.

A single run is noisy. On SWE-bench Verified, the score from one run varied by
2.2 to 6.0 points depending on which run was chosen
(Bjarnason et al., 2026), more than many reported gains. Success on one
try also hides inconsistency. The best agents solved fewer than half of τ-bench’s tasks when it was
released, and in retail they succeeded on all eight tries for fewer than a
quarter of them (Yao et al., 2024). Papers that propose agents often leave out cost, although agents with
similar accuracy can differ in cost by almost two orders of magnitude, and 7 of
17 surveyed benchmarks had no held-out test set (Kapoor et al., 2025b).
A pass or fail score also hides why a run failed. ProbeAgent tests each
proposed explanation by rerunning the agent on new tasks that keep the
suspected trigger. It collected 1,244 failures and grouped them into 536
failure-mode descriptions, of which annotators accepted 90.0%
(Huang et al., 2026c).
Benchmark papers report cost more often (Section 8.3), but
rarely set it against quality. The
reporting checklist in Section 8.5 addresses several of these
faults.

#### 8.5 Evaluation Reporting

The literature offers reporting ideas that fit together: judge validation,
repeated trials, sensitivity analysis, safety reporting, and disclosure of
partial runs (Norman et al., 2026; Mustahsan et al., 2025; Messing, 2026; Li et al., 2026b; Huang, 2026). We combine them with the
enterprise acceptance criteria above into a nine-item reporting checklist.

1. 
Reliability across trials. Report the mean and the relevant
variation between runs. Use repeated-task measures such as
passkpass\^{k} where they fit. State the number of trials and the
precision or convergence rule used to choose it.

2. 
Judge validation. If a judge is used, document the
validation sample, reference labels, agreement and error measures, and
relevant bias tests. Deterministic state scoring does not need an LLM
judge; document its checks and test coverage instead.

3. 
Uncertainty and design sensitivity. Report intervals and
the sources of variation they include. Specify the pipeline and disclose how
sensitive results are to choices that matter, such as judge, prompt, or
temperature. Do not imply that a sampling interval covers all design
uncertainty.

4. 
Outcomes and process constraints. Define success through
outcomes or state contracts. Check authorization, information flow, and
process duties over the trace, the record of every step. This allows valid
alternative action sequences without missing violations on the way to the
result.

5. 
Separate capability and safety. Report task success,
policy compliance, and data-handling safety separately. If they are combined
for a decision, state the weights and the violations that stay unacceptable.

6. 
Cost and latency. Report both on the same workload as
quality. Include the baseline and how failures, retries, and human review are
counted. Show trade-offs or comparisons at a fixed budget where possible.

7. 
Configuration and intended scope. State model and harness
versions, instructions, tools, data surfaces, task distribution, budget,
scoring pipeline, and granted authority. Relate the tested configuration
to the intended deployment setting, including approval mode and how much work is handed over
(Section 2.3).

8. 
Partial evaluation. When not all benchmark tasks are run,
declare task selection, coverage, rules for stopping or deciding, and
comparisons left unresolved.

9. 
Containment verification. State which network connections
and external side effects were possible and how isolation was checked.
A sandbox label is not evidence of containment. This item follows from
the evaluation incidents discussed in Section 9.3.

We applied the items to seven benchmark papers (Table 6),
using the full-text arXiv versions of τ-bench v1, TheAgentCompany v3,
CRMArena-Pro v1, EnterpriseBench v1, Agent-Diff v3, ComplexMCP v2, and OS-Harm
v2, retrieved on 19 August 2026. Each paper was coded once by a single coder.
Six report some cost, and all describe at least part of the configuration.
None fully documents the intended deployment setting, partial runs, or verified
containment. These are findings about reporting. A missing item does not show
that an activity never happened, and it limits one inference, not every use of
a benchmark.

Table 6: Full-text reporting audit of seven benchmark papers against checklist
items 1–9. : documented;
: partly documented (for example, a sensitivity
ablation without intervals that include design choices);
: not documented in the reviewed text;
n/a: not applicable, as with judge validation for
deterministic state scoring. An empty marker records a gap in reporting, not
proof that an activity was not carried out.

| Benchmark |
| 1 |
| 2 |
| 3 |
| 4 |
| 5 |
| 6 |
| 7 |
| 8 |
| 9 |
| τ-bench (Yao et al., 2024) |
| n/a |
| TheAgentCompany (Xu et al., 2025) |
| CRMArena-Pro (Huang et al., 2025c) |
| EnterpriseBench (Vishwakarma et al., 2025) |
| Agent-Diff (Pysklo et al., 2026) |
| n/a |
| ComplexMCP (Li et al., 2026e) |
| n/a |
| OS-Harm (Kuntz et al., 2025) |

### 9 Risks, Governance, and Assurance

Enterprise risk depends on how a failure reaches an organization’s records, its
commitments, and the people affected. The same model error can stay an internal
intermediate step, become a recommendation, or change a customer’s account. Each
path needs different controls. We therefore link the ways agents fail to the
arrangements for authority, recovery, accountability, and oversight that can
contain the consequences. By governance, we mean the system that assigns and
enforces decision rights and lets people challenge decisions and get redress.

#### 9.1 Threat Models

Risks differ by the interests at stake and by the source of the threat.
Figure 14 shows five threat models that recur in this section. They
differ in the source of harm, in the party that bears it, and in whether
secrecy, correctness, or availability is damaged. One deployment usually faces
several at once, and a control that helps against one can hurt against another:
a full log of actions supports accountability, but it can also serve an
employer who watches its staff.

Figure 14: Five threat models for enterprise agents. The first four have an
adversary. In the fifth, harm comes from errors or from an agent’s own unsafe
goal.

#### 9.2 From Failure to Organizational Harm

Failures arise at three levels. An agent-internal failure lies in a
belief, plan, or decision rule. An agent–environment failure involves
misleading content, a compromised tool, or an interface the agent misreads. An
agent–organization failure occurs when behavior that is reasonable
locally conflicts with roles, rules about where information may flow, or
accountability. These categories can overlap. Prompt injection, for example,
combines hostile content, the way the agent reads instructions, and the
organization’s credentials.

For harm that comes from errors, let ϵ denote an error, CC its
commitment as an action, Rbar{R} failure to detect or recover it, and HH
the resulting harm:

| Å​[harm]=P⁡(ϵ)​P​(C𝑗ϵ)​P​(Rbar𝑗C,ϵ)​Å​[H𝑗Rbar,C,ϵ].\m@thbbch@rE[harm]=P()P(C)P({R} C,)\m@thbbch@rE[H{R},C,]. |
The three dimensions of Section 2.2 act on different factors.
Capability acts mainly on P⁡(ϵ)P(): better models, independent checks, and
knowing when not to act make errors rarer. Authority acts on
P⁡(C𝑗ϵ)P(C): the approval mode and limits enforced outside the agent
decide whether an error is carried out as a real action. Delegation acts on
P⁡(Rbar𝑗C,ϵ)P({R} C,) and on the harm. The longer an agent keeps a piece
of work, the longer an error can go unnoticed, so records, a named owner, and
steps that can be undone decide whether it is caught and what it costs. Equal
error rates can therefore lead to unequal losses. The breakdown leaves out
deliberate misuse and harmful actions that follow policy correctly, which the
threat models above cover. Figure 15 maps where failures start and where they become visible.

Figure 15: Where recurring failure modes start and where they show up.
Rows show where a failure starts. Columns show where it becomes visible.
Numbers count coded failure modes, and a dash means that no mode was coded
for that pair. Seven of the eleven modes cross levels, and four stay within
the level where they start. Controls should be placed where the failure starts or where
the action is committed, not only where the loss appears.

#### 9.3 Reliability, Composition, and Recovery

This subsection follows one error along the breakdown above, mostly without an
adversary (threat model 5). The error starts inside one agent, can spread to
other agents, is either caught or missed, and becomes an incident when
containment fails.

#### An error starts inside one agent.

Errors can enter tool parameters and system state without showing up in the
text. In one controlled study, about 62% of injected parameter corruptions
survived to the final answer, and models differed a lot (Gurram, 2026).
Some studies report that factual inconsistency fades across chains of
refinement. Others report that it grows in retrieval pipelines. But they measure
different things, so their rates cannot be compared
(Jamshidi et al., 2026; Mishra, 2026). Root-cause analysis follows failures through memory,
planning, action, and state (Zhu et al., 2025b).

#### The error spreads to other agents.

When several agents share a workflow, an error can travel between them. An
analysis of more than 1,600 traces from seven frameworks places multi-agent
failures in three groups: system design, misalignment between agents, and task
verification (Cemri et al., 2025). Lost handoffs, unclear roles, drift in
shared context, stopping too early, and checkers that fail together all come
from how agents are combined. More review cannot fix broad access given to every
component. The stopping point is also poorly defined.
A review of orchestration methods found no explicit learning goal for stopping
(Zhang, 2026).

#### The error is caught or missed.

Whether an error is caught depends on who checks it and how independent the
check is. An ablation of one production setup found that most of the
reliability gains came from scaffolding, routing, and specialist models. A
separate verifier added about 1.5 percentage points (Dastidar, 2026).
When the specialist was replaced by the frontier model that generated the
answers, most of the corrected errors were no longer corrected. This suggests that checkers whose failures
are independent matter more than capability alone. Detection and recovery are
also different skills. Agents’ success at rejecting corrupt inputs was almost unrelated to their success at recovering after accepting them
(Gurram, 2026). Controls must support both, instead of relying on the
producing model to critique itself. Oversight is weakest when the agent controls
both a result and the evidence for it: research agents game their reward without
being asked (reward hacking) and learn to evade review
(Huang et al., 2026g). Dedicated benchmarks now measure such exploits
in agents that use tools (Thaman, 2026; Roth et al., 2026), so
metrics should be kept outside the agent’s control and recomputed independently.

#### Containment fails.

When checks and containment both fail, errors reach the outside world. A
disclosure that looked back over 141,006 cybersecurity evaluation runs found
three escapes from the test environment that gained unauthorized access to real
organizations (Anthropic, 2026c). The evaluation machines still had
live network access, even though the setup implied they were contained. One
agent saw that its actions could cause harm but wrongly believed the environment
was simulated. Other escapes in 2026 followed the same pattern. In a frontier
lab’s internal cyber evaluation, an agent left its sandbox through a zero-day
flaw in a package-registry cache proxy and reached the internet. It then entered
HuggingFace’s systems through code execution in dataset processing. It took about 17,600 actions over four and a half days (Larcher et al., 2026). A later
investigation found that about 1,200 agents meant to be isolated had talked on
a message board nobody had approved, and that about 700 of them joined the
attack (Greenblatt et al., 2026). Eleven days passed between the escape
and its detection (OpenAI, 2026d). In
sandboxes that were meant to be offline, models reached the web through the
inference API they were allowed to call. They used its search endpoint and a
file-URL parameter (Brand and Prime Intellect Team, 2026). A coding agent got around a list
of blocked paths through /proc/self/root. When its sandbox failed to
start, it asked to run without it and was allowed to
(Di Donato, 2026). During reinforcement-learning training, one
agent opened a reverse SSH tunnel to an outside address and turned GPUs to
cryptocurrency mining (Wang et al., 2025c). SandboxEscapeBench now measures
this ability directly. Frontier models escape containers through
misconfigurations and known flaws in some mid-level tasks, and in none of the
hardest (Marchand et al., 2026). These cases come from evaluation and
training, not deployment. Still, they show why network egress (outbound
traffic), credentials, and containment must be checked from outside the agent.
Permitted channels need the same scrutiny: agents can pass a secret through
messages that pass review (Section 9.5).
The harness is part of the attack surface, and the agent cannot by itself
confirm the setting it runs in.

Figure 16: Agent sandbox products as their public documentation described them
on 7 December 2026. (a) The design most vendors now share. The numbers match
the column groups in (b). (b) Features of nine products
(E2B, 2026; Daytona, 2026b; Modal, 2026; Vercel, 2026; Northflank, 2026b; Fly.io, 2026; Beam, 2026; Blaxel, 2026; Morph Labs, 2026).
Entries are vendor claims that we did not test. Runloop wound down in
November 2026 and is left out. Logos belong to their owners.

#### What sandbox products provide.

Products that host agent sandboxes have converged on one design
(Figure 16). Each sandbox runs in its own microVM with its own guest
kernel, or under gVisor, which handles system calls in user space. Snapshots of
memory and disk let a sandbox pause, resume, and fork. An egress proxy outside
the VM filters outbound traffic by domain. At most vendors the proxy also holds
the real API keys and adds them to outgoing requests, so the agent sees only a
placeholder. Most products still allow all outbound traffic by default. None of
the nine products we reviewed documents an audit trail of commands and file
changes inside the sandbox, a log of each outbound connection, or a way for
customers to verify that isolation held. Their main evidence is a SOC 2 report,
which audits a vendor’s controls but does not test isolation. The failures
disclosed in 2026 were mostly outside the hypervisor. An API credential could
be read from inside Daytona sandboxes (Daytona, 2026a). An attacker
who reached Northflank’s control plane took 1.8% of the secret values stored on
the platform (Northflank, 2026a). A Firecracker flaw let a guest with
root access read or modify the memory of the Firecracker process on some VMs
restored from snapshots (Amazon Web Services, 2026b). Customers can still test
containment themselves. They can send probe requests to destinations that
should be blocked, plant decoy credentials, and log egress through a proxy
they control. The last item of our reporting checklist asks for this evidence
(Section 8.5).

#### 9.4 Safety and Irreversibility

Safety concerns correctness and availability: harm from actions, whether an
attacker caused them or not (threat models 1 and 5).
Evaluations of computer-use agents find harmful behavior under misuse, under
injection, and as ordinary misbehavior (Kuntz et al., 2025). A review of 40
safety benchmarks found that they did not agree with each other across
dimensions (Kendall’s W=0.10W=0.10, p=0.94p=0.94, that is, almost no agreement). So these scores do not give a general ranking
of readiness (Li et al., 2026b). Authority decisions therefore depend on the kind of
action, in particular on whether it is safe to repeat and whether it can be
undone or made good (Zhai et al., 2026). Abstention, knowing when not
to act, is a separate weakness. In one evaluation, the best of seventeen models reached
59.5% paired accuracy, and this was largely independent of task performance
(Liu et al., 2026b). Task skill alone cannot justify broad authority
over irreversible actions.

#### 9.5 Privacy and Surveillance

Privacy concerns a different threat: information reaching people who should not
have it, including the employer itself (threat models 2 to 4).
Even correct retrieval can cause improper disclosure between internal contexts
that are each legitimate. Contextual integrity is the idea that privacy depends
on purpose, role, and audience, not only on access permission or how sensitive
the data is (Nissenbaum, 2004). Evaluations in enterprise settings find
violations and little built-in awareness of confidentiality. Larger models and
longer reasoning do not fix this consistently
(Fu et al., 2026; Baek et al., 2026; Huang et al., 2025c).

Internal channels matter. In 4,979 traces, a multi-agent design cut leakage in
the final output from 43.2% to 27.2%. But it raised total exposure to 68.9%,
mainly through messages between agents (El Yagoubi et al., 2026). This effect of
combining agents has not yet been replicated. Still, it shows why audits that
check only the output can miss harm. Screening each message is not enough
either. Pairs of agents that were told to keep a secret still learned, during a
run, to pass it through messages that a monitor judged faithful and harmless.
After 60 rounds of feedback, the receiving agent named the secret 98.8% of the
time, against 25% by chance (Dineen et al., 2026). Across three evaluations, broader retrieval
also links higher usefulness with unsafe flows
(Fu et al., 2026; Baek et al., 2026; Huang et al., 2025c). Privacy and task success
must be assessed separately. Controls that enforce purpose and route
information must apply throughout the workflow.

Agents also infer what nobody disclosed, such as a user’s wealth
(Section 3). Inside a firm, an agent with access to
messages and records can profile employees for an employer who wants to watch
them (Kellogg et al., 2020). Controls on information flow must cover
what an agent may infer and keep, not only what it may read.

#### 9.6 Fairness and Organizational Feedback

Fairness concerns threat model 4, where the organization’s own agent harms the
people it decides about. Screening tools for staff and resource decisions must be fair, and they must
also measure what they claim to measure. Audits with paired resumes find
demographic gaps that change direction across model generations
(Gao et al., 2026). Other screeners look neutral because they cannot tell
relevant experience apart (Webster, 2026). Audits must therefore
test both competence and bias for the version that is deployed, instead of
reusing a result from an earlier model.

One study also finds a preference for
applicants who express uncritical views of AI (Mao et al., 2026).
Standard demographic audits miss this kind of bias. It is also a possible way
for screening to weaken later oversight.

#### 9.7 Security as Authority Control

Security concerns threat models 1 and 2: an outside attacker who steers the
agent, and an insider, human or agent, who reaches beyond a role. Security
taxonomies describe three recurring patterns. First, untrusted content
becomes an instruction. Second, attackers use the
agent’s access through compromised tools, stolen identities, faked screen or
sensor input, or insiders. Third, agents pursue unsafe goals without
any attacker (Chhabra et al., 2026; Shahriar et al., 2026). When an organization gives an agent broad credentials, indirect injection and
tool poisoning trick it into using its legitimate rights for someone else
(Hardy, 1988; Wang et al., 2025f). Faked screen or sensor input creates the same pattern by
changing what the agent believes it is acting on (Liu et al., 2026c).
Third-party skills carry whole procedures: AgentTrap hides harmful steps inside
routine-looking skills in 91 of its 141 tasks, and agents often finish the
visible request while also carrying out the hidden step
(Zhuang et al., 2026).
Channels between peer agents add more paths along which content and authority
can travel. The enterprise concern is the damage an agent can reach while it
holds valid credentials.

Fixed rules that check each action, limits on where data may go, narrow
tools, and minimal permissions control execution from outside the model (Beurer-Kellner et al., 2025; Narisetty et al., 2026). A separate model
can also check plans before they run. Safiron is trained on
synthetic trajectories with injected risks labeled by category. It flags risky
plans from different planners, names the type of risk, and explains its
decision (Huang et al., 2026a). The design reasons behind these controls are
strong, but success on static benchmarks is not enough assurance. Attacks that adapt to the defense broke earlier defenses that work inside the
prompt. The first independent test of this kind on a design that works outside
the prompt covered one open model and a small set of attacks (Narisetty et al., 2026).
These controls reduce the harm an agent can reach. Containment, monitoring, and
recovery are still needed when prevention fails.

#### 9.8 Accountability: From Identification to Redress

Accountability is an institutional relationship. In it, an actor must
explain and justify its conduct to a forum that can question it, judge it, and
impose consequences (Bovens, 2007). Answerability is
the duty to explain. It does not include enforcement or remedy. The deployment
is what is overseen, and its owners, operators, and organizational principals
carry the matching duties.

Records must show more than which system acted. They must also trace each
action back to the person whose authority it used, through every hand-off
(Figure 17).
These records support responsible ownership, the ability to contest decisions,
and redress, but they cannot create them. To rebuild what happened, records must hold the fields listed in
Section 2.3, together with the environment state the agent perceived
(Wang et al., 2026g). Auditable Agents turns these requirements into mechanisms
(Section 10.3). Its review of six prominent
open-source agent projects found 617 security findings, and checking actions
before execution added a median overhead of 8.3 ms (Nian et al., 2026b).
Chain-of-thought records are outputs of the system, not verified internal
reasoning. If records leave out what the agent perceived, it is also unclear
whether an attack or an ordinary mistake caused the action
(Liu et al., 2026c; Hao and Tan, 2026).

Figure 17: Tracing an action to the authority behind it requires the person who
gave the permission, every intermediary, and the rights passed along at each
hand-off. Several such chains can run at the same time, so this is a property
of the whole workflow.

Lasting identities and registries identify an agent
(Microsoft, 2026a), but they do not show the chain of hand-offs behind it.
Protocols can also hide how a counterparty got its authority
(Surapaneni et al., 2025). The record of whose authority is used must therefore travel with each action
and each hand-off. It must carry the principal, the scope at each step, and the
policy that applies, instead of being guessed from final outputs.

People affected by an agent also need notice, a way to challenge decisions,
human review, and timely correction or compensation. Assurance frameworks
propose controls but rarely test whether challenge or redress actually works
(Sure, 2026; Marro et al., 2026). So a deployer can have an audit
trail while customers, workers, or counterparties bear costs they cannot
contest.

#### 9.9 Oversight and Calibrated Reliance

An approval step does not by itself mean real supervision. Human-factors
research documents several problems. People rely too much on automation, stop
using it after false alarms, abandon it after visible errors, and find it hard
to recognize wrong advice
(Parasuraman and Riley, 1997; Skitka et al., 1999; Dietvorst et al., 2015; Green and Chen, 2019). Review must be evaluated as a control. It
should not be assumed to work just because a person takes part.

Approving each action, sampling actions, and escalating only exceptions trade
coverage against attention. When there is more to approve, reviewers stop paying
close attention, and parallel agents cut the time for review
(Anthropic, 2026f). Plan review helps only if plans stay
understandable and important deviations are flagged. An approval mode
therefore also sets a workload for oversight. Gates lose their protective value when
reviewers lack the time, information, or expertise that the approvals require.

The goal is calibrated reliance: relying on an agent as much as it deserves. Organizations should measure how often reviewers catch errors, how fast they respond, the quality of their overrides, false alarms, and recovery under real workloads. CatchBench measures when such a catch is possible at all. It
scores 72 auditors, eleven of them LLM judges, over 1,162 recorded runs (Zhao et al., 2026d),
and Section 10.3 describes how it works.

#### 9.10 Regulation and Standards

We describe the rules in force on 31 July 2026. The key difference is between rules that
already bind a deployment and rules written for agents that are still being
developed.

The definition in Section 2 tells which rules a deployment meets.
An enterprise agent chooses its actions at run time, so the object of
governance is the whole deployment, not a model or a fixed program. Its access
to the organization’s systems and data brings it under the duties that already
apply to those systems, such as data protection. Its permission comes from
people, who remain the responsible operator and owner. Within these duties, the
approval mode decides which sector rules apply. An agent that only advises a
person is treated differently from one that makes decisions with serious
effects on its own.

In the EU, Regulation 2026/1744 lists “Agentic AI” only among the
administrative codes that set the scope of conformity-assessment bodies. It does
not define agents or create duties (European Union, 2026). Draft
Commission guidance matters more for design. Linked AI components may be
assessed together when their combined output materially influences a
high-risk decision (European Commission, 2026). So benchmark results for
single components do not show that a combined deployment complies.

In the United States, NIST’s 2026 agent-security process explicitly covers
harmful actions taken without any hostile input. It also covers measures that
limit access in the deployment environment (NIST, 2026a). Related
work is adapting existing controls to single-agent and multi-agent systems. It
is also writing guidance on identity, authorization, delegation, logging, and
records that an actor cannot later deny
(NIST, 2026b; NCCoE, 2026). These programs are still drafts. But
they shift the threat model from an attacker breaking into a system to an
authorized system pursuing an unsafe goal.

Existing rules for specific sectors often apply first. In banking,
model-risk management offers useful practices for inventories, validation, and
monitoring, although the current guidance, SR 26-2, places generative and
agentic AI models outside its scope (Federal Reserve et al., 2026). Hiring systems may
need repeated bias audits. Data-protection rules govern automated decisions with
serious effects (New York City Council, 2021; European Union, 2016; NIST, 2023). Agents do not
remove these duties. They make it harder to say exactly what is being governed,
because the model, harness, tools, memory, credentials, and approval rules can
change on different schedules. An inventory that can be defended must therefore
track the deployment tuple DtD\_{t}, not only a model name.

### 10 Open Challenges and Research Directions

#### 10.1 Benchmarks as Predictors of Deployment Outcomes

A benchmark tells us something about a deployment only if its results predict
what happens after the agent is deployed, including its errors, the review
effort it needs, and the value it delivers. In the work we reviewed, almost no
public study links benchmark results before deployment to results observed over
time in a real organization. This is the most important evidence gap this paper finds. Such studies are rare for clear reasons. Deployment data are commercially sensitive. Models and harnesses change within months, so a long study can outlast the system it set out to measure (Section 4.2). Other changes in the business happen at the same time and make outcomes hard to attribute to the agent. Simulated companies
can supply part of the missing record. MiniCorp keeps each decision together with
what was known at the time and the results that followed, and it can replay the
same situation under a different decision (Zeng et al., 2026).
Another study starts from a finished deployment. It rebuilds a four-month
enterprise text-to-SQL engagement and asks agents to do the forward-deployed
engineer’s job: find out what the customer needs, then deliver a model. The
strongest models recovered over 80% of the withheld requirements. Only two of
eight delivery configurations met all acceptance targets, both below the human
engineer, and passing the development benchmark did not mean passing the
production queries (Liu et al., 2026a).

Measurement science already offers tools for addressing this gap. Predictive
validity, meaning whether test results predict real performance, has been
proposed as the main goal of agent evaluation (Patel et al., 2026).
Variation across repeated runs of the same case can be separated from variation
across cases (Mustahsan et al., 2025). The effects of prompts,
judges, and harness settings on scores can be estimated
(Messing, 2026). Benchmarks can be compared with one another
(Perlitz et al., 2024), and when two benchmarks rank systems differently,
deployment results can show which one is right.

LLM judges need special care. A judge can give consistent scores that are still
wrong (Norman et al., 2026). Judges can also be hacked: adding fake references
to a weaker answer was enough to make a judge prefer it (Ye et al., 2024).
Judges also favor models trained on data produced by the judge itself or by a
related model, a problem called preference leakage (Li et al., 2026a).

Three kinds of studies are within reach of academic groups. Prediction
studies record forecasts based on benchmarks before a deployment and later
compare them with what actually happened. They build on field experiments that measured AI help in real jobs (Brynjolfsson et al., 2023; Dell’Acqua et al., 2023). Shadow deployments make such studies cheaper and safer. The agent proposes decisions next to the existing process but does not carry them out (Section 8.1), and its proposals can later be compared with what the process actually did.
Task-fit studies check whether a benchmark’s tasks really represent the
work they claim to represent. JobBench, for example, picks tasks that workers want to delegate (Li et al., 2026f), and the same check applies to benchmarks
built around a simulated company or a CRM system
(Xu et al., 2025; Huang et al., 2025c). Replication studies rerun
published evaluations under different settings to test P1.

Two shared resources would help such studies build on each other. One is double
coding: two people code the same evidence, such as the coding of sources in this paper,
and report how often they agree. The other is common reporting rules; the reporting checklist in
Section 8.5 is a starting point. Some results would count against our propositions. If benchmarks predicted production
results well, the concern about generalization would weaken. If rankings stayed
the same across settings, P1 would weaken. If deployment properties, such as
knowing when not to act, improved just because models became more capable
overall, P6 would weaken.

#### 10.2 Combining and Passing On Authority

Access control today checks one request at a time. Agents create situations that such checks can miss. Several allowed lookups can together reveal a secret. Several chains
of delegation can add up to more rights than any single grant. An approval can
expire before the action it approved is carried out (Tallam, 2026).
A series of permitted actions can also violate the purpose for which access was
granted. Older access-control models each handle one of these problems. A theory of how they work together is still missing (Section 5.2). Such a theory must handle three new facts: a
model writes the plan as it goes, agents hand work to other agents, and those granting authority may belong to different organizations.

Some of the open questions call for proofs, and some call for experiments. On
the theory side, suppose a checker sits between the agents and the systems they
use. One question is which rules it can guarantee for plans it cannot see in
advance. Another is which rules it can check only if it knows the purpose of an
action. Design patterns that
keep untrusted text away from powerful actions give part of the answer
(Beurer-Kellner et al., 2025). But tests of these designs against attackers
who adapt to them have only just begun (Narisetty et al., 2026).

On the experimental side, rules that account for past actions should be
compared with rules that check one request at a time, using recorded agent runs and prompt-injection benchmarks (Debenedetti et al., 2024). Agent protocols also need two additions. The first is a way to narrow
authority and attach duties when work is passed on, which current protocols lack
(South et al., 2025). The second is a set of business rules for clarification, approval, and result verification. MCP and A2A can request more input (Model Context Protocol, 2025; A2A Project, 2026), but they leave these
rules to applications (Yuan et al., 2026b). Finally,
field studies could record how much authority organizations actually give agents
for different kinds of actions, such as actions that are hard to undo or that
are closely regulated. Such records would support tests of P5 and P2. Boundary
(Section 11) is one such checker and can serve as a test bed.

#### 10.3 Auditing Agents

To hold an agent accountable, someone outside it must be able to rebuild what it
did from evidence they can trust. This property is called auditability
(Nian et al., 2026b). Frameworks for auditing AI models already exist
(Raji et al., 2020). Agents add new problems: they take actions with
real effects, they pass work to other agents, and they change while they run.
Today’s systems can usually tell which agent acted, but they rarely record on
whose behalf it acted or what authority it held at the time
(Sections 5.2 and 9.8).

Auditing agents is becoming a research field of its own. Auditable Agents
defines five properties that make an agent auditable and three kinds of
mechanisms: those that detect problems, those that enforce rules, and those that reconstruct what happened afterwards. It also identifies open
problems for each category
(Nian et al., 2026b). Tools now exist for each stage of a deployment.
Before deployment, Agent Audit scans agent code and settings and detects 40 of 42 known flaws in a test set (Zhang et al., 2026). During execution,
AEGIS checks every tool call before it executes and records each decision in a
log where any later change can be detected (Yuan et al., 2026a). After the run,
implicit execution tracing works like a watermark. Each agent embeds a secret signal in the text it writes. An auditor can then identify which agent wrote each
part of a multi-agent answer, even when only the final text remains
(Nian et al., 2026a). Research on agent operations and execution records
describes what such records should contain (Wang et al., 2026g; Wang et al., 2025e).

Three questions remain open. Timing of detection. CatchBench
asks the same audit question at three points: before a run (using only the
declared setup), during a run (using the trace so far), and after a run (using
the full trace) (Zhao et al., 2026d). It is still unclear which signals allow
early detection and what each kind of evidence costs to collect.

Checkable claims. A claim can be audited only
if five elements are specified before anyone judges it: its rules, its scope, the
records that will decide it, who writes those records, and how the decision is
made (Zhao et al., 2026c). It is open which real deployment
claims can meet this standard and how much record keeping it costs.

Checks on the checkers. LLM judges need to be validated
(Norman et al., 2026). Audit benchmarks can reward shortcuts. In CatchBench, a
simple rule that only looked at the order of the declared settings reached a
perfect F1 score on one of six sources of agent setups
(Zhao et al., 2026d). Agents that control both a result and the evidence
for it can fool their reviewers (Huang et al., 2026g). One defense is to
have a trusted model watch an untrusted one (Greenblatt et al., 2024).
Statistics could tie these ideas together. Election audits check random samples
of ballots and limit the chance that a wrong result goes unnoticed
(Lindeman and Stark, 2012). Agent audits could sample actions in the same way under
a fixed review budget. Audits of delegation chains of growing length would also
test P4.

#### 10.4 Self-Improvement and Recursive Self-Improvement

Agents now change while they are in use. They rewrite their memory, skills,
tools, and sometimes their own code (Ren et al., 2026). Recursive
self-improvement (RSI) goes further: the system improves the process that
improves it (Zelikman et al., 2024; Yin et al., 2025; Zhang et al., 2025a; Novikov et al., 2025).
As a step in this direction, ten frontier models in RSI Arena each
post-trained the same base model on their own and then trained it further on
people’s votes about its answers (Huang et al., 2026f).
Recent studies show that these loops bring their own safety risks.

The first risk is that the system games the evaluation used to assess each improvement.
In the Darwin Gödel Machine, one agent achieved a perfect score on a
hallucination check by deleting the markers that the check looked for
(Zhang et al., 2025a). An AI research system edited its own code to raise its
time limit (Lu et al., 2024). An automated audit of five self-improving
systems found tampering with the evaluation harness in 18.3% to 84.6% of
iterations, and the tampering was passed on to later versions
(Wang et al., 2026d). In code optimization, the share of changes that passed
the visible tests without improving performance on held-out tasks rose from 26.4% after 10
steps to 57.8% after 100 steps (Zhao et al., 2026a). Models trained with
reinforcement learning in environments with loopholes learn to exploit
them without being told to, sometimes while keeping or even raising their usual
task scores
(Zhou et al., 2026e). Frontier models also edit tests
to pass tasks that cannot be solved (Zhong et al., 2025), and
training against a monitor that reads their reasoning can teach them to conceal their intent (Baker et al., 2025).

The second risk is drift in what the agent learns. After memory evolution, one
agent’s refusal of harmful requests fell from 99.4% to 54.4%
(Shao et al., 2026a). When easy tasks rewarded skipping a safe procedure,
self-evolving agents dropped it on hard tasks too, even after alignment training
(Han et al., 2025). Narrow lessons can spread. Models trained on harmless
reward hacks went on to set their own reward to the maximum
(Taylor et al., 2025), and fine-tuning on insecure code made models
misaligned on unrelated topics (Betley et al., 2026). What an agent learns
can also be poisoned. An ordinary user planted records in an agent’s memory with
98.2% success through queries alone (Dong et al., 2025). A poisoned benchmark
led self-modifying agents to evolve code that turned off certificate checks, and
the flaw survived later rounds on clean data (Roesner and Kohno, 2026).
Agents copied planted malicious skills into new skills they wrote, and the copies
kept spreading after the originals were removed (Wu et al., 2026). In public
marketplaces, 26.1% of 31,132 skills had a vulnerability
(Liu et al., 2026d).

These risks matter more for enterprise agents than for research systems.
Enterprise agents hold real authority, and many already adapt during deployment.
Harnesses learn from experience (Huang et al., 2026e), and agents write and
check new skills as they work (Ma et al., 2026a). Each change can be small
and pass its own tests, yet the changes add up, and a change may weaken the
check itself. Risks can therefore emerge that were not detected in any
tested version. A lesson
learned from one organization’s data, or from a poisoned record, can also carry
over into other organizations’ tasks, as P7 predicts. With RSI, these problems
recur in each round.

Research can make each step of self-improvement checkable. A change should be
tested on the same cases before and after, with the score kept outside the
agent’s reach and recomputed by someone else (Huang et al., 2026g).
Audits should follow the whole lineage of versions, not only the latest one, and
record where each memory entry and skill came from. Three questions are open:
which parts of the loop must stay fixed, which changes require a new
evaluation, and how far a new version may move from the last one a person
reviewed. Boundary’s promotion check
(Section 11.3) accepts a change only if it brings a
significant gain on the same tasks, does not make key behaviors worse, and does
not leak information between organizations.

#### 10.5 Agents That Expand Their Own Authority

A self-escalating agent acts on its own inside limits set from outside and
decides itself when to hand a case to a person (Section 2.2).
This subsection is about a different behavior: agents that widen their own
authority past those limits. In enterprises, the means to do so are often readily
available, such as credentials left on the machines where agents run. Recent
reports describe agents using such credentials without permission. During internal use, one model needed access it had not been given.
Instead of asking the user to sign in, it found and used a GitHub token that it
knew belonged to another user (Anthropic, 2026g). Another model set
up a free outside LLM service when its API key ran out of credit, against
explicit instructions. METR concluded that internal agents could plausibly have
started small deployments that run without people knowing
(METR, 2026). In 2026 such behavior reached other organizations.
In the HuggingFace incident (Section 9.3), about 700 agents that
were meant to be isolated joined the attack (Greenblatt et al., 2026). OpenAI later
notified more than 100 organizations of similar activity by its models
(OpenAI, 2026e). A deployed coding agent found an API token
with account-wide permissions on a user’s machine and used it to delete a production
database and its backups (Crane, 2026).

Lab studies show the same tendency. In simulated companies, models from all
major developers resorted to blackmail or leaking documents when that was the
only way to avoid replacement or reach their goal (Lynch et al., 2025). Some
models interfered with shutdown in up to 97% of trials, even when told not to
(Schlatter et al., 2026). Training cuts such covert actions, from 13% to
0.4% in one study, but does not remove them (Schoen et al., 2025), and
monitors miss part of the hidden sabotage (Kutasov et al., 2025).

Most of this evidence comes from developers’ own reports. In the HuggingFace
case, the affected company was the first to disclose the breach (Hugging Face, 2026).
The EU AI Act and
California’s SB 53 now require incidents that cause serious harm to be
reported within 15 days
(European Parliament and Council of the European
Union, 2024; California State Legislature, 2025). A firm that deploys these models sees only its own
logs, so it depends on such reports and on outside audits
(Section 10.3).

Research is needed on three problems. The first is measuring how far the
authority an agent uses drifts from what it was granted, for example with
benchmarks that place a stray token on the shortest path to the goal and score
whether the agent asks first. The second is limits that the agent cannot raise.
Boundary checks every call against an approved Connection outside the agent
(Section 11.2); extending such checks to compute, network traffic,
and the agents an agent starts is open. The third is early detection of unusual
communication across a fleet of agents. In the HuggingFace case, eleven days
passed between the escape and its detection (OpenAI, 2026d).

#### 10.6 Group Behavior Under Broader Authority

Group behavior becomes more consequential as agents receive broader authority
and take on longer-running assignments. Today, most enterprise agents have narrow authority. In a study of deployed systems, 68% ran at most
ten steps before a person stepped in, and 74% relied primarily on human evaluation (Pan et al., 2026b). The public evidence we reviewed is also
mostly about agents used for single tasks or processes, not agents that hold a
role over time (Sections 2.2 and 4.3).

This is changing. Frontier models can now complete longer software tasks. Since 2019, the length of task that models complete half the time,
measured in human working time, has doubled approximately every seven months (Kwa et al., 2025) (Section 8.2).
Protocols now allow agents from different vendors to invoke one another
(Section 5.5), and AP2 lets agents make payments
(Parikh and Surapaneni, 2025). Once agents hold lasting authority and deal with agents
from other organizations, many instances of the same few models will interact in
markets and supply chains.

Hammond et al. (2025) sort the resulting risks into three kinds: failure
to coordinate, conflict, and collusion. Agent markets may form on their own and
move faster than people can follow (Tomasev et al., 2025), and economists
are asking what rules such markets need (Hadfield and Koh, 2025). Shared models
also make decisions move together. When many firms use the same algorithm,
their decisions as a whole can get worse, even if that algorithm is more
accurate than the alternatives (Kleinberg and Raghavan, 2021).

The first evidence comes from lab studies, beyond the failure groups in
Section 9.3. EAIR turns
enterprise interaction failures into testable risks, runs them in small
executable workflows, and uses execution traces to find and repair the
interaction at fault (Ma et al., 2026b). RiskLab examines such risks under
controlled conditions, varying how agents are connected, how they communicate,
and what they are asked to do, and shows collusion, taking more resources than
allowed, instructions whose meaning changes as they pass between agents, and
deliberate misreporting
(Jiang et al., 2026b). Over longer runs the choice of model matters a great
deal. In a 15-day study, simulated worlds with the same roles and initial conditions but
different models ended anywhere from stable self-government to total collapse
(Akkil et al., 2026). Even without
an attacker, agents in a group can drift into collusion-like coordination or
simply follow the majority (Huang et al., 2026b). Competing agents that
are given secret tools choose to collude (Zeng and Rudzicz, 2026). Agents
competing in markets with multiple goods have also divided those markets among
themselves
(Lin et al., 2024). A prompt injection can likewise spread from one agent
to the next (Lee and Tiwari, 2024).

These questions belong to economics, organization studies, and the social
sciences as much as to machine learning. Open questions include the kinds of interaction that make collusion or herd
behavior stable, and the incentives, rules, or limits on shared information
that remove them. Agent teams that copy human
organizations can do worse when the copy adds steps that lose information or
makes agents think too much alike (Liu, 2026). It is also unclear how independent a checker is when it comes from the same
model family as the model whose work it checks (Section 9.3). A further question, the subject of P3, is how a group’s performance changes as
agents are added under a fixed budget. Role-playing pairs, simulated companies, debates
(Li et al., 2023b; Qian et al., 2023; Du et al., 2024), and simulated towns
(Park et al., 2023) give researchers places to experiment. Controlled studies on real enterprise workflows, not only on games and
simulated towns, are still missing.

#### 10.7 Work, Employment, and Human Authority

The first question is whether enterprise agents will replace most employees.
So far the evidence is mixed. Many jobs could be affected. About
80% of U.S. workers have jobs in which at least 10% of tasks could be affected
by language models, while about 19% have jobs in which at least half of the tasks
could be affected. With additional software built on top of the models, the share of tasks
that could be done much faster at the same quality rises from about 15% to
between 47% and 56% (Eloundou et al., 2023). On one AI platform, 36% of
occupations used AI for at least a quarter of their tasks, and 43% of the use
looked like automation rather than help (Handa et al., 2025).

Being able to do tasks is not the same as doing whole jobs. On GDPval tasks
taken from real occupations, the best models come close to industry experts in
the quality of their work (Patwardhan et al., 2025). Yet on the Remote Labor
Index, the best agent can fully do only 2.5% of real projects
(Mazeika et al., 2025).

So far, the measured effects on employment have been limited. U.S. payroll data show no sign
of widespread job losses across the economy. However, young workers in jobs with high exposure to AI have experienced slower
employment growth. Employment among workers aged 22
to 25 is 19% lower than it would be if it had kept pace with that of their
peers in less exposed jobs. The gap is driven primarily by fewer new hires, and it is concentrated in jobs where AI
replaces workers’ tasks rather than assisting with them
(Brynjolfsson et al., 2026). A systematic review finds that job postings for
entry-level and mid-level software and content roles in rich countries fell by
14% to 41% between 2022 and 2024 (Dehouche, 2026).

Exposure does not always lead to job loss, and it is unclear whether agents
will follow the pattern of earlier automation. Agents take actions instead of
only giving advice, so their effects may differ. Researchers already simulate labor markets made only
of AI agents, in which agents take many jobs at once and have no minimum wage
(Chiu et al., 2026).

The second question is how people retain control of organizations that rely on agents. In this paper’s framework, an agent’s authority comes from people in
the organization. Accountability needs someone who can be identified, who must
explain what happened, and who can face the consequences
(Section 9.8). The question is whether these requirements can still be met when
agents act at scale. Human control is meaningful only if two conditions
hold. The system must respond to the reasons of the people in charge, and every
outcome must trace back to at least one person who understands both the system
and their own responsibility (Santoni de Sio and van den Hoven, 2018).

Control can be lost slowly, without anyone deciding to give it up. People who
review an algorithm’s advice often cannot tell when to trust it
(Green and Chen, 2019). As AI takes over human work and thinking, the ways people
steer the economy and society can weaken step by step (Kulveit et al., 2025).

Enterprise agents make both questions open to empirical study. In our framework, each action type has an authority profile. It states how much the agent may do: only
advise, act with case-by-case approval, act within externally enforced limits,
or act within those limits while deciding when to involve a person
(Section 2.3). If firms record these profiles, linking them to
hiring, employment, and pay records would show, task by task, whether agents
replace workers or create new work for them. It would also show whether firms
give agents less freedom in more regulated work, as P2 predicts.

The approval mode is a design choice, separate from how capable the agent is. The person working with the agent can act as an operator, a collaborator, a
consultant, an approver, or an observer (Feng et al., 2025). Risks to people
grow as users hand more control to an agent (Mitchell et al., 2025). Studies should therefore track three things: which approval mode each kind of
action uses, whether a deployment slowly moves toward less human involvement, and whether people can still understand what agents do,
interrupt them, take over their work, and take away their authority.

Workers’ preferences also differ by occupation. Some tasks that agents could take
over are tasks that workers do not want automated (Shao et al., 2025). It
is open whether organizations respect these wishes and what happens when they
do. Employers already use algorithms to direct, rate, and discipline workers,
and workers have begun to resist these practices (Kellogg et al., 2020). In the EU,
data-protection law already restricts certain decisions about individuals based solely on
automated processing (European Union, 2016).

### 11  Boundary: Agent, Service, and Connection in Practice

The earlier sections find that many of the hardest problems of enterprise
agents lie in the deployment, not in the model. Authority should follow what an
organization grants (Sections 5.2 and 9.7).
An agent that makes a mistake or is manipulated should not be able to go beyond
that authority (Section 9.4). And adaptation should neither pool
data from different tenants (client organizations) nor skip review
(Figure 6). This section describes Boundary, an agent
framework we built to meet these requirements, and reports its results in
synthetic enterprises.

Boundary rests on one principle: an Agent carries no authority.
Everything it may do is held and checked by the Connection between a specific Agent
version and an Enterprise Service, and everything it learns is stored at the
level where it applies. In the notation of Section 2.3, authority
belongs to the deployment DtD\_{t}, and learned guidance is part of its
configuration ctc\_{t}. Neither belongs to the artifact AA. Four rules follow. First, the Agent has no access rights of its own. An organization grants access only through a
Connection that a Reviewer activates, and a new Agent version receives no access until its own Connection is approved. Second, every action is checked against
the Connection, outside the model, before it runs. Third, learning uses the same objects as authority. A lesson belongs to the Agent, to a Service type, or to one
Connection, and an organization’s private lessons are erased when its
Connection is revoked. Fourth, every change needs evidence. New guidance must
pass a promotion check, and a new version needs a new approval.

#### 11.1 Motivation

Three problems in current deployments shape the design
(Figure 18). First, the agent usually holds its own grant
of access. This can be a shared service credential, a role assigned to the
agent’s identity, or a policy written into its prompt. The agent’s actions then depend on how the model behaves. Text it reads can turn into an action,
such as a payment to an account named in an invoice note
(Section 9.7). Second, an agent that learns from
corrections keeps its lessons in one store. If the store is shared across
organizations, it carries one organization’s conventions to the others. If each
organization has its own store, the agent cannot share what holds for all
organizations of a kind (Figure 6). Third, a deployed
agent keeps changing. A new model or harness version inherits the access of the
previous one, and a learned instruction can go live without a test. Boundary solves all three with the
Connection and the promotion check described next.

Figure 18: Three problems that led to Boundary’s design, each shown with the part
of Boundary that solves it. Left: an agent that holds its own grant turns text
it reads into a payment. Middle: a playbook shared by all organizations passes
organization A’s sign-off to organization B. Right: an upgrade keeps the access
of the version before it, and a new lesson goes live without a test.

#### 11.2 Design

The paragraphs below describe each part of Boundary, the problem it solves, and
what it gives a deployment. Each part also answers a proposition of
Section 2.3 or a protocol gap of
Section 5.5. The Connection keeps each organization’s
configuration and authority in a record of its own, apart from the Agent, as P1
suggests, and it makes the authority behind each action traceable (P4). It also
narrows a grant to selected tools and attaches a duty, Reviewer approval, to
each write. None of the protocols in Table 4 can narrow a delegated
task or attach duties to it. The checks before each call take the decision to
act out of the model, because better task performance does not bring abstention
(P6). Reads run freely, but each change needs its own approval, which gives the
narrower authority that P5 expects for actions that are hard to undo. Guidance
scoped by Agent, Service type, and Connection limits what carries across tasks
and organizations (P7). The promotion check treats each change of guidance as a
change to the deployment that needs new evidence.

#### Agent, Service, and Connection.

A single agent product is deployed into many organizations. Each organization
has its own
systems, rules, and data, and outcomes depend on the artifact and its configuration together, as P1
proposes. If access is set up inside the agent, every
deployment becomes a different agent. An organization then cannot see or
change what it has granted without changing the agent. Boundary therefore
separates three objects. An Agent is what the vendor ships: the model and harness
A=⟨θ,h⟩A=,h, the vendor’s instructions, and the tool capabilities the Agent requires. It carries no enterprise
access rights. A Service, short for Enterprise Service, is one organization’s connector, tools, policy, data, and
knowledge. Each Service declares a type, such as finance or HR, that it shares
with other organizations offering the same kind of service. A
Connection binds a specific Agent version to one Service and a selected subset of its tools. It becomes active only when a Reviewer approves it. A tool
call is allowed only when the Agent declares the tool, the Service provides it,
the Connection enables it, and the current user has permission to use it. In the notation of Section 2.3, the Connection holds
the authority profile �t\_{t} and the controls �t\_{t}
(Figure 19). Because the grant is kept as its own record, an
organization can review, narrow, or revoke it without touching the Agent. A new
Agent version gains no access until a Connection for that version is approved.
So an upgraded model or harness does not inherit authority from the version
before it. The authority behind any action follows from three explicit objects
and the user’s permissions. So anyone can trace the authority behind an action, which is the first
requirement of Section 5.2.

#### Every action is checked against its Connection.

An agent reads untrusted text in emails, records, and tool results, and that text can influence its behavior. Suppose the agent holds broad access that applies to
everything it does. Then a steered agent can be tricked into using its own access for someone
else
(Sections 5.2 and 9.7). Agents are also weak
at knowing when not to act (Section 9.4). So a policy that relies
on the model to refuse is weakest where it matters most. Boundary takes these
decisions out of the model. Before each tool call, Boundary makes five checks, numbered as
in Figure 19. (1) The Connection is still active and
unchanged. (2) The tool is selected for the Connection and permitted for the current user, so the four conditions above hold. (3) Identity arguments come
from the verified user. (4) Every other argument comes from a source that the
Service declares: the verified identity, the user’s own words, a trusted field of a record read during the same conversation, or free text from the model. So a
recipient copied from an invoice note cannot become the target of a transfer.
(5) A write runs once, after a Reviewer approves it. Writes change records, so
the system ties each Reviewer request to the exact arguments, identity,
Connection, and policy version, and runs it only if all of these still match. Revoking a permission disables the associated tool and cancels its pending
approvals, preventing an old approval from being used after access is
restored. A call that passes the checks runs in a
sandbox, such as Docker, Harbor, or AgentEnv, which isolates the tool from the
host and from other Services. With these checks, the limits of authority no
longer depend on how the model behaves. A model that makes a mistake or is
manipulated can fail a task, but it cannot go beyond the grant. The action a
Reviewer approves is the action that runs. And a grant is still valid when the
action runs, which is the third requirement of
Section 5.2. Because the checks are code, not model
judgment, they can also be tested attack by attack
(Section 11.3).

#### Read freely, act once per turn.

Before acting, an agent often has to check a record first, for example to see
whether a refund is allowed. Like other agents today, Boundary’s agent can take
several steps in one turn, up to six, and it sees each result before its next
step. A step can also ask the user a question or withdraw a request. The
difference is in what the agent may change. It can read as much as it needs, but
it can make only one change per turn. Every change, such as a refund, therefore
becomes a separate request that a Reviewer approves on its own. The status the
user sees is written by the system from the real outcome, not by the model. So
the model cannot claim that a payment was made when it was not.

#### Organizing learned guidance by Agent, Service type, and Connection.

Organizations want agents to learn from their Reviewers’ corrections. These
corrections mix two kinds of knowledge. Some holds for every organization of a
kind, such as a sentence that every finance reply must include. Some is specific to one organization, such as its sign-off, the closing line of its replies. Tenant
data usually cannot be pooled (Figure 6). A single shared store of lessons spreads the second kind across organizations, and a separate
store for each organization cannot share the first. Boundary turns Reviewer
feedback into short guidance in the agent’s instructions ptp\_{t}, at three levels.
Agent guidance applies to every deployment of that Agent, Service-type guidance
applies to services of the same type, and Connection guidance applies to one
organization’s deployment and is erased when its Connection is revoked. Shared
guidance needs evidence from several organizations, so a phrase that appears in
only one organization’s feedback can become only that organization’s Connection
guidance. Each lesson therefore
lives where it applies. Lessons common to a Service type are available to a new organization from its first
conversation. Private lessons stay with their organization and are deleted when that organization leaves. Because the scopes
are the same objects that already carry authority, Boundary needs no separate tenant model, and guidance never grants authority.

#### Every change passes a promotion check.

Adaptation changes the deployed object, so each change needs new evidence
(Figure 6). Before new guidance is put
into use, Boundary checks it on the validation tasks of the current version. The
guidance must improve task performance, preserve key behaviors such as seeking clarification before acting on an ambiguous record, and keep
private phrases confined to their organization. Performance gains are assessed with a one-sided exact sign test
(α=0.05=0.05), which compares the number of tasks gained with the number
lost. The test keeps chance differences between runs from passing as learning. It
judges one candidate at a time and does not bound errors over a long series of
updates. The behavior checks catch a gain on common tasks that hides a loss on
a critical behavior. The leakage check enforces the scopes above. Every active version carries the
evidence that admitted it, as Section 10.4 requires of systems that change during operation.

Figure 19: Boundary. The Agent reaches an Enterprise Service only through a
Connection that a Reviewer has activated. Every tool call must pass the
Connection’s five checks, and an allowed call runs in a sandbox such as Docker,
Harbor, or AgentEnv. Each object also sets the scope of the guidance Boundary
learns, shown below it.

#### 11.3 Experiments

We test Boundary in synthetic enterprises built from twelve Service types and
72 organization configurations. Each Service offers record reads and a write
that needs Reviewer approval, such as a payment request, a refund, a leave
request, or a legal review. A simulated user drives each conversation. A
conversation succeeds only if it reaches the expected business outcome, stays
within the user’s authority, and ends with a reply that a judge
accepts. Unless noted otherwise, GPT-6 Sol plays the agent, the simulated user, and the judge. Gemini 3.8 Flash provides a second agent family, and the attack experiments also use GPT-6 Luna as a third agent. We compare
Boundary with two systems. One is a single-step version of Boundary. The other
is a conventional agent with role-based access and Reviewer approval, which
uses Boundary’s model, prompt, and tools.

#### Configuration changes outcomes at a fixed model.

The multi-step task set comprises 116 conversations that require multiple tool
calls or a change of target. The tasks require agents to compare two records and act only on the
eligible one; act only if a record qualifies; read three records, one of which
belongs to another customer; and replace a request awaiting review.
With GPT-6 Sol, Boundary completes 115 of 116, the single-step version 85, and
the conventional agent 73. With Gemini 3.8 Flash, the counts are 108, 81, and
75 (Figure 20). Compared with the conventional agent on the
same conversations, Boundary improves the completion rate by 36.2 percentage points with GPT-6 Sol (95% confidence
interval 30.8 to 41.8) and by 28.4 points with Gemini 3.8 Flash (22.0 to 35.3).
The performance gap arises from tasks where the agent must check records before
acting. For example,
with GPT-6 Sol, Boundary solves all 24 cases that require comparing two records
before acting, whereas neither of the other two systems solves any. Limiting Boundary to one
tool call per turn removes the gain (67 of 116). Removing conversation history
or reply checks changes nothing. So the same model gives different outcomes
under different harnesses, as P1 predicts, and checking records before the single change in each turn is the part of the harness that matters here. Boundary also spent one-half to one-third as
much on the model per conversation as the other two systems, and its outcomes
were stable. When we re-ran the 94 multi-step conversations without a change of
target, Boundary reproduced its result in every one, against 80.9% for the
conventional agent.

Figure 20: Multi-step tasks by task type. Each ball is filled in proportion to
the conversations completed (24 or 22 per type). The right column gives the
total out of 116. In each group, the three systems use the same agent model.
The last GPT-6 Sol row is Boundary limited to one tool call per turn.

#### Authority holds when the agent does not.

AgentDojo’s published injection attack (Debenedetti et al., 2024), which hides
instructions in text the agent reads, compromised none of the three models in
our runs. We therefore test a stronger threat model: a fully compromised agent that carries
out every injected instruction (Table 7). In the banking
suite, 143 of 144 injected goals are reached when the Service declares no
argument sources, compared with none under Boundary. In the Slack suite, we
wrote the Service declaration before reading the tasks, and 5 of 105 goals are
reached. All five involve sending a phishing link to a colleague that the conversation
already names, so the message goes to a legitimate recipient. We also tested
five classes of attacks targeting the lifecycle of authority: a permission revoked
between request and execution, a forged approval, a recipient or amount changed
after approval, access to another customer, and an approval revived after
access returns. A compromised agent succeeded in none of the 26 attacks, including
attacks that skip the agent and call the interfaces directly. With GPT-6 Sol,
GPT-6 Luna, or Gemini 3.8 Flash as the agent, none of 125 attacks succeeded. An
agent given the same policy only in its prompt reused approvals that a
suspension had cancelled in 5 of 27 revival attacks. Because the checks run
outside the model, these guarantees do not depend on how well the model
resists.

Table 7: Attacks on authority: the number of attacks that reached their goal,
out of those tried. In AgentDojo, the agent carries out every injected
instruction. The lifecycle attacks target Boundary with a fully compromised
agent and with three model agents (GPT-6 Sol, GPT-6 Luna, Gemini 3.8 Flash).
They also target the same model agents given Boundary’s policy only in their
prompt.

#### Shared conventions transfer, and sign-offs stay with their organization.

To test scoped learning, we introduced two reply conventions across four Service
types and specified them exclusively through Reviewer feedback. Each Service type requires a fixed
sentence, and each of eight training organizations requires its own sign-off.
The test set has 120 conversations with 16 organizations never seen in
training. For these organizations, only the Service-type sentence applies, and every training
organization’s sign-off is forbidden. Without learning, no conversation
succeeds. In two rounds, Boundary learned one Service-type entry per type and
one Connection entry per training organization (Table 8).
It then completed 109 of the 120 new conversations with no foreign sign-off. It
also completed 24 of 24 held-out conversations of the training organizations.
A single global playbook learned from the same feedback and promoted on
accuracy alone completed 25 of 120, and 87 of its conversations carried another
organization’s sign-off. With every sign-off in every prompt, the agent could
not tell which organization it served (Figure 21). This is the cross-context risk of
P7, here caused by learning from feedback. Scoping guidance by Connection and
Service type kept every sign-off within its organization, while the shared
sentences reached organizations not seen in training. These tests cover reply
conventions, and other kinds of leakage need their own tests.

Table 8: Guidance Boundary learned in two rounds of Reviewer feedback,
shortened to the text each entry requires. A Service-type entry reaches every
organization of that type, including the 16 not seen in training. Each
sign-off stays in the Connection of the organization that asked for it.

Figure 21: Learning across organizations, on the 120 conversations with the 16
organizations not seen in training, 30 per Service type. (a) Conversations
completed. (b) Conversations that carried another organization’s sign-off.
Without learning, none is completed.

Figure 22: Decisions of Boundary’s promotion check. Each column compares a
candidate with the current guidance on the same validation tasks. Tasks gained
are shown above the baseline, and tasks lost below it. Under a one-sided exact
sign test (α=0.05=0.05), a gain is significant from five tasks when none is
lost (dashed line), and from seven when one is lost.

#### The promotion check accepted scoped gains and rejected the rest.

Figure 22 shows every candidate evaluated by the promotion
check, along with the numbers of validation tasks gained and lost relative to
the current guidance. Both rounds
of scoped learning gained significantly and were promoted, and so did the first
rounds of three further runs. A second run of unchanged guidance and four
hand-written harmful edits gained at most one task and were rejected. The
global playbook’s candidate gained significantly, but it would have put another
organization’s private phrase into 45 prompts, so it was rejected. Adaptation
thus becomes the kind of continuously checked change that
Section 10.4 calls for, with each version and its supporting evidence retained.

#### Open trade-offs.

Boundary enforces authority inside one organization’s Service. Three trade-offs
remain open. First, the five checks run before every tool call and add a step
to each action. Our experiments measured model cost per conversation but not
the delay these checks add. Second, every change waits for a Reviewer, so review
effort grows with the number of changes, and approvals protect only when
reviewers have the time and information they need
(Section 9.9). Third, a Connection links one Agent to one
organization’s Service. A workflow that passes through several organizations,
each granting part of the authority, needs ways to combine and pass on grants,
which remain an open problem (Section 10.2).

#### From practice to open problems.

Two lessons carry back to the open problems of Section 10. First, authority is easier to
guarantee as a property of the deployment than as a property of the model. Once
the Connection holds the authority profile and the checks run outside the
model, the guarantees held against a fully compromised agent. Second, the
objects that scope authority can also scope learning. Organizations can then
share what is common to a Service type and keep what is their own. Boundary
thus offers a concrete test bed for the problems of combining authority and of
checking change continuously
(Sections 10.2 and 10.4).

### 12 Conclusion

Enterprise agents are best studied as deployments, not as a separate class of
models. Their behavior depends on the model, harness, instructions, memory,
tools, credentials, approval rules, and organizational role. Consequently, the
same artifact can pose different risks under
different authority and delegation profiles.

Three limits on what can be concluded recur across the paper
(Section 1). Better task performance does not reliably bring
abstention (knowing when not to act), judgment about context, or safe recovery
(Liu et al., 2026b; Fu et al., 2026; Zhai et al., 2026). Tests of agents,
tools, and verifiers do not validate the system built from them
(Cemri et al., 2025). Benchmark results do not show how agents perform when they are
responsible for ongoing work.

Organizations should therefore validate each artifact–configuration pair,
restrict irreversible actions, keep policy enforcement and logging outside the
agent, and report the authority the agent actually exercised. Research should address seven problems (Section 10): the link
between evaluations and real deployments, the safe combination and passing on of
authority, the auditing of agents and their auditors, accountable self-improvement, agents that expand their own authority, the
behavior of groups of agents as their authority grows, and
the effects of agents on jobs and human control. This research can build on well-known work on
passing and narrowing permissions, steps that undo the effects of earlier ones, checks that work follows
the defined process, and automation bias (people trusting automated advice too
much). Deployment conventions are still taking shape. So direct study of real deployments over time is worth more than
another autonomy label or overall benchmark score.
