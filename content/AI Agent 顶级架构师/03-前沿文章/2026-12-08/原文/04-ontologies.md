# 原文存档｜Towards Trustworthy AI Agents through Ontologies, Knowledge Graphs and Agent Memory Management

> 来源：arXiv 2611.41223　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2611.41223
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

AI agents are evolving from conversational assistants into autonomous systems that reason, plan and act on behalf of people and organisations. Their weak points are increasingly found not in the language model itself but around it: in what the agent remembers, in how its knowledge is grounded, in how it shares knowledge with other agents, and in how much we can trust its actions. This white paper is the joint statement of the speakers and panelists of the Olympia AI Data Infrastructure Summit 2026 (Heraklion, Crete, 4–5 November 2026), which brought together researchers in knowledge representation, AI agents and data management, and industrial research and development leaders. We state eleven shared principles, summarise the state of the art on enterprise ontologies, neuro-symbolic knowledge engineering, agent memory, trustworthy autonomy and data infrastructure, introduce a reference view and a minimal formal vocabulary that connects these topics, and formulate
the open questions and shared intentions that we consider most important.
Our central position is that agent memory is a decision problem over information, not merely a storage problem, and that ontologies and knowledge graphs are best seen as a reliability and structure layer inside hybrid memory architectures.

Keywords: AI agents, agent memory, ontologies, knowledge graphs, neuro-symbolic AI, ontology-based data access, trustworthy autonomy, data infrastructure

### 1 Introduction

Large language models (LLMs) have made it possible to build software agents that interpret goals expressed in natural language, decompose them into steps, call tools and act on enterprise systems [83, 69]. As such agents move from demonstrators to products, their limitations become clear:
from time to time they forget or misremember, they hallucinate [33],
they use long contexts unevenly [44], and they are often inconsistent:
the same question, asked in a different way, may receive different and even
contradictory answers [22]; moreover, they offer few
guarantees about the actions they take [64, 27].
At the same time, organisations hold decades of investment in structured data, ontologies and knowledge graphs [28, 55], which encode exactly the kind of explicit, shared and auditable knowledge that agents lack.

The Olympia AI Data Infrastructure Summit 2026, hosted by FORTH in Heraklion, Crete, and supported by Huawei, was organised around this tension and around its motto, “Data shapes memory, Knowledge drives intelligence.” Its three themes were (i) agent memory infrastructure, (ii) enterprise ontology, and (iii) the future of AI data infrastructure. Over two days, three keynotes [65, 7, 32], fifteen invited talks [56, 17, 85, 13, 4, 20, 37, 73, 53, 80, 60, 9, 76, 45, 34] and a panel [29] addressed one central question:

How can ontologies and structured knowledge become a practical foundation for AI agents that remember, reason, and act reliably?

The question deliberately connects three communities, namely ontology and knowledge-representation researchers, AI-agent researchers, and industrial R&D leaders, and asks to move beyond the general claim that knowledge graphs improve AI: what do ontologies actually contribute to agent memory, what can be implemented today, and what is still missing for dependable products?

At the closing session, participants agreed to write a short white paper that records the shared view of the summit. This document is that paper. Section 2 states our principles and shared intentions. Section 3 introduces a reference view and a minimal vocabulary. Sections 4–8 review the state of the art and the work presented at the summit.
Section 9 records the questions debated in the panel,
Section 10 lists open questions, and finally Section 11 concludes.

### 2 The Olympia 2026 Statement

### 3 A Reference View and a Common Vocabulary

#### 3.1 Reference view of an enterprise agent

Figure 1 shows the reference view used throughout the summit. An LLM
performs reasoning and planning, the subsymbolic component, inside a
perceive–plan–act–observe loop [83]. The agent uses tools and
enterprise systems and maintains several kinds of memory: following the
cognitive-architecture view of language agents [69], we
distinguish working memory (the context window), episodic memory
(experiences and reasoning traces), semantic memory (facts and entities) and
procedural memory (skills and plans). Semantic memory is grounded in the
enterprise ontology and knowledge graph, the symbolic
component [28, 54]. The knowledge graph, however, is only
part of the picture: while it provides a persistent and shared representation of
facts, agent memory also encompasses episodic experiences, procedural knowledge,
the working context and other task-dependent state needed for reasoning and
action. Finally, the agent shares knowledge and memory with other agents and with
people.

Figure 1: Reference view of an enterprise AI agent. The markers show where the panel questions sit (Section 9): (1) what the agent remembers, (2) keeping memory consistent and trustworthy with ontologies, reasoning and provenance, (3) the architecture as a whole. The fourth question concerns how all of this becomes a product.

#### 3.2 A minimal formal vocabulary

To keep the discussion concrete, we fix a small vocabulary. Its purpose is common understanding, not a complete semantics.

#### Ontology and knowledge graph.

An ontology is a triple O=⟨C,R,A⟩O= C,R,A of classes CC, relations RR and axioms AA. A knowledge graph is a set of facts G⊆I×R×IGeq I× R× I over individuals II, such that O∪GO G is consistent.

#### What an agent remembers.

The memory of an agent at time tt is Mt=⟨W,E,S,P⟩M_{t}= W,E,S,P (working, episodic, semantic, procedural), with semantic memory grounded in the graph, S⊆GSeq G. An item xx is retained only if it is worth its cost:

| 𝑘𝑒𝑒𝑝⁡(x)⇔𝑣𝑎𝑙𝑢𝑒⁡(x)−𝑐𝑜𝑠𝑡⁡(x)>θ.{keep}(x){value}(x)-{cost}(x)>. |
| (1) |

#### Consistent and trustworthy memory.

An update Δ yields Mt+1=Mt⊕ΔM_{t+1}=M_{t} and is accepted only if O∪St+1O S_{t+1} remains consistent.
However, logical consistency alone does not establish factual correctness or action acceptability; these also require applicable evidence, version checks, and task-specific constraints [35].
Every memory item carries provenance 𝑝𝑟𝑜𝑣⁡(x)=⟨𝑠𝑜𝑢𝑟𝑐𝑒,𝑡𝑖𝑚𝑒⟩{prov}(x)={source},{time} [42], and a low confidence triggers retrieval of evidence instead of reliance on memory,
i.e., the agent doesn’t blindly trust everything it remembers:

| 𝑟𝑒𝑡𝑟𝑖𝑒𝑣𝑒⁡(x)​ if ​𝑐𝑜𝑛𝑓​(x)<τ.{retrieve}(x) if {conf}(x)<. |
| (2) |
Note that this resembles cache validity: a low-confidence memory is like a possibly stale cache entry, and retrieving evidence is the equivalent of revalidating it at the source.

#### Architecture.

Given an observation oto_{t}, the agent’s policy π chooses an action using what it recalls, at=π⁡(ot,𝑟𝑒𝑐𝑎𝑙𝑙⁡(Mt,ot))a_{t}=(o_{t},{recall}(M_{t},o_{t})). Questions qq over enterprise data DD are answered through the ontology and mappings, as certain answers [61, 82]:

| 𝑎𝑛𝑠⁡(q)=𝑐𝑒𝑟𝑡⁡(q,⟨O,𝑚𝑎𝑝𝑝𝑖𝑛𝑔𝑠,D⟩).{ans}(q)={cert}(q, O,{mappings},D). |
| (3) |

#### From research to product.

An organisation adopts an ontology-based approach when 𝑔𝑎𝑖𝑛⁡(𝑞𝑢𝑎𝑙𝑖𝑡𝑦)>𝑐𝑜𝑠𝑡⁡(𝑏𝑢𝑖𝑙𝑑+𝑚𝑎𝑖𝑛𝑡𝑎𝑖𝑛){gain}({quality})>{cost}({build}+{maintain}).

### 4 Enterprise Ontologies and Knowledge Graphs

#### State of the art.

Ontologies, as explicit specifications of a shared conceptualisation [26], have long been used to integrate heterogeneous information, and knowledge graphs [28] made the approach mainstream in industry [55]. Long-lived standards show both the value and the cost of a carefully designed core ontology: the CIDOC Conceptual Reference Model (ISO 21127) is an event-centric ontology for cultural heritage information maintained for more than two decades [15].
Mappings of existing sources to ontologies can be leveraged for building Materialized Knowledge Graphs [46], or Virtual Knowledge Graphs [6].
The benefits of the materialized approach are:
(a) flexibility in transformation logic (including ability to curate and fix problems), (b) faster responses (in query answering but also in other tasks, e.g., if one wants to use it for applying an entity matching technique), (c) decoupling of access load from the underlying sources, and (d) decoupling of the release management of the integrated resource from the management cycles of the underlying sources.
However, the materialized approach requires
paying the cost for hosting the warehouse, and refreshing it periodically [46, 17].
On the other hand, one advantage (but in some cases disadvantage) of virtual integration is the real-time reflection of source updates in integrated access. In general, the higher complexity of the system (and the quality of service demands on the sources) is only justified if immediate access to updates is indeed required.
In general, hybrid approaches are required.

Integrating many independently created datasets requires instance matching, link discovery and services for dataset search and integrated querying [49, 12],
however AI-assisted methods could greatly reduce the required cost (e.g., [47]).
Moreover querying knowledge graphs at scale raises its own challenges [36].
Exploratory access methods such as faceted search help users who do not know the schema [77]. Knowledge representation research on temporal knowledge, action theories and belief revision provides the formal tools to describe how a knowledge base should change [1, 24].

#### At the summit.

Doerr discussed knowledge about the past, which rests on evidence and interpretation; event-centric models with provenance make it integrable [16], and LLMs now make it possible to create very large knowledge bases [17]. Collarana argued that knowledge graphs give agents a world model with semantics, stable identifiers, provenance, constraints and governance, and that agents can make costly curation continuous [13]. Calvanese’s keynote presented knowledge graphs from an industrial perspective, where virtual knowledge graphs let the ontology reach data where it lives [7].
In enterprise settings, these capabilities can improve auditability, provenance tracking, regulatory compliance and the consistency of decisions taken across agents and human operators.

#### Challenges.

Enterprises must decide how broad an ontology should be, who is accountable for its correctness, and how to keep mappings, vocabularies and links current as sources change; they rarely have the governance structures of standardisation bodies.

### 5 Neuro-Symbolic Knowledge Engineering

#### State of the art.

The relationship between LLMs and knowledge graphs is one of the most active research areas [54, 57]. Knowledge graph embeddings [5, 18] scale to large graphs but mostly ignore schema and reasoning, and machine learning for the Semantic Web has highlighted the need to combine both views [19]. In the other direction, LLMs can draft ontologies, suggest alignments, extract facts and translate questions into structured queries; for event-centric ontologies, prompting with ontology path patterns improves query generation [50]. Ontology change, including evolution, versioning and debugging, has been studied as a family of problems [24], and LLM-driven evolution revives it at a new scale.

#### At the summit.

Bassiliades presented neuro-symbolic approaches in which LLM-generated ontology drafts are validated and refined by symbolic reasoning
[68], while ontological constraints guide knowledge-graph completion [67], as discussed in his summit talk  [4].
d’Amato showed that most of the embedding-based link prediction methods ignore the schema,
that common benchmarks discard it, and that explanations need a unified evaluation protocol [20].
Pan discussed the shift from scaling model parameters to scaling agent systems,
arguing that larger models do not remove the long-tail knowledge problem and that
longer contexts are not enough, since relevant evidence gets lost in long
prompts [44]; instead, agents need graph-based retrieval,
structured task state, ontology-guided reasoning and coordination, and must scale
along memory, state and collaboration as well [56, 54].

#### Challenges.

We lack agreed measures of the quality and business value of an ontology, methods to explain automated changes to their owners, and benchmarks that keep the schema.

### 6 Agent Memory and State

#### State of the art.

Retrieval-augmented generation treats an external corpus as non-parametric memory [43], and graph-based variants exploit structure for multi-hop questions and summarisation [21]. Agent architectures increasingly manage memory explicitly: MemGPT pages information between a limited context and external storage [52], and generative agents store, retrieve and reflect on experiences [59]. Larger context windows do not remove the need, since models use long contexts unevenly [44]. At the serving layer, memory management determines the efficiency of LLM inference [41].

#### At the summit.

Zhao identified a “state wall” between evolving agentic state
and runtime decisions [85]. His related work addresses complementary
aspects of efficient state management and adaptive execution:
cost-aware reduction of shared intermediate state for sequential
pattern matching, with relevance to applications such as GraphRAG
[84]; transformations of training states to enable
dynamic parallelism in deep learning through parallelizable tensor
collections [81]; and adaptive parallelism
and experience dispatch for agentic reinforcement learning under
dynamically changing context lengths [70].
Khan argued that the AI harness (retrieval, tools, memory and orchestration) largely decides reliability, and presented knowledge-graph-based retrieval for matching, alignment and fact checking [37]. Magoutis showed that memory is central to serving LLMs and that scaling AI services means moving state across nodes [45].
Shang-Ling Jui presented Learn–Preserve–Verify–Interpret (LPVI), distinguishing candidate generation, preservation of specified constraints and semantics, independent verification, and interpretation for engineering decisions  [34]. The framework emphasizes that guarantees depend on explicit assumptions and that evidence must remain applicable to the artifact and specification versions concerned.

#### Challenges.

The value of a memory item, Eq. (1), is only known in the future, while its costs are paid now; forgetting, decay and revision are equally hard. Belief revision [1] offers principled starting points that have not yet been connected to LLM agents.
In general, agent memory maintenance mirrors cache admission and replacement, where the optimal eviction decision depends on future accesses; agent memory adds semantic dependencies between items, so evicting or abstracting one item may invalidate others.

### 7 Trust, Verification and Safe Evolution

#### State of the art.

Autonomy should be characterised by functionality rather than by techniques, and trustworthy autonomous systems require far more than machine learning [64, 27]. Model checking provides strong guarantees for systems with explicit models [11], but LLM-based agents lack such models and are prone to hallucination [33]. Multi-agent settings add questions of cooperation and incentives [8].

#### At the summit.

Sifakis framed autonomy and trust as system-level properties that require rigorous design and validation, and argued that symbolic AI is needed [65].
Chalkiadakis presented a novel methodology for uncertainty-driven adaptive exploration, that allows agents to evolve safely from experience [3, 9]. Shang-Ling Jui distinguished statistical, semantic and formal levels of assurance [34].

#### Challenges.

Assurance must become explicit per capability, and self-evolving agents must preserve the constraints in OO and the traces in their episodic memory as they change.

### 8 Data Infrastructure, Learning and Applications

#### State of the art.

Decades of data-management research on query optimisation [30], statistics for estimation [31], data integration and ETL [79, 66],
semantic active caching [71], scalable query processing [51],
transactions [25], access control [63] and constraints [39] provide building blocks that agent memory can reuse. Intentional analytics replaces declarative queries with analytical intentions [78]. Continual and decentralised learning must avoid catastrophic forgetting [38]. Shared benchmarks have driven progress in semantic indexing and question answering [74], where multi-label classification plays a central role [75], and machine learning for scientific data provides demanding domains [72].

#### At the summit.

Ioannidis’s keynote addressed the future of data infrastructure in the agentic era, in which agents become first-class users of data systems and memory, provenance and governance become infrastructure concerns [32]. Vassiliadis argued that users should state intentions and receive data stories [80].
Pitas presented decentralised networks of agents that teach and learn from each other without catastrophic forgetting [60]. In particular, the Learning-by-Education Node Community (LENC) framework enables agents to exchange and accumulate knowledge through teacher–student interactions, while preserving previously acquired capabilities. This provides an interesting perspective on collaborative agent learning and the mechanisms through which agents can share and retain knowledge across distributed environments.
Tsoumakas discussed efficient relation extraction [10],
clinical coding [14],
scientific summarization [58],
custom retrieval-augmented generation, continual learning and data-science agents
[40, 76].
Paliouras presented BioASQ not only as a challenge but as a long-standing
infrastructure and ecosystem for semantic extraction from the biomedical
literature: for more than ten years it has provided curated benchmark datasets,
shared evaluation services and a common methodology, around which a community of
more than 180 teams from 41 countries has formed [74, 53].
Its impact extends beyond research: the US National Library of Medicine moved to
fully automated MeSH indexing, showing how a sustained evaluation infrastructure
can carry methods from research into operational use.
Tsagkatakis presented agentic frameworks for space data, from semantic access and agent memory to operational services [73].

### 9 The Panel: Ontology and Agent Memory

The panel [29] brought together complementary perspectives on data infrastructure, reasoning and data access, knowledge representation and evolution, data systems, and learning over knowledge graphs. It addressed four questions.

1. 
What should an AI agent actually remember? Today’s agents keep summaries, retrieve documents and use knowledge graphs. Which facts, entities, events, preferences, goals, and actions and decisions should be represented explicitly, and where do ontologies make a fundamental difference compared with information-retrieval indexes and vector stores?

2. 
How do we keep agent memory consistent, evolving and trustworthy? How should agents update memory, handle conflicts and separate facts from assumptions; when should they retrieve evidence rather than trust what they remember (Eq. 2); and how can a data system manage memories for hundreds of thousands of agents in parallel?

3. 
What is the right architecture? Knowledge graph, ontology-based data layer (Eq. 3), vector store, relational database, or a combination; what belongs in the foundation model and what in explicit representations, tools and reasoning services; and how should data be stored and managed for the right trade-offs in latency, scalability, cost and maintainability?

4. 
What would it take to build a product capability within two years? Which use case should be prioritised, what is the biggest remaining obstacle (knowledge acquisition, ontology construction, integration, reasoning performance, evaluation, privacy, or the cost of memory), and what measurable improvement would convince a product team?

#### Main points of the discussion

#### What should an agent remember?

Although cognitive science has long distinguished several forms of memory, the
agent community currently focuses mostly on the harness around the model:
retrieval, tools and orchestration. The panel argued that the memory embedded in
a model’s parameters is not explainable, whereas symbolic memory is: explainability
therefore requires symbolic representations with clear semantics. Beyond
explainability, symbolic AI offers a persistent semantic layer, a shared point of
reference across agents and people, an internal state that can be queried, and the
ability of an agent to introspect on what it knows. Memory should also support
several levels of abstraction; abstraction can itself be seen as a principled form
of forgetting. Two dimensions of symbolic semantics should not be overlooked: the
temporal dimension (when something held) and the procedural dimension (how things
are done). Since graphs are everywhere, graphs and AI agents meet at many points:
knowledge graphs can help users both before prompting, by structuring the request,
and after it, for example to calibrate answers. Neuro-symbolic combinations can
also counter the overconfidence of neural models, which is a precondition for
trust. Overall, the panel saw agent memory as multi-modal and multi-layered,
and stressed that the purpose of an agent, and of its memory, should be made
explicit; this calls for goal modelling and for benchmarks that measure whether
memory serves those goals.

#### Negative knowledge and counterfactual reasoning.

Another point raised in the panel, which found wide agreement, concerns the role
of negative knowledge and counterfactual reasoning. Agents need to
represent not only what holds, but also what is known not to hold: failed
actions, rejected hypotheses, excluded options, or properties that an entity
explicitly lacks. Most knowledge graphs follow the open-world assumption, in which
missing facts are simply unknown rather than false [62], so such
knowledge must be stated explicitly [2]. Logical
formalisations of ontologies make this possible: for instance, the first-order
logic expression of the CIDOC Conceptual Reference Model supports reasoning
with negated properties [48]. Counterfactual reasoning, that is,
reasoning about what would have happened under different conditions, is equally
central to human cognition and to the way people combine and blend
concepts [23]; for agents, it supports planning, explaining
decisions and learning from mistakes.

#### Consistent, evolving and trustworthy memory.

Symbolic representations make it possible to separate facts from assumptions, a
distinction that is hard to maintain in purely neural memory. Full consistency,
however, is probably not achievable across all layers of memory, and what counts
as a consistency violation or a conflict may itself depend on the context in which
the knowledge is used.
As agents increasingly share and update common knowledge, mechanisms for provenance-aware conflict resolution, ownership management and coordination of concurrent memory updates become essential infrastructure capabilities.

#### Architecture.

On how to store and manage memory for the right trade-offs in latency,
scalability, cost and maintainability, the panel agreed that there is no single
answer: the appropriate combination of knowledge graphs, ontology-based data
access, vector stores and relational databases depends on the use case.

#### A product within two years.

The panelists identified medicine, e-science, the environment and decision support
for companies as priority use cases. They proposed pushing computation as close to
the data as possible, both for efficiency and for privacy. Two breakthroughs were
seen as necessary: operationalising trustworthiness, so that trust becomes
a measurable and enforceable property rather than an aspiration, and
blending the bottom-up approach of large language models with the top-down
approach of symbolic AI.

### 10 Open Questions

Table 1 relates the summit contributions to the principles of Section 2. We consider the following questions the most important.

Q1. 
How broad should an enterprise ontology be, and how should responsibility for its correctness be shared between domain experts, engineers and agents?

Q2. 
What is a meaningful quality measure for an ontology, one that captures business value and not only logical consistency?

Q3. 
Which ontology changes can be delegated to LLMs, and how can every accepted change be explained to its owners?

Q4. 
How can the value of a memory item be estimated before it is needed, and how should forgetting, decay and revision be implemented?

Q5. 
How should semantic memory stay consistent with the enterprise knowledge graph when either changes?

Q6. 
Which memory abstractions should data and serving infrastructures expose, so that many agents can work in parallel without losing state?

Q7. 
Which levels of assurance can realistically be offered for LLM-based agents, and how should their limits be communicated?

Q8. 
How can access policies be defined over semantic memory, and how can conflicting writes by different agents be reconciled?

Q9. 
Which shared benchmarks would advance agent memory and ontology quality, in the way BioASQ advanced biomedical semantic indexing?

Q10. 
How should explanations, for link predictions as well as for agent actions, be evaluated reproducibly?

Q11. 
How should humans be kept in the loop in practice: which decisions require
human approval, at what level of detail should agents explain themselves, and
which modes of collaboration and training between AI and domain experts should be
installed for organizing human approval in a scalable way? More broadly, how can
humans act as agents themselves, sharing and enriching knowledge and memory with
AI agents almost as peers, with ontologies and knowledge graphs as persistent
stores of the results of this interaction?

Table 1: Summit contributions and the principles they most directly support. The mapping is indicative.

| Contributor |
| Contribution |
| Principles |
| Sifakis |
| Trustworthy autonomous agents (keynote) |
| P2, P8, P11 |
| Calvanese |
| Knowledge graphs from an industrial perspective (keynote) |
| P5, P6 |
| Ioannidis |
| The future of data infrastructure in the agentic AI era (keynote) |
| P3, P6 |
| Pan |
| From parameter scaling to agent scaling |
| P3, P4, P11 |
| Doerr |
| Challenges of knowledge about the past |
| P5, P10, P11 |
| Zhao |
| State management for agentic AI systems |
| P1, P3 |
| Collarana |
| Grounding AI agents in enterprise knowledge |
| P5, P10 |
| Bassiliades |
| Neuro-symbolic ontology engineering and KG completion |
| P4, P8, P11 |
| d’Amato |
| Neural-symbolic link prediction and explanations |
| P4, P9, P11 |
| Khan |
| Graph-native LLMs and the AI harness |
| P2, P3, P9 |
| Tsagkatakis |
| Agentic frameworks for space data management |
| P3, P6 |
| Paliouras |
| The BioASQ challenge |
| P9, P11 |
| Vassiliadis |
| From analytic intentions to data stories |
| P5, P11 |
| Pitas |
| Decentralized machine learning |
| P7 |
| Chalkiadakis |
| Safe uncertainty-driven adaptive exploration |
| P7, P8 |
| Tsoumakas |
| From semantic extraction to autonomous agents |
| P6, P7, P11 |
| Magoutis |
| Autoscaling of AI services |
| P3, P6 |
| Shang-Ling Jui |
| Ontology, memory and verifiable reasoning |
| P1, P5, P8, P11 |
| Plexousakis |
| Panel: knowledge representation, evolution and reasoning |
| P1, P10, P11 |
Figure 2: The white paper at a glance: from the central question and the core position of the summit, through shared principles, a reference view and vocabulary, panel insights and the state of the art, to open questions and shared intentions towards trustworthy AI agents.

### 11 Conclusions

The summit showed a remarkable convergence. Researchers in knowledge representation, knowledge graphs, data management, machine learning, distributed systems and formal verification arrived, from different directions, at the same conclusion: dependable AI agents require explicit semantics, explicitly managed memory and explicit assurance. Agent memory is a decision problem over information; ontologies and knowledge graphs are a reliability and structure layer within hybrid architectures; and the central research challenge is to combine learned flexibility with explicit, testable constraints while measuring utility, cost and risk. We invite the wider community to join us in addressing the questions above.
Figure 2 summarises the paper at a glance.

### Acknowledgements

We thank the Foundation for Research and Technology – Hellas (FORTH) for hosting the summit and Huawei for supporting it, in particular See Yeen Tan, Shen Yan and Yongjian Lyu. We thank Hong Zhou for the opening address, the session chairs Theodore Patkos and Giorgos Flouris, the local organising team at FORTH-ICS, Lida Harami, Maria Moutsaki and Michalis Mountantonakis, and all participants for two days of ideas and dialogue.
