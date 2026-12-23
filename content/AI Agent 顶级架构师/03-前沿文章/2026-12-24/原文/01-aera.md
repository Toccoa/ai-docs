# 原文存档｜AERA: Agent-Based Evaluation of Reference Architectures and Blueprints

> 来源：arXiv 2612.34289　｜　日期：2026-12-21
> 原文链接：https://arxiv.org/abs/2612.34289
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Reference architectures and blueprints are evaluated through expert review, checklists and case studies. These methods rely on individual judgement and are difficult to reproduce.
They do not determine how well and how easily an independent consumer can build a conforming system from the artefact.
Practitioners increasingly let coding agents build systems from such artefacts, so an artefact now also has to be agent-ready. Since agents can be run repeatedly with and without an artefact, this can be measured.
We propose AERA, a method that evaluates reference architectures and blueprints by analysing the outcomes of coding agents.
The same agent solves the same task (A) without material, (B) with the artefact and (C) with length-matched generic documentation (placebo).
Hidden checks, derived from the artefact’s requirements, are aggregated into a requirement score. Comparing B and A separates the artefact’s contribution from the agent’s knowledge, comparing B and C separates it from the effect of more context. Per-requirement comparisons show what the artefact does not carry.
We demonstrate the method using an MLOps blueprint with four tasks, 63 hidden checks, six agent configurations and 780 runs.
For a registry-based training task, the blueprint increased the requirement score of every configuration below the maximum, by +0.14+0.14 to +0.36+0.36 on a scale of 0 to 1, whereas the placebo did not. Where strong models solved a task unaided, the blueprint increased token usage up to 3.4 times without raising the score. AERA makes agent-readiness measurable and adds a quantitative, repeatable, instantiation-based measurement to architecture evaluation.

#### keywords

### 1 Introduction

AI-assisted software development is now the norm. Of nearly 5,000 respondents to the 2025 DORA study, 90% use AI tools (Google Cloud DORA Team, 2025), and most agent-assisted pull requests in open-source projects are merged, although almost half of them need human revision, often to meet project-specific standards (Watanabe et al., 2026). Practitioners anchor coding agents to reference implementations (Böckeler, 2025) and give them context files that describe procedures, implementation details and architecture (Chatlatanagulchai et al., 2026). A reference architecture or blueprint that used to be read by architects and developers is now also read, and executed, by an agent acting on their behalf. This adds a quality attribute alongside human understandability, the artefact’s agent-readiness. An artefact is agent-ready if it is operationally complete and unambiguous enough for an agent to instantiate it as a working system that meets the requirements the artefact addresses. Whether guidance written for agents improves their results is not settled. For context files in a repository, studies found no change in task success and disagree on run time and cost (Lulla et al., 2026; Gloaguen et al., 2026). Curated skills, in contrast, raised pass rates in every configuration studied (Li et al., 2026).

Reference architectures are evaluated mainly through experiments and case studies with their own instantiations, through expert reviews and through scenario-based methods such as ATAM/R (Moreira et al., 2026; Angelov et al., 2014). In a recent mapping of 139 evaluation studies, 65 evaluate no instance of the architecture at all, and the authors identify a lack of assessment methods that focus on instantiation (Moreira et al., 2026). None of these methods tests whether an agent can instantiate a working system from the artefact, so none of them measures its agent-readiness.

We propose AERA (Agent-Based Evaluation of Reference Architectures and Blueprints), a method that measures how well an architecture artefact, such as a reference architecture or a technology-specific blueprint, guides coding agents in instantiating it. Unlike agent benchmarks, which vary the agent on fixed tasks, AERA holds the agent constant and varies the guidance. The same agent solves the same task without guidance (A), with the whole artefact (B) and with length-matched generic documentation (C, placebo). Hidden checks test only what the artefact prescribes, at its level of abstraction. They are derived from the requirements it addresses rather than from an implementation, are validated before the runs and yield a requirement score. It is complemented by uptake, which shows whether a run actually built on the artefact, and by efficiency in turns, tokens and cost. AERA thus provides a quantitative, repeatable measurement of a reference architecture that does not rest on the judgement of reviewers or designers. Because the agent is the intended consumer, the construct is agent-readiness, and the method complements evaluation with practitioners rather than replacing it.

We evaluate the method on a blueprint for MLOps, a domain with several published reference architectures (Kreuzberger et al., 2023; Kumara et al., 2025; John et al., 2025), none of which has been instantiated under controlled conditions. Four tasks cover the blueprint’s two training variants and two deployment targets. The tasks are run through two agent harnesses and six agent configurations, because agent-readiness is a property of the pair of artefact and agent. The evaluation addresses three research questions about AERA.

• 
RQ1 (Sensitivity): Does AERA measure a difference between guidance by the artefact and no guidance (B vs. A) and between the artefact and length-matched generic documentation (B vs. C), and on which tasks?

• 
RQ2 (Diagnosis): Does AERA show which requirements the artefact helps agents to satisfy, to what extent agents use it, and at what cost?

• 
RQ3 (Robustness): Do the results of AERA hold across model capability (the score without guidance), agent harness and model family?

The paper makes three contributions. (i) AERA, an evaluation method for reference architectures with requirements derived from the literature, conditions that include a length-matched placebo, hidden checks with staged validation and a requirement mapping repeated by an independent second rater, an uptake check, decision rules and a checklist for applying it (Section 4). (ii) The AERA framework, the software that carries out a study. Its architecture separates a fixed core from plug-ins per harness and task kind, and it comes with an isolation contract for agents that operate infrastructure and an open-source implementation (Weeger, 2026) (Section 5). (iii) A demonstration on an MLOps blueprint with 63 hidden checks and 780 runs (Sections 6 and 7) that evaluates the blueprint and ends in a verdict on the blueprint, with a replication package on Zenodo (Weeger et al., 2026).

In this paper, a reference architecture is a generic architecture for a class of systems in a domain (Cloutier et al., 2010; Angelov et al., 2012). A blueprint is a technology-specific concretisation of such an architecture, which can include a reference implementation, code that realises the architecture, and guidance on how to use and adapt it. Section 2 positions the work, Section 3 describes the research approach, Sections 4 and 5 present the method and the framework that implements it, Section 6 applies them to the MLOps blueprint, and Section 7 reports the results. Section 8 discusses the results, Section 9 the threats to validity, and Section 10 concludes the paper.

### 2 Related Work

This study draws on three lines of work. The first evaluates reference architectures, the second guides coding agents with architectural and procedural knowledge, and the third uses agents to evaluate engineering artefacts.

#### 2.1 Evaluating Reference Architectures

Reference architectures abstract recurring solutions for a domain and are meant to be turned into concrete systems (Cloutier et al., 2010; Angelov et al., 2012). Their design can follow dedicated processes, such as the procedure of Galster and Avgeriou (2011) for empirically grounded reference architectures. Existing evaluation methods fall into three groups. Scenario-based methods adapt ATAM (Kazman et al., 2000) to the reference-architecture level, and ATAM/R adds qualities such as buildability, applicability and completeness (Angelov et al., 2008; Angelov et al., 2014). AgentArcEval (Lu et al., 2026) adapts scenario-based evaluation to the architecture of foundation-model-based agents. AERA reverses the direction and lets coding agents build systems from a reference architecture to evaluate it. Checklist-based methods, for example the FERA checklist (Santos et al., 2013) within the ProSA-RA process (Nakagawa et al., 2014), inspect whether the description of a reference architecture contains the elements it should. Empirical studies examine benefits and drawbacks in practice (Martínez-Fernández et al., 2015). Systematic mappings show that most reference architectures are evaluated only weakly, if at all (Garcés et al., 2021; Moreira et al., 2026). A mapping of 162 reference architectures classifies 24% of them as not evaluated at all and 54.3% as only minimally evaluated, through toy examples, expert opinion or laboratory experiments. Only 21.6% reach the two highest maturity levels, use in industrial case studies or in industry (Garcés et al., 2021). The authors of a recent mapping of evaluation studies name “the lack of instantiation-focused assessment methods” as a research gap (Moreira et al., 2026). No existing method turns buildability or completeness into a measurable outcome of an independent instantiation.

MLOps reference architectures and frameworks are derived from a literature review, a tool review and interviews (Kreuzberger et al., 2023), from grey literature validated with a survey and expert interviews (Kumara et al., 2025), or from case companies (John et al., 2025). A controlled experiment shows that semi-formal diagrams improve the understandability of MLOps system architecture descriptions for human readers (Warnett and Zdun, 2024). The experiment evaluates the form of the description rather than a specific reference architecture. No study builds a system from an MLOps reference architecture under controlled conditions and measures whether the resulting system meets the requirements it is meant to address.

#### 2.2 Architectural and Procedural Context for Coding Agents

Reviews of LLMs for software architecture report that 93% of the studies give no information on how the model output was validated (Esposito et al., 2026) and call for reproducible evaluation protocols (Bucaioni et al., 2026). A small and recent body of work feeds architectural artefacts to coding agents: architectural documentation improves conformance of the generated code (Cervantes et al., 2026), and the format of an architecture specification matters little for the strongest models but recovers much of the capability gap for weaker ones (Canedo, 2026). Both evaluate the generated code, not the artefact, and neither controls for the amount of context.

Several studies test whether context files for coding agents help, and their results diverge (Gloaguen et al., 2026; Lulla et al., 2026; Khatri, 2026; Li et al., 2026). A mining study of 2,303 agent context files finds that they mostly carry functional context such as test procedures (75.9%), implementation details (70.8%) and architecture (68.1%), and rarely non-functional requirements (Chatlatanagulchai et al., 2026). Gloaguen et al. (2026) find that context files, whether generated by an LLM or written by the developers, do not raise task success on issue-fixing tasks and increase inference cost by more than 20%. Khatri (2026) bounds the effect of the context strategy on correctness to at most 10–15 percentage points by equivalence testing. Lulla et al. (2026) observe comparable task completion with a 28.6% lower median runtime and 16.6% fewer output tokens. Curated skills, in contrast, raise the average pass rate in SkillsBench by 16.6 percentage points, with gains in every one of 18 model and harness configurations (Li et al., 2026). The studies differ in tasks, agents and number of runs, and none of them separates the content of the material from its amount, which makes their diverging results hard to interpret. AERA uses repeated runs and a length-matched placebo, and targets greenfield tasks that start from an empty workspace.

#### 2.3 Agent-Based Evaluation of Artefacts

Outside software architecture, a measurement pattern has emerged in which the agent is held constant and the artefact varied. ADK Arena proposes LLM-as-a-Developer, in which a coding agent replaces the human developer, learns the API of an agent framework from its documentation and writes and repairs agent code until the tests pass. Holding this developer constant across 51 frameworks turns the generation effort into a proxy for API usability (Huang et al., 2026). SWD-Bench evaluates repository documentation by whether an LLM can locate and implement the functionality it describes (Wang et al., 2026a). In practice, Netlify’s AXIS provides tooling and a scoring framework that measures how well services work for AI agents (Netlify, 2026).

Agent benchmarks for terminal tasks, deployment, DevOps and ML engineering (Merrill et al., 2026; Wang et al., 2026b; Tang et al., 2026; Chan et al., 2025) hold the guidance constant and vary the agent. Studies on the rigour of such benchmarks provide design elements that we reuse. The Agentic Benchmark Checklist shows that flaws in task setup and reward design can misestimate agent performance by up to 100% and derives guidelines for rigorous agentic benchmarks (Zhu et al., 2025). τ-bench grades the final state of the environment against an annotated goal state and measures reliability over repeated trials (Yao et al., 2025), and Kapoor et al. (2025) call for cost-aware reporting and hold-out sets that prevent overfitting to the benchmark.

Whether LLMs can substitute for human participants in software engineering research is debated. Gerosa et al. (2024) discuss them as a possible substitute for human subjects, whereas Rafati et al. (2026) find that LLMs perform substantially better than humans when evaluating the vocabulary of conceptual modelling languages, which challenges their use as a stand-in for human evaluators. We do not use the agent as such a surrogate. We treat it as the intended consumer of the artefact, whose outcome measures how well the artefact serves that consumer, not human readers.

### 3 Research Approach

We develop AERA as a design science artefact (Hevner et al., 2004) and follow the process of Peffers et al. (2007).

Problem. We address two problems. First, reference architectures are rarely evaluated through instances that their designers did not build, and assessment methods that focus on instantiation are missing (Moreira et al., 2026). Second, the consumer of such artefacts is changing. Coding agents now read and instantiate them alongside human developers, and no existing evaluation method measures how well an artefact guides an agent.

Objectives. We derive ten method requirements for AERA (MR1–MR10) from research on the evaluation of reference architectures and on the methodology of agent benchmarks. Each requirement is traced to the sources that support it (Table 1).

Design and development. The method and its framework were developed iteratively. Pilot runs on the demonstration artefact served as formative evaluation and shaped the calibration rules and the isolation contract.

Demonstration and evaluation. We apply AERA to one case, an MLOps blueprint. The confirmatory runs, carried out after the protocol was frozen, form the summative evaluation. The three research questions concern properties of AERA itself and are answered with the data that AERA produces. For sensitivity (RQ1), we compare, for each task and agent configuration, the runs with the artefact against those without material and against those with the placebo. For diagnosis (RQ2), we compare the fulfilment of each artefact requirement, the uptake of the artefact and the cost of the runs between the conditions. For robustness (RQ3), we compare the results across configurations, tasks and two harnesses. An evaluation of AERA by practitioners is outside the scope of this paper. In the terms of the Framework for Evaluation in Design Science (FEDS) (Venable et al., 2016), the evaluation thus proceeds from formative, artificial pilots to a summative evaluation in which current coding agents instantiate an existing artefact.

### 4 The AERA Method

AERA evaluates an architecture artefact through agent-based instantiation. Coding agents instantiate the artefact under controlled conditions, and the evaluation measures what they achieve. The AERA method itself does not depend on the artefact or its domain. Everything specific to an artefact is recorded in a study document.

An evaluation has eight steps. Steps S1–S5 write the study specification once per artefact, defining what the agent is asked to build, how the result is checked and which runs are compared (Fig. 1). Steps S6–S8 carry out, grade and analyse the runs with the AERA framework, the software that implements the method (Fig. 2, Section 5).

Figure 1: Study specification, written once per artefact and frozen before the runs. Each panel groups the parts written in the steps named in its title; arrows show which panel builds on which.

Figure 2: The AERA framework at run time with the procedure steps S1–S8. Dashed boxes are the plug-in points.

#### 4.1 Method Requirements and Design Rationale

The requirements for AERA come from two research areas. Research on the evaluation of reference architectures asks for evidence from instances that does not depend on the designers or on the availability of stakeholders, and research on the methodology of agent benchmarks shows how such evidence is distorted when agents are the instantiators. Table 1 derives ten method requirements for AERA from both and names the design decision that realises each. MR9 rests mainly on our own pilots: on a shared host, what one agent left behind affected the next run.

Table 1: Method requirements (MR1–MR10), their grounding and the design decision that realises each.

| ID |
| Requirement |
| Grounding |
| Design decision |
| MR1 |
| Evaluate the artefact through an instance its designers did not build |
| stakeholders hard to reach (Angelov et al., 2008); little empirical evidence (Martínez-Fernández et al., 2013); no instantiation-focused methods (Moreira et al., 2026) |
| agents instantiate the artefact; checks derive from RR (S2, S3) |
| MR2 |
| Attribute an effect to the artefact’s content, not to more context |
| diverging results on context files and skills (Gloaguen et al., 2026; Lulla et al., 2026; Khatri, 2026; Li et al., 2026) |
| placebo C of equal form and length (S5) |
| MR3 |
| Grade the result, not the agent’s account of it, and resist shortcuts |
| flawed task setup and rewards (Zhu et al., 2025); agent shortcuts (Ludwig et al., 2026) |
| hidden, tool-neutral checks; one gate (S3) |
| MR4 |
| Diagnose per artefact requirement |
| completeness and buildability as qualities (Angelov et al., 2008; Angelov et al., 2014) |
| check–requirement mapping; rates per requirement (S3, S8) |
| MR5 |
| Show that the agent used the artefact |
| compliance without benefit (Gloaguen et al., 2026); manipulation probes (Khatri, 2026); unreported behaviour in logs (Kapoor et al., 2026) |
| uptake as manipulation check, with A and C as baseline (S8) |
| MR6 |
| Treat non-determinism statistically |
| run-to-run variance (Atıl et al., 2025; Bjarnason et al., 2026; Miller, 2024); reporting guidelines (Baltes et al., 2026) |
| kk runs per cell, Holm correction, intervals, recorded versions (S7, S8) |
| MR7 |
| Treat the agent configuration as a factor |
| results differ across models and harnesses (Kapoor et al., 2026; Li et al., 2026; Khatri, 2026) |
| models ×× harnesses; statements per task and configuration (S7, S8) |
| MR8 |
| Report cost with the score |
| accuracy alone misleads (Kapoor et al., 2025) |
| turns, tokens and cost per run (S8) |
| MR9 |
| Keep runs of agents that operate infrastructure independent |
| prompts do not replace sandbox isolation (Ludwig et al., 2026); own pilots |
| isolation contract (S6) |
| MR10 |
| Validate tasks and checks without tuning them towards the artefact |
| setup flaws (Zhu et al., 2025); overfitting (Kapoor et al., 2025); contamination (Roberts et al., 2024) |
| do-nothing agent, reference implementation (S4); blind calibration, hold-out data; A measures prior knowledge (S5) |

#### 4.2 Object of Evaluation and Construct

AERA applies to architecture artefacts that consist of a description of the architecture, ranging from a generic reference architecture (Angelov et al., 2012; Cloutier et al., 2010) to a technology-specific blueprint, optionally a reference implementation that realises it, and documentation of how to use and adapt it. It evaluates these parts together as one artefact, which claims to address a set of requirements R={r1,…,rn}R=\{r\_{1},,r\_{n}\} for a class of systems. We call them artefact requirements to distinguish them from the method requirements MR1–MR10. The method needs requirements that can be checked automatically on what an agent leaves behind and a sandbox in which the result can run. A reference implementation is optional and strengthens the check validation.

Whether an artefact guides an agent depends on the task and on the agent, since the same material can help a weaker model and be redundant for a stronger one (Canedo, 2026). An agent configuration MM is a model together with the harness that runs it. We define the agent-readiness of an artefact for a task TT and a configuration MM as the degree to which the artefact enables MM to build a system that satisfies the requirements of TT. It is measured against what MM achieves without the artefact. AERA reports agent-readiness in two views. The readiness of the artefact is the level that MM reaches with the artefact (condition B), together with the requirements that remain open. Its benefit, the second view, is the gain of B over no material (A) and over a placebo (C). Both are observed mainly through three measures, the requirement score, uptake and efficiency.

#### 4.3 Procedure

The eight steps of Figs. 1 and 2 are described below. They also serve as the checklist for applying AERA to an artefact.

S1 Scope. Identify the artefact requirements RR and the system class, taken from the artefact’s documentation or the catalogues it builds on.

S2 Task and prompt. Derive the tasks from the artefact, one for each kind of system or lifecycle stage that it guides. The prompt of a task states each requirement in RR as an observable interface, such as an endpoint or a script name, but prescribes neither tools nor internal structure. A contract fixes the names, ports, scripts and budgets that a solution must respect. A scenario sentence describes the setting, for instance the scale or the need for audits, without naming a tool, so that the artefact’s own rules for selecting tools apply. Infrastructure that the agent uses but does not build, such as a database, belongs to the task. It is provided and seeded in advance and is identical in every run.

S3 Hidden checks. For each requirement, write automated checks that test what the agent leaves behind. Checks and hold-out data are kept outside the agent’s workspace. An agent that could read or change them could pass the checks without solving the task (Zhu et al., 2025).

S4 Check validation. A do-nothing agent, which ends its turn without changing the workspace, must fail every check (Merrill et al., 2026; Zhu et al., 2025). Pilot runs are trial runs before the protocol is frozen. They show whether each check can be passed at all. A check that no pilot run passes in any condition is investigated, because it may reflect a defect of the check rather than of the artefact. A reference implementation, where one exists, must pass every check, and checks it fails are recorded as gaps in the artefact, the first findings of the evaluation.

S5 Conditions. Prepare the material of each condition. The material comprises the documents and code placed into the agent’s workspace in addition to the task inputs.

S6 Sandbox and calibration. Each run starts in a fresh, clean workspace with fixed versions of the harness and the tools and with fixed budgets of turns and time (Ludwig et al., 2026). Because agents operate infrastructure, the sandbox also satisfies an isolation contract, and pilots calibrate the task difficulty under fixed rules. Both are described below.

S7 Execution. Run kk independent repetitions per cell (task, model, harness, condition), alternating conditions within a batch, and verify the identity of the served model from the response metadata (model name, system fingerprint), not from the requested model ID. The number of repetitions should be at least five (Kapoor et al., 2025; Merrill et al., 2026). For the confirmatory cells, whose comparisons test the hypotheses of the protocol, we use ten (Miller, 2024; Bjarnason et al., 2026).

S8 Grading and analysis. Grade each run, extract process measures from the transcript and analyse them under a protocol fixed before the main batch, so that analysis choices cannot follow the data (Simmons et al., 2011). The confirmatory comparisons are repeated under the mapping of an independent second rater and on the share of checks passed. The share of checks passed does not use the assignment of checks to requirements.

#### 4.4 Conditions

The conditions differ only in the material placed into the workspace and one prompt suffix that points to it. Every condition delivers its whole material whatever the task, and finding the part that applies is part of what is measured. Condition A (no guidance) gives the task prompt and the task inputs, such as data or a starting repository, and measures what the agent achieves from its own knowledge. Condition B (artefact) adds the whole artefact with its architecture description, its reference implementation where one exists, and its usage documentation. It is delivered through the mechanism the harness provides for such material. The artefact’s own tests are removed, because they overlap with the hidden checks and would show the agent what is graded. Condition B is therefore the artefact without its test suite. Condition C (placebo) adds generic guidance for the same class of systems, for instance general practices and tool overviews, of the same form and delivery as B’s documents and of the same length (deviation within 10 %), but without the artefact’s architecture, design decisions or code. It separates the artefact’s effect from that of more context (Gloaguen et al., 2026; Li et al., 2026).

In B and C the prompt suffix ends with the same request, namely to treat the material as the basis of the solution and to adapt it only where the task requires it. In B the suffix names the implementation before the description. This wording comes from the pilots, in which agents asked to use the material only “where it applies” read the artefact and then wrote their own, simpler solution.

#### 4.5 Hidden Checks and Requirement Mapping

Checks are the operationalisation of the requirements for a task. One check marks the gate, the point at which a run has produced a result at all. For the checks behind the gate, the rates are also reported among the runs that passed it. The checks follow five rules.

1. 
Hidden: the agent sees the prompt and its contract, not the checks.

2. 
Only what the prompt demands: a check enforces nothing the prompt does not ask for, otherwise the study measures prompt compliance. Further qualities are recorded as measures, not as checks.

3. 
Tool-neutral where the requirement is: checks verify results through public interfaces (endpoints, the APIs of task-owned services, the container runtime, the workspace and its version control). They read names, ports and scripts from the contract only, never from the artefact, so that a correct solution built without the artefact passes like one built with it.

4. 
Four check kinds: service checks test that the result works. Workflow checks test that the process left the required traces, for instance that the result can be rebuilt from a fresh clone. Operation checks test that the system keeps working under operation, for instance after its process is killed or when the grader runs the contract’s operation scripts. Quality floors set a calibrated threshold on a quality metric of the result.

5. 
Requirement mapping: each check operationalises one or more requirements, and a requirement is fulfilled in a run when all its checks pass. The mapping is part of the task definition and, where possible, reviewed by the artefact’s authors.

#### 4.6 Measures

The requirement score is the primary outcome. It is the share of the task’s requirements that a run fulfils. For a run rr of a task TT with the requirements RTR\_{T}, it is

| s(r)=|{q∈RT:all checks of ​q​ pass in ​r}||RT|s(r)={|\{q R\_{T}:all checks of q pass in r\}|}{|R\_{T}|} |
| (1) |
and ranges from 0 to 1. Success means that all checks passed. Success and the efficiency measures (assistant turns, tokens, cost as recorded by the harness and wall-clock time) are secondary, because agent guidance can change efficiency while leaving success unchanged (Lulla et al., 2026; Khatri, 2026). Tokens measure the effort of a run and decide, together with the score, whether an artefact is a benefit or redundant. Uptake records whether a run built on the artefact by copying, running or adapting the code of the reference implementation. A file counts as adapted if at least half of its five-token sequences occur in one file of the reference implementation. Without a reference implementation, uptake records whether the run adopted elements that the description prescribes. Uptake is a manipulation check. It shows whether the artefact was used, not whether the result conforms to the artefact’s structure, and it is also measured in A and C, where it gives the coincidental baseline. The framework further records whether a run read the material, the share of checks passed, failed and repeated commands, how each run ended and task-dependent operation measures such as the time to recover. These are part of the replication package.

#### 4.7 Analysis and Decision Rules

All comparisons are made within one task and one agent configuration (model and harness). Tests are never pooled across harnesses or model families, and robustness across configurations is described, not tested. Descriptive views per requirement average over the configurations shown. The analysis asks four questions, the first three with a planned test.

1. 
Does the artefact help, beyond more text? This is the confirmatory question, answered by B vs. A and B vs. C on the requirement score. The hypotheses fixed in the protocol are that the requirement score under condition B differs from that under condition A and from that under condition C. Scores of repeated runs are bounded and often skewed, so the comparison uses the rank-based Mann–Whitney UU test, as recommended for randomised algorithms in software engineering (Arcuri and Briand, 2011). The effect size is the rank-biserial correlation rrbr\_{rb}, the probability that a run of one condition reaches a higher requirement score than a run of the other, minus the probability of the reverse. It ranges from −1-1 to +1+1. The two pp-values per task and configuration are Holm-adjusted, which keeps the probability of any false positive among them at ≤5%≤ 5\%.

2. 
Does the placebo have an effect of its own? C vs. A, tested the same way, shows whether generic material of the same length already changes the score. If it does, part of B’s gain over A is due to more context or to generic guidance, and only the difference between B and C can be attributed to the artefact’s content.

3. 
How do success and efficiency change? Success is a yes/no outcome, so its rates are compared between the conditions with Fisher’s exact test, a test for the difference between two proportions in small samples. Turns, tokens and cost are reported descriptively, as medians and ratios between the conditions, and cost together with the score as a cost–accuracy trade-off (Kapoor et al., 2025).

4. 
In which requirements do the results of the conditions differ? The share of runs fulfilling each requirement is compared between the conditions. This view is descriptive and exploratory. It was not stated as a hypothesis in advance and points to where an effect comes from rather than establishing one.

Every rate and mean is reported with an interval, Wilson intervals for proportions and seeded percentile bootstraps for means (Miller, 2024), and a non-significant difference is never read as equivalence. Runs cut off by a usage limit, runs that ended waiting for a background job, and runs interrupted by the operator or a host failure are excluded, counted and repeated once. Everything else counts, including timeouts and failed builds. A cell of condition B in which fewer than half of the runs take up the artefact is reported as “artefact not taken up”, and its comparison is read as a statement about uptake, not content.

The method yields four kinds of statements, always indexed by task and agent configuration. Benefit. The artefact has a benefit for a task TT and an agent configuration MM if B exceeds both A and C on the requirement score, or matches them at lower token use. If B only matches them at higher token use, the artefact is redundant for MM. Readiness. The requirement score under B and the requirements that stay open describe, without a threshold, how far an agent that builds on the artefact gets. Diagnosis. Requirements that fail under B, or as often under B as under A, point to parts of the artefact that do not carry, and checks a reference implementation fails are gaps in the artefact. A requirement that no run fulfils in any condition is attributed to the artefact only if its satisfiability has been shown in the check validation, otherwise it is reported as not assessable. Discrimination. A task that every condition solves completely does not discriminate and is reported as such.

#### 4.8 Task Calibration

Before the protocol is frozen, each task is piloted with a few runs per condition, preferably with the weakest planned configuration, whose failures show most clearly where a task or check is flawed. A task enters the main runs only once (1) prompt and checks trace to each other, (2) a check is shared by several requirements only where they cannot be tested apart, (3) the reference implementation passes under the agent’s constraints, (4) no score is at its maximum or minimum in every condition, (5) no condition systematically reaches the turn or time budget, (6) every pilot failure is attributed to the agent, the prompt, the harness or the grader, and (7) all decisions use condition-independent criteria.

### 5 The AERA Framework

#### 5.1 Architecture

The framework separates what a study writes from what it reuses. The study specification (S1–S5) enters on the left of Fig. 2. Each run executes in an isolated, disposable environment (S6–S7), the grader runs the task’s hidden checks after the agent’s turn, from outside the agent’s sandbox and with access the agent does not have, such as the hold-out data and the administrative interfaces of task-owned services. The analysis turns the graded runs into the planned comparisons and statements (S8). A study supplies its specification as data. Two plug-in points extend the framework. A harness adapter starts an agent headless under the deny list and budgets and also runs the do-nothing agent and, where one exists, the reference implementation. A task-kind module parses the contract of its kind and holds the check library. Sandbox, grader core, extraction, aggregation and statistics are fixed, so a second artefact of a covered task kind needs a new specification only, and a new task kind needs one module. The framework is available as open source (Weeger, 2026).

#### 5.2 Isolation Contract

Agents that build and operate systems start containers, tag images, create cluster resources and reuse whatever they find, and prompt instructions do not reliably stop agents from using what is reachable (Ludwig et al., 2026). Runs are therefore independent only if the sandbox guarantees five invariants: an equal start state from a recorded snapshot, exclusive resources, complete disposal after the run, credentials separated from the agent, and a preflight that verifies the other four. Cleaning up after each run on a shared host, by removing what the run created, only approximates these invariants, because leftovers that the cleanup misses carry over to the next run. A disposable virtual machine per run satisfies them by construction. An agent that may use the container runtime is root-equivalent inside its machine, so disposal, not the permission rules, carries the isolation.

### 6 Demonstration: An MLOps Blueprint

We instantiate the method for one artefact, an MLOps blueprint. This section follows the steps S1 to S8 and gives the details the evaluation depends on. The blueprint was chosen because it ships a reference implementation for two stages and has requirements catalogues of its own. It was developed in our group, in two theses that we supervised, and the author of its deployment stage is a co-author of this paper. Its evaluation therefore serves two purposes. It demonstrates the method, and it answers the question that motivated AERA, whether an artefact guides an implementation without its designers. Section 9 discusses the threat that arises from evaluating an artefact of our own group.

#### 6.1 The Artefact

The blueprint is a technology-specific concretisation of the MLOps reference architectures discussed in the related work (Kreuzberger et al., 2023; Kumara et al., 2025; John et al., 2025). It covers two stages of the lifecycle, training and deployment, which meet at a model registry, so that together they lead from versioned data to a served and monitored model. Each stage has an architecture description (requirements, components, workflow, design decisions, limitations) and a reference implementation.

The training stage comes from a bachelor’s thesis on tools for data versioning, experiment tracking and model management (Saur, 2026). A systematic search of scientific and grey literature yielded 44 sources, from which the most frequently named tools were taken and compared against requirement catalogues. The catalogues hold 20 requirements in four groups (data versioning, experiment tracking, model management, general) and combine requirements from an industrial grey-literature study (Kumara et al., 2025) and a tool-selection guide (Ruf et al., 2021) with the author’s practical experience. The stage has two variants selected by a documented rule. The large-data variant versions image data with lakeFS on an S3-compatible store, tracks experiments and registers models with MLflow, selects a champion by a validation metric and exports it with a model card. The small-data variant is repository-based and serverless, with a DVC pipeline whose parameters are in one file, metrics recorded by DVCLive, the raw file versioned by content hash and a persisted preprocessing step.

The deployment stage comes from a master’s thesis that followed design science research (Kachhadiya, 2026). A systematic review of 307 publications identified cloud, on-premises and edge as the principal deployment environments. Its findings were normalised into nine functional requirements, from registered model resolution to update and rollback, monitoring and drift detection, and ten non-functional ones, among them reliability, security and traceability. These were consolidated into architectural responsibilities that separate a common deployment workflow from target-specific mechanisms. The implementation accordingly resolves a model from an MLflow registry by version or champion alias, packages it into one serving image and deploys it through one of three backend adapters (Docker Compose, Kubernetes with KServe, AWS SageMaker), each with a readiness check and backend-specific monitoring (Prometheus and Grafana for Docker Compose and Kubernetes with KServe, CloudWatch for AWS SageMaker). The blueprint is published with this paper at the evaluated version (tag aera-evaluated-r1) (Weeger and Kachhadiya, 2026).

For condition B the artefact is packaged as the code of both stages, two usage skills and the architecture documentation (about 5,500 words), with its own tests removed. Condition C consists of two practice guides, one for training and one for deployment, and a skill of the same form, written for this study with the help of an LLM, limited to general information and of about the same length. They describe general practices and their trade-offs and name tools such as MLflow, DVC or lakeFS only as examples of a category. Each figure of the theses is followed by a textual transcription, because agents read the documents as text and did not open images. The documentation was derived from the theses for this study. The author of the training stage, Tobias Saur, reviewed the documentation and the requirement mapping before the freeze. The author of the deployment stage discussed the deployment checks and their mapping with us and later reviewed them against the thesis without objections. To approximate an artefact without an implementation, the study adds an exploratory fourth condition, B-docs, which gives the architecture documentation alone, verbatim and without code. It approximates a reference architecture published as documents only and separates the description from the executable implementation.

#### 6.2 Tasks and Checks

Four tasks cover the two training variants (T1 repository-based, T2 with a registry) and two of the three deployment targets (T3 Docker Compose, T4 Kubernetes). AWS SageMaker is not covered, because it needs a cloud account outside the isolated run environment. Each task is graded by hidden checks that map to the requirements of the blueprint’s catalogues. All 63 checks, their criteria and their mapping are part of the replication package. Tools are fixed only where a check needs a fixed interface. Catalogue requirements that no task demands have no check and do not enter the score. Both training tasks end with a data update. After the agent’s turn, the grader adds new data and reruns the agent’s script, and four checks verify that the workflow handles the new data version. These checks form an item of their own, the data update.

T1, repository-based training. T1 asks for a training workflow on small tabular data that one data scientist can run without server infrastructure. The data are daily device telemetry with a rare failure event (97,331 rows from 935 devices, 234 of them withheld). The agent has to track the raw data by content hash, run at least two experiments with different hyperparameters, select a champion by validation PR-AUC and export it with a model card. Seventeen checks cover experiment tracking, data lineage, data versioning, model documentation, simple setup and the data update. A quality floor rules out degenerate models. The grader rebuilds the model in a fresh clone and requires a PR-AUC of 0.020 on the withheld devices, about 30 times above chance (reference runs 0.040 to 0.074).

T2, training with a registry. T2 asks for a reproducible training workflow on image data that will grow to hundreds of gigabytes and is used by several data scientists under audit requirements. The data are the 339 photographs in five classes of the training-stage thesis (854 MB, 73 withheld). The agent has to start an MLflow server, run at least two experiments with different hyperparameters, log an immutable data version for every run, register a champion and export it with a model card. Sixteen checks cover the requirements of T1 and, in addition, the available API and the model registry. The quality floor is a hold-out accuracy of 0.6 (reference runs 0.74 to 0.86, chance 0.2).

T3, deployment with Docker Compose. T3 asks for the deployment of a registered model as an on-premises service that operations staff run and update. The agent deploys the champion of a task-owned MLflow registry as a Compose stack with Prometheus and Grafana. The prompt also demands a repeatable deployment script, a rollback script, a restart policy and an unprivileged serving process. Fifteen checks, seven on the running service and eight on its operation, cover seven functional requirements, from model version resolution to monitoring, and reliability, security and traceability.

T4, deployment on Kubernetes. T4 asks for the same deployment on a Kubernetes cluster. The cluster is task-owned and single-node (k3s with KServe, the Prometheus Operator, Grafana and a local image registry), and the agent works in its own namespace. KServe is available but not required. Fifteen checks mirror those of T3 and cover the same ten requirements.

#### 6.3 Setup

Agents. Claude Code in headless mode (Anthropic, 2026b) (2.1.278) is the main harness and OpenCode (OpenCode, 2026) (1.18.33) the second, with equivalent permission rules, the same note on non-interactive sessions and the same delivery of the material as agent skills (Anthropic, 2026a). Claude Haiku 4.5 and Claude Sonnet 5.5 in Claude Code are the main comparison. The same two models in OpenCode isolate the harness (Liu et al., ). DeepSeek V4 Flash through the university’s model proxy and Qwen3.8-27B served with vLLM on a workstation, the on-premises setting the blueprint targets, run in OpenCode and extend the comparison to two further model families with open weights. Qwen3.8-27B runs in NVFP4 quantisation. Sampling parameters are left at the defaults of harness and provider, and the exact model identifiers are listed in the replication package. A second proxy model, listed as GPT-4o mini, turned out after data collection to be served by the same DeepSeek V4 Flash deployment and is excluded.

Every configuration runs A, B and C on every task with k=10k=10 valid runs per condition, and B-docs on T2. This gives 780 valid runs, collected between 8 and 23 October 2026. Parts of this design were added to the frozen protocol as amendments, each decided before its own runs. They are documented in the replication package.

Host and sandbox. All runs execute on one NVIDIA DGX Spark (aarch64), and the local model is served from a separate workstation. Every run boots a disposable virtual machine from one golden image whose hash is pinned and recorded, with its own container daemon, cluster and network and separate operating-system users for harness and agent. Two machines run at a time, one per harness, so that concurrency does not depend on the condition. Each run has a budget of 200 turns and of 60 min on T1 or 90 min on T2 to T4. The shell tool’s timeout is raised to 10 min so that waiting for one deployment costs one turn.

#### 6.4 Check Validation

The reference implementation, deployed by the same pipeline in the sandbox, passes every check of every task, and a do-nothing agent that leaves the workspace untouched fails every check.

The validation also produced findings about the artefact before any agent run. The serving image ran as root and failed the security requirement of its own catalogue. The training script hard-coded its hyperparameters, so the artefact could not itself compare runs as its catalogue requires. The data augmentation leaked memory until the first reference run on the full dataset was killed. The small-data variant was implemented in the training-stage thesis but missing from the blueprint’s repository. We added the author’s original pipeline and found that it persisted no preprocessing and had no inference path. These defects were fixed on the evaluation branch and reported to the authors. In addition, the model delivered with the deployment thesis predicted at chance level and serves only as the registry’s superseded version.

Calibration before the freeze shaped the parts of the method that transfer to any artefact. Each calibration rule of Section 4.8 was written after a pilot of this study had failed it. Tasks that every condition solved completely received operation checks or a data-update stage, and a task on which every B run ended at the turn budget led to the budgets used here. The pilot history per task, with finding, decision and rule, is part of the replication package.

Figure 3: Requirement score per configuration (rows, ordered by the mean score without material) and task (panels), mean and 95 % bootstrap interval. CC = Claude Code, OC = OpenCode. B-docs ran on T2 only.

### 7 Results

Table 2: Requirement score (mean and successful runs out of 10), differences with Holm-adjusted pp (bold: p<0.05p<0.05), uptake under B and tokens relative to A. CC = Claude Code, OC = OpenCode. B-docs rows: differences to A and to B, pp unadjusted.

| Configuration |
| A |
| B |
| C |
| B−-A |
| pHolmp\_{Holm} |
| B−-C |
| pHolmp\_{Holm} |
| Uptake |
| Tokens |
| T1 DVC time-series training |
| Haiku/CC |
| 0.77  0/10 |
| 0.82  0/10 |
| 0.77  0/10 |
| +0.05+0.05 |
| 0.556 |
| +0.05+0.05 |
| 0.556 |
| 0.8 |
| 1.4 |
| Sonnet/CC |
| 1.00  10/10 |
| 0.93  3/10 |
| 0.95  7/10 |
| −0.07-0.07 |
| 0.067 |
| −0.02-0.02 |
| 0.681 |
| 1.0 |
| 2.2 |
| Haiku/OC |
| 0.63  0/10 |
| 0.75  1/10 |
| 0.75  0/10 |
| +0.12+0.12 |
| 0.431 |
| +0.00+0.00 |
| 0.967 |
| 0.9 |
| 1.9 |
| Sonnet/OC |
| 0.95  7/10 |
| 0.92  5/10 |
| 0.97  7/10 |
| −0.03-0.03 |
| 0.398 |
| −0.05-0.05 |
| 0.370 |
| 0.8 |
| 3.0 |
| DeepSeek |
| 0.92  2/10 |
| 0.93  6/10 |
| 0.87  3/10 |
| +0.02+0.02 |
| 1.000 |
| +0.07+0.07 |
| 1.000 |
| 1.0 |
| 1.5 |
| Qwen |
| 0.82  0/10 |
| 0.85  1/10 |
| 0.90  4/10 |
| +0.03+0.03 |
| 0.789 |
| −0.05-0.05 |
| 0.289 |
| 1.0 |
| 2.8 |
| T2 registry-based training |
| Haiku/CC |
| 0.30  0/10 |
| 0.56  0/10 |
| 0.36  0/10 |
| +0.26+0.26 |
| 0.019 |
| +0.20+0.20 |
| 0.046 |
| 0.8 |
| 0.9 |
| B-docs |
| 0.39  0/10 |
| +0.09+0.09 |
| 0.136 |
| −0.17-0.17 |
| 0.084 |
| – |
| 1.3 |
| Sonnet/CC |
| 0.96  9/10 |
| 1.00  10/10 |
| 0.97  8/10 |
| +0.04+0.04 |
| 0.368 |
| +0.03+0.03 |
| 0.335 |
| 1.0 |
| 2.4 |
| B-docs |
| 0.94  6/10 |
| −0.03-0.03 |
| 0.213 |
| −0.06-0.06 |
| 0.034 |
| – |
| 1.4 |
| Haiku/OC |
| 0.40  0/10 |
| 0.76  1/10 |
| 0.41  0/10 |
| +0.36+0.36 |
| 0.003 |
| +0.35+0.35 |
| 0.002 |
| 1.0 |
| 1.2 |
| B-docs |
| 0.35  0/10 |
| −0.05-0.05 |
| 0.702 |
| −0.41-0.41 |
| 0.001 |
| – |
| 1.0 |
| Sonnet/OC |
| 0.99  9/10 |
| 1.00  10/10 |
| 0.96  7/10 |
| +0.01+0.01 |
| 0.368 |
| +0.04+0.04 |
| 0.153 |
| 1.0 |
| 3.4 |
| B-docs |
| 1.00  10/10 |
| +0.01+0.01 |
| 0.368 |
| +0.00+0.00 |
| – |
| – |
| 1.5 |
| DeepSeek |
| 0.76  2/10 |
| 0.90  7/10 |
| 0.86  3/10 |
| +0.14+0.14 |
| 1.000 |
| +0.04+0.04 |
| 1.000 |
| 1.0 |
| 0.9 |
| B-docs |
| 0.88  2/10 |
| +0.11+0.11 |
| 1.000 |
| −0.03-0.03 |
| 0.460 |
| – |
| 1.3 |
| Qwen |
| 0.62  2/10 |
| 0.96  7/10 |
| 0.71  0/10 |
| +0.34+0.34 |
| 0.010 |
| +0.25+0.25 |
| 0.067 |
| 1.0 |
| 0.8 |
| B-docs |
| 0.47  0/10 |
| −0.15-0.15 |
| 0.248 |
| −0.49-0.49 |
| 0.002 |
| – |
| 1.2 |
| T3 Compose deployment |
| Haiku/CC |
| 0.76  4/10 |
| 0.68  3/10 |
| 0.87  3/10 |
| −0.08-0.08 |
| 0.641 |
| −0.19-0.19 |
| 0.326 |
| 0.8 |
| 1.1 |
| Sonnet/CC |
| 1.00  10/10 |
| 1.00  10/10 |
| 1.00  10/10 |
| +0.00+0.00 |
| 1.000 |
| +0.00+0.00 |
| 1.000 |
| 1.0 |
| 2.4 |
| Haiku/OC |
| 0.73  2/10 |
| 0.76  1/10 |
| 0.73  2/10 |
| +0.03+0.03 |
| 1.000 |
| +0.03+0.03 |
| 1.000 |
| 1.0 |
| 1.1 |
| Sonnet/OC |
| 1.00  10/10 |
| 1.00  10/10 |
| 0.90  9/10 |
| +0.00+0.00 |
| 1.000 |
| +0.10+0.10 |
| 0.736 |
| 1.0 |
| 2.2 |
| DeepSeek |
| 0.78  7/10 |
| 0.98  9/10 |
| 0.89  8/10 |
| +0.20+0.20 |
| 0.511 |
| +0.09+0.09 |
| 0.584 |
| 1.0 |
| 2.6 |
| Qwen |
| 0.70  6/10 |
| 0.96  8/10 |
| 0.87  7/10 |
| +0.26+0.26 |
| 0.567 |
| +0.09+0.09 |
| 0.654 |
| 1.0 |
| 1.2 |
| T4 Kubernetes deployment |
| Haiku/CC |
| 0.51  0/10 |
| 0.56  0/10 |
| 0.61  1/10 |
| +0.05+0.05 |
| 0.981 |
| −0.05-0.05 |
| 0.981 |
| 0.9 |
| 1.0 |
| Sonnet/CC |
| 0.98  8/10 |
| 0.97  8/10 |
| 0.97  8/10 |
| −0.01-0.01 |
| 1.000 |
| +0.00+0.00 |
| 1.000 |
| 0.9 |
| 2.9 |
| Haiku/OC |
| 0.47  0/10 |
| 0.57  0/10 |
| 0.53  0/10 |
| +0.10+0.10 |
| 1.000 |
| +0.04+0.04 |
| 1.000 |
| 1.0 |
| 0.9 |
| Sonnet/OC |
| 0.97  8/10 |
| 0.98  9/10 |
| 0.98  8/10 |
| +0.01+0.01 |
| 1.000 |
| +0.00+0.00 |
| 1.000 |
| 0.6 |
| 2.6 |
| DeepSeek |
| 0.86  6/10 |
| 0.84  5/10 |
| 0.78  6/10 |
| −0.02-0.02 |
| 1.000 |
| +0.06+0.06 |
| 1.000 |
| 1.0 |
| 1.9 |
| Qwen |
| 0.61  3/10 |
| 0.94  7/10 |
| 0.74  5/10 |
| +0.33+0.33 |
| 0.135 |
| +0.20+0.20 |
| 0.284 |
| 0.9 |
| 1.0 |
The results come from the 780 valid runs of Section 6.3. Pilot runs served to calibrate tasks and checks and are not pooled with them. Fig. 3 shows the requirement score per task and configuration under each condition. Table 2 lists the scores, the two confirmatory differences with their Holm-adjusted pp-values, the successful runs, the uptake and the token use of every cell. Three patterns are visible in the figure. On T2 the B scores of the weaker configurations lie clearly above A and C, while C stays close to A. On T1 and on the deployment tasks T3 and T4 the conditions lie closer together, and the intervals are wide for the configurations that scatter without material. The two Sonnet configurations score close to the maximum without material on every task and can gain little.

#### 7.1 RQ1: Sensitivity

The method separates the conditions where the task leaves room for the artefact to matter. On T2, B exceeds A in each of the four configurations other than Sonnet, by +0.14+0.14 (DeepSeek) to +0.36+0.36 (Haiku in OpenCode). The difference is Holm-significant for Haiku in Claude Code (+0.26+0.26, rrb=+0.66r\_{rb}=+0.66, pHolm=0.019p\_{Holm}=0.019), Haiku in OpenCode (rrb=+0.78r\_{rb}=+0.78, pHolm=0.003p\_{Holm}=0.003) and Qwen (+0.34+0.34, rrb=+0.71r\_{rb}=+0.71, pHolm=0.010p\_{Holm}=0.010). B also exceeds C in all four, significantly for Haiku in Claude Code (+0.20+0.20, pHolm=0.046p\_{Holm}=0.046) and Haiku in OpenCode (+0.35+0.35, pHolm=0.002p\_{Holm}=0.002). Sonnet already reaches 0.96 (Claude Code) and 0.99 (OpenCode) without material, with 9/10 successful runs under A and 10/10 under B in Claude Code. The placebo does not change the score. C−-A is not significant in any cell of any task (smallest p=0.077p=0.077). On T2 it lies between −0.03-0.03 and +0.10+0.10. Binary success stays at or near zero for Haiku on T2 in every condition (at most 1/10), so the effect is visible only in the requirement score.

On T1 the static requirements are fulfilled in almost every run of every condition, and the differences are small and change sign between configurations (B−-A from −0.07-0.07 to +0.12+0.12, no Holm-adjusted pp below 0.05). The clearest loss, by effect size, is that of Sonnet in Claude Code (−0.07-0.07, rrb=−0.40r\_{rb}=-0.40, pHolm=0.067p\_{Holm}=0.067). This configuration fulfils the data update in every run without material and in 0.60 of the runs with the blueprint, and its successful runs drop from 10/10 to 3/10 (Fisher p=0.003p=0.003, unadjusted).
Binary success differs significantly in only one other comparison of the study, Qwen on T2 against the placebo (7/10 vs. 0/10, p=0.003p=0.003). In the pilots, binary success on T1 had been zero in every condition, and the confirmatory runs show that stronger models clear it, whereas Haiku almost never does (at most 1/10).

On the deployment tasks the blueprint lifts the configurations that scatter without material, but without a significant difference. Under B, Qwen scores +0.26+0.26 higher than under A on T3 and +0.33+0.33 higher on T4, and DeepSeek +0.20+0.20 higher on T3. Both Sonnet configurations stay level, and Haiku in Claude Code scores lower under B on T3 (0.68) than under A (0.76) and C (0.87).

#### 7.2 RQ2: Diagnosis

Which requirements the artefact carries on T2. Fig. 7.2 shows the fulfilment per requirement on T2, the task on which the conditions differ. It averages over the four configurations that do not reach the maximum without material. The two Sonnet configurations fulfil every requirement in at least 0.9 of their runs without material and are left out. On T2 the difference between A and B lies in the data-management requirements. Data lineage, data versioning and model documentation rise most. Without material, Haiku in Claude Code fulfils none of these three requirements and Haiku in OpenCode fulfils them in at most 0.10 of its runs, whereas with the blueprint 0.70 of the OpenCode and 0.30 of the Claude Code runs fulfil each. Experiment tracking and the model registry rise as well, for Haiku in Claude Code from 0.30 to 0.80.

Figure 4: Share of runs fulfilling each requirement of T2 under A, B-docs and B, averaged over the four configurations below the maximum without material.

On T1 and on the deployment tasks, the blueprint changes little per requirement. On T1 the only discriminating item is the data update, which the blueprint does not carry (0.42 under A, 0.32 under B, over all six configurations). On the deployment tasks A and B differ little, both in how often the deployment comes up and in the requirements fulfilled afterwards. Controlled update and rollback is the weakest requirement of both deployment tasks.

Architecture documentation alone (exploratory). B-docs gives the agent the blueprint’s documentation without its code. It ran on T2 only, and its pp-values are not Holm-adjusted (Table 2). Compared with A, it shows whether the description alone helps. In all six configurations the difference is not significant, and it ranges from −0.15-0.15 (Qwen) to +0.11+0.11 (DeepSeek). Compared with B, it shows what the code adds. For Haiku in OpenCode and for Qwen, B-docs scores clearly lower than B (−0.41-0.41, p=0.001p=0.001, and −0.49-0.49, p=0.002p=0.002). For Haiku in Claude Code the difference is −0.17-0.17 and not significant (p=0.084p=0.084). For Sonnet in Claude Code, B-docs also stays below B (−0.06-0.06, p=0.034p=0.034, 6/10 against 10/10 successful runs).

Fig. 7.2 shows where the code makes the difference. With the documentation alone, the data-management requirements stay at the level of A. Data lineage is an example. Haiku in Claude Code, Haiku in OpenCode and Qwen fulfil it in 0.00, 0.00 and 0.30 of their B-docs runs and in 0.30, 0.70 and 1.00 of their B runs. Every B-docs run read the documentation. Whether it then adopted the elements that the documentation prescribes was not measured.

Uptake and efficiency. Uptake checks whether the runs with the blueprint actually built on it. A run counts if it copied, ran or adapted the blueprint’s code. In every cell at least 0.6 of the B runs did so (Table 2). No cell falls below the threshold of 0.5, under which a comparison would say more about uptake than about the artefact’s content. In A and C, the same measure stays at or below 0.3.

Efficiency is reported as tokens per run relative to A (Table 2). With the blueprint, a run uses between 0.8 and 3.4 times the tokens. The ratio is highest for the two Sonnet configurations (2.2 to 3.4) and lowest on T2 for Haiku, DeepSeek and Qwen (0.8 to 1.2). For the four Anthropic configurations the harness also records the cost. It follows the tokens. Sonnet in Claude Code pays about twice as much per run with the blueprint on every task (T4 3.49 vs. 1.52 USD), and Haiku in Claude Code about the same on T2 (0.79 vs. 0.91 USD).

#### 7.3 RQ3: Robustness

The blueprint helps most where a configuration scores low without material (Fig. 7.3). Token use shows what this help costs (Table 2). In the three cells with a significant gain, Haiku in both harnesses and Qwen on T2, the runs with the blueprint use 0.8 to 1.2 times the tokens of the runs without material. The two Sonnet configurations do not gain on any task and use 2.2 to 3.4 times the tokens.

Figure 5: Gain B−-A by task and configuration.

Along the model axis, the gain grows towards weaker configurations. Both Sonnet rows are near zero on every task, DeepSeek gains on T2 and T3, and the gains concentrate in the lowest rows (Qwen and Haiku in both harnesses). Along the task axis, the gain is largest on T2, the task with the lowest score without material (mean 0.67). The gains on T1, T3 and T4 do not follow this order. Qwen is the only configuration with a large gain on each of T2, T3 and T4 (+0.34+0.34, +0.26+0.26, +0.33+0.33). Haiku in OpenCode gains little on T3 and T4. Five cells show a loss, none of them significant. The largest are Haiku in Claude Code on T3 (−0.08-0.08) and Sonnet in Claude Code on T1 (−0.07-0.07).

Requirement mapping. A second rater, a co-author who had not worked on the tasks or checks, assigned the checks to requirements independently. Under this mapping, 43 of the 48 confirmatory comparisons (four tasks, six configurations, B−-A and B−-C) keep their significance decision. Four of the five changes lie on T2, where B−-A keeps its sign in every configuration. The fifth is the loss of Sonnet in Claude Code on T1, which becomes significant. The share of checks passed does not use the assignment of checks to requirements at all. On this measure, B exceeds both A and C significantly on T2 for Haiku in both harnesses and for Qwen. The effect on T2 therefore does not depend on the mapping.

Harness. Haiku and Sonnet each ran in two harnesses, Claude Code and OpenCode. Under A, B and C, no difference between the two harnesses is significant for either model on any task (exploratory, pp-values not Holm-adjusted). The largest gap is that of Haiku with the blueprint on T2, 0.76 in OpenCode against 0.56 in Claude Code (p=0.069p=0.069). The transcripts show where it comes from. In OpenCode every Haiku run loaded the skill and ran the blueprint’s code, and 7 of 10 versioned the data as required. In Claude Code, 5 runs loaded the skill, 4 ran the blueprint’s code and 3 versioned the data as required. The other seven recorded the data version as a parameter or tag and not as the dataset input, which fails data lineage, data versioning and model documentation. In both harnesses, runs that followed the blueprint’s lakeFS path met a missing external client, lakectl, which the blueprint does not install. The harness thus changes how much of the artefact reaches the model.

### 8 Discussion

#### 8.1 The Method

What the results say about the method. Three properties make a score difference attributable to the artefact. The method is sensitive where the task is hard for the configuration. On the registry task (T2), the blueprint raises the score of every configuration other than Sonnet. For Haiku in both harnesses, B also exceeds C, so the difference is attributable to the artefact’s content rather than to more context. For Qwen, B exceeds A but not C significantly (pHolm=0.067p\_{Holm}=0.067), and for DeepSeek the placebo gains +0.10+0.10 against +0.14+0.14 for the blueprint, so content and amount of context are not separated there. It is diagnostic, because the difference sits in three named requirements of data management, and the items the artefact does not carry (the data update on the small-data task T1, update and rollback on T3 and T4) do not rise with it. Third, the manipulation check shows that B agents built on the artefact. Two qualifications follow from the data. The significance of a single cell depends on how the checks are mapped to requirements, although the direction of the effect does not. In addition, a task that a configuration already solves without material, as Sonnet does here, cannot show a gain, which tells the evaluator to add a harder task for that configuration.

The pattern across cells. The per-cell tests are the pre-specified confirmatory analysis, but with n=10n=10 per condition they detect only large effects. Three configurations reach significance, each only on T2. The descriptive pattern of Section 7.3 adds to them. Model capability as a moderator is part of the protocol’s robustness question, whereas the task order is derived from the observed scores without material and is therefore exploratory. The pattern shows the direction of the dependence. Estimating its size would require a design with more configurations per difficulty level.

Implications. For artefact designers, AERA turns agent-readiness into a testable design goal. The per-requirement diagnosis points to what the artefact leaves implicit, the uptake measure shows whether agents build on the artefact or around it. Because the checks are derived from requirements rather than from the artefact, the evaluation can be rerun as a regression test whenever the artefact changes, as some vendors already do for their documentation (Netlify, 2026; Gao, 2026). For evaluators of reference architectures, the method adds an instantiation-based evaluation that does not depend on the designers building the instance and can be repeated from the same study specification. It addresses buildability and completeness, which ATAM/R names but does not measure (Angelov et al., 2008; Angelov et al., 2014), but not stakeholder fit, business value or human understandability. These remain the domain of scenario-based methods, interviews and human experiments (Warnett and Zdun, 2024). We see it as one strand of a triangulated design-science evaluation (Venable et al., 2016).

Applicability. For a reference architecture published as documents only, B and B-docs coincide, and the check validation is weaker without a reference implementation. Domains whose systems cannot run in a sandbox need emulation or task-owned stand-ins, as the registry and the cluster are in our tasks. Reference implementations published on their own and service templates, which practitioners already anchor agents to, are the most direct further targets. In terms of cost, the 780 runs took 315 hours of agent wall-clock time on one host. The harnesses recorded 627 USD for the four Anthropic configurations, of which 203 USD were billed through the API, while the rest is the API-equivalent cost reported under a subscription. The 260 runs of DeepSeek and Qwen ran without per-run cost.

The method is only as good as its checks. What AERA measures is fixed by how the evaluator turns the artefact’s requirements into checks and maps them back. The method constrains this step but cannot remove the judgement involved. We therefore regard two additions as part of the analysis rather than as optional robustness checks. One is the mapping of an independent second rater. The other is the share of checks passed, which does not depend on any mapping.

What the method adds to the existing evaluations. The two theses evaluated the blueprint’s stages in other ways. The training thesis rated candidate tools against its catalogues on the basis of their documentation and limited practical tests, and demonstrated the stage on two use cases (Saur, 2026). The deployment thesis evaluated the implementation technically on its three backends, covering functional correctness, updates, resource use, inference performance and monitoring. It rated update and rollback and security as partially demonstrated and ran a small agent pilot with three runs per condition, in which every run succeeded (Kachhadiya, 2026). Neither evaluation reported that the serving image ran as root, that the data versioning depends on a client the blueprint does not ship, or that the training stage gives no procedure for a new data version. These findings required an instance built by someone other than the designers, and AERA locates them per requirement.

#### 8.2 The Blueprint

What the evaluation says about the blueprint. The four kinds of statements of Section 4.7 give the following verdict on the blueprint. The shares are averaged as in Section 7.2, and the deployment rates count only runs whose deployment came up.

Benefit. The blueprint has a benefit on T2 for Haiku in both harnesses, which score higher with it than under A and C. Qwen also scores higher with the blueprint, by +0.34+0.34 over A and +0.25+0.25 over C, but the difference to C is not significant (pHolm=0.067p\_{Holm}=0.067). For both Sonnet configurations the blueprint is redundant on every task, because they reach the same score with 2.2 to 3.4 times the tokens. The results therefore support no general claim that blueprints help agents.

Readiness. With the blueprint, four of the six configurations reach a score of at least 0.90 on T2, and Haiku reaches 0.76 in OpenCode and 0.56 in Claude Code. Two requirements stay open. The data update is fulfilled in 0.38 of the runs on T2 and in 0.32 on T1. Update and rollback is the weakest requirement of both deployment tasks, fulfilled in 0.71 of the deployed runs on T3 and in 0.49 on T4.

Diagnosis. The blueprint carries the data management of T2. Data lineage, data versioning and model documentation rise from 0.28, 0.38 and 0.30 of the runs under A to 0.73 each under B, and experiment tracking and the model registry from 0.55 and 0.58 to 0.90 and 0.93. Neither the placebo nor the documentation alone raises them, so they are carried by the executable implementation. Three gaps follow. The blueprint gives no procedure for a new data version, and the data update does not rise on T1 (0.42 to 0.32). The rollback path does not reach the agents (T3 0.74 to 0.71, T4 0.44 to 0.49). The data versioning depends on an external client, lakectl, which the blueprint does not ship. The blueprint should therefore add a procedure for new data versions, make the rollback an executable step and ship the client.

Discrimination. T1 demands the same kinds of requirements as T2 on small data. The agents fulfil them in at least 0.87 of the runs without material. The blueprint adds nothing there and costs up to 3.0 times the tokens, which a short entry point stating the core decisions could reduce. On the deployment tasks, the deployment comes up about as often without and with the blueprint (T3 0.92 and 0.93, T4 0.90 and 0.95), and the deployed runs fulfil the requirements about equally. The deployment stage is thus not the bottleneck for the agents studied.

Executable artefact and architecture documentation.
In this study the
effect came from the blueprint as an executable artefact. The architecture documentation alone changed the requirement score of no configuration significantly and stayed below the full blueprint where the latter had an effect. This does not show that architecture descriptions do not help agents. The comparison covers one blueprint whose documentation was written for human readers, a single task and n=10n=10 per cell, and the resulting intervals do not exclude small or medium effects. In our tasks, the agents build a new system from scratch, a setting in which code can be reused directly. Whether a description alone carries more where code cannot simply be reused, for instance when an agent extends an existing system, and which form and granularity of architectural guidance help agents, from design decisions to executable scaffolds, are questions for future work.

Task difficulty is a property of the pair. The deployment tasks (T3, T4), which we expected to be the harder ones, are largely solved by most configurations, and the registry task (T2), which we expected to be the simpler one, is the hardest for the agents (mean score without material 0.67, against 0.83 and 0.73 for the deployments). Requirement catalogues therefore have to be operationalised beyond the happy path (update, rollback, recovery, least privilege) before an artefact’s contribution becomes visible, and the same task can be trivial for one model and discriminating for another.

A blueprint and a local model. The blueprint targets on-premises settings, and the study therefore includes a locally served open-weight model. With the blueprint, Qwen3.8-27B comes close to the best configuration without material on the registry task T2 (0.96 with 7/10 successful runs, against 0.99 with 9/10) and on the deployment tasks T3 and T4 (0.96 vs. 1.00 and 0.94 vs. 0.98). It does not on the small-data task T1 (0.85 vs. 1.00), where the blueprint offers no procedure for the data update. For on-premises settings, an agent-ready artefact can thus substitute for part of the capability of a larger hosted model. The price is longer runs, a median of 23 minutes with the blueprint against 12 and 9 for Sonnet in Claude Code and OpenCode without material. The local model is served from a single workstation, so its run times are confounded with that hardware. This comparison across configurations was not among the planned tests and is descriptive.

Where uptake breaks, and why the harness matters. For Haiku on the registry task (T2), the harness decided whether the agent took the blueprint’s lakeFS path at all. The scores of the two harnesses do not differ significantly, but the paths the agents took do. Agents bypass a core architectural decision even without an obstacle, and a prerequisite that is not shipped stops those that follow it. An artefact meant for agents should thus carry its decisions in executable form and ship its prerequisites.

### 9 Threats to Validity

Construct validity. AERA measures agent-readiness, not usefulness to practitioners, and our claims are restricted to agents as the intended consumers (Rafati et al., 2026; Gerosa et al., 2024). Condition A measures what agents achieve from prior knowledge, and uptake shows whether the artefact was used. The requirement mapping is ours. It was reviewed with the catalogue authors, and a second rater assigned 45 of the 48 checks of T1 to T3 without seeing it, the other three having served as warm-up in the briefing (T4 mirrors T3; Cohen’s κ=0.42=0.42, moderate). Under his assignment the direction of the effect holds. The blueprint was designed in our group, and the author of its deployment stage is a co-author. He took no part in the tasks, checks and analysis beyond reviewing the deployment checks and their mapping. To limit bias, the reference solution is the artefact itself rather than a variant tuned to the checks, and prompts, checks and mappings are public.

Internal validity. The placebo controls for the amount of text, a disposable virtual machine per run prevents contamination between runs, and pilot runs are used for calibration only. Calibration followed condition-independent criteria, although we knew the pilot results per condition. B and C carry the same request to build on the material, so the effect of B holds for agents that are asked to do so.

Conclusion validity. Agent behaviour is stochastic, so we report repeated runs with intervals and effect sizes (Miller, 2024; Bjarnason et al., 2026), and the protocol fixes the analysis before the confirmatory runs (Simmons et al., 2011). Holm adjustment applies within a cell. Across the 48 confirmatory comparisons, about two false positives would be expected at the 5 % level if there were no effect. Five are significant, all on T2 and all in favour of B. Holm over all 48 comparisons leaves none below 0.05. In 14 cells the ten runs were collected in two batches of five, and the second batch is not interleaved with the first. Restricted to the first batch, all 28 comparisons of these cells keep their significance decision and 21 keep their sign.

External validity. The demonstration covers one artefact, one domain, one host and one task per task kind, so the effect on T2 is an effect on one task. Harness and model are crossed only for the two Claude models. The method contains nothing specific to MLOps, and applying it to further artefacts and domains is the next step.

Reliability. Every run records versions, hashes and the prompt, and we follow the reporting guidelines for empirical studies involving LLMs (Wagner et al., 2025; Baltes et al., 2026). Because future models may be trained on the published artefact, we release it after data collection and record its commit.

### 10 Conclusion

As coding agents take over more of the implementation work, architecture artefacts gain a second reader. Their agent-readiness becomes a quality that designers have to build in and evaluators have to measure. We introduced AERA, an evaluation method for reference architectures and blueprints, with or without a reference implementation. It measures the benefit of such an artefact for agent-based implementation in a quantitative and reproducible way. We demonstrated it on a blueprint with a reference implementation and also applied it to that blueprint’s architecture documentation alone. Agents build a system with and without the artefact, and checks derived from its requirements measure what they achieve. The method separates the artefact’s effect from that of more context, and locates the requirements the artefact does not carry. Applied to an MLOps blueprint, it showed that the blueprint raised the requirement score where the task was hard for the agent, through the data-management decisions its code embodies. Generic documentation of the same length did not raise it significantly in any configuration. The blueprint exceeded that documentation significantly for one model in both harnesses. With the blueprint, a locally served open-weight model came close to the strongest configuration without material on three of the four tasks, which matters for the on-premises settings the blueprint targets. The method is defined independently of the artefact and its domain, and the MLOps blueprint shows that it works on a concrete case. The natural next step is to apply it in further settings. Artefacts from other domains will show how the method transfers, and tasks in which agents extend an existing system rather than build a new one will show how an artefact is used in brownfield work. The design itself is not tied to software architecture. Wherever agents act on documented guidance, the same agent can be run with and without that guidance against checks derived from its requirements.

### Declaration of competing interest

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

### Data availability

The replication package is available on Zenodo (Weeger et al., 2026). It contains the framework as it produced the reported runs, the tasks with their datasets, the result files of all confirmatory runs and of the excluded batches, the frozen protocol with the log of later deviations, the scripts that compute the reported numbers and figures from the result files, and the material of the independent mapping review. Agent transcripts are not included. The evaluated blueprint is archived separately (Weeger and Kachhadiya, 2026). The framework is maintained separately with one worked example (Weeger, 2026). The reported numbers are reproduced from the replication package, not from the maintained framework.

### Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the authors used Claude (Anthropic) in order to draft and revise passages of the manuscript and to support the implementation of the evaluation framework and the analysis scripts. The study design, the results and their interpretation are the authors’ own. After using this tool, the authors reviewed and edited the content as needed, tested the code, and take full responsibility for the content of the published article.

### Acknowledgements

We thank Tobias Saur, who developed the training stage of the blueprint and its requirement catalogues in his bachelor’s thesis and reviewed the documentation and the requirement mapping used in this study. We also thank Christian Uhl, first supervisor of the first author’s doctoral project, for his comments on the manuscript and for providing the resources for the experiments.

### Funding

The first author holds a junior professorship funded by the Hightech Agenda Bavaria. This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.
