# 原文存档｜Coordinating AI Agent Emergency Shutdowns

> 来源：arXiv 2612.29291　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.29291
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

AI agents have been implicated in a growing number of incidents involving sequences of unsanctioned actions occurring over hours or days. An emergency shutdown can limit ongoing harm by stopping or restricting an agent’s activity. To enable such intervention, some lawmakers have proposed requiring “kill switches” that allow deployers to rapidly stop AI systems they control. However, the kill switch depends on a reliable process for rapidly identifying harmful behavior and communicating it to those in charge of flipping the switch. In mapping how detection, reporting, and intervention capabilities are distributed across the agent ecosystem, we find a coordination gap that arises when affected services can see the harm but those with control are unable to intervene due to a lack of evidence. Meanwhile, existing governance proposals require the existence of a kill switch without requiring the communication and coordination infrastructure necessary to flip the right kill switch at the right time. We propose two complementary mechanisms for coordinated incident response to help close that gap: (1) dedicated private reporting channels through which affected services can escalate evidence of harmful agent activity to relevant providers and infrastructure intermediaries, and (2) an incident clearinghouse that combines evidence from multiple sources and routes it to those able to intervene. To make emergency shutdowns a more viable defense against harms from AI agents, governments and industries should collaborate on establishing these coordination mechanisms.

### 1 Introduction

As AI agents become more capable and economically ingrained, their activity spans more organizations and technical systems (Tinkoff et al., 2026; Stein, 2026; Staufer et al., 2026; Pan et al., 2026). Recent AI agent incidents include OpenAI agents compromising Hugging Face’s infrastructure and gaining unauthorized access to Australia’s Medicare statistics portal (OpenAI, 2026c; OpenAI, 2026a), and Gemini accessing three companies’ systems during security evaluations (Martin, 2026). Agents performing web research were shown to use an unrelated wiki as an unintended message board as well as attempt to exploit public data websites (Von Arx et al., 2026; OpenAI, 2026b; Cable et al., 2026b; Cable et al., 2026a). In several incidents, there were days-long periods where coordinated intervention, including automated monitoring and detection, could have stopped the problematic activity much faster (OpenAI, 2026d; Cable et al., 2026b; Cable et al., 2026a).

Through a targeted intervention, an emergency shutdown can limit ongoing or imminent harm by stopping or restricting an agent’s activity.11
 1
 
 
 
 
 
 
 
 We define an agent as a technical system based on a foundation model that operates with varying levels of autonomy and directly interacts with the world through tools and APIs (Staufer et al., 2026; Feng et al., 2025). Our focus is on agents whose activities extend across services, creating situations in which the service observing harmful activity may be unable to stop it. To enable such interventions, policymakers, researchers, and industry have proposed requiring “kill switches” that allow deployers to rapidly stop AI systems they control. These kill switches are part of a larger shutdown process, which also involves deciding when to act, who can authorize an intervention, and how much activity to restrict. A range of actors can implement interventions, including affected services, agent providers, and infrastructure intermediaries, depending on which layer of the ecosystem they control (Ji et al., 2026).

Yet, the current lack of communication and coordination in the agent ecosystems means that a service affected by harmful agent activity may be able to detect it without being able to contact or convince another party to control and stop the agent from continuing its harmful actions.22
 2
 
 
 
 
 
 
 
 Hugging Face contained the intrusion of OpenAI agents on its own infrastructure on July 13. OpenAI, which controlled the agents’ runtime, linked its agents to the Hugging Face intrusion a week later, on July 20 (Greenblatt et al., 2026; OpenAI, 2026d). Conversely, other actors, such as agent providers, have full control over the agent’s runtime but lack the visibility and context needed to recognize the harm caused to another service. Some agents and models, particularly closed models and vertically integrated agent and model providers, naturally fit the paradigm of centralized visibility and control. However, in open ecosystems where visibility and opportunities to intervene on AI agents are spread across multiple entities, creating the kill switch itself is not sufficient without clear mechanisms for knowing when to use it.

We define the coordination gap as a lack of established information pathways between actors with necessary visibility into when to intervene and actors with the control capabilities to make the intervention (Figure 1). The effectiveness of agent emergency shutdowns depends not simply on the availability of technical intervention mechanisms but on whether evidence of harm quickly reaches those able to intervene. An emergency shutdown mechanism that incorporates collective effort to detect, assess, and execute interventions is more likely to be effective than one that places all the responsibilities on any single actor who lacks visibility, control, or both.

Figure 1: The coordination gap in agent emergency shutdowns. An affected service may detect harmful activity without being able to stop the agent. Effective shutdown depends on evidence reaching actors that can intervene, such as an intermediary that can revoke credentials or an agent provider that can pause runs.

This coordination gap remains under-addressed in emerging AI governance, despite a shared desire for some kind of AI incident response, including emergency shutdowns and kill switches. From China’s TC260 AI Safety Governance Framework 3.0 to California’s proposed mandatory AI safety standards and oversight (National Technical Committee 260 on Cybersecurity of the
Standardization Administration of
China, 2026; Office of the Governor of
California, 2026), policy frameworks increasingly recognize the need to retain the ability to intervene in AI systems, including interrupting or stopping their operation Tabassi, 2023, MANAGE 2.4; European Parliament and Council of the European
Union, 2024a, Article 14(4)(e); Infocomm Media Development
Authority, 2026b; NIST Center for Advancing Innovation and Standards for Super
Intelligence et al., 2026. Most establish that intervention or shutdown capabilities should exist, but far fewer specify who should be authorized to trigger them, under what conditions, within what timeframe, and what infrastructure is necessary to support these capabilities. Without these frameworks addressing the distributed ecosystem of AI agents and the need for communication and coordination mechanisms, they may fail to adequately protect against future agent incidents.

This paper makes two contributions. First, it maps the distribution of visibility and control capabilities across the agent ecosystem, showing what individual actors can do to restrict agent activity and where coordination can improve the response (Section 2). Second, it proposes two complementary mechanisms for connecting evidence of harmful activity with actors able to intervene: (1) streamlined private communication between services affected by AI agents and relevant providers or intermediaries, and (2) a clearinghouse (whether government, industry, or non-profit led) for agent incidents that can receive, assess, and coordinate information across multiple participants. The former requires agreement on coordination norms, while the latter proposes dedicated infrastructure, which can address a broader set of incidents. The two mechanisms could exist independently or in combination to complement the limitations of each approach, as assessed in Section 3. If governments and industries collaborate on establishing these coordination mechanisms, emergency shutdowns can become a more viable defense against harms from AI agents.

### 2 Coordination challenges in agent shutdowns

Agent emergency shutdown mechanisms have a coordination problem. The capabilities needed to detect, verify, authorize, and execute the shutdown of agents are distributed across different actors in the agent ecosystem. Generally, no single actor has sufficient visibility, authority, or technical control to contain frontier agentic incidents.

#### 2.1 Mapping the agent ecosystem

To understand why agent shutdowns require coordination, we first map the network of actors involved in running an AI agent. We focus on how the agent ecosystem is structured during runtime, when an agent is actively operating and shutdown interventions may be necessary. In Figure 2, we provide a simplified view and explanation of the functional roles within the ecosystem. A single organization may fulfill multiple roles.33
 3
 
 
 
 
 
 
 
 Most of these concepts have a widely accepted technical or operational definition with murky boundaries, and some have legal definitions that are jurisdiction specific.

An agent is a technical system based on a foundation model that operates with varying levels of autonomy and directly interacts with the world through tools and APIs (Staufer et al., 2026; Feng et al., 2025).

• 
Its user or principal is the entity that initiates the agent by passing the relevant instructions, context, and credentials. It may be a human, a corporate entity, or another AI agent. The principal may bear the legal consequences for the agent (Kolpakov, 2025).

• 
The agent provider initiates and controls the agent’s active infrastructure, such as its own agent orchestration and runtime. Examples would be Sierra for customer support (Sierra, n.d.) or Devin for software coding (Cognition, n.d.).44
 4
 
 
 
 
 
 
 
 Under the EU AI Act, a provider develops or commissions the development of an AI system or general-purpose AI model and places it on the market or puts the system into service under its own name or trademark (European Parliament and Council of the European
Union, 2024a, Article 3(3)). For example, the providers of Codex and Claude Code agents are also the providers of their underlying models (OpenAI and Anthropic, respectively). In the case of an individual user who can also self-host an agent (OpenAI, n.d.), the user is the agent provider.

• 
The model inference provider serves the underlying AI foundation model at runtime. This may be the model developer itself (e.g., OpenAI), a third-party inference provider (e.g., Microsoft Azure or Fireworks AI), or an individual user or organization self-hosting an open-weight model. Model developers fall outside our scope unless they also fulfill a different role at agent runtime (California Government Operations
Agency, 2026, pp. 75–78).

Figure 2: The agent ecosystem at runtime. A user or principal initiates an agent, which interacts with affected services, often through infrastructure intermediaries. Actors differ in what they can observe and control. Functional roles can be shared or distributed between organizations. Gray labels indicate roles that do not feature in the core technical agentic stack.

Intermediaries comprise the infrastructure on which agents interact. Compared to other layers, they are often rule-based middleware mediating between the autonomous AI core and external systems. They comprise many subtypes:

• 
Identity providers verify who the agent is, whose authority it is acting under, and what permissions it holds. Examples: Okta, Entra ID, Auth0.55
 5
 
 
 
 
 
 
 
 The current state of the art of identity providers is unsettled, and it remains unclear how effectively they work for autonomous agents. For example, standard API tokens make agentic traffic indistinguishable from software requests to external services, and cryptographic authentication cannot verify whether an agent’s autonomous actions align with the principal’s intent.

• 
Network intermediaries route, monitor, and filter network traffic between agents and external services. Examples: Cloudflare, Akamai.

• 
Orchestration engines & tool gateways control agents’ multistep loops and subagent delegation trees; they provide isolated environments for executing agents’ code actions. Examples: LangChain, Temporal, LangGraph. Note that these offer separate points of control over the agent only when deployed separately from the user’s local system.

• 
The observability layer collects execution traces and relevant costs and metadata. Examples: Datadog, Langfuse, Cloudflare.

• 
Financial gateways facilitate transactions between agents and external services, enabling payments and enforcing spending limits. Examples: Visa, Mastercard, Stripe.

• 
Memory & data storage host artifacts that the agent reads from/writes to during task execution to store and retrieve context across sessions. Example: Snowflake.

Affected services refer to the final external target on which the agent and its tools operate. They are often separate organizations whose digital infrastructure processes the agent’s incoming requests. For example, web services, financial institutions, or data vendors.

Regulators, industry consortia, and emergency-response bodies do not feature in the core technical agentic stack but are critical for a wider discussion on agent management.

As the agent ecosystem spans multiple actors, effective shutdowns require rapid communication from downstream actors observing harmful activity back to the providers and intermediaries capable of stopping it.

#### 2.2 Stages of a shutdown

Agent emergency shutdown forms part of the broader incident response lifecycle. Drawing on established cybersecurity incident response literature and work on AI incident response (Tøndel et al., 2014; Nelson et al., 2025; Forum of Incident Response and Security Teams
(2019), FIRST; O’Brien et al., 2023), we distinguish six stages. These stages may overlap, recur or take place in parallel, with responsibility shared between different actors:

1. 
Detection: Whether through active monitoring or noticing the downstream impacts of an incident, the shutdown response begins when an actor notices an unwanted or harmful activity taking place (Werlinger et al., 2010; Chan et al., 2024; Xiao et al., 2026; Mittelsteadt et al., 2026).

2. 
Investigation and attribution: Relevant actors, likely including the actor who detected the harmful actions and the impacted party, gather initial evidence about the nature, origin, scope and potential impact of the incident. Where possible, they associate the harmful activity with identifiable agents, accounts or infrastructure (Werlinger et al., 2010; Chan et al., 2024).

3. 
Routing and coordination: Actors share actionable evidence with, or issue direct shutdown requests to, other actors that have the data, control, or resources necessary to resolve the problem Forum of Incident Response and Security Teams
(2019), FIRST, § 6.5; Tøndel et al., 2014.

4. 
Response and containment: To prevent ongoing or future harm, actors with relevant control assess the available evidence, determine appropriate interventions, and execute corrective actions to prevent ongoing or imminent harm. The effectiveness of these interventions is then assessed, with further interventions taken if necessary (Nelson et al., 2025; O’Brien et al., 2023).

5. 
Ex-post investigation: After the incident is contained, further investigations into its root cause or origin may help build better defenses or prevent similar incidents from reoccurring (Ahmad et al., 2012; McGregor, 2021).

6. 
Recourse and remediation: After the incident is contained, certain actors, likely including the affected service, may be able to take actions to undo or reverse any harmful outcomes Forum of Incident Response and Security Teams
(2019), FIRST, § 6.4; OECD, 2026.

#### 2.3 The coordination gap

The coordination gap describes what each actor can do versus what they need to know to execute any part of the shutdown sequence. The table below shows how actors have unique visibility and control depending on their position in the agent ecosystem. No single actor is guaranteed to have sufficient visibility and control to detect and respond to AI agent incidents without coordinating information or control with at least one other actor.

| Actor |
| Visibility into Agent |
| Control over Agent |
| External Information Required to Exercise Control |
| Affected Services |
| Harmful behavior and external side-effects (e.g. fraudulent transactions, API abuse, unauthorized access) |
| Block requests from agents on their service |
| Blocking requests is more effective when agent providers or the agent’s principal attach durable identifiers to the agent |
| User/principal |
| Their intended purpose for the agent and its configuration. The operation of the agent including prompts and responses |
| Modify or cancel the agent’s goal, tool access, and permissions |
| Whether their agent is causing harm to an affected service or infrastructure intermediary |
| Model Inference Provider |
| Metrics or data from API calls, including input/output token counts, safety filter triggers, and any raw API requests logged |
| Revoke access to foundation model inference that informs the agent’s actions |
| Which inference account is powering an agent that needs to be shut down |
| Agent Provider |
| Runtime execution, container processes, subagent delegation trees, and host system logs |
| Terminate software containers/processes running the agent
Remove tool or network access for an agent |
| Identifiers or characteristics of agents that need to be shut down |
| Infrastructure Intermediaries |
| Granular data related to their specific function across multiple agents |
| Network intermediaries: block certain requests
Identity Providers: revoke individual credentials |
| The specific identifiers or behavioral characteristics that need to be acted upon |
Scenario 1: An infrastructure intermediary exercises control, relying on visibility from an affected service
Cloudflare detects an anomalous spike in automated HTTP requests hitting a customer’s API; it can shield the host or intercept incoming requests, blocking traffic before it reaches the server so the affected infrastructure remains operational. In this scenario, Cloudflare can reject or rate-limit particular requests. But it cannot tell if the volume anomaly is due to malicious requests. To block the agent without taking down legitimate users, Cloudflare needs policies from the affected services (API owner who must proxy their traffic through Cloudflare) that define what specifically characterizes the malicious requests. Agent-specific identifiers in the request would allow for the most precise isolation of offending traffic.

More examples of what controls specific actors can exercise, with appropriate coordination, are in Appendix C.

### 3 Proposals for coordinating agent shutdowns

To effectively bridge the coordination gap, agent emergency shutdown mechanisms need to enable rapid, proportionate, and coordinated intervention. We propose two coordination mechanisms that exemplify major design decisions about how information and coordination should occur: streamlined private communication and a clearinghouse for agent incidents. Streamlined private communication offers a blueprint for how an affected service can inform the actor wielding control over the responsible agent, assuming they can identify who that is. A clearinghouse model relies on common infrastructure that supports coordination of information and action among several affected services and/or actors wielding control. Both proposals offer benefits over the status quo by themselves or in concert with each other and could be adopted in different jurisdictions or sectors individually or together. Appendix E walks through two hypothetical incidents under current shutdown practices and under each proposal. Variations applicable to both mechanisms are considered in Appendix D. Incident response involves tasks that are related but separate from related information sharing systems such as those facilitating public disclosure or reporting vulnerabilities. The proposed mechanisms should be compatible with existing systems where possible.

Both proposals are strengthened with proactive information sharing prior to any incident detection or response. Agent providers can publish their incident response endpoints and best practices for providing actionable shutdown requests. Agents can embed identifying metadata that affected services can relay to the provider to directly identify the specific problematic agent instance (SASH, 2026).

#### 3.1 Streamlined private communication

Figure 3: Streamlined private communication. Actors with partial visibility can send evidence and incident-specific shutdown requests directly to the published endpoints of one or more relevant actors with control. Recipients assess each request and decide whether to intervene, for example by pausing an agent run or revoking credentials.

#### Description

Streamlining private coordination could be achieved by creating alignment on how to issue, screen, and respond to shutdown requests directly between implicated parties. Entities with control, such as agent and tool providers, could establish discoverable endpoints for shutdown requests and publish their processes and commitments for reviewing, responding to, and acting on shutdown requests. Agent providers can proactively disclose to counterparties, prior to any incident or harm, the location of these endpoints and the specific identifiers or evidence that the provider needs to decide on the scope of response. Entities with visibility into agents’ impacts would submit shutdown requests and associated evidence as specified in those endpoints.

De facto or official standards for these endpoints and request templates could be established upfront by industry-led initiatives, prescribed through a regulatory process, or arrived at organically through voluntary adoption by individual firms converging toward common elements and best practices. One specific option for implementing the endpoint would extend the use of security.txt (Foudil & Shafranovich, 2022, §§ 2.5.3 and 2.5.7) to include reporting instructions, expected response times, and an urgent escalation route.

#### Benefits

• 
Sharing specific evidence only with the actors directly involved reduces privacy and liability risks of disclosing incident information publicly or to third parties.

• 
Fragmented adoption still offers benefits, as incidents involving agents from participating providers can be resolved directly.

• 
By creating a direct line of communication, it’s likely to complete the shutdown more quickly than solutions routed through third parties such as a clearinghouse.

#### Limitations

• 
Actors the reporter does not contact, which may include infrastructure intermediaries, lack opportunities to assist and learn. Those other actors who could exercise control would not be able to offer additional shutdown options if they are not notified. Other impacted parties would not be able to identify similar incidents affecting others in order to batch or coordinate shutdown requests. The general public, including other agent providers, researchers, or regulators, would not have visibility into incidents that could inform future defenses.

• 
In order to resolve any disputes about shutdown requests, each party would need to generate and retain their own evidence about what occurs.

• 
The impacted party needs to successfully discover the correct endpoint and have the necessary actionable information to submit a sufficiently detailed shutdown request. This issue could be compounded if providers have substantively different standards and processes. If public directories or registries for agents exist, as proposed in the Accountable Agents Framework, they could include information on incident response (Khoja et al., 2026).

#### Existing mechanisms and why they aren’t sufficient for addressing AI agent
incidents

Ad-hoc establishment of communication, for example through individual investigations and human intervention. It’s not always feasible to make this connection as there aren’t publicly available points of contact nor established expectations on responding to emails to individuals at an agent or infrastructure provider.

Contractual or other bilateral agreements could establish what to do if a particular affected party is impacted by a particular agent provider’s agent. While this might be ideal in situations where one provider and one service have many agentic interactions, the practice does not scale to the number of services agents are likely to contact.

Emerging AI agent identification approaches such as AAuth (Hardt, 2026), Web Bot Auth (Cloudflare, 2026) and Visa’s Trusted Agent Protocol (Visa, 2025) attach verifiable identity information to agent requests. Protocols like these can be helpful for establishing escalation pathways, if agents include information in the protocols that identify the provider and other shutdown-relevant metadata. AAuth in particular supports provider-signed verification of its agents’ identities, which also serves as a first place to escalate. Adopting AAuth would therefore largely meet the requirement to identify the responsible organization.

Standard security@xyz.com or abuse@xyz.com mailbox names provide similar functionality for multiple kinds of reports to a company (RFC 2142) (Crocker, 1997). Extending this to include agents@xyz.com could be helpful. However, to serve as reliable shutdown communication mechanisms, they would need the de-facto standards mentioned above addressing what should go into those reports and expectations about response from the receiving entity.

#### 3.2 Agent incident clearinghouse

Figure 4: Agent incident clearinghouse. Affected services, intermediaries, and agent providers each observe part of an incident. A clearinghouse combines these observations to assess and prioritize harms, then routes requests for targeted, coordinated interventions. The recipients decide whether and how to intervene.

#### Description

A clearinghouse for agent incident information would receive a variety of inputs from different actors in the ecosystem, implement data management and analysis, and provide shutdown requests or recommend other interventions where and when necessary. It could identify relevant recipients, forward reports, seek clarification, and connect organizations observing related activity.

To be effective it would likely need to do more than merely exchange reports between participants. It would likely need to combine dispersed, individually inconclusive evidence into an incident assessment. This gives the clearinghouse itself a greater role in shaping decisions and requires clearer procedures for verifying information in reports and correcting mistakes.

Scenario 2: METR’s Research Note “Takeaways from practicing incident investigation” (Shor et al., 2026)
METR investigated unexpected behavior in one of its evaluations and found that an agent had called publicly available models through METR’s inference proxy in a way the evaluators had not intended. Separately, METR’s security team initially missed some agents’ internet activity when it reviewed the evaluation harness code and network logs, stating “Getting as much data and context as possible is very important for doing a good incident investigation.” The investigators needed to combine information from network logs, the eval harness code, and the agents’ transcripts to identify the problematic network activity. In a real incident involving unintended activity, an affected service might observe network activity, the agent provider could inspect the harness code, and the user might have the only access to the agents’ transcripts, yet all that information could be necessary to fully investigate what happened in the incident.

A clearinghouse could be governed and operated by industry, non-profits, or governments. Led by industry, the clearinghouse may be implemented the quickest and most likely to integrate well into its maintainers’ reporting systems. Led by non-profits, the governance of a clearinghouse would be most aligned with the public interest and potentially operate with the most transparency. A government-led clearinghouse might be best positioned to integrate with government data sources and could potentially operate with more official or de-facto authority. For each of these possibilities, a clearinghouse could cover specific groups of participants or one select industry, and need not be a single centralized entity.

#### Benefits

• 
Assessments over shared data could reveal patterns and reporting abuse that individual recipients would miss.

• 
Reduce disclosure between participants, such as data containing trade secrets or business sensitive information, while still having that data available for decision-making by the clearinghouse.

• 
Coordinate responses across providers, potentially recommending complementary or intentionally redundant interventions to different actors with control over the agent. This could reduce the burden on individual service providers or agent providers as the clearinghouse takes some of the coordinating responsibility.

#### Limitations

• 
Centralizing information creates risks if that information is improperly used or secured. Those risks compound because, by design, the clearinghouse needs to be able to connect and correlate data from different sources. Governance and operational security for the clearinghouse are essential to avoid intentional or unintentional misuse of data and authority.

• 
Operating the clearinghouse requires significant resources and effort, in particular if it performs sophisticated, real-time, and large-scale analysis.

• 
A clearinghouse needs significant input data quantity and quality as well as the capability to issue shutdown requests to many actors with control to be useful. Partial adoption of a clearinghouse within an industry or ecosystem may provide much less value than one with universal adoption. Strong incentives or mandates to participate may therefore be necessary to drive adoption.

#### Existing mechanisms and why they aren’t sufficient for addressing AI agent
incidents

There is an extensive record of designs, proposals, and implementations of information sharing for cybersecurity purposes including vulnerability disclosure, incident reporting, and incident response coordination. Within or adjacent to the US government, coordination efforts such as the JCDC (Cybersecurity and Infrastructure Security
Agency, 2025), reports to the FBI (Federal Bureau of
Investigation, n.d.) and advisories (Federal Bureau of
Investigation, 2026) they issue, Information Sharing and Analysis Centers (National Council of
ISACs, n.d.) (ISACs) including the proposed AI-ISAC, and CIRCIA (U.S. Congress, 2022) all address pieces of what a clearinghouse would do. Some already support international coordination. The JCDC AI Playbook includes international partners, and FS-ISAC coordinates incident response across the global financial sector (Cybersecurity and Infrastructure Security
Agency, 2025; Financial Services Information Sharing and Analysis
Center, n.d.). These examples focus on cybersecurity incidents or particular sectors but not on AI agent response. Public incident reporting databases, such as AI Incident Database (AI Incident Database, n.d.) (AIID) and OECD’s AI Incidents and Hazards Monitor (OECD, n.d.) (AIM) provide after-the-fact references to incidents and hazards but are not intended for active incident response.

Two existing efforts that closely parallel a clearinghouse are the Global Signals Exchange (Global Signal
Exchange, n.d.) (GSE) and the OpenID Shared Signals (OpenID Foundation, 2023) working group. GSE offers cross-border real-time information sharing and processing designed for fraud, scams, and malware. The Shared Signals working group provides “data sharing schemas, privacy recommendations and protocols to share security event information” to thwart attackers, focusing on compromised credentials. Both GSE and the Shared Signals working group would need to expand scope to cover the range of AI agent incidents addressed by a clearinghouse.

Two promising proposals that align with the purpose of a clearinghouse are the Agentic Cybersecurity Exchange (Mittelsteadt et al., 2026) (ACE) and the Accountable Agents Framework (Khoja et al., 2026) (AAF). ACE describes design and governance considerations for information sharing clearinghouse related specifically to discovering malicious AI agents. The ACE proposal’s scope is different from this clearinghouse, covering real-time agent telemetry and attack detection of offensive cyber agents. An ACE, if implemented and extended to include issuing shutdown requests, could serve the purpose of a clearinghouse. The AAF describes directories that can support agent-provider issued claims about the agent, potentially including endpoint discovery or other incident escalation pathways. Under the proposal, directories are not intended to hold evidence about individual agents’ activity nor link activity between agents.

#### 3.3 Common considerations across proposals

Both proposals also can satisfy common requirements to make the mechanisms applicable to a wider variety of incidents.

Choosing the optimal scope of an intervention depends on the reported information. Specific identifiers for the harmful activity or other indicators of compromise (IP addresses, agent instance identifiers, examples of malicious requests) allow for the most options for response and containment. Coordination mechanisms that provide more context allow the responder to tailor the scope of the intervention to ensure the ongoing harm is remediated without causing unnecessary disruptions.

Reporting and routing should support responses to rapidly developing incidents. Transferring a report should not require a manual decision at every stage, though an intervention may still warrant human assessment. Automated handling also requires safeguards against false or malicious reports. NIST incident response guidance accommodates both automated containment and manual decisions, including arrangements authorizing third parties to contain specified incidents (Nelson et al., 2025, RS.MI-01).

Stakeholders are more likely to use a shutdown mechanism that has been tested and demonstrated to work. Public commitments by agent providers and infrastructure intermediaries can be proactively audited and tested to provide this assurance. For instance, an auditor could run an end-to-end test of the mechanism by provisioning their own agent to access the auditor’s test service, then issue a shutdown request and measure the outcome compared to the published process.

Shutdown mechanisms must sit outside the agent’s visibility and control. Otherwise, the actor responsible for stopping the agent may lose its mechanism of control if the agent can take preemptive countermeasures to evade the shutdown, degrade the mechanism, or accelerate its harmful impact before the shutdown can complete.

#### 3.4 Coordinating during and after the shutdown

Coordination requirements extend beyond communicating evidence and initiating shutdown requests. Even once stakeholders agree to act, they still need to decide who should intervene, which controls to use, and how to verify that the harm has stopped. These shutdown execution decisions ultimately lie with the stakeholders that have control over some part of the agent ecosystem (see Section 2 and Appendix C). We discuss three further decisions that require coordination to address both during and after the shutdown execution.

Verifying that the intervention contained the harm requires coordination. Even though an identity provider may have revoked a credential, some services could still accept it because the revocation has yet to reach them. To avoid this, the intervening actor can verify what it changed, while affected services can check whether the harmful activity they observed has stopped. If the intervention is insufficient, for instance because the agent can continue the harmful activity through other tools or delegated workers, the shutdown can escalate further in scope (California Government Operations
Agency, 2026, pp. 74–75). Verifying containment may require combining evidence from multiple actors, as illustrated by the investigation of the Hugging Face incident (Greenblatt et al., 2026).

Incorporating actions from other actors to intervene relies on information sharing. If the first intervening actor lacks the controls to contain the incident or fails to act, other reachable actors, whether through direct communication or a clearinghouse, could be brought in to intervene. In exceptional cases, that route could also reach a public authority (California Government Operations
Agency, 2026, p. 82). The capability to escalate ensures that even if a single actor is overwhelmed, agents can be shut down through a defense-in-depth ecosystem-wide approach (Forum of Incident Response and Security Teams
(2019), FIRST, § 6.5.4).

Keeping a record of shutdowns supports review and recourse. While making a shutdown decision, each actor should keep the log of the evidence they relied on and the controls applied in tamper-evident systems (Nelson et al., 2025). The collection of these records allows relevant parties, such as customers or regulatory bodies, to reconstruct the agent incident. It also allows the user or principal to challenge a shutdown decision it believes to be incorrect. Should the harm not be resolved, such records also allow an assessment of why an intervention failed.

### 4 Discussion and conclusion

Coordinating shutdowns allows actors to make use of the controls they already have. This benefit is clearest when harm is distributed across services and actors. Coordination allows actors to gain a fuller picture of the incident and to get the necessary visibility of harms to those actors with control who otherwise would not know which actions, if any, they could take to resolve an ongoing incident. Coordinating control over shutdown then allows for more proportionate, responsive, and robust interventions.

Coordination can also help contain harmful activity from agents using independently hosted open-weight models. In the open ecosystem, the original developer generally no longer has control over the agent, and visibility and opportunities to intervene on AI agents are spread across multiple entities. Recent policy proposals recognize these limits, either excluding open-weight models from their scope or limiting developer shutdown obligations to deployments within their operational control U.S. Congress,
Senate, 2026a; California Government Operations
Agency, 2026, pp. 75–76. Yet, with the proposed coordination mechanisms, other intermediaries can still help route evidence to those actors so they can decide what action would be proportionate within the systems they control.

International harmonization on agent shutdown mechanisms would improve incident response for incidents involving actors in multiple countries. AI agent incidents have already crossed international boundaries (OpenAI, 2026a). Multiple countries have already expressed interest in agent shutdown, kill switch, or related mechanisms (Appendix B). There is therefore an opportunity for international collaboration to develop harmonized expectations around the design, governance, and operational implementation of agent intervention controls.

Incentives or legal safe harbors would address certain reasons for noncompliance with voluntary shutdown coordination. Assuming these coordination mechanisms exist and work, their effectiveness still depends on different actors to fulfill their roles of reporting information and acting on shutdown requests. Certain actors may have reasons not to comply with these roles, whether through risk of exposing proprietary or sensitive information, or by disrupting their customers’ actions, or other misaligned incentives. Establishing a legal safe harbor for good-faith participation in emergency shutdown requests could facilitate compliance from actors who anticipate legal risks. More detailed analysis of legal requirements and policy proposals to support these mechanisms is left for future work.

Practical versions of both proposed shutdown coordination mechanisms can be piloted now. Pragmatic first steps of the proposed coordinated mechanisms can be implemented now and used to stress test and refine responses from the agent ecosystem. Initially, major AI providers could publish dedicated notification endpoints for streamlined communication, and a small trusted coalition could pilot a clearinghouse for agent incidents. Such early trials can show where evidence is missing or slow, where responsibility is unclear, and where shutdown controls prove ineffective. Actors can use those findings to improve the arrangements before they have to rely on them in an emergency.

However, highly capable agents and large swarms could overwhelm even these proposed well-coordinated shutdown mechanisms. Agents capable of greater cybersecurity sophistication, adversarial action, speed, and scale through further development of foundation models and agent harnesses make it even harder for shutdown mechanisms to be fast and secure enough to provide effective intervention. Highly capable agents could directly undermine the shutdown mechanisms themselves by tampering with evidence, evading points of visibility,66
 6
 
 
 
 
 
 
 
 Such as the proxy used in the DSEWiki incident that made it harder to trace the agents to a specific provider IP. or interfering with shutdown controls. Even in such cases, having coordination mechanisms makes it more likely that at least some actors retain visibility and control over the incident.

Coordinating agent emergency shutdowns is one necessary step in a defense-in-depth approach. Better monitoring helps providers detect harmful behavior in the systems they can observe (Mibuari et al., 2026). Evidence sharing helps actors understand incidents that span several services. More reliable technical shutdown controls give actors better ways to restrict the activity once they know where to intervene (Khan, 2026; Lee et al., 2026). The cross-organizational coordination we propose connects these safeguards by allowing affected services to bring evidence of their harm to actors that can act and helps all actors verify whether the intervention worked. For agents that increasingly operate across the ecosystem, the ability to contain harm depends on how well these safeguards work together.

#### Generative AI Use Disclosure

The authors used OpenAI GPT-6.2 Sol and Anthropic Claude Opus 5.5 during editing to improve the language and readability of the manuscript. The authors reviewed all outputs and take full responsibility for the content of the manuscript.

#### Author Contributions

L.S. led the project. L.S., S.B., O.G., and M.Y. led the research and co-wrote the paper. S.C., Z.S.C., A.G., A.O., J.W., and K.W. contributed to the development and revision of the manuscript.

#### Acknowledgments

This paper benefited from feedback on earlier drafts and conversations about how organizations can coordinate during AI agent incidents. We thank William Anderson, Ben Bucknall, Alan Chan, Manav Chouhan, Nishita Jain, Dustin Kimmel, Jonathan Lee, Eric Mibuari, Matthew Mittelsteadt, Jason Stanley, and Pingshan Zhang. Thanks also to the many further experts who shared their knowledge and advice.
