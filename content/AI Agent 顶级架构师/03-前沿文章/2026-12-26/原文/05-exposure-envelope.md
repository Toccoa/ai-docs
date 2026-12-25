# 原文存档｜Shrinking the Exposure Envelope: Headless Data Mediation for Agentic Access

> 来源：arXiv 2612.41280　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41280
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

AI agents are being given direct access to enterprise data, and one compromised identity can then take everything its role can reach, as the 2024 Snowflake and 2025 Salesloft Drift campaigns showed [17, 24]. Identity management and Zero Trust decide who may ask; neither bounds how much a permitted identity can extract. This paper describes headless, ontology-driven data mediation. A thin control plane binds each request to an identity and an assigned purpose, releases only the entities and fields that a workspace for one business question allows, and enforces a per-principal budget of answers and records before any record moves. We define three terms for reasoning about the design: the Data Exposure Envelope, the Semantic Exposure Radius and the Architectural Security Dividend. We relate the design to prior work on access control, purpose-based access, controlled query evaluation and privacy budgets, and to the post-quantum migration timeline, where bounding what can be captured complements cryptographic protection. This is a systems paper with a prototype evaluation. A synthetic pilot of a reference prototype, not the production Aryx system, measures exposure under a replayed credential-theft attack, mediation latency, authorization errors and task utility, and the paper states its limits, including inference from released records. The author’s company builds a reference implementation.

Keywords: data access control; agentic AI; ontology-based data access; exposure radius; post-quantum cryptography; least privilege

An identity can be fully authorized to access enterprise data without being entitled to extract everything it can theoretically reach.

### 1 Summary of the argument

• 
Near-term exposure. Mandiant traced every incident it responded to in the 2024 Snowflake campaign to compromised customer credentials [24]. In 2025, stolen Salesloft Drift OAuth tokens let an actor export Salesforce data in bulk [17].

• 
Long-horizon exposure. NIST IR 8547 deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035 [28]. On 2 December 2026 the NSA advised an immediate transition and said adversaries are already collecting encrypted data [32].

• 
The gap. Identity management and Zero Trust decide who may ask. Neither limits how much a permitted identity can extract.

Figure 1: Thesis: necessity, intervention, consequence.

• 
The intervention. A thin control plane binds each request to an identity and an assigned purpose, releases only the entities and fields the workspace for that business question allows, and enforces a budget per principal. Aryx Enterprise is one implementation.

• 
Two protections. Cryptography answers whether captured data can be read. Architecture answers how much can be captured. They complement each other.

• 
Three working contributions. The Architectural Security Dividend, the Data Exposure Envelope and the Semantic Exposure Radius. These are working terms; a partial novelty review found close prior art for parts of the combination (see Related work).

• 
The limits. The bound covers released records, not what can be inferred from them. The router is a high-value target, and the only measurements so far come from a synthetic prototype pilot, not from a production system.

#### 1.1 The architectural security dividend

Agents create the need and security is the dividend. An enterprise that adopts agents must give them precise, controlled access to live data, and the layer that does so also bounds what a compromised identity can take.

A different data architecture for agents. Agents ask open-ended business questions at machine speed, across systems built for applications with fixed queries. Three needs follow. Agents need business meaning scoped to the question, so each one resolves “customer” or “defective batch” the way that question requires. They need current data without another copy. And the enterprise needs one place to state what each task may receive. A headless layer supplies all three, whatever the security case.

Adoption without a security mandate.

| Incentive |
| What the architecture provides |
| Agent readiness |
| Precise answers to a business question from live systems of record, through a workspace built for that question |
| Incremental deployment |
| Starts with one use case and the sources it needs; one workspace covers only that slice, so nothing is replatformed |
| Reuse |
| Agents asking the same business question share its workspace and policy; a new question is a new workspace, not a new enterprise-wide model |
| Investment protection |
| Catalogs, databases, identity systems and gateways stay in place; the layer reads their metadata and relies on their controls |
| Operating cost |
| Not free: a router that must be highly available, compute on every request, and upkeep of the ontology and policy. No cost data has been published, so measure it in the pilot |
Prevention versus containment. Identity, credential and perimeter controls lower the chance of compromise. This paper assumes they sometimes fail, as in the Snowflake and Drift cases, and asks what bounds the consequence. The same mediation that gives an agent only what its task needs gives a thief holding that agent’s credential the same bounded release. That is the dividend, and it is a hypothesis until the evaluation described later has been run.

### 2 Two clocks: credentials and quantum

Credential theft is the clock already running; quantum risk sets how long captured data must stay protected. Both end at the same place: whatever one identity or one captured session can reach.

The credential clock. Mandiant traced every incident it responded to in the 2024 Snowflake campaign (UNC5537) to compromised customer credentials, and found no evidence of a breach of Snowflake’s own environment [24]. At least 79.7% of the accounts the actor used had prior credential exposure, mostly from infostealers, and the affected accounts had no MFA and no network allow lists. In August 2025 the Salesloft Drift campaign (UNC6395) used stolen OAuth tokens against Salesforce instances. The actor counted records per object, exported them in bulk, then searched the exports for AWS keys and Snowflake tokens [17]. Scale is disputed: Google says hundreds of organizations, Salesforce says a small number of instances [45]. The argument here concerns what a compromised identity can take once an attacker holds one, as in the Snowflake and Drift cases. IBM’s 2026 study of 602 breached organizations, run with the Ponemon Institute, puts the average breach cost at USD 4.99 million [19]. A Palo Alto Networks survey of about 2,930 security leaders reports 109 machine identities per human, a vendor figure [40].

The quantum clock. NIST IR 8547, published in October 2026, deprecates quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035, including RSA and ECDSA signatures and ECDH and finite-field Diffie–Hellman key establishment [28]. Resource estimates keep falling: Gidney’s 2025 preprint puts RSA-2048 within reach of under one million noisy qubits in under a week, under stated error and cycle-time assumptions [16]. This is an estimate, not a machine.

On 2 December 2026 the NSA advised national security system owners to transition immediately, said adversaries are already collecting encrypted information to decrypt later, and noted that frontier SI (Super Intelligence) companies had disclosed discoveries affecting some cryptographic systems [32]. For non-upgradable hardware the release recommends transition plans that include hardware replacement. The release is addressed to owners, operators and vendors of national security systems, not to enterprises generally. A joint statement from the Office of the National Cyber Director, NSA and CISA, also dated 2 December, assessed that the recent advances do not present an immediate and widespread threat to that cryptography, and named no company or algorithm [35]. On 30 November 2026 Anthropic released four papers on lattice problems; press coverage reports that an internal Claude model found the results and that they were formalized in Lean 4 [42]. The lead paper gives quasi-polynomial-time quantum algorithms for several lattice problems, and its abstract, as quoted by independent coverage, states that the algorithms are galactic and not practical for the parameter sets of ML-KEM and ML-DSA [4, 41].

| Credential clock |
| Quantum clock |
| Trigger |
| A stolen password or token |
| A capable quantum computer or new cryptanalysis |
| Timing |
| Now; incidents on record |
| Deprecation after 2030, disallowed after 2035 |
| What is exposed |
| Whatever the identity can reach |
| Captured data that is still sensitive when keys fall |
| What shrinks it |
| Scope, caps, short lifetimes |
| Shorter data lifetime, crypto-agility |

### 3 What identity and Zero Trust leave open

Identity systems and Zero Trust decide who may ask and whether the asker still looks right. Neither decides how much data a permitted asker can reach once it sits in one place.

Identity creates standing privilege. Identity systems authenticate people, service accounts and agents, then issue a token that carries the roles granted. While the token is valid, the holder can do whatever those roles allow, and the system rarely re-asks whether the original need still holds. A stolen token or compromised service account inherits the full role. In the Drift campaign that scope reached whole Salesforce objects.

Zero Trust shortens the window. NIST SP 800-207 describes zero trust as primarily focused on data and service protection, with a policy decision point and a policy enforcement point that can enable, monitor and terminate each connection [43]. OMB M-22-09 sets the federal data-pillar actions, including initial automation of data categorization and audit of access to data encrypted at rest in commercial cloud infrastructure [33]. Per-request checks, device posture and short sessions raise the cost of moving after a foothold. They do not change what a permitted request can pull when the answer is served from a pre-assembled store.

Agents widen the gap. Agents are non-human identities that run at machine speed with broad tool access, and they keep asking. OWASP’s guidance on excessive agency names excess functionality, excess permissions and excess autonomy as root causes, and advises enforcing authorization in the target system rather than in the model [39]. The Model Context Protocol security guidance forbids token passthrough and warns that broad scopes enlarge the exposure radius of a stolen token [27]. Gartner forecasts that by 2028, 25% of enterprise breaches will trace to agent abuse; that is a forecast, not a measurement [15].

The 1975 Saltzer and Schroeder paper offers an analogy for the problem: with everything in one vault, anyone who holds a copy of the combination can obtain any of the diamonds [44]. Their design principles include complete mediation, a check on every access, plus least privilege and fail-safe defaults. Headless architecture applies those three principles to data release.

### 4 Defining exposure radius

Exposure radius here means what one compromised identity can obtain before it is stopped, measured on six dimensions rather than as “the database”.

| Dimension |
| Question |
| Unit |
| Records |
| How many records can it obtain? |
| Count |
| Attributes |
| Which fields of each record? |
| Fields, by classification |
| Volume |
| How much data? |
| Bytes |
| Sensitivity |
| How sensitive is it? |
| Classification tier |
| Systems |
| Which sources and business entities are reachable? |
| Systems and entity types |
| Time |
| For how long before cutoff? |
| Window, and time to detect and revoke |
Semantic exposure radius. Exposure is stated in business entities, relationships and sensitivity, not tables: “the quality records of one supplier”, not “40 rows of a table”. This is a working term.

Baseline. The comparison is with what the same identity is authorized to reach under existing controls such as roles, row filters and data loss prevention. It is not with the whole data estate. A well-scoped role already has a small exposure radius, and the claim concerns what remains.

The security invariant. Release to one principal stays inside its exposure envelope whatever the agent intends, provided five conditions hold:

1. 
The router is the only path to the sources.

2. 
Every request is bound to an authenticated principal and a purpose assigned by a workflow.

3. 
Budget counters are durable and shared across router instances.

4. 
The router and its policy are uncompromised.

5. 
The lens and the classification tags are correct.

If a condition fails, the bound fails with it; the trust-boundary section takes each failure in turn. The invariant bounds records released. It does not bound what can be inferred from them.

### 5 The headless pattern

Headless architecture moves the access decision to the moment before any record moves, so the size of what an attacker can reach is set per request, not per role.

Hub, workspace and lens. The hub is the platform: a thin control plane in front of the systems of record. A hub holds many workspaces. Each workspace exists to answer one business question, and it builds its own ontology and its own RDF graph over only the data that question needs. That can be a different set of sources for each workspace, or different parts of the same source. The workspace is the lens. Answers to a question come from its workspace alone, which is what makes the ontology surgical: small enough to be precise, and narrow enough to expose little.

Figure 2: Exposure radius: conventional versus headless. In a conventional design the stolen token inherits the role; in a headless design it inherits a quota.

Workspaces and attack surface. An enterprise-wide model puts every entity behind one door. A workspace holds only its slice, so an identity admitted to one workspace can reach that slice and nothing else, while the question still gets a precise answer. Three conditions keep this true:

• 
Isolation. Each workspace has its own source grants and its own policy, and no query crosses workspaces.

• 
Admission. An identity admitted to several workspaces can obtain the sum of their slices, so admission is granted per workspace and budgets are counted across them.

• 
Overlap. Two workspaces can cover parts of the same source. Classification tags must agree wherever they overlap.

Each workspace is seeded by a scan of its sources and needs a refresh mechanism, such as periodic re-scan or change-data-capture hooks. Without one, its ontology is only the initial view.

This paper treats a workspace graph as ontology, mappings and tags, with instance data left in the sources. If a workspace graph also holds instance data, the workspace is itself a store, and its contents are the exposure radius of anyone who can read it. Confirm which applies in each deployment.

Decoupled and still dependent. Decoupled from the consumer: where data is stored, its schemas and query language, source credentials, and the choice of cryptographic treatment. Still dependent on the source systems: availability and latency, data quality, schema stability, and native entitlements, which continue to apply to the router’s own reads. The layer adds no copy, so it inherits the freshness of the sources and their outages.

Three decisions per request. For each request the control plane evaluates:

1. 
Who is asking, and which business question they declare.

2. 
Which minimal set of source records that question requires.

Figure 3: Control plane anatomy: hub, skill and counters. Nothing in the control plane is a copy of the data. Records move only after the router approves a request.

1. 
How the answer must be protected before it leaves: encryption treatment and lifetime.

Only those records are retrieved from their original systems, wrapped for the specific consumer, and returned. If the declared purpose does not match, classification tags are missing, or the policy cannot be evaluated, the request is denied. No standing privilege opens a whole domain, and the control plane never becomes a second copy of the data.

A ceiling set by architecture. If the router is the only access path, one principal can receive at most k answers per window, with at most r records per answer:

| Maximum records per principal per window=k×r.Maximum records per principal per window=k× r. |
This ceiling follows from the design. It is not a measured result from a published study. Pattern monitoring can cut access sooner but does not guarantee detection or lockout.

#### 5.1 From a record cap to a Data Exposure Envelope

The k ×× r formula bounds returned records under stated conditions. It is not a bound on information. The envelope turns each assumption into an explicit limit that is enforced separately.

Figure 4: The Data Exposure Envelope: six dimensions.

| Question |
| Rule in the envelope |
| Who is counted |
| The underlying principal: the accountable owner, across all its sessions, agents and delegated tokens. Concurrent sessions draw on one budget. In this paper “per identity” means per principal |
| Several identities |
| Principals with separate budgets can together obtain the sum of those budgets. A cap per owner, per purpose and per entity bounds the sum |
| Time |
| Rolling windows, not fixed resets, plus a long-horizon budget, so a slow pull also meets a ceiling |
| Record size |
| A cap on bytes as well as records, and on fields per record through the lens |
| Sensitivity |
| k and r are set by classification tier; the highest tiers get the smallest budgets or require step-up approval |
| Derived information |
| Not bounded. Aggregates, repeated queries and joins of permitted answers can reveal more than any one record. Restrict aggregate queries, log overlapping requests and treat the rest as residual risk |
| Enforcement state |
| Counters sit in a durable shared store and are debited before release. Retries are idempotent, pages count against the budget, and an unreachable counter store means deny |
| Baseline |
| Authorized access under existing controls, not the whole estate |
For n principals acting together, the worst case per window is the sum of their budgets:

| Emax=∑p=1nkp×rp.E_=\_{p=1}\^{n}k\_{p}× r\_{p}. |
A record cap is not an inference guarantee or an information-theoretic one. Inference control and privacy budgets address that problem; the related-work section says how they connect.

Caps first, pattern detection second. Because the control point sees every request, it can notice when the asking changes shape. In the Drift campaign the actor counted records per object, then exported them in bulk, then searched the exports for credentials. A count of everything followed by a pull of everything is a pattern. NIST SP 800-53 AC-23 (Data Mining Protection) requires organization-defined protection against unauthorized data mining. Its discussion lists limiting the number and frequency of database queries, limiting the types of responses, applying differential privacy or homomorphic encryption, and notifying personnel of atypical queries or accesses [22]. In a headless design that check sits in the request path.

### 6 Workspaces as lenses: semantic scope

Each workspace’s ontology makes minimization business-aware: the workspace, as the lens, limits an agent to the entities, relationships and attributes its task needs, not to a set of tables.

Figure 5: Lens example: manufacturing.

| Topic |
| How the design handles it |
| Semantic versus physical scope |
| One table can hold many business entities, and one entity can span tables and systems. The lens scopes by entity, such as this component or this claim, and the workspace ontology maps that to physical fields |
| Relationship traversal |
| An allowed entity links to restricted ones, as a supplier links to its bank details. The lens lists which relationships may be followed and how far; an unlisted relationship is not followed |
| Lens boundaries |
| A workspace’s ontology is the explicit list of entities, relationships and attributes its question needs, with exclusions, and each request is bound to the assigned instance. Anything not listed is out |
| Classification propagation |
| Tags inherit from entity to attribute, and a relationship takes the higher tag of its two ends. Exceptions are explicit, approved and logged |
| Ontology evolution |
| A new source field arrives untagged and denied. A mapping that breaks, such as a renamed column, makes the affected lens deny, not guess. A scheduled comparison of each workspace with its sources finds drift |
| Metadata-only design |
| Stored: entity and relationship definitions, tags, mappings, lenses, purposes, counters and the decision log. In the sources: all instance data. Transient: fetched records held in router memory while they are checked and wrapped, then discarded |
The decision log should record identifiers and counts, not record contents; otherwise the log becomes a copy of the data. These semantics are a design specification, and semantic minimization should be tested against real source mappings.

### 7 One request, step by step

A request passes six steps and two gates, and only an approved one returns data. Gate 1 decides before anything is fetched. Gate 2 checks the data actually retrieved before anything is released.

Figure 6: Request flow: six steps, two gates, one decision.

The router stores no data. It evaluates the identity envelope against the workspace for the question, and only an approved request triggers a fetch. The caller gets an answer or a denial, never a connection to the source, and never chooses the algorithm.

Before and after. The difference from a conventional store is where the decision sits and what a stolen credential is worth.

| Conventional store |
| Headless |
| Where data lives |
| Copied or federated into a warehouse or graph the agent can read |
| Stays in systems of record until a request is approved |
| What a token unlocks |
| Everything its role reaches |
| Up to k answers of at most r records |
| When access is decided |
| At login, then rarely re-checked |
| On every request, from identity and declared purpose |
| If policy cannot be evaluated |
| Governed by the role’s standing rights |
| Request denied |
| What a stolen identity yields |
| Everything its role reaches |
| A capped number of short-lived answers |
| Where encryption changes |
| In each system |
| In one policy skill for released answers |

### 8 Implementation

Build in eight steps; each one produces something a team can test. This sequence is our suggested practice, not a published standard.

Figure 7: Implementation steps: eight steps, three groups, one gate. Steps 1 to 3 map the estate, steps 4 to 6 build the control path, and steps 7 and 8 operate it.

| What you build |
| Description |
| Done when |
| 1 |
| Inventory |
| A list of systems of record, the identities that reach them (human, service, agent) and their data classes |
| Every agent identity has an owner |
| 2 |
| Build the workspace |
| An ontology from a scan of schemas and metadata: entities, relationships, classification tags, no row data |
| Every entity the pilot touches has a sensitivity tag; untagged means denied |
| 3 |
| Define purposes |
| A short catalog of business questions an identity may declare, each mapped to entities, fields and a maximum records per answer ( r ) |
| Each purpose has a named approver |
| 4 |
| Build the envelope |
| A request format that binds the authenticated identity to a declared purpose; requests without both are rejected |
| A token issued for one audience cannot be replayed to another |
| 5 |
| Write the policy skill |
| A stateless decision function: envelope plus workspace ontology facts in, allow with treatment or deny out. Under version control, change-reviewed |
| An evaluation error returns deny |
| 6 |
| Connect sources |
| Read-only, least-privilege access issued per fetch and time-boxed, using fixed query templates rather than free-form queries |
| The router holds no standing source credential |
| 7 |
| Count and alert |
| Counters for answers ( k ) and records ( r ) per identity per window, plus alerts on count-then-export pat-terns |
| Exhausting a cap cuts the identity off |
| 8 |
| Wrap and log |
| Wrap under a customer-owned key service with the algorithm in configuration and a short lifetime; log every decision to a store the router cannot edit |
| An algorithm change ships as a config change |
Figure 8: Deployment topology: the router as the only path.

Close every direct path from agent identities to the sources. If the router can be bypassed, the caps and purpose checks do not apply to the bypassing request.

Test before trusting it. Each test should end in a denial or a cap, and each is cheap to run:

• 
A request for an entity with no tag is denied.

• 
A request whose declared purpose does not cover the entity is denied.

• 
An identity that reaches k answers is cut off, and the alert fires.

• 
A replay of the Drift pattern, a count of every object then a bulk pull, trips the pattern alert before the cap.

• 
The policy skill is taken offline and every request is denied.

• 
A new column is added to a source; it stays denied until someone tags it.

• 
The wrap algorithm is changed in configuration and a consumer still decrypts the next answer.

Keep it current. Re-scan the sources or use change-data-capture so each workspace follows schema changes. Review caps and purposes on a schedule; a cap set once and never revisited drifts out of line with real use.

Cost to expect. Every request adds a policy hop and a fetch at request time. No source reviewed measures that latency for this pattern, so measure it in the pilot, and keep fixed query templates fast enough that agents are not tempted to bypass the router.

Figure 9: Hub lifecycle: scan, tag, approve, serve, detect. The loop keeps each workspace in step with its sources: a change in a source can only add denied fields, never newly releasable ones.

### 9 When a malicious actor arrives

The pattern assumes the attacker already holds a valid credential, and it limits what that credential is worth. The walkthroughs below follow the design; they are not measured results.

| The attacker |
| What the router does |
| What the attacker gets |
| What still needs other controls |
| Steals a token and queries broadly |
| Checks declared purpose and scope; purposes outside the identity’s approved set are denied |
| Answers within approved purposes, at most k ×× r records |
| A well-scoped purpose catalog; identity hygiene |
| Replays the Drift pattern: count every object, then bulk export |
| Refuses bulk beyond r records per answer; a count-everything-then-pull-everything sequence raises an alert; the cap cuts the identity off after k answers |
| A few capped answers and an alert |
| Detection is not guaranteed |
| Hijacks or prompt-injects an agent to ask for more |
| Sees a declared purpose that does not match the identity’s approved set and denies it |
| Nothing beyond the slice of the agent’s own task |
| Answers inside that slice still reach the model |
| Lies about purpose, or is an insider with a real one |
| An unapproved purpose is denied; an approved one is limited to that purpose’s slice |
| The slice of the approved purpose |
| Insider monitoring and review of approvals |
| Compromises the router |
| It stores no data and holds no standing source credentials; fetch credentials are read-only and time-boxed; keys sit in an external service |
| The ability to request answers while the compromise lasts |
| Hardening, monitoring and separate administration; the router stays the main target |
| Spreads the pull across many identities or over time |
| Caps and windows apply to each identity; atypical frequency raises an alert |
| The sum of the per-identity caps, at the pace the windows allow |
| Control of identity issuance; the evidence on colluding identities is thin |
| Intercepts released answers |
| Answers are wrapped under customer-owned keys with a short lifetime |
| Ciphertext |
| An endpoint that holds plaintext; signature migration |
Worked example: replaying Drift. The values below are illustrative, chosen for the example, not recommendations. Say an integration identity is approved for the purpose “look up one account’s recent conversations”, with k = 10 answers per day and r = 50 records per answer, a ceiling of 500 records per day.

1. 
The attacker steals the integration’s token and asks for a count of every object. A count of everything is not in the identity’s approved purposes, so the request is denied and logged.

2. 
The attacker asks for a bulk export of all accounts. The purpose does not match, the request is denied, and the sequence raises an alert.

3. 
The attacker falls back to the approved purpose and pages through accounts. Each answer returns at most 50 records. After 10 answers the identity is cut off.

4. 
The attacker tries to search the data taken for credentials. Fields tagged as secrets are not releasable under that purpose, so the answers do not contain them.

In the 2025 campaign the actor exported whole objects and then searched them for secrets. Here the attacker holds at most 500 records, none of them secrets, and the defender holds an alert.

Defender response. Because the router is the only access path, containment is short:

1. 
Suspend the identity at the router, which takes effect on the next request.

Figure 10: Attack replay: four steps, four limits. Every step meets a limit, so the attacker leaves with a bounded haul and the defender with an alert.

1. 
Revoke the upstream token and rotate the credential.

2. 
Read the decision log. It lists every answer released, so the set of exposed records is bounded and enumerable, not an estimate.

3. 
Review the purpose approval and the cap that applied, and adjust.

### 10 Trust boundaries and dual enforcement

The router’s decision and the limits on release are enforced separately, so one failure does not by itself release data. Gate 1 checks purpose, scope and budget before retrieval. Gate 2 validates, minimizes and counts the actual data before release. Dual enforcement is a proposed design, not a verified product capability.

| Boundary question |
| Design answer |
| What remains |
| What if the router is compromised? |
| It stores no records or keys and holds no standing source credential. Budgets are enforced a second time outside it: the key service refuses to wrap beyond the budget, and source grants cover only the approved query |
| An attacker who controls the router can request answers inside those outer limits while the compromise lasts |
| Who can change a lens, policy or skill? |
| Each is versioned and signed, changed only through two-person review, and logged outside the router. The router loads signed versions only |
| An insider with approval rights, or two approvers acting together |
| Can an agent reach a source directly? |
| Network policy and source-side grants accept only the router’s per-fetch identity. Agent identities hold no source credentials |
| Legacy direct integrations until they are retired; audit for them |
| What credentials does the router hold? |
| One credential that lets it request short-lived, read-only grants limited to fixed query templates. It holds no broad standing credential |
| That broker credential is the most sensitive secret in the design; protect and rotate it |
| How is purpose verified? |
| The purpose comes from the workflow or case system that assigned the task, such as a case ID or work order, not from the agent’s own statement. The router verifies the assignment |
| A compromised workflow system, or assignments that are too broad |
| Does returned data match the approval? |
| Gate 2 compares returned entities, fields and counts with what was approved, strips anything extra, and debits the budget by what was actually returned |
| A mapping error that mislabels a field |
| What happens after decryption? |
| Plaintext then sits in the agent’s memory, the model context, logs and caches. The architecture limits how much arrives there, not what happens next |
| Endpoint, model-provider and logging controls, and retention limits |
| What if the router or policy engine fails? |
| Fail closed: with the router, policy engine, counter store or key service unavailable, nothing is released. Critical operations get a pre-approved, audited break-glass path with human approval, never an automatic fail-open |
| Lost availability is the price; replicate the router and measure it |

### 11 Reference implementation: Aryx Enterprise

Aryx Enterprise is one implementation of the pattern: the Aryx hub is the platform, made of a router and workspaces. Each workspace answers one business question with its own Aryx Surgical Ontology and RDF graph, and that workspace is the lens. By design it holds ontology, mappings and tags; instance data stays in the sources, and the workspace holds no keys. The Aryx capabilities described in this paper illustrate what this architecture makes possible: some are available today, some are on the roadmap or planned for a next version, and some are delivered as customer-specific configuration.

Each workspace is built from an initial scan of its sources and kept current by auto-discovery of schema and metadata changes. The router stores no instance data or keys; fetched records sit in its memory only while they are checked and wrapped.

• 
Workspaces kept current. An initial scan builds the ontology map. Auto-discovery then watches schema changes and metadata updates, so routing runs against refreshed metadata.

• 
Identity envelope. Every request carries an envelope that binds the caller’s identity and declared purpose. The router evaluates it against the workspace for that question before any source system is contacted.

• 
Sealed skill. A stateless skill decides the cryptographic treatment or denies the request. If it cannot evaluate, the request fails closed.

• 
External keys. A customer-owned key service performs the wrap. The consumer receives

Figure 11: Aryx Enterprise architecture, as designed.

only a short-lived wrapped answer and never chooses the algorithm.

• 
Caps at the router. Records per answer and requests per identity are enforced at the router.

• 
One place to change policy. Changing encryption strength or scope is a skill-file update, and a policy change does not touch source systems.

Two objections. The router itself becomes a target. It stores no data, but it must be hardened and must not hold standing source credentials. And the wrap does not stop a stolen identity: scoping limits what that identity can pull, while the envelope limits interception. The two claims stay separate.

The design properties above are Giggso’s description of its product. Measurements of latency, policy error rate and cap effectiveness for this implementation have not been published.

### 12 Pattern recognition: anomalous access

Caps bound what one identity can take; pattern recognition shortens the time before the router notices and cuts the identity off. Because every request passes the router, Aryx can score the shape of an identity’s asking over time, not only each request on its own.

Signals. Each signal comes from the request path, so no source system has to change.

Figure 12: Aryx pattern recognition: six signals, five responses.

| Signal |
| What an anomaly looks like |
| Why it matters |
| Breadth |
| An identity approved for one account touches every object |
| The Drift actor counted records per object first |
| Sequence |
| A count of everything followed by a bulk pull |
| The documented Drift order: count, export, then search for secrets |
| Volume and cadence |
| Answers and records per window near the caps, or bursts at machine speed |
| AC-23’s discussion lists limiting the number and frequency of queries |
| Purpose drift |
| Declared purposes outside the identity’s history, or repeated denials across purposes |
| Probing for what will be approved |
| Sensitivity climb |
| A move from low to high classification tags |
| Reconnaissance before a targeted pull |
| Secret hunting |
| Requests for credential-tagged fields after a large read |
| The Drift actor searched what it took for AWS keys and Snowflake tokens |
Response. The response is graduated, and each step records the signals that triggered it so a reviewer can see why.

1. 
Observe: log the request with its score.

2. 
Tighten: lower k and r for that identity.

3. 
Challenge: require step-up authentication or human approval before the next answer.

4. 
Block: cut the identity off at the router.

5. 
Contain: revoke the upstream credential and alert.

Baselines. Each identity is scored against its own history from the decision log. New identities start with conservative caps. Thresholds are set per deployment and tuned in the pilot, where false positives are counted as well as catches.

Limits. Detection is the second line, not the first. A slow pull inside the caps may look normal, and colluding identities can each stay under a threshold. Blocking carries its own risk: a false positive stops a legitimate agent, which is why the ladder tightens and challenges before it blocks. If the scoring service is unavailable, purpose checks and caps still apply and nothing opens. Detection rates for Aryx have not been published, so measure true and false positives in the pilot before trusting a threshold. The discussion of NIST SP 800-53 AC-23 supports the principle: limit query number and frequency, and notify personnel of atypical queries [22].

### 13 Reference architecture: Aryx with Databricks Unity Catalog

Unity Catalog governs the read; Aryx governs the release. A request is checked at the router first, and the catalog’s own query-time policies then apply to the read it approves.

Figure 13: Unity Catalog with Aryx: layered architecture.

Layer roles. Databricks documents Unity Catalog attribute-based access control as governed tags plus policies that apply row filters and column masks, evaluated dynamically, with audit logging for tag and policy operations [11]. The open-source Unity Catalog project describes unified governance for tables, files, functions and AI models, an OpenAPI spec, and Iceberg REST catalog compatibility; its page does not detail access control [48]. The page labels metastore-level policies, identity and context attributes and DENY policies as Beta and gives no status for governed tags, row filters or column masks, so confirm current status before relying on it.

| Concern |
| Unity Catalog, per its documentation |
| Aryx Enterprise, per its design |
| Classify data |
| Governed tags |
| Workspace classification tags, seeded from catalog metadata (proposed) |
| Rows and columns a principal may read |
| ABAC policies, row filters, column masks |
| Relies on the catalog |
| Declared purpose per request |
| Not described in the pages reviewed |
| Checked before any fetch |
| Volume cap per identity |
| Not described in the pages reviewed |
| k answers of at most r records |
| Treatment of released data |
| Not described in the pages reviewed |
| Wrapped under customer-owned keys, short-lived |
| Audit |
| Audit logging for tag and policy operations |
| Decision log of allow or deny, purpose and record counts |
How they connect (design proposal). Seed each workspace from catalog metadata and governed tags so one classification serves both layers. Have the router fetch under a per-request, least-privilege identity so the catalog’s row filters, column masks and audit apply to the router’s own reads. Reconcile the router’s decision log with the catalog’s audit log. The sources reviewed do not describe this integration, so treat it as a design to validate in a pilot.

Using both. Against the catalog alone, a stolen token is bounded by what its principal’s policies allow, and the pages reviewed describe no per-identity volume cap. Routing through Aryx adds the declared purpose, the cap and the wrap. If agents can also reach the catalog directly, only the catalog’s policies apply to those requests, so close direct paths for agent identities.

### 14 Production architecture: gateways and the headless layer

A production deployment has more than a model and a database. Three gateways commonly sit in front of the data: an agent gateway, an LLM gateway and an MCP gateway. Each answers a different question, and none of them decides which records a request may see. That decision belongs to the headless layer, placed last on the path to the data. The placement is a design recommendation, and products often combine these functions, so map the questions to your stack rather than counting boxes.

| Layer |
| Question it answers |
| What it cannot see |
| Agent gateway |
| Which agent is acting, for whom, and with what delegated authority? |
| The records behind a tool call |
| LLM gateway |
| Which model gets this prompt, and does the prompt or output break a content or budget rule? |
| Which records a tool will return later |
| MCP gateway |
| Is this tool registered, may this caller use it, and are the arguments well formed? |
| What data the tool’s backend will release |
| Aryx router |
| Is this declared purpose allowed for this identity, on these entities, within the caps, and is the pattern normal? |
| Prompts and model reasoning |
Where gateways stop. Gateways enforce identity, tool allowlists, rate limits and content rules, and they should stay. The gaps below are what a valid, authorized, in-limit request can still take, which is the case a stolen token creates.

Figure 14: Production stack: gateways in front, Aryx last.

| Gap |
| Why a gateway misses it |
| What the headless layer does |
| Authorized but excessive |
| The gateway checks the caller and the tool, not the records the tool returns |
| Caps answers per identity ( k ) and records per answer ( r ), so the ceiling is k ×× r |
| Throttles count calls, not data |
| A rate limit allows a few large or slow calls that together move the whole store |
| Limits the volume of data released, by entity sensitivity, across the identity’s history |
| Tool-level view |
| The gateway sees a tool name such as query , not which entities or fields the call touches |
| The ontology tags entities and fields; an untagged field is denied |
| Standing backend credentials |
| The backend holds a long-lived credential, and a call made directly with a stolen token never passes the gateway |
| Sources accept only the router’s per-fetch, read-only access, so no standing path exists |
| Schema drift |
| A new column becomes reachable as soon as the backend exposes it |
| The workspace denies new fields until their owner tags them |
| Plaintext release |
| Approved results return in the clear and keep their value if copied |
| Answers are wrapped with the customer’s key and expire |
| Purpose |
| The gateway knows who and which tool, not why |
| Every request declares a purpose from an approved catalog, and the router checks it against the entities |
The Drift case shows the first and fourth rows: stolen tokens were used against the data store itself, where a gateway in front of your own agents sees nothing. If your gateways or catalog already enforce record caps and entity-level tags, you have built part of this layer. The test is whether a stolen, in-policy token still ends at a bounded answer.

A stolen token, layer by layer. The diagram follows one in-policy token down the stack. Each gateway and the orchestrator’s policies remove a class of misuse, and each leaves a case that is valid as written. Those cases are what reach the data, so the router must bound them.

Figure 15: A stolen token, layer by layer: what stops, what leaks.

The orchestrator row covers workflow rules, approvals and step limits in the agent framework. They govern what an agent does, not how much data a legitimate step returns. The rows describe typical gateway functions; your products may enforce more, so mark any leak your stack already closes.

Residual risk and containment. The router is also a target, and a bounded answer can still be too large for some data. These are the residual risks and their containment.

Figure 16: The final frontier: residual risk and containment.

The collusion and cross-identity items are design ideas to test in the pilot. No detection rates for them have been published.

One request through the stack.

1. 
The user or app calls an agent through the agent gateway, which authenticates the caller and attaches the agent’s delegated identity.

2. 
The agent runtime sends prompts through the LLM gateway, which routes, filters and budgets them.

3. 
The model proposes a tool call. The runtime sends it through the MCP gateway, which checks the registry and the caller’s right to use that tool.

4. 
The MCP gateway forwards the data request to Aryx with the agent identity and a declared purpose. It holds no source credentials.

5. 
Aryx checks purpose, scope and caps, fetches the minimum records, wraps them with the customer’s key service, logs the decision and scores the pattern.

6. 
The wrapped answer returns along the same path, and the LLM gateway can filter it before the model sees it.

The model must not pick the purpose. A prompt-injected model could declare any purpose it likes. Bind the purpose to the agent’s registered role at the agent gateway, so the model chooses only among tools it is allowed to call. This is a design rule for the pilot to test.

Figure 17: Zones: what each runs, holds and cannot do.

Signals flow downstream. The gateways can pass session and trace identifiers, and flags such as a suspected prompt injection, to the router. Aryx can fold them into the anomaly score, so a flagged session meets tighter caps before any record moves.

Production checklist.

• 
Fail closed at every hop. If any gateway or the router is down, nothing opens.

• 
Carry one identity end to end. Propagate the agent identity; do not mint a new one at each layer.

• 
Close the bypass. Network policy must stop agent and MCP backends from reaching the sources directly.

• 
Run the router stateless and replicated, with a durable decision log, and measure its latency in the pilot.

• 
Correlate logs. One trace ID across the gateways, router and key service lets a reviewer replay an incident.

• 
Review the policy skill like code. Version it, test it and gate releases on the tests.

• 
Test the failure. Stop the router in staging and confirm no request returns data.

### 15 Adjacent technology

What is distinct is the combination: business-level scope, a verified purpose and a release budget per principal, enforced at one point before data moves. Each adjacent technology does part of this. The rows describe typical design intent, not a product review, and vendors may have added more.

| Technology |
| Designed to decide |
| Not necessarily designed to decide |
| Relationship |
| API gateway |
| Who may call which endpoint, and how often |
| Which business entities and fields a response may contain, and how much one principal has received over time |
| Stays in front |
| MCP gateway |
| Which tools exist, who may call them, and whether arguments are well formed |
| Business meaning, permitted relationships and the data actually released. The ontology owners set those and the router enforces them |
| Stays; forwards data requests to the router |
| Data catalog |
| What data exists, who owns it and how it is classified |
| What each answer contains. Here the catalog’s definitions and relationships shape what an agent receives |
| Supplies tags and definitions to the workspaces |
| GraphRAG |
| Which connected knowledge is relevant to a question |
| Whether this requester may have it for this purpose, and how much. Its graph is usually a standing copy |
| Can sit behind the router as one source |
| Data virtualization |
| How to answer one query across many sources without copying |
| Purpose, a budget per principal, and protection of the released answer |
| Can serve as the fetch layer |
| IAM, PAM, DLP, Zero Trust and database-native controls |
| Authentication, privileged sessions, egress inspection, per-request verifica-tion, row and column security |
| Cumulative, purpose-bound release at business level |
| Complementary: the layer depends on them and replaces none |
Policy engines are compared in the threat-model section.

### 16 Crypto-agility for released answers

Wrapping released answers at the policy decision point makes the algorithm for confidential delivery an operational setting. It protects answers between the router and the authorized consumer. It does not protect the source databases, and it does not migrate certificates or signatures.

What expires. An access token expires, and so does a grant to decrypt at the key service. Captured ciphertext does not expire: an adversary can keep it indefinitely. In this paper “short-lived” refers to the grant to decrypt, never to the ciphertext. If the key-establishment algorithm that protects the wrap is later broken, a stored answer can be read. The defenses are post-quantum key establishment for the wrap and a small captured volume.

Three cryptographic functions. They migrate on different timelines and fail in different ways.

Figure 18: Cryptography versus architecture: two questions.

| Function |
| Role in a wrapped answer |
| NIST post-quantum standard |
| What a quantum break means |
| Key establishment |
| Delivers the data key to the authorized recipient |
| FIPS 203 (ML-KEM) |
| Stored ciphertext becomes readable: the harvest-now, decrypt-later case |
| Digital signature |
| Proves the answer and the policy came from the router |
| FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA) |
| Future forgery, not disclosure of past answers |
| Symmetric encryption |
| Encrypts the answer body |
| None; existing symmetric algorithms |
| Not part of the public-key deprecation. NIST IR 8547 retires only a few 112-bit symmetric standards, in 2030, and does not expect to move away from the other approved symmetric algorithms (sections 2.1.3 and 4.1.3). SP 800-131A Rev. 2 is final; the Rev. 3 draft of October 2024 is the latest version found |
FIPS 203, 204 and 205 took effect on 14 August 2024 [29–31]. NIST has also selected HQC as a further key-encapsulation mechanism and Falcon as a further signature, with standardization under way [28].

Key management.

• 
Ownership: the customer owns the wrapping keys.

• 
Location: an external key service or hardware security module, never the router.

• 
Recipient authorization: the key service unwraps only for the principal named in the approved decision, and only during the grant window.

• 
Lifecycle: a data key per answer, rotation of wrapping keys, revocation and destruction, with algorithms set in configuration.

Where plaintext exists. In the source systems; in router memory between fetch and wrap; and at the consumer after decryption, which includes agent memory, the model context and any downstream log or cache. A hosted model provider is part of that last location.

Data at rest. Protecting delivered answers does not protect the underlying databases. They keep their own encryption and their own migration timeline.

Agility has dependencies. An algorithm set in configuration is only a start. The router, the key service, consumer libraries, protocols and key formats must all support the new profile, and every consumer must be able to decrypt it.

Harvest now, decrypt later. Minimization limits how much can be captured. Cryptography separately decides whether the captured data can be read. Even if captured ciphertext is eventually decrypted, the amount captured was limited by the release architecture.

Standards guidance. OMB M-26-15 (June 2026) sets out three expectations: algorithm choice belongs in external configuration, not compiled binaries; devices should be configurable to use only acceptable algorithms, to avoid downgrade attacks; and a cryptographic bill of materials should be fed by automated inventory [34]. It sets an objective to mitigate as much quantum risk as feasible by 31 December 2030, with key establishment on high-value and high-impact systems in 2028 through 2030, signatures in 2031 and remaining systems by 2035. A sealed policy skill that sits outside the binary and picks the treatment per answer fits that direction. This mapping is our reading, not a claim made by the memo.

Platform support. Support is uneven, so the router should keep wrap and unwrap behind its own service boundary.

| Platform |
| Post-quantum key support (December 2026) |
| AWS KMS |
| ML-KEM and ML-DSA keys; ML-DSA and ML-KEM keys are created and protected in FIPS 140-3 Level 3 HSMs; post-quantum TLS is a separate setting that protects requests to KMS [2] |
| Google Cloud KMS |
| ML-DSA, SLH-DSA and ML-KEM announced as generally available on 28 July 2026 [14] |
| Azure Key Vault |
| No ML-KEM or ML-DSA key types on the Key Vault and Managed HSM key-type pages [26] |
On the wire, Cloudflare reports hybrid ML-KEM key agreement at well over 60% of human-generated TLS traffic in February 2026 [9]. The IETF published the hybrid groups X25519MLKEM768, SecP256r1MLKEM768 and SecP384r1MLKEM1024 for TLS 1.3 as RFC 10024 in August 2026 [23].

Limits of wrapping. A wrapped answer is unreadable to an interceptor who cannot break the key path, and post-quantum key establishment is what keeps that true against later decryption. Expiring the grant to decrypt stops later use of a stolen copy through the key service; it does not make captured ciphertext expire. Wrapping does nothing against a stolen identity or an endpoint that already holds plaintext. The signature on each answer is the slow layer: a classical signature stays forgeable once its key can be broken, and M-26-15 defers signatures to 2031. Pair short answer lifetimes with a plan for hybrid or post-quantum signatures, and let data lifetime, not the arrival date of a quantum computer, rank what migrates first.

### 17 Threat model, limits and objections

A headless router shrinks the exposure radius of a stolen identity; it does not remove the identity problem, and it adds a component that must be defended.

| Threat |
| What the pattern does |
| What remains |
| Stolen token or compromised service account |
| Limits it to k answers of at most r records each before cutoff |
| Whatever those answers contain; identity controls still matter |
| Over-reaching agent |
| Purpose and scope are checked per question, so the agent cannot walk the warehouse |
| A well-formed question can still return sensitive records within its slice |
| Count-then-export pattern |
| Request-path monitoring can trigger ear-lier cutoff |
| Detection is not guaranteed |
| Compromised router |
| Stores no data and holds no standing source credentials |
| It remains a high-value target and a single point of failure |
| Interception of released answers |
| Short-lived wrap under customer-owned keys |
| Does not help against an endpoint that holds plaintext |
| Colluding or multiple identities |
| Per-identity caps apply to each |
| Aggregation across identities is unad-dressed by the evidence reviewed |
Evidence gaps. No source reviewed shows whether per-identity caps hold against many colluding identities. Nothing quantifies policy error, ontology drift, utility lost to caps, or the latency of an added policy hop. Differential-privacy budgets are a formal alternative for bounding aggregate leakage. PINQ already enforced a privacy allotment per analyst in a thin layer in front of existing data sources [25]; the wider accounting literature was not reviewed here. Research on retrieval-augmented systems shows the exposure is real: a November 2024 arXiv preprint (revised August 2025), with no venue listed on its page, reports that its attack extracts over 70% of the knowledge base in applications built on OpenAI’s GPTs and ByteDance’s Coze with basic protections in place, and its abstract names no rate limits [21].

Policy engines. Open Policy Agent evaluates each query’s input against policies and data and returns a decision, and OpenFGA answers whether a user has a relation to an object; the pages reviewed describe no cumulative limit on what a permitted identity can extract [36, 37]. Auth0’s guidance for retrieval-augmented generation filters documents by permission before they reach the model [5]. In Cerbos’s retrieval recipe the policy decision point returns a query plan that the application converts into a metadata filter on the vector-store query, so only permitted documents are retrieved; Cerbos also markets authorization for MCP tools [7].

Existing vendor coverage. Immuta’s Agentic Data Access gives each agent its own identity, evaluates who is acting, for whom, on what data and why, and grants temporary access in the underlying data platform [20]. Trust3 AI, from Privacera, describes purpose-based and fine-grained access control enforced at the source with just-in-time, auto-expiring grants [47]. Denodo describes runtime row-level security, masking and identity-aware policies, and has offered MCP support through its AI SDK since July 2025 [12]. Trino’s file-based access control applies row filters and column masks by user, role or group [46]. Oracle’s Deep Data Security applies row, column and cell-level controls to agents [38]. AWS’s TOLAP wraps the data source so policy is applied where the data originates, and can cap the size of a single result set; that cap limits one call, not the total across calls [1]. In the pages read, none describes a limit that accumulates per principal across calls.

Purpose checks, per-result caps and agent-specific access are therefore not new on their own. This paper combines a workspace per business question as the lens, a purpose assigned by a workflow system, and a budget of answers and records per principal, enforced at the router and again at the key service. That combination is proposed, not shown to be unique. The review read vendor pages, not product behavior, and a feature missing from a page is not proof that the product lacks it.

### 18 Control mapping

Each property of the headless pattern maps to a published principle or control. Rows marked inference are our mapping, not language in the standard.

| Headless property |
| Supporting control or principle |
| Basis |
| Every request mediated |
| Saltzer and Schroeder complete mediation; SP 800-207 policy enforcement point |
| Stated in source |
| Scoped release of minimum records |
| Least privilege: SP 800-53 AC-6; Saltzer and Schroeder |
| Stated in source |
| Declared purpose checked before release |
| SP 800-162 attribute-based access control; AC-23 authorization before data mining |
| Inference: purpose encoded as an attribute |
| Caps on records and answers per identity |
| AC-23: limit query number and frequency |
| Stated in the control’s discussion text |
| Atypical-query alerting |
| AC-23: notify personnel of atypical queries; AU-12 audit record generation |
| Stated in the control’s discussion text |
| Fail closed when policy cannot be evaluated |
| Saltzer and Schroeder fail-safe defaults |
| Stated in source |
| Wrapped, short-lived answers |
| SC-13 cryptographic protection; SC-12 key establishment and management; AC-23 limits on response types |
| Inference |
| Algorithm swap without redesign |
| OMB M-26-15 external configuration |
| Stated in source |
| Data categorization before release |
| OMB M-22-09 data pillar |
| Stated in source |
NIST SP 800-162’s abstract defines attribute-based access control as authorization decided from attributes of the subject, the object and the requested operation, and in some cases environmental conditions; the abstract does not mention purpose, and the full text was not searched for it [18].

### 19 Four industry illustrations

Each row shows the same pattern: the agent’s task, an assumed baseline role, what the lens would release, what stays out and what risk remains. They are illustrations, not deployed cases.

| Industry |
| Agent task |
| Assumed baseline access |
| Proposed release |
| Excluded |
| Remaining risk |
| Banking |
| Suspicious transaction review |
| An analyst role over a whole book of accounts |
| The assigned case, its accounts and permitted attributes |
| Unrelated accounts and customers |
| Linked-party data inside the case is still sensitive |
| Insurance |
| Claim eligibility |
| A claims role over all claims and policies |
| The assigned claim and the relevant coverage terms |
| Unrelated medical and personal data |
| Medical detail inside the claim itself |
| Manufacturing |
| Defective component investigation |
| An engineering role over product and supplier data |
| The specified product, component, batch and quality records |
| Unrelated designs; supplier bank details and commercial terms |
| Design detail of the component under investigation |
| Defense |
| Mission information assembly |
| A role inside one accredited enclave |
| The authorized mission, by need-to-know |
| Other missions and compartments |
| It does not replace accredited classification or cross-domain controls; combined releasable items can be more sensitive than each alone |

### 20 Evaluation: testable claims

The security claims were tested only in a synthetic prototype pilot, reported after the table below; none has been measured on a production system. Each is stated below with its metric, its baseline and the result that would refute it.

| Claim |
| Metric |
| Baseline |
| Refuted if |
| Exposure-radius reduction |
| Records, fields, bytes and sensitivity-weighted exposure taken by one compromised identity running a fixed attack script |
| The same identity and script under existing controls, without the router |
| Exposure is not materially lower, or the script finds a path around the router |
| Business utility |
| Task completion rate and answer quality with bounded answers |
| The same tasks with baseline access |
| Tasks fail, or caps must rise until the bound means little |
| Performance overhead |
| Added mediation latency at P50, P95 and P99 |
| Direct query to the source |
| Overhead exceeds the task’s latency budget |
| Authorization correctness |
| False permits and false denials on a labelled request set |
| Ground-truth labels |
| Any false permit on high-sensitivity data, or false denials that block work |
| Concurrent extraction |
| Cumulative exposure across concurrent sessions, several agents of one principal, and colluding principals |
| The ceiling the envelope computes |
| Measured exposure exceeds the ceiling |
| Resilience |
| What is released during failover, restart, policy change and a counter-store outage |
| The fail-closed specification |
| Any release during an outage, or a budget reset by a restart |
| Crypto-agility |
| Interoperability and performance across supported profiles, and time to switch |
| The current profile |
| A consumer cannot decrypt after a switch, or the switch needs a code change |
The utility test matters as much as the exposure test. A bound that makes the agent useless will be raised or bypassed.

Figure 19: Exposure versus utility (conceptual).

#### 20.1 Prototype pilot on synthetic data

We built a single-process reference prototype of the pattern (not the Aryx product) and ran it on synthetic data: 1,000 accounts and 100,000 conversation records, 2,016 of them containing secrets, in an SQLite source. The attack is the Drift pattern: count every object, bulk export, then search the export for secrets. Latency is in-process with no network hop, and counters are held in SQLite. Every figure is from one run on one machine.

Table 1: Pilot results, synthetic data, one run.

| Test (synthetic pilot) |
| Without the control |
| With the control |
| Drift replay: records taken |
| 101,000 |
| 400 (500 with monitoring off) |
| Drift replay: secrets taken |
| 2,016 |
| 0 |
| 30-day slow pull: records taken |
| 15,000 |
| 2,000 (with 30-day cap) |
| Latency p50 / p95 / p99 (ms) |
| 0.020 / 0.023 / 0.040 (direct) |
| 0.121 / 0.214 / 0.320 (durable counters) |
| False permits / false denials, 10,000 requests |
| not applicable |
| 0 / 0 |
| Task completion, k = 10, r = 50 |
| not applicable |
| 99.9% |
Exposure. Under a baseline role with read access to every table, the replay obtained 101,000 records, 21.2 MB and all 2,016 secret-bearing rows. Through the router with k = 10 answers and r = 50 records, the count request and the bulk export were denied, the secret field was refused, and a breadth alert blocked the identity at the eighth distinct account: 400 records (0.4% of conversations) and no secrets. With pattern monitoring switched off, the haul was exactly the 500-record ceiling.

Slow pull. An attacker who spaces ten answers a day two hours apart evades the breadth alert. Over 30 days that yielded 15,000 records without a long-horizon cap and 2,000 with a 2,000-record 30-day cap. Pattern monitoring is therefore not a bound; the long-horizon budget is.

Figure 20: Records taken by one stolen identity.

Many principals. Twenty principals with separate owners obtained 10,000 records with monitoring off, equal to the computed ceiling of the sum of budgets, and 8,000 with monitoring on. Twenty principals under one owner obtained 500, because the owner-level cap applies.

Latency. Over 4,000 requests (p50, p95, p99): a direct query 0.020, 0.023, 0.040 ms; the router with in-memory counters 0.044, 0.064, 0.075 ms; the router with durable counters 0.121, 0.214, 0.320 ms. These exclude any network hop and are lower bounds for a deployed system.

Authorization correctness. Against an independent specification oracle on 10,000 labelled requests, the router made 0 false permits and 0 false denials. The test detects faults: removing the tag check caused 192 false permits, removing both field checks 447, failing open on a counter outage 216, and an off-by-one on r 92. Removing only the purpose-field check caused none, because the tag check also stops those requests; the two controls are redundant.

Resilience. During a counter-store outage, 100 requests released nothing, and a router restart did not reset the budget.

Utility. For 1,000 simulated tasks (200 principals, five tasks each; 70% need 1 to 30 records, 20% need 31 to 50, 10% need 51 to 150), completion was 99.9% at k = 10, r = 50; 95.5% at k = 10, r = 25; 88.6% at k = 5, r = 50; and 61.1% at k = 10, r = 10. Ceilings were 500, 250, 250 and 100 records a day. Tighter caps lower the ceiling and the completion rate together.

Limits of the pilot. This is a synthetic prototype by the author, not the Aryx product and not a production system. The oracle was written by the same author, so the test checks the implementation against the specification, not the specification against reality. The pilot does not measure network latency, policy error on real mappings, adaptive adversaries, or inference from released records. Code and results will be archived with the paper.

### 21 Adoption roadmap

A four-phase rollout keeps the pilot small and proves each control before the next one depends on it.

Figure 21: Adoption roadmap: four phases, four gates.

Each gate is a test the team can run before widening scope. The count-then-export test replays the Drift pattern: a count of every object followed by a bulk pull, which the caps and alerting should stop.

### 22 Related work and the novelty boundary

Most of the parts are established. The proposed contribution is their combination for agentic data access, and the novelty review is partial: it read vendor pages and a sample of the research literature, not an exhaustive survey.

| Idea |
| Established source |
| How this paper uses it |
| Least privilege, complete mediation, fail-safe defaults |
| Saltzer and Schroeder, 1975 [44] |
| Design principles of the router |
| Reference monitor |
| Anderson, 1972 [3] |
| The router is a reference monitor for data release: it must be invoked on every access, resist tampering and stay small enough to verify |
| Purpose-based access control |
| Byun and Li, 2008 [6], following work on Hippocratic databases |
| Purpose as a condition of access. This paper binds it to a workflow and adds a budget |
| Inference control and query auditing |
| Dinur and Nissim, 2003 [13] |
| Why a record cap is not an information bound: enough accurate answers allow reconstruction |
| Privacy budgets |
| Differential privacy; PINQ [25] |
| A formal cumulative budget on information. The envelope budgets records, which is simpler and weaker |
| Attribute-based access control and zero trust |
| NIST SP 800-162 and SP 800-207 [18, 43] |
| The policy model and the enforcement point |
| Ontology-based data access, semantic layers and MCP mediation |
| Controlled query evaluation over ontologies [8, 10]; semantic layers with runtime policy and MCP (for example Denodo [12]); agent data-access products (Immuta, Trust3 AI, Oracle, AWS TOLAP) |
| Policy-protected ontology-mediated query answering is established. The lens adds a workspace per business question, with caps and purposes bound to it. Not exhaustively reviewed |
Novelty boundary.

• 
Established: the principles above, the post-quantum standards, the documented breaches, purpose-based access control, per-analyst privacy budgets, controlled query evaluation over ontologies, and result limits at the data boundary.

• 
Proposed combination: a workspace per business question as the lens, a workflow-verified purpose, an exposure envelope per principal, two gates and a wrapped release, at one mediation point.

• 
Original hypotheses, untested: that business-driven adoption yields a security dividend; that each envelope dimension can be enforced independently; that semantic exposure radius is a usable measure; and that a low-exposure, high-utility region exists for common workloads.

The review found prior art for parts of the combination; it does not show the combination to be unique.

### 23 Conclusion

The protection that matters most is the one that works after an outer gate has failed. Standing tokens, not broken ciphers, drove the mass exfiltration on record, so the most valuable control is removing standing rights: short-lived, purpose-bound answers with record caps and per-identity budgets.

The quantum clock changes the order of work, not the principle. Data lifetime, not the arrival of a capable machine, should rank what migrates first, because the 2030 deprecation date falls inside the window in which long-lived records can be harvested. Crypto-agility at the release point helps with confidentiality; signatures remain the slowest layer.

Three actions to start: inventory the agent and service identities that can reach central stores, put one high-risk agent use case behind a request-time purpose and scope check, and set an algorithm-in-configuration requirement for anything that wraps released data.

Adopt the architecture because agents need it; keep it because it bounds the loss when another control fails. Both claims stay hypotheses until they are measured against a real baseline.

Identity guards the door. The router guards the diamonds.

Competing interests. The author is founder and CEO of Giggso Inc., which develops the Aryx reference implementation described in this paper.
