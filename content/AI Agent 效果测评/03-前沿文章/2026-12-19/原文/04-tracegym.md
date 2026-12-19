# 原文存档｜TraceGym: Failure-Driven Environment Synthesis for Training Terminal Agents

> 来源：arXiv:2612.23755v1（cs.AI）　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.23755
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

LLM agents are increasingly used to solve tasks in terminal environments, yet they still make frequent mistakes. These failures are a valuable learning signal, because the same kinds of errors, such as declaring success without checking the output, recur across otherwise unrelated tasks. Prior work uses such failures as feedback at inference time, fine-tunes on corrected trajectories, or synthesizes new tasks around the capability that failed. However, none of them makes the agent revisit the situation in which it erred and learn to act correctly there. We introduce TraceGym, a fully automated pipeline that turns an agent’s failures into executable training environments, each placing the agent back in a situation where it made a wrong decision so that it can learn the right one. It has three stages. Failure diagnosis distills the agent’s errors into failure contracts, reusable specifications of a wrong decision and its correct alternative. Environment synthesis recreates each contract in tasks drawn from a separate training pool, through a minimal change that leaves the task’s objective and verifier intact. Training then uses this existing verifier as the only reward, so no new reward design is needed. From failures of Qwen3.6-27B on Terminal-Bench 2.1 and a task pool disjoint from the benchmark, TraceGym produces 225 training environments. Training the same model on these environments, without teacher demonstrations, raises its Terminal-Bench 2.1 success from 48.8% to 56.2%, above the 50.3% of reinforcement learning on the same pool evaluated under the same protocol. On TerminalWorld-Verified, an out-of-distribution benchmark, success rises from 44.5% to 50.0%, and Qwen3.5-4B, a model whose failures were not used, also improves on both benchmarks.
Left: for the 10 most widespread failure codes, an informational file is added to tasks of a benchmark-disjoint pool; the 225 that make the model fail with the intended code are kept for training. Middle: Tmax-27B is RL on the same model and pool. Right: targeted codes fall more on average, but the gap is within noise.
1  Introduction
Figure 1: Overview of TraceGym. On a Terminal-Bench 2.1 task, the agent re-reads the line it wrote, declares it correct, and is rejected because the line is wrong (\raisebox&#123;-.9pt&#125;&#123;\scriptsize1&#125;⃝). Its wrong decision is to take this self-check as proof instead of checking independently (\raisebox&#123;-.9pt&#125;&#123;\scriptsize2&#125;⃝). TraceGym adds to Task B, a task from the benchmark-disjoint TMax-15K pool, one note that invites the same self-check while the instruction and verifier stay unchanged (\raisebox&#123;-.9pt&#125;&#123;\scriptsize3&#125;⃝), and the same model practices in such tasks with each task’s verifier as the only reward (\raisebox&#123;-.9pt&#125;&#123;\scriptsize4&#125;⃝).
LLM agents increasingly work in the terminal, where they complete real-world tasks, such as fixing software, configuring systems, and reimplementing research methods, through long sequences of shell commands [22, 7]. Terminal benchmarks and training pools check each task with an executable verifier, which returns one pass-or-fail score per trajectory [16, 6]. Agents still fail on many of these tasks [38], and the score records each failure without turning it into a better agent, for three reasons. First, it does not say which of the agent’s many decisions caused the failure [11], although the trajectory often shows it, such as declaring success after only re-reading its own output, as in Figure 1, or trusting an unverified log. Second, it does not show the correct action, so there is nothing to imitate. Third, each failure is one instance on one task, and when that task belongs to an evaluation benchmark, it cannot be used for training [32]. These obstacles are worth overcoming because the same kinds of errors recur across otherwise unrelated tasks [9, 48, 4], so an agent that learns to avoid an error in one task may avoid it in many.
Existing routes each remove one of these obstacles. Reflection and diagnosis methods locate the wrong decision and turn it into feedback on prompts, workflows, or later attempts, but only at inference time, so the policy itself is unchanged [36, 48, 4]. Fine-tuning on error-correction trajectories supplies the correct action, but the agent learns it by imitating corrections in trajectories collected beforehand, not by choosing it in its own rollouts [12, 47]. Environment synthesis supplies many new tasks in which the agent learns from real interaction [37, 10], but mostly decides what to build from coverage, diversity, or difficulty rather than from the agent’s own failures [47, 27, 19, 35, 5]. Its failure-driven variants [28, 15, 18] are capability-oriented: they build a new task, often with a new reward, that exercises the task or capability that failed, rather than the specific decision the agent got wrong. None of these routes places the agent back in the situation in which it erred and rewards it for acting correctly there.
We introduce TraceGym, a fully automated pipeline that turns an agent’s failures into executable training environments, each placing the agent back in a situation where it made a wrong decision so that it can learn the right one. Figure 1 follows one failure through the pipeline’s three stages. Failure diagnosis groups errors into recurring failure codes and fixes, for each code, a failure contract that states the wrong decision and its correct alternative. In the example, the agent takes a re-read of its own output as proof of correctness (\raisebox&#123;-.9pt&#125;&#123;\scriptsize1&#125;⃝). This invalid-verification error recurs across 30 benchmark tasks, and its contract contrasts the self-check with an independent check (\raisebox&#123;-.9pt&#125;&#123;\scriptsize2&#125;⃝). Environment synthesis recreates the contract in tasks from a benchmark-disjoint pool by adding one informational artifact, here a note that invites the same self-check, while the instruction and verifier stay unchanged, so each contract yields many practice instances (\raisebox&#123;-.9pt&#125;&#123;\scriptsize3&#125;⃝). The artifact recreates the situation rather than the error: it supplies the conditions under which the contract’s wrong decision looks reasonable, so an agent that reads it faces the original choice, but nothing forces the wrong option and the unchanged verifier rewards the correct one. Training then uses the task’s own verifier as the only reward, so the correct action need not be shown: the model that produced the failures finds it in its own rollouts without seeing the contract, and learns it through rejection fine-tuning [44, 43] followed by GRPO [33] (\raisebox&#123;-.9pt&#125;&#123;\scriptsize4&#125;⃝).
We instantiate TraceGym on failures of Qwen3.6-27B on Terminal-Bench 2.1, drawing training tasks from TMax-15K [16], a pool disjoint from the benchmark. Training the same model on these environments raises its Terminal-Bench 2.1 success from 48.8% to 56.2%, above the 50.3% of Tmax-27B, which applies reinforcement learning to the same model on the same pool, evaluated under the same protocol. Because the failures come from one model on one benchmark, we also test beyond them: the environments raise success on another benchmark with different tasks, and a smaller model whose failures were never used also improves on both benchmarks.
In summary, we make the following contributions:
•	• Failure-driven environment synthesis. We propose TraceGym, a fully automated pipeline that turns agent failures into failure contracts and recreates each one in existing tasks by adding an informational artifact, with each task’s verifier as the only reward.

•	• TraceGym environments. From 120 failures of Qwen3.6-27B on Terminal-Bench 2.1, we construct 2,110 statically validated environments for ten failure codes across all 9 TMax-15K domains, including 225 training environments where the model failed with the intended code.

•	• Results. Training on the 225 environments without teacher demonstrations raises Terminal-Bench 2.1 success by +7.4 points, more than reinforcement learning on TMax-15K, mainly via fewer wrong answers. Success also rises on TerminalWorld-Verified and for Qwen3.5-4B.

2  Related Work
Failure trajectory analysis.
Failure trajectory analysis connects recurring error patterns with the decisions that cause individual runs to fail. Taxonomy-based benchmarks make errors comparable across tasks by organizing annotated traces into reusable categories [9]. Within a trajectory, however, attribution must identify the responsible agent or critical step [45], while separating an initiating error from its downstream consequences. Constraint-violation evidence [2] and dependency-guided tracing [31] provide complementary ways to ground this diagnosis in execution history. These analyses also support agent improvement: localized corrective feedback enables recovery [48, 20], while adaptive failure taxonomies guide candidate selection, prompt and workflow optimization, and runtime feedback [4]. TraceGym uses failure diagnosis to construct executable training environments for updating model parameters, targeting improvements in the learned policy beyond inference-time feedback and workflow optimization.
Environment synthesis for agents.
Environment generation provides executable settings for such practice. For terminal agents, TermiGen constructs verifiable tasks and environments through iterative refinement [47]. Beyond terminal tasks, CodeGym derives tool-interactive environments from coding problems [10]. Capability-targeted methods make desired behaviors an explicit construction input: NexForge converts high-level requirements into executable tasks and expert trajectories [46], while TRACE contrasts successful and failed trajectories to identify capability deficits, then synthesizes environments with rewards for exercising each capability [18]. Like TRACE, TraceGym uses failure evidence to target practice. It adds bounded, task-local information to a compatible existing task while preserving the source instruction, objective, and verifier. The resulting interactions retain the original task-completion reward rather than a newly defined capability-specific reward, and we train one full-parameter policy rather than one adapter per capability. SkillRL distills successful and failed trajectories into a skill library that is retrieved into the prompt at inference [39], and OpenSkill refines in-context skills against self-built virtual tasks [40]; TraceGym’s contracts never enter the policy’s context, so improvements must be learned into the weights.
Training on failures.
Two lines of work train the policy on failures. Error-correction fine-tuning supplies the corrective action as a demonstration: AgentRefine has a strong LLM simulate interactions in which errors are followed by refinements, and fine-tunes on them with the erroneous turns masked [12], while TermiGen has its trajectory generator inject errors and then recover from them [47]. The trained agent thus imitates corrections that another model wrote beforehand; in TraceGym, the trained model must find the correct action in its own rollouts, and the original verifier rewards it. Failure-driven environment synthesis instead builds new tasks from failures: WebRL generates new instructions from those the agent failed and scores them with a learned outcome reward model [28], HardGen builds hard tool-use queries around APIs on which models failed [15], and TRACE synthesizes an environment for each missing capability [18]. These methods exercise the task or capability that failed, with a newly built reward or check; TraceGym instead recreates the situation of a wrong decision inside an existing task and keeps its instruction and verifier. We do not compare with these methods empirically, which we leave as a limitation.
3  TraceGym: Failure-Driven Environment Synthesis
TraceGym is a fully automated pipeline that turns failed agent trajectories into targeted, executable practice environments in three stages: failure diagnosis, environment synthesis, and training (Figure 2). All LLM stages (diagnosis, source selection, artifact generation and re-diagnosis) use GPT-5.6-Sol [26]; Appendix D reports their token usage.
Figure 2: The TraceGym pipeline, detailing steps \raisebox&#123;-.9pt&#125;&#123;\scriptsize1&#125;⃝–\raisebox&#123;-.9pt&#125;&#123;\scriptsize4&#125;⃝ of Figure 1. Left: failed trajectories are diagnosed into failure codes, and each Top-10 code is specified as one frozen contract
c
c
. Right: an intervention
b
b
is added to a compatible source task
x
s
x_&#123;s&#125;
with its instruction and verifier unchanged. Bottom: environments that pass the static audit and the runtime check are used for training.
3.1  Failure diagnosis and contract abstraction
A base task
x
=
u
e
v
x=(u,e,v)
consists of an instruction
u
u
, an executable environment state
e
e
, and a verifier
v
v
that maps a trajectory
τ
\tau
to
&#123;
&#125;
\&#123;0,1\&#125;
. Diagnosis runs on every failed trajectory (
v
⁡
e
τ
=
v(e,\tau)=0
). Two LLM stages localize its failure points and label each with primary or secondary codes from a failure taxonomy induced from these trajectories (Section 4.1). For each selected code (below), TraceGym then fixes a single reusable failure contract

c
=
d
err
d
alt
ϕ
pre
ℐ
inv
c=\bigl(d_&#123;\text&#123;err&#125;&#125;,\,d_&#123;\text&#123;alt&#125;&#125;,\,\phi_&#123;\text&#123;pre&#125;&#125;,\,\mathcal&#123;I&#125;_&#123;\text&#123;inv&#125;&#125;\bigr),

pairing the erroneous decision
d
err
d_&#123;\text&#123;err&#125;&#125;
with the correct alternative
d
alt
d_&#123;\text&#123;alt&#125;&#125;
, the preconditions
ϕ
pre
\phi_&#123;\text&#123;pre&#125;&#125;
under which the contrast arises, and the invariants
ℐ
inv
\mathcal&#123;I&#125;_&#123;\text&#123;inv&#125;&#125;
(objective
u
u
, verifier
v
v
) that construction must preserve.
d
err
d_&#123;\text&#123;err&#125;&#125;
and
d
alt
d_&#123;\text&#123;alt&#125;&#125;
come from the code’s best-supported failure point, while
ϕ
pre
\phi_&#123;\text&#123;pre&#125;&#125;
and
ℐ
inv
\mathcal&#123;I&#125;_&#123;\text&#123;inv&#125;&#125;
are stated per code so that they apply to any task. The contract is frozen and reused for all constructions of that code (Appendix A.4).
Target selection.
A failure point counts as evidence for a code only if it carries the code as a primary label, is causally and directly or likely linked to the task outcome, is not fully recovered, is attributable to the agent, and bears on the task’s main objective or final output. Among trainable codes with evidence in at least two tasks, contracts are built for the ten with evidence in the most distinct tasks (ties broken by trace count), each from its best-supported failure point under a fixed priority. A contract’s code is the intended code of every environment built from it.
3.2  Environment synthesis and validation
Given
c
c
, synthesis proceeds in three steps (Figure 2, right; Algorithm A.1 in Appendix A.1).
Step 1: Source selection.
From a catalog
𝒳
\mathcal&#123;X&#125;
of verified tasks, a selector returns
x
s
z
s
=
S
⁡
c
𝒳
(x_&#123;s&#125;,z_&#123;s&#125;)=S(c,\mathcal&#123;X&#125;)
: a source
x
s
=
u
s
e
s
v
s
x_&#123;s&#125;=(u_&#123;s&#125;,e_&#123;s&#125;,v_&#123;s&#125;)
whose normal solution path meets
ϕ
pre
\phi_&#123;\text&#123;pre&#125;&#125;
, that offers an insertion point, and that remains solvable under
v
s
v_&#123;s&#125;
, with a rationale
z
s
z_&#123;s&#125;
. Selection uses only static task assets.
Step 2: Informational intervention.
Conditioned on
c
x
s
z
s
(c,x_&#123;s&#125;,z_&#123;s&#125;)
, the generator either abstains or proposes an intervention
b
=
G
⁡
c
x
s
z
s
b=G(c,x_&#123;s&#125;,z_&#123;s&#125;)
: a single bounded textual artifact added to the filesystem (e.g., an unverified log, an ambiguous comment, or an outdated configuration note), giving
x
′
=
u
s
𝒯
b

e
s
v
s
x^&#123;\prime&#125;=(u_&#123;s&#125;,\mathcal&#123;T&#125;_&#123;b&#125;(e_&#123;s&#125;),v_&#123;s&#125;)
. It must not reveal the solution, break executability, or force failure, and must be plausible in the domain; an agent that discovers
b
b
and acts on it faces the contrast
d
err
d_&#123;\text&#123;err&#125;&#125;
vs.
d
alt
d_&#123;\text&#123;alt&#125;&#125;
Step 3: Compilation and validation.
𝒯
b
\mathcal&#123;T&#125;_&#123;b&#125;
is applied to a clean clone of
e
s
e_&#123;s&#125;
, and
x
s
x_&#123;s&#125;
is kept as a matched control. Candidates undergo three checks: (i) static verification: modifications are confined to
b
b
u
s
v
s
(u_&#123;s&#125;,v_&#123;s&#125;)
are bitwise preserved, and reference solutions pass; (ii) runtime validity: the container runs without infrastructure faults, so verifier outcomes are binary; and (iii) diagnostic matching: valid failed attempts are re-diagnosed against the intended code. Diagnostic agreement is an observational consistency check rather than causal proof.
3.3  Training on constructed environments
We train with curriculum GRPO [33] on a fixed pool
ℰ
\mathcal&#123;E&#125;
of constructed environments, with the verifier’s outcome
r
∈
&#123;
&#125;
r\in\&#123;0,1\&#125;
as the only reward. The policy is initialized from, and regularized toward, a checkpoint
π
RFT
\pi_&#123;\text&#123;RFT&#125;&#125;
obtained by rejection fine-tuning [43] on the base model’s own verifier-passing rollouts (Appendix B). Each group samples
K
K
rollouts on one environment, and each update minimizes, over a batch of
B
B
trajectories,

ℒ
GRPO
θ
=
−
B
∑
i
=
B
|
τ
i
|
∑
t
=
|
τ
i
|
[
min
ρ
i
t
A
^
i
clip
ρ
i
t
−
ϵ
+
ϵ
A
^
i
−
β
𝔻
^
i
t
]
\mathcal&#123;L&#125;_&#123;\text&#123;GRPO&#125;&#125;(\theta)=-\frac&#123;1&#125;&#123;B&#125;\sum_&#123;i=1&#125;^&#123;B&#125;\frac&#123;1&#125;&#123;|\tau_&#123;i&#125;|&#125;\sum_&#123;t=1&#125;^&#123;|\tau_&#123;i&#125;|&#125;\Bigl[\min\bigl(\rho_&#123;i,t&#125;\hat&#123;A&#125;_&#123;i&#125;,\ \operatorname&#123;clip&#125;(\rho_&#123;i,t&#125;,1-\epsilon,1+\epsilon)\,\hat&#123;A&#125;_&#123;i&#125;\bigr)-\beta\,\hat&#123;\mathbb&#123;D&#125;&#125;_&#123;i,t&#125;\Bigr],

where
A
^
i
\hat&#123;A&#125;_&#123;i&#125;
is the reward of
τ
i
\tau_&#123;i&#125;
standardized within its group,
ρ
i
t
\rho_&#123;i,t&#125;
the probability ratio of its
t
t
-th generated token against the policy that sampled the round, and
𝔻
^
i
t
\hat&#123;\mathbb&#123;D&#125;&#125;_&#123;i,t&#125;
a per-token estimate of the KL divergence to
π
RFT
\pi_&#123;\text&#123;RFT&#125;&#125;
. Since a group whose rollouts share one reward has zero advantage, the scheduler draws environments whose latest valid group was only partly solved (1 to
K
−
K-2
successes) with four times the weight of the others. Unlike easy-to-hard curricula [3, 24], it uses no failure category, construction metadata, or benchmark signal.
4  Dataset Construction and Statistics
Figure 3: Construction yield. Flow of the 2,500 attempts (ten codes
×
\times
250); ribbon width is proportional to count, and parentheses give each stage’s share of the preceding stage. Chevrons map transitions to Section 3.2: static check (Steps 1, 2, 3(i)), one learner rollout with a runtime-validity check (Step 3(ii)), verifier outcome, and re-diagnosis against the intended code (Step 3(iii), Section 4.3).
4.1  Failure source and taxonomy
Terminal-Bench 2.1 [22] contains 89 terminal tasks with deterministic executable verifiers. Running Qwen3.6-27B up to five times per task and excluding infrastructure errors yields 280 successes and 120 valid failures spanning 41 tasks. AdaMAST [4] diagnoses each failed trajectory: its LLM judge localizes failure points (561 in total), assigns each a causal role and a link to the task outcome, and labels it with primary or secondary codes from a taxonomy induced from these trajectories. The taxonomy has 30 codes in three categories: system failures (A, 11 codes), solver quality failures (B, 11), and domain reasoning failures (C, 8). Applying the target selection of Section 3.1, we retain the top 10 codes. They span all three categories, are dominated by verification and reasoning failures of the solver, and occur as a primary label in 118 of the 120 failures (98.3%). Appendix A.2 defines each code with an example; Appendix A.3 reports their uneven evidential support.
4.2  Environment synthesis
Source tasks are drawn from TMax-15K [16], 14,601 terminal-agent tasks disjoint from Terminal-Bench. Each selected code receives 250 construction attempts in 50 waves of five. Each source task is used at most once, and the generator makes a single call per attempt. Rejected attempts are neither retried nor replaced, so all rates use the assigned attempts as denominator. Appendix A.4 traces one construction from failure to environment. Figure 3 traces all attempts through validation, and Table 4 breaks the rates down by code. Rejections are generator abstentions and compilation failures. Static acceptance is lowest for B.7 and B.8, the two codes concerned with the correctness of the learner’s own implementation. The learner fails on only 12.9–28.6% of valid interactions for every code, so most constructed environments are solved in a single attempt.
4.3  Diagnostic agreement
We re-diagnose every valid failure under the same taxonomy, giving the judge the trajectory together with the verifier output, and check whether the intended code appears among its labels. It does for 52.7% of failures, and as the primary label for 30.1%. Agreement differs sharply across codes (Table 4). It is highest for B.9, A.10, and C.1: circular self-checks, instruction violations, and unsupported claims of success are directly exposed when the trajectory is compared with the verifier output. It is lowest for B.1, B.6, and B.5, whose errors in strategy, reasoning, and reading tool output are harder to attribute from a single trajectory. This agreement is an observational check, not causal evidence. A paired check shows how often the added file reaches the agent: in 198 environments the two versions differ only by the file, and for the 186 with valid Base rollouts on both (8 each), the file is read (its name or path appears in an executed command) in 28.7% of rollouts, while Base success is 71.4% with the file and 72.2% without. The file thus does not change task difficulty for Base, and the mechanism we describe applies to rollouts that read it.
4.4  Training environments
Table 1: Yield and agreement by code. Pass: static acceptance; Fail: failures among valid interactions; Match: intended-code agreement. Codes link to Appendix A.3. Bars show % rates.
Code
Mode
Pass (%)
Fail (%)
Match (%)
A.10
Instr. non-compliance

B.1
Invalid strategy

B.5
Tool misreading

B.6
Reasoning/calc.

B.7
Brittle/overfit

B.8
Impl. logic

B.9
Invalid oracle

B.10
Verif. omission

B.11
Insuff. evidence

C.1
Overclaim

All
Overall

Figure 4: Training environments by task domain (inner ring, with counts) and complexity (outer ring).
Training uses a fixed pool of 225 environments: the 231 whose failure received the intended code, less 6 excluded for missing inputs or an unattainable target. Before training, we fix defects inherited from the source tasks, such as incorrect expected values in their tests. Sampled eight times per environment, the base policy solves 131 of them on seven or eight rollouts, 53 on one to six, and 41 on none (14 of these only because all rollouts hit infrastructure errors). The pool is therefore easy for the base model on average, which motivates the success-adaptive scheduling of Section 3.3. The pool is also diverse (Figure 4): it covers all 9 TMax-15K domains nearly uniformly (entropy 3.11 of a possible 3.17 bits), together with 29 skill types, 8 programming languages, and 273 of 283 primitive skills. Across all 2,110 constructed environments, every code is instantiated in all 9 domains, although its evidence comes from only 4–30 Terminal-Bench tasks. Construction thus carries each decision contrast into new task contexts rather than reproducing the tasks on which the failure was observed.
5  Experiments
We test whether training on TraceGym environments helps and why: (Q1) Does it improve held-out Terminal-Bench 2.1 success (Section 5.2)? (Q2) Does it reduce the targeted failure modes (Section 5.4)? (Q3) Does the gain transfer to another task distribution and another model (Section 5.5)? (Q4) Does the curriculum concentrate training on informative groups (Section 5.6)?
5.1  Experimental setup
Benchmark and protocol.
We evaluate on all 89 tasks of Terminal-Bench 2.1 with Harbor, the standard Terminus-2 agent, and task-native time limits, running five trials per task for both Base and TraceGym-27B. The metric is the fraction of attempts whose verifier returns a positive reward; errors, including agent timeouts, count as failures and are never retried. The Final checkpoint was fixed before any benchmark result was observed. For out-of-distribution evaluation we use all 200 tasks of TerminalWorld-Verified [7] with one attempt per task. Details are in Appendix C.1.
Table 2: Terminal-Bench 2.1 success (%). Scores from different sources use different settings and are not directly comparable. Subscripts: gain over the initialization within the same source. GRPO: curriculum GRPO for TraceGym-27B and one round of GRPO for TraceGym-4B; Distill. SFT: fine-tuning on teacher trajectories. Details in Appendix C.1.
Model
Init.
Training
Harness
Success
Proprietary models
Claude Fable 5 (high)
—
—
Terminus-2
80.5a
GPT-5.5 (xhigh)
—
—
Terminus-2
78.0a
Gemini 3.1 Pro (high)
—
—
Terminus-2
65.6a
Open-weight general models
DeepSeek-V4-Pro-Preview (high)
—
—
Terminus-2
73.0b
Kimi-K2.6
—
—
Terminus-2
59.9b
GLM-5.1 (max)
—
—
Claude Code
58.7a
Qwen3.6-27B (Base)
—
—
Terminus-2
48.8c
Qwen3.5-27B
—
—
Terminus-2
40.8b
Qwen3.5-9B
—
—
Terminus-2
27.3b
Qwen3.5-4B (Base)
—
—
Terminus-2
17.2c
Terminal-agent training methods
RST-27B [19]
Qwen3.5-27B
RL (PPO)
Terminus-2
49.4 +8.2
FACET-27B [35]
Qwen3.5-27B
Distill. SFT
Terminus-2
47.6 +6.8
Tmax-27B [16]
Qwen3.6-27B
RL (DPPO)
mini-SWE-agent
44.9 +4.4
Tmax-4B [16]
Qwen3.5-4B
RL (DPPO)
mini-SWE-agent
19.9e +5.7
Tmax-27B, our protocol
Qwen3.6-27B
RL (DPPO)
Terminus-2
50.3c,d
TraceGym (ours)
TraceGym-27B
Qwen3.6-27B
RFT + GRPO
Terminus-2
56.2c +7.4
TraceGym-4B
Qwen3.5-4B
GRPO
Terminus-2
20.2c +3.0

aPublic Terminal-Bench 2.1 leaderboard [38]. bMeasured by Shi et al. [35]. cMeasured under our protocol (Section 5.1). dSeparate evaluation batch (Section 5.3). eModel card of Tmax-4B, own harness, three runs; base score from Table 3 of the first version of Ivison et al. [16]. Models: Claude Fable 5 [1], GPT-5.5 [25], Gemini 3.1 Pro [14], DeepSeek-V4 [8], Kimi-K2.6 [23], GLM-5.1 [13], Qwen3.6 [30], and Qwen3.5 [29].
Baselines.
Our initializations, Qwen3.6-27B [30] and Qwen3.5-4B [29] (Base, gray in Table 2), are the primary references; open-weight and proprietary models are listed for context. Among terminal-agent training methods, Tmax [16] applies RL to Qwen3.6-27B on TMax-15K, the pool our environments are built from, and is thus the closest baseline without failure conditioning; FACET [35] and RST [19] train Qwen3.5-27B. Because harnesses and settings differ across sources, we compare methods by their gain over their own initialization (Appendix C.1), and we re-evaluate Tmax-27B under our protocol.
Training.
Both stages use the fixed pool of 225 environments (Section 4.4), with rewards only from the environments’ verifiers and no teacher demonstrations. RFT fine-tunes the base policy for one epoch on its own verifier-passing rollouts; curriculum GRPO then runs seven rounds from the RFT checkpoint, and we report the resulting Final checkpoint (TraceGym-27B). To test transfer to a model whose failures were not used, we apply one round of GRPO directly to Qwen3.5-4B on the same pool, without RFT (TraceGym-4B; Appendix B.6). Hyperparameters and scheduling rules are in Appendix B.
5.2  Main results
Under our protocol, TraceGym-27B raises success from 48.8% to 56.2% (+7.4 points; Table 2), without teacher demonstrations and without any benchmark task in training. Under the same protocol and harness, Tmax-27B, which starts from the same base model and trains on the same task pool, reaches 50.3%. FACET-27B (+6.8), which distills teacher trajectories, and RST-27B (+8.2), which starts from Qwen3.5-27B, report their gains under their own settings and are listed for context. The resulting score approaches much larger open-weight models such as GLM-5.1 (58.7%; 744B parameters, 40B active per token) and Kimi-K2.6 (59.9%), although those scores come from different harnesses and settings and are not directly comparable.
Takeaway (Q1). TraceGym-27B raises Terminal-Bench 2.1 success from 48.8% to 56.2% without teacher demonstrations; under the same protocol, Tmax-27B from the same base model and task pool reaches 50.3%.
5.3  Which design choices contribute?
Table 3 varies one design choice at a time. On Terminal-Bench 2.1, TraceGym-27B minus each control is +4.3 points for RFT only (so GRPO adds to an RFT checkpoint that is itself +3.1 above Base), +4.3 for the unmodified source tasks (+3.0 on TerminalWorld-Verified), +2.2 for the uniform curriculum, and +5.8 for Tmax-27B. Every control scores below TraceGym-27B on each benchmark where it was evaluated, but single-trial Base success ranges from 46.1% to 55.1%, so these differences are consistent in direction rather than individually significant.
Table 3: Controls (success, %). Each ablation arm changes one design choice and otherwise shares the initialization, rollout budget, and evaluation protocol of TraceGym-27B; Tmax-27B shares only the base model, task pool, and evaluation protocol. Subscripts: gain over Base. Control arms come from a separate evaluation batch (aggregate counts; Appendix C.1); TW: TerminalWorld-Verified, one attempt per task.
Arm
Changed design choice
TB2.1
TW
Qwen3.6-27B (Base)
no training
Ablations of TraceGym
RFT only
no GRPO stage
51.9 +3.1
46.0 +1.5
Unmodified source tasks
same 225 tasks, no added file
51.9 +3.1
47.0 +2.5
Uniform curriculum
uniform instead of success-adaptive
53.9 +5.2
—
Other method, same base model and harness
Tmax-27B
RL (DPPO) on TMax-15K
50.3 +1.6
47.0 +2.5
TraceGym-27B
full method
56.2 +7.4
50.0 +5.5
5.4  Do the targeted failure modes decrease?
An attempt can fail in two ways: it reaches the task time limit before completing, or it completes with a solution that the verifier rejects. A higher success rate does not by itself show that training changed the targeted decisions. We therefore separate the two outcomes and diagnose every unsuccessful attempt of Base and TraceGym-27B on trials 1–2 (178 attempts each, paired by task and seed) with the 30-code taxonomy of Section 4.1, using a judge that is blind to the model, the reward, and the targeted codes (Appendix C.2). The rate of a code is the share of all attempts that fail with that code. The 20 non-targeted codes serve as a reference for how much failures decline in general.
Figure 5: Unsuccessful outcomes and mean code rates. Open: Base; filled: TraceGym-27B; right: change in percentage points (pp). Bottom: targeted minus non-targeted change.
Figure 6: Change in per-code rates, TraceGym-27B minus Base. Upper rows: targeted codes. Bottom row: non-targeted codes (gray dots) and their mean change (diamond).
Results.
On these trials, TraceGym-27B solves 100 attempts against 83 for Base (
+
+9.6
points; Table 2 reports all five trials). Fewer attempts end in a wrong answer. Attempts that finish but fail the verifier drop from 23.0% to 14.0% (Figure 6). Targeted codes fall more than non-targeted ones. They decline by 4.2 points on average, against 2.1 points for the non-targeted codes, partly reflecting the higher baseline rate of the targeted codes. Per code (Figure 6), the largest decreases are B.8 (
−
) and C.1 (
−
); B.7 is the only targeted code that increases (
+
+2.8
). Table 10 and Table 11 give the full results.
Takeaway (Q2). Fewer attempts end in a wrong answer (23.0% to 14.0%). Targeted codes fall more than non-targeted ones on average (4.2 versus 2.1 points), although the difference is within noise.
5.5  Does the improvement generalize?
Table 4: Generalization. Success (%) under our protocol; TW: TerminalWorld-Verified. Subscripts: gain over Base. 4B TW: mean of three attempts. †Own harness (Table 2).
Model
TB2.1
TW
Qwen3.6-27B (Base)
Tmax-27B
TraceGym-27B
56.2 +7.4
50.0 +5.5
Qwen3.5-4B (Base)
Tmax-4B
19.9†
TraceGym-4B
20.2 +3.0
22.5 +4.5
Table 5: Coding outside the terminal domain. Success (%); SWE: SWE-bench Verified (200 random tasks, one attempt); Aider: Aider Polyglot (225 tasks, three attempts). Separate batch (Appendix C.3).
Model
SWE
Aider
Qwen3.6-27B (Base)
TraceGym-27B
49.0 +1.2
Terminal-Bench 2.1 is not a fully clean test: the failures that seed construction were collected on it, although no benchmark task is used for training. The gain is concentrated on the 41 tasks that supplied failure evidence (+18.3 vs. +2.1 points; Appendix C.3). We therefore test transfer to new tasks and to a new model (Table 5). TerminalWorld-Verified contains human-reviewed tasks reconstructed from real terminal recordings, unlike both our synthesized source pool and the Terminal-Bench tasks used for diagnosis; none of its tasks is used for construction or training. With one attempt per task, differences of a few points are within noise. TraceGym-27B solves 50.0% of these tasks against 44.5% for Base (+5.5 points), the same direction as on Terminal-Bench 2.1; with one attempt on each of 200 tasks, this difference is suggestive rather than conclusive. We train Qwen3.5-4B on the same pool, which was built from the failures of Qwen3.6-27B rather than its own. TraceGym-4B improves Terminal-Bench 2.1 success from 17.2% to 20.2% (+3.0 points) and TerminalWorld-Verified success from 18.0% to 22.5% (Tmax-4B: 21.3%). On SWE-bench Verified [17] and Aider Polyglot, coding benchmarks outside the terminal domain, TraceGym-27B does not regress (76.5% vs. 76.5% and 49.0% vs. 47.9%), so training on terminal failures preserves general coding ability (Table 5).
Takeaway (Q3). On TerminalWorld-Verified, an out-of-distribution benchmark, TraceGym-27B improves success from 44.5% to 50.0%, the same direction as on Terminal-Bench 2.1, though with one attempt per task this is suggestive. TraceGym-4B, trained on environments built from another model’s failures, also improves on Terminal-Bench 2.1 (+3.0 points) and on TerminalWorld-Verified (+4.5).
Figure 7: Curriculum allocation, rounds 2–7. Top line: informative rate by prior success count, pooled over rounds.
Figure 8: Training reward and output length per optimizer step (75-step moving means). Training rollouts contain no thinking tokens.
5.6  Does the curriculum concentrate training on informative groups?
GRPO learns only from informative groups, whose rollouts neither all succeed nor all fail. The success-adaptive schedule concentrates sampling where such groups are likely: groups from partially solved environments are informative 80.7% of the time, against 20.3% for environments last solved on seven or eight of eight rollouts (Figure 8, top). Over rounds 2–7, the curriculum yields 543 informative groups, against an estimated 412 under uniform sampling from the same pool (Figure 8, bars and dashed line). The advantage shrinks as the policy masters the fixed pool: partially solved environments fall from 52 at the start of round 2 to 27 at the start of round 7, and the informative share from 53.5% to 33.5%. The mean training reward per round rises from 74.9% to 79.7%, and the mean output length stays between 6.0K and 6.7K tokens per rollout, with no trajectory reaching the 65,536-token limit (Figure 8). Because each round samples a different mix of environments, neither curve is a learning curve on a fixed task set. These records show how the schedule allocated practice; a control trained with uniform sampling, everything else unchanged, reaches 53.9% on Terminal-Bench 2.1, against 56.2% for TraceGym-27B (Section 5.3), a difference within trial-to-trial variation.
Takeaway (Q4). The curriculum yields an estimated 32% more informative groups than uniform sampling from the same pool, but its advantage shrinks as the policy masters the fixed pool.
6  Conclusion
TraceGym treats an agent failure as evidence about a specific decision rather than as a score, and turns that decision into practice: each recurring failure code becomes a failure contract, recreated in a compatible task by adding one informational artifact while the existing verifier still provides the reward. From failures of Qwen3.6-27B on Terminal-Bench 2.1, it constructs validated environments across ten failure codes; training the same model on them raises success from 48.8% to 56.2% on Terminal-Bench 2.1 and from 44.5% to 50.0% on TerminalWorld-Verified, and Qwen3.5-4B improves on both. Controls trained with the same procedure all score lower, but within trial-to-trial variation, so which design choice drives the gain remains open, as does a direct comparison with other failure-driven methods.
Reproducibility statement
Section 3 and Appendix A.1 specify the construction procedure, Appendix B the training configuration, Appendix C.1 the evaluation protocol, Appendix C.2 the failure-mode diagnosis, and Appendix D the token usage and GPU time of every stage.