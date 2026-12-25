# 原文存档｜CADAgentBench: Benchmarking LLM Agents on End-to-End Mechanical Engineering Workflows

> 来源：arXiv:2612.06015v1（cs.AI）　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.06015
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Large language model (LLM) agents show strong promise for automating mechanical part development, from reading drawings and standards to computer-aided design and physics simulation. However, existing benchmarks remain fragmented, mostly testing single-turn shape generation without structural physics or relying on model-based judges. We introduce CADAgentBench, an agentic benchmark for end-to-end mechanical engineering workflows across closed-ended reconstruction and open-ended structural design optimization. Each task provides an interactive sandbox with 3D rendering and an in-loop solver, while an isolated rule-based verifier grades true-scale geometry and unseen load checks. We ground 200 public tasks in real industrial parts and published standards, perturbing dimensions to limit reliance on prior knowledge and verifying task solvability. We benchmark 11 frontier LLM agents, finding that the strongest achieves 75.0% overall and different model families lead two different tracks. Trajectory analysis further reveals that dense drawings remain hard despite 3D rendering, whereas design agents overfit in-loop checks and fail the final judge. These findings provide practical guidance for the broader research community.

Figure 1: Representative tasks and outputs of six LLM agents on CADAgentBench. In Reconstruction (top), agents reconstruct a unique true-scale 3D solid from dimensioned 2D drawings, with deviations from the reference shown in orange. In Design (bottom), agents create or lighten a load-bearing part inside a 3D envelope with mounting, keep-out, and stress constraints. Cell numbers report Reward: the average of the Mass and Visual rubrics on CADAgentBench-Recon, and Mass Efficiency on CADAgentBench-Design.
††footnotetext: *Corresponding author: jjl7199@psu.edu
1 Introduction
Developing production-ready mechanical parts is time-consuming and demands specialized engineering expertise. Beyond mastering computer-aided design (CAD) software, engineers must navigate workflows that span interpreting technical drawings and regulatory standards, modeling exact three-dimensional (3D) geometry, and running finite element simulations to verify structural strength. Automating these end-to-end mechanical engineering workflows holds significant promise for accelerating hardware development and lowering barriers to physical design.
Recently, large language model (LLM) agents have demonstrated strong autonomy across complex, multi-step tasks, including software engineering [22, 39, 53, 57], scientific research ideation and R&D [7, 37]. These capabilities align greatly with the iterative reasoning and design skills required of human CAD engineers. To put these capabilities into practice, LLM agents can leverage their coding skills acquired through large-scale pretraining and post-training to use scriptable CAD kernels [8, 35], 3D renderers, and finite element method (FEM) solvers [15, 9] for geometric modeling, visual and physical evaluation, and iterative design refinement. Unlocking this potential calls for realistic benchmarks that evaluate agents across end-to-end engineering workflows and guide the development of more capable systems.
However, existing benchmarks remain too fragmented to serve this role. Most CAD and drawing benchmarks [51, 25, 44, 43, 23] restrict evaluation to single-turn shape prediction without an interactive environment and rescale outputs to a unit box, obscuring errors in physical scale and internal geometry. Recent agentic 3D and software benchmarks support multi-turn interaction, yet they either omit structural physics [17, 33, 10, 1] or rely on model-based judges [27, 13], raising reliability and bias concerns. Meanwhile, engineering simulation benchmarks test solver calls on fixed geometry [40] or grade designs with the exact same checks agents query during iteration [19, 6], leaving evaluation vulnerable to in-loop overfitting.
To this end, we introduce CADAgentBench, an agentic benchmark for evaluating LLM agents on end-to-end mechanical engineering workflows across closed-ended reconstruction and open-ended structural design optimization (Figure 1). From nearly
candidate tasks, we construct
verified containerized environments [20], releasing
stratified public tasks and holding out
private tasks. CADAgentBench reflects three design philosophies. ❶ Interactive CAD and solver-in-the-loop sandbox. Each environment pairs programmatic CAD tools with an in-loop physics solver so agents can autonomously test and refine their designs through execution feedback before submission. ❷ Grounded in real-world engineering data. Tasks are seeded from real industrial parts and published engineering standards while perturbing dimensions and stripping source identifiers to limit recall from prior knowledge. ❸ Rule-based verification and task solvability. An isolated offline verifier deterministically grades true-scale geometry and physical load margins under unseen tests. Every task also includes a verified reference solution and passes completeness checks so failures reflect agent capability rather than flawed specifications.
Evaluating
frontier LLM agents on CADAgentBench shows substantial headroom, with the strongest agent reaching
75.0\%
overall. Different model families lead reconstruction and design, indicating that blueprint comprehension and physics-guided optimization require distinct capabilities. Trajectory analysis further uncovers two systematic bottlenecks. In reconstruction, agents struggle on densely dimensioned drawings even when inspecting renders of their own 3D models, pointing to multi-view constraint reading as the main hurdle. In design, agents aggressively pare away material until in-loop solver checks barely pass, causing most failed submissions to clear visible checks yet fail final verification. We hope CADAgentBench serves as a stepping stone toward building fully autonomous agents for end-to-end mechanical engineering workflows.
Table 1: Comparison with CAD, 3D and engineering benchmarks. Agentic: interactive environment for iterative execution. Input: T text, I image, D dimensioned drawing, G 3D geometry. Task: R rebuild, D design, A analysis. EG exact geometry at true scale, PH physics check of the submitted part, RB rule-based grade without a model judge, SC solvability check. (✓) partial, – not applicable.

Setting
Verification
Benchmark
Venue
Tasks
Agentic
Input
Task
EG
PH
RB
SC
[0pt][0pt]    CAD generation and reconstruction
Text2CAD [25]
NeurIPS’24
✗
T
R
✗
✗
(✓)
✗
CAD-Recode [44]
ICCV’25
✗
G
R
✗
✗
✓
✗
BenchCAD [55]
arXiv’26
✗
I
R
✗
✗
✓
✗
Drawing2CAD [43]
ACM MM’25
✗
I
R
✗
✗
✓
✗
IterCAD [21]
EMNLP’26
(✓)
D
R
✗
✗
✓
✗
RealCADBench [27]
arXiv’26
(✓)
T/I/D
R
✗
✗
✗
(✓)
[0pt][0pt]    3D and CAD agent environments
BlenderGym [17]
CVPR’25
(✓)
I/G
R
(✓)
✗
✓
(✓)
3DHarnessBench [33]
arXiv’26
✓
I/G
R
✗
✗
✓
✗
BlenderWorld [13]
arXiv’26
✓
T/I
D
✗
✗
(✓)
CADWorld [10]
arXiv’26
✓
T/I
R
✓
✗
✓
(✓)
ProSoftArena [1]
CVPR’26
✓
T
R
✗
✓
✓
[0pt][0pt]    Engineering and physics
FEABench [40]
NeurIPS-W’24
(✓)
T
A
✗
(✓)
✓
EngDesign [19]
NeurIPS’25
(✓)
T
D
(✓)
✓
✓
Physics-in-the-Loop [6]
IJCAI’26
(✓)
T
D
✓
✓
✗
CADAgentBench

✓
T/D/G
R/D
✓
✓
✓
✓

2 Related Work
2.1 CAD Generation and Reconstruction
Early CAD datasets such as ABC [26], SketchGraphs [46], DeepCAD [51], and AutoMate [24] provide large collections of sketch constraints and construction histories. Building on these corpora, later benchmarks evaluate whether models can generate CAD programs from text prompts [25, 2, 36], point clouds [44], or images [11, 55]. LLM-based generators also produce parametric CAD sketches and programs from text and images [52, 28, 18]. More recent methods add tool use trained with reinforcement learning [16], clarifying questions before modeling [54] and B-rep primitive grounding [29]. A parallel line of work reconstructs CAD models from orthographic drawings, progressing from template retrieval [49] and unlabeled line views [43] to dimensioned projections [42, 23, 27, 34] and visual editing loops [21]. However, most of these benchmarks treat CAD modeling as a single-turn generation task, and they sample standard tables only to vary part dimensions [55]. Their evaluators also rely on surface distance or bounding-box normalized overlap, which misses errors in physical scale and internal volume. In contrast to prior drawing and image reconstruction benchmarks, CADAgentBench evaluates multi-turn LLM agents on exact B-rep solid properties at true millimeter scale and verifies solvability through full-dimensioning tests paired with blind rebuilds by state-of-the-art LLMs, as summarized in Table 1.
2.2 Agentic and Physics-Grounded Evaluation
Execution-based benchmarks evaluate LLM agents on software maintenance [22], command-line tasks [39], reinforcement learning sandboxes [53], and scientific research [37]. Computer-use benchmarks such as CADWorld [10] and ProSoftArena [1] place agents inside desktop CAD and engineering applications and then check the output files, yet their tasks prescribe the modeling operations or target dimensions rather than open-ended structural synthesis. Agentic 3D benchmarks in Blender [12, 17, 33, 13] similarly evaluate scale-normalized meshes or language-model rubrics without testing load capacity. Engineering benchmarks incorporate physical simulation through structural bracket datasets [50], solver tasks [40], domain design problems [19], and mechanism or rule checks [58, 6]. However, existing simulation benchmarks either test solver operation rather than part synthesis or check designs without an FEM analysis of each submitted part. Topology optimization [5, 47] computes a material layout once an engineer has formulated the loads, and learned generators such as TopoDiff [38] approximate this layout on 2D grids. Each topology optimization run still requires hundreds of FEM solves on a voxel grid, and it leaves an engineer to convert the density field into a manufacturable CAD solid. CADAgentBench-Design instead asks an agent to satisfy load cases derived from published engineering standards and deliver an editable 3D B-rep solid verified under unseen load perturbations.
3 CADAgentBench
CADAgentBench evaluates whether LLM agents can carry out the end-to-end mechanical engineering workflow, from reading a specification to delivering a part that is exact at true scale and carries its required loads. Two tracks cover the two halves of this workflow, reproducing a specified part and designing a new one, and both run in the same interactive sandbox with offline rule-based grading.

Figure 2: Data curation and agent evaluation in CADAgentBench. (a) Data Curation Pipeline: CADAgentBench-Recon (top) and CADAgentBench-Design (bottom) follow four aligned stages for data curation. (b) Agent Evaluation Protocol: the LLM agent reads the task brief and iterates on CAD code and self-verification inside an offline sandbox, while a separate rule-based verifier container grades the submission against withheld references and hidden tests.
3.1 Sandbox and Evaluation Protocol
To support iterative engineering workflows, we package every task inside an isolated Docker container [20]. Inside this sandbox, agents write parametric CAD code [35, 8] and render multi-view images to visually inspect the 3D solids they build. On CADAgentBench-Design, we additionally equip the sandbox with an FEM solver [15, 9] and an in-loop checker that evaluates visible geometric and load requirements during iteration. The agent submits a Python script that builds a single solid before the time limit expires. After the episode, a deterministic rule-based verifier, the final judge, rebuilds this solid in a separate offline container and grades it against the withheld references.
3.2 CADAgentBench-Recon
Reconstruction is a closed-ended track that tests whether agents can read a dimensioned multi-view engineering drawing and rebuild the part it specifies. Each drawing defines exactly one correct solid, and the agent must reproduce every feature at true millimeter scale.
Data Curation.
To pair realistic mechanical geometry with clean ground-truth models, we curate parts from two complementary sources: public-domain industrial assemblies [24] and multi-section castings modeled after classic machine-drawing textbooks. We choose boundary representation (B-rep) solids as our ground-truth format because it is the industrial CAD standard that preserves exact analytic surfaces and internal features without mesh discretization error. We deduplicate repeated assembly components and filter out trivial plates or invalid bodies to retain distinct single-solid parts. To maximally avoid LLMs recalling from pretraining knowledge, we strip all source part names and perturb driving dimensions such as bore diameters and wall thicknesses on textbook castings. For each curated solid, we run hidden-line removal and planar cross-sectioning in the CAD kernel [35] to project dimensioned orthographic and section sheets, providing only the rendered 2D views in the sandbox while withholding the underlying 3D solid for offline verification.
Rule-Based Verifier.
Many CAD benchmarks grade similarity to the golden reference only by comparing sampled surface points on rescaled shapes, which can hide errors in physical size and internal cavities. To address these gaps, we designed a rule-based verifier that grades two complementary rubrics:
•	• Mass score S
mass

S_{\text{mass}}

evaluates volumetric and internal-feature alignment at true physical scale, catching size errors and missing internal cavities. It compares features like center of mass, principal moments of inertia, etc. We defer details to Appendix B.

•	• Visual score S
visual

S_{\text{visual}}

evaluates surface-level geometric similarity and spatial alignment. It combines silhouette overlap across orthographic and section views with two-way surface distance between the submission and the reference answer.

Because a mirrored part keeps the volume and principal moments of the original, the verifier also checks the signs of the off-diagonal products of inertia to detect reflection. A task counts as Solved only when an unmirrored solid reaches at least
on both
S
mass
S_{\text{mass}}
and
S
visual
S_{\text{visual}}
Solvability Verification.
Automated 2D projection is not always invertible. Projected views can omit a driving dimension or obscure an internal feature behind overlapping lines, making the task unsolvable. To guarantee solvability, we first enforce full dimensioning [3] by testing that every geometric feature carries both its size and its location on the drawing. In addition, to ensure visual readability, we use state-of-the-art LLMs available during curation to run blind rebuilds from the rendered sheets alone under an unrestricted budget, repairing any sheet whose views remain ambiguous.
3.3 CADAgentBench-Design
CADAgentBench-Design is an open-ended track that tests whether agents can design a load-bearing part with physics simulation in the loop. Each task asks for the lightest part that carries specified loads, starting from an empty design space or, in Lightweighting tasks, from an existing part, so many different shapes can succeed and the verifier tests load capacity rather than shape.
Task Sourcing and Construction.
Building a design task requires pairing realistic physical constraints and executable load tests. To keep these constraints faithful to real service conditions, we draw quantitative load and geometry rules from published engineering standards and competition rulebooks across
domains. These sources include Formula Student and Baja SAE vehicle rules alongside NASA and CubeSat standards [14, 45, 41, 48] and US federal regulations. Starting from a rule in one of these documents, we translate the constraint into two task components.
•	• 3D workspace and brief. We construct a 3D envelope with keep-out zones and mounting interfaces where loads enter the part. We also write the requirement text in plain language without naming the source standard so agents recall minimally from parametric knowledge.

•	• Visible and held-out load cases. We expose the standard’s nominal load cases in the sandbox so agents can iterate with the in-loop FEM checker. From a fixed template, we also derive held-out load cases for the final judge by applying 10

10\%

overloads or directional shifts, informing agents in the brief that unseen perturbations apply.

Rule-based Grading.
We grade each submission in two stages, where a part must pass all feasibility tests before its weight is scored by Mass Efficiency
R
R

R
=
m
ref
m
⋅
𝕀
⁡
[
feasible
]
R=\frac{m_{\text{ref}}}{m}\cdot\mathbb{I}[\text{feasible}],

where
m
m
is the submitted part’s mass and
m
ref
m_{\text{ref}}
is the mass of a verified reference part (or the starting baseline solid on Lightweighting tasks).
1	1. Feasibility. First, the part must form a single closed 3D solid that stays inside the allowed envelope and clears all keep-out zones. Next, our FEM verifier simulates every visible and held-out load case to confirm that structural strength meets the required safety factor. Because single-node von Mises stress diverges at sharp re-entrant corners as the mesh is refined, we linearize stress across load-carrying cross-sections following ASME pressure-vessel design practice [4]. Since agents can submit any shape, the verifier locates these sections on the submitted mesh itself instead of predefined planes. When standards require it, we additionally check deflection limits, buckling, and natural frequency. Appendix B.2 provides further implementation details.

2	2. Mass Efficiency. Any infeasible part receives R
=

R=0

, whereas a feasible part scores 1.0

at the reference mass m
ref

m_{\text{ref}}

and exceeds 1.0

when lighter.

Solvability Verification.
Strict envelope bounds and multi-case safety factors can conflict or leave designs sensitive to mesh discretization. We therefore build an explicit reference CAD solid for every CADAgentBench-Design task and admit the task only after this reference satisfies every visible and held-out requirement on both the default mesh and a refined half-size mesh, verified by a manual review of its governing cross-sections. We also validate our FEM pipeline against analytical NAFEMS benchmarks within
1.5\%
and SimJEB stress fields [50] at
r
=
r=0.988
. Details are provided in Appendix B.
3.4 Benchmark Statistics
Figure 3: Statistics of CADAgentBench. The left panel counts the printed dimensions on the Reconstruction drawings that have a machine-readable dimension record. The right panel counts the visible and held-out load cases of each Design task.
We start from about
k public CAD parts [24] and the requirement clauses of engineering standards in
domains. We then screen out invalid, duplicate and trivial parts, which leaves about
candidate tasks. Next, we build each candidate into a sandbox task and discard about
that fail our solvability or quality checks, which leaves
verified tasks, as detailed in Appendix A. To keep evaluation affordable, we select
of these tasks stratified by difficulty, and keep the rest as private tasks. As shown in Figure 3, Reconstruction drawings carry a median of
dimensions and up to
. Design tasks specify a median of
visible load cases alongside 3D envelope and keep-out constraints.
3.5 Preventing Benchmark Exploit
Giving LLM agents shell and tool access introduces incentives to exploit the verifier and the sandbox rather than solving the task. We design two safeguards against exploitation:
•	• Adversarial perturbations fail verification. On reconstruction tasks, we perturbed each reference solid with dimension errors or missing features and adding hand-built counterexamples across tasks. None of these are graded as Passed. We also ensure that empty scripts score at most 0.006

on Reconstruction and 0

on Design.

•	• Strict isolation and post-hoc trajectory inspection. We keep all reference solids and held-out load cases out of the agent sandbox and run the verifier in a separate offline container. Post-hoc inspection of agent trajectories identified 47

attempts to search the filesystem, and none reached any reference or grading file.

4 Experiments
4.1 Experiment Setup
Models.
We evaluate both proprietary and open-weight frontier models on CADAgentBench. Across Google, OpenAI, and Anthropic, we test Gemini 4 Argon, Gemini 3.8 Flash, GPT-6.1 Sol, GPT-6.1 Terra, Claude Opus 5.5, Claude Sonnet 5.5, and Claude Haiku 4.5. Among open-weight models, DeepSeek V4.1 Flash, GLM-5.3-Flash, and Qwen3.8-27B accept images, whereas DeepSeek V4-Pro accepts text only. We therefore evaluate this text-only model on Design alone, where task specifications and starting solids are provided in text and code.
Harnesses.
Following Terminal-Bench [39], we treat each model and its harness together as one agent, since providers increasingly train models inside their own harnesses. Each proprietary model runs in its provider’s native harness as grouped in Table 4.1, while open-weight models run in Terminus-2 [39]. All harnesses share the same sandbox and software stack. Every task runs in an identical isolated container with two vCPUs, 8 GB of memory, and a time budget of one hour for Reconstruction and two hours for Design. Agents have no internet access other than system package mirrors for installing dependencies.
Metrics.
On Reconstruction, we report the Solved rate, the mean Mass and Visual scores, and their average as the Reward. On Design, we report the Feasible rate and the mean Reward, which is the Mass Efficiency
R
R
of Equation 1. Overall averages the Solved and Feasible rates across both tracks, and Time reports the mean wall-clock time spent to solve a task in minutes.
Table 2: Main results on CADAgentBench, grouped by agent harness. Best results across all models are in bold and second-best are underlined. †Text-only model, evaluated on CADAgentBench-Design only.

Overall
Reconstruction
Design
Efficiency
Model
Success (%)
↑
\uparrow
Mass
↑
\uparrow
Visual
↑
\uparrow
Solved (%)
↑
\uparrow
Feasible (%)
↑
\uparrow
Reward
↑
\uparrow
Time (m)
↓
\downarrow
[0pt][0pt]      Harness: Antigravity
Gemini 4 Argon
Gemini 3.8 Flash
[0pt][0pt]      Harness: Codex
GPT-6.1 Sol
GPT-6.1 Terra
[0pt][0pt]      Harness: Claude Code
Claude Opus 5.5
Claude Sonnet 5.5
Claude Haiku 4.5
[0pt][0pt]      Harness: Terminus-2
DeepSeek V4.1 Flash
Qwen3.8-27B
GLM-5.3-Flash
DeepSeek V4-Pro†

4.2 Main Results
Frontier agents remain far from saturating CADAgentBench.
Table 4.1 reports results for all 11 agents, grouped by harness. Gemini 4 Argon and GPT-6.1 Sol lead at 75.0% and 73.0% overall yet still fail roughly one task in four. Held-out load cases are essential to preventing Design saturation, lowering top feasibility from 98.0% on visible checks alone to 70.0% at the final judge while preserving model rankings. Performance spans down to 0.5% for Claude Haiku 4.5, and even within Claude Code alone Claude Opus 5.5 reaches 63.0% versus 26.5% for Claude Sonnet 5.5.
Drawing reconstruction and design optimization require different capabilities.
Although Gemini 4 Argon and GPT-6.1 Sol reach similar overall scores, their track rankings reverse. Gemini 4 Argon solves the most drawings at 89.0%, driven largely by dense textbook castings (Section 5.2), whereas GPT-6.1 Sol leads Design feasibility at 70.0%. Reading dense multi-view drawings and iterating with an FEM solver thus rely on distinct capabilities that no single model dominates.
Open-weight models are more competitive on Design than on Reconstruction.
Among open-weight models, DeepSeek V4.1 Flash leads at 34.0% overall. Its solved rate on CADAgentBench-Recon is only 20.0%, yet its feasible rate on CADAgentBench-Design reaches 48.0%, surpassing Claude Sonnet 5.5. We hypothesize that this gap stems from feedback density. In Design, the in-loop solver returns a numerical margin after each revision, providing clear signals for iterative refinement. Meanwhile, Reconstruction offers no such quantitative signal and demands accurate multi-view drawing reading from the start.
Passing load checks does not imply better lightweight design.
Feasibility records only whether a part survives every check, whereas Reward also credits feasible designs that use less material than the reference. Gemini 4 Argon, Claude Opus 5.5, and GPT-6.1 Terra achieve nearly identical Design feasibility at 61.0–62.0%, yet their Reward spans from 1.082 down to 0.738. Meeting structural strength limits and trimming excess material thus remain distinct challenges even among frontier agents.
4.3 Further Analysis

Figure 4: Cost against overall success. Cost is the mean API cost per task. We use the provider’s pricing for proprietary models, and DeepInfra’s pricing for open-source models.
Table 3: Input study on the ablation subset of Reconstruction tasks. Task is unsolvable without the visual drawing. Giving Opus 5.5 the dimensions as text or the vector file raises its Solved rate from 71.8% to 79.5% and 84.6%, whereas Sonnet 5.5 does not improve. The shaded row is the default benchmark setting.

Claude Opus 5.5
Claude Sonnet 5.5
Agent Input
Solved
Reward
Solved
Reward
No drawing, text brief only
Drawing image
Drawing + dimensions as text
Drawing + vector file (DXF)
Most success comes at moderate cost.
Figure 4 plots mean API cost per task against overall success, where four models form the Pareto frontier. GPT-6.1 Terra reaches 62.0% at $0.38 per task, nearly matching the far costlier Claude Opus 5.5. At the top of the frontier, Gemini 4 Argon and GPT-6.1 Sol achieve comparable success while Gemini 4 Argon costs more than four times as much per task. Wall-clock runtime in Table 4.1 follows a similar pattern, as GPT-6.1 Sol finishes in 26.4 minutes per task compared with 60.9 minutes for Gemini 4 Argon.
Structured drawing inputs benefit only strong agents.
To test what bottlenecks agents on Reconstruction, we evaluate Claude Opus 5.5 and Claude Sonnet 5.5 across four input types on a stratified subset of 78 tasks. As shown in Table 3, removing the drawing drops both models to 0.0%, confirming that text briefs alone provide no shortcut cues. Supplying parsed dimensions or exact DXF vectors lifts Claude Opus 5.5 from 71.8% to 84.6%, showing that raster sheet reading accounts for nearly half of its failures. Still, Opus misses 15.4% of tasks even with exact vectors and Sonnet 5.5 remains near 23–31%, indicating that 3D spatial reasoning and CAD construction remain critical.
5 Behavior Analysis
We next analyze the trajectories to understand how agents work on the two tracks and why they fail. We partition each trajectory into four stages, namely input reading, CAD coding, FEM checks and render inspection, with the full rules, per-model statistics and case studies in Appendix E.
Figure 5: Share of agent time per work stage. Each bar averages the runs of one agent over the 100 tasks of a track.
Figure 6: Failure modes. (a) Solved rate by the number of dimensions on the drawing. (b) Outcome of every CADAgentBench-Design run. (c) Distribution of the five strongest agents’ CADAgentBench-Design submissions by the extra load that each part could carry before it fails a visible load case.
5.1 Agent Workflow
Strong agents self-verify extensively before submission.
Figure 5 shows that verification takes a large share of agent time, and its form follows the feedback that each track offers. On Design, self-verification means simulation, and the five strongest design agents run the in-loop FEM verifier on their final part after the last edit in at least 92% of runs. On Reconstruction, self-verification is visual, as stronger agents crop single views of the drawing and render their own part to compare it with the sheet. Gemini 4 Argon and GPT-6.1 Sol render their own part in about two thirds of runs, whereas Claude Sonnet 5.5, Claude Haiku 4.5 and DeepSeek V4.1 Flash never do self-verification.
5.2 Failure Modes
Reconstruction fails on dense drawings.
Figure 6a groups the CADAgentBench-Recon drawings into three tiers by their number of dimensions. The four strongest agents solve over 93% of the sparsest drawings, yet GPT-6.1 Sol and Claude Opus 5.5 solve only 32.3% and 29.0% of dense ones. A typical cause is a dimension attached to the wrong feature, which still looks plausible in a coarse render of the part. Gemini 4 Argon is the exception and keeps most of its accuracy on dense drawings, which matches the extra time it spends on them as Appendix E shows.
Weak design agents fail to build valid solids.
Figure 6b divides the CADAgentBench-Design runs of each agent into four outcomes. Claude Haiku 4.5 produces no valid part in 63% of runs, and GLM-5.3-Flash and Qwen3.8-27B fail in the same way in nearly half of their runs. These agents stall on CAD kernel errors and keep-out violations, so they rarely reach the solver feedback that drives design improvement. In contrast, strong agents like Gemini 4 Argon and GPT-6.1 always produce a valid solid.
Strong design agents over-optimize to the visible checks.
Strong agents trim each part until it barely passes the checks they can run, leaving little reserve for off-nominal loads. As a result, about two thirds of the failures of the five strongest design agents pass every visible check and fail only at the final judge. Figure 6c shows why, as these failed submissions carry a median of only 6% extra load before violating a visible load case. Feasible parts instead keep a 23% reserve, leaving enough margin for the 10% held-out overloads.
6 Conclusion
We present CADAgentBench, an agentic benchmark that evaluates LLM agents on end-to-end mechanical engineering workflows across closed-ended part reconstruction and open-ended structural design. The benchmark grounds solvable tasks in real industrial parts and published standards, pairing interactive CAD and solver-in-the-loop sandboxes with isolated rule-based verification. Evaluating
frontier LLM agents reveals substantial headroom, with different model families leading reconstruction and design. Trajectory analysis shows that reading dense drawings remains a key bottleneck despite extensive self-verification, and agents frequently overfit in-loop checks and fail final verification. We hope CADAgentBench will serve as a rigorous foundation for developing capable agents in real-world mechanical engineering.
LLM Usage Statement
The research idea and benchmark design of CADAgentBench are the original work of the authors. Beyond the models evaluated in our experiments, we used LLMs to assist with data sourcing, converting task candidates into sandboxed tasks, and polishing the writing.