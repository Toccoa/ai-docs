# 原文存档｜Agent Identity Fabric (AIF): A Distributed Trust Architecture for Agentic AI

> 来源：arXiv 2612.25435　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.25435
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

## 1 Introduction

Language models now act through tools, and in network operations those
tools change live systems. A ReAct-style agent interleaves reasoning
steps with actions whose results feed back into the next
step [1]; the Model Context Protocol (MCP) gives agents a
common way to discover and call the tools that expose those
actions [2]. An agent reading pod logs to explain a
failed deployment may also hold permission to delete that application’s
Helm chart and wipe its service registrations. And agents can be
steered. Data the model reads can carry hidden instructions that
redirect it [3], and benchmarks of tool-using agents
show such injected instructions turning into tool
calls [4, 5]. Whatever the model was
talked into doing, the tool call itself is the last place left to
refuse an action. That is where this paper puts authorization.

Protection at the call is thin. MCP leaves authorization optional, and
where it is present the client sends an OAuth access token as a bearer
credential [6, 7]: whoever holds a copy can make the
call. Scope lives at the operation level too — one grant to read logs
covers the last hundred lines and the whole history alike. An audit of
three widely used agent frameworks found that none of them
re-authorizes a call against its argument values by
default [8]. Withdrawal is slow as well. A
self-contained access token, once the resource server validates it
locally, keeps working until it expires, unless the issuer and the
resource server coordinate beyond what the standard
requires [9]. In practice the gaps are common. A scan of
7,973 live remote MCP servers found 40.55 % exposing tools with no
authentication, and every one of the 119 OAuth-enabled servers that
could be tested carried at least one authentication
flaw [10].

Building blocks for each gap already exist. A sender-constrained token
is bound to a key the client has to prove it holds — either through a
mutually authenticated TLS connection [11] or through a
signed proof sent with each request [12]. Token introspection
lets a resource server ask the issuer whether a token is still
active [13]. Zero-trust architecture places policy
enforcement points in front of resources and grants access to each
resource per session [14]. An IETF working-group draft
applies these standards to agents through the AIMS reference model, a
stack of functions running from identifiers and credentials, through
authentication and authorization, up to monitoring and
remediation [15]. Several recent enforcement points bring
the zero-trust pattern over to agents. One admits an agent’s
infrastructure change only against a signed admission certificate and a
current revocation epoch [16]. Another checks each
model-emitted call — argument values included — before it
runs [8]. A third, an enterprise gateway, places
dozens of internal tool servers behind a single authentication and
governance layer [17]. In each one, the state the
checkpoint consults ends up held by a single trusted component.

In case with a single service which contains that state, one insider or one compromised host can change it; an undone revocation leaves no record in anyone else’s hands. Place the state on a permissioned ledger maintained by more than one organization [18] and the service that issues authority is still present, but what it can do alone is bounded. Each write has to satisfy the chaincode’s rules and carry approval of a majority of the
organizations, and those chaincode’s rules themselves change only under the same majority. Each organization also keeps its own copy, therefore making no changes to authority is recorded in a place where only one organization holding it. The ledger restricts the trust in the issuing service rather than eliminating it. The obstacle is cost. Consulting a replicated ledger on every tool call looks too slow for an
interactive agent, and none of the enforcement points above reports
what such a lookup would cost. In practice the cost is manageable. The
state an authorization decision reads — registration, delegation edges,
revocation status — changes far more slowly than tool calls arrive, so
answers can be cached for a bounded time, and reading the ledger can be
measured apart from writing to it.

This paper presents AIF, the Agent Identity Fabric. AIF places a gateway between the application’s tools and the call is made only after five checks pass in fixed order (Section 4.2). First, the agent has to connect with its X.509 certificate, send a DPoP proof associated with its access token, and have a token that introspection reports as active. A Hyperledger Fabric ledger shared by three organizations must then hold a registration, delegation chain, and revocation status that give permission for the call, and a default-deny policy must accept the call’s parameters. Between those checks, the gateway binds the token’s client to the role the ledger records for the certificate’s agent, and derives the action name from the request path without rewriting the path itself. Chaincode computes delegation depth
and effective scope rather than reading them from the token, and the
policy requires an action to appear in both the token’s scope and the
scope the ledger grants — so a narrower grant recorded on the ledger
clips tokens already in circulation. The tool endpoint sees only
identity headers the gateway has verified, and every decision is
logged with an ECDSA signature.

We deployed AIF in front of UNMS, a 5G network management system
developed by coRAN LABS, whose
seven agents operate an O-RAN service management and orchestration stack
through a catalogue of 75 tools (Section 7). Correctness suites with 31 assertions
passed against the live deployment. On a single-server testbed, mediated
calls completed at medians of 7.1 to 8.0 ms across seven runs. With the
default 25 s cache, cached ledger lookups took under 0.1 ms, and reading
the ledger on every call raised the median call to 20.8 ms. A revocation
reaches decisions once it commits and the last cached answer that
predates it expires, so the revocation delay is bounded by the commit time
plus one cache lifetime and the duration of any lookup under way. With an
agent’s call rate, the same lifetime sets the share of calls that pay for
a ledger read.

This paper makes three contributions:

• 
Design. An enforcement point for agent tool calls whose
identity, delegation, and revocation records follow chaincode rules
endorsed by a majority of organizations. Delegation is derived and
attenuated on the ledger, revoking an edge invalidates the subtree below
it without writing to it, policy reaches the call’s parameters, and
every decision is signed. The design is aligned with the AIMS reference
model: each of its layers has a counterpart in AIF
(Figure 13). The implementation has 3,407 lines of Go and
76 lines of Rego on the request path, with client SDKs for Python and
TypeScript (§4, §5,
§6).

• 
Deployment. Integration with a 5G network management
system through the function that dispatches its agents’ catalogue calls,
including what the integration changed in the application, which paths
remain under the application’s own controls, and lessons from composing
mutual TLS, OAuth, and a permissioned ledger (§7).

• 
Measurement. Correctness suites run against the live
deployment and, on a single-server testbed, the per-call cost of reading
the ledger with and without a cache, the revocation delay against its
derived bound, the overhead against calling the tool directly, and
throughput under concurrent clients, with the harness and its result
files described in Appendix A (§8).

Section 2 introduces the building blocks
and the requirements, Section 3 the threat model,
Section 4 the design, and Section 5 its
security analysis. Section 6 describes the implementation,
Section 7 the deployment in UNMS, and
Section 8 the evaluation. Section 9 covers
related work, and Section 10 discusses the design and its
limitations.

### 2 Background and Requirements

#### 2.1 Building blocks

#### OAuth 2.0 access tokens.

In OAuth 2.0 a client obtains an access token from an authorization server
and presents it to a resource server [19]; software agents use
the client credentials grant, which issues the token to the client itself.
Tokens are commonly JSON Web Tokens [20] that carry the issuer,
subject, client identifier, scope, and expiry [21]. A resource
server can validate a token locally, which cannot reveal that the issuer
has since withdrawn it, or ask the issuer through introspection, which
returns the issuer’s current view at the cost of a round
trip [13]. Unless it is constrained, a token is a bearer
credential, honored for whoever presents it [7].

#### Sender-constrained tokens and DPoP.

A sender-constrained token is only usable by the client it was issued
to. Mutual-TLS binding ties a token to the client certificate of the
TLS connection that obtained it [11]. DPoP ties it instead to
an asymmetric key pair the client generates [12]. On
requesting a token, the client sends a DPoP proof signed with its
private key, and the authorization server records the JWK
thumbprint [22] of the public key in the token’s confirmation
claim, cnf [23], under the member jkt.
Every later request carries its own fresh proof. The proof is itself a
JWT. Its header carries the public key together with the type
dpop+jwt. Its claims list the HTTP method (htm), the
target URL (htu), the issue time (iat), a unique
identifier (jti), and — tying proof to token — the
base64url-encoded SHA-256 hash of the access token (ath). A
resource server that verifies the signature, cross-checks these
claims, and matches the proof key’s thumbprint against cnf.jkt
has learned that the caller holds the private key. A copied token on
its own buys an attacker nothing, and a captured proof is pinned to one
method, one URL, one token, and a narrow time window.

#### Certificates, mutual TLS, and identifiers.

TLS 1.3 [24] authenticates the server to the client and, when the
server requests it, the client to the server. Certificates follow the
X.509 profile of RFC 5280 [25], which also defines the extended
key usage extension that limits a certificate to purposes such as client
authentication. In Hyperledger Fabric, an organization’s certificate
authority issues X.509 certificates to enrolled identities, and the
certificate’s Common Name carries the enrollment name. AIF agents hold
certificates issued this way. An agent’s identifier, of the form
did:fabric:agent:`<uuid>`, is derived from the Common Name of its
certificate and borrows the syntax of W3C decentralized
identifiers [26]; AIF defines no DID method or DID document for
it.

#### Policy decision and enforcement.

NIST’s zero-trust architecture separates the policy decision point, which
decides whether a subject may access a resource, from the policy
enforcement point, which sits in front of the resource and enforces that
decision, and it grants access per session [14]. The AIF
gateway combines both roles and applies that model to agent tool calls
more strictly than per session: every request must authenticate with its
certificate, a DPoP proof, and a live token, and no trust is extended based on
the network a request comes from. Its policy is
written in Rego, the declarative language of the Open Policy
Agent [27]: a policy is a set of rules evaluated over a JSON input
document, and AIF’s rules deny unless every condition holds.

#### Hyperledger Fabric.

Fabric is a permissioned blockchain. A fixed set of
organizations, each identified by its membership service provider, run the
peers that keep a copy of the ledger [18]. The programs that
read and write the ledger’s key-value state are called chaincode. Fabric
executes a transaction in three stages — endorsement, ordering, and then
validation and commit — which Figure 1 breaks into five
numbered phases: a client’s proposal is endorsed, ordered, and then validated
and committed. Peers of the organizations named by the
endorsement policy first execute the chaincode; each endorsing peer
simulates the transaction and signs its read and write sets. The endorsed
transaction then goes to the ordering service, here a single Raft
orderer [28], which sequences transactions into blocks. At low
transaction rates a block is cut when the batch timeout expires, so the
timeout dominates how long a write takes to commit [29].
Finally, every peer validates the transactions in a block before committing them. During this process, it checks whether the endorsements satisfy the policy and whether the read set matches the current state. Only transactions that pass these checks are committed. Queries, however, follow a different route. They are executed on a single peer and return its current state without going through endorsement or ordering. Clients access the network through the Fabric Gateway service running inside a peer. In the case of a write operation, the gateway collects the required endorsements and submits the transaction. For a query, it first selects a peer from the client’s own organization, if one is available. Otherwise, it falls back to a peer belonging to another organization [30], unless the client has explicitly pinned an organization, as AIF does. Both paths are used in this system: registrations, delegations, and revocations are submitted to the ledger as endorsed transactions by the control plane, while the gateway retrieves this information through queries.

Figure 1: Ledger writes by phase, and the gateway’s reads.

#### O-RAN service management and rApps.

Open RAN disaggregates the radio access network into components connected
by open interfaces. Its Service Management and Orchestration (SMO) framework for managing the network. Within the SMO, the non-real-time RAN Intelligent Controller hosts rApps, which operate on timescales of one second or longer and guide the near-real-time controller through A1 policies [31]. Operating an SMO involves onboarding and deploying rApps, managing their Kubernetes workloads, A1 policies, and data jobs, and checking the health of each component. These are the tasks the deployment of Section 7 gives to agents.

#### 2.2 Requirements

Six requirements follow from the problem in Section 1.
Table 1 maps each one to the mechanism that meets it and to
the sections that describe and test it.

#### R1: Identity is proven on every call.

The proof is a key the agent holds, not a header or a shared secret that
anyone can copy.

#### R2: A stolen token is not enough.

A valid access token, presented without the agent’s keys, executes nothing.

#### R3: Authorization reaches argument values.

A policy can allow an operation yet refuse a call to it whose configured
numeric parameters fall outside their set bounds. The mechanism bounds the
numeric parameters named for an action, not every argument.

#### R4: Withdrawal does not depend on the token issuer.

Revocations and narrowed grants are recorded outside the authorization
server and apply to tokens already issued, within a time bound that the
operator sets.

#### R5: One organization cannot break the ledger’s rules.

Registration, delegation, and revocation records change only through the
chaincode’s rules and with the endorsement of a majority of
organizations, and an agent revocation cannot be undone.

#### R6: Tools carry no authorization logic.

Teams that own tools rarely accept authorization code in each one, and a
single enforcement point gives a reviewer one policy to read instead of
one per tool.

Table 1: Requirements, the mechanism that meets each, and the sections
that describe and test it.

| Requirement |
| Mechanism |
| Sections |
| R1 |
| Identity proven per call |
| Client certificate from the Fabric CA; DPoP key possession |
| 4.2, 8.2 |
| R2 |
| Stolen token insufficient |
| DPoP proof bound to the token; cnf.jkt at introspection; token’s client bound to the ledger role of the certificate’s agent |
| 4.2, 5 |
| R3 |
| Authorization reaches argument values |
| Per-action numeric parameter bounds, default deny |
| 4.2, 8.2 |
| R4 |
| Withdrawal outside the issuer |
| Ledger scope intersected with token scope; revocation read at check 4; bounded cache |
| 4.3, 8.5 |
| R5 |
| Rules hold against one organization |
| Write gate; majority endorsement; permanent agent revocation |
| 4.3, 5 |
| R6 |
| No authorization logic in tools |
| Gateway as reverse proxy; tool endpoint pins the gateway’s Common Name |
| 7.2, 8.2 |

### 3 Threat Model

#### Setting and goal.

An agent calls tools on behalf of an operator, and every call passes
through the AIF gateway. The agent’s model can be steered by content it
reads, so the agent, and anyone who obtains its credentials, is
untrusted. The adversary wants the tool endpoint to execute an action
that policy does not allow for the identity making the request: an
action outside that identity’s scope, an allowed action with arguments
outside their bounds, or any action by an identity that has been revoked.

#### Trusted components.

The gateway acts as a reference monitor for tool calls, which must be
invoked on every call, protected from tampering, and small enough to
review [32]. AIF trusts the following components:

• 
the gateway host, with its embedded policy engine and the
Fabric identity the gateway uses to read the ledger, sign decision
records, and authenticate to the tool endpoint;

• 
the tool endpoint host, together with the tools it runs;

• 
the security organization, which runs the ledger peer the
gateway reads from, the identity service, and the Fabric certificate
authority;

• 
the ordering service, the Keycloak authorization server, and the
gateway’s and the agents’ links to Keycloak, which the evaluated
deployment runs without TLS.

In the evaluated deployment, the tool endpoint accepts only TLS
connections that present the gateway’s certificate. That certificate
belongs to the security organization’s provisioning identity, which the
identity service also holds, and a boundary suite checks the endpoint at
deployment (Section 8.2).

#### Adversary capabilities.

The adversary can:

• 
reach the gateway over the network and send arbitrary requests
and headers, including forged trust headers;

• 
hold a valid access token copied from a legitimate agent, and
capture complete requests, DPoP proofs included, for replay, as in the
OAuth threat model [33, 34];

• 
present a certificate issued by another authority, or a valid
certificate that belongs to a different agent;

• 
call an allowed action with parameters that are out of bounds, of
the wrong type, or absent;

• 
control at most one ledger organization other than the security
organization, and use its identities and peers to submit or endorse
transactions;

• 
submit transactions with a client identity of the security
organization: an agent’s certificate key, since agents are enrolled as
clients of that organization, or, as an insider, the provisioning
identity itself, without controlling the organization’s peer, its
certificate authority, its identity service, or the gateway host.

The adversary knows the architecture and the complete policy, including
every parameter bound. Nothing in AIF depends on the policy being secret.

#### Assumptions.

Signature schemes, hash functions, and TLS are sound, so the adversary
cannot forge a signature or impersonate an endpoint without its private
key. The clocks of the gateway and of the agents agree within the 60 s
window that the gateway allows for a DPoP proof’s issue time. The peer
that answers the gateway’s lookups receives blocks as they are cut, and
the host that runs an agent protects the agent’s private keys.

#### Out of scope.

We do not address other compromise of the trusted components listed
above, or collusion between two of the three organizations, which
together satisfy the endorsement policy. An adversary that holds an
agent’s private keys and token can call tools as that agent, within the
agent’s grants, until the agent is revoked. Denial of service is out of
scope, and so is detecting prompt injection: AIF limits what a steered
agent can do, not whether it was steered. AIF also does not attest the
host an agent runs on.

### 4 Design

Figure 2: AIF architecture; provisioning is not on the request path.

#### 4.1 Overview

Figure 2 shows the components. The AIF SDK is linked
into the agent runtime. It holds the agent’s certificate and private key,
a separate DPoP key, and the agent’s client credentials; it obtains a
DPoP-bound access token and signs a fresh proof for every request. The
gateway runs the checks and is the only component that forwards
calls to the tools. Keycloak is the OAuth 2.0 authorization server:
it issues DPoP-bound tokens through the client credentials grant and
answers introspection. The ledger is a Hyperledger Fabric network
of three organizations (security, business, and audit) with three
chaincodes, AgentRegistry, DelegationChain, and RevocationMgr. The
control plane has two parts: the identity service, which enrolls
agents with the Fabric certificate authority and writes registrations,
delegations, and revocations to the ledger, and a provisioning tool,
which drives provisioning from agent manifests and configures Keycloak.
The tool endpoint executes tools and holds no authorization logic.
Figure 13 in Section 9 maps these components
onto the layers of the AIMS reference model [15].

Figure 3: One tool call; the token request and ledger queries run only when nothing is cached.

Figure 3 follows one call. Before its first call, and again
shortly before each token expires, the SDK requests a token from
Keycloak’s token endpoint with the client credentials grant. It
authenticates with the client secret provisioned for the agent and
attaches a DPoP proof for the token request, and Keycloak returns a token
whose cnf.jkt is the thumbprint of the agent’s DPoP key. For the
call itself, the SDK opens a mutually authenticated TLS connection to the
gateway with the agent’s certificate and sends the request with the token
and a new proof. The gateway runs the gates of Figure 4
in order. When all of them pass, the gateway signs an allow record and swaps the
client’s headers for verified ones. It then forwards the request to the tool
endpoint over a second mutually authenticated connection that presents its
own certificate, and the tool’s response returns along that connection.

#### 4.2 The request path

Figure 4: Request-path gates and their refusal statuses; dashed boxes are gates between checks.

Figure 4 lists all gates. Every gate treats an error as
a refusal:

• 
a failed check;

• 
a timeout;

• 
an unreachable service;

• 
a malformed response, resulting in an all-deny decision.

No code path forwards a request after any of these conditions.

#### Check 1: client certificate.

The listener requires TLS 1.3 and a client certificate that chains to the
Fabric certificate authority’s root. If the certificate lists extended key
usages, one of them must be client authentication. The gateway derives
the agent’s identifier from the certificate’s Common Name: an enrollment
name agent-`<uuid>` becomes did:fabric:agent:`<uuid>`, a name
that is already a did:fabric: identifier is used as it is, and any
other name is refused. The gateway relies on the certificate authority to
issue each name to one agent.

#### Check 2: DPoP proof.

The request must carry exactly one DPoP header holding a JWT
explicitly typed dpop+jwt, as the JWT best current practice
recommends [35]. Its algorithm must be one of nine asymmetric
algorithms (ES256, ES384, ES512, RS256, RS384, RS512, PS256, PS384, and
PS512 [36]); the signature must verify under the public key
embedded in that header, which must carry no private key members. For
htm, the claim has to match the request method; htu
has to match the scheme, host, and path of the request URL. Issue time
is checked against the gateway’s clock, with a tolerance of 60 s in
either direction. A jti that has already been seen is refused — the
gateway keeps each identifier for twice the allowed age, which is the
longest span over which a proof can still pass. For ath, the
gateway does a constant-time comparison against the base64url-encoded
SHA-256 hash of the access token that comes with the proof, pinning the
proof to one token as well as to one key [12, §4.3]. What
falls out of the check is the JWK thumbprint of the proof
key [22].

#### Check 3: token introspection.

The gateway pulls the access token from the Authorization
header and sends it to Keycloak’s introspection
endpoint [13], authenticating with its own client
credentials. The token has to come back active, and its
cnf.jkt has to equal the thumbprint that check 2 produced; a
token lacking that claim is refused outright. Alongside the active
flag, introspection returns the claims later gates lean on: the client
identifier, the scope, and the subject. When reading the token the
gateway honors two authorization schemes — the DPoP scheme of
RFC 9449 [12, §7.1] and the Bearer scheme that the
SDKs emit. The scheme is incidental to the binding. Without a proof
whose key matches the token, no request gets through.

#### Check 4: ledger lookup.

Three queries, all signed with the gateway’s own Fabric identity, go to
the Fabric Gateway service of a security-organization peer. Pinning
locks them to that organization, so a query would fail rather than run
on any other organization’s peer. AgentRegistry has to hold the agent
with status active. RevocationMgr has to hold no revocation
for the agent, and it is queried even when the registry reads active,
so once a revocation is recorded it stands even if the registry update
meant to follow it fails or is rolled back later. DelegationChain, in
turn, has to resolve a valid chain from the agent to a human owner,
at a recorded depth no larger than the gateway’s ceiling of three and
with a non-empty effective scope. The three queries share an 8 s
timeout. When all three succeed, the combined result — chain depth,
earliest expiry, effective scope, and the agent’s role — enters the
per-agent cache under a configured lifetime, 25 s by default. The
entry is written only when the three queries all succeed. A cache hit
skips the queries entirely, and an expired entry is discarded, never
served, even when the peer is unreachable.

#### Binding, action, and body.

Checks 1 and 3 authenticate different things — the connection’s
certificate and the request’s token. After check 4, the gateway
requires the token’s client identifier to match the role the ledger
records for the certificate’s agent, so a token issued to one agent
cannot be used over the connection of an agent that holds another
role. The action name then comes from the request path, which the
gateway reads without rewriting. Once the surrounding slashes are
trimmed, what is left has to be a single segment of letters, digits,
underscores, and dots. A POST, PUT, or PATCH
names the action directly; other methods add a prefix (a GET
becomes read_name). Anything other than a single
action name is refused. A request body, when present, has to be a JSON
object of at most 1 MiB, and its members become the call’s parameters.
Parameters come only from the body, so a query string on the request
is refused.

#### Check 5: policy.

OPA evaluates the Rego policy against an input that carries the token’s
scope, the ledger’s effective scope, the action, its parameters, the
delegation depth paired with the gateway’s ceiling, the chain’s expiry,
and — when the request’s X-Delegated-By header names one —
the delegator. A call survives only when every one of six rules holds:

• 
the action appears in the token’s scope;

• 
the ledger scope is non-empty and contains the action;

• 
every bounded parameter of the action is present, numeric, and
within its bounds;

• 
the delegation depth is between one and the ceiling;

• 
the chain has not expired;

• 
a named delegator lists the caller on its allowlist.

Because the delegator header comes from the client, that last rule can
only refuse; a request that names no delegator passes it. Anything
other than true — an evaluation error, an undefined result,
any other value — denies. Appendix B prints the policy
in full.

#### Routing and signing.

By default the gateway forwards every allowed call to one upstream. An
operator can instead configure a route per action, and then an action
without a route is refused rather than sent to the default upstream. The
last gate is the allow record itself: if it cannot be signed, the gateway
refuses the call (Section 4.4).

#### 4.3 Authority derived on the ledger

Table 2: The three chaincodes. Every write function checks that the caller is a security-organization identity carrying the provisioning role; check 4 uses the three functions
marked with an asterisk.

| Chaincode |
| Record fields |
| Write functions |
| Read functions |
| AgentRegistry |
| identifier, certificate hash, role, scope, owner, status (active, suspended, or revoked), registration and update times |
| RegisterAgent, UpdateAgentStatus |
| GetAgent∗, IsAgentActive |
| DelegationChain |
| edge identifier, source (human owner or parent agent), target agent, depth (derived), ceiling (inherited), scope, issue and expiry times, status (active or revoked) |
| RecordDelegation, RevokeDelegation |
| GetChainInfo∗, ValidateChain |
| RevocationMgr |
| type (agent or delegation), target identifier, revocation time from the transaction timestamp, reason |
| RevokeAgent, RevokeDelegation |
| CheckRevocationStatus∗ |
The ledger’s state lives in three chaincodes (Table 2).
AgentRegistry holds one record per agent. The role is the agent’s name in
its manifest and also its OAuth client identifier, which is what the
token binding compares, and the scope lists the tools the agent was
granted. DelegationChain holds two kinds of edge: a root edge from a human owner
to an agent, and a derived edge from a parent agent to a child agent. RevocationMgr holds revocation records. Check 4 looks
up revocations by agent identifier, so a delegation revocation that
RevocationMgr records under an edge identifier does not reach decisions;
chains are invalidated through DelegationChain’s RevokeDelegation instead.

Figure 5: Revoking edge 1 (b) invalidates the chains of A and B with no write to either.

#### Minting an edge.

The identity service records root and child edges alike, at the request
of a client on its write allowlist. An edge from a human owner is a root
at depth one, with the ceiling given in the agent’s manifest. An edge from
an agent requires the parent to hold an active, unexpired edge of its own.
The child’s scope must be a subset of the parent’s, its depth is the
parent’s plus one, and its ceiling is inherited: a ceiling supplied with
the request is ignored, so a child cannot raise the limit its parent was
issued under. An edge whose depth would exceed its ceiling is refused, and
so is self-delegation, and an agent that already holds an active,
unexpired edge cannot receive a second one. A child edge names its parent
agent rather than one of the parent’s edges. The edge’s ceiling limits the
depth at which each edge is minted, while the gateway’s ceiling limits
the depth it accepts.

#### Verifying a chain.

GetChainInfo starts at the agent’s active edge, and then, parent by
parent, fetches each ancestor’s currently active edge, intersecting the
scopes along the way and keeping the earliest expiry. A revoked,
expired, or missing ancestor edge voids the whole chain. If the walk
runs past four ancestor edges without reaching a human owner, it aborts
with an error that check 4 reads as a refusal. Depth is the value
derived when the agent’s own edge was minted, so revoking a single edge
upstream silently invalidates every agent below it — no write touches
any of them (Figure 5). Because the walk resolves the
edge each ancestor happens to hold at check time, a chain below an
ancestor can become valid again once the ancestor is reissued after
its earlier edge has expired or been revoked. And when that new edge
sits deeper than the old one, the depth reported understates the
chain’s true length. Even so, the four-ancestor-edge bound still caps
such a chain at five edges, with its scope still the intersection
along it (Section 10.1).
Revoking an agent is a separate operation: a revocation is recorded
for that agent and its registry status is set — both of which check 4
reads for that agent — while the agent’s own edge and the edges it
had issued stay in place, so agents it had delegated to continue to
clear check 4 until an edge on their chain is revoked or expires. And
because the policy insists that an action appear in both the token’s
scope and the ledger’s scope, a narrower grant written to the ledger
clips tokens already in circulation.

#### Writing the ledger.

All six write functions accept a caller only if its identity belongs to
the security organization’s membership service provider and its
certificate carries the provisioning identity’s role attribute. Agents
are client identities of the same organization, but their certificates
carry no such attribute, so an agent’s key cannot write. Every transaction must be
endorsed by two of the three organizations, and a change to a chaincode
definition needs the same majority. Revocation records have no removal
function, and check 4 reads RevocationMgr on every lookup, so an agent
revocation is permanent; revoking the same target twice is refused.
Chaincode takes time only from the transaction timestamp, so peers that
execute a transaction independently compute identical results and their
endorsements agree.

#### Freshness.

Check 4’s cache sets how quickly a committed change reaches decisions.
An entry lands when its lookup completes, stays for one cache lifetime,
and nothing evicts it early. The latest entry that can still predate a
change is one whose lookup began before the change committed on the
peer answering check 4, so its expiry comes no later than one cache
lifetime past the commit, plus the lookup’s own duration. That duration
is bounded by the 8 s timeout; in practice all 500 lookups that read
the ledger in Section 8.4 finished under 25 ms.
Measured from the moment a revocation is submitted, the bound stretches
by the time it takes to commit. The argument assumes the answering
peer is caught up, and in the evaluated deployment the identity service
does wait on that same peer for each commit. Because every gateway
instance fills its cache only from ledger reads, the bound holds no
matter how many instances run.

#### 4.4 What reaches the tool endpoint

Table 3: Headers forwarded for an allowed call, and the fields of a
decision record. The gateway deletes client copies of the headers before
writing them.

| Header or field |
| Value |
| Headers forwarded to the tool endpoint |
| X-Agent-DID |
| agent identifier from the certificate |
| X-Human-Sub |
| token’s human_sub claim, or its sub claim if it has none |
| X-Agent-Scope |
| token’s scope |
| X-Delegation-Depth |
| chain depth from the ledger |
| X-HLF-Verified |
| true |
| Decision record in the gateway log, in signing order |
| ts |
| gateway time, RFC 3339 with nanoseconds |
| agent_did |
| agent identifier, once check 1 has derived it |
| human_sub |
| subject, as described in the text |
| action |
| action name derived from the path |
| decision |
| allow or deny |
| failed_check |
| refusing gate, for a deny |
| key_id |
| first 8 bytes, in base64url, of the SHA-256 hash of the signing key’s coordinates as a JSON object of decimal strings |
| sig |
| ECDSA signature, DER-encoded, in base64 |

#### Headers.

Before forwarding, the gateway strips several headers from the client
request: Authorization and DPoP, every
X-Forwarded-* entry, X-Delegated-By,
Connection, and any client-sent copy of the trust headers
listed in Table 3. Only then does it write those
headers out from the verified state. Order matters here — a proxy that
merely sets a header can still forward a client-supplied copy beside
the verified value. Deleting Connection matters for the same
reason: a client could name the trust headers inside it, and the
reverse proxy would then remove them as hop-by-hop headers.

#### Signed decision records.

For every decision the pipeline reaches, the gateway writes a record
whose fields are those of Table 3. A connection
refused during the TLS handshake never enters the pipeline and so
leaves no record. The record’s JSON encoding — fields in table order,
with the sig member left out — is hashed with SHA-256 and
signed under ECDSA using the key of the gateway’s Fabric identity,
then appended to the log. A verifier picks the matching certificate
from the key identifier. If a denial fires before check 3 has verified
the token, human_sub is left empty; every record past that
point carries the subject already written into X-Human-Sub.
Signing is fail-closed on the allow path: if an allow record cannot be
signed, the gateway returns 503, forwards nothing, and logs no record.
The gateway logs each record rather than writing it to the ledger,
which keeps ledger writes off the request path; a record lasts as long
as the log does. Figures 9 and 10 in
Section 7.3 show an allow record and a deny record,
both from a later build of that deployment.

#### Tool endpoint.

Forwarding uses mutual TLS with the gateway’s Fabric-issued
certificate. The tool endpoint checks that certificate against the
Fabric certificate authority and requires its Common Name to match the
gateway’s. The name check is essential. Agent certificates come from
the same authority, so verifying the chain alone would accept an agent
in the gateway’s place.

#### 4.5 Provisioning and the control plane

Figure 6: Provisioning one agent; numbers follow the text.

An agent is provisioned from a manifest naming the agent and listing
its scope, its human owner, the ceiling for its delegation edge, and
the edge’s lifetime in hours. The provisioning tool drives four steps
(Figure 6). First it asks the identity service to create
the agent. The service generates an identifier and an ECDSA P-256 key
pair, registers and enrolls the identity agent-`<uuid>` with
the Fabric certificate authority (which signs a certificate for the
key), and registers the agent in AgentRegistry. The certificate and
key are kept in a wallet encrypted with age under a passphrase-derived
scrypt key and returned to the caller only once. Second, the tool
records the agent’s root edge in DelegationChain through the identity
service. Third, it creates the agent’s Keycloak client — a confidential
client named after the manifest, restricted to the client credentials
grant, with DPoP-bound access tokens enabled and one client scope per
granted tool. Fourth, it writes the certificate, the private key, and
an environment file with the client secret, the last two readable only
by their owner. Upon reprovisioning an agent, its old identity is deleted and a new
Keycloak client is created, so the agent comes back under a new
identifier. The identity service accepts connections only over
mutual TLS. Clients can create agents and record their delegations
if their Common Name is on a write allowlist. A separate allowlist
governs revocation. Reading an agent’s registry record returns no
key material. The service refuses to start if any allowlist is set
without mutual TLS or if its TLS material is incomplete. The
identity service’s port is accessible only through the loopback
interface.

### 5 Security Analysis

Table 4 maps each capability from
Section 3 to the gate that refuses it and to the evidence
that the refusal works. Every entry in it rests on one property of the
request path, which the code’s structure enforces:

Property 1. When any of the five checks—or any of the gates
between them—refuses a request, the gateway replies with 400, 401, 403,
502, or 503, and no tool is called. Forwarding happens at a single point
in the code, reachable only once every check and every gate has passed
and the allow record has been signed; where that record cannot be
signed, 503 is returned in its place (Section 4.4). A
failing gate refuses the request as well: an unreachable ledger peer
yields 401, and a policy that will not evaluate yields 403. Each case
is pinned by a unit test.

Five more properties require an argument the table cannot carry.

Table 4: Adversary capabilities, the gate that refuses each, and the
evidence. Tests and suites are described in Section 8.2.

| Capability |
| Refused by |
| Evidence |
| No certificate, or one from another authority |
| Check 1, in the TLS handshake |
| unit test; TLS handshake |
| Stolen token without the agent’s keys |
| Checks 2 and 3 |
| argument; unit test (ath) |
| Token over the connection of an agent with another role |
| Token bound to the certificate |
| unit test |
| Replayed request or proof |
| Check 1 (connection); check 2 (jti, ath, htm, htu) |
| argument; unit tests (jti, ath) |
| Forged trust headers, or a Connection header naming them |
| Headers deleted, then written |
| argument; unit test |
| Direct call to the tool endpoint |
| Gateway Common Name pinned under the Fabric CA |
| live boundary suite |
| Action outside the scope |
| Check 5, token and ledger scope |
| live suite; deployment log |
| Parameter out of bounds, mistyped, or absent |
| Check 5, parameter bounds |
| live suite |
| Revoked agent |
| Check 4, bounded cache |
| live measurement |
| Writes or endorsements by another organization |
| Write gate; majority endorsement |
| argument; chaincode tests |
| Widened derived edge, removed revocation, or changed chaincode, with the provisioning identity |
| Chaincode rules; majority endorsement |
| argument; chaincode tests |
| Ledger writes with an agent’s certificate key |
| Role attribute checked by every write |
| chaincode tests |
| Root grants, revocations, or status changes with the provisioning identity |
| Not refused; the chaincode rules permit them (§10.1) |
| argument |
| False answers from the read peer |
| Not refused; the peer belongs to the trusted security organization |
| argument |

#### A stolen token.

An adversary who copies an access token but holds none of the agent’s
keys is refused at two checks. Lacking the DPoP private key, it cannot
produce a proof that verifies at check 2, and a proof signed with any
other key yields a thumbprint that will not match the token’s
cnf.jkt at check 3. The DPoP key alone is not enough either.
The connection has to present the agent’s certificate, whose private
key is a different key, and the token’s client identifier has to match
that certificate’s ledger record.

#### Replay.

Replaying a captured request without the agent’s certificate key is
not possible: check 1 authenticates the connection it arrives on.
Within that bound, a captured proof is pinned several ways. The
ath claim binds it to its token, and htm and
htu bind it to one method and one URL. Its issue time must be
recent. Present its jti again inside the retention period and
the gateway refuses it. Each gateway instance keeps its own
jti store (Section 10).

#### Revocation against issued tokens.

Neither the token’s expiry nor a change at Keycloak gates revocation.
Once an agent’s cache entry goes missing or expires, check 4 re-reads
the registry, RevocationMgr, and the delegation chain. Within the
bound of Section 4.3, a revoked agent is then refused,
and a narrowed grant surfaces at the policy’s scope intersection
inside that same bound. Section 8.5 measures it.

#### Ledger writes.

Neither a compromised business organization nor a compromised audit
organization can invoke a state-changing function. Each such function
accepts only a security-organization identity that carries the
provisioning role, and one organization’s endorsement, on its own,
cannot meet the majority policy peers check before they commit a
transaction [18]. An agent’s certificate key trips the
same gate: the key belongs to the security organization, yet its
certificate carries no provisioning role. That leaves the provisioning
identity itself — held by an insider, or stolen — and here the
chaincode’s rules are what does the work. So long as a majority of
organizations run the approved chaincode, that identity cannot commit
an edge that widens its parent’s scope or raises its ceiling, remove
a revocation record, or undo an agent revocation; and the chaincode
itself changes only with a majority. Each committed write stays in
every organization’s copy of the ledger, paired with the certificate
that submitted it, so nothing is recorded in a place where a single
organization alone would hold it. A grant recorded on the ledger
authorizes no action outside the token’s scope, which Keycloak issues.
Table 4 lists the writes the rules do not refuse.

#### Reads.

Endorsement protects writes and the replicated history, not reads.
Check 4’s queries run on one peer without endorsement
(Section 2.1), and the gateway trusts that peer’s answers as
it trusts the security organization. The gateway pins its queries to the
security organization, so when none of that organization’s peers can
evaluate them, check 4 refuses the call rather than accept an answer from
a peer of the business or audit organization.

### 6 Implementation

#### Components.

The gateway, the identity service, and the provisioning tool are written
in Go 1.26.4. The three chaincodes are also written in Go, and the peers
build them in Fabric’s chaincode image. The gateway embeds
OPA 1.17.1 as a library, calls Keycloak 26.6.3 for introspection, and
reaches the ledger through the Fabric Gateway client library. The
provisioning tool configures Keycloak through its administration API.

#### Ledger.

The Fabric 2.5.16 network has three peer organizations (security,
business, and audit) and an orderer organization running a single Raft
orderer. The channel’s endorsement and chaincode lifecycle policies both
require a majority of the peer organizations. The orderer cuts a block
after 2 s or after ten transactions, whichever comes first. Certificates
are issued by Fabric CA 1.5.21, with one certificate authority per
organization.

#### Gateway configuration.

Table 5 lists the settings that shape the gateway’s
decisions. Most are environment variables; the delegation-depth
ceiling, the body limit, and the ledger query timeout are fixed in
code, and the jti retention tracks DPOP_MAX_AGE.
At startup the gateway refuses to run if its signing key will not
load, or if the trust anchor names anything other than the two
supported backends — a misconfiguration therefore cannot quietly
disable signing or the ledger check. Lacking its own TLS certificate
and key, the gateway falls back to plain HTTP, at which point check 1
refuses every call.

Table 5: Gateway settings that affect authorization decisions, with their
defaults. Settings marked as fixed are constants in the code.

| Setting (default) |
| Effect |
| HLF_CACHE_TTL (25 s) |
| lifetime of a cached check-4 answer; zero disables caching |
| DPOP_MAX_AGE (60 s) |
| allowed distance of a proof’s issue time from the gateway clock |
| jti retention (twice the maximum proof age) |
| how long proof identifiers are remembered: the span over which a proof is accepted |
| depth ceiling (3, fixed) |
| deepest delegation chain accepted |
| body limit (1 MiB, fixed) |
| largest request body accepted |
| query timeout (8 s, fixed) |
| shared by the three check-4 queries |
| FABRIC_CA_ROOT_CERT |
| root that client certificates must chain to at check 1 |
| PEER_ENDPOINT |
| peer whose Fabric Gateway service answers check 4 |
| OPA_BUNDLE_PATH |
| Rego policy loaded at startup |
| TOOL_ROUTES_PATH (unset) |
| optional route per action |
| TRUST_ANCHOR (fabric) |
| ledger backend, or polled for a single service |
| poll interval and staleness (5 s, 30 s) |
| refresh period and age limit of the polled backend |

#### Client SDKs.

The Python and TypeScript SDKs wrap mutual TLS, the client credentials
grant, and DPoP. Constructing an agent pulls its certificate, key,
client credentials, and endpoints from the environment file written at
provisioning; each tool call then becomes a POST to the
tool’s name:

Each SDK generates a P-256 DPoP key for the agent, separate from its
certificate key, and refreshes the access token shortly before it expires,
at 295 s for Keycloak’s 300 s tokens. Every request carries a fresh proof
with a new jti and its own htm, htu, and
ath. When a call is refused with 401, the SDK obtains a new token
and retries once. The TypeScript package has no runtime dependencies.

#### Policy.

The Rego policy is 214 lines, 76 of them neither blank nor comments;
Appendix B lists it. Parameter bounds and the delegator
allowlist are deployment settings within the policy. A bounded parameter
must be present, so bounding an optional parameter means making it
required in the tool’s schema. The deployment evaluated in
Section 8 bounds the tailLines parameter of
k8s.get_pod_logs to between 1 and 2,000 and leaves the
allowlist empty.

#### Pluggable trust anchor.

Check 4 is written against an interface with two implementations. The
ledger backend is the one described in Section 4.2. The polled
backend follows the polling design of a certificate-bound execution
broker [16], in which a background worker polls a single
revocation service every 5 s. Where that broker polls a global revocation
epoch and caches it for 5 s, AIF’s worker fetches a
snapshot of every agent’s status, chain depth and expiry, effective scope,
and role, and check 4 answers from that snapshot without a network call.
The backend fails closed: it refuses every call if the snapshot was never
loaded or is more than 30 s old, and it refuses an agent that is unknown,
not active, or has an empty scope. One configuration value selects the
backend; the other gates, the policy input, and the decision records
are identical under either.

#### Metrics.

The gateway exports Prometheus histograms of each check’s duration and of
the whole pipeline’s duration by outcome, a counter of requests by outcome
and refusing check, and a counter of trust-anchor lookups by cache result.
Histogram buckets start at 0.1 ms and grow by factors of two to two and a
half, so that checks taking a fraction of a millisecond do not share one
bucket. Section 8 reads these metrics.

#### Interfaces.

Figure 7 shows where other software connects. Agent
code calls tools through the Python or TypeScript SDK, whose client
performs mutual TLS, obtains and refreshes the DPoP-bound token, and signs
a proof for every call; the aif connect command instead starts a
local proxy for any HTTP client, or registers a bridge through which an
MCP host application calls tools under one agent’s identity. A tool
server serves each tool at its own path and reads the trust headers, and
an existing MCP server can sit behind the gateway through an adapter that
re-issues each call as an MCP tool call over stdio. Operators and
pipelines provision, delegate, and revoke through the identity service
over mutual TLS, which accepts only client certificates on its allowlists, or through the aif command from agent
manifests. The gateway serves Prometheus metrics and a health check on a
loopback port, its signed decision records can be verified offline with
its certificate, and registrations, chains, and revocations can be queried
on a peer of any of the three organizations.

Figure 7: Where other software connects to AIF.

#### Size.

AIF’s own code on the request path is 3,407 lines of Go and 76 lines of
Rego. The gateway accounts for 2,588 lines, of which the checks, the decision records, and the orchestration that sequences them are 1,855, and the three chaincodes for 819. The identity service adds 1,491 lines
outside the request path.

### 7 Deployment in a 5G Network Management System

#### 7.1 The deployment and its agents

UNMS, developed by coRAN LABS, is a network management system that
operates an O-RAN SMO stack
(Section 2.1): rApps across their lifecycle, and the
Kubernetes workloads, A1 policies, and data jobs around them. Its agents
run a ReAct loop [1] in which a language model picks each
tool call from the results of earlier ones. In the measured build they
share a catalogue of 75 tools, labelled as 54 reads, 11 that build or
change state, and 10 that are destructive. Nine of the build and
destructive tools are rApp lifecycle steps, which run only inside
operator-approved deployment runs and refuse direct calls.

Table 6: Agents’ ledger grants in the measured build, by the catalogue’s
labels. Each agent holds one root edge with a ceiling of one.

| Agent |
| Tools (read/build/destroy) |
| Edge lifetime |
| anomaly |
| 10 (9/1/0) |
| 720 h |
| health-diag |
| 19 (16/1/2) |
| 168 h |
| policy-enforcer |
| 11 (9/1/1) |
| 168 h |
| rapp-deploy |
| 31 (19/6/6) |
| 168 h |
| reporting |
| 11 (9/2/0) |
| 720 h |
| sla-manager |
| 11 (10/1/0) |
| 720 h |
| svc-data |
| 15 (12/2/1) |
| 168 h |
Seven agents hold grants that follow their roles
(Table 6). All of them mostly read, only four can run a
destructive tool at all, and rapp-deploy, the agent used in
Section 8, holds 31 tools, the nine lifecycle tools among
them. The application also offers rapp-deploy one tool that asks
an operator to attach a package; its runtime handles that tool itself, so
the tool never reaches the gateway.

AIF sits beneath the application’s own governance. Autonomy levels range
from an advisory default that refuses every mutating tool, through levels
that only plan or ask an operator before each change, to a conditional
level that applies reversible changes and asks before destructive ones; a
fully autonomous level is disabled by default. A kill switch halts mutating calls, running agents, and new deployment
runs. These controls leave three things to AIF: it gives each agent a
key-bound identity, records that agent’s grants and revocations outside the
application, and signs every decision.

#### 7.2 Integration

Figure 8: AIF in UNMS; dashed boxes bypass AIF.

UNMS’s agents call tools through a single dispatch function,
whether a call comes from an agent run, the application’s API, or an
operator’s approval of one call (Figure 8). The function
applies the kill switch and the autonomy level to calls that change state.
The integration added one branch after that gate: with AIF enabled, the
call goes through the AIF SDK to the gateway in place of the function’s
own grant check, so a call runs only if the agent’s ledger grant allows
it. Agent runs are also limited to the application’s grant table, and the
agents run inside the application’s process, which holds each agent’s
credentials and chooses the identity for each call.

The gateway forwards to a second HTTPS listener in the application, which
accepts only the gateway’s certificate, checks the trust headers, validates
each tool’s required inputs from the request body, and runs the tool; it
holds no grant logic. The integration added a client module of 132 lines
and a listener of 177 lines (Appendix A), left the tool
implementations unchanged, and provisioned the agents from manifests
generated from the application’s grant table. Deployment runs, which an
operator approves as a whole, and the application’s own management pages
stay outside AIF.

#### Grants live on the ledger.

During integration, tools added to the application’s grant table were
refused with 403 until the agents were provisioned again, because neither
an agent’s ledger grant nor its token’s scope named them. A grant added
only in the application does not widen an agent’s authority, and changing
a grant means provisioning the agent again, which revokes its identifier
and issues a new one.

#### 7.3 AIF in operation

(a) Application view, tool outputs expanded, answer cropped.

(b) Gateway log lines for the two calls.

Figure 9: Two allowed calls from the reporting agent.

(a) Application view, tool outputs expanded.

(b) Gateway log lines for both calls.

Figure 10: A refused call from the reporting agent.

Figures 9 and 10 show two executions of the reporting agent (Table 6) against a subsequent UNMS build, conducted after the quantification, by which time the catalogue and grants had expanded. Both
runs carry the same agent identifier and the same token scope.

In Figure 9 an operator asked the agent for the
system’s current status, and the agent made two read calls. Each reply
came back with the agent identifier and the subject that the gateway
had written into its headers; because the token was issued to a
service account, the subject is the account’s identifier rather than a
person’s. The gateway logged two lines per call: first a signed allow
record with that subject (Section 4.4), then the
pipeline’s allow entry, which adds the token’s scope and the
delegation depth that check 4 returned. That allow entry shows an
empty human_sub: it copies only the token’s
human_sub claim, and a service-account token carries none.

Figure 10 shows the operator asking the same agent to
restart a workload. The agent first made a read call, which the
gateway allowed and recorded. It then attempted to call a destructive
tool outside its scope. The gateway rejected this second call at
check 5 with a 403 response, before it reached the tool endpoint. The
gateway also wrote a signed deny record with
failed_check set to opa. The
human_sub field is empty because this build logged only the
token’s claim for such denials; the current gateway records the
subject. Thus, a single run produces both an allow record and a deny
record. Throughout the run, the agent operated at the conditional
autonomy level. In the measured build, this call would not have
reached AIF: the agent’s grant in the application names no destructive
tool, and at this level, using one requires operator approval
(Sections 7.1 and 7.2). The build shown
here instead sent the call to the gateway, which rejected it.

#### 7.4 Lessons from composing mutual TLS, OAuth, and a ledger

#### Delete trust headers before writing them.

The gateway reports what it verified through HTTP headers. A proxy that
sets those headers without first deleting the client’s copies can forward
both, and intermediaries do not all resolve duplicates the same way. AIF
deletes each header, then writes it.

#### Give each use of an identity its own credential.

One Fabric identity on the gateway reads the ledger, signs decision
records, and authenticates to the tool endpoint, whose server
certificate came from a different authority. Until each side trusted
the other’s root, the handshake failed closed with an unknown-authority
error that named the symptom rather than the cause. Splitting the
credentials into a read-only ledger identity, a transport certificate,
and a signing key lets each connection name its own root, and keeps
any one key from doing everything.

#### Wait for the commit, not the endorsement.

Fabric applies the endorsement policy at commit time, not when a
transaction is first endorsed [18]. So a client that
stops at the endorsement response can declare success for a write that
the commit stage later rejects, and a control plane that trusts that
signal would announce revocations that never took hold. For this
reason AIF’s identity service waits on the commit status of every
transaction.

#### Give every chaincode write its own gate.

Because the Rego policy denies by default, a missing rule simply
refuses. Chaincode works the other way around: each write function has
to carry its own access check, and any function that lacks one will
accept a call from any organization.

#### Delegation lifetimes are an operating parameter.

Delegation edges expire. One agent we provisioned during integration
with a 24-hour lifetime started failing at check 4 exactly a day
later, and the error pointed at the chain rather than at the clock.
The seven deployed manifests use lifetimes of 168 or 720 hours.

### 8 Evaluation

We evaluated AIF against the UNMS deployment of Section 7
and put six questions to it. Does the gateway enforce the policy it is
given (§8.2)? What does a mediated call cost, and which
check dominates (§8.3)? When no answer is cached, what does
reading the ledger cost (§8.4)? How fast does a
revocation take effect (§8.5)? What does mediation add over
calling the tool directly (§8.6)? And under concurrent
clients, how does the gateway behave (§8.8)? These
questions concern the enforcement point; how often injected instructions
become tool calls is the subject of agent
benchmarks [4, 5].

#### 8.1 Setup and method

#### Testbed.

One server with 24 vCPUs and 53 GB of memory ran every component. The
three peer organizations, the orderer, Fabric CA, Keycloak, the identity
service, and the gateway ran in containers without CPU limits or pinning,
and the application with its tool endpoint ran on the host. The load
generator shared the same processors. Versions are those of
Section 6, but the measured build predates changes listed in
Appendix A: the live suites and the latency runs used a
gateway without the ath check, the binding of the token to the
certificate’s agent, strict action names, removal of the delegation header, fail-closed signing, and the later changes listed there, on a ledger whose RecordDelegation did not yet check the caller’s organization and whose writes did not check the caller’s role. The unit tests of
Section 8.2 run against the current build.

#### Workload.

Unless stated otherwise, the measured call is deploy.list_runs
made by the rapp-deploy agent. It is an allowed read that passes
every check and reaches the tool endpoint, which answers it from memory
without further I/O, so the measurement isolates the enforcement path. The
harness sends it through the Python SDK with the agent’s provisioned
credentials and no language model in the loop; the model sets only how
often an agent calls, which Section 8.3 relates to the share of
lookups that reach the ledger. The agent holds a root edge, so its chain
has one hop.

#### Method.

Latency runs discard 100 warm-up requests and then send requests back to
back from one client. End-to-end latency is timed at the client for every
request. Per-check latency comes from the gateway’s histograms
(Section 6), using the difference between scrapes taken just
before and just after a run, and the cache hit counts come from the same
difference. Prometheus estimates a quantile by interpolating linearly
inside the bucket that contains it [37], which is precise only
to that bucket’s bounds, so Table 7 reports the bucket
that contains each quantile. The latency and revocation result files
record the cache lifetime read back from the running gateway. We compare
two configurations: cached, with the default 25 s lifetime, and
uncached, with a lifetime of zero, which sends every lookup to the
ledger.

#### 8.2 Correctness

#### Live suites.

Two suites ran against the live deployment, and all 31 of their assertions
passed. The gateway suite (22 assertions) used two provisioned
agents, rapp-deploy and reporting, and a test identity
without grants. It confirmed that:

• 
allowed calls by both agents reached the tool endpoint;

• 
rapp-deploy was refused with 403 on a destructive tool,
another agent’s A1 policy tool, a tool that reporting holds,
and an unknown action, which drew the gateway’s 403 rather than the tool
endpoint’s 404;

• 
reporting was refused a destructive tool outside its grant,
and both calls by the identity without grants were refused;

• 
the tailLines bound admitted its floor and ceiling and
refused a value above the ceiling, a string, and an absent value;

• 
two calls missing a required input passed the gateway and were
rejected by the tool endpoint with 400, so authorization and input
validation stay separate;

• 
the gateway log held signed records of allows and denies, and
denies named the refusing check.

The boundary suite (9 assertions) called the tool endpoint directly,
bypassing the gateway. Plain HTTP with forged trust headers, TLS without a
client certificate, a valid agent certificate with the wrong Common Name,
and plain HTTP on the host’s other interfaces were all refused, and so were
requests without trust headers or with a false verification flag. The
gateway’s own certificate was accepted.

#### Delegation on the live ledger.

We built a two-hop chain on the running network, from an owner to a test
agent A and from A to a test agent B. Before any revocation the chaincode
resolved B’s chain as valid at depth two. After edge 1, from the owner to
A, was revoked, B’s chain resolved as invalid while B’s registry record
still read active, so the revocation reached B without a write to B.

#### Unit tests.

The gateway’s 68 unit tests exercise refusals of the pipeline with the
other checks mocked, among them a missing certificate, an invalid proof, a
token bound to another certificate, a multi-segment path, and a revoked
agent. They also cover the binding of a DPoP proof to its token with real
proofs, the jti replay cache, header replacement, tamper and
wrong-key detection on decision records, the refusal of an allow whose record cannot be signed, refusals of a second DPoP header and of a query string, and trust headers that survive a Connection header naming them. The chaincodes’ 52 tests cover derived depth,
rejected scope escalation, the inherited ceiling, the organization check on every write function except RevocationMgr’s RevokeDelegation, the provisioning role on all six, transitive
revocation, and expiry that follows the earliest ancestor. The identity
service’s 38 tests, one of them an integration test, cover provisioning,
the encrypted wallet, and the control plane’s certificate and role checks.

Table 7: Latency with the ledger cache on (25 s lifetime, 1,000
requests) and off (500 requests), in milliseconds. Gateway rows give the
histogram bucket that contains each quantile; row 1 excludes the TLS
handshake, and “all gates” spans the checks and the gates between them
in the measured build. The last row is timed at the client.

| cache on |
| cache off |
| In the gateway |
| p50 |
| p95 |
| p50 |
| p95 |
| 1 client certificate |
| 0.1–0.25 |
| 0.25–0.5 |
| 0.1–0.25 |
| 0.25–0.5 |
| 2 DPoP proof |
| 0.25–0.5 |
| 0.5–1 |
| 0.25–0.5 |
| 0.5–1 |
| 3 token introspection |
| 2.5–5 |
| 2.5–5 |
| 2.5–5 |
| 2.5–5 |
| 4 ledger lookup |
| under 0.1 |
| under 0.1 |
| 10–25 |
| 10–25 |
| 5 policy |
| 0.25–0.5 |
| 0.5–1 |
| 0.25–0.5 |
| 0.5–1 |
| all gates |
| 2.5–5 |
| 2.5–5 |
| 10–25 |
| 10–25 |
| end to end, at the client |
| 8.03 |
| 10.40 |
| 20.77 |
| 24.40 |

#### 8.3 Cost of a mediated call

Over 1,000 requests with the cache on, the client observed 8.03 ms at the
median and 10.40 ms at the 95th percentile, with no errors, at 121.7
requests per second. Six further runs of the same call, in
Sections 8.6 and 8.8, had medians of 7.06 to
7.85 ms. Inside the gateway, the median request spent 2.5 to 5 ms in the
gates (Table 7). Token introspection, a round trip to
Keycloak on every request, was the slowest check: 59 % of introspections
took longer than 2.5 ms, while every other check exceeded 1 ms in fewer
than 2 % of requests. The ledger lookup was the fastest. Of the 1,000
lookups, 999 were cache hits, and every hit took under 0.1 ms. Beyond the
gates, a mediated call includes the client SDK, two TLS connections, and
the tool itself.

Back-to-back calls keep an agent’s entry in the cache: the 1,000 calls
took about 8 s, a third of one lifetime. An agent that calls less often
reads the ledger more often. An entry filled by one call serves every later
call that arrives within the lifetime LL, so an agent whose calls are
spaced ss apart reads the ledger on one call in ⌊L/s⌋+1 L/s+1,
which is every call once ss exceeds LL.

#### 8.4 Cost of reading the ledger

With the cache lifetime set to zero, all 500 lookups of a single run went
to the ledger, and 491 of them took 10 to 25 ms, which made the lookup the
slowest check. Each lookup issues three chaincode queries in sequence on
the security organization’s peer. A query runs on one peer, so this cost
does not grow with the number of organizations; writes, and with them the
revocation bound, involve the consortium. End-to-end latency rose to a
median of 20.77 ms, 12.7 to 13.7 ms above the medians of the seven cached
runs, and sequential throughput fell from 121.7 to 47.5 requests per
second. A cached answer, under 0.1 ms, is more than two orders of
magnitude cheaper than the median ledger read, above 10 ms. The medians of
checks 1, 2, and 5 stayed in the same buckets, while introspection slowed:
41 % of introspections took at most 2.5 ms with the cache on and 2 %
with it off, consistent with the chaincode queries competing for the
shared processors.

Figure 11: Revocation delay: measured (top, bottom) and bound (middle); red marks the first refusal.

#### 8.5 Revocation

#### Procedure.

Each trial makes one successful call, which fills the agent’s cache entry,
then starts a clock and asks the identity service to revoke the agent. The
identity service returns after both transactions of the revocation have
committed: the RevocationMgr record, then the registry status. The harness
then calls the gateway, pausing 50 ms after each allowed call, until a
call is refused. Every trial uses a freshly provisioned agent, and each
configuration ran five trials.

#### Results.

With the default cache lifetime, the first refusal came 25.021 to
25.076 s after the revocation was submitted, with a median of 25.049 s.
With the cache off, the revocation call returned and a call was refused
4.086 to 4.116 s after submission, with a median of 4.099 s. That time
includes both commits, consistent with two blocks cut at the orderer’s
2 s batch timeout. Every refusal was a 401, which only checks 1 to 4
return. The agent’s certificate was still valid, the SDK had retried with a
new token and proof, and revocation does not involve Keycloak, which
leaves check 4 as the refusing check.

#### The bound.

In the cached trials, the entry filled just before submission was
served until it expired, after which the next call was refused
(Figure 11). An agent that keeps calling can instead
refill its entry just before the revocation commits, and that entry is
then served for a further lifetime. The bound of
Section 4.3 covers this case: the time to commit, plus the
cache lifetime, plus the duration of the refilling lookup, which is
about 29 s on this testbed, where lookups took under 25 ms and the
8 s query timeout caps any lookup. Lowering the lifetime shortens the
bound, at the cost of sending a larger share of lookups to the ledger
(Section 8.3).

Table 8: The same call made directly to the tool endpoint and through the
gateway, in five runs of 500 requests each, in milliseconds. Each row gives
the minimum, median, and maximum of one statistic across the runs, so rows
do not subtract.

| Statistic |
| min |
| median |
| max |
| direct call, p50 |
| 1.78 |
| 1.85 |
| 1.98 |
| through the gateway, p50 |
| 7.06 |
| 7.55 |
| 7.85 |
| difference of the two, per run |
| 5.21 |
| 5.68 |
| 6.05 |

#### 8.6 Overhead against a direct call

To see what mediation alone costs, we issued the same call two ways,
directly to the tool endpoint and through the gateway, over five runs
of 500 requests each. Each run ran the mediated calls first and the
direct calls second. For the direct path we used a plain HTTP client
carrying the gateway’s own client certificate and trust headers, which
is the only way the tool endpoint will accept a call; the mediated
path went through the SDK. Over the five runs, the median mediated call latency was 5.21 to 6.05 ms higher than that of the median direct call (Table 8). Sandwiched between the two are SDK signing of the proof, the second TLS connection, additional hops between the containers and the host,
and the gate themselves, whose median consistently falls the 2.5 to 5 ms range. The direct call takes just 1.8 ms; therefore the ratio between the two medians, 3.8 to 4.4, tells us more about how fast the particular tool is rather than about the cost of mediation. Both the ratio and the difference are affected by host and topology, thus the fairest comparison between different deployments adds the latency measured separately on each deployment.

Table 9: The two trust-anchor backends under one harness, interleaved on a
single host, in milliseconds. The cache-on lookup is host-independent; the
other rows were taken on a different, less-contended host than
Tables 7 and 8 and are read against each
other, not against those tables.

| median |
| ledger |
| polled |
| check 4, cache on |
| 0.050 |
| 0.050 |
| check 4, cache off |
| 7.567 |
| 0.050 |
| end to end, cache off |
| 12.925 |
| 4.140 |
| overhead over a direct call, cached |
| 2.859 |
| 2.984 |

#### 8.7 Trust-anchor backend

Check 4 runs against either backend of Section 6 with nothing else
changed, so a second set of runs compared them under one harness, interleaved
so that slow warm-up drift cancels in the paired differences
(Table 9). These runs used a different, less-contended host and a
later build than the tables above, so we read the backends against each other;
the one figure that carries over is the cached lookup, which does not depend on
the host. The gateway suite returned the same result under both backends, the
same 18 assertions passing and the same 4 failing on calls to services this host
does not run, so any gap in timing is the backend and not a different decision.

With the cache on, the two are hard to tell apart. Across 14 interleaved pairs
the paired end-to-end difference had a median of 0.015 ms, the polled backend
slower in eight of them, and check 4 sat at 0.050 ms in every pair, the
in-memory cost of the cached ledger lookup in Table 7. The overhead over a direct call
was 2.859 ms for the ledger and 2.984 ms for the polled backend. A cached call
reaches neither backend, so there is nothing to separate.

They part once the cache is off. The ledger then issues its three queries on
every call, and check 4’s median rose to 7.567 ms; over four interleaved pairs
the ledger’s end-to-end median was 8.65 ms above the polled backend’s, the same
direction every time. The polled backend held check 4 at 0.050 ms and the call
at 4.140 ms against the ledger’s 12.925 ms, because it answers from the
snapshot its worker refreshes and makes no per-request query: with the cache off
it still served every lookup from memory where the ledger served none. This is
the trade of Section 3, a single service holding the state a
consortium otherwise shares.

Revocation separates the backends less than the delays suggest. The ledger
refused a revoked agent 25.058 s after the identity service submitted the
revocation, in line with the cached bound of Section 8.5. A polled
gateway refused 4.974 s after the same revocation, but only once the harness
bridged the ledger to the revocation service the worker reads; that bridge is
not in the shipped stack, so as it ships the polled baseline has no path
from a revocation to the snapshot at all. When a bridge is present, the delay is broken down into approximately 2.1 s for the ledger commit, a few milliseconds to mirror it, and the wait for the next poll. This means that neither delay is intrinsic to the backend; both depend on the commit and the operator’s selected refresh interval. Building that bridge and re-running every table on one host are the measurements Section 10.1 still calls for.

Figure 12: Throughput (top) and client latency (bottom) under concurrent
clients.

#### 8.8 Concurrent clients

One single-process client walked concurrency up from 1 to 16; each of its
threads shared a single agent and sent 300 requests at every level,
following 30 warm-up requests. Throughput doubled from one client to two and peaked at
407.0 requests per second at four, then held at 390 to 404 while median
latency grew from 7.5 to 36.5 ms and the 95th percentile from 10.3 to
61.6 ms (Figure 12). No request failed, and each level
lasted 0.7 to 2.3 s. For the 24-client point, six client processes with
four threads each, every process with its own SDK client and one warm-up
request, completed 1,500 requests in 2.1 s at 705.6 requests per
second, again without errors, with a median of 28.3 ms. That time includes
starting the processes, so the rate is a lower bound, and it is 1.73 times
the single-process peak. So the single-process client was itself one ceiling
on the sweep, and the tool endpoint, sharing its event loop with the application, may be a second.

### 9 Related Work

Table 10: AIF and related enforcement systems, as each paper describes
itself. “None described” means the paper does not describe that
mechanism.

| AIF |
| Execution broker [16] |
| Per-call gate [8] |
| Enterprise MCP gateway [17] |
| xApp authorization [38] |
| Protects |
| Agent tool calls |
| Infrastructure changes made by agents |
| Tool calls emitted by a model |
| Access to internal MCP servers |
| xApp access to RIC services |
| Enforcement point |
| Reverse proxy |
| Execution broker holding the change credentials |
| Policy decision and enforcement points; SDK middleware in its evaluation |
| Aggregating gateway |
| OAuth 2.0 server with client-side components |
| Presented per call |
| Client certificate, DPoP proof, bound token |
| Admission certificate |
| Principal and session context |
| SSO or gateway-issued tokens, session handles, exchanged tokens |
| Access token |
| Arguments checked |
| Numeric bounds per action; one parameter bounded in the deployment |
| Exact parameters of a certified contract |
| Argument values |
| Left to downstream systems |
| None described |
| Revocation |
| Ledger record behind a 25 s cache; bound about 29 s on the testbed |
| Revocation epoch, polled every 5 s |
| None described |
| Central revocation at the gateway |
| None described |
| Decision records |
| Signed, logged |
| Signed, appended to a decision ledger |
| Audit trace of denials |
| Unified gateway log |
| None described |
| Authorization state |
| Ledger written by the security organization, endorsed by 2 of 3, read from its peer; bounds in the gateway’s policy; token scope in Keycloak |
| Admission boundary and revocation epoch service |
| Policy decision point |
| Enterprise identity provider |
| Permissions database |

#### Enforcement points for agent actions.

Table 10 compares AIF with the systems closest to it. A
certificate-bound execution broker lets agents change cloud infrastructure
only through a broker that verifies an admission certificate, matches the
requested mutation against a certified contract, checks a revocation
epoch, and mints short-lived scoped credentials; it records signed
decision and outcome records [16]. The broker polls a revocation
epoch service every 5 s and caches the epoch for 5 s, and it reports a
maximum revocation delay of 5.2 s. That window is shorter than AIF’s
default bound; in AIF the same trade between freshness and per-request
cost is set by the cache lifetime, and AIF’s polled backend
(Section 6) borrows that polling design. Another work audits
three agent frameworks, finds that none authorizes the argument values of
each model-emitted call by default, and adds a five-stage fail-closed gate
that does [8]. An
enterprise MCP gateway unifies heterogeneous authentication for dozens of
internal tool servers behind one layer, delegates through token exchange,
and leaves fine-grained authorization to the servers
behind it [17]. Outside agent systems, a common gateway
pattern combines mutual TLS, token validation, and an external
authorization call to OPA at a proxy such as Envoy [39]; AIF’s
checks 1, 3, and 5 follow that pattern. AIF shares the mandatory
checkpoint with all of these. It differs in keeping identity, delegation,
and revocation records on a ledger whose rules a majority of organizations
endorse, in binding the token’s client to the role the ledger records for the certificate’s agent, and in measuring
what reading that ledger costs.

#### Defenses inside the agent.

Defenses that run with the agent separate the control flow of a trusted
query from untrusted data and enforce capability policies when tools are
called [40], restrict the tool calls an agent may make with
privilege-control policies [41], enforce user-written rules
on agent actions at runtime [42], or isolate the execution
of applications within an LLM-based system [43].
These mechanisms shape what an agent attempts and run alongside it. AIF
decides, outside the agent and its host, whether an authenticated agent’s
call is allowed, and the two compose.

#### Authorization in O-RAN.

The O-RAN framework of Table 10 secures third-party xApps
with an OAuth 2.0 server that issues access tokens, a permissions
database, and service discovery, benchmarked on Kubernetes [38]. The O-RAN ALLIANCE’s security
work group requires mutual TLS on O-RAN interfaces, R1 among them, and
OAuth 2.0 authorization on the A1, O1, O2, and E2
interfaces [44]. AIF addresses a different caller, the
language-model agent that operates an SMO, and adds sender-constrained
tokens, parameter-level policy, and authorization records kept under
multi-organization endorsement.

Figure 13: AIMS layers [15] and the AIF components that fill them.

#### The AIMS reference model.

The AI Identity Management System (AIMS) draft of the IETF WIMSE working
group describes how existing standards, among them WIMSE, SPIFFE, and
OAuth 2.0, can identify, authenticate, and authorize agents without new
protocols [15]. It arranges the functions an agent identity
system needs as layers: identifier, credentials, provisioning,
authentication, authorization, and monitoring with remediation, with
policy and compliance spanning all of them. AIF is aligned with this
reference model, and Figure 13 pairs each layer with its
counterpart. The agent’s identifier comes from its certificate and is
recorded on the ledger. The certificate and a DPoP-bound token are its
credentials, which the provisioning tool and the identity service issue.
Mutual TLS and DPoP authenticate every call. The agent is the token’s
client, introspection reports whether the token is active, and the ledger
and the policy decide the call. Signed decision records and revocations
on the ledger serve monitoring and remediation, and the policy is kept as
code. For application-layer authentication, the draft refers to WIMSE proof tokens and HTTP message signatures [15, §9.2]; AIF relies on DPoP, one of the two methods for sender-constraining a token under the OAuth security best current practice [34], which is also adopted by the draft [15, §10.4.4]. The gateway removes the agent’s token
before forwarding, so a tool cannot pass it on, which the draft calls an
anti-pattern [15, §10.8]. The draft does not prescribe where
authorization state is kept. AIF keeps identity, delegation, and
revocation records on a ledger under multi-organization endorsement,
derives delegation depth and effective scope there, bounds parameters in
policy, and binds the token’s client to the role the ledger records for
the certificate’s agent.
The gaps between AIF and the draft’s recommendations are set out in
Section 10.1.

#### Identity standards and authorization services.

Under MCP’s authorization profile, the tool server is an OAuth resource
server [6]. The WIMSE
architecture describes workload identity across systems [45],
SPIFFE specifies workload identity documents and an API that issues
them [46], token exchange lets one party act on behalf of
another [47], and resource indicators name the service a token
is meant for [48]. With rich authorization requests, a client asks
for structured authorization details in place of scope
strings [49]. GNAP goes further, binding access tokens to the
client’s key by default and expressing access rights as structured
objects [50]. AIF keeps the scope a string in the token and bounds
configured numeric parameters at the gateway. A globally consistent store of relationships
answers authorization checks for many services [51]. AIF draws
on these standards but asks a narrower question, of a ledger that several
organizations maintain.

#### Revocation and transparency.

In the web PKI, checking freshness on every use has always been expensive.
Clients often skip the revocation check altogether [52];
one alternative pushes compact revocation filters to the client
instead [53]. The OpenID Continuous Access Evaluation Profile
takes another route, letting a transmitter stream updates that receivers use
to attenuate access to users, devices, sessions, and
applications [54]. AIF turns this trade between freshness and per-use
cost into one knob, its cache lifetime, and measures both ends. Certificate
Transparency logs every certificate in an append-only log, so misissuance
can be caught after the fact [55]. Fabric chaincode has been applied to attribute-based access control for IoT devices [56], while blockchain technology has been adopted to manage skillset metadata and collaboration chains in agentic networks [57]. AIF places
its ledger on the request path of every tool call and reports the
per-request cost.

#### Delegation and capabilities.

Authoritative capability systems carry unforgeable references that can be passed and narrowed [58]; the confused deputy problem [59], which shows how components should act based on the authority of the principal for which they operate. SPKI certificates [60] and trust management [61] express delegation as signed statements.
Appending caveats weakened a bearer credential [62], whereas an agent identity
protocol carries identity and delegation in append-only token chains [63]. The recent drafts on agent delegation include a binding between each token and the token it is derived from, which consists of the hash of the signed parent content [64, 65, 66]. In these designs the chain travels with the credential. AIF stores each edge on
the ledger instead, names the parent agent rather than the parent’s
edge, and re-checks the chain on every verification.

#### Reference monitors and policy languages.

AIF’s gateway is a reference monitor [32]. Its policy
is a safety property, enforced by watching every
request [67], and written in Rego for OPA [27].
Cedar, built for analysis and verification, is one
alternative [68]; which engine evaluates check 5 is
immaterial to the rest of AIF.

### 10 Discussion and Limitations

#### Choosing freshness.

The cache lifetime, with the commit
time, bounds the revocation delay; with the rate
of an agent’s calls, it also determines the fraction of its calls
that read the ledger, and each such call costs about 13 ms more at the median on our testbed. The cache lifetime should be
set to zero and a revocation to the next call after its commitment; the key issue, thus, becomes how
the per-call overhead compares to other costs of an agent’s
step. Since the gateway calculates the action prior to check 4,
freshness might even vary depending on the action, since rarely
called build and destroy methods always read the ledger, whereas
reads keep their default lifetime. Invalidating entries
from chaincode events would make the delay close to the commit time
with no read on every call. In case of an
incident, the application kill switch can stop mutating calls in
its tracks; a ledger revocation makes the withdrawal durable and
visible to every organization.

#### Where the time goes.

With the cache active, the largest cost among the checks is the token introspection check. Validating the token locally with the keys published by the issuer [21] would drop that round trip, but at a price: the gateway would no longer see token revocations made at Keycloak, though revocations recorded on the ledger would still reach check 4.

#### Binding tokens to certificates.

Pinning each token to the agent’s Fabric certificate and doing away
with the separate DPoP key using certificate-bound access tokens
 [11] is possible. The trade-off is that the authorization
server must terminate mutual TLS using certificates issued by the
Fabric authority. DPoP removes this constraint by keeping the token
request independent of that authority. In addition, the binding
after check 4 ensures that the token’s client identifier matches
the role the ledger records for the agent associated with the
certificate.

#### Scaling out.

The same agents can be served by several gateway instances, and the
revocation bound holds for each one (Section 4.3). What does
not come for free is replay detection across instances: it needs a
jti store shared by all of them, or routing that keeps each agent
on a single instance.

#### Adopting AIF elsewhere.

The gateway holds nothing specific to that deployment. A tool server must expose each
tool at its own path, take the tool’s arguments from the top-level members
of a JSON body, and accept only the gateway’s certificate, verified against
the Fabric certificate authority with the gateway’s Common Name pinned;
every routed server receives the same client certificate. An MCP server
over Streamable HTTP instead receives every call at one endpoint as a
JSON-RPC message [2]. The protocol mirrors the tool name
into an Mcp-Name header for intermediaries, but AIF derives the
action from the path, so such a server needs an adapter onto that shape; the SDK’s adapter
already does this for MCP servers that run over stdio
(Figure 7).
Agents are described by manifests like those of Section 7.1,
from which the provisioning tool creates their identities, ledger grants,
and Keycloak clients. Agent code changes only where it sends a tool call,
which the SDK replaces with one call.

#### 10.1 Limitations

#### Scope of the evaluation.

AIF was evaluated in one deployment, with one gateway, one Keycloak
server, one peer per organization, and one orderer, and deployments in
which several tenants share one gateway were not studied. The deployed
agents hold root edges only, so delegation below the root was exercised
with test agents, and no experiment narrowed a grant. Actions that the
application runs without a tool call, such as operator-approved deployment
runs, stay outside AIF (Section 7.2).

#### Measurement.

All components and the load generator shared one server, so the ledger
reads and commits we report include no network latency between sites. The
gateway’s histograms resolve per-check latency only to bucket bounds. The
uncached configuration ran once, against seven runs of the cached one; the
revocation experiment ran five times per configuration, and each throughput
level lasted 0.7 to 2.3 s. The revocation trials filled the cache just
before each revocation, so they did not exercise refills during the
commit, and the CPU model, background load, and per-container utilization
were not recorded. The polled trust anchor of Section 6 was
measured against the ledger (Section 8.7), but on a different,
less-contended host than the main tables and with its revocation service not yet
fed by the identity service, so that comparison stands on its own rather than
beside Tables 7 and 8. No experiment measures how
often attacks on agents succeed with AIF in place.

#### Trust in the security organization.

Each certificate, each grant, and each peer responding to the lookup is part of the
security organization, and majority endorsement restricts how
the security organization can write, but does not prevent it from
writing. The identity service and the gateway have the same
provisioning identity, so whoever controls that key can create
identities, write the ledger using chaincode rules, digitally sign
records that pass as those of the gateway, and access the tool
endpoint without any verification; a false response from its peer
goes unnoticed. Two modifications would reduce the power of
this organization: additional endorsement of the root grants by
another organization, and another lookup comparison across
organizations. Both come at a price, an additional organization
to each grant and another lookup for each ledger lookup.

#### Revoking an agent.

Revoking an agent records a revocation for that agent and sets its registry
status; it does not walk or rewrite the edges the agent issued, so the
agents below it keep passing check 4 until an edge on their own chain is
revoked or expires. Revocation thus stays a small, local operation, and each
descendant chain is still bounded by its own edges’ expiry. Cascading an
agent’s revocation through its whole subtree is left to future work,
alongside the event-driven cache invalidation and single-query check 4 of
“Throughput and freshness” below, which would also shorten the revocation
delay.

#### Availability.

Failing closed makes Keycloak and the security organization’s peer
dependencies of every call, since a cached ledger answer is used only
until it expires, and the orderer is needed to provision or revoke. While
Keycloak or that peer is unreachable, agents can neither read nor change
anything through AIF. Replicating these services would reduce the
exposure; serving expired answers during an outage would give up failing
closed.

#### Keys and attribution.

Agent keys are files on the host that runs the agents, and in the
evaluated deployment one process held the keys of all seven agents, so
per-agent identities separate grants but not hosts. The Identity service creates the key for each agent and stores it in its wallet, so that the security organization can act with any agent’s certificate. Token binding compares roles, and the ledger allows two active agents to share a role; hence, the holder of one agent’s token and DPoP key, as well as another same-role agent’s certificate key, may combine them. Decision records are individually signed, so any deletion of one entry will remain unnoticed; and a record names the agent and token’s subject but not the operator who made the decision.

#### Gaps against the AIMS reference model.

Several layers of
AIF fall short of what the AIMS reference model recommends.
The agent certificates have one-year validity and are updated only
by provisioning the agent anew under a different identifier,
while the client secret that authenticates the agent to Keycloak is static, whereas the draft prefers short-lived credentials that get automatically renewed and static API keys are considered anti-patterns [15, §7, §8]. Even so, the secret alone does not pass check 1 without the certificate’s private key. Provisioning assesses no
evidence about the agent’s runtime before issuing
credentials [15, §8]. The identifier names no trust domain,
so it is not the WIMSE identifier [69] the draft
requires [15, §6]. A revocation reaches the gateway when a
cached answer expires, not through a signal, whereas the draft requires
that cached decisions stop being used once a revocation is
signalled [15, §11]. Decision records carry neither a
request correlation identifier nor a risk state, both of which the draft
lists for audit events.

#### Shared agent context.

Where agents see earlier agents’ tool results, a per-agent grant does not
limit what an injection in one agent’s input can ask another agent to do
within that agent’s grant. AIF limits what each call may do, not what a
model is persuaded to attempt.

#### Future work.

Several directions follow from the design and its limitations.

• 
Post-quantum readiness. ECDSA sits under every signature here. Decision records, DPoP proofs, and Fabric identities all rely on it, while the gateway’s and identity service’s TLS 1.3 listeners already negotiate a hybrid key exchange with ML-KEM [70] for any client that offers one. Extending that exchange to the Fabric and Keycloak links and signing with ML-DSA [71] would protect both captured traffic and recorded decisions once large quantum computers arrive. JOSE identifiers for ML-DSA now exist [72]. DPoP proofs therefore wait on support in the JOSE libraries and in Keycloak, and Fabric’s cryptographic providers still ship no post-quantum signature at all. Decision records need more than a new algorithm. Any record kept as evidence must stay verifiable after the algorithm that signed it is retired, and its signature should not betray the moment it was made. Requirements drafted for agent identity cover both of these by anchoring each retained record in time and refreshing that anchor on a schedule [73, §6.2, PQ-R7].

• 
Throughput and freshness. Three modifications would improve
throughput and shorten the revocation delay without ledger read on
each call: cache invalidation for chaincode events, freshness
selection based on actions, and answering check 4 by a
single query to chaincode instead of three queries. A shared jti
store would, separately, let several gateway instances detect
replays.

• 
Closer alignment with AIMS. Three changes here need design, not just configuration. The renewal of short-lived certificates using one identifier would require the re-enrollment route in the identity service, together with the registry process that replaces the hash of the certificate in the agent’s record. Whether a credential is issued at all, and for how long, could
turn on posture evidence at issuance, such as the workload attestation
that SPIFFE implementations perform [15, §8] or
hardware-backed attestation. Turning the chaincode
events of the previous item into a Shared Signals
transmitter [74] that sends CAEP events [54] would carry a
revocation to parties outside AIF once it commits. Smaller steps are an
identifier in WIMSE form [69] beside the DID and client
authentication with signed JWTs [75] in place of the client
secret.

• 
A control plane. Edge revocation, grant narrowing, and
suspension in place, exposed by the identity service and a management
interface, would replace provisioning an agent again under a new
identifier, and token exchange [47] or transaction
tokens [76] would carry the approving operator into each
decision.

• 
Binding a delegation to its parent’s edge. Recording in each
child edge the edge its parent held when it was minted, rather than only
the parent agent, would tie a delegation to the grant it was derived
from. A later edge for the parent would then neither carry its earlier
descendants nor lengthen their chains, and the reported depth would
always equal the chain’s length. PEDIGREE binds each delegation token to
its parent token by a hash of the parent’s signed content [64],
and the post-quantum requirements above ask that no hop can be moved
into another chain without detection [73, PQ-R3]. The cost
is that renewing a parent’s edge would end the delegations below it,
unless an edge’s expiry can be extended in place.

• 
Argument bounds on delegation edges. Parameter bounds are
set per action in the policy, so a delegation can narrow which tools a
child may call but not the arguments it may pass. Recording bounds on
each edge and intersecting them along the chain, as the ledger already
does for scope, would let an owner grant the same tool with tighter
limits to one agent than to another. Capability Language Core defines
containment and intersection rules for grants of this kind [77].

• 
Ease of adoption. Adoption of AIF would be easier. An adapter for MCP servers that speak over Streamable HTTP is one piece. More language SDKs help. Finally, an application-side tool that generates agent manifests from the application’s own permission tables, so that no one has to write those manifests out by hand.

• 
A smaller footprint. The operator would deploy and patch less if the three chaincodes were merged and the Identity service and gateway were executed in fewer processes, while all checks remained.

• 
Stronger records and keys. A deleted decision record would be visible if records were hash-chained, as transparency logs do [55], with periodic digests anchored to the ledger. The generation of keys on the agent’s host or by hardware would prevent any private key from being stored in the identity service. An independent gateway identity without the provisioning capabilities would allow the gateway to read from the ledger but not write to it.

• 
Evaluation. Section 8.7 compares the polled trust
anchor with the ledger under one harness; a full comparison of a single
trusted service with a multi-organization ledger still needs the main tables
re-run on one host with a revocation carried through to the polled service,
the ledger and revocation runs repeated across a distributed consortium with
probes during the commit, and attack success under an agent security
benchmark [5].

### 11 Conclusion

AIF puts one fail-closed checkpoint in front of an agent’s tools and takes
the agent’s identity, delegation, and revocation state from a ledger that
three organizations maintain, on the premise that this state changes far
more slowly than calls arrive, so that a bounded cache makes a ledger check
on every call affordable. On a single-server testbed, cached lookups took
under 0.1 ms, and reading the ledger on every call raised the median call
from about 8 ms to 20.8 ms. The cache lifetime sets the other side of the
trade. A revocation reaches decisions once it commits and the last cached
answer that predates it expires, which bounds the delay by the commit
time, one cache lifetime, and the duration of any lookup under way; in the
trials the first refusal came after a median of 25.05 s at the default
lifetime, and after 4.10 s, both commits included, without the cache.
Deployed in front of UNMS, whose seven agents operate an O-RAN SMO through
75 tools, AIF needed one branch in the application’s tool dispatcher, a
client module, and a separate tool listener, and it left tool
implementations unchanged apart from making one bounded parameter
required.

#### Availability.

The AIF implementation and client SDKs are released by the TOSSI Foundation at
https://github.com/TOSSI-Foundation/Agents-Identity-Fabric.

#### Ethics.

All experiments ran on the authors’ own deployment, against agents and
test identities provisioned for this work. No third-party system or
personal data was involved.
