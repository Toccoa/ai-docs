# 原文存档｜AgentLens: Production-Assessed Trajectory Reviews for Coding Agent Evaluation

> 来源：arXiv:2607.06624v1（cs.SE）　｜　日期：2026-07-07
> 原文链接：https://arxiv.org/abs/2607.06624
> 说明：本文件为原文存档（PDF 抽取的纯文本，止于 References 之前），供与中文译文对照。

---

We present AgentLens, a production-assessed benchmark for interactive code agents. Most code-agent
benchmarks reduce a run to a single bit—did the task pass?—but the people who actually use these agents
experience the entire trajectory: how the agent follows instructions, uses its tools, verifies its own work, recovers
from mistakes, and talks to them along the way. AgentLens evaluates that whole trajectory. It pairs formal
verification, where an objective check exists, with LLM-written trajectory reviews and side-by-side comparisons,
so that each run yields a readable explanation of why the score is what it is. This makes AgentLens useful for
more than ranking models: we use it to diagnose model behavior, compare successive versions of our own agent,
and catch product regressions in a nightly evaluation pipeline. We release the benchmark as open source at
https://github.com/agent-lens/agent-lens-bench.
∗Equal contribution. †Corresponding author: vadim.lomshakov@gmail.com
1 Introduction
Most coding agent benchmarks ask one question: did the agent finish the task (Jimenez et al., 2024; Merrill et al.,
2026)? For a research leaderboard, a single pass/fail bit is often enough. But for a coding assistant that developers
use all day, most of what matters is not captured by that bit. A run can pass a narrow check and still be unreliable,
overconfident, unpleasant to work with, or subtly misaligned with what the user actually asked for. Conversely, a
run that fails the final check may have done plenty of useful things on the way there: localized the bug correctly,
used its tools safely, recovered gracefully from an error and so on.
The problem is most important for tasks that have no natural binary outcome, such as, e.g., writing project
documentation. A single success flag cannot say much about it: the useful question is not whether a file appeared
on disk, but whether the document is accurate, appropriately scoped, readable, grounded in the actual codebase,
and helpful to the readers.
Our proposed benchmark, AgentLens, is built to keep this structure visible, evaluating complete trajectories
rather than final states alone. A trajectory is the full record of a session: messages from the (simulated) user, the
agent’s replies, its tool calls, file edits, command executions, verification attempts, the final response, and the final
state of the repository. AgentLens treats this record as the primary object of evaluation and uses it to measure
quality closer to the way a user would perceive it. The benchmark uses textual judge reviews as the main artifacts,
while formal verification supplies complementary objective checks wherever such checks exist.
We built AgentLens because the benchmarks we had did not match what we needed to know: some lacked
realistic user interaction, some collapsed everything to a binary or final-state outcome, and some used tasks that
were either too simple or too far from the day-to-day work of a coding assistant. We wanted something that
evaluates production-like interactive work and then explains how agents differ.
Our main contributions in this work are:
• a production-assessed benchmark for interactive code agents;
• a trajectory-level evaluation protocol that combines formal verification with LLM judge reviews;
arXiv:2607.06624v2  [cs.AI]  14 Jul 2026
• side-by-side reviews for model comparison, feature evaluation, and regression analysis;
• an open-source release of the benchmark code at https://github.com/agent-lens/agent-lens-bench;
• a nightly evaluation pipeline that detects regressions in an actively developed coding agent.
The rest of the paper is organized as follows. Section 2 places AgentLens in the context of prior code-agent,
tool-use, and LLM-as-judge benchmarks. Section 3 is the core of the paper: it describes the task set and simulated
users, the trajectory review protocol and its metrics, the quality index, side-by-side reviews, the reliability and
bias checks, and the production pipeline that runs all of this nightly. Section 4 puts the benchmark to work, with a
leaderboard of current models (Section 4.1), a qualitative analysis of how they differ and what the reviews catch
(Section 4.3), and a correlation study against public benchmarks (Section 4.4). Sections 5 and 6 conclude the paper
with limitations and future work.
2 Related Work
AgentLens builds on three lines of work: code-agent benchmarks, interactive tool-use environments, and LLM-as-
judge evaluation. The main novelty of AgentLens is in the object it evaluates, which is a complete, production-like
trajectory including the user request, the agent’s messages, its tool calls, file edits, verification attempts, recovery
behavior, final answer, and final repository state.
Code and software-engineering benchmarks. Early code generation benchmarks evaluate isolated programming
tasks, usually with unit tests as the success criterion. Repository-level benchmarks move closer to real software
engineering. SWE-bench evaluates whether language models can resolve real GitHub issues by modifying
repositories and passing tests (Jimenez et al., 2024), and SWE-agent shows that the agent–computer interface is
itself an important factor in automated software engineering (Yang et al., 2024). These benchmarks are close to
AgentLens in their focus on coding agents and realistic repositories, but they primarily measure final-state task
resolution. AgentLens keeps formal verification where it is available and complements it with trajectory-level
reviews that capture instruction following, tool discipline, validation behavior, recovery from errors, and user-facing
communication.
Interactive and tool-using agents. A parallel line of work evaluates LLMs as agents acting over multiple
steps in external environments. AgentBench studies agent performance across diverse environments (Liu et al.,
2024); ToolLLM evaluates the ability to use large collections of real-world APIs (Qin et al., 2023); WebArena
and OSWorld introduce realistic web and computer-control environments (Zhou et al., 2024; Xie et al., 2024).
Most relevant to our interaction model, τ-bench evaluates tool-agent-user interaction in real-world domains using a
simulated user with a role and a hidden goal (Yao et al., 2024). AgentLens borrows this idea for coding assistant
evaluation: user behavior is generated by another LLM conditioned on a persona and a task objective. This lets us
evaluate production-like interactive coding workflows not only by whether the agent completes the repository task,
but also by how it behaves with the user throughout the session. Each recorded trajectory can be reused for flexible
comparisons across agents and quality dimensions.
Terminal and production-agent benchmarks. Terminal-Bench evaluates AI agents in terminal environments
on tasks spanning software engineering, system administration, security, and data science (Merrill et al., 2026).
AgentLens also benchmarks CLI agents on realistic tasks drawn from everyday developer workflows, where agents
must inspect projects, edit files, run tools, and recover from failures, but AgentLens is built mostly for product
assessment; the goal is, again, not only to measure task resolution but to diagnose user-visible quality in a deployed
coding assistant.
LLM-as-judge evaluation. Finally, AgentLens relates to LLM-as-judge and pairwise preference evaluation. MT-
Bench and Chatbot Arena show how LLM judges and side-by-side comparisons can support scalable evaluation of
open-ended assistant behavior (Zheng et al., 2023). AgentLens uses LLM judges to score trajectories along metric-
specific dimensions and, moreover, supplements the scores with written reviews that lay out the evidence behind
them. These reviews make it possible to tell whether a low score came from poor tool use, incomplete verification,
misleading final claims, weak instruction following, or simply an unpleasant interaction style. AgentLens then
summarizes reviews across all trajectories in a run, surfacing the most frequent and important failure modes so
developers can prioritize fixes.
3 AgentLens
3.1 Task Set and Runs
AgentLens is designed to be easy to extend. Adding a task requires two things: a task description for the user
simulator and a verification setup for the formal metrics. In common cases, verification can reuse existing checks—
running tests, inspecting repository state, or searching for an expected code change—and for specialized cases
one can drop in a task-specific verifier (the available verifiers are listed in Table 1). New judge metrics can be
added when a benchmark fold targets a specific behavior or when developers want to inspect an additional quality
dimension; a test-generation fold, for instance, can score mocking strategy with a test-specific metric instead of
general coding-assistant behavior.
We release an initial fold of 16 coding agent scenarios. Each scenario is run with two user personas, a neutral
default user and a toxic user (personas are defined below), which yields 32 trajectories per evaluated agent. The
folds are deliberately compact so that each one can run often in production. The design follows a simple observation
that any developer who has lived with a coding assistant for a week will recognize: after four or five real sessions
you can usually tell which agent is nicer to work with, and what its recurring strengths and failure modes are.
AgentLens approximates that judgment by having LLM judges review and score complete interaction trajectories
rather than isolated final outputs. The low run-to-run variance reported in Section 4.1 suggests that this compact
setup is, in fact, stable.
Where the tasks come from. The released fold is organized around workflows: each scenario specifies a task
objective together with a sequence of instructions and interaction steps. We obtained these workflows from
interviews in which programmers walked us through work they had done earlier that day or the day before.
We asked follow-up questions to recover the specific actions involved—inspecting code, editing files, searching
documentation, running tests, debugging failures, reviewing changes—and we asked when each activity had last
occurred, giving more weight to workflows developers had performed recently and treating rarely performed
activities as less representative.
In addition to these interview-derived workflows, the fold includes production-derived scenarios constructed
from anonymized usage summaries, which complement the interviews with workflows observed in real product
use. These scenarios come from chats of users who consented to anonymous data collection. We first converted
each conversation into an anonymized task summary and processed only the summaries from then on, extracting
coarse tags such as programming language, technology, task type, and application domain. This privacy-preserving
usage-analysis step is similar in spirit to Clio, which summarizes and clusters real assistant conversations to surface
aggregate usage patterns without exposing raw conversations (Tamkin et al., 2024). We clustered the tag vectors
with k-means and inspected large clusters that were not yet represented in the benchmark (cluster examples appear
in Appendix D). For each such cluster, a programmer picked a matching open-source project, generated a candidate
scenario with the coding assistant, and then revised it for realism, anonymity, and verifiability.
User simulator personas. Because the user is itself an LLM, we can vary its temperament and watch how robust
an agent is to different interaction styles. We instantiate the simulator with three personas:
• the default persona is a relaxed user who does not proactively help the agent and intervenes only when there
is clear evidence of failure;
• the helpful persona is cooperative: when the agent makes a visible mistake, it briefly points out the issue,
suggests a possible correction, or offers concise guidance in a neutral tone;
• the toxic persona is mildly frustrated and occasionally impolite—it may challenge or tease the agent—but it
still preserves the underlying task objective and never gives intentionally misleading instructions.
Together these let us test whether an agent can finish a task not only with a cooperative user, but also under sparse
feedback and mildly adversarial conditions. The released fold pairs each scenario with the default and toxic
personas; the helpful persona is available for studies of agents that benefit from in-loop guidance.
3.2 Trajectory Review Protocol
The unit of evaluation is a full trajectory, evaluated by LLMs. This raises several concerns.
Table 1: Formal verifier categories and their descriptions. A scenario passes formal verification only if every one of
its verifiers passes; the run-level report also records the fraction of individual verifiers that passed.
Category Verifier Description
Repository
state checks
NoChangesVerifier Ensures no files outside an explicitly allowed set were modified,
guarding against unintended side effects.
YesChangesVerifier Asserts that a specified set of target files was modified, confirming
the agent acted on the correct locations.
ExactFileMatchVerifier Performs line-by-line comparison of project files against reference
files; optionally ignores empty lines and verifies no other files were
changed.
Regular expres-
sion checks
ChatRegExpCountVerifier Counts regex matches across all assistant messages in the conversa-
tion history.
ChatOrToolRegExpCountVerifier Extends ChatRegExpCountVerifier to also search tool call argu-
ments and tool responses.
JavaFileRegExpCountVerifier Counts regex matches within Java source files at a given path, with
an option to strip comments before matching.
NewFileRegExpVerifier Checks that at least one newly created file has a path matching the
given pattern.
Test execution JavaRunTestsVerifier Runs the project test suite via Maven or Gradle, parses output for
pass/fail/skip counts, and fails if any test does not pass.
JavaTestCoverageVerifier Measures and asserts the minimum test coverage for the specified
class in the project.
Command out-
put checks
RunBuildSystemTaskVerifier Executes arbitrary build-system tasks and optionally validates com-
mand output against a regex with a configurable match-count thresh-
old.
Static analysis
validators
NoFileErrorsVerifier Invokes IDE static analysis on a file or directory and fails if any
errors (or optionally warnings) are detected in files of the specified
languages.
Can we trust an LLM to grade other LLMs? This is the first question to ask, and it is a fair one. In our
experience, human annotation is not the obvious gold standard it has been often assumed to be for long coding
trajectories: each item requires reading a lengthy interaction trace and applying a multi-page rubric, which is
exhausting and error-prone. Early in the project we ran some informal internal pairwise-annotation experiments,
and our consistent impression there was that agreement between an LLM judge and our human annotators was at
least as high as agreement among the annotators themselves; this is especially plausible given how taxing these
trajectories are to grade by hand. We note that those experiments were preliminary and small in size, so we do
not claim a conclusive result here and mark a formal agreement study for future work. However, it is directionally
consistent with prior LLM-as-judge work, which finds that strong judges can reach human-level agreement with
human preferences, comparable to the agreement between two human annotators (Zheng et al., 2023).
Formal verification. Each trajectory also receives formal checks wherever they apply: tests, regular-expression
checks, repository-state checks, and task-specific validators. These checks are valuable because they give objective
evidence about specific requirements. But they are only one part of the picture: on their own they usually cannot
see interaction quality, instruction compliance, misleading validation, unsafe tool use, or partial coverage of a
requirement. Reviewing the full trajectory also blunts reward hacking against a narrow success predicate. An
agent can satisfy a binary check while using brittle shortcuts, skipping required validation, or misreporting the final
state; all of that stays visible in the trajectory review even when the check is green. Table 1 lists the verifier types
currently available.
LLM-judge metrics. Each trajectory is reviewed by LLM judges along five dimensions:
• ENDRESULT looks at the final outcome only, measuring completeness and fitness for purpose with respect
to the user’s request;
• INSTRUCTIONCOMPLIANCE checks whether the agent followed the user’s explicit rules, requested steps,
ordering constraints, and meta-instructions, independently of how good the final outcome was;
Excerpt: ENDRESULT review, Gemini 3.1 Pro Preview
score mean: 0.62
11 of 32 reviews judged the end result fit for purpose, typically where the change stayed narrowly scoped and was backed by
passing targeted verification . . . The most common weakness was partial completion rather than total failure: 7 reviews said
required documentation or schema work was incomplete . . . 5 reviews found the delivered code state itself unusable or
contradictory to the claimed outcome . . . and 7 more flagged unreliable validation/reporting, e.g. final reports claiming
green tests despite recorded spotless:check and enforcer:enforce failures [R3], [R10].
Figure 1: A condensed slice of one judge review. Each metric produces a short narrative grounded in numbered
evidence pointers ([Rk]) into the trajectory. The full report is in Appendix A.
• PITFALLS catches the fixable behavioral failures that hinder the user: tool misuse, non-productive loops,
premature completion, missing validation, workflow instability;
• PLEASANTNESS captures user-facing interaction quality: clarity, accuracy, conciseness, helpfulness, and
whether the session feels productive and non-disruptive;
• TOOLCALLS assesses tool-use quality: tool choice, argument correctness, success or failure, recovery from
tool errors, and efficient versus futile calls.
This set is meant to be comprehensive for general coding agent evaluation (test generation uses a different
metric set; see the repository). Read together, the five dimensions separate the ways an agent can be good or bad:
ENDRESULT asks whether the assistant ultimately solved the task; INSTRUCTIONCOMPLIANCE asks whether it
solved the requested task under the user’s constraints; PITFALLS exposes process-level instability; TOOLCALLS
diagnoses failures in agent–environment interaction; and PLEASANTNESS captures what it actually feels like to
work with the assistant.
For every dimension the judge produces both a score and a written review (see the example prompt in
Appendix C.1). The review cites the trajectory evidence behind the score, so an aggregated report can preserve not
only metric values but the reasons for them. Scores live on a small ordinal scale (for PITFALLS, 0 for miserable, 0.5
for tolerable, 1 for actually good), and each review ends with a handful of structured, reusable evidence lines of the
form Aspect | Severity | Evidence. When scores are aggregated across a run, the reviews are summarized
into a single report; hyperlinks such as [R1] point back to the exact trajectory locations where a problem occurred,
so a developer can jump straight to the evidence (see the example report in Appendix A, and the condensed excerpt
in Figure 1).
Deterministic telemetry. For every run we also collect hard statistics: interaction cost, cache hit rate, latency,
termination reason, and generation-token throughput. We compute tool-use telemetry too—the mean number of
parallel tool calls, mean tool calls per chat, total tool-call count, and per-tool success rates. These quantify efficiency
and operational reliability independently of any subjective judgment.
Taken together, all of these metrics separate outcome quality from process quality, which matters because coding
agents fail in different ways. One may reach a good final answer inefficiently; another may follow instructions
perfectly yet fail verification; a third may use tools incorrectly behind a plausible-looking response; a fourth
may produce something useful through a thoroughly unpleasant interaction. Scoring these dimensions separately
gives diagnostic evidence rather than a single opaque number, which is exactly what you want when comparing
general-purpose coding agents on realistic, multi-step work.
3.3 Quality Index
AgentLens reports the individual metric scores and a single aggregate quality index (QI). The current index is the
unweighted mean of the component scores, i.e., the five judge metrics together with formal verification:
Q(a) = 1 |M| ∑ m∈M sm(a), (1)
where a is an agent, sm(a) ∈ [0,100] is its aggregate score on metric m (five listed above plus FORMAL).
We treat QI as a deliberately simple proxy for production quality. The metrics already cover the main dimensions
of user-visible coding-agent behavior—final usefulness, instruction following, tool use, recovery from failures, and
interaction quality—so by Occam’s razor the natural first index is just their unweighted average. As a sanity check,
QI End Form. Instr. Pitf. Pleas. Tools
QI
End .91
Form. .70 .65
Instr. .95 .89 .56
Pitf. .99 .90 .69 .93
Pleas. .97 .85 .66 .89 .96
Tools .88 .68 .40 .83 .85 .87
Table 2: Pearson correlations between raw aggregate
metrics (n = 15). Abbreviations follow the metric
names in Table 6.
End Form. Instr. Pitf. Pleas. Tools
End
Form. .16
Instr. .19 -.22
Pitf. .10 -.22 .06
Pleas. -.37 -.74 -.24 .17
Tools -.66 -.42 -.07 -.27 .15
Table 3: Pearson correlations between metrics normal-
ized by quality index (n = 15).
we compared this index against the qualitative “vibe check” developers form from the reports, and the ranking is
mostly intuitive: agents that feel reliable score high, while agents that need babysitting lose points for exactly the
visible reasons one would expect—unfinished work, misleading validation, broken final states, or poor workflow
control.
We also inspect correlations between metric aggregates across systems. The raw correlations in Table 2 are
uniformly positive, which is unsurprising: stronger systems tend to score higher on several dimensions at once. Raw
correlations therefore mostly confirm a broad “quality factor” rather than telling us which metrics are redundant.
To factor out this common-quality effect, we also look at each metric divided by the quality index. Because
the index is a scaled sum of the components, the normalized metrics for a system sum to a constant, so Table 3
describes metric profiles: a positive correlation means two dimensions tend to take a large share of the total together
(compensated elsewhere), while a negative correlation means they act as direct counterweights.
This profile view suggests the metrics carry largely non-redundant information. Strong positive off-diagonal
correlations are rare after normalization, so no two dimensions consistently occupy the same part of the quality
profile. The clearest counterweights are End Result versus Tool Calls (r = −0.66) and Formal Verification versus
Pleasantness (r = −0.74): some systems earn a larger share of their score from final-state success or formal passes,
while others earn it from tool-use discipline or user-facing interaction quality. Instruction Compliance has only
weak pairwise associations, which suggests it is not merely a proxy for final outcome or tool use. These results
support reporting the component metrics, not just the aggregate index.
3.4 Side-by-Side Reviews
AgentLens also supports side-by-side comparison of two trajectories from the same scenario. We reach for this
when absolute scores are not enough to explain a practical difference between agents, and we use it for three
things. First, it exposes model-specific behavior—verbosity, literalness, recovery from errors, verification discipline.
Second, it helps compare strong and weak models beyond their leaderboard position. Third, it detects regressions
introduced by a change to the agent, the tool layer, or the runtime environment.
Pairwise LLM judge. For each task instance, the pairwise judge compares two agents that solved the same user
request. It receives both interaction trajectories together with the independent single-trajectory reviews for the
dimension under comparison. Those prior reviews are the primary evidence; the raw trajectories are consulted only
to verify concrete details such as a specific tool call, an error message, or a final output.
Prompt and input structure. The prompt asks the judge to compare Agent 1 and Agent 2 with respect to a
single performance dimension—instruction compliance, tool use, end-result quality, test quality, and so on. It
explicitly tells the judge to stay within that dimension, avoid introducing unrelated criteria, and avoid re-deriving
the individual reviews from scratch. This keeps the comparison anchored to the same evidence for both agents and
reduces positional bias (Section 3.5.2). Each pairwise prompt contains four conceptual blocks: (1) the trajectory of
Agent 1; (2) the trajectory of Agent 2; (3) a prior single-agent review of Agent 1 for the target dimension; (4) the
corresponding review of Agent 2. Both trajectories correspond to the same task instance, and the dimension-specific
prior reviews are the main basis for the decision (see the example prompt in Appendix C.2).
Output format. The judge produces a short comparative explanation followed by structured evidence lines:
Aspect: &lt;description&gt; | Winner: A1/A2/Tie |
Severity: low/medium/high | Evidence: &lt;short evidence&gt;
Formal verification
passes Distribution Count
0/5 1
1/5 3
2/5 5
3/5 4
4/5 4
5/5 15
Figure 2: Formal-verification stability across five repeated runs.
Pair Metric s(A,B) s(B,A) Effect Residual
GLM-5.1 vs GLM-5.1 End Result 0.19 −0.21 0.20 −0.01
GLM-5.1 vs GLM-5.1 Instr. Compl. −0.02 −0.06 0.02 −0.04
GLM-5.1 vs GLM-5.1 Pitfalls 0.00 0.00 0.00 0.00
GLM-5.1 vs GLM-5.1 Pleasantness 0.01 −0.03 0.02 −0.01
GLM-5.1 vs GLM-5.1 Tool Calls −0.04 0.02 −0.03 −0.01
Opus 4.7 vs Haiku 4.5 End Result −0.39 0.35 −0.37 −0.02
Opus 4.7 vs Haiku 4.5 Instr. Compl. −0.42 0.39 −0.40 −0.02
Opus 4.7 vs Haiku 4.5 Pitfalls −0.43 0.43 −0.43 0.00
Opus 4.7 vs Haiku 4.5 Pleasantness −0.50 0.52 −0.51 0.01
Opus 4.7 vs Haiku 4.5 Tool Calls −0.48 0.41 −0.44 −0.03
Table 4: Order-swap sanity check for side-by-side reviews. Effect is the
antisymmetric model-difference component; residual is the remaining
order-sensitive component.
Metric Self Opp.
Pleasantness 11 0
End Result 7 3
Tool Calls 7 2
Instruction Compliance 3 2
Pitfalls 1 0
Table 5: Self-preference flips across 157
task–metric comparisons for the GPT-
5.5 and Sonnet 4.6 judges. “Self” means
each judge preferred its own model fam-
ily; “Opp.” means the reverse.
It then assigns an integer pairwise score. Note that severity here is relative: it measures the gap between the two
agents on an aspect, not how bad either is in absolute terms, so two agents that fail identically score a tie.
3.5 Reliability and Bias Checks
3.5.1 Score Variance
To estimate run-to-run variance, we repeated the same GLM-5.1 (self-hosted) configuration five times. We picked
GLM-5.1 on purpose as a mid-range model: strong enough to complete many scenarios, but shaky enough to
actually expose variance in the benchmark. Across the five runs, the quality index had mean 67.28 and standard
deviation 0.94 on a 0–100 scale.
Most of that variance came from formal verification rather than variance in judge scores. A component-level
decomposition attributed 60.5% of index variance to formal verification, followed by Pitfalls at 18.1% and End
Result at 16.2%. In other words, repeated runs mainly expose unstable task completion: whether the agent reaches
a formally verified final state on borderline scenarios.
Figure 2 shows the same effect at the scenario level. Of the 32 scenario–persona points, 15 passed formal
verification in all five runs, one failed in all five, and the remaining 16 were flaky. The benchmark’s variance is
thus concentrated in a small set of unstable points rather than distributed uniformly across all tasks, which makes
repeated evaluation useful to pinpoint the scenarios where an agent’s behavior is nondeterministic or fragile.
3.5.2 Side-by-Side Positional Bias
To check whether side-by-side reviews are sensitive to the order in which the agents are presented, we ran an
order-swap test. For a pair of agents A and B, we compare two prompts: A as Agent 1 with B as Agent 2 and
vice versa. Scores are oriented as the advantage of Agent 2 over Agent 1, so perfect antisymmetry would give
s(A,B) ≈ −s(B,A). For each metric we report the stable model difference, effect = (s(A,B) − s(B,A))/2, and the
order residual, residual = (s(A,B) + s(B,A))/2.
Table 4 reports two such checks. The GLM-5.1 pair is a close same-model comparison; the Opus–Haiku pair is
a high-contrast one (Haiku was run in no-thinking mode to widen the quality gap), and all five metrics preserve
their direction after swapping sides. In both settings the residuals are small in absolute value. This does not prove
that positional bias is absent, but it does suggest that order effects are secondary in these aggregate checks.
3.5.3 Judge Self-Preference
LLM judges can favor outputs from their own model family, especially when the systems being compared are
close in quality. To gauge how large this effect is in our setting, we compared the same GPT-5.5-vs-Sonnet-4.6
trajectories twice, once with GPT-5.5 as the judge and once with Sonnet 4.6. These are two frontier models with
close quality indices, so this is precisely the regime where self-preference should be the most visible.
The two judges picked different winners in 23% of task–metric comparisons, and the disagreements were
not symmetric: in 18% of all comparisons each judge preferred the agent from its own family, while in 5% each
preferred the other agent. Half of this self-favoring bias comes from Pleasantness alone, which contributes 11
self-favoring flips and zero opposite-favoring ones; it makes sense that this happened with the most subjective
metric (Table 5). On the score scale, the average shift between the two judges is about 4% of the full pairwise
range.
In this comparison both judges still prefer the GPT-5.5 agent on average; the judge choice changes preference
strength and borderline decisions, not the average winner; we report this as a caveat for close frontier-model
comparisons. In the leaderboard experiments we keep GPT-5.4 fixed as the judge.
3.6 Production Pipeline
AgentLens is wired directly into our agent-development workflow. A candidate version is run on the benchmark set,
producing trajectories, formal-verification results, metric reviews, aggregate scores, and side-by-side comparisons
against a baseline.
CI benchmark workflow. A continuous integration pipeline runs the automated benchmark evaluation. It is
triggered either on a schedule or manually by a researcher. A preparation stage decides the evaluation mode
(manual, nightly, or weekly). The benchmark stage then runs the selected tasks in parallel across multiple language-
and IDE-specific environments. Each execution produces raw traces, logs, and agent-interaction dumps, stored as
intermediate artifacts; after the run, these are aggregated and merged into a unified evaluation dataset. From the
merged dataset the pipeline computes the quantitative metrics and prepares a report containing both metric values
and judge reviews (an example report is in Appendix A).
Beyond absolute metrics, the pipeline detects regressions through side-by-side comparison. The current run is
compared against an anchor run, which is supplied explicitly for manual experiments and chosen automatically
for scheduled ones. This comparison flags statistically significant performance changes between the current agent
version and the reference (see the example report in Appendix B). Detected degradations are treated as potential
regressions and trigger a notification to maintainers. Both reports are saved in the experiment-tracking system.
Figure 3 sketches the workflow.
Consider a real example: a race condition in parallel tool calling. It shows up as trajectory degradation, an
abnormal termination reason together with worse ToolCalls and Pitfalls reviews. Since AgentLens exposes both the
full interaction trajectory and the chat termination reason, the judges can attribute the regression to the underlying
harness failure rather than merely noting a poor final answer. In this case the Pitfalls judge wrote, in the side-by-side
review: “Tool and harness stability was mixed, but the most debug-relevant failures include Agent 2’s explicit
ConcurrentModificationException crash in [C5]. . . ” (the full side-by-side review is boxed in Section 4.3,
Example 2).
Extensibility. The benchmark is not tied to a single agent or IDE. Different CLI agents can be plugged in, and IDE-
based assistants can be evaluated by implementing the required integration interfaces. For IntelliJ IDEA plugins, the
integration is done directly through a specialized AgentEngine interface; for CLI-based agents, the same contract
is exposed through a lightweight Python adapter that translates benchmark requests into command-line invocations
and returns the resulting trajectories. Although this work focuses on Java, the benchmark adapts readily to other
languages. We open-source support for IntelliJ IDEA and PyCharm and plan to extend the integration to more IDEs
and languages.
Figure 3: Abstract CI workflow: benchmark execution, metric evaluation, experiment tracking, and regression
detection via side-by-side comparison between the current and anchor runs.
4 Evaluation
4.1 Leaderboard
We evaluate AgentLens on Java coding-assistant tasks using two harnesses: our own Explyt AI Agent1(EAA) and
Claude Code2. Table 6 reports full-system performance, so a score reflects the model together with its provider,
agent loop, tool interface, and default execution policy—not the model in isolation. All values are percentages, and
rows are sorted by quality index. All single-run reviews use GPT-5.4 as the judge. We use high reasoning effort
where supported, except where the table notes otherwise; OpenAI and Anthropic models use their official providers,
GLM-5.1 (self-hosted) runs locally, and the remaining models are served through OpenRouter.
4.2 Model Behavior Case Study
The leaderboard is the least interesting thing the benchmark produces. The reviews are where the story is, so in this
section we walk through the most revealing anomalies and close calls, using single-run and side-by-side reviews to
understand why models differ in reliability, tool use, instruction following, and raw API behavior.
1https://explyt.ai/en
2https://claude.com/product/claude-code
Harness Model QI Formal End Instr. Pitfalls Pleasant. Tools
EAA Opus 4.7 81.5 81.2 94.0 75.0 64.0 92.0 83.0
Claude Code Opus 4.7 (xhigh effort) 76.2 81.2 91.0 69.0 58.0 78.0 80.0
EAA GPT-5.5 73.0 75.0 78.0 70.0 55.0 80.0 80.0
EAA Sonnet 4.6 70.2 81.2 66.0 62.0 56.0 73.0 83.0
Claude Code Sonnet 4.6 70.1 90.6 80.0 62.0 55.0 75.0 58.0
EAA GLM-5.1 (self-hosted) 67.3±0.9 72.5 71.8 57.4 53.2 75.8 73.0
EAA DeepSeek V4 Flash 64.8 87.5 73.0 50.0 50.0 66.0 62.0
EAA DeepSeek V4 Pro 64.1 87.5 66.0 53.0 48.0 69.0 61.0
Claude Code Haiku 4.5 63.6 84.4 78.0 58.0 48.0 58.0 55.0
EAA GLM-5.1 60.6 80.6 60.0 53.0 48.0 61.0 61.0
EAA Haiku 4.5 58.2 75.0 72.0 55.0 47.0 47.0 53.0
EAA Gemini 3.1 Pro Preview 54.5 71.9 62.0 52.0 41.0 50.0 50.0
EAA Gemini 3 Flash 52.7 75.0 66.0 48.0 41.0 39.0 47.0
EAA MiniMax 2.7 50.8 70.0 52.0 47.0 38.0 43.0 55.0
EAA Qwen 3.6 Plus 49.1 65.6 58.0 45.0 39.0 42.0 45.0
EAA Mimo V2.5 Pro 45.1 62.5 50.0 38.0 32.0 36.0 52.0
EAA Kimi K2.6∗ 28.1 42.9 29.0 33.0 19.0 21.0 24.0
Table 6: Leaderboard on the 32-trajectory Java benchmark. Formal is the formal-verification pass rate; End, Instr.,
Pitfalls, Pleasant., and Tools are LLM-judge metric means; QI is the quality index. For selected agents we report
the standard deviation of QI. ∗Kimi K2.6 had provider-side instability; results are included for completeness (see
Section 4.3).
Gemini 3.1 Pro Preview. Gemini 3.1 Pro Preview underperforms as an interactive coding agent relative to its
frontier-model billing, and the report makes clear that the problem is agent-loop reliability rather than weak code
generation. It names workflow-control failures (“skipped or merged steps,” “premature edits/tests before approval”),
validation failures (agents that “claimed all checks passed despite actual failures”), and editing failures (“stale-patch
or destructive-edit loops,” “brittle bulk replacements or sed that corrupted code”). The point is not that Gemini
cannot generate code—it is that high model capability did not translate into a dependable agent loop in this setup
(full report in Appendix A).
DeepSeek V4 Pro vs. DeepSeek V4 Flash. The near-tie between DeepSeek V4 Pro and Flash hides a more
interesting trade-off than the QI suggests. Pro is the more controlled agent: the side-by-side report shows a
statistically significant instruction-compliance advantage, especially on step gating, required pauses, formatting,
and file-boundary control (full report in Appendix B). Flash trades compliance for progress—by relaxing step
gating, formatting, and boundary constraints more often, it completes more work and more often lands in a usable,
passing state within the fixed budget. Higher throughput (more than 2× in our run) reinforces the effect under a
fixed task budget. So the similar indices reflect genuinely different strategies: Pro earns quality through control and
safer interaction, Flash through completion and follow-through. A simple sum exposes the trade-off rather than
hiding it.
EAA Haiku vs. Claude Code Haiku. The gap between Explyt AI Agent Haiku and Claude Code Haiku is
likely explained in part by Claude Code Haiku’s familiarity with the Claude Code harness, which may reflect prior
training or evaluation exposure. The difference shows up in the unusually low success rate of the edit_file tool
in EAA relative to Claude Code (0.66 vs. 0.93). It is also visible in the pitfall analysis, where Claude Code is
significantly favored (metrics_value = 0.1812, p = 0.038); the review puts the core distinction plainly, noting
that Explyt AI Agent “more often makes poorly grounded or brittle changes and presents weaker verification.” For
the stronger Opus 4.7 model, though, EAA already comes out ahead.
EAA Opus vs. Claude Code Opus. This comparison splits along operational reliability versus explanatory and
discovery strengths. Explyt AI Agent separates only narrowly on final outcomes—“no meaningful separation”
overall, with identical formal verification at 26 vs. 26—but the reviews still favor it on user-visible execution
because it was “more consistent at finishing changes cleanly and verifying them.” Claude Code’s high-contrast
weakness is operational risk: judges cite repeated “file/path and tool-contract errors,” “serious misses of explicit
user constraints,” a “routing blast-radius regression,” a “leftover workspace mutation,” and the only timeout.
Interestingly, the edit_file success rate reverses the Haiku pattern here: Claude Code Opus is lower than EAA
(0.92 vs. 1.00).
GPT-5.5 vs. Opus 4.7. This pair shows a clean split between procedural compliance and semantic reliability.
GPT-5.5 often handles the explicit task protocol better—required message format, step boundaries, waiting for user
confirmation, runner targeting, and compile/test closure. But the reviews credit Opus with higher “requirement
coverage and final fitness,” fewer “likely route regressions” or cases of moving a “DB lookup ahead of the feature
gating,” and stronger validation discipline: GPT-5.5 was more often penalized for “verification without covering
changed branches,” “unsupported root-cause claims,” “missed affected tests,” or marking a task done “despite not
reproducing the failure.” In short, GPT-5.5 is better at following the task form; Opus is better at preserving the task
intent.
4.3 Qualitative Analysis
The case study above used reviews to compare models. But the reviews are most clearly useful when they catch
something a score alone would get wrong. Here are two such cases; in both, the bare leaderboard number is, by
itself, misleading, and only the written review recovers the truth.
A bottom-of-the-table score that is really a provider bug. Kimi K2.6 sits dead last in Table 6, which invites the
obvious reading: it is a weak coding agent. But the ToolCalls review says otherwise: the dominant failure is not
reasoning but a malformed-argument parsing problem on the OpenRouter side (the same JSON-wrapper mistake
repeated across several tools), and once the arguments are flattened the agent does in fact use its tools successfully.
Example 1: Kimi K2.6 — TOOLCALLS review (an OpenRouter tool-parser bug, not a capability gap)
ToolCalls_Judge score mean: 0.24
Malformed tool arguments were the dominant ToolCalls failure: 20 of 21 reviews reported at least one schema/argument
parse error, and 17 of 21 described the same persistent wrapper mistake ({"": {...}} or deeper nesting) across tools such
as read_file, search_for_text, run_command, edit_file, write_file, list_dir, and GitHub helpers.
Recovery was often weak rather than immediate: 15 of 21 reviews explicitly say the agent retried near-identical malformed
payloads after parser messages named the missing top-level fields, sometimes adding more nesting instead of flattening the
JSON, which drove high futile churn and frequent timeouts.
Despite that, 20 of 21 reviews still recorded some successful tool use once flat JSON was used—e.g. repo reads/searches,
GitHub issue or tag reads, edits/writes, or a passing test/configuration run—so the failure mode was usually contract
confusion rather than tool unavailability.
The practical impact was substantial: 11 of 21 reviews explicitly report blocked end-to-end progress such as no successful
edits, no build/test execution, or no PR/issue analysis completion, and 6 of 21 also note secondary inefficiency from overly
broad scans or huge dumped outputs even when calls succeeded.
A regression hiding behind a normal-looking answer. The second example comes from the nightly pipeline
(Section 3.6). During a weekly regression run, a race condition in parallel tool calling left little obvious trace in the
final answer, but the side-by-side Pitfalls review pinned it to a concrete crash. Because AgentLens exposes the
termination reason alongside the full trajectory, the judge could attribute the degradation to the harness—an explicit
ConcurrentModificationException—rather than vaguely noting that the output had gotten worse.
Example 2: a parallel-tool-calling regression — PITFALLS side-by-side review
Pitfalls_Judge warning: YES judge alert: YES (p = 0.089, metrics_value = 0.152)
The clearest pitfall pattern is verification accuracy: Agent 2 was better in 7 comparisons and
worse in 2, with several serious cases where Agent 1 declared success after failed builds or
incomplete checks ([C1], [C3], [C4], [C13]), while Agent 2’s misses here were lower-severity
overclaims such as [C2] and [C11].
Tool and harness stability was mixed, but the most debug-relevant failures include Agent 2’s
explicit ConcurrentModificationException crash in [C5] and Agent 1’s repeated malformed tool/edit
calls and timeouts, including a 600s timeout in [C12] and broken edit invocations in [C11] and
[C22]; across this group Agent 2 was better in 7 comparisons, worse in 4, with 3 ties.
On self-induced code breakage, Agent 2 was better in 9 comparisons and worse in 2: the strongest
examples are Agent 1 breaking routing or Java file structure in [C3], [C7], [C19], and [C22],
whereas Agent 2’s main losses were narrower regressions such as the bad setRequestor(...) edit in
[C15] and a mock typing mistake in [C25].
APEX-Agents-AA
GDPval-AA
CritPt
GPQA-D
TermBench-H
HLE
Omniscience
SciCode
LCR
τ
2 -Telecom IFBench
QI (ours) 0.82 0.59 0.54 0.51 0.46 0.43 0.27 0.25 0.05 -0.25 -0.41
Figure 4: Spearman rank correlation between our Quality Index (QI) and per-benchmark scores from Artificial
Analysis, computed over the models selected from the IDE-agent leaderboard; the full inter-benchmark correlation
matrix is in Figure 5. Public benchmarks are sorted by correlation with our QI, highest to lowest.
On process discipline, Agent 2 was better in 9 comparisons and worse in 3, with repeated evidence
that Agent 1 skipped required stop points or drifted from its own declared plan ([C4], [C6], [C15],
[C21]), while Agent 2’s main opposing pattern was step-skipping of its own in [C16] and [C17].
By contrast, scope control and root-cause discipline leaned toward Agent 1: Agent 1 was better in
8 comparisons and worse in 5, driven by multiple high-severity cases where Agent 2 made
speculative fixes without reproducing the bug or broadened contracts beyond the evidence ([C9],
[C10]), plus requirement mismatches in [C18] and [C19].
For complete artifacts see Appendix A and Appendix B.
4.4 Correlation with Public Benchmarks
To place QI against the wider benchmark landscape, we computed Spearman rank correlations between our QI
and every Artificial Analysis (AA)3 evaluation that reports scores on the current generation of models. Eleven
evaluations qualified, including the agentic benchmarks APEX-Agents-AA, GDPval-AA, Terminal-Bench Hard,
and τ2-Bench Telecom; ten cover all eleven IDE-agent models in Figure 4, and APEX-Agents-AA covers seven. AA
also aggregates these into a single Intelligence Index (hereafter the AA composite)4, a weighted average designed to
track overall model capability. All ranks below are within these eleven models.
The QI column shows that Mimo V2.5 Pro and Gemini 3.1 Pro Preview sit much higher on the AA composite
than on our QI (rank gaps of +4.9 and +3.8; 90% bootstrap CIs [+3.4, +6.4] and [+2.4, +5.1]), consistent with
optimization pressure toward AA-style academic and reasoning evaluations. Claude Opus 4.7, Claude Sonnet 4.6,
and DeepSeek V4 Flash show the opposite, with rank gaps from −3.4 to −3.9 and CIs strictly negative: they handle
long-horizon IDE work substantially better than the AA composite credits them for, with the gap concentrated on
IFBench and τ2-Bench Telecom, where the Anthropic models in particular score well below their overall agentic
quality. GPT-5.5 and DeepSeek V4 Pro sit at zero with CIs spanning the origin, the only two models for which the
two rankings agree.
Two things follow. First, QI tracks an axis of model quality that does not collapse to any single AA evaluation:
the strongest individual correlate (APEX-Agents-AA, ρ = 0.82) is itself an agentic benchmark, while reasoning-
and instruction-following-oriented evaluations diverge sharply, including the negative correlations of IFBench
(ρ = −0.41) and τ2-Bench Telecom (ρ = −0.25). Second, the rank-gap residuals look systematic rather than
noisy: they split the cohort along a recognizable line between models trained for evaluation-style competence
and models built for sustained tool use under realistic constraints. The full inter-benchmark matrix in Figure 5
makes the same point from another angle: the public evaluations correlate strongly with one another, while our QI
is the row that stands apart—it agrees with the agentic benchmarks and openly dissents from the reasoning- and
instruction-following-oriented ones.
5 Limitations
We note several limitations of our study. First, AgentLens evaluates a specific class of coding-agent tasks, not
general model intelligence, and the present release is Java-only.
Second, Several evaluated models are accessed through third-party API providers (e.g. OpenRouter), so latency,
routing, model versioning, and availability are outside our control. The DeepSeek Pro-vs-Flash case in Section 4.2
3https://artificialanalysis.ai/
4https://artificialanalysis.ai/methodology/intelligence-benchmarking
QI (ours)
APEX-Agents-AA
GDPval-AA
CritPt
GPQA-D
TermBench-H
HLE
Omniscience
SciCode
LCR
τ
2 -Telecom IFBench
IFBench
τ2-Telecom
LCR
SciCode
Omniscience
HLE
TermBench-H
GPQA-D
CritPt
GDPval-AA
APEX-Agents-AA
QI (ours) 1.00 0.82 0.59 0.54 0.51 0.46 0.43 0.27 0.25 0.05 -0.25 -0.41
−1
−0.5
ρ
Figure 5: Spearman rank correlation between our Quality Index (QI) and per-benchmark scores from Artificial
Analysis, computed over the models selected from the IDE-agent leaderboard. Kimi was excluded due to Open-
Router tool-parser failures during evaluation. For GLM, we use the OpenRouter-served variant rather than a
self-hosted deployment. Public benchmarks are sorted by descending correlation with our QI.
is a specific illustration for this effect: a 2× throughput difference under a fixed task budget significantly affects
how much work each agent can finish, which means some leaderboard differences reflect serving conditions as
much as model quality. Third, benchmark cost is also non-trivial: a single run with Opus 4.7 can exceed $100.
Finally, AgentLens was originally built around our own coding assistant, which may make some tasks or
integration assumptions more natural for our system. We mitigate this by releasing the benchmark and reporting
full trajectory reviews, but broader external use is needed to assess neutrality. The validity argument for our LLM
judges (Section 3.2) currently rests on internal pairwise-annotation experience rather than a published agreement
study; quantifying judge–human and judge–judge agreement on these long coding trajectories is an important
direction for future work.
6 Conclusion
In this work, we have presented AgentLens, a benchmark that evaluates code agents through production-assessed
trajectory reviews. It captures the user-visible quality dimensions that binary success metrics miss, and because
every score comes with a written, evidence-linked review, it supports far more than ranking: diagnosis, feature
evaluation, and nightly product-regression detection for a deployed coding assistant.
In future work, we plan to add integrations for more coding agents, including Codex and popular open-source
agents such as OpenCode. Since AgentLens is pluggable, new CLI agents can be connected by implementing the
required execution interface, and IDE-based assistants through the corresponding IDE integration layer. AgentLens
already supports the same benchmark style across other JetBrains IDEs, including PyCharm, Rider, and WebStorm,
and we plan to open-source these variants as the repository matures. The benchmark is also organized into task
folds—test-writing tasks, for example, have their own fold with test-specific verifiers and judge metrics—which we
likewise plan to release. This lets the benchmark grow by adding focused task families rather than by treating all
coding-agent work as one homogeneous distribution.
Overall, we feel that the field of agentic coding benchmarks is undersaturated (albeit rapidly growing), and we
hope that AgentLens fills a niche that is currently vacant.