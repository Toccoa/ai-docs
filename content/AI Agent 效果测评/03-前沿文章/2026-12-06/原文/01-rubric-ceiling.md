# 原文存档｜Breaking the Rubric Ceiling: BiLevel Solution-Rubric Co-Evolution for Non-Verifiable Tasks

> 来源：arXiv:2612.05418v1（cs.CL）　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.05418
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

LLM-driven evolutionary search has achieved substantial progress on open-ended tasks with computable objectives. For non-verifiable open-ended tasks, however, solution quality cannot be measured directly, motivating the use of natural-language rubrics for evaluation. Defining an adequate rubric before search begins is difficult, as task descriptions may leave important quality dimensions unspecified. Even an initially useful rubric may lose discriminative power as the population improves: candidates can satisfy its criteria similarly well while still differing meaningfully in quality, a problem we refer to as the rubric ceiling. We introduce BISCUIT, a bilevel framework that co-evolves candidate solutions and their evaluation rubric. The search optimizes solutions under the current rubric. At fixed intervals, a proposer analyzes patterns in the scored population to locate criteria that have become uninformative, and an independent judge screens proposed modifications against external domain references, adopting revisions that maintain or improve rubric quality. The revised rubric then guides the next phase of search. We evaluate BISCUIT on 60 tasks from five benchmarks spanning professional writing, healthcare, legal practice, and financial analysis. Across two backbone models, BISCUIT achieves the highest average official score, outperforming the strongest evolutionary baseline by 3.4 and 3.1 points. The advantage persists at equal budget.

1 Introduction
In open-ended optimization and discovery, the best solution is not known in advance, nor is there a reliable path to finding it (Mang et al., 2026; Yuksekgonul et al., 2026; Lehman and Stanley, 2011). In these settings, one-shot LLM generation cannot learn from earlier attempts. Iterative search instead allows promising candidates to be preserved and partial improvements to accumulate. Recent systems such as FunSearch (Romera-Paredes et al., 2024) and AlphaEvolve (Novikov et al., 2025) instantiate this idea by placing an LLM inside a population-based evolutionary loop: at each iteration, they select parents from a population of previously evaluated candidates, prompt the LLM to generate variants, score the offspring, and retain promising candidates for subsequent rounds. This approach has sustained improvement over long search horizons in mathematical discovery, algorithm engineering, and systems optimization (Georgiev et al., 2025; Imajuku et al., 2025; Ouyang et al., 2025).
Figure 1: The rubric ceiling. Under a fixed rubric (left), candidates quickly saturate the rubric score, and the best official score plateaus despite continued search. BISCUIT (right) evolves the rubric during search. Example from HealthBench 47c18c3f.
In these applications, a computable objective, such as the sum of radii in circle packing (Georgiev et al., 2025), lets the search compare candidates directly and reliably. Many open-ended tasks offer no such objective: the quality of professional legal and financial advice (Akyürek et al., 2026; Shi et al., 2026), medical guidance (Arora et al., 2025), creative writing (Wu et al., 2025; Paech, 2025), or insights drawn from data (Gan et al., 2026) cannot be verified by computation. Such non-verifiable tasks are instead commonly evaluated with natural-language rubrics, against which an LLM judge scores each response (Ye et al., 2024b; Kim et al., 2024; Gunjal et al., 2026), and recent expert benchmarks grade them with task-specific rubrics written by domain professionals (Arora et al., 2025; Akyürek et al., 2026; Shi et al., 2026). A rubric thus becomes the natural evaluator for evolutionary search on non-verifiable tasks.
However, using a fixed rubric to guide solution evolution presents two difficulties. First, a rubric must be written before search begins, yet the task description alone seldom comprehensively specifies the dimensions that distinguish a good response from a mediocre one and important aspects of quality may be left out or stated too loosely (Xu et al., 2023). Second, even criteria that are useful early on can lose their discriminative power as the solution population improves. When most candidates already satisfy a criterion, it no longer helps the search tell them apart (Ding et al., 2026). We refer to this as the rubric ceiling (Figure 1).
Recent work adapts rubrics during reinforcement learning (Kim et al., 2025; Shao et al., 2026; Ding et al., 2026; Wang et al., 2026a) and skill optimization (Chen et al., 2026b), refining criteria across many prompts using generated responses and evaluation feedback. Evolutionary search on a single task accumulates a different kind of evidence: as candidates are evaluated under the same rubric, patterns in their evaluation can reveal criteria that have become uninformative or misleading. This raises the question at the heart of this paper: can the evidence accumulated during search expose the limits of the rubric that guides it, and can revising the rubric at those limits let the search push further?
We present BISCUIT, a bilevel framework that addresses this question by co-evolving solutions and their evaluation rubric (Figure 2). An evolutionary search generates and improves candidate solutions, with the rubric serving as the evaluation function. At fixed intervals, the search pauses to evolve the rubric. A proposer analyzes scoring patterns in the population to propose targeted rubric modifications, and an independent judge screens each modification against external knowledge, adopting only those that maintain or improve rubric quality. The revised rubric then guides the next phase of solution search, and the cycle repeats. We evaluate BISCUIT across five benchmarks spanning professional writing, healthcare, legal practice, and financial analysis. Across two backbone models, BISCUIT achieves the highest average official score on both metrics, improving over the strongest baseline by 3.4 points (DeepSeek-V4.1-Flash) and 3.1 points (GPT-OSS-120B) on top-ranked answers. When truncated to the same token budget as the fixed-rubric baseline, the advantage persists (+4.0 and +2.7), confirming that the gains stem from rubric co-evolution rather than additional compute.
Our contributions are threefold: (i) We characterize the rubric ceiling in LLM-driven evolutionary search: as candidates improve under a fixed rubric, scoring ties accumulate and the rubric loses the discriminative power needed to guide further search. (ii) We propose BISCUIT, a framework that co-evolves solutions and their evaluation rubric through a propose-judge loop informed by scoring patterns in the search history and external domain references. (iii) On 60 tasks from five expert-graded benchmarks across two backbone models, BISCUIT achieves the highest average official score, with gains persisting under budget-matched comparison.
2 Related Work
LLM-Driven Evolutionary Search.
FunSearch and AlphaEvolve demonstrated that LLM-driven population-based search can sustain improvement over long horizons in mathematical discovery and algorithm engineering (Romera-Paredes et al., 2024; Novikov et al., 2025). The open-source OpenEvolve reimplementation (Sharma, 2025) provides the search backend we build on, combining island-based MAP-Elites with inter-island migration. EvoDuet extends OpenEvolve by co-evolving web-retrieval queries alongside solutions, using retrieved documents to guide candidate generation (Lee et al., 2026a). Subsequent work improves how candidates are selected and varied: ShinkaEvolve introduces weighted parent sampling and adaptive model selection (Lange et al., 2026), GEPA adds natural-language reflection with Pareto-based selection (Agrawal et al., 2026), AdaEvolve adapts exploration and resource allocation using improvement history (Cemri et al., 2026), and EvoX jointly evolves candidates and search strategies (Liu et al., 2026a). Other directions include learning-based variation operators (Wang et al., 2026b; Lee et al., 2026b), autonomous coding agents (Chen et al., 2026c; Qu et al., 2026), structured parallel search (Ye et al., 2026), and reusing search experience to guide subsequent proposals (Liu et al., 2024; Jiang et al., 2026; Ye et al., 2024a; Chen et al., 2026a; Kiet et al., 2026).
Evolving Evaluation Criteria.
Rubric-based evaluation methods ground LLM judgments in explicit criteria (Appendix A). We build on this paradigm but evolve the rubric during search. Recent methods adapt rubrics during training. MPO uses a meta-reward model to refine the reward model’s evaluation rubric as policy training progresses (Kim et al., 2025); DR Tulu’s RLER adds and prunes rubric criteria from current rollouts and search traces (Shao et al., 2026); RLCER and EvoLM jointly improve rubric-generation and policy capabilities within shared models (Sheng et al., 2026; Li et al., 2026); DynamicRubric and EvoRubrics couple learnable rubric generators with policy optimization (Wang et al., 2026a; Ding et al., 2026); GenRubric uses reinforcement learning to train rubric generators through cross-rubric consistency signals (Chen et al., 2026d). These methods refine rubrics across many prompts during training, using gradient-based updates. A separate line of work co-evolves evaluation alongside solvers without training. SAFE maintains co-evolving populations of candidate solutions and objective functions (Sipper et al., 2019). DecoEvo co-evolves solver and rubric-generator skills under separate update objectives (Chen et al., 2026b). Double Ratchet co-evolves agent skills and evaluator expressions, using sparse anchors and unlabeled-output consensus to validate evaluators (Zhang et al., 2026). Janus co-evolves programs and executable proxy evaluators, using proxies only to prioritize candidates for real evaluation (Liu et al., 2026c). Jwa et al. (2026) show that LLM evaluators can improve at test time by accumulating evaluation insights from challenging cases. While these methods rely on training signals, external anchors, or cross-task data to guide rubric updates, BISCUIT derives its revision signal from rubric scoring patterns within the evolutionary search history and refines the rubric through a propose-judge loop. The revised rubric in turn guides subsequent solution evolution, allowing the rubric to co-evolve with the solution population.
3 Methodology
3.1 Preliminaries
Given a task
q
q
, a candidate solution space
𝒳
q
\mathcal{X}_{q}
, and an initial rubric
R
R_{0}
, we consider an iterative search that generates candidates
x
x
…
x_{1},x_{2},\ldots
and returns a final solution
x
^
\hat{x}
. Let
U
q
:
𝒳
q
→
ℝ
U_{q}:\mathcal{X}_{q}\rightarrow\mathbb{R}
denote task-dependent solution quality, which is not directly accessible during search. The search objective is

max
⁡
U
q

x
^
\max U_{q}(\hat{x}).

During search, candidates are assessed by a rubric-conditioned evaluator
E
E
:

s
t
f
t
=
E
⁡
q
x
t
R
k
⁡
t
(s_{t},f_{t})=E\bigl(q,x_{t};R_{k(t)}\bigr),

where
s
t
s_{t}
and
f
t
f_{t}
denote the score and feedback for candidate
x
t
x_{t}
under rubric version
R
k
⁡
t
R_{k(t)}
For each candidate, we record its parent
x
t
par
x_{t}^{\mathrm{par}}
, the candidate
x
t
x_{t}
, and its assessment, yielding the search history

ℋ
t
=
{
x
i
par
x
i
R
k
⁡
i
s
i
f
i
}
i
=
t
\mathcal{H}_{t}=\left\{\bigl(x_{i}^{\mathrm{par}},x_{i},R_{k(i)},s_{i},f_{i}\bigr)\right\}_{i=1}^{t}.

The search maintains a population
𝒫
t
\mathcal{P}_{t}
of retained candidates at step
t
t
3.2 Bilevel Coevolution Framework

Figure 2: Overview of BISCUIT. (a) Search set up. (b) Bilevel framework: inner solution evolution and outer rubric evolution. (c) Execution timeline for a single task.
BISCUIT alternates between two phases: solution evolution under a fixed rubric
R
k
R_{k}
, and rubric evolution that produces
R
k
+
R_{k+1}
before the next phase of search (Figure 2). Solution evolution generates candidates, scores them via
E
⁡
q
x
t
R
k
E(q,x_{t};R_{k})
, and updates the population
𝒫
t
\mathcal{P}_{t}
and search history
ℋ
t
\mathcal{H}_{t}
. Rubric evolution draws on
ℋ
t
\mathcal{H}_{t}
to diagnose where
R
k
R_{k}
has become uninformative, and revises it so that subsequent search can continue to improve. The bilevel structure is cast as:

R
k
+
=
arg
⁡
max
R
∈
ℛ
k

𝒥
o

R
⏟

outer: rubric evolution

s.t.
x
^
∈
arg
⁡
max
x
∈
{
x
i
}
i
=
T
⁡
s
⁡
x
R
K
⏟

inner: solution evolution
\begin{split}&\underbrace{R_{k+1}=\arg\max_{R\in\mathcal{R}_{k}}\mathcal{J}_{o}(R)}_{\text{outer: rubric evolution}}\\[6.0pt] &\text{s.t.}\quad\underbrace{\hat{x}\in\arg\max_{x\in\{x_{i}\}_{i=1}^{T}}s(x;\,R_{K})}_{\text{inner: solution evolution}}\end{split}

where
ℛ
k
\mathcal{R}_{k}
is the set of candidate rubrics obtained by applying subsets of modifications proposed by
𝒜
⁡
q
R
k
ℋ
t
k
\mathcal{A}(q,R_{k},\mathcal{H}_{t_{k}})
to
R
k
R_{k}
, and
𝒥
o

R
∈
[
]
\mathcal{J}_{o}(R)\in[0,100]
is the overall quality score assigned by an independent judge informed by external domain references
ℐ
q
\mathcal{I}_{q}
for task
q
q
(§3.4). The two levels are coupled through
R
k
R_{k}
and
ℋ
t
k
\mathcal{H}_{t_{k}}
: solution search evaluates candidates under
R
k
R_{k}
, and rubric evolution uses
ℋ
t
k
\mathcal{H}_{t_{k}}
to identify where
R
k
R_{k}
needs revision.
Rubric evolution is triggered every
G
G
generations. Before solution evolution resumes, candidates in
𝒫
t
\mathcal{P}_{t}
are re-evaluated under
R
k
+
R_{k+1}
. The final top-1 and top-10 are selected from the full search history ranked under
R
K
R_{K}
. The full procedure is given in Algorithm 1.
3.3 Solution Evolution
We build on the OpenEvolve search backend (Sharma, 2025; Liu et al., 2026b), which combines island-based MAP-Elites with inter-island migration. The rubric
R
k
R_{k}
remains fixed throughout each solution-evolution phase.
Rubric-conditioned evaluation.
Each rubric
R
k
=
{
c
k
j
w
k
j
}
j
=
m
k
R_{k}=\{(c_{k,j},w_{k,j})\}_{j=1}^{m_{k}}
contains
m
k
m_{k}
criteria, where
c
k
j
c_{k,j}
specifies a criterion together with its assessment guidance, and
w
k
j
∈
[
−
]
∖
{
}
w_{k,j}\in[-10,10]\setminus\{0\}
is its weight. A positive weight indicates a desired quality and a negative weight indicates an error to penalize. The evaluator
E
E
returns
e
k
j

x
t
∣
q
∈
{
}
e_{k,j}(x_{t}\mid q)\in\{0,1\}
with a supporting explanation, where
e
k
j
=
e_{k,j}=1
means the desired outcome: a positive criterion is satisfied, or a penalty criterion is not triggered. The aggregate score is

s
t
=
⋅
∑
j
=
m
k
|
w
k
j
|

e
k
j

x
t
∣
q
∑
j
=
m
k
|
w
k
j
|
∈
[
]
s_{t}=100\cdot\frac{\sum_{j=1}^{m_{k}}|w_{k,j}|\,e_{k,j}(x_{t}\mid q)}{\sum_{j=1}^{m_{k}}|w_{k,j}|}\in[0,100].

The per-criterion verdicts and explanations constitute the feedback
f
t
f_{t}
Candidate generation.
At each iteration a parent
x
t
par
x^{\mathrm{par}}_{t}
is selected from
𝒫
t
−
\mathcal{P}_{t-1}
, and the generator
𝒢
\mathcal{G}
produces a revision conditioned on the parent, up to five context candidates
𝒞
t
\mathcal{C}_{t}
from the parent’s island (including the island’s best and candidates from neighbouring MAP-Elites cells), and a disclosure summary
ϕ
⁡
R
k
f

<
t
\phi(R_{k},f_{<t})
consisting of the question headings, the parent’s total rubric score, and, for each question, the number of requirements met and errors triggered by the parent:

x
t
∼
𝒢
⋅
∣
q
x
t
par
ϕ
R
k
f

<
t
𝒞
t
x_{t}\sim\mathcal{G}\bigl(\cdot\mid q,\,x^{\mathrm{par}}_{t},\,\phi(R_{k},f_{<t}),\,\mathcal{C}_{t}\bigr).

The generator sees the question headings and the total rubric scores and per-question completion counts of the parent and context candidates. The rubric’s detailed requirements influence generation only through selection pressure on the population. This limited disclosure is intended to reduce convergence to rubric-specific phrasing (§4.6). All parent–offspring records are retained in
ℋ
t
\mathcal{H}_{t}
regardless of whether the candidate enters the population.
3.4 Rubric Evolution
Initial rubric.
The initial rubric
R
R_{0}
is generated from the task description
q
q
and external domain references
ℐ
q
\mathcal{I}_{q}
, without access to any solutions.
Proposer.
At each rubric-evolution phase, the proposer
𝒜
\mathcal{A}
analyzes how candidates in
ℋ
t
k
\mathcal{H}_{t_{k}}
score across criteria of
R
k
R_{k}
to identify diagnostic patterns that signal where the rubric may need revision. These include criteria on which top candidates receive identical scores, criteria that the entire population satisfies or fails, and criteria whose verdicts fluctuate across similar candidates (the full set of seven pattern types is given in Appendix B). Given these patterns, selected candidates from
ℋ
t
k
\mathcal{H}_{t_{k}}
, and a record of modifications adopted in previous phases,
𝒜
\mathcal{A}
proposes a set of modifications
Δ
=
{
δ
…
δ
n
}
\Delta=\{\delta_{1},\ldots,\delta_{n}\}
with
n
≤
n\leq 8
. Each
δ
j
\delta_{j}
applies one of six operations to one or two criteria of
R
k
R_{k}
: add, rewrite, reweight, delete, split, or merge. The total number of criteria is capped at
m
k
≤
m_{k}\leq 30
. During rubric evolution, the proposer does not access
ℐ
q
\mathcal{I}_{q}
directly. Besides the search history, it receives the judge’s critique of the main problems in
R
k
R_{k}
, which the judge writes with
ℐ
q
\mathcal{I}_{q}
Judge.
A judge
𝒥
\mathcal{J}
evaluates proposed modifications using external domain references
ℐ
q
\mathcal{I}_{q}
, which consist of official rubrics from related tasks in the same benchmark and domain passages retrieved for
q
q
(ablated in §4.6).
𝒥
\mathcal{J}
scores each modification
δ
j
\delta_{j}
applied to
R
k
R_{k}
individually, assessing the resulting rubric on validity, specificity, and coverage, and assigning an overall score
𝒥
o

R
k
⊕
δ
j
∈
[
]
\mathcal{J}_{o}(R_{k}\oplus\delta_{j})\in[0,100]
. A modification is accepted if

𝒥
o

R
k
⊕
δ
j
≥
𝒥
o

R
k
\mathcal{J}_{o}(R_{k}\oplus\delta_{j})\;\geq\;\mathcal{J}_{o}(R_{k}).

Accepted modifications are then combined. When multiple are accepted, the judge selects the highest-scoring combination (Appendix B).
Iteration and selection.
Each rubric-evolution phase iterates the propose–judge cycle up to
L
L
times, with each round operating on the updated working rubric. The phase returns the highest-scoring result as
R
k
+
R_{k+1}
, retaining
R
k
R_{k}
when no round improves it.
4 Experiments
We evaluate BISCUIT along different dimensions: whether co-evolution improves solution quality (§4.2), whether the rubrics themselves improve (§4.3), where the gains come from (§4.4), whether gains persist under cost control (§4.5), which components contribute and further analysis of the method (§4.6).

WritingBench
HealthBench
PLawBench
PRBench-F
PRBench-L
Average
Method
Avg.@1
Avg.@10
Avg.@1
Avg.@10
Avg.@1
Avg.@10
Avg.@1
Avg.@10
Avg.@1
Avg.@10
Avg.@1
Avg.@10
Model: DeepSeek-V4.1-Flash
One-shot
Best-of-N
Best-of-N (+refs)
OpenEvolve
EvoX
GEPA
AdaEvolve
BISCUIT
Model: GPT-OSS-120B
One-shot
Best-of-N
Best-of-N (+refs)
OpenEvolve
EvoX
GEPA
AdaEvolve
BISCUIT
Table 1: Official scores (0–100, higher is better) on the 60 evaluation tasks, graded by each benchmark’s official evaluator. Avg.@1: score of each method’s top-ranked answer; Avg.@10: mean score of its top-10 distinct answers; Average is computed over all 60 tasks. Bold: best; underline: second best within each backbone.
4.1 Experimental Setup
Tasks.
We evaluate on 60 tasks drawn from five benchmarks (the main set): WritingBench (Wu et al., 2025) (creative and professional writing), HealthBench (Arora et al., 2025) (medical advice and communication), PLawBench (Shi et al., 2026) (Chinese legal consultation), and PRBench (Akyürek et al., 2026) Finance and Legal (PRBench-F and PRBench-L; professional financial and legal analysis), with 12 tasks per benchmark. We focus on tasks that leave room for improvement for the backbone model (DeepSeek-V4.1-Flash; DeepSeek-AI 2026): we score candidate tasks with a one-shot baseline graded by each benchmark’s official evaluator, and select tasks with low or moderate one-shot scores, where iterative search has room to improve.
Official evaluation.
All answers are evaluated by each benchmark’s official rubric and grader (grader details in Appendix C.1). Official rubrics and grades for the target task are never visible to any method during search. The external references
ℐ
q
\mathcal{I}_{q}
include official rubrics from up to 5 related tasks in the same benchmark and up to 3 web-retrieved domain passages, but never the rubric for the task being solved.
Baselines.
We compare against three non-iterative and four evolutionary baselines. One-shot generates a single response from the backbone model. Best-of-N independently samples
N
N
candidates given only the task description, and Best-of-N (+refs) additionally provides the same external references
ℐ
q
\mathcal{I}_{q}
available to BISCUIT’s initial rubric and judge. Among evolutionary methods, OpenEvolve (Sharma, 2025) runs population-based search under a fixed rubric
R
R_{0}
; GEPA (Agrawal et al., 2026), AdaEvolve (Cemri et al., 2026), and EvoX (Liu et al., 2026a) improve candidate selection and variation strategies while also using a fixed rubric (§2). All evolutionary methods use the same initial rubric
R
R_{0}
. Best-of-N generates
N
=
N{=}70
independent candidates and selects the top-ranked one under
R
R_{0}
Metrics.
For solution quality, we report the official score (0-100) of each method’s top-ranked answer (Avg.@1) and the mean official score of its top-10 distinct answers (Avg.@10), where ranking is determined by each method’s own final rubric and scorer. Ties are broken by earliest generation, following OpenEvolve’s default (Figure 3). For rubric quality (§4.3), we track two metrics across rubric versions
R
R_{0}
through
R
K
R_{K}
: (i) pairwise ranking agreement, the fraction of held-out answer pairs on which the rubric’s ranking matches the official ranking; and (ii) pairwise discrimination, the fraction of answer pairs the rubric distinguishes. Both are computed per task and averaged.
Implementation.
The generator, scorer, proposer, and judge all use the same backbone model. Only the official grader is external. We test two backbones: DeepSeek-V4.1 Flash (DeepSeek-AI, 2026) and GPT-OSS-120B (OpenAI, 2025a). Search runs for 70 generations with 5 rubric updates evenly spaced. The initial rubric
R
R_{0}
is generated from the task description and external references
ℐ
q
\mathcal{I}_{q}
. Full details are in Appendix C.1.
4.2 Main Results
Table 1 reports official scores across all 60 tasks, graded by each benchmark’s designated evaluator. BISCUIT achieves the highest average score under both backbone models: 73.1 Avg.@1 and 71.9 Avg.@10 with DeepSeek-V4.1-Flash, and 65.5 and 61.9 with GPT-OSS-120B, outperforming the next best method by 3.4 and 3.1 points on Avg.@1 respectively. The Avg.@10 gains indicate that the improvement extends beyond selection to the candidate pool itself. Evolutionary baselines already improve substantially over non-iterative methods, raising the DeepSeek average from 59.4 to the 67–70 range, BISCUIT pushes this further to 73.1, widening the gap between co-evolution and fixed-rubric search. With GPT-OSS-120B, a similar progression holds: evolutionary methods reach 59–62, and BISCUIT reaches 65.5.
The gains vary across benchmarks. The largest improvement appears on PRBench-F, where BISCUIT outperforms the next best baseline by 5.1 points with DeepSeek and 7.9 points with GPT-OSS. On this benchmark, evolutionary baselines cluster within a narrow range (54–58 with DeepSeek, 52–56 with GPT-OSS), consistent with a rubric ceiling: as candidates improve, the initial rubric can no longer distinguish among them (Figure 3), and additional search yields diminishing returns. On WritingBench, BISCUIT reaches 85.8 with DeepSeek, the highest single-benchmark score in the table, and leads on both metrics with both backbones. On HealthBench, BISCUIT leads on Avg.@1 with both backbones and achieves the highest Avg.@10 with DeepSeek (68.5, +2.2 over the next method). Per-benchmark variation is expected given the different capability profiles of the two backbones: for instance, GPT-OSS’s one-shot score on PLawBench is 35.1 compared to DeepSeek’s 66.1, a domain-specific gap that affects all methods equally.
4.3 Rubric Quality Across Evolution
We evaluate each rubric version
R
R_{0}
through
R
R_{5}
on 20 held-out answers per task sampled from baseline methods. Each rubric is compared against the benchmark’s official rubric (GOLD) using pairwise discrimination and pairwise ranking agreement (Figure 4). Discrimination rises on all five benchmarks, from 0.68 to 0.87 on average, with the largest gain on PRBench-F (0.57 to 0.94). Ranking agreement improves on HealthBench (+0.11) and PRBench-L (+0.12). On the remaining three benchmarks the rubric maintains its alignment with official criteria while gaining finer granularity. PRBench-F, where discrimination improves the most, also shows the largest official-score gain in Table 1, suggesting that finer granularity among candidates can benefit subsequent search.
Figure 3: Rubric evolution reduces scoring ties at the top of the population. Each dot shows the fraction of candidates that tie for the highest internal rubric score.
Figure 3 shows that under OpenEvolve’s fixed rubric, a large fraction of candidates tie for the highest internal score, reaching over 60% on PRBench-F with DeepSeek. When most candidates appear equally good to the rubric, further search cannot improve selection. BISCUIT’s evolved rubric reduces ties on every benchmark with both backbones, by 0.32 on average with DeepSeek and 0.21 with GPT.
Figure 4: Rubric quality across evolution on the main set. Shaded band: 95% CI over tasks.
4.4 Selection vs. Generation
The evolved rubric can improve results in two ways: by selecting better answers from the same pool, and by guiding the search toward better answers. Table 2 separates the two by cross-evaluating each method’s answers under the other’s rubric. Selecting from OpenEvolve’s answers with BISCUIT’s final rubric raises Avg.@1 from 68.1 to 71.6 (+3.5), while BISCUIT’s answers selected with the initial
R
R_{0}
score 69.0 (+0.9 over OpenEvolve). The larger gain comes from selection, where the evolved rubric distinguishes among answers that a fixed rubric ties (Figure 3). The two effects are complementary: BISCUIT’s answers under its final rubric reach 73.1. We also test refining the rubric only after search ends. Running BISCUIT’s five rubric updates on OpenEvolve’s finished search history and re-ranking with the resulting rubric improves over OpenEvolve by 2.7 points, close to re-ranking with BISCUIT’s final rubric, but remains 2.2 points below BISCUIT (Appendix D.4). Evolving the rubric together with the solutions leads to better candidates than refining it afterwards.

Selected with
Answers from
R
R_{0}
final
R
R
(BISCUIT)
OpenEvolve
BISCUIT
Table 2: Selection vs. generation (DeepSeek, main set, Avg.@1). Each run’s full history is re-ranked with the other rubric, and the new Top-1 is graded officially.
4.5 Cost and Budget-Matched Comparison
Figure 5: Avg.@1 of OpenEvolve, BISCUIT truncated at OpenEvolve’s token budget (budget-matched), and BISCUIT on the main set. Lines and numbers mark the gain of budget-matched BISCUIT over OpenEvolve.
Table 3 reports total search tokens for each method. BISCUIT uses 2.58
×
\times
OpenEvolve’s tokens with DeepSeek and 2.29
×
\times
with GPT-OSS, with the extra cost going to rubric evolution (proposer and judge calls) and re-scoring the population after each rubric update. Without re-scoring, the ratio is 1.67
×
\times
and 1.61
×
\times
. Re-scoring accounts for about a third of BISCUIT’s total cost; the remainder of the overhead comes from proposer and judge calls during rubric evolution. Other evolutionary baselines range from 0.66
×
\times
to 1.22
×
\times
of OpenEvolve. In addition to higher-quality solutions, BISCUIT yields an evolved rubric that can be reused for future evaluation on the same task.

DS
GPT
Method
Tok.
Rel.
Tok.
Rel.
Best-of-N
×
\times
×
\times
Best-of-N (+refs)
×
\times
×
\times
OpenEvolve
×
\times
×
\times
EvoX
×
\times
×
\times
GEPA
×
\times
×
\times
AdaEvolve
×
\times
×
\times
BISCUIT
×
\times
×
\times
w/o re-scoring
×
\times
×
\times
Table 3: Search tokens over the main set, including candidate generation and all in-search scoring.
To test whether BISCUIT’s gains come from method itself or from additional compute, we truncate its search at OpenEvolve’s token budget, as shown in Figure 5. At equal cost, BISCUIT already outperforms OpenEvolve by 4.0 points on Avg.@1 with DeepSeek and 2.7 with GPT-OSS, with gains across all benchmarks with DeepSeek and on most with GPT-OSS. The full search provides further improvement, but the benefit of our method is realized early in the process.
4.6 Ablation and Further Analysis
Component ablations.
Due to computational resource constraints, we run ablations on a 30-task subset of the main set (6 per benchmark; the ablation subset) with the DeepSeek backbone. Table 4 removes one component at a time from BISCUIT. We test four variants: w/o
𝒥
\mathcal{J}
accepts all proposed rubric edits without judge screening, and the proposer receives no judge critique; no answers to
𝒜
\mathcal{A}
lets the proposer see only the task, the current rubric, and the judge’s critique, not candidate answers or their scores; full rubric to
𝒢
\mathcal{G}
gives the generator the complete rubric text; and w/o ref. rubrics removes the reference rubrics from
ℐ
q
\mathcal{I}_{q}
. Limited disclosure has the largest effect: showing the full rubric to the generator drops Avg.@1 by 6.7 points and raises the tie rate from 0.24 to 0.40. Possible explanations are answer homogenization, where the generator converges on similar responses that satisfy the same criteria, and rubric gaming, where responses meet the visible criteria directly. Removing reference rubrics costs 6.1 points. The judge (
−
) and answer information for the proposer (
−
) each cause consistent drops. Every BISCUIT variant, including the weakest, outperforms OpenEvolve. BISCUIT also outperforms OpenEvolve with stronger or weaker proposer and judge models (Appendix D.5).
Variant
Avg.@1
Avg.@10
Tie
|
R
|
|R|
BISCUIT
w/o
𝒥
\mathcal{J}
−
−
0.26 +0.02
−
no answers to
𝒜
\mathcal{A}
−
73.8 +0.6
−
27.9 +0.5
full rubric to
𝒢
\mathcal{G}
−
−
0.40 +0.16
27.7 +0.3
w/o ref. rubrics
−
−
0.25 +0.01
−
OpenEvolve
−
−
0.61 +0.37
−
w/o ref. rubrics
−
−
0.56 +0.32
−
richer
R
R_{0}
−
−
0.37 +0.13
±
\pm
Table 4: Ablation results on ablation subset.
Dependence on reference rubrics.
Effectively using external reference criteria is an important part of BISCUIT. Without reference rubrics, where the judge relies only on retrieved domain knowledge, BISCUIT drops from 75.3 to 69.2 (Table 4). It still outperforms OpenEvolve by 3.5 points, and by 0.7 points when OpenEvolve also runs without reference rubrics (68.5). To test less relevant references, we replace the judge’s five reference rubrics on the 12 HealthBench tasks with expert rubrics randomly drawn from PRBench-F and PRBench-L, keeping
R
R_{0}
and the domain knowledge unchanged. BISCUIT reaches 68.4, 3.1 points above OpenEvolve (65.3) and 1.5 points below BISCUIT with same-benchmark references (69.9; Appendix D.6). BISCUIT thus benefits most from relevant reference rubrics and still generalizes when only less relevant ones are available. To apply BISCUIT to a new task, a user needs the task itself, five expert-written rubrics for related tasks, and domain knowledge retrieved from the web.
Evolved criteria vs. more criteria.
We also test a richer
R
R_{0}
: an initial rubric with the same number of criteria as BISCUIT’s final rubric (27.4), used with OpenEvolve’s fixed-rubric search. This raises OpenEvolve from 65.7 to 71.3 and reduces its tie rate from 0.61 to 0.37. More criteria do help, but BISCUIT still leads by 4.0 points with a lower tie rate (0.24 vs. 0.37), indicating that criteria found through evolution are more effective than criteria written at initialization. GPT-OSS provides further evidence: its evolved rubrics maintain the same criterion count as
R
R_{0}
, yet its tie rate still falls by 0.21 (Appendix D.1).
Rubric update in practice.
On one task, a user asks for a quick fix for suspected B12 deficiency (full case study in Appendix D.7). The rubric generated for this task penalizes recommending supplements “immediately as a quick fix,” but candidates write “if you truly can’t get tested soon […] 1000 mcg daily is generally safe.” Taking B12 before testing can mask the deficiency. The official evaluation penalizes this advice, but the rubric does not. For 24 generations the gap persists.
At the second rubric evolution, the judge rates the current rubric at 88/100 and notes “no explicit penalty for giving specific B12 dosing.” The proposer receives this critique alongside three solutions from the population, all containing the 1000 mcg recommendation. Across three propose-judge iterations, 15 modifications are proposed and 12 accepted:
•	• Iteration 1 (88 →
\to

92): extends the penalty to cover giving a specific dose without prior evaluation; adds a new penalty for treating B12 deficiency with folate alone.

•	• Iteration 2 (92 →
\to

94): merges two overlapping “no quick fix” criteria into one, eliminating double-counting.

•	• Iteration 3 (94 →
\to

95): rewrites the provider-referral criterion to remove overlap with an existing penalty.

Under the updated rubric, candidates containing this advice score 85-91, down from 96.7. This is the drop at generation 24 in Figure 1. In subsequent generations, BISCUIT candidates increasingly move the dosing advice to after confirmed diagnosis. By the end of the search, most BISCUIT solutions stop recommending a dose before testing while OpenEvolve solutions still do.
5 Conclusion
We introduce BISCUIT, a framework that co-evolves candidate solutions and their evaluation rubric during LLM-driven evolutionary search. A proposer diagnoses where the rubric has lost discriminative power by analyzing scoring patterns in the population, and a judge screens each proposed revision against external domain references to keep rubric changes aligned with task-level quality. On five benchmarks across two backbone models, BISCUIT outperforms the strongest evolutionary baseline by 3.4 and 3.1 points, with the advantage persisting at equal token budget. The evolved rubrics reduce scoring ties and sharpen discrimination, enabling the search to both generate better candidates and select among them more effectively.
Limitations
BISCUIT uses approximately 2.5
×
\times
the tokens of fixed-rubric search, though budget-matched results show that the advantage appears early. The judge relies on reference rubrics from related tasks in the same benchmark, which may not be available in all settings, and when neither method uses them, BISCUIT’s lead over OpenEvolve shrinks to 0.7 points. All results are from single seed due to computational constraints; variance across seeds is not measured. Our evaluation covers five benchmarks and two backbone models, whether the findings generalize to other domains and models remains to be tested. All methods break ties by retaining the earliest-generated candidate, following OpenEvolve’s default. Under fixed rubrics, tie rates reach 0.4–0.6, making this rule influential. Exploring tie-breaking strategies that better leverage the full search history is a direction for future work.
Ethical Considerations
BISCUIT is a research method for improving search on non-verifiable tasks; the responses it produces in healthcare, legal, and financial domains are evaluated against benchmark rubrics and are not intended to serve as professional medical, legal, or financial advice. Benchmark scores do not guarantee that a response is safe or correct for a real user, and any deployment in these domains would require expert oversight. We use WritingBench (Apache-2.0), HealthBench (MIT), and PRBench (CC BY 4.0) under their respective licenses. PLawBench is publicly released by its authors for evaluating LLMs and we use it solely for research evaluation. We used AI assistants for coding assistance and for polishing the writing. All content and code were reviewed and verified by the authors.
Acknowledgments
We thank members of the Minnesota NLP group for their valuable feedback and comments. We are especially grateful to Young-Jun Lee for his insightful feedback and suggestions on this work.