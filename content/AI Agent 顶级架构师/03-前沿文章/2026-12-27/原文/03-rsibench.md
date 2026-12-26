# 原文存档｜RSIBench: Can AI Agents Improve Their Own Harnesses?

> 来源：arXiv 2612.41450　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41450
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Recursive self-improvement (RSI) rests on a simple loop: an AI system improves
itself, and each updated version repeats the process. As agent
harnesses increasingly shape how language models use context, tools, and
feedback, evolving those harnesses offers a plausible near-term way to realize this loop. But can today’s agents improve their own harnesses? Do these gains generalize to unseen tasks? Which harness changes help? To answer these questions, we introduce RSIBench, a benchmark that tests whether agents can improve their own harnesses. At each round, an
agent uses task trajectories to revise its open-source Pi harness, while the model weights remain fixed. If a harness revision improves performance on training tasks, it replaces the current harness. The agent then uses the revised harness to solve tasks and propose the next revision. Unlike most prior work, we evaluate the final harness on held-out tasks. We evaluate seven models on 100 tasks across Terminal, Environment Learning, Software Engineering, and Science. We define RSI lift as the final harness’s held-out score minus the initial harness’s held-out score. Claude Opus 5 achieves an RSI lift of +8.33+8.33 percentage points (pp) across all held-out tasks. However, for GPT-5.5, the overall gain is small (+0.55+0.55 pp) and uneven: it improves on Science training tasks but loses 8.338.33 pp on held-out tasks, and cross-domain transfer varies across source–target pairs, underscoring the importance of evaluating RSI on held-out tasks.
Overall, RSIBench provides an empirical testbed for a concrete step toward RSI: whether a model can revise its own harness under an inherited loop and generalize those gains to unseen tasks.

1 University of British Columbia  2 Vector Institute  3 Canada CIFAR AI Chair

4 University of California, Berkeley  5 Caltech  6 University of Waterloo

7 Carnegie Mellon University  8 Lehigh University  9 Georgia Institute of Technology

10 University of Oxford  11 University of Manchester

12 University of California, Santa Cruz  13 Google  14 Columbia University

* Core Contributors.  § Project Lead.  † Senior Authors.

Figure 1: Left: comparison of three paradigms. In
RSIBench, the revised harness helps produce its next revision. Middle:
a conceptual illustration of splitting an overloaded context among subagents
(top; Section 4.2 analyzes concrete empirical
revisions from the main runs). The curves show training scores on 15 Terminal
tasks for the two main runs with a full candidate evaluation in every
round (bottom). R0 shows the initial score. R1–R5 show each candidate’s
score, including rejected candidates. Right: held-out RSI lift versus cost per test
task for seven models (top); four evaluation domains with separate training
and held-out tasks (bottom).

### 1 Introduction

“Once we have devised programs with a genuine capacity for self-improvement
a rapid evolutionary process will begin.”

— Marvin Minsky

Recursive self-improvement (RSI) is the process in which an AI system repeatedly improves itself. It has long been proposed as a possible path toward artificial general intelligence (AGI) (Good, 1966). For this loop to continue, each improved system must be able to produce a further useful improvement. How much of this self-improvement loop can today’s AI agents realize? One way to test this question is to let a language-model agent revise its own harness. A harness is the software stack governing how a model inspects state, invokes tools, and verifies outputs, comprising prompts, skills, the control loop, context management, and the tool runtime (Weng, 2026). With model weights fixed, modifying this stack alone can markedly affect both accuracy and cost.

Harness design matters especially in long-horizon tasks, where tool outputs,
intermediate results, and records of failed attempts accumulate.
Keeping every observation in the model’s context is impractical; a harness can
save task records in files and pass selected records to the model on later
calls (Weng, 2026). It also specifies how the agent calls tools,
verifies results, and delegates work to subagents.
Figure 1 conceptually illustrates how dividing a long task
among subagents can reduce the context each one needs to manage.
Because the harness itself
is an editable codebase, an agent can inspect and change the code behind these
choices. These edits, in turn, can change what the agent sees, how it acts,
and how it verifies results on later tasks.

For harness evolution to form a recursive loop, the agent must use the revised
harness in the next round, solve tasks with it, and use the resulting
trajectories to propose the next revision. We call this recursive harness
self-improvement: each revised harness participates in producing the next one.

Existing work evaluates parts of this loop. Some benchmarks test agents that
improve programs, datasets, or training
procedures (RSI-Exam Team, 2026; Meng et al., 2026; Chi et al., 2026).
Recent studies also test agents that revise
harnesses (Huang et al., 2026a; Zhang et al., 2026a).
However, three questions remain: Can today’s agents keep improving their own
harnesses when each revised harness is used to propose the next revision? Do
the gains generalize to unseen tasks and other domains? Which harness changes
help, and does the answer depend on the model?

To answer these questions, we introduce RSIBench. Each model starts from the
same open-source Pi harness (Zechner, 2026) and may revise 18 editable
parts of that harness (Figure 2, left), from prompts
and context management to the agent loop and tool runtime, while its model weights remain
fixed. At each round, the agent
reviews its training-task records: agent messages, tool calls and outputs,
produced code and other artifacts, and the corresponding task scores. It then
proposes a harness revision. We keep the revision for the next round only
if it raises the mean training score, improves at least two tasks, and avoids
severe regressions on tasks the current harness solved. After five rounds, we score the initial
and final harnesses on the same unseen tasks and define RSI lift as the
final score minus the initial score. The 100 tasks span Terminal, Environment
Learning, Software Engineering (SWE), and Science; we test seven models on
these tasks.

Across our 28 single-search five-round runs, all seven models obtain positive
overall held-out RSI lift (Table 2). Claude Opus 5 improves in all four domains,
with an overall RSI lift of 8.338.33 percentage points (pp).
In SWE, it adds a completion check that prompts the agent to review the request
and rerun targeted tests; its held-out score rises from 66.67 to 79.17.

#### Can an agent build on its own revisions?

In eight of the 28 runs, an agent builds on an earlier revision with at least one further accepted edit, and seven of those eight runs improve on held-out tasks. In the final round, four of the five accepted revisions come from agents already using a revised harness (Appendix D.2, Table 8). Earlier edits can also intervene while the agent proposes later revisions. For example, on Environment Learning, Kimi K3 receives a reminder it added in round 1 as it writes its round-5 revision. It then reads the result of the candidate’s self-check, and the revision is accepted (Section 4.2).

#### Do harness gains generalize within and across domains?

Within the same domain, held-out scores improve in 16 of the 21 runs
with an accepted revision.
We also test three models on all 12 directed domain pairs
(Figure 4). Their mean cross-domain gains
range from −0.89-0.89 to +5.00+5.00 pp.

#### Which harness changes actually help?

The answer depends on the model. When we restrict edits to Prompt on
Terminal, Opus 5 gains 15.5615.56 pp and DeepSeek V4 Pro loses 4.444.44 pp
relative to their respective starting scores
(Table 3).

Our contributions are summarized as follows:

(1) Benchmark for Recursive Harness Self-Improvement: We introduce
RSIBench, a benchmark of 100 verifier-backed tasks across four domains with
disjoint training and held-out splits, in which a fixed-weight model can revise 18
modules of its Pi harness and inherits accepted revisions to both solve tasks
and propose subsequent edits.

(2) Empirical Analysis of Harness RSI: Across 28 single-search five-round runs covering seven models, the end-to-end recursive protocol achieves task-weighted held-out RSI lifts ranging from +0.55+0.55 to +8.33+8.33 pp. Initial task scores show little rank correlation with RSI lift across these 28 runs (Spearman ρ=−0.018=-0.018, p=0.929p=0.929).

(3) Held-Out Generalization and Cross-Domain Transfer: We show that
training-selected revisions do not always generalize to held-out tasks
and that cross-domain transfer is selective and asymmetric. For example,
Claude Opus 5’s SWE-evolved harness improves performance on Science
(+16.67+16.67 pp) while reducing it on Environment Learning (−4.38-4.38 pp); across
three evaluated models, mean off-diagonal transfer ranges from −0.89-0.89 to
+5.00+5.00 pp and remains sensitive to shared target-domain baselines.

(4) Model-Specific Harness Sensitivity: Through module-level edit
analyses and single-surface experiments, we show that both editing behavior
and effective harness surfaces are model-dependent. Evolving the same module
can help one model and hurt another, and the modules a model edits most
frequently are not always those that perform best on held-out tasks.

### 2 Related Work

#### 2.1 Recursive Self-Improvement

Good proposed that a machine capable of designing more capable machines could
set off a cycle of improvement (Good, 1966). The Gödel Machine
formalizes self-modification: it rewrites its own code when it can prove that
the change improves its expected utility under specified assumptions
(Schmidhuber, 2007). The Darwin
Gödel Machine instead evaluates changes to a coding agent’s own code on
tasks and uses revised agents to generate further changes
(Zhang et al., 2025a). Self-Harness also
lets the current harness propose its next revision. It uses held-out scores
to check for regressions before accepting an edit (Zhang et al., 2026a).
In RSIBench, only training tasks guide selection. This lets us ask how
often a revision that passes selection improves performance on tasks that
played no part in that decision.

#### 2.2 Harness Engineering

A harness organizes how a model receives context, calls tools, delegates work,
and checks results (Weng, 2026). Prior benchmarks study persistent
memory, skills, and workspaces
(Wei et al., 2026; Wang et al., 2026; He et al., 2026b; Xu et al., 2026a; Zheng et al., 2025; Xue et al., 2026; Gao et al., 2026);
EvoTest, SEA-Eval, and SEAGym also evaluate adaptation across task sequences
(He et al., 2026a; Jiang et al., 2026; Zheng et al., 2026). Evo-Bench edits agent
code and prompts, but uses a separate, fixed harness to propose those edits
(Huang et al., 2026a). In RSIBench, the same
inherited harness governs task execution and the next proposal.
Table 19 in Appendix G
compares the benchmarks by what they edit and how they measure improvement.

#### 2.3 Cross-Domain Transfer

CodeI/O trains on code-derived input–output examples and reports gains on
scientific, logical, and symbolic reasoning tasks (Li et al., 2025). In
single-domain reinforcement-learning experiments, GURU finds that Math, Code,
and Science test tasks benefit from training on other domains, while Logic,
Simulation, and Tabular tasks generally require training in their own domains
(Cheng et al., 2026). These studies update model weights. We test which
domains benefit when an agent evolves its harness on a different domain while
keeping model weights fixed.

### 3 RSIBench

Figure 2: Harness revision and evaluation in RSIBench. Left: editable
shared resources and Pi source-code modules. Top right: the agent runs
training tasks with the current harness and uses the resulting trajectories
to propose a revision. A fixed rule checks the revision and its training-task
performance. If accepted, the revised harness is used in the next round;
otherwise the current harness remains. Bottom right: after the final round,
we evaluate the final harness on held-out tasks.

#### 3.1 Formalizing Recursive Harness Self-Improvement

In recursive harness self-improvement, the harness inherited at round tt executes the training tasks and inspects the resulting trajectories to propose the candidate for round t+1t+1. We represent the system state at round tt as

| At=(M,Ht,Lt,Bt),Ht=(Rt,Ct),A\_{t}=(M,H\_{t},L\_{t},B\_{t}), H\_{t}=(R\_{t},C\_{t}), |
| (1) |
where MM is a frozen foundation model, HtH\_{t} is the active harness consisting of resources (such as prompts and skills) RtR\_{t} and source code CtC\_{t}, LtL\_{t} logs prior proposals and their acceptance outcomes, and BtB\_{t} is the remaining budget. Both MM and the external evaluation environment stay fixed across rounds. Each round updates the state through three stages:

| At→execute𝒯t→reviseA~t+1→selectAt+1.A\_{t}{execute}T\_{t}{revise}{A}\_{t+1}{select}A\_{t+1}. |
| (2) |
Starting from AtA\_{t}, the agent runs HtH\_{t} on the training tasks to collect trajectories 𝒯tT\_{t}, then conditions on (Ht,𝒯t,Lt)(H\_{t},T\_{t},L\_{t}) to propose a candidate A~t+1{A}\_{t+1} with a revised harness H~t+1{H}\_{t+1}.
Selection proceeds in two steps. First, we verify that all edits remain within the permitted file surface and that the modified agent launches cleanly (Appendix B.1). Second, valid candidates are evaluated against HtH\_{t}’s cached training scores and accepted only if they raise the mean score, improve at least two tasks, and cause no severe regression on previously solved tasks (Appendix B.3 specifies the exact thresholds and early-screening procedure).
If we accept the proposal, we set Ht+1=H~t+1H\_{t+1}={H}\_{t+1}.
Otherwise, Ht+1=HtH\_{t+1}=H\_{t}. In both cases, we update LtL\_{t} and BtB\_{t}
to form At+1A\_{t+1} (Appendix B.4).

#### 3.2 Benchmark Tasks

RSIBench comprises 100 verifier-backed tasks drawn from Terminal-Bench 2.1 (Merrill et al., 2026), EdgeBench (Zhu et al., 2026), DeepSWE (Huang et al., 2026b), and ScienceAgentBench (Chen et al., 2025). Spanning four domains (Terminal, Environment Learning, SWE, and Science), the tasks are partitioned evenly within each domain into a total of 50 training and 50 held-out test tasks (Table 1; full inventory in Appendix A). Training tasks provide the trajectories for proposing revisions and the scores for selecting them, whereas held-out instances, trajectories, and scores remain strictly withheld during revision and are evaluated only after the process concludes. Within this revision loop, the agent may modify 18 designated components of the Pi harness, while model weights, task definitions and splits, verifiers, sandboxes, permissions, tool versions, and budget limits are held fixed.

Table 1: RSIBench tasks by domain, split equally between training and held-out testing.

| Domain and Source |
| Environment |
| Task Selection |
| Train |
| Test |
| Terminal
Terminal-Bench 2.1 |
| Harbor |
| Excluded 7 multimodal tasks, 1 over-budget task, and 34 tasks
that GLM-5.2 with Pi always solved. |
| 15 |
| 15 |
| Environment Learning
EdgeBench |
| SForge |
| Among tasks with GLM-5.2 scores strictly between 0 and 1,
kept the top 15 in each original split. |
| 15 |
| 15 |
| SWE
DeepSWE |
| Harbor |
| Screened 50 tasks. Kept 30 on which neither GPT-5.6-Sol nor
DeepSeek V4 Pro scored perfectly. Used 8 per split. |
| 8 |
| 8 |
| Science
ScienceAgentBench |
| Harbor |
| Of 33 tasks, excluded 8 that GLM-5.2 with Claude Code always
solved and 1 more to balance the splits. |
| 12 |
| 12 |
| Total 100 tasks from 4 suites |
| Equal split within each domain |
| 50 |
| 50 |
| Selection |
| Appendix A.1 details the screening
and split rules for each domain. Training and test repositories are
disjoint in SWE. |
| Evaluation |
| All domains use native verifiers with a 3,6003{,}600 s task timeout
cap. Table 5
(Appendix A) lists all task IDs. |

#### 3.3 Evaluation Protocol and Metrics

After five rounds (T=5T=5), we evaluate the initial harness H0H\_\{0\} and final harness HTH\_{T} on the same held-out tasks. Both evaluations use the same task instances, verifiers, repeat schedules, and resource budgets. After the final round, we can also evaluate accepted intermediate states to examine how scores changed across rounds. We also run 30 rounds to test whether the agent continues to produce accepted revisions. Only the initial and final harnesses are evaluated on held-out tasks in this extension.

Let DD be a set of tasks, q∈Dq D a task, and kk the number of repeated
runs per task. For harness HtH\_{t} under the frozen model MM, let
sq,t,j∈[0,1]s\_{q,t,j}[0,1] be the verifier score on repeat jj. We average scores
across repeats and report the task-set score on a percentage scale [0,100][0,100]:

| avg​@​k⁡(q,Ht)=1k​∑j=1ksq,t,j,SD​(Ht)=100|D|​∑q∈Davg​@​k⁡(q,Ht).{avg@k}(q,H\_{t})=\{1\}{k}\_{j=1}\^{k}s\_{q,t,j}, S\_{D}(H\_{t})=\{100\}{|D|}\_{q D}{avg@k}(q,H\_{t}). |
| (3) |
Each model–domain pair contributes one five-round search to
Table 2 (Appendix C).

Let DtestD\_{test} be the held-out tasks. Our primary metric, RSI lift, is
the difference between the final and initial scores on these tasks in
percentage points (pp):

| ΔRSI=SDtest​(HT)−SDtest​(H0).\_{RSI}=S\_{D\_{test} }(H\_{T})-S\_{D\_{test} }(H\_\{0\}). |
| (4) |
An RSI run is successful when ΔRSI>0\_{RSI}>0.

Alongside RSI lift, we report overall and per-domain final scores, acceptance
rates, accepted revisions, and training-to-held-out generalization.
For GPT-5.6-Sol, we compare evolved Pi with frozen Codex on the same
tasks. Appendix C lists the harness versions
and configurations. Appendix D.7 reports separate
five-round experiments with Codex and Claude Code (Anthropic, 2026a).

### 4 Experiments

We evaluate seven frozen foundation models on RSIBench: Claude Opus 5 and
Claude Opus 4.8 (Anthropic, 2026c; Anthropic, 2026b), GPT-5.6-Sol and
GPT-5.5 (OpenAI, 2026a; OpenAI, 2026b),
GLM-5.3 (Z.ai, 2026), Kimi K3 (Kimi, 2026), and DeepSeek V4
Pro (DeepSeek, 2026). Following the five-round protocol in
Section 3, we first report main held-out RSI lifts and
training-to-test generalization (Section 4.1), then examine
how accepted edits alter execution trajectories
(Section 4.2). We next test cross-domain
transfer (Section 4.3), analyze module-level edits and
single-surface ablations (Section 4.4), probe 30-round
horizons (Section 4.5), and compare harness-evolution costs
against post-training estimates (Section 4.6).

#### 4.1 Can Agents Improve Their Own Harnesses?

Table 2: Five-round Pi evolution on held-out tasks. Overall and domain columns
report final scores; parentheses give percentage-point changes (RSI lift) from
each model’s initial Pi harness H0H\_\{0\} (teal gains, red losses, black no change).
Overall averages the 50 held-out tasks. Cost includes search and evaluation
per held-out task, using recorded charges and estimates
(Appendix C.2). Bold and highlighted cells mark the best value
in each column (highest final score, lowest cost).

| Model |
| Overall |
| Cost |
| Terminal |
| Environment
Learning |
| SWE |
| Science |
| Claude Opus 5 |
| 44.75 (++8.33) |
| $294.30 |
| 42.22 (++8.89) |
| 38.05 (++3.32) |
| 79.17 (++12.50) |
| 33.33 (++11.11) |
| Kimi K3 |
| 28.29 (++7.05) |
| $57.74 |
| 20.00 (0.00) |
| 20.98 (++10.17) |
| 58.33 (++8.33) |
| 27.78 (++11.11) |
| GLM-5.3 |
| 34.74 (++3.44) |
| $146.77 |
| 35.56 (0.00) |
| 22.46 (++7.02) |
| 58.33 (0.00) |
| 33.33 (++5.56) |
| DeepSeek V4 Pro |
| 34.56 (++2.67) |
| $26.71 |
| 42.22 (++8.89) |
| 21.86 (0.00) |
| 50.00 (0.00) |
| 30.56 (0.00) |
| Claude Opus 4.8 |
| 35.61 (++2.44) |
| $154.12 |
| 28.89 (0.00) |
| 29.82 (−-0.76) |
| 70.83 (0.00) |
| 27.78 (++11.11) |
| GPT-5.6-Sol |
| 33.17 (++1.78) |
| $61.82 |
| 53.33 (++2.22) |
| 26.12 (−-0.74) |
| 54.17 (++4.17) |
| 2.78 (++2.78) |
| GPT-5.5 |
| 29.91 (++0.55) |
| $103.72 |
| 46.67 (++4.44) |
| 26.38 (−-0.40) |
| 45.83 (++8.33) |
| 2.78 (−-8.33) |
All seven models obtain positive task-weighted RSI lift on the 50 held-out
tasks after five rounds of harness revision (Table 2).
Because each model–domain cell comes from one five-round search trajectory,
these values are point estimates of the observed searches rather than
multi-search expectations (Section 6). Mean RSI lift
across models is +3.75+3.75 pp. Resampling the seven models with all four runs
per model gives a central 95% bootstrap range of +1.93+1.93 to +5.80+5.80 pp for
the mean, while leave-one-domain-out checks show that Claude Opus 5, Kimi K3,
GLM-5.3, and GPT-5.6-Sol stay positive under every single-domain omission
whereas smaller aggregate lifts depend on the domain mix
(Appendix D.1, Table 7).

Claude Opus 5 gains the most (36.42→44.7536.42arrow 44.75, +8.33+8.33 pp)
and is the only model to improve in all four domains. Kimi K3 improves
in three domains and gains 7.057.05 pp overall. The cost per held-out task averages
$57.74 for Kimi K3 and $294.30 for Opus 5. DeepSeek V4 Pro’s
+2.67+2.67 pp overall gain comes entirely from Terminal.

Across the 28 model–domain runs, the initial held-out score has little
rank correlation with RSI lift (Spearman ρ=−0.018=-0.018, two-sided
p=0.929p=0.929, Figure 6). Opus 5 starts
at 66.6766.67 on SWE and gains 12.5012.50 pp, while GPT-5.5 starts at 11.1111.11
on Science and loses 8.338.33 pp. High starting accuracy does not preclude
large harness gains, and weak baselines do not reliably find them:
self-improvement behaves separately from initial task competence.

#### Successive revisions.

The training gate accepts 32 revisions in 140 rounds (22.9%).
Of these, 21 are the first in their run and 11 build on an earlier
revision (Appendix D.2,
Table 8; Table 9
lists accepted rounds for all 28 runs). Four of the five revisions
accepted in round 5 follow an earlier acceptance.
Of the 20 runs with at least one round left after the first acceptance,
eight yield a second accepted revision and three yield a third.

On Terminal, GPT-5.6-Sol revises the same prompt twice. In round 2,
it directs the agent to preserve a verified result and repeat the
end-to-end check after any further change. In round 3, the agent finds
that two attempts at fitting a Raman spectrum assign opposite labels
to the same peaks. It keeps the earlier rule and adds a requirement
to compare at least two independent interpretations or checks against
the data.

These revisions raise the training score from 71.1171.11 to 73.3373.33 and
then to 84.4484.44. Opus 4.8 gains the same 13.3313.33 pp on the Terminal
training tasks in a single accepted revision. On held-out tasks,
GPT-5.6-Sol gains one pass in 45 rollouts (+2.22+2.22 pp), while Opus 4.8
ties its initial score of 28.8928.89.

Across domains, 16 of the 21 runs with an accepted revision improve on
held-out tasks. This includes seven of the eight runs with multiple
acceptances. The exception is GPT-5.5 on Environment Learning, which
loses 0.400.40 pp (Appendix D.2).

#### Comparison with a production harness.

With GPT-5.6-Sol, evolved Pi matches or exceeds the frozen Codex reference in
three of four domains after five rounds of search
(Table 15). Pi scores higher on
Terminal (53.3353.33 vs. 51.1151.11) and Science (2.782.78 vs. 0.000.00),
ties on SWE (54.1754.17), and scores lower on Environment Learning
(26.1226.12 vs. 33.7433.74). Weighted across all 50 held-out tasks, however,
evolved Pi trails frozen Codex by 0.950.95 pp (33.1733.17 vs. 34.1234.12) because of
the Environment Learning deficit. Both the two positive domain margins
(+2.22+2.22 and +2.78+2.78 pp, each corresponding to a single pass) and the
0.950.95 pp overall difference lie within single-run evaluation variability, so
neither system shows a consistent advantage here. Evolved Pi also incurs
five-round search expenditure, whereas frozen Codex pays only evaluation cost.

We also give Codex five rounds to revise its six shared-resource
modules while keeping its core code fixed. In these separate runs
with GPT-5.6-Sol, Codex gains two passes on SWE
(54.17→62.5054.17arrow 62.50), loses three on Terminal
(60.00→53.3360.00arrow 53.33), and stays at 0.000.00 on Science. Codex’s initial
Terminal score in this separate run (60.0060.00) exceeds both its frozen
reference (51.1151.11) and evolved Pi (53.3353.33), reflecting the run-to-run
baseline variance discussed in Section 6. Five rounds
of harness search can bring a minimal open harness close to a static
production baseline on several domains, though not consistently ahead of it,
and evolving a production harness’s shared resources yields mixed results.

#### 4.2 How Do Harness Revisions Change Agent Behavior?

Across our trajectories, accepted edits mostly change execution control:
when the agent retries, checks its work, or stops. Concrete control-flow
guards that force retries or test reruns accompany held-out gains, whereas
open-ended verification prompts leave the checking rule to the agent and can clear the training gate without transferring.

Appendix E.1.1 describes how Claude Opus 5 revises
the Agent Loop and Harness Runtime in an auxiliary Terminal run on
configure-git-webserver.

#### Reopening a completed task.

In round 3 on SWE, Opus 5 edits the Coding Session module
(agent-session.ts; Figure 3).
After a successful tool call and a normal stop, the revised
harness can reopen the session once. It asks the agent to list the
original requirements and verify each one by inspecting the code or
running a command. The request appears in 16 of 24 training rollouts
of the accepted candidate and 19 of 24 held-out rollouts of the final
harness.

On Actionlint, the agent has already committed its changes when the
request arrives. Reviewing the requirements one at a time reveals that
the code appends a redundant suffix to complete version numbers. The
agent corrects the error and reruns the tests.

Actionlint gains two passes and the atomic signal selectors task gains one.
Clack and Ink each lose one pass, even though the review request reaches
every Ink rollout. The revision clears the gate with a net gain of just one
training pass (14/24→15/2414/24arrow 15/24) because two tasks improve and
neither loss triggers the regression veto. On the eight held-out tasks,
four gain passes, one loses passes, and three stay unchanged, bringing
the total from 16/2416/24 to 19/2419/24
(Appendix E.1.2).

Figure 3: An accepted Claude Opus 5 Coding Session revision from the
main SWE run (exp-07, round 3).
(A) The meta-agent compares mixed-outcome training rollouts that
stop early with unused budget against passing siblings and adds a guarded
(10–40 min) one-shot pre-finish review to agent-session.ts.
(B) On actionlint-action-pinning-lint (repeat_01),
the baseline exits after its first commit and fails one test
(199/200); the revised harness injects the review pass after the
initial commit (6d18c6f), during which the agent catches and fixes
a version-suggestion bug (v1.0.2.0.0→arrowv1.0.2),
re-verifies clauses, commits 18de016, and passes (task 1/3→3/31/3arrow 3/3;
held-out SWE 16/24→19/2416/24arrow 19/24).

#### Choosing what to verify.

On Science, GPT-5.5’s round-4 edit to the Prompt Loader
(system-prompt.ts) asks the agent to validate the meaning of
its predictions. The agent chooses the checks. On sab_41,
it verifies that each output has 55 rows, a label column, and only
permitted labels. It prints semantic validation passed.
Any permutation of the predictions across rows would pass the same
checks. On sab_5, the agent also verifies the row order.
Both rollouts receive zero reward from the external verifier.

Training passes rise from 4/364/36 to 6/366/36. Three tasks gain one
pass each, while sab_16, one of the tasks that motivated the
edit, loses its only pass. Held-out passes fall from 4/364/36 to 1/361/36.
The agent loses two passes on sab_41 and its only pass on
sab_5. The remaining ten tasks stay at zero
(Appendix E.2.2).

#### Revising under an inherited rule.

The same code that runs during task execution can also intervene while
the agent proposes its next edit. In round 1 of Environment Learning,
Kimi K3 adds a reminder to continue when a turn ends without a tool call.
The agent receives its own reminder while proposing edits in rounds 2,
3, and 5. In round 2 it replies with text and the proposal is rejected.
In round 3 it checks its diff after the reminder. In round 5 it reads
the candidate’s self-check result. Both later proposals pass the gate.
The resulting harness gains 10.1710.17 pp on held-out tasks
(Appendix E.1.3). In this run, the inherited rule acts
on both sides of the loop, shaping how the agent verifies its own later
proposals as well as how it solves tasks.

#### 4.3 Do Harness Gains Transfer Across Domains?

For GPT-5.6-Sol, GPT-5.5, and Claude Opus 5, we evolve a harness for five
rounds in each source domain and evaluate it on all four domains without
further revision.
Off-diagonal cells in Figure 4 show performance
on a different domain. We summarize cross-domain lift using

| Gm​(𝒟)=1|𝒟|​(|𝒟|−1)​∑t∈𝒟∑s∈𝒟∖{t}(St,s(m)−bt(m)),G\_{m}(D)=\{1\}{|D|(|D|-1)}\_{tD}\_{sD\{t\} }(S\_{t,s}\^{(m)}-b\_{t}\^{(m)}), |
| (5) |
where St,s(m)∈[0,100]S\_{t,s}\^{(m)}[0,100] is the target score (Equation 3) after evolution on source ss, and bt(m)∈[0,100]b\_{t}\^{(m)}[0,100] is the unevolved target baseline, so GmG\_{m} is the mean cross-domain change in percentage points.

Figure 4: Cross-domain transfer after five rounds of harness evolution.
Columns denote the evolution domain and rows the held-out test domain.
Each cell reports the test score (%) and the change from the corresponding
main run’s initial Pi score in percentage points. Each row uses one
baseline for all four cells. Blue indicates gains and red indicates losses.
Outlined diagonal cells correspond to in-domain evolution.

Cross-domain transfer is uneven and rarely positive on average. Across the
12 directed transfers, Claude Opus 5 gains 5.005.00 pp on
average (Table 11), with six gains, four
declines, and two ties. GPT-5.6-Sol and GPT-5.5 each score higher in five
transfers, lower in six, and the same in one. Their mean changes are
−0.89-0.89 and −0.53-0.53 pp, respectively.

For GPT-5.6-Sol, the mean transfer is negative, yet a harness evolved
in another domain earns the highest score on three of four targets.
The best source is Environment Learning for SWE, SWE for Science,
and Terminal for Environment Learning. On SWE, for example, the
Environment Learning harness scores 58.3358.33, one pass ahead of the
SWE harness (54.1754.17) across 24 rollouts.

For Opus 5, evolution on Environment Learning yields the highest
score on both Terminal (60.0060.00 vs. 42.2242.22 for in-domain evolution)
and Science (44.4444.44 vs. 33.3333.33). All three outside sources beat
in-domain evolution on Terminal. Relative to the initial harness on
each target, transferring from Environment Learning to Terminal gains
26.6726.67 pp, while the reverse direction loses 17.7517.75 pp.
Because Opus 5’s main-run Terminal initial score (33.33%33.33\%) is lower than
in independent runs (46.67%46.67\%–66.67%66.67\%,
Table 12), and all three
Terminal-targeted transfers share that baseline, these Terminal transfer
deltas reflect baseline variance as well as transfer: omitting the three
Terminal-targeted cells shifts Opus 5’s mean off-diagonal change from
+5.00+5.00 pp to −0.25-0.25 pp (Appendix D.3).
Once baseline variance on Opus 5’s Terminal row is set aside, average
off-diagonal transfer is slightly negative for all three models, yet
in-domain evolution is still not a consistent upper bound on target
performance.

CodeI/O shows that training on code-derived examples can improve non-code
reasoning (Li et al., 2025). GURU and Transfer-Aware Curriculum find
that post-training gains vary across domains (Cheng et al., 2026; Yang et al., 2026).
In RSIBench, transfer from SWE to Science varies even with the source
and target fixed. Opus 5 gains 16.6716.67 pp and GPT-5.6-Sol gains
5.565.56 pp, while GPT-5.5 loses 2.782.78 pp. Even for a fixed coding source
and scientific target, whether a harness transfers depends on the model
rather than the domain pair alone.

#### 4.4 Which Harness Changes Help?

Across the 28 main runs, agents edit 11 of the 18 available modules.
We identify the modules from the files changed in each round. A single
revision can touch several modules. Agents edit Tool Runtime most often
(37 rounds), while Coding Session has the highest acceptance rate
(9/17, 52.9%). Agent Loop and Prompt each appear in 23 rounds, with
three and seven accepted revisions, respectively
(Figure 7).

To compare the two kinds of edits in
Section 4.2, we group runs by the full
set of modules changed in their accepted revisions
(Appendix D.4). In nine runs, all accepted
edits are confined to Agent Loop, Coding Session, or Tool Runtime.
All nine improve on held-out tasks (mean +8.14+8.14 pp). In six runs, the
edits are confined to Prompt or Prompt Loader. Four improve, with a mean
lift of +1.87+1.87 pp across all six. On Science, both Opus 4.8 and
GPT-5.5 edit Prompt Loader, yet Opus 4.8 gains 11.1111.11 pp and GPT-5.5
loses 8.338.33 pp. Accepted execution-module edits align with more consistent
held-out gains than prompt-only edits, while edits to the same prompt module
can still point in opposite directions across models.

#### Restricting the editable modules.

In the main runs, agents choose their own edit targets. To test how
each model fares with the same options, we run four models on the same
Terminal tasks, allowing edits to one of eight surfaces at a time (Table 3). Each run lasts
five rounds. We measure lift against the initial score of that run
(Table 12 in
Appendix D.5).

Prompt yields the largest gain for Opus 5 (+15.56+15.56 pp) and a loss
for DeepSeek V4 Pro (−4.44-4.44 pp). DeepSeek V4 Pro gains the most
with Tool Runtime or Observation (+6.67+6.67 pp each). Its Observation
and Context + Extension runs start from the same score of 35.5635.56
and finish at 42.2242.22 and 22.2222.22, respectively. No single surface helps
across all four models; the module that delivers one model’s best gain can
hurt another.

Table 3: Terminal single-surface results after five training-selected rounds.
Values are paired within-run held-out RSI lifts (S⁡(H5)−S⁡(H0)S(H\_\{5\})-S(H\_\{0\}), in percentage
points) relative to each run’s own initial harness H0H\_\{0\} (teal gains, red
losses, black no change). Runs with no accepted revision or with unchanged
held-out score are reported as 0.000.00. Bold and
highlighted cells mark the highest lift in each column.
Full initial and final scores appear in
Table 12 in
Appendix D.5.

| Editable module |
| GPT-5.6-Sol |
| Claude Opus 5 |
| GLM-5.3 |
| DeepSeek V4 Pro |
| Prompt |
| 0.00 |
| ++15.56 |
| 0.00 |
| −-4.44 |
| Agent Loop |
| 0.00 |
| −-6.67 |
| ++8.89 |
| 0.00 |
| Tool Runtime |
| −-6.67 |
| 0.00 |
| 0.00 |
| ++6.67 |
| Observation |
| 0.00 |
| ++4.44 |
| 0.00 |
| ++6.67 |
| Context + Extension |
| 0.00 |
| −-4.44 |
| 0.00 |
| −-13.33 |
| Compaction |
| ++2.22 |
| −-6.67 |
| 0.00 |
| 0.00 |
| Skills + Skill Loader |
| −-2.22 |
| −-2.22 |
| ++13.33 |
| −-2.22 |
| Hooks |
| ++2.22 |
| −-6.67 |
| 0.00 |
| 0.00 |

#### Where agents choose to search.

None of the seven models edits Observation in the unrestricted
Terminal runs (Figure 8).
The only three Observation edits in the main study come from SWE
and Science, and the gate rejects all three. On Terminal, the
Observation-only run matches DeepSeek V4 Pro’s best lift and gives
Opus 5 its second-largest gain (+4.44+4.44 pp).

GPT-5.6-Sol edits Prompt in three of five unrestricted Terminal
rounds, including both accepted revisions described in
Section 4.1. In the Prompt-only run, the gate
accepts no revision. Hooks and Compaction each yield +2.22+2.22 pp
in separate runs. GLM-5.3 targets Agent Loop in
four of five rounds. Restricting edits to Agent Loop yields +8.89+8.89 pp,
while Skills and Skill Loader together yield +13.33+13.33 pp. The other
three models each lose 2.222.22 pp with Skills and Skill Loader. Where models
spend their edits in unrestricted search does not reliably match the
surfaces that yield their largest held-out gains.

#### 4.5 Does Improvement Continue Over More Rounds?

In both 30-round Terminal runs, the last 26 rounds produce no accepted
revision. We initialize these runs independently of the five-round
experiments and keep the same tasks, per-round budgets, and training
gate (Appendix D.6). GPT-5.6-Sol accepts
revisions in rounds 3 and 4. Its training score rises from 71.11%71.11\% to
80.00%80.00\% and its held-out score from 48.8948.89 to 53.3353.33 (+4.44+4.44 pp).
Claude Opus 5 retains its initial harness throughout and scores 66.6766.67
on held-out tasks. The two runs cost $937 and $1,319, respectively.

The score cached in round 4 sets the threshold for all 26 subsequent
GPT-5.6-Sol proposals. With 36 of 45 training rollouts already passing,
a candidate needs at least 37 passes to raise the mean. Nine candidates
fail the initial screen, which uses one rollout per task. Of the 17
that receive a full evaluation, three match the incumbent’s 36 passes
and 14 fall short (Table 13).

For 12 of the 17 candidates, the gate records a severe regression on a
previously solved task as the first reason for rejection. These include
two of the three ties, where gains elsewhere offset the lost passes.
The remaining decisions cite no increase in the mean (four candidates)
or too few improved tasks (one). Simply running more rounds under the
current proposal and gating rules stalls once training performance is
already high: a cached incumbent threshold and strict regression veto block
most later candidates rather than turning extra search budget into further
gains.

#### 4.6 How Do Harness RSI and Post-Training Compare in Cost?

We compare the cost of five RSI rounds on Terminal and SWE with the
estimated compute cost of one epoch of weight updates over 284.25M
tokens (Table 18). RSI costs include search,
task execution, and held-out evaluation. Across the 39B–300B active
parameter scenarios, the update estimate falls below the
RSI cost for four models and exceeds it for three. The ratio ranges
from 0.04×0.04× for GLM-5.3 to 4.03×4.03× for DeepSeek V4 Pro.

For GPT-5.6-Sol, the two costs are close. Five rounds cost $1,369
and yield a task-weighted held-out gain of 2.902.90 pp. Assuming 300B
active parameters, we estimate the weight update alone at $1,401.

Generating the training trajectories can cost more than the update.
The frozen Codex reference costs $47 for 45 Terminal rollouts and
$97 for 24 SWE rollouts. At those rates, generating a full-benchmark proxy
of 1,780 Terminal trajectories (scaled from the 89-task Terminal-Bench 2.0
registry, whereas our curated Terminal split draws from Terminal-Bench 2.1)
and 2,260 SWE trajectories (from 113 DeepSWE tasks) would cost an additional
$10,993 before filtering and validation. Against update compute alone,
five-round harness RSI sits in a similar cost range for large
active-parameter models and varies across model sizes; once rollout
generation is included for GPT-5.6-Sol, however, the data-generation proxy
alone ($10,993) is roughly an order of magnitude above five-round RSI spend
($1,369).
Appendix F gives the full assumptions and
a separate hypothetical 10T scenario (Table 17).

### 5 Conclusion

We introduced RSIBench to test whether agents can improve the
harnesses they use to solve tasks and propose further revisions.
With model weights fixed, all seven models obtain positive overall
held-out point estimates across our 28 single-search five-round runs.
Claude Opus 5 gains 8.338.33 pp and improves in all four domains.

Held-out gains vary by model and target domain.
With edits restricted to Prompt on Terminal, Opus 5 improves and DeepSeek
V4 Pro regresses. In cross-domain transfer, a harness evolved in one domain
can help one target while harming another, and aggregate transfer means
remain sensitive to shared target-domain baselines.

Agents also build on their own revisions. In seven of the eight runs
with multiple accepted edits, the final harness outperforms the initial
one on held-out tasks. In the two 30-round Terminal searches, the
gate accepts no further revisions after round 4.

Future work can test how often these gains recur across independent
searches, compare candidates with freshly evaluated incumbents, and
measure held-out gains from harness evolution and weight updates under
matched budgets.

### 6 Limitations

Attribution.
Traces show when inherited code runs during execution and proposal generation
(Appendix E.1.3). Without a fixed-H0H\_\{0\} proposer control
or held-out evaluation of intermediate checkpoints, our results do not
isolate proposer evolution from non-recursive search.

Search and evaluation variability.
Table 2 reflects one five-round search per model–domain
pair, and Overall aggregates four domain-evolved harnesses. Fixed-harness scores do not establish
how consistently a new search will improve the harness.
Opus 5’s initial Terminal score is 33.3333.33 in the main run versus
46.6746.67–66.6766.67 in independent runs
(Table 12). With 8–15 held-out tasks
per domain (0.670.67 pp overall per SWE pass), small differences are not stable
rankings. Cached training scores can also impede later acceptances without
incumbent re-evaluation.
