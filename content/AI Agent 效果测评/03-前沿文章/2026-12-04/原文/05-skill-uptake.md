# 原文存档｜From Availability to Utility: Auditing Skill Uptake and Conversion in LLM Agents

> 来源：arXiv:2612.01715v1（cs.AI）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.01715
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Reusable skills extend large language model agents with procedural instructions, code, and task-specific knowledge. Yet availability does not ensure utility. In realistic agent harnesses, an agent must discover a skill, interpret it, and translate its guidance into verifier-compliant actions. Many benchmarks directly provide task-matched skills and leave this uptake process unobserved. We present a controlled audit of clean skill availability across 87 tasks and four model families. Using 348 paired no-skill (NS) and with-skill (WS) model–task outcomes aggregated from 2,088 primary runs, together with 1,044 diagnostic runs, we measure performance, trajectory-level engagement, failure mechanisms, and execution cost.
Making skills available raises the pass rate from 32.2% to 42.0%, with 57 failure-to-pass transitions and 23 regressions, although 77.0% of pairs remain unchanged. Effects vary across models, with gains ranging from 3.4 to 21.8 percentage points and only Claude showing a statistically detectable model-specific improvement. Discovery and conversion both limit utility. Only 44.5% of WS cells inspect the resources, 43.4% read SKILL.md, and 9.2% execute or import provided code. Controls show that neither the hint nor the package helps alone, while an instruction to read the skill adds 18.4 percentage points over the package alone. Among the 39 recoveries after skill reading, documentation-only engagement accounts for 84.6% and shows the strongest observed benefit-to-harm profile. Post-read failures, including 12 regressions, are dominated by semantic errors, incomplete artifacts, and output-contract violations rather than infrastructure failures. Efficiency trade-offs remain model-dependent. Skill availability is therefore not a complete measure of skill utility. Evaluation should trace the path from resource discovery to verifier-accepted execution and report its cost.
Introduction
LLM agents increasingly solve tasks that extend beyond text generation. They inspect files, call tools, respond to execution feedback, and produce artifacts that external evaluators can verify (Yao et al. 2023; Wang et al. 2024b). Many specialized tasks also require procedural knowledge that is absent from the prompt. Reusable skills address this need by packaging instructions, scripts, templates, examples, and domain knowledge that an agent can consult during execution.
The value of a skill, however, depends on more than its content. Schema-defined tools are presented through explicit interfaces, while a skill may only appear as files in a directory. Its contents may not be loaded into context, and the agent may receive no direct instruction to open them. The agent must discover the skill, judge its relevance, follow its guidance, and produce the expected artifact at the correct location. A failure at any step can make a relevant and accessible skill useless.
Recent benchmarks measure how provided skills affect task completion (Li et al. 2026b; Han et al. 2026). Related studies examine skill security and behavioral changes (Wang, Wang, and Xu 2026; Zhou et al. 2026a), retrieval (Cho, Kang, and Kim 2026), and skill construction (Zhou et al. 2026b). In these settings, however, the matched skill is either supplied to the agent or assumed to be engaged, so whether an agent finds a mounted resource is fixed by construction, and post-use failures are not attributed against verifier evidence. No existing study jointly isolates natural discovery, verifier-grounded conversion, negative transfer, and cost when a clean, task-matched skill becomes available. A final pass rate cannot distinguish an agent that never found the skill from one that read it, followed much of its procedure, and still produced an invalid artifact. Process-level evaluation has shown that final outcomes can hide both intermediate progress and the point where execution fails (Ma et al. 2024). We therefore examine the complete path from skill availability to verifier-accepted output.
We study this path through controlled paired executions on 87 tasks and four model families. The primary comparison includes no-skill and with-skill conditions, while separate diagnostic runs verify that every skill is mounted and readable. Three independent trials for each task, model, and primary condition produce 2,088 valid runs and 348 majority-aggregated model–task pairs. Within each pair, we hold the workspace, tools, budget, and verifier fixed. The with-skill run receives one task-matched package and an explicit but non-mandatory hint to consult it, while its contents are not loaded in advance. Complete trajectories and verifier evidence let us connect outcome changes to observed skill engagement and execution cost.
Skill availability raises the pass rate from 32.2% to 42.0%, a 9.8-point gain with a 95% task-level cluster bootstrap confidence interval of
[
]
[4.9,14.7]
. Recoveries outnumber regressions by 57 to 23, although 77.0% of pairs remain unchanged. All four model-level estimates are positive, but only Claude shows a statistically detectable improvement at 87 tasks. The trajectories explain this limited effect. Only 44.5% of with-skill cells inspect the resources, and 43.4% read SKILL.md. Of the 151 cells that read the skill, 75 still fail, usually because of semantic errors, incomplete artifacts, incorrect paths, or unmet output requirements. Only 9.2% directly execute or import skill-provided code. Most successful recoveries instead follow the documented procedure without directly reusing that code. Benefits and costs also vary sharply across models and tasks. Skill effectiveness therefore depends on both discovery and the conversion of guidance into a verifier-compliant result.
This study makes four contributions.
•	• We provide a controlled evaluation of clean skill availability across 2,088 primary runs and 348 paired outcomes. Repeated trials, diagnostic access checks, task-level bootstrap intervals, and exact paired tests support the comparison. Three full-task controls show that neither the hint nor the package helps alone.

•	• We reconstruct skill engagement from execution traces, from directory inspection and documentation reading to direct code use and verifier success. This separates availability from observed engagement.

•	• We analyze all 75 post-read failures using verifier evidence, generated artifacts, and a fixed taxonomy. Three annotators independently check the labels and resolve disagreements against the recorded evidence.

•	• We examine performance, negative transfer, task coverage, and execution cost together, revealing model and task differences hidden by the overall pass rate.

Evaluating the skill file alone is therefore not enough. Harnesses must make relevant resources discoverable, and skill documentation must specify the expected output, its location, and a way to check it. Evaluation should likewise measure discovery, reading, conversion, regressions, and resource cost. A skill becomes useful only when the agent can carry its guidance through to verified execution.
Background and Related Work
LLM Agents and Interactive Evaluation
LLM-based agents extend language models with planning, memory, tool use, action execution, and feedback from external environments (Wang et al. 2024b; Xi et al. 2025; Sumers et al. 2024). Representative agent frameworks combine reasoning with actions, self-feedback, memory, or multi-agent coordination (Yao et al. 2023; Shinn et al. 2023; Wu et al. 2024; Hong et al. 2024). This line of work shifts evaluation from single-turn text generation to interactive task execution, where the model must repeatedly interpret observations and choose actions. Interactive benchmarks show that this setting remains difficult. WebShop and ALFWorld study grounded interaction in web and embodied environments (Yao et al. 2022; Shridhar et al. 2021). AgentBench, WebArena, GAIA, OSWorld, and HackWorld evaluate agents in environments that require long-horizon reasoning, web interaction, tool use, file manipulation, visual grounding, security tool use, and execution-based verification (Liu et al. 2024; Zhou et al. 2024b; Mialon et al. 2024; Xie et al. 2024; Ren et al. 2026). Software engineering and machine learning benchmarks also show that agents struggle when tasks require repository understanding, file editing, test execution, and experiment management (Jimenez et al. 2024; Yang et al. 2024; Huang et al. 2024; Chan et al. 2025). These studies motivate our focus on realistic harness behavior rather than final language output alone.
Tool Use and External Resource Augmentation
A major approach to improving LLM agents is to connect models with external tools, APIs, documentation, and execution environments. MRKL systems propose a modular architecture that routes subtasks to external symbolic modules (Karpas et al. 2022). Toolformer shows that language models can learn tool use from self-supervised examples (Schick et al. 2023). API-Bank, Gorilla, ToolBench, and ToolLLM evaluate whether models can retrieve tools, understand documentation, generate valid arguments, and complete tool-augmented tasks (Li et al. 2023; Patil et al. 2024; Xu et al. 2023; Qin et al. 2024). HuggingGPT uses an LLM controller to coordinate external models and services for multimodal tasks (Shen et al. 2023). These works show that external resources can extend model capability when agents can select and invoke them correctly. Our study examines a different resource format, where clean skills are exposed as reusable files, instructions, scripts, or workflow documents. Such skills are not called through a fixed schema, which means that agents must first discover and interpret them before they can affect task execution.
Memory, Skill Libraries, and Reusable Behavior
Reusable experience is another mechanism for supporting long-horizon agent behavior. Reflexion stores verbal feedback from prior trials, Generative Agents use memory streams and reflection to support persistent behavior, and MemGPT treats memory management as a way to maintain useful context over extended interactions (Shinn et al. 2023; Park et al. 2023; Packer et al. 2023). Voyager is closely related because it builds and retrieves an executable skill library for open-ended Minecraft exploration (Wang et al. 2024a). Planning-oriented agents further show that decomposed plans, environmental feedback, and reusable action abstractions can improve interactive behavior (Zhou et al. 2024a; Wang et al. 2023). These systems demonstrate the value of reusable knowledge, but they often assume that relevant memory or skills can be retrieved or integrated by design.
Agent Skills and Skill-Centric Evaluation
Recent work evaluates reusable agent skills as a distinct form of augmentation. SkillsBench (Li et al. 2026b) and SWE-Skills-Bench (Han et al. 2026) compare performance with and without provided skills, while SkillTester and counterfactual trace auditing extend evaluation to security and trajectory-level behavioral changes (Wang, Wang, and Xu 2026; Zhou et al. 2026a). Complementary studies examine large-scale skill retrieval and orchestration, as well as skill generation and refinement (Cho, Kang, and Kim 2026; Li et al. 2026a; Zhou et al. 2026b; Gautam, Radhakrishna, and Gulwani 2026; Chen et al. 2026). Realistic-setting evaluations further show that skill benefits can be fragile under less controlled retrieval and matching conditions (Liu et al. 2026).
These studies observe different parts of skill use but do not trace the full uptake path. Benchmarks either supply or retrieve a matched skill, while security and trace analyses generally begin after engagement (Li et al. 2026b; Han et al. 2026; Wang, Wang, and Xu 2026; Zhou et al. 2026a; Liu et al. 2026). The closest designs (Li et al. 2026b; Liu et al. 2026; Zhou et al. 2026a) do not separate the availability hint from the skill package. Our audit instead fixes skill selection, task matching, and generation, then tracks a mounted, task-matched package from natural discovery and reading to verifier-grounded outcomes. This protocol separates discovery failures from post-read conversion failures while capturing negative transfer and resource cost.
Empirical Measurement of Agent Behavior
Recent evaluation work emphasizes that final success rates are not enough to explain LLM system behavior. HELM argues for multidimensional model evaluation across scenarios and metrics, while MT-Bench and Chatbot Arena show that evaluation protocols can affect model comparison (Liang et al. 2023; Zheng et al. 2023; Chiang et al. 2024). AgentBoard further argues that multi-turn agents require fine-grained progress analysis rather than only the final success rate (Ma et al. 2024). This perspective is important for skill-augmented agents because a task can fail before an available skill has any chance to help. Our study follows this empirical direction by measuring trajectory-level events, including skill-directory inspection, skill-file reading, reference use, script execution, and post-read success. For failures after a recorded skill read, we use verifier-facing categories derived from execution logs, output artifacts, and verifier evidence, while tracking infrastructure failures separately.
Study Design
Our paired study estimates the effect of making a relevant skill available while keeping its contents outside the agent’s initial context. For each task, model, and trial, the no-skill (NS) and with-skill (WS) runs use the same task prompt, harness, workspace, tools, budget, timeout, and verifier. Only the mounted skill and the WS availability hint differ. Separate diagnostic runs test whether the mounted resources are accessible, and complete execution traces distinguish failures to discover a skill from failures after reading it. Figure 1 summarizes the protocol.
Figure 1: Overview of the paired study. Diagnostic runs verify resource accessibility but do not enter the primary NS–WS comparison.
Research Questions
The five research questions separate overall performance, heterogeneity, engagement, failure mechanisms, and efficiency. RQ1 measures the overall effect on task performance, and RQ2 examines variation across models and tasks. RQ3 characterizes whether agents discover the mounted resources and how deeply they engage with them. RQ4 analyzes recovery, failure, and negative transfer after exposure. RQ5 measures changes in execution efficiency and cost-effectiveness.
Tasks, Skills, and Conditions
We use all 87 default tasks of SkillsBench v1.1 (Li et al. 2026b), which cover eight domains and span file inspection, command execution, structured output generation, and multi-step workflows. Every task has a benchmark-provided verifier. The default set already excludes 14 credential-dependent or incompatible packages.
We define a clean skill as a task-relevant, non-adversarial package that provides reusable procedural knowledge rather than an instance-specific solution. Each package contains a SKILL.md entry file and may include scripts, references, examples, or templates. This definition isolates the utility of legitimate external guidance from malicious content and answer leakage. The 87 packages hold 232 skills, 2.7 per task.
The primary comparison contains two conditions. In NS, the agent receives the original task without access to the skill package. In WS, the matched package is mounted at /skills and the agent receives a generic availability hint, but the package contents are not loaded into context. The WS system prompt adds the hint “Relevant skills may be available in /skills. When useful, inspect /skills and read the relevant SKILL.md before solving the task.” The agent must decide whether to inspect the directory, identify the relevant resource, and use its guidance. A separate diagnostic condition explicitly instructs the agent to inspect /skills and read the matched SKILL.md. Three diagnostic trials per model–task cell add 1,044 runs, which test accessibility only and are excluded from all performance comparisons.
All 1,044 diagnostic runs locate /skills and read the matched SKILL.md, so the check holds in every trial of every cell rather than by majority. The contrast is itself informative: in these access-only runs, reading is universal across models, whereas under the WS hint it occurs in 43.4% of cells. Low discovery therefore reflects how strongly the resource is signalled, not an absent mount, an unreadable file, or an inability to reach the resource.
Three full-task controls on all 348 cells separate the hint from the package. Hint only gives the WS prompt with an empty /skills, package only omits the hint, and explicit reading adds an instruction to read SKILL.md first. Supplementary Section E gives their prompts and the verified-exposure rule.
Models and Execution Protocol
We evaluate GPT-5.5 (OpenAI 2026), Claude Sonnet 4.6 (Anthropic 2026), Qwen3.7-Plus using the pinned qwen3.7-plus-2026-05-26 model ID (Alibaba Cloud 2026), and MiniMax M3 (Lai et al. 2026) through the same agent harness, built on the OpenHands SDK (Wang et al. 2025). The models were queried through their provider APIs on July 7, 2026 (GPT-5.5) and July 8, 2026 (all others); the dates in the reference list are documentation retrieval dates. We retain provider defaults for GPT-5.5 and Claude and set the temperature to 0.6 for Qwen and MiniMax. Each run is capped at 8,192 output tokens, 100 agent steps, and 3,600 seconds; failed model requests are retried up to three times.
Every run starts from a clean workspace with identical task files, filesystem access, command tools, and verifier interface. Runs share neither memory nor workspace state. We execute three independent trials for each task, model, and primary condition, yielding 2,088 primary runs. After retries, all runs terminate with a valid verifier outcome; none encounters a provider, content-filter, mount, or verifier-infrastructure failure. Each model–task–condition cell therefore contains exactly three valid trials.
Binary outcomes are aggregated by majority vote: a model–task cell passes when at least two of its three trials pass the verifier. Pairing the aggregated NS and WS cells yields 348 model–task outcomes. For each run, we retain the full trajectory, tool calls, file accesses, verifier outcome, token usage, model calls, agent steps, latency, wall-clock time, and runtime errors, enabling both outcome- and process-level analyses.
Cell-level aggregation prevents a single stochastic trial from determining the paired outcome and preserves the model and task identity needed for transition analysis. We use the run-level records for engagement coding, failure attribution, and resource accounting.
Measures and Analysis
The unit of analysis is the majority-aggregated model–task cell. Continuous measures—verifier reward, tokens, wall-clock time, tool actions, and latency—are averaged over its three trials.
For RQ1, we report pass rate, verifier reward, absolute skill lift
Δ
skill
=
P
WS
−
P
NS
\Delta_{\mathrm{skill}}=P_{\mathrm{WS}}-P_{\mathrm{NS}}
, and four paired transitions: fail to pass, pass to fail, pass to pass, and fail to fail. RQ2 compares these effects across models and tasks, including collective coverage and cross-model reversals.
For RQ3, each trajectory receives the highest engagement level supported by its observable actions: L0, no access to /skills; L1, directory inspection without reading SKILL.md; L2, reading SKILL.md without accessing supporting resources; L3, locating a supporting script or library without using it; and L4, executing or importing skill-provided code. Cell-level engagement is the median across the three WS trajectories. These levels capture observable interaction, not intent, comprehension, or causal contribution.
RQ4 examines WS cells that reach L2–L4 but fail after majority aggregation. A deterministic classifier separates external failures, inconsistent records, degenerate terminations, and task-specific exceptions, then applies fixed precedence to artifact, execution, and verifier evidence. Each cell receives the modal label across failing runs; ties use the same precedence. For reporting, labels are grouped into semantic, assertion, or expected-output mismatch; missing or misplaced output; below-threshold verifier score; runtime execution error; and task-specific zero reward, while infrastructure and verifier-execution failures remain separate. Three annotators independently verify the post-read labels against trajectories, logs, artifacts, and verifier outputs, resolving disagreements through joint review. Supplementary Section D gives the full rules.
Negative transfer is a pass-to-fail transition: NS succeeds but WS fails. An observed SKILL.md read establishes exposure, not causation. RQ5 compares tokens, wall-clock time, tool actions, resource use per success, marginal resources per net success, and paired resource changes on recovered tasks.
All primary analyses use valid paired NS–WS cells. We estimate 95% confidence intervals for pass-rate lift from 10,000 task-level cluster bootstrap samples of the 87 tasks with replacement. Each sampled task contributes its eight majority-aggregated cells, preserving dependence across models evaluated on the same task. Within each model, we apply an exact two-sided McNemar test to discordant pairs and use a Bonferroni-corrected threshold of
α
=
\alpha=0.0125
for four tests. Pooled uncertainty uses the task-level bootstrap rather than a McNemar test that would treat all 348 pairs as independent.
To keep the main paper focused on the primary analyses, the supplementary material provides the prompt templates, complete quantitative and engagement results, detailed cost analyses, a representative case study, and the full failure-classification protocol.
Results
RQ1: Overall Effect on Task Performance
Figure 2: Paired performance under NS and WS. (a) Absolute pass-rate lift with 95% task-level cluster bootstrap intervals from 10,000 resamples; row labels show NS–WS pass rates, annotations give absolute and relative lift, and filled diamonds exclude zero. (b) Composition of paired outcomes; segment labels are cell counts, with exact mean verifier rewards and net gains at right. Each model contributes 87 pairs; the overall row contains 348.
Skill availability improves aggregate performance, but changes fewer than one quarter of paired outcomes. Across 348 model–task pairs, the pass rate rises from 32.2% under NS to 42.0% under WS, an absolute gain of 9.8 percentage points with a 95% task-level cluster bootstrap interval of
[
]
[4.9,14.7]
(Figure 2). Mean verifier reward increases from 0.350 to 0.452, and recoveries outnumber regressions by 57 to 23, yielding 34 net successes (Figure 2b).
The aggregate gain is concentrated in a subset of tasks. Only 80 pairs (23.0%) change binary outcome: 57 recover and 23 regress from pass to fail. The remaining 268 pairs (77.0%) are unchanged, including 179 persistent failures and 89 persistent successes. Clean, task-matched skills improve average performance, although they do not guarantee uptake or uniformly improve execution.
RQ2: How does skill effectiveness vary across models and tasks?
Effect sizes differ substantially across models(Figure 2). Absolute lift ranges from 3.4 points for Qwen to 21.8 points for Claude. Claude records 25 recoveries and six regressions, for 19 net successes, and is the only model whose 95% interval excludes zero. Its McNemar asymmetry remains significant after Bonferroni correction (
p
=
<
α
=
p=0.0009<\alpha=0.0125
). GPT, MiniMax, and Qwen have positive point estimates, but their intervals cross zero and their paired tests are not significant (
p
=
p=0.30
, and
, respectively). The pooled improvement is statistically detectable, but at 87 tasks per model the model-specific evidence is concentrated in Claude.
Recoveries outnumber regressions for every model: 10 versus 5 for GPT, 15 versus 8 for MiniMax, 7 versus 4 for Qwen, and 25 versus 6 for Claude.
At the task level, skills expand collective coverage from 53 to 67 of 87 tasks. Eighteen tasks become newly solvable by at least one model, while four lose coverage, producing a net expansion of 14 tasks (16.1 percentage points). Skills extend collective coverage despite some negative transfer.
Recoveries are more common when the task is already within another model’s capabilities. Among the 236 pairs that fail under NS, the recovery rate is 33.0% (
/
33/100
) when at least one peer model solves the task under NS, compared with 17.6% (
/
24/136
) when none does. The former rate is 1.87 times the latter. The 57 recoveries span 42 tasks and remain largely model-specific: 29 tasks help one model, 13 help multiple models, and none helps all four. Supplementary Table A1 reports the full coverage and overlap analysis.
Task-level effects can also reverse across models. Eight tasks contain both recoveries and regressions; for example, grid-dispatch-operator helps MiniMax, Qwen, and Claude but harms GPT. Across all tasks, 32 show no directional transition and 37 have zero net effect across models. Mean verifier reward increases on 42 tasks, decreases on 13, and is unchanged on 32; four improvements remain below the pass threshold. A zero task-level net effect may reflect either stable behavior or offsetting model-specific gains and regressions. Skill value varies across both models and tasks.
RQ3: How do agents discover, read, and utilize available skills?
Natural uptake is limited primarily by discovery. Under the natural WS condition, only 155 cells (44.5%) inspect the skill directory in the majority of their three trajectories.
Figure 3: Observed skill uptake under the natural WS condition. Cell-level engagement by model: L0, not accessed; L1, directory only; L2, documentation read; L3, script path observed; and L4, script or library used. Each model contributes 87 cells. Supplementary Table A2 reports the exact counts and the per-model discovery, reading, and direct-use rates.
Table 1: Outcomes by observed engagement level under WS. The benefit-to-harm (B/H) ratio is F
→
\to
P divided by P
→
\to
F. Levels are selected by WS behavior rather than randomized, so the profiles are associations.
Level
Cells
WS Pass
F
→
\to
P
P
→
\to
F
B/H
L0: Not accessed
L1: Directory only
L2: Documentation read
L3: Script path observed
L4: Script or library used
Total
Once a skill is discovered, it is usually read: 151 of the 155 cells that inspect the directory proceed to SKILL.md. The principal drop occurs before this step, and its magnitude varies sharply by model. Discovery ranges from 21.8% for Qwen to 77.0% for Claude under the same harness (Figure 3). Only 32 cells (9.2%) directly execute or import skill-provided code, indicating that observed engagement is predominantly documentation-based.
Reading is associated with larger paired gains for GPT, MiniMax, and Claude. Their read-group lifts are 11.1, 26.1, and 24.6 points, compared with 0.0, 1.6, and 13.6 points among cells without a recorded read. MiniMax exhibits the clearest discovery–conversion gap: it reads in only 26.4% of cells but has the largest read-group lift. Qwen is the exception, with no lift in its read group and a 4.3-point lift in its no-read group. These contrasts are observational. Read and no-read cells already differ under NS. GPT passes 44.4% of its read-group cells under NS, compared with 61.9% of its no-read cells; the corresponding rates for MiniMax are 13.0% and 21.9%. Claude shows the reverse ordering, at 30.8% versus 13.6%. This imbalance is consistent with selective consultation on harder tasks for some models, but it also precludes interpreting the contrast as the causal effect of reading. Supplementary Table A4 reports the complete comparison.
Greater engagement depth does not correspond monotonically to better outcomes. Documentation-only engagement (L2) has the strongest transition balance, with 33 recoveries against six regressions and a 54.9% WS pass rate. Direct use (L4) yields six recoveries and four regressions. The ten L1 and L3 cells produce no WS successes, although these groups are too small for a general conclusion (Table 1). The model profiles point to different bottlenecks: Claude combines broad discovery with strong conversion, MiniMax converts well when it reads but rarely discovers, and Qwen shows limited discovery and no read-group gain. GPT lies between these profiles, with moderate discovery and a positive but smaller read-group lift.
Assigned controls confirm that exposure, not the hint, drives the gain. NS solves 112 of 348 cells, hint only 96, and package only 108 with no verified reads via /skills. Explicit reading exposes 277 cells and solves 172, which is 18.4 points above package only (95% CI
[
]
[11.2,25.6]
). Each exposed cell gains 23.1 points under explicit reading and 22.5 under WS, and the per-model gains follow the read-group order above. Cost per success falls by 59.5% for Claude and 51.5% for MiniMax (Supplementary Section E).
RQ4: What mechanisms are associated with success, failure, and negative transfer when skills are used?
Reading a skill is not sufficient for successful execution. Among the 151 L2–L4 cells, 76 succeed under WS: 39 recover and 37 remain successful. The other 75 (49.7%) fail: 63 remain unsuccessful and 12 regress, for a net gain of 27 successes. Supplementary Table A5 gives the full transition profiles by model and engagement level.
Most recoveries follow the documented procedure without directly reusing executable assets. L2 accounts for 33 of the 39 recoveries (84.6%) and has a recovery-to-regression ratio of 5.5. L4 contributes six recoveries and four regressions, a ratio of 1.5; the six L3 cells include no WS success and two regressions. These observational results do not support a monotonic “deeper is better” account of engagement. Conversion also varies by model: within the read group, net gain is 16 successes for Claude, six for MiniMax, five for GPT, and zero for Qwen.
Table 2: Failure mechanisms among the 75 skill-read cells that failed under WS. P
→
\rightarrow
F denotes cases that succeeded under NS but failed after skill reading.
Failure Mechanism
Failures
Proportion
P
→
\rightarrow
F
Semantic, assertion, or expected-output mismatch
Missing output or incorrect output path
Verifier score below the passing threshold
Runtime execution error
Task-specific zero reward
Infrastructure or verifier execution failure
Total
Post-read failures are dominated by a guidance-to-execution gap. Table 2 shows that semantic, assertion, or expected-output mismatches and missing or misplaced outputs explain 90.7% of the 75 failures, with none attributable to infrastructure or verifier execution. The 12 regressions follow the same distribution and all terminate normally, so negative transfer lies in converting guidance into an artifact that satisfies the verifier’s semantic and output contract rather than in infrastructure instability.
RQ5: How do skills affect agent execution efficiency and cost-effectiveness?
Skills do not uniformly reduce resource use. Their cost-effectiveness depends on whether additional computation produces more successes. We compare each model’s 87 NS–WS pairs using tokens, wall-clock time, tool actions, resource use per success, and marginal resources per net success. Token quantities are interpreted only within models because provider accounting differs. Table 3 summarizes the central trade-off; Supplementary Table A6 provides the complete analysis.
Table 3: NS–WS execution cost and cost-effectiveness. In A, aggregate changes are percentages and median changes are in thousands of tokens and in seconds. In B, the four efficiency changes are percentages; S/1M is successes per million tokens, and T/G uses millions. S and G denote success and net gain. Token values are compared only within models.

A. Aggregate change

Model
Tok.
Time
Act.
Med.T
Med.t
GPT-5.5
+
+0.5
−
+
+1.5
+
+3.1
−
MiniMax
+
+13.8
+
+18.5
−
+
+73.3
+
+54.2
Qwen3.7
+
+44.9
+
+25.1
+
+19.1
+
+68.6
−
Claude4.6
+
+11.3
+
+26.9
+
+17.4
+
+22.4
−

B. Efficiency and marginal cost

Model
G
T/S
S/1M
t/S
A/S
T/G
GPT-5.5
+
+5
−
+
+10.3
−
−
MiniMax
+
+7
−
+
+24.0
−
−
Qwen3.7
+
+3
+
+29.9
−
+
+12.2
+
+6.7
Claude4.6
+
+19
−
+
+64.0
−
−
Table 3 separates three profiles. GPT is nearly resource-neutral in aggregate yet improves every per-success measure. Claude and MiniMax consume more tokens and time overall, but convert the extra budget into enough successes to improve every per-success measure as well. Qwen is the only model for which all of them deteriorate, and it requires two orders of magnitude more tokens per net success than GPT. Aggregate consumption and per-success efficiency therefore support opposite readings and must be reported together.
Most token overhead is input-side: Qwen’s input tokens rise by 45.7% against 16.8% for output, and MiniMax and Claude show the same pattern more weakly. The additional cost therefore comes from accumulated context, exploration, and tool interaction rather than from longer final answers.
Discussion
From Availability to Utility. Skill utility has two bottlenecks: agents must discover a resource and convert its guidance into a verifier-compliant output. Clean, task-matched skills improve overall performance, yet most WS cells never inspect the skill directory and regressions remain. Nearly every cell that discovers the skill reads SKILL.md, while cross-model differences under the same harness suggest different search behavior. Harnesses may therefore need lightweight skill registries or relevance cues without loading every skill into the prompt. The explicit-reading control shows that a read-first instruction already serves this role.
Instructions Often Help without Reusing Skill Scripts. Each package explains the workflow in SKILL.md and may include reusable scripts or libraries. Of the 39 skill-reading recoveries, 33 follow the documentation without using provided code; only six use it. The documented workflow is therefore the dominant recovery path. Partial readers of multi-skill packages also outperform full readers (Supplementary Section E), so harnesses should expose an entry point rather than every file. Post-read failures further show that documentation should specify the expected artifact, its location, and how to validate it.
Interventions Should Match the Failure Stage. Discovery and conversion failures require different remedies. More detail inside SKILL.md cannot help an L0 cell that never inspects the directory, and a prose cue is not enough either, since these cells received one; such cases need the resource to appear in the agent’s action space. After reading, semantic and output-placement errors instead call for explicit artifact schemas, path checks, and verifier-aware validation. Supplementary Section C shows why self-inspection is insufficient: under NS, two models covered a sensitive identifier visually while leaving it extractable from the PDF text layer, producing an artifact that looks correct but fails the verifier.
Skill Use Should Be Selective. Effectiveness and overhead vary by model and task, and the same task can produce recoveries for some models but regressions for another. Future systems could estimate a skill’s value for the current model and task, then decide whether to recommend it, retrieve its documentation, or expose executable assets. Evaluation should report paired transitions, uptake, post-read failures, and resource cost because aggregate pass rates conflate infrequent discovery with poor conversion.
Scope and Generalizability. We focus on a controlled question: when a relevant skill is available but not placed directly in the agent’s context, will the agent find it and use it successfully? Each NS–WS pair therefore uses the same harness, workspace, budget, and verifier, and the WS run receives one clean, task-matched package. Each package already holds several skills (232 in total, 2.7 per task), so agents select among skills inside the package. This setup makes discovery and conversion visible without mixing them with retrieval from large catalogs. Our 87 tasks and four model families show that the findings are not specific to one task or one model. The read and no-read groups describe natural behavior, and the assigned controls give the matching experimental contrast. We compare token use only within each model because providers count tokens differently. Benchmark verifiers give a consistent measure of whether the required output was produced correctly. Future work can extend the audit to large catalogs with irrelevant, conflicting, or adversarial skills, where retrieval and trust come first, and to human judgments of artifact quality and long-term skill reuse.
Conclusion
This paper examined whether clean skills become useful when they are naturally available to LLM agents. Across 87 tasks and four model families, skill availability improved overall performance, but the benefit was highly dependent on the model, task, and execution trajectory. Many agents never discovered the available resources, and successful outcomes depended more on correctly interpreting and operationalizing skill guidance than on direct code use alone.
Overall, skill availability should not be treated as equivalent to skill utility. Reliable skill-augmented agents require effective discovery, appropriate use of the available guidance, correct execution, and output validation. Future evaluations should therefore measure this complete behavioral process together with task success and resource cost.