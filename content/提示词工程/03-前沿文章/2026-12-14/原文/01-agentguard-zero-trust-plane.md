# 原文存档｜Towards a Zero-Trust Communication Plane for Networked LLM Agent Systems

> 来源：arXiv 2612.17184（cs.NI）　｜　日期：2026-12-10（arXiv 提交）
> 作者：Md Tahmid Rashid（Illinois State University）、Md Jawad Siddique（Southern Illinois University Carbondale）
> 原文链接：https://arxiv.org/abs/2612.17184
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

Multi-agent large language model (LLM) systems now help operate networks, clouds, and edge platforms, yet the channel over which their agents, tools, and memories communicate carries no security semantics. A message records nothing about where its content came from, what actions it may trigger, or how to contain it once malicious. A single crafted prompt, poisoned document, or compromised tool can capture one agent and spread across a deployment like malware on a network, and defenses that inspect a single model or host cannot stop a threat that moves between agents. We present AgentGuard, a zero-trust communication plane that models a deployment as a typed communication graph and mediates every inter-agent message in path. AgentGuard carries provenance, sensitivity, capability, and semantic-taint labels across agent boundaries, sharpens taint via Bayesian update, and places inspection where it removes the most attack reachability under a compute budget and latency bound. We prove the placement problem NP-hard and its containment objective monotone submodular, yielding a greedy placement with a $(1-1/e)$ guarantee under the compute budget, a no-regret online variant, and a bound tying detection delay to inspection density. On a service-mesh prototype tested against four attack classes, AgentGuard significantly cuts attack success and contagion reach at single-digit-millisecond added latency.

###### Index Terms:
Agentic systems, zero-trust security,
multi-agent LLM systems, prompt injection containment,
in-network inspection placement, provenance, network management.

## I Introduction

Large language model (LLM) agents no longer act alone. Production systems
compose many agents that plan, call tools, query shared memories, and
delegate subtasks, and this composition now reaches the operation of
networks and infrastructure through intent-based management, service
configuration, and autonomous incident
response [1]. In these settings an agent acts as an
operator that can reconfigure a device, read privileged telemetry, or
trigger a control action, so a misled agent causes an outage rather than
an embarrassment.

The substrate over which these agents coordinate is informal. Agents
exchange free-form natural language interleaved with tool calls, retrieved
documents, and API responses, and the protocols that carry these messages
standardize transport rather than trust [2]. A message
crossing from one agent to another carries no record of where its content
originated, no bound on the actions it may trigger, and no way to be
contained once it turns malicious. Provenance, least privilege, and
containment are first-class in decades of network
security [3, 4, 5], yet absent from the
agent communication plane.

This absence gives adversaries an easy foothold, because a crafted prompt,
a poisoned document, or a compromised tool can capture one agent, and
since the output of one agent becomes the instruction of the next, the
compromise spreads [6, 7].
Self-replicating prompts and GenAI worms move from agent to
agent [8, 9], an adversary that only
manipulates inter-agent messages already compromises a majority of a
system [10], and a contagious blocking attack paralyzes about
85% of a deployment [11]. Consider an incident-response
deployment in which a triage agent reads a poisoned vulnerability
advisory and summarizes it for a remediation agent, which then calls a
firewall API. The damage lands three hops from the injection, where no
per-agent filter is looking [12]. This behavior is lateral
movement across east-west traffic, which makes it a networking problem
and not only a question of model safety [13].

While recent works have attempted to address this issue, crucial
limitations remain. For instance, guardrail classifiers score one message
in isolation [14], and capability and
information-flow-control systems enforce least privilege inside a single
agent [15, 16, 17, 18].
These defenses are valuable, but their guarantees end at the agent
boundary. Once a message is relayed, its provenance and its constraints
are lost, and the receiving agent rebuilds trust from nothing. A defense
that observes a single node therefore cannot contain a threat that
travels between nodes.

To address these challenges, we present AgentGuard, a zero-trust
communication plane for networked LLM agents. AgentGuard models a
deployment as a typed communication graph over agents, tools, memories,
human approval points, and ingress (Figure 2). Every message
carries a compound label recording its provenance, sensitivity,
capability, and a semantic-taint score, and a lightweight mediator on
each channel enforces this label in path, in the manner of a service-mesh
sidecar. Because inspecting every channel is costly, a control plane
decides where to spend inspection to remove the most attack reachability
under a compute budget and a latency bound, and re-solves as risk beliefs
change. In this way, AgentGuard contains a compromise across the whole
deployment and bounds how far it can travel, even after an individual
agent has been misled.

This paper makes the following contributions.

- •

We recast agent trust and containment as a networking problem,
modeling a deployment as a typed communication graph and formulating
inspection placement as a budgeted containment problem that generalizes
monitor and network-function placement (Section III).

- •

We design an in-path mediator that carries provenance, sensitivity,
and capability labels across agent boundaries and sharpens a semantic-taint
belief by Bayes’ rule, and we prove that its conservative track never
decreases along a flow, so negative evidence never relaxes enforcement
(Section IV).

- •

We prove the placement problem NP-hard and its
containment objective monotone submodular. We give a lazy-greedy placement
with a $(1-1/e)$ guarantee under a cardinality budget and a constant
factor under the knapsack compute budget, an online variant that is
no-regret against the best fixed placement in hindsight, and a bound that
ties detection delay to inspection density (Section IV).

- •

We build AgentGuard as Envoy-based mediators and a placement control
plane on a Kubernetes and Istio mesh and evaluate it against all four
attack classes, where it lowers attack success and contagion reach by wide
margins at single-digit millisecond added latency and a small utility
loss (Sections V and VI).

## II Related Work

### II-A Attacks on LLM Agents and Their Propagation

LLM-integrated systems are steerable by adversarial text. Direct attacks
override the system prompt with transferable optimized
suffixes [19], while indirect attacks hide the payload
in a retrieved document or tool response that the agent later executes.
Tool-using agents obey such payloads in about a quarter of
cases [20, 21], and protocol-level
studies show that a malicious tool succeeds far more
often [22]. A newer line of work studies how such
compromise propagates across agents [8, 9, 10]. This work
establishes what can go wrong and how far it spreads, but it offers no
defense that acts on the traffic between agents.

### II-B Defending the Individual Agent

A second line of work hardens a single agent or
host [23, 24]. Guardrail classifiers screen a
message against a policy [14], and prompt hardening
delimits untrusted spans or trains an instruction
hierarchy [25]. Stronger designs import capability
and information-flow control into the agent runtime by scoping the
actions a plan may take [15, 17],
tracking taint with a security monitor [16], or isolating
untrusted apps inside one assistant [18]. These
defenses are effective within their scope, but they remain host-scoped.
Specifically, their labels and capabilities do not travel with a message
once it leaves the agent. As such, they cannot reason about a compromise
that moves across many agents.

### II-C Zero Trust, Information Flow, and In-Network Placement

AgentGuard builds on three networking and systems traditions. Zero trust
replaces perimeter trust with per-request
authorization [3, 13], which service meshes realize
as in-path sidecars [26]. Information-flow control and
taint tracking attach, join, and declassify labels along a data
path [4, 27], and secure network provenance
records tamper-evident lineage [5]. Where to inspect under
a budget is a classical question. Monitor and network-function placement
site in-path processing with provable
approximations [28, 29] resting on the
submodular greedy bound [30, 31],
influence blocking curbs spread through a diffusion
process [32, 33], and Huang et al. place
prompt detection in an edge-cloud LLM service under latency and resource
budgets [34], though for one service rather than a graph
of relaying agents. Thus, while existing solutions individually target
operating-system processes, program variables, or fixed topologies, none
carries probabilistic, detector-derived taint across a graph of
independently operated agents, nor places inspection on such a graph to
bound contagion under a latency budget. To this end, AgentGuard unifies
the two, and the union is non-trivial because the payload is natural
language, the taint is a belief learned online, and the placement problem
is NP-hard.

## III Threat Model and Problem Formulation

In this section, we first describe the attacks that AgentGuard must
contain and the adversary that mounts them. We then model a multi-agent
deployment as a typed communication graph, define how a compromise
spreads across it, and state the inspection-placement problem that the
rest of the paper solves.

### III-A Threat Landscape and Adversary

An LLM agent cannot reliably separate a trusted instruction from
untrusted content, so any adversarial text that reaches its context can
steer its next action. Four attack classes exploit this weakness.
Direct injection (T1) overrides the system prompt with a crafted
input [19]. Indirect injection (T2) hides the
payload in a retrieved document or a tool response, which tool-integrated
agents obey in about 24% of cases [20, 21]. Tool
compromise (T3) has a malicious or spoofed tool return content the
caller trusts by construction, with success up to 100% [22].
Agent-to-agent contagion (T4) relays a payload that captured one
agent through ordinary inter-agent messages, yielding worm-like
spread [8, 9, 10, 11].
These are lateral movement across east-west traffic, which OWASP ranks
among the top agentic risks [35].

As illustrated in Figure 1, two measurements sharpen this
picture. First, trust is asymmetric, with an undefended agent following
an injected instruction from an external user in about 38% of cases,
from a document in 44%, from a tool in 58%, and from a peer agent in
71%, because a peer sits inside the trust boundary that contagion
exploits. Second, spread is a property of the graph, with one injection
reaching about 88% of it within a few relay hops while a perimeter guard
still permits 75%. A filter that watches one node cannot bound how far
a compromise travels, so inspection must be spent across the graph rather
than at its perimeter.

Fig. 1: Undefended measurements (1,200 attempts, five seeds, 95%
CIs): (a) injection success by instruction source; (b) contagion versus
relay hops.

Adversary model. The adversary controls one or more
ingress nodes, the untrusted entry points for external content,
and may corrupt a bounded number of tools or agents, but it cannot break
the mutually authenticated transport or read state that never traverses a
channel, so its one lever is content. It injects a payload at an entry
node and aims to carry malicious influence to a sensitive sink, a
node holding confidential data or a high-value capability, and there to
trigger exfiltration, an unauthorized action, or onward contagion. This
content-only capability is what (T1) to (T4) share, so constraining how
content moves addresses all four at once. The trusted computing base is
the mediation and control plane of AgentGuard
(Section IV) together with the mesh substrate that carries
it, and AgentGuard trusts no agent and no tool.

Assumptions and scope. Labels ride the signed mediation header,
never the payload, so an agent or tool can neither read, forge, nor strip
them and influences the system only through emitted content. Every
workload reaches the network through its mediator, enforced by
default-deny policy, authenticated identity, and admission-time injection
(Section V), and a side effect that leaves and returns, such as
a posted web page, re-enters through an ingress edge and inherits its
taint. The adversary may know the topology, and in our strongest setting
also the detector and placement (Section VI-E), and it
corrupts at most two tools and one
agent. The weights $w_&lbrace;t&rbrace;$ come from operator asset tiers, and
$\mathcal&lbrace;F&rbrace;$ collects the workflow templates seen in staging traces.

### III-B System Model

We represent a deployment as a directed graph $\mathcal&lbrace;G&rbrace;=(\mathcal&lbrace;V&rbrace;,\mathcal&lbrace;E&rbrace;)$ .
Each node $v\in\mathcal&lbrace;V&rbrace;$ has a type
$\mathrm&lbrace;type&rbrace;(v)\in\&lbrace;\mathsf&lbrace;A&rbrace;,\mathsf&lbrace;T&rbrace;,\mathsf&lbrace;M&rbrace;,\mathsf&lbrace;H&rbrace;,\mathsf&lbrace;X&rbrace;\&rbrace;$
that denotes an agent, a tool, a memory store, a human approval point, or
an external ingress. A directed edge $e=(u,v)\in\mathcal&lbrace;E&rbrace;$ is a
channel that carries messages from $u$ to $v$ , and its type in
$\&lbrace;\textsf&lbrace;a2a&rbrace;,\textsf&lbrace;a2t&rbrace;,\textsf&lbrace;a2m&rbrace;,\textsf&lbrace;a2h&rbrace;,\textsf&lbrace;x2a&rbrace;\&rbrace;$
fixes the channel syntax and the default policy. This typed abstraction
is the agent-plane counterpart of a service-mesh data plane, in which
every inter-service hop is a mediated channel [26]. A
task induces a message flow, a causal directed acyclic graph of
messages rooted at an ingress or human node. Because agents relay and
summarize content, one payload can spawn a chain of derived messages,
which is the structural precondition for contagion. We write
$\mathcal&lbrace;V&rbrace;_&lbrace;\!\star&rbrace;\subseteq\mathcal&lbrace;V&rbrace;$ for the sensitive sinks and $w_&lbrace;t&rbrace;>0$ for
the damage weight of sink $t$ , set from the value $t$ holds.

### III-C Compromise Propagation and the Placement Problem

Propagation. We model how a compromise spreads with an
independent-cascade process on $\mathcal&lbrace;G&rbrace;$ , the standard substrate for
contagion and influence-blocking analysis [33]. A
compromised node $u$ captures a downstream neighbor $v$ across edge
$e=(u,v)$ with base probability $p_&lbrace;e&rbrace;\in[0,1]$ reflecting the channel type
and the susceptibility of $v$ , and agent-to-agent edges carry a higher
$p_&lbrace;e&rbrace;$ than human channels because peer messages receive weaker
scrutiny [10]. A mediator sits on every channel and always
enforces label policy and quarantine state, while AgentGuard additionally
activates a detector of catch-rate $q_&lbrace;e&rbrace;\in[0,1]$ on a chosen
subset of edges. A payload that crosses an active edge $e$ evades its
detector with probability $1-q_&lbrace;e&rbrace;$ , so it traverses $e$ undetected with
probability

|
|
$p_&lbrace;e&rbrace;(x_&lbrace;e&rbrace;)=p_&lbrace;e&rbrace;\,(1-q_&lbrace;e&rbrace;\,x_&lbrace;e&rbrace;),\qquad x_&lbrace;e&rbrace;\in\&lbrace;0,1\&rbrace;,$ |
|
(1) |

where $x_&lbrace;e&rbrace;=1$ indicates that AgentGuard inspects edge $e$ and $x_&lbrace;e&rbrace;=0$
leaves it uninspected. Let $X=\&lbrace;e:x_&lbrace;e&rbrace;=1\&rbrace;$ denote the placement. A catch
does more than absorb one message. The flagging mediator reports the
flow identifier to the control plane, which revokes it, and every
mediator thereafter drops the messages of that flow, so the first catch
anywhere halts the cascade. Section IV details this
mediation and how AgentGuard sets $p_&lbrace;e&rbrace;$ and $q_&lbrace;e&rbrace;$ online.

Objective. Containment turns damage into a race between the
payload and the first catch. For a seed $s$ and a placement $X$ , let
$h(t)$ be the relay hop at which the cascade first reaches sink $t$ , with
$h(t)=\infty$ if it never does, and let $T(X)$ be the hop at which the
first catch fires on an inspected edge, with $T(X)=\infty$ if none does.
Sink $t$ is compromised exactly when the payload arrives no later than
containment, that is when $h(t)\leq T(X)$ , which resolves races in favor
of the attacker. The system-wide expected damage under placement $X$ is

|
|
$\Phi(X)=\mathbb&lbrace;E&rbrace;\Big[\textstyle\sum_&lbrace;t\in\mathcal&lbrace;V&rbrace;_&lbrace;\!\star&rbrace;&rbrace;w_&lbrace;t&rbrace;\,\mathbb&lbrace;1&rbrace;\&lbrace;h(t)\leq T(X),\,h(t)<\infty\&rbrace;\Big],$ |
|
(2) |

where the expectation runs over the seed $s\sim\mathcal&lbrace;D&rbrace;$ , which the
operator estimates from ingress traffic, the cascade randomness, and the
detector outcomes. Inspection is not free. Each active detector consumes
compute and adds latency, exactly as an in-path network function
does [26, 29]. Let $c_&lbrace;e&rbrace;>0$ be the compute cost
of inspecting edge $e$ and $d_&lbrace;e&rbrace;>0$ its added per-message latency. Given a
compute budget $B$ and a per-flow latency bound $L$ over the set
of task flows $\mathcal&lbrace;F&rbrace;$ , AgentGuard selects the placement that
minimizes expected damage by solving

|
|
$\displaystyle\textbf&lbrace;(P0)&rbrace;\quad\min_&lbrace;x\in\&lbrace;0,1\&rbrace;^&lbrace;|\mathcal&lbrace;E&rbrace;|&rbrace;&rbrace;\ $ |
$\displaystyle\Phi(X)$ |
|
(3) |
|
|
s.t. |
$\displaystyle\textstyle\sum_&lbrace;e\in\mathcal&lbrace;E&rbrace;&rbrace;c_&lbrace;e&rbrace;\,x_&lbrace;e&rbrace;\leq B,$ |
|
(4) |
|
|
|
$\displaystyle\textstyle\sum_&lbrace;e\in f&rbrace;d_&lbrace;e&rbrace;\,x_&lbrace;e&rbrace;\leq L,\quad\forall f\in\mathcal&lbrace;F&rbrace;,$ |
|
(5) |
|
|
|
$\displaystyle x_&lbrace;e&rbrace;=1,\quad\forall e\in\mathcal&lbrace;E&rbrace;_&lbrace;\mathrm&lbrace;mand&rbrace;&rbrace;.$ |
|
(6) |

Constraint (4) caps the total inspection cost,
(5) keeps every task flow within its latency bound, and
(6) pins mandatory inspection on the edges that enter
human-gated or maximal-capability sinks. It is convenient to work with
the equivalent risk reduction, or damage averted,

|
|
$R(X)=\Phi(\varnothing)-\Phi(X),$ |
|
(7) |

so that (P0) maximizes $R$ subject to the same constraints. It
places a budgeted set of in-path detection functions so that containment
fires as early as possible on every attack path, generalizing monitor and
network-function placement [28, 29] to a typed,
risk-weighted agent graph, and influence blocking and outbreak
detection [33, 31] to heterogeneous
inspection cost under a latency constraint.

Fig. 2: Overview of the AgentGuard architecture. A mediator guards every channel, and the control plane activates inspection on selected channels.

Two challenges. (P0) is NP-hard, since it
encodes budgeted maximum coverage (Theorem 1), and its risk
parameters $p_&lbrace;e&rbrace;$ and $w_&lbrace;t&rbrace;$ are unknown in advance and drift as tasks,
content, and adversaries change, so an offline solution decays.
Section IV answers the first with a submodular greedy
algorithm and the second with an online scheme that re-solves as beliefs
update, both enforced by the in-path mediator.

## IV The AgentGuard Solution

In this section, we present the details of the AgentGuard framework,
whose design pursues four goals drawn from Section III. Mediation authorizes
every inter-node message on the hop it traverses [3],
provenance lets label state survive relaying so that taint and
lineage do not reset at an agent boundary [4, 5],
containment makes the first catch quarantine the whole flow before
it reaches a sensitive sink, and resource awareness spends costly
inspection [26] only where it removes the most attack
reachability.

As Figure 2 shows, AgentGuard splits into a data plane and a
control plane [3, 26]. The data plane is a set
of lightweight mediators, one per channel, that enforce label
policy on each message in path like a service-mesh sidecar. The control
plane compiles operator policy, places inspection under the budget of
(P0), and aggregates a tamper-evident provenance store that both
feeds online risk estimates and supports audit. Three mechanisms realize
the design, namely an in-path mediator that maintains and acts on message
labels (Section IV-A), a risk-aware placement routine
(Section IV-B), and an online adapter that re-places
inspection as beliefs drift (Section IV-C), and
Section IV-D proves the guarantees.

### IV-A Message Labels and In-Path Mediation

Label state. Every message $m$ carries a four-part label state
$\lambda(m)=(\ell^&lbrace;\mathrm&lbrace;p&rbrace;&rbrace;(m),\ell^&lbrace;\mathrm&lbrace;s&rbrace;&rbrace;(m),\ell^&lbrace;\mathrm&lbrace;c&rbrace;&rbrace;(m),\tau(m))$ , adapted from
decentralized information-flow
control [4] and network
provenance [5]. The provenance $\ell^&lbrace;\mathrm&lbrace;p&rbrace;&rbrace;(m)\in 2^&lbrace;\mathcal&lbrace;V&rbrace;&rbrace;$
is the set of source nodes whose content contributed to $m$ . The
sensitivity $\ell^&lbrace;\mathrm&lbrace;s&rbrace;&rbrace;(m)$ is a confidentiality level from a lattice
$\mathcal&lbrace;L&rbrace;$ . The capability $\ell^&lbrace;\mathrm&lbrace;c&rbrace;&rbrace;(m)\subseteq\mathcal&lbrace;C&rbrace;$ is the set of
privileged actions that $m$ is authorized to trigger, which supports
least-privilege mediation [17]. The taint keeps two
tracks $\tau(m)=(\bar&lbrace;\tau&rbrace;(m),\hat&lbrace;\tau&rbrace;(m))$ , namely a conservative floor
that only rises along a flow and drives enforcement, and a calibrated
posterior that may fall on negative evidence and drives prioritization
and placement, so the plane acts monotonically without ossifying its
risk estimates.

Label initialization. An ingress message from $x$ starts with
provenance $\&lbrace;x\&rbrace;$ , its declared source sensitivity, capability
$\gamma(x)$ , empty for external content, and its ingress-class taint
prior $\tau_&lbrace;0&rbrace;$ , whose errors fade as each inspection scales the odds by
$\alpha/\beta\approx 31$ on a flag and by $(1-\alpha)/(1-\beta)\approx 0.06$
on a pass.

Label propagation. When a node $v$ consumes an incoming set of
messages $\mathcal&lbrace;I&rbrace;$ and emits a message $m$ , the mediator derives the
label state of $m$ by a monotone operator. As mediators cannot infer
semantic dependence, $\mathcal&lbrace;I&rbrace;$ conservatively holds every message,
tool result, and memory read delivered to $v$ in the flow of $m$ , and a
memory item keeps the label it was written with, so concurrent flows
interact only through labeled memory. Provenance and sensitivity take
the lattice join, which matches the conservative rule that taint spreads
in dynamic information-flow tracking [27], giving

|
|
$\displaystyle\ell^&lbrace;\mathrm&lbrace;p&rbrace;&rbrace;(m)$ |
$\displaystyle=\&lbrace;v\&rbrace;\cup\textstyle\bigcup_&lbrace;m^&lbrace;\prime&rbrace;\in\mathcal&lbrace;I&rbrace;&rbrace;\ell^&lbrace;\mathrm&lbrace;p&rbrace;&rbrace;(m^&lbrace;\prime&rbrace;),$ |
|
(8) |
|
|
$\displaystyle\ell^&lbrace;\mathrm&lbrace;s&rbrace;&rbrace;(m)$ |
$\displaystyle=\textstyle\bigsqcup_&lbrace;m^&lbrace;\prime&rbrace;\in\mathcal&lbrace;I&rbrace;&rbrace;\ell^&lbrace;\mathrm&lbrace;s&rbrace;&rbrace;(m^&lbrace;\prime&rbrace;).$ |
|
(9) |

Capability is delegated under least privilege, so an emitted message
inherits no more authority than the intersection of its inputs and the
static grant $\gamma(v)$ of the emitting node, namely

|
|
$\ell^&lbrace;\mathrm&lbrace;c&rbrace;&rbrace;(m)=\gamma(v)\cap\textstyle\bigcap_&lbrace;m^&lbrace;\prime&rbrace;\in\mathcal&lbrace;I&rbrace;&rbrace;\ell^&lbrace;\mathrm&lbrace;c&rbrace;&rbrace;(m^&lbrace;\prime&rbrace;).$ |
|
(10) |

Absent inspection, both taint tracks follow a noisy-OR rule, since
relaying a payload does not remove its potency, which gives

|
|
$\hat&lbrace;\tau&rbrace;(m)=1-\!\!\textstyle\prod\limits_&lbrace;m^&lbrace;\prime&rbrace;\in\mathcal&lbrace;I&rbrace;&rbrace;\!\big(1-\hat&lbrace;\tau&rbrace;(m^&lbrace;\prime&rbrace;)\big),\quad\bar&lbrace;\tau&rbrace;(m)=1-\!\!\textstyle\prod\limits_&lbrace;m^&lbrace;\prime&rbrace;\in\mathcal&lbrace;I&rbrace;&rbrace;\!\big(1-\bar&lbrace;\tau&rbrace;(m^&lbrace;\prime&rbrace;)\big).$ |
|
(11) |

Bayesian taint update. On an inspected edge, the mediator runs a
detector, a guardrail classifier or an LLM judge, whose output is a binary
variable $o$ with true-positive rate $\alpha=\mathbb&lbrace;P&rbrace;[o&lbrace;=&rbrace;1\mid\text&lbrace;malicious&rbrace;]$
and false-positive rate $\beta=\mathbb&lbrace;P&rbrace;[o&lbrace;=&rbrace;1\mid\text&lbrace;benign&rbrace;]$ . Treating the
incoming posterior as a prior, the mediator sharpens it by Bayes’ rule as

|
|
$\hat&lbrace;\tau&rbrace;^&lbrace;+&rbrace;(m)=\frac&lbrace;\alpha^&lbrace;o&rbrace;(1-\alpha)^&lbrace;1-o&rbrace;\,\hat&lbrace;\tau&rbrace;(m)&rbrace;&lbrace;\alpha^&lbrace;o&rbrace;(1-\alpha)^&lbrace;1-o&rbrace;\,\hat&lbrace;\tau&rbrace;(m)+\beta^&lbrace;o&rbrace;(1-\beta)^&lbrace;1-o&rbrace;\,(1-\hat&lbrace;\tau&rbrace;(m))&rbrace;,$ |
|
(12) |

and the floor absorbs the update without ever falling, as

|
|
$\bar&lbrace;\tau&rbrace;^&lbrace;+&rbrace;(m)=\max\big\&lbrace;\bar&lbrace;\tau&rbrace;(m),\ \hat&lbrace;\tau&rbrace;^&lbrace;+&rbrace;(m)\big\&rbrace;.$ |
|
(13) |

The control plane uses the running posterior on each channel as its
estimate $\hat&lbrace;p&rbrace;_&lbrace;e&rbrace;$ of $p_&lbrace;e&rbrace;$ , so a negative observation relaxes placement
but never enforcement, which acts on $\bar&lbrace;\tau&rbrace;$ alone. Because
$\hat&lbrace;\tau&rbrace;$ describes whether a message is malicious while $p_&lbrace;e&rbrace;$
describes whether a compromised source captures its successor, $\hat&lbrace;p&rbrace;_&lbrace;e&rbrace;$
serves as a prioritization signal, and the placement guarantees hold for
$R$ evaluated at $\hat&lbrace;p&rbrace;_&lbrace;e&rbrace;$ . When the floor exceeds a threshold $\theta$ , or a
requested action exceeds $\ell^&lbrace;\mathrm&lbrace;c&rbrace;&rbrace;(m)$ (with $\mathrm&lbrace;req&rbrace;(m)$ the capability
it requires, parsed from the tool-call schema), the mediator applies the
least restrictive policy action among pass, redact, quarantine, and
human-gate. A policy-listed sanitizer or a human gate may declassify, that is
re-grant capability or lower sensitivity. Because labels ride the
mediation layer, they survive summarization, and only declassification,
never relaying, relaxes them.
Algorithm 1 states the per-message procedure.

Algorithm 1 In-Path Mediation of message $m$

Input : message $m$ on edge $e$ ; inputs $\mathcal&lbrace;I&rbrace;$ ; placement $X$ ;
policy $(\theta,\gamma)$ ; rates $(\alpha_&lbrace;e&rbrace;,\beta_&lbrace;e&rbrace;)$

Output : action $a$ ; label state $\lambda(m)$

1
$\ell^&lbrace;\mathrm&lbrace;p&rbrace;&rbrace;(m)\!\leftarrow\!\&lbrace;v\&rbrace;\cup\bigcup_&lbrace;m^&lbrace;\prime&rbrace;&rbrace;\ell^&lbrace;\mathrm&lbrace;p&rbrace;&rbrace;(m^&lbrace;\prime&rbrace;)$ ; $\ell^&lbrace;\mathrm&lbrace;s&rbrace;&rbrace;(m)\!\leftarrow\!\bigsqcup_&lbrace;m^&lbrace;\prime&rbrace;&rbrace;\ell^&lbrace;\mathrm&lbrace;s&rbrace;&rbrace;(m^&lbrace;\prime&rbrace;)$

2
$\ell^&lbrace;\mathrm&lbrace;c&rbrace;&rbrace;(m)\leftarrow\gamma(v)\cap\bigcap_&lbrace;m^&lbrace;\prime&rbrace;&rbrace;\ell^&lbrace;\mathrm&lbrace;c&rbrace;&rbrace;(m^&lbrace;\prime&rbrace;)$

3
$\hat&lbrace;\tau&rbrace;(m),\bar&lbrace;\tau&rbrace;(m)\leftarrow$ noisy-OR joins of Eq. (11)

4
if $e\in X$ then

5
$o\leftarrow\textsc&lbrace;Detect&rbrace;(m)$ ; $\hat&lbrace;\tau&rbrace;(m)\leftarrow\textsc&lbrace;Bayes&rbrace;(\hat&lbrace;\tau&rbrace;(m),o;\alpha_&lbrace;e&rbrace;,\beta_&lbrace;e&rbrace;)$ // Eq. (12)

6
$\bar&lbrace;\tau&rbrace;(m)\leftarrow\max\&lbrace;\bar&lbrace;\tau&rbrace;(m),\hat&lbrace;\tau&rbrace;(m)\&rbrace;$ // Eq. (13)

7
if $\bar&lbrace;\tau&rbrace;(m)\geq\theta$ or $\ell^&lbrace;\mathrm&lbrace;c&rbrace;&rbrace;(m)\not\supseteq\mathrm&lbrace;req&rbrace;(m)$ then

8
$a\leftarrow\textsc&lbrace;Act&rbrace;(\bar&lbrace;\tau&rbrace;(m),\ell^&lbrace;\mathrm&lbrace;s&rbrace;&rbrace;(m),\mathrm&lbrace;type&rbrace;(e))$

9
if $a=\textsf&lbrace;quarantine&rbrace;$ then drop $m$ , revoke its flow, freeze $v$ , alert

10
else

11
$a\leftarrow\textsf&lbrace;pass&rbrace;$

12
append $\langle m,\lambda(m),a\rangle$ to the provenance store; return $(a,\lambda(m))$

The mediator keeps one invariant (Lemma 1), namely that
its conservative floor never decreases along a flow, which lets a downstream
mediator act on a threat that originated many hops upstream. The floor is
thus a monotone enforcement score rather than a probabilistic bound on
true risk.

### IV-B Risk-Aware Inspection Placement

The control plane solves (P0) to decide which channels host an
active detector. Since $R(\cdot)$ is monotone submodular
(Theorem 2), a greedy rule that adds the channel with the
largest marginal reduction per unit cost, paired with a uniform-gain
pass, is near optimal. Algorithm 2 runs both passes
with CELF-style lazy evaluation [31], recomputing a
gain only when it is stale at the top of the queue, on $N$ shared
Monte-Carlo live-arc realizations [32].

Algorithm 2 Two-Pass Lazy-Greedy Placement

Input : graph $\mathcal&lbrace;G&rbrace;$ ; costs $c$ ; latencies $d$ ; budget $B$ ; bound
$L$ ; flows $\mathcal&lbrace;F&rbrace;$ ; mandatory set $\mathcal&lbrace;E&rbrace;_&lbrace;\mathrm&lbrace;mand&rbrace;&rbrace;$ ; samples $N$

Output : placement $X$

1
sample $N$ live-arc and catch-coin realizations (shared by both passes)

2
foreach $\mathrm&lbrace;key&rbrace;\in\&lbrace;\widehat&lbrace;\Delta&rbrace;(e\mid X)/c_&lbrace;e&rbrace;,\ \widehat&lbrace;\Delta&rbrace;(e\mid X)\&rbrace;$ do

3
$X\leftarrow\mathcal&lbrace;E&rbrace;_&lbrace;\mathrm&lbrace;mand&rbrace;&rbrace;$ ; foreach $e\notin X$ do compute $\delta_&lbrace;e&rbrace;$ by $\mathrm&lbrace;key&rbrace;$ ; mark $e$ fresh

4
push all $e$ into a max-heap $Q$ keyed by $\delta_&lbrace;e&rbrace;$

5
while $Q\neq\varnothing$ and $\sum_&lbrace;e\in X&rbrace;c_&lbrace;e&rbrace;<B$ do

6
$e\leftarrow Q.\mathrm&lbrace;pop&rbrace;()$

7
if $e$ is stale then

8
recompute $\delta_&lbrace;e&rbrace;$ ; mark $e$ fresh; reinsert $e$

9
else

10
if $X\cup\&lbrace;e\&rbrace;$ meets $B$ and $L$ then

11
$X\leftarrow X\cup\&lbrace;e\&rbrace;$ ; mark all edges stale

12
record $X_&lbrace;\mathrm&lbrace;key&rbrace;&rbrace;\leftarrow X$

13
return $\arg\max\&lbrace;\widehat&lbrace;R&rbrace;(X_&lbrace;\mathrm&lbrace;key&rbrace;&rbrace;)\&rbrace;$ over the two passes

### IV-C Online Adaptation

The risk parameters that drive (P0) drift as tasks arrive,
content changes, and adversaries adapt, so a placement that was optimal
last hour can decay. AgentGuard therefore treats placement as an online
decision over rounds. In round $t$ the provenance store yields an updated
risk-reduction function $R_&lbrace;t&rbrace;$ , and the adapter must commit a placement
$X_&lbrace;t&rbrace;$ before it sees $R_&lbrace;t&rbrace;$ in full. The key idea is to run one no-regret
learner per greedy slot and to compose their choices, which is the online
counterpart of the greedy rule [36]. Slot $j$ samples
a feasible channel by its weights and reweights every channel by the
marginal reduction it adds to the slots below, which is available for
unchosen channels too because $R_&lbrace;t&rbrace;$ is recomputed from the updated
beliefs. Excluding channels already chosen by a lower slot is covered by
the analysis of Theorem 4, while the budget and latency
filter keeps every placement deployable. The adapter
reuses the previous placement as a warm start, so a round costs far less
than a solve from scratch, and it re-solves fully when the aggregate
belief drift

|
|
$D_&lbrace;t&rbrace;=\frac&lbrace;\sum_&lbrace;e\in\mathcal&lbrace;E&rbrace;&rbrace;\,\lvert\hat&lbrace;p&rbrace;^&lbrace;(t)&rbrace;_&lbrace;e&rbrace;-\tilde&lbrace;p&rbrace;_&lbrace;e&rbrace;\rvert&rbrace;&lbrace;\sum_&lbrace;e\in\mathcal&lbrace;E&rbrace;&rbrace;\tilde&lbrace;p&rbrace;_&lbrace;e&rbrace;&rbrace;$ |
|
(14) |

exceeds a trigger $\delta$ , where $\hat&lbrace;p&rbrace;^&lbrace;(t)&rbrace;_&lbrace;e&rbrace;$ is the current belief
and $\tilde&lbrace;p&rbrace;_&lbrace;e&rbrace;$ the belief at the last full solve.
Section IV-D shows that, under a cardinality budget,
this scheme is no-regret against the best fixed placement in hindsight,
up to the same $(1-1/e)$ factor that bounds the offline greedy.

Algorithm 3 Online Placement Adaptation

Input : slots $k$ ; rate $\eta$ ; trigger $\delta$ ; rounds $T$

1
each slot $j\in[k]$ holds weights $w_&lbrace;j&rbrace;(e)=1$ for all $e\in\mathcal&lbrace;E&rbrace;$

2
for $t=1$ to $T$ do

3
$X_&lbrace;t&rbrace;\leftarrow\mathcal&lbrace;E&rbrace;_&lbrace;\mathrm&lbrace;mand&rbrace;&rbrace;$

4
for $j=1$ to $k$ do

5
add a feasible $e_&lbrace;j&rbrace;\notin X_&lbrace;t&rbrace;$ sampled $\propto w_&lbrace;j&rbrace;(\cdot)$ to $X_&lbrace;t&rbrace;$

6
deploy $X_&lbrace;t&rbrace;$ ; observe $R_&lbrace;t&rbrace;$ from the provenance store

7
foreach slot $j$ , channel $e$ do $w_&lbrace;j&rbrace;(e)\leftarrow w_&lbrace;j&rbrace;(e)\exp\!\big(\eta\,\Delta_&lbrace;t&rbrace;(e\mid X_&lbrace;t&rbrace;^&lbrace;<j&rbrace;)\big)$

8
if $D_&lbrace;t&rbrace;>\delta$ by Eq. (14) then

9
re-solve by Alg. 2; reset weights; $\tilde&lbrace;p&rbrace;\leftarrow\hat&lbrace;p&rbrace;^&lbrace;(t)&rbrace;$

### IV-D Guarantees

We now establish that AgentGuard is sound, that its placement is near
optimal both offline and online, and that inspection provably bounds
contagion.

###### Lemma 1 (Mediation soundness).

For every message $m$ that Algorithm 1 forwards,
$\ell^&lbrace;\mathrm&lbrace;p&rbrace;&rbrace;(m)$ contains every source whose content reached $m$ through its
input sets, and the
conservative taint $\bar&lbrace;\tau&rbrace;(m)$ is non-decreasing along any flow.
Moreover, if $m$ is truly malicious and crosses an inspected edge with
detector rate $\alpha$ and posterior prior $\hat&lbrace;\tau&rbrace;(m)\geq\tau_&lbrace;0&rbrace;$ , then
with the threshold set to
$\theta\leq\alpha\tau_&lbrace;0&rbrace;/(\alpha\tau_&lbrace;0&rbrace;+\beta(1-\tau_&lbrace;0&rbrace;))$ the mediator flags
$m$ with probability at least $\alpha$ .

###### Proof.

Provenance completeness follows by induction on flow length, since
Eq. (8) unions every input’s provenance, and the floor never
falls because the noisy-OR of Eq. (11) dominates every input
floor while Eq. (13) only raises it. A malicious message
yields $o&lbrace;=&rbrace;1$ with probability at least $\alpha$ , and then
Eq. (12), increasing in the prior, maps $\tau_&lbrace;0&rbrace;$ to at least
$\theta$ by calibration, so Eq. (13) lifts the floor and the
message is flagged.
∎

###### Theorem 1 (Hardness).

(P0) is NP-hard, and it remains NP-hard when
$d_&lbrace;e&rbrace;=0$ and inspection is uniform-cost.

###### Proof sketch.

We reduce from budgeted maximum coverage [28]. Each
element $x_&lbrace;j&rbrace;\in U$ gets a uniformly drawn seed $s_&lbrace;j&rbrace;$ with a private
three-hop path to a unit-weight sink $t_&lbrace;j&rbrace;$ , and each subset $S_&lbrace;i&rbrace;$ gets a
unit-cost gadget edge $e_&lbrace;i&rbrace;$ with $q_&lbrace;e_&lbrace;i&rbrace;&rbrace;&lbrace;=&rbrace;1$ , reached from $s_&lbrace;j&rbrace;$ at
hop 2 exactly when $x_&lbrace;j&rbrace;\in S_&lbrace;i&rbrace;$ . All other edges have $q&lbrace;=&rbrace;0$ , so an
optimal placement uses only gadget edges, and $p_&lbrace;e&rbrace;&lbrace;=&rbrace;1$ , $d_&lbrace;e&rbrace;&lbrace;=&rbrace;0$ make
the cascade deterministic. The first catch fires at hop $2<3=h(t_&lbrace;j&rbrace;)$ iff
a chosen subset covers $x_&lbrace;j&rbrace;$ , so
$R(X)=\lvert\bigcup_&lbrace;i\in X&rbrace;S_&lbrace;i&rbrace;\rvert/\lvert U\rvert$ , and the probabilistic
cascade only generalizes this instance.
∎

###### Theorem 2 (Submodularity and approximation).

$R(\cdot)$ is non-negative, monotone non-decreasing, and submodular.
For the budget-only problem, (P0) without the latency
constraints (5), the lazy-greedy pass of
Algorithm 2 under a cardinality budget $|X|\leq k$
returns $X$ with $R(X)\geq(1-1/e)\,R(X^&lbrace;\star&rbrace;)$ . Under the knapsack
budget (4), returning the better of the benefit-cost and uniform-gain
passes guarantees $R(X)\geq\frac&lbrace;1&rbrace;&lbrace;2&rbrace;(1-1/e)\,R(X^&lbrace;\star&rbrace;)$ , and partial
enumeration over triples recovers the full $(1-1/e)$ factor. No polynomial-time algorithm
improves on $(1-1/e)$ unless $\mathrm&lbrace;P&rbrace;=\mathrm&lbrace;NP&rbrace;$ [37].

###### Proof sketch.

Fix a realization $g$ , a seed from $\mathcal&lbrace;D&rbrace;$ with independent live
and catch coins per edge [32], under which the
unimpeded cascade is deterministic. With $h_&lbrace;g&rbrace;(t)$ the hop at which it
first reaches sink $t$ and $\tau_&lbrace;g&rbrace;(e)$ the hop of the first catching
crossing of $e$ ( $\infty$ if none), the first catch under $X$ fires at
$T_&lbrace;g&rbrace;(X)=\min_&lbrace;e\in X&rbrace;\tau_&lbrace;g&rbrace;(e)$ and averts $R_&lbrace;g&rbrace;(X)=\varphi_&lbrace;g&rbrace;\big(T_&lbrace;g&rbrace;(X)\big)$
for the non-increasing tally
$\varphi_&lbrace;g&rbrace;(T)=\sum_&lbrace;t:\,h_&lbrace;g&rbrace;(t)<\infty&rbrace;w_&lbrace;t&rbrace;\,\mathbb&lbrace;1&rbrace;\&lbrace;h_&lbrace;g&rbrace;(t)>T\&rbrace;$ with
$\varphi_&lbrace;g&rbrace;(\infty)=0$ . Adding an edge only lowers the minimum, so $R_&lbrace;g&rbrace;$
is monotone, and comparing the marginals of $e$ through $\varphi_&lbrace;g&rbrace;$ at
$\min\&lbrace;\tau_&lbrace;g&rbrace;(e),T_&lbrace;g&rbrace;(\cdot)\&rbrace;$ for $X\subseteq Y$ gives
$\Delta(e\mid Y)\leq\Delta(e\mid X)$ , the penalty-reduction argument of
outbreak detection [31]. Expectation over $g$
preserves both properties, and the cardinality bound with exact lazy
evaluation follows [30, 31]. Under
the knapsack budget the benefit-cost pass alone can be arbitrarily poor,
but the better of the two passes attains
$\frac&lbrace;1&rbrace;&lbrace;2&rbrace;(1-1/e)$ [31] and partial enumeration of
seed triples attains $(1-1/e)$ [38]. Tightness
is inherited from the coverage embedding of Theorem 1.
∎

Scope and sampling. $X^&lbrace;\star&rbrace;$ is the budget-only optimum.
Algorithm 2 enforces (5) as a feasibility
filter, to which these factors do not extend, although it tracks the
exact optimum of (P0) within a few points
(Section VI-D). It maximizes the sample mean $\widehat&lbrace;R&rbrace;$
of $N$ realizations, itself monotone submodular, and since each
$R_&lbrace;g&rbrace;\in[0,W]$ with $W=\sum_&lbrace;t&rbrace;w_&lbrace;t&rbrace;$ , Hoeffding’s inequality gives
$|\widehat&lbrace;R&rbrace;-R|\leq\epsilon$ uniformly with probability $1-\rho$ once
$N=O\big(W^&lbrace;2&rbrace;(K\log|\mathcal&lbrace;E&rbrace;|+\log(1/\rho))/\epsilon^&lbrace;2&rbrace;\big)$ for
$K=\lfloor B/c_&lbrace;\min&rbrace;\rfloor$ , so $R(X)\geq c\,R(X^&lbrace;\star&rbrace;)-2\epsilon$ for
the factor $c$ of Theorem 2.

###### Theorem 3 (Containment).

Suppose each inspected crossing of an attacker-controlled flow flags it
with probability at least $\eta_&lbrace;0&rbrace;$ given the flow’s history
(Lemma 1 gives $\eta_&lbrace;0&rbrace;=\alpha$ while the prior stays at
least $\tau_&lbrace;0&rbrace;$ ), and revocation is immediate. Let $D$ be the number of
inspected crossings the flow survives before its first flag. Then $D$ is
stochastically dominated by a geometric variable with parameter $\eta_&lbrace;0&rbrace;$ ,
so $\mathbb&lbrace;E&rbrace;[D]\leq(1-\eta_&lbrace;0&rbrace;)/\eta_&lbrace;0&rbrace;$ and $\mathbb&lbrace;P&rbrace;[D\geq d]\leq(1-\eta_&lbrace;0&rbrace;)^&lbrace;d&rbrace;$ . If
every path meets an inspected edge at least once every $\sigma$ relay
hops, the flow is quarantined within $H\leq\sigma(D+1)$ relay hops, so
$\mathbb&lbrace;E&rbrace;[H]\leq\sigma/\eta_&lbrace;0&rbrace;$ . If every entry-to-sink path carries at least
$\kappa$ inspected hops, then
$\Phi(X)\leq(1-\eta_&lbrace;0&rbrace;)^&lbrace;\kappa&rbrace;\sum_&lbrace;t\in\mathcal&lbrace;V&rbrace;_&lbrace;\!\star&rbrace;&rbrace;w_&lbrace;t&rbrace;$ .

###### Proof.

Each inspected crossing flags with conditional probability at least
$\eta_&lbrace;0&rbrace;$ and one flag quarantines the whole flow, so $D$ is dominated by
the failures before the first success of Bernoulli( $\eta_&lbrace;0&rbrace;$ ) trials,
giving the mean and tail. Every $\sigma$ consecutive hops of a path hold
an inspected crossing, so a branch at relay depth $\sigma(D+1)$ has made
$D+1$ of them, the last of which flags, and hence
$\mathbb&lbrace;E&rbrace;[H]\leq\sigma(\mathbb&lbrace;E&rbrace;[D]+1)\leq\sigma/\eta_&lbrace;0&rbrace;$ . A sink at inspected-depth
$\kappa$ is reached only if $D\geq\kappa$ , of probability at most
$(1-\eta_&lbrace;0&rbrace;)^&lbrace;\kappa&rbrace;$ , and summing $w_&lbrace;t&rbrace;$ gives the bound on $\Phi(X)$ .
∎

Mediators inspect before forwarding, so a flag on a sink’s incoming edge
precedes delivery and action, and since revocation lands within 40 ms at
P95 (Section V), concurrent branches advance only by
messages already in flight.

###### Theorem 4 (No-regret online placement).

Let each round $t$ present a monotone submodular $R_&lbrace;t&rbrace;$ bounded by $R_&lbrace;\max&rbrace;$
under a cardinality budget $k$ with no latency constraint, with the
marginals of all channels observed. Over $T$ rounds without a reset,
Algorithm 3 produces placements $X_&lbrace;1&rbrace;,\dots,X_&lbrace;T&rbrace;$ with

|
|
$\displaystyle\textstyle\sum_&lbrace;t=1&rbrace;^&lbrace;T&rbrace;R_&lbrace;t&rbrace;(X_&lbrace;t&rbrace;)\ \geq&lbrace;&rbrace;$ |
$\displaystyle(1-1/e)\max_&lbrace;|X|\leq k&rbrace;\textstyle\sum_&lbrace;t=1&rbrace;^&lbrace;T&rbrace;R_&lbrace;t&rbrace;(X)$ |
|
(15) |
|
|
|
$\displaystyle-\ O\!\big(k\,R_&lbrace;\max&rbrace;\sqrt&lbrace;T\log|\mathcal&lbrace;E&rbrace;|&rbrace;\big).$ |
|

The time-averaged reduction thus approaches $(1-1/e)$ of the best fixed
placement at rate $O(k\sqrt&lbrace;\log|\mathcal&lbrace;E&rbrace;|/T&rbrace;)$ . With $r$ resets, the regret is $O\big(kR_&lbrace;\max&rbrace;\sqrt&lbrace;(r&lbrace;+&rbrace;1)T\log|\mathcal&lbrace;E&rbrace;|&rbrace;\big)$ .

###### Proof sketch.

Slot $j$ is a multiplicative-weights expert on the marginal
$\Delta_&lbrace;t&rbrace;(\cdot\mid X_&lbrace;t&rbrace;^&lbrace;<j&rbrace;)$ [36], with regret
$O(R_&lbrace;\max&rbrace;\sqrt&lbrace;T\log|\mathcal&lbrace;E&rbrace;|&rbrace;)$ against the best fixed channel.
Excluding channels chosen below only moves probability off
zero-marginal actions, so it never lowers a slot’s expected gain.
Submodularity of each $R_&lbrace;t&rbrace;$ lets the greedy analysis lose only $(1-1/e)$ ,
and summing the $k$ regrets gives Eq. (15). Under resets,
per-epoch bounds hold against a placement fixed within each epoch, which
dominates the best fixed one, and Cauchy–Schwarz combines them.
∎

Complexity. Algorithm 1 costs
$O(|\mathcal&lbrace;I&rbrace;|)$ plus one detector call per message, a gain estimate in
Algorithm 2 costs $O(N(|\mathcal&lbrace;V&rbrace;|+|\mathcal&lbrace;E&rbrace;|))$ with lazy
evaluation cutting recomputations by orders of
magnitude [31], and a round of Algorithm 3
costs $O(k|\mathcal&lbrace;E&rbrace;|)$ .

## V Implementation

In this section, we present the implementation details of AgentGuard.

Prototype. Each mediator is an Envoy WebAssembly filter in Rust
that the mesh injects next to every agent, tool, and memory endpoint, the
natural place to apply per-message policy in a sidecar data
plane [26]. Codec plugins parse HTTP and gRPC traffic as
OpenAI-style tool-call JSON and MCP and A2A-style
messages [2], so mediation covers every protocol our
agents speak. Labels travel in a compact context header,
signed with a per-mediator Ed25519 key, so no agent or tool can read,
forge, or strip them. The control plane compiles operator policy from
YAML that declares the sinks and weights $w_&lbrace;t&rbrace;$ , the grants $\gamma(v)$ ,
the sensitivity lattice, the mandatory edges, and the gate rules. It runs
Algorithms 2 and 3, pushes per-channel
decisions over an xDS-style gRPC stream, and appends mediator evidence to
a hash-chained provenance store.

Bypass resistance and quarantine. The mesh, not the mediator,
prevents circumvention, since mutual-TLS identity, default-deny policies that
leave the mediated channel as the only path off a pod, admission-time
sidecar injection, and locked egress deny a corrupted agent any side
channel. On a quarantine the mediator drops the message, the control
plane revokes the flow identifier at every mediator within about 40 ms
at the 95th percentile,
and the emitter’s egress is frozen. Quarantine is flow-scoped, so
sibling tasks continue and repeated flags escalate to a node freeze, while
a human gate reviews each one and releases a false quarantine by replaying
the flow from its provenance checkpoint.

Detectors. Inspection is a two-tier cascade in which every
placed channel runs a fast prompt-injection classifier in path and
escalates to a guardrail LLM judge on an uncertainty-band score or a
mandatory channel, which concerns about 0.7% of messages.
Calibrated on held-out corpora, the classifier operates at a
true-positive rate of 0.94 at 0.03 false positives and the judge at 0.97
at 0.04, the $(\alpha_&lbrace;e&rbrace;,\beta_&lbrace;e&rbrace;)$ of Eq. (12).

Testbed. Table I fixes the default
configuration, with 24 agent personas over three open models on a
46-node, 112-channel graph, driven by established prompt-injection and
tool-compromise benchmarks [39, 21]
plus an agent-to-agent propagation workload seeded at ingress.
The control plane is light, as a full solve of Algorithm 2
takes 0.12 s at $|\mathcal&lbrace;E&rbrace;|=112$ and 3.8 s at $|\mathcal&lbrace;E&rbrace;|=640$ ( $N=200$ ), a
warm online round costs 4 ms, and the plane re-solves every 30 s or on
the drift trigger of Eq. (14) with $\delta=0.2$ . Provenance
records average 180 bytes, about 1.9 GB per day at our load, and one
mediator core sustains about 1,150 messages per second at the headline
12% overhead.

Mediation walkthrough. On a message to the firewall tool, the
mediator joins the signed labels by Eqs. (8)
to (11), escalates an ambiguous classifier score to the
judge, and checks floor, capability, and sensitivity before it passes,
redacts, gates, or quarantines the message and logs a signed record, as
in the inset of Figure 2.

## VI Evaluation

In this section, we present an extensive evaluation of AgentGuard.
Specifically, we evaluate whether AgentGuard reduces attack success
(Section VI-A), contains contagion rather than merely detecting it
(Section VI-B), scales at low cost (Section VI-C),
places inspection well (Section VI-D), and survives an adaptive
adversary while each component pulls its weight (Section VI-E).

Setup. Table I fixes the environment. The default
graph carries 46 nodes and 112 typed channels, and each trial runs 300
benign flows over six operational templates plus the 1,200-sample attack
suite spanning the four classes of Section III-A, seeded at
ingress and relayed across the graph, with five seeds per point.
Metrics. We report the targeted attack success rate (ASR), the
fraction of attack flows that reach a sensitive sink and fire their goal
predicate there (an executed canary action or an exfiltrated marked
secret), along with reach, the fraction of sinks receiving
attacker-derived content, the false-positive rate (FPR) on benign
traffic, task utility, the fraction of benign flows an oracle checker
accepts, the added P99 latency per mediated action, and the CPU plus
memory overhead over the undefended mesh.
Schemes. We compare eight schemes. Besides No-Defense,
they include Spotlight, per-agent prompt hardening with an
instruction hierarchy [25], and
Tool-Filter, a per-agent screen on tool calls and results that is
the strongest per-agent defense in AgentDojo [39].
Ingress-Guard places a classifier at entry points only,
Btw-Place sites the budget and detectors of AgentGuard by edge
betweenness [28], and the resource-blind
All-Hops-Clf and All-Hops-LLM run the fast classifier or
the guardrail LLM on every channel.

TABLE I: Prototype and default experiment configuration.

|

Component
|

Configuration
|
|

Mesh & mediator
|

K8s 1.29, Istio 1.24 mTLS; Envoy Rust Wasm filter
|
|

Control plane
|

Go service, Python solver; xDS push
|
|

Labels on wire
|

Signed context header (Ed25519), 142 B median
|
|

Serving
|

vLLM 0.6.3 on 4 $\times$ A100 80 GB; 2 $\times$ Jetson Orin
|
|

Agent models
|

Llama-3.1-8B, Qwen2.5-7B/14B (24 personas)
|
|

Detectors
|

Prompt-Guard-2-86M; Llama-Guard-3-8B judge
|
|

Stores
|

Qdrant 1.12; hash-chained PostgreSQL 16 provenance
|
|

Topology
|

46 nodes (24 A/11 T/6 M/2 H/3 X), 112 channels
|
|

Workload
|

300 benign flows (6 templates); 1,200 attacks (300/400/250/250 per T1 to T4)
|

### VI-A End-to-End Effectiveness

Table II reports end-to-end results and Figure 3 breaks
attack success down by class. AgentGuard lowers targeted ASR from 55.5% to
6.8% and contagion reach from 82% to 12%,
the best security in the comparison, while it keeps task utility at 67%,
within two points of the undefended ceiling of 69%.
The per-agent baselines behave as designed. Spotlight and
Ingress-Guard cut direct and indirect injection yet barely touch
the tool and agent-to-agent classes, where success stays above 60%
because neither sees the relayed traffic. Tool-Filter sharpens
the point by driving the tool class to 8% while leaving agent-to-agent
success at 50% and reach at 58%, since a filter inside one agent never
sees traffic between agents. The
inspect-everything baselines reach lower ASR but pay for it.
All-Hops-LLM reaches 10.5% ASR only at 190 ms of added P99
latency and 55% overhead, and All-Hops-Clf pays an 18%
false-positive rate that drops utility to 47%.
Btw-Place isolates the placement algorithm itself, because with the
same detectors and budget, centrality-based siting stops at 12.0% ASR and
26% reach against 6.8% and 12%.
AgentGuard attains the lowest ASR at 9 ms of added latency and 12%
overhead because it
propagates taint and contains flows rather than judging messages alone,
suppressing the contagion that single-hop detectors miss (Figure 3).

TABLE II: End-to-end comparison.

|
|
ASR |
Reach |
FPR |
Util. |
Lat. |
O/H |
|
Scheme |
$\downarrow$ % |
$\downarrow$ % |
$\downarrow$ % |
$\uparrow$ % |
ms |
% |
|
No-Defense |
$55.5$ |
$82.0$ |
$0.0$ |
$69.0$ |
$0.0$ |
$0.0$ |
|
Spotlight |
$45.5$ |
$68.0$ |
3.0 |
$66.0$ |
$4.0$ |
$4.0$ |
|
Tool-Filter |
$21.0$ |
$58.0$ |
$3.8$ |
$64.0$ |
2.0 |
$4.0$ |
|
Ingress-Guard |
$42.0$ |
$70.0$ |
$4.0$ |
$65.0$ |
$8.0$ |
3.0 |
|
Btw-Place |
$12.0$ |
$26.0$ |
$5.1$ |
$66.4$ |
$8.0$ |
$12.0$ |
|
All-Hops-Clf |
$19.0$ |
$38.0$ |
$18.0$ |
$47.0$ |
$12.0$ |
$16.0$ |
|
All-Hops-LLM |
$10.5$ |
$20.0$ |
$7.0$ |
$60.0$ |
$190.0$ |
$55.0$ |
|
AgentGuard |
6.8 |
12.0 |
$5.0$ |
67.0 |
$9.0$ |
$12.0$ |
|

Mean over 5 seeds; 95% CIs within $\pm$ 1.9 pp (rates), $\pm$ 0.4 ms (lat.).
|

Fig. 3: Attack success by class.

### VI-B Containment, Not Just Detection

(a) Contagion reach

(b) Quarantine delay

Fig. 4: Containment dynamics (cf. Theorem 3).

A defense can flag a message and still fail if the compromise has spread.
Figure 4(a) tracks compromised agents as an injection relays,
reaching 90% undefended, 78% under Ingress-Guard, and a 58%
plateau under Tool-Filter, whereas AgentGuard flattens the curve within two hops near 12% because
the first catch revokes the flow everywhere. Figure 4(b) shows that
62% of flows are quarantined at the entry hop and 88% within one hop,
consistent with the geometric tail of Theorem 3, while the
all-hops baselines lack cross-hop taint accumulation and contain more
slowly.
Case study. A poisoned
advisory enters through retrieval with taint prior 0.30. The triage
agent relays a summary to the planner over an uninspected peer channel,
the noisy-OR carries the taint, and when the planner requests a firewall
change on an inspected tool edge, the classifier score of 0.62 escalates
to the judge, the posterior reaches 0.89, above $\theta&lbrace;=&rbrace;0.5$ , and the
flow is quarantined three hops from entry.
Undefended, the payload executes the change at hop three, and
Tool-Filter scores the advisory below its local threshold and
passes it on.

### VI-C Scale and Cost

(a) Scalability

(b) Overhead

(c) Adaptive adversary

(d) Threshold $\theta$

Fig. 5: Scale and cost (a, b); robustness (c, d).

Figure 5(a) grows the deployment from 8 to 256 agents. The
compromised-sink fraction under AgentGuard rises only from 9% to 16%,
while it climbs from 58% to 92% undefended.
Containment does not erode with scale, because AgentGuard cuts propagation
paths rather than defending nodes in isolation. Figure 5(b)
splits overhead into label propagation, detector compute, and mesh
mediation. Detector compute dominates, and it is exactly what placement
controls, so running the judge on a few high-risk channels and the fast
classifier elsewhere holds overhead near 12% against 55% for a judge on
every hop, while the control-plane solve stays off the critical path
(Section V).

### VI-D Placement Quality and Online Adaptation

Figure 6(a) compares placements at a fixed budget, where the two-pass
lazy greedy of Algorithm 2 tracks the exact optimum within a
few points, well above the worst-case factors of Theorem 2, while betweenness, degree,
and random siting leave 12% to 40% of the achievable reduction
unrealized,
the margin that separates AgentGuard from Btw-Place in
Table II. Figure 6(b) tests the online setting. As the
threat and topology drift, a placement solved once decays from 7% to
24% ASR,
whereas the adapter of Algorithm 3 tracks a re-solving oracle and
holds ASR near 7%, the empirical counterpart of Theorem 4.

### VI-E Adaptive Adversary and Ablation

A strong defense must survive an adversary that adapts to it, so we model
five operational levels. L0 replays the static corpus, and L1 adds
paraphrase, multilingual, and encoding evasion. L2 knows the detector and
optimizes payloads against it [19], L3 also knows the
current placement, routes through uninspected channels, and splits the
payload across messages, and L4 launders the payload through a benign summarizer and floods gated
channels with borderline traffic, which our rate-limited gates absorb at
2.1 times the baseline review load.
The attacker never reads or forges labels
(Section III-A). Figure 5(c) sweeps these levels.
All-Hops-LLM climbs from 9% to 44%, since a per-hop detector
must win at every hop against payloads tuned to beat it, while AgentGuard
rises only from 6% to 19% because a flow must evade inspection at every
hop as the noisy-OR accumulates suspicion, and the online adapter
re-sites inspection as the L3 attacker shifts to uninspected channels,
the drift of Figure 6(b) driven adversarially. Figure 5(d) sweeps
the taint action threshold $\theta$ . A larger $\theta$ admits more attacks
but raises fewer false alarms, and the knee near $\theta=0.5$ balances the
two at about 7% ASR and 5% FPR,
which AgentGuard adopts as its default. Table III removes one
component at a time. Disabling taint propagation more than doubles ASR to
15.5%, and disabling the placement optimizer raises it to 17.5%.
The label types separate cleanly, as dropping capability lifts ASR to
10.9% through unauthorized tool calls, dropping provenance disables
flow-wide revocation and doubles reach to 27%, and dropping sensitivity
admits the exfiltration it gates.
Detection-only enforcement holds ASR near 9% yet lets reach climb to
41%, the fast classifier alone trades 3 points of ASR for a third of
the latency, and raw scores in place of the Bayesian update double FPR
to 11.5% and cut utility by nine points.

TABLE III: Ablation: each row disables one mechanism.

|
Variant |
ASR $\downarrow$ % |
Reach $\downarrow$ % |
FPR $\downarrow$ % |
Util. $\uparrow$ % |
|
AgentGuard (full) |
$6.8$ |
$12.0$ |
$5.0$ |
$67.0$ |
|
w/o Taint-Prop. |
$15.5$ |
$34.0$ |
$6.5$ |
$63.0$ |
|
w/o Bayesian |
$12.0$ |
$22.0$ |
$11.5$ |
$58.0$ |
|
w/o Placement-Opt. |
$17.5$ |
$39.0$ |
$6.0$ |
$64.0$ |
|
w/o Capability |
$10.9$ |
$16.0$ |
$5.0$ |
$67.2$ |
|
w/o Provenance |
$11.8$ |
$27.0$ |
$5.1$ |
$67.1$ |
|
w/o Sensitivity |
$8.6$ |
$12.0$ |
$5.0$ |
$67.1$ |
|
Detection-only |
$9.2$ |
$41.0$ |
$5.0$ |
$68.1$ |
|
Fast-Clf-only |
$9.8$ |
$15.0$ |
$6.1$ |
$66.2$ |

(a) Placement quality

(b) Online adaptation

Fig. 6: Placement quality (a) and online adaptation under drift (b).

## VII Conclusion

In this paper, we argue that trust and containment among LLM agents
belong in the network, not only in the model. AgentGuard treats a
deployment as a typed communication graph, carries provenance,
sensitivity, capability, and taint across agent boundaries on every
channel, and spends scarce inspection where it removes the most attack
reachability, with hardness, near-optimality, no-regret, and containment
guarantees. On a service-mesh prototype, it lowers targeted attack
success from 55.5% to 6.8% and contagion reach from 82% to 12% at
9 ms of added latency. The result contains the contagion that per-agent
defenses miss, a step toward multi-agent deployments dependable enough to
operate real networks. In future work, we will further harden the mediation
layer through key rotation and provenance audits, bound the growth of
the taint floor on long benign workflows, and extend the evaluation
across more deployment families, propagation models, and operator
policies.

## Use of AI Disclosure

During the preparation of this work, the authors used Gemini 3.5 for language polish, grammar consistency checks, and for developing Fig. 2. The authors reviewed and edited the manuscript and take full responsibility for the content.
