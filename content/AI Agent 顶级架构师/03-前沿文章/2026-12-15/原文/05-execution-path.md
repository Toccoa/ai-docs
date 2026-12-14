# 原文存档｜SoK: Shadow IT, Shadow AI, and the Shift from Artefact-Centred to Execution-Path Assurance

> 来源：arXiv 2612.16546　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16546
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Shadow AI is often characterised as an extension of Shadow IT, yet it remains unclear whether the assumptions, risks, and governance controls developed for Shadow IT adequately apply to the unauthorised use of generative and agentic AI systems. This paper presents a Systematisation of Knowledge comparing Shadow IT and Shadow AI across organisational, security, and governance literature. Our synthesis shows substantial continuity in the drivers of shadow use and in security and governance concerns, meaning traditional Shadow IT controls, including service discovery, identity management, data protection, supplier review, and sanctioned alternatives, remain largely applicable. However, we find that for some Shadow AI uses, service- or artefact-level visibility provides only partial assurance because security and governance properties depend on the capabilities, permissions, connections, context, outputs, and actions realised in a use. We therefore introduce the AI-use instance as the primary unit of analysis and propose an execution-path assurance framework for tracing how an AI use acquires capability, accesses resources, exercises privilege, and influences downstream actions. This perspective helps security, risk, and governance teams distinguish where established controls suffice and where additional execution-path visibility is required. Finally, we highlight open questions concerning how AI-use instances can be monitored, assured, and governed, particularly how organisations can achieve sufficient execution-path visibility to assess consequential AI activity without disproportionate monitoring or privacy intrusion.

#### Keywords:

### 1. Introduction

Shadow IT and Shadow AI emerge from a common organisational reality: employees need to get work done even when officially sanctioned technologies do not adequately support their needs. In the case of Shadow IT, employees adopt unauthorised applications, cloud services, personal devices, and local solutions outside formal IT governance structures. Although often framed as compliance and security risk, Shadow IT is widely characterised as a response to unmet operational needs, including deficiencies in formal systems, restrictive IT provision, and poor alignment with local work requirements (Behrens, 2009; Kopper et al., 2018; Raković et al., 2020; Lund-Jensen et al., 2016; Kopper and Westner, 2016a). Consequently, shadow use is often motivated by efforts to improve efficiency, productivity, and task completion (Davison et al., 2021; Silic et al., 2016a; Kopper and Westner, 2016a; Monica and others, 2025).

Generative AI reflects the same organisational dynamics in a new technological context. Employees can readily access public chatbots, coding assistants, copilots, and other AI-enabled services, often more quickly than organisations can develop policies, approve sanctioned alternatives, and establish effective governance. Emerging research increasingly characterises this activity as Shadow AI, referring to AI use outside established organisational approval, supervision, or governance (Sebastian, 2026; Puthal et al., 2025a; Ross et al., 2025; Keshavarz et al., 2026). Related empirical work uses the term unauthorised AI usage to describe employees’ use of unapproved AI tools for organisational work (Kelanajaya et al., 2026). Broader workplace AI studies document employee experimentation, self-directed learning, perceived utility, and productivity-oriented use (Wagman et al., 2025; Clear et al., 2025).

As with Shadow IT, technology approval is just one aspect of the governance problem. Shadow AI may arise where an otherwise approved capability is used outside its authorised scope or governance conditions (Ojowa et al., 2026; Ross et al., 2025). Consequently, the relevant risk boundary depends not only on which AI system is used, but also on how it is used. This includes the task being performed, the data provided or accessed, connected resources and integrations, generated outputs, and any downstream actions or decisions enabled by those outputs.

Shadow AI shares many of the concerns previously identified in the Shadow IT literature. Organisational data may leave approved boundaries, access controls may be bypassed, unsupported dependencies may be introduced, and accountability may become unclear (Klotz et al., 2019; Raković et al., 2020; Kopper and Westner, 2016a; Puthal et al., 2025a). However, generative and agentic AI introduce additional mechanisms through which these concerns can emerge. Generated outputs may be inaccurate, unreliable, or difficult to validate (Autio et al., 2024; Puthal et al., 2025a; Wagman et al., 2025). Untrusted external content may influence model behaviour, including through indirect prompt injection
(Greshake et al., 2023; Liu et al., 2023; Liu et al., 2024). Where AI systems can invoke tools or act with delegated authority, failures may propagate into organisational systems and processes (OWASP Gen AI Security Project, 2025; Gan et al., 2024; National Security Agency et al., 2024). Consequently, the discovery or approval of an AI service alone does not necessarily establish the security or governance properties of its use, which may depend on the specific context, permissions, connected resources, outputs, and resulting actions associated with a particular use.

The central question is therefore not whether Shadow AI creates organisational security and governance challenges, but the extent to which the assumptions, controls, and assurance approaches developed for Shadow IT remain effective when the security properties of a particular AI use depend on its context, connectivity, permissions, generated outputs, and downstream actions.

This distinction matters because it separates challenges that can be addressed through established Shadow IT controls from those for which such controls provide only partial assurance. It also suggests that effective governance requires shifting the unit of analysis from the AI system itself to the conditions under which it is used.

This paper addresses this question through a Systematisation of Knowledge (SoK) that synthesises and compares Shadow IT and Shadow AI research across definitions, drivers, security exposures, governance assumptions, and control approaches. The goal is not to estimate adoption rates or predict technological change, but to clarify the conceptual foundations of Shadow AI, determine where Shadow IT controls remain sufficient, and identify where assurance must extend beyond the technology artefact to the broader execution path through which an AI capability is used.

Our analysis is guided by the following research questions:

(1) 
How should Shadow AI be conceptualised, and how does it differ from Shadow IT and broader workplace AI use?

(2) 
What factors drive the emergence, adoption, and persistence of Shadow IT and Shadow AI?

(3) 
Which security, privacy, operational, and accountability exposures are shared between Shadow IT and Shadow AI, and how do generative and agentic AI extend them?

(4) 
To what extent are Shadow IT governance assumptions, controls, and assurance mechanisms sufficient for Shadow AI, and where are additional visibility or controls required?

(5) 
What evidence gaps, governance challenges, and research priorities remain for the effective governance of Shadow AI?

Accordingly, this paper makes three contributions to the emerging literature on Shadow AI:

• 
Systematising Shadow IT and Shadow AI research. We provide a comparative systematisation of Shadow IT and Shadow AI research. Our analysis reveals substantial continuity in the drivers, risks, governance concerns, and control approaches associated with shadow use, while identifying conditions under which established artefact-level controls provide only partial assurance.

• 
Establishing a governance-centred conceptual foundation for Shadow AI.
We move beyond artefact-centric definitions of unauthorised AI by introducing the AI-use instance as the primary unit of analysis, reframing governance around execution paths rather than AI artefacts alone.

• 
Introducing an execution-path perspective on assurance. We derive an execution-path assurance framework that shifts assurance from AI artefacts alone to AI-use instances and their execution paths. The framework helps determine what should be governed, when existing Shadow IT controls are sufficient, and where additional visibility or controls are needed.

A central conclusion of this SoK is that Shadow AI is not simply Shadow IT with AI. While many of the underlying drivers and governance challenges remain familiar, the risks associated with AI use is often determined by the specific task, data, permissions, connected resources, generated outputs, and downstream actions involved. Consequently, effective governance of Shadow AI requires a shift from artefact-centred control to execution-path assurance.

### 2. Methodology

This study adopts a theory-building approach to compare Shadow IT and Shadow AI as organisational security phenomena. The review process, including corpus construction, study screening, and data extraction, was conducted systematically to ensure transparency and rigour. However, the synthesis was primarily interpretive, reflecting the multidisciplinary nature of the evidence base, which spans information systems, organisational behaviour, cybersecurity, AI security, governance, policy, and practitioner literature. The study synthesises existing knowledge to identify recurring concepts, points of convergence and divergence, and key research gaps, and to determine which assumptions, risks, and controls developed for Shadow IT remain applicable to Shadow AI, where they provide only partial assurance, and what additional visibility or control may be required. The study does not estimate prevalence, effect size, or conduct a statistical meta-analysis.
Study Design and Evidence Base.
The review follows established guidance for systematic literature reviews in software engineering and information systems (Kitchenham and Charters, 2007; Kitchenham et al., 2010; Webster and Watson, 2002; Okoli and Schabram, 2010). Given the emerging nature of Shadow AI, we also draw on scoping-review guidance for handling broad and evolving concepts (Tricco et al., 2018; Peters et al., 2021), together with multivocal-review guidance for incorporating mixed academic and practitioner evidence (Garousi et al., 2019). Sources were interpreted according to evidentiary role rather than assigned numerical quality scores. We treated workplace-AI studies as Shadow AI evidence only when they established gaps in approval, visibility, or control; technical AI-security studies informed plausible mechanisms rather than prevalence; and standards and practitioner reports served primarily as contextual or normative evidence. Table 1 summarises the final evidence corpus and the role and limitations of each evidence group; detailed screening counts, classification decisions, and exclusion reasons are reported in the appendix.

Table 1. Composition and analytical role of the final evidence corpus.

Evidence group
Sources
Main role
Main limitation
Shadow IT and related workplace-technology studies
55
Definitions, drivers, outcomes, governance, and control approaches.
Provides the historical baseline but largely predates generative AI.
Workplace AI and emerging Shadow AI studies/reports
20
Workplace use, adoption conditions, task patterns, and governance gaps.
Shadow status is not always explicitly established.
Technical AI-security studies
6
Technical security and misuse mechanisms, including prompt injection,
output handling, and agent/tool risks.
Shows technical feasibility rather than organisational prevalence.
Standards and governance guidance
6
Assurance expectations, governance requirements, and control guidance.
Normative rather than empirical evidence.

Corpus Construction and Screening.
The corpus was constructed iteratively since Shadow IT is discussed using several overlapping terms, while Shadow AI does not yet have a settled vocabulary. Searches were conducted in ACM Digital Library and IEEE Xplore because of their strong coverage of computing, information systems, and cybersecurity research, with Google Scholar used to broaden coverage across adjacent organisational and interdisciplinary literature, supplemented by backward and forward snowballing (Wohlin, 2014). Initial searches were deliberately broad and were used to identify relevant terminology, foundational papers, recurring authors, and relevant venues. Search terms included direct expressions such as shadow IT, shadow systems, shadow AI, bring your own AI, and unsanctioned AI, together with related terms covering workarounds, user-developed systems, BYOD, consumerisation, workplace generative AI, security, privacy, risk, and governance. Search terms were refined iteratively during screening and snowballing.

No lower publication-date bound was imposed so that foundational Shadow IT and related workplace-technology literature could be retained. The search process covered literature available up to 31 July 2026. Screening and extraction were conducted by three authors, with classifications and interpretations cross-checked where needed and disagreements resolved through discussion. No inter-coder agreement statistic was calculated because the coding process was designed for theory building and iterative consensus development rather than independent annotation.

Sources were screened in three stages: title and abstract review, introduction and conclusion review where needed, and full-text assessment. A source was retained where it contributed substantively to at least one research question through a definition, conceptual distinction, adoption driver, risk or outcome, governance response, technical security mechanism, or unresolved research challenge. Sources were excluded if they lacked organisational relevance, focused solely on approved technology use without a meaningful visibility or control gap, duplicated a more complete publication, or contained insufficient evidence for analysis. For full search strings, search dates, and changes across search rounds see appendix C.

Data Extraction and Evidence Classification. Each retained source was assigned a unique identifier and recorded in a structured extraction sheet covering publication metadata, source classification, conceptual information, drivers, risks, governance responses, and relevance to the research questions.

Sources were classified according to evidence type and their role in the synthesis. Direct Shadow IT and Shadow AI evidence was separated from adjacent workplace-technology research, technical AI-security evidence, and contextual standards or practitioner material. Where a source did not address a field or research question, no finding was inferred from the absence. Appendix D maps the retained sources to the main analytical dimensions used in the comparative synthesis. We kept source-reported findings separate from our comparative interpretation. The appendix reports full extraction fields and coding notes.
Comparative Synthesis.
Shadow IT and AI-related evidence were examined separately and then compared across definitions, artefacts, drivers, risks, outcomes, and governance responses. Recurring mechanisms were classified inductively as shared, AI-amplified, or AI-dependent, depending on whether they appeared in both domains, were changed by generative or agentic capabilities, or relied on AI-specific behaviour. Shadow IT provided the comparative baseline for examining relationships across capability, visibility, permissions, risk, and governance. Drivers, risks, and governance responses were grouped into organisational, technical, behavioural, security, and control themes. Boundary and negative cases were retained, including complex Shadow IT systems and approved AI systems capable of similar harms. The framework elements emerged from this synthesis and were not pre-specified extraction fields.
Threats to Validity.
Shadow AI terminology remains unstable, which may have affected source discovery despite iterative searching and snowballing. The comparative synthesis required interpretive judgement across multiple disciplines, search terms were refined iteratively, and multiple authors reviewed synthesis decisions. The mixed evidence base was handled through evidence classification. Practitioner and standards sources were used to provide context and were not considered equivalent to peer-reviewed empirical evidence. A further limitation is that the proposed framework was derived through comparative synthesis and has not yet been evaluated with practitioners; future work should assess its completeness, usability, and applicability in organisational settings.

### 3. Conceptual Foundations and Scope

The term Shadow IT has been used to describe a diverse range of technologies, systems, practices, and organisational arrangements that operate outside established IT governance structures. Existing literature encompasses employee-installed software, personal cloud services, locally developed applications, spreadsheets, mobile devices, departmental systems, and workarounds around mandated enterprise systems (Silic and Back, 2014; Haag and Eckhardt, 2017; Kopper and Westner, 2016b; Raković et al., 2020). While these examples share a broad concern with technology use beyond formal organisational oversight, they do not necessarily refer to the same underlying phenomenon. Prior research varies considerably in how it conceptualises Shadow IT, alternatively framing it as a technological artefact, an individual behaviour, a locally managed system, a form of policy non-compliance, or a broader organisational governance condition (Klotz et al., 2019; Kopper and Westner, 2016b; Raković et al., 2020; Magunduni and Chigona, 2018; Lund-Jensen et al., 2016). These differences matter when comparing Shadow IT with emerging forms of Shadow AI. We therefore first clarify the boundaries and defining characteristics of the shadow condition before applying it to AI-enabled work.

#### 3.1. Shadow IT and Related Concepts

The Shadow IT literature comprises several perspectives that have progressively broadened the scope and meaning of the concept.

The System-Oriented View. Early accounts of shadow systems emphasised their organisational location and relationship to formally sanctioned systems. Behrens described them as operating at the organisational fringes and covertly replicating the data or functionality of formal systems (Behrens, 2009). This view defines the shadow condition through the existence of an informally developed or operated system alongside the formal information systems environment. Such systems are not necessarily malicious, and often emerge to address local operational needs by providing greater responsiveness, flexibility, stability, and innovation. However, these systems remain vulnerable because they exist outside established structures of ownership, governance, and control (Behrens, 2009).

The Technology-Use View. Subsequent research broadened the scope and meaning of Shadow IT beyond standalone systems to encompass a broad range of technological artefacts and services. Silic and Back (Silic and Back, 2014) define Shadow IT as hardware, software, or other technological solutions used without formal IT approval, while Haag and Eckhardt (Haag and Eckhardt, 2017) include technologies and services built, introduced, or used for work purposes without explicit organisational approval or knowledge. These definitions capture both employee-acquired services and user-created solutions, including cloud storage, communication applications, spreadsheets, macros, and personal devices. The emphasis consequently shifts from shadow systems to the broader condition of unapproved technology use.

The Governance View. Approval alone does not provide a sufficient conceptual boundary. Subsequent research increasingly conceptualised Shadow IT in terms of a lack of organisational visibility, awareness, or alignment. For example, some studies define Shadow IT as technologies, or technology-related activities used or created by business units without alignment with, or awareness of, the IT organisation (Kopper et al., 2018; Klotz, 2019). This distinction is often used to separate Shadow IT from Business-managed IT (Klotz et al., 2019). While both involve technology responsibilities residing within business units, Business-managed IT is overt and operates with organisational awareness, alignment, or an explicit division of responsibility, whereas Shadow IT remains largely covert. Decentralised ownership alone therefore does not constitute Shadow IT; a business unit may formally own and manage an application without it constituting Shadow IT.

Related and Overlapping Concepts. The literature distinguishes Shadow IT from several related concepts. End-user computing concerns applications created or maintained by end users through tools such as spreadsheets, databases, and macros (Panko and Port, 2013). Such applications overlap with Shadow IT when they fall outside organisational visibility, support, or control, but may also exist within formally authorised environments. Similarly, Bring Your Own Device (BYOD) and IT consumerisation describe the use of personally selected technologies for work (Yeboah-Boateng and Boaten, 2016; Köffer et al., 2015; Disterer and Kleiner, 2013). These technologies constitute Shadow IT only when they operate outside the approval, visibility, or control required by the organisation.

A further distinction concerns workarounds, defined as intentional adaptations used to overcome constraints in an existing work system (Ferneley and Sobreperez, 2006; Alter, 2014). While workarounds may involve technology, they are conceptually distinct from Shadow IT: a workaround is an adaptive response to organisational constraints, whereas Shadow IT is a technology-governance condition (Haag and Eckhardt, 2017; Lund-Jensen et al., 2016; Alter, 2014). Feral information systems represent another overlapping category. These user-created technological alternatives augment, supplement, or circumvent mandated systems, particularly when enterprise platforms are perceived as insufficient for local needs (Houghton and Kerr, 2015; Lund-Jensen et al., 2016). Other related concepts include feral practices, un-enacted projects, and shadow sourcing (Kopper and Westner, 2016b). They differ in their emphasis on creation versus use, artefacts versus practices, individual versus collective activity, and the relationship between unofficial and official infrastructure.

Synthesis. Taken together, these perspectives suggest that the defining feature of Shadow IT is not a particular technology or ownership arrangement, but a governance condition: technology-related organisational activity occurring outside required organisational approval, visibility, or control. We use this common governance condition as the basis for comparison, while treating Shadow IT and Shadow AI as analytically distinct domains. This enables us to examine where established Shadow IT assumptions and controls remain applicable and where generative and agentic capabilities alter the assurance problem.

#### 3.2. Working Definition of Shadow AI

Recent literature has begun to define Shadow AI more explicitly, although the concept remains heterogeneous. Several studies describe it as the unapproved, undocumented, unmanaged, or otherwise ungoverned use of AI tools by employees (Puthal et al., 2025a; Ross et al., 2025; Keshavarz et al., 2026). Related work uses the term unauthorised AI usage for employee use of AI tools outside formal organisational governance (Kelanajaya et al., 2026). These definitions establish approval and governance as central characteristics, but differ in whether the unit of concern is the AI tool, its use, or the wider workflow in which it operates. Broader workplace-AI research documents experimentation, self-directed learning, organisational integration (Wagman et al., 2025; Clear et al., 2025), and perceived or measured usefulness and productivity effects (Brynjolfsson et al., 2025; Butler et al., 2025). However, such use is considered Shadow AI only where it falls outside required governance conditions.

Working definition.
Shadow AI is the use, configuration, integration,
or delegation of AI-enabled capabilities for organisational
work in ways that fall outside organisationally intended,
approved, visible, or governable conditions of use.

Defining Shadow AI. Defining Shadow AI solely as an “unapproved AI tool” reproduces conceptual limitations identified in the Shadow IT literature. First, Shadow AI can arise where an AI capability is used outside its authorised scope or governance conditions (Ojowa et al., 2026; Ross et al., 2025). For example, an organisation may permit a public chatbot for generic ideation while prohibiting the submission of source code, personal data, sensitive information, or regulated records. Second, approval of the AI system itself does not guarantee approved use. Even a formally procured AI system may be used outside its approved scope, such as through unauthorised data access or unreviewed integrations with organisational tools and services (Ojowa et al., 2026; Ross et al., 2025).
As with Shadow IT, the shadow condition may arise from how a technology is used rather than from the technology artefact alone. For Shadow AI, a capability becomes shadow when its use, configuration, integration, or delegation occurs outside the organisational approval, visibility, or control required for the activity.

The relevant approval, visibility, or control may vary with the user, task, data, account, connected systems, or level of delegated action. Consequently, the same AI capability may be organisationally approved in one context but constitute Shadow AI when used outside those governance conditions.

This definition encompasses four aspects of AI engagement:

• 
Use: direct interaction with an AI system for tasks such as drafting, summarisation, analysis, translation, or code generation.

• 
Configuration: custom instructions, retrieval collections, assistants, workflows, or persistent memory.

• 
Integration: connections between AI models and organisational documents, repositories, software environments, APIs, browser extensions, or other services.

• 
Delegation AI systems recommending, selecting, executing, or coordinating actions on behalf of a user.

The distinction is not that use-level governance is unique to AI systems. Rather, generative and agentic systems can make assurance increasingly dependent on characteristics of a particular use instance, including generated outputs, retrieved context, connected tools, and delegated actions.

The definition retains the governance emphasis found in emerging Shadow AI research (Puthal et al., 2025a; Ross et al., 2025; Kelanajaya et al., 2026; Keshavarz et al., 2026), while extending the unit of concern beyond the AI tool itself. Shadow AI therefore encompasses both unapproved AI systems and uses of approved systems that fall outside required governance conditions.

Shadow AI and AI Risk. A vulnerable, biased, unreliable, or flawed AI system is not necessarily Shadow AI if it has been formally authorised and operates within required governance arrangements. Conversely, an unauthorised or inadequately governed AI capability may constitute Shadow AI even if no harm has occurred. Shadow AI therefore reflects a gap in organisational approval, visibility, or control rather than a particular risk or outcome. While such gaps may create security, privacy, integrity, accountability and compliance risks, those risks do not define Shadow AI itself.

This distinction matters because established AI-risk and secure-deployment frameworks generally assume that the systems, actors, data flows, roles, integrations, and lifecycle processes are known and governable (Tabassi, 2023; Autio et al., 2024; National Security Agency et al., 2024). Shadow AI challenges this assumption because capabilities, data flows, integrations, and delegated actions may fall outside organisational visibility and oversight. Shadow AI is therefore not only an AI-risk problem, but also a governanc problem that can undermine otherwise appropriate risk controls.

#### 3.3. Unit of Analysis and Boundary Conditions

The four aspects of engagement i.e., use, configuration, integration, and delegation, can each occur under different organisational conditions. Product-level approval therefore does not determine whether a particular instance is governed.

We use the AI-use instance as the primary unit of analysis. This concept enables governance to distinguish between approved and shadow use of the same AI capability based on the conditions under which it is used.

AI-use instance.
The specific instantiation of an AI-enabled capability
in organisational work, comprising the user initiating the
interaction, the task, account and data involved
(use); the instructions, memory, retrieval settings,
and other persistent settings that shape behaviour
(configuration); the repositories, APIs, tools,
and other connected resources involved
(integration); the applicable organisational
authorisation conditions; and the outputs generated,
together with any actions subsequently taken or delegated
(delegation).

This perspective addresses three classification problems that cannot be adequately addressed through product-level categorisations alone. First, it avoids treating AI services as inherently sanctioned or unsanctioned when authorisation is context dependent. The same AI service may support both approved and shadow uses depending on the user, task, data involved, permissions exercised, or degree of autonomy granted. Second, it captures shadow activity that occurs within otherwise approved applications, such as the use of an embedded AI assistant for an unauthorised purpose or with prohibited organisational data. Third, it accommodates agentic systems whose governance and risk properties depend not only on the underlying model but also on the tools, permissions, memory, and external resources available to them. Research on LLM-integrated applications and agents shows that retrieved content, tool invocation, and failures to separate data from instructions can introduce risks that are not apparent from the model alone (OWASP Gen AI Security Project, 2026; Greshake et al., 2023; Gan et al., 2024).

Boundary Conditions. The study includes all AI-use instances associated with organisational work where the relevant approval, visibility, or control condition can be assessed, irrespective of whether access occurs through personal or organisational devices, accounts, or applications. This scope encompasses public chatbots, AI assistants, embedded generative features, browser extensions, model APIs, retrieval-augmented systems, tool-using agents, and employee-created AI workflows, automations, or integrations where the use instance lacks the required organisational approval, visibility, or control. Four boundary conditions apply.

• 
Personal AI use is excluded when it has no organisational purpose, data, output, or consequences.

• 
Approved enterprise AI is not classified as Shadow AI solely because it presents security, privacy, fairness, reliability, or other AI-related risks.

• 
Generic AI vulnerabilities are treated as risk mechanisms rather than evidence of Shadow AI use. For example, prompt-injection attacks can manipulate LLM applications (Greshake et al., 2023; Liu et al., 2023; Liu et al., 2024), but do not constitute Shadow AI.

• 
Workplace AI adoption studies are not treated as direct evidence of Shadow AI unless they establish that the reported use occurred outside organisational governance. For example, some studies do not make this distinction (Wagman et al., 2025; Clear et al., 2025).

Implications for Shadow AI Research. These boundaries distinguish Shadow AI from workplace AI use and AI risk more generally, while preserving the governance condition that makes comparison with Shadow IT possible. The AI-use instance therefore becomes the basis for two distinct assessments: whether a use constitutes shadow AI because it falls outside required organisational approval, visibility, or control; and whether established controls provide sufficient assurance for that use.

Dimension
Common driver category
Shadow IT evidence
Shadow AI evidence
Key distinction
Organisational
Task–technology misfit:
approved technologies do not adequately fit local work needs.
(Györy et al., 2012; Davison et al., 2021; Silic et al., 2016a; Lund-Jensen et al., 2016; Agudelo et al., 2015; Alter, 2014; Outmazgin and Soffer, 2016; Miller et al., 2012)
(Microsoft and LinkedIn, 2024; Brynjolfsson et al., 2025; Dorta-González et al., 2024; Butler et al., 2025; Kelanajaya et al., 2026)
Shadow IT: often addresses a specific unmet operational,
system, or process need.
Shadow AI:
similar pressures can be acted on through a general-purpose capability
that supports several different work needs through the same service.
Friction in formal provision:
slow or inflexible organisational provision encourages employees
to seek alternative ways of completing work.
(Silic and Back, 2014; Outmazgin and Soffer, 2016; Köffer et al., 2015; Miller et al., 2012; Gillespie et al., 2025; Deloitte Switzerland, 2023; Giray et al., 2025; Mayer et al., 2025)
(Microsoft and LinkedIn, 2024; Ross et al., 2025; Kelanajaya et al., 2026; Keshavarz et al., 2026)
Productivity and workload pressure:
employees seek technologies that allow work to be completed
faster or more effectively.
(Lund-Jensen et al., 2016; Agudelo et al., 2015; Panko and Port, 2013; Outmazgin and Soffer, 2016)
(Microsoft and LinkedIn, 2024; Sebastian, 2026; Kelanajaya et al., 2026; Keshavarz et al., 2026)
Governance and visibility gaps:
shadow use can emerge or persist where policy, awareness,
oversight, or control is incomplete.
(Silic and Back, 2014; Gillespie et al., 2025; Deloitte Switzerland, 2023; Giray et al., 2025)
(Sebastian, 2026; Puthal et al., 2025a; Ross et al., 2025; Keshavarz et al., 2026)
Technical
Easy access to user-selected technologies:
widely available technologies reduce dependence on formal
organisational provisioning.
(Silic and Back, 2014; Haag and Eckhardt, 2017; Klotz et al., 2019; Kopper et al., 2018; Kopper and Westner, 2016a; Panko and Port, 2013; Köffer et al., 2015)
(Brynjolfsson et al., 2025; Butler et al., 2025; Puthal et al., 2025a; Puthal et al., 2025b)
Shadow IT:
typically introduces an alternative application, service,
spreadsheet, script, or local workflow.
Shadow AI:
further lowers interaction barriers through natural language,
supports a broader range of tasks through the same interface,
and can extend from generating or transforming work to connected
or delegated multi-step activity.
Low acquisition and setup friction:
employees can obtain and begin using technologies with limited
central IT involvement.
(Silic and Back, 2014; Kopper and Westner, 2016a; Panko and Port, 2013; Köffer et al., 2015)
(Brynjolfsson et al., 2025; Dorta-González et al., 2024; Puthal et al., 2025a; Puthal et al., 2025b)
Independent task support:
user-selected technologies allow work to be processed, created,
shared, or automated outside formally provided systems.
(Haag and Eckhardt, 2017; Davison et al., 2021; Kopper and Westner, 2016a; Disterer and Kleiner, 2013)
(Brynjolfsson et al., 2025; Dorta-González et al., 2024; Butler et al., 2025; Wagman et al., 2025; Clear et al., 2025)
Expanding user capability:
technology allows employees to perform activities that would
otherwise depend on specialised systems, interfaces, or support.
(Haag and Eckhardt, 2017; Davison et al., 2021; Kopper and Westner, 2016a)
(Brynjolfsson et al., 2025; Dorta-González et al., 2024; Wagman et al., 2025; Clear et al., 2025; OWASP Gen AI Security Project, 2025; Gan et al., 2024; Puthal et al., 2025b)
Behavioural
& Social
Expected productivity and performance benefits:
employees are more likely to adopt technologies they believe
improve the speed, quality, or effectiveness of their work.
(Silic et al., 2017; Panko and Port, 2013; Ferneley and Sobreperez, 2006; Alter, 2014; Tsai et al., 2014; Brynjolfsson et al., 2025; Mayer et al., 2025; Tabassi, 2023)
(Brynjolfsson et al., 2025; Sebastian, 2026; Kelanajaya et al., 2026; Keshavarz et al., 2026)
Productivity-seeking and employee-led uptake are evident
across both domains.
However, evidence linking peer influence, visible
non-compliance, and gradual normalisation to continued shadow
use is substantially stronger for Shadow IT. Emerging Shadow AI
work identifies concealment and routinisation, but direct evidence
of peer-driven normalisation remains limited.
Employee initiative and experimentation:
workers may independently trial or adopt technologies outside
formal provision where they perceive practical value.
(Silic et al., 2017; Panko and Port, 2013; Ferneley and Sobreperez, 2006; Alter, 2014)
(Brynjolfsson et al., 2025; Wagman et al., 2025; Keshavarz et al., 2026; Clear et al., 2025)
Social influence and normalisation:
colleague behaviour and repeated workplace use can influence
whether shadow practices become accepted or routine.
(Winkler and Brown, 2013; Van Acken et al., 2024; Ferneley and Sobreperez, 2006; Köffer et al., 2015; Benlian and Hess, 2011; SAP Concur, 2026; Monica and others, 2025)
(Sebastian, 2026; Keshavarz et al., 2026)

Figure 1. Shared and distinct drivers associated with Shadow IT and Shadow AI.

### 4. Comparative Findings

This section compares Shadow IT and Shadow AI across three themes: drivers of emergence and persistence, security and privacy exposures, and controls, governance, and assurance. For each, we examine continuity, AI-driven change, and assurance implications.

#### 4.1. Drivers of Emergence and Persistence

Shadow AI emerges from organisational, technological, and behavioural factors, many of which resemble those underlying Shadow IT. AI-specific capabilities, however, broaden the scope of shadow activity. Table 1 summarises the main themes identified.

Organisational Drivers. Shadow IT research consistently links shadow use to task–technology misfit, slow or restrictive formal provision, workload pressure, and gaps in organisational policy or control (Behrens, 2009; Klotz et al., 2019; Kopper et al., 2018; Raković et al., 2020; Davison et al., 2021; Ogedengbe et al., 2025; Lund-Jensen et al., 2016; Kopper and Westner, 2016a; Alter, 2014). Direct and emerging Shadow AI studies identify similar pressures, particularly perceived efficiency, inadequate organisational technology, productivity demands, and governance or approval gaps (Sebastian, 2026; Kelanajaya et al., 2026), with related conceptual work identifying similar organisational conditions (Puthal et al., 2025a; Ross et al., 2025; Keshavarz et al., 2026). Moreover, repeated shadow practices can become embedded in organisational routines and dependencies (Behrens, 2009; Davison et al., 2021; Alter, 2014).

Technological Drivers. Evidence suggests that Shadow IT was largely enabled by the availability of cloud services, consumer software, end-user tools, and other technologies that reduced dependence on formal IT provision (Silic and Back, 2014; Haag and Eckhardt, 2017; Klotz et al., 2019; Kopper et al., 2018; Kopper and Westner, 2016a; Panko and Port, 2013; Köffer et al., 2015). Shadow AI builds on these accessibility dynamics, with public and embedded AI services providing low-friction access through natural-language interfaces. Unlike many forms of Shadow IT, which often address a specific local system or process need, Shadow AI can support a wide range of activities, including writing, coding, analysis, information retrieval, and other knowledge-work tasks (Brynjolfsson et al., 2025; Dorta-González et al., 2024; Butler et al., 2025; Wagman et al., 2025; Clear et al., 2025). Direct Shadow AI work also identifies easy access, standardised platforms, cloud services, and low-code or open-source AI as enabling conditions (Puthal et al., 2025a; Puthal et al., 2025b).

Emerging agentic systems further extend this capability by allowing users to delegate multi-step tasks and workflows to AI systems (OWASP Gen AI Security Project, 2025; Gan et al., 2024; National Security Agency et al., 2024). While current evidence does not establish a causal relationship between these capabilities and unauthorised use, it suggests that they expand the functional scope of shadow activity.

Control area
What transfers from Shadow IT
Extension for Shadow AI
Remaining assurance gaps
Discovery & service control
Identify unapproved software, SaaS services, devices, accounts,
local systems, and associated data flows
(Klotz et al., 2019; Kopper et al., 2018; Raković et al., 2020; Martseniuk et al., 2024; Ozkan et al., 2021; Zimmermann et al., 2016; Kopper and Westner, 2016a; Van Acken et al., 2023; Nassar et al., 2021).
Extend discovery to public and embedded AI services, APIs,
local models, custom assistants, and connected or agentic tools
(Ojowa et al., 2026; Puthal et al., 2025b).
The service may be visible while the particular task, data flow,
output, or downstream action remains unclear.
Identity & access
Managed accounts, authentication, revocation, role separation,
and least privilege remain relevant
(Martseniuk et al., 2024; Ozkan et al., 2021).
Add organisational identities, scoped credentials, managed
non-human identities, and restricted tool permissions
(OWASP Gen AI Security Project, 2025; Gan et al., 2024; National Security Agency et al., 2024; Puthal et al., 2025b).
Personal accounts, persistent tokens, delegated credentials,
and combined agent permissions may sit outside central control.
Data protection
Restrict sensitive information from unmanaged devices,
applications, repositories, and external services
(Györy et al., 2012; Raković et al., 2020; Martseniuk et al., 2024; Ozkan et al., 2021; Van Acken et al., 2023).
Extend controls to prompts and uploads, retrieved or persistent
context, connected repositories, and generated output
(Tabassi, 2023; Autio et al., 2024; National Security Agency et al., 2024; Sebastian, 2026; Ojowa et al., 2026).
Service-level controls may show access without revealing the
content, purpose, or downstream use of the interaction.
Supplier & component assurance
Assess provider security, contracts, data location, retention,
continuity, licensing, and compliance
(Györy et al., 2012; Kopper et al., 2018; Raković et al., 2020; Martseniuk et al., 2024; Ozkan et al., 2021; Kopper and Westner, 2016a).
Extend review to model provenance, provider data practices,
updates, retrieval/tool components, and incident procedures
(Autio et al., 2024; OWASP Gen AI Security Project, 2026; Yao et al., 2024; Gan et al., 2024; Puthal et al., 2025b).
Provider approval does not establish that every use, component,
or connected workflow is acceptable.
Logging & reconstruction
Use authentication records, application activity, transactions,
data movement, and configuration records
(Ozkan et al., 2021; Van Acken et al., 2023).
For consequential use, retain enough evidence about model/version,
task context, retrieved sources, tool calls, approvals, and actions
(OWASP Gen AI Security Project, 2025; National Security Agency et al., 2024; Ojowa et al., 2026; Puthal et al., 2025b).
Access logs alone may not explain what information shaped the
output, how the output was used, or what actions followed; richer
logging may also be intrusive or unavailable.
Sanctioned alternatives & remediation
Provide supported alternatives and integrate, replace, formalise,
or retire shadow systems according to risk and value
(Behrens, 2009; Klotz et al., 2019; Kopper et al., 2018; Rentrop and Zimmermann, 2012; Raković et al., 2020; Huber et al., 2018; Zimmermann et al., 2016; Kopper and Westner, 2016a; Van Acken et al., 2023).
Distinguish uses that should be blocked, moved into a managed
environment, or formally supported
(Ojowa et al., 2026; Ross et al., 2025).
Prohibition without an adequate substitute may preserve the
incentive for less visible use.

Figure 2. Transferability of Shadow IT controls to Shadow AI

Behavioural Drivers. Behavioural evidence shows both continuity and important gaps. In both Shadow IT and Shadow AI, employees are motivated by expectations of improved productivity and efficiency (Mallmann et al., 2018a; Van Acken et al., 2024; Sebastian, 2026; Kelanajaya et al., 2026; Keshavarz et al., 2026). However, the evidence base is considerably stronger for Shadow IT, where studies identify peer influence, visible non-compliance, and gradual normalisation (Haag et al., 2019; Van Acken et al., 2024; Monica and others, 2025). For Shadow AI, routine use is emerging in direct empirical evidence (Sebastian, 2026), while peer-driven normalisation remains weakly evidenced and is discussed mainly conceptually (Keshavarz et al., 2026).

Key comparative insight. The drivers of shadow use show substantial continuity, with Shadow AI emerging from many of the same organisational pressures that underpin Shadow IT. What changes is not why employees seek shadow solutions, but the breadth, accessibility, and immediacy of the capabilities those solutions provide.

#### 4.2. Security and Privacy Exposures

Shadow IT and Shadow AI share familiar security concerns around data exposure, access, integrity, compliance, accountability, and operational dependence. The important difference lies less in the emergence of entirely new risk categories thatn in the additional mechanisms through which risks arise in AI-enabled use. Recurring Shadow IT exposures include unauthorised data movement, unmanaged accounts, unsupported dependencies, regulatory exposure, unclear ownership, and limited visibility (Silic and Back, 2014; Raković et al., 2020; Ozkan et al., 2021; Van Acken et al., 2023). Many of these exposures remain relevant to Shadow AI, although AI changes how they occur. The evidence is organised into three groups: shared exposures, AI-amplified exposures, and AI-dependent exposures. Across the reviewed corpus, evidence is stronger for exposure pathways than for realised organisational harm.

Shared Exposures. Shadow IT studies document data movement outside approved environments, weak organisational control over accounts and services, and uncertainty around compliance and responsibility (Silic and Back, 2014; Martseniuk et al., 2024; Ozkan et al., 2021; Agudelo et al., 2015). Direct Shadow AI work reports analogous concerns around data disclosure, governance gaps, accountability, and unmonitored use (Sebastian, 2026; Puthal et al., 2025a; Ross et al., 2025). These exposure categories are broadly consistent across Shadow IT and Shadow AI. However, the technical mechanisms through which they arise may differ substantially. Uploading data to an unapproved storage service is not equivalent to exposing it through a prompt or AI-mediated workflow, just as an undocumented spreadsheet error differs from an unvalidated model-generated recommendation. Generative and agentic AI therefore do not fundamentally change the categories of concern, but introduce new pathways through which familiar security, privacy, and governance risk can emerge.

AI-amplified Exposures.
Several AI-amplified exposures stem from the probabilistic nature of generative AI systems. Workplace studies report reliability and validation concerns around generated code and other outputs (Butler et al., 2025; Wagman et al., 2025), while AI-risk and Shadow AI sources identify confabulation, misinformation, and unpredictable model behaviour as broader integrity concerns (Autio et al., 2024; Puthal et al., 2025a; Ross et al., 2025). The underlying integrity concern is familiar, but AI increases uncertainty regarding output quality, reliability, and provenance. AI can also expand the pathways through which information influences organisational outcomes. Prompts, retrieved documents, embeddings, memory, logs, and connected tools may all shape system behaviour, creating broader and less transparent data flows than those typically associated with conventional shadow technologies. AI-enabled workflows may depend on external models, retrieval components, tools, memory, and multi-stage agent architectures (Autio et al., 2024; Gan et al., 2024). Technical and governance sources also identify supply-chain, provider, API, and component dependencies as important security concerns (OWASP Gen AI Security Project, 2025; Yao et al., 2024; National Security Agency et al., 2024; Puthal et al., 2025b).

AI-dependent Exposures.
Some exposures arise from mechanisms unique to LLM-based and agentic systems, in which retrieved webpages, documents, email, source code, and tool responses may become part of the model’s operating context. Prompt injection is a prominent example, whereby malicious or untrusted content embedded within retrieved or external information may be interpreted as instruction, potentially influencing output, exposing information, or altering downstream tool use (OWASP Gen AI Security Project, 2025; Greshake et al., 2023; Liu et al., 2023; Liu et al., 2024). The exposure becomes more consequential when the system can access sensitive repositories, persistent memory, or operational tools. The consequences may be greater when AI systems can act as well as generate. Whereas users can reject a standalone model response before it affects organisational activity, an agentic system may act on the same faulty or manipulated output to invoke tools, modify files, send messages, query repositories, call APIs, or execute workflow steps (OWASP Gen AI Security Project, 2026; Gan et al., 2024; National Security Agency et al., 2024). In such settings, risk arises from the interaction of untrusted context, probabilistic generation, effective privilege, connected tools, and limited human oversight, rather than from a single vulnerability. When these risks emerge in AI-use instances operating outside established governance processes, they become substantially more difficult to detect, evaluate, and control.

Key comparative insight. Shadow AI largely preserves familiar security objectives, but generated outputs, external context, connected tools, and delegated action create risk pathways.

#### 4.3. Controls, Governance, and Assurance

The Shadow IT literature provides a useful foundation for governing Shadow AI because many governance objectives remain unchanged. Organisations still require visibility into use, control over data movement, accountability for system behaviour, and mechanisms for assurance (Tabassi, 2023; Autio et al., 2024; International Organization for Standardization and International Electrotechnical Commission, 2023; National Security Agency et al., 2024). However, generative and agentic AI challenge assumptions about what must be visible, controlled, and assured.

The central question is therefore not whether established Shadow IT controls remain relevant, but whether they provide sufficient assurance for a particular AI-use instance.

Transferability of Existing Controls.
Shadow IT governance commonly begins with discovery, monitoring, risk assessment, and the formal treatment of identified instances (Klotz et al., 2019; Kopper et al., 2018; Raković et al., 2020; Zimmermann et al., 2016; Van Acken et al., 2023; Nassar et al., 2021). Related controls include managed access, data protection, assigned ownership, supplier review, and the provision or formalisation of acceptable alternatives (Györy et al., 2012; Martseniuk et al., 2024; Ozkan et al., 2021; Kopper and Westner, 2016a). However, their limits become apparent when assurance depends not only on the service used, but also on the task, data, context, outputs, connected tools, and degree of delegated action. As a result, many Shadow IT controls remain relevant but provide only partial assurance when the security-relevant state extends beyond the discovered service or artefact. Table 2 summarises the comparative findings by distinguishing controls that transfer directly, controls that require extension, and areas where assurance gaps remain.

The controls transfer most clearly where an exposure can be tied to a known service, account, supplier, credential, or data flow. Shadow AI does not render these controls obsolete. Rather, it exposes the limits of applying them solely at the product or provider level. In traditional Shadow IT settings, governance is often concerned with whether a technology is authorised, supported, and compliant. For Shadow AI, however, assurance may depend not only on the service being used, but also on how it is used.

AI-use Instance Assurance. The same AI service may be acceptable for generic drafting but inappropriate for processing source code, personal information, regulated records, or consequential decisions. Likewise, approved platforms may contain AI capabilities used with unapproved data, retrieval sources, plugins, or tool permissions. Product approval provides only one layer of assurance; the security properties of a use may depend on other conditions not visible at the product level.
Generative and agentic systems place greater emphasis on controls that are less prominent in conventional Shadow IT governance. Generated outputs, particularly executable artefacts may require validation before organisational use (Butler et al., 2025; Yao et al., 2024). Retrieval-enabled systems may require protection against untrusted or manipulated context (OWASP Gen AI Security Project, 2025; Greshake et al., 2023). Agentic systems may additionally require constrained credentials, tool permissions, approval points, and monitoring of consequential actions (OWASP Gen AI Security Project, 2026; Gan et al., 2024; National Security Agency et al., 2024). Although these controls extend established governance practices, they operate closer to the point of execution than traditional controls centred on application inventories and service catalogues.

Governance Implications. The Shadow IT literature highlights the limitations of prohibition-centric approaches. Shadow systems persist because they provide responsiveness, local fit, innovation, productivity gains, or capabilities that approved alternatives do not adequately support (Behrens, 2009; Silic et al., 2016a; Kopper, 2017). Direct evidence on the effectiveness of AI prohibition remains limited. Empirical work links unauthorised AI use to inadequate organisational technology and task or performance pressure (Kelanajaya et al., 2026), while conceptual work also identifies slow approval and ambiguous governance as possible drivers (Keshavarz et al., 2026). If the underlying task need remains unresolved, users may continue to seek alternative solutions outside formal governance structures. Effective governance therefore requires distinguishing unacceptable uses from those that can be supported within managed environments.

More broadly, the comparison shows that product- or service-level governance may not establish the security properties of a particular AI use. Existing controls remain relevant, but their adequacy may depend on the task, data, context, permissions, generated outputs, connected tools, and resulting actions. Key comparative insight. Established Shadow IT controls remain necessary for Shadow AI, but their sufficiency depends on the AI-use instance. Additional assurance may be required where service-, account-, or provider-level approval or visibility does not establish the task, data, context, effective privilege, generated outputs, tools, or resulting actions through which organisational outcomes are produced.

What the comparison reveals:
• 
Continuity:
Shadow AI emerges under many of the same organisational
pressures as Shadow IT, and many security objectives
and governance controls remain applicable.
• 
Extension:
Generative and agentic capabilities introduce additional
ways in which familiar exposures can materialise through
generated outputs, retrieved context, connected tools,
and delegated action.
• 
Assurance gap:
Artefact- and service-level visibility remain necessary,
but may provide only partial assurance where the security
properties of a use depend on context, effective privilege,
outputs, tools, and downstream actions.

Figure 3. Execution-path assurance framework for assessing Shadow AI use.The framework starts with an AI-use instance,
examines system and trust boundaries, capability and
connectivity, effective privilege, threat and failure paths,
and observability and reconstruction, and produces an
assurance judgement regarding the sufficiency of existing
controls and the need for additional execution-path assurance.

### 5. An Execution-Path Assurance Framework

The comparative synthesis identifies a recurring assurance gap: while many established Shadow IT controls remain applicable, service- or artefact-level visibility may not establish the security and governance properties of a given AI-use instance. Relevant state may instead depend on retrieved context, available credentials, connected tools, effective privileges, generated outputs, and resulting actions. We therefore derive an execution-path assurance framework that takes the AI-use instance as its starting point and traces how it acquires capability, accesses data, exercises authority, generates outputs, and influences downstream systems or decisions. The framework addresses three questions: What needs to be governed? Are established controls sufficient? Where is additional visibility or control required? Figure 3 summarises the framework.

#### 5.1. System and Trust Boundaries

The first function of the framework is to establish the system and trust boundaries relevant to the AI-use instance. Assurance depends on identifying which actors, resources, permissions, components, and actions fall within those boundaries. A Shadow IT use instance may centre on an application, spreadsheet, script, device, cloud service, database, or local integration (Silic and Back, 2014; Klotz et al., 2019; Huber et al., 2016; Panko and Port, 2013). Relevant elements include the user, account, organisational data, local logic or configuration, and work outputs. A Shadow AI use instance often involves additional components, including system and user instructions, uploaded or retrieved information, memory, credentials, connected tools, generated output, and resulting actions (Autio et al., 2024; OWASP Gen AI Security Project, 2026; Greshake et al., 2023; Gan et al., 2024; National Security Agency et al., 2024). These may vary across use instances, even when the same provider and account are used.

The assets at risk are broadly similar across both domains. They include organisational and personal data, credentials, source code, business records, intellectual property, work products, operational systems, and records needed for accountability and investigation. Consequently, the core concerns remain largely unchanged: confidentiality, integrity, availability, provenance, accountability, and control over organisational action.

Trust boundaries are likewise partly shared. Organisational data may move into external services, managed identities may be replaced by personal accounts, or outputs from unapproved systems may enter authoritative processes. Shadow AI can introduce additional boundaries between models and retrieved sources, memory, plugins, APIs, or operational tools. As a result, a single use instance may traverse multiple trust boundaries before producing an output or triggering an action.

The framework does not assume malicious intent. Shadow use often arises because approved systems do not fit the task, take too long to obtain, or are perceived as less effective than available alternatives. Nevertheless, harm may result from poor judgement, policy violations, unsafe local logic, untrusted content, compromised components, or technology failures. In Shadow AI, incorrect generation, unsafe tool use, excessive privilege, or untrusted external content may similarly create security problems without deliberate misuse. Such risks arise from capability configuration, connectivity, and use rather than intent alone.

#### 5.2. Capability, Connectivity, and Effective Privilege

Once the boundary is established, the framework examines two related elements: capability and connectivity and effective privilege. Together, these determine the security significance of an AI-use instance and cannot be inferred from the technology alone.

Shadow IT capabilities range from storage and calculation to data transformation, scripting, automation, workflow support, and integration with operational systems (Huber et al., 2016; Lund-Jensen et al., 2016; Panko and Port, 2013). Shadow AI supports many of the same functions but can also generate content, analyse or classify information, produce recommendations, and generate code (Brynjolfsson et al., 2025; Butler et al., 2025; Wagman et al., 2025; Clear et al., 2025). Agentic systems can additionally invoke tools and perform multi-step work (OWASP Gen AI Security Project, 2026; Gan et al., 2024). Action and automation are not unique to AI; Shadow IT scripts, integrations, and workflows can also modify organisational systems. The distinction is that generative and agentic systems may select, parameterise, or sequence actions in response to generated interpretations and changing runtime context, rather than relying solely on predefined logic.

Connectivity further shapes risk. A user may manually input information into an otherwise isolated service, whereas more connected systems can retrieve documents, access repositories, retain memory, call APIs, and interact with operational platforms. Read access and action authority should be distinguished: a system that can inspect a repository presents a different exposure from one that can modify it, trigger a deployment, or otherwise take action.

We use effective privilege to describe the combined authority available across an AI-use instance and its execution path. This authority may derive from user permissions, application roles, local privileges, service accounts, API tokens, plugins, repositories, and connected tools. In Shadow IT, relevant authority can often be identified through user accounts, application roles, service accounts, local privileges, or integration credentials (Martseniuk et al., 2024; Ozkan et al., 2021). In Shadow AI, it may be distributed across multiple components within the same execution path (OWASP Gen AI Security Project, 2026; Gan et al., 2024; National Security Agency et al., 2024). Consequently, a user’s formal organisational role may not fully reflect what the AI-use instance can access, influence, or change.

Together, these elements establish the scope of capability, reach, and authority associated with a particular AI-use instance, providing the basis for assessing whether existing controls provide sufficient assurance or whether additional governance is required.

#### 5.3. Threat and Failure Paths

The framework next examines how capability, connectivity, and effective privilege combine to create plausible failure or misuse paths. Many of the conditions that enable harmful outcomes are shared across Shadow IT and Shadow AI. Sensitive data can cross approved boundaries, weak validation can affect both conventional and AI-generated outputs, and excessive privileges may amplify errors or misuse. The key difference lies in how these factors intersect across an execution path to produce organisational consequences.

Illustrative worked application of the assurance framework.
The cases are hypothetical and are used only to show how the same
framework stages produce different assurance judgements across
Shadow IT and Shadow AI uses.
Framework element
Case A: Integrated Shadow IT workflow
Case B: Standalone Shadow AI
Case C: Action-capable Shadow AI
Starting point: use instance
A team creates an unauthorised cloud database and reporting
workflow that imports organisational data, applies local
transformation logic, and distributes scheduled management reports.
An employee uses a public AI assistant through a personal account to
draft or revise a work document.
An employee configures an AI assistant to retrieve customer records and
internal guidance, classify incoming cases, and update records in the
organisation’s ticketing system through a connected tool.
1. System and trust boundaries
The boundary spans the user, cloud database, imported organisational
data, reporting logic, service credentials, reporting service, and
report recipients.
The boundary extends from the user and personal account to the external
AI service, submitted text, and generated output. No organisational
repository or operational system is connected.
The boundary spans the user, AI assistant, retrieved customer records,
internal guidance repository, model context, connected ticketing system,
and resulting record changes.
2. Capability, connectivity, and effective privilege
The workflow stores and transforms organisational data, performs
scheduled imports, generates reports, and distributes outputs through
connected cloud services. Its effective authority derives from the
employee’s access, database credentials, service accounts, and permissions
used to import data, publish reports, or distribute outputs.
The service generates and transforms text from information manually
provided by the user, with no retrieval connection or action-capable
tool. No additional organisational privilege is available beyond the
information supplied by the employee.
The assistant combines retrieval and generation with a write-capable
tool. Effective privilege combines the employee’s access, repository
read permissions, assistant credentials, and permission to modify
records in the ticketing system.
3. Threat and failure path
Incorrect transformation logic, excessive sharing, stale imported data,
or misuse of service credentials can propagate into inaccurate reports
or unintended downstream disclosure.
Work content is processed through an external service and the generated
text may be inaccurate or unsupported before the employee reuses it.
Incorrect or manipulated retrieved content may shape the generated
classification, which can then propagate through the connected tool
into an incorrect or unauthorised record update.
4. Observability and reconstruction
Once discovered, the relevant state can largely be reconstructed from
the database, transformation logic, scheduled jobs, service credentials,
access configuration, and report or distribution records.
Service or network access may be visible, while the submitted content,
generated output, and subsequent use may not be reconstructable.
Service, account, and configuration visibility do not by themselves
establish which records were retrieved, what runtime context shaped the
generated classification, which tool action was selected, or what
organisational state was ultimately changed.
Framework outcome: Assurance judgement
Established Shadow IT controls provide the main assurance for this use.
Discovery, identity and access review, configuration inspection, data-flow
analysis, and logging can identify and assess the database, integrations,
credentials, automation, and report distribution.
The use constitutes Shadow AI because the personal account and external
service fall outside the required organisational conditions of use.
Its execution path is nevertheless relatively simple, so established
service, identity, and data controls may provide much of the required
assurance.
Execution-path assurance is required because state relevant to assurance
depends on runtime context, generated interpretation, effective privilege,
and delegated action. Product, account, and configuration assurance
therefore provide only part of the evidence needed to assess the use.
Implication: assurance follows the properties of the use.
Case A demonstrates that complexity alone does not necessitate
execution-path assurance. Even a sophisticated Shadow IT workflow
can remain largely assessable through established discovery,
identity, configuration, data-flow, and logging controls.
Case B shows that Shadow AI does not automatically require
additional execution-path assurance when connectivity and privilege
remain limited. Case C shows where the assurance problem changes:
runtime context and generated interpretation can influence a
privileged downstream action, while service- and configuration-level
visibility provide only partial evidence of what occurred.
Additional execution-path assurance is therefore required
where the security properties of a use cannot be established from
the technology, identity, configuration, and conventional activity
records alone.

Figure 4. Worked example of the execution-path assurance framework across Shadow IT and Shadow AI use instances with different governance and assurance conditions.

In Shadow IT, failures may arise from undocumented formulas, scripts, transformations, or unsupported integrations (Silic and Back, 2014; Huber et al., 2016; Lund-Jensen et al., 2016; Panko and Port, 2013). In Shadow AI, generated outputs may contribute to failures as analyses, classifications, recommendations, or code are accepted and reused despite being incorrect, incomplete, or poorly supported (Brynjolfsson et al., 2025; Butler et al., 2025; Giray et al., 2025; Autio et al., 2024; Sebastian, 2026; Ross et al., 2025). External context introduces additional pathways: retrieved webpages, documents, source code, and tool responses may influence model behaviour, while prompt injection can exploit this process by embedding instructions in the content the model processes (OWASP Gen AI Security Project, 2025; Greshake et al., 2023; Liu et al., 2023; Liu et al., 2024). Where an AI-use instance also has access to sensitive information or connected tools, the consequences may extend beyond an incorrect output.

Excessive privilege creates a similar concern. In Shadow IT, a privileged script or service account can cause significant harm. In Shadow AI, an agent may combine user permissions, tokens, plugin scopes, and tool authority while selecting and sequencing actions (OWASP Gen AI Security Project, 2026; Gan et al., 2024; National Security Agency et al., 2024). Harmful outcomes may therefore arise from the interaction of multiple conditions rather than a single failure.

This comparison does not imply that Shadow AI is inherently more dangerous than Shadow IT. Hidden spreadsheets, scripts, and integrations can be operationally critical and difficult to inspect. Rather, the comparison highlights how generated outputs, external context, and delegated actions introduce additional failure pathways, increasing the need for execution-path visibility and control while expanding the mechanism through which familiar security and governance risks can emerge.

#### 5.4. Observability and Reconstruction

The final framework element examines what evidence would be available to reconstruct consequential activity within an AI-use instance and its execution path. Artefact and access logs may identify the service, account, file, or application involved, but consequential AI use may also depend on retrieved context, effective permissions, generated outputs, tool calls, approvals, and resulting actions (OWASP Gen AI Security Project, 2026; Gan et al., 2024; National Security Agency et al., 2024; Puthal et al., 2025b). Assurance requirements are therefore use-dependent. Rather than assuming that every interaction must be recorded, the framework asks whether sufficient information exists to reconstruct how a consequential outcome was produced.

In Shadow IT, reconstruction often focuses on the artefact, user, data source, configuration, or workflow involved in an incident. In Shadow AI, reconstruction may additionally require evidence of prompts, retrieved content, memory state, model outputs, tool invocations, delegated actions, and the permissions exercised across the execution path. Without such visibility, organisations may be able to identify the AI service involved without being able to explain how a particular output, recommendation, or action was generated.

This element determines whether an AI-use instance is sufficiently observable to support accountability, investigation, and risk management, and where additional execution-path observability, logging, or provenance mechanisms may be required.

Taken together, these elements translate the comparative findings into an assurance assessment. For an AI-use instance, the framework establishes its system and trust boundaries, examines capability and connectivity, determines effective privilege, identifies plausible threat and failure paths, and assesses whether sufficient evidence exists to reconstruct consequential activity. The outcome is an assurance judgement about whether established controls are sufficient, require extension, or leave an execution-path assurance gap.

### 6. Implications for Governance and Assurance

The comparative findings (Section 4) and execution-path assurance framework (Section 5) suggest that governance must operate at the level of the AI-use instance rather than the AI artefact alone. The following discussion examines the implications for governance scope, control sufficiency, and assurance gaps.

#### 6.1. Establishing the Governance Boundary

Many established Shadow IT controls begin by identifying the application, account, device, service, integration, or data flow involved. Although Shadow IT research also examines employee behaviour, workarounds, organisational conditions, and governance (Davison et al., 2021; Lund-Jensen et al., 2016; Kopper and Westner, 2016a; Klotz, 2019), many practical controls ultimately rely on visibility into identifiable technological artefacts.

Table 4 illustrates this across three use instances. Case A shows that even a sophisticated Shadow IT workflow can remain largely assessable through identifiable systems, configurations, credentials, integrations, data flows, and activity records. Case B shows Shadow AI does not automatically create a complex assurance problem where connectivity and privilege remain limited. Case C shows the more significant boundary problem: runtime context, retrieved information, effective privilege, and generated interpretation can participate directly in an action that changes organisational state.

The first assurance question is therefore what needs to be governed. Artefact or service discovery remains a necessary starting point, but it does not always determine the governance boundary. For some AI-enabled uses, that boundary must also capture the task, data and context, effective privilege, generated outputs, connected tools, and resulting actions. The AI-use instance provides this boundary by distinguishing between uses of the same capability that may have different governance and assurance properties.

#### 6.2. When Existing Controls Are Sufficient

Established Shadow IT controls remain the starting layer of assurance. Discovery, identity and access management, data controls, supplier review, logging, sanctioned alternatives, and formal ownership remain applicable where the relevant exposure can be tied to a known service, account, supplier, credential, or data flow. Their sufficiency becomes less certain, however, when the security and governance properties of an AI-use instance depend on runtime context, retrieved information, effective privilege, generated outputs, connected tools, or delegated action.

The worked cases also show that existing controls do not become insufficient simply because AI is involved. In Case A, established discovery, identity, configuration, data-flow, and logging controls can identify and assess much of the assurance-relevant state of the cloud database and reporting workflow, despite its integrations and automation. In Case B, the AI use falls outside required organisational conditions, but the execution path remains relatively limited: there are no connected organisational repositories, additional organisational privileges, or automated downstream actions. Established service, identity, and data controls may therefore provide much of the required assurance.

Case C exposes a different limitation. Product status alone does not establish the relevant assurance problem because the use combines retrieved organisational information, generated classification, distributed privilege, and a write-capable operational tool. Service, identity, and configuration controls may establish the components involved, but they do not by themselves establish what information shaped the classification, which action was selected, or what organisational state was changed. The assurance question is therefore whether existing controls establish enough of the particular AI-use instance to determine what it could access, influence, and change, and how the resulting action was produced.

#### 6.3. Where Additional Assurance Is Needed

The three cases illustrate why additional assurance should be proportional rather than uniform. Case A is sophisticated, but much of its assurance-relevant state remains assessable through established discovery, configuration, identity, data-flow, and logging controls. Case B introduces an external AI service and reduced reconstructability, but no connected organisational resources or delegated action. Case C requires additional execution-path assurance because runtime context and generated interpretation are coupled with organisational data, distributed privilege, and a downstream action.

Execution-path assurance creates an observability problem. For consequential AI uses, knowing that a service was accessed may not be sufficient to reconstruct what occurred. Depending on the use, relevant evidence may include the initiating identity, accessed data or sources, model or configuration, effective permissions, generated outputs, tool calls, approvals, and resulting actions (OWASP Gen AI Security Project, 2026; Gan et al., 2024; National Security Agency et al., 2024). Consequently, assurance requirements become use-dependent rather than reducible to a fixed set of logging controls.

More visibility, however, does not imply recording every employee interaction. The distinction is visible across the cases in Table 4: a disconnected generative task does not require the same assurance as an AI-use instance that retrieves organisational information, exercises additional privilege, and can modify an operational system. Controls can therefore scale with the data, privilege, connectivity, and potential consequences of a use. Where possible, visibility should focus on system-level events such as identity, data access, connector permissions, tool invocation, and downstream action rather than complete conversational content. Where content is retained, its purpose, access, and retention should be appropriately constrained.

A second challenge concerns user behaviour. Excessive monitoring may push employees towards less visible accounts, devices, or services, reducing the intended visibility of the controls. Use-instance assurance therefore requires monitoring mechanisms, usable approved alternatives, and organisational conditions that enable employees to disclose AI use rather than conceal it.

Finally, important evidence gaps remain. Direct organisational studies rarely capture complete Shadow AI execution paths, realised harm is poorly measured, and the effectiveness of different control combinations remains unclear. The execution-path assurance framework therefore requires empirical evaluation against real organisational cases to determine whether it exposes materially important information that artefact-level controls miss, and whether sufficient visibility can be achieved without disproportionate monitoring, privacy intrusion, or administrative burden.

Taken together, the framework suggests that Shadow AI governance should be commensurate with the properties and potential consequences of a particular AI-use instance rather than based on a uniform response to Shadow AI. It helps security, risk, and governance teams define governance boundaries, determine whether established controls are sufficient, and identify where additional execution-path visibility or control is required. These elements also provide a basis for future empirical work to test which parts of an execution path are most useful for detecting, explaining, or reconstructing consequential Shadow AI activity.

### 7. Conclusion

Shadow IT and Shadow AI share common organisational drivers and governance challenges, but governance approaches developed for Shadow IT are not always sufficient for AI-enabled uses. Our comparative systematisation of organisational, security, governance, and AI research shows substantial continuity in the organisational pressures that give rise to shadow use and the associated security, privacy, and governance concerns. Consequently, established controls such as discovery, identity and access management, data protection, supplier review, logging, formal ownership, and sanctioned alternatives remain relevant foundations for governing Shadow AI.

At the same time, these controls can provide only partial assurance when identifying a service or account does not establish what an AI-enabled activity can access, influence, or change. In such cases, the security and governance properties of the activity depend on the execution path realised through a particular AI-use instance, including its capabilities, permissions, connections, outputs, and actions. Governance and assurance must therefore operate at the level of the AI-use instance rather than the AI artefact alone.

The SoK contributes (i) a comparative systematisation of Shadow IT and Shadow AI research, (ii) a governance-centred conceptualisation of the AI-use instance, and (iii) an execution-path assurance framework for determining what should be governed, when Shadow IT controls remain sufficient, and where additional visibility or control may be required. Together, these contributions provide a basis for deciding when existing controls are adequate and when additional assurance is justified.

The evidence reviewed does not suggest that Shadow AI is simply Shadow IT with AI, nor that it is inherently more dangerous. Rather, it suggests that the central governance challenge is determining when artefact-level controls cease to provide sufficient assurance. Direct organisational evidence remains limited, particularly regarding realised harm, control effectiveness, and highly connected or agentic uses. Future work should therefore examine whether execution-path assurance identifies material risks that artefact-centred approaches fail to detect and explain. Future work should also validate the framework with cybersecurity, governance, and risk practitioners and examine its application to real organisational Shadow AI cases.
