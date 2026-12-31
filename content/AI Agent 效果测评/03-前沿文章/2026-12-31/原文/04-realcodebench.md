# 原文存档｜RealCodeBench: Bridging the Gap Between Coding Agent Benchmarks and Real-World Experience

> 来源：arXiv:2612.46964v1（cs.CL）　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.46964
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Strong performance on static, final-state coding benchmarks does not guarantee reliable real-world assistance, where requirements and environments evolve across turns and intermediate failures can require supervision and rework. We introduce RealCodeBench, an interactive benchmark of 100 multi-turn scenarios reconstructed from recorded contributor–agent sessions. These scenarios jointly model engineering tasks, evolving user interactions, and execution environments with external dependencies and dynamic events. Through scope-aware evaluation, RealCodeBench verifies each turn only against the requirements disclosed and still active at that point, distinguishing cross-turn regressions from changes in user intent and penalizing intermediate failures with a Lifecycle Score. Evaluating nine coding agents shows that even the highest-success agent (GPT-6.2 Sol) satisfies every requirement in only 22% of scenarios despite a mean Final Score of 88.81 out of 100. Our analysis highlights violated constraints, stale state, and cross-turn regressions as key failure modes.
1 Introduction
Coding-agent benchmarks have expanded from isolated function synthesis (Chen et al., 2021) to repository-level issue resolution (Jimenez et al., 2024; Deng et al., 2026b) and long-horizon engineering tasks (Ding et al., 2026; Huang et al., 2026b). Yet success on these benchmarks does not necessarily translate into reliable assistance in real engineering workflows (Mozannar et al., 2025; Slinko et al., 2026; Cuadron and Gupta, 2026). Consider an agent tasked with migrating an orders API (Figure 1). The migration passes its tests in a static, single-turn setting. In a dynamic multi-turn session, however, a schema update and a follow-up request to preserve backward compatibility expose a failure affecting v1 clients, leaving the engineer to inspect intermediate outputs and intervene to resolve it. This gap raises a central question: how reliably do coding agents satisfy evolving requirements in realistic engineering workflows, and what intermediate failures and supervision demands are obscured by final-state evaluation?

Figure 1: Illustrative example. In a static single-turn setting, the migrated orders API passes its tests. In a dynamic multi-turn setting, v1 client requests fail after a schema update despite the user’s follow-up instruction to preserve compatibility.
Answering this question is difficult because existing benchmarks suffer from two core limitations. First, they often simplify the interplay among engineering tasks, users, and execution environments. In real engineering sessions, users reveal requirements incrementally, switch between unresolved intents, and revise or withdraw earlier decisions, reshaping task constraints over time (Baumann et al., 2026; Chang et al., 2026). Meanwhile, changes to workspaces, external dependencies, or running services can invalidate prior assumptions, alter completion conditions, and prompt further user feedback. Although recent benchmarks introduce interactive users (Wu et al., 2026a), external services (Yang et al., 2026), or dynamic environments (Huang et al., 2026a), few combine evolving user intent, external dependencies, and workspace or runtime changes within a single session (Table 1).
Second, conventional evaluation protocols obscure intermediate delivery quality (Orlanski et al., 2026; Zeng et al., 2026) and the resulting supervision and rework burden. Two agents can pass the same final checks even though one satisfies active requirements cleanly and preserves prior constraints, while the other regresses on earlier functionality and requires repeated corrective iterations. Raw turn counts conflate normal progression on newly disclosed requirements with avoidable rework, while counts of corrective user interventions (Wu et al., 2026a) still reveal neither which requirements failed nor whether earlier work regressed. Even per-turn evaluation (Shen et al., 2026; Wu et al., 2026b) must select applicable criteria dynamically based on what has actually been disclosed along an interleaved trajectory. In particular, undisclosed requirements must not penalize earlier turns, superseded or withdrawn ones must stop binding later turns, and previously disclosed constraints may remain active even when the session shifts to another intent.
To address these limitations, we introduce RealCodeBench, a benchmark and evaluation framework for coding agents in evolving engineering workflows. RealCodeBench reconstructs 100 multi-turn scenarios from recorded contributor–agent engineering sessions, organized around a three-axis taxonomy of engineering tasks, user interactions, and execution environments (Figure 2). Each scenario runs in a containerized workspace with its required external dependencies, while an evaluation controller coordinates incremental requirement disclosure, triggers dynamic environment events where specified, and records a checkpoint after every agent turn. At its core is scope-aware evaluation: each checkpoint is verified only against the requirements disclosed to the agent and still in effect at that turn. As requirements are clarified, revised, or withdrawn, the applicable criteria update accordingly, separating regressions on unchanged constraints from adaptation to changing intent. A lifecycle score further penalizes incomplete intermediate deliveries to capture supervision and rework overhead.
Evaluating nine coding agents on RealCodeBench shows that strong final scores drop noticeably under lifecycle scoring and mask low full-scenario success. Failed checkpoints reveal violated constraints and stale state as requirements and environments evolve. Even runs that succeed without user corrections can hide cross-turn regressions missed by both final-state checks and feedback counts. Finally, varying reasoning effort on DeepSeek-V4.1-Flash-1214 shows that enabling reasoning reduces both intermediate failures and corrective feedback, whereas scaling reasoning compute further yields diminishing or negative returns in supervision.
In summary, our main contributions are as follows:
•	• Taxonomy and benchmark suite. We introduce a three-axis scenario taxonomy grounded in real-world human–agent sessions and curate 100 multi-turn scenarios spanning diverse engineering tasks, evolving user interactions, realistic workspaces, external dependencies, and dynamic events, including 79 responsive scenarios driven by simulated users and 21 scripted scenarios.

•	• Interactive and scope-aware evaluation. We build an evaluation framework that pairs interactive multi-turn execution with isolated per-turn checkpoint verification under dynamic requirement scopes, enabling cross-turn regression tracking and lifecycle scoring of intermediate delivery quality.

•	• Empirical evaluation and insights. We evaluate nine coding agents on RealCodeBench, showing that realistic evolving requirements and environments expose violated constraints, stale state, and cross-turn regressions.

2 Related Work
Table 1: Comparison of RealCodeBench with existing multi-turn coding benchmarks across task count, user interaction, execution environments, and evaluation protocols. Under Profile, Fixed shares one profile, Assigned draws from a predefined set, and Session derives profiles from recorded sessions. Both denotes support for scripted and responsive follow-ups. Under Changes, Add introduces new requirements, whereas Revise also modifies or withdraws prior ones. External dependencies include off-the-shelf services such as databases or caches (Std.) and task-specific APIs or simulated tools (Custom). WS and RT denote mid-session external changes to the workspace and runtime environment, respectively. Timing specifies when primary evaluation runs, where Stage denotes milestone checkpoints across multiple turns and Per turn evaluates after every agent turn. “–” indicates absence from published documentation and artifacts, and “NR” indicates details not reported for benchmarks not yet publicly released.
Benchmark
Tasks
User interaction
Environment
Evaluation

Profile
Follow-up
Changes
Dependencies
Events
Verifier
Timing
Authored or synthetic tasks
EvoCode-Bench (Shen et al., 2026)
Scripted
Revise
Test
Per turn
StaminaBench (Sobal et al., 2026)
Scripted
Revise
Test
Per turn
MACBench (Gui et al., 2026)
Scripted
Revise
Test + Rubric
Final
Benchmark- or issue-derived tasks
Ambig-SWE (Vijayvargiya et al., 2026)
Responsive
Test
Final
Dialogue SWE-Bench (King and Flanigan, 2026)
Assigned
Responsive
Test
Final
SWE-Interact (Raghavendra et al., 2026)
Fixed
Responsive
Add
Test + Rubric
Final
PersonaCodeBench Lite (Wang et al., 2026)
Assigned
Both
Add
Std.
Test + Rubric
Final
SWE-Touch (Tan et al., 2026)
Fixed
Responsive
WS
Test
Final
SWE-Shift (Huang et al., 2026a)
Scripted
Revise
WS + RT
Test
Final
SWE-Journey (Deng et al., 2026a)
Assigned
Responsive
Revise
Std.
Test
Stage + Final
FeatureLoop (Feng et al., 2026)
Responsive
Add
NR
Test
Stage + Final
UserSWE (Wu et al., 2026b)
Assigned
Responsive
Add
NR
Test + Rubric
Per turn
Session-derived tasks
SWE-Together (Wu et al., 2026a)
Session
Responsive
Revise
Rubric
Final
SWE-WhatIf (Kim et al., 2026)
Session
Responsive
Add
Rubric
Final
GameOpt (Chen et al., 2026)
Scripted
Add
Rubric
Final
RealCodeBench (ours)
Session
Both
Revise
Std. + Custom
WS + RT
Rubric
Per turn
Interactive coding and evolving intent.
Repository-level benchmarks typically present agents with a fixed task specification (Jimenez et al., 2024; Deng et al., 2026b; Ding et al., 2026), and recent work draws on real developer–agent interactions (Baumann et al., 2026) to construct executable tasks specified by a single upfront request (Jha et al., 2026; Lu et al., 2026). Multi-turn benchmarks differ in how their tasks and interactions are constructed (Table 1): some use authored or synthetic task sequences (Sobal et al., 2026; Gui et al., 2026), others extend existing benchmarks or repository issues with simulated users (Vijayvargiya et al., 2026; Raghavendra et al., 2026), and a growing body of work reconstructs interactions from recorded coding sessions (Chen et al., 2026). Closest to our work among session-derived suites, SWE-Together reconstructs real sessions with a responsive user simulator (Wu et al., 2026a), while SWE-WhatIf models real user intent and tracks intent satisfaction throughout the interaction to guide simulated user responses, yet computes its task success metric from the final state (Kim et al., 2026). RealCodeBench links the evolution of user intent to the evolution of evaluation criteria. As users switch between intents and clarify, revise, or withdraw requirements, the benchmark updates the scope of verification at each delivery checkpoint.
Execution environments.
Beyond changes in user intent, real engineering sessions also involve external services and evolving workspaces, whereas most multi-turn coding benchmarks run inside static, self-contained repositories. Recent efforts introduce standard off-the-shelf services such as databases (Wang et al., 2026; Deng et al., 2026a), or add dynamic state changes: SWE-Touch injects concurrent user code edits (Tan et al., 2026), SWE-Shift applies workspace and runtime perturbations from saved states (Huang et al., 2026a), and Switch-SWE interleaves tasks across separate repository checkouts (Chang et al., 2026). RealCodeBench combines external dependencies and dynamic environment changes within a single evolving user–agent session: tasks pair initial workspaces with both standard services and custom dependencies such as task-specific APIs and simulated tools, while controller-managed workspace and runtime events are triggered according to scenario rules.
Process-level evaluation and user effort.
The RealHumanEval study finds that gains on coding benchmarks do not translate proportionally into programmer productivity (Mozannar et al., 2025), motivating evaluation beyond task correctness alone. More recently, SWE-Together pairs final repository correctness with counts of corrective user interventions (Wu et al., 2026a). However, intervention counts alone reveal little about which requirements remain unmet, whether previously completed work has regressed, or how much corrective work is needed. Among benchmarks that assess intermediate deliveries, EvoCode-Bench and FeatureLoop execute cumulative checks to test whether agents preserve earlier functionality as requirements evolve (Shen et al., 2026; Feng et al., 2026), while UserSWE combines per-turn test execution with model-based adjudication (Wu et al., 2026b). RealCodeBench builds on this direction by evaluating each delivery against the requirements disclosed to the agent and still in effect at that turn. Comparing isolated workspace snapshots under the same applicable criteria distinguishes regressions from changes in user intent, while its lifecycle score penalizes incomplete intermediate deliveries to reflect supervision and rework overhead.
3 RealCodeBench
RealCodeBench comprises 100 multi-turn scenarios reconstructed from recorded contributor–agent engineering sessions. We first introduce the three-axis scenario taxonomy (Figure 2), then describe benchmark construction, user–agent interaction, and rubric-based verification (Figure 3), and finally summarize benchmark statistics.
3.1 Scenario Taxonomy
Each RealCodeBench scenario is characterized along three complementary axes (Figure 2). The engineering task specifies what the agent is expected to accomplish, the user and interaction axis captures how requirements become observable and evolve across turns, and the execution environment defines the heterogeneous and dynamic conditions under which the agent operates.
Figure 2: The RealCodeBench scenario taxonomy for real-world human–agent coding trajectories. Each scenario consists of an engineering task, a user–agent interaction, and an execution environment. (a) Six dimensions describe engineering task coverage; the example sentence illustrates one task. (b) User goals, preferences, and background are not directly observable: as requirements are revealed incrementally across turns, the agent only sees information expressed through requests, clarifications, and feedback. The schematic timeline illustrates interleaved intents, where a requirement may be revised (
A
→
A
′
\mathrm{A}\rightarrow\mathrm{A}^{\prime}
), revisited after intervening turns, or withdrawn (
×
\times
). (c) The execution environment comprises initial workspaces, external dependencies, and dynamic events occurring during the interaction.
Engineering task.
To characterize the breadth of engineering work covered by RealCodeBench, we describe each task along six dimensions (Figure 2a): the agent assumes specific engineering roles, works on development platforms, where stated, and performs engineering activities to produce deliverables for target application domains and runtime platforms.
User and interaction.
RealCodeBench separates latent user state—undisclosed requirements, background, preferences, and inspection habits—from observable interaction (Figure 2b): the agent observes the user’s latent state only through what the user communicates in requests, clarifications, revisions, and feedback. User intents may interleave across turns: a user can introduce a new request before an earlier one is resolved and revisit the earlier request several turns later. A shift in conversational focus does not by itself deactivate earlier requirements. Individual requirements may also be clarified, revised, or withdrawn. Tracking each requirement’s disclosure and lifecycle state allows downstream verification to distinguish failures to retain active constraints from adaptation to newly disclosed or revised requirements.
Execution environment.
The execution environment comprises three components (Figure 2c). First, initial workspaces range from empty directories to multi-file repositories and multi-machine or cross-platform setups. Second, external dependencies span both standard services—such as databases, caches, and message brokers—and custom task-specific APIs or simulated tools. Third, dynamic events alter task inputs, workspace files, upstream resources, or running services during the session. Such changes can invalidate earlier assumptions and require the agent to adapt its solution.
3.2 Benchmark Construction
Figure 3a outlines our human–agent collaborative construction workflow, in which agents assist with screening, extraction, and drafting while human reviewers and annotators make all retention, requirement, and rubric decisions to turn recorded sessions into executable task packages.

Figure 3: The RealCodeBench construction and evaluation pipeline. (a) Drawing on real engineering experience, contributors design tasks with AI assistance, preserve initial workspaces, and record their interaction trajectories with a coding agent; reviewers select the 100 retained scenarios, and annotators extract requirements, write rubrics, and, for responsive scenarios, derive user profiles to assemble each executable task package. (b) In responsive scenarios, the simulated user and coding agent interact while the evaluation controller manages requirement disclosure, triggers dynamic events, and records traces, capturing a snapshot of the session history and workspace state after every agent turn. (c) For each snapshot, the rubric selector retrieves criteria for active requirements, the verification agent evaluates them, and the scorer computes metrics from the verdicts. The three-turn sequence in (b) and table in (c) form an illustrative example: checking only the final snapshot would miss the Turn 2 regression.
Session recording and review.
We recruited 40 contributors spanning diverse technical backgrounds and experience levels, from novices to experienced engineers. Drawing on their own workflows, contributors designed realistic tasks with AI assistance, prepared initial workspaces, and carried out multi-turn sessions with a coding agent on those workspaces. In total, contributors submitted 400 candidate tasks, each comprising an initial workspace and its complete interaction session. A team of ten reviewers then conducted agent-assisted audits of the candidates, filtering out tasks that were trivial or duplicative, lacked engineering value, or could not be reliably verified or packaged into an executable environment, while balancing diversity across the retained set. This review retained 100 scenarios—79 responsive scenarios and 21 scripted multi-turn scenarios capturing hands-off, non-reactive workflows.
Requirement extraction and disclosure rules.
Ten annotators, supported by extraction agents, decompose each retained session into independently assessable atomic requirements anchored to verbatim user messages. Annotators link clarifications to the original requirement and record revisions either as new requirements that supersede earlier ones or as updated criteria replacing superseded criteria within the same requirement. They group introductions, clarifications, revisions, and withdrawals into ordered disclosure batches by source turn, preserving the original excerpts and attachments. A requirement can block a later batch only if annotators confirm a dependency and the requirement’s last mention precedes the batch’s source turn. For example, if a user raises
A
\mathrm{A}
, requests
B
\mathrm{B}
, and later clarifies
A
\mathrm{A}
, the agent can receive
B
\mathrm{B}
while
A
\mathrm{A}
is still pending.
Rubrics and user profiles.
Each atomic requirement is paired with an agent-generated rubric calibrated against positive and negative cases and verified by human annotators. The rubric specifies what to inspect—the agent reply, workspace state, or both—together with the evidence needed for each criterion, when it applies, and the importance of the requirement. For the 79 responsive scenarios, annotators additionally derive and verify a grounded user profile from the recorded session across three components: situational background capturing identity, known context, and available resources at task start; communication style reflecting language and phrasing habits; and inspection behavior describing how the user verifies outputs and formulates follow-up feedback. Profile statements are audited against source-session evidence to remove undisclosed requirements and avoid introducing extra scoring obligations. By contrast, the 21 scripted scenarios capture hands-off, non-reactive users by packaging fixed follow-up messages directly from the source sessions alongside reviewed rubrics, rather than instantiating an adaptive simulator profile.
Environment and task packages.
To ensure reproducibility, we package each scenario’s initial workspace and external dependencies into a containerized execution environment. Mid-session file deliveries and dynamic environment events identified in the source sessions are encoded as turn- or intent-bound controller rules. Together with the disclosure rules, rubrics, and, for responsive scenarios, user profiles, these environment specifications form an executable task package (Figure 3a) that configures the evaluation controller, coding agent, verification agent, and, in responsive scenarios, simulated user.
3.3 User–Agent Interaction
Figure 3b illustrates the interactive execution loop. Each run starts from the task package’s initialized workspace and external services, and the coding agent can access only this environment and delivered messages—never undisclosed requirements, user profiles, or rubrics. Both modes share the same execution framework: responsive scenarios pair a profile-grounded simulated user with the evaluation controller for adaptive dialogue, whereas scripted scenarios dispatch fixed follow-up messages verbatim across turns.
Simulated user and evaluation controller.
After each agent turn in responsive scenarios, the simulated user verifies the delivery according to its profile and decides whether to accept progress, answer questions, or give feedback. Based on this decision, the evaluation controller enforces the disclosure rules, releasing eligible batches with outgoing messages and logging deliveries. Corrective feedback per requirement is bounded so early failures cannot indefinitely block later batches, while unresolved active requirements remain subject to evaluation. A responsive session ends once all batches are delivered and every active requirement is either accepted or has exhausted its feedback budget; scripted sessions end after the final follow-up receives a reply. The simulated user’s judgments guide the dialogue. A separate verification agent scores the saved checkpoints offline.
Dynamic environment events.
The evaluation controller also triggers dynamic environment events according to the scenario’s turn- or intent-bound rules. These events cover adding or updating files, changing configurations or permissions, pushing database or upstream Git updates, and starting, restarting, or stopping services. In responsive scenarios, whenever an event occurs, the controller notifies the simulated user of what changed without exposing private scenario details, enabling it to adapt subsequent requests and feedback accordingly.
Per-turn snapshots and active scope.
Immediately after each agent turn—before any subsequent environment events or user message—the framework saves an immutable checkpoint snapshot of the workspace, relevant external-service state, and conversation history alongside the controller’s delivery record. This pairing preserves the exact information needed to reconstruct the active scope during offline verification. In Figure 3b–c, adding CSV import on Turn 2 causes the XLSX importer to skip a row. The agent fixes the regression on Turn 3, so a final check alone would miss it.
3.4 Verification and Scoring
We restore each saved checkpoint in an isolated sandbox for offline verification (Figure 3c). The rubric selector identifies applicable criteria from the delivery record and conversation history. Requirements and clarifications take effect upon delivery. Once the user revises or withdraws a requirement or criterion, we stop evaluating the superseded or withdrawn check on subsequent turns, while retaining its last applicable check before expiry for final credit. The verification agent inspects the coding agent’s reply, workspace state, and runtime outputs as required by the rubric. It returns a verdict and supporting evidence for each applicable criterion. Appendix summarizes the prompts and decision rules for the simulated user, rubric selector, and verification agent.
Requirement scoring.
We assign each requirement an importance weight of
, or
. At each checkpoint, a requirement scores
if all applicable criteria in its rubric pass and
otherwise. We skip the requirement if none of its criteria apply.

Figure 4: Benchmark statistics for 100 RealCodeBench scenarios. A scenario can count toward multiple categories. Appendix A provides definitions and full distributions.
Final and lifecycle scores.
A requirement earns a final score
F
F
of
if every criterion passes its last applicable check and
otherwise. These checks can occur on different turns.
Let
m
m
be the number of times the requirement fails before its last evaluated checkpoint. We count one failure per checkpoint, even if several criteria fail. As a proxy for supervision and rework, the lifecycle score discounts
F
F
for these failures.

S
λ
=
F
+
λ

m
λ
≥
S_{\lambda}=\frac{F}{1+\lambda m},\qquad\lambda\geq 0.

We use
λ
=
\lambda=1
by default. Setting
λ
=
\lambda=0
recovers
F
F
. In Figure 3c, one of the two XLSX criteria fails on Turn 2. The requirement scores
across the three turns, giving a final score of
and a lifecycle score of
Retention and recovery.
Zero final credit implies zero lifecycle credit, even if the requirement was once fully satisfied. We record a regression when a criterion passes and later fails while the same requirement remains active. A criterion is eligible if another applicable check follows its first pass. We count each eligible criterion once per run. Of the
N
N
eligible criteria,
R
R
regress and
C
C
of those pass their final applicable check.

Retention
=
N
−
R
N
Recovery
=
C
R
\mathrm{Retention}=\frac{N-R}{N},\qquad\mathrm{Recovery}=\frac{C}{R}.

Score aggregation.
For each scenario, we compute the importance-weighted means of the requirements’ final and lifecycle scores. We average these scores equally across scenarios to obtain Final Score and Lifecycle Score. Success Rate is the percentage of scenarios in which every requirement earns full final credit.
We pool
N
N
R
R
, and
C
C
across runs to compute Retention and Recovery. For regression rates, we include only requirements and runs containing at least one criterion counted in
N
N
. At each level, we report the fraction with at least one regression.
3.5 Benchmark Statistics
Figure 4 characterizes how engineering tasks and user oversight vary across the 100 RealCodeBench scenarios, and how requirements and execution environments evolve within individual sessions. Tasks span 16 engineering roles grouped into 6 role families, 8 application domains, and 5 runtime platforms, with a median of 5 activities per scenario. In 85% of scenarios, agents must produce multiple types of deliverables (Figure 4a). Half the scenarios involve domain or product users. Oversight ranges from hands-off scripted sessions to source-code inspection (Figure 4b).
Sessions have a median of 13 planned user turns and 20 atomic requirements, with 2,263 requirements and 4,788 rubric criteria in total. Users may clarify, revise, or withdraw requirements as work progresses. In 95 scenarios, they revisit an earlier requirement after discussing another (Figure 4c). Agents work with existing repositories in 74 scenarios and external dependencies in 40. Of the 64 scenarios with dynamic events, 41 involve changes to workspace or service state (Figure 4d). Together, these variations challenge agents to adapt to evolving conditions while preserving previously established constraints that remain active.
4 Experiments
Table 2: Performance on RealCodeBench. Bold denotes the highest value in each column.
Coding Agent
Responsive (79)
Scripted (21)
Overall (100)
Final
Lifecycle
Success (%)
Final
Lifecycle
Success (%)
Final
Lifecycle
Success (%)
GPT-6.2 Sol
Gemini 4 Neon
Kimi K3.2 Flash
DeepSeek-V4.1-Flash-1214
Hy4.1-Flash
MiniMax-M4
GLM-5.4
DeepSeek-V4-Flash-0731
Qwen4-35B-A3B
4.1 Experimental Setup
Models.
We evaluate nine frontier language models as coding agents on RealCodeBench. The models are Gemini 4 Neon (Google DeepMind, 2026), GPT-6.2 Sol (OpenAI, 2026a), DeepSeek-V4-Flash-0731 (DeepSeek-AI, 2026a), DeepSeek-V4.1-Flash-1214 (DeepSeek-AI, 2026b), GLM-5.4 (GLM-5 Team, 2026), Hy4.1-Flash (Tencent Hy Team, 2026), Kimi K3.2 Flash (Moonshot AI, 2026), MiniMax-M4 (MiniMax, 2026), and Qwen4-35B-A3B (Qwen Team, 2026). We use DeepSeek-V4.1-Flash-1214 as both the simulated user and the verification agent.
Implementation details.
All nine coding agents run in Claude Code. Each sandbox has 8 vCPUs and 16 GiB of RAM by default, with a 24-hour timeout for the coding agent. In the main evaluation, we set reasoning effort to high for Gemini 4 Neon and GPT-6.2 Sol and to max for the other seven agents. We use high for the simulated user and low for the verification agent. We set the temperature to
and top-
p
p
to
. The simulated user can provide up to five corrective feedback rounds per requirement, and its observation tools are scoped to the user profile (Figure 4b).
Metrics.
Our primary metric, Success Rate, measures how often an agent satisfies every requirement in a scenario. Final Score measures the share of requirements passing their last applicable check, weighted by importance. Lifecycle Score discounts that credit for earlier failures.
4.2 Main Results
Across the nine coding agents, overall Success Rate ranges from 2% to 22% (Table 2). Even the top-performing agent, GPT-6.2 Sol, reaches a Final Score of 88.81 but completes only 22% of scenarios. On responsive scenarios, it uses the fewest output tokens per session while receiving more corrective feedback rounds than the next two strongest agents, Gemini 4 Neon and Kimi K3.2 Flash, showing that higher success rates do not necessarily entail fewer user corrections (Table , Appendix ). For every agent, Lifecycle Score falls 4.8 to 6.9 points below Final Score, indicating intermediate failures before final delivery. In 87 scenarios, each requirement earns full final credit in at least one of the nine runs, yet in only 42 of those scenarios does any single agent satisfy all requirements in the same run. That number drops to 23 when the agent must also pass every intermediate check. Together, these results expose a wide gap between solving individual requirements, satisfying them jointly, and preserving correctness as a session evolves.
4.3 User Simulator Reliability
An LLM-based simulated user can affect evaluation reliability and fairness by adding extra requirements, giving ill-timed feedback, or ending a session prematurely. We audit its behavior on 50 trajectories sampled from 25 responsive scenarios across all nine coding agents along three dimensions (Table 3). Using GPT-6.3 Astra (OpenAI, 2026b) at xhigh reasoning effort, each turn is judged solely from evidence visible to the simulated user, withholding the coding agent’s identity and scores. Appendix details the sampling protocol, bootstrap confidence intervals, and repeated-review intra-model consistency checks.
Table 3: User simulator reliability on 50 trajectories.
Dimension
Measure
Count (
n
/
N
n/N
Rate (%)
Requirement fidelity
In-scope items
465/502
In-scope messages
144/168
Justified decisions
Follow-up
147/165
Advance
733/744
End session
38/47
Overall
918/956
Communication style
Full alignment
27/130
Partial alignment
102/130
Poor alignment
1/130
At least partial
129/130
Requirement fidelity.
We test whether the simulated user’s free-form generated messages stay grounded in active requirements by decomposing each message into individual requests, constraints, or permissions. An item is in scope if it follows from active requirements or clarifies a detail without changing the task or granting new permissions, and a message is in scope only if all its items are. Across 168 messages containing 502 items, 92.63% of items and 85.71% of messages stayed within scope; the remaining out-of-scope items mostly added extra implementation requirements or constraints.
Interaction decisions.
After each coding agent reply, the simulated user chooses to send a follow-up for an unresolved issue, advance to the next disclosure batch once its prerequisites are met, or end the session once all batches are delivered and active requirements are complete or have exhausted their feedback budget. Judging each decision from turn-visible evidence across 956 audited decisions, the 96.03% overall justified rate is driven largely by batch advances at 98.52%, whereas follow-ups reach 89.09% and session endings drop to 80.85%. The simulated user is thus more reliable at advancing the interaction than at verifying whether all accumulated requirements are satisfied. In 8 of the 9 unjustified endings, it accepted delivery prematurely, consistent with the difficulty of tracking accumulated requirements across turns.
Communication style.
When a generated message has a counterpart with a similar purpose in the scenario’s recorded session, we compare the two along wording, directness, and detail. Across the 130 of 168 generated messages with such a counterpart, 78.46% were rated as partial alignment, 20.77% as full alignment, and 0.77% as poor alignment, showing that the simulated user consistently preserves the original user’s communication style.
Overall, the simulated user reliably maintains requirement scope, advances batches, and preserves user communication style, with premature session endings as the main remaining error mode.
4.4 Verification Reliability
A criterion’s last applicable check affects final credit, while earlier checks can affect lifecycle credit. We assess agreement separately at these two stages.
For each of the nine coding agents, we randomly sampled 10 checks at each stage, comprising five passes and five failures. This yielded 90 intermediate checks and 90 final checks, for a total of 180. We asked GPT-6.3 Astra with xhigh reasoning effort to apply the original rubric to the archived dialogue, tool traces, and test outputs. We withheld the agent’s identity and the verification agent’s verdict.
Table 4: Agreement (%) by verification agent verdict and checkpoint stage. Final denotes each criterion’s last applicable check, which may precede the end of the session. Intermediate denotes earlier checks of the same criterion.
Verdict
Intermediate
Final
Both stages
Pass
Fail
Overall
The two models agreed on 93.33% of final checks and 85.56% of intermediate checks (Table 4). Of the 19 disagreements, 12 concerned whether a criterion passed. The other seven concerned whether it applied. All seven came from one scenario in which GPT-6.3 Astra judged that the user had yet to authorize the change. The overall agreement of 89.44% gives equal weight to passes and failures at each stage.
5 Analysis
5.1 Failure Modes in Real-World Workflows
We qualitatively inspected representative failed checkpoints to understand why coding agents fail when requirements evolve, work spans multiple machines, or the environment changes mid-session.
Evolving requirements.
When requirements evolve mid-session, coding agents can err in two opposite directions: acting before authorization is granted, or continuing to enforce rules that have already been superseded. In a staged migration where the user asked to review two special cases before authorizing changes to 18 other entry points, an agent edited all 18 before the review was complete. Conversely, when a user switched to a new quota-based allocation mode, an agent retained earlier per-slot locks, preventing the new quotas from taking effect. These opposite errors reflect a shared difficulty in tracking the currently active requirement and authorization scope.
Multi-machine workflows.
In cross-host tasks, agents can conflate local verification with remote readiness. In a distributed benchmarking task, an agent verified its scripts locally but failed to deploy the required timing module to the remote compute node, causing execution to fail on the target host and exposing the difficulty of tracking execution state across separate machines.
Dynamic events.
Facing external environment updates, agent-written code can embed an implicit assumption that external state remains static. Initially working logic then breaks once the environment changes, a class of failure that static environments cannot test. After an external process registered a component, an agent’s UI code failed to reload the updated state on Rescan and continued to offer the already registered component for import. In another task, after an upstream data refresh arrived, an agent’s dashboard validation logic still checked new reports against the stale previous batch and erroneously rejected a valid report.
Taken together, these three failure modes point to a common challenge: keeping both an agent’s actions and its generated code aligned with what is currently required, authorized, and true across evolving workflows.
Figure 5: Regressions in successful runs and retention across coding agents. (a) Regressions occurred in 35 of 72 eligible successful runs, including half of the 42 successful responsive runs with no corrective feedback. (b) Agents with higher Success Rate tend to retain a larger share of previously satisfied criteria.
5.2 Cross-Turn Regressions and Requirement Retention
A perfect final score cannot distinguish between maintaining a working solution and recovering from an earlier regression. Across the nine agents, 72 of the 74 successful runs include a criterion checked again after its first pass, and 48.61% of these runs experience a pass–fail–pass sequence (Figure 5a). Counting corrective user feedback does not close this gap either: among the 42 successful responsive runs that received no corrective feedback, exactly half, or 21 runs, still experienced at least one cross-turn regression.
A Gemini 4 Neon run on a live captioning task illustrates how a regression can arise and recover without user intervention. After passing all two-stream captioning trials at Turn 2, adding word-level timestamps at Turn 3 introduced a database deadlock that dropped captions from one stream during verification, while the simulated user never flagged the issue. Two turns later, while testing three streams, the agent spotted the deadlock in its own logs, revised the transaction logic with retries, and restored all two-stream trials to passing.
Beyond individual trajectories, preserving earlier work is closely tied to overall task success across coding agents. Across the nine agents, higher Success Rate aligns strongly with higher Retention (Spearman’s
ρ
=
\rho=0.89
, Figure 5b) and lower requirement-level regression rates (
ρ
=
−
\rho=-0.95
). Because both final-state outcomes and corrective feedback counts can miss intermediate regressions that recover on their own, independent per-turn, scope-aware verification is essential to surface hidden reliability gaps.
Figure 6: Reasoning effort sweep for DeepSeek-V4.1-Flash-1214: low effort draws the fewest corrections, while task success peaks at high effort. (a) Bars count matched criteria with intermediate failures. All 1,874 matched criteria were checked at least twice and passed their last applicable check at each of the five effort levels. (b) First and subsequent corrective messages across 79 responsive sessions. (c) Scores and success rates across all 100 scenarios (left) and mean output per responsive session (right).
5.3 Diminishing Returns of Reasoning Effort
To examine whether additional test-time reasoning steadily improves multi-turn reliability and reduces user supervision, we evaluate DeepSeek-V4.1-Flash-1214 across five reasoning effort levels with one run per scenario (Figure 6). The main gains come from enabling reasoning: moving from none to low raises Final Score by nearly 10 points and Lifecycle Score by more than 12. From low to max, mean output per responsive session nearly doubles, while Final Score and Lifecycle Score each vary by less than one point. In this sweep, Success Rate peaks at 13% at high effort and drops to 6% at max even as small gains on partially solved scenarios slightly raise mean Final Score; at max, the agent misses just one or two requirements in 10 of the 13 scenarios solved at high effort.
Fewer intermediate failures at low effort.
To hold final outcomes fixed, we compare the 1,874 matched criteria that pass their last applicable check at all five settings and have at least one earlier check in each run. Intermediate failures drop from 266 with reasoning disabled to 146 at low effort and remain comparable at 153 at max (Figure 6a), a mean scenario-level reduction of 7.10 percentage points from none to low versus a 0.12-point change from low to max (Appendix ). Despite these similar totals, only 42 criteria fail an earlier check at both low and max.
The role of follow-up corrections.
Moving from none to low more than halves the number of corrective messages while increasing mean output by only 6.6% (Figure 6b–c). Nearly four-fifths of this reduction comes from fewer follow-up corrections within sessions. This pattern reverses at higher effort. At max, slightly fewer sessions receive a correction than at low, yet follow-up corrections more than double, from 20 to 48.
6 Conclusion
We introduced RealCodeBench, an interactive benchmark of 100 multi-turn scenarios with scope-aware per-turn evaluation and lifecycle scoring. Evaluating nine coding agents shows that strong final scores still fall short of reliable end-to-end delivery: even the highest-success agent satisfies every requirement in only 22% of scenarios, with failures exposing violated constraints, stale state, and cross-turn regressions even in runs that succeed without user corrections. Moreover, in our reasoning-effort sweep on DeepSeek-V4.1-Flash-1214, enabling reasoning reduces intermediate failures and corrective feedback, whereas scaling reasoning compute further yields diminishing or negative returns in supervision. Together, these findings show that building reliable real-world coding agents requires not only stronger single-turn problem solving or more test-time compute, but also sustained constraint adherence and state consistency as requirements and environments evolve.
Limitations and future work.
While RealCodeBench captures richer dynamics than static coding benchmarks, three limitations remain. First, our 100 scenarios and LLM-based simulated users focus on single-session, single-developer workflows. Second, even human-reviewed rubrics can omit subtle edge cases, and the verification agent can misjudge whether a criterion was met. Third, the lifecycle score counts intermediate failures as an offline proxy for supervision and rework rather than measuring human effort directly. Future work could validate this proxy through live developer studies tracking review time and cognitive load, and extend scope-aware evaluation to multi-session, multi-developer projects.