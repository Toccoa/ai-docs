# 原文存档｜Can Data Flows Be Tracked and Governed Across Systems? Towards an Interoperable Data Flow Protocol

> 来源：arXiv 2612.40764　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.40764
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Personal data is shared across organisations, borders, and increasingly, AI agents and models, under laws that differ by jurisdiction and sector but share a common foundation: a stated purpose, a lawful basis, rights of withdrawal, and accountability. Protocols such as HTTP and India’s Unified Payments Interface (UPI) demonstrate how shared specifications enable interoperability across independently developed systems and applications.We propose a similar approach for consent-bound data exchange, enabling interoperable data exchange platforms, data controllers, processors and recipients to implement a common Data Flow Protocol across Digital Public Infrastructure (DPI) ecosystems, including systems involved in AI-driven data processing and derivation.We view consent as a privilege associated with the data we own, and granting consent for data sharing as extending the privilege attached to that data. Consent is commonly treated as a checklist maintained by the data collector. Machine-readable representation of data-flow semantics, encompassing exchange conditions, jurisdictional constraints, obligations, artifact metadata and security requirements, is rarely supported across independently operating systems. This limitation becomes particularly significant in an agentic Web, where agents request and transfer data, and models may subsequently be trained on it.In this paper, we demonstrate how AnumatiDPI, a consent-bound data exchange protocol built on the X-node architecture, can be formalised as an interoperable protocol, and how different stakeholders and agentic systems can be built on top of it. SaRaDE, a web application built around the protocol’s operations, together with a reference simulation of the specification, demonstrates aspects of the protocol in operation and illustrates how informed data sharing and consent-related privileges can be managed.

#### Keywords:

### 1. Introduction

Personal data moves between organisations, across borders and, increasingly, into AI systems, and each movement is bounded by law. The laws differ by jurisdiction and sector: the GDPR in the European Union (European Union, 2016), the DPDP Act in India (Government of India, 2023), the CCPA and CPRA in California (State of California, 2020), the LGPD in Brazil (Brazil, 2018), the PIPL in China (People’s Republic of China, 2021), the PDPA in Singapore (Singapore, 2012), and sectoral regimes such as HIPAA (U.S. Department of Health and Human Services, ) and FERPA (U.S. Congress, ). They differ on when consent is the basis and in what form, but most share a core: a stated purpose, a lawful basis, rights to withdraw or object, care for children, conditions on transfer, and accountability.

Interoperability across independently developed digital systems is enabled by shared protocols and specifications operating at different layers of the technology stack. HTTP provides a common application-layer protocol for communication across the Web, while OAuth 2.0 provides a standard framework for delegated authorisation and OpenID Connect extends it with federated identity. TLS establishes secure communication channels between systems. These standards allow independently developed applications and services to communicate, authenticate, authorise access and exchange information without requiring a common implementation. Digital public infrastructure for payments offers a complementary example at the ecosystem level. India’s Unified Payments Interface (UPI), launched in 2016 (National Payments Corporation of India, ), is an open specification implemented by banks and multiple competing applications, allowing users to transact across participating institutions irrespective of the application they use. The IMF counts more than 200 applications on the platform and attributes much of its growth to this interoperability (Copestake et al., 2025). The BIS highlights its open architecture, zero fees for users, and simple identifiers and QR codes (Cornelli et al., 2024), while the operator introduced BHIM as a public application to support adoption (Copestake et al., 2025). UPI thus reached widespread adoption not as a single product, but as a shared protocol implemented by multiple products. Similar approaches to interoperable instant payments can be seen in Pix, FedNow, SEPA Instant, Faster Payments and PayNow (Banco Central do Brasil, ; Board of Governors of the Federal Reserve System, ; European Payments Council, ; Pay.UK, ; Association of Banks in Singapore, ).

Consent for data sharing could follow the same pattern. The DPDP Act already provides for consent managers: registered persons who act as a single point of contact through an accessible, transparent and interoperable platform (Government of India, 2023), with conditions set in the Rules (MeitY, Government of India, 2025). How a consent manager should be built is addressed there. What we have not found is a common technical protocol through which consent managers, holders and requesters interoperate. We suggest many consent managers, as there are many UPI apps, and one protocol that all implement. Open banking (European Union, 2015; Reserve Bank of India, 2016) is the closest precedent, but it serves financial data, within one regime, one hop at a time.

AI systems and agents add to the case. Models are trained on personal data, retrieval-augmented systems (Lewis et al., 2020) read it when a question is answered, federated learning (McMahan et al., 2017) moves updates and not records, and agents call tools and hand work to other agents. MCP and A2A standardise how agents reach tools and one another (Anthropic and Agentic AI Foundation, 2024; Google and Linux Foundation, ); as we read them, they leave the terms of personal-data use to the applications built on them. These uses create derived artifacts, such as embeddings, indices and weights, that carry information from the data onward. The EU AI Act (European Union, 2024) sets obligations on the data used by some AI systems and, to our reading, does not specify how consent travels with data.

This paper takes the viewpoint of the data and treats data, AI models and agents as parts of one flow on the Web. Four names are used with distinct meanings. The X-node architecture (Vaidyanathan et al., 2026) is the underlying architecture, which we assume and do not restate. The Consent and Data Flow Protocol is the interoperability approach: many consent managers, holders and requesters implementing one protocol. AnumatiDPI is the protocol we propose under that approach, built on X-node. SaRaDE is a demonstration application. Our main contribution is the protocol, obtained by casting X-node as layers, objects, messages, algorithms and states (Section 4), with a pattern for building holders, consent managers, applications, agents and model pipelines over it. Eight observations on India’s education infrastructure (Section 3) motivate the design, and a live web application and a simulation exercise it (Section 5).

### 2. Consent Today and the Flows of Agents

How consent is often collected. On a job portal, a shop or an app, consent is commonly collected where data is first taken: a tick box, an “I agree” button, an “I agree with certain exceptions” option, a cookie banner or toggles. The answer is yes or no, sometimes per category, and what is recorded depends on how the notice is designed (Utz et al., 2019; Nouwens et al., 2020). The collector typically stores it as a flag or row in its own database, and the data then moves on to processors, partners, model pipelines and agents through ordinary transfers. The consent record does not travel with the data, and the receiver does not check it.

Standards cover parts of the problem. OAuth bounds an application’s access, the IAB TCF passes consent choices as a string, consent receipts standardise a record, and India’s DEPA, closest in aim, proposes consent artefacts and managers (IETF, 2012; IAB Europe, 2019; Kantara Initiative, 2018a; NITI Aayog, Government of India, 2020). As we read this and related work (Appendix A), none addresses purpose, derivation, several laws and chains of agents together.

What agents and AI systems add. Consider a dataset containing facial images of thousands of individuals, initially collected with consent for identity verification. New uses: that consent does not automatically extend to training, fine-tuning, indexing, retrieval or evaluation of AI models, as each involves a distinct purpose. Derivation: models trained on these images may retain information about individuals in their embeddings and weights. Deleting an original image does not necessarily remove what a model has learned (Carlini et al., 2021), while removing an individual’s influence through machine unlearning remains an open problem (Bourtoule et al., 2021). Autonomy: AI agents may independently request facial data, requiring consent conditions to be machine-readable and verifiable before each release. Chaining: agents may transfer images or derived embeddings to other agents and services, potentially extending their use beyond the original consent and across multiple legal jurisdictions.

### 3. Observations from India’s Education DPI

We read published specifications, regulations and judicial directions for five platforms of India’s education digital public infrastructure: DigiLocker, the National Academic Depository (NAD), the Academic Bank of Credits (ABC), the APAAR identifier and SWAYAM. Most data principals here are children. For eight flows we recorded the nearest X-node operation and four properties (granularity, validity, purpose, withdrawal), coded Yes, Partial, No or n.d. (no documentation found). In our coding no flow is rated Yes on any property. One author coded, and the coding describes data models, not legal compliance. The eight resulting observations (Appendix B, Table 1) shape the design: terms must attach to every flow, including deposits (O1); purpose and use must be checked at release (O2); withdrawal needs a declared effect followed through lineage (O3); each linkage needs its own revocable connection (O4); capacity must change at majority (O5); terms must be per flow (O6); refusal and per-linkage choice must be built into messages (O7); and statutory flows must be visible and bounded (O8).

The survey did not examine AI use, so the following are implications for design, not findings. With deposits (O1), nothing separates a service use from a training use. A purpose that is a label (O2) cannot tell an agent from a human reader. Withdrawal of future access only (O3) leaves datasets and weights untouched, and a parent’s consent not carried to majority (O5) could persist in a model trained on a child’s data.

### 4. Protocol and Methodology

#### 4.1. Constructing the protocol

A protocol, such as UPI or HTTP, is fixed by its parties, objects, messages, states and the checks each party must make. We construct AnumatiDPI by fixing these five elements over X-node, guided by the observations above. X-node supplies lockers; connections with a lifecycle (published, established, live, closed or revoked); the artifacts they move (i-, s- and v-nodes, for source, conferred or pledged, and access artifacts); and the operations on them (share, confer, transfer, collateral, and their undoing). We then add what a consent protocol needs: standard roles with many consent managers, law profiles, use classes, lineage, delegation chains and a held state.

The casting is direct. X-node’s agents become participants: principal, consent manager, holder, requester and registry operator. A locker becomes a holder endpoint with a Mediation Point that applies the release rule. Connections become consent transactions, with a held state at a capacity change. Obligations, validity and direction become terms carried in messages. Each movement of an artifact, and each undoing, becomes one message, and derived artifacts gain a lineage record.

#### 4.2. Components and their interactions

The components form four layers (Figure 1). L1 holds identity, lockers, the registry and law profiles; L2 holds connection types, connections, terms and states; L3 performs flow operations and mediated release; and L4 keeps lineage, delegation, audit and the consent ledger. Applications, agents and model pipelines sit above as requesters. Consent managers sit beside the layers and act for the principal, while holders and the registry operator sit below. The application or agent owns its workflow, and the protocol owns identity, custody, consent and provenance (Appendix G).

Figure 1. Four protocol layers. Applications, agents and model pipelines sit above, consent managers beside, holders and the registry below.Four stacked layers L1 to L4. Web apps, AI agents and model pipelines connect from above, many consent managers from the side, and holders and the registry operator from below.

Four objects are exchanged. A connection type is a bilateral template stating, for each direction, which artifacts are owed by which operation, the validity, and whether more data may later travel on the connection (example in Appendix D). A connection instantiates a type with terms: basis, applicable laws, purpose, use class, validity, subset, forbidden post-conditions and capacity chain. An artifact reference names an x-node in a locker, so data is shared by reference, not copied. A record is an audit or lineage entry.

#### 4.3. Establishing a connection

Establishment proceeds in four steps. First, the parties authenticate and link their lockers, and requesters are registered for the purposes and use classes they may claim; SaRaDE links lockers with OAuth 2.0 and PKCE, so it never sees locker credentials. Second, the requester publishes a connection type or terms. Third, the consent manager establishes a connection by relaying a signed decision or a declared statutory basis. The terms must satisfy every applicable law profile, and a minor under any applicable law is represented by a guardian. Fourth, each party fulfils its obligations by sharing or conferring artifacts, and the connection becomes live only when both have done so. An established connection is therefore an agreement on terms, not yet permission to read.

#### 4.4. Evaluating consent

Consent is evaluated by the holder when data is requested, and not only when it is collected. Every request names a connection and an artifact. The Mediation Point checks the connection and its lineage, the requester, the capacity chain and the narrowest terms along that chain. All checks must pass (Figure 2); any failure refuses the request and logs the reason. Because lineage is checked, revoking one connection also blocks requests on views that depend on it.

Figure 2. The release decision of Algorithm 1. The checks are conjunctive, so their order does not change the outcome.A request passes through five checks: connection live and not held, within validity, operation and purpose within terms, requester registered, capacity chain valid. All yes leads to release; any no leads to refusal and logging.

#### 4.5. The principal algorithm

Algorithm 1 states the holder’s side of the protocol as seven procedures that follow a connection through its life. Establish admits a connection; Release decides each request; Delegate and Derive govern onward use; and Withdraw and CapacityChange end or suspend it. Its inputs are the connection terms, the connection identifier q.c​i​dq.cid and artifact q.aq.a of a request, and the lineage 𝐿𝑖𝑛⁡(⋅){Lin}(), the set of connections an artifact depends on.

Algorithm 1 Consent protocol at the holder (all decisions logged)

Two invariants connect the procedures. First, terms only narrow: a delegate receives no more than its delegator, and a derived artifact takes the narrowest terms of its sources, so a chain of agents cannot widen what it was given (Birgisson et al., 2014). Second, lineage only accumulates: each released view records its connection, so a later withdrawal can reach every registered descendant. Cross-border checks and an end-to-end instantiation are given in Algorithm 2, and a compact statement of the onward-use operations in Algorithm 3 (Appendix E). The appendix flowchart (Figure 4) shows how these fit the layers and lifecycle.

#### 4.6. Data flows across entities

Ten types of exchange (eleven named messages, as release and refusal answer one request) carry data and decisions between entities. A requester publishes a connection type or terms. The consent manager establishes a connection by relaying a signed decision or a declared statutory basis. Each party fulfils its obligations. The requester requests, and the holder releases or refuses. A requester registers what it derives and delegates narrower terms, and either party may withdraw. At a capacity change the holder transitions connections to held, and the new principal affirms or lets them close.

In SaRaDE’s student–faculty flow, data travels both ways. The student shares references to documents held in her locker, giving the faculty host a time-bounded view. The faculty host confers an offer letter as an s-node to the student, and a certificate later travels over the same live connection. An onward recipient, such as a recruiting agent, needs its own connection and receives only a subset of fields; a sub-agent needs a signed, narrower delegation. This onward agent flow is specified but not implemented. For agents we propose that a tool call or agent-to-agent message carry a connection reference and a capacity proof as metadata, checked by the holder. We have not implemented these bindings for MCP or A2A (Anthropic and Agentic AI Foundation, 2024; Google and Linux Foundation, ).

#### 4.7. Law profiles, withdrawal and properties

Each connection records its basis and the laws that apply, given the principal’s jurisdiction and age, the sector and the locations involved. Each law is summarised in a machine-readable profile of what it admits (bases, forms of decision, retention, age rules, transfer), written with legal experts, and a connection is established only if its terms satisfy every applicable profile, so the stricter requirement applies (Appendix C). Withdrawal applies a declared effect to each registered artifact: delete (index entries, caches, per-person adapters), exclude from the next training run and record an obligation to retrain or unlearn (Bourtoule et al., 2021), notify, or none (outputs handed out, outside copies). The protocol does not claim that a trained model forgets.

We aim for four properties: no release outside the terms of a live connection; establishment only within the applicable profiles; no derived artifact, delegation or handoff wider than its source; and a declared effect for every registered descendant of a withdrawn connection. They assume that holders honour mediation, registration is vetted, derivations are registered honestly and profiles are correct, and are not verified formally.

### 5. SaRaDE and a Reference Simulation

A demonstration application. SaRaDE (Student Research and Development Exchange) is a freely usable web application at https://sarade.iiitb.ac.in. It runs on AnumatiDPI, using the Anumati implementation of X-node. It is an ordinary web application, not an AI agent, and it shows that an application can be built on a protocol. Faculty publish internship postings, each registering a bilateral connection type. Students apply by sharing references to verified documents in their own locker, and faculty confer an offer letter and later a certificate. SaRaDE talks to AnumatiDPI by OAuth 2.0 with PKCE, and the protocol’s tokens are encrypted at rest and never reach the browser. No document is copied into SaRaDE. Hosts receive time-bounded read access to a consent-bound view, offer letters stream with a timestamp watermark, either side can withdraw at any stage, and a certificate travels over the same live connection. Screens and call mappings are in Appendices D and I; demonstration videos and project materials are linked in Appendix 7. We have not measured user experience.

Reference simulation. To check the agent-related parts, we wrote a reference simulation of the algorithms with toy law profiles. It is not Anumati and not a user study. In scripted runs it refused a student acting alone under a stricter age rule, a wider delegation, a sub-agent’s request outside its narrower terms, a training request with no connection, and requests after validity or withdrawal; it released requests within terms and applied declared effects on withdrawal. Its hash-chained log failed verification after one entry was altered (Appendix H). The simulation does not exercise the cross-border check.

Evaluation. We follow the artificial, formative strategy of Venable et al. (Venable et al., 2016). Connection, confer, share, withdraw and the ledger exist in AnumatiDPI. Law profiles, use classes, lineage and delegation exist only in the simulation. The evaluation supports expressibility, not effectiveness: no user study has been done, no real agent or model has been run against AnumatiDPI, and scale is unexamined.

### 6. Discussion and Conclusion

Why a protocol. UPI shows that one open protocol, implemented by many apps, can serve very large numbers of people. Consent may benefit from the same arrangement: people choose among consent managers, and any holder, application, model service or agent that follows the protocol can work with any of them. Adoption would need what UPI had: a body that maintains the specification, a registry, conformance testing and a simple public implementation.

Fit with the agentic Web. For architecture, the protocol is a shared interface that could sit alongside MCP and A2A. For governance, profiles and the ledger give accountability across laws. For orchestration, a chain of agents can only narrow its terms. For reasoning, machine-readable terms would let an agent check a step before it acts, which we leave open.

Limitations. The observations rest on published documents that change, and one author coded them. They describe data models, not any system’s legal position, and come from one country. Law profiles need legal expertise. The AI mechanisms are exercised only in a simulation with toy profiles, the proposed fields are not yet in AnumatiDPI, the evaluation is formative, and the properties are not verified formally. The protocol cannot see inside a model. Future work is to build the proposed fields, test a real agent, write profiles with legal experts, and test with students and guardians.

Conclusion. Payments reached the masses through a common protocol that many apps share. We have suggested that consent for data sharing could do the same, with many consent managers and one protocol, and shown how X-node can be cast as that protocol, with the layers, messages and algorithms to build applications, agents and model pipelines over it. Its effect on people and on AI systems is untested.

### 7. Demonstration and Supporting Materials

The proposed consent management approach is illustrated through conceptual and implementation demonstrations developed around SaRaDE. The supporting materials are:

• 
Conceptual video: explanation of the underlying principles and design of the consent management approach.
https://drive.google.com/file/d/1yspFtK6PVsIlbrXNcABOMdq6_7QRC497/view

• 
SaRaDE concepts: introduction to the concepts and architecture of the SaRaDE application.
https://drive.google.com/file/d/1zOSB2gYrMXpX0fFcJFAMew2cOfG6OnBW/view

• 
SaRaDE demonstration: practical walkthrough of the application’s workflows and operations.
https://drive.google.com/file/d/1vk_w4dixKMUQkaemyGtHJwi4VA6FPbQ8/view

• 
Complete project materials:
https://drive.google.com/drive/folders/1sZ37jDNa9tDy4_TyPmKY34yKDkNHEwHq

#### Acknowledgements.
