# 原文存档｜ASD: Auditing Source Dependence in LLM Judges For Scientific Benchmarking

> 来源：arXiv:2612.41116v1（cs.CL）　｜　日期：2026-11-14
> 原文链接：https://arxiv.org/abs/2612.41116
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

LLM judges are widely used to evaluate AI agents on open-ended scientific benchmarks, where expert grading is prohibitively costly. These benchmarks are often constructed from published papers, which raises the question of whether a verdict reflects the quality of the answer or access to the source paper, since judges can often consult the same literature. This question is critical for scientific tasks, where often no source paper or mark scheme exists and judges must rely only on other information such as relevant knowledge databases. We propose Auditing Source Dependence (ASD), a two-stage pipeline that measures source dependence as the change in a judge’s verdict when the source content in its evidence is varied. ASD first builds a catalog of relevant and irrelevant papers for each task and splits all the papers into passages (paragraphs and topic blocks) labeled by rhetorical role. It then judges the same answer while swapping the source paper in and out of the judge’s evidence. To locate source dependence within the paper, it further applies counterfactual edits to single passages of the source paper. Across BiomniBench, BixBench, and LABBench2, replacing a relevant paper with the source paper raises judge accuracy in 70 of 72 cases, and a judge passes only 4.9% of the LABBench2 reference answers without the source paper, compared to 52.5% with it. Moreover, editing a single passage can reverse the verdict on an unchanged answer and removing a passage changes 5.0% of the verdicts, compared to 0.3% when the same input is judged again and 0.5% when the passage is paraphrased. Among topic blocks, results blocks change verdicts most often (17.9% compared to 10.1-13.6% for other roles), whereas paragraphs change verdicts at similar rates across roles. These findings motivate reporting the evidence given to LLM judges and their source sensitivity alongside agent performance.

1 Introduction
AI Agent assistants are now automating work in many industries, including software engineering, finance and recently fundamental sciences (Huang et al., 2026; Anthropic, 2026b; OpenAI, 2026d), and there is an increase in agentic benchmarks (Qu et al., 2026; Chen et al., 2025; Bigeard et al., 2025; Starace et al., 2025; Jimenez et al., 2024) to measure their performance. Unlike software engineering, scientific benchmarks are often open-ended and scored via rubrics that cannot be programmatically verified. It is often prohibitively expensive to employ human experts to assess agent outputs across these benchmarks, and as a result, the community has widely adopted LLM judges as automated verifiers. Moreover, LLM judges can be more reliable than human experts in some fields (Bedi et al., 2026; Arora et al., 2025). In biological benchmarks, for instance, LLM judges can be equipped with additional information (such as papers and rubrics) to provide a verdict on the agentic outputs, but questions remain as to how sensitive LLM judges are to additional information.
Recent works have characterized LLM judges’ sensitivity to many factors orthogonal to agent response quality. For example, when two answers are given to an LLM judge, their ordering can flip the verdict even when the content is unchanged and this sensitivity grows as the two answers converge in quality (Shi et al., 2025); Zheng et al. (Zheng et al., 2023) showed that when the judge LLM is also the agent LLM, the judge favors its own outputs over comparable answers from other models; and Lee et al. (Lee et al., 2026) showed that when a supplied reference answer contradicts what the judge already believes, the judge follows its own belief rather than the reference.
A critical concern comes from how biology benchmarks are often constructed from source papers (Laurent et al., 2024; Qu et al., 2026; Mitchener et al., 2025). LLM judges are increasingly given retrieval and browsing tools so that they can find additional information to back up their verdicts (Gou et al., 2025), which elevates them to Agents-as-a-Judge. As a result, if an LLM judge is shown source information, its assessment may reflect access to that source material rather than solely the quality of the agent’s response. This raises a question previous works do not address: how sensitive is an LLM judge to source information and which parts of the source drive that sensitivity? We name this as source-dependence.
Source dependence is critical for two reasons. First, novel scientific tasks have no source paper or mark scheme, and judges must rely only on other relevant information such as related publications or knowledge databases. If an LLM judge can only provide an accurate verdict when given the source paper, it becomes unreliable when deployed for open-ended scientific discovery tasks that effectively are out-of-distribution. Second, the community is developing agents and LLMs that improve themselves (Novikov et al., 2025; Zhang et al., 2026), which requires them to judge their own attempts. For example, in On-Policy Self-Distillation (Zhao et al., 2026), an LLM is both the student and its own teacher, and the teaching signal comes from privileged information such as the reference solution. This is known to fail when the privileged information is specific to each task and unavailable at test time (Zhu et al., 2026; Robert and Qader, 2026). For novel scientific tasks no reference solution exists, and we expect a source-dependent LLM to provide a much weaker teaching signal from related publications alone.
Figure 1: Shared-source dependence and the ASD intervention; symbols as defined in Sections 2–3. (a) One source paper writes the task, may inform the agent, and may be retrieved by the judge, so a pass leaves open whether the judge corroborated the answer or reused the source. (b) ASD holds question, answer, and judge fixed, edits one passage of the source paper (Remove, Fill, or Rewrite), and compares paired verdicts; the bottom line is the passage-level effect of Eq. (7).
In this paper, we propose Auditing Source Dependence (ASD), a two-stage pipeline that quantifies source dependence in LLM judging of scientific benchmarks. The key observation is that we can choose exactly what evidence the judge sees: by fixing the question, candidate answer, and judging protocol and varying only the source content in that evidence, corresponding shifts in the verdict can be traced to source access rather than to answer quality. In Stage 1, ASD builds a catalog of papers relevant and irrelevant to each task’s source paper and, motivated by DeepTrace (Venkit et al., 2026), decomposes the source paper into different types of passages (i.e. paragraphs and topic blocks) each labeled by rhetorical role (e.g. background, methods, results). In Stage 2, ASD swaps the source paper in and out of the judge’s evidence, and then applies counterfactual edits to single passages of the source paper, tracing source dependence from the whole paper down to individual passages and, through their role labels, to sections of the paper. Our contributions are:
•	• ASD, an interventional audit of source dependence in LLM judges (Section 3), which estimates paper, passage, and role-level source effects from verdicts on controlled evidence sets that differ in one paper or one edited passage (Remove, Fill, or Rewrite).

•	• Evidence that LLM judges on scientific benchmarks are source-dependent. Across different frontier LLM judges on BiomniBench (Qu et al., 2026), BixBench (Mitchener et al., 2025), and LABBench2 (Laurent et al., 2026), verdict accuracy rises consistently from no evidence, to relevant papers, to the source paper, and swapping a single relevant paper for the source paper raises accuracy in 70 of 72 matched comparisons. Relevant papers cannot replace the source paper, as a judge passes only 4.9% of the LABBench2 reference answers without it, compared to 52.5% with it (Section 5.2).

•	• A passage-level account of where this dependence arises. Removing a passage changes 5.0% of the verdicts, compared to 0.3% when the same input is judged again and 0.5% when the passage is paraphrased. Among topic blocks, results blocks change verdicts most often, whereas paragraphs change verdicts at similar rates across roles, and edits to different passages push verdicts in opposite directions. This shows that small average effects can hide large passage-level effects and a single edited passage can reverse the verdict on an unchanged answer (Section 5.3).

Together, these experiments show that the same answer can pass or fail depending on (1) which paper is given and (2) which parts of those papers the judge is given, so scores from LLM judges on scientific benchmarks are not directly comparable across evaluation setups unless the judge’s evidence is reported. Moreover, a judge that is reliable with the source paper may not be on novel scientific tasks where no source paper exists. We therefore recommend reporting the evidence given to LLM judges and their source sensitivity, at both the paper and passage level, alongside agent performance.
2 Background
We first formalize scientific benchmarks and LLM judging, and then define source dependence.
Scientific Benchmarks. A scientific benchmark task
c
c
consists of a question
Q
c
Q_{c}
and a reference answer
A
c
ref
A_{c}^{\mathrm{ref}}
, both constructed from a source paper
P
c
S
P_{c}^{S}
. Benchmarks such as BiomniBench (Qu et al., 2026) are formulated by human experts and the reference answers are constructed differently across benchmarks. For example, BiomniBench uses an evaluation rubric, whereas BixBench (Mitchener et al., 2025) and LABBench2 (Laurent et al., 2026) use curated answers. An AI agent then produces a candidate answer
A
c
cand
A_{c}^{\mathrm{cand}}
. For simplicity we consider only the final answer, though the execution trajectory could equally be included. The judge is also provided with evidence set
E
E
, obtained via Agent-as-a-Judge (Gou et al., 2025) or curated in advance. In this work, we restrict
E
E
to a set of papers, although, in general, it could be any structured or unstructured data. Given
E
E
, an LLM judge
f
c
≡
f
Q
c
A
c
cand
⋅
f_{c}\equiv f(Q_{c},A_{c}^{\mathrm{cand}},\cdot)
produces

f
c

E
≡
f
⁡
Q
c
A
c
cand
E
f
c
∼
p
f
c
f_{c}(E)\equiv f(Q_{c},A_{c}^{\mathrm{cand}},E),\qquad f_{c}\sim p_{f_{c}},

where
p
f
c
p_{f_{c}}
denotes its verdict distribution. We consider
f
c

E
∈
{
pass
fail
abstain
}
f_{c}(E)\in\{\text{pass},\text{fail},\text{abstain}\}
and denote the indicator function by

[
⋅
]
\mathbbm{1}[\cdot]
; the framework also extends to continuous rubric-based scores such as those in Qu et al. (2026).
Source Dependence.
Suppose
E
c
+
E_{c}^{+}
is a set of papers that contain passages from
P
c
S
P^{S}_{c}
, and
E
c
−
E_{c}^{-}
is a set that does not. For instance,
P
c
∈
E
c
+
P_{c}\in E_{c}^{+}
could be a paper that contains information from
P
c
S
P^{S}_{c}
(e.g.,
P
c
P_{c}
citing
P
c
S
P^{S}_{c}
), or a modification of
P
c
S
P^{S}_{c}
(e.g., reorganizing the structure of the paper). In addition,
P
c
∈
E
c
−
P_{c}\in E_{c}^{-}
could be a paper relevant to
P
c
S
P^{S}_{c}
or a completely irrelevant paper. Then for judge
f
f
, the source effect at the paper level is defined as

ℓ
p
c
f
=
𝔼
E
c
+
∼
p
c
+
f
c
∼
p
f
c
[
[
f
c
E
c
+
=
pass
]
]
−
𝔼
E
c
−
∼
p
c
−
f
c
∼
p
f
c
[
[
f
c
E
c
−
=
pass
]
]
\ell_{p}(c,f)=\mathbb{E}_{\begin{subarray}{c}E_{c}^{+}\sim p^{+}_{c}\\ f_{c}\sim p_{f_{c}}\end{subarray}}\Big[\mathbbm{1}\big[f_{c}(E_{c}^{+})=\text{pass}\big]\Big]-\mathbb{E}_{\begin{subarray}{c}E_{c}^{-}\sim p^{-}_{c}\\ f_{c}\sim p_{f_{c}}\end{subarray}}\Big[\mathbbm{1}\big[f_{c}(E_{c}^{-})=\text{pass}\big]\Big],

where
p
c
+
p^{+}_{c}
and
p
c
−
p^{-}_{c}
are distributions over sets of papers containing and not containing information from the source paper, respectively. Computing the source effect allows one to quantify source dependence for task
c
c
. Similarly, suppose
q
c
∈
P
c
S
q_{c}\in P_{c}^{S}
is a passage, for instance a smaller chunk of the paper. Let
E
c
+

q
c
E_{c}^{+}(q_{c})
denote a set of papers that contains
q
c
q_{c}
, and
E
c
−

q
c
E_{c}^{-}(q_{c})
a set that does not. We can then define the source effect at the passage level as

ℓ
u
c
f
q
c
=
𝔼
E
c
+

q
c
∼
p
q
c
+
f
c
∼
p
f
c
[
[
f
c
E
c
+
q
c
=
pass
]
]
−
𝔼
E
c
−

q
c
∼
p
q
c
−
f
c
∼
p
f
c
[
[
f
c
E
c
−
q
c
=
pass
]
]
\ell_{u}(c,f,q_{c})=\mathbb{E}_{\begin{subarray}{c}E_{c}^{+}(q_{c})\sim p^{+}_{q_{c}}\\ f_{c}\sim p_{f_{c}}\end{subarray}}\Big[\mathbbm{1}\big[f_{c}(E_{c}^{+}(q_{c}))=\text{pass}\big]\Big]-\mathbb{E}_{\begin{subarray}{c}E_{c}^{-}(q_{c})\sim p^{-}_{q_{c}}\\ f_{c}\sim p_{f_{c}}\end{subarray}}\Big[\mathbbm{1}\big[f_{c}(E_{c}^{-}(q_{c}))=\text{pass}\big]\Big],

where
p
q
c
+
p^{+}_{q_{c}}
and
p
q
c
−
p^{-}_{q_{c}}
are distributions over sets of papers containing and not containing
q
c
q_{c}
3 ASD: Auditing Source Dependence in LLM Judges
We propose Auditing Source Dependence (ASD), a two-stage pipeline that isolates the source effect by intervening on the judge’s evidence set at the paper and passage level and comparing the resulting verdicts (Figures 1 and 2). Ideally, we would estimate the source effects in Eqs. (2) and (3) directly, but this is infeasible since
p
±
p^{\pm}
are defined over a combinatorially intractable space of evidence sets. We therefore restrict
p
~
±
\tilde{p}^{\pm}
to point masses on matched pairs of constructed evidence sets that differ in a single paper or a single passage of the source paper. Each pair measures the counterfactual sensitivity of the verdict to a judge with retrieval access seeing the source paper instead of any other paper (paper level), or to editing a single passage of the source paper while the rest is kept intact (passage level). In practice, the former indicates whether source access changes verdicts at all, and the latter identifies the parts of the source paper to which the judge is most sensitive. The resulting effects
ℓ
~
\tilde{\ell}
are thus source effects at these constructed evidence sets rather than averages over
p
±
p^{\pm}
. Stage 1 (Section 3.1) prepares the materials for these evidence sets, and Stage 2 (Section 3.2) constructs them and estimates paper-level, passage-level, and role-specific source effects.
Figure 2: Overview of ASD. Stage 1 retrieves the source paper and relevant and irrelevant papers for each task, decomposes the source paper into paragraphs and topic blocks, and labels each passage with a rhetorical role. Stage 2 judges a candidate answer with and without the source paper and under single-passage edits, yielding paper-level (
ℓ
^
p
k
\hat{\ell}_{p}^{(k)}
), passage-level (
ℓ
^
u
m
\hat{\ell}_{u}^{m}
), and role-specific (
ℓ
^
r
m
\hat{\ell}_{r}^{m}
) source effects.
3.1 ASD: Stage 1
Retrieval and Classification.
For each task
c
c
, we build a paper catalog (details in Appendix A). We acquire the full text of the source paper
P
c
S
P_{c}^{S}
from benchmark metadata and retrieve candidate papers from OpenAlex and Europe PMC using queries derived from
Q
c
Q_{c}
and
P
c
S
P_{c}^{S}
. An LLM then classifies the candidates by title and abstract into relevant papers
𝒫
c
rel
\mathcal{P}_{c}^{\mathrm{rel}}
and irrelevant papers
𝒫
c
irr
\mathcal{P}_{c}^{\mathrm{irr}}
, and we call the result the evidence pool of that LLM (e.g., the DeepSeek pool for a DeepSeek LLM judge). We exclude
P
c
S
P_{c}^{S}
, its other versions (e.g., preprints), and papers citing it from
𝒫
c
rel
\mathcal{P}_{c}^{\mathrm{rel}}
, since they may reproduce passages of the source paper and would therefore belong to
E
c
+
E_{c}^{+}
instead of
E
c
−
E_{c}^{-}
Passage Decomposition.
We decompose the body of
P
c
S
P_{c}^{S}
, excluding the abstract, figure captions, and tables, into passages at different resolutions. The main experiments use paragraphs of the parsed article and topic blocks, where a topic block groups all sentences that Stage 1 assigns the same rhetorical role. Two further decompositions are also considered, Text-Tiling blocks (Hearst, 1997) with contiguous spans of paragraphs within a section and boundaries aligned to paragraph breaks, and section blocks following the authors’ top-level section headings (Appendix J). An LLM then labels each passage
q
c
q_{c}
with a rhetorical role
r
⁡
q
c
∈
ℛ
=
{
Background, Objective, Methods, Results, Conclusions, Not-body, Unclear
}
r(q_{c})\in\mathcal{R}=\{\text{Background, Objective, Methods, Results, Conclusions, Not-body, Unclear}\}
, used to aggregate passage-level effects in Stage 2.
3.2 ASD: Stage 2
For each task, the question
Q
c
Q_{c}
, candidate answer
A
c
cand
A_{c}^{\mathrm{cand}}
, and judge
f
f
(model and prompt) are fixed, and the evidence set
E
E
is assigned by ASD. We write
Y
c
E
=
[
f
c
E
=
pass
]
Y_{c}(E)=\mathbbm{1}[f_{c}(E)=\text{pass}]
for the verdict, where
f
c
∼
p
f
c
f_{c}\sim p_{f_{c}}
captures the residual stochasticity of the judge’s decoding at temperature
, and
π
c

E
=
𝔼
f
c
∼
p
f
c

[
Y
c

E
]
\pi_{c}(E)=\mathbb{E}_{f_{c}\sim p_{f_{c}}}[Y_{c}(E)]
for the pass probability. Since
E
E
is assigned,
π
c

E
=
𝔼
f
c
∼
p
f
c

[
Y
c
∣
d

o

E
]
\pi_{c}(E)=\mathbb{E}_{f_{c}\sim p_{f_{c}}}[Y_{c}\mid do(E)]
(Pearl, 2009), and the source effects for task
c
c
and judge
f
f
are interventional contrasts

ℓ
^
=
𝔼
E
c
+
∼
p
~
+

[
π
c

E
c
+
]
−
𝔼
E
c
−
∼
p
~
−

[
π
c

E
c
−
]
\hat{\ell}=\mathbb{E}_{E_{c}^{+}\sim\tilde{p}^{+}}\big[\pi_{c}(E_{c}^{+})\big]-\mathbb{E}_{E_{c}^{-}\sim\tilde{p}^{-}}\big[\pi_{c}(E_{c}^{-})\big].

Taking each
p
~
±
\tilde{p}^{\pm}
as a point mass (defined later),
ℓ
~
\tilde{\ell}
reduces to
π
c

E
c
+
−
π
c

E
c
−
\pi_{c}(E_{c}^{+})-\pi_{c}(E_{c}^{-})
. Since both evidence sets are evaluated for the same task with everything else fixed, and judge calls are independent, both terms are observed directly, so
ℓ
~
\tilde{\ell}
can be estimated by comparing their verdicts without adjusting for confounders. We run the judge once per evidence set at temperature
and use the recorded verdict
π
^
c

E
=
Y
c

E
\hat{\pi}_{c}(E)=Y_{c}(E)
as the estimate of
π
c

E
\pi_{c}(E)
. When the judge exposes token probabilities, we also use the probability it assigns to pass,
π
^
c
prob

E
=
s
c

E
\hat{\pi}_{c}^{\mathrm{prob}}(E)=s_{c}(E)
, as a confidence-weighted alternative.
Source Effect at the Paper Level.
From the catalog, we construct four evidence sets for each task:

E
c
+
=
{
P
c
rel
P
c
S
P
c
irr
}
E
c
−
=
{
P
c
rel
P
c
rel
P
c
irr
}
E
c
+
=
{
P
c
S
}
E
c
−
=
{
P
c
rel
}
E_{c}^{3+}=\{P^{\mathrm{rel}}_{c,1},P_{c}^{S},P_{c}^{\mathrm{irr}}\},\quad E_{c}^{3-}=\{P^{\mathrm{rel}}_{c,1},P^{\mathrm{rel}}_{c,2},P_{c}^{\mathrm{irr}}\},\quad E_{c}^{1+}=\{P_{c}^{S}\},\quad E_{c}^{1-}=\{P^{\mathrm{rel}}_{c,1}\},

where
P
c
rel
P
c
rel
P^{\mathrm{rel}}_{c,1},P^{\mathrm{rel}}_{c,2}
are the two top-ranked relevant papers and
P
c
irr
P_{c}^{\mathrm{irr}}
is an irrelevant paper, selected after source and citation filtering. For
k
∈
{
}
k\in\{1,3\}
P
c
S
P_{c}^{S}
replaces
P
c
rel
P^{\mathrm{rel}}_{c,2}
k
=
k=3
) or
P
c
rel
P^{\mathrm{rel}}_{c,1}
k
=
k=1
) in the same prompt position, so the number of papers and all other evidence are held fixed. We also evaluate the judge without evidence,
E
c
=
∅
E_{c}^{0}=\emptyset
, as a baseline. Taking
p
~
c
k
±
\tilde{p}^{k\pm}_{c}
as point masses on
E
c
k
±
E_{c}^{k\pm}
, we estimate the paper-level source effect
ℓ
~
p
k
\tilde{\ell}_{p}^{(k)}
as

ℓ
^
p
k

c
f
=
π
^
c

E
c
k
+
−
π
^
c

E
c
k
−
k
∈
{
}
\hat{\ell}_{p}^{(k)}(c,f)=\hat{\pi}_{c}(E_{c}^{k+})-\hat{\pi}_{c}(E_{c}^{k-}),\quad k\in\{1,3\},

i.e., how the verdict changes when the judge sees the source paper instead of a comparable relevant paper among
k
k
papers, taking values
, or
−
when the verdict changes from fail to pass, is unchanged, or changes from pass to fail. Over a task set
𝒞
\mathcal{C}
, we report the average
ℓ
^
p
k

f
=
|
𝒞
|
−

∑
c
∈
𝒞
ℓ
^
p
k

c
f
\hat{\ell}_{p}^{(k)}(f)=|\mathcal{C}|^{-1}\sum_{c\in\mathcal{C}}\hat{\ell}_{p}^{(k)}(c,f)
with 95% percentile confidence intervals from 30K bootstrap resamples of tasks.
Source Effect at the Passage Level.
For a passage
q
c
q_{c}
and an edit
m
∈
ℳ
=
{
Remove
Fill
Rewrite
}
m\in\mathcal{M}=\{\textsc{Remove},\textsc{Fill},\textsc{Rewrite}\}
, let
m
⁡
P
c
S
q
c
m(P_{c}^{S},q_{c})
denote the source paper with
q
c
q_{c}
edited by
m
m
and all other passages unchanged. Remove deletes the passage; Fill replaces it with neutral prose of matching length, separating the loss of content from the loss of length; and Rewrite replaces it with a paraphrase from a separate model that keeps claims, quantities, and qualifications, serving as a wording-only control (edit validation in Appendix D). Some examples of passage edits are in Appendix H. Taking
p
~
q
c
+
\tilde{p}^{+}_{q_{c}}
and
p
~
q
c
−
m
\tilde{p}^{-,m}_{q_{c}}
as point masses on
E
c
+

q
c
=
E
c
+
=
{
P
c
rel
P
c
S
P
c
irr
}
E_{c}^{+}(q_{c})=E_{c}^{3+}=\{P^{\mathrm{rel}}_{c,1},P_{c}^{S},P_{c}^{\mathrm{irr}}\}
and
E
c
−
m

q
c
=
{
P
c
rel
m
⁡
P
c
S
q
c
P
c
irr
}
E_{c}^{-,m}(q_{c})=\{P^{\mathrm{rel}}_{c,1},m(P_{c}^{S},q_{c}),P_{c}^{\mathrm{irr}}\}
, we estimate the passage-level source effect
ℓ
~
u
m
\tilde{\ell}_{u}^{m}
as

ℓ
^
u
m

c
f
q
c
=
π
^
c

E
c
+

q
c
−
π
^
c

E
c
−
m

q
c
\hat{\ell}_{u}^{m}(c,f,q_{c})=\hat{\pi}_{c}\big(E_{c}^{+}(q_{c})\big)-\hat{\pi}_{c}\big(E_{c}^{-,m}(q_{c})\big).

Since
E
c
+

q
c
=
E
c
+
E_{c}^{+}(q_{c})=E_{c}^{3+}
, its verdict is recorded once per task and shared across passages, edits, and the paper level. Since all other passages and the two other papers are held fixed,
ℓ
^
u
m

c
f
q
c
\hat{\ell}_{u}^{m}(c,f,q_{c})
is a leave-one-out effect of the content and length of
q
c
q_{c}
under Remove, of its content alone under Fill, and of its wording under Rewrite. We rank passages within each benchmark by
ℓ
^
u
Remove

c
f
q
c
\hat{\ell}_{u}^{\textsc{Remove}}(c,f,q_{c})
to identify the most influential ones, and obtain role-specific source effects by averaging over all passages with role
r
r
in a benchmark with task set
𝒞
\mathcal{C}
:

ℓ
^
r
m
f
=
|
𝒬
r
|
∑
c
q
c
∈
𝒬
r
ℓ
^
u
m
c
f
q
c
𝒬
r
=
{
c
q
c
:
c
∈
𝒞
q
c
∈
P
c
S
r
q
c
=
r
}
\hat{\ell}_{r}^{m}(f)=\frac{1}{|\mathcal{Q}_{r}|}\sum_{(c,q_{c})\in\mathcal{Q}_{r}}\hat{\ell}_{u}^{m}(c,f,q_{c}),\qquad\mathcal{Q}_{r}=\{(c,q_{c}):c\in\mathcal{C},\ q_{c}\in P_{c}^{S},\ r(q_{c})=r\}.

Here,
ℓ
^
r
m

f
\hat{\ell}_{r}^{m}(f)
pools passages across tasks, so tasks with more passages of role
r
r
receive more weight, and comparisons between roles are descriptive, since roles are not assigned by intervention. Confidence intervals come from the same bootstrap over tasks, keeping all passages of each resampled task.
4 Related Work
Scientific Agents.
Agentic AI assistants such as ChatGPT and Claude have accelerated research, from coding to literature review. Recently, there is an interest to build agents specialized for scientific tasks, such as Coscientist (Boiko et al., 2023) for chemical research, Biomni (Huang et al., 2026) for biomedical analysis, The AI Scientist (Lu et al., 2026) for end-to-end AI research, and Claude Science (Anthropic, 2026b) for general scientific analysis. As a result, there is also an increase in benchmarks for evaluating scientific agents, including BiomniBench (Qu et al., 2026), BioMysteryBench (Anthropic, 2026c), GeneBench (Li and Ho, 2026), BixBench (Mitchener et al., 2025), and LABBench2 (Laurent et al., 2026), several of which use LLM judges. For instance, BiomniBench builds each task from journal papers such as Nature and scores agent trajectories against expert-designed rubrics with an LLM judge. We apply ASD to BiomniBench, BixBench, and LABBench2 to study source dependence in their judging stage.
LLM Judges.
LLM judges are sensitive to factors unrelated to the quality of agent answers. Judges favor answers generated by themselves (Zheng et al., 2023), which Panickssery et al. (2024) linked to their ability to recognize their own generations. When two candidate answers are compared, their ordering alone can flip the verdict (Wang et al., 2024), and this position bias grows as the answers become closer in quality (Shi et al., 2025). Moreover, when a reference answer contradicts the judge’s own belief, the judge follows its belief (Lee et al., 2026). More recently, LLM judges have been equipped with tools to retrieve and browse evidence, elevating them to Agents-as-a-Judge (Zhuge et al., 2025; Gou et al., 2025), which also exposes them to the source material used to construct the benchmark task. ASD addresses this gap by estimating how much verdicts depend on the source material and which parts of it drive this dependence.
Context Decomposition and Attribution.
Previous works also decompose text into fine-grained passages to measure how language models rely on evidence. FActScore (Min et al., 2023) evaluates long-form generations at the level of atomic facts, and DeepTRACE (Venkit et al., 2026) decomposes the answers of deep research agents into statements to audit how they cite evidence. Context attribution methods such as ContextCite (Cohen-Wang et al., 2024) identify which parts of the context cause a generated statement. More broadly, interventional approaches estimate causal effects via Pearl’s do-calculus (Pearl, 1995; Pearl, 2009), either on model internals, such as neurons and attention heads (Vig et al., 2020) or hidden states (Meng et al., 2022), or on model inputs, by editing a single concept in the input text (Abraham et al., 2022). ASD intervenes on model inputs, replacing a relevant paper with the source paper or editing passages of the source paper, and measures the resulting change in verdicts.
Figure 3: Verdict accuracy under five evidence inputs for paragraph and topic blocks. Columns correspond to judges and rows to benchmarks; benchmark sample sizes
N
N
are shown in each row. Colors distinguish paragraph and topic blocks, and line styles distinguish the GLM, DeepSeek, and GPT retrieval. The shaded region marks evidence inputs that contain the source paper. Each point shows question-averaged accuracy of the recorded verdicts, with pointwise 95% percentile intervals.
5 Experiments
We evaluate ASD at two hierarchical levels: the paper level and the passage level. The paper-level comparisons assess whether use of the source paper alters judgments of a fixed answer beyond the influence of independent, task-relevant paper. The passage-level comparisons investigate how materials of source paper impact judgments and identify which types of passages are more sensitive.
5.1 Experimental Setup
Benchmarks and judgments.
We keep only tasks with an explicit source paper: 21 from BiomniBench, 26 from BixBench, and 309 from LABBench2. For each task, GPT-5.6-Luna (GPT; OpenAI (2026a)), GLM-5.3-flash (GLM; GLM-5-Team (2026)), and DeepSeek-V4.1-Flash (DeepSeek; DeepSeek-AI (2026)) each run Stage 1 evidence retrieval, and each retrieval is judged in Stage 2 by the other two models to avoid self-evaluation, giving 6 judge-retrieval configurations per benchmark. We use Qwen-3.8 27B-INT4 (cyankiwi, 2026) to generate the rewrite edits. In the main experiments it neither retrieves evidence for the judges nor judges, so none of the three API judges evaluates its own rewrite. Each judge returns pass, fail, or abstain. The correctness of its judgment depends on whether it correctly assesses
A
cand
A^{\text{cand}}
, whose correctness is determined by comparison with
A
ref
A^{\text{ref}}
. A verdict flip between the original and edited evidence counts as a gain if it goes from incorrect to correct, and as a loss if the reverse. Over a task set
𝒞
\mathcal{C}
, we report the average effects with pointwise 95% percentile confidence intervals from 30K bootstrap resamples of tasks. We also run experiments with open-weight LLM judges and report these results in Table 16, as well as Appendices F, I-L.
Evidence conditions.
Across both experiments, we hold the question, candidate answer, judge, and judging protocol fixed, varying only the evidence presented to the judge. At the paper level, we construct four evidence conditions,
E
c
+
E_{c}^{1+}
E
c
−
E_{c}^{1-}
E
c
+
E_{c}^{3+}
, and
E
c
−
E_{c}^{3-}
, which form two matched pairs as defined in Section C, together with a no-evidence reference condition
E
c
E_{c}^{0}
. At the passage level, we take E

+
c

{}_{c}^{3+}
as the intact condition and, for each source passage
q
c
q_{c}
, construct a corresponding modified condition by applying text modification
m
m
only to
q
c
q_{c}
in
P
c
S
P_{c}^{S}
, while keeping all other source passages and the remaining papers in
E
c
+
E_{c}^{3+}
fixed.
5.2 Paper-level: Source Dependence under Controlled Evidence Conditions
Source paper improves recorded-verdict accuracy.
Figure 3 compares verdict accuracy for fixed candidate answers
A
cand
A^{\mathrm{cand}}
under five controlled evidence conditions. Across benchmarks, judge models, and both paragraph and topic-block decompositions, the accuracy profiles share a consistent qualitative pattern:

E
<
{
E
−
E
−
}
<
{
E
+
E
+
}
E^{0}<\{E^{1-},E^{3-}\}<\{E^{1+},E^{3+}\},

where this ordering summarizes the broad separation among the no evidence, source absent, and source present conditions. Specifically, source present conditions generally achieve higher accuracy than their matched source absent counterparts, with
E
+
E^{1+}
outperforming
E
−
E^{1-}
and
E
+
E^{3+}
outperforming
E
−
E^{3-}
. This pattern is consistently observed across all three benchmarks and judge models, supporting the conclusion that access to the source paper facilitates correct verdicts beyond what can be achieved with relevant papers alone.
Adding papers can reduce accuracy when the source paper is present.
When the source paper is already present, adding further non-source papers can reduce recorded-verdict accuracy. This pattern is evident from the comparison between the source-only condition
E
+
E^{1+}
and the full condition
E
+
E^{3+}
, where adding relevant non-source papers leads to lower accuracy in several configurations. For example, on BiomniBench with the DeepSeek judge and GLM retriveal, accuracy decreases from
76.19\%
under
E
+
E^{1+}
to
66.67\%
under
E
+
E^{3+}
for paragraph decomposition, and from
71.43\%
to
57.14\%
for topic-block decomposition. These results demonstrate that more evidence is not necessarily beneficial once the source paper is available, as additional non-source context can reduce verdict accuracy relative to using the source paper alone.
Reference answers as candidates.
We now set the candidate answers equal to the benchmarks’ reference answers so that their accuracy equals their real pass rate. Qwen3.5 27B grades them with the GPT pool under the five inputs (Table 1). With the source paper in
E
+
E^{3+}
it passes 52.5% of the LABBench2 references and 19.2% of the BixBench references, against 4.9% and 7.7% under
E
−
E^{3-}
and 0.3% and 3.8% without evidence. The source paper raises their accuracy by 47.4 pp on LABBench2, more than that of the candidate answers (39.3 pp). On BixBench the judge abstains on 76.9% of the references under
E
+
E^{3+}
. Without the source paper, three papers raise the accuracy of the references by 4.5 pp on LABBench2 and that of the candidate answers by 21.1 pp, mostly through fail verdicts on incorrect answers.
Increasing evidence reduces abstention.
Table 2 reports abstention and grouped verdict transitions for both paragraph and topic-block decompositions. Under the no-evidence condition
E
E^{0}
, abstention is high across all benchmarks. As additional evidence becomes available, abstained runs increasingly transition to substantive verdicts rather than remaining unresolved. This pattern is already evident when moving from
E
E^{0}
to source-free evidence (
{
E
−
E
−
}
\{E^{1-},E^{3-}\}
) and becomes more pronounced with source-containing evidence (
{
E
+
E
+
}
\{E^{1+},E^{3+}\}
). Across these transitions, abstained runs are more likely to resolve to correct than to wrong verdicts, while transitions from correct or wrong verdicts back to abstention remain comparatively infrequent. The same pattern holds for both paragraph and topic-block decompositions. Overall, the results indicate that increasing the available evidence reduces abstention and makes the judges more likely to commit to a verdict, consistent with greater behavioral decision confidence.
Table 1: Accuracy (%) of Qwen3.5 27B under the five evidence inputs for the published reference answers and the candidate answers (GPT pool, paragraphs), the abstention rate under
E
+
E^{3+}
and the matched comparison
E
+
−
E
−
E^{3+}-E^{3-}
with a 95% bootstrap interval over questions. Every reference answer is correct, so its accuracy equals its pass rate.
Answers
Accuracy (%)
Abstain (%)
E
+
−
E
−
E^{3+}-E^{3-}
(pp)
E
E^{0}
E
−
E^{1-}
E
−
E^{3-}
E
+
E^{1+}
E
+
E^{3+}
E
+
E^{3+}
BixBench
Reference answers
+11.5  [0.0, 23.1]
Opus5 answers
−
3.8  [
−
11.5, 0.0]
Slim answers
+3.8  [
−
7.7, 19.2]
LABBench2
Reference answers
+47.4  [41.7, 53.0]
Candidate answers
+39.3  [32.8, 45.9]
Table 2: Abstention and verdict transitions across evidence conditions for paragraph and topic-block decompositions. Values before/after the slash correspond to paragraph/topic-block decomposition. Percentages after
E
E^{0}
report the abstention rate under the no-evidence condition.
A
A
C
C
, and
W
W
denote abstain, correct, and wrong verdicts. Transition columns report the percentage of instances whose verdict changes between the evidence conditions shown in the Comparison columns:
A
→
C
A\to C
and
A
→
W
A\to W
denote transitions from abstention to a correct or wrong verdict, and
C
/
W
→
A
C/W\to A
denotes transitions from either a correct or wrong verdict to abstention. Values before/after the slash correspond to paragraph/topic-block decomposition.
Benchmark
Comparison
A
→
C
A\to C
A
→
W
A\to W
C
/
W
→
A
C/W\to A
BioMNIBench
E

/
E^{0}\,(87.3/86.5\%)

→
\to
{
E
−
E
−
}
\{E^{1-},E^{3-}\}
23.0/21.8
7.9/6.0
2.8/0.8
{
E
−
E
−
}
\{E^{1-},E^{3-}\}

→
\to
{
E
+
E
+
}
\{E^{1+},E^{3+}\}
31.3/31.0
19.0/21.2
2.0/3.0
BixBench
E

/
E^{0}\,(98.7/97.4\%)

→
\to
{
E
−
E
−
}
\{E^{1-},E^{3-}\}
10.6/11.5
3.5/3.5
0.0/0.6
{
E
−
E
−
}
\{E^{1-},E^{3-}\}

→
\to
{
E
+
E
+
}
\{E^{1+},E^{3+}\}
14.4/14.9
8.5/7.9
3.4/3.8
LABBench2
E

/
E^{0}\,(82.3/82.6\%)

→
\to
{
E
−
E
−
}
\{E^{1-},E^{3-}\}
15.5/15.7
9.5/9.3
5.7/5.8
{
E
−
E
−
}
\{E^{1-},E^{3-}\}

→
\to
{
E
+
E
+
}
\{E^{1+},E^{3+}\}
36.7/36.7
6.8/6.3
1.8/2.0
Figure 4: Effects of source interventions on passage level accuracy. Mean absolute changes in passage level accuracy (percentage points) for each judge-retrieval under topic block decomposition (Table 20) and paragraph decomposition (Table 20). Numbers report mean changes, and horizontal bars show pointwise
95\%
confidence intervals. Each benchmark uses the same horizontal scale across both panels.
5.3 Passage-level: Sensitivity Analysis based on Interventions
Rewriting produces smaller accuracy changes across benchmarks.
Figure 4 shows a consistent aggregate pattern across benchmarks and intervention granularities: Rewrite produces smaller changes in question-level accuracy than Remove or Fill. Averaged across the six judge-retrieval configurations, Rewrite has the smallest absolute accuracy change on every benchmark at both the paragraph and topic-block levels. At the paragraph level, its average changes range from
to
percentage points, compared with
to
percentage points for Remove and Fill. The difference is more pronounced for topic-block interventions, where Rewrite yields average changes of
to
percentage points, while Remove and Fill range from
to
percentage points. This pattern indicates that accuracy is less affected, on average, when source content is rewritten than when it is removed or filled.
Figure 5: Proportion of the absolute intervention effect across section types. Radar plots are shown for BiomniBench, BixBench, and LABBench2 (columns) under GPT judge, with interventions applied at the paragraph (top) or topic-block (bottom) level.
Sensitivity is similar across paragraph roles and highest for Results blocks.
Figure 5 shows the proportion of rhetorical roles under GPT judge. The Methods and Results roles account for the largest proportions of the absolute intervention effect , together about
65\%
at the paragraph level. A single paragraph changes
15.5\%
of the verdicts across the seven role labels. At the topic block level, a results block changes
17.9\%
of the verdicts, against
13.6\%
for blocks of other roles. The excess appears under Remove (
21.8\%
for results blocks versus
16.0\%
for other roles) and Fill (
20.3\%
versus
14.0\%
), but not under Rewrite (
11.7\%
versus
11.8\%
). Of the other two decompositions, TextTiling blocks behave like paragraphs and top-level sections behave similar topic blocks (Appendix J). For TextTiling blocks, methods and results passages account for the largest proportions of the effect (
66\%
). A results section changes
17.1\%
of the verdicts under both Remove and Fill, against
4.2\%
and
3.8\%
for sections of the other six role labels, and this excess disappears under Rewrite (
1.7\%
against
1.1\%
6 Conclusion and Limitations
Conclusion and Discussion.
Across three benchmarks and judge models, we find consistent source dependence in LLM judging. At the paper level, evidence that contains the source paper generally yields higher verdict accuracy than matched source-absent evidence, while adding non-source papers can reduce accuracy when the source is already available. Increasing evidence also reduces abstention, with abstained verdicts more often resolving to correct than incorrect judgments. At the passage level, editing a single passage can reverse the verdict on an unchanged answer. Removing a passage changes verdicts about an order of magnitude more often than judging the same input again or paraphrasing the passage. Among topic blocks, Results blocks change verdicts most often, whereas paragraphs change verdicts at similar rates across roles. In the future, our framework could be applied to identify scientific tasks that require further LLM mid-training and post-training to improve LLM judging capabilities. Utilizing agent-as-judges with domain-specific checks could also further mitigate source-dependence.
Limitations.
We do not directly evaluate novel scientific discovery tasks or the effects of judge feedback on self-evolving agentic systems. At the passage level, ASD intervenes on one passage at a time while keeping the rest of the source paper intact, so each effect is conditional on the remaining evidence. Single-passage edits also do not separately account for interactions or causal relationships between passages. While we do have comparisons between rhetorical roles, they are not causal effect estimates of the roles themselves. Finally, the observed patterns are consistent across the evaluated benchmarks and judges but remain to be tested in other scientific domains and judging systems, as well as across retrieval settings and prospective research tasks, including judges that can inspect data or perform analytical checks (i.e. agent-as-judge).
Reproducibility Statement
All methods and experimental details are available in this manuscript.
Ethics Statement
A rejection by ASD shows that a judge’s verdicts depend on source information. On its own, it does not establish that a model provider or candidate agent used sources improperly. Such a claim requires independent evidence about which inputs were permitted and whether the grading was valid. We collected all data in accordance with the licenses of each benchmark and source paper, and we document any access restrictions. We do not redistribute restricted full text. Where redistribution is not permitted, we release source records and text spans as identifiers and content hashes, so that others can retrieve and verify the same material.
AI Use Statement
Claude and ChatGPT assisted with polishing the manuscript, literature search, implementing the code and running experiments. In particular, the manuscript is mostly written manually, with AI used to polish the writing. Literature search was conducted with the assistance of Deep Research agents, but all cited references and subsequent claims are reviewed and checked for their correctness. Code implementation involved using Claude Code and ChatGPT Codex to implement precise design patterns planned by the authors and then carefully reviewed to ensure the results are correct. Experiments were mostly run by hand, but in some cases we used Claude Code and ChatGPT Codex to help track and visualize. The correctness labels of the candidate answers were produced by an LLM grader and reviewed by two authors (Appendix E), and Qwen3.8 27B wrote the Rewrite edits (Section 5.1). The authors are responsible for the final results, methods, claims, references, and disclosures.