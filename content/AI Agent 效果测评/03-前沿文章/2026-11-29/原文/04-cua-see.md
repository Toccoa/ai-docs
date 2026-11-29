# 原文存档｜Self-Evolving Evaluation Environments for Computer-Use Agents

> 来源：arXiv:2611.30962v1（cs.AI）　｜　日期：2026-11-23
> 原文链接：https://arxiv.org/abs/2611.30962
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Self-Evolving Evaluation Environments for Computer-Use Agents
Wenhao Wang Affiliation: Alibaba Token Hub, Alibaba Group Affiliation: Zhejiang University    Panrong Tong Affiliation: Alibaba Token Hub, Alibaba Group    Quyu Kong Affiliation: Alibaba Token Hub, Alibaba Group    Pengxiang Li Affiliation: Alibaba Token Hub, Alibaba Group    Haowen Yang Affiliation: Shanghai Jiao Tong University    Chenglin Cai Affiliation: Alibaba Token Hub, Alibaba Group    Siheng Chen    Yue Wang
Abstract
Computer-use agents (CUAs) are rapidly improving, yet their evaluation remains largely static. Existing benchmarks provide a strong foundation, but fixed difficulty ceilings, limited feature coverage, and coarse aggregate scores progressively weaken their discriminative and diagnostic value. We introduce CUA-SEE, a closed-loop evaluation environment that co-evolves tasks and executable verifiers from rollout evidence. It disentangles three objectives: benchmark evolution expands evaluation scope through cohort-calibrated difficulty and coverage growth; diagnostic evolution increases resolution through agent-conditional capability-boundary probes; and verifier evolution improves precision by translating changing requirements into state-grounded checkpoints with adversarial validation. Across multiple agents, applications, and rounds, CUA-SEE generates challenging, measurable tasks while preserving process-level evidence. Our results position adaptive evaluation as a scalable counterpart to evolving CUAs, continuously tracking what agents can do, where their boundaries lie, and how reliably progress is measured.

1 Introduction
Agent evaluation, which underpins both scientific progress and real-world deployment, has long been a fundamentally yet challenging problem [6, 21, 14, 11]. For computer-use agents (CUAs) [8, 10, 19, 23], evaluation is harder because success must be verified against intricate software-specific states and multifaceted task requirements, rather than textual responses (e.g., search agents [9, 7, 2]) or binary execution results (e.g., code agents [5]). Current benchmarks [18, 20] have established an essential foundation for CUA evaluation by manually curating realistic tasks and task-specific verifiers. However, this human-authored, one-shot construction paradigm is costly to scale and renders both tasks and verifiers largely fixed as agent capabilities evolve, giving rise to several critical limitations [17, 4, 22].
This static paradigm creates three consequential limitations: (1) A fixed task set imposes a difficulty ceiling: once agents master its tasks, scores saturate and cease to distinguish further progress. (2) Manual construction provides limited feature coverage; in our audit of core OSWorld applications, the existing tasks exercise less than 20% of the available software-feature taxonomy. (3) Static benchmarks lack evaluation dynamics: they neither track a moving capability boundary nor actively search for newly emerging weaknesses, shortcut behaviors, and generalization gaps. These limitations reveal the necessity of an evaluation system that evolves in tandem with the LLM agents it assesses.

Figure 1: Comparison between static benchmarks and CUA-SEE (Round 4). CUA-SEE progressively creates harder tasks requiring more complex interactions and broadens coverage across capabilities, features, and operations.
Table 1: Comparison of evolvable properties.

Benchmark
Task Difficulty
Feature Coverage
Boundary Resolution
Verifier Quality
Process Signal
OSWorld
×
\times
×
\times
×
\times
×
\times
×
\times
TRACE
✓
×
\times
×
\times
×
\times
✓
CUA-Gym
✓
✓
×
\times
✓
×
\times
OpenComputer
×
\times
×
\times
×
\times
✓
✓
CUA-SEE
✓
✓
✓
✓
✓

Figure 2: Number of diagnostic capability boundaries found for Kimi across evolution rounds.
To address the aforementioned challenges, we propose CUA-SEE, a Self-Evolving Evaluation environment for computer-use agents. CUA-SEE reconceptualizes evaluation as a dynamic, closed-loop process where tasks, executable verifiers, and agent rollout evidence continuously inform and refine one another. At each round, agents interact with the current task-verifier pairs; validity-filtered trajectories and checkpoint outcomes update the measurement state; and this evidence determines what tasks should be measured in the next round and how the corresponding verifiers should be implemented. Specifically, our framework is designed around three core components that work in concert to disentangle three dimensions often conflated in conventional task-hardening pipelines: evaluation scope, diagnostic resolution, and measurement precision.
Scope. To address the fixed difficulty ceiling and feature coverage, we expand the evaluation scope of static benchmarks by introducing an evolution operator, called Benchmark Task Evolution, which constructs a shared, model-neutral benchmark from aligned trajectories of a heterogeneous agent cohort. It retains all replicates, separates execution validity from task success, and uses cohort agreement and disagreement to calibrate whether a source task is mastered, discriminating, unstable, or confounded. Evolution then optimizes two suite-level objectives: advancing the measurable difficulty frontier and expanding coverage over exact software-feature-operation cells and capability-intensity cells. Candidate descendants may increase precision, scale, state dependence, procedure depth, feature composition, or add a previously uncovered but coherent operation. Each descendant preserves a semantic lineage anchor and must introduce explicit, independently observable measurement obligations, while a round-level registry coordinates coverage growth across tasks. Benchmark evolution thus broadens what the suite can measure without tailoring the benchmark to an idiosyncratic failure of one agent.
Resolution. The second operator, called Diagnostic Task Evolution, is agent-conditional and concentrates evaluation budget near uncertain capability boundaries. A batch-level planner aggregates longitudinal evidence into capability, software, and feature maps to dispatch targeted experiments over seven calibrated dimensions such as precision control and state-dependent reasoning, as detailed in Appendix A. The task-level evolver realizes each experiment as a natural task with one primary dimension at a controlled intensity. The search is adaptive rather than monotonically harder: Clean successes and failures prompt upward and downward probes, respectively; partial or censored runs trigger deconfounding. This adaptive bracketing refines where an agent’s pass-fail transition lies, turning coarse benchmark scores into locally attributable capability evidence.
Precision. Both task operators share a requirement-preserving measurement backbone, termed as Verifier Evolution. The third component uses task-agnostic software adapters to probe native state-export surfaces and normalize them into a shared CanonicalState schema. Over this substrate, an information-isolated verifier agent generates atomic requirement-level checkpoints while a pass agent independently realizes a valid completion state; their adversarial cross-review improves checkpoint completeness and PRE/PASS discrimination [12, 16]. Verifier evolution thus determines how faithfully evolving agent behavior is measured while exposing process-level signals for diagnosis and future dense-feedback learning.
Extensive experiments across five SOTA agents demonstrate that CUA-SEE continuously restores evaluation informativeness. Over four evolution rounds, the macro-average agent score decreases from 60.6 to 47.5 while trajectory length increases from 27.4 to 39.3 steps, and exact feature coverage expands by 3.65
×
\times
. Beyond producing harder and broader tasks, CUA-SEE adaptively concentrates diagnostic probes near each agent’s capability boundary, revealing agent-specific and software-specific weaknesses obscured by aggregate scores. Meanwhile, the evolved checkpoint verifiers achieve 84.0% agreement with human trajectory judgments. To summarize, our main contributions are:
1	1. We formulate self-evolving evaluation for CUAs as a closed loop in which task demand, measurement instruments, and validity-filtered rollout evidence are updated jointly across rounds, addressing the mismatch between continually improving agents and static benchmarks.

2	2. We introduce two complementary task-evolution operators: a cohort-grounded benchmark operator that expands evaluation scope through measurable frontier and feature-coverage growth, and an agent-conditional diagnostic operator that increases resolution through controlled, adaptive capability-boundary probes.

3	3. We develop a requirement-preserving verifier evolution pipeline that improves measurement precision by converting evolved task obligations into executable, state-grounded checkpoints, enabling validity-aware capability estimation and richer process supervision than terminal scalar rewards alone.

2 Related Work

Figure 3: System overview. CUA-SEE forms a closed loop of task evolution, verifier evolution, and agent-environment rollout, as summarized by the central workflow. The left panel details task evolution: rollout evidence is first aggregated at the batch level to plan the next round, followed by two complementary forms of per-task evolution: benchmark evolution for population-level measurement growth and diagnostic evolution for agent-conditional boundary refinement. The right panel presents verifier evolution, which progressively translates evolved task requirements into grounded, executable, and rigorously validated measurements. The bottom panel shows the shared substrate that supports all stages of the evaluation loop, expanding the 8 OSWorld applications to 20 verifiable desktop environments.
CUA Environments & Benchmarks.
While popular benchmarks like OSWorld and WindowsAgentArena [18, 1, 15] offer robust, reproducible evaluation of computer-use agents in real desktop environments, they are limited to a fixed set of pre-curated tasks. As agent capability improves, extending such benchmarks by hand is costly, difficult to scale, and slow to expose new capability limits. Recent systems automate parts of this process: CUA-Gym [12] generates verifiable task-state-reward tuples, while OpenComputer [16] builds tasks with state verifiers and partial-credit rewards. Their main goal, however, is to scale verifiable environments or training data rather than repeatedly adapt a benchmark to the observed behavior of a fixed agent.
Evaluation Evolution.
Early efforts have begun to explore benchmark evolution through rule-based editing, scheduled data refreshes, and agent-driven exploration [13, 17, 6]. AutoEvoEval applies predefined transformations to reasoning or question-answering tasks, while EvoCodeBench periodically adds new code tasks. Most closely related, TRACE [3] uses test-time exploration to generate progressively harder web-search tasks and verify their solutions for reproducibility. Unlike our approach, however, TRACE’s scope is limited to task difficulty, and it leaves the critical role of verifier evolution unaddressed by employing a static, exact-match verifier.
3 Methodology
As depicted in Figure 3, CUA-SEE is designed to co-evolve tasks and verifiers through a closed loop fueled by evidence from agent-environment rollouts.

(a) Benchmark evolution using the Chrome privacy task.

(b) Diagnosing Kimi using the LibreOffice Calc pivot-table task.
Figure 4: Case studies of benchmark evolution and diagnostic evolution. More examples and results are attached in the Appendix.
3.1 Scope: Benchmark Task Evolution
Benchmark task evolution expands the population-level scope of evaluation. Given source tasks, aligned trajectories from a heterogeneous agent cohort, and the accumulated coverage registry, it produces a model-neutral batch of task descendants that advances the measurable difficulty frontier and enlarges the set of capabilities and software operations covered by the benchmark.
Aligned Multi-Agent Evidence.
We join trajectories by canonical source-task identity and retain every compatible replicate. Evidence integrity is modeled independently of task outcome: valid successes and failures provide clean evidence, step-limit runs are retained as censored observations, and setup, controller, or environment failures are marked as invalid. Using scores, termination states, checkpoint transitions, regressions, and path diversity, we classify each source lineage as universally easy, mostly mastered, discriminating, universally hard, unstable, or confounded. This cohort-level state determines the admissible strength of evolution while preventing transient or model-specific errors from becoming benchmark objectives.
Bi-Objective Round Planning.
Evolution jointly optimizes difficulty-frontier and feature-coverage growth at the round level. Difficulty growth requires a measurable increase in one or more calibrated capability demands without material regression of the overall task, whereas coverage growth requires a strict set addition on either the exact software-taxonomy-operation surface or the capability-intensity surface. Required action families are tracked separately as exposure rather than treated as agent capabilities. A shared lineage and coverage registry coordinates parallel workers and prevents repeated references to an already measured feature from being counted as new breadth. Individual tasks may specialize in difficulty or coverage, but the selected batch must advance both objectives in aggregate.
Lineage-Anchored Evolution Directions.
For each eligible source, we construct candidates with four directions: difficulty escalation, coverage expansion, transfer with measurable escalation, and their coherent combination. Every candidate preserves a lineage anchor, the semantic demand that makes cross-round comparison meaningful, while allowing values, targets, scale, context, and supporting subgoals to change. Purely horizontal transfer is excluded: a transferred task must introduce an independently measurable demand or coverage cell. Candidates may increase precision, dependence, procedural depth, or verification requirements, but unrelated feature grafts and superficial elaboration do not constitute evolution.
Candidate Selection Gates.
A candidate is eligible only if it preserves the lineage anchor, avoids material difficulty regression, remains feasible within the interaction budget, admits a uniquely observable final state, and is justified by model-neutral evidence. Eligible candidates are ranked by feasibility, verifiability, calibrated difficulty, coverage gain, model neutrality, and naturalness; step requirements above
of the available budget are rejected. The output remains a general benchmark task proposal until every evolved obligation is instantiated by an executable verifier.
3.2 Resolution: Diagnostic Task Evolution
Diagnostic task evolution increases the resolution of evaluation around an individual agent’s capability boundary. This multi-agent system follows a hierarchical process: a batch-level planner converts longitudinal rollout evidence into agent-specific diagnostic dispatches, and a per-task evolver realizes each dispatch as a controlled task proposal. The objective is not maximal difficulty or scope (i.e., Benchmark Evolution), but a locally attributable observation that narrows the agent’s pass-fail boundary.
Target Diagnostic Cell.
To allocate well-targeted dispatches, the batch planner first separates pass, partial, confounded, and invalid outcomes, using only observations with valid setup and verifiers as clean boundary evidence. It then aggregates multiple analytical views to identify stable, failing, or insufficiently supported regions. Each dispatch targets a diagnostic cell defined by software, feature, primary capability, and intensity, together with control dimensions and confound limits. Priority is given to deconfounding blocked evidence, resolving uncertain transitions, testing transfer of suspected weaknesses, expanding under-supported cells, and replicating non-monotonic results.
Table 2: Evaluation results on evolved benchmarks of CUA-SEE. The evolutionary process yields a consistent increase in task difficulty for all agents. Pass is the percentage of tasks receiving a full score of 1.0.
Agent
Round
Chrome
GIMP
LibreOffice Calc
LibreOffice Impress
LibreOffice Writer
ThunderBird
VLC
VS Code
Overall
Tokens (K)
Score
↑
\uparrow
Pass
↑
\uparrow
Steps
↓
\downarrow
Input
Output
Kimi-K2.6
R0
R1
R2
R3
R4
Seed-2.1-Pro
R0
R1
R2
R3
R4
Gemini-3.5-Flash
R0
R1
R2
R3
R4
Qwen-3.7-Plus
R0
R1
R2
R3
R4
GPT-5.5
R0
R1
R2
R3
R4
KNN-Inspired Evolution Candidate Realization.
For one dispatched source lineage, the task evolver constructs a local neighborhood of candidates: the requested intensity, a cleaner lower-intensity fallback, and, when feasible, an adjacent higher-intensity or alternate-factor probe. Each task is defined by a primary demand dimension and several secondary dimensions, all drawn from the 7D capabilities: scale consistency, precision control, target grounding, state-dependent reasoning, procedure following, feature integration, or verification and control. Intensities are scored from 0 to 5 using dimension-specific factors derived from the instruction, initial state, and verifier obligations; they describe task demand rather than predicted agent performance (detailed in Appendix A).
Adaptive Probe Policy.
The probe direction is evidence-driven rather than assumed to be monotonically upward. Clean passes or failures adjust intensity upward or downward, respectively, while ambiguous results trigger corrective actions like deconfounding, simplification, or replication. Each proposal records expected failure modes and explicit verifier requirements, and it updates the agent’s capability boundary only after verifier evolution and a valid rollout make the resulting evidence eligible.
Confound-Controlled Candidate Selection.
Capability demand is factorized from nuisance variables including step budget, context load and verifier risk. Candidates that violate dispatch limits, exceed the step budget, or lack an observable outcome are redesigned or rejected. Remaining ones are ranked by dispatch alignment, diagnostic cleanliness, secondary coverage value, etc. This criterion deliberately favors a slightly weaker but cleanly attributable probe over a harder task which cannot resolve agent boundaries.
3.3 Precision: Unified Verifier Evolution
Verifier evolution co-evolves the measurement instrument with each task so that increased task demand remains faithfully observable. The objective is to maximize coverage of the evolved task contract while preserving verifier lineage, grounding every check in observable state, and explicitly representing verification gaps.
Requirement-Centric Contract Decomposition.
We reconstruct the evolved task contract as a set of independently testable outcome requirements derived from the explicit evaluator requirements and atomic clauses of the instruction. Target values, ordering constraints, artifact states, preservation conditions, and prohibited side effects are retained as first-class obligations rather than silently omitted or merged into coarse success criteria.
Table 3: Hierarchical feature coverage across benchmark-evolution rounds. Evolution steadily expands functional breadth across all apps (
×
3.65\times
operations by
R

R4
). A feature cell is an exact
⟨
\langle
software, taxonomy category, operation
⟩
\rangle
tuple. Frontier reports the cumulative operation-level coverage registry. Capability Coverage is cumulative coverage over the 35 capability-intensity cells.
Round
Chrome
GIMP
LibreOffice Calc
LibreOffice Impress
LibreOffice Writer
ThunderBird
VLC
VS Code

Feature Operation

Feature Family (%)
Feature Category (%)
Current
Frontier
Capability Coverage
R0
R1
240 (+113)
R2
341 (+101)
R3
421 (+80)
R4
487 (+66)
State Grounding and Observability.
Each requirement maps to an observable state field or artifact, a planned checkpoint, and one of three coverage states: covered, partially observable, or unverifiable. State paths must be supported by the application’s state catalog or captured snapshots; proxy checks based only on file existence, filenames, setup state, or unavailable pre-action values are disallowed. Unsupported clauses remain explicit coverage gaps rather than unsound surrogates, avoiding selection bias against complex, harder-to-inspect applications that discarding such tasks would introduce.
(a) Proportions of primary capability evaluated.
(b) Intensity distributions across capabilities.

(c) Average capability demand across software applications.
(d) Action-family exposure frequency among tasks.
Figure 5: Task-suite capability requirements and action-family statistics.

(a) Capability intensity

(b) Software–capability

(c) Software–action
Figure 6: Gemini diagnostic performance aggregated over
R

R0
R

R3
, with full matrices in Supplementary Figure 13. Colors denote mean checkpoint scores; gray cells indicate unavailable evidence.
Figure 7: Round-wise benchmark evolution. Later rounds are harder and provide broader cumulative coverage.
Checkpoint-Lineage Transformation.
Given the source verifier, each existing checkpoint receives an explicit lineage operation: Keep for an unchanged obligation, Modify for a changed target or expected value, and Remove for an obligation absent from the evolved task; Add introduces checkpoints for newly required effects. The original OSWorld evaluator may provide semantic evidence about intended facts, tolerances, and conjunction structure, but the evolved task contract remains authoritative. Optional trajectories and checkpoint histories are used to confirm state paths and expose regressions, while an individual failed rollout is not treated as sufficient evidence of verifier error.
Executable Verifier Construction.
To construct a verifier, each software is equipped with a task-agnostic adapter that probes native state-export interfaces (e.g., debug protocols) to extract and normalize its snapshot into a shared CanonicalState schema. The transformed contract is compiled into distinct schema-grounded checkpoints, each of which checks one task effect and returns a specific expected-versus-actual reason. Every requirement must map to a checkpoint or be declared as an explicit observability gap, prohibiting shortcuts like unconditional passes or inference-based fallbacks. A partially observable task remains rollout-ready when at least one meaningful target effect is soundly verified and all omissions are declared.
Validation and Adversarial Audit.
Validation separates three static gates (i.e., syntax and imports, structural contract, and static schema), from two behavioral gates (i.e., PRE/PASS discrimination and checkpoint-wise negative fixtures). An information-isolated pass agent independently realizes an executable PASS state and audits checkpoint necessity and completeness, while a verifier agent audits whether that state genuinely satisfies the task without access to the pass implementation. Their adversarial cross-review exposes trivial checkpoints, missing obligations, and incorrect expected values. Revisions are adopted only when they preserve task semantics and do not reduce the best validated verifier score.
4 Experiments (More Results in Appendix)
Experimental Setups.
While CUA-SEE’s substrate spans 20 applications (Appendix B.1), we track the eight core OSWorld apps under a 50-step budget for strict
R

R0
alignment, reporting normalized scores, steps, and tokens. For benchmark evolution, 100 lineage-aligned task groups evolve from
R

R0
through
R

R1
R

R4
across five SOTA agents (2,500 paired observations controlling sample drift in total): Kimi-K2.6, Seed-2.1-Pro, and Gemini-3.5-Flash drive evolution, while Qwen-3.7-Plus and GPT-5.5 are strictly held out. For diagnostic evolution, independent boundary probes are generated over the seven
capability dimensions (Section 3.2) for Gemini, Kimi, and Seed.
R

R0
uses native OSWorld tasks and verifiers; evolved rounds use CanonicalState verifiers.
Scoring and Metrics.
Benchmark scores average normalized episode scores to retain partial credit. Diagnostic outcomes separate valid pass (
[
]
[0.99,1]
), partial (
), and fail (
[
]
[0,0.01]
) runs from 50-step censored and confounded/invalid runs; matrix values report task-weighted checkpoint means over eligible clean episodes rather than full-task pass rates or averages of round means (gray cells denote unavailable evidence).
4.1 Evaluations on Evolved Benchmarks
Higher Task Difficulty.
As summarized in Table 2, we conclude the following: (1) The evolved benchmark becomes substantially more demanding. Across all five agents, the macro-average score decreases from 60.6 in
R

R1
to 47.5 in
R

R4
, while the average trajectory length increases from 27.4 to 39.3 steps. (2) Kimi, Qwen, and GPT obtain slightly higher scores in
R

R2
than in
R

R1
; nevertheless, their trajectory lengths increase by 9.5, 4.6, and 5.8 steps, respectively. This indicates that later tasks generally require longer interaction chains, while newly introduced features may align better with the capabilities of particular agents. (3) Difficulty growth is uneven across applications. Chrome remains comparatively easy in later rounds, whereas GIMP, Calc, and Writer exhibit larger score reductions.
(a) Checkpoint distribution
(b) Software profile
(c) Requirement coverage
(d) Requirement alignment
Figure 8: Verifier construction statistics on the Kimi diagnostic benchmark across checkpoint-count distribution, software-specific checkpoint profile, atomic requirement coverage, and checkpoint–requirement alignment (Gemini and Seed in Supplementary Figure 12).
Figure 9: Binary agreement between human judgments and verifier outcomes.
Figure 10: Token composition and API-equivalent cost per successful artifact.
Broader Feature Coverage.
Feature coverage is organized hierarchically from broad feature families, through finer-grained feature categories, to exact executable feature operations within each software. (1) The results in Table 3 also demonstrate a consistent and hierarchical expansion of functional coverage across successive evolution rounds, with steady growth in feature families and categories and a
×
3.65\times
increase in exact feature operations by
R

R4
. (2) These gains appear across all eight applications, indicating that evolution broadens the benchmark as a whole rather than concentrating on a few software domains. Overall, these results confirm that iterative benchmark evolution systematically broadens the functional and operational scope of the benchmark rather than merely rephrasing existing tasks.
Multi-Faceted Task Statistics.
Beyond difficulty and coverage metrics, the evolved tasks exhibit a rich, multi-faceted structure, with detailed statistics shown in Figure 5. (1) The tasks exhibit compound capability demands, with procedure following and target grounding frequently required at moderate-to-high intensities. (2) Capability profiles vary substantially across applications—for example, Calc emphasizes precision control, whereas Chrome and VLC place greater demands on target grounding—demonstrating software-specific rather than templated difficulty. (3) Finally, the suite covers diverse interaction families, spanning clicks, text, keyboard shortcuts, and long-tail operations such as scrolling and dragging.
4.2 Evolved Diagnoses of Specific Agents
Effective and Discriminative Diagnosis.
(1) Figure 2 reveals that our Diagnostic Evolution continually mines the agent’s pass/fail boundary, thereby shifting the original saturated benchmark from near-universal success toward a more informative regime where nuanced diagnosis becomes possible. (2) Our method diagnoses heterogeneous capabilities and distinct software-specific strengths that are typically obscured by aggregate scores. As visualized in Figure 7 and Supplementary Figures 13 and 13, this analysis reveals unique performance signatures for each agent across various diagnostic matrices, such as capability-intensity and software-feature. (3) Successive rounds expand coverage across capability, software, function, and action dimensions. Each round consistently introduces 57–73 new feature leaves, ensuring that our diagnosis grows in breadth and is not merely resampling similar challenges.
Agent-Specific Diagnostic Profiles.
Based on the diagnosis, we construct specific agent profiles. (1) Capability: Gemini is strong in precision control and target grounding, but high-scale consistency remains challenging. (2) Operation: Kimi is reliable on clicking, typing, and navigation, while Seed is more sensitive to dragging, scrolling, and state-dependent controls. (3) Feature: Kimi shows the most consistent feature-level performance, whereas Seed varies more across document and media features. (4) Software: All three agents are more stable in Chrome and VS Code, while GIMP and Thunderbird expose clearer weaknesses.
4.3 Validation of Evolved Verifiers
Trajectory-Level Verifier Agreement.
We manually assess convergent validity on 400 Kimi trajectories across four evolution rounds in Figure 10. Human judgments and checkpoint verifiers agree on 84.0% of runs (Cohen’s
κ
=
\kappa=0.640
), with agreement increasing from 81% to 89%. Continuous scores also show moderate concordance. Audited disagreements mainly arise from incomplete adapter state, partial verifier coverage, and state-field mismatches, highlighting the remaining observability limitations.
Verifier Statistics.
Figure 8 and Supplementary Figure 12 confirm that evolved verifiers stay tightly aligned with growing task contracts rather than collapsing into minimal checks. Across 962 tasks (4.82 checkpoints/task), atomic requirement coverage reaches 92.5% overall—exceeding 85% in nearly all apps, with lower coverage isolated to native-adapter limits (e.g., Thunderbird). Moreover, checkpoint counts track requirement counts along the
y
=
x
y\!=\!x
diagonal (
r
=

r\!=\!0.55\text{--}0.65
), with Partial tasks still grounding 3–7 checkpoints; the independent trajectory audit (Figure 10) further validates behavioral precision.
4.4 Evaluation Reliability and Evolution Efficiency
Evaluation Reliability.
Under live-VM budget and native observability limits, cross-round and cross-agent comparisons remain fair and discriminative: (1) Out-of-cohort generalization: held-out Qwen (
−
) and GPT (
−
) match the cohort’s difficulty progression without driving evolution. (2) Calibrated co-evolution: Keep/Modify inheritance, isolated PASS-state solvability gates, rising human agreement (
81\%
to
89\%
), verifier-independent
×
2\times
step, and
×
2\text{--}3.5\times
token growth rule out verifier drift. (3) Partial-verifier symmetry: retaining sound Partial verifiers preserves hard-to-inspect apps while applying identical checks across all agents without artificial score deflation. (4) Structured discrimination: while low
R

R4
pass rates (

13\text{--}19\%
) narrow the macro spread, continuous scores lift boundary informativeness (
+
+20.8
pp to
) and expose

20\text{--}37
pp per-app rank reversals masked by scalar means.
Evolution Efficiency.
In Figure 10, we measure the token usage and API-equivalent cost of successful task and verifier evolution runs, aggregated across rounds for three diagnostic agents and the multi-agent benchmark. Costs are estimated from cached input, uncached input, and output tokens using GPT-5.5 API rates. Verifier evolution exhibits stable costs across agents, while benchmark task evolution is more expensive due to its larger shared context, indicating that context construction—not verifier generation—is the primary efficiency bottleneck.
5 Conclusion
We present CUA-SEE, a closed-loop evaluation framework that co-evolves tasks and executable verifiers from computer-use agent trajectories. Benchmark evolution expands difficulty and coverage, diagnostic evolution probes agent-conditional capability boundaries, and verifier evolution grounds changing requirements in audited checkpoints. Experiments across agents, applications, and rounds show that adaptive evaluation remains informative beyond static benchmarks while producing attributable capability evidence. These results establish evolving evaluation as a practical counterpart to increasingly capable, self-evolving agents.
LLM Usage Statement
Large language models were used during this project for manuscript language polishing, figure and layout drafting, and AI-assisted software engineering (“vibe coding”) of evaluation, data-processing, and visualization scripts. In addition, LLM and VLM inference APIs serve as core runtime components within the CUA-SEE synthesis pipeline and the evaluated computer-use agent rollouts, as detailed in Section 3 and Appendix B.2. All methodological designs, code implementations, experimental results, and scientific claims were inspected and verified by the authors, who take full responsibility for the contents of this paper.