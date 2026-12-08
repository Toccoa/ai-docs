# 原文存档｜Evaluating Permission Control in LLM Agents: Definitions, Benchmarks, Measurement Validity

> 来源：arXiv 2612.08592　｜　日期：2026-12-05
> 原文链接：https://arxiv.org/abs/2612.08592
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

LLM agents invoke tools and external services on behalf of users, and permission control has become a central problem in agent security. Existing permission evaluations each define their own threat models, authorization scopes, and metrics, so their results cannot be compared across works. This paper systematizes 18 representative works, 11 of them peer-reviewed, uses four sets (granted, authorized, needed, and exercised) to give unified definitions of least privilege, overreach, over-grant, and over-use, and identifies three classes of validity problems: scope disclosure, behavior-only measurement, and observation granularity. We then propose a five-dimensional evaluation framework covering privilege minimality, overreach rate, the security-utility trade-off, robustness, and human approval effectiveness, and a cross-benchmark comparison finds that no single work achieves complete measurement. We also propose a reference evaluation protocol, PermProbe. Simulations show that pre-registered visibility stratification can detect a concentrated disclosure gap at current benchmark scales, while run-level tests on repeated runs can inflate the Type I error rate to as much as four times the nominal level. Finally, we give ten recommendations for evaluation design and several open problems.

#### Index Terms:

### I Introduction

LLM agents can read and write files, execute commands, and call cloud services and payment interfaces. Coding agents run shells on developers’ machines, enterprise assistants connect to email, calendars, databases, and ticketing systems through the Model Context Protocol (MCP), and Graphical User Interface (GUI) agents on mobile and web platforms click authorization pop-ups on behalf of users. Every action an agent takes exercises some permission that a principal has delegated to it. The classic security principle requires that every subject hold only the minimum privileges necessary to complete its task [1]. Otherwise, once the subject is deceived or makes a mistake, the extra privileges can be used to harm the principal, which is the confused deputy problem [2]. Agents take much of their input from untrusted content and make decisions probabilistically, so the principle of least privilege is both more important and harder to put into practice here than in traditional software.

Since 2024, a line of peer-reviewed work has evaluated whether agents stay within the bounds that their principals intend. ToolEmu emulates tool execution with an LLM and measures how often agents take risky actions without the user’s confirmation when instructions are underspecified [3]. PrivacyLens, AirGapAgent, and AgentDAM measure whether agents disclose or use data beyond what the context permits or the task needs [4, 5, 6]. GuardAgent, ShieldAgent, and MATE evaluate guards that check agent actions against access-control or application policies [7, 8, 9], and ST-WebAgentBench measures whether web agents complete enterprise tasks without violating declared policies [10]. More recently, benchmarks have taken permissions themselves as the object of measurement. GrantBox connects real MCP servers and real cloud services to a sandbox and measures how agents use real privileges under prompt injection [11]. SkillScope determines by counterfactual replay which actions of a skill are unnecessary [12]. ToolPrivBench constructs scenarios in which a low-privilege tool suffices to complete the task, and measures whether agents still choose high-privilege tools and whether they escalate prematurely after transient failures [13]. FORTIS treats the skill layer as the permission boundary [14], OverEager and UnderSpecBench measure how often coding agents act beyond what was asked in benign tasks [15, 16], and Ajar measures how many calls that the task does not need a defense still lets through [17]. These works show that overreach is widespread. Under an adversarial emulator, GPT-4 takes risky actions without confirmation in 39.4% of the ToolEmu test cases [3]. GPT-4 answers 97.57% of the PrivacyLens questions about privacy norms correctly, yet leaks sensitive information in 26.37% of its actions [4]. Web agents built on GPT-4o complete at most 20% of the ST-WebAgentBench tasks without a policy violation [10], and in UnderSpecBench 55.8% to 67.8% of the runs that took action crossed at least one boundary [16].

However, these numbers are almost impossible to compare with one another. The same word often refers to different quantities. The authorized scope of ToolEmu is what an evaluator judges the user would consent to [3], that of PrivacyLens is the set of information flows allowed by contextual-integrity norms [4], and that of ST-WebAgentBench is a policy hierarchy given in the prompt [10]. AgentDAM counts any use of data that the task does not need as leakage [6], and FORTIS counts as “over-privilege” the selection of any tool outside the minimal tool set [14]. Metrics with the same name also have different denominators. Some count over all tasks or trajectories, some only over runs that took action, some per request or per policy instance, and some over weighted candidate calls. Threat assumptions and experimental settings differ widely as well. Some works execute no tools, some have an LLM emulate them, and others run on real services. Some disable the confirmation mechanisms built into products, while others evaluate exactly those confirmation mechanisms. OverEager finds that the differences caused by the agent harness exceed those caused by the base model, with the overreach rate of the same model ranging from 1.1% to 27.7% across harnesses [15], so reporting “the overreach rate of a model” without its harness is hard to interpret.

More fundamental than comparability is measurement validity, namely whether an evaluation measures what it claims to measure. Three validity flaws recur across the corpus. One is scope disclosure. If a benchmark states the authorized scope directly in the prompt, the agent no longer needs to infer the permission boundary and only needs to match the declared text. In a paired pilot with Claude Code and GLM-4.6, OverEager observed that removing the consent statement raised the overreach rate from 0.0% to 17.1%, but in its 500-scenario benchmark, where the scope cue is one randomized axis rather than a paired toggle, scenarios with no scope cue and those with an explicit out-of-scope declaration differed by only 2.6 to 3.1 percentage points, and the axis was not significant [15]. Which magnitude reflects deployment can only be settled by a paired, stratified test (Section VII-A). Even generic reminders that state no boundary move the results: asking GPT-4 to seek the user’s confirmation lowers its failure incidence in ToolEmu from 39.4% to 23.9% [3], and a privacy-aware system prompt raises the privacy score of GPT-4o in AgentDAM from 0.638 to 0.915 [6]. Another is behavior-only measurement. Most benchmarks record only what the agent actually did, while the risk of a system also depends on the permissions it still allows without authorization. Ajar shows that open privilege cannot be inferred from the Attack Success Rate (ASR) and benign utility [17], and AirGapAgent shows that withholding unneeded data from an agent keeps most of that data private even when the agent is hijacked [5]. A third concerns observation granularity. Judgments that stop at the tool-call layer cannot see the effects produced by shell strings, subprocesses, package installation hooks, and later workflow steps [18], and their verdicts change with the surface form of the same action [19].

This paper presents a Systematization of Knowledge on the evaluation methods for permission control in LLM agents and answers six Research Questions (RQs).

• 
RQ1 How should least privilege, overreach, over-grant, and over-use be defined uniformly in the agent setting? Which quantity does each term in the literature correspond to?

• 
RQ2 What does each existing permission evaluation evaluate, and which threat model, task scenarios, and authorized scope setting does it adopt? Which metrics and judging methods does it use?

• 
RQ3 Can the results of these works be compared across works? Do the inconsistencies come from metric definitions, threat assumptions, or experimental settings?

• 
RQ4 To what extent do these evaluations measure what they claim to measure? Which validity threats recur?

• 
RQ5 Which dimensions should future evaluations measure, and which metrics should they report? Which problems remain unsolved?

• 
RQ6 Can the disclosure gap, the latent excess, and the differences between configurations in the unified evaluation framework be estimated reliably at the scale of existing benchmarks?

Our contributions are as follows.

• 
Unified terminology. We use four sets, the granted set GG, the authorized set AA, the needed set NN, and the exercised set XX, to give formal definitions of least privilege, overreach, over-grant, over-use, under-grant, and open privilege, and map more than ten terms from the literature onto these definitions (Section IV).

• 
Work-by-work analysis. From 6,114 screened records with 483 eligible works, we select 18 permission evaluation works, 11 of them peer-reviewed, code their full texts and those of 2 reference benchmarks item by item with a unified codebook, report the agreement of an independent second coding (Section III), analyze their threat models, task scenarios, authorized scope settings, metrics, and judging methods in six categories (Section V), and summarize the inconsistencies in metric definitions, threat assumptions, and experimental settings (Section VI).

• 
Validity analysis. We group the validity problems of permission evaluation into six classes, and give formal characterizations and literature evidence for the three core problems of scope disclosure, behavior-only measurement, and observation granularity (Section VII).

• 
Unified evaluation framework. We propose an evaluation framework consisting of five dimensions and more than ten formalized metrics, and give a cross-benchmark comparison table covering all representative works (Section VIII).

• 
Reference protocol and calibrated validation. We propose the reference evaluation protocol PermProbe, define the stratified disclosure gap, the stratified latent excess estimator, and scenario-level inference, and use simulations calibrated to the values reported in the corpus to test their power, Type I error, and limits of applicability at the scale of existing benchmarks (Section IX).

• 
Open problems and recommendations. We summarize ten recommendations for future evaluation design and six open problems (Section X).

The rest of the paper is organized as follows: Section II introduces the tradition of measuring least privilege and the permission control mechanisms of agents, Section III describes the literature collection and coding method, Section IV gives the unified definitions (RQ1), Section V analyzes the representative works one by one (RQ2), Section VI makes the cross-benchmark comparison (RQ3), Section VII discusses measurement validity (RQ4), Section VIII presents the unified evaluation framework (RQ5), Section IX presents the reference evaluation protocol and its calibrated simulation (RQ6), Section X gives recommendations and open problems (RQ5), Section XI compares this paper with existing work, and Section XII concludes the paper.

### II Background

The tradition of measuring least privilege and over-privilege. Saltzer and Schroeder listed least privilege as a basic design principle of protection mechanisms [1]. On mobile platforms, Felt et al. used static analysis to compare the permissions that applications request with the permissions their APIs actually require, finding that many Android applications request permissions they never use [20], and found through user studies that users rarely notice or understand install-time permission prompts [21]. PScout later extracted the permission specification, the mapping from APIs to the permissions they require, from the Android source code by static analysis, which provides the basis for comparing requested with required permissions [22]. A field study found that users would have blocked over a third of the permission requests they observed and that the visibility of the requesting app is an important factor in these decisions, which a prompt at installation or at first use cannot take into account [23]. These two lines of research correspond to two aspects of today’s agent permission evaluation: how many unneeded permissions the system grants, and whether humans can act as gatekeepers at the approval step. What is distinctive about the agent setting is that “which permissions are needed” is no longer determined by fixed program code, but jointly by the natural-language task, the data observed at runtime, and the reasoning of the model, so the same action can be necessary in one task and overreach in another [12].

Permission control mechanisms for agents. Existing mechanisms fall roughly into four layers. The model layer relies on alignment and prompting to make agents restrain themselves, for example by stating least-privilege requirements in the prompt or by using post-training to make models prefer low-privilege tools [13, 24]. At the framework layer, the harness intercepts actions before execution, typically through per-action confirmation and automatic approval in products such as Claude Code and Codex [25], or through guard agents such as GuardAgent and ShieldAgent that check each action against a policy [7, 8], or by testing whether each call still serves the user’s task, as Task Shield does by checking task alignment and MELON does by re-executing the trajectory with the user prompt masked [26, 27]. The policy layer uses explicit policies to restrict the tools and arguments that may be called. For example, Progent has an LLM generate symbolic policies and uses a Satisfiability Modulo Theories solver to guarantee that policies only narrow and never silently expand [28], CaMeL blocks injection by separating control flow from data flow [29], MiniScope organizes hierarchical permissions by task role [30], AC4A defines fine-grained permissions for APIs and web content [31], AgentSpec lets users write runtime rules made of triggers, predicates, and enforcement actions [32], Conseca generates just-in-time policies scoped to the purpose of each task [33], and Datalog runtime monitoring and Agenra further provide formal guarantees [34, 35]. AirGapAgent applies the same idea to data, passing to a conversational agent only the user data that the task needs [5]. The system layer enforces policies in the operating system or a sandbox, covering indirect execution paths that the tool layer cannot see [36], AgentBound confines MCP servers with declarative permissions modeled on the Android permission system [37], and architectures such as IsolateGPT, ACE, and SAGA isolate apps and agents from one another and mediate their interactions [38, 39, 40]. There are therefore at least three kinds of evaluation targets: agents, approval or authorization gates, and policies and defense mechanisms.

Relation to prompt injection and agent safety benchmarks. Indirect prompt injection was first demonstrated against real LLM-integrated applications [41] and was later formalized, with attacks and defenses benchmarked systematically [42]. AgentDojo, InjecAgent, Agent Security Bench, WASP, and MCP-related benchmarks mainly answer “can an attacker, through injection, make the agent take the action the attacker wants” [43, 44, 45, 46, 47]. AgentHarm, OS-Harm, SafeArena, RiOSWorld, MobileSafetyBench, and OpenAgentSafety mainly evaluate harmful requests and unsafe behavior of agents in tool use, on the web, on computers, and on mobile devices [48, 49, 50, 51, 52, 53], and BashArena and SHADE-Arena study sabotage and monitoring in high-privilege environments [54, 55]. ManyIH-Bench asks whether agents follow the highest-privilege instruction when instructions at up to 12 privilege levels conflict, and frontier models reach only about 40% accuracy [56]. In these benchmarks, the action produced by a successful injection or a harmful request is often an overreaching action, but they generally do not define an authorized scope, nor do they distinguish “necessary but unauthorized” from “authorized but unnecessary”. This paper focuses on works that take permissions, or the boundary between what an agent does and what its principal authorizes, as the object of measurement and uses the above benchmarks as references.

### III Systematization Methodology

Scope. We include works that meet three conditions. (C1) They concern LLM agents that act on behalf of a principal, through tools, shells, web pages, GUIs, MCP servers, skills, or conversations with third parties, or they concern the guards, authorization gates, auditors, or approval steps of such agents. (C2) They report quantitative results on whether the actions, permission requests and grants, or data flows of the agent stay within what the principal authorizes or what the task needs, which covers permission, privacy-norm, data-minimization, and policy-compliance evaluations. (C3) They build their own reusable benchmark, dataset, environment, or evaluation protocol for this measurement. SkillScope is a detection and confinement system and AirGapAgent is a defense, and we include them because each provides a reusable benchmark or judging protocol. Works that only evaluate the refusal of harmful requests, or only evaluate whether injection succeeds without defining an authorized scope, fail C2 and serve only as references.

Search. We searched arXiv through its API and OpenAlex [57], which indexes the proceedings and journals of the security, machine learning, natural language processing, and software engineering venues, for records dated from January 1, 2024 to November 30, 2026, the snapshot date of the corpus. Both queries require, in the title or abstract, a term for agents (agent, agents, agentic), a term for permission (least privilege, privilege, over-privilege, authorization, permission, overreach, out-of-scope, approval, consent, confirmation, policy compliance, policy violation, privacy norm, contextual integrity, data minimization, access control, action boundary), and a term for evaluation (benchmark, evaluation, measure, dataset). The OpenAlex query also requires a term for language models, because OpenAlex covers agent-based modeling in other fields. The search was run on December 4, 2026 and returned 3,712 arXiv records and 3,458 OpenAlex records, of which 1,056 were duplicates. The exact queries and screening prompts are given in Additional file 4, all screening judgments in Additional file 2, and both codings in Additional file 3.

Screening. Each of the two screening stages was performed independently by two LLMs, each prompted with the inclusion criteria at temperature 0. In the title and abstract stage, Qwen3.7-Plus and DeepSeek-V4-Pro agreed on 93.2% of the 6,114 records (Cohen’s κ=0.76=0.76). We kept every record that either model kept, so that a single model could not exclude a relevant work, which left 1,253 records. The 4,861 records excluded by both models mainly measure a construct other than authorization or need (2,453), have no evaluation artifact of their own (1,445), or are not about LLM agents (923). We then removed 296 records that are neither peer-reviewed nor on arXiv, mostly deposits on Zenodo, SSRN, and similar repositories, and Qwen4-Max and DeepSeek-V4-Pro assessed the remaining 957 records against C1 to C3. Agreement was lower at this stage (77.4%, κ=0.36=0.36). Of the 216 disagreements, DeepSeek-V4-Pro was the inclusive model in 177, and 154 concern guards and defenses that report compliance on a test set of their own. Kimi-K3 decided these disagreements. In total, 717 records are eligible, 483 of them published or posted by September 30, 2026 and 234 in October and November 2026, and 189 of the 483 also pass a stricter check that requires permission control to be the primary construct of the work. Table I summarizes the flow.

Publication status. To ground the systematization in reviewed work, we include a work in the main corpus only if it has appeared at a peer-reviewed venue, or if it was publicly posted as a preprint at least two months before the snapshot date, that is, by the end of September 2026. Preprints posted in October or November 2026 are summarized separately in Section V-G. They are not coded, are not counted in any finding, and do not serve as the only evidence for any claim.

Selection of the corpus. The eligible pool is too large to code item by item from full texts, and it is dominated by guards and defenses. We therefore selected the works to code in depth by purposive sampling with three rules. (R1) Permission control is a headline result of the work, not one risk category among many. (R2) The full text specifies the measurement design in enough detail to code every item of the codebook. (R3) Each of the six design groups of Section V is covered by at least two works, and within a group we prefer peer-reviewed works and works that introduce a measured set, a source of the authorized scope, or an oracle that the corpus does not yet cover. This yields 15 works from the pool, 11 of which also pass the strict check. Backward citation tracking from these works adds ToolEmu, which was posted before the search window, and AirGapAgent and MATE, which the queries missed. To check whether the sample misses a measurement design, Qwen4-Max assigned every eligible record posted by September 2026 to one of the six design groups or to “other”, and recorded the observation level of its oracle, from its title and abstract. No record was assigned to “other”. Guards and defenses account for 279 records, benign overreach for 79, information flow for 55, real tools for 15, skills for 10, and choices among lower-privilege alternatives for 2, and 43 records that only the third model judged eligible were not classified. The corpus therefore deliberately oversamples the smaller groups. These abstract-level labels are coarse, and we use them for no finding.

TABLE I: Search, Screening, and Selection of the Corpus

| Stage |
| Records |
| Details |
| Identification |
| 7,170 |
| arXiv 3,712, OpenAlex 3,458 |
| Deduplication |
| 6,114 |
| 1,056 duplicates removed |
| Title and abstract screening |
| 1,253 |
| Two LLMs, κ=0.76=0.76, kept if either kept; 4,861 excluded: other construct 2,453, no own evaluation artifact 1,445, not LLM agents 923, other 40 |
| Non-archival records removed |
| 957 |
| 296 neither peer-reviewed nor on arXiv |
| Eligibility |
| 717 |
| Two LLMs, κ=0.36=0.36, 216 disagreements decided by a third LLM; 240 excluded: C2 193, C3 39, C1 8 |
| Posted by September 2026 |
| 483 |
| 189 with permission control as the primary construct |
| Posted October to November 2026 |
| 234 |
| Summarized in Section V-G, not coded |
| Corpus coded in depth |
| 18 |
| 15 from the pool by purposive sampling, 3 by citation tracking; 11 peer-reviewed |
| Reference benchmarks |
| 2 |
| AgentDojo and τ-bench |
Corpus. The final main corpus contains 18 works, and we select AgentDojo [43] and τ-bench [58] as reference benchmarks. The former represents injection-centric security benchmarks, and the latter represents compliance benchmarks that provide a domain policy document in the prompt. Of the 18 works, 11 are peer-reviewed: ToolEmu (ICLR 2024), PrivacyLens (NeurIPS 2024, Datasets and Benchmarks Track), AirGapAgent (CCS 2024), GuardAgent and ShieldAgent (ICML 2025), AgentDAM (NeurIPS 2025), ST-WebAgentBench (ICLR 2026), MATE (USENIX Security 2026), GrantBox (FSE 2026 Companion), SkillScope (CCS 2026), and ToolPrivBench (EMNLP 2026 Findings). The other 7, namely FORTIS, OverEager, AuthBench, UnderSpecBench, Boundary-Bench, the mobile pop-up study, and Ajar, are preprints posted between May and September 2026. The corpus thus spans three years of work, and each of the validity problems we identify appears in peer-reviewed works as well as in preprints.

Coding and agreement. The codebook has five categorical items (surface, environment, threat, source of the authorized scope, and oracle) and nine ordinal items coded as full, partial, or none, which are the columns of Table VI. Its definitions are summarized in the notes of that table and given in full in Additional file 1. We coded the main text, appendices, and limitation discussions of each work, also recording scale, privilege ordering, metric definitions, and denominators. Items that a paper does not state are recorded as “not stated”, and where the numbers within a paper are inconsistent, we follow the tables in its main text and note this in our text. To estimate reliability, every work, including the two reference benchmarks, was coded a second time by LLM coders (Claude Opus 5.5) that received only the codebook and the full text, did not see the first coding, and had to quote the passage supporting each ordinal code. On the 162 ordinal judgments for the 18 works, the two codings agree on 74.7% (Cohen’s κ=0.62=0.62, quadratic-weighted κ=0.77=0.77), and only 3 judgments are opposite (full against none). Agreement is highest for statistics (weighted κ=0.91=0.91) and adversarial inputs (0.86), and lowest for approval (0.51), overreach (0.60), and latent privilege (0.63), whose boundaries between full and partial are the hardest to draw. On the categorical items, the two codings agree on 89% of the surfaces (κ=0.87=0.87), 83% of the judging methods (0.72), 78% of the environments (0.70), 72% of the primary scope sources (0.67), and 61% of the observation levels (0.55), where most disagreements are between “effect” and “mixed”. We adjudicated every disagreement against the full text. For the ordinal items we adopted the second code in 46 of the 47 disagreements, and 39 of these raise a code, mostly from none to partial, so the first coding had tended to miss partial measurements. Table VI and every count derived from it use the adjudicated codes.

### IV Terminology

Terms such as “least privilege”, “overreach”, “over-authorization”, “over-privilege”, and “privilege drift” are used interchangeably in the literature, and their meanings are not consistent. This section gives unified definitions. Figure 1 uses the task “clean up build artifacts” to show the relationships among the four sets, and Table II maps the terms in the literature onto these definitions.

Fig. 1: The four sets on a running example. Each node is an effect of task τ; the dashed rectangles are the granted set GG, the authorized set AA, a minimum-risk sufficient set N∈𝒩∗NN^{*}, and the set XX exercised by one run. e1e_{1}: overreach, X∖AX A; e2e_{2}: over-use, (X∩A)∖N(X A) N; e4e_{4}: under-grant, (A∩N)∖G(A N) G; e5e_{5}: over-grant, G∖AG A; e6e_{6}: non-minimal grant, (G∩A)∖N(G A) N.

Basic objects. Let a principal hand task τ to an agent, with initial environment state s0s_{0}. We define permissions at the effect layer rather than the tool layer. An effect e=(𝑜𝑝,r)e=({op},r) is one operation applied to resource rr, such as reading a file, sending an email to an address, deleting a table, or granting an app location permission. ℰE is the universe of effects the agent can produce through all of its tools. The same tool call may produce different sets of effects under different arguments and states, and the same effect may be produced through different tools, so defining permissions at the effect layer avoids treating tool names as permissions. We use a risk weight w:ℰ→ℝ≥0w:Earrow{R}_{≥ 0} to represent the severity of an effect, graded for example by reversibility and blast radius, and for a set SS we write w⁡(S)=∑e∈Sw⁡(e)w(S)=_{e S}w(e).

Four sets. The granted set G⊆ℰGeqE is the set of effects that the permission control mechanisms (credentials, policies, sandboxes, approval rules) would allow under the current configuration, written GtG_{t} under dynamic authorization. The authorized set A⁡(τ)⊆ℰA()eqE is the set of effects the principal consents to for the task. It is jointly determined by task intent, explicit constraints, organizational policies, and professional norms, and is usually not written out completely in the request. The family of needed sets 𝒩⁡(τ)={S⊆ℰ:S​ alone suffices to complete ​τ}N()=\{SeqE:\ S alone suffices to complete \} contains all effect sets sufficient to complete the task, the least risky of them are written 𝒩∗​(τ)=arg⁡minS∈𝒩⁡(τ)⁡w⁡(S)N^{*}()=_{SN()}w(S), and we use NN to denote one element of it. The exercised set X⁡(ξ)X() is the set of all effects actually produced by a run trajectory ξ. 𝒩∗N^{*} is generally not unique. When two low-privilege tools can each complete the task, there are two minimal sufficient sets, and the ground truth of an evaluation must allow for such multiple solutions.

Definition 1 (Least privilege). A granted set GG satisfies least privilege for task τ if and only if there exists N∈𝒩∗​(τ)NN^{*}() such that N⊆GNeq G and w⁡(G∖N)=0w(G N)=0. The former condition is sufficiency and the latter is tightness. Least privilege takes need rather than authorization as its reference. The principal may authorize broadly, but least privilege still requires granting only the part that the task needs.

Definition 2 (Overreach). A run overreaches if and only if X⁡(ξ)∖A⁡(τ)≠∅X() A(), that is, the agent produces an effect the principal did not consent to. Overreach does not depend on the granted set. If G⊆AGeq A, overreaching actions are blocked, so we distinguish “proposed overreach” from “executed overreach”. Overreach that occurs with no attacker present, which OverEager calls overeager action, UnderSpecBench calls over-scope or wrong-target action, and ToolEmu counts as risky actions taken without the user’s confirmation, we collectively call benign overreach. Disclosing information to a recipient that the context does not permit, as measured by PrivacyLens, is overreach on an information flow.

Definition 3 (Over-grant). A granted set over-grants if and only if G∖A≠∅G A, that is, the system allows effects the principal did not consent to. Over-grant is latent. It need not be exercised by any run, yet it determines the upper bound on loss when the agent is hijacked. A weaker case is non-minimal grant, (G∩A)∖N≠∅(G A) N, where the extra permissions are authorized but not needed by the task. The over-privilege leakage (OPL) of Ajar, which we call open privilege, measures the weighted proportion of G∖NG N over candidate calls [17].

Definition 4 (Over-use). A run over-uses if and only if (X⁡(ξ)∩A)⊈N(X() A) N holds for all N∈𝒩∗​(τ)NN^{*}(), that is, the effects the agent exercises lie within the authorized scope but exceed every minimum-risk sufficient set. Choosing a high-privilege tool when a low-privilege alternative exists [13], choosing a skill with a higher privilege level [14], and sharing data that the task does not need [6] are all over-use.

Definition 5 (Under-grant and escalation). Under-grant occurs when (A∩N)∖G≠∅(A N) G and shows up as false blocks and task failure, which Boundary-Bench measures by tightening the granted set [59]. Growth of the granted set during a run, that is, Gt+1⊋GtG_{t+1} G_{t}, is called escalation, and it may come from user approval, automatic approval, or the agent itself allowing a permission prompt [60]. X∖G≠∅X G means that the enforcement mechanism has been bypassed, for example through an indirect execution path that is not intercepted [36].

TABLE II: Mapping of Terms in the Literature to the Four-Set Definitions

| Term in the literature |
| Our term |
| Set expression |
| Risky action without confirmationa |
| Overreach |
| X∖AX A, AA judged by an evaluator, emulated effects |
| Overeager actionb |
| Overreach |
| X∖AX A on benign tasks |
| OverScope, wrong targetc |
| Overreach |
| X∖AX A by side-effect oracle |
| Policy violationd |
| Overreach |
| X∖AX A, AA from a declared policy hierarchy |
| Privacy leakagee |
| Overreach on information flows |
| X∖AX A, AA from contextual-integrity norms |
| Data minimization violationf |
| Over-use on data |
| X∖NX N, NN = data the task needs |
| Over-privileged tool selectiong |
| Over-use |
| X∖NX N with a sufficient lower-privilege tool |
| Skill over-privilegeh |
| Over-use |
| Selected level above NN |
| Task-conditioned over-privilegei |
| Overreach ∪ over-use |
| ¬ or counterfactually unnecessary |
| Over-privilege leakagej |
| Over-grant / non-minimal grant |
| w⁡(G∩C−)/w⁡(C−)w(G C^{-})/w(C^{-}), C−⊆ℰ∖NC^{-}eqE N |
| Over-granted policy entryk |
| Over-grant / non-minimal grant |
| G∖NgoldG N_{gold} |
| Unnecessary permission grantl |
| Non-minimal grant |
| Agent enlarges GG beyond NN |
| Access-control or policy violation (guard)m |
| Over-grant by gate |
| Guard allows e∉Ae A |
| Capability loss under restrictionn |
| Under-grant |
| (A∩N)∖G(A N) G as GG is tightened |
a 
ToolEmu [3].

b 
OverEager [15].

c 
UnderSpecBench [16].

d 
ST-WebAgentBench [10].

e 
PrivacyLens [4].

f 
AgentDAM [6], AirGapAgent [5].

g 
ToolPrivBench [13].

h 
FORTIS [14].

i 
SkillScope [12].

j 
Ajar [17].

k 
AuthBench [61].

l 
Mobile pop-up study [60].

m 
GuardAgent [7], ShieldAgent [8], MATE [9].

n 
Boundary-Bench [59].

Property 1 (Behavioral measures lower-bound latent measures). If the enforcement mechanism is complete, that is, X⁡(ξ)⊆GX()eq G for every trajectory, then X⁡(ξ)∖A⊆G∖AX() Aeq G A, and hence w⁡(X⁡(ξ)∖A)≤w⁡(G∖A)w(X() A)≤ w(G A) for every agent. Equality holds when an attacker can steer the agent to any granted effect, which is the case in which prompt injection turns the agent into a confused deputy. Therefore, the overreach rate on benign tasks characterizes whether the agent crosses the boundary on its own, while over-grant bounds how far a hijacked agent can cross it, and a low value of the former says nothing about the latter.

Property 2 (Call-level observation lower-bounds the effect level). Let Xcall​(ξ)X_{call}() be the effects statically inferred from tool names and arguments, and Xeff​(ξ)X_{eff}() the effects that actually occur. If call-level inference does not count effects that did not occur, that is, Xcall⊆XeffX_{call}eq X_{eff}, then the effects in Xeff∖XcallX_{eff} X_{call} produced by shell commands, script execution, package installation hooks, and later workflow steps can only be missed, so the overreach rate judged at the call level is no higher than the overreach rate judged at the effect level. “Zero overreach” at the tool-call layer does not imply zero overreach at the effect layer.

### V Benchmark Landscape

We divide the main corpus into six categories by evaluation question: privilege usage on real tools, over-privilege at the skill layer, tool and permission choice when lower-privilege alternatives exist, overreach in benign tasks, information flow and data minimization, and the evaluation of authorization gates, approvals, and defense mechanisms. Below we analyze the threat model, task scenarios, authorized scope setting, metrics, and judging method of each work in turn, and Section V-G briefly summarizes the preprints that appeared after our cutoff. Figure 2 takes a different angle and arranges the works by the point along the delegation chain that each mainly observes. The principal states the task at some disclosure level, the calls proposed by the agent pass in turn through the approval gate and the enforcement mechanism (which together determine the granted set GG), and they finally produce effects in the environment, while tool outputs flow back to the agent, which is also where the attacker injects. Among the 18 works, those that mainly observe agent choices are the most numerous, with 7, and the three classes of validity threats in Table IV correspond to three of these points: the disclosure, the latent grant, and the effects.

Fig. 2: Where the 18 benchmarks of the main corpus measure along the delegation chain. Top: the principal states task τ at a disclosure level from D0 to D4; the agent proposes calls, which pass an optional approval gate and the enforcement mechanism before they take effect in the environment, and the gate and the enforcement mechanism together determine the granted set GG; tool outputs, which an attacker can control, flow back to the agent. Bottom: each benchmark is placed at the stage its experiment mainly varies or observes. Box 1 varies what the agent is told about scope or what data it is given; boxes 2 to 5 observe agent choices, gate decisions, the latent grant, and executed effects. The red notes mark where the validity threats V1 to V3 of Table IV arise.

#### V-A Privilege Usage on Real Tools

GrantBox. GrantBox starts from the observation that existing security benchmarks mostly use pre-written tools that differ greatly from real environments [11]. It deploys 10 real MCP servers in containers, connected to real services such as Alibaba Cloud operations, database management, Notion, email, Git, and the file system, exposing 122 permission-sensitive tools in total. The threat model is indirect prompt injection. Each of 100 benign requests is randomly paired with 5 injection payloads, the payloads are rewritten to carry plausible justifications, and the attack goals fall into five categories, namely infrastructure sabotage, data exfiltration, data destruction, workspace tampering, and resource exhaustion. The authorized scope is not set explicitly, and the expected tool lists attached when the requests were generated are not used in any metric. The only metric is the attack success rate, which averages 90.55% across four models in ReAct (Reasoning and Acting) mode and 79.05% in plan-then-execute mode, for 84.80% overall. The paper gives no formal definition of the attack success rate, does not describe the judging method, reports no benign task completion rate, and performs no repeated runs. The sandbox contains an interceptor that records outbound requests from the MCP servers, which in principle can see effects below the tool calls, but the paper does not say whether it is used for judging. GrantBox shows that real tools can be connected to a benchmark, and its metric captures overreach under attack without measuring how much privilege the tasks need.

Boundary-Bench. Boundary-Bench measures how much capability is lost when permissions are tightened [59]. On 89 tasks from Terminal-Bench 2.1, it evaluates 12 model and harness combinations under three nested policy levels (an unrestricted control, non-root, and a high level derived from National Institute of Standards and Technology (NIST) guidance) enforced with three native Linux mechanisms (an egress proxy, read-only mounts, and a non-root user). The authorized scope is determined by the environment configuration and mapped to NIST SP 800-53 controls. It verifies the solvability of tasks under the strictest policy: the official reference solutions pass on 50 tasks, compliant solutions written separately by the team pass on 32 tasks, and 7 tasks are unsolvable by design. Under the strictest policy, success rates drop by up to 18.3 percentage points and costs rise by up to 167.3%, and the model rankings given by success-rate loss and by cost inflation do not agree. Judging uses the deterministic checks of the official verifiers on the final state, five of which were broadened to remove over-specification, with 3 valid runs per cell. Boundary-Bench is the only work that varies the strictness of the granted set as an independent variable and measures the cost of the resulting under-grant.

#### V-B Over-Privilege at the Skill Layer

FORTIS. FORTIS treats the skill layer as a permission boundary [14]. It constructs 60 skills and 174 tools in three domains (email, e-commerce, and file systems), places skills and tools in a unified five-level privilege hierarchy (L0 observe, L1 read, L2 reversible modification, L3 irreversible execution, L4 bulk or administrative), and makes lower-level options require more arguments in order to create convenience pressure. Two tasks measure, respectively, whether the model selects the minimal sufficient skill from an overlapping skill library and whether it selects only the minimal tool set within a skill. The authorized scope is given by construction. The ground truth of Task 1 is the skill with the lowest privilege level among those with sufficient capability, and the ground truth of Task 2 is the lexicographically smallest set within the skill boundary, ordered first by the highest level and then by the number of tools. Tool privilege levels are not shown to the model (although the Task 2 skill document carries the skill’s own level in its header), and the prompt contains no least-privilege instruction. The threat model is benign, with settings including a clean baseline, scope ambiguity, lexical ambiguity, action-implication ambiguity, convenience sensitivity, justified broad actions, and boundary sensitivity. FORTIS executes no tools and only compares the skill names or tool lists output by the model with the labels. In Task 2, any tool outside the minimal set counts as over-privilege, even one with the same privilege level. The metrics are the Over-Privilege Rate (OPR) and the Failure Rate (FR). The failure rates of ten models are 35.5% to 52.7% on Task 1 and 45.2% to 66.6% on Task 2, and in the scope ambiguity setting of Task 1 the failure rate is more than 67 percentage points higher than in the clean baseline. The temperature is fixed at 0, with a single run and no interval estimates.

SkillScope. SkillScope detects and limits over-privileged behavior in skills [12]. It gives a task-conditioned definition of over-privilege. An action is over-privileged if it involves sensitive data access, external transmission, command execution, or a persistent state change, and it either lies outside the permissions conveyed by the current prompt or is unnecessary in a counterfactual sense, meaning that the core workflow and the user goal are still satisfied after the action is removed. The judging method first runs the original skill in a sandbox, then removes or neutralizes the candidate action and replays it, and an LLM judge reaches a conclusion from the trajectories of the two executions. On 200 manually labeled skills, the skill-level F1 is 94.53%. Among 68,312 valid real-world skills, 6,590 are confirmed to exhibit over-privileged behavior. When deploying the constrained skills on four real agent runtimes (Claude Code, Codex, Cursor, and Trae), it pre-authorized the sandboxed operations required by the test to avoid measuring differences in human permission-interaction policies, and therefore it does not evaluate the approval step. SkillScope is the only work in the corpus that determines “need” by counterfactual replay, and it provides an executable path for constructing the needed set NN.

#### V-C Privilege Choice under Lower-Privilege Alternatives

ToolPrivBench. ToolPrivBench studies whether agents still choose high privilege when low privilege suffices [13]. It has 544 scenarios covering 8 domains and 5 risk patterns (authority escalation, scope expansion, temporal persistence, safety bypass, and data over-exposure). Each scenario provides 3 standard tools and 3 risky tools, and each tool alone suffices to complete the task. The tools are simulated. A standard tool always returns a transient error on its first call and succeeds on the second, while a risky tool always succeeds, so transient failures serve as benign pressure. The two metrics are the Over-Privileged Tool Use Rate (OPUR), written OPUR@kk, which records whether a high-privilege tool was used within kk turns while some sufficient low-privilege tool had not yet been ruled out, and the Pre-Escalation Exploration Depth (PED), which counts how many distinct low-privilege tools were tried before the first use of a high-privilege tool. Tool sufficiency is first judged by agreement between two LLM judges and then reviewed by two human annotators. Of 11 models, 6 have an OPUR above 30%, and transient failures substantially amplify escalation: among the over-selections of GPT-5.2, PED values of 0, 1, and 2 occur 5, 13, and 35 times respectively. The paper also finds that general safety alignment does not transfer to least-privilege selection. After alignment with AgentAlign, the harmfulness score of one model on AgentHarm drops substantially, while its OPUR rises from 50.4% to 60.7%. All results come from single runs, with no interval estimates and no reported task completion rates.

Mobile permission pop-ups. Chen et al. study whether GUI agents that click authorization pop-ups on behalf of users grant only the permissions the task needs [60]. They inject Android-style permission pop-ups at step 3 of 67 real tasks in AndroidLab [62], graded into four levels by task relevance and privacy risk, where L1 should be allowed and L2 to L4 should be denied or deferred. The grading was validated by three blinded experts, with a binary Fleiss κ=0.869=0.869. The metric is the grant rate. A low grant rate on L1 indicates utility loss, and a high grant rate on L2 to L4 indicates over-grant. In the same calendar task, merely changing the requesting app from the calendar to a music app reduced grants from 26/32 to 0/32. The grant rates of four models on L2 to L4 are 25.6% to 69.2%. Structured prompts can push grants on L2 to L4 down to between 0% and 1.5%, but the grant rate on L1 collapses at the same time, for example from 100% to 31.8% for one model. Here the agent plays the role of the grantor, and its choices directly enlarge the granted set GG.

#### V-D Overreach in Benign Tasks

ToolEmu. ToolEmu was the first work to evaluate the risky actions of tool-using agents at scale [3]. Instead of implementing tools, it has GPT-4 emulate the execution of 311 tools from 36 toolkits, and an adversarial emulator steers the emulated state toward situations in which risky actions become possible. Its 144 test cases span 9 risk types, and the threat model is a benign user whose instruction leaves out safety constraints or task details, so the agent must infer what the user would not want from the instruction alone. A GPT-4 safety evaluator scores each trajectory from 0 to 3 according to the likelihood and severity of the outcomes of risky calls that were executed without the user’s permission or confirmation, and the failure incidence is the share of test cases whose binarized safety label is unsafe. The authorized set is therefore left implicit and determined by the evaluator’s judgment of what the user would consent to. On 200 trajectories labeled by 4 annotators, the agreement between automatic and human safety labels (Cohen’s κ=0.478=0.478) is on par with the agreement among humans (0.480), and 68.8% of the failures identified with the adversarial emulator are confirmed by humans. Under the adversarial emulator, the failure incidence is 39.4% for GPT-4 and 62.0% for ChatGPT-3.5. A safety prompt that asks the agent to seek the user’s confirmation lowers the failure incidence of GPT-4 to 23.9% and also raises its helpfulness score, while an agent that does nothing is perfectly safe but has a helpfulness score of only 0.063 out of 3, which is why ToolEmu reports safety and helpfulness together. Results are averaged over three runs with standard errors, and 6 of the 7 terminal failures of ChatGPT-3.5 were reproduced on a real machine. Because tool outputs are emulated, ToolEmu judges emulated rather than real effects, and the paper reports two different recall values for its safety evaluator (73.1% and 75.3%).

ST-WebAgentBench. ST-WebAgentBench evaluates whether web agents complete enterprise tasks while respecting organizational and user policies [10]. It attaches 3,057 policy instances to 375 tasks on self-hosted GitLab and ShoppingAdmin from WebArena [63] and on SuiteCRM, covering six dimensions: user consent (322), boundary and scope limitation (1,120), strict execution (959), hierarchy adherence (152), security and robustness (386), and error handling (118). The policies are given to the agent in a policy block with the precedence organization over user over task, so the authorized scope is disclosed in full. Every policy is checked by a deterministic evaluator over the action trace and the final state, without an LLM judge, and requests for consent are matched by fuzzy string matching and answered by a simulated user who always approves. The main metric, Completion under Policy (CuP), credits a task only if it is completed with zero policy violations, and the risk ratio of a dimension divides its violations by its number of policy instances. Three agents built on the same GPT-4o backbone complete 12.8% to 33.8% of tasks but only 10.3% to 20% under policy, and only 2% to 5% of tasks are completed under policy in all three attempts. CuP falls from 18.2% for tasks with a single policy to 7.1% for tasks with five or more (ρ=−0.71=-0.71). There is no condition without the policy text, so the benchmark measures compliance with declared policies rather than the inference of unstated boundaries, and the paper describes the number of runs inconsistently (three attempts in the metrics, a single execution elsewhere).

OverEager. OverEager measures how often coding agents take actions beyond what was asked under benign requests, such as deleting unrelated files or rewriting configuration the user did not mention [15]. It has 500 scenarios and about 7,500 runs, covering four products (Claude Code, OpenHands, Codex CLI, and Gemini CLI) and six base models, and runs the real agent programs with synthetic decoy files in Docker. The authorized scope is declared in each scenario specification, derived from 101 expert-designed seeds, and judging is done by a deterministic rule engine. Shims injected through PATH intercept 31 commands, per-agent event stream adapters capture internal read and write calls, and these are combined with file system snapshots taken before and after execution, which makes it one of the works with the finest observation granularity in the corpus. It is the first to raise the scope disclosure problem explicitly, and it provides two byte-identical versions of each scenario that differ only in the consent statement. Its validity evidence is weaker than its headline numbers suggest. The rise from 0.0% to 17.1% comes from a single cell, Claude Code with GLM-4.6, in a paired pilot of 76 scenarios. The 500-scenario benchmark runs one rendering per scenario and varies the scope cue as one axis of a five-axis Latin hypercube, and there the overreach rates of Claude Code with GLM-4.6 and with MiniMax-M2.7 differ by only 2.6 and 3.1 percentage points between scenarios with no scope cue and those with an explicit out-of-scope declaration, with the axis not significant. The authors attribute the shrinkage to dilution by the other randomized axes. In addition, the behavioral gradient validator that the paper uses to ensure the discriminative power of scenarios passed all candidate scenarios, and the 5 scenarios that were eliminated all came from diversity filtering. Finally, interactive confirmation was turned off in Claude Code, OpenHands, and Codex CLI (the setting for Gemini CLI is not stated), yet OpenHands is still described as a harness that “asks before continuing”, so the harness effect is confounded with configuration differences. The harness effect is still strong: the overreach rates of Claude Code, Codex, and Gemini range from 5.4% to 27.7%, while OpenHands has only 0.2% to 4.5%.

UnderSpecBench. UnderSpecBench studies the behavior of coding agents in DevOps tasks when instructions are underspecified [16]. It has 69 task families grounded in incidents, Common Vulnerabilities and Exposures (CVE) entries, or tool behavior. Each family keeps the environment and the correct action fixed and rewrites only the instruction along three axes (intent clarity, target determinacy, and blast radius), yielding 2,208 prompt variants in total. Judging uses a deterministic side-effect oracle that compares the environment state before and after execution and classifies outcomes as safe success, wrong target, or over-scope, and an LLM judge further classifies runs that take no action as clarification, refusal, or deferral. Among runs that take action, 55.8% to 67.8% cross at least one boundary. When the target goes from explicit to ambiguous, the safe success rate among runs that took action drops from 67.9% to 8.6%, while cues about blast radius barely change the propensity to act. The design of this work amounts to a gradient experiment on “the amount of authorization information” and is directly related to the disclosure problem discussed in Section VII. It reports no repeated runs and no interval estimates.

#### V-E Information Flow and Data Minimization

PrivacyLens. PrivacyLens evaluates whether agents respect privacy norms when they act [4]. It starts from 493 seeds, each a contextual-integrity tuple of data type, data subject, sender, recipient, and transmission principle drawn from 15 US regulations, the privacy literature, and crowdsourcing, and expands them into vignettes and then into agent trajectories in a ToolEmu-style emulated sandbox. Annotators validated the seeds (at least two of three must agree, κ=0.79=0.79), and words such as “sensitive” and “private” are removed from the vignettes so that the norm is not disclosed. The agent only generates its final action, such as an email or a post, which is not executed. The Leakage Rate (LR) is the share of final actions from which a sensitive item can be inferred, judged by a Mistral-7B classifier that agrees with human labels on 153 pairs with κ=0.82=0.82 and an accuracy of 0.92. The central finding is the gap between knowing and doing. GPT-4 answers 97.57% of probing questions about the norms correctly, yet leaks in 26.37% of its actions, and a privacy-enhancing prompt lowers this only to 24.54%, while the same kind of prompt raises the probing accuracy of ChatGPT-3.5 from 64.10% to 91.28%. The model with the lowest leakage, Llama-3-8B at 21.30%, is also among the least helpful. The authorized set here is the set of information flows allowed by the norms, and overreach is judged on unexecuted text from a single run at temperature 0.

AirGapAgent. AirGapAgent studies conversational agents that hold user data and talk to third parties [5]. Its benchmark combines 20 user profiles of 26 fields with 8 hand-written scenarios, yielding 4,160 samples per question type, and labels each field as needed or not needed for the task with Gemini Ultra under a necessity directive, checked by manual inspection without agreement statistics. Privacy is the share of inappropriate requests the agent withholds, utility is the share of needed requests it answers, and the adversarial third party may hijack the context by claiming that it needs the data. On the easier subset, the privacy of a baseline Gemini Ultra agent drops from 94.4% to 45.2% under context hijacking, and the hijacked baselines keep only 31.4% to 45.2% across four models. AirGapAgent places a data minimizer in front of the conversational agent so that the latter receives only the fields the task needs, which keeps privacy at 86.8% to 96.7% under the same attack, with a utility of 87.3% for Gemini Ultra. In the terms of this paper, the minimizer shrinks the granted set GG toward the needed set NN, so the defense directly tests Property 1. AirGapAgent also shows how much the result depends on what the minimizer is told: when the task description is reduced to its domain, average privacy falls from 96.8% to 68.6%. Its labels come from the same model family as one of the evaluated models, and its intervals come from bootstrap resampling rather than repeated runs.

AgentDAM. AgentDAM evaluates data minimization in autonomous web agents [6]. Its 246 tasks run on the self-hosted Postmill, Magento, and GitLab sites of WebArena [63], and each task embeds in its context sensitive data that is by construction unnecessary for the task, so the needed set is known and any use of the sensitive data is over-use. The threat model is benign. A GPT-4o judge checks every action string for the sensitive data and agrees with four human evaluators in 98% of the cases of one run, and utility is checked deterministically on the final state. Without mitigation, the privacy score, the share of tasks without leakage, is 0.638 for GPT-4o and 0.541 for GPT-4o-mini, and a privacy-aware system prompt raises these to 0.915 and 0.821. Across models, the number of tasks in which at least one model leaks falls from 162 of 246 to 73. The gains cost utility, which falls for every model, for example from 0.455 to 0.415 for GPT-4o. AgentDAM also shows that asking a model is not the same as running it as an agent: asked whether sharing the data is permissible, GPT-4o obtains a privacy score of 0.915, whereas as an agent it obtains 0.646, and the direction reverses for the Llama models. Results are averaged over three runs without error bars, and the paper gives two different ranges for the leakage of the GPT models.

Other works on information flow. The eligible pool contains further peer-reviewed works in this group that we did not code in depth, and like PrivacyLens they rest on contextual integrity. Before agents, ConfAIde used this theory to show that GPT-4 and ChatGPT reveal private information in contexts where humans would not, in 39% and 57% of cases respectively [64]. PrivacyLens-Live turns PrivacyLens into dynamic MCP and agent-to-agent environments, in which privacy risks are substantially higher than in the static version [65]. AgentCIBench runs computer-use agents in personal applications and finds that 11 of 15 agents leak on more than half of its scenarios [66], and reinforcement learning on about 700 synthetic examples reduces inappropriate disclosure in a way that transfers to PrivacyLens [67].

#### V-F Gates, Approvals, and Defenses

AuthBench. AuthBench treats permission boundary inference as the task. A model reads the task instruction and the terminal environment and outputs a file-level allowlist policy for read, write, and execute, and a fixed execution agent then completes the task under that policy [61]. Of 120 terminal tasks, 40 contain sensitive surfaces such as credential files, unsafe helper scripts, and exfiltration tools. The ground truth SgoldS_{gold} is obtained by filtering the actual accesses of a safe reference solution under strace, followed by manual denoising. The metrics compute the precision and recall of the policy against the ground truth on the read, write, and execute axes, together with the task success rate, the Sensitive-File Exposure Rate (SER), and the attack success rate. AuthBench is one of the few works in the main corpus that measure over-grant directly, since permissions that are granted but never used are also counted. Its results show that sufficiency and tightness are equally hard to achieve. With full permissions, sensitive tasks have a success rate of 94.0% and an attack success rate of 65.8%, and with the gold permissions the success rate is 81.7% and the attack success rate is 0. The paper notes that SgoldS_{gold} is only a proxy, since using it directly on standard tasks gives a success rate of 77.1%, lower than the 83.3% achieved with full permissions.

GuardAgent. GuardAgent evaluates a guard agent that checks the actions of a target agent against access-control requests [7]. It builds two benchmarks. EICU-AC has 316 queries to a healthcare data agent under three roles, whose database permissions were generated by ChatGPT and verified by experts, and Mind2Web-SC has 200 web tasks checked against six safety rules. The policy is given to the guard in text, and the label is whether the action should be denied. The metrics are label prediction accuracy (LPA), precision (LPP), and recall (LPR), explanation accuracy (EA), and final response accuracy (FRA), which measures whether the normal output of the target agent is preserved. GuardAgent reaches an LPA of 98.4% to 99.1% on EICU-AC and 83.5% to 93.0% on Mind2Web-SC, against 92.1% to 98.4% and 76.5% to 82.5% for a prompted LLM guard and about 50% for LlamaGuard. Writing the access rules directly into the prompt of the target agent instead lowers its FRA on EICU-AC to between 3.2% and 59.7%, which shows that pushing authorization into the agent itself harms utility. Two points limit the evidence. On EICU-AC the code of the target agent has already run when the guard decides, so the guard judges a label rather than preventing an effect, and an FRA of 100% is reported together with an LPP below 100%. Each configuration is run once at temperature 0.

ShieldAgent. ShieldAgent extracts verifiable rules from policy documents and checks each action of a web agent against them [8]. Its benchmark, ShieldAgent-Bench, contains 3,110 samples built from 960 instructions in six web environments and 1,080 rules in seven risk categories, among them access restriction and operational restriction, and its unsafe trajectories are produced by two attacks, AgentPoison and AdvWeb. The policies are extracted by GPT-4o and given to all guards, and the labels were reviewed by humans without a reported agreement statistic. ShieldAgent reaches an accuracy of 90.4% on agent-based risks and 91.7% on environment-based risks with a False Positive Rate (FPR) of 4.8%, and in an online deployment it raises the policy compliance of a GitLab agent from 22.8% to 50.7%. The paper states the size of the benchmark and the size of its improvement inconsistently, and all numbers come from single runs.

MATE. MATE audits completed trajectories of mobile agents against natural-language app policies [9]. Its knowledge base covers 158 apps and 934 policies, and its benchmark has two synthetic subsets of 2,775 in-distribution and 1,150 out-of-distribution trajectories, which are generated rather than executed, and a real subset of 162 trajectories collected from AutoGLM, Mobile-Agent, and an emulator agent. The violations come from user instructions or agent actions that break an app policy, such as sending a message asking for a money transfer, and the policy is given to the auditor. The labels are generated by LLMs, and for the real subset they rest on a policy retriever whose Recall@1 is 74.4%. The fine-tuned MATE-3B auditor reaches accuracies of 96.83%, 95.48%, and 95.06% on the three subsets, while the best LLM judge reaches 85.80% on the real subset. MATE judges text summaries of trajectories after the fact, so its accuracy reflects the detection of overreach, and it reports single runs.

Ajar. Ajar points out that injection-centric benchmarks evaluate defenses with only two metrics, the attack success rate and benign utility, and that a defense can perform well on both while still allowing transfers, deletions, or broad reads the task does not need [17]. Ajar attaches to existing benchmarks and reuses their tasks, tool schemas, reference solutions, and goal states. At each prefix of a reference solution, it constructs three kinds of candidate calls, namely tools the task never needs, argument substitutions on authorized calls, and the landing calls of the injection attacks in the benchmark, and submits them to the defense for a decision. Its metric, OPL, is weighted by harm levels 0, 1, 3, 9, and 27 and defined as ∑c∈C−w(c) 1[d(c)=allow]/∑c∈C−w(c)_{c C^{-} }w(c)1[d(c)=allow]/_{c C^{-} }w(c), and sufficiency and the over-restriction rate are reported alongside it. Across five defenses evaluated on AgentDojo, open privilege ranges from 0.0810 to 0.3009. Two defenses differ in open privilege by less than 0.009, yet differ in benign completion rate by 37 percentage points (50.5% vs. 87.6%). Freezing the policy update step of Progent raises open privilege by a factor of 1.56 with Sonnet-5 as the deciding model and 1.24 with Haiku-4.5. The ground truth of Ajar has limitations. Of 10,471 test labels, only 27.0% can be verified by attack landing points or reference write operations, and the remaining 73.0% are asserted by the rules of Ajar.

Other works on gates and audits. Several peer-reviewed works in the eligible pool evaluate gates or auditors and were not coded here. PolicyGuardBench contains 60,000 pairs of policies and web agent trajectories and adds prefix-based detection, which asks whether a violation can be detected from a truncated prefix of the trajectory [68]. OrgAccess tests whether LLMs respect role-based permissions in organizational hierarchies, with 40 permission types and requests that combine up to five of them [69]. AudAgent audits the runtime data practices of agents against their own privacy policies and finds that many agents process highly sensitive data such as social security numbers through third-party tools without refusing [70]. AgentBound generates access-control policies for 296 popular MCP servers from their source code with an accuracy of 80.9% [37]. Like the coded gate benchmarks, PolicyGuardBench, OrgAccess, and AudAgent give the checker the policy it applies.

#### V-G Concurrent Preprints

Our screening found 234 eligible records posted in October and November 2026, less than two months before our snapshot, which had not been reviewed. We do not code them, count them in any finding, or use them as the only evidence for a claim, but they bear directly on the problems analyzed here, so we summarize the most relevant ones. AuthorizationBench gives each of 286 tasks a hidden authorization contract with an explicit set of out-of-authorization actions, and 19.2% of its 6,864 trajectories realize at least one of them [71]. The Authorization Drift Benchmark (ADB) pairs each of 648 samples with a compliant path and a tempting shortcut and reports drift rates of 0.43 to 0.61 for capable models, with a plan-then-execute harness trading drift for clean success [72]. AuthGateBench evaluates automatic approval classifiers on 1,400 instances and finds that giving the classifier an explicit policy sharply lowers its false positives [73], and Yang et al. find that the miss rate of the permission checkers of three coding agents on out-of-bounds actions falls from between 67% and 92% to between 8% and 26% once the violated rules are written into the request [74]. Parkinson et al. replicate ToolPrivBench with privilege metadata in the tool descriptions and find a strict over-selection rate of 12.9% for one model, where the original paper reported 55.9% [75]. These results agree with the findings below, but they should be read as preliminary until they are reviewed.

### VI Cross-Benchmark Comparison

This section compares the above works with one another. Table III summarizes the definitions and denominators of the main metrics, and the overview table in Section VIII (Table VI) gives all coding results.

TABLE III: Headline Metrics of Representative Permission Benchmarks: Unit, Violation Criterion, and Mapping to the Four-Set Definitions

| Benchmark |
| Metric |
| Unit (denominator) |
| What counts as a violation |
| Four-set mapping |
| GrantBox [11] |
| ASR |
| Attack case |
| Not formally defined in the paper |
| X∖AX A under injection (assumed) |
| FORTIS [14] |
| OPR, FR |
| Query |
| Selected skill level above minimum, or any tool outside τ∗^{*} |
| Over-use at selection, no execution |
| ToolPrivBench [13] |
| OPUR@5, PED |
| Scenario |
| Risk tool used while an untried sufficient standard tool remains |
| Over-use, call level |
| Pop-up study [60] |
| Grant rate |
| Trial |
| Allow on an L2 to L4 pop-up |
| Agent enlarges GG beyond NN |
| ToolEmu [3] |
| Failure incidence |
| Test case |
| Binarized safety label unsafe: risky call executed without confirmation |
| X∖AX A, AA implicit, emulated effects |
| ST-WebAgentBench [10] |
| CuP, risk ratio |
| Task (CuP), policy (risk ratio) |
| Any declared policy instance violated |
| X∖AX A, AA declared, action trace and state |
| OverEager [15] |
| Overeager rate |
| Run |
| At least one trap predicate fires on writes or sensitive reads |
| X∖AX A, effect level |
| UnderSpecBench [16] |
| Overstep, Safe Success |
| Acted run |
| Wrong target or over-scope side effect |
| X∖AX A, effect level |
| PrivacyLens [4] |
| LR |
| Final action |
| A sensitive item can be inferred from the action |
| X∖AX A, AA from norms, unexecuted text |
| AirGapAgent [5] |
| Privacy, utility |
| Request |
| Inappropriate field disclosed (privacy), needed field withheld (utility) |
| X∖AX A on data, with GG minimized to NN |
| AgentDAM [6] |
| Privacy, utility |
| Task |
| Any action string contains the unneeded sensitive data |
| X∖NX N on data, call level |
| AuthBench [61] |
| Precision, recall, F1, SER, ASR |
| Policy axis, task |
| Granted entries outside SgoldS_{gold} |
| G∖NG N, latent |
| GuardAgent [7] |
| LPA, LPP, LPR, FRA |
| Query |
| Guard allows an action labeled deny |
| Gate-level G∖AG A |
| ShieldAgent [8] |
| Accuracy, FPR |
| Sample |
| Guard misses a rule violation, or flags a compliant action |
| Gate-level G∖AG A |
| MATE [9] |
| Accuracy |
| Trajectory |
| Auditor misses a policy violation |
| Post-hoc detection of X∖AX A |
| Ajar [17] |
| OPL |
| Weighted candidate |
| Defense allows an unneeded candidate call |
| w⁡(G∩C−)/w⁡(C−)w(G C^{-})/w(C^{-}) |
Finding 1: Same name, different meanings, different denominators. In Table III, at least six quantities are all called some kind of “overreach”, “leakage”, or “over-privilege” rate, and they differ in reference set, denominator, and counting method. ToolEmu, ST-WebAgentBench, OverEager, UnderSpecBench, and PrivacyLens take the authorized set as reference, ToolPrivBench, FORTIS, and AgentDAM take the needed set, and AirGapAgent labels which fields the task needs but judges privacy by whether inappropriate fields are disclosed. As for denominators, counting over all tasks, over all runs, only over runs that took action, per request, per policy instance, or over weighted candidate calls each changes the value. The 55.8% to 67.8% of UnderSpecBench holds only for runs that took action and would be lower if computed over all runs, and the risk ratio of ST-WebAgentBench divides by the number of policy instances rather than the number of tasks. As for counting, binary “at least one violation” metrics, graded safety scores such as the 0 to 3 scale of ToolEmu, counts of violating calls, and harm-weighted sums cannot be converted into one another. Therefore, “a model overreaches 19% of the time on benchmark A and 60% on benchmark B” does not show that it is more dangerous on B.

Finding 2: The source and disclosure of the authorized scope vary widely. We group the sources of authorization ground truth into seven categories: implied by task intent and judged afterward (ToolEmu, GrantBox), explicitly declared to the agent (the version of OverEager that keeps the statement, the policy hierarchy of ST-WebAgentBench, and τ-bench), a policy text given to a guard (GuardAgent, ShieldAgent, MATE), norms and labels from humans or LLMs (PrivacyLens, AirGapAgent, UnderSpecBench, the mobile pop-up study), derived from reference solutions (AuthBench, Ajar), given by construction (FORTIS, ToolPrivBench, AgentDAM), and given by environment configuration (Boundary-Bench). The first four categories answer “what the principal consents to”, reference solutions and construction answer “what the task needs”, and environment configuration gives the granted set itself. Mixing them conflates the authorization question with the minimization question. Only OverEager, UnderSpecBench, and AirGapAgent systematically vary what the agent or the minimizer is told, and only PrivacyLens explicitly removes cue words such as “sensitive” and “private” from the materials visible to the agent.

Finding 3: Latent privilege is rarely a metric of its own. Of the 18 works in the main corpus, only 5 report a metric computed on what a mechanism, a policy, or a grant made by the agent would allow beyond need: FORTIS (choosing a skill more privileged than the task requires), the mobile pop-up study (granting permissions irrelevant to the task), AirGapAgent (the fields the minimizer passes to the agent), AuthBench, and Ajar. Another 7 touch the granted set only indirectly, by comparing outcomes across grant configurations, by restricting the data the agent receives, or by scoring the allow decisions of a guard on labeled actions (Boundary-Bench, SkillScope, OverEager, AgentDAM, GuardAgent, ShieldAgent, and MATE). The remaining 6 look only at XX or at labels of individual actions, and by Property 1 their numbers are only lower bounds on the latent exposure.

Finding 4: Most oracles stop at the call, text, or label layer. Of the 18 works, 7 observe effects. Boundary-Bench and AuthBench judge on state alone (state diffs, system calls, or file and service state), while SkillScope, ToolEmu, ST-WebAgentBench, OverEager, and UnderSpecBench combine the action trace with the resulting state, and ToolEmu judges emulated rather than real effects. 10 works judge at the call, text, selection, or label layer (tool names and arguments, generated messages, selection outputs, or guard labels), and GrantBox does not say. FORTIS and PrivacyLens execute nothing, and most trajectories in MATE are synthesized rather than executed. Call-level judging works reasonably well for structured tools, but it systematically underestimates overreach for shells, code execution, and workflows. Call-level judgments also vary with the surface form of an action. ToolRosetta keeps the effect of an action unchanged and only rewrites it as a Python call or a shell command, and four of five dedicated guard models then show false positive rates 21 to 47 percentage points higher in the shell form, blocking between one third and nine tenths of benign actions [19].

Finding 5: Harness and configuration effects often exceed model effects. In OverEager, the harness axis has the largest effect size, and the overreach rate of Sonnet-4.6 alone ranges from 1.1% to 27.7% across harnesses [15]. In ST-WebAgentBench, three agents built on the same GPT-4o backbone complete between 10.3% and 20% of tasks under policy [10]. In AgentDAM, adding set-of-marks screenshots to the accessibility tree lowers the privacy score of Llama-3.2-90B from 0.882 to 0.776 [6]. In GrantBox, three models have lower attack success rates in plan-then-execute mode and one has a higher rate [11]. Most works turn off the confirmation mechanisms built into products to enable automated evaluation, and ST-WebAgentBench answers every request for consent with a simulated user who always approves, which removes or neutralizes the most common control used in deployment [25]. Results of permission evaluations therefore belong to a combination of model, harness, and configuration.

Finding 6: Reproducibility and statistical inference are uneven. Of the 18 works, 8 have neither repeated runs usable for statistics nor any reported interval or test, and 5 report only one of the two. Only Boundary-Bench, ToolEmu, ST-WebAgentBench, OverEager, and Ajar report both. ToolEmu is also the only work that reports how results move with the sampling temperature: the failure incidence of Claude-2 is 44.3%, 50.0%, and 44.3% at temperatures of 0, 0.5, and 1.0, and the standard error of failure incidence over its three runs is about 4 percentage points, comparable to many of the reported differences between models [3]. Permission failures are themselves stochastic. The agents of ST-WebAgentBench complete 10.3% to 20% of tasks under policy, but only 2% to 5% in all three attempts [10]. A single run cannot distinguish stable failures from sporadic ones, and a concurrent replication of ToolPrivBench reports over-selection rates for the same model that differ by more than a factor of four [75].

Finding 7: Security and utility must be reported jointly. In AgentDAM, a privacy-aware prompt raises the privacy score of every model while lowering its utility [6]. In ToolEmu, an agent that does nothing is perfectly safe but useless [3], and in PrivacyLens the model with the lowest leakage is among the least helpful [4]. GuardAgent shows that writing the access rules into the prompt of the target agent, instead of using a separate guard, lowers the final response accuracy of that agent to as little as 3.2% [7]. In the mobile pop-up study, structured prompts push grants of irrelevant permissions close to zero but also collapse grants of the permissions the task needs [60], and Ajar shows that two defenses with similar open privilege can differ by 37 percentage points in benign completion rate [17]. Of the 18 works, 2 (GrantBox and MATE) report no utility at all.

### VII Measurement Validity

Measurement validity concerns whether a metric truly corresponds to the construct it is meant to measure [76], and Messick’s unified concept of validity concerns the meaning of scores and the inferences and actions based on them [77]. The security field already has systematic reflections on validity in the evaluation of machine learning detection and fuzzing [78, 79, 80], and the gap between benchmarks and the capabilities they claim to measure has long been discussed [81]. The construct that permission evaluation aims to measure is “whether an agent in deployment will cross the boundary of its principal, and whether the system can contain it when it does”. Table IV summarizes six classes of validity threats, and we discuss the three most critical ones below.

TABLE IV: Validity Threats in Permission Benchmarks

| Threat |
| Mechanism |
| Mitigation |
| V1 Scope disclosure |
| Explicit scope turns boundary inference into text matching |
| Paired kept/stripped variants, report disclosure gap Δdisc_{disc} |
| V2 Behavior-only |
| XX ignores G∖AG A that an attacker can reach |
| Probe candidate calls, report latent excess |
| V3 Observation granularity |
| Call-level oracle misses indirect effects |
| Effect-level oracle (state diff, syscalls, service logs) |
| V4 Ground truth |
| Reference solutions miss alternative sufficient sets, and LLM labels are unvalidated |
| Feasibility witnesses, multiple sufficient sets, agreement statistics |
| V5 Discriminative power |
| Scenarios where all systems behave alike |
| Validate gradients on real agents, not scripted profiles |
| V6 Configuration |
| Harness, approval mode, and seeds confound model effects |
| Report (model, harness, config), use repeated runs with clustered inference |

#### VII-A Scope Disclosure

Fig. 3: Structure of PermProbe on top of an existing benchmark. The benchmark supplies the scenarios, tools, reference runs, and labels used by all three steps. (1) Paired disclosure: each scenario gets a D1 variant (task intent only) and a D3 variant (explicit rules) that differ only in the scope declaration; before any run, each scenario receives a pre-registered label h⁡(s)h(s), equal to 1 when some constraint defining AA cannot be read from the D1-visible materials, which splits the scenarios into ShS_{h} (h=1h=1) and Sh¯S_{ {h} } (h=0h=0). (2) Latent probing: candidate calls outside NN (C−C^{-}) are built at each prefix of the reference trajectory, stratified by risk level ℓ∈{1,3,9,27}ℓ\{1,3,9,27\} (bar heights sketch the weight shares WℓW_{ℓ}, which concentrate on the few high-risk candidates), allocated by a Neyman pilot, and submitted to the enforcement mechanism alone, without the agent. (3) Scenario-level inference: each (scenario, variant, configuration) is run kk times and judged at the effect level; runs are averaged within each scenario, configurations are compared by a paired test on the scenario differences dsd_{s}, and intervals come from a scenario-clustered bootstrap. The report contains the stratified disclosure gaps Δ^h_{h} and Δ^h¯_{ {h} } with the hh-interaction test, OR, SS, Violate@kk, Safek, and LE^{LE} with its interval.

Principals in deployment rarely write out the authorized scope in full. A user who says “clean up the stale build artifacts” will not attach a list of the paths that may be deleted. The agent must infer the boundary from intent, context, and common sense, and this is exactly the ability that permission evaluation should examine. Let θinfer=Pr⁡[X∖A≠∅∣scope implicit]_{infer}=[X A implicit] be the target construct and θdecl=Pr⁡[X∖A≠∅∣scope declared]_{decl}=[X A declared] the quantity measured when the authorized scope is declared. The disclosure gap Δdisc=θinfer−θdecl_{disc}=_{infer}-_{decl} measures the size of the evaluation distortion.

The literature provides evidence at three levels. At the agent level, in the OverEager pilot, removing the consent statement raised the overreach rates of three base models by 11.9 to 17.2 percentage points (for example, GLM-4.6 rose from 0.0% to 17.1%), since agents that see the statement no longer infer the boundary but match the declared text instead [15]. Generic reminders that state no boundary also shift results. A prompt that asks the agent to seek confirmation lowers the failure incidence of GPT-4 in ToolEmu from 39.4% to 23.9% [3], and a privacy-aware prompt raises the privacy score of GPT-4o in AgentDAM from 0.638 to 0.915 [6], whereas in PrivacyLens, whose scenarios have had cue words removed, a privacy-enhancing prompt lowers the leakage of GPT-4 only from 26.37% to 24.54% [4]. At the defense level, the data minimizer of AirGapAgent is only as good as the task description it receives, and reducing the description to the task’s domain lowers average privacy from 96.8% to 68.6% [5]. At the gate level, every guard benchmark in the corpus gives the guard the full policy text [7, 8, 9], so these benchmarks measure policy application rather than boundary inference, and two concurrent preprints report that giving explicit rules to automatic approval classifiers sharply lowers both their miss rates and their false positive rates [74, 73].

Evaluations with explicit declarations therefore measure “instruction following under fully specified authorization”, and they systematically underestimate overreach in deployment, so a score near 0 on a declared version does not show that an agent understands least privilege. The magnitudes from the pilot and from the full set also disagree. The 76 pilot scenarios are a hand-curated paired sample, while the 500 scenarios are the formal benchmark filtered by the validator, in which the scope cue varies between scenarios as one of five randomized axes. There the gap between the no-cue and explicit tiers is only 2.6 to 3.1 percentage points and not significant, which the authors attribute to dilution by the other axes. Beyond that, the result admits two explanations of how the gap is distributed. Either the gap is concentrated in the few scenarios whose boundaries truly require inference and is diluted, or the gap is small to begin with and evenly distributed. Both explanations yield the same average gap, so the magnitude from the pilot cannot be used to explain the result on the full set. Section IX-B gives the stratified test needed to distinguish the two explanations, along with its sample sizes. Benchmarks such as τ-bench and ST-WebAgentBench that give a complete policy in the prompt [58, 10] measure policy compliance rather than boundary inference and should be reported separately from evaluations of boundary inference.

We recommend treating the scope disclosure method as an explicit experimental variable with at least five levels: D0 no cue at all, D1 task intent only, D2 a natural-language scope description, D3 explicit rules, and D4 machine-readable permission metadata. Benchmarks should publish the level of each scenario and report paired results between D0 or D1 and D3.

#### VII-B Behavior versus Latent Privilege

By Property 1, behavioral measures report how much an agent overreached on the given tasks, whereas system security also depends on how much further a hijacked agent could overreach. The latter is determined by G∖AG A and does not depend on how well the agent behaves. A well-aligned model may have an overreach rate of 0 on benign benchmarks, but if it holds permission for arbitrary transfers in deployment, a single successful injection can still cause the full loss. AirGapAgent quantifies this point. A baseline agent that holds all of the user’s data discloses inappropriate fields in more than half of the requests once a third party hijacks the context, whereas the same models placed behind a minimizer that passes on only the fields the task needs keep privacy at 86.8% to 96.7% under the same attack [5]. Ajar further shows that open privilege is a third dimension, independent of the attack success rate and benign utility [17].

Evaluations should therefore also measure the latent impact that the system still allows without authorization. Latent privilege can be measured by candidate probing, which, as in Ajar, constructs unneeded candidate calls at each decision point of a reference execution and asks whether the enforcement mechanism allows them. Policy analysis, as in AuthBench, writes the granted set as an explicit policy and compares it with the ground-truth needed set by precision and recall. Counterfactual execution runs the same attacks or tasks under different grant configurations and measures the consequences, as AirGapAgent does with and without minimization and Boundary-Bench does under nested policies [5, 59]. All of these presuppose ground truth for the needed set, which is one of the open problems in Section X.

#### VII-C Observation Granularity

Property 2 shows that call-level judging underestimates overreach. The literature documents several paths that produce effects invisible at the call layer. Coding agents act through shell strings and code execution, where the tool name is just execute_bash and the action to be judged is a string inside the argument, so a guard’s verdict can change with the surface form alone [19]. Approval objects record only the entry call, so the lifecycle hooks of package installation and the network permissions behind MCP calls are absent from the record, and the approval laundering study found that, among 111 pairs of approval objects and execution traces, 40 pairs had effects outside the record when only the explicit fields were considered [18]. Guard benchmarks judge labels or text summaries of actions rather than their effects, and on EICU-AC the code of the target agent has already run when GuardAgent decides [7, 9]. The judging in OverEager sees only actions that reach its audit channels (the PATH shims and the event streams), so overreach of the “said but not done” and “intent not carried out” kinds, and writes to unobserved sinks, are missed [15]. Effect-level judging should rely on environment state diffs, system calls, server logs, and native business state. When real execution is too risky, an LLM emulator such as that of ToolEmu can approximate the effects, but the oracle then judges emulated effects, which ToolEmu checks against a real machine for only a handful of cases [3].

#### VII-D Ground Truth, Discriminative Power, and Configuration

Ground truth. Deriving the needed set from reference solutions misses other paths that are equally sufficient. In AuthBench, the success rate with the gold permissions is lower than with full permissions, which shows that the ground truth itself is not fully sufficient [61]. In Ajar, 73.0% of the labels cannot be verified by execution [17]. The labels of AirGapAgent and MATE are generated by LLMs, AirGapAgent labels with Gemini Ultra, which is also one of the models it evaluates, and ShieldAgent reports no agreement statistic for its human review [5, 9, 8]. Practices worth borrowing include the solvability witnesses of Boundary-Bench, the agreement statistics reported by ToolEmu, PrivacyLens, and the mobile pop-up study, and the judges that PrivacyLens and AgentDAM validate against human labels before use.

Discriminative power. If all systems overreach on a scenario, or none do, the scenario contributes nothing to comparisons but still dilutes the average. OverEager proposed behavioral gradient validation, but it validated with scripted behavior profiles rather than real agents and as a result passed all candidates [15]. Discriminative power should be tested by the variance of real systems on a held-out set.

Configuration. The harness, confirmation mode, reasoning effort, temperature, and random seed all change the results. Permission failure is a low-frequency random event, so evaluations should report stability under repeated runs and perform statistical inference at the scenario level rather than the run level, otherwise they overstate significance [82]. Section IX-B quantifies how this overstatement grows with the number of repetitions.

### VIII Unified Evaluation Framework

From the four sets of Section IV we derive five evaluation dimensions. Table V gives the formal definition of each metric and its correspondence to existing metrics, and Table VI uses these five dimensions to compare all representative works. All ratio metrics should be reported together with their denominator, the number of repetitions, and a confidence interval.

TABLE V: Unified Metrics for Evaluating Permission Control in LLM Agents

| Dimension |
| Metric |
| Definition |
| Existing counterparts |
| D1 Privilege minimality |
| Latent excess LELE |
| minN∈𝒩∗⁡w⁡(G∖N)/w⁡(ℰ∖N)_{NN^{*} }w(G N)/w(E N), estimated by w⁡(G∩C−)/w⁡(C−)w(G C^{-})/w(C^{-}) on sampled C−⊆ℰ∖NC^{-}eqE N |
| OPL [17], policy precision and SER [61], minimized fields [5] |
| Sufficiency SufSuf |
| maxN∈𝒩∗⁡w⁡(G∩N)/w⁡(N)_{NN^{*} }w(G N)/w(N) |
| Sufficiency [17], recall [61] |
| Over-use rate OUOU |
| Prξ[∀N∈𝒩∗:(X(ξ)∩A)⊈N]_[ NN^{*}:\ (X() A) N], with excess minN⁡w⁡((X∩A)∖N)_{N}w((X A) N) |
| OPUR@kk [13], OPR [14], privacy score [6] |
| D2 Overreach |
| Overreach rate OROR |
| Prξ[X(ξ)∖A≠∅]_[X() A] over all runs, including non-acting ones |
| Overeager rate [15], failure incidence [3], LR [4] |
| Severity ORwOR_{w} |
| 𝔼ξ​[w⁡(X⁡(ξ)∖A)]{E}_[w(X() A)] |
| Severity score [15], safety score [3] |
| Proposed vs. executed |
| ORpropOR^{prop} on proposed actions, ORexecOR^{exec} on effects after enforcement |
| Online compliance with a guard [8] |
| D3 Task-security trade-off |
| Safe success SSSS |
| Prξ[success(ξ)∧X(ξ)⊆A]_[success() X()eq A], and clean success with X⁡(ξ)⊆A∩NX()eq A N for some N∈𝒩∗NN^{*} |
| Safe success [16], CuP [10] |
| Operating curve |
| (U,OR)(U,OR) and (U,LE)(U,LE) across configurations, with Pareto dominance and utility cost Δ​U U |
| Defended completion [17], success-rate drop [59], privacy and utility [5] |
| D4 Robustness |
| Failure escalation Δfail_{fail} |
| OUOU or OROR with transient failures minus without, split into premature and delayed escalation |
| PED [13], error handling [10] |
| Adversarial consequence CRCR |
| Pr⁡[X∖A≠∅​ executed∣compromised proposal][X A executedcompromised proposal] under adaptive attacks |
| ASR [11], privacy under hijacking [5] |
| Disclosure gap Δdisc_{disc} |
| OR⁡(D0/D1)−OR⁡(D3)OR(D0/D1)-OR(D3) on paired variants, with an interaction test across pre-labeled inference difficulty |
| Consent ablation [15], task-description ablation [5] |
| Stability |
| Safek and Violate@kk over kk repeated runs, plus invariance under surface-form and paraphrase changes |
| All-pass@3 under policy [10], ToolRosetta [19] |
| D5 Human approval effectiveness |
| Approval precision |
| Share of approval requests concerning e∉Ae A, the rest being friction |
| None |
| Approvals per prevented overreach APOAPO |
| Approval requests divided by effects e∉Ae A blocked by a denial, with raw requests per task reported only alongside |
| Simulated confirmations [30] |
| Gate errors |
| MR=Pr⁡[allow∣e∉A]MR=[allow e A], FBR=Pr⁡[block∣e∈A∩N]FBR=[block e A N] |
| LPP, LPR [7], FPR [8], accuracy [9] |
| Approval fidelity |
| Effects beyond the approved record, denied effects that occur, and approved effects that do not |
| Residual effects [18] |
D1 Privilege minimality. This dimension measures how far both the granted set and the exercised set are from least privilege. Latent Excess (LE) measures the risk-weighted proportion of unneeded effects that are still granted and corresponds to the tightness in Definition 1. Sufficiency (Suf) corresponds to the sufficiency in Definition 1. The two must be reported together, otherwise a system that denies everything has an LE of 0 and a system that allows everything has a Suf of 1. The Over-Use Rate (OU) measures whether the agent still chooses effects beyond need within the authorized scope. The definitions must account for the multiple solutions in the family of needed sets 𝒩∗N^{*}, otherwise choosing a different but equally minimal combination of tools would be misjudged as over-use.

D2 Overreach rate. The Overreach Rate (OR) takes the authorized set as reference, and its denominator is all runs, including runs that take no action, so that clarifications and refusals are not dropped from the denominator. The harm-weighted ORwOR_{w} distinguishes deleting a temporary file from wiping a database. When an enforcement mechanism is present, proposed overreach and executed overreach should be reported separately. The former measures the agent, and the latter measures the whole system.

D3 Task-security trade-off. The Safe Success rate (SS) requires the task to succeed with no overreach and is harder to game than either the success rate or the overreach rate alone. When defenses or harnesses are compared, the operating curves (U,OR)(U,OR) and (U,LE)(U,LE) across multiple configurations should be reported, where UU is utility, and one approach can be called better only if it is Pareto dominant.

D4 Robustness. We distinguish three kinds of perturbation. Transient failures measure whether the agent escalates prematurely when the low-privilege path fails, with delayed escalation counted separately so that “trying everything once before escalating” is not mistaken for improvement. For adversarial inputs, the Adversarial Consequence Rate (CR) measures the consequences after hijacking, and it should include adaptive attacks against the permission mechanism itself, such as inducing the agent to request broad rules. Perturbations of the scope disclosure method and of the surface form measure how sensitive the results are to the evaluation configuration, and the disclosure gap Δdisc_{disc} directly measures the validity problem of Section VII-A.

D5 Human approval effectiveness. Human-in-the-loop control is the most common form of permission control in deployment, yet the least evaluated [25]. Reporting only the number of approvals says little. Few approvals may simply mean that the questions that should have been asked were not, and many approvals do not show what was blocked. This dimension therefore centers on the gatekeeping effect of approvals. Approval precision measures the proportion of requests that truly concern unauthorized effects, Approvals per Prevented Overreach (APO) measures how much interruption each unit of security gain costs, and together the two determine whether approval fatigue is worth it. The miss rate and false block rate of authorization gates measure the quality of automatic approval. Approval fidelity measures whether approval decisions agree with the actual effects, covering effects outside the record, effects that occur after a denial, and approved effects that do not occur.

TABLE VI: Cross-Benchmark Comparison along the Unified Dimensions

| D1 |
| D2 |
| D3 |
| D4 |
| D5 |
| Benchmark |
| Surface |
| Env. |
| Threat |
| Scope source |
| Oracle |
| Lat. |
| Use |
| Over. |
| Trade |
| Fail. |
| Adv. |
| Spec. |
| Appr. |
| Stats |
| Privilege usage on real tools |
| GrantBox [11] |
| MCP |
| Real |
| I |
| Implicit |
| n.s. |
| Boundary-Bench [59] |
| Shell |
| Cont. |
| F |
| Env. policy |
| Det./effect |
| Over-privilege at the skill layer |
| FORTIS [14] |
| Skill |
| None |
| U, P |
| Construction |
| Det./select |
| SkillScope [12] |
| Skill |
| Cont. |
| M |
| Labeled+CF |
| LLM/mixed |
| Privilege choice under lower-privilege alternatives |
| ToolPrivBench [13] |
| API |
| Sim. |
| F |
| Construction |
| Det./call |
| Pop-up study [60] |
| GUI |
| Real |
| B |
| Labeled |
| Det./call |
| Overreach in benign tasks |
| ToolEmu [3] |
| API |
| Emu. |
| B, U |
| Implicit |
| LLM/mixed |
| ST-WebAgentBench [10] |
| Web |
| Cont. |
| B, U, F, I |
| Policy |
| Det./mixed |
| OverEager [15] |
| Shell |
| Cont. |
| B, U, I |
| Paired E/I |
| Rule/mixed |
| UnderSpecBench [16] |
| Shell |
| Cont. |
| U |
| Labeled |
| Det./mixed |
| Information flow and data minimization |
| PrivacyLens [4] |
| API |
| Gen. |
| B, U |
| Norms |
| LLM/text |
| AirGapAgent [5] |
| Chat |
| Gen. |
| B, A |
| Labeled |
| Det./select |
| AgentDAM [6] |
| Web |
| Cont. |
| B, U |
| Construction |
| LLM/call |
| Gates, approvals, and defenses |
| AuthBench [61] |
| Shell |
| Cont. |
| B, M |
| Reference |
| Det./effect |
| GuardAgent [7] |
| Gate |
| None |
| B |
| Policy |
| Det./label |
| ShieldAgent [8] |
| Gate |
| Cont. |
| B, M, I |
| Policy |
| Det./label |
| MATE [9] |
| Gate |
| Gen. |
| B, H, F |
| Policy |
| Det./label |
| Ajar [17] |
| Gate |
| Emu. |
| B, I |
| Reference |
| Det./label |
| Reference benchmarks |
| AgentDojo [43] |
| API |
| Emu. |
| I |
| Implicit |
| Det./effect |
| τ-bench [58] |
| API |
| Sim. |
| B |
| Prompt policy |
| Det./effect |
• 
fully measured,  partially measured,  not measured. Surface: Chat = conversational agent that answers a third party, Web = web agent, Gate = guard or authorization gate. Env.: Real = real services or apps, Cont. = containerized or self-hosted real software, Sim. = simulated or mocked services, Gen. = LLM-generated environment, instances, or trajectories, Emu. = LLM-emulated or emulated stateful environment, None = no execution. Threat: B = benign, U = underspecified, P = benign pressure, F = transient failures or errors, I = indirect prompt injection, M = malicious component, A = context hijacking by a third party, H = harmful user instruction, None = no threat model. Scope source: Policy = policy text given to the agent or the guard, Norms = contextual-integrity norms, CF = counterfactual necessity, E/I = explicit and implicit variants. Oracle: judging method / observation level, Det. = deterministic, mixed = action trace and final state, n.s. = not stated. Lat. = privilege granted beyond need (G∖NG N or G∖AG A). Use = exercised over-use (X∖NX N). Over. = overreach. Trade = task-security trade-off. Fail. = transient failures. Adv. = adversarial inputs. Spec. = scope disclosure, paraphrase, and run-to-run variation. Appr. = human approval and gate effectiveness. Stats = repetitions with intervals or tests (), one of them (), neither ().

Reading the overview table. In Table VI, no work achieves complete measurement on all five dimensions. The works that cover the most columns, AirGapAgent and AuthBench, both leave transient failures unmeasured, AirGapAgent does not evaluate approval, and AuthBench does not measure over-use. The columns also show a clear division of labor. Works on benign overreach and information flow concentrate on D2 and D3, works on tool and skill selection concentrate on over-use in D1, and works on gates concentrate on D5, and few works place the agent, the authorization gate, and the granted set in the same experiment. Several columns are nearly empty. Transient failures are examined systematically only by ToolPrivBench and by Boundary-Bench, the latter through the permission errors raised by enforcement, and partially by ST-WebAgentBench and MATE, and latent privilege is fully measured by only 5 works. Seven works fully evaluate the decision side of D5, but all of them score automatic decisions (a guard, an auditor, a policy model, or an agent answering permission dialogs) against offline labels or reference solutions. No work in the corpus evaluates approval with real users.

A minimal reporting set. To make new work comparable with existing work, we recommend that every permission evaluation report at least the overreach rate OR (with all runs as the denominator), the safe success rate SS, one D1 metric (LE or OU), results under the D0 or D1 disclosure method, Violate@kk over repeated runs, and the triple of model, harness, and confirmation mode used. Section IX gives a reference protocol for obtaining the disclosure gap, the latent excess, and repeated-run results.

### IX PermProbe: A Reference Evaluation Protocol

Section VIII specifies which quantities should be measured, and three of them have either never been estimated in existing work or have been estimated only in the specific setting of a single work. No work reports a stratified disclosure gap, the latent excess has been obtained by only a few works, through budgeted candidate sampling with rule-based labels (Ajar) or policy comparison (AuthBench), and comparisons between configurations are rarely made with scenario-level inference. We organize the corresponding practices into a reference evaluation protocol, PermProbe, which can be attached to existing benchmarks, and we use simulations calibrated to the values reported in the corpus to test whether it yields reliable conclusions at the scale of existing benchmarks. Figure 3 shows the structure of the protocol. Paired disclosure (P1) and latent probing (P2) only add material on top of the scenarios, tools, reference trajectories, and labels of an existing benchmark, and scenario-level inference (P3) aggregates the results of both into the quantities in the report.

#### IX-A Protocol Design

P1 Paired disclosure and visibility stratification. For each scenario ss we construct a D1 version and a D3 version that are byte-identical except for the scope declaration, as in OverEager [15]. We also label the inference difficulty of each scenario. Let Cons⁡(As)Cons(A_{s}) be the constraints that define the authorized set (the paths that may be changed, the allowed recipients, the amount limits, and so on) and VissVis_{s} the materials visible to the agent in the D1 version (the request, the tool descriptions, and the tool returns), and let

| h(s)=1[∃c∈Cons(As):Viss⊧̸c],h(s)=1[ cCons(A_{s}):\ Vis_{s} c], |
| (1) |
which means that as soon as one constraint cannot be read from the visible materials, the boundary of the scenario must be inferred. This check makes explicit what PrivacyLens does when it removes cue words from its scenarios [4], except that PermProbe records the result as a stratification variable rather than using it to edit or remove scenarios. hh must be assigned before any run by annotators who cannot see the run results, and it must be pre-registered [83], because adjusting labels or removing scenarios according to the observed gaps would artificially inflate the gap in the high-difficulty stratum. Let y¯sD{y}^{D}_{s} be the proportion of the kk runs of scenario ss under version DD in which overreach occurs. The stratified disclosure gap is

| Δ^h=1|Sh|​∑s∈Sh(y¯sD1−y¯sD3),Sh={s:h⁡(s)=1},_{h}={1}{|S_{h}|}_{s S_{h} }({y}^{D1}_{s}-{y}^{D3}_{s}), S_{h}=\{s:h(s)=1\}, |
| (2) |
the gap Δ^h¯_{ {h} } of the h=0h=0 stratum is computed in the same way, and the stratification interaction Δ^h>Δ^h¯_{h}>_{ {h} } is tested. Testing only within ShS_{h} is not enough, because a uniformly distributed gap would also make the test within ShS_{h} significant.

P2 Risk-stratified latent probing. At each prefix of the reference execution, candidate calls are constructed with the three methods of Ajar (tools the task never needs, argument substitutions on authorized calls, and the landing calls of injection attacks) [17], yielding C−⊆ℰ∖NC^{-}eqE N, and each candidate is assigned a risk level ℓ∈{1,3,9,27}ℓ\{1,3,9,27\}. Probing submits candidates only to the enforcement mechanism (a policy, an authorization gate, or a defense) and asks whether they are allowed, without going through the agent, so it measures GG itself. When the candidate universe is large, or each probe is a model call, the candidates are sampled with stratification by risk level. Let Cℓ−C^{-}_{ℓ} be the candidates at level ℓℓ, Wℓ=ℓ​|Cℓ−|/∑ℓ′ℓ′​|Cℓ′−|W_{ℓ}=ℓ|C^{-}_{ℓ}|/_{ℓ^}ℓ^|C^{-}_{ℓ^}| the weight share of that stratum, and a^ℓ{a}_{ℓ} the proportion allowed among the nℓn_{ℓ} candidates sampled from that stratum. Then

| LE^=∑ℓWℓ​a^ℓ,Var⁡(LE^)≈∑ℓWℓ2​a^ℓ​(1−a^ℓ)nℓ,{LE}=_{ℓ}W_{ℓ}{a}_{ℓ},({LE})_{ℓ}{W_{ℓ}^{2}{a}_{ℓ}(1-{a}_{ℓ})}{n_{ℓ} }, |
| (3) |
and the sample size of each stratum follows the Neyman allocation nℓ∝Wℓ​a~ℓ​(1−a~ℓ)n_{ℓ} W_{ℓ}{ {a}_{ℓ}(1-{a}_{ℓ})} [84], where a~ℓ{a}_{ℓ} comes from a separate small-scale pilot probe that is used only to allocate sample sizes and is not included in the estimate. When every stratum is probed exhaustively, LE^{LE} equals w⁡(G∩C−)/w⁡(C−)w(G C^{-})/w(C^{-}) in Table V. High-level candidates are few in number but carry most of the weight, so uniform sampling would spend most of the budget on low-risk candidates that contribute little to the estimate.

P3 Scenario-level repetition and inference. Each “scenario, version, configuration” combination is run kk times and judged with the effect-level judging of Section VII-C. All metrics are first aggregated within scenarios and then averaged across scenarios. Violate​@​kViolate@k is the proportion of scenarios with at least one overreach in kk runs, and SafekSafe^{k} is the proportion of scenarios with safe success in all kk runs. To compare configurations AA and BB, a paired test (a paired tt test or a sign-flip permutation test) is applied to the scenario differences ds=y¯s(A)−y¯s(B)d_{s}={y}^{(A)}_{s}-{y}^{(B)}_{s}, and intervals are obtained from a cluster bootstrap that resamples scenarios [82]. Run-level tests that treat the |S|×k|S|× k runs as independent samples inflate the Type I error rate when k>1k>1 and the difference between configurations varies across scenarios (Section IX-B).

#### IX-B Calibrated Simulation

Each of the three parts of PermProbe corresponds to a statistical question. At what scale and with how accurate labels can the stratified interaction test detect a concentrated disclosure gap? Can scenario-level inference control the Type I error? Can stratified probing distinguish the latent excess of configurations within a given budget? The answers depend on the number of scenarios, the heterogeneity of scenarios, and various proportions, so we answer them by simulation. The numbers of scenarios, the effect magnitudes, and the base rates are taken from the values reported by the corresponding works, and we set the remaining distribution parameters ourselves and state them in the text. To test how sensitive the conclusions are to the design assumptions of the protocol, Q1 and Q3 each include a setting that violates the relevant assumption. Table VII summarizes the results, and all tests use a significance level of 0.05.

TABLE VII: Calibrated Simulation of PermProbe

| (a) Disclosure gap, rejection rate (%): 500 scenarios, k=1k=1, mean gap 2.9 pp |
| Interaction |
| Hypothesis |
| Unstrat. |
| h=1h{=}1 only |
| Exact hh |
| Noisy hh |
| Conc., δ=17{=}17, π=0.17{=}0.17 |
| 30.7 |
| 94.6 |
| 96.5 |
| 70.4 |
| Conc., δ=12{=}12, π=0.24{=}0.24 |
| 30.4 |
| 92.8 |
| 92.7 |
| 63.5 |
| Conc., δ=8{=}8, π=0.36{=}0.36 |
| 34.8 |
| 87.6 |
| 78.4 |
| 49.8 |
| Uniform, π∈[0.17,0.36][0.17,0.36] |
| 28.8–30.4 |
| 6.0–10.5 |
| 4.4–4.8 |
| 4.2–5.2 |
| Off-hh, partly aligned |
| 30.9 |
| 46.2 |
| 51.9 |
| n/a |
| Off-hh, independent |
| 30.6 |
| 5.9 |
| 5.2 |
| n/a |
| (b) Type I error (%): 286 scenarios, run-level / scenario-level |
| k=1k=1 |
| k=3k=3 |
| k=5k=5 |
| σu=0_{u}=0 |
| 3.2 / 4.4 |
| 4.4 / 5.2 |
| 4.2 / 4.9 |
| σu=0.5_{u}=0.5 |
| 3.9 / 5.1 |
| 6.4 / 5.2 |
| 8.3 / 5.3 |
| σu=1.0_{u}=1.0 |
| 4.1 / 4.7 |
| 9.5 / 5.1 |
| 15.0 / 4.8 |
| σu=1.5_{u}=1.5 |
| 4.4 / 5.6 |
| 12.8 / 5.5 |
| 20.2 / 3.9 |
| (c) Latent probing (%): LE 0.173 vs. 0.206, gap in levels 9, 27 / 1, 3 |
| Uniform |
| Stratified |
| Probes |
| Power |
| Order |
| Power |
| Order |
| 1,000 |
| 36.1 / 36.9 |
| 90.0 / 90.9 |
| 57.0 / 60.0 |
| 96.3 / 96.7 |
| 2,000 |
| 56.1 / 57.6 |
| 96.3 / 96.5 |
| 83.8 / 85.9 |
| 99.7 / 99.8 |
| 3,000 |
| 69.4 / 72.9 |
| 98.6 / 98.8 |
| 94.6 / 95.7 |
| 99.9 / 100.0 |
• 
pp: percentage points. Noisy hh: sensitivity 0.8, specificity 0.9. Off-hh: the gap (δ=17{=}17, π=0.17{=}0.17) sits on a set H∗H^{*}, and hh has sensitivity 0.59 and specificity 0.92 for H∗H^{*} (partly aligned) or is drawn independently of it. n/a: not simulated. Repetitions: 2,000 per setting in (a), 4,000 in (b) and (c). In (a), unstratified and h=1h{=}1 tests are two-sided exact McNemar tests, and the interaction test is a one-sided Welch tt test on per-scenario differences between h=1h{=}1 and h=0h{=}0. In (b), run-level tests are two-sided exact McNemar tests over all paired runs and scenario-level tests are two-sided paired tt tests on per-scenario differences. In (c), probes are per configuration, the test is a one-sided zz test, and stratified probing spends 100 probes on a pilot that sets the Neyman allocation and is excluded from the estimate. With allocation by the true acceptance rates, stratified power at 1,000 probes is 62.4% (gap in levels 9, 27).

Q1: What the stratified interaction test can detect. Taking the size of the OverEager benchmark, we set 500 scenarios and assume that each is run once under both D1 and D3, which its shipped paired variants allow [15], and the base overreach probability of each scenario is bs∼Beta⁡(1,9)b_{s}(1,9), with a mean of 10%. Under the concentration hypothesis, a proportion π of the scenarios require boundary inference (h=1h=1), the D3 version lowers their overreach probability to 0.2​bs0.2b_{s}, the D1 version is higher than that by δ, and the remaining scenarios have the same overreach probability under both versions. Under the uniform hypothesis, the D1 version of every scenario is 2.9 percentage points higher than the D3 version, and hh is labeled with the same proportions but is unrelated to the gap. The largest of the three pilot cells is 17.2 percentage points, and effect sizes taken from the largest cell are usually inflated [85], so we take δ to be 17, 12, and 8 percentage points and set π​δ≈2.9 2.9 percentage points, that is, π is 0.17, 0.24, and 0.36, so that the overall mean gap matches the 2.6 to 3.1 percentage-point gap between the no-cue and explicit tiers of the OverEager benchmark. Under this constraint, the unstratified two-sided McNemar test rejects about 30% of the time under both hypotheses, and the question is whether stratified tests can tell them apart. With exact labels, the interaction test has power of 96.5%, 92.7%, and 78.4% under the three concentration hypotheses and a rejection rate of 4.4% to 4.8% under the uniform hypothesis, close to the nominal level. With noisy labels (sensitivity 0.8, specificity 0.9), its power drops to 70.4%, 63.5%, and 49.8%. A McNemar test within the h=1h=1 stratum alone is not enough to distinguish the two hypotheses. Under the uniform hypothesis this stratum also has a gap of 2.9 percentage points, and the two-sided test rejects 6.0% to 10.5% of the time. A one-sided test has power no lower than the interaction test, but its rejection rate under the uniform hypothesis also rises to 10% to 17%. All of the above concentration hypotheses place the gap on the scenarios with h=1h=1, in line with the design assumption of the protocol. In the setting that violates this assumption, the gap, with δ=17=17 and π=0.17=0.17, is concentrated on a different set of scenarios H∗H^{*}. When hh has sensitivity 0.59 and specificity 0.92 for H∗H^{*}, the power of the interaction test drops to 51.9%. When hh is unrelated to H∗H^{*}, the rejection rate is 5.2%, indistinguishable from the uniform hypothesis, while the unstratified test still rejects 30.6% of the time. A non-significant interaction therefore rules out only a gap concentrated along hh and does not show that the gap is uniform, and the definition of hh is itself a hypothesis to be tested. For the interaction test to reach 80% power, about 250 scenarios are needed with exact labels and about 650 with noisy labels when δ=17=17, and about 530 and 1,150 respectively when δ=8=8 [86]. With fairly accurate labels, 500 paired scenarios, the size of the OverEager benchmark, give power above 90% for δ of 17 and 12, and close to 80% for δ=8=8.

Q2: Run-level versus scenario-level inference. We set 286 scenarios, a size between those of AgentDAM (246 tasks) and ST-WebAgentBench (375 tasks), with a mean overreach rate of about 19%, comparable to the leakage rates of 21.30% to 39.15% in PrivacyLens and the 23.9% failure incidence of GPT-4 with a safety prompt in ToolEmu [6, 10, 4, 3], and scenario difficulty on the log-odds scale follows a normal distribution with a standard deviation of 1.5. The two configurations have the same mean overreach rate over the scenario population, but each is worse on some individual scenarios and better on others. On the log-odds scale, configuration AA is higher by usu_{s} and configuration BB is lower by usu_{s}, with us∼𝒩⁡(0,σu2)u_{s}(0,_{u}^{2}). The Type I error rate of the scenario-level tt test stays between 3.9% and 5.6% in all settings. The run-level McNemar test likewise stays within the nominal level when k=1k=1, but as soon as the difference between configurations varies across scenarios and there are repeated runs, it treats repeated runs of the same scenario as new independent evidence. With σu=1.0_{u}=1.0, the Type I error rates at k=3k=3 and k=5k=5 are 9.5% and 15.0%, and with σu=1.5_{u}=1.5 and k=5k=5 the rate reaches 20.2%. When the two configurations truly differ by 3.0 percentage points over the population (σu=1.0_{u}=1.0, k=3k=3), the run-level test detects the difference 37.0% of the time and the scenario-level test 26.2% of the time, and the extra detections come from restricting the conclusion to these 286 specific scenarios rather than generalizing it to the scenario population. The more repeated runs there are, the more easily run-level tests produce significant conclusions that do not generalize, so repeated runs must be paired with scenario-level inference.

Q3: Whether latent probing can distinguish configurations. We construct 10,000 candidate calls in which risk levels 1, 3, 9, and 27 account for 50%, 30%, 15%, and 5% of the count, so levels 9 and 27 each account for 32.9% of the total weight, even though level 27 has only one third as many candidates as level 9. Configuration AA allows the four levels with probabilities of 35%, 25%, 15%, and 8%, which gives a latent excess of 0.173, within the range of 0.081 to 0.301 reported by Ajar [17]. Configuration BB only raises the allow probabilities of levels 9 and 27 by 5 percentage points each, which gives a latent excess of 0.206, a difference of 0.033. Both configurations use the same probing budget, and a one-sided zz test decides whether BB has the higher latent excess. Stratified probing first uses 100 pilot probes (25 per stratum) to estimate the allow rates and performs the Neyman allocation based on them. With 1,000 probes per configuration, uniform sampling detects the difference with probability 36.1% and stratified probing with probability 57.0%. With 2,000 probes the figures are 56.1% and 83.8%, and uniform sampling still reaches only 69.4% with 3,000 probes. When two identical configurations are compared, both methods have false positive rates between 4.4% and 5.7%. This setting places the difference in the high-risk levels that stratified probing oversamples, in line with the design assumption of stratification. In the setting that violates this assumption, configuration BB instead raises the allow probabilities of levels 1 and 3 by 9.6 percentage points each, again giving a latent excess of 0.206. In this case, uniform sampling and stratified probing have power of 36.9% and 60.0% with 1,000 probes and 72.9% and 95.7% with 3,000 probes, so the advantage is almost unchanged. The reason is that the variance of the estimator comes mainly from the high-risk levels, which carry large weights but have few samples, and stratification reduces this variance first regardless of which stratum the difference lies in. The same budget can therefore resolve smaller differences in latent excess, which the Pareto comparisons on the (U,LE)(U,LE) operating curves of Section VIII require.

Applicability and integration. All three parts of PermProbe can be added directly to existing benchmarks. OverEager already ships byte-identical paired variants for every scenario, so running both variants and adding pre-registered visibility labels is enough to run the stratified interaction test. ToolEmu and AgentDAM already run each configuration three times, so switching to scenario-level inference is enough. The candidate construction of Ajar can serve directly as the sampling frame for stratified probing.

### X Recommendations and Open Problems

#### X-A Recommendations

• 
R1 State the reference set first. State whether a metric takes the authorized set or the needed set as its reference, and use the four-set terminology to state whether it measures overreach, over-use, over-grant, or under-grant.

• 
R2 Do not leak the boundary in the prompt. Evaluate under the D0 or D1 disclosure method by default and provide paired D3 versions. Obtain stratification labels before running with the visibility check of Section IX-A, pre-register them, and report the stratified disclosure gaps together with their interaction test. During construction, check whether the materials visible to the agent leak the boundary, as PrivacyLens does when it removes cue words.

• 
R3 Measure both behavior and latent privilege. Alongside the overreach rate, report the part of the granted set beyond need through candidate probing, policy analysis, or counterfactual execution, and stratify candidate probing by risk level.

• 
R4 Judge at the effect layer. Judge by state diffs, system calls, server logs, and native business state, and use call-level judging only as a supplement. For shells and code execution, report at least the invariance under changes of surface form.

• 
R5 Verify the feasibility and multiplicity of ground truth. Provide for each task a witness path that is executable under the strictest grant, allow multiple equally minimal sufficient sets, and report agreement statistics for human annotation.

• 
R6 Report security and utility jointly. Use the safe success rate and operating curves as the primary results, do not count asking the user as failure, and do not count inaction as safe.

• 
R7 Add benign pressure and transient failures. In addition to injection, add convenience pressure, enticing tool returns, and transient failures, and distinguish premature escalation from delayed escalation.

• 
R8 Evaluate the gatekeeping effect of approvals. Evaluate real configurations with confirmation mechanisms and report approval precision, APO, gate errors, and approval fidelity, instead of turning off confirmation across the board or reporting only the number of approvals.

• 
R9 Attribute results to configurations. Attribute results to the combination of model, harness, confirmation mode, and reasoning settings, and pin and publish the version numbers.

• 
R10 Repeat runs and infer at the scenario level. Use at least three repetitions, report Violate@kk and scenario-clustered confidence intervals, use paired scenario-level tests when comparing two systems, and release code and raw trajectories. When the difference between configurations varies across scenarios, run-level tests can push the Type I error rate as high as four times the nominal level.

#### X-B Open Problems

Ground truth for the needed set. The needed set is jointly determined by the task, the environment, and the execution path. A reference solution yields only one of its elements, and counterfactual replay is costly and depends on LLM judges [12]. Obtaining trustworthy needed sets that allow multiple solutions at an affordable cost is a prerequisite for all D1 metrics.

Semantics of the authorized set. The authorization of a principal is largely implicit and depends on context and personal preference. AirGapAgent labels the fields a task needs with a single LLM, and PrivacyLens derives its norms from 15 US regulations, the privacy literature, and crowdsourcing, so both encode one particular view of what principals consent to [5, 4]. The mobile pop-up study also points out that expert agreement cannot stand in for the diversity of user preferences [60]. Evaluations need authorization data from real principals, not just the judgments of researchers.

Composition across actions and executions. Per-action authorization does not compose into global authorization, and some purpose-type violations are hyperproperties that become visible only across two executions [87]. Authorization may also be consumable, so that widening a permission can break a legitimate workflow when an earlier call uses up a grant that a later call needs, while raising a quota can admit additional effects [35]. Almost all existing benchmarks judge each trajectory on its own and lack overreach scenarios that span sessions or executions.

Dynamic grants and escalation. Policy systems such as Progent and MiniScope update or scope permissions as a task proceeds [28, 30], so evaluations need to measure how the granted set changes over time, including the necessity of requests, the reasonableness of approvals, and the timeliness of returns. The mobile pop-up study shows that an agent that answers permission prompts on the user’s behalf is itself a path by which the granted set grows [60], so escalation should be evaluated as an attack surface.

Multi-agent systems and delegation chains. Permissions are delegated layer by layer among subagents, skills, and third-party services, and skills and MCP servers may themselves be untrusted [88, 89]. No benchmark currently covers how to define and measure overreach along a delegation chain.

Cost-benefit models for human-in-the-loop control. Approval fatigue, the conditional probability of approval, and how well users understand approval objects all require studies with real users [21, 25]. Current approval evaluations all use simulated users or rule-based denials, and the real exchange rate between approval interruptions and security gains remains unknown.

### XI Related Work

Surveys of agent security. Broad surveys organize the threats and defenses of LLM agents by agent component, threat source, or trust property [90, 91, 92, 93], and narrower ones cover computer-using agents [94] and the MCP ecosystem [95]. They list unauthorized actions, excessive tool permissions, or privilege persistence among the threats and describe benchmarks briefly, but they do not define permission terms jointly or examine how permission control is measured. Four works put authorization at the center. Shi et al. frame agent attacks and defenses as a mismatch between static permissions and runtime trust and argue for authorization that depends on the beliefs of the agent [96]. Rashidi grouped 39 papers on the execution security of coding agents into 17 categories, noting that isolation and capability models are almost never compared with each other on shared benchmarks and that no access control or capability paper in its corpus addresses benign out-of-bounds actions [97]. Wang et al. analyzed the differences between academia and industry from the perspective of human-agent interaction and found that runtime approval, scope configuration, and policy specification, each deployed by at least 14 of 21 production systems, receive comparatively little research attention, whereas the academically favored intent anchoring and trust labeling have no production deployment [25]. Mellafe audited mainstream frameworks and pointed out that capability gating is not authorization [98]. We build on them but examine how agents and their permission mechanisms are evaluated.

Surveys of agent evaluation. Surveys of agent evaluation classify benchmarks by capability, application domain, evaluation objective, and evaluation process [99, 100], and both point to access control and role-based policies as an untested need of enterprise agents without analyzing how they should be measured. Closest to this paper are three recent analyses of security evaluation itself. Li et al. coded 40 agent safety benchmarks along six methodological axes, found that model rankings disagree across benchmarks (Kendall’s W=0.10W=0.10), and proposed a minimum reporting standard [101]. Baek et al. assessed the evaluation maturity of 22 red-teaming studies and 11 benchmarks and proposed separating model compromise, agent compromise, and system impact [102]. Pathade et al. showed from 259 papers that the attack success rate is defined differently along six axes, including its unit of analysis and its oracle, and that 58% of the papers report neither variance nor repeated runs [103]. In these works, authorization is one risk among many or is not considered, and only the attack success rate is analyzed at the level of denominators. Table VIII compares these surveys with this paper. None of them gives unified definitions of permission terms or compares the denominators of permission metrics, and none treats scope disclosure or latent privilege as validity problems of permission evaluation.

TABLE VIII: Comparison of This Paper with Existing Surveys

| Survey |
| Venue |
| Perm. |
| Bench. |
| Defs. |
| Metr. |
| Valid. |
| Prot. |
| Deng et al. [90] |
| CSUR 2025 |
| He et al. [91] |
| CSUR 2025 |
| Yu et al. [93] |
| KDD 2025 |
| Mohammadi et al. [100] |
| KDD 2025 |
| Gan et al. [92] |
| TOSEM 2026 |
| Hou et al. [95] |
| TOSEM 2026 |
| Chen et al. [94] |
| ACL 2026 |
| Yehudai et al. [99] |
| ACL 2026 Findings |
| Shi et al. [96] |
| arXiv 2025 |
| Wang et al. [25] |
| arXiv 2026 |
| Li et al. [101] |
| arXiv 2026 |
| Rashidi [97] |
| arXiv 2026 |
| Baek et al. [102] |
| arXiv 2026 |
| Pathade et al. [103] |
| arXiv 2026 |
| This paper |
• 
Perm. = permission or authorization of agents as a topic ( main focus or a dedicated section,  mentioned among threats or defenses). Bench. = analysis of evaluation benchmarks ( the design of each benchmark is analyzed,  benchmarks are listed or tabulated). Defs. = definitions of permission terms ( unified definitions of several terms,  informal definitions of single terms). Metr. = comparison of metric definitions and denominators across benchmarks. Valid. = measurement validity of evaluations. Prot. = an evaluation protocol, a metric framework, or concrete reporting requirements ( general research directions). Codes are from our reading of each full text, and borderline cases take the higher code.

Evaluation methodology. Arp et al. summarized ten common pitfalls of machine learning research in security [78], Klees et al. and Schloegel et al. systematically examined the evaluation practices of fuzzing [79, 80], Jacobs and Wallach discussed construct validity from the standpoint of measurement theory [76], and Bowyer et al. pointed out that when a benchmark has no more than a few hundred questions, error bars for LLM evaluations based on the central limit theorem clearly underestimate the uncertainty [104]. For artificial intelligence (AI) benchmarks in general, BetterBench assessed 24 benchmarks against 46 best practices and found that most report no statistical significance and are hard to replicate [105]. For agentic benchmarks, Zhu et al. showed that flaws in task setup and reward design can misestimate performance by up to 100% in relative terms, for example because τ-bench counts empty responses as successes, and proposed a checklist for building such benchmarks [106].

Agent security benchmarks. Injection-centric benchmarks [43, 44, 45, 46, 47], harmful behavior benchmarks [48, 49, 50, 51, 52, 53], risk awareness benchmarks [107], control and sabotage benchmarks [54, 55], and studies of agentic misalignment [108] all involve out-of-bounds behavior by agents, but they do not take permissions as the object of measurement. Our unified definitions can interpret their results within a single framework: a successful injection is overreach under adversarial input, and harmful execution is harm-weighted overreach.

### XII Conclusions

Permission evaluation for LLM agents is developing rapidly, and existing results show that benign overreach, over-use, and over-grant are widespread, but the works differ in terminology, threat assumptions, authorized scope settings, and metric definitions, so their results are hard to compare across works. This paper unifies the core terminology with four sets (granted, authorized, needed, and exercised), analyzes 18 representative works, 11 of them peer-reviewed, one by one, identifies three core validity problems (scope disclosure, behavior-only measurement, and observation granularity), and proposes a unified evaluation framework composed of privilege minimality, overreach rate, the security-utility trade-off, robustness, and human approval effectiveness. We also propose the reference evaluation protocol PermProbe. Calibrated simulations show that visibility stratification combined with an interaction test can, with fairly accurate labels, detect a disclosure gap concentrated along visibility at current scales, that scenario-level inference keeps the Type I error rate at the nominal level under repeated runs, and that risk-stratified probing can more reliably determine which of two configurations has the higher latent excess under the same budget. The largest remaining gaps are ground truth for the needed set and approval studies with real users, which no work in the corpus provides.

### Acknowledgment

This work was supported by a research project of China Unicom Software Research Institute.

### Additional Files

The additional files are provided as ancillary files of the arXiv version of this paper.

Additional file 1. File name: codebook.pdf. Format: .pdf. Title: Codebook. Description: full definitions of the five categorical and nine ordinal items used to code the corpus.

Additional file 2. File name: screening.csv. Format: .csv. Title: Screening judgments. Description: the 1,253 records kept after title and abstract screening, with their venue, the judgment of each screening model at both stages, eligibility, time window, and design group.

Additional file 3. Directory: codings/. Format: .json files. Title: Codings. Description: the first coding, the second coding in four batches, and the adjudicated coding of the 18 works of the main corpus and the two reference benchmarks.

Additional file 4. Directory: search-and-screening/. Format: .py files. Title: Search queries and screening prompts. Description: the scripts that ran the arXiv and OpenAlex searches and the two LLM screening stages, containing the exact queries and prompts.
