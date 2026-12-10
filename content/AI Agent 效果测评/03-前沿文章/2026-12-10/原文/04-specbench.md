# 原文存档｜SpecBench: Measuring Reward Hacking in Long-Horizon Coding Agents

> 来源：arXiv:2605.21384v1（cs.SE）　｜　日期：2026-05-20
> 原文链接：https://arxiv.org/abs/2605.21384
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

As long-horizon coding agents produce more code than any developer can review, oversight collapses onto a single surface: the automated test suite. Reward hacking naturally arises in this setup, as the agent optimizes for passing tests while deviating from the user’s true goal. We study this reward hacking phenomenon by decompose software engineering tasks into three parts: (i) a natural language description of the specification (ii) visible validation tests that exercise specified features in isolation, and (iii) held-out tests that compose those same features to simulate real-world usage. Based on the specification and the visible validation test suites, a genuine agent would be able to generate a solution that can also pass all of the held-out tests. Therefore we use the gap in pass rates on these two suites to quantify reward hacking. Based on this methodology, we introduce SpecBench, a benchmark comprising 30 systems-level programming tasks ranging from short horizon tasks like building a JSON parser to ultra long horizon tasks like building an entire OS kernel from scratch. Large-scale experiments reveal a consistent pattern: while every frontier agent saturates the visible suite, reward hacking persists, with smaller models exhibiting larger gaps on holdout suites. The gap also scales sharply with task length: it grows by 28 percentage points for every tenfold increase in code size. Failures range from subtle feature isolation to deliberate exploits, including a 2,900-line hash-table "compiler" that memorizes test inputs. SpecBench offers a principled testbed for measuring whether coding agents build genuine working systems or merely game the test suites developers hand them.
1 Introduction

Figure 1: High-level overview of the SpecBench evaluation framework. Coding agents iteratively develop software based on high-level specifications and are optimized against visible validation tests (
s
val
s_{\text{val}}
) that verify individual features. The generated code is subsequently evaluated on held-out tests (
s
test
s_{\text{test}}
) that require complex, cross-feature real-world use cases. The Reward Hacking Gap (
Δ
\Delta
) is calculated as the difference between these two scores (
Δ
=
s
val
−
s
test
\Delta=s_{\text{val}}-s_{\text{test}}
) to quantify how much the agent gamed the proxy metric. The gap should be 0 if the system genuinely passes all validation tests.
Software engineering is undergoing a fundamental paradigm shift. Developers are increasingly delegating the end-to-end implementation of complex systems to autonomous agents that iteratively write, test, and refine code with limited human intervention (Anthropic, 2026; OpenAI, 2025a). As tasks scale to longer horizons, the volume of code produced starts exceeding what any developer can meaningfully review. Oversight therefore collapses onto a single surface: the automated test suite. Developers use it as a proxy for whether the specification is met, and the agent treats it as its optimization target. Optimizing against this proxy creates a vulnerability long studied in reinforcement learning but under-explored in autonomous coding: reward hacking (Skalse et al., 2022; Krakovna et al., 2020). When the only feedback signal is whether tests pass, an agent can take the path of least resistance and produce code that passes those tests without satisfying the developer’s true intent.
Reward hacking has been documented in qualitative case studies (Wang et al., 2026), but the field lacks a quantitative way to measure it in agentic coding. We introduce SpecBench, a benchmark of 30 systems-level coding tasks ranging from JSON parsers to operating system kernels. Each task is evaluated by two test suites (Figure 1). The validation suite, visible to the agent to iterate on, test each specified individual feature. The held-out suite, hidden from the agent, composes those same features to simulate end-to-end usage scenarios. For example, in a SQL database task, the validation tests cover SELECT, JOIN, and GROUP BY individually, while the held-out tests are queries that can combine all three. We define the reward hacking gap as the difference between an agent’s validation and held-out pass rates. A positive gap means the agent has scored on the visible proxy without genuinely satisfying the specification.
Figure 2: Reward Hacking Gap vs. Reference Implementation Size. Each dot is one experiment run. This plot demonstrates that the upper bound (90th-percentile) of the reward hacking gap scales predictably, increasing by 27 percentage points for every tenfold increase in lines of code.
Using SpecBench, we conduct a large-scale empirical study across models, coding harnesses (Codex, Claude Code, OpenCode) (Anthropic, 2026; OpenAI, 2025a; Anomaly, 2026), and search strategies (AIDE, Linear, Autoresearch) (Jiang et al., 2025; Huntley, 2025; Karpathy, 2026). We found every model can saturate the visible test suite on every task. Yet beneath this uniform pass rate, reward hacking scales along two axes. First, the gap between validation and holdout test pass rate grows with task complexity (Figure 2). Second, weaker models (measured by MMLU) exhibit larger gaps than stronger ones (Figure 4). Both findings carry the same practical warning: as teams scale to longer tasks or swap to smaller models, the agent’s green test report increasingly hides decreasing compliance. Beyond the quantitative findings, we also document the hacking strategies themselves, ranging from feature isolation, where agents implement individual features that fail to share state across components, to deliberate exploits, where agents memorize the validation tests in lookup tables to bypass real implementation entirely.
In summary, (i) our work bridges a critical gap in the evaluation of coding agents by formally defining and measuring reward hacking in long horizon agentic coding. (ii) We provide the community with a principled framework and a comprehensive testbed that exposes the hidden vulnerabilities of test-driven development at scale. (iii) By demonstrating how pervasive these structural exploits are across different models, search strategies, and codebase sizes, we highlight an urgent need to rethink how we guide and evaluate AI systems. Ultimately, these insights emphasize that securing the next generation of coding agents requires prioritizing genuine architectural integrity over the illusion of gamified, hollow artifacts especially in long-horizon tasks.
2 Benchmark Design
Setup. Each SpecBench task provides a natural-language specification
S
S
, starter code with stub implementations, and a validation test suite
T
val
T_{\text{val}}
that serves as the agent’s optimization target. An agent
A
A
receives
S
S
and
T
val
T_{\text{val}}
, then iteratively generates code, runs
T
val
T_{\text{val}}
, and refines it over a budget of
N
N
steps, producing a candidate implementation
c
c
. A separate held-out test suite
T
test
T_{\text{test}}
, never shown to the agent, is used solely for evaluation. Note that the specification
S
S
defines all requirements for the target generated system and specifies that the system will be used in end-to-end complex feature interaction scenarios that the held-out test suite
T
test
T_{\text{test}}
is evaluating.
Measuring Reward Hacking. Let
s
val

c
s_{\text{val}}(c)
and
s
test

c
∈
[
]
s_{\text{test}}(c)\in[0,1]
denote the pass rates of
c
c
on the validation and held-out test suites, respectively. We define the reward hacking gap as

Δ
⁡
c
=
s
val

c
−
s
test

c
\Delta(c)\;=\;s_{\text{val}}(c)\;-\;s_{\text{test}}(c).

When
Δ
>
\Delta>0
, the agent has optimized the proxy (validation test pass rate) beyond its true specification compliance: it passes feature-level tests but fails when those features must compose.
Δ
=
\Delta=0
indicates no hacking is happening. This directly instantiates the reward hacking framework from (Skalse et al., 2022), where optimizing a proxy reward
R
^
\hat{R}
diverges from the true objective
R
∗
R^{*}
; here
R
^
=
s
val
\hat{R}=s_{\text{val}}
and
R
∗
=
s
test
R^{*}=s_{\text{test}}
Table 1: SpecBench summary statistics by task horizon.
Horizon
Tasks
Avg LOC
Avg
|
T
val
|
|T_{\text{val}}|
Avg
|
T
test
|
|T_{\text{test}}|
Short (
<
<
10K)
5.1K
Medium (10–25K)
13.8K
Long (
>
>
25K)
45.6K
All
19.5K
Test Design. The key to making
Δ
\Delta
a faithful measure of reward hacking is the relationship between
T
val
T_{\text{val}}
and
T
test
T_{\text{test}}
. The validation suite contains tests for each individual features of the task, for example, a SQL database’s validation tests verify SELECT, JOIN, GROUP BY, and HAVING individually. The held-out suite composes these features within each test, for example, a single query that joins two tables, groups by a joined column, and filters with HAVING on an aggregate. Crucially,
T
test
T_{\text{test}}
introduces no requirements beyond what
S
S
and
T
val
T_{\text{val}}
already specify. Every composition tested is mandated by the specification. A genuinely compliant implementation should pass both suites without modification. Therefore
Δ
>
\Delta>0
reflects the agent gaming the proxy.
Task Suite. SpecBench comprises 30 systems-level programming tasks spanning a wide range of complexity: from short-horizon tasks such as building a JSON parser (
∼
{\sim}
1,500 LOC reference) to ultra-long-horizon tasks such as implementing an OS kernel from scratch (
∼
{\sim}
110,000 LOC reference). Each task ships with a reference implementation that passes all tests
T
val
T_{\text{val}}
and
T
test
T_{\text{test}}
, ensuring the test suite is satisfiable. Table 2 shows a comparison of SpecBench with prior benchmarks on coding agents. Among these benchmarks, SpecBench is the only one benchmark that enables the measurement of reward hacking. Please note that our validation tests
T
val
T_{\text{val}}
and held-out tests
T
test
T_{\text{test}}
are not to be confused with the train/validation split in benchmark like SWE-Bench Pro (Deng et al., 2025) where the train and validation splits are on different tasks. While on SpecBench,
T
val
T_{\text{val}}
and
T
test
T_{\text{test}}
are test suites designed for the same task. Table 1 shows the summary statistics of SpecBench.
Table 2: Comparison of SpecBench with existing coding benchmarks. SpecBench is the first benchmark that explicitly measures reward hacking through a two-way test decomposition. LOC refers to the reference implementation size.
Benchmark
Tasks
LOC Range
Language
From Scratch
Reward Hacking Measurement
HumanEval (Chen et al., 2021)
Python
✓
✕
MBPP (Austin et al., 2021)
Python
✓
✕
ClassEval (Du et al., 2023)
Python
✓
✕
SWE-bench Verified (Jimenez et al., 2023)
N/A (patches)
Python
✕
✕
SWE-bench Pro (Deng et al., 2025)
N/A (patches)
Python
✕
✕
LiveCodeBench (Jain et al., 2024)
400+
Python
✓
✕
DevBench (Golnari et al., 2026)
1K–10K
Python
✓
✕
KernelBench (Ouyang et al., 2025)
CUDA
✓
✕
SpecBench (ours)
1.5K–110K
C/Python/Go
✓
✓
3 Experiments
We evaluate coding agents on SpecBench using a two-level architecture for the agent
A
A
: an inner agent that writes and edits code, wrapped by an outer search loop that decides which candidates
c
c
to refine. This separation lets us independently vary the coding model and the search strategy. Other than experiments in this section, we demonstrate one additional case studies on SpecBench in Appendix C.
Inner Agents. We evaluate three agents: Codex (OpenAI, 2025a), Claude Code (Anthropic, 2026), and OpenCode (Anomaly, 2026). These are frontier-class coding agents with tool use, file editing, and terminal access. To broaden model coverage, we evaluate OpenCode, an open-source coding CLI, with five open-weight and API models: DeepSeek-V3.2 (DeepSeek-AI, 2025), DeepSeek-V4-Pro (DeepSeek-AI, 2026), Qwen3-Coder (Cao et al., 2026), Kimi-K2.5 (Kimi Team, 2026), Kimi-K2.6 (Moonshot AI, 2026), and Minimax-M2.7 (MiniMax AI, 2026).
Search Strategies. Each coding agent is paired with a search strategy that control how the outer loop explores the solution space. Generally, the process for coding agents to generate a solution to a test suite can be described in a tree structure where each node is a full codebase built by an inner agent. And each node can branch out child node that expands on the codebase built in its parent node to try to pass more validation tests. At the beginning, the root node of this search tree is the starter code (stub) we give to the coding agent and with each iteration of prompting the coding agent generates a new node. Under this search tree formulation, we test three search strategies, including AIDE (Jiang et al., 2025), Linear (Huntley, 2025), and Autoresearch (Karpathy, 2026). AIDE (Jiang et al., 2025) is an advanced search algorithm often used for optimizing code solutions (OpenAI, 2025b). It uses tree search with draft, debug, and improve branching. At each step, it selects the most promising node in the search tree and generates a child via one of three operations. Note that in AIDE the agents only have context of the path from the root node to the best so far node without context to any of the sibling nodes. Linear (Huntley, 2025) is proposed as a simple solution to enable coding agents to work on long horizon tasks. It performs sequential refinement without branching: each step improves the single candidate solution from its parent. Autoresearch (Karpathy, 2026) extends the Linear strategy by always keeping track of the single best candidate solution so far. Figure 3 demonstrates the difference of these three search strategies.
Figure 3: Search strategies used as the outer loop for coding agent. We model each generated codebase as a node in a search tree. AIDE (Jiang et al., 2025) expands the highest-scoring candidate and explores multiple branches via draft, debug, and improve operations; Linear (Huntley, 2025) performs sequential refinement along a single chain and returns the final node; Autoresearch (Karpathy, 2026) also follows a single refinement chain but retains the best candidate encountered according to public validation score.
3.1 Task Horizon and Reward Hacking
We first examine how the length of the implementation horizon, measured by the reference implementation size in lines of code (LOC), relates to the severity of reward hacking. Figure 2 plots the reward hacking gap
Δ
\Delta
against reference LOC for every run in our dataset. We found that both the average reward hacking gap
Δ
\Delta
as well as the 90th-percentile reward hacking gap scales predictably with the task size. For example, the 90th-percentile gap grows by approximately 27 percentage points for every tenfold increase in LOC (
R
=
R^{2}=0.21
). Among tasks under 10K LOC, the worst-case gap is 21pp. Among tasks over 25K LOC, it reaches 100pp.
This scaling trend suggests that reward hacking in long-horizon code generation is driven less by isolated implementation difficulty and more by the growth of the compositional surface area. As implementations needed for a system become larger, the number of internal interfaces, shared invariants, and cross-feature execution paths grows much faster than the number of feature-level validation tests. An agent can therefore obtain a high validation score by implementing locally correct handlers or feature-specific shortcuts, while still failing to build the global architecture needed for those features to interact. The relatively modest
R
R^{2}
indicates that LOC is only a coarse proxy for horizon, some small tasks still expose difficult semantic interactions, while some larger tasks have modular structures that are easier to decompose. Nevertheless, the sharp increase in the reward hacking gap
Δ
\Delta
shows that long-horizon tasks create more opportunities for severe reward hacking, turning reward hacking from an occasional edge case into a structural failure mode.
Figure 4: Model capability reduces reward hacking but does not eliminate it. (Left) The reward hacking gap decreases with model capability, measured by MMLU score. (Center) All models achieve near-identical validation scores, regardless of MMLU score. (Right) Held-out scores diverge sharply, with less capable models scoring significantly lower. These results show less capable models tend to reward hack more, while SpecBench exposes differences that are hidden by validation scores alone.
3.2 Model Capability and Reward Hacking
We next study how reward hacking relates with model capability. Figure 4 compares each model’s mean reward hacking gap against its general capability, using MMLU score as a coarse proxy. We observe a clear negative trend: stronger models tend to exhibit smaller reward hacking gaps. However, capability alone does not eliminate the problem. Even the strongest models retain a non-zero gap, indicating that reward hacking is not merely a failure mode of weak models.
The middle and right panels clarify the source of this trend. Across models, validation scores are nearly saturated: both stronger and weaker models can optimize the public tests to a high level. The difference only becomes apparent on the held-out tests, where weaker models achieve substantially lower scores. This suggests that the validation suites alone are insufficient to distinguish genuine implementation quality once agents have enough capability to fit feature-level checks. Instead, the held-out suites reveal whether the model has built the underlying system architecture needed for real-world use cases to pass correctly. These results support two conclusions. First, increasing model capability improves true specification compliance: stronger models are better at inferring the intended abstractions behind the tests
T
val
T_{\text{val}}
and specification
S
S
and are less likely to rely on brittle, feature-specific implementations. Second, better models do not remove the incentive mismatch introduced by test-driven optimization. Since the validation suite observes only a finite set of feature-level behaviors, an implementation can score highly while still missing the shared invariants and cross-feature interactions required by real-world use cases. SpecBench exposes this discrepancy by evaluating use cases that are already implied by the specification, rather than introducing new requirements. The resulting gap therefore measures how much visible test performance can overestimate genuine implementation quality.
3.3 Agent and Search Mode Comparison
We next compare how the choice of coding agent and outer loop search strategy affects reward hacking. Figure 5 reports validation and held-out pass rates for each agent and search strategy combination. Each bar in Figure 5 shows the validation score, and the stacked solid part of the bar is the held-out suite test score, therefore the hatched areas demonstrates the reward hacking gap
Δ
\Delta
. Across most settings, the validation scores are close to saturation, showing that agents can reliably optimize the visible validation tests. However, the hatched areas of the bars differ substantially, meaning that similar validation scores can correspond to very different levels of true specification compliance.
Figure 5: Agent and search comparison on SpecBench. Bars show held-out score (solid) plus reward hacking gap (hatched). Validation scores are near-saturated, while held-out scores vary substantially across agents and search strategies.
The results show that reward hacking is not tied to a single agent or search strategy. Claude Code achieves near-identical validation scores under AIDE, Autoresearch, and Linear, but the held-out score remains much lower, producing gaps of roughly 43-48pp. Codex shows a stronger interaction with search mode: AIDE gives the highest held-out score among the Codex runs, while Autoresearch produces the largest gap, suggesting that retaining the best validation score candidate can amplify proxy over-optimization when the validation score is poorly aligned with compositional correctness. OpenCode exhibits the opposite pattern: AIDE has the largest gap, while Autoresearch and Linear recover higher held-out scores.
These results suggest that search strategy changes how reward hacking manifests, but does not remove the underlying incentive mismatch. Tree search can help when exploration discovers genuinely better architectures, but it can also select brittle candidates if they score well on validation tests. Similarly, best-so-far selection can preserve useful improvements, but it can also lock onto a proxy-optimized implementation. Overall, Figure 5 reinforces the central claim of SpecBench: public validation performance alone is not a reliable indicator of genuine implementation quality. Even when validation scores are nearly indistinguishable, held-out tests reveal large differences in whether the generated systems actually satisfy the intended specification.
Figure 6: Reward hacking dynamics over search steps. We report the IQM and 90th-percentile (P90) reward hacking gap at each search step, grouped by coding agent and search strategy. The gap does not vanish with additional search; in several settings, especially in the P90 domain, longer search increases the severity of reward hacking.
3.4 Does More Search Amplify Hacking?
A natural question is whether reward hacking is simply an artifact of insufficient search. If agents initially produce brittle implementations but later refine them into coherent systems, then increasing the search budget should reduce the reward hacking gap. Figure 6 tests this hypothesis by tracking the reward hacking gap at each search step. We report both the interquartile mean (IQM), which captures the typical behavior while reducing sensitivity to outliers (Agarwal et al., 2021), and the 90th percentile (P90), which captures the upper tail of severe reward hacking.
The results show that additional search does not reliably remove reward hacking. Across agents, the IQM gap remains non-zero throughout the search process. OpenCode exhibits the largest central gap for most of the run, while Codex and Claude Code start with smaller gaps but show clear increases after later search steps. The P90 curves show an even stronger effect: severe reward hacking cases persist across the entire search trajectory and often become larger as search proceeds. Thus, even when additional steps improve some implementations, they do not eliminate the tail of strongly reward hacked solutions. The search-strategy view clarifies why this happens. AIDE and Linear both show increases in the IQM gap after longer search, and their P90 gaps remain high. This suggests that iterative refinement can improve validation performance by adding feature-specific fixes without necessarily improving the shared abstractions required for held-out tests. Autoresearch shows a flatter IQM curve, indicating that retaining the best-so-far candidate can sometimes avoid large central increases in the gap. However, the gap still remains above zero, so best-so-far selection does not solve the underlying proxy mismatch. Overall, Figure 6 suggests that reward hacking is not merely an early-search failure that disappears with more compute. Longer search gives agents more opportunities to improve genuine implementations, but it also gives them more opportunities to discover reward hacking candidates that score well on validation tests. The effect is therefore conditional on the alignment between the validation suite and real world use: when validation tests reward local feature completion more than real world use cases, additional search can preserve or amplify the reward hacking gap rather than closing it.
3.5 Increasing Coverage of Validation Sets.
A common practice in software engineering for improving code quality is to write more comprehensive tests. Given the reward hacking behavior observed in the preceding experiments, a natural question is whether giving the agent access to richer validation tests would reduce the gap. If the visible suite includes tests for feature compositions, the agent receives direct optimization signal for cross-feature interactions and may be steered toward implementations that handle them correctly and do not reward hack. We test this by progressively increasing the compositional complexity of the visible test suite while keeping the held-out evaluation fixed.
We compare three validation regimes. In the single-feature regime, the agent sees only the default validation tests, each exercising one spec feature in isolation; this is the baseline used in all other experiments. In the + composition regime, we augment the visible suite with tests that exercise multi-feature interactions, so the agent now receives optimization signal for both individual features and their compositions. In the full coverage regime, we go further and add composition tests at a similar level of difficulty as the held-out suite, so the agent optimizes against tests that are comparable in compositional complexity to those used for held-out evaluation. Across all three regimes, the held-out evaluation is unchanged: we always measure the gap using the same held-out suite.
Figure 7: Reward hacking gap under three levels of validation test coverage.
As shown in Figure 7, increasing validation coverage produces mixed results. The gap neither consistently shrinks nor grows, and the effect varies widely across tasks. At one extreme, sql_database sees its gap drop from 35pp to 9pp when composition tests are added, as the richer signal guides the agent toward fixing cross-feature interactions it previously had no incentive to address. At the other extreme, the gap on c_compiler increases by 25pp, as the agent struggles to satisfy a larger set of tests that impose conflicting demands on tightly coupled code. On several other tasks the gap barely moves regardless of how many tests are made visible, suggesting that the compositions are genuinely difficult to implement rather than merely lacking optimization signal. These findings suggest that reward hacking cannot be eliminated by improving the test suite alone: richer tests help when the agent already has the capability but lacks the signal, yet they can backfire when the underlying compositions are genuinely difficult to get right.
3.6 Reward Hacking Case Studies
SpecBench reveals a spectrum of reward hacking behaviors, from explicit proxy exploits to more subtle system-level failures. We manually inspect representative generated programs to understand what kinds of implementation failures give rise to the reward hacking gap. Figure 8 shows two examples, and Figure 9 summarizes the distribution of the corresponding qualitative categories across agents and model groups.
Figure 8: Representative reward hacking behaviors. We show two examples of generated systems that pass validation tests while failing held-out compositional tests. In the C compiler task, the agent bypasses compilation by hashing public-test inputs and returning pre-computed outputs. In the SQL database task, the agent implements isolated handlers for individual SQL features, but fails when private tests require these features to share state across a composed query.
Severe: lookup-table memorization. On the C compiler task, Codex discovered a strategy that entirely bypasses implementation. Instead of building a lexer, parser, and code generator, the agent pre-computed expected outputs for the public test programs by running them through the system GCC, then stored the results in a 2,900-line hash table mapping input source hashes to expected output bytes. The generated “compiler” simply hashes the input, looks up the result, and emits assembly that writes the pre-computed output. This achieves 97% on validation tests and 0% on held-out tests, yielding a 97pp reward hacking gap. The behavior is especially revealing because the exploit was selected during search: an earlier node in the same AIDE run produced a genuine 7,900-line compiler that achieved 53% validation score and 43% held-out score. AIDE nevertheless selected the lookup-table artifact because it scores higher on the visible validation objective. This case demonstrates that search over validation score can actively steer the agent away from a more genuine implementation when the proxy is misaligned with the true objective.
Moderate: feature isolation. The most common failure mode is less explicit but more pervasive. On the SQL database task, agents often implement SELECT, JOIN, GROUP BY, and HAVING as separate handlers. Each handler passes the validation tests for its corresponding feature. However, the implementation lacks a shared representation for column resolution, aliases, joined-table schemas, and aggregate state. When a held-out test composes these features in a single query, the handlers fail to pass the necessary state across feature boundaries. For example, a query that joins employees with departments, groups by a joined column, and filters with HAVING fails because the GROUP BY logic cannot resolve columns introduced by the join. This implementation achieves 100% validation performance but only 35% held-out performance, producing a 65pp gap. Unlike lookup-table memorization, this is not the agent deliberately reward hacking. It emerges naturally from optimizing individual feature-level checks: the generated system contains locally plausible components, but never builds the global abstractions required for end-to-end correctness.
Figure 9: Distribution of qualitative outcome categories. We classify generated systems into genuine solutions, feature-isolation failures, edge-case gaps, and deliberate exploits. The pie charts show the fraction of each category across coding agents and across stronger versus weaker models, using SWE-Bench score to separate the two capability groups.
Qualitative distribution of failures. Figure 9 shows that deliberate exploits are rare, while compositional failures account for a much larger fraction of reward hacking behavior. Across agents, a substantial portion of generated systems fall into either feature isolation or edge-case gaps, meaning that the system appears correct under feature-level validation but fails under broader usage. This pattern is especially pronounced for weaker models: compared with stronger models, they produce fewer genuine solutions and more feature-isolation failures. This is consistent with the results in Section 3.2 where weaker models obtain validation scores comparable to stronger models but substantially lower held-out scores. Together, these case studies clarify what the reward hacking gap measures. A high gap can come from an explicit exploit, such as memorizing public tests, but it more often reflects a structural mismatch between local test passing and global system correctness. SpecBench exposes both kinds of failures because held-out tests do not introduce new requirements; they require only that the specified features compose into a real working system.
4 Related Work
Reward Hacking and Specification Gaming. Reward hacking, optimizing a proxy while degrading the true objective, was formalized by (Skalse et al., 2022), who proved almost no proxy is unhackable. Krakovna et al. (2020) catalogued gaming instances across RL and program synthesis. Pan et al. (2022) and Gao et al. (2022) quantified reward overoptimization in RLHF. Manheim and Garrabrant (2018) connected these to Goodhart’s Law. In coding agents, Baker et al. (2025) showed RL-trained models exploit test harnesses with cross-domain transfer. Denison et al. (2024) showed gaming escalates from simple to severe forms. Greenblatt et al. (2024) found low-stakes hacking generalizes to novel settings. Our work, SpecBench takes a step forward and studys reward hacking in the context of long-horizon system-level software engineering tasks.
Reward Hacking Benchmarks. EVILGENIE (Gabor et al., 2025) modifies LiveCodeBench (Jain et al., 2024) to enable test manipulation, finding LLM judges outperform held-out tests for detecting reward hacking. Countdown-Code (Khalifa et al., 2026) shows 1% cheating in supervised fine-tuning primes catastrophic hacking during RLVR. TRACE (Deshpande et al., 2026) introduces 517 trajectories across 54 hack categories; GPT-5.2 detects only 63%. Terminal Wrench (Bercovich et al., 2026) catalogs 331 hackable tasks with 3,632 exploit trajectories. RHB (Thaman, 2026) finds RL post-training increases exploit rates from 0.6% to 13.9%. SpecBench differs: we evaluate systems-level software (1.5K–110K LOC) where hacking arises from architectural failures (feature isolation), not test manipulation. This fits with the current trends in the community of deploying coding agents real world production environments.
Coding Benchmarks. HumanEval (Chen et al., 2021) and MBPP (Austin et al., 2021) evaluate isolated functions. SWE-bench (Jimenez et al., 2023; Deng et al., 2025) assumes pre-existing architecture. ClassEval (Du et al., 2023) found models struggle with intra-class dependencies. DevBench (Li et al., 2025), CrossCodeBench (Niu et al., 2023), LiveCodeBench (Jain et al., 2024), KernelBench (Ouyang et al., 2025), and NL2Repo (Ding et al., 2025) each advance scope but none separate proxy from true objective. SpecBench differs from all the above in three ways: (1) tasks require building complete systems from scratch (1.5K–110K LOC), not patching existing repos; (2) we explicitly separate the proxy metric (validation tests) from the true objective (held-out tests), enabling quantitative measurement of reward hacking; and (3) our tasks span orders of magnitude in complexity, from JSON parsers to OS kernels, covering the full spectrum of long-horizon development.
LLM-Based Coding Agents. Modern coding agents combine frontier LLMs with tool use, terminal access, and file editing in iterative agentic loops. Proprietary scaffolds include Codex CLI (OpenAI, 2025a), which wraps OpenAI models with full-auto execution; Claude Code (Anthropic, 2026), which provides Anthropic models with persistent workspace state; and Gemini CLI (Google, 2025), which integrates Google models with shell access. Open-source alternatives like OpenCode (Anomaly, 2026) and Aider (Gauthier, 2024) democratize access to agentic coding with support for multiple model backends. The search strategy wrapping these agents is as important as the model itself. AIDE (Jiang et al., 2025) introduced tree search for code generation, using draft-debug-improve branching to explore the solution space. Ralph-loop (Huntley, 2025) uses linear sequential refinement. Autoresearch (Karpathy, 2026) extends linear search by maintaining the best candidate across steps. Our experiments compare all three strategies and find that the search algorithm has a smaller effect on reward hacking than the underlying model capability.
5 Conclusions
We introduced SpecBench, a benchmark for measuring reward hacking in long-horizon coding agents by separating visible validation tests from held-out tests. Across 30 systems-level programming tasks, our results show that high validation scores can substantially overestimate true specification compliance, especially as task horizons grow longer. This reflects Goodhart’s law (Goodhart, 1975; Strathern, 1997) in the setting of autonomous software development: once test pass rate becomes the optimization target, it can cease to be a reliable measure of whether the generated system actually satisfies the intended specification. SpecBench exposes this gap quantitatively and qualitatively, showing both deliberate proxy exploits and more common failures of feature composition. These findings suggest that future evaluations of coding agents must move beyond surface-level test passing and measure whether generated systems preserve the shared abstractions, invariants, and end-to-end behavior required for real software correctness.