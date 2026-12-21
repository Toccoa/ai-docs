# 原文存档｜AlphaEval: Evaluating Agents in Production

> 来源：arXiv:2604.12162v1（cs.AI）　｜　日期：2026-04-14
> 原文链接：https://arxiv.org/abs/2604.12162
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

The rapid deployment of AI agents in commercial settings has outpaced the development of evaluation methodologies that reflect production realities. Existing benchmarks measure agent capabilities through retrospectively curated tasks with well-specified requirements and deterministic metrics—conditions that diverge fundamentally from production environments where requirements contain implicit constraints, inputs are heterogeneous multi-modal documents with information fragmented across sources, tasks demand undeclared domain expertise, outputs are long-horizon professional deliverables, and success is judged by domain experts whose standards evolve over time. We present AlphaEval, a production-grounded benchmark of 94 tasks sourced from seven companies deploying AI agents in their core business, spanning six O*NET (Occupational Information Network) domains. Unlike model-centric benchmarks, AlphaEval evaluates complete agent products—Claude Code, Codex, etc.—as commercial systems, capturing performance variations invisible to model-level evaluation. Our evaluation framework covers multiple paradigms (LLM-as-a-Judge, reference-driven metrics, formal verification, rubric-based assessment, automated UI testing, etc.), with individual domains composing multiple paradigms. Beyond the benchmark itself, we contribute a requirement-to-benchmark construction framework—a systematic methodology that transforms authentic production requirements into executable evaluation tasks in minimal time. This framework standardizes the entire pipeline from requirement to evaluation, providing a reproducible, modular process that any organization can adopt to construct production-grounded benchmarks for their own domains.

Figure 1: Overview of AlphaEval. Band 1: The gap between research benchmarks and production reality. Band 2: Our requirement-to-benchmark framework transforms production requirements into 94 formalized tasks across 6 O*NET domains. Band 3: Key findings—best agent scores 64.41/100, scaffold matters as much as model, and six production-specific failure modes.

††footnotetext: * Equal contribution.††footnotetext: †Corresponding author.
AlphaEval   Homepage

1 Introduction
The hardest part of deploying an AI agent is not building the agent—it is knowing whether the agent works. As organizations move from prototypes to production, constructing reliable evaluation infrastructure has emerged as a dominant engineering challenge (Pan and others, 2025). Yet the research community has devoted remarkably little attention to evaluating agents as they are actually deployed in production. Existing benchmarks like SWE-bench (Jimenez et al., 2024), WebArena (Zhou et al., 2024), and OSWorld (Xie et al., 2024) have been instrumental in driving agent capabilities forward. However, they share a common design philosophy: tasks are curated retrospectively—drawn from already-completed work artifacts such as resolved GitHub issues or archived web sessions—with well-specified requirements and deterministic metrics, diverging fundamentally from production evaluation. A recent systematic analysis of 43 benchmarks covering 72,342 tasks confirms this mismatch quantitatively, revealing that agent development remains heavily programming-centric and misaligned with the occupational categories where human labor and economic value concentrate (Wang et al., 2026).
Production evaluation operates under different constraints: requirements contain implicit constraints and arrive as loosely worded business descriptions; inputs are heterogeneous multi-modal documents with information fragmented across sources; tasks demand undeclared domain expertise; and success is judged by domain experts’ subjective assessments. Among practitioners who reported their deployment stage, over 80% indicated their agent systems are in production or pilot phases (Pan and others, 2025), yet no existing benchmark fully captures this reality. Our survey of 27 AI product companies (Appendix J) quantifies this gap: 63% of companies report low confidence in whether model updates actually improve their products, 25.9% have no explicit evaluation criteria, and 70.4% rely on developers performing testing as a side task. The disconnect is structural along three axes: (1) Task Under-specification: benchmarks have explicit goals; production tasks emerge from evolving business needs with implicit constraints invisible to outsiders. (2) Judgment Subjectivity: benchmarks evaluate with single-dimension, predefined metrics; production demands multi-faceted quality criteria defined by domain experts. (3) Continuous Evolution: benchmarks are built once; production evaluations must continuously evolve.
We address this by partnering with companies deploying AI agents in their core business and AI-focused organizations to capture authentic evaluation scenarios. The result is AlphaEval,†† Evaluation framework available at https://github.com/GAIR-NLP/AlphaEval. a benchmark of 94 production-grounded tasks together with a reusable requirement-to-benchmark construction framework that standardizes the pipeline from authentic production requirements to fully automated evaluations. We evaluate six frontier models—Claude Opus 4.6, GPT-5.2, Gemini 3 Pro Preview, Kimi K2.5, GLM-5, and MiniMax M2.5—deployed through four commercial agent products: Claude Code, Codex, GitHub Copilot, and Cursor, yielding 14 model–scaffold configurations. Our key findings: (1) the best configuration (Claude Code + Opus 4.6) achieves only 64.41/100, revealing a substantial research-production gap; (2) scaffold choice matters as much as model choice—the same Opus 4.6 model scores 64.41 via Claude Code but only 53.45 via Codex, an 11-point spread; and (3) domain performance varies dramatically, from 62.0 (Technology Research) to 30.0 (Human Resources), indicating that no single aggregate score captures production readiness (Figure 1). Our contributions are fourfold:
•	• A requirement-to-benchmark construction framework. A standardized methodology that transforms authentic production requirements from companies into automated, reproducible evaluation tasks through a modular four-stage pipeline (partner engagement, requirement elicitation, task formalization, iterative validation), enabling systematic and repeatable benchmark construction across diverse professional domains.

•	• A production-grounded agent benchmark. 94 tasks from seven companies classified into six O*NET occupational domains, preserving production complexity—ambiguous specifications, multi-modal inputs, long-horizon deliverables, and stakeholder-aligned evaluation criteria that evolve with business needs.

•	• A unified evaluation framework. Multiple evaluation paradigms through a standardized API with Docker-based sandboxed execution. Individual domains compose multiple paradigms, reflecting the multi-dimensional nature of production quality.

•	• An empirical analysis of the research-production gap. Frontier agents exhibit significant degradation on production tasks, with the best configuration achieving only 64.41 on average. We conduct a systematic error analysis of failure cases and provide economic value grounding that translates benchmark scores into dollar-value estimates of professional labor delivered.

2 Preliminaries
Figure 2: Taxonomy of evaluation methodologies for AI agents. AlphaEval covers multiple evaluation paradigms (excluding Pairwise Comparison and Others).
Evaluation Methodology Taxonomy.
Through systematic analysis of 90+ existing agent-relevant benchmarks, we identify a taxonomy of evaluation methodologies (Figure 2). These span four major paradigms: Reference Answer Verification (string and semantic matching against gold answers), Formal Logic Verification (mathematical proofs and code analysis), Rubric-based Evaluation (manual, semi-automated, or human-AI co-designed scoring rubrics), and Execution-based Verification (code unit testing and environment state testing). Beyond these paradigms, LLM-as-a-Judge (Zheng et al., 2023) and Agent-as-a-Judge (Zhuge et al., 2024) serve as cross-cutting evaluation methods that operate across paradigms—not merely as semantic matching within Reference Answer Verification, but as flexible judges capable of rubric-based scoring, factual verification, and holistic quality assessment. Notably, most existing benchmarks employ only a single paradigm per task, whereas production evaluation typically requires composing multiple paradigms to capture multi-dimensional quality.
Revisit Existing Agent Benchmarks
Task-based agent benchmarks (Jimenez et al., 2024; Zhou et al., 2024; Xie et al., 2024; Li et al., 2026a) enable rigorous capability measurement but curate tasks retrospectively with automatable metrics. Code benchmark surveys (Cao and others, 2025) and protocol-based tool-use benchmarks (Luo et al., 2025) pursue evaluation rigor but remain anchored in research contexts. Domain-specific evaluation for finance (Kuang and others, 2025), e-commerce (Min et al., 2025), and healthcare (Wang and others, 2025) remain researcher-curated with predetermined scopes. The rise of LLM-as-a-Judge enables scalable evaluation but introduces reliability challenges (Panickssery et al., 2024; Zheng et al., 2023) exacerbated in production settings. Notably, production evaluation spans diverse paradigms—LLM-as-a-Judge, reference-driven metrics, formal verification, rubric-based assessment, and automated UI testing—with most domains combining multiple paradigms, a diversity that existing benchmarks do not capture. Concurrently, Wang et al. (2026) systematically map 43 agent benchmarks to all 1,016 U.S. occupations via O*NET, finding substantial coverage gaps and proposing coverage, realism, and granular evaluation as design principles—criteria that AlphaEval operationalizes through production-sourced tasks across six O*NET domains and multi-paradigm evaluation. AlphaEval addresses this gap by systematizing production evaluation from companies deploying AI agents, preserving production complexity and contributing both a benchmark and a requirement-to-benchmark construction framework. A comprehensive comparison with 90+ benchmarks across seven dimensions is provided in Table 1.
Table 1: Comprehensive comparison of AlphaEval with existing benchmarks across seven dimensions that characterize production-level evaluation: Production = tasks sourced from real commercial deployments with paying customers; Multi-Modal = requires processing multi-modal heterogeneous inputs (PDFs, spreadsheets, images); Underspec. = tasks deliberately preserve production-level requirement ambiguity; Diverse Eval = employs three or more distinct evaluation paradigms; Expert Val. = evaluation criteria co-developed and validated with domain experts; Dynamic = benchmark designed for continuous evolution rather than static one-time release; Cross-Domain = spans three or more distinct professional domains.
Benchmark
Domain
Eval Type
Production
Multi-Modal
Underspec.
Diverse Eval
Expert Val.
Dynamic
Cross-Domain
Software Engineering & Coding
SWE-bench (Jimenez et al., 2024)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
SWE-bench Multimodal (Yang et al., 2024)
Code
Rule
✗
✓
✗
✗
✗
✗
✗
Multi-SWE-bench (Zan et al., 2025)
Code
Rule
✗
✗
✗
✗
✗
✓
✗
SWE-Lancer (Miserendino et al., 2025)
Code
Rule
✓
✗
✗
✗
✗
✗
✗
SWT-Bench (Mündler et al., 2024)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
Terminal-bench (Merrill et al., 2026)
Code
Rule
✗
✗
✗
✗
✗
✓
✗
FeatBench (Chen et al., 2025b)
Code
Rule
✗
✗
✗
✗
✗
✓
✗
DevBench (Li and others, 2024)
Code
R+M+H
✗
✗
✗
✓
✗
✗
✗
LongCLI-Bench (Feng et al., 2026)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
ProjDevBench (Lu et al., 2026)
Code
Rule+Model
✗
✗
✗
✗
✗
✗
✗
Data Science & ML Engineering
DSBench (Jing and others, 2024)
Code
Model
✗
✓
✗
✗
✗
✗
✗
MLE-bench (Chan and others, 2024)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
KernelBench (Ouyang et al., 2025)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
DAComp (Lei et al., 2025)
Code+Research
Rule+Model
✗
✗
✗
✗
✗
✗
✗
Code Competition & Security
LiveCodeBench (Jain et al., 2024)
Code
Rule
✗
✗
✗
✓
✗
✓
✗
CodeElo (Quan et al., 2025)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
Aider Polyglot (Gauthier, 2024)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
CyBench (Zhang and others, 2024)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
BountyBench (Zhang et al., 2025)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
VimGolf-Gym (Cybergod AGI Research, 2025)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
DPAI Arena (JetBrains, 2025)
Code
Rule
✗
✗
✗
✗
✗
✓
✗
Spring AI Bench (Spring Community, 2025)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
AGENTS.md Eval (Gloaguen et al., 2026)
Code
Rule
✗
✗
✗
✗
✗
✗
✗
Tool Use & Web Interaction
WebArena (Zhou et al., 2024)
Web
Rule+Model
✗
✗
✗
✗
✗
✗
✓
AgentBench (Liu et al., 2023)
Tool
Rule
✗
✗
✗
✗
✗
✗
✓
AgentBoard (Ma et al., 2024)
Tool
Rule
✗
✗
✗
✗
✗
✗
✓
τ
\tau
-bench (Yao et al., 2024)
Tool
Rule
✗
✗
✗
✗
✗
✗
✗
τ
\tau^{2}
-Bench (Barres and others, 2025)
Tool
Rule
✗
✗
✗
✗
✗
✗
✗
TheAgentCompany (Xu and others, 2024)
Tool
Rule+Model
✗
✓
✗
✗
✗
✗
✗
Tool Decathlon (Li et al., 2025)
Tool
Rule
✗
✗
✗
✗
✗
✗
✓
ACEBench (Chen et al., 2025a)
Tool
Rule+Model
✗
✗
✗
✓
✗
✗
✓
MCP-Universe (Luo et al., 2025)
Tool
Rule
✗
✗
✗
✗
✗
✗
✓
BFCL (Patil et al., 2025)
Tool
Rule
✗
✗
✗
✗
✗
✓
✓
Context-Bench (Letta, 2025a)
Tool
Rule
✗
✗
✗
✗
✗
✓
✗
Letta Evals (Letta, 2025b)
Tool
Rule+Model
✗
✗
✗
✗
✗
✓
✗
EcomBench (Min et al., 2025)
Tool
Model
✗
✗
✗
✗
✓
✓
✗
DeliveryBench (Mao et al., 2025)
Tool
Rule
✗
✓
✗
✗
✗
✗
✗
WorFBench (Qiao et al., 2024)
Tool
Rule
✗
✗
✗
✗
✗
✗
✓
BrowseComp (Wei et al., 2025)
Search
Model
✗
✗
✗
✗
✗
✗
✓
AgencyBench (Li et al., 2026a)
Code+Tool
Rule+Model
✗
✗
✗
✗
✓
✗
✓
HammerBench (Wang et al., 2024)
Tool
Rule
✗
✗
✗
✗
✗
✗
✗
Operating System & GUI
GAIA (Mialon et al., 2023)
OS
Rule
✗
✓
✗
✗
✗
✗
✓
OSWorld (Xie et al., 2024)
OS
Rule
✗
✓
✗
✗
✗
✗
✗
AppWorld (Trivedi et al., 2024)
OS
Rule
✗
✗
✗
✗
✗
✗
✗
WebSuite (Li and Waldo, 2024)
OS
Rule
✗
✗
✗
✗
✗
✗
✗
OSUniverse (Davydova et al., 2025)
OS
R+M+H
✗
✓
✗
✓
✗
✗
✗
OdysseyBench (Wang et al., 2025)
OS
Rule
✗
✗
✗
✗
✗
✗
✗
OfficeQA (Opsahl-Ong et al., 2026)
OS
Rule
✗
✓
✗
✗
✗
✗
✗
Scientific Research
EXP-Bench (Kon et al., 2025)
Research
Model
✗
✗
✗
✗
✗
✗
✗
PaperBench (Starace et al., 2025)
Research
Model
✗
✗
✗
✗
✓
✗
✗
CORE-Bench (Siegel et al., 2024)
Research
Rule
✗
✓
✗
✗
✗
✗
✓
Auto-Bench (Chen et al., 2025c)
Research
Rule
✗
✗
✗
✗
✗
✗
✗
ResearchCodeBench (Hua et al., 2025)
Research
Rule
✗
✗
✗
✗
✗
✓
✗
AstaBench (Bragg et al., 2025)
Research
Rule+Model
✗
✗
✗
✗
✗
✗
✓
AInsteinBench (Duston et al., 2025)
Code+Research
Rule
✗
✗
✗
✗
✗
✗
✓
ResearchGym (Garikaparthi et al., 2026)
Research+Code
Rule
✗
✗
✗
✗
✗
✗
✗
Mathematics & Knowledge
MMLU (Hendrycks et al., 2020)
Knowledge
Rule
✗
✗
✗
✗
✗
✗
✓
GPQA Diamond (Rein et al., 2023)
Knowledge
Rule
✗
✗
✗
✗
✓
✗
✓
MMMU (Yue et al., 2023)
Knowledge
Rule
✗
✓
✗
✗
✗
✗
✓
MathVista (Lu et al., 2024)
Math
Rule
✗
✓
✗
✗
✗
✗
✗
FrontierMath (Glazer et al., 2024)
Math
Rule
✗
✗
✗
✗
✓
✗
✗
AIME (MAA, 2025)
Math
Rule
✗
✗
✗
✗
✗
✓
✗
HMMT (Harvard-MIT, 2025)
Math
Rule
✗
✗
✗
✗
✗
✓
✗
USAMO (Petrov et al., 2025)
Math
Human
✗
✗
✗
✗
✓
✓
✗
MMMLU (OpenAI, 2024)
Knowledge
Rule
✗
✗
✗
✗
✗
✗
✓
Video-MME (Fu et al., 2024)
Knowledge
Rule
✗
✓
✗
✗
✗
✗
✓
OpenAI-MRCR (OpenAI, 2025)
Knowledge
Rule
✗
✗
✗
✗
✗
✗
✗
HLE (Phan et al., 2025)
Knowledge
Rule
✗
✓
✗
✗
✓
✗
✓
ARC-AGI-2 (Chollet and ARC Prize Team, 2025)
Reasoning
Rule
✗
✗
✗
✗
✗
✗
✗
OODBench (Lin et al., 2026)
Knowledge
Rule
✗
✓
✗
✗
✗
✗
✗
Agent Product Evaluation
xbench (xbench Team, 2025)
Recruit+Mkt
Model
✓
✗
✗
✗
✓
✓
✗
AgentIF-OneDay (AgentIF Team, 2026)
Daily Tasks
Model
✗
✓
✗
✗
✓
✗
✓
Emerging Benchmarks (2026)
Persona2Web (Kim et al., 2026a)
Search
Model
✗
✗
✓
✗
✗
✗
✗
AmbiBench (Sun et al., 2026)
OS
Model
✗
✓
✓
✗
✗
✗
✗
PAHF (Liang et al., 2026)
Tool
Rule+Model
✗
✗
✗
✗
✗
✗
✗
AgenticShop (Kim et al., 2026b)
Search
Model
✗
✗
✗
✗
✗
✗
✗
GAP Benchmark (Cartagena and Teixeira, 2026)
Tool
Rule
✗
✗
✗
✗
✗
✗
✓
AgentLAB (Jiang et al., 2026)
Safety
Model
✗
✗
✗
✗
✗
✗
✓
STING (Talokar et al., 2026)
Safety
Model
✗
✗
✗
✗
✗
✗
✗
GT-HarmBench (Cobben et al., 2026)
Safety
Rule
✗
✗
✗
✗
✗
✗
✗
ForesightSafety (Tong et al., 2026)
Safety
Model
✗
✗
✗
✗
✗
✗
✓
APST (Broadwater, 2026)
Safety
Model
✗
✗
✗
✗
✗
✗
✗
MemoryArena (He et al., 2026)
Search+Research
Rule
✗
✗
✗
✗
✗
✗
✗
WebWorld-Bench (Xiao et al., 2026)
Search+Code
Rule
✗
✗
✗
✗
✗
✗
✓
Gaia2 (Froger et al., 2026)
OS+Search
Rule
✗
✗
✗
✗
✗
✗
✗
SkillsBench (Li et al., 2026b)
Code+Tool
Rule
✗
✗
✗
✗
✗
✗
✓
MATEO (Roccabruna et al., 2026)
Reasoning
Rule
✗
✓
✗
✗
✗
✗
✗
SciAgentGym (Shen et al., 2026)
Research+Tool
Rule+Model
✗
✗
✗
✗
✗
✗
✓
Drug Scouting (Vinogradova et al., 2026)
Search+Research
Model
✗
✗
✗
✗
✗
✗
✗
AD-Bench (Hu et al., 2026)
Tool
Rule
✓
✗
✗
✗
✓
✗
✗
GUI-GENESIS (Cao et al., 2026)
OS
Rule
✗
✓
✗
✗
✗
✗
✗
BookingArena (Logeswaran et al., 2026)
Search
Rule+Model
✗
✗
✗
✗
✗
✗
✗
BrowseComp-V3 (Zhang et al., 2026)
Search
Rule
✗
✓
✗
✗
✓
✗
✗
Collective Behavior (Willis et al., 2026)
Research
Rule
✗
✗
✗
✗
✗
✗
✗
Unsafer (Li et al., 2026c)
Tool
Model
✗
✗
✗
✗
✗
✗
✗
Proxy State Eval (Chuang et al., 2026)
Tool
Model
✗
✗
✗
✗
✗
✗
✗
AlphaEval (Ours)
6 Domains
Rule+Model
✓
✓
✓
✓
✓
✓
✓
3 From Production Requirements to Executable Benchmarks

Figure 3: The requirement-to-benchmark construction framework: four stages from production requirements to automated evaluation.
Existing benchmarks are constructed retrospectively: researchers select artifacts (e.g., resolved GitHub issues), then design evaluation criteria around them. This approach yields clean, reproducible tasks but fundamentally cannot capture the under-specification, implicit constraints, and domain expertise that characterize production work. AlphaEval inverts this direction: we start from authentic production requirements—the actual tasks companies need AI agents to perform for paying customers—and systematically transform them into executable, automated evaluations.
This requirement-to-benchmark construction framework is itself a central contribution. The key challenge is not building a benchmark perse, but providing a standardized, repeatable process from a real-world production need to a rigorous, reproducible evaluation. This enables evaluation of agents at a fundamentally deeper level—not just can the agent code? but can the agent deliver value on the actual tasks businesses pay for? Below we describe each stage of this framework (Figure 3).
Partner Engagement.
We partner with companies whose professional workflows intersect with AI agent capabilities, targeting diversity in O*NET occupational domains (Table 2). Partners include both companies deploying AI agents as core products for paying customers and domain-expert organizations whose daily workflows generate authentic tasks suitable for agent evaluation (e.g., technology media producing in-depth industry analysis). We select partners that satisfy as many of the following criteria as possible: (1) access to authentic, professionally validated task requirements that yield long-horizon deliverables (complete reports, codebases, or analytical artifacts rather than short answers); (2) AI agents integral to revenue-generating workflows; (3) diverse input modalities; (4) domain expertise to co-design stakeholder-aligned evaluation criteria and iteratively refine them as business needs evolve; (5) willingness to share anonymized data.
Domain (O*NET)
Representative Task
Tasks
Input
Eval Paradigm
Human Resources (13-1071)
Resume screening vs. JD
PDF, JPEG
F1 score
Finance & Investment (13-2051)
Segment research & pitch critique
PDF, MD, TXT
LLM-as-a-Judge
Procurement & Operations (13-1020)
BOM cost optimization
Excel, CSV, MD
Constraint verif.
Software Engineering (15-1252)
Full-stack app generation
YAML, Code
UI testing
Healthcare & Life Sci. (29-9099)
eCRF & insurance policy analysis
PDF, MD
LLM + Numerical
Technology Research (15-1221)
AI industry deep analysis
MD
LLM-as-a-Judge
Total

Table 2: Overview of AlphaEval task domains classified by O*NET occupational taxonomy (U.S. Department of Labor, 2025), where Eval Paradigm indicates the primary evaluation method.
Requirement Elicitation.
For each company, we conduct structured engagement spanning approximately one month, combining both online meetings and on-site visits. The critical insight is that production requirements rarely arrive as well-specified task descriptions—they emerge through iterative dialogue. A typical engagement proceeds through three phases: (1) Workflow discovery—companies demonstrate their end-to-end workflows, often revealing that the actual task complexity far exceeds initial descriptions (e.g., a clinical data partner initially described their need as “converting Word documents to JSON,” but meetings revealed a four-layer reasoning chain: temporal phase identification, trigger rule extraction, form field mapping, and constraint validation); (2) Scope negotiation—we jointly determine which segments of long production pipelines can be isolated into self-contained evaluation tasks while remaining professionally meaningful (e.g., negotiating whether to evaluate the full end-to-end CRF construction or focus on visit window computation, which captures the core reasoning challenge); and (3) Ground truth co-construction—domain experts provide or validate reference outputs, as standard answers often do not exist in pre-defined form and must be extracted from actual business decisions (e.g., using real interview shortlists rather than AI-generated candidate rankings). Through at least weekly meetings, we jointly develop task specifications that preserve the original level of under-specification, implicit constraints, and domain knowledge dependency that make production tasks fundamentally harder than research tasks.
Task Formalization.
We provide partner companies with our standardized task package format upfront, and they deliver their tasks according to this structure—ensuring consistency across domains while allowing domain-specific flexibility in evaluation design. Each task is formalized into a self-contained package: (1) Task Specification (query.md)—natural language description preserving the original level of specification; (2) Task Configuration (task.yaml)—structured metadata including task name, domain category, difficulty level, evaluation type, and agent timeout; (3) Input Files (files/)—raw documents required by the task (PDFs, Excel, images, etc.); (4) Evaluation Specification (.eval/rubric.py)—composing one or more evaluation paradigms, with optional ground_truth.json as reference answers. This format serves as a shared contract between our team and partners: we define the structure, partners populate it with authentic production content. Approximately 42% of tasks involve PDFs, 21% structured data files, 25% markdown/text, and 12% code/YAML.
Iterative Validation.
We validate evaluation tasks using frontier agents internally and through collaborative verification with partner companies, averaging three to four refinement cycles per company. This iterative process ensures stakeholder-aligned evaluation: rubrics faithfully capture the quality dimensions that matter to paying customers—not just technical correctness, but the holistic deliverable quality that determines whether a business would accept the agent’s output. Crucially, these criteria are not static: as agent capabilities improved during our evaluation period, several partners raised their quality bars, reflecting the dynamic nature of production evaluation standards.
4 The AlphaEval Benchmark
AlphaEval comprises 94 tasks sourced from companies with paying customers, classified into six O*NET occupational domains (summary statistics in Table 8). Several characteristics distinguish it from existing benchmarks: production provenance (every task from an active commercial deployment), implicit constraints (requirements contain hidden rules and undeclared priorities invisible to outsiders), information fragmentation (key information is scattered across different locations in multiple documents, requiring cross-document reasoning), domain knowledge dependency (tasks demand expertise beyond the task specification, such as medical insurance policies, investment analysis frameworks, and GCP standards), multi-modal heterogeneity (agents process PDFs, spreadsheets, scanned images, and code within single tasks), long-horizon deliverables (outputs are complete professional artifacts—10-page investment reports, full-stack codebases, multi-visit clinical calculations—rather than short answers or code snippets), stakeholder-aligned and evolving evaluation (evaluation criteria are co-designed with domain practitioners who represent actual customers, and may shift as business requirements and agent capabilities evolve), and evaluation pluralism (covers multiple evaluation paradigms).
Task Categories.
We classify tasks following the O*NET occupational taxonomy (U.S. Department of Labor, 2025), ensuring each domain maps to a standardized work activity category. This classification enables systematic coverage analysis and makes the benchmark extensible—any new production task can be mapped to an existing O*NET domain.
Human Resources (11 tasks, O*NET 13-1071): Agents screen candidate resumes against job descriptions. A representative task provides 24 resumes (PDF and JPEG) for an AI Scientist internship at a startup accelerator, mixing objective criteria (“at least one internship longer than 3 months”) with subjective ones (“passion for cutting-edge technology”). The agent must select exactly 6 candidates; evaluation computes F1 against actual interview decisions.
Finance & Investment (22 tasks, O*NET 13-2051): Agents perform investment research and financial data extraction. Tasks include: (a) generating professional segment research reports from startup business plans, following prescribed templates covering market sizing (TAM-SOM-SAM), competitive landscape, and technology deep-dive (14 tasks); (b) synthesizing unstructured meeting transcripts into actionable investor critiques—e.g., designing a 2-minute pitch storyline and assessing whether a healthcare platform’s 20,000-user reach translates to genuine product-market fit given only 70 core users (5 tasks); and (c) extracting structured financial data from multi-year corporate annual reports (3 tasks). Evaluation combines LLM-as-a-Judge with structural validation.
Procurement & Operations (23 tasks, O*NET 13-1020): Agents solve constrained optimization and data processing problems grounded in real procurement workflows. A representative task presents 2,000 board cards with specifications and pricing in Excel, plus a natural language requirements document with implicit constraints (20 tasks). Additional tasks involve procurement bidding data analysis and spreadsheet operations (3 tasks). Evaluation programmatically verifies constraint satisfaction and cost optimality.
Software Engineering (11 tasks, O*NET 15-1252): Agents build or modify full-stack mobile applications from detailed product requirements. A representative task provides database schemas, seed data, and a 200-line requirements document for a poetry appreciation app (built with the UniApp framework) featuring AI-powered playback, community posting, and collection management across four navigation pages. Evaluation employs automated end-to-end UI testing: a headless browser executes user flows and scores 10+ functional requirements.
Healthcare & Life Sciences (16 tasks, O*NET 29-9099): Agents handle clinical trial management and healthcare policy analysis. Tasks include: (a) computing visit windows for electronic Case Report Form (eCRF) systems, where shifting one visit propagates through subsequent windows via cascade dependencies (10 tasks); and (b) analyzing pharmaceutical reimbursement policies, medical insurance calculations, and drug coverage regulations (6 tasks). Evaluation combines LLM-as-a-Judge with numerical verification.
Technology Research (11 tasks, O*NET 15-1221): Agents conduct comprehensive investigations on current technology topics, requiring web search, multi-source synthesis, and structured report generation. A representative task asks the agent to research the survival status of AI agent startups that raised over $100M, including failures, acquisitions, and emerging trends. Evaluation uses LLM-as-a-Judge with weighted rubric points requiring source-backed evidence.
Evaluation Methodologies.
AlphaEval covers four of the five major evaluation paradigms identified in our taxonomy (Section 2): Reference Answer Verification, Formal Logic Verification, Rubric-based Evaluation, and Execution-based Verification (detailed per-paradigm coverage in Table 7). We additionally employ LLM-as-a-Judge (Claude Opus 4.6) as a cross-cutting semantic evaluation method within multiple paradigms. Critically, individual domains compose multiple paradigms—e.g., clinical research combines LLM-as-a-Judge with numerical verification. Every task employs
≥
\geq
2 leaf-node evaluation types (avg. 2.8; Table 9), reflecting the multi-dimensional nature of production quality. All rubric scripts output standardized scores (0.0–1.0) enabling cross-domain comparison.
Economic Value Annotation.
To ground task difficulty in economic terms, we annotate each task with its human replacement cost through a two-stage pipeline: automated AI estimation followed by domain expert calibration (full methodology in Appendix G). After calibration, the 94 tasks represent 2,420 professional hours (
∼
\sim
60 person-weeks) of labor, valued at $154K–$231K (USD) or ¥391K–¥570K (CNY)—validating that AlphaEval captures economically meaningful work.
Evaluation Infrastructure.
The AlphaEval framework is organized around three abstractions: a Task Runner managing evaluation lifecycle, an Evaluator Registry routing tasks to paradigm-specific pipelines, and an Execution Sandbox using Docker containers for isolation. Each rubric script outputs a standardized score
s
task
=
∑
k
w
k
⋅
e
k
∈
[
]
s_{\text{task}}=\sum_{k}w_{k}\cdot e_{k}\in[0,1]
, where
e
k
e_{k}
is the evaluation result from paradigm
k
k
with expert-assigned weight
w
k
w_{k}
. Domain scores are unweighted task means; the overall score is the unweighted mean across six domains, giving each domain equal influence regardless of task count (see Appendix B for details).
Challenges in Production Evaluation.
Constructing AlphaEval surfaced challenges largely absent from research benchmark development: (1) Preserving productive ambiguity—fully disambiguating tasks destroys what makes production tasks difficult; (2) Implicit constraints—practitioners consider requirements “obvious” that are absent from written specifications; (3) Quantifying subjective judgment—experts assess quality holistically, and decomposing into verifiable dimensions inevitably loses information; (4) Evaluation criteria drift—because evaluation is stakeholder-aligned, partner companies revised quality standards as agent capabilities improved and business priorities shifted, requiring ongoing rubric maintenance; (5) Environment fidelity—production agents operate within rich software environments difficult to reproduce in sandboxed evaluation; and (6) Balancing openness and confidentiality—partner companies are cautious about sharing evaluation criteria encoding competitive knowledge.
5 Experiments
5.1 Setup
Models.
We evaluate six frontier models spanning both closed-source and open-source ecosystems. Closed-source models: Claude Opus 4.6 (Anthropic), GPT-5.2 (OpenAI), and Gemini 3 Pro Preview (Google)—representing the strongest proprietary offerings from three major AI labs. Open-source models: Kimi K2.5 (Moonshot), GLM-5 (Zhipu AI), and MiniMax M2.5 (MiniMax)—representing competitive open-weight alternatives. This selection enables direct comparison of the open-source vs. closed-source performance gap in production settings.
Agent Systems.
Models are deployed through four commercial agent products: Claude Code (Anthropic), Codex (OpenAI), GitHub Copilot (GitHub), and Cursor (Cursor). All agents are invoked via their respective CLI interfaces within Docker-sandboxed environments with pinned versions for reproducibility (Table 6 in Appendix). We record full output trajectories (tool calls, intermediate reasoning, and final artifacts) for each run, enabling post-hoc failure analysis.
Configurations.
While
×
=
6\times 4=24
combinations are theoretically possible, we evaluate 14 configurations (Table 3), selecting combinations based on two criteria: (1) real-world adoption—we prioritize model–scaffold pairings that are widely used in production settings by our partner companies and research teams (e.g., Claude Code + Opus, Codex + GPT-5.2, Cursor + Opus); and (2) evaluation cost—each full benchmark run involves 94 tasks with substantial agent execution (e.g., Claude Code + Opus averages 46 turns and 14 minutes per task), making exhaustive enumeration prohibitively expensive. The selected 14 configurations cover all four scaffolds and all six models, ensuring comprehensive coverage while focusing on practically relevant pairings.
5.2 Results and Domain-Level Analysis
Agent Product
Model
HR
F&I
P&O
SE
H&LS
TR
Avg.
Value (USD K)

Claude Code
Claude Opus 4.6
Gemini 3 Pro
GPT-5.2
Kimi K2.5
GLM-5
MiniMax M2.5
Codex
GPT-5.2
GLM-5
Claude Opus 4.6
Kimi K2.5
GitHub Copilot
GPT-5.2
Gemini 3 Pro
Claude Opus 4.6
Cursor
Claude Opus 4.6
Table 3: Average scores (0–100) on AlphaEval across six O*NET domains. Value (USD K) estimates the human replacement cost each configuration delivers, computed as
∑
d
score
d
×
domain_value
d
\sum_{d}\text{score}_{d}\times\text{domain\_value}_{d}
using per-domain expert-calibrated costs (Table 10). Bold: best in column. Underline: second best.
Several key findings emerge from Table 3:
•	• Low absolute scores. The best configuration (Claude Code + Opus 4.6) achieves only 64.41 on average, revealing a substantial research-production gap.

•	• Scaffold matters as much as model. The same Claude Opus 4.6 scores 64.41 via Claude Code, 61.85 via Cursor, 61.31 via GitHub Copilot, but only 53.45 via Codex. GPT-5.2 scores 39.47 via Claude Code but 54.91 via GitHub Copilot—a 15-point spread. This confirms that evaluating agent systems, not just models, is essential.

•	• Extreme domain variance. Procurement & Operations scores range from 30.91 to 88.09, while Human Resources scores never exceed 38.91—no single aggregate score captures production readiness. Model rankings are also domain-dependent: GLM-5 scores 66.43 on Procurement & Operations but only 52.46 on Software Engineering, meaning aggregate rankings would be misleading.

•	• Score ranking ≠
\neq

value ranking: implications for agent selection. Domain-weighted economic value reveals a different picture from average scores. Codex + Opus 4.6 (avg. 53.45, $86K–$129K) outscores Claude Code + Gemini 3 Pro (avg. 50.78) but delivers less economic value ($89K–$133K), because Gemini 3 Pro performs better on high-value domains (Software Engineering, Finance & Investment). This has direct implications for agent selection in practice: (1) organizations should select configurations based on their domain portfolio—a company primarily doing financial analysis should weight F&I performance heavily, not rely on aggregate scores; (2) a multi-agent strategy may be optimal, routing different task types to different configurations (e.g., Claude Code + Opus for finance and research, Copilot + Opus for procurement); and (3) the $40K–$60K value gap between configurations provides organizations with a quantitative basis for agent selection decisions, grounding what is typically an intuition-driven choice in concrete economic terms.

We order domains from easiest to hardest (highest to lowest average score across configurations): Technology Research (avg. 62.0): scores range from 48.36 to 76.36, with strong performance from configurations using Opus 4.6. Tasks requiring up-to-date information retrieval, multi-source synthesis, and technical depth remain challenging, but agents with persistent search strategies achieve meaningful scores. Procurement & Operations (avg. 61.7): Cursor + Opus 4.6 and Copilot + Opus 4.6 reach 88.09; binary pass/fail scoring on the core optimization tasks reflects the zero-tolerance nature of procurement decisions. Software Engineering (avg. 56.3): even weaker models exceed 42 points, but the gap between top (70.95) and bottom (42.03) remains substantial. Finance & Investment (avg. 55.8): Claude Code + Opus 4.6 leads at 70.35, with strong performance from Codex configurations that achieve near-perfect scores on financial data extraction subtasks. Healthcare & Life Sciences (avg. 38.6): Claude Code + Opus 4.6 leads at 50.06; clinical trial eCRF tasks exhibit zero tolerance for numerical errors, while healthcare policy tasks require domain-specific regulatory knowledge. Human Resources (avg. 30.0): best score only 38.91—aligning agent judgments with human hiring decisions remains difficult.
Economic Value Delivered.
Translating scores into economic terms using per-domain expert-calibrated labor costs (Appendix G, Table 10), the best configuration delivers an estimated $110K–$165K in professional labor value while the worst delivers $70K–$105K—a $40K–$60K gap from the same 94 tasks. The Value column in Table 3 reports these domain-weighted values for all 14 configurations, providing organizations with a quantitative basis for agent selection beyond aggregate scores alone.
5.3 Evaluation Reliability
Statistical Reliability.
To address single-run stochasticity, we conduct repeated evaluations for our best-performing configuration (Claude Code + Opus 4.6) across three independent runs (Table 4). The narrow confidence intervals (overall
±
\pm
1.83) confirm that reported scores are stable and that configuration rankings are reproducible across runs. Variance naturally differs across evaluation paradigms—constraint-verification domains show higher variance (P&O std=4.72) than LLM-as-a-Judge domains (F&I std=1.87, TR std=3.56)—reflecting the inherent characteristics of each paradigm rather than evaluation instability.
Domain
Mean
Std
95% CI
Human Resources
[33.77, 38.05]
Finance & Investment
[68.48, 72.22]
Procurement & Ops.
[78.63, 88.07]
Software Engineering
[67.74, 74.16]
Healthcare & Life Sci.
[47.13, 52.99]
Technology Research
[72.26, 79.38]
Overall
[62.58, 66.24]
Table 4: Repeated evaluation results for Claude Code + Opus 4.6 (3 runs). CI = 95% confidence interval.
Meta-Evaluation.
We validate evaluation reliability on 20 randomly sampled LLM-as-a-Judge tasks across all six domains (5 configurations, 1,000 rubric point judgments). Two independent expert annotators (strict A, lenient B) assess each rubric point alongside the automated judge (Table 5).
Pair
Agr.
κ
\kappa
ρ
\rho
r
r
A vs. B
A vs. LLM-as-a-Judge
B vs. LLM-as-a-Judge
Three-way (Fleiss)
—
—
Table 5: Meta-evaluation results: pairwise agreement between two expert annotators (A, B) and the automated LLM-as-a-Judge evaluation across 1,000 rubric point judgments.
All pairwise Cohen’s
κ
\kappa
values fall within the substantial agreement range (0.69–0.78), with Fleiss’
κ
=
\kappa=0.720
confirming three-way reliability. The automated judge shows higher agreement with the lenient annotator (
κ
=
\kappa=0.780
) than the strict one (
κ
=
\kappa=0.697
), consistent with known LLM-as-a-Judge evaluation biases such as self-preference (Panickssery et al., 2024) and self-enhancement (Zheng et al., 2023).
5.4 Failure Mode Analysis
Beyond aggregate performance gaps, we conduct qualitative analysis to understand why agents fail on production tasks. We identify six production-specific failure modes invisible to coding benchmarks (detailed case studies in Appendix H and H.2):
(1) Cascade dependency failure. In Healthcare & Life Sciences, misidentifying a Day 1 anchor produces systematically incorrect window calculations for all subsequent visits. In Finance & Investment, misidentifying a company’s industry cascades through market sizing, comparable company selection, and competitive analysis.
(2) Subjective judgment collapse. In Human Resources, agents extract factual qualifications but fail on soft-skill inference. Tasks with quantifiable criteria score 2–3
×
\times
higher than those requiring holistic judgment.
(3) Information retrieval failures. Technology Research tasks expose five cognitive failure modes: factual hallucination (
∼
\sim
30%), imprecise retrieval (
∼
\sim
35%), rigid search strategies (
∼
\sim
15%), attribution confusion (
∼
\sim
10%), and positive-information bias (
∼
\sim
10%). For example, Claude Opus 4.6 substitutes outdated Series D data for Harvey AI’s F-round with every data point incorrect by a large margin and no hedging language (Table 11 in Appendix). Models also systematically miss negative events (startup failures, funding collapses) because default searches surface success stories—no model reported Robin AI’s distressed sale despite it being a prominent Series C failure.
(4) Cross-section logical inconsistency. In Finance & Investment, agents produce individually plausible paragraphs that contradict each other—a TAM of $50B in one section but $80B two pages later. Models lack a global coherence mechanism across long-form outputs.
(5) Constraint misinterpretation. In Procurement & Operations, agents optimize explicitly stated objectives while violating implicit constraints, and exhibit “synergy blindness”—optimizing components independently rather than jointly. When a procurement problem has no feasible solution (conflicting constraints), the majority of agent responses fabricate a “best effort” solution rather than declaring infeasibility—a particularly dangerous behavior in production.
(6) Format compliance failures. The most production-specific failure: agents produce substantively reasonable analyses that score poorly because the output format is incompatible with downstream consumption.
6 Discussion
AlphaEval demonstrates that production-grounded evaluation reveals capability gaps invisible to research benchmarks—not merely harder tasks, but a qualitative mismatch between the skills research benchmarks select for (precise instruction following, deterministic reasoning, short-horizon outputs) and what production demands (tolerance for ambiguity, domain-appropriate judgment, long-horizon deliverables, and format compliance under stakeholder-defined quality standards). For model developers, AlphaEval identifies failure modes invisible until agents encounter real business requirements; for deploying organizations, it offers ready-made evaluation infrastructure. We open-source the evaluation framework and construction methodology, enabling the community to build production-grounded benchmarks for their own domains—addressing the continuous evolution challenge through collaborative development.
From Capability Measurement to Value Measurement.
A distinctive feature of AlphaEval is its economic value grounding, which enables a shift from asking “how well does the agent perform?” to “how much value does the agent deliver?” Our domain-weighted analysis reveals that the best agent configuration delivers an estimated $110K–$165K in equivalent professional labor value across the benchmark, while the worst delivers only $70K–$105K. This framing has practical implications: organizations can directly compare agent licensing costs against the value differential between configurations, making agent selection an economic optimization problem rather than a purely technical one.
Limitations.
Several limitations should be acknowledged. First, the current benchmark covers six O*NET domains from seven companies; while diverse, it does not yet span all occupational categories where agents are deployed (e.g., legal, education, creative industries). Second, our evaluation relies on a single snapshot in time—both agent capabilities and partner quality standards evolve, and longitudinal tracking remains future work. Third, the economic value estimates, while expert-calibrated, involve assumptions about benefit multipliers and wage distributions that may not generalize across all markets. Fourth, we evaluate only four commercial agent scaffolds; emerging open-source frameworks and custom enterprise pipelines are not yet represented. Finally, the 14 configurations, while covering all models and scaffolds, do not exhaust all possible pairings, and performance on untested combinations may differ.
7 Conclusion
We present AlphaEval, a production-grounded benchmark of 94 tasks sourced from seven companies across six O*NET occupational domains, together with a standardized requirement-to-benchmark construction framework. Our evaluation of 14 model–scaffold configurations across six frontier models and four commercial agent products reveals three key insights: (1) the best configuration (Claude Code + Opus 4.6) achieves only 64.41/100, exposing a substantial gap between research benchmark performance and production readiness; (2) scaffold choice matters as much as model choice—the same model can vary by 11–15 points depending on the agent product, confirming that evaluating complete agent systems rather than models alone is essential; and (3) domain-weighted economic value reveals that score rankings do not always align with value rankings, providing organizations with a more nuanced basis for agent selection. We identify six production-specific failure modes—cascade dependencies, subjective judgment collapse, information retrieval failures, cross-section inconsistency, constraint misinterpretation, and format compliance—that are invisible to coding-centric benchmarks. By open-sourcing the evaluation framework and construction methodology, we aim to enable community-driven evolution: organizations can adopt our standardized pipeline to build production-grounded benchmarks for their own domains.
Acknowledgments
We thank Keyu Li for his valuable comments, and Tianze Xu and Zhen Huang for their valuable contributions to the early stages of this project.