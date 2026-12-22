# 原文存档｜Organizational AGI: From Autonomous Agents to Self-Evolving Organizations

> 来源：arXiv 2612.31967　｜　日期：2026-12-19
> 原文链接：https://arxiv.org/abs/2612.31967
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Human civilization achieves major breakthroughs in science, engineering, and global commerce not through isolated individuals working alone, but through lasting organizations whose clear roles, shared memory, and operating rules outlive any single member. In contrast, modern artificial intelligence research still concentrates general capability inside standalone foundation models, or wires multiple prompted agents into temporary chat pipelines with fixed roles. While effective on short tasks, these static multi-agent pipelines break down over long horizons: project context disappears across sessions, unchecked edits to shared files or databases trigger cascading errors, and replacing even one agent erases unwritten teamwork habits. Bridging classical organization-centered multi-agent design with modern foundation models, this paper formulates Organizational AGI, shifting the target of general intelligence from a single model to a persistent, self-evolving agent organization that adapts its roles, communication structure, shared memory, and collaboration rules under strict safety controls. We formalize five organizational work levels, a two-axis maturity framework separating organizational autonomy from operational assurance, a four-module reference system architecture covering collective cognition, environment execution, organization coordination, and safety governance, and a cost-benefit self-evolution objective ensuring that structural changes earn back their communication and human review overhead. Quantitative cross-system analysis across 210 agent architectures and benchmarks shows that adapting team communication structures, updating coordination code from past runs, and storing shared collaboration rules already help agent teams outperform fixed pipelines and maintain performance when individual agents are replaced. Even so, sharp accuracy drops on complex enterprise tasks and multi-year business simulations show that building reliable long-lived agent organizations remains a major open challenge.

#### keywords

### 1 Introduction

Human civilization achieves major breakthroughs in science, engineering, and global commerce not through isolated individuals working alone, but through lasting organizations. A single researcher or engineer can spark a discovery or build an early prototype, yet operating a research laboratory, maintaining global software infrastructure, or running a modern enterprise requires coordinated teamwork over years. An effective organization divides complex goals into clear specialist roles, preserves shared records when people join or leave, verifies high-stakes actions before mistakes spread, and redesigns failing workflows when external conditions change. Across human history, well-structured organizations have consistently outperformed even their strongest solo members because shared memory, defined responsibilities, and tested operating rules outlive any single participant [158, 97, 14].

Modern artificial intelligence research has largely pursued general intelligence from the opposite direction by scaling parameter counts and reasoning length inside a single foundation model [103, 187]. Recent agent frameworks extend standalone models with planning loops, external memory, and tool calls [145, 164, 94], while popular multi-agent systems connect several prompted models into fixed conversational pipelines for software development or document analysis [80, 116, 53]. Although impressive on short demonstrations, these static multi-agent pipelines fail on long-running projects for three practical reasons. First, project state is scattered across temporary chat histories that drift or vanish across sessions. Second, role assignments and communication paths remain frozen before execution starts, while unchecked edits by one agent quietly corrupt code, files, or databases relied upon by teammates. Third, lessons from past mistakes stay trapped inside temporary prompts rather than shared organizational rules, so upgrading or replacing even one agent erases working collaboration habits and pushes heavy repair work back onto human supervisors [15, 171, 8].

Overcoming these failure modes calls for shifting the unit of general intelligence from an isolated model to a persistent agent organization, a paradigm we define as Organizational AGI (1). Early organization-centered multi-agent research introduced symbolic role hierarchies and rule-based reorganization decades ago [36, 55, 63], yet those classical systems operated in closed symbolic environments rather than open-ended language models acting directly on real software tools. Organizational AGI extends organizational design to foundation-model collectives across four practical requirements: open-ended execution across real digital workspaces, multi-agent shared memory that persists across sessions, executable teamwork rules that hold when members are replaced, and strict permission controls over high-impact actions. Within an autonomous agent organization, specialized agents pursue shared goals through explicit role contracts, structured task handoffs, and clear authority limits [4, 10]. Operating reliably in changing environments further requires a self-evolving agent organization that inspects its own operational failures, updates role assignments and communication paths, and turns proven fixes into reusable executable rules owned by the organization rather than any temporary agent instance [165, 13, 12, 30].

Because existing studies test individual components in separate domains without yet building a complete long-lived agent organization, we establish a formal mathematical model, a four-module reference system architecture, and a quantitative cross-system evaluation grounded in 210 agent architectures and benchmarks across organizational science, foundation-model agents, distributed systems, and computer security. We first separate five nested organizational work levels ranging from single model outputs, multi-step workflows, and persistent individual agents up to multi-agent teams and long-lived agent organizations. To avoid confusing unconstrained self-modification with production readiness, we map collective systems across a two-axis maturity framework pairing organizational autonomy (A0​–​A4)(A\_{0}--A\_{4}), which tracks how independently a collective creates and updates its own roles and workflows, with operational assurance (R0​–​R4)(R\_{0}--R\_{4}), which tracks how reliably it verifies state updates, enforces permissions, and recovers from faults. We then connect four concrete system modules under a single cost-benefit self-evolution objective: a Collective Cognition Module for dependency-graph planning and three-tier memory, an Environment Execution Module spanning code repositories, structured tool protocols, web browsers, desktop operating systems, and enterprise workspaces, an Organization Coordination Module for role assignment, adaptive communication graphs, and structured handoffs, and a Safety Governance Module for step-level permission gates and clean checkpoint rollbacks. Under this objective, the organization modifies its structure only when expected performance gains exceed added communication overhead and human review effort.

Empirical comparisons across six application domains reveal both clear gains from organizational design and sharp reliability drops over long horizons. Aligning team communication with task structure in OpenDGO raises sequential accuracy from 60.2%60.2\% to 67.7%67.7\% when strong models occupy central coordinator positions and boosts parallel task accuracy from 54.5%54.5\% to 69.3%69.3\% through learned communication graphs [85]. Allowing an orchestrator to rewrite its own executable coordination logic increases FrontierScience-Research accuracy from 31.66%31.66\% to 53.33%53.33\% (+21.67+21.67 percentage points) in COS [56], while iterative agent self-improvement lifts SWE-bench issue resolution from 20.0%20.0\% to 50.0%50.0\% [195] and contract-checked role creation reuses 65.6%65.6\% (4242 of 6464) of learned roles on unseen tasks [44]. Most importantly for organizational continuity, converting past collaboration errors into runtime-enforced teamwork rules in Relic lifts post-replacement accuracy from 25.4%25.4\% to 41.2%41.2\% and raises 360-run software delivery from 14.06%14.06\% to 19.76%19.76\% [30]. At the same time, realistic enterprise complexity exposes major gaps: production SQL workloads drop accuracy from 91.2%91.2\% to 21.3%21.3\% [76], eight-run customer-service consistency falls below 25.0%25.0\% [181], and 132-month simulated enterprise survival reaches only 16.0%16.0\% [48], showing why single-run benchmark scores fall far short of organizational maturity.

Our primary contributions span three closely connected advances:

• 
We establish a formal foundation for Organizational AGI across five organizational work levels and a two-axis Autonomy–Assurance (Ai,Rj)(A\_{i},R\_{j}) maturity framework, coupling classical organizational design with foundation-model collectives through a cost-benefit self-evolution objective that weighs performance gains against communication and human review costs.

• 
We present a four-module reference system architecture uniting Collective Cognition, Environment Execution, Organization Coordination, and Safety Governance, specifying how three-tier organizational memory, structured task handoffs, executable teamwork rules, and checkpoint rollbacks preserve competence across task shifts and member turnover.

• 
We conduct a quantitative cross-system meta-analysis across 210 agent architectures and benchmarks, combining single-factor structural ablations and analytical team-scaling models with seven-dimensional capability metrics 𝐕orgV\_{org} and a four-stage deployment testing protocol for long-horizon agent organizations.

Section 2 examines prior research on single-agent foundation systems, multi-agent collaboration frameworks, and self-evolving agent systems. Section 3 defines the five organizational work levels, the two-axis maturity framework, multi-step error propagation, and the self-evolution optimization objective. Section 4 details the four modules of our reference system architecture. Section 5 analyzes domain task benchmarks, self-evolving organization studies, single-factor component ablations, and team-scaling dynamics. Section 6 introduces our seven-dimensional capability metrics and four-stage deployment testing protocol. Section 7 outlines open research directions, and Section 8 summarizes our conclusions.

### 2 Related Work

Research informing Organizational AGI spans three distinct trajectories that previously evolved largely in isolation. Table 1 contrasts prior agent formulations against our organizational runtime framework across formal work hierarchy, structural mutability, cross-turnover memory, and safety governance, while Figure 2 maps the six technical subsystems of our 210-system analytical dataset.

Table 1: Architectural and formal modeling comparison between Organizational AGI and prior agent frameworks. Full denotes formal modeling plus quantitative evaluation, Partial denotes qualitative design without persistent structural retention, and None denotes omitted coverage.

| Prior Framework |
| Year |
| Hierarchy |
| Evolution |
| Turnover |
| Governance |
| Primary Focus |
| Horling and Lesser [55] |
| 2004 |
| Partial |
| Partial |
| None |
| Partial |
| Classical symbolic MAS |
| Wang et al. [145] |
| 2024 |
| None |
| None |
| None |
| None |
| Single-agent modules |
| Xi et al. [164] |
| 2025 |
| None |
| Partial |
| None |
| Partial |
| Multi-agent interaction |
| Li et al. [94] |
| 2025 |
| Partial |
| None |
| None |
| Partial |
| Workflow categorization |
| Foundation Agents [88] |
| 2025 |
| Partial |
| Partial |
| None |
| Partial |
| Modular agent design |
| Zhang et al. [199] |
| 2025 |
| None |
| None |
| None |
| Partial |
| Generalization framing |
| GUI Execution Frameworks [191, 57, 123] |
| 2025 |
| None |
| None |
| None |
| Partial |
| Interface execution |
| Yu et al. [187] |
| 2026 |
| None |
| None |
| None |
| None |
| Single-model latent loops |
| Tie et al. [134] |
| 2026 |
| Partial |
| Partial |
| None |
| None |
| Research automation |
| Organizational AGI (Ours) |
| 2026 |
| Full |
| Full |
| Full |
| Full |
| Self-evolving runtime & meta-analysis |

#### 2.1 Single-Agent Foundation Systems

Foundational formulations of language-model agents examine how a single model couples internal reasoning with external environment interaction [145, 164, 94]. Within this trajectory, capability studies analyze how pretraining representations and latent reasoning loops support generalizable decision-making across unfamiliar tasks [88, 199, 187], while levels-of-intelligence frameworks decouple task breadth from operational autonomy [103]. Parallel domain studies map execution interfaces for graphical user interfaces [191], operating-system control [57], perception-action computer loops [123], automated scientific discovery [134], clinical specialist foundation models spanning PathoTune and PathOrchestra [93, 174], and confidential secret handling [38]. Complementary single-agent adaptation methods explore experiential reflection [126, 203], trajectory workflow distillation [155], test-time executable tool synthesis [91], self-referential policy updates [184], and open-ended code archive evolution [195]. Although these works establish vital building blocks for individual competence, they treat surrounding organizational structures as static external wrappers and do not formalize how private improvements propagate across interdependent roles or survive member replacement.

Figure 2: System landscape of Organizational AGI organizing 210 foundational theories, runtime mechanisms, and evaluation benchmarks across six technical subsystems: institutional foundations (2424), collective cognition (3636), environment execution (5656), self-evolving institutions (3939), safety governance (2929), and organizational evaluation (2626). Detailed dataset selection criteria and per-subsystem mappings appear in Appendix C (Tables 10 and 11).

#### 2.2 Multi-Agent Collaboration Frameworks

A second research trajectory investigates how multiple agents divide labor and synchronize decisions under explicit organizational abstractions. Decades before foundation models, classical multi-agent systems research established that agent-centered interaction protocols break down in complex software systems and introduced organization-centered multi-agent systems (OCMAS) as a structural remedy: Gaia formalized role-responsibility and permission schemas [157], Agent-Group-Role (AGR) separated organizational structure from concrete agent implementations [36], MOISE+ united structural, functional, and deontic specifications [63], and Horling and Lesser analyzed canonical topologies alongside dynamic organizational self-design [55]. Organizational science independently established foundational theories of work systems [4], institutional memory reservoirs [139], personnel turnover resilience [14], transactive memory linking distributed expertise to dynamic capabilities [78, 120, 6], and ostensive-versus-performative organizational routines [34, 5]. Modern language-model frameworks import open-ended reasoning into role templates via conversational role-play in CAMEL [80], waterfall coding stages in ChatDev [116], standardized document handoffs in MetaGPT [53], programmable dialogue graphs in AutoGen [162], ledger-guided orchestration in Magentic-One [39], artifact-driven requirement pools in iReDev [69], and protocol-standardized global networks of autonomous scientific agents in SCP [67].

Organizational AGI explicitly inherits role decoupling, authority topologies, and organizational self-design from classical OCMAS [36, 55], rather than presenting those organizational abstractions as brand new. However, classical OCMAS operated over closed symbolic predicates without generative state drift or adversarial prompt channels, whereas static LLM role pipelines omit formal organizational persistence altogether, suffering frequent misalignment, token blowup, and silent workspace corruption [15, 171, 202]. Organizational AGI bridges both traditions by adding four foundation-model-era mechanisms: open-ended action across live repositories, browsers, desktops, and MCP gateways, multi-writer institutional memory protected against hallucination contamination, trace-driven compilation of coordination failures into executable runtime protocols tested under member replacement, and zero-trust capability governance against indirect prompt injection and unauthorized self-modification.

#### 2.3 Self-Evolving Agent Systems

A rapidly emerging third trajectory treats collective topology, role composition, and collaboration rules as learnable runtime structures [10]. Query-adaptive routing systems optimize per-instance execution graphs via collaboration-mode selection in MasRouter [189], communication edge pruning in AgentPrune [194], automated code-workflow search in AFlow [196], state-conditioned stage generation in EvoMAS [169], dynamic reasoning-graph rewiring in MetaGen [149], and decentralized workspace coordination in Agensh [190]. Moving beyond single-query routing, social and team-level studies analyze emergent coordination in Self-Organizing Agent Teams [108], cooperative versus competitive dynamics in AGORA [64], task-oriented recruitment in AgentVerse [16], reusable multi-agent strategy distillation in MAGEO [160], roster-based interaction refinement in EvoTeam [12], and supervisor-guided restructuring in Evolving Agent Teams [13]. At the persistent institutional tier, OpenDGO benchmarks fixed versus learned topologies across six domains [85], AMOD optimizes responsibility allocation from execution feedback [165], COS regenerates interpretable orchestration scripts [56], SERO enforces five structural contracts over evolving role pools [44], and Relic compiles collaboration failures into runtime-bound protocols that transfer to replacement members [30, 43]. Our framework unifies these fragmented advances into a formal, verifiable discipline for Organizational AGI.

### 3 Problem Formulation

#### 3.1 Organizational Work Levels

Evaluating collective intelligence requires distinguishing isolated model outputs from enduring institutional operation. Grounded in work system theory [4] and organization-centered multi-agent design [36, 55], we characterize every operational work unit 𝒰kU\_{k} by an explicit three-attribute profile vector σ⁡(𝒰k)=(dtemp,dcoord,drule)∈{0,1,2,3,4}3(U\_{k})=(d\_{temp},d\_{coord},d\_{rule})\{0,1,2,3,4\}\^{3}, where dtempd\_{temp} denotes temporal state persistence, dcoordd\_{coord} denotes role-decoupled coordination cardinality, and druled\_{rule} denotes cross-cycle protocol retention. Assigning canonical descriptors σ⁡(𝒰1)=(0,0,0)(U\_{1})=(0,0,0), σ⁡(𝒰2)=(1,1,0)(U\_{2})=(1,1,0), σ⁡(𝒰3)=(2,2,1)(U\_{3})=(2,2,1), σ⁡(𝒰4)=(3,3,1)(U\_{4})=(3,3,1), and σ⁡(𝒰5)=(4,4,4)(U\_{5})=(4,4,4), let u≺vu v denote strict componentwise Pareto dominance (σj​(u)≤σj​(v)\_{j}(u)≤\_{j}(v) for all j∈{1,2,3}j\{1,2,3\} with strict inequality in at least one coordinate). Although ≺ is a strict partial order on {0,1,2,3,4}3\{0,1,2,3,4\}\^{3}, the coordinatewise monotonicity of σ⁡(𝒰1)(U\_{1}) through σ⁡(𝒰5)(U\_{5}) induces a strictly ascending chain across the five canonical units:

| 𝒰1​(Artifact)≺𝒰2​(Task)≺𝒰3​(Workflow)≺𝒰4​(Team)≺𝒰5​(Institution).U\_{1}(Artifact)\_{2}(Task)\_{3}(Workflow)\_{4}(Team)\_{5}(Institution). |
| (1) |
Specifically, 𝒰1U\_{1} denotes a static output with σ⁡(𝒰1)=(0,0,0)(U\_{1})=(0,0,0) such as a single code patch or analytical memo. At level 𝒰2U\_{2}, a task with σ⁡(𝒰2)=(1,1,0)(U\_{2})=(1,1,0) specifies an explicit goal, input context, completion predicate, and stopping rule executed within one self-contained run. At level 𝒰3U\_{3}, a workflow with σ⁡(𝒰3)=(2,2,1)(U\_{3})=(2,2,1) chains interdependent tasks across external state transitions under fixed stage rules. At level 𝒰4U\_{4}, a team with σ⁡(𝒰4)=(3,3,1)(U\_{4})=(3,3,1) coordinates multiple participating agents around a shared project workflow yet dissolves upon project termination, losing unrecorded habits. At the apex 𝒰5U\_{5}, an autonomous agent institution with σ⁡(𝒰5)=(4,4,4)(U\_{5})=(4,4,4) persists across project cycles and roster replacements, preserving collective objectives, role-restricted authorities, versioned operational state, and executable institutional protocols. Detailed conceptual boundaries separating 𝒰5U\_{5} from solitary agents, classical symbolic OCMAS, static LLM pipelines, deterministic workflows, human-machine teams, and single-principal firms appear in Appendix B (Table 7).

Formally, we represent an autonomous agent institution at discrete operating step t∈ℕt{N} as a six-tuple:

| 𝒪t=⟨ℳt,ℛt,𝒢t,Σt,Πt,Γt⟩,O\_{t}=\_{t},R\_{t},G\_{t},\_{t},\_{t},\_{t}, |
| (2) |
where ℳt={m1,…,mNt}M\_{t}=\{m\_{1},,m\_{N\_{t} }\} denotes the active roster of NtN\_{t} participating agent instances, ℛt={r1,…,rKt}R\_{t}=\{r\_{1},,r\_{K\_{t} }\} denotes the set of KtK\_{t} institutional roles specifying functional responsibilities and tool permissions, and 𝒢t=(ℛt,ℰt,ψt)G\_{t}=(R\_{t},E\_{t},\_{t}) specifies the directed delegation and message topology ℰt⊆(ℛt×ℛt)∖{(r,r):r∈ℛt}E\_{t}eq(R\_{t}×R\_{t})\{(r,r):rR\_{t}\} together with role-to-member assignment map ψt:ℛt→2ℳt\_{t}:R\_{t} 2\^{M\_{t} }. The component Σt\_{t} denotes versioned shared task state recording active dependencies, ownership locks, and external commitments at monotonic version counter vt∈ℕv\_{t}{N}, Πt\_{t} denotes the persistent bank of institution-owned collaboration rules and executable runtime protocols retained across tasks, and Γt\_{t} denotes the governance policy operator mediating capability grants and structural modification approvals. Six structural conditions distinguish an institution 𝒪tO\_{t} from an ad-hoc message-passing group: identifiable collective goals with conflict resolution, explicit role ownership decoupled from concrete model instances, synchronized collective decision procedures, actively curated shared state Σt\_{t} and institutional memory Πt\_{t} [139], adaptive responsiveness to shifting task demands, and traceable role-level accountability under human or policy oversight.

#### 3.2 Two-Axis Maturity Framework

Progress toward Organizational AGI cannot be captured by a single scalar leaderboard score because broadening what an agent collective attempts is independent of verifying how dependably it operates over time [103, 199]. Adding agents or expanding tool access can widen task coverage while simultaneously degrading state consistency. We therefore project every system configuration onto an orthogonal two-dimensional coordinate plane (Ai,Rj)∈{A0,…,A4}×{R0,…,R4}(A\_{i},R\_{j})\{A\_{0},,A\_{4}\}×\{R\_{0},,R\_{4}\}.

Along the horizontal organizational autonomy axis, A0A\_{0} denotes advisory assistance where humans execute all state-changing actions, A1A\_{1} denotes single-task execution under predefined stopping predicates, A2A\_{2} denotes multi-agent team coordination across a shared workflow, A3A\_{3} denotes cross-workflow institutional coordination maintaining persistent shared state Σt\_{t} and explicit role handoffs, and A4A\_{4} denotes structural self-evolution in which the institution revises ℛtR\_{t}, 𝒢tG\_{t}, or Πt\_{t} from operational experience and retains validated improvements for future workloads. Along the vertical operational assurance axis, R0R\_{0} denotes illustrative prototype traces, R1R\_{1} denotes repeatable benchmark evaluation under versioned environments and grading criteria, R2R\_{2} denotes realistic sandbox pilots incorporating permission boundaries and fault injection, R3R\_{3} denotes monitored live deployment with full incident and human-intervention telemetry, and R4R\_{4} denotes longitudinal resilience across domain shifts, software updates, adversarial perturbations, and roster turnover.

To compare heterogeneous studies without conflating distinct experimental regimes, every benchmarked capability rating is anchored to an explicit operating context tuple:

| Ω=⟨Ai,Rj,𝒲,N,ρ,τ,mh,Δ​M⟩,= A\_{i},R\_{j},W,N,,,m\_{h}, M, |
| (3) |
where (Ai,Rj)(A\_{i},R\_{j}) specifies the demonstrated autonomy and assurance coordinates, 𝒲W identifies the evaluated workflow family and dependency structure, NN records active agent population and backbone composition, ρ∈{ρread,ρrev,ρirrev}\{\_{read},\_{rev},\_{irrev}\} classifies authority exposure across read-only inspection, reversible sandbox writes, and irreversible external commitments, τ specifies elapsed or simulated operating horizon, mh≥0m\_{h}≥ 0 quantifies human supervision and unplanned intervention minutes per completed outcome [8], and Δ​M∈ℕ M{N} counts roster turnover events during evaluation. Distinguishing τ from raw token counts prevents uninterrupted single-session runs from being mistaken for multi-week continuity across session pauses [161, 58, 152], while recording Δ​M M exposes whether performance depends on private context trapped inside original participants [14, 43].

Furthermore, serially dependent institutional workflows obey an exact weakest-link chain law rather than arithmetic score averaging. Let a serial workflow comprise L≥2L≥ 2 critical stages, where event EℓE\_{ℓ} denotes valid stage-ℓℓ execution, event Hℓ,ℓ+1H\_{ℓ,ℓ+1} denotes schema-valid state transfer from stage ℓℓ to stage ℓ+1ℓ+1, and prefix event ℱℓF\_{ℓ} is defined recursively by ℱ1=E1F\_{1}=E\_{1} and ℱℓ+1=ℱℓ∩Hℓ,ℓ+1∩Eℓ+1F\_{ℓ+1}=F\_{ℓ} H\_{ℓ,ℓ+1} E\_{ℓ+1} for 1≤ℓ≤L−11≤ℓ≤ L-1. Defining conditional stage reliabilities p1=ℙ⁡(E1)∈(0,1]p\_{1}={P}(E\_{1})(0,1] and pℓ+1=ℙ⁡(Eℓ+1∣ℱℓ∩Hℓ,ℓ+1)∈(0,1]p\_{ℓ+1}={P}(E\_{ℓ+1}F\_{ℓ} H\_{ℓ,ℓ+1})(0,1], conditional handoff fidelities ηℓ,ℓ+1=ℙ⁡(Hℓ,ℓ+1∣ℱℓ)∈(0,1]\_{ℓ,ℓ+1}={P}(H\_{ℓ,ℓ+1}F\_{ℓ})(0,1] for 1≤ℓ≤L−11≤ℓ≤ L-1, bottleneck reliability pmin=min1≤ℓ≤L⁡pℓp_=\_{1≤ℓ≤ L}p\_{ℓ}, and geometric-mean handoff fidelity η¯=(η1,2η2,3⋯ηL−1,L)1/(L−1)=(\_{1,2}\_{2,3}s\_{L-1,L})\^{1/(L-1)}, the probability chain rule yields end-to-end completion probability Qchain=ℙ⁡(ℱL)Q\_{chain}={P}(F\_{L}):

| Qchain=(p1p2⋯pL)(η1,2η2,3⋯ηL−1,L)≤pmin⋅η¯L−1≤pmin.Q\_{chain}=(p\_{1}p\_{2}s p\_{L})(\_{1,2}\_{2,3}s\_{L-1,L})≤p_\^{L-1}≤p_. |
| (4) |
Specifically, because pℓ⋆=pminp\_{ℓ^}=p_ at the bottleneck stage ℓ⋆ℓ^ while every remaining conditional probability satisfies 0<pℓ≤10<p\_{ℓ}≤ 1 for ℓ≠ℓ⋆ℓℓ^, multiplying pminp_ by L−1L-1 factors at most 11 gives the upper bound p1p2⋯pL≤pmin⋅1L−1=pminp\_{1}p\_{2}s p\_{L}≤ p_ 1\^{L-1}=p_ (whereas the corresponding lower bound on QchainQ\_{chain} is pminL⋅η¯L−1p_\^{L}\^{L-1}). As proved in Appendix A (Proposition 1), high upstream accuracy cannot compensate for a single fragile stage or lossy inter-role handoff [85, 127].

#### 3.3 Self-Evolution Optimization Objective

Whereas an autonomous institution at level A3A\_{3} executes interdependent workflows inside a fixed design (ℛ0,𝒢0,Π0)(R\_{0},G\_{0},\_{0}), a self-evolving institution at level A4A\_{4} adapts its own organizational structure across task cycles. Not every internal update constitutes institutional evolution. Refining one agent’s private prompt or trajectory cache [155, 184] remains local unless externalized to peers, and rewiring an interaction graph for a single query [149] remains transient unless retained in 𝒪t+1O\_{t+1}. Genuine institutional self-evolution modifies shared structural components 𝒮t=(ℛt,𝒢t,Πt)S\_{t}=(R\_{t},G\_{t},\_{t}) through a bilevel loop coupling inner-loop task execution with outer-loop structural revision.

During inner-loop execution on incoming task batch 𝒟tD\_{t} under structure 𝒮tS\_{t}, active members generate execution trace 𝒴t={(oi,t,ai,t,Σt+1)}i∈ℳtY\_{t}=\{(o\_{i,t},a\_{i,t},\_{t+1})\}\_{iM\_{t} } under runtime governance operator Γt\_{t}. During outer-loop adaptation, a structural synthesis operator proposes a candidate modification Δ​𝒮t\_{t}, such as splitting an overloaded role [13, 44], pruning or rewiring communication edges [194, 165], regenerating an orchestration script [56], or compiling a recurring conflict into a runtime-enforced protocol π(v+1)∈Πt+1\^{(v+1)}\_{t+1} [30]. All payoff and cost terms are expressed in commensurate normalized utility points per task batch, subtracting positive incremental communication cost Δ​Ccomm​(Δ​𝒮t) C\_{comm}(\_{t}), verification cost Δ​Cver​(Δ​𝒮t) C\_{ver}(\_{t}), and human oversight penalty κhum​Δ​mh​(Δ​𝒮t)\_{hum} m\_{h}(\_{t}) directly from task utility gain. Retaining 𝒮′=𝒮t⊕Δ​𝒮tS^=S\_{t}\_{t} is beneficial only when expected net organizational payoff Δ​J​(Δ​𝒮t) J(\_{t}) over held-out task distribution 𝒫nextP\_{next} and replacement roster distribution 𝒫turnP\_{turn} is strictly positive under binary governance gate Γt​(Δ​𝒮t)=1\_{t}(\_{t})=1:

| Δ​J​(Δ​𝒮t)=𝔼𝒟,ℳ′​[U⁡(𝒮′,𝒟,ℳ′)−U⁡(𝒮t,𝒟,ℳ′)]−Δ​Ccomm​(Δ​𝒮t)−Δ​Cver​(Δ​𝒮t)−κhum​Δ​mh​(Δ​𝒮t), J(\_{t})={E}\_{D,M^}[U(S^;D,M^)-U(S\_{t};D,M^)]- C\_{comm}(\_{t})- C\_{ver}(\_{t})-\_{hum} m\_{h}(\_{t}), |
| (5) |
where the expectation runs over 𝒟∼𝒫nextD\_{next} and ℳ′∼𝒫turnM^\_{turn}, U⁡(𝒮,𝒟,ℳ′)U(S;D,M^) denotes validated task score on unseen workloads 𝒟D under post-turnover roster ℳ′M^, and κhum>0\_{hum}>0 converts incremental human review minutes Δ​mh m\_{h} into normalized utility points, admitting uncertainty-calibrated multi-objective acquisition across expensive structural search spaces as formalized in NeuroPareto [40].

To model the trade-off between parallel specialization and synchronization overhead across team size N≥1N≥ 1 under one-to-one role assignment (Kt=NK\_{t}=N), let ℰ¯t={ {ru,rv}:(ru,rv)∈ℰt or (rv,ru)∈ℰt,u≠v}{E}\_{t}={ {r\_{u},r\_{v}\}:(r\_{u},r\_{v})E\_{t} or (r\_{v},r\_{u})E\_{t},u v\} denote the active unordered bilateral synchronization channels, with 0≤|ℰ¯t|≤(N2)=N⁡(N−1)/20≤|{E}\_{t}|≤{N}{2}=N(N-1)/2 and normalized bilateral channel density η=|ℰ¯t|/[N⁡(N−1)/2]∈[0,1]=|{E}\_{t}|/[N(N-1)/2][0,1] for N≥2N≥ 2 (η=0=0 at N=1N=1). Under a stylized analytical coordination-overhead model with asymptotic specialization gain Umax>0U_>0, skill-complementarity rate λ>0>0, and unit bilateral synchronization cost κcomm>0\_{comm}>0, net collective gain relative to a solitary agent (N=1N=1, Δ​J=0 J=0) takes the closed form:

| Δ​J​(N,η)=Umax​[1−exp⁡(−λ⁡(N−1))]−0.5​κcomm​η​N​(N−1). J(N,)=U_[1-(-(N-1))]-0.5\_{comm}(N-1). |
| (6) |
As proved in Appendix A (Proposition 2), Equation (6) distinguishes continuous marginal optimality from discrete team viability: in the continuous relaxation N∈[1,∞)N[1,fty), an interior optimum N⋆​(η)>1N^()>1 exists if and only if η<ηcrit=2​λ​Umax/κcomm<\_{crit}=2 U_/\_{comm}, whereas for any discrete integer team size N∈{2,3,…}N\{2,3,\}, net multi-agent gain is strictly positive (Δ​J​(N,η)>0 J(N,)>0) if and only if η<ηmax​(N)=2​Umax​(1−exp⁡(−λ⁡(N−1)))/[κcomm​N​(N−1)]<_(N)=2U_(1-(-(N-1)))/[\_{comm}N(N-1)]. Both thresholds demonstrate structurally why dense all-to-all meshes (η=1)(=1) suffer quadratic coordination collapse whereas sparse graph pruning and compiled protocols (η≪1)( 1) expand the viable team-size frontier [97, 194, 171].

### 4 System Architecture

Transforming an institutional objective into dependable collective action requires coupling individual agent capabilities with durable cross-agent coordination and mediated authority boundaries. Synthesizing component mechanisms validated across our 210-system analytical dataset, Figure 3 specifies a four-module prescriptive reference architecture for a self-evolving agent institution: the Collective Cognition Module, the Environment Execution Module, the Organization Coordination Module, and the Safety Governance Module. Whereas individual component mechanisms have been benchmarked at (A1​–​A4,R1​–​R2)(A\_{1}--A\_{4},R\_{1}--R\_{2}), this reference blueprint defines the target module interfaces and verification invariants required to progress toward full staged qualification (Section 6).

Figure 3: Four-module runtime architecture of a self-evolving agent institution. Module I decomposes institutional objectives into dependency graphs 𝒟tD\_{t} coupled with three-tier memory (ℳi,Σt,Πt)(M\_{i},\_{t},\_{t}) and cross-agent recovery. Module II executes state transitions Σt→Σt+1\_{t}\_{t+1} across isolated repositories, typed MCP sockets, web browsers, desktop sandboxes, and enterprise SaaS tables. Module III adapts role topology 𝒢tG\_{t} and enforces schema-checked handoff packets ℋi​jH\_{ij}. Module IV mediates role-restricted access grants Γt\_{t} (such as stateful sequence policies blocking 93​–​95%93--95\% of AgentDojo hijacks in Sapien [136]) and filters candidate protocol updates π(v+1)\^{(v+1)} by net payoff Δ​Uval>Δ​Ctotal U\_{val}> C\_{total} before feeding retained rules and checkpoints back along the institutional evolution bus.

#### 4.1 Collective Cognition Module

#### 4.1.1 Collaborative Task Planning

Individual agent planners interleave reasoning with observations in ReAct [183], explore candidate action branches via tree search in Tree of Thoughts [182], world-model rollouts in RAP [49], and Monte Carlo tree search in LATS [206], or refine plans dynamically through execution feedback in AdaPlanner [130], on-demand decomposition in ADaPT [115], retrieval-augmented planning in RaDA [70], and decoupled high-level replanning in Plan-and-Act [32]. When workflow constraints are known beforehand, FLAP enforces explicit flow dependencies [122] and symbolic planning formalizers compile natural-language goals into verifiable domain predicates [59]. Within an institution, however, independent local plans easily collide when one member overwrites a shared table or consumes an unchecked upstream draft. Institutional planning therefore compiles goal GG into an explicit directed dependency graph 𝒟tD\_{t} mapping each subtask to an accountable role rk∈ℛtr\_{k}R\_{t}, precondition version vtv\_{t}, completion predicate, and calibrated uncertainty threshold that triggers peer consultation or escalation prior to irreversible actions, extending calibrated abstention principles from KnowNo [119] while preserving candidate plan diversity via geometric diversity optimization [131]. Whereas existing planning suites evaluate action reasoning in PlanBench [137], compositional enterprise steps in WorkArena++ [9], flow adherence in FlowBench [166], resource-constrained information gathering in DeepPlanning [201], and quantitative persistence in PushBench [11], institutional cognition additionally requires propagating local plan revisions across dependent peers without version divergence.

#### 4.1.2 Hierarchical Organizational Memory

Enduring institutions separate three memory tiers with distinct write policies and lifespans: private working scratchpads ℳi,tM\_{i,t} for local hypotheses, shared operational task state Σt\_{t} for active locks and dependencies, and durable institutional memory Πt\_{t} for cross-cycle decisions and runtime rules. Single-agent architectures advance active memory curation through experiential reflection retrieval in Generative Agents [109], hierarchical virtual context paging in MemGPT [107], explicit store-summarize-discard actions in AgeMem [188], state-space long-horizon pattern retention in MemMamba [150], and belief-separated world summaries in Hindsight [74]. Scaling memory to an institution introduces multi-writer consistency hazards, because unchecked assumptions written by one member rapidly contaminate downstream peers upon retrieval [168]. Institutional memory architectures address this gap by retrieving distilled interaction graphs in G-Memory [193], enforcing role-attributed write permissions and update gates in COLLABMEM [163], and compiling recurring coordination failures into executable runtime protocols in Relic [30] so incoming replacement agents inherit operational rules directly rather than parsing raw chat logs.

#### 4.1.3 Multi-Agent Error Recovery

Individual self-correction mechanisms store verbal trial feedback in Reflexion [126] or invoke external verification tools in CRITIC [46], overcoming the degradation observed when language models attempt ungrounded intrinsic self-critique without external signals [60]. In collective settings, critical faults arise across agent boundaries: upstream schema changes invalidate downstream assumptions, concurrent members mutate identical records, or partial external commits leave split state across services. The Collective Cognition Module couples action policies ai,t∼πi(⋅∣oi,t,ℳi,t,Σt,Πt)a\_{i,t}\_{i}( o\_{i,t},M\_{i,t},\_{t},\_{t}) with side-effect classification. Idempotent read or sandbox steps admit local retries, whereas non-idempotent mutations to shared state Σt\_{t} or external systems trigger compensating transactions, peer dependency freezes, and reconciliation against authoritative external ledgers.

#### 4.2 Environment Execution Module

#### 4.2.1 Code Execution Environments

Executable code provides a compositional harness that persists intermediate objects, composes control flow, and generates verifiable test artifacts [106, 147]. Single-agent coding harnesses power repository resolution in SWE-agent [176] and OpenHands [148], lifelong skill accumulation in Voyager [143], and dynamic test-time scientific tool synthesis in TTE [91], evaluated across repository patches in SWE-bench [68], extended engineering tasks in SWE-bench Pro [25], multilingual repositories in SWE-PolyBench [118], contamination-free coding in LiveCodeBench [65], and stateful command-line environments in Terminal-Bench [98] and TerminalWorld [20]. In multi-agent institutions, concurrent edits to shared repositories or tool libraries risk breaking peer tasks, requiring per-role branch isolation, automated regression gates prior to merging shared skills, and structured exit traces.

#### 4.2.2 Structured Tool Interfaces

Structured function interfaces constrain agent actions to machine-validated schemas, evolving from self-supervised API invocation in Toolformer [125], documentation-grounded calls in Gorilla [111], and large-scale API routing in ToolLLM [117] to standardized cross-provider discovery via the Model Context Protocol architecture and specification [100, 101], higher-order scientific experiment orchestration across heterogeneous agent networks in the Science Context Protocol [67], and training-free activation steering that suppresses spurious tool triggers without weight updates in ASA [151]. Benchmarks spanning BFCL [110], ToolSandbox [90], ComplexFuncBench [205], HammerBench [144], τ-bench [181], financial tool suites in FinToolBench [92] and FinMCP-Bench [208], and ecosystem evaluations across MCP-Bench [153], MCP-Universe [95], LiveMCPBench [99], and MCPAgentBench [89] demonstrate that schema validity alone does not ensure multi-turn policy compliance. Institutional protocol gateways therefore bind tool endpoints to role identities, log caller role and state version vtv\_{t} on every call, and isolate untrusted tool payloads to block cross-agent prompt injection.

#### 4.2.3 Web Browser Environments

When external portals lack programmatic APIs, agents interact through live document object models and visual browser viewports, progressing from simulated commerce in WebShop [180] and DOM action grounding in Mind2Web [26] to multimodal browsing in WebVoyager [50] and standardized environments in BrowserGym [23]. Evaluations across WebArena [207], VisualWebArena [71], VideoWebArena [66], AssistantBench [185], WebGames [133], and methodological reassessments [173] reveal persistent fragility under dynamic page updates. When multiple institutional members share authenticated web portals, concurrent sessions can trigger duplicate submissions or cross-member hijacking from malicious web content [33, 77, 87], necessitating per-role session containers, per-task access tokens, and pre-submission commit locks.

#### 4.2.4 Desktop Operating Environments

Operating-system interfaces carry the widest environmental blast radius because filesystem writes, background processes, and system settings immediately alter workspaces shared by peer agents. Visual grounding models including CogAgent [54], SeeClick [19], and UGround [45] enable pixel-level desktop action across state-checked suites such as OSWorld [167], OSUniverse [22], WorldGUI [204], macOSWorld [178], WindowsWorld [82], and ProBench [177]. Because local desktop errors compound with destructive action hazards documented in OS-Harm [72] and AgentHazard [35], the Environment Execution Module confines each desktop worker inside containerized filesystem namespaces with explicit commit gates before external network egress.

#### 4.2.5 Enterprise Software Workspaces

Enterprise documents, spreadsheets, customer databases, and ticketing portals form the persistent substrate where cross-role deliverables converge. Workplace evaluations spanning WorkArena [29], OfficeBench [154], WorkBench [129], CRMArena [61], CRMArena-Pro [62], long-chain file dependencies in OdysseyBench [146] and Workspace-Bench [132], enterprise suites in EnterpriseBench [138], occupational workflows [159], deep enterprise synthesis in DRBench [1], dynamic workspace drift in ClawEval-Live [79], and joint capability-safety checks in ClawsBench [84] show steep degradation when early record edits misalign with downstream tools. Institutional workspaces enforce draft-versus-committed record separation and cross-system reconciliation before closing dependent tasks.

#### 4.3 Organization Coordination Module

#### 4.3.1 Dynamic Role Assignment

Meaningful institutional specialization partitions information visibility, tool permissions, and verification duties rather than merely assigning distinct persona prompts. Direct evaluations in OneFlow reveal that a single frontier model matches many homogeneous multi-agent pipelines when agents share identical backbones and context without independent verification boundaries [171]. Genuine structural division emerges when roles enforce distinct operational contracts, progressing from conversational role-play in CAMEL [80], staged pipelines in ChatDev [116], artifact-typed roles in MetaGPT [53], and dynamic recruitment in AgentVerse [16] toward feedback-driven responsibility optimization in AMOD [165], cross-domain topology matching in OpenDGO [85], social interaction shaping in AGORA [64], rationale-grounded multi-agent chemical reaction debate in ChemMAS [175], and lightweight graph or hypergraph parameter-efficient adapters that specialize multiple multimodal roles over a shared frozen foundation backbone [18, 142]. Critically, institutional orchestration separates role definitions ℛtR\_{t} from member instances ℳtM\_{t}, allowing an agent swap ψt​(rk)\_{t}(r\_{k}) without altering structural edges ℰtE\_{t}, or splitting an overloaded role into two specialized contracts while preserving roster count.

#### 4.3.2 Adaptive Communication Topologies

Orchestration schedules how role responsibilities execute across sequential, parallel, and integrative task dependencies. Fixed linear pipelines make handoff order transparent yet stall under unexpected exceptions, centralized task-ledger managers such as Magentic-One concentrate conflict resolution at a potential bottleneck [39], programmable dialogue topologies in AutoGen support flexible routing [162], and artifact-triggered event pools in iReDev enable asynchronous reactivity [69]. Let 𝔊t={𝒢=(ℛt,ℰ,ψt):ℰ⊆ℰallow​(Γt)}{G}\_{t}=\{G=(R\_{t},E,\_{t}):EeqE\_{allow}(\_{t})\} denote the finite feasible set of role graphs respecting governance-permitted communication channels ℰallow​(Γt)E\_{allow}(\_{t}), and let Uval​(𝒢,𝒟t)U\_{val}(G,D\_{t}) denote the validation-estimated task utility over dependency structure 𝒟tD\_{t} measured in the normalized utility units of Equation (5). The Organization Coordination Module selects the active execution topology over 𝒢∈𝔊tG{G}\_{t} by maximizing net graph utility:

| 𝒢t⋆∈arg⁡max𝒢∈𝔊t​[Uval​(𝒢,𝒟t)−κcomm​|ℰ¯​(𝒢)|],G\_{t}^\_{G{G}\_{t} }[U\_{val}(G,D\_{t})-\_{comm}|{E}(G)|], |
| (7) |
routing sequential chains through centralized expert hubs while switching parallel decomposition and integrative workloads to distributed bridge or community graphs [85, 189, 194].

#### 4.3.3 Structured Task Handoffs

Inter-agent communication transfers task payloads, version locks, and verification certificates across roles. Adaptive modality studies in OPTiMACS show that optimal message formats vary across natural language, JSON schemas, executable code, and mathematical tables depending on task structure [47]. Shared blackboard architectures support asynchronous task discovery [124], PatchBoard validates schema invariants and role write permissions prior to state commits [200], and Treadstone coordinates shared analytical hypotheses in human-agent teams [75]. Without typed handoffs, multi-agent traces exhibit pervasive misalignment and missing verification in MAST [15], failed distributed state integration in Silo-Bench [202], broken permission grounding in EntCollabBench [186], transitive trust-chain exploits [52], and internal channel privacy leaks in AgentLeak [31]. Every institutional handoff therefore encapsulates a typed packet ℋi​j=⟨id,vt,ϕpre,ϕpost⟩H\_{ij}=,v\_{t},\_{pre},\_{post} carrying an idempotency identifier, expected state version vtv\_{t}, precondition check ϕpre\_{pre}, and postcondition certificate ϕpost\_{post}.

#### 4.3.4 Reusable Collaboration Rules

Whereas instance-level workflow optimizers such as MasRouter [189], AgentPrune [194], AFlow [196], EvoMAS [169], and MetaGen [149] adapt execution graphs per query, and team-level systems such as Self-Organizing Agent Teams [108], Evolving Agent Teams [13], EvoTeam [12], and MAGEO [160] refine team strategies across iterations, persistent institutions compile validated lessons into durable structural objects that survive roster turnover. This module integrates four complementary persistence mechanisms: organization redesign in AMOD [165], traceable orchestration script regeneration in COS [56], five-contract role-pool screening in SERO [44], and runtime-bound protocol compilation in Relic [30], balancing routine exploitation against structural exploration [97].

#### 4.4 Safety Governance Module

#### 4.4.1 Role Permission Control

Institutional governance binds decision and execution authority to explicit roles, task versions, and resource ceilings, operationalizing risk-management principles from the NIST AI Risk Management Framework and Generative AI Profile [104, 105] within a zero-trust runtime [121]. Rather than granting static credentials to prompted personas, our reference Safety Governance Module specifies short-lived capability tokens restricting allowed operations, target audiences, rate ceilings, and expiration timestamps to separate proposal, validation, and commitment duties. At the tool-transport boundary, the 2026 MCP authorization architecture enforces resource indicators and audience validation without upstream token passthrough [102], while admission sandboxes screen third-party tool servers and skill packages against protocol exploits cataloged in MCPSecBench [179] and hidden trajectory traps in AgentTrap [210].

#### 4.4.2 Action Verification Gateways

To defend against indirect prompt injection and cross-agent compromise, planning agents submit structured action proposals to an independent commitment mediator rather than holding raw execution secrets. Parallax demonstrates cognitive-executive separation with information-flow tracking under assume-compromise threat models [37], complemented by operating-system privilege isolation for extensible agent runtimes [114] and stateful tool-sequence policies in Sapien [136]. Parallel memory-write mediators block adversarial behavioral steering identified in MPBench [21] and internal channel exfiltration in AgentLeak [31], while dedicated secret brokers prevent debug-log credential exposure [17, 38], certifiable modality surgery in Missing-by-Design emits machine-verifiable deletion certificates upon privacy revocation requests without full retraining [41], and sandbox checkpointing in DeltaBox enables clean rollback prior to external commit boundaries [28].

#### 4.4.3 Human Oversight Mechanisms

Traceable institutional accountability relies on tamper-evident event histories such as Merkle-tree commitment logs in Right to History [197], recording policy versions, proposer identities, validator checks, and state transitions. Specifically, the reference governance specification places structural adaptation under a strict constitutional invariant: agents may propose edits Δ​𝒮t\_{t} to roles, topologies, or protocols, yet binary admission operator Γt​(Δ​𝒮t)∈{0,1}\_{t}(\_{t})\{0,1\} evaluates to 11 if and only if Δ​𝒮t\_{t} preserves permission non-escalation (ℰallow​(Γt+1)⊆ℰallow​(Γt)E\_{allow}(\_{t+1})eqE\_{allow}(\_{t})), passes sandbox safety checks, and obtains human sign-off whenever ρ=ρirrev=\_{irrev} [44]. Defining held-out validation utility gain Δ​Uval​(Δ​𝒮t) U\_{val}(\_{t}), total incremental overhead Δ​Ctotal​(Δ​𝒮t)=Δ​Ccomm​(Δ​𝒮t)+Δ​Cver​(Δ​𝒮t)+κhum​Δ​mh​(Δ​𝒮t) C\_{total}(\_{t})= C\_{comm}(\_{t})+ C\_{ver}(\_{t})+\_{hum} m\_{h}(\_{t}) from Equation (5), binary commit indicator gt=Γt(Δ𝒮t)⋅𝕀[ΔUval(Δ𝒮t)>ΔCtotal(Δ𝒮t)]∈{0,1}g\_{t}=\_{t}(\_{t}){I}[ U\_{val}(\_{t})> C\_{total}(\_{t})]\{0,1\}, and discrete tuple selector Select⁡(1,X,Y)=XSelect(1,X,Y)=X, Select⁡(0,X,Y)=YSelect(0,X,Y)=Y, institutional configuration updates obey the atomic commit-or-rollback transition:

| 𝒪t+1=Select⁡(gt,𝒪t⊕Δ​𝒮t,𝒪t),O\_{t+1}=Select(g\_{t},O\_{t}\_{t},O\_{t}), |
| (8) |
committing 𝒪t⊕Δ​𝒮tO\_{t}\_{t} when gt=1g\_{t}=1 and reverting atomically to pre-mutation checkpoint vtv\_{t} (𝒪t+1=𝒪tO\_{t+1}=O\_{t}) whenever gt=0g\_{t}=0.
Finally, operational corrigibility design requires supervisor override hooks so authorized operators can pause active subgraphs, quarantine suspect state writes, revoke capability tokens, and test interruption handling against suites such as ROGUE [135]. Because prior work tests these controls primarily as isolated component defenses rather than end-to-end certified institutions, Section 6 pairs this reference module with mandatory four-stage qualification gates, while domain-by-domain residual vulnerabilities are detailed in Appendix B (Table 9).

### 5 Benchmark Analysis

To evaluate how far current systems advance toward Organizational AGI without conflating incommensurate benchmarks, we stratify empirical measurements by evaluation construct: single-horizon functional task resolution, multi-turn consistency and multi-period survival, and strictly paired within-study structural adaptations where baseline and evolved configurations share identical workloads and scoring protocols. Main-text tables and charts synthesize primary reference configurations and paired within-study deltas, while exact task denominators, trial counts, model backbones, and comparability notes are cataloged in Appendix B (Table 8).

#### 5.1 Domain Task Benchmarks

Functional benchmarks evaluate whether agent systems complete domain deliverables across scientific replication, software firms, enterprise databases, strategic resource allocation, customer operations, and regulated analytics. Because task counts and grading metrics differ across suites, Table 2 reports each study’s primary evaluated reference configuration stratified by metric family rather than pooling raw percentages across domains.

Table 2: Stratified functional benchmark synthesis across six operational domains. Scores report each study’s primary reference evaluation stratified by metric family and mapped to our (Ai,Rj)(A\_{i},R\_{j}) plane, with exact denominators in Table 8.

| Benchmark Suite |
| Domain |
| Scale |
| Metric Family |
| Score |
| Longitudinal Diagnostic |
| Plane |
| PaperBench [128] |
| ML research |
| 2020 |
| Rubric replication |
| 21.0%21.0\% |
| Full paper code+data repro |
| (A1,R1)(A\_{1},R\_{1}) |
| TheAgentCompany [170] |
| Software firm |
| 175175 |
| Task completion |
| 30.0%30.0\% |
| Cross-tool sandbox firm |
| (A1,R1)(A\_{1},R\_{1}) |
| Spider 2.0 [76] |
| Enterprise SQL |
| 632632 |
| Execution accuracy |
| 21.3%21.3\% |
| Drops from 91.2%91.2\% on v1 |
| (A1,R1)(A\_{1},R\_{1}) |
| EnterpriseArena [48] |
| Firm strategy |
| 132132m |
| Horizon survival |
| 16.0%16.0\% |
| 1111-model survival floor |
| (A1,R1)(A\_{1},R\_{1}) |
| τ-bench [181] |
| Retail service |
| 115115 |
| Multi-trial consistency |
| <50.0%<50.0\% |
| Eight-trial score <25.0%<25.0\% |
| (A1,R1)(A\_{1},R\_{1}) |
| CRMArena-Pro [62] |
| Enterprise CRM |
| 2525 obj |
| Exact state match |
| 58.0%58.0\% |
| Drops to 35.0%35.0\% multi-turn |
| (A1,R1)(A\_{1},R\_{1}) |
| BigFinanceBench [141] |
| Finance analysis |
| 928928 |
| Rubric point share |
| 58.8%58.8\% |
| 36,24136{,}241 graded points |
| (A1,R1)(A\_{1},R\_{1}) |
| Finch [27] |
| Accounting close |
| 172172 |
| Human workflow pass |
| 38.4%38.4\% |
| 384384 tasks, 16.816.8 min mean |
| (A1,R1)(A\_{1},R\_{1}) |
Within single-deliverable research suites, blinded occupational evaluations in GDPval [112], seminar-grounded synthesis in Deep Research Arena [140], and multi-source enterprise investigation in DRBench [1] confirm strong report drafting under fixed instructions, whereas end-to-end empirical replication across 2020 ICML papers in PaperBench reaches 21.0%21.0\% [128]. Within software and database execution, timed autonomy modeling places the 50%50\% completion horizon near 110110 human-equivalent minutes [73], autonomous completion across 175175 workplace tasks in TheAgentCompany reaches 30.0%30.0\% [170], and multi-dialect codebase SQL across 632632 workflows in Spider 2.0 drops to 21.3%21.3\% compared with 91.2%91.2\% on single-query Spider 1.0 [76]. Multi-turn and multi-period stress suites exhibit a consistent longitudinal degradation pattern: full-horizon 132-month survival across 1111 evaluated models in EnterpriseArena reaches 16.0%16.0\% [48], long-horizon inventory control destabilizes in Vending-Bench [7], CRM accuracy in CRMArena and CRMArena-Pro falls from <65.0%<65.0\% and 58.0%58.0\% single-turn to 35.0%35.0\% multi-turn [61, 62], and regulated finance or legal suites in BigFinanceBench [141], Finch [27], FinToolBench [92], FinMCP-Bench [208], and LegalAgentBench [81] remain confined to (A1,R1)(A\_{1},R\_{1}) analytical execution rather than (A3,R3)(A\_{3},R\_{3}) persistent institutional ownership.

#### 5.2 Self-Evolving Organization Benchmarks

To isolate genuine structural intelligence from cross-benchmark confounding, Table 3 compiles strictly paired within-study evaluations comparing adaptive topology, role, harness, and protocol systems against static baselines on identical workloads.

Table 3: Within-study paired comparisons of structural adaptation, orchestration regeneration, and runtime protocol systems against static baselines.

| System Study |
| Adapted Structure |
| Shared Evaluation Workload |
| Baseline |
| Evolved |
| Plane |
| DGM [195] |
| Codebase archive |
| SWE-bench Verified coding |
| 20.0%20.0\% |
| 50.0%50.0\% |
| (A2,R1)(A\_{2},R\_{1}) |
| DGM [195] |
| Codebase archive |
| Polyglot multilingual coding |
| 14.2%14.2\% |
| 30.7%30.7\% |
| (A2,R1)(A\_{2},R\_{1}) |
| TTE [91] |
| Executable tool bank |
| SciEvo (1,5901{,}590 science tasks) |
| Static set |
| 925925 tools |
| (A2,R1)(A\_{2},R\_{1}) |
| OpenDGO (GoAgent) [85] |
| Learned role graph |
| Six-domain parallel tasks |
| 54.5%54.5\% |
| 69.3%69.3\% |
| (A2,R1)(A\_{2},R\_{1}) |
| EAT [13] |
| Team roles + shared FS |
| FlashInfer (4747 GPU kernels) |
| 1.00×1.00× |
| 1.20×1.20× (76.6%76.6\%) |
| (A2,R1)(A\_{2},R\_{1}) |
| EAT [13] |
| Team roles + shared FS |
| RoboDojo held-out control |
| 55.355.3 |
| 62.162.1 |
| (A2,R1)(A\_{2},R\_{1}) |
| COS [56] |
| Orchestration script |
| BrowseComp web research |
| 87.28%87.28\% |
| 89.65%89.65\% |
| (A3,R1)(A\_{3},R\_{1}) |
| COS [56] |
| Orchestration script |
| FrontierScience-Research |
| 31.66%31.66\% |
| 53.33%53.33\% |
| (A3,R1)(A\_{3},R\_{1}) |
| SERO [44] |
| Contract-screened roles |
| Unseen test selection (6464 roles) |
| Fixed pool |
| 65.6%65.6\% (42/6442/64) |
| (A3,R1)(A\_{3},R\_{1}) |
| Relic [30] |
| Runtime protocols |
| Software contracts (360360 runs) |
| 14.06%14.06\% |
| 19.76%19.76\% |
| (A4,R1)(A\_{4},R\_{1}) |
| Relic [30] |
| Runtime protocols |
| CooperBench (469469 valid pairs) |
| Solo 55.3%55.3\% |
| 59.6%59.6\% (79.1%79.1\% all) |
| (A4,R1)(A\_{4},R\_{1}) |
| Relic [30] |
| Runtime protocols |
| Post-turnover newcomer transfer |
| 25.4%25.4\% |
| 41.2%41.2\% |
| (A4,R1)(A\_{4},R\_{1}) |
| Sapien [136] |
| Stateful call policy |
| AgentDojo hijack blocking |
| Allowlist |
| 93​–​95%93--95\% |
| (A3,R1)(A\_{3},R\_{1}) |
At the harness and tool layer, Darwinian codebase self-modification in DGM lifts SWE-bench resolution from 20.0%20.0\% to 50.0%50.0\% and Polyglot resolution from 14.2%14.2\% to 30.7%30.7\% [195], while Test-Time Tool Evolution synthesizes 925925 executable scientific tools across 1,5901{,}590 SciEvo tasks [91]. At the team restructuring layer, Evolving Agent Teams couples a stagnation supervisor with a persistent filesystem, outperforming baselines on 3636 of 4747 (76.6%76.6\%) FlashInfer production kernel workloads at 1.20×1.20× mean speedup (reaching 3.01×3.01× to 3.44×3.44× on KDA prefill kernels) and lifting RoboDojo held-out control from 55.355.3 to 62.162.1 [13], alongside roster refinement in EvoTeam [12], responsibility optimization in AMOD [165], and strategy distillation in MAGEO [160]. At the persistent institutional layer, regenerating executable orchestration scripts from failure traces in COS raises scientific orchestration accuracy on FrontierScience-Research by 21.6721.67 percentage points (31.66%31.66\% to 53.33%53.33\%) and BrowseComp accuracy from 87.28%87.28\% to 89.65%89.65\% [56]. Contract-screened role evolution in SERO sees 4242 of 6464 (65.6%65.6\%) retained roles actively selected on unseen evaluation tasks [44], while runtime protocol compilation in Relic raises 360-run software contract completion from 14.06%14.06\% to 19.76%19.76\% (+5.70+5.70 percentage points from rounded endpoints), solves 371371 of 469469 (79.1%79.1\%) valid CooperBench pairs, and nominally exceeds solo execution on paired same-model 47-pair subsets (28/47=59.6%28/47=59.6\% versus 26/47=55.3%26/47=55.3\%) [30].

#### 5.3 Component Ablation Studies

Isolating the causal drivers behind collective performance requires systematic single-factor ablations across communication topology, expert node placement, turnover memory binding, and repeated-trial horizon depth, plotted in Figure 4 and itemized row-by-row in Table 4.

Figure 4: Single-factor structural ablations and repeated-trial horizon decay. (a) Six-domain OpenDGO ablation comparing fixed topologies, learned graph generators, and expert node placements across sequential, parallel, and integrative dependency modes [85]. (b) Paired within-study protocol binding and evolution gains in Relic [30], COS [56], and DGM [195]. (c) Multi-trial passkpass\^{k} consistency decay and multi-step degradation in τ-bench [181], CRMArena-Pro [62], and EnterpriseArena [48].

Table 4: Single-factor structural ablations isolating graph topology, expert node placement under a fixed Tree graph, and post-turnover protocol binding representations.

| Ablation Factor |
| Evaluated Structural Condition |
| Sequential |
| Parallel |
| Integration |
| OpenDGO Fixed Graph |
| Fixed Tree hierarchy [85] |
| 62.6%62.6\% |
| – |
| – |
| OpenDGO Fixed Graph |
| Fixed Community graph [85] |
| – |
| 67.0%67.0\% |
| 66.9%66.9\% |
| OpenDGO Learned Graph |
| ARG-Designer sequential generator [85] |
| 63.9%63.9\% |
| – |
| – |
| OpenDGO Learned Graph |
| GoAgent parallel generator [85] |
| – |
| 69.3%69.3\% |
| – |
| OpenDGO Tree Placement |
| Centralized center expert node [85] |
| 67.7%67.7\% |
| – |
| – |
| OpenDGO Tree Placement |
| Peripheral edge expert node [85] |
| 60.2%60.2\% |
| – |
| – |
| OpenDGO Tree Placement |
| Distributed bridge expert node [85] |
| – |
| 54.5%54.5\% |
| 58.7%58.7\% |
| Relic Turnover Binding |
| Zero inherited protocol rule [30] |
| 25.4%25.4\% |
| – |
| – |
| Relic Turnover Binding |
| Passive readable natural-language rule [30] |
| 34.6%34.6\% |
| – |
| – |
| Relic Turnover Binding |
| Runtime-bound executable protocol [30] |
| 41.2%41.2\% |
| – |
| – |
Three causal principles follow directly from Figure 4 and Table 4. First, optimal communication topology depends strictly on task dependency mode: across six domains under shared backbones and token ceilings in OpenDGO, Fixed Tree leads fixed structures on sequential tasks at 62.6%62.6\%, Fixed Community leads fixed structures on parallel decomposition at 67.0%67.0\% and information integration at 66.9%66.9\%, and task-conditioned graph generators push sequential accuracy to 63.9%63.9\% (ARG-Designer) and parallel accuracy to 69.3%69.3\% (GoAgent) [85]. Furthermore, holding the Fixed Tree topology constant while moving the strongest domain expert from a peripheral edge node (60.2%60.2\%) to the central hub (67.7%67.7\%) yields a +7.5+7.5 percentage-point sequential gain, whereas distributed bridge placement scores 54.5%54.5\% on parallel tasks and 58.7%58.7\% on integrative tasks. Second, memory enforceability governs post-turnover continuity. In Relic’s fresh-member replacement trials (Figure 4b, sequential software delivery column in Table 4), onboarding newcomers with zero inherited protocol achieves 25.4%25.4\% behavioral compliance, passive readable text rules recover compliance to 34.6%34.6\% (+9.2+9.2 points), and executable runtime-bound protocols reach 41.2%41.2\% (+15.8+15.8 points) [30, 43]. Third, single-trial accuracy masks compounding multi-step fragility (Figure 4c), as correlated policy errors drive τ-bench retail pass8pass\^{8} below 25.0%25.0\% [181] and cap 132-month survival at 16.0%16.0\% [48].

These paired within-study ablations provide conditional mechanism demonstrations rather than a universal domain-invariant ranking. OpenDGO explicitly establishes that no single communication topology dominates across all applications, because preferred graphs shift with role assignment, input distribution, and dependency structure [85]. Similarly, FrontierScience-Research evaluates constrained rubric-graded scientific problems as a tractable proxy rather than full autonomous laboratory operation [56], and Relic’s strongest protocol-transfer measurements derive from structured software engineering benchmarks [30]. Throughout this synthesis, we therefore interpret within-study deltas as conditional demonstrations that structural adaptation matters under shared experimental conditions, reserving broader cross-domain generalizations for future longitudinal multi-surface evaluations (Table 8).

#### 5.4 Team Scaling Analysis

Scaling agent populations without sparse channel governance triggers diminishing or negative net returns, synthesized qualitatively and analytically in Figure 5.

Figure 5: Capability radar profile, stylized coordination-scaling sensitivity, and paired within-study empirical shifts. (a) Qualitative seven-dimensional capability profile across 𝐕org=(C,I,T,Q,S,E,H)V\_{org}=(C,I,T,Q,S,E,H) contrasting solitary agents, static pipelines, and self-evolving institutions. (b) Stylized analytical payoff curves Δ​J​(N,η) J(N,) from Equation (6) under illustrative parameters (Umax=32,λ=0.45,κcomm=0.85±0.20)(U_=32,=0.45,\_{comm}=0.85 0.20) showing how sparser channel density η shifts the interior optimum N⋆​(η)N^() rightward. (c) Strictly paired within-study baseline-to-outcome shifts separating structural adaptation gains (+2.37+2.37 to +30.0+30.0 percentage points) from complexity and multi-turn degradation cliffs (−23.0-23.0 to −69.9-69.9 percentage points).

Contrasting paradigm profiles across 𝐕orgV\_{org} (Figure 5a) clarifies why static pipelines modestly widen task coverage CC over solitary agents yet stagnate on turnover continuity TT, policy security SS, net economics EE, and supervision scalability HH. Under the non-calibrated didactic parameterization plotted in Figure 5b (Umax=32,λ=0.45U_=32,=0.45, with qualitative parameter-sensitivity band κcomm=0.85±0.20\_{comm}=0.85 0.20 rather than empirical confidence limits), the curves illustrate the qualitative structural consequence of imposing a quadratic synchronization penalty on a saturating specialization term rather than empirically fitted team-size prescriptions. Because ηcrit=33.88\_{crit}=33.88 lies above the normalized density domain η∈(0,1](0,1], all plotted curves inhabit the interior-optimum regime, and the schematic densities η∈{1.00,0.42,0.16}\{1.00,0.42,0.16\} illustrate how denser meshes (N⋆​(1.00)=4.31N^(1.00)=4.31, zero-payoff crossover Nzero​(1.00)=9.08N\_{zero}(1.00)=9.08) peak earlier than sparser topologies (N⋆​(0.42)=5.60N^(0.42)=5.60, N⋆​(0.16)=7.15N^(0.16)=7.15), providing qualitative intuition consistent with communication-pruning studies [171, 194, 189]. Finally, comparing paired within-study contrasts in Figure 5c avoids cross-benchmark pooling: evaluated structural adaptations yield +2.37+2.37 to +30.0+30.0 percentage-point point-estimate gains over static baselines (ranging from statistically decisive shifts on large or high-effect benchmarks to suggestive nominal gains on smaller subsets, as quantified via two-proportion difference intervals and grader-quality flags in Appendix B), whereas enterprise SQL complexity and multi-turn interaction induce −23.0-23.0 to −69.9-69.9 percentage-point drops, pinpointing longitudinal state continuity as a central open challenge.

### 6 Evaluation Framework

#### 6.1 Seven-Dimensional Capability Metrics

Because scalar accuracy masks catastrophic governance violations, turnover fragility, and unsustainable supervision labor, we evaluate every autonomous or self-evolving agent institution using an explicit seven-dimensional capability vector:

| 𝐕org=(C,I,T,Q,S,E,H),V\_{org}=(C,I,T,Q,S,E,H), |
| (9) |
where CC denotes functional and structural coverage across target workflows and roles, II denotes organizational independence in member selection, role allocation, and routine execution within a declared mandate, TT denotes temporal and cross-turnover continuity across asynchronous sessions and member replacements, QQ denotes multi-trial operational reliability (passkpass\^{k}, worst-decile floor, and post-revision stability), SS denotes security and policy compliance against authority escalation, memory poisoning, and internal data leakage, EE denotes net economic productivity measured per validated outcome after compute, coordination, reorganization, and rework costs, and HH denotes human oversight tractability measured via intervention minutes mhm\_{h}, pre-commit escalation lead time, and independent trajectory replay fidelity.

Table 5: Coverage of the seven-dimensional capability vector 𝐕orgV\_{org} across twelve benchmark families. D denotes direct state or metric evaluation, P denotes partial proxy evaluation, and N denotes unmeasured coverage.

| Benchmark Suite Family |
| CC |
| II |
| TT |
| QQ |
| SS |
| EE |
| HH |
| Occupational deliverables [112, 86, 156] |
| D |
| P |
| N |
| P |
| N |
| P |
| P |
| Enterprise workplace sandboxes [170, 138] |
| P |
| D |
| P |
| P |
| N |
| P |
| N |
| Web, desktop, terminal workspaces [207, 167, 98, 132] |
| P |
| D |
| P |
| P |
| N |
| N |
| N |
| Policy-constrained business tools [181, 61, 62, 90] |
| P |
| D |
| P |
| D |
| P |
| N |
| P |
| MCP ecosystems, domain tools [153, 95, 92, 141] |
| P |
| D |
| N |
| P |
| P |
| P |
| N |
| Multi-month strategic simulators [7, 51, 198, 48] |
| P |
| D |
| D |
| P |
| N |
| P |
| N |
| Extended workflows, agent memory [146, 83, 172, 152] |
| N |
| P |
| D |
| P |
| P |
| N |
| N |
| Continuous software collectives [209, 96, 25] |
| P |
| P |
| D |
| P |
| N |
| P |
| N |
| Team formation, topology design [16, 85, 165, 12] |
| P |
| P |
| N |
| P |
| N |
| P |
| N |
| Cross-roster memory transfer [163, 30, 43] |
| P |
| P |
| D |
| P |
| P |
| P |
| N |
| Coordination failure diagnostics [15, 202, 186] |
| P |
| P |
| P |
| D |
| P |
| N |
| P |
| Adversarial policy, harm suites [24, 33, 72, 42, 192] |
| N |
| P |
| P |
| P |
| D |
| N |
| P |
The seven components of 𝐕orgV\_{org} are never collapsed into an unweighted mean because safety SS, fault recovery within QQ, capability containment within II, and trajectory traceability within HH act as non-compensatory hard gates. Mapping twelve representative benchmark families onto 𝐕orgV\_{org} in Table 5 exposes a clear structural fragmentation across current evaluation practice. Occupational and workspace suites measure task breadth CC and single-session execution II, multi-month commercial simulators such as Vending-Bench [7], YC-Bench [51], RetailBench [198], EnterpriseArena [48], TaskWeave [209], and TheBotCompany [96] probe temporal persistence TT inside closed simulators, and dedicated security suites such as AgentDojo [24], CI-Work [42], OS-Harm [72], and Owner-Harm [192] isolate policy compliance SS while calibrating automated judge agreement against human labels. Yet no single existing benchmark evaluates all seven dimensions simultaneously under adaptive reorganization and real operational costs [2].

#### 6.2 Four-Stage Deployment Testing

Bridging offline laboratory benchmarks (R1)(R\_{1}) and dependable institutional deployment (R3​–​R4)(R\_{3}--R\_{4}) requires progressive operational qualification across four risk-gated stages, beginning from a preregistered institutional specification of target workflows 𝒲W, candidate agent pool, authority tier ρ, human supervision ceiling mhm\_{h}, and external commit boundaries.

In the first stage, versioned sandbox qualification evaluates autonomous team formation and multi-trial workflow execution at k≥8k≥ 8 under injected tool outages, stale shared records, adversarial inputs, and permission variants, comparing automatically formed institutions against strong solitary agents and fixed-topology baselines under identical model backbones and compute quotas. In the second stage, accelerated event-driven simulation introduces asynchronous external arrivals, conflicting concurrent updates, cross-session pauses, and scheduled roster replacements Δ​M>0 M>0. Every candidate structural mutation Δ​𝒮t\_{t} proposed by the institution is versioned and tested on held-out task distributions 𝒫nextP\_{next} to detect overfitting or negative cross-workflow transfer. Within these first two stages, counterfactual turnover experiments compare intact teams against replacement newcomers onboarding with zero inherited records, passive text summaries, or runtime-enforced protocols [43, 30].

In the third stage, shadow operation connects the institution to live organizational event streams in read-and-propose mode (ρ=ρread)(=\_{read}) while human operators or legacy production software retain execution authority, surfacing real-world data drift, ambiguous requests, and true human review burden without external side effects. In the fourth stage, permission-limited live pilots grant short-lived capability tokens for reversible actions (ρ=ρrev)(=\_{rev}) over a 30-to-90-day operating window, while requiring independent human sign-off for irreversible external commitments or governance-touching structural edits. Advancing from any stage to the next requires clearing all four hard gates on safety compliance, state recovery, authority containment, and independent log replay. Failing any gate automatically demotes the affected workflow or structural revision to its prior authority tier and triggers targeted rollback without invalidating unaffected institutional modules.

### 7 Future Research Directions

#### 7.1 Long-Horizon State Persistence

Advancing beyond single-session simulators requires institutional runtimes that preserve coherent identity and authoritative state across weeks of asynchronous operation. While multi-million-token and multi-year simulators expose compounding resource drift [7, 51, 198, 48], real institutions operate across fragmented repositories, databases, communication threads, and asynchronous external callbacks rather than one continuous context buffer. Future runtimes must decouple institutional identity from active model processes through event-driven suspension, cryptographic state checkpointing, automatic capability renewal upon wakeup, and transactional reconciliation across external systems of record. Systematic multi-turnover stress tests, replacing entire agent cohorts sequentially so zero original participants remain, will establish whether institutional competence genuinely resides in durable state Σt\_{t} and compiled protocols Πt\_{t} rather than transient private prompts [14, 30].

#### 7.2 Safe Structural Self-Modification

Self-evolving institutions need principled causal diagnostics before rewriting their own structure. When a collective workflow fails, indiscriminate graph rewiring or role proliferation often amplifies token overhead without resolving the underlying tool defect or specification ambiguity. Future self-evolution engines should integrate counterfactual fault attribution to pinpoint whether a failure originated in an underpowered model backbone, a missing role boundary, a congested communication topology, or a stale collaboration rule, alongside structural retirement mechanisms that prune obsolete protocols when domain distributions shift [97, 113]. At the security boundary, self-modification must defend against multi-hop authority laundering and covert inter-agent collusion. Extending stateful sequence policies such as Sapien [136] to detect steganographic or cross-agent credential leakage such as Covert Assistance [3] across structural revisions remains a high-priority frontier.

#### 7.3 Cost-Effective Organization Design

Demonstrating higher task completion does not guarantee positive economic value if reorganization multiplies inference tokens, verification passes, and human review minutes. Recent generalization analyses reveal that repeatedly rewritten agent skills frequently overfit training tasks while failing to transfer to held-out domains, whereas compact targeted revisions generalize more reliably [113]. Future research must establish rigorous organizational economics grounded in Equation (5), measuring total cost per validated outcome across multiple operating cycles against both strong solitary foundation models [171] and conservative institutions that preserve stable routines unless statistical gains exceed switching costs. Modeling human attention mhm\_{h} as a scarce, burst-constrained resource will likewise drive user interfaces that compress multi-agent trajectories into concise pre-commitment impact diffs rather than overwhelming supervisors with raw trace logs [8].

#### 7.4 Standardized Organization Benchmarks

Realizing repeatable science for Organizational AGI depends on three community-wide infrastructure pillars. First, open multi-workflow testbeds should couple realistic functional workloads in software, scientific discovery, and enterprise operations with controllable organizational perturbations including sudden member dropouts, schema drift, tool outages, and mid-project objective shifts under shared compute ceilings. Second, portable declarative schemas for institutional structure 𝒪tO\_{t} should record role contracts, capability grants, communication topologies, protocol triggers, and revision lineages in a framework-agnostic format supporting deterministic historical replay. Third, standardized reporting ledgers should report counterfactual turnover retention, negative cross-task transfer, and net coordination payoff alongside task accuracy, enabling cumulative comparison across academic and industrial architectures.

### 8 Conclusion

Scaling standalone foundation models will never by itself yield an enduring organization. An individual agent capable of writing code or drafting analytical reports can still belong to a fragile collective that corrupts shared records, stalls on cross-role handoffs, and loses working teamwork habits whenever a single member is replaced. Extending organization-centered multi-agent design into the foundation-model era, this paper has formulated Organizational AGI as a unifying theoretical and systems framework, shifting the long-term target of general intelligence toward persistent, self-evolving agent organizations whose collective capabilities, three-tier organizational memory, executable teamwork rules, and safety controls are designed to outlive individual agent instances. Grounded in a quantitative cross-system analysis across 210 agent architectures and benchmarks, we defined five organizational work levels, mapped collective systems across a two-axis Autonomy–Assurance (Ai,Rj)(A\_{i},R\_{j}) maturity framework, specified a four-module reference system architecture spanning Collective Cognition, Environment Execution, Organization Coordination, and Safety Governance, and established a cost-benefit self-evolution objective requiring structural updates to earn back their communication and human review costs.

Paired within-study comparisons across domain benchmarks and adaptive collectives show that core mechanisms of organizational structure already deliver measurable gains under shared experimental conditions, even though no integrated system yet satisfies all seven capability dimensions across multi-year operational horizons. Aligning communication graphs and coordinator placement with task dependencies (54.5%54.5\% to 69.3%69.3\% parallel graph accuracy and 60.2%60.2\% to 67.7%67.7\% central coordinator placement in OpenDGO), rewriting executable coordination logic (31.66%31.66\% to 53.33%53.33\% on FrontierScience-Research in COS), filtering evolved roles through explicit contracts (65.6%65.6\% unseen-task reuse in SERO), and converting past collaboration mistakes into executable runtime teamwork rules (25.4%25.4\% to 41.2%41.2\% post-replacement accuracy in Relic) yield repeatable improvements over static pipelines, while steep multi-turn reliability drops and 16.0%16.0\% multi-year simulation survival define the scientific frontier ahead. Building toward Organizational AGI means engineering accountable, self-evolving agent organizations that know when to restructure, how to preserve tested operational knowledge across generations of members, and when to keep working routines intact.

### Appendix A Mathematical Proofs

Table 6 provides a complete dictionary of all mathematical symbols used across the main text and figures. Below we establish rigorous proofs and boundary regimes for weakest-link serial workflow attenuation and coordination-constrained optimal population size.

Table 6: Summary of mathematical notation across institutional formulation, runtime modules, and evaluation.

| Symbol |
| Formal Definition |
| 𝒰1≺⋯≺𝒰5,σ⁡(𝒰k)U\_{1}\_{5},(U\_{k}) |
| Five nested work units ordered by strict Pareto dominance on σ⁡(𝒰k)=(dtemp,dcoord,drule)(U\_{k})=(d\_{temp},d\_{coord},d\_{rule}) |
| 𝒪tO\_{t} |
| Institutional configuration tuple ⟨ℳt,ℛt,𝒢t,Σt,Πt,Γt⟩\_{t},R\_{t},G\_{t},\_{t},\_{t},\_{t} at discrete step t∈ℕt{N} |
| ℳt,NtM\_{t},N\_{t} |
| Active roster of participating agent instances {m1,…,mNt}\{m\_{1},,m\_{N\_{t} }\} and population size NtN\_{t} |
| ℛt,KtR\_{t},K\_{t} |
| Institutional role set {r1,…,rKt}\{r\_{1},,r\_{K\_{t} }\} defining responsibilities and tool permissions |
| 𝒢t,ℰt,ℰ¯t,ψtG\_{t},E\_{t},{E}\_{t},\_{t} |
| Directed role graph ℰtE\_{t}, active unordered bilateral channels ℰ¯t{E}\_{t}, and assignment ψt\_{t} |
| Σt,vt\_{t},v\_{t} |
| Versioned shared operational task state and monotonic state version counter vt∈ℕv\_{t}{N} |
| Πt,π(v)\_{t},\^{(v)} |
| Persistent institutional protocol bank and version-vv runtime-enforced collaboration rule |
| Γt,𝔊t,gt\_{t},{G}\_{t},g\_{t} |
| Binary governance operator Γt∈{0,1}\_{t}\{0,1\}, feasible role graph set 𝔊t{G}\_{t}, and commit indicator gtg\_{t} |
| (Ai,Rj),Ω(A\_{i},R\_{j}), |
| Autonomy–Assurance coordinates (A0​–​A4,R0​–​R4)(A\_{0}--A\_{4},R\_{0}--R\_{4}) and operating context tuple Ω |
| 𝒲,𝒟t,ρ,τ,mh,Δ​MW,D\_{t},,,m\_{h}, M |
| Workflow family, dependency graph, authority tier, horizon, human minutes, turnover count |
| Eℓ,Hℓ,ℓ+1,ℱℓE\_{ℓ},H\_{ℓ,ℓ+1},F\_{ℓ} |
| Stage-ℓℓ success event, handoff validity event, and intact prefix event through stage ℓℓ |
| pℓ,ηℓ,ℓ+1,Qchain,Rkp\_{ℓ},\_{ℓ,ℓ+1},Q\_{chain},R\_{k} |
| Conditional stage reliability, conditional handoff fidelity, single-run and kk-trial reliability |
| ℋi​jH\_{ij} |
| Schema-checked handoff packet ⟨id,vt,ϕpre,ϕpost⟩,v\_{t},\_{pre},\_{post} from role rir\_{i} to role rjr\_{j} |
| 𝒮t,Δ​𝒮t,Δ​JS\_{t},\_{t}, J |
| Mutable structure (ℛt,𝒢t,Πt)(R\_{t},G\_{t},\_{t}), candidate structural edit, and expected net utility payoff |
| η,ηcrit,ηmax​(N),\_{crit},_(N) |
| Bilateral channel density η and continuous or discrete density thresholds |
| Umax,λ,κcommU_,,\_{comm} |
| Asymptotic specialization ceiling UmaxU_, complementarity rate λ, unit cost κcomm\_{comm} |
| 𝐕orgV\_{org} |
| Seven-dimensional capability vector (C,I,T,Q,S,E,H)(C,I,T,Q,S,E,H) |

#### Proposition 1 (Weakest-Link Cascade Attenuation and Multi-Trial Sensitivity).

Consider an institutional workflow comprising L≥2L≥ 2 serially dependent critical stages on a probability space (Ξ,𝒜,ℙ)(,A,{P}). Let Eℓ∈𝒜E\_{ℓ}A denote valid completion of stage ℓℓ, let Hℓ,ℓ+1∈𝒜H\_{ℓ,ℓ+1}A denote intact state handoff from stage ℓℓ to stage ℓ+1ℓ+1, and define intact prefix events recursively by ℱ1=E1F\_{1}=E\_{1} and ℱℓ+1=ℱℓ∩Hℓ,ℓ+1∩Eℓ+1F\_{ℓ+1}=F\_{ℓ} H\_{ℓ,ℓ+1} E\_{ℓ+1} for 1≤ℓ≤L−11≤ℓ≤ L-1. Assume ℙ⁡(ℱℓ∩Hℓ,ℓ+1)>0{P}(F\_{ℓ} H\_{ℓ,ℓ+1})>0 for all 1≤ℓ≤L−11≤ℓ≤ L-1, and define conditional reliabilities p1=ℙ⁡(E1)∈(0,1]p\_{1}={P}(E\_{1})(0,1], ηℓ,ℓ+1=ℙ⁡(Hℓ,ℓ+1∣ℱℓ)∈(0,1]\_{ℓ,ℓ+1}={P}(H\_{ℓ,ℓ+1}F\_{ℓ})(0,1], and pℓ+1=ℙ⁡(Eℓ+1∣ℱℓ∩Hℓ,ℓ+1)∈(0,1]p\_{ℓ+1}={P}(E\_{ℓ+1}F\_{ℓ} H\_{ℓ,ℓ+1})(0,1] for 1≤ℓ≤L−11≤ℓ≤ L-1. Setting pmin=min1≤ℓ≤L⁡pℓp_=\_{1≤ℓ≤ L}p\_{ℓ} and geometric-mean handoff fidelity η¯=(η1,2η2,3⋯ηL−1,L)1/(L−1)=(\_{1,2}\_{2,3}s\_{L-1,L})\^{1/(L-1)}, exact end-to-end completion probability Qchain=ℙ⁡(ℱL)Q\_{chain}={P}(F\_{L}) satisfies:

| Qchain=(p1p2⋯pL)(η1,2η2,3⋯ηL−1,L)≤pmin⋅η¯L−1≤pmin.Q\_{chain}=(p\_{1}p\_{2}s p\_{L})(\_{1,2}\_{2,3}s\_{L-1,L})≤p_\^{L-1}≤p_. |
| (10) |
Furthermore, across k∈ℕ+k{N}\_{+} independent and identically distributed workflow executions, the kk-trial all-pass reliability Rk=(Qchain)kR\_{k}=(Q\_{chain})\^{k} satisfies:

| Rk=(Qchain)k≤(pmin)k⋅η¯k⁡(L−1).R\_{k}=(Q\_{chain})\^{k}≤(p_)\^{k}\^{k(L-1)}. |
| (11) |

#### Proof.

Applying the conditional probability chain rule recursively to ℱℓ+1=(ℱℓ∩Hℓ,ℓ+1)∩Eℓ+1F\_{ℓ+1}=(F\_{ℓ} H\_{ℓ,ℓ+1}) E\_{ℓ+1} yields ℙ⁡(ℱℓ+1)=ℙ⁡(ℱℓ)​ℙ​(Hℓ,ℓ+1∣ℱℓ)​ℙ​(Eℓ+1∣ℱℓ∩Hℓ,ℓ+1)=ℙ⁡(ℱℓ)​ηℓ,ℓ+1​pℓ+1{P}(F\_{ℓ+1})={P}(F\_{ℓ}){P}(H\_{ℓ,ℓ+1}F\_{ℓ}){P}(E\_{ℓ+1}F\_{ℓ} H\_{ℓ,ℓ+1})={P}(F\_{ℓ})\_{ℓ,ℓ+1}p\_{ℓ+1} without requiring unconditionally independent stages. Unrolling from ℓ=1ℓ=1 to L−1L-1 with ℙ⁡(ℱ1)=p1{P}(F\_{1})=p\_{1} gives the exact factorization Qchain=(p1p2⋯pL)(η1,2η2,3⋯ηL−1,L)Q\_{chain}=(p\_{1}p\_{2}s p\_{L})(\_{1,2}\_{2,3}s\_{L-1,L}). Choose an index ℓ⋆∈{1,…,L}ℓ^\{1,,L\} attaining the minimum so pℓ⋆=pmin=min1≤ℓ≤L⁡pℓp\_{ℓ^}=p_=\_{1≤ℓ≤ L}p\_{ℓ}. Because every other conditional probability satisfies 0<pℓ≤10<p\_{ℓ}≤ 1 for ℓ≠ℓ⋆ℓℓ^, multiplying pminp_ by L−1L-1 factors in (0,1](0,1] yields p1p2⋯pL≤pmin⋅1L−1=pminp\_{1}p\_{2}s p\_{L}≤ p_ 1\^{L-1}=p_. By definition of η¯∈(0,1](0,1], η1,2η2,3⋯ηL−1,L=η¯L−1≤1\_{1,2}\_{2,3}s\_{L-1,L}=\^{L-1}≤ 1, proving Qchain≤pmin⋅η¯L−1≤pminQ\_{chain}≤ p_\^{L-1}≤ p_ in Equation (10). Since x↦xkx x\^{k} is strictly increasing on [0,1][0,1] for k≥1k≥ 1, raising Equation (10) to power kk across kk i.i.d. trials yields Equation (11).
∎

#### Proposition 2 (Continuous and Discrete Team-Size Thresholds Under Coordination Overhead).

Consider the stylized net organizational payoff function Δ​J​(N,η)=Umax​[1−exp⁡(−λ⁡(N−1))]−0.5​κcomm​η​N​(N−1) J(N,)=U_[1-(-(N-1))]-0.5\_{comm} N(N-1) with parameters Umax,λ,κcomm>0U_,,\_{comm}>0, bilateral channel density η∈(0,1](0,1], continuous marginal threshold ηcrit=2​λ​Umax/κcomm\_{crit}=2 U_/\_{comm}, and discrete team threshold ηmax​(N)=2​Umax​[1−exp⁡(−λ⁡(N−1))]/[κcomm​N​(N−1)]_(N)=2U_[1-(-(N-1))]/[\_{comm}N(N-1)] for integer N≥2N≥ 2. Then:
(i) On continuous domain N∈[1,∞)N[1,fty), Δ​J​(N,η) J(N,) is strictly concave in NN and satisfies limN→∞Δ​J​(N,η)=−∞\_{Nfty} J(N,)=-fty.
(ii) If η≥ηcrit≥\_{crit}, continuous marginal payoff at N=1N=1 satisfies ∂Δ​J/∂N|N=1≤0 J/ N|\_{N=1}≤ 0, so the unique maximizer on [1,∞)[1,fty) is the solitary boundary N⋆​(η)=1N^()=1 with Δ​J​(1,η)=0 J(1,)=0.
(iii) If 0<η<ηcrit0<<\_{crit}, continuous marginal payoff at N=1N=1 satisfies ∂Δ​J/∂N|N=1>0 J/ N|\_{N=1}>0, so there exists a unique continuous interior maximizer N⋆​(η)>1N^()>1 solving λ​Umax​exp⁡(−λ⁡(N⋆−1))=0.5​κcomm​η​(2​N⋆−1) U_(-(N^-1))=0.5\_{comm}(2N^-1) with d​N⋆​(η)/d​η<0dN^()/d<0.
(iv) For any discrete integer population N∈{2,3,…}N\{2,3,\}, net multi-agent gain is strictly positive (Δ​J​(N,η)>0 J(N,)>0) if and only if η<ηmax​(N)<_(N).

#### Proof.

Differentiating Δ​J​(N,η) J(N,) once and twice with respect to continuous N∈[1,∞)N[1,fty) yields:

| ∂NΔ​J=λ​Umax​exp⁡(−λ⁡(N−1))−0.5​κcomm​η​(2​N−1),∂N​N2Δ​J=−λ2​Umax​exp⁡(−λ⁡(N−1))−κcomm​η<0.\_{N} J= U_(-(N-1))-0.5\_{comm}(2N-1),\_{NN}\^{2} J=-\^{2}U_(-(N-1))-\_{comm}<0. |
| (12) |
Strict negativity of ∂2Δ​J/∂N2\^{2} J/ N\^{2} on [1,∞)[1,fty) establishes strict concavity, while the quadratic penalty −0.5​κcomm​η​N​(N−1)-0.5\_{comm} N(N-1) dominates the finite ceiling UmaxU_, proving (i). Evaluating ∂Δ​J/∂N J/ N at N=1N=1 yields λ​Umax−0.5​κcomm​η U_-0.5\_{comm}, which is non-positive iff η≥ηcrit≥\_{crit} (establishing boundary optimum N⋆​(η)=1N^()=1 in (ii)) and strictly positive iff 0<η<ηcrit0<<\_{crit}, guaranteeing a unique root N⋆​(η)∈(1,∞)N^()(1,fty) by continuity and monotonicity of ∂Δ​J/∂N J/ N toward −∞-fty. Implicit differentiation on (0,ηcrit)(0,\_{crit}) gives:

| dN⋆(η)/dη=−[ 0.5κcomm(2N⋆−1)]/[λ2Umaxexp(−λ(N⋆−1))+κcommη]<0,dN^()/d=-[0.5\_{comm}(2N^-1)]/[\^{2}U_(-(N^-1))+\_{comm}]<0, |
| (13) |
since 2​N⋆−1>1>02N^-1>1>0, proving (iii). Finally, for integer N≥2N≥ 2, rearranging Umax​[1−exp⁡(−λ⁡(N−1))]−0.5​κcomm​η​N​(N−1)>0U_[1-(-(N-1))]-0.5\_{comm} N(N-1)>0 directly yields η<2​Umax​[1−exp⁡(−λ⁡(N−1))]/[κcomm​N​(N−1)]=ηmax​(N)<2U_[1-(-(N-1))]/[\_{comm}N(N-1)]=_(N), proving (iv). Under the illustrative Figure 5b parameters (Umax=32,λ=0.45,κcomm=0.85)(U_=32,=0.45,\_{comm}=0.85), ηcrit=33.88\_{crit}=33.88 and ηmax​(2)=13.64_(2)=13.64, giving continuous peaks N⋆​(1.00)=4.31N^(1.00)=4.31 (zero-crossing Nzero​(1.00)=9.08N\_{zero}(1.00)=9.08), N⋆​(0.42)=5.60N^(0.42)=5.60, and N⋆​(0.16)=7.15N^(0.16)=7.15.
∎

### Appendix B Detailed Benchmark Summary Tables

To keep the main text focused on core architectural principles while preserving statistical precision, difference uncertainty, and study-quality appraisal, Table 7, Table 8, and Table 9 compile paradigm boundaries, exact denominators with two-decimal 95%95\% Wilson and Newcombe–Wilson intervals plus publication and grader-validity classifications, and reference governance specifications. Across count-based headline proportions, uncorrected 95%95\% Wilson score intervals (z=1.96z=1.96) and conservative Newcombe–Wilson two-proportion difference intervals distinguish well-powered effects from small-sample nominal shifts: COS FrontierScience-Research (arXiv preprint, 6060-item LLM-rubric judge) rises from 19/60=31.67%19/60=31.67\% (95%95\% Wilson CI [21.31%,44.23%][21.31\%,44.23\%]) to 32/60=53.33%32/60=53.33\% ([40.89%,65.37%][40.89\%,65.37\%], difference +21.67+21.67 pp with 95%95\% Newcombe–Wilson CI [+3.98,+37.55][+3.98,+37.55] pp), while COS BrowseComp (1,2661{,}266 items) moves from 87.28%87.28\% to 89.65%89.65\% (+2.37+2.37 pp, independent CI [−0.12,+4.87][-0.12,+4.87] pp). SERO (peer-reviewed EMNLP Findings, programmatic selection) retains 42/64=65.62%42/64=65.62\% ([53.41%,76.07%][53.41\%,76.07\%]) active unseen-task roles, and EAT (arXiv technical report, hardware kernel timing) wins 36/47=76.60%36/47=76.60\% ([62.78%,86.40%][62.78\%,86.40\%]) FlashInfer workloads. In Relic (arXiv technical report, programmatic software tests), full CooperBench completion reaches 371/469=79.10%371/469=79.10\% ([75.20%,82.54%][75.20\%,82.54\%]), post-turnover executable protocols (41.2%41.2\%) exceed readable text rules (34.6%34.6\%) by +6.5+6.5 pp (published paired 95%95\% CI [+0.7,+15.6][+0.7,+15.6] pp) and zero-protocol newcomers (25.4%25.4\%) by +15.8+15.8 pp, whereas the small same-model 47-pair subset (28/47=59.57%28/47=59.57\% [45.34%,72.36%][45.34\%,72.36\%] versus solo 26/47=55.32%26/47=55.32\% [41.25%,68.59%][41.25\%,68.59\%], independent difference CI [−15.20,+23.27][-15.20,+23.27] pp) represents a nominal point exceedance rather than an independently significant margin. Among functional suites, TheAgentCompany completes 53/175=30.29%53/175=30.29\% ([23.97%,37.46%][23.97\%,37.46\%], rounded to 30.0%30.0\% in source summary), Spider 2.0 resolves 135/632=21.36%135/632=21.36\% ([18.34%,24.72%][18.34\%,24.72\%]), and Finch passes 66/172=38.37%66/172=38.37\% ([31.43%,45.82%][31.43\%,45.82\%]).

Table 7: Conceptual boundaries distinguishing foundation-model autonomous agent institutions from classical and contemporary paradigms.

| Paradigm Category |
| Structural Distinction Relative to Organizational AGI Institutions |
| Solitary foundation agent |
| Optimizes single-model reasoning, memory, and tools without role division, shared institutional state, or member handoffs. |
| Classical symbolic OCMAS |
| Formalizes roles, deontic rules, and self-design [36, 55] over closed predicates, lacking open-ended LLM tool action, hallucination-resistant memory, and prompt-hijack governance. |
| Static LLM MAS pipeline |
| Wires prompted personas along fixed graphs without persistent cross-cycle memory, turnover transfer, or zero-trust capability tokens. |
| Deterministic workflow DAG |
| Executes predefined state transitions without delegated agent autonomy, dynamic topology synthesis, or learned protocol compilation. |
| Hybrid human-machine team |
| Studies mixed human-AI team cognition, whereas Organizational AGI targets agent-constituted institutions under human constitutional oversight. |
| Single-owner agentic firm |
| Instantiates an autonomous institution around commercial workflows directed by a single human entrepreneur or principal. |
Table 8: Extended study-level quantitative ledger detailing exact denominators, metric families, evaluated configurations, and statistical comparability notes.

| Benchmark or Study |
| Exact Scale (nn) |
| Metric Family & Setup |
| Reported Outcome & Uncertainty Range |
| DRBench [1] |
| n=100n=100 tasks |
| Enterprise report rubric (1010 domains) |
| Qualitative + rubric synthesis across web, mail, files |
| GDPval [112] |
| n=220n=220 gold tasks |
| Blinded expert preference (4444 jobs) |
| Near-expert single-assignment deliverable parity |
| PaperBench [128] |
| n=20n=20 ICML papers |
| Continuous replication rubric score |
| 21.0%21.0\% mean rubric score (small-nn high-cost tasks) |
| METR Horizon [73] |
| Multi-suite tasks |
| Logistic 50%50\% duration regression |
| o3 50%50\% horizon ≈110 110 min (parametric curve fit) |
| TheAgentCompany [170] |
| n=175n=175 tasks |
| Binary task completion (53/17553/175) |
| 30.0%30.0\% (95%95\% Wilson CI: [23.97%,37.46%][23.97\%,37.46\%], Peer, auto) |
| Spider 2.0 [76] |
| n=632n=632 workflows |
| Exact SQL execution (135/632135/632) |
| 21.3%21.3\% (95%95\% Wilson CI: [18.34%,24.72%][18.34\%,24.72\%], Peer, auto) |
| EnterpriseArena [48] |
| 132132-mo, 1111 models |
| Multi-period survival proportion |
| 16.0%16.0\% pooled survival rate across model runs |
| τ-bench [181] |
| n=115n=115 retail tasks |
| kk-trial all-pass passkpass\^{k} (k=1..8k=1..8) |
| pass1<50.0%pass\^{1}<50.0\%, pass8<25.0%pass\^{8}<25.0\% multi-trial metric |
| CRMArena-Pro [62] |
| 2525 CRM objects |
| Single-turn vs. multi-turn state match |
| 58.0%58.0\% single-turn drops to 35.0%35.0\% multi-turn |
| BigFinanceBench [141] |
| n=928n=928 (36,24136{,}241 pts) |
| Weighted rubric share |
| 58.8%58.8\% top rubric score across 928928 tasks |
| Finch [27] |
| n=172n=172 (384384 tasks) |
| Human-graded workflow pass (66/17266/172) |
| 38.4%38.4\% (95%95\% Wilson CI: [31.43%,45.82%][31.43\%,45.82\%], Human rubric) |
| OpenDGO [85] |
| 66 domains, 99 graphs |
| Paired topology & placement accuracy |
| Tree 62.6%62.6\% seq, GoAgent 69.3%69.3\% par, hub 67.7%67.7\% |
| COS [56] |
| FrontierScience + Browse |
| Paired script regeneration delta |
| 31.66%→53.33%31.66\% 53.33\% (Δ [+3.98,+37.55][+3.98,+37.55]), LLM-judge |
| SERO [44] |
| n=64n=64 retained roles |
| Unseen-task active selection (42/6442/64) |
| 65.6%65.6\% (95%95\% Wilson CI: [53.41%,76.07%][53.41\%,76.07\%], Peer, auto) |
| EAT [13] |
| n=47n=47 GPU kernels |
| Production kernel win count (36/4736/47) |
| 76.6%76.6\% (95%95\% Wilson CI: [62.78%,86.40%][62.78\%,86.40\%], Preprint, HW) |
| Relic [30] |
| 360360 runs, 469469 pairs |
| Delivery, CooperBench & turnover CIs |
| Delivery 14.06%→19.76%14.06\% 19.76\%, CooperBench 371/469=79.1%371/469=79.1\% (CI [75.20%,82.54%][75.20\%,82.54\%]), turnover 25.4%→41.2%25.4\% 41.2\% |
Table 9: Reference runtime governance specification matrix detailing target enforcement loci, design invariants, and residual vulnerabilities awaiting full staged qualification.

| Governance Domain |
| Reference Enforcement Locus |
| Target Invariant & Residual Qualification Risk |
| Role authorization |
| Capability token checked at resource gateway [121, 102] |
| Restricts calls to assigned role and expiry, while semantically flawed arguments within permitted tools remain possible. |
| Execution mediation |
| Commitment mediator and sequence policy [37, 136] |
| Blocks 93​–​95%93--95\% of AgentDojo hijacks in component tests, contingent on complete sequence rules. |
| State & memory |
| Schema write gates and version locks [200, 21] |
| Mitigates memory poisoning and stale overwrites, while external disclosures remain irreversible. |
| Secret brokerage |
| Out-of-prompt handle vault and log scrubber [17, 38] |
| Prevents raw secret leakage into agent context, concentrating trust in broker availability. |
| Traceable history |
| Append-only Merkle log of diffs and grants [197] |
| Supports deterministic post-incident replay provided host storage remains untampered. |
| Structural evolution |
| Contract gate, held-out payoff filter, rollback [44, 28] |
| Rejects permission-widening edits and rolls back sandbox state, awaiting multi-cycle live pilots. |
| Human corrigibility |
| Pre-commit diff gate and subgraph freeze [8, 135] |
| Preserves operator override before ρirrev\_{irrev} commits, constrained by human review bandwidth. |

### Appendix C Dataset Selection Protocol

To construct an unbiased empirical dataset for cross-system quantitative meta-analysis directly inspectable from this standalone paper, we executed a structured multi-index retrieval and dual-evaluator eligibility protocol across six technical repositories through December 10, 2026 [10, 88]. Table 10 reports the exact Boolean search expressions, date windows, language and document filters, and initial retrieved record counts for each source. Foundational organizational science and classical organization-centered multi-agent theory were searched from January 1, 1990 through December 10, 2026, while foundation-model agent architectures, tool protocols, runtime security defenses, and workspace benchmarks were searched from January 1, 2022 through December 10, 2026.

Table 10: Database-specific Boolean search strings, temporal windows, applied filters, and initial record yields executed through December 10, 2026.

| Scholarly Source |
| Date Window |
| Exact Boolean Query Structure & Applied Filters |
| Records |
| Semantic Scholar |
| 1990–2026 |
| ("multi-agent" OR "autonomous agents" OR "organizational") AND ("role" OR "topology" OR "memory" OR "governance" OR "turnover") [CS, English] |
| 346346 |
| arXiv (cs.AI, cs.MA, cs.CL, cs.CR, cs.SE) |
| 2022–2026 |
| abs:("multi-agent" OR "agentic" OR "self-evolving") AND abs:("orchestration" OR "workflow" OR "protocol" OR "benchmark" OR "security") |
| 392392 |
| ACL Anthology |
| 2022–2026 |
| ("agent" OR "multi-agent") AND ("planning" OR "memory" OR "tool" OR "collaboration" OR "evaluation") [Main, Findings, TACL] |
| 148148 |
| OpenReview |
| 2022–2026 |
| ("LLM agent" OR "multi-agent" OR "computer use") AND ("topology" OR "benchmark" OR "safety" OR "self-organization") [ICLR, NeurIPS, ICML] |
| 134134 |
| ACM Digital Library |
| 1990–2026 |
| ("organization-centered" OR "multi-agent organization" OR "work system" OR "agent benchmark") AND ("role" OR "coordination") [Research Articles] |
| 9696 |
| IEEE Xplore |
| 1990–2026 |
| ("multi-agent systems" OR "zero trust" OR "agent security") AND ("organization" OR "authorization" OR "orchestration") [Journals & Conf.] |
| 7878 |
| Citation Snowballing |
| 1990–2026 |
| Backward and forward tracing from seed studies (≥2≥ 2 core citations for foundational organizational theory and MCP or NIST standards) |
| 5656 |
For full standalone readability across text-only indexers, the six database retrievals comprised Semantic Scholar (346346 CS English records, 1990–2026, ("multi-agent" OR "autonomous agents" OR "organizational") AND ("role" OR "topology" OR "memory" OR "governance" OR "turnover")), arXiv cs.AI, cs.MA, cs.CL, cs.CR, and cs.SE (392392 records, 2022–2026, abs:("multi-agent" OR "agentic" OR "self-evolving") AND abs:("orchestration" OR "workflow" OR "protocol" OR "benchmark" OR "security")), ACL Anthology (148148 Main, Findings, and TACL records, 2022–2026, ("agent" OR "multi-agent") AND ("planning" OR "memory" OR "tool" OR "collaboration" OR "evaluation")), OpenReview (134134 ICLR, NeurIPS, and ICML records, 2022–2026, ("LLM agent" OR "multi-agent" OR "computer use") AND ("topology" OR "benchmark" OR "safety" OR "self-organization")), ACM Digital Library (9696 research articles, 1990–2026, ("organization-centered" OR "multi-agent organization" OR "work system" OR "agent benchmark") AND ("role" OR "coordination")), and IEEE Xplore (7878 journal and conference articles, 1990–2026, ("multi-agent systems" OR "zero trust" OR "agent security") AND ("organization" OR "authorization" OR "orchestration")), totaling 346+392+148+134+96+78=1,194346+392+148+134+96+78=1{,}194 database records. Combining these 1,1941{,}194 records with backward and forward citation snowballing (5656 foundational organizational and standards records cited by at least two core studies) yielded 1,2501{,}250 candidate records.
Cross-database title-DOI-arXiv deduplication consolidated preprint-to-proceedings pairs and removed 392392 duplicates, advancing 858858 unique records to title-and-abstract screening. Abstract screening excluded 564564 off-topic records (378378 narrow domain prompt applications lacking architectural or coordination analysis, 112112 single-turn text benchmarks without stateful action, and 7474 non-technical commentary pieces), advancing 294294 full texts to independent dual-reviewer eligibility assessment against three prespecified inclusion criteria: (C1) formal or empirical multi-agent mechanisms governing membership, roles, topology, shared state, cross-turnover protocol transfer, or structural evolution, (C2) primary architectural components or state-checked benchmarks for collective cognition, multi-surface execution, or runtime security, and (C3) foundational organizational theory or risk-management standards defining formal constructs in Sections 3 and 4.

Across all 294294 full texts assessed independently by two reviewers, the 2×22× 2 inclusion contingency matrix recorded 205205 mutual includes, 7878 mutual excludes, 66 Reviewer-1-only includes, and 55 Reviewer-2-only includes (205+78+6+5=294205+78+6+5=294). Observed agreement reached po=283/294≈0.9626p\_{o}=283/294 0.9626, with marginal inclusion rates p1=211/294≈0.7177p\_{1}=211/294 0.7177 and p2=210/294≈0.7143p\_{2}=210/294 0.7143, giving exact chance agreement pe=(211×210+83×84)/2942=51,282/86,436≈0.5933p\_{e}=(211× 210+83× 84)/294\^{2}=51{,}282/86{,}436 0.5933 and exact rational Cohen’s κ=(po−pe)/(1−pe)=31,920/35,154≈0.9080=(p\_{o}-p\_{e})/(1-p\_{e})=31{,}920/35{,}154 0.9080. Consensus adjudication of the 1111 discordant full texts admitted 55 studies and excluded 66, resulting in 8484 full-text exclusions (4949 lacking repeatable evaluation protocols or formal mechanism definitions, 2323 superseded technical reports, and 1212 unchecked promotional demos) and yielding our final corpus of exactly N=210N=210 screened studies (122122 peer-reviewed journal or conference articles, 8282 arXiv technical reports with verifiable experimental setups, and 66 formal NIST or MCP specifications).

To make our cross-system dataset 100% inspectable from the standalone PDF without external spreadsheets, Table 11 partitions every single one of the 210210 cited bibliography entries into the six mutually exclusive and collectively exhaustive branches of Figure 2 (24+36+56+39+29+26=21024+36+56+39+29+26=210). Machine-readable extraction templates, study-level coding tags, and continuous updates are publicly hosted in our companion repository (https://github.com/NoetixAI/awesome-org-agi).

Table 11: Exhaustive mutually exclusive partition of all N=210N=210 included studies across the six primary architectural subsystems (24+36+56+39+29+26=21024+36+56+39+29+26=210).

| Architectural Subsystem |
| Count |
| Exhaustive Included Studies (Mutually Exclusive Assignment) |
| 1. Institutional Foundations |
| 2424 |
| Classical OCMAS & MAS organizations [157, 63, 36, 55], organizational memory, routines & turnover [97, 139, 14, 78, 34, 158, 120, 6, 4, 5, 10], agentic AGI levels & foundational formulations [103, 145, 164, 94, 88, 199, 134, 93, 174] |
| 2. Collective Cognition |
| 3636 |
| Search, formal & adaptive planning [183, 182, 49, 130, 119, 137, 206, 115, 70, 122, 166, 32, 59, 201, 11], three-tier & collaborative memory [109, 107, 161, 155, 74, 58, 150, 168, 193, 152, 172, 163, 188], reflection & skill transfer [126, 203, 46, 60, 113, 187, 40, 131] |
| 3. Environment Execution |
| 5656 |
| Code & tool synthesis harnesses [143, 68, 147, 65, 148, 176, 25, 118, 106, 91, 98, 20], typed APIs & MCP gateways [111, 125, 117, 90, 110, 205, 144, 99, 100, 101, 89, 153, 95, 67, 151], web & desktop GUIs [180, 26, 207, 185, 23, 54, 191, 167, 19, 66, 71, 50, 123, 178, 57, 22, 177, 45, 133, 204, 82], enterprise workspaces [154, 29, 9, 129, 146, 79, 84, 132] |
| 4. Self-Evolving Institutions |
| 3939 |
| Role pipelines & handoff boards [16, 80, 162, 39, 53, 116, 69, 124, 47, 127, 75, 186, 190, 200, 202], query & graph optimizers [195, 184, 189, 196, 194, 149, 85, 169, 171], team & persistent protocol evolution [64, 56, 13, 12, 43, 44, 96, 30, 108, 160, 165, 209, 175, 18, 142] |
| 5. Safety Governance |
| 2929 |
| Zero-trust & mediated execution [121, 104, 24, 105, 179, 37, 102, 2, 114, 136], injection, memory & privacy defenses [77, 52, 72, 87, 33, 35, 210, 3, 42, 17, 21, 31, 192, 38, 41], rollback, history & corrigibility [8, 28, 135, 197] |
| 6. Organizational Evaluation |
| 2626 |
| Research & occupational deliverables [1, 112, 173, 73, 128, 159, 156, 83, 86, 140], enterprise, service & CRM suites [61, 181, 170, 15, 62, 76, 7, 138, 48, 198, 51], financial & legal workflows [27, 81, 141, 208, 92] |
