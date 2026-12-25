# 原文存档｜Agents' Last Exam

> 来源：arXiv:2606.05405v1（cs.AI）　｜　日期：2026-06-03

> 原文链接：https://arxiv.org/abs/2606.05405

> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Recent AI systems have achieved strong results on a wide range of benchmarks, yet these gains have not translated into economically meaningful deployment across many professional domains. We argue that this gap is largely an evaluation problem: widely used benchmarks lack sustained performance measurement on real and economically valuable workflows. This paper introduces Agents’ Last Exam (ALE), a benchmark designed to evaluate AI agents on long horizon, economically valuable, real world tasks with verifiable outcomes. Developed in collaboration with 250+ industry experts, ALE covers non-physical industries defined with reference to O*NET / SOC 2018 (the U.S. federal occupational taxonomy). It is organized around a task taxonomy with 55 sub fields grouped into 13 industry clusters covering 1K+ tasks. Current results show that the hardest tier remains far from saturated: across mainstream harness and backbone configurations, the average full pass rate is 2.6%. ALE is designed as a living benchmark: its task pool grows continuously as new workflows and industries are onboarded. More broadly, ALE is intended not merely as another leaderboard, but as an instrument for closing the gap between benchmark success and GDP relevant impact.
Website         GitHub        HuggingFace         Leaderboard
Organization & Execution Team
Yiyou Sun*, Xinyang Han*, Weichen Zhang*, Yuanbo Pang*, Tianyu Wang*, Yuhan Cao*, Yixiao Huang*, Chris Duroiu, Haoyun Zhang, Jeffrey Lin, Weishu Zhang, Tyler Zeng, Ying Yan, Bo Liu, Hanson Wen, Mingyang Xu, Xiaoyuan Liu, Zimeng Chen, Weiyan Shi, Amanda Dsouza, Vincent Sunn Chen, Dawn Song*
* Core contributors.
Advisory Committee
Patrick Bryant, Carl Boettiger, Yamini Rangan, Bradley Rothenberg, Kyle Steinfeld, Arvind Rao, Tapio Schneider, Georgios Yannakakis, Laure Zanna, Kaan Ozbay, Ida Sim, Tarek Zohdi, George Em Karniadakis, Jack Gallant, Teresa Head-gordon
Data Contributors
Yushan Li, Wenxi Deng, Tao Sun, Huiqi Wang, Zhun Wang, Justin Xu, Chris Yuhao Liu, Yafei Cheng, Rongwang Hu, Aras Bacho, Shengcao Cao, Zengyi Qin, Yixiong Chen, Hengduan Fan, Hao Liu, Lin Zeng, Shashank Muralidhar Bharadwaj, Litian Gong, Yingxuan Yang, Maojia Song, Ruheng Wang, Zongzheng Zhang, Honglin Bao, Shuo Lu, Jianhong Tu, Zhonghua Wang, Zheng Zhang, Zijiao Chen, yanqiong Jiang, Zhendong Li, Bohan Lyu, Chang Ma, Peiran Xu, Benran Zhang, Shangding Gu, Haoyue Hua, Haoyang Li, Wanzhe Liao, Chengzhi Liu, Junbo Peng, Haoran Sun, Zechen Xu, Bo Chen, Jiayi Cheng, Yi Jiang, Keying Kuang, Yuan Li, Youbang Pan, Ziyan Rao, Alexander Schubert, Yifan Shen, Vincent Siu, Xiatao Sun, Kangqi Zhang, Xiaopan Zhang, Yuchen Zhu, Ishaan Singh Chandok, Lei Ding, Jingxuan Fan, Andrew Glover, Jiaming Hu, Yiran Hu, Wenbo Huang, Zixin Jiang, Haoran Jin, Lukas Kim, Ming Liu, Yang Liu, Alireza Rafiei, Xuhuan Shen, Kunyang Sun, Sophia Sun, Ting Sun, Eric Wang, Yixin Wang, Hanwen Xing, Sihan Xu, Yuzheng Xu, Zhongxing Xu, Zhiling Yan, Boqin Yuan, Ruiqi Zhang, Yifan Zhang, Zibo Zhao, Liana, Santanu Bosu Antu, Haoyue Bai, Carlo Bosio, Joseph Cavanagh, Patricia Cavazos-Rehg, Tianxing Chen, Xuewen Chen, Yipu Chen, Zhu Chenyu, Chen Dai, Stefano De Castro, Yunfu Deng, Kaustubh Dhole, Jiayuan Ding, Chenchen Du, Zhehang Du, Hao Fan, Run-ze Fan, Hengyu Fu, Shi Gu, Yifan Gu, Charlie Guo, Baihe Huang, Baixiang Huang, Rimika Jaiswal, Zhihan Jiang, Ran Jin, Erin Kasson, Xin Lan, Joseph Lee, Deren Lei, Chenyu Li, Daofeng Li, Haitao Li, Hongwei Li, Jingyan Li, Xiao Li, Yi Li, Yinsheng Li, Yuangang Li, Zhixu Li, Wenyu Liang, Longtai Liao, Kevin Qinghong Lin, AndyZeyi Liu, Che Liu, Jiaming Liu, Kaiyuan Liu, Xuan Liu, Pan Lu, Wenbo Lv, Yicheng Lv, Qiuyang Mang, Kyle Montgomery, Yuzhou Nie, Ruoxi Ning, Jorin Overwiening, Xu Pan, Layna Paraboschi, Core Francisco Park, Justin Purnomo, Swati Rajwal, Scott Rankin, Bixuan Ren, Yiren Rong, HaoYang Shang, Ventus Shaw, Fiona Shen, Jiawei Shen, Minqi Shi, Qiu Shi, Huaxiu Yao, Tianneng Shi, Jonah So, Vladislav Susoy, Hannah Szlyk, Haocheng Wang, Jialu Wang, Wei Wang, Xinyu Wang, Zehao Wang, Dowling Wong, Angela Wu, Dehao Wu, Fangyu Wu, Mengyuan “Millie” Wu, Yu Wu, Yuchen Wu, Yuhao Wu, Qingpo Wuwu, Weihang Xiao, Yongyi Xiong, Fan Xu, Ruiling Xu, Mingxuan Yan, Benjamin Yang, Jirong Yang, Sen Yang, Xiaoli Yang, Yushi Yang, Haoran Ye, Xiaohu Yu, Zhengming Yu, Chenlong Zhang, Chi Zhang, Hanning Zhang, Hanwen Zhang, Junge Zhang, Kunpeng Zhang, Song Zhang, Wenjin Zhang, Wenshuo Zhang, Ying Zhang, Yizhi Zhang, Brian Zhao, Qijian Zhao, Yimin Zhao, Yuhaohua Zheng, Liwei Zhou, Tianyue Zhou, Sichen Zhu, Siqi Zhu, Yan Zhu, Yishu Zhu, Jierui Zuo, Chonghao Cai, Helena Casademunt, Wenjia Chen, Benjamin Cheng, Nawen Deng, Rao Fu, Tianfu Fu, Yifan Han, Ren He, Zhenyu He, Qiao Jin, Lang Lang, Yuetai Li, Sylvia Liu, Lu Lu, Qing Lu, Subhabrata Mukherjee, Yunqi Ouyang, Yin Ren, Dawei Shi, Haoran Wu, Zhiyue Wu, Hannah Yao, Zhuoran Yi, Jenny Yu, Rhea Zhan, Hang Zhou, Blake Zhu, Junfan Zhu, Alan Yuille, Yang Liu, Russell Alan Poldrack, Jiachen Li, Zhenglu Li, Molei Tao, Jing Huang, Wenqi Shi, Costas Spanos, Lichao Sun, Chenguang Wang, Orson Xu, Zhen Dong, Hector Gomez, Aylin Caliskan, Ali Emami, Haimin Hu, Zhi Li, Lihui Liu, Murphy Niu, Yi Shao, Jianxin Sun, Mikko Tolonen, Ting Wang, Sanjiv Das, Yanjun Gao, Wenbo Guo, Erika J Schneider, Zhiyong Lu, Mark Mueller, Radha Poovendran, Somayeh Sojoudi
Leading institution: University of California, Berkeley. Corresponding to {sunyiyou,dawnsong}@berkeley.edu.
Full affiliations in Appendix A.

Figure 1: Agents’ Last Exam spans a broad taxonomy of professional tasks and realistic workflows.

Figure 2: Distribution of 1,490 task instances across the ALE taxonomy. Each row is one of the 55 subdomains, grouped under the 13 top-level domains (parenthetical numbers give domain totals). Stacked bars decompose each subdomain into fully-implemented instances (domain color) and expert submissions awaiting Quality Control (QC) Process (orange). All 55 subdomains receive non-zero coverage. Current runnable task instances target either Linux or Windows virtual machines.
1 Introduction
Over the past few years, AI systems have cleared one celebrated benchmark after another: world-champion games [38], olympiad mathematics [14], and competitive programming [12]. Yet by the metric that ultimately matters, economic output, the broader impact has remained surprisingly muted; benchmark victories have accumulated faster than measurable transformation in core industries. This gap, which we view as a utility problem for AI, suggests that the field now needs evaluations that measure not only abstract competence, but also the ability to carry out long-horizon, economically valuable work in real professional environments.
This gap matters because AI progress is remarkably shaped by the benchmarks the field chooses to optimize. Benchmarks do not merely record capability; they focus research attention, define engineering targets, and often determine which domains become tractable for rapid improvement. The recent history of AI makes this pattern clear: once a domain is captured by a verifiable and widely used evaluation, progress in that domain tends to accelerate, and deployment often follows, like ImageNet [10] played this role in computer vision. For economically central sectors such as finance, law, electrical engineering, and manufacturing, however, comparable evaluations remain underdeveloped. If such benchmarks can be built and eventually saturated, that outcome would signify more than success on a test: it would indicate that AI systems have become capable of performing the underlying professional workflows at a level sufficient for real industrial adoption.
Building such evaluations is difficult for structural reasons. First, long-horizon authentic workflows are expensive to collect because they must be sourced from real software and organizational contexts. Prior work often adopts task units that are easier to collect, whether shorter computer-use tasks [46], synthetic environment construction [1], or purely question-answering setups [48]. Second, broad industry coverage with authentic, economically valuable workflows is also hard. It requires sustained access to experts across domains and deep insight into the industrial landscape. Existing benchmarks often evaluate on a limited set of domains [3]. Third, verification is intrinsically hard for real workflows because the output space is heterogeneous. A correct deliverable may be a file, spreadsheet, media artifact, report, design, or model. As a result, benchmarks that measure economically valuable work often rely on human judgment, as in GDPval [33] and the Remote Labor Index [19]. These constraints help explain why existing benchmarks often trade away one of realism, breadth, or verifiability. They jointly motivate Agents’ Last Exam (ALE).
Why “Last Exam”? The name carries a dual aspiration. Last as competence threshold: an agent that passes these industry exams demonstrates readiness to carry out sustained, economically valuable work in that profession, not merely to answer questions about it. Last as difficulty frontier: by grounding evaluation in authentic long-horizon workflows that require professional judgment, ALE sits at the boundary of what current systems can reliably accomplish.
Figure 3: Benchmark positioning map. Prior benchmarks are placed by mapping their published domains onto the ALE domain taxonomy.
ALE is a benchmark of 1K+ task instances spanning 55 subfields and 13 industry clusters, developed in collaboration with 250+ domain experts. To ensure broad and representative industry coverage, expert advisory committees map each domain’s workflow landscape and identify economically meaningful workflow families, anchored in the O*NET / SOC 2018 occupational taxonomy [34, 41]. Its task workflows are sourced from real professional practice: rather than inventing synthetic scenarios, experts contribute projects they have already completed, which then undergo multi-round quality control, including first-pass review, engineer dry-runs, and final peer review by expert committees, before admission. Most tasks demand computer use that interleaves GUI interaction (desktop applications, browsers, domain-specific software) with CLI operations (shell scripting, code execution, file manipulation), requiring the union of capabilities that existing benchmarks test in isolation. To make heterogeneous real-world outputs verifiable without human judges, ALE standardizes evaluation around structured deliverable-based or milestone-based checks against expert-provided references and rubrics.
ALE’s target evaluation subject is the Generalist Computer-Use Agent (GCUA), such as Claude Code [4] or Codex [29], that combines visual perception, code execution, tool use, and long-horizon planning within a single action loop. ALE’s task surface is, by construction, a superset of GUI-only benchmarks like OSWorld [46] and CLI-only benchmarks like Terminal-Bench [20]. For coverage comparisons, we use the 55 ALE subdomains as a common coordinate system and map each prior benchmark’s published subjects, applications, repositories, or occupations onto this taxonomy (Figure 3). Current results confirm that ALE is far from saturated: the strongest configuration (Codex with GPT-5.5), which already achieves 82% on Terminal-Bench, scores below 50% even on ALE’s easiest tier and under 10% on the hardest; most mainstream agents, including Claude Code, record near-zero pass rates at that difficulty level.
More broadly, ALE is intended not merely as another leaderboard, but as an instrument for closing the gap between benchmark success and GDP-relevant impact: if frontier AI agents can pass this last exam, then progress on the benchmark may begin to register as real economic transformation.
2 Benchmark Design and Dataset Construction
2.1 Benchmark Design Principles: What Tasks are We Looking for?
The benchmark is defined by three high-level requirements. They determine which workflows are admitted into the dataset and which are rejected in the public submission portal:
• Representativeness. The workflow should match real professional practice and use the software that domain experts would actually use. For example, architectural experts would typically use SolidWorks or Rhino rather than AutoCAD to convert a 2D blueprint into a 3D model.
• Complexity. A task should be an end-to-end deliverable that would take an expert substantial time, rather than only a few UI operations. The key distinction is between a workflow and an action.
Undesired example. “Apply a color filter in DaVinci” is too narrow because it’s a single local edit.
Better example. “Move a running cheetah into another race video” is suitable because it requires tracking, rotoscoping, compositing, and color matching within one coupled workflow.
• Verifiability. The output should admit deterministic checking or an unambiguous rubric tied to observable artifacts. The strongest case is a deterministic deliverable that can be compared directly against a reference output. When exact matching is impossible, the judgment should still reduce to a measurable artifact.
Undesired example. “Design an RPG game with monsters” provides no objectively checkable target.
Better example. “Reproduce the game mota.exe using RPGMaker XP” is verifiable because the resulting map geometry, character attributes, and event states can be automatically compared against a reference version under identical trajectories of user operations.
2.2 Benchmark Scope and Taxonomy: Which Domains Do We Cover?
Rather than selecting industries ad hoc or by economic ranking, we ground the ALE taxonomy in SOC 2018 [41] and O*NET [34]: we cluster occupations with similar software-mediated workflows into ALE industries, exclude sectors whose core work is not meaningfully digital, and group the result into 13 domains spanning 55 subdomains (Figure 1; full derivation in Appendix B.1). To enable fair cross-benchmark comparison, we map each prior benchmark’s published categories (subjects, applications, repositories, or occupations) onto the same 55-subdomain taxonomy via an LLM-assisted classifier. The result exposes a coverage gap that no existing benchmark closes: even the union of 16 major prior benchmarks leaves 13 of 55 subdomains entirely uncovered (Table 2).
2.3 Task Construction Pipeline: How are the Tasks Created?

Figure 4: Task construction pipeline. Tasks proceed from expert sourcing through submission, first-pass review, engineering implementation, and final quality control.
Figure 5: Provenance and review yield. The 1,490 task instances split into 960 external submissions (top, by first-pass review verdict) and 530 commissioned tasks (bottom). Each bar is segmented by release state: 150 public, 1,017 private, and 323 unverified pending QC.
Tasks in ALE cannot be crowdsourced from lay workers; they must arise from the actual routines of domain professionals and undergo rigorous screening to guarantee authenticity, complexity, and technical executability. We therefore employ a staged construction protocol (Figure 4) with five gates. Expert sourcing recruits domain specialists through an advisory committee of industry practitioners, ensuring coverage across the taxonomy. Task submission routes proposals through a dedicated web portal (https://agents-last-exam.org/submit/new/form), where experts upload past projects that took them days or weeks of professional work and AI-assisted tools help refine each proposal until five core components are fully specified: a natural-language description, input files, target software, expected deliverable, and evaluation specification. First-pass review screens submissions with conference-style decisions (major / minor revision, borderline accept, accept, strong accept); revisions loop back to the expert. Task implementation converts accepted specifications into runnable assets, provisioned software containers, and codified evaluation logic, with engineer dry-runs and automatic routing back to the expert when gaps are found. Final QC is a peer review by the expert committee that verifies reference-output correctness, calibration of evaluation bounds (neither impossibly narrow nor spuriously permissive), and sufficiency of context before the task is admitted. More details are deferred to Appendix B.2.
Public/private release strategy. Benchmark contamination, whether through pre-training data overlap or task-specific optimization, is a central threat to the long-term validity of any public evaluation. ALE addresses this by releasing only 150 of the 1,490 task instances (
∼
\sim
10%) publicly, with the remainder held in a private pool (Figure 5). ALE is further designed for rolling evaluation: private task instances will periodically rotate into the public set while retired public tasks are replaced, maintaining an uncontaminated evaluation surface over successive model generations. Appendix D.1 verifies empirically that the public subset is representative of the full pool.
3 Evaluation Pipeline
The previous section describes how expert submissions are collected and converted into verified benchmark instances. This section specifies what happens once a task exists: how it is executed, how the agent interacts with the environment, and how the outcome is scored. The pipeline is organized around an uncoupling of three components (the task specification, the agent, and the environment) so that they can all be easily interchanged.
Terminology. Throughout the paper we use task workflow for an end-to-end professional procedure and task instance for one runnable case of a task workflow (one concrete (input, output) pair, sharing the same evaluate() but differing in input and output data). The rare appearance single “task” refers to the runnable instance level.
3.1 Pipeline Architecture
Figure 6: Evaluation pipeline architecture. Each benchmark instance is defined by a Task Specification (main.py) that orchestrates a three-phase lifecycle (load(), start(), evaluate()) over a remote virtual-machine environment. The agent (harness + model) receives only the task description and metadata, interacts with the environment through an action loop, and produces output artifacts that the specification scores against references or rubrics.
Figure 6 illustrates the end-to-end evaluation pipeline. A benchmark instance is realized through three decoupled components that interact via well-defined interfaces. The task specification is an executable main.py encoding the five elements supplied during construction (description, input assets, target software, reference assets, evaluation criteria) and exposing three lifecycle functions: load() declares the task and compute requirements, start() provisions the VM into a deterministic starting state, and evaluate() scores the agent’s output in
[
]
[0,1]
. The agent (a harness orchestrating a foundation model) receives only the task description and metadata, then runs an action loop over screenshots, shell output, mouse and keyboard, file edits, and API calls until it terminates. The environment is a remote virtual machine with a canonical four-directory layout: input/ (read-only assets), software/ (pre-installed applications), output/ (the agent’s sole writable target), and reference/ (ground-truth artifacts hidden from the agent and used only for scoring). This decoupling lets any agent that conforms to the action interface be evaluated on any task, and a single specification be deployed across cloud VMs or local containers without modification. Per-component interfaces and the directory contract are detailed in Appendix C.1, with the lifecycle protocol in Appendix C.2.
3.2 Agent Architecture: From CLI/GUI-agents to Generalist CUA
The tasks in ALE require agents that can read GUI screens, type in dialog boxes, execute shell commands, write and debug code, invoke APIs, and manage long-running sessions, often within a single task workflow. No single existing agent family covers this surface natively, so the benchmark targets a broader agent class that we make explicit here, together with how the prevailing harness architecture is extended to reach it.

Figure 7: Agent capability taxonomy. Five functional layers define an agent’s operational surface. Generalist CUA-agents (GCUA) possess full capability across all layers; CLI-agents lack visual perception (Eyes); GUI-agents have limited orchestration, tool use, and runtime access (Body, Hands, Feet).
Figure 8: Typical GCUA harness architecture. The main agent loop (left) cycles through context building, LLM inference, action decision, tool execution, and overflow management. The system prompt builder, tool system (including GUI harness via MCP), sub-agents, and context compaction manager are shared across mainstream harness implementations.
We decompose an agent’s operational capabilities into five functional layers (Figure 8): Brain (LLM reasoning and planning), Eyes (GUI perception via screenshots), Body (orchestration and control flow), Hands (structured tool invocation), and Feet (the runtime substrate on which actions take effect). This decomposition exposes a clean split among existing families. Traditional CLI-agents such as SWE-agent [47] and ForgeCode [40] have full Brain, Body, Hands, and Feet but lack Eyes by construction; framework-style agents such as OpenClaw are not strictly CLI-only, yet they ship without a native GUI module. GUI-agents built on vision-language action models cover Brain and Eyes but expose only shallow Body, narrow Hands (mostly mouse and keyboard), and restricted Feet, leaving them unable to write code, manage files, or sustain long workflows. ALE’s task workflows demand the union of both surfaces, so the agent class the benchmark evaluates is the Generalist CUA-agent (GCUA): an agent with full capability across all five layers. We adopt the “Generalist” qualifier deliberately, because the industry often equates CUA-agents with GUI-agents; this conflation is incomplete.
The harness layer that mediates model and environment has converged toward a structure rich enough to support GCUA. Early agents revolved around a thin reasoning loop in the style of ReAct [49] (interleaved Think and Action steps); contemporary harnesses such as Claude Code [4], Codex [29], and OpenClaw share a richer macro-architecture that we treat as representative of the modern agent-harness layer (Figure 8): a main agent loop, a modular system prompt builder, a unified tool system, sub-agent dispatch, and a context compaction manager for long-horizon runs. Because these harnesses are CLI-native, lifting them to GCUA reduces to adding GUI capability. We use two modes: GUI-as-Tool exposes GUI operations as ordinary tools in the main loop, while GUI-as-SubAgent delegates GUI interaction to a specialized vision-language sub-agent. We currently reserve GUI-as-SubAgent for models without native vision input, such as DeepSeek V4 [9]. Our primary benchmark evaluation uses GUI-as-Tool to measure integrated visual reasoning and action over the full task. Component-level harness internals are deferred to Appendix C.4.
3.3 Evaluation Modes
The deliverables that evaluate() must score are highly heterogeneous (CAM toolpaths, financial workbooks, 3D meshes, game world states, rendered screenshots, structured filings, free-text reports). Rather than impose a single scoring metric, ALE composes every task’s evaluation along two orthogonal axes. (i) Comparison form: task authors pick from a small palette of artifact modes: exact / hashed values, structured numeric or tabular fields with manifest-driven tolerances, geometric surface or point-cloud distances, visual appearance (vision-LLM judge), behavioral world state under a fixed input trajectory, and free-text rubric scoring. (ii) Composition: the per-artifact signals are combined either by a gate-and-score pattern or by averaging a binary checklist or per-file scores. Gate-and-score is the most common pattern: a binary precondition (e.g., “no toolpath collision,” “file parses without error”) must pass before a continuous quality metric (surface deviation, dimensional accuracy, etc.) is evaluated; failure on the gate forces the task score to
regardless of partial progress on other criteria. The full mode taxonomy with per-task-workflow assignments, helper APIs, and worked examples are given in Appendix C.3.
ALE deliberately avoids LLM-as-judge wherever a deterministic alternative exists; a task workflow whose only proposed scoring path is “ask a model whether the result looks correct” is rejected at QC and re-engineered to expose a checkable artifact. The minority of task workflows that genuinely require an LLM judge (video clip, game screenshot, rendered scene, etc) are scored not by general-purpose holistic prompts but by narrow, evidence-anchored yes/no probes whose answers code aggregates into the score. Each task workflow exposes a list of task instances (e.g., the 18 workpiece instances in manufacturing/gcode) that share a single evaluate() but differ in input and reference.
Table 1: Main results on ALE. Each difficulty level reports the full-pass rate (Pass, %), the mean score (Score, %), total API cost ( ), total wall-clock time ( ), and total token use (Tok.). The final Overall Pass Rate column reports the full-pass rate over all evaluated tasks in the three difficulty levels. “–” cost data not available. Superscript
±
\pm
values denote score standard deviations estimated from three independent runs of the same task instance; due to compute budget constraints, only a subset of configurations include repeated runs. †Model uses an additional visual sub-agent for visual perception. The lower panel reports ALE-CLI, the Linux-only subset, comparing CLI agents alongside GCUA references (∗).

Near-Term (59 tasks)
Full-Spectrum (55 tasks)
Last-Exam (35 tasks)
Overall

Pass (%)
Score

Tok.
Pass (%)
Score

Tok.
Pass (%)
Score

Tok.
Pass Rate
Mainstream Agent Harnesses (paired LLM + GUI-as-Tool)
Codex [29] (GPT-5.5 [31])
$200
30h
208M
$163
23h
156M
$197
29h
217M
ALE-Claw (GPT-5.5 [31])
$127
17h
148M
$68
14h
53M
$112
19h
130M
Cursor [8] (GPT-5.5 [31])
68.1±1
$61
37h
49M
$52
26h
39M
$64
21h
69M
Cursor [8] (Opus 4.7 [6])
$113
34h
95M
$184
18h
202M
$155
22h
149M
Droid [11] (GPT-5.5 [31])
$92
27h
86M
$69
21h
59M
$83
42h
102M
ALE-Claw (Opus 4.7 [6])
$260
21h
294M
$251
20h
293M
$630
49h
763M
Claude Code [4] (Sonnet 4.6 [7])
59.7±1
$104
72h
248M
27.1±1
$110
38h
240M
$164
72h
334M
Claude Code [4] (Opus 4.7 [6])
$108
17h
114M
$169
15h
198M
$133
19h
142M
Droid [11] (Opus 4.7 [6])
66.7±1
$143
18h
144M
$39
5h
39M
$135
15h
177M
ALE-Claw (GPT-5.4 [30])
$55
19h
148M
$159
21h
496M
$131
27h
428M
Codex [29] (GPT-5.4 [30])
$37
19h
54M
$43
15h
70M
$58
16h
91M
Grok CLI [45] (Grok 4.3 [45])
34.5±1
$105
24h
86M
$91
21h
73M
$91
20h
77M
LLM Model Comparison (fixed OpenClaw [32] + GUI-as-Tool)
GPT-5.5 [31]
$185
38h
189M
$116
28h
117M
$150
29h
170M
GPT-5.4 [30]
62.2±1
$61
50h
86M
34.8±1
$131
64h
285M
$92
50h
184M
Claude Opus 4.7 [6]
$173
46h
172M
$164
27h
144M
$513
72h
522M
Gemini 3.1 Pro [13]
54.9±1
$178
51h
555M
$573
69h
2053M
$336
56h
1025M
Claude Opus 4.6 [5]
55.1±1
$191
49h
187M
30.0±1
$118
59h
95M
$191
64h
164M
DeepSeek V4 Pro† [9]
48.1±3
$117
93h
294M
24.3±2
$73
61h
201M
$134
83h
418M
GLM 5.1† [50]
48.9±2
$91
108h
259M
23.0±1
$243
110h
590M
6.5±1
$172
106h
562M
Claude Sonnet 4.6 [7]
$107
25h
134M
$70
19h
106M
$56
21h
93M
Kimi K2.6 [24]
39.0±2
$38
100h
175M
18.6±1
$39
111h
133M
1.5±1
$44
85h
156M
Qwen3.6 Plus [2]
40.7±2
$76
97h
369M
23.8±1
$99
82h
420M
1.5±1
$110
81h
444M
MIMO v2.5 [22]
39.0±2
$11
70h
157M
21.1±1
$23
61h
326M
4.2±1
$15
65h
257M
MiniMax M2.7† [23]
26.9±1
$8
76h
113M
8.6±1
$10
64h
148M
$10
54h
115M
Grok 4.3 [45]
27.8±1
$31
60h
121M
12.9±2
$29
51h
98M
2.0±1
$29
67h
100M
Agent Harness Comparison (fixed GPT-5.5 [31] + GUI-as-Tool)
Codex [29]
$200
30h
208M
$163
23h
156M
$197
29h
217M
ALE-Claw
$127
17h
148M
$68
14h
53M
$112
19h
130M
OpenClaw [32]
$185
38h
189M
$116
28h
117M
$150
29h
170M
Cursor [8]
68.1±1
$61
37h
49M
$52
26h
39M
$64
21h
69M
Droid [11]
$92
27h
86M
$69
21h
59M
$83
42h
102M
Agent Harness Comparison (fixed Claude Opus 4.7 [6] + GUI-as-Tool)
Cursor [8]
$113
34h
95M
$184
18h
202M
$155
22h
149M
ALE-Claw
$260
21h
294M
$251
20h
293M
$630
49h
763M
Claude Code [4]
$108
17h
114M
$169
15h
198M
$133
19h
142M

ALE-CLI (Linux-only subset, 106 tasks).

Near-Term (42 tasks)
Full-Spectrum (42 tasks)
Last-Exam (22 tasks)
Overall

Pass (%)
Score

Tok.
Pass (%)
Score

Tok.
Pass (%)
Score

Tok.
Pass Rate
ALE-CLI: CLI Agents + GUI-as-Tool
Codex [29] (GPT-5.5 [31])∗
$132
13h
148M
$107
12h
99M
$106
12h
131M
Claude Code [4] (Sonnet 4.6 [7])∗
60.6±2
$36
19h
77M
28.3±1
$54
26h
112M
$55
36h
110M
ForgeCode [40] (Sonnet 4.6 [7])
52.2±3
$36
34h
144M
17.6±2
$39
32h
112M
5.6±2
$24
52h
88M
Hermes [28] (Sonnet 4.6 [7])
56.2±3
$195
28h
197M
22.5±1
$132
23h
121M
5.7±2
$114
24h
192M
Terminus [20] (Sonnet 4.6 [7])
54.7±2
$71
36h
197M
$55
32h
513M
3.0±2
$134
55h
608M
OpenHands [44] (Sonnet 4.6 [7])
35.7±5
$74
29h
194M
13.6±3
$21
26h
191M
2.3±2
$74
50h
275M
4 Experiment
ALE’s task instances are drawn from authentic professional workflows that experts carry out on real computer environments, routinely interleaving shell commands, GUI applications, file manipulation, and web research within a single task. As argued in Section 3.2, this operational surface requires Generalist CUA-agents (GCUA) with full capability across all five functional layers (Brain, Eyes, Body, Hands, Feet). We therefore evaluate all agent systems in GCUA configuration.
4.1 Main Results
To bring every agent into GCUA configuration, each system is extended with GUI-as-Tool mode: a unified CUA MCP bridge exposes 14 desktop-action tools (Table 5) as standard entries in the agent’s tool system, so that a single foundation model reasons over both shell output and visual feedback within one action loop. Table 1 reports mean scores, pass rates, costs, and wall-clock times for agent systems and foundation models. Specifically, mean score is the mean fine-grained task score, full pass rate is the share of tasks receiving full credit. Each run is capped at five hours; the overall timeout rate is 4.3%, ranging from
∼
{\sim}
1% for lightweight harnesses to 7% for OpenClaw (see Appendix D.2). Rows are grouped into five blocks: (a) mainstream harness–backbone configurations; (b) model sweeps with the harness fixed to OpenClaw+GUI-as-Tool; (c) harness sweeps with the backbone fixed to GPT-5.5; (d) harness sweeps with the backbone fixed to Claude Opus 4.7; and (e) ALE-CLI, the 103 Linux-only task instances that can be attempted by CLI-only agents (ForgeCode, Hermes, Terminus) without GUI desktop access, reported in the lower panel of Table 1 with Codex and Claude Code as GCUA references.
ALE-CLI: a harder CLI-focused sub-benchmark. ALE-CLI is a natural comparison point to Terminal-Bench [20], which contains
∼
{\sim}
100 terminal-centric tasks at a similar scale. However, ALE-CLI tasks are substantially harder and require longer agent sessions: Codex [29] with GPT-5.5 [31], the strongest configuration that achieves 82% on Terminal-Bench, reaches only a 25.2% overall pass rate on ALE-CLI (41.5% on Near-Term, 20.0% on Full-Spectrum, 4.5% on Last-Exam).
Three difficulty tiers. A single run of a frontier agent on one ALE task costs $3–10 on average and takes tens of minutes to hours. Evaluating the full 150-task public set is therefore expensive, so ALE organizes tasks into three difficulty tiers that let the community choose a subset matching its evaluation budget and goal. Near-Term (59 tasks) contains workflows that current frontier agents can partially complete, with top pass rates reaching
∼
\sim
30%; these tasks are the most cost-effective target for short-term leaderboard competition and rapid iteration. Full-Spectrum (55 tasks) covers, by design, each of ALE’s 55 subdomains with at least one task instance, ensuring broad domain coverage for comprehensive evaluation. Last-Exam (36 tasks) comprises the hardest workflows, on which most agents achieve a 0% pass rate; these tasks anchor the benchmark’s long-term headroom and are best reserved for milestone evaluations rather than routine testing.
ALE-Claw: a Self-implemented GCUA reference. We implement ALE-Claw to test whether the basic GCUA components in Section 3.2, namely a single action loop, modular tools, GUI-as-Tool, and context compaction, suffice for achieving a comparable performance to frontier harnesses. ALE-Claw is a simplified implementation derived from OpenClaw [32] and scoped to isolated benchmark runs. It omits product features such as long-term memory management and user preference customization, which are useful for interactive agents such as Claude Code [4] but not required for single-task evaluation. Holding the foundation model fixed, ALE-Claw has comparable performance to default OpenClaw on ALE. Appendix C.4 documents the implementation differences.

(a)

(b)

(c)

(d)

Bash   File   GUI   Planning   Web   Other
Figure 9: Experiment analysis overview. (a) Domain-level mean scores for Opus 4.7 and GPT-5.5, each averaged over harnesses with completed runs on the selected public task set; the sparse transportation domain is omitted. (b) Tool-call mix for the best available table-backed configuration per harness. (c) Tool-call mix for backbone models under a fixed OpenClaw harness. (d) Failure root-cause taxonomy for failed Claude Code + Opus 4.7 public-task runs.
4.2 Analysis
Domain-level performance. Figure 9(a) shows mean scores by domain for Opus 4.7 and GPT-5.5, each averaged over harnesses. The two frontier models exhibit similar domain profiles: computational mathematics and agriculture/environment score highest (
∼
{\sim}
60%), while visual media and education remain below 30%. This shared ranking likely reflects both an imbalance in intrinsic model capability across domains and uneven exposure to tool-use tasks during training, where code-adjacent domains receive far more coverage than specialized professional workflows.
Tool usage. The tool traces, normalized using the taxonomy in Appendix C.4.1, reveal that both harness and model shape the tool-call mix (Figure 9(b,c)). GUI usage remains below task demand: 34% of public task instances designate graphical software as the primary tool, yet the GUI share stays small across most configurations, as agents execute GUI tasks through Bash/CLI substitutes.
Failure taxonomy. We classified the failed tasks of Claude Code + Opus 4.7 into a two-level taxonomy (Figure 9(d); details in Appendix D.3). Understanding and Approach failures together account for roughly three quarters of cases, indicating that the dominant bottleneck is domain knowledge rather than execution capability. Lacking specialized knowledge, agents default to ad-hoc scripts instead of the intended domain software, reinforcing the GUI-underutilization pattern above.
Additional analysis. Appendix D.4 further decomposes the performance variation into model and harness effects, finding that the choice of foundation model accounts for roughly 3
×
\times
the spread of the choice of agent harness among well-engineered systems. Appendix D.5 examines the cost, time, and token efficiency of each configuration (Figure 13), showing that higher resource consumption does not reliably translate to better performance. Appendix D.6 provides per-task instance score heatmaps (Figures 14–16) that visualize every task–agent combination across the three tiers.
5 Related Work
Table 2: Positioning of ALE against representative benchmarks. Industry counts use the mapping in Appendix B.1; “–” indicates that the benchmark does not declare a domain taxonomy and is not directly comparable.
Benchmark
Task form
Size
Breadth
Domain grounding
Task source
Horizon
Verification
Knowledge & exam-style QA
MMLU [16]
Knowledge QA
∼
\sim
16K
26 / 55
Academic subjects
Mined (exams)
Seconds
Auto (exact match)
GPQA [37]
Knowledge QA
∼
\sim
8 / 55
Hard sciences
Domain experts
Minutes
Auto (exact match)
HLE [35]
Knowledge QA
∼
\sim
2.5K
20 / 55
Academic subjects
Domain experts
Minutes
Auto (exact / LLM-judge)
Agentic & computer-use benchmarks
GAIA [21]
Tool-use QA
∼
\sim
General assistant
Curators
Minutes
Auto (exact match)
SWE-bench [17]
Code patch
∼
\sim
2K
5 / 55
OSS Python repos
Mined (GitHub)
Minutes–Hours
Auto (unit tests)
OSWorld [46]
GUI Operation
∼
\sim
5 / 55
Desktop apps
Curators
Minutes
Auto (state checks)
WebArena [51]
GUI Operation
∼
\sim
4 / 55
Web apps (6 sites)
Curators
Minutes
Auto (state checks)
Terminal-Bench 2 [20]
CLI Operation
∼
\sim
6 / 55
Terminal workflows
Curators
Minutes–Hours
Auto (state checks)
PinchBench [18]
Assistant tasks
∼
\sim
3 / 55
Productivity + coding
Curators
Minutes
Auto (tests / LLM-judge)
Economically grounded / project-style benchmarks
GDPval [33]
Project deliverable
∼
\sim
16 / 55
Top GDP occupations
Industry experts
Hours–Days
Human (expert)
RLI [19]
Project deliverable
∼
\sim
14 / 55
Upwork’s categories
Mined (Upwork)
Hours–Days
Human (expert)
ALE (ours)
Project deliverable
∼
\sim
1.5K
55 / 55
SOC 2018 + O*NET
Industry experts
Hours–Weeks
Auto (deterministic scripts)
Table 2 positions ALE against prominent benchmarks; the “Breadth” column reports industry coverage by mapping each benchmark’s published categories onto our 55-industry taxonomy. Knowledge and exam-style benchmarks such as MMLU [16], GPQA [37], and HLE [35] are topically broad but test what a model knows, not what it can do. Agentic benchmarks including SWE-bench [17], OSWorld [46], WebArena [51], and GAIA [21] add multi-step interaction and tool use but cover only a handful of software-centric domains and typically rely on curator-authored tasks rather than real professional workflows. The closest contemporaries, GDPval [33] and RLI [19], target economically grounded, project-scale evaluation but still leave large portions of the labor market untested (16 and 14 of 55 industries, respectively) and depend on expensive human grading. ALE closes these gaps: it is the first benchmark to cover all 55 SOC/O*NET industries, draws every task from a real project completed by one of 300+ practitioners, and replaces human evaluation with deterministic, rubric-based automated verification.
6 Conclusion
We introduced ALE, a benchmark of 960 expert-authored task workflows (1,490 task instances) across 55 digital industries, sourced from work experts have already shipped, anchored in the SOC/O*NET taxonomy, and scored through deterministic checks and structured rubrics rather than open-ended LLM judging. Frontier agents clear only a small fraction today; we release ALE as an instrument for closing the gap between benchmark success and GDP-relevant impact, where saturation would signal that agents can sustain the long-horizon, tool-intensive work professional practice actually requires.
Acknowledgments and Disclosure of Funding
We gratefully acknowledge the Tianqiao & Chrissy Chen Institute (TCCI), Snorkel AI, and Unipat AI for their financial and credit support.