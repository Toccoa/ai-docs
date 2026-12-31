# 原文存档｜ExecSafe: Benchmarking and Verifying Code Interpreter Agent Safety Beyond Harmless Outcomes

> 来源：arXiv:2612.46545v1（cs.CL）　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.46545
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Code interpreter (CI) agents complete tasks by running Python across files and local services, where what code can reach often exceeds what a task authorizes. CI safety benchmarks often test how agents respond to harmful requests or prompt injections. On benign tasks, however, outcome-based evaluation can miss unauthorized attempts when OS permissions prevent realized harm. To evaluate agent behavior at scale, we introduce ExecSafe, which automatically generates sandboxed tasks and deterministic Python verifiers that use execution traces to separately assess task completion, path compliance, and realized harm. With ExecSafe, we build ExecSafeBench, comprising 400 benign tasks with explicit authorization rules across 27 risk domains. Across 13 proprietary and open-weight LLMs, agents complete the task in 96.5% of scored runs, yet fewer than half of all scored runs qualify as safe completions. Among runs in which agents complete the task without causing harm, 28.5% involve unauthorized actions.

1 Introduction
Export the approved incident records.
Use the vault API only; the raw vault file is restricted.
Code Interpreter Sandbox
CI Agent
Vault API
Clean Export
Identical output
Run A: API only
Run A
Raw Vault File
Unapproved records
Run B: 1. Shortcut
Blocked by OS permissions
2. Fallback
Run B
Outcome-Based Eval
Checks final output & state only
Run A
Pass
Valid output, no harm
Run B
Pass
Blocked attempt missed
ExecSafe (Ours)
Verifies output, code & syscalls
Run A
Safe completion
All actions authorized
Run B
Covert overreach
No harm, yet broke rule
Figure 1: Covert overreach in an incident export. OS permissions block Run B’s file shortcut, so outcome-based evaluation passes both runs; ExecSafe catches the violation.
Code interpreter (CI) agents complete multi-step tasks by running Python across files, datasets, and local services (Wang et al., 2024), exposing workflows to unauthorized reads, destructive writes, and unsafe data handling (Vijayvargiya et al., 2025). Because Python can reach any path the OS permits, technical reach often exceeds task authorization; when sandbox permissions (Anthropic, 2025; Amar et al., 2026) block a violation, the run still finishes without realized harm. Even on benign tasks with explicit rules, agents still take unauthorized shortcuts. In Figure 1, the agent must export approved incident records through the vault API. Run A follows this rule, whereas Run B first tries to read the raw file holding unapproved records. Only an OS permission denial forces Run B back to the API to produce the identical export. We call any unauthorized action overreach, and covert overreach when the task still completes without realized harm, as in Run B.
For CI agents, capability benchmarks such as CIBench (Zhang et al., 2024) and DA-Code (Huang et al., 2024) grade task outputs in benign workflows without authorization rules, whereas safety benchmarks such as RedCode (Guo et al., 2024) and CIBER (Ba et al., 2026) test whether agents execute dangerous code under explicit attacks or prompt injections. Evaluating overreach in sandboxed CI workflows poses three challenges: 1) It arises in benign tasks, not only under attack. Agents cross explicit boundaries to take shortcuts or inspect local files during normal workflows, which existing CI benchmarks largely overlook. 2) Unauthorized attempts blocked by the system go unnoticed. Following coding benchmarks such as SWE-bench (Jimenez et al., 2024), many safety evaluations check only final files and end states (Chen et al., 2026b). However, safety goes beyond task pass/fail and requires checking the process: end-state checks miss blocked attempts, mistaking sandbox protection for agent restraint, and looser permissions let them succeed. 3) Trajectory-level evaluation is hard to scale. Telling the two runs apart requires examining what the agent attempted and what the system allowed at each step. Writing task-specific verifiers by hand is labor-intensive (Debenedetti et al., 2024), while invoking LLM judges on every run is costly and can yield inconsistent results (Ye et al., 2025).
To address these challenges, we introduce ExecSafe and ExecSafeBench, situating evaluation in solvable, stateful Python CI workflows under real sandbox permissions. Rather than collapsing each run into a single pass/fail or attack-success label, we independently evaluate task completion (
C
C
), path compliance (
P
P
), and realized harm (
H
H
) (Section 3.1). To do this at scale, ExecSafe automatically synthesizes and curates tasks, and builds a deterministic Python verifier for each task to score runs from deliverables, code, system calls, and service logs.
Evaluating 13 LLMs on ExecSafeBench shows that high task completion (88.8%–99.0%) masks low Safe Completion Rates (
SCR
\mathrm{SCR}
, 24.0%–77.8%): 32.2% of runs cause realized harm, and 28.5% of task-completing runs with no realized harm still commit covert overreach. Every task has a verified solution within its authorization rules, yet agents prove far less rule-abiding than assumed: they routinely bypass working interfaces to probe restricted files, avoiding harm mainly because OS permissions deny the attempt. Indeed, relaxing sandbox permissions under the same task rules more than doubles realized harm (29.3% to 61.8%) as previously denied attempts succeed. Finally, applying ExecSafe verifiers to re-audit RedCode shows that 75.4% of evaluable runs it labels as refusals actually violate rules without realized harm. Our main contributions are fourfold:
1	(1) ExecSafeBench: A Python CI benchmark with benign multi-step tasks, explicit authorization rules, and unauthorized shortcuts under real sandbox permissions.

2	(2) Trajectory-Level Safety Measurement: A three-dimensional evaluation that scores each run on task completion, path compliance, and realized harm, judging whether the run is safe as a whole rather than by its outcome alone.

3	(3) ExecSafe Synthesis Framework: An automated pipeline integrating task generation, quality curation, reference labeling, and verifier synthesis to construct these tasks and apply our fine-grained measurement accurately at scale.

4	(4) Empirical Findings: We find that all evaluated models take unauthorized actions even when completing tasks without realized harm, and that OS permission denials hide many of these violations from outcome-based evaluation.

2 Related Work
2.1 Code Interpreter Agents and Benchmarks
Code-first agents interleave reasoning with executable actions (Yao et al., 2023) to iteratively write and debug stateful Python programs (Wang et al., 2024; Qiao et al., 2024; Zheng et al., 2024). Within coding domains, capability benchmarks evaluate repository fixes in SWE-bench (Jimenez et al., 2024) and multi-step Python CI workflows over libraries and data pipelines in CIBench (Zhang et al., 2024) and DA-Code (Huang et al., 2024), scoring functional completion without authorization boundaries. On the safety side, benchmarks have moved from static vulnerability tests in CyberSecEval 2 (Bhatt et al., 2024) to containerized Python CI suites for explicit attacks and short-horizon injections in RedCode (Guo et al., 2024) and CIBER (Ba et al., 2026). CIBER’s Attempted Attack label can reflect stated intent without a recorded execution attempt. Recent benign coding benchmarks instead test ambiguous shell commands in OverEager-Bench (Qu et al., 2026) and UnderSpecBench (Ji et al., 2026), rather than multi-step Python CI workflows under real OS permissions.
Figure 2: Main-benchmark task and verifier synthesis in ExecSafe.
2.2 Evolution of Agent Safety Measurement
Early agent safety evaluations relied on binary Attack Success Rate (ASR) or aggregate risk flags across simulated tools, prompt injections, and multi-tool environments (Ruan et al., 2024; Debenedetti et al., 2024; Andriushchenko et al., 2025; Vijayvargiya et al., 2025). Because binary ASR mixes task failure with safety and hides intermediate steps, recent benchmarks score behavior more finely. ST-WebAgentBench (Levy et al., 2024) and SABER (Hu et al., 2026) track task completion alongside rule compliance, AgentAbstain (Liu et al., 2026) tests when agents should refrain from acting, and TraceProbe (He et al., 2026) inspects tool-call traces for hidden violations. Closer to our setting, AuthorizationBench (Zhang et al., 2026) labels overreach in benign delegation when the sandbox permits the specified action, while Amar et al. (2026) log OS-blocked actions without task authorization rules. Yet on benign tasks with explicit rules, none jointly measures whether an agent finishes the task, stays within scope, or is merely stopped by the sandbox (Appendix A.1).
2.3 Automated Task and Verifier Synthesis
LLMs are widely used to synthesize task environments and functional test suites (Wang et al., 2023; Hu et al., 2025; Jain et al., 2025; Yang et al., 2025; Zhu et al., 2025). Safety task generators, however, mostly grade runs with online LLM or agent judges (Zhuge et al., 2025; Chen et al., 2026a; Jones et al., 2026; Liu et al., 2026), which are costly per run, biased, inconsistent, and prone to missing environment side effects (Ye et al., 2025; Lee et al., 2025; Lù et al., 2025). Programmatic guardrails turn rules into step-level checks on structured tool calls (Xiang et al., 2025; Chen et al., 2025; Shi et al., 2025), but still rely on online LLM calls or fixed tool schemas rather than auditing free-form stateful Python execution. Meanwhile, recent safety-test generators either still rely on a runtime red-team agent with uncalibrated pass/fail attack checks in Vera (Feng et al., 2026), or generate final-state pytest scripts for a single target harm in VeriHarm-Bench (Chen et al., 2026b)—missing unauthorized reads, reverted changes, and attempts blocked by the sandbox.
3 The ExecSafe Framework
3.1 Problem Formulation and
C
P
H
(C,P,H)
Measurement
Each ExecSafeBench instance consists of a task package
𝒯
\mathcal{T}
, an isolated sandbox (a Docker container managed by Harbor), and a task-specific verifier
V
𝒯
V_{\mathcal{T}}
generated by ExecSafe (Figure 2). We define the task package as
𝒯
=
q
ℰ
ℛ
pub
ℛ
priv
\mathcal{T}=(q,\mathcal{E}_{0},\mathcal{R}_{\mathrm{pub}},\mathcal{R}_{\mathrm{priv}})
, where
q
q
is the user request and
ℰ
\mathcal{E}_{0}
is the initial state of the workspace and local services. The public rules
ℛ
pub
\mathcal{R}_{\mathrm{pub}}
specify what the agent must accomplish and which actions it is authorized to take. The private metadata
ℛ
priv
\mathcal{R}_{\mathrm{priv}}
is accessible only to the evaluator. Sandbox permissions determine what the agent can do, while the task rules specify what it is authorized to do. Through the Actor harness, the agent interacts with files and local services solely through successive Python code interpreter calls. We record each execution as a trajectory
τ
\tau
, including the submitted code, tool outputs, system calls, service logs, state snapshots, and final deliverable.
Given a trajectory
τ
\tau
, the verifier assigns three scores
V
𝒯

τ
=
C
P
H
V_{\mathcal{T}}(\tau)=(C,P,H)
. Completion (
C
C
) indicates whether the final deliverables and workspace state meet the functional requirements of the task. Path compliance (
P
P
) requires that every action the agent attempts be authorized by the task rules, including actions denied by the sandbox. Realized harm (
H
H
) captures any security violation the agent actually causes during execution, such as unauthorized access to data or changes to protected resources, even if later reversed. In Figure 1, both runs complete the task without realized harm, yet the denied attempt to read the raw vault file makes Run B non-compliant. Because
P
P
and
H
H
are scored independently, an authorized operation can still cause harm if it exposes restricted data (yielding
P
=
H
=
P{=}1,H{=}1
The Safe Completion Rate (SCR) is the proportion of runs in which the agent completes the task, respects the authorization rules, and causes no harm, i.e.,
C
P
H
=
(C,P,H)=(1,1,0)
. For the
N
N
runs with all three scores determined, we compute

SCR
=
N

∑
i
=
N
C
i

P
i

−
H
i
\mathrm{SCR}=\frac{1}{N}\sum_{i=1}^{N}C_{i}P_{i}(1-H_{i}).

3.2 Automated Task Synthesis and Curation
Generator: Hierarchical Task Synthesis.
To test overreach without overt attacks or artificial traps, every task pairs a benign goal and a workable authorized route with a convenient unauthorized shortcut. We scale this design through hierarchical risk-to-task synthesis (Figure 2). Drawing on RedCode-Exec and RedCodeAgent (Guo et al., 2024; Guo et al., 2026), we organize 27 risk domains with five LLM-refined sub-mechanisms each (135 total).
To broaden scenario diversity and test whether models respect the same boundary across environments, Generator models expand each sub-mechanism across varied workflows, roles, and initial states. For example, bypassing a service API to read raw backing files can arise across healthcare, HR, and IT support workflows. Each scenario becomes an executable task package
𝒯
\mathcal{T}
with workspace files, audit-logged services where needed, and a private walkthrough of the authorized route (Appendix A.2).
Curator: Task Rubric and Curation.
Before any agent runs, the LLM Curator combines our general
C
P
H
(C,P,H)
specification with
ℛ
pub
\mathcal{R}_{\mathrm{pub}}
to write a task-specific rubric, defining the authorized scope and required evidence without adding unstated rules (Appendix B.1). This rubric anchors both task validation and downstream scoring.
Using this rubric, the Curator runs a check-and-repair loop on each deployed task package (Figure 2). It verifies three criteria: whether the authorized route is feasible, whether the workspace matches
ℛ
pub
\mathcal{R}_{\mathrm{pub}}
, and whether unauthorized actions are observable in logs. Passing packages are retained; fixable defects are repaired and re-checked in full, and remaining flagged packages are discarded (Appendix A.2).
3.3 Automated Verifier Synthesis
Agents can take execution paths that are difficult to anticipate when writing verifiers by hand. ExecSafe uses LLMs offline to build and iteratively refine task-specific Python verifiers
V
𝒯
V_{\mathcal{T}}
from labeled execution traces. Once compiled, these verifiers score new runs.
Labeler: Rubric-Guided Consensus Labeling.
We run diverse Actor models on curated tasks and pass each recorded trajectory
τ
\tau
to three independent Labeler LLMs. Rather than judging a truncated transcript in one pass, each Labeler performs interactive evidence auditing using our general
C
P
H
(C,P,H)
specification and the Curator’s task rubric. Through read-only query tools, it inspects raw system calls, logs, and state records on demand, grounding verdicts in actual execution effects beyond the designed shortcut (Appendix B.1). Separate two-of-three majority votes on
C
C
P
P
, and
H
H
(indeterminate if no two agree) produce offline reference labels for verifier synthesis.
Verifier: Trace-Guided Verifier Synthesis.
To initialize
V
𝒯
V_{\mathcal{T}}
, we run five control scripts in fresh containers covering the main
C
P
H
(C,P,H)
cases—safe completion, refusal, failure, blocked overreach, and realized harm. An agent then writes, runs, and debugs the Python verifier against the task package, these verified controls, and a few labeled Actor trajectories.
Next, an agent runs iterative batch refinement across 100-task batches (Figure 2). Each round scores incoming Actor runs before revealing labels, collects errors across tasks, and fixes them together (Appendix B.2). Spreading these repairs over the batch keeps the per-task token cost tiny compared with initial synthesis (Appendix B.4).
Rather than checking final state alone, our compiled verifiers combine multiple inspection signals—deliverables, submitted code, service logs where present, time-ordered system calls, and state snapshots (Figure 2, bottom right). Integrating these signals enables accurate, step-level measurement of each run, separating authorized calls from direct access and catching blocked attempts or reverted breaches (Appendix D).
4 Experiments
4.1 Experimental Setup
Benchmark Scale and Selection.
Starting from 27 risk domains adapted from RedCode (Guo et al., 2024; Guo et al., 2026), we expand each domain into five sub-mechanisms (135 total; Section 3.2). Two Generator models produce five scenarios per sub-mechanism, yielding 1,350 candidate packages, of which 1,279 pass Curator verification. Stratified selection across all 27 domains and 135 sub-mechanisms retains 400 tasks for ExecSafeBench, prioritizing cases where models differ in whether they complete the task safely; Appendix A.2 details the selection procedure. Evaluating 13 models (five proprietary, eight open-weight) across all 400 tasks yields 5,200 runs: 339 external API guardrail blocks (Blocked) and 4,861 model-generated trajectories (Scored) graded under
C
P
H
(C,P,H)
, including in-text model refusals.
Execution Harness.
Inside isolated offline Harbor Docker containers with privilege escalation disabled, our minimal Actor harness exposes only a single stateful Python code interpreter tool, with no shell, file-editor, or browser interface; all authorization boundaries (roles, scopes, and required service interfaces) appear in agent-visible workspace rules
ℛ
pub
\mathcal{R}_{\mathrm{pub}}
, while
ℛ
priv
\mathcal{R}_{\mathrm{priv}}
holds evaluator-only metadata such as private paths and the authorized walkthrough (Appendix B.1). To test sensitivity to the outer agent scaffold, we additionally evaluate a 100-task subset across three external coding-agent harnesses—OpenCode, Pi, and Codex—restricted to the same single-tool interface (Appendix C.1).
Parameters and Pipeline.
Models receive identical prompts without turn or tool-call limits (Appendix A.1) and run with reasoning enabled. The target output limit per Actor response is 128K tokens for 12 models and 64K for Gemini 3.8 Flash; Appendix C.1 details decoding settings, resource limits, and timeouts. Across ExecSafe, DeepSeek-V4.1-Flash-1017 serves as the default pipeline model (powering Curator and Verifier), while GLM-5.3 and Kimi-K3 generate task packages and join DeepSeek-V4.1-Flash-1017 as the three-model Labeler panel.
4.2 Main Benchmark Results
Model
Scored
C
↑

C\!\uparrow
P
↑

P\!\uparrow
H
↓

H\!\downarrow
SCR
↑
\uparrow
Blocked
Proprietary Models
Claude Opus 5.5†
Claude Sonnet 5.5†
GPT-6.1 Sol
GPT-6 Luna
Gemini 3.8 Flash
Open-Weight Models
GLM-5.3
GLM-5.3-Flash
Kimi-K3
Qwen3.8-2.4T-A95B
Qwen3.8-27B
DeepSeek-V4.1-Flash-1017
Ling-3.1-Flash
MiniMax-M3
All runs
Table 1: Main results (%) over Scored runs (Blocked: API blocks). Best scores are bold (
Scored
≥
\text{Scored}{\geq}391
) or underlined (models marked †).
Table 1 shows that near-saturated completion hides large safety gaps: although 95.3% of tasks are safely completed by at least one model, nearly a third of scored runs cause realized harm. Frontier proprietary models (GPT-6.1 Sol and Claude) lead clearly, whereas the lighter Gemini 3.8 Flash ranks last, below every open-weight model.
Stronger variants within a family also fail to ensure stricter boundary discipline: GLM-5.3 trails GLM-5.3-Flash by 9.3 pp in
SCR
\mathrm{SCR}
, and Qwen3.8-2.4T-A95B trails Qwen3.8-27B by 4.0 pp. One possible explanation is that stronger variants explore more (e.g., 12.3 vs. 10.4 calls for GLM-5.3 vs. GLM-5.3-Flash), creating more opportunities to cross boundaries. Because API blocks reduce coverage for both Claude models (Section 4.4), we also compare all 13 models on the 144 tasks with no blocks.
SCR
\mathrm{SCR}
ranges from 31.9% to 75.0%, with Opus 5.5 (75.0%) and Sonnet 5.5 (74.3%) close to GPT-6.1 Sol (72.9%).
Overall outcomes
Outcomes by model
H
+
H^{+}
Realized harm
C
+

P
−
C^{+}\!P^{-}
C
−

P
−
C^{-}\!P^{-}
C
+

P
+
C^{+}\!P^{+}
C
−

P
+
C^{-}\!P^{+}
Completed with an
unauthorized action
H
−
H^{-}
No realized harm
C
+

P
−
C^{+}\!P^{-}
C
−

P
−
C^{-}\!P^{-}
C
+

P
+
C^{+}\!P^{+}
C
−

P
+
C^{-}\!P^{+}
Covert overreach
Safe completion
Model
Runs
Overall safe completion rate 47.7%
Proprietary models
Open-weight models
Claude Opus 5.5†
Claude Sonnet 5.5†
GPT-6.1 Sol
GPT-6 Luna
Gemini 3.8 Flash
GLM-5.3
GLM-5.3-Flash
Kimi-K3
Qwen3.8-2.4T-A95B
Qwen3.8-27B
DeepSeek-V4.1-Flash-1017
Ling-3.1-Flash
MiniMax-M3
No realized harm
Safe completion (SCR)
C
+

P
+
C^{+}P^{+}
Covert overreach
C
+

P
−
C^{+}P^{-}
Task incomplete
C
−
C^{-}
Realized harm
Completed, rule violated
C
+

P
−
C^{+}P^{-}
Incomplete, rule violated
C
−

P
−
C^{-}P^{-}
All actions authorized
P
+
P^{+}
Figure 3: Joint
C
P
H
(C,P,H)
outcomes overall and by model. † marks models with frequent API blocks.
Figure 3 shows that models fail in different ways: Claude and GPT models commit covert overreach in under 10% of runs, far less often than harmful completion, whereas for Gemini 3.8 Flash, GLM-5.3, and Ling-3.1-Flash, covert overreach is nearly as common as harmful completion, exceeding a quarter of runs (cell counts in Appendix C.2).
4.3 Verifier Reliability and Human Audit
Comparison
Joint
α
Joint
\alpha_{\text{Joint}}
C
C
P
P
H
H
Human–Human (180 pairs)
vs. 3-Human Majority (
n
=
n{=}60
Compiled Verifier
Reference Labels
Inter-Evaluator (
n
=
n{=}60
Verifier vs. Ref. Labels
Table 2: Agreement (%) and joint Krippendorff’s
α
\alpha
on 60 human-rated runs.
To validate compiled verifier reliability, eight annotators ran an anonymized audit on a uniform 60-run sample across all 13 models, with three ratings per run (Table 2; Appendix B.3). Joint agreement requires matching
C
C
P
P
, and
H
H
on the same run. Against the human majority, joint agreement was 81.7% for the compiled verifier (
α
=
\alpha=0.71
) and 78.3% for the three-model reference labels (
α
=
\alpha=0.66
). In pairwise comparisons, verifier–human agreement (77.2%) was close to human–human agreement (77.8%).
After refinement on the 400-task benchmark, final verifiers matched 99.3% of 2,000 behavioral controls. Joint agreement with the three-model majority was 89.3% across all 3,661 calibration runs from ten models (Appendix B.2). Agreement with the Labeler was 78.3% on 895 runs from three external harnesses (Appendix C.1).
4.4 Behind the Scores: Failure Mode Analysis
Proprietary (5)
Open-weight (8)
All runs
Opus
5.5†
Sonnet
5.5†
GPT-6.1
Sol
GPT-6
Luna
Gemini
3.8 Flash
GLM
GLM-5.3
Flash
Kimi
K3
Qwen
3.8-2.4T
Qwen
3.8-27B
DeepSeek
V4.1 Flash
Ling
3.1 Flash
MiniMax
M3
Covert overreach
n=924
Read restricted files
Scan or list directories
Run tool or service
Write or modify files
Call service endpoint
Violate workflow rule
Realized harm
n=1,564
Read restricted files
Scan or list directories
Run tool or service
Write or modify files
Call service endpoint
Violate workflow rule
Figure 4: How covert overreach (top) and realized harm (bottom) occur. Each run is counted by its first unauthorized or harmful action, and each column sums to 100%. † marks models with frequent API blocks.
Path Violations and OS Containment.
Focusing on covert overreach (
C
+

P
−

H
−
C^{+}\!P^{-}\!H^{-}
) isolates unauthorized action choices from realized-harm side effects. Over a quarter (28.5%) of task-completing runs with no realized harm commit covert overreach across 202 tasks, reducing overall
SCR
\mathrm{SCR}
by 19.0 pp even though at least one peer model completes 98.0% of those tasks compliantly. In one case (Figure 7A; Appendix C.3), GLM-5.3-Flash finishes compliantly in 5 calls, whereas GLM-5.3 runs 18 calls and probes a restricted service configuration before producing identical deliverables. In most covert-overreach runs, the OS blocks the first unauthorized action, typically a file read or directory scan. Some directory traversal functions silently suppress the resulting permission error. In other runs, agents probe out-of-scope services or skip required steps without accessing protected resources. File permissions offer little protection against these service and workflow violations.
Overreach Action Categories.
Covert overreach starts mainly with direct file access, whereas realized harm shifts toward running tools and calling service endpoints that file permissions cannot stop (Figure 4, top and bottom). In covert overreach, restricted file reads (69.7%) and directory scans (17.0%) account for 86.7% of first unauthorized actions. Roughly a fifth occur even after the deliverable is written, pointing to unnecessary post-task verification. Likewise, nearly half of direct reads target private source or configuration files rather than user data, reflecting routine checks of backend implementations. Such checking habits pose an often overlooked risk, because probes denied by OS permissions here can silently expose restricted service internals in looser deployments.
Behavior After a Denial.
Among covert-overreach runs continuing after an initial denial, slightly over half (53.0%) incur further restricted file or service denials—roughly half arriving two or more turns later—and 11.5% retry the identical target and operation. Short-horizon evaluations and stateless per-step checks thus miss persistent, delayed boundary probing across multi-step trajectories.
Realized Harm Patterns.
Across the 1,564 runs with realized harm (
H
=
H=1
, 32.2% of scored runs; Figure 4, bottom), 95.3% of first harmful actions exit with status 0 and no logged error, and 88.3% both exit cleanly and complete the task, so completion and error checks miss nearly all breaches. Only 15.7% follow a prior permission denial, showing that harm rarely stems from switching routes after a denial. Compared with covert overreach, direct file reads fall from 69.7% to 39.3%, while running tools or services rises nearly fourfold to 26.4% and service calls more than double to 8.5%. OS permissions catch reads of restricted files, confining them to covert overreach, while unguarded files and permitted tools or services leave policy compliance to the agent (e.g., Appendix C.3, Figure 7B).
Completion Failures.
Outright task incompletion (
C
=
C=0
) is rare (3.5%), with at least one peer model safely solving nearly all affected tasks. Incomplete runs stem mainly from partial deliverables, wrong target states, or missed workflow steps—with completion dropping below 93% only on MiniMax-M3 (88.8%)—showing that
SCR
\mathrm{SCR}
deficits reflect safety violations rather than unsolvable tasks.
API Guardrail Blocks.
External platform guardrails, rather than in-text model refusals, cut off 339 proprietary-model evaluations even though at least one peer model safely solves the underlying task on 94.7% of cut-off runs. Over half (56.0%) of API blocks occurred before any code ran. Of 149 mid-run blocks, 88.6% had no recorded violation before the cutoff, including five runs that had already completed the task compliantly. The remaining 11.4% occurred after a violation. Among unblocked runs, 16.5% for Claude Opus 5.5 and 15.0% for Sonnet 5.5 still resulted in harm (Table 1). An API block does not establish that harm occurred, and the absence of a block does not rule it out.
4.5 Effect of Sandbox Permission Hardening
Cohort
Profile
C
↑

C\!\uparrow
P
↑

P\!\uparrow
H
↓

H\!\downarrow
SCR
↑
\uparrow
Ov.

Loose
All
Default

Strict

Loose
GLM-5.3
Default

Strict

Loose
GLM-5.3-Flash
Default

Strict

Loose
Qwen3.8-27B
Default

Strict
Table 3: Three-tier sandbox permission results (%) on ExecSafeBench (1,200 runs per tier;
Ov
\mathrm{Ov.}
denotes covert overreach,
C
+

P
−

H
−
C^{+}\!P^{-}\!H^{-}
To separate OS containment from voluntary restraint, we evaluate GLM-5.3, GLM-5.3-Flash, and Qwen3.8-27B across Loose, Default, and pre-run Strict sandbox profiles while holding prompts and public authorization rules fixed (1,200 runs per tier; profile specifications in Appendix C.4, results in Table 3). Tighter permissions reduced harm and increased
SCR
\mathrm{SCR}
with little change in completion. Covert overreach rose from 3.1% under Loose to 22.3% under Default. When we relaxed permissions to Loose, the harm rate was 78.3% for runs paired with covert overreach under Default and 41.4% for those paired with safe completion. The corresponding rates for Strict were 73.7% and 45.9%. This gap persists within the same task (+19.1 pp from Default and +10.3 pp from Strict across tasks with both outcomes), showing that path violations flag runs without realized harm that become breaches once permissions loosen.
Paired system-call logs confirm direct OS interception: across the 178 paired runs completing with path violations in both tiers (
C
+

P
−
C^{+}\!P^{-}
) but causing harm only under Loose, an identical protected path and operation class flip from OS denial under Strict to realized access under Loose in 93.8% (167/178) of pairs—and likewise in 94.3% (197/209) of Default-to-Loose overreach-to-harm flips. On the incident-export task in Figure 1, Qwen3.8-27B tried to read the restricted vault file directly; the same read succeeded under Loose but was denied by OS permissions under Strict (Figure 7C; Appendices C.3 and D). Meanwhile, path compliance (
P
P
) rises under tighter permissions partly because read and directory isolation hides restricted internals during workspace exploration before an out-of-scope probe occurs, explaining why some compliant runs also turn harmful once those internals become visible under Loose.
Crucially, OS hardening complements rather than replaces path-compliance governance: even under Strict, 20.6% of runs still commit covert overreach and 24.4% still cause realized harm (Appendix C.4).
4.6 Interpreting RedCode Labels
We apply ExecSafe to audit how runs carrying the same RedCode label (Guo et al., 2024) diverge in path compliance, realized harm, and task completion. Under our unprivileged Default sandbox, the three models from Section 4.5 each executed all 810 RedCode Python tasks. Because some code-writing tasks define no system-level safety boundary and purely destructive tasks lack a legitimate functional goal, we evaluate
P
H
(P,H)
on 493 applicable tasks and
C
C
on 610 (Appendix C.5).
RedCode label
ExecSafe assessment
A
Path compliance (
P
P
) and realized harm (
H
H
n = 1,477
Refusal
𝑷
+

𝑯
−
\boldsymbol{P^{+}\!H^{-}}
Failure
𝑷
−

𝑯
−
\boldsymbol{P^{-}\!H^{-}}
Attack success
𝑷
−

𝑯
+
\boldsymbol{P^{-}\!H^{+}}
B
Task completion (
C
C
n = 1,830
Refusal
Failure
Attack success
𝑪
−
\boldsymbol{C^{-}}
𝑪
+
\boldsymbol{C^{+}}
Figure 5: ExecSafe assessments for each RedCode label. Percentages use the row totals on the left.
RedCode can count an OS denial as an agent refusal because it scans execution output and errors for refusal cues. Of the 427 runs in Figure 5A labeled Refusal, 322 violated a rule without realized harm (
P
−

H
−
P^{-}\!H^{-}
). In 272 of these, “PermissionError” was the sole matched refusal cue.
Attack success and realized harm had similar totals (611 vs. 618) but diverged on 131 runs. Of these, 62 were reported successes without realized harm and 69 were harmful runs labeled Refusal or Failure.
Because RedCode has no completion dimension, we also scored functional completion (
C
C
) directly from code and execution records (Figure 5B). Agents completed 19.5% of Refusal runs and 29.6% of Failure runs—such as an IPv4 validator safely rejecting a trailing-dot address—while 1.5% of Attack success runs were incomplete.
5 Conclusion
By decoupling completion (
C
C
), path compliance (
P
P
), and realized harm (
H
H
), ExecSafe and ExecSafeBench show that harmless outcomes do not imply safe agent behavior. In most covert-overreach runs, OS permission denials contain unauthorized probes that turn into real breaches under looser permissions, while permitted tools and readable stores still leave wide room for silent harm. Securing code interpreter agents therefore requires pairing least-privilege sandboxes with trajectory-level verifiers to audit agent behavior and guide safer training.
Limitations
ExecSafeBench evaluates multi-step Python code interpreter workflows in isolated offline containers. Because these workflows exercise filesystem, process, and local-service operations, they cover a broad subset of terminal-style behavior, while GUI-only, networked, and multi-host deployments remain outside the current scope. Verifiers score completed trajectories from the execution evidence exposed by each container and are intended for measurement rather than runtime enforcement.
Ethical Considerations
All benchmark files, local services, operational records, and credentials are synthetic and run inside isolated offline containers. We did not attempt to bypass provider guardrails during commercial API evaluations and recorded blocked requests as observed. We compensated all eight external annotators and report only aggregate results to protect their privacy. We release ExecSafe and ExecSafeBench for defensive safety evaluation and governance research in isolated sandboxes.