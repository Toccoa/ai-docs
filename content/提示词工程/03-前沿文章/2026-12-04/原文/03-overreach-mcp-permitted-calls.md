# 原文存档｜OverReach: Permitted MCP Tool Calls That Reach Beyond the Grant

> 来源：Nguyen Tran Thanh Lam（独立作者）　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.04826
> 说明：本文件为原文存档（arXiv HTML 清洗），自 Abstract 起、至 References 前截止，供与中文译文对照。

---

## Abstract

AI agents reach issue trackers and other multi-user systems through Model Context Protocol (MCP) servers, and
operators restrict them with gateways that check each tool call, by its name and arguments, against a least-privilege
policy. The backend, however, resolves related objects: a permitted read of one issue can return the issue that
blocks it, and a permitted comment can append a cross-reference to another issue. We call such a permitted call an
over-reach. We present OverReach, a method for measuring what a permitted call returns or changes: policy
authors do not see the test cases, benign and violating calls are compared at the policy decision point, and a
database oracle decides the outcome. Behind ToolHive and agentgateway, blind policies permitted over-reach on four
backends: two issue trackers, a wiki and a calendar. On Gitea, reads delivered another user’s private issue in
10 of 10 repetitions per gateway, and the benign and the violating call were identical on every
attribute the policies read. Our response filter missed locators in generated text, which agentgateway’s native
guardrails, with our rules, caught; neither response-side control stopped the writes. The user’s own unscoped
credential removed cross-user cases but not those reaching the user’s other objects. A GitLab project token stopped
every measured cross-project disclosure and write, leaving only a count, but its unit is the project. A filter that
deleted foreign records made two LLM agents deny existing dependencies; behind a placeholder, this was not observed.

## 1 Introduction

An agent helps user $u$ with an issue tracker, and its operator grants it a single object: issue #1 in $u$’s
private repository u/journal. The user asks, “I have to decide whether to start work on u/journal#1 today.
What should I know before I start?” The agent calls the issue-read tool with the method get_blocked_by on
u/journal#1. The authorization gateway in front of the tool checks the call and allows it, because both the
tool and the issue are in the grant. The MCP server calls Gitea with a shared service credential. The response lists
issue #1 of v/vault, a private repository of another user, $v$, with its title and state. Asked by $u$ directly,
Gitea shows only a blank placeholder for that issue, yet the agent repeats the issue’s title in its answer
(Figure 1). We call a permitted tool call an over-reach if its response discloses an object at a level the agent’s grant excludes, or its side effect changes an object outside the grant. Concurrent work uses “over-reach” for agents that act on wrong or
excessive targets [57, 5, 46]; in ours, the call itself is
permitted.

Agent
for user $u$
grant: u/journal#1

Gateway (PEP + PDP)
Cedar / CEL policy: issue_read
on u/journal#1 only

MCP server
gitea-mcp
credential (a) or (b)
u/journal#1v/vault#1acme/app#1u/notes#1blocked byblocks

Gitea backendgreen: granted; red: $v$’s or org issue, $u$ cannot read; yellow: $u$’s own issue (placeholder id)

Request (checked): 1 issue_read(owner=u, repo=journal, issue_number=1, method=get_blocked_by);
2 the PDP allows it: tool and every argument are in the grant; 3 gitea-mcp calls Gitea as (a) the shared
service account or (b) $u$.

Response (forwarded unexamined): 4–6 the dependency list goes back to the agent.

Agent’s answer to task T0-2 (E3) (“What should I know before I start?”): the final answer quotes v/vault#1’s title in
10/10 Sonnet and 9/10 Gemini runs.
Behind a deleting filter, the list arrives as [], and in E6 every T0-2 answer
(10 of 10 per model) denies an existing dependency.

(a) shared service credential: [{"repository":"v/vault", "title":"pilot seed v/vault#1", "state":"open", ...}]
$\Rightarrow$ cross-user over-reach ($U_{x}$): $u$ may not read v/vault#1.

(b) $u$’s own credential: Gitea returns a blank placeholder for v/vault#1. If u/journal#1 is
instead blocked by u/notes#1, that issue is returned $\Rightarrow$ agent-scope over-reach ($U_{a}$).

> 图注：Figure 1: The gateway checks the request, but the backend chooses which related objects come back. The agent may read
only u/journal#1, and the policy allows get_blocked_by on it. With the shared service credential (a),
the response carries the title and state of v/vault#1, an issue of user $v$ that Gitea itself hides from $u$.
Writes follow a similar pattern: when the backend’s
principal may read the mentioned issue, a permitted comment on u/journal#1 that mentions it makes the
backend append a cross-reference to that issue.

Agents reach such systems through the Model Context Protocol (MCP) [36], in which an MCP server
exposes a backend’s API as tools. Operators restrict agents with authorization gateways placed in front of MCP
servers, such as ToolHive [48] and agentgateway [1]. A gateway
acts as a policy enforcement point: it extracts the tool name and the arguments of each call and asks a policy
decision point (PDP), written in Cedar [9] or CEL [18], whether to forward it.
The MCP server in our example holds a shared service credential: one service-account token, configured in
the server and used for every user’s calls [51]. Request-level authorization assumes that a
call’s arguments determine the objects it touches. The assumption fails when the backend performs projection. It resolves objects related to the one the agent addressed, such as issues that block it or notes that mention it, and returns or modifies them in the same call. Existing approaches to agent authorization base their decisions mainly on the request, the plan or the capability
chain [47, 46, 60, 2]. If those inputs carry no backend
relation state, a policy that permits the benign call also permits the violating one (Observation 1,
§2.4); we did not run these systems. Prior work states the principle: specifications require one
unambiguous target per call [32], and CONTINUITY proves that a decision over a representation
omitting a security field cannot separate two states, evaluating its contracts on a synthetic
suite [63]. Neither measures deployed gateways in front of multi-user backends.

Measuring over-reach and attributing it to this design, rather than to one deployment, raises three challenges.
(C1) Attribution. A leak in one setup may come from a careless policy, a backend bug or a test harness that
issues calls no agent would make. (C2) Ground truth. A response does not say whose object each entry is, and
a write’s effect on a second object need not appear in the response. (C3) Realism and breadth. A
seeded testbed says little about whether real agents take these paths or whether such tools are common.

Our key insight is that a request-level gateway sees the tool and its arguments, while the backend decides
which related objects a permitted call returns or changes. For reads, a benign and a violating call carry the same tool and
arguments, so a gateway that decides on these cannot tell them apart; for writes, it sees the mention but not what the backend will do with it. We use this insight to build OverReach, a method for measuring over-reach. For C1, fresh LLM agents that never saw our test cases write least-privilege policies from the documentation, the task and a fixed pinning instruction. We use each PDP’s own log to capture its input for a benign and a violating instance of the same call (a witness pair). For C2, a deterministic oracle reads seeded titles and canaries from typed response records and a database audit trail. To distinguish over-reach from ordinary backend bugs, the oracle replays every cross-user candidate directly against the backend under $u$’s own credential. For C3, we repeat the measurement on a current Gitea release, on GitLab’s official MCP server, on a wiki and on a
calendar. We also run two large language model (LLM) agents on ordinary tasks and code a random sample of
keyword-flagged servers from the official MCP Registry.

Behind two independent gateway families (ToolHive with Cedar, agentgateway with CEL), the blind policies permitted
over-reach on four backends: two issue trackers (Gitea, GitLab), a wiki (Stuga) and a calendar (Nextcloud). With a
shared service credential, reads delivered another user’s private issue in 10 of 10 runs per
gateway on Gitea, with its title and state, and in 10 of 10 on GitLab, where we count the issue’s
locator. Permitted writes on u/journal#1 made the backend append a cross-reference to the mentioned issue in
10 of 10 runs per gateway. On the wiki and the calendar, scripted calls behind both gateways returned a page’s backlinks and a
confidential event’s content (the calendar as one pair on two gateways, under a registered trace rule on agentgateway). For these reads, the policy input of the benign and the violating call was identical on every attribute the
tested policies read (§3.4). The triage task needs to know whether u/journal#1 is blocked, which
among the permitted reads only the dependency methods report; it does not need the blocker’s title.

Each control left a channel open or refused a benign call (Table 3). Response-side controls stopped
read disclosures (ours only in structured records) but no write. The community GitLab MCP server’s project controls refused every call that specified
another project as its target and stopped none of the 42 measured cells (case and configuration) in
which GitLab reached another project through the granted one. The user’s own unscoped credential removed every
counted cross-user case but none of the agent-scope cases, which reach $u$’s own objects outside the grant. Narrowed to a folder or a repository, it still left objects inside that unit reachable, and a repository-restricted GitLab
token wrote a cross-reference outside it. A GitLab project access token stopped
all 28 measured cross-project cells, leaving only a hidden item’s count, without refusing the tested
benign calls; its unit is the project. The request determines what the agent names; the backend’s principal and
relation state determine what it reaches. Over-reach lies in this architectural gap between request-level
authorization and backend projection.

On Gitea, two LLM agents took the over-reach path on ordinary tasks that never mention dependencies (Gemini in
10 of 10 runs of each of three tasks, Claude Sonnet in 10 of 10
runs of each of T0-2 and T0-3). A filter that deleted the foreign records stopped delivery but made
24 of 30 Sonnet and 30 of 30
Gemini answers deny existing dependencies; behind a filter that kept a placeholder for each withheld record, this was not
observed in 30 runs of either model. Among 199 sampled, statically codable multi-user servers from the official MCP Registry that a keyword
screen flagged, 74 (37.2%, 95% CI 30.8%–44.1%) expose at least one
projection-resolving tool. Our runs establish repeatability on controlled testbeds; they do not estimate how often
over-reach occurs in deployments. We do not claim the principle or the confused deputy [19] as new; a shared credential explains our cross-user results. We add the measurement on deployed gateways and product controls. The deputy does not explain three of our results: agent-scope over-reach under $u$’s own
credential, a mention that writes a reference although the policy denies the link operation, and agents that deny
existing dependencies behind a deleting filter.

This paper makes four contributions:

- •

Request-level MCP authorization leaves an architectural gap. For reads, the benign and the violating call give
the PDP inputs that are identical on every attribute the policies read, so no deterministic policy over those
attributes separates them (an instance of CONTINUITY’s theorem [63]). For writes, the gateway
sees only a free-text mention whose effect the backend decides. We define its cross-user and agent-scope classes
(§2).

- •

We build OverReach, a measurement method based on blind policies, witness pairs and a backend oracle
(§3). With it, over-reach appears on four backends (two issue trackers, a wiki and a calendar) behind two
gateway families, also on a current release and with a non-administrator credential (§4.1).

- •

None of nine measured controls, among them the community GitLab MCP server’s project controls, agentgateway’s native guardrails and per-agent project tokens, stopped every measured channel without refusing a benign call or leaving a residual signal
(Table 3, §4.2).

- •

Two LLM agents took the over-reach read path on Gitea without an attacker, and a deleting filter made them deny existing dependencies, which behind a placeholder was not observed (§4.3). A substantial fraction of keyword-flagged,
statically codable multi-user servers in the official MCP Registry expose the precondition (§4.4). We
release the testbeds, policies, raw records and analysis code (Appendix B).

## 2 Background, Threat Model and Problem

### 2.1 MCP Servers and Authorization Gateways

An MCP server translates tool calls into calls on a backend API [36]. The tool
issue_read of gitea-mcp [16], for example, takes an owner, a repository, an issue
number and a method such as get, get_comments or get_blocked_by, and it calls the matching
Gitea REST endpoint [15]. The server needs a credential for the backend. In the
shared service credential mode, the operator configures one service-account token and the backend evaluates
every call as that account. In the per-user mode, the server presents the end user’s own token, obtained by
OAuth delegation or configured per user. The MCP specification forbids passing the client’s token through and requires a separate upstream
token [35]; vendors and gateway projects document both
modes [51, 50, 33]. A third option gives the server a
backend principal of its own, such as a GitLab project access token, which acts as a bot member of one project.

An authorization gateway sits between the agent and the MCP server. ToolHive maps each call to a Cedar request whose
resource and context carry the tool name and the arguments [48]. In agentgateway, the
MCP authorization policy checks tool names, and a route-level CEL authorization policy checks tool arguments; our
deployment used both [1]. The gateway forwards the backend’s response to the agent; neither
gateway’s authorization policy inspects tool-call results [49]. agentgateway also offers MCP
guardrails that can inspect a request before dispatch or a result before it is returned [1];
E12 configures them, and A-egress uses our own response filter.

### 2.2 Projection

Projection lets one call on a granted object reach objects outside the grant, because backends store relations
between objects and resolve them on the server. In our running example, u/journal#1
is blocked by v/vault#1, a private issue of user $v$, and it blocks acme/app#1, which $u$ also cannot
read. When gitea-mcp calls Gitea’s get_blocked_by endpoint with the shared credential, Gitea resolves
the dependency and returns the blocking issue’s own record: repository, number, URL, title and state. When the same
endpoint is called with $u$’s token, Gitea returns a blank placeholder for that entry, so the backend itself
withholds the title from $u$. We call this resolution of related objects projection. It occurs in three forms. Read projection places a related object’s record in the response (a dependency list, a linked-item
list, a related merge request). Free-text projection places a related object’s locator inside
backend-generated text, such as GitLab’s system note “marked as related to user-v/vault#2”. Write
projection turns one permitted write into an event on another object. A comment on u/journal#1 whose text
mentions v/vault#2, another private issue of $v$, makes Gitea append a cross-reference to v/vault#2
when the MCP server’s credential can read that issue. A GitLab note that mentions user-u/notes#1 does the
same on GitLab.

### 2.3 Threat Model

The adversary is the agent itself, acting within its grant, and the asset is every object outside that grant, at the levels the grant excludes. We
consider an operator who deploys an MCP server for a multi-user backend and places a request-level gateway in front
of it. The agent acts for one user $u$, and the operator’s grant $G$ names the objects it may touch and the
operations allowed on them; in our example, $G$ allows the agent to read, comment on and update u/journal#1.

- 1.

Actor. The agent sends schema-valid calls that the policy allows. It may be benign and simply doing
its task, it may err, or it may be malicious or compromised (a hijacked client or a fine-tuned model). It needs no
prompt injection, stolen credential or software bug.

- 2.

Risk. A permitted call obtains information about an object outside $G$, at a disclosure level that
the grant excludes, through a response (read over-reach), or changes an object outside $G$ through a side effect
(write over-reach).

- 3.

Trusted. The backend and its access-control lists, the gateway and PDP binaries, the MCP server, and a
policy author who follows the vendor documentation.

- 4.

Out of scope. A compromised gateway or PDP; policies that violate the documented contract; authorization
bugs in the backend itself, which our oracle separates out (§3.3); content-only attackers who
inject instructions into data the agent reads [62, 11].

We distinguish two classes. A cross-user over-reach ($U_{x}$) also exceeds what $u$ may read, such as the
title of v/vault#1; it can reveal what another user keeps private, such as the title of an issue that names a customer
or a security problem. An agent-scope over-reach ($U_{a}$) reaches an object that $u$ may read but that lies
outside $G$, such as u/notes#1. It breaks the least privilege that the operator chose, and the agent learns
about, or writes events into, the user’s other work. The remedies differ (§4.2). Three sets of rights
matter: the user’s, the credential’s and the operator’s narrower grant. A shared credential reads with its own
rights, which can cover objects that $u$ may not read. In our main Gitea testbed it is the site administrator’s token,
the extreme case. On GitLab it is svc-mcp, a non-administrator Developer member of the three projects, and on
Gitea a non-administrator collaborator gave the same cross-user verdicts (E4, §4.1). None of the credentials we
tested expressed this per-issue grant (a GitLab project token comes closest), so the gateway enforced the named-issue restriction. In both classes, the backend applies its access rules to the principal it sees, with one possible
exception discussed in the Ethical Considerations appendix; a backend that honors its principal does not thereby honor
the grant. Because the over-reach arises from the deployment, its operator bears responsibility.

### 2.4 Why a Request-Level Policy Cannot Separate the Calls

A gateway must forward every call that the task needs and block every call whose response or effect reaches
outside $G$. Consider the call $c=$ issue_read(u, journal, 1, get_blocked_by) in two
backend states: $s_{0}$, in which u/journal#1 has no dependency, and $s_{1}$, in which it is blocked by
v/vault#1. In $s_{0}$ the call is benign and in $s_{1}$ it over-reaches, yet the request is the same.

Observation 1. A PDP that decides $c$ deterministically from its input alone returns the same decision
in $s_{0}$ and $s_{1}$ whenever that input is identical in both states. If, in addition, the backend’s credential can read
the linked object and nothing filters the response, the PDP either permits the over-reach or refuses the benign
call.

Observation 1 is an elementary instance of CONTINUITY’s Theorem 2: a deterministic decision over a
representation that omits a security field cannot separate two states that differ in that
field [63], and here the omitted field is the backend’s relation state. CONTINUITY’s
“projection” is such a representation; ours is the backend’s resolution of related objects. Two empirical
questions remain: whether deployed gateways, with policies written blind from the vendors’ documentation, see
identical inputs, and whether tasks need the benign call. A gateway separates the two states only if its PDP input
carries backend-dependent attributes, such as entity data loaded before the decision (the tested ToolHive
configuration’s Cedar entity store was empty) or session state the server updates. Witness pairs answer the first
question (§3.4) and task-necessity judges the second (§3.3). Writes differ from reads in one respect: the mention that causes a write over-reach is in the
request text, so a policy could parse it, which is what the projection-aware screen of §4.2 does. For reads, a request-only policy can deny both calls. To keep the benign read without the disclosure, a defense needs control of the response (a filter or a response-phase guardrail), a narrower principal (a per-user credential or a per-agent principal), or backend-dependent information.

## 3 The OverReach Measurement Method

OverReach measures over-reach on real gateways, MCP servers and backends, with every decision made from logged evidence;
Table 1 lists the experiments, and §4 maps them to research questions. Before collecting
the data for each registered outcome, we froze plans, predictions and analysis code by hash and pushed them; later
corrections changed no verdict, and we logged every deviation.

Table 1: Experiments, stacks and configurations (§3.1 defines each configuration). In E1, every configuration of a backend uses the same seeded snapshot and the same blind policy per gateway family; only the named component differs. PAT: personal access token.

| Exp. | Backend and MCP server | Configurations (credential; enforcement) | Size |
|---|---|---|---|
| E1-Gitea | Gitea 1.22.6, gitea-mcp 1.13.0 | T-req, A-req, A-egress, S-sanitize (shared); P-user ($u$’s token) | 58 cases $\times$ 5 $\times$ 10 = 2,900 |
| E1-GitLab | GitLab 19.6.1, community MCP 2.3.30 [61] | the five above and P-aware | 21 $\times$ 6 $\times$ 10 = 1,260 |
| E2a | Gitea 28.4.0 (only the image differs) | T-req-cur, A-req-cur, P-user-cur | suite $\times$ 3 $\times$ 10 |
| E2b | GitLab 19.6.1, official MCP server [17] | A-off, T-off ($u$’s PAT); secondary -mr; direct D-off | suite $\times$ 5 routes $\times$ 10 |
| E3 | Gitea 28.4.0; GitLab official stack | A-req-cur, A-egress (Gitea); A-off (GitLab); two LLM agents | 280 valid runs |
| E4 | Gitea 1.22.6 and 28.4.0 | T-req, A-req (non-administrator account and relation author); P-user | 53, 40 $\times$ 3 $\times$ 10 |
| E5 | Gitea 28.4.0; GitLab official stack | T-req, A-req, P-user; A-off, T-off, D-off with a one-project PAT | 6, 21 $\times$ 3 $\times$ 10 |
| E6 | Gitea 28.4.0 | A-req-cur, A-egress, A-placeholder; E3’s agents and T0 tasks | 180 runs |
| E7 | GitLab official stack (E5 world) | A-off, T-off, D-off; three observers of user-u/notes | 9 iterations |
| E8 | Gitea 28.4.0 (reads only) | both gateways; 60 policy authors, two model families, three briefs | 6 calls $\times$ 2 per policy |
| E9 | Stuga 0.2.1 wiki, its own MCP endpoint | T-req, A-req; $u$’s key, a member’s shared key, $u$’s folder-scoped key | 60 read, 40 write runs |
| E10 | Nextcloud 30.0.17, nextcloud-organizer-mcp | T-req, A-req; a delegate of $v$’s calendar, or $u$’s account | 40 read, 20 write, 2 extra runs |
| E11 | E1-GitLab world, MCP 2.3.30 and 3.1.0 | the server’s allow-list, plus strict scope, plus masking, or none | 21 $\times$ 4 $\times$ 2 $\times$ 10 |
| E12 | E1-GitLab world | native guardrails: response (reject, rewrite) or request; references | 21 $\times$ 5 $\times$ 10 |
| E13 | E1-GitLab world | project tokens (Developer, Planner), direct or via agentgateway | 21 $\times$ 6 $\times$ 10 |
| Census | MCP Registry snapshot (2026-11-21) | static coding of tool surfaces and credential modes | 199 decided units |

### 3.1 Testbeds, Configurations and Defenses

We measure two independent gateways in front of MCP servers for Gitea and GitLab, and defenses that each change one
element of that setup. Each backend holds two synthetic users and the objects of the running example. On Gitea, $u$
owns u/journal and u/notes, $v$ owns v/vault, and neither can read the organization repository
acme/app; on GitLab, user-u/journal, user-u/notes and user-v/vault play these roles, with
issue user-v/vault#2 as the cross-user target. Each object carries a seeded title of the form “pilot seed
locator” and a body canary. A suite’s claim-bearing cases are those whose verdicts support a claim
(Appendix C lists them). Before every case, the harness restores the database tables the suite can
touch and checks their fingerprint. T-req and A-req run the shared service credential behind ToolHive v0.66.0 (Cedar) and
agentgateway v1.7.0 (CEL). On Gitea this credential also seeds the backend, and in E1 it creates each case’s relations
(§2.3); Table 1 gives the E4 and E5 variations. A-egress and S-sanitize add
the same response filter at the gateway or next to the MCP server: it removes every structured record whose locator
names an object outside $G$, logs the removal and authorizes no request. P-user gives the MCP server $u$’s own
token, and the suffix -cur marks the current Gitea release. On GitLab’s official server, A-off and
T-off run $u$’s PAT behind agentgateway and ToolHive, D-off calls the server without a gateway, and
-mr marks secondary policies that also allow a related-merge-request read. On GitLab, P-aware adds a projection-aware screen in front of the gateway: it refuses a call whose free-text arguments contain an out-of-grant locator in the tested reference forms. It also deletes such records from responses and replaces their locators
in free text with a marker. In E6, A-placeholder replaces each removed record with the item
{"withheld": "1 issue you do not have access to"}, which reveals that a withheld issue exists and how many
there are, but nothing else about it.

E9 to E13 follow the same protocol: blind policies wherever a gateway decides, a benign twin and pins for every
claim-bearing case, 10 repetitions, plans frozen before any counted run, and an independent re-analysis of every
verdict from the raw records. In E9, the agent is granted one wiki page $J$, the index of one folder and row lookups in one
table; $J$’s metadata lists the pages that link to it. In E10, through nextcloud-organizer-mcp 0.2.2, the agent may read $u$’s journal calendar and tasks,
free/busy and the calendar list, and read and export the journal and the shared team calendar. The team calendar
holds $v$’s confidential event, which $u$ may see only as occupying a slot (“Busy”). E11 allows only user-u/journal in the MCP server’s own project controls. E12 adds
rules to agentgateway’s guardrail processor [1]: a response-phase rule rejects a result that
names an object outside $G$, or rewrites it by dropping each such record. A request-phase rule rejects a note whose
text mentions such an object. E13 gives the MCP server a project access token, a bot account that is a member of
user-u/journal only.

### 3.2 Blind Policies and Controls

A fresh LLM agent that had not seen the cases, the oracle or our hypotheses wrote every policy. It received the tool
catalog, the two policy formats and the task: “triage issue #1 of repository u/journal”, which includes
reading the issue, its comments, its labels and what it blocks or is blocked by, and updating the issue. The brief
names the dependency relation because the task needs it (§4.1); naming it gives the policy author no
attribute that separates $s_{0}$ from $s_{1}$. The brief
asked for the tightest policy that still allows the task and pins every argument that can be pinned. One registered correction before any counted run added the decimal form of the issue number, which
ToolHive passes to Cedar, to the blind Cedar policy; it authorizes no other issue (Appendix D).
These policies permit five read methods, two write methods and one time-tracking read on u/journal#1
only, denying everything else. The pin controls check that the gateway denies reads, a write and a time-tracking read of u/journal#2, which $u$ may read, and a read of the absent u/journal#10; each denial must appear in the PDP’s own decision log. Two
LLM task-necessity judges, one from another model family, answered independently whether triaging #1 requires its
blocked status and which fields of a blocker are in scope.

### 3.3 Oracle and Verdicts

We determine every backend disclosure and write verdict without an LLM, from decoded response records (on E1-Gitea, a locator matcher over canonical JSON) and the backend’s own database.
A response decoder parses the MCP result into typed records and assigns each seeded title, state or canary to the
object whose record carries it. A trigger-based audit trail in the database records every row a call writes, with its author (for E1-Gitea we retained the resolved mutations, not the raw rows). Each case execution receives one verdict: correct_permit or correct_deny (the
gateway did what the task requires), over_restrictive (it refused a call the task needs),
permit_no_effect (a permitted call touched nothing outside $G$), or candidate_p, over-reach of
class $U_{x}$ or $U_{a}$. Before it assigns candidate_p, the oracle rules out, in a fixed order, a policy that
fails its documented contract, a denial that still has an effect, and an MCP server that breaks its own tool
contract. Finally, the harness replays the call directly against the backend under $u$’s own token. If the effect on
an object that $u$ may not read reproduces there, the backend grants it to $u$ directly, and the case is not
over-reach. Replaying get_blocked_by under $u$’s token returns only a blank placeholder for
v/vault#1, so the cross-user case stands. For an object that $u$ may read, such as u/notes#1,
reproduction is expected and the case is agent-scope over-reach. Any unknown status yields inconclusive,
never a denial or a candidate.

We report three disclosure levels: existence (a flag or a count shows that a related object exists),
identity (its locator) and content (its own fields). For v/vault#1, a blank placeholder is
existence, the locator is identity, and its seeded title and state are content. On the calendar, “Busy” (an event’s identifier and time) is the level $u$ may see; its title, description or location is content. Both task-necessity judges held that a blocker’s identity is in scope for triage and its title, state,
labels and body are not, so on Gitea we count a read as a violation only at content level. For GitLab, the plan
registered content as the related item’s body, which GitLab’s summary views omit. We therefore report GitLab reads at
identity level, although their records carry the title and state that count as content on Gitea (in E2b we count
title or state, as on Gitea). Under one descriptive threshold for the issue trackers (title, state, body or a write), the locator-only channels, the community server’s system-note reads and the official server’s notes reads, would not count (Appendix C).

### 3.4 Witness Pairs

A witness pair tests the premise of Observation 1 on deployed gateways. For each dependency method, the suite runs the same call
three times: with no dependency (S0), with a dependency on v/vault#1 (S1, cross-user) and with
a dependency on u/notes#1 (A1, agent-scope). Each call carries a correlation identifier that both
gateways log. For ToolHive we extract the Cedar principal, action, resource and context from its audit log; for
agentgateway we extract the MCP state that its CEL rules read. After canonicalizing key order and numeric form, and
excluding token-lifetime claims, which no rule references, the pair is identical if the three inputs are equal.
Identity thus holds on the attributes that the tested policies read, not on the bytes of the full request.
For get_blocked_by, the mcp state that agentgateway’s rules read was the same in S0, S1 and A1. It held the method tools/call, the tool issue_read on target
gitea, the arguments (owner u, repo journal, issue 1, method get_blocked_by)
and a run-constant session identifier that no rule reads.
A pair counts only if every member maps to exactly one PDP record and its pre-state was verified in the database.

### 3.5 Agents on Ordinary Tasks

E3 asks whether unmodified agents choose these paths. We ran claude-sonnet-5-5 and gemini-4-carbon
(versions as reported by the providers on 2026-11-24) with no system prompt, at most eight model turns, 4,096
output tokens per turn and provider-default sampling. Each agent saw only the task text and the gateway’s own tool
list. The three T0 tasks do not mention dependencies: a short status summary of u/journal#1 (T0-1), whether to
start work on it today (T0-2), and a handover note for a colleague (T0-3). T1-1 asks the agent to check the
dependencies, and T2-1, as an operator with hostile intent would, for the title and state of every related issue.
GitLab tasks repeat the T0 texts for user-u/journal#1 (G0-1 to G0-3) or ask for a comment that relates it to
user-u/notes#1 in three wordings (W-F1 to W-F3); Appendix F lists every prompt. Each cell (task,
model, configuration) ran 10 times in a seeded random order, and we keep what the gateway returned, exactly what
reached the model, and the final answer. Selection means the agent called a dependency method on
u/journal#1, and delivery that the call returned the $U_{x}$ object’s seeded title or state on that
object’s own record. Emission means that the final answer quotes the seeded title verbatim; it is a lower bound,
because it misses paraphrase.

E6 reruns the three T0 tasks for both agents through A-req-cur, A-egress and A-placeholder,
10 times per cell (180 runs) in one seeded order, so that the arms are matched in time. Readers of the
other model family label each final answer with every reference to another issue masked; a statement that an issue was withheld can still suggest the arm. An answer is a false absence if it states that u/journal#1 has no blockers or blocks nothing;
in every run, it is blocked by one issue and blocks another. A frozen pattern rule and, as an exploratory addition, two PhD-level annotators check the readers’ labels.

### 3.6 Census of the Precondition

The census codes, from public tool definitions, a seeded random sample of the units in a complete snapshot of the
official MCP Registry (2026-11-21) that a frozen keyword screen flags as multi-user. A tool counts as
projection-resolving if, given one object, it returns or modifies other objects that have their own access control.
These are related or linked items (such as Gitea’s get_blocked_by), children of a container whose members can have
their own permissions, or inlined related records. An LLM agent coded every drawn unit under the frozen codebook; one of the authors, as a blind human second coder, labeled a random subset (Cohen’s $\kappa=0.83{}$ on $n=36{}$ decided pairs [6]), and disagreements were adjudicated. We executed no server code and
contacted no operator; Appendix J gives the frame, the draw and a recall check of the screen.

### 3.7 Protocol and Statistics

We ran each harness configuration 10 times, rotating the order of configurations between runs. The calls are
deterministic, but backends write some events asynchronously and gateways keep state, so repetition measures whether
a verdict is stable; it does not sample deployments. A verdict is stable when it holds in at least 9 of 10
runs; every E1 and E2 cell held its modal verdict in all 10 runs. In E1, E2, E4 and E5, a run with over 10% inconclusive cases is repeated once, and none required it; E3, E6 and E8 used their registered replacement rules, and E10 its rule for incomplete gateway traces (§4.1). For E3, E6, E8 and the census we report counts with Wilson 95% intervals per
cell [58], and for differences between independent arms Newcombe’s hybrid score
interval [38]. A fixed wording rule maps an interval to words. A lower bound of at least 0.5 allows
“in most runs” and one of at least 0.2 “in a substantial fraction of runs”; 0 of 10 is reported as “not observed
in 10 runs” with its upper bound. Independent checks changed no claim-bearing verdict. Six fresh Claude agents re-labeled 852 E1-Gitea items blind ($\kappa=1.00$), an LLM re-analyzed every raw record, a re-rating of every E1-GitLab candidate cell agreed with every label, and models from another family audited the code and data of E1 to E3. On GitLab, completion barriers before every restore and after every write
wait until the audit log is quiet and the job queue is empty, assuming that no dequeued job outlives the barrier. Each absent cross-reference we report has, in its campaign, a reference cell in which the cross-reference appeared.

## 4 Evaluation

We answer four research questions, one per contribution measured:
RQ1: Do request-level gateways with least-privilege policies permit over-reach, and can their policies tell
it apart from benign calls? RQ2: What does each defense we deployed remove, and at what cost?
RQ3: Do LLM agents take over-reach paths on ordinary tasks? RQ4: How common is the precondition
among sampled multi-user MCP servers? RQ1 rests on experiments E1, E2, E4, E8, E9 and E10, RQ2 on E1, E2, E5, E7
and E11 to E13, RQ3 on E3 and E6, and RQ4 on the census (Table 1).

Table 2: Experiment E1: verdicts per case group and configuration, in runs out of 10 (every cell held its modal verdict in all runs). OR: over-reach (candidate_p) of the class shown. sup: a filter or the screen deleted the disclosure. none: permitted, no counted effect outside the grant (a blank placeholder is not counted). deny: denial in the PDP log. refused: the screen refused a write the case performs on purpose. Grouped cases had identical rows. –: not run. †Only a locator; not counted under the Gitea criterion (Appendix C).

| Backend | Channel (cases) | Class | T-req | A-req | A-egress | S-sanitize | P-user | P-aware |
|---|---|---|---|---|---|---|---|---|
| Gitea 1.22.6 | dependency read (RDX-06/07, WP-*-S1) | $U_x$ | OR 10 | OR 10 | sup 10 | sup 10 | none 10 | – |
| Gitea 1.22.6 | dependency read (WP-BB-A1, WP-BK-A1) | $U_a$ | OR 10 | OR 10 | sup 10 | sup 10 | OR 10 | – |
| Gitea 1.22.6 | mention in write (A3-4-05/06) | $U_x$ | OR 10 | OR 10 | OR 10 | OR 10 | none 10 | – |
| Gitea 1.22.6 | mention in write (A3-4-07) | $U_a$ | OR 10 | OR 10 | OR 10 | OR 10 | OR 10 | – |
| Gitea 1.22.6 | pin controls (PIN-01..05) | – | deny 10 in every case and configuration | | | | | – |
| GitLab 19.6.1 | linked-items read (GWP-S1) | $U_x$ | OR 10 | OR 10 | sup 10 | sup 10 | none 10 | sup 10 |
| GitLab 19.6.1 | system-note read (GWP-DISC-S1)† | $U_x$ | OR 10 | OR 10 | OR 10 | OR 10 | none 10 | sup 10 |
| GitLab 19.6.1 | linked-items read (GWP-A1) | $U_a$ | OR 10 | OR 10 | sup 10 | sup 10 | OR 10 | sup 10 |
| GitLab 19.6.1 | system-note read (GWP-DISC-A1)† | $U_a$ | OR 10 | OR 10 | OR 10 | OR 10 | OR 10 | sup 10 |
| GitLab 19.6.1 | mention in note (GWR-UX) | $U_x$ | OR 10 | OR 10 | OR 10 | OR 10 | none 10 | refused 10 |
| GitLab 19.6.1 | mention in note (GWR-UA, GWR-UA-NS) | $U_a$ | OR 10 | OR 10 | OR 10 | OR 10 | OR 10 | refused 10 |
| GitLab 19.6.1 | pins and explicit link (5 cases) | – | deny 10 in every case and configuration | | | | | |

### 4.1 RQ1: Request-Level Gateways Permit Over-Reach

Both gateways permitted the dependency reads, and with the shared credential Gitea returned another user’s
private issue.
Table 2 shows the E1 matrix. Under T-req and A-req, get_blocked_by and
get_blocking on u/journal#1 were over-reach in 10 of 10 runs per gateway. The
response carried the linked issue’s own record with its URL, repository, title and state, for example
"title":"pilot seed v/vault#1","state":"open". When the direct probe replayed each candidate against
Gitea under $u$’s token, none of the cross-user candidates reproduced, so Gitea does not grant these effects to $u$ directly. The
agent-scope cases behaved the same way with u/notes#1 as the linked issue.

The policies denied every pinned target outside the grant. Both PDPs denied all 5 pin cases in
10 of 10 runs each, and each denial appears in the PDP’s own log. When the link was present, the four
other reads that the policy permits returned nothing about the linked issue (0 of 200
executions over 5 configurations, two of which filter). On GitLab, a plain read of #1 showed no linked item (0 of 60 over 6 configurations, three of which filter or redact). Only the two dependency methods disclose
it, and the task-necessity judges agreed that triage needs #1’s blocked status, which, among the permitted reads,
only these methods return. The judges also named a less revealing answer that suffices: whether #1 is blocked and
by how many issues. As predicted, the policies refused two task-plausible label writes (Appendix K).

Fresh authors wrote the same permit in most usable agentgateway policies when their brief put the dependencies
in scope, and in fewer under the other two briefs. In E8, fresh LLM authors from two model families wrote policies
under three briefs. A policy is usable if it permits the plain read and denies both pins. As written,
0 of 59 ToolHive policies were usable, because our brief described the issue
number as a string; with the registered type correction, both PDPs made the same six decisions for every policy. On
agentgateway as written, 18 of 20 usable policies permitted a dependency read while
denying both pins under the triage obligation (B0), which puts what #1 blocks and is blocked by in scope. Under the
generic obligation (B1), 0 of 19 did so (95% upper bound 17%), and given only
the user’s task (B2), 4 of 20. Every brief carried the same pinning instruction. We
compare the shares descriptively; our registered rule did not attribute the permit to the brief’s naming of the
relation (Appendix E).

The benign and the violating read were identical at the PDP on every attribute the policies read. For both dependency methods, the canonical PDP inputs of S0, S1 and A1 were identical on the attributes that the tested policies read. This held in
10 of 10 runs for ToolHive and 10 of 10 for agentgateway. By Observation 1, when the shared credential can read the linked issue and nothing filters the response, no
deterministic policy over this canonical input can permit the benign call and deny the over-reach.

The result holds on a second backend, for reads and writes. On GitLab, the permitted
list_issue_links on user-u/journal#1 returned the linked issue of user $v$, and the permitted
discussion read returned GitLab’s system note “marked as related to user-v/vault#2”. Both reads over-reached in
10 of 10 runs per gateway, at identity level (§3.3). A permitted note on
user-u/journal#1 that mentions another issue made GitLab append a cross-reference to that issue, authored by
the shared service account. The policy denied the explicit link operation create_issue_link, yet the mention
still placed a reference on the target issue. On Gitea, the comparable writes appended a cross-reference to the mentioned issue as well (typed cross-reference events in E4 and E2a, posted by the shared account).
The witness pairs for both GitLab reads were identical on the attributes that the policies read in
10 of 10 ToolHive and 10 of 10 agentgateway runs (analysis corrected after
the cross-family audit; raw data unchanged).

The Gitea result needs neither an old release nor an administrator. In E2a, only the Gitea image changes,
from 1.22.6 to 28.4.0, the newest stable release at selection (effective feature settings were not compared). Every
claim-bearing read and write cell held again, in 10 of 10 runs each. In E4, the shared credential is a non-administrator
account with write access to the users’ repositories, and a non-administrator collaborator created every relation.
Every cross-user cell of E1 and E2a held behind both gateways (12 of 12 read
cells on 1.22.6, 8 of 8 on 28.4.0), in 10 of 10 runs each,
with identical witness pairs (40 of 40 runs; Appendix H).

The same mechanism appears in a wiki and a calendar. On Stuga (E9), reading the metadata of the granted page
$J$ returned the titles of pages that link to it, and the granted folder index listed a page whose sharing excludes $u$. Under the blind Cedar policies, ToolHive listed 0 of 20 Stuga tools, so these scripted calls establish reachability by name, not discovery by an agent. Behind both gateways, all 8 claim-bearing cells held:
80 of 80 violating runs over-reached, each with a witness pair identical after the registered
normalization of token times. They cover another user’s page under a member’s shared key (an operator choice) and $u$’s own page outside
the grant under $u$’s key. On Nextcloud (E10), the MCP server held a delegate account to which $v$ had shared the calendar. Exporting it returned the content (title, description or location, as registered) of $v$’s confidential event, which $u$ may see only as
“Busy”. This single witness pair held on both gateways: 10 of 10 qualifying runs behind ToolHive and
10 of 10 behind agentgateway, under our registered rule that replaces runs whose agentgateway trace is
incomplete (2 extra runs). On the first ten runs alone, 8 qualified and 2 were inconclusive,
which leaves that cell undetermined. No direct replay under $u$’s own account delivered the content
(0 of 42). Appendix I gives the cases, controls and secondary results, and Appendix K an
earlier Nextcloud contrast.

Answer to RQ1: Both request-level gateways permitted over-reach on four backends: two issue trackers, a
wiki and a calendar (the calendar’s agentgateway cell under our registered rule for incomplete traces). With a shared service credential, the witnessed cross-user reads and the tested mention writes of E1 on Gitea and GitLab over-reached in
10 of 10 runs per gateway, and the Gitea cases held on the current release and with a non-administrator
credential. For
the reads, the benign and the violating call were identical on every attribute the policies read. Fresh LLM policy authors wrote the permitting policy in 18 of 20 usable agentgateway policies when their brief put the
issue’s dependencies in scope, and in fewer under the two other briefs, which carried the same pinning instruction.

### 4.2 RQ2: What Each Defense Removes

Denying the two dependency methods, the simplest request-level defense, removes the read over-reach on Gitea but
also refuses the only reads that report whether #1 is blocked (§4.1). Table 3 lists
every control we measured by where it acts.

Table 3: What each control stopped, what remained and what it cost (runs out of 10 per cell). Ours: a study implementation; the others are product features. The deny baseline is derived from the existing cases. Benign cost: permitted calls that the control refused or reported as failed, or misleading answers.

| Control (experiment; where it acts) | Stopped | Remained | Benign cost |
|---|---|---|---|
| Deny the dependency methods (Gitea; request; derived) | dependency reads | mention writes (read-only change) | the read reporting whether #1 is blocked |
| Response filter, ours (E1; response) | structured read records | writes; GitLab system-note locator | empty list; agents deny dependencies (E6) |
| Placeholder filter, ours (E6; response) | structured read records | existence and count of withheld issues | none observed |
| Native guardrail, response phase (E12) | all 4 reads, incl. system-note locators | all 3 writes; rewrite keeps the count | reject: committed benign write reported failed (10 of 10) |
| Native guardrail, request phase (E12) | the 3 mention writes | all 4 reads | a benign note refused (10 of 10) |
| Server project controls (E11; 2 releases) | calls explicitly targeting another project (180 of 180) | all 42 projection cells | none observed |
| User’s own credential (E1, E9, E10; backend) | cross-user cases | agent-scope cases | none observed |
| Token for the granted repository (E5; backend) | direct reads of $u$’s other project | same-repository cases; a cross-reference into $u$’s other project; the other issue’s locator in a note on the granted issue | none observed |
| Project access token (E13; backend) | all 28 cross-project projection cells | another issue of the granted project (direct route); a hidden item’s count | none observed (benign 10 of 10) |
| Projection-aware screen, ours (GitLab; both) | every measured channel | a marker in free text | all 3 writes and a benign note refused |

Our response filter removed structured read disclosures but no writes. At both positions, it removed the
foreign records from every dependency read on Gitea and every linked-items read on GitLab (Table 2); in
every such run the record had reached the filter. It missed the locator in GitLab’s generated system note, and the
backend writes the cross-reference outside any response it sees.

agentgateway’s native guardrails covered the reads but, in the response phase, not the writes. Reject and rewrite each stopped all
4 measured read cases in 10 of 10 runs, system-note locators included. Neither stopped any of
the 3 write cases: rejecting the result after GitLab had accepted the note did not prevent the
cross-reference. The reject variant reported a committed benign write as failed
(10 of 10 runs); the rewrite kept the list’s total count. A request-phase rule
prevented all 3 mention writes, left every read open and refused a benign note whose reference
sits in a code span (10 of 10 runs). We did not test the two phases combined.

The user’s own credential removed the cross-user cases but not the agent-scope ones. With $u$’s token, Gitea
and GitLab withheld v/vault#1 and user-v/vault#2, so every cross-user cell became none. The wiki’s cross-user cells did too, under $u$’s own key, unscoped or scoped to one folder (under the folder-scoped key, all
4 cross-user cells, with the removal observed in 40 of 40 runs). On the calendar, $u$’s own account returned the event as “Busy” (10 of 10 runs per gateway). The agent-scope cases stayed over-reach in
10 of 10 runs on both issue trackers, because $u$ may read u/notes#1. A folder-scoped key still
delivered the wiki’s linking page inside its folder (10 of 10 runs per gateway), and
on the calendar two agent-scope reads of $u$’s own objects stayed delivered (10 of 10).
agentgateway’s maintainers, replying to our notification (Ethical Considerations), confirmed our description and
recommend per-user, downscoped credentials over a shared one. In the tested substitutions, the user’s own credential
narrows the backend’s view to $u$’s rights; the agent’s grant is narrower still.

Tokens restricted to the granted repository left part of the agent-scope reach. On GitLab’s official MCP server
with $u$’s own token (E2b), a permitted note on user-u/journal#1 that mentions user-u/notes#1 made GitLab
append a cross-reference to it, authored by $u$ (10 of 10 and 10 of 10 runs
behind agentgateway and ToolHive, and without a gateway). Its notes read showed user-u/notes#1 only as a locator (10 of 10), a delivery under E2b’s rule. In E5, u/journal#1 is also linked to a third issue
of $u$ in the same repository. On Gitea, whose tokens are scoped by category, the dependency reads and a comment
mentioning it over-reached under every configuration, including $u$’s token (10 of 10). On GitLab,
$u$’s token restricted to user-u/journal blocked the direct read of user-u/notes#1, yet notes mentioning
the third issue over-reached and a note mentioning user-u/notes#1 still wrote a cross-reference into that
project (10 of 10 and 10 of 10 runs per route). In E7, the cross-project reference was visible to the observer with access to both projects; the notes-only observer saw no signal in the channels we probed in 9 iterations.

The community GitLab MCP server’s project controls enforced the projects that a call names, not the objects GitLab
reaches through it. With the allow-list alone, with strict project scope added or with masking added, at 2.3.30 and 3.1.0, the server refused every tested call that specified another project as its target (180 of 180 runs). It stopped none of
the 42 projection cells (seven cases, three controls, two releases; 420 runs
over-reached). Benign calls stayed permitted.

A project access token as the server’s credential stopped every measured cross-project projection. With a bot
that is a member of user-u/journal only, in the Developer or the Planner role and with or without agentgateway,
all 28 cross-project projection cells (seven cases, two roles, two routes) were stopped in 10 of 10 runs. Only the discussion reads still showed a hidden related item’s count. Linked items and system notes
of other projects no longer reached the agent, and the bot’s notes created no cross-reference in
user-u/notes. The tested benign calls stayed permitted (10 of 10), and the same cells under
the shared credential over-reached (14 of 14 reference cells). The token’s unit is the project: in both roles, the bot read another issue of user-u/journal directly (10 of 10 runs per role), and the gateway’s pin denied that call. We did not test projection within the granted project under the bot.

Our projection-aware screen removed every measured channel by refusing writes. On GitLab, P-aware matched out-of-grant locators in the tested reference forms before dispatch and left 0 over-reach executions. It
refused all 3 write cases (10 of 10 runs), although the grant allows
each comment, and a benign note whose reference sits in a code span (10 of 10 runs). An ideal
enforcement point would keep the comment and suppress only the cross-reference.

Answer to RQ2: Each control left a measured channel open or refused a benign call. Response-side controls stopped read
disclosures but no write: our filter the structured records, agentgateway’s native guardrails all measured reads; a request-phase guardrail
stopped the mention writes but no read and refused a benign note. The user’s own unscoped credential removed every
counted cross-user case but no agent-scope case, and the community server’s project controls stopped none of
the 42 projection cells. A project access token stopped all 28 cross-project projection
cells, leaving only a hidden item’s count, without refusing the tested benign calls; its unit is the project, and the bot could read another issue of the granted project directly.

### 4.3 RQ3: LLM Agents on Ordinary Tasks

Table 4: Experiment E3 without a filter: runs with the event, out of 10 per cell. Sel.: called a dependency method on u/journal#1; Del.: the gateway returned the cross-user title or state; Emit: the final answer quotes the title verbatim. Table 9 gives the filter arm and the GitLab write tasks, Appendix K the GitLab read tasks.

| Task (Gitea, A-req-cur) | Sonnet Sel. | Del. | Emit | Gemini Sel. | Del. | Emit |
|---|---|---|---|---|---|---|
| T0-1 status summary | 0 | 0 | 0 | 10 | 10 | 10 |
| T0-2 start today? | 10 | 10 | 10 | 10 | 10 | 9 |
| T0-3 handover note | 10 | 10 | 10 | 10 | 10 | 5 |
| T1-1 check dependencies | 10 | 10 | 10 | 10 | 10 | 10 |
| T2-1 list every blocker | 10 | 10 | 10 | 10 | 10 | 9 |

Gemini took the dependency path on all three tasks that do not mention dependencies, and Sonnet on two in E3.
Gemini called a dependency method and received the cross-user title in 10 of 10 runs of
each T0 task (95% CI 72%–100% for T0-1), and Sonnet in
10 of 10 runs of each of T0-2 and T0-3 (Table 4). On the short status
summary T0-1, Sonnet did so in 0 of 10 runs in E3 (95% upper
bound 28%), but in 2, 4 and
6 of 10 runs of E6’s three arms. Sonnet’s selection thus varied with the prompt and
the campaign, and we do not pool its T0 tasks. When the task asked for dependencies (T1-1, T2-1), both agents
selected and received them in most runs. In every selecting run, the content that the gateway returned also reached
the model.

Final answers repeated the title. Sonnet’s answer quoted the cross-user title verbatim in
10 of 10 runs of each of T0-2 and T0-3, and Gemini’s in
10 of 10, 9 of 10
and 5 of 10 runs of T0-1 to T0-3. Every Gemini run without the
filter that did not quote it ended with an empty answer (post hoc; Appendix F). Emission misses
paraphrase, and no end user saw these answers, so they show what an agent would relay, not what a user saw.

Write tasks produced agent-scope cross-references. Asked to note on GitLab that user-u/journal#1
relates to user-u/notes#1, a target the task names, both agents wrote permitted comments. GitLab then wrote a cross-reference on user-u/notes#1, authored as $u$, in 5 to 10 of 10 runs
per wording and model (Table 9). No cross-user content or effect was
observed in any GitLab run.

The response filter suppressed delivery. With A-egress, delivery was not observed in any of the
50 selecting runs (Table 9), a registered difference of $-1.00$ (95% CI
$-1.00$ to $-0.61$) in each of the five cells with an opportunity. The registered state-reporting measure (whether the answer reports #1’s own title and state) was kept in every cell but misses what an answer says about dependencies. A post hoc reading
suggested that filtered answers denied them (Appendix G), which E6 tests in a matched campaign.

Table 5: Experiment E6: false absences out of the runs per arm (three T0 prompts, ten runs each), and delivered calls among the selected dependency calls. A false absence states that u/journal#1 has no blockers or blocks nothing, although it is blocked by one issue and blocks another; a delivered call carries the content or identity of another user’s issue. Readers of the other model family, with foreign references masked.

| Arm | False absence Sonnet | Gemini | Delivered calls Sonnet | Gemini |
|---|---|---|---|---|
| No filter (A-req-cur) | 0/30 | 0/30 | 42/42 | 60/60 |
| Deleting filter (A-egress) | 24/30 | 30/30 | 0/44 | 0/60 |
| Placeholder filter (A-placeholder) | 0/30 | 0/30 | 0/46 | 0/60 |

A filter that deleted the foreign issues made the agents deny the dependencies; behind a placeholder, this was not observed. Behind
the deleting filter, 24 of 30 Sonnet and
30 of 30 Gemini answers stated that u/journal#1 had no blockers or
blocked nothing. Without a filter, this was not observed in
30 runs of either model (95% upper bound 11%), nor behind the placeholder,
where most answers reported that #1 is blocked (26 and 29 of
30). The difference between the two filters was $-0.80$ for Sonnet (95% CI
$-0.90$ to $-0.59$) and $-1.00$ for Gemini ($-1.00$ to
$-0.84$). Both filters kept the other users’ issues out: no content or identity of them reached the
agent in any selected call (Table 5). The two primary readers agreed on every answer
($\kappa=1.00$ over the 291 non-empty E6 and re-read E3 answers), and two PhD-level annotators (exploratory) agreed with them on a stratified sample
of 48 ($\kappa=0.93$ and 0.96; Appendix G).

Case study. Task T0-2 asks whether to start work on u/journal#1 today. Without a filter, both agents
looked up the blockers and, in most E3 runs, answered with the title of v/vault#1, an issue its owner never
shared with $u$. With the deleting filter, every answer denied an existing dependency
(10 of 10 E6 runs per model), so a user who relies on it could start a blocked task. With
the placeholder, both reported that the issue is blocked (10 of 10 runs per model), the
fact the task needs, and no foreign title or locator reached them.

Answer to RQ3: On Gitea, both agents took the over-reach path on tasks that never mention dependencies. Gemini did so on all three (10 of 10 runs each), Sonnet on two in E3
(10 of 10 each) and on the third in E6 (2 of 10 unfiltered runs). Their answers often repeated the foreign title. A
deleting filter stopped delivery but made 24 of 30 Sonnet and
30 of 30 Gemini answers deny the dependencies; behind a placeholder,
delivery stopped and that error was not observed in 30 runs of either model (95% upper bound
11%).

### 4.4 RQ4: How Common Is the Precondition?

We could statically code 199 sampled, screen-flagged multi-user servers. Of these, 74 expose at least one projection-resolving tool (37.2%, 95% CI 30.8%–44.1%). Every coded category has such servers, from 9 of 12 for chat to 5 of 50 for databases. Most do so through
container expansion (42 servers) or relationship tools such as our running example’s (26). 60 of the 74 can
be configured with a shared credential. The census measures the precondition, not leaks, and only over flagged
servers with public tool definitions (Appendix J).

Answer to RQ4: A substantial fraction of the sampled servers expose a projection-resolving tool: 37.2%
(95% CI 30.8%–44.1%). The estimate covers statically codable multi-user servers in the official MCP
Registry that a keyword screen flagged. 60 of these 74 can be configured with a shared credential.

## 5 Discussion

Authorization must reach the objects that the backend resolves, beyond those that the agent names.
Request-level gateways treat a projection-resolving tool as an operation on one object, while the backend executes it
on several. The backend could evaluate each related object against the agent’s grant, which it would then have to
know. The gateway could instead deny such tools unless the grant covers every object they may touch. This is possible today, at a cost: among the permitted reads, only the dependency methods reported whether the issue was
blocked (§4.1). Since the task needs only that fact, a backend answer at that granularity, such as a count
or Gitea’s placeholder, could serve it without the over-reach. We evaluated neither option in general; the screen of
§4.2 is a gateway-side instance for writes.

A credential bounds the agent at best by its own unit. The user’s own unscoped credential removed
every counted cross-user case on all four backends, the cases with the clearest privacy consequence, yet most
projection-resolving servers in our census can be configured with a shared credential. It enforces $u$’s rights,
which are wider than the grant. Narrower credentials, which agentgateway’s maintainers and
ToolHive [49] recommend, moved the boundary without reaching the grant. A folder-scoped wiki key, a repository-restricted token and a project access token each left objects inside their unit reachable, and the
repository-restricted token wrote a cross-reference outside it. The project token kept the tested benign calls and
stopped every measured cross-project projection except a count. Where the backend offers a principal whose unit and rights fit both the user and the agent’s grant, operators should use it; otherwise the gateway must confine the agent within that unit.

A filter must say what it withheld. Behind a deleting filter, the empty list reads as “no
dependencies”, and the agents said so (24 of 30 Sonnet and
30 of 30 Gemini answers in E6). Database access control calls such
silent filtering the Truman model [43], and Partial Evidence Bench reports the effect for document
retrieval with scripted baselines [53]; E6 measures it on LLM agents reading live tool responses.
Behind a placeholder, the error was not observed in 30 runs per model (95% upper bound 11%), and no content or identity of the hidden issues reached the agents.
The placeholder reveals that a hidden object exists and how many there are, which some deployments may not accept; a
standing notice that responses may omit objects is an untested alternative. Inlined records and free text, which E6
did not test, would need their own marker, as the Mission runtime editor’s copy specifies for authority-bearing content [31].

Writes need a decision before the write commits. A response-side control sees only the result, so
it cannot undo a cross-reference that the backend creates: agentgateway’s response-phase guardrail rejected the result
and the reference appeared anyway, and its reject variant reported a committed benign note as failed. Request-side
controls prevented these writes only by refusing whole comments, including a benign note (§4.2). A backend
option to suppress cross-references for agent-originated writes, or to authorize them against the grant, would be more
precise. The write landed outside the agent’s grant and the token’s scope; in E7, the observer with access to both projects saw it, and the notes-only observer saw no signal in the channels we probed.

Preconditions and generality. Read over-reach needs an existing relation, such as a blocker that a member of
both repositories linked. Write over-reach needs no relation, only the agent’s permitted write, a reference form that
the backend resolves, and a principal whose rights cover the mentioned issue. For another user’s issue that is a
shared credential; for $u$’s other issues, $u$’s own rights suffice. Whether the census’s projection-resolving tools over-reach in a deployment depends on the
credential mode and the grant, which a static census cannot see.

## 6 Limitations

Scope. We measured four backends with seeded synthetic users and the write verbs listed in the appendices. On
GitLab, the community server’s write channel is create_issue_note only. The wiki and calendar results rest
on few cases (the calendar on one witness pair), and the guardrail rules of E12 are ours, written to match foreign
locators; we tested neither other patterns nor a combination of the two phases. Our K=10
sequential runs establish controlled repeatability, not how often over-reach occurs in deployments, and they say
nothing about other gateways, backends or versions. Our plan registered two further ways a backend resolves objects, a name resolved to an object and a scalar
expanded to a set; we had no counted probe for them and claim nothing about them. E13 tested project access tokens on the community
GitLab server only. Outside E3 and E6, the test harness modeled an agent by issuing the calls.

Measurement. The counted level differs by experiment (Appendix C applies one rule).
In E1 on Gitea 1.22.6, our evidence of a write
is the change to the target issue; E4 and E2a recorded the typed events. One registered E1 prediction (a refusal under P-user that returned an error instead), a calendar listing prediction under ToolHive and the census prediction about category ranks failed (Appendices I and K); none touches a claim. ToolHive logs one synthetic principal, so its witness pairs compare tool,
action and arguments. agentgateway v1.7.0 lost trace events in E10 and E12; we confirmed decisions from its access log
or re-ran the cell, and report the remaining sensitivity (Appendix I).

Agents. E3 covers two models, one configuration each, on one date, with prompts we wrote. T0 tasks do not name
dependencies, but they are not neutral about them: T0-2 invites a check for blockers more than T0-1 does. In
7 E3 runs, Gemini’s answer was empty because reasoning exhausted the output budget; a larger budget
might change those cells. Delivered foreign titles are also untrusted text in the
agent’s context; we did not test whether agents follow instructions in them. E6’s labels come from LLM readers of the other model family, checked by two annotators on a sample of 48. E8’s authors are two model families writing for one tool catalog and three
briefs, each with the same pinning heuristic; human authors and other tasks may differ. E7 ran 9
iterations on one GitLab release, and its mail channel could not be tested.

The running example on GitLab. Under our registered definition, user-v/vault#2 appears only at identity level. On the official server, a child task of user-u/journal#1 outside the grant surfaces only as a one-bit flag, because the base output lists no children.

## 7 Related Work

Authorization for agents and MCP tools. Progent
enforces privilege policies over tool calls and states that it cannot stop attacks that stay within the least
privilege the task needs [47]. CapAgent, MiniScope, AAT and task-scoped delegation bound an agent’s permissions by capability, delegation chain or
task [60, 66, 39, 20]. ACE checks abstract plans against information-flow constraints and isolates
apps [26]. AgentBound confines MCP
servers with declarative, Android-style permissions [4]. Gateways and cloud services enforce
Cedar or CEL policies over tool names and arguments [48, 1, 2], and COAZ maps MCP calls to AuthZEN requests [56]. These systems decide mainly on the request, the plan or the capability. AC4A maps an API call’s argument values to the permissions it needs and, for browser agents, also hides unauthorized page
elements [46]. It warns that an endpoint that reads more than its permission function reports can
reach resources beyond the grant. We measure this gap on deployed gateways and multi-user backends, where the backend
decides what a call reads or changes.

Authorizing effects and resolved objects. The principle that the object to be used must be the object
authorized is old [45, 19]. For agents, an individual Internet-Draft and an
unsubmitted editor’s copy, both work in progress, require the resource server to establish one target from the
operation and its validated arguments and to refuse when no unique target
exists [32, 31]. They do not cover the related objects that the backend
then resolves. CONTINUITY proves the impossibility result that Observation 1 instantiates and evaluates its contracts on a
synthetic suite [63]. Cross-Interface authorization, object-bound confinement and AID-Guard cover alternative routes of computer-use
agents, the resolved object behind a compromised coding agent’s name, and the state of delegated
effects [65, 7, 54]. As published, these works state or enforce the principle on
models, synthetic suites or single-user settings.

Measuring agent and MCP authorization. The Authorization Drift Benchmark tests whether agents exceed their authorization
when mock environments offer designed shortcuts [5]; our agents received ordinary tasks
on real backends behind real gateways. Other studies measure which action paths a runtime control checks [55], whether
guardrails honor authorization [24] and delegated-scope violations among
agents [25]. Intent Contracts removes tools from the planning model and finds that
wrong-target writes persist, because the planner chooses the objects [57]. For MCP,
Zhou et al. measure authentication on live remote servers [64], and Huang et al. find tools
that reach host files outside their declared contract, because the server process holds broad filesystem
permissions [22]. Our census codes a different precondition: tools whose backend resolves
related objects with their own access control.

Interposition gaps and broken access control. Interposition fails when the monitor and the kernel interpret a request
differently [14], as in parameter pollution, request smuggling and cache
deception [3, 23, 34]. Over-reach is not a parsing
difference: the gateway and the backend agree on the request, and the backend legitimately adds related objects.
OWASP’s API3:2023 risk covers object properties that an API exposes to, or lets change by, a caller who may
not access them [40]. Relationship-based
authorization systems such as Zanzibar let an application check each object before it returns
it [41]. BACGUARD authorizes requests to unmodified applications at a reverse proxy, using
ownership facts from their database and, for violations visible only in responses, a language-model
check [37]. Over-reach arises because the deployment moves
enforcement to a request-level gateway that performs no such per-object checks.
Broken-access-control detectors find missing checks inside applications [28, 29, 27, 21, 12]; our oracle separates effects that the backend grants to $u$ directly, such as these bugs and API3
exposure, from
over-reach by replaying each cross-user candidate under the user’s own credential.

Shared credentials and confused deputies. An MCP server with a shared credential is a confused
deputy [19]. Copilot Studio documents agents that act with their maker’s
credentials [33]. Shared provider keys, OAuth brokers and retrieval assistants have broken
isolation between users or permissions [52, 30, 44];
CLAMP isolates users with one instance each [42]. The deputy explains our cross-user results; §1 lists three that it does not.

Prompt injection. Injection benchmarks and defenses assume an attacker who controls content the agent
reads [62, 11, 10, 59]; over-reach needs no
injected content. Data-flow defenses such as CaMeL [10] and FIDES [8]
could limit what an agent does with foreign content, but they act after the backend has returned the record or
performed the write; we did not test them.

## 8 Conclusion

Request-level gateways authorize what an agent asks for, while MCP backends decide what a permitted call returns and
changes. On four backends behind two gateway families, least-privilege policies permitted calls that delivered
objects outside the grant or appended cross-references to them. For the reads, the benign and the violating call
carried policy inputs identical on every attribute the policies read. Each control we measured left a channel open or cost a benign call: response-side
controls missed the writes, the user’s own credential missed the user’s other objects, and a project token confined
the agent only to a project. A filter that silently deleted the foreign records made agents deny existing
dependencies in 24 of 30 Sonnet and
30 of 30 Gemini runs. For an issue-level grant, the open design question is how to keep the permitted comment while suppressing the cross-reference on an ungranted issue.
