# 原文存档｜Skill-V: Verifiable Self-Evolving Skill Library for Interactive Agents

> 来源：arXiv:2610.11781v1（cs.AI）　｜　日期：2026-10-08
> 原文链接：https://arxiv.org/abs/2610.11781
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Interactive agents can turn experience into reusable skills, yet existing self-evolving skill libraries primarily improve by accumulating new knowledge. Failures may lead to new skills, while previously stored skills are less often revisited as new evidence arrives. However, growth alone does not ensure reliability, as a retrieved skill may be inapplicable under the current task conditions, and an existing skill may encode a mis-specified operational boundary. Reliable skill evolution therefore requires not only adding knowledge, but also testing and revising what is already stored. We introduce Skill-V, a verifiable self-evolving skill library. To make stored knowledge testable, we propose representing skills as versioned, falsifiable contracts that link semantic intent to observable behavioral criteria. We use environment outcomes to drive continuous library evolution. Specifically, task failures motivate skill addition, while disagreements between contract evaluations and task outcomes guide revisions to existing skill boundaries. To validate these revisions, we require them to preserve protected semantic constraints and satisfy non-regression criteria for rubric–outcome metrics on historical replay evidence. Finally, we employ an applicability-aware filter to exclude candidates judged confidently inapplicable to the current task. Across ALFWorld and WebShop, Skill-V achieves success rates of 95.3% and 85.9%, respectively, while maintaining a more compact skill library than growth-oriented baselines. Applicability-aware filtering reduces incorrect skill invocations, and outcome-grounded revisions correct mis-specified skill boundaries without degrading performance on previously observed evidence. These results show that reliable skill evolution requires more than accumulating experience: the library must learn which knowledge to retain, when to revise it, and when it should be applied.

1 Introduction
Interactive agents (OpenAI, 2023; Team, 2023; Anthropic, ; DeepSeek-AI, 2025; Team, 2025) are increasingly capable of autonomous learning, a critical step toward recursive self-improvement (Liu et al., 2026b; Yin et al., 2025). However, retaining that experience in a form that can be reused, inspected, and corrected remains challenging (Yao et al., 2023; Shinn et al., 2023; Zhao et al., 2024). Reinforcement learning absorbs feedback into model parameters, making individual strategies difficult to isolate or revise. External skill libraries offer a more explicit alternative. They store reusable procedural knowledge outside the policy, allowing agents to retrieve it to guide future decisions (Wang et al., 2024a; Xia et al., 2026). Recent methods (Xia et al., 2026; Shi et al., 2026; Vishe et al., 2026; Ouyang et al., 2026; Wang et al., 2026) further allow such libraries to evolve during training by distilling interaction trajectories into new skills. This turns experience into an expanding external memory, but expansion alone does not make that memory reliable.
As a skill library grows, the main challenge is no longer only whether it contains enough useful strategies, but whether the strategies already stored remain valid (Ouyang et al., 2026; Pu et al., 2026). Existing self-evolving skill libraries (Xia et al., 2026; Shi et al., 2026) primarily improve by accumulating new content. While failures lead to new skills, previously stored skills are rarely revisited (Figure 1(a)). A retrieved skill may be semantically relevant yet inapplicable under the current task conditions (Chen et al., 2026; Zheng et al., 2026; Shi et al., 2026). A stored skill may also encode an incorrect operational boundary that is either too broad and admits ineffective behavior, or too narrow and excludes a valid strategy. These failures stem not merely from missing knowledge, but from incorrect decisions about when existing knowledge should be trusted. Such unreliability severely limits long-term autonomous self-improvement.

Figure 1: Comparison of self-evolving skill library paradigms. (a) Existing methods rely on growth-oriented evolution. Failures prompt the addition of new skills, but previously stored skills are rarely questioned, which often leads to boundary conflicts. (b) Skill-V treats skills as versioned, falsifiable contracts. It adds missing skills from failures (Path 1) and revises existing operational boundaries when rubric judgments disagree with task outcomes (Path 2). Through validated revisions, the library expands its coverage while actively maintaining the reliability of stored knowledge.
Reliable skill evolution therefore requires more than adding new knowledge (Liu et al., 2026c; Gou et al., 2024). An evolving library must also test whether its existing knowledge remains consistent with new experience and revise it when evidence exposes an incorrect boundary. This motivates our central question:
How can an agent expand its skill library while continuously testing and correcting the knowledge already stored?
To answer this, we propose treating each skill as a versioned, falsifiable contract. In addition to semantic intent and a reusable procedure, a skill must specify its conditions of applicability and the observable behavior expected when it is followed. Interaction outcomes can then serve not only as feedback for learning how to act, but also as empirical evidence for testing what the library currently claims. For instance, a rubric that accepts a failed trajectory is likely too permissive, whereas one that rejects a successful trajectory may be too restrictive.
Based on this idea, we introduce Skill-V, a verifiable self-evolving skill library for interactive agents (Figure 1(b)). Skill-V augments each skill with a contract that links its semantic intent to observable behavioral criteria. During training, each interaction provides two complementary signals for evolution. First, task failures expose missing strategies and drive the addition of new skills. Second, rubric–outcome disagreements identify existing contracts whose boundaries require revision. Candidate revisions are committed only when they preserve the skill’s semantic identity and do not regress on previously observed evidence. Skill-V thereby expands its coverage while conservatively improving the reliability of its stored knowledge.
Skill-V also separates semantic relevance from task applicability when using the evolved library. It first retrieves semantically related candidates and then filters skills that are confidently inapplicable to the current task. The selected skills guide the policy throughout the interaction, and the resulting trajectory and outcome provide new evidence for subsequent library evolution. This closes the loop between using stored knowledge and testing whether that knowledge should be retained, expanded, or revised. The library evolves not only by expanding its coverage, but also by making its existing knowledge more selective, correctable, and reliable.
We evaluate Skill-V across embodied household tasks in ALFWorld (Shridhar et al., 2020) and online shopping in WebShop (Yao et al., 2022). We compare against static and growth-only skill libraries to assess overall task performance. We also analyze the effectiveness of applicability filtering and the ability of counterexample-driven revisions to correct existing skill boundaries. Empirical results confirm that verifiable evolution yields state-of-the-art capabilities. On WebShop, Skill-V achieves a 92.5 task score and an 85.9% success rate, outperforming existing memory-augmented agents. On ALFWorld, it achieves a 95.3% success rate and solves several subtasks perfectly while requiring only a fraction of the library size demanded by accumulation-centric methods. Beyond overall success metrics, our analyses demonstrate that Skill-V effectively corrects boundary errors and mitigates the catastrophic forgetting that typically degrades lifelong learning agents.
Our main contributions are:
•	• We formulate self-evolving skill learning as the joint problem of expanding knowledge coverage and maintaining the reliability of existing skills.

•	• We introduce Skill-V, which combines versioned skill contracts, outcome-grounded skill addition and revision, evidence-preserving validation, and applicability-aware skill use.

•	• We evaluate Skill-V on ALFWorld and WebShop, demonstrating that proactive skill maintenance achieves comparable performance, including success rates of 95.3% on ALFWorld and 85.9% on WebShop. Crucially, we show that Skill-V effectively corrects boundary errors and mitigates catastrophic forgetting while avoiding the severe library bloat that plagues accumulation-only baselines.

2 Related Work
Memory and skill reuse.
LLM-based agents can learn from experience by retaining trajectories, reflections, or distilled knowledge (Yao et al., 2023; Zhu et al., 2023; Packer et al., 2023). Reflexion (Shinn et al., 2023) and ExpeL (Zhao et al., 2024) convert interaction feedback into reusable textual memory, while Voyager(Wang et al., 2024a) organizes experience as executable skills (Schick et al., 2023). These works establish external memory as a complement to parametric learning. Skill-V focuses on a later-stage problem of how persistent procedural knowledge should be tested and corrected after entering memory.
Self-evolving skill learning.
Recent methods allow skill libraries to improve through interaction and feedback (Gou et al., 2024; Yang et al., 2024). SkillRL (Xia et al., 2026) recursively expands a hierarchical SkillBank alongside policy learning, while Skill1 (Shi et al., 2026) jointly optimizes skill selection, utilization, and distillation. Skill-R1 (Vishe et al., 2026) trains a lightweight generator to iteratively revise instance-level skills for a frozen task model, whereas SkillOS (Ouyang et al., 2026) learns a curator that updates an external SkillRepo from delayed downstream feedback. These approaches primarily study skill acquisition, credit assignment, or curation. Skill-V instead asks whether a stored skill remains applicable and behaviorally well-specified as new evidence arrives.
Reliable skill maintenance.
SkillOpt (Yang et al., 2026) treats a single skill document as a trainable parameter updated via validation-gated edits. Concurrently, SkillOps (Pu et al., 2026) represents skills as typed contracts and maintains library-level utility, compatibility, risk, and validation. Skill-V differs in both its setting and learning signal. It studies skill maintenance within interactive reinforcement learning, where the policy and library evolve together. General agent reliability is often approached through post-hoc reflection or self-correction (Shinn et al., 2023; Gou et al., 2024). Skill-V instead uses disagreements between skill rubrics and environment outcomes to systematically identify boundary errors. Candidate revisions are admitted only when they preserve semantic intent and do not regress on observed counterexamples. This strict validation is designed to mitigate the catastrophic forgetting that typically degrades lifelong learning agents (French, 1999; Wang et al., 2024b). Thus, Skill-V extends skill evolution from acquiring more knowledge to maintaining when existing knowledge should be trusted.
3 Method
Skill-V turns an external skill library into an explicit object of learning. As illustrated in Figure 2, it forms a closed loop between skill use and library evolution. We formalize this interactive setting in Section 3.1 and represent skills as versioned, falsifiable contracts in Section 3.2. During training, environment outcomes drive library evolution through two complementary mechanisms detailed in Section 3.3. Task failures motivate the addition of new skills, while disagreements between contract rubrics and actual outcomes trigger targeted boundary revisions. Finally, Section 3.4 describes how the agent retrieves and filters these skills to ensure task applicability during inference.

Figure 2: Overview of Skill-V. Skill-V first retrieves and filters task-relevant skills to guide policy interaction, then uses the resulting trajectories and environment outcomes to evolve the skill library. Failures expose missing strategies and lead to the addition of new semantic skills, whereas rubric–outcome disagreements provide counterexamples for revising existing executable skill contracts. Contract revisions are committed only after deterministic validation, and the updated library is reused in future interactions.
3.1 Problem Formulation
We consider an interactive agent that receives a task instruction
x
x
, produces a trajectory
τ
=
o
a
…
o
T
a
T
\tau=(o_{1},a_{1},\ldots,o_{T},a_{T})
, and obtains an environment outcome
y
⁡
τ
∈
{
}
y(\tau)\in\{0,1\}
. The agent maintains an external skill library
ℒ
m
=
{
s
i
}
i
=
N
m
\mathcal{L}_{m}=\{s_{i}\}_{i=1}^{N_{m}}
, where
m
m
indexes the current library version. Each skill is a reusable natural-language strategy that describes when a behavior is useful and how it should be carried out. Rather than specifying a complete policy or a fixed action sequence, a skill provides procedural guidance that the policy adapts to the current interaction.
For a task
x
x
, the agent retrieves a subset of skills
𝒮
m

x
=
Retrieve
⁡
x
ℒ
m
\mathcal{S}_{m}(x)=\operatorname{Retrieve}(x,\mathcal{L}_{m})
(detailed in Section 3.4) and conditions the policy on the selected skills:

a
t
∼
π
θ

a
t
∣
x
h
t
𝒮
m

x
a_{t}\sim\pi_{\theta}\left(a_{t}\mid x,h_{t},\mathcal{S}_{m}(x)\right),

where
h
t
=
o
a
…
o
t
h_{t}=(o_{1},a_{1},\ldots,o_{t})
denotes the interaction history.
During training, the agent collects experience
𝒟
m
=
{
x
n
τ
n
y
n
}
n
=
M
\mathcal{D}_{m}=\{(x_{n},\tau_{n},y_{n})\}_{n=1}^{M}
and updates the library as
ℒ
m
+
=
Update
⁡
ℒ
m
𝒟
m
\mathcal{L}_{m+1}=\operatorname{Update}(\mathcal{L}_{m},\mathcal{D}_{m})
. The update may add a missing skill, revise an existing skill, or leave the library unchanged. The central problem is therefore not simply how to grow the library, but how to determine which change is supported by experience.
3.2 Skills as Verifiable Contracts
Skill-V represents each skill
s
i
∈
ℒ
m
s_{i}\in\mathcal{L}_{m}
as

s
i
=
ϕ
i
p
i
ρ
i
ν
i
ρ
i
∈
{
∅
A
i
𝒞
i
}
s_{i}=\left(\phi_{i},\,p_{i},\,\rho_{i},\,\nu_{i}\right),\qquad\rho_{i}\in\left\{\emptyset,\,(A_{i},\mathcal{C}_{i})\right\},

where
ϕ
i
\phi_{i}
specifies the semantic intent and intended applicability of the skill,
p
i
p_{i}
describes its reusable procedure, and
ν
i
\nu_{i}
records its skill and rubric versions. The rubric
ρ
i
\rho_{i}
remains
∅
\emptyset
while its executable specification is pending. Otherwise, it comprises applicability conditions
A
i
A_{i}
and a set of weighted behavioral criteria
𝒞
i
=
{
c
i

j
}
j
\mathcal{C}_{i}=\{c_{ij}\}_{j}
The semantic specification determines what knowledge the skill represents and how it should guide the policy. However, free-form language alone does not provide a systematic way to test whether the skill remains consistent with experience. The executable rubric therefore captures observable implications of the skill, including required steps, forbidden behaviors, preconditions, postconditions, and termination conditions. Each criterion is grounded in evidence from the task instruction, executed actions, observations, or event sequences. Some criteria are designated as hard constraints and must be satisfied regardless of the aggregate rubric score. Ultimately, these two components serve complementary roles. The semantic specification defines what the skill means, while the executable rubric makes its current operational boundary falsifiable. Skill-V can therefore revise when and how a skill should apply without silently replacing the knowledge that the skill is intended to represent.
Contract initialization.
Existing and newly added skills may initially contain only semantic descriptions and reusable procedures, resulting in
ρ
i
=
∅
\rho_{i}=\emptyset
. Such skills can already guide the policy but cannot yet participate in executable contract evaluation. Given applicable experience, a contract updater proposes observable criteria based on the interaction history. Provided this proposal preserves the skill’s semantic intent, admits non-empty executable support, and satisfies the contract specification, it becomes the first executable version of the skill. Subsequent modifications are recorded as new versions. This strict versioning makes the evolution of each skill explicit and traceable.
3.3 Outcome-Grounded Skill Evolution
Skill-V uses trajectories and environment outcomes as interaction evidence
e
=
x
τ
y
e=(x,\tau,y)
to derive two complementary signals for skill library evolution. A task failure suggests that the library may lack a reusable strategy, motivating the addition of a new skill. Furthermore, to identify existing contracts that may be mis-specified, Skill-V evaluates the executable contracts that apply to task
x
x
. Let
𝒜
⁡
x
=
{
s
i
∈
ℒ
m
:
A
i

x
=
}
\mathcal{A}(x)=\{s_{i}\in\mathcal{L}_{m}:A_{i}(x)=1\}
denote this set of applicable skills. For each criterion
c
i

j
c_{ij}
within these contracts,
m
i

j

τ
∈
{
}
m_{ij}(\tau)\in\{0,1\}
indicates whether the trajectory satisfies the criterion, and
w
i

j
w_{ij}
denotes its assigned weight. Skill-V aggregates these applicable criteria to produce an overall rubric judgment:

q
⁡
τ
=
∑
s
i
∈
𝒜
⁡
x
∑
j
w
i

j

m
i

j

τ
∑
s
i
∈
𝒜
⁡
x
∑
j
w
i

j
q(\tau)=\frac{\sum_{s_{i}\in\mathcal{A}(x)}\sum_{j}w_{ij}m_{ij}(\tau)}{\sum_{s_{i}\in\mathcal{A}(x)}\sum_{j}w_{ij}}.

The final contract-level judgment is then produced by applying a strict threshold and checking for hard constraint violations:

y
^
rub
τ
=
𝕀
[
q
τ
≥
η
∧
H
τ
=
]
\hat{y}^{\,\mathrm{rub}}(\tau)=\mathbb{I}\left[q(\tau)\geq\eta\ \land\ H(\tau)=0\right],

where
H
⁡
τ
H(\tau)
indicates whether any applicable hard criterion is violated. When no executable criterion applies, Skill-V does not produce a contract-level judgment for that trajectory.
Alongside the aggregate judgment, Skill-V retains individual rubric scores and failed criteria to identify applicable contracts that contradict the trajectory. Comparing rubric judgments with environment outcomes provides diagnostic evidence for skill maintenance. A rubric pass followed by task failure may indicate an overly permissive or incomplete executable specification, whereas a rubric failure on a successful trajectory may indicate an overly restrictive criterion. Agreement cases provide supporting or negative evidence, and joint failures may also motivate procedural repair. Because environment outcomes are defined for complete trajectories, these signals do not establish that a particular skill caused success or failure. Skill-V uses them to prioritize candidate updates, which are subsequently screened by the validation gate.
Skill addition.
A failed trajectory may reveal that the current library lacks an appropriate strategy. To address this capability gap, a language-model updater analyzes the failed interaction to propose new procedural knowledge. The system adds this resulting skill in semantic form with its executable rubric initially pending. The skill nevertheless becomes immediately available for subsequent interactions. This proactive addition continuously expands the library’s coverage.
Skill revision and validation.
A disagreement between the rubric judgment and environment outcome provides a counterexample to the current operational boundary. Using the per-skill diagnostics, the updater proposes targeted revisions to the relevant contracts. A proposal may refine the skill’s applicability conditions, procedure, or executable criteria, but must preserve the protected semantic constraints that encode the identity of the skill. However, such counterexamples do not justify arbitrary rewrites. For each skill
s
i
s_{i}
, let
ℰ
i
\mathcal{E}_{i}
denote its observed evidence set, which is maintained via a bounded replay buffer of applicable trajectories. Skill-V evaluates the current rubric
ρ
i
\rho_{i}
and candidate rubric
ρ
i
′
\rho_{i}^{\prime}
by treating rubric pass/fail as a prediction of the environment outcome. We measure their consistency using the overall disagreement rate
Disc
\operatorname{Disc}
, the false-negative rate on successful trajectories
FNR
\operatorname{FNR}
, and balanced accuracy
BAcc
\operatorname{BAcc}
We require revisions to be non-regressive on observed evidence. Specifically, a candidate
ρ
i
′
\rho_{i}^{\prime}
is considered evidence-preserving relative to
ρ
i
\rho_{i}
only if it yields a lower or equal
Disc
\operatorname{Disc}
and
FNR
\operatorname{FNR}
, along with an equal or higher
BAcc
\operatorname{BAcc}
on the evidence set
ℰ
i
\mathcal{E}_{i}
. To be eligible for acceptance, this evidence-preserving revision must also maintain non-empty executable support, satisfy the contract specification, and preserve the semantic constraints of its source skill. Furthermore, if the revision alters a hard executable criterion, Skill-V requires a strict improvement in at least one of these three statistical metrics. An accepted revision is committed as the next version of the skill contract, whereas failing candidates are rejected to retain the current version. This rigorous constraint allows Skill-V to refine a falsified boundary without sacrificing behavior that remains supported by experience.
3.4 Applicability-Aware Skill Use
The evolved skill library must determine which skills are useful for a particular task. Semantic similarity provides an efficient first-stage retrieval signal, but a semantically related skill may not be applicable under the current task constraints. Skill-V therefore separates candidate retrieval from applicability judgment. Given an embedding function
f
f
, Skill-V ranks stored skills by the cosine similarity between the task embedding
f
⁡
x
f(x)
and their semantic representations. It retrieves an expanded candidate set from both general and task-specific portions of the library, allowing the applicability stage to inspect more candidates than will eventually be provided to the policy.
To evaluate task applicability, Skill-V combines deterministic contract checks with an LLM-based applicability judge. The judge inspects each candidate with respect to the current task and returns one of
{
Applicable
NotApplicable
Uncertain
}
\{\textsc{Applicable},\textsc{NotApplicable},\textsc{Uncertain}\}
together with a confidence score. Skill-V removes a candidate only when it is judged not applicable with confidence above a threshold
δ
\delta
. This conservative rule retains uncertain but potentially useful skills while filtering confident mismatches. Among the remaining candidates, Skill-V retains those whose semantic similarity lies within a margin
ϵ
\epsilon
of the highest-scoring candidate and selects the top
K
K
skills. If applicability judgments are unavailable, Skill-V falls back to semantic Top-
K
K
retrieval. The selected skills are provided to the policy at the beginning of the episode and used throughout the interaction. This execution closes the learning loop. The skill library guides the policy, the environment evaluates the resulting behavior, and the observed outcome provides new interaction evidence for adding missing skills or revising mis-specified contracts.
4 Experiments
4.1 Experimental Setup
Environments and metrics.
We evaluate Skill-V on ALFWorld (Shridhar et al., 2020) and WebShop (Yao et al., 2022) using the same evaluation protocol as SkillRL and Skill1 (Xia et al., 2026; Shi et al., 2026). ALFWorld is a text-based embodied environment requiring agents to complete multi-step tasks. We report the overall success rate alongside success rates across its six task types (Pick, Look, Clean, Heat, Cool, and Pick2). WebShop evaluates interactive search and purchase under natural-language constraints, where we report both the average task score and success rate.
Baselines.
We compare Skill-V against a comprehensive suite of baselines, including closed-source LLM agents, prompting- and memory-based methods, RL-based agents, and memory-augmented RL methods. This latter category serves as our primary point of comparison and includes MemRL (Zhang et al., 2026a), EvolveR (Wu et al., 2025), Mem0+GRPO (Chhikara et al., 2025), SimpleMem+GRPO (Liu et al., 2026a), SkillRL (Xia et al., 2026), RetroAgent (Zhang et al., 2026b), and Skill1 (Shi et al., 2026).
Implementation details.
Skill retrieval uses Qwen3-Embedding-0.6B, followed by an applicability judge implemented with DeepSeek-V4-Flash (DeepSeek-AI, 2025). We retrieve up to six general skills and five task-specific skills after filtering. The initial candidate pool is twice the final retrieval budget, and candidates judged inapplicable with confidence above
are discarded. Executable rubrics employ a pass threshold of
η
=
\eta=0.7
, and the skill library is periodically evolved using recent training trajectories. Complete details and hyperparameters are provided in Appendix B and C.
Table 1: Main results on ALFWorld and WebShop. ALFWorld reports success rates (%) for each task type and overall. WebShop reports the average task score and success rate (%). The best result is shown in bold and the second best is underlined.
†
\dagger
Skill1 expands its ALFWorld skill library to its capacity of
5{,}000
skills; stored units may not be directly comparable across methods.

ALFWorld
WebShop
Method
Pick
Look
Clean
Heat
Cool
Pick2
All
Score
Succ.
Closed-source LLMs
GPT-4o
Gemini-2.5-Pro
Training-free agents with Qwen2.5-7B-Instruct
Qwen2.5
ReAct
Reflexion
Mem0
ExpeL
MemP
SimpleMem
RL-trained agents with Qwen2.5-7B-Instruct
RLOO
GRPO
Memory-augmented RL agents with Qwen2.5-7B-Instruct
MemRL
EvolveR
Mem0+GRPO
SimpleMem+GRPO
SkillRL
RetroAgent
Skill1
†
\dagger
Skill-V (Ours)
4.2 Main Results
Skill-V substantially improves over task-reward RL.
Table 1 demonstrates the strong performance of Skill-V across both interactive domains. Compared with GRPO, Skill-V improves the overall ALFWorld success rate from
77.6\%
to
95.3\%
, a gain of
percentage points. On WebShop, it improves the average score from
to
and the success rate from
66.1\%
to
85.9\%
. Since both methods optimize the policy using environment task rewards, these gains suggest that evolving reusable external knowledge provides benefits beyond pure policy optimization.
Skill-V is competitive with the strongest skill-augmented agents.
As the most direct baseline, SkillRL also combines reinforcement learning with an evolving skill library. Compared to SkillRL, Skill-V elevates the overall ALFWorld success rate from
89.9\%
to
95.3\%
. The improvement spans several task types, including gains of
, and
percentage points on Look, Clean, Heat, and Pick2, respectively. Skill-V consequently reaches
100\%
success on Look, Clean, and Heat. The gains are even larger on WebShop, where Skill-V improves the average score from
to
and the success rate from
72.7\%
to
85.9\%
. These results indicate that verifying skill applicability and revising existing skill boundaries provide substantial benefits beyond acquisition-based skill evolution. Skill-V demonstrates similar superiority over more recent memory-augmented agents. It outperforms RetroAgent by
percentage points on ALFWorld, and achieves gains of
points in both average score and success rate on WebShop. While Skill-V marginally trails Skill1 by
percentage points on the overall ALFWorld metric, it achieves notable gains of
points in average score and
percentage points in success rate on WebShop.
Competitive performance does not require aggressive library growth.
The comparison with Skill1 reveals a substantial difference in library scale. Skill1 expands its ALFWorld library to its capacity of
5{,}000
skills (Shi et al., 2026), whereas Skill-V contains approximately
stored entries at the end of training. This represents less than
4\%
of the library size demanded by Skill1. Nevertheless, Skill-V achieves
100\%
success on the Look, Clean, and Heat task types, outperforming Skill1 by
, and
percentage points, respectively. The combination of a highly compact library and superior subtask performance proves that effective skill evolution depends not only on how much knowledge is accumulated, but also on whether stored skills are strictly applicable and correctly specified. By prioritizing verifiable maintenance over unrestrained growth, Skill-V successfully circumvents the severe knowledge bloat that typically degrades long-term agent autonomy.
4.3 Ablation Studies
Validated skill evolution provides gains beyond policy learning.
Because the policy and skill library evolve together during training, final task performance alone cannot reveal whether the improvement is encoded in the policy parameters or maintained in the external library. We disentangle these sources by fixing the policy checkpoint at the end of training and varying only the external knowledge provided during evaluation (Table 3). Without external skills, the frozen policy achieves a
78.59\%
success rate. Providing the initial skill library raises performance to
88.99\%
, demonstrating that external procedural knowledge remains highly useful even after extensive policy training. Using the fully evolved Skill-V library further improves success to
95.30\%
. Unlike a library expanded through acquisition alone, this library contains newly acquired skills alongside existing contracts revised through rubric-outcome diagnosis and non-regressive validation. This additional 6.31-point gain over the initial library confirms that the evolved skill library provides useful knowledge beyond the initial library, even when the policy parameters are fixed.
Table 2: Knowledge-source analysis on ALFWorld. We fix the policy at the end of training and vary only the external knowledge available during evaluation.
Knowledge Condition
Success
Δ
\Delta
vs. No Skill
Δ
\Delta
vs. Initial
No External Skills
Initial Skill Library
+10.40
Skill-V Library
+16.71
+6.31
Table 3: Ablation of skill evolution mechanisms. Failure-based revision corrects permissive contracts, whereas success-based revision corrects restrictive ones.
Method
Acquire
Fail Rev.
Succ Rev.
Success (%)
↑
\uparrow
Static Library
×
\times
×
\times
×
\times
Acquisition Only
✓
\checkmark
×
\times
×
\times
Failure-only
✓
\checkmark
✓
\checkmark
×
\times
Full Skill-V
✓
\checkmark
✓
\checkmark
✓
\checkmark
Reliable evolution requires more than skill accumulation.
Adding new skills alone fails to recover the performance of the full method (Table 3). Specifically, the Acquisition Only variant reaches
68.8\%
success, compared with
95.3\%
for Skill-V. Restricting revision exclusively to failed trajectories is also insufficient, reaching only
67.2\%
. In contrast, full Skill-V combines skill acquisition with both directions of contract correction. Failed trajectories expose missing strategies and overly permissive boundaries, while successful counterexamples identify overly restrictive boundaries. Together, these mechanisms outperform all incomplete variants by at least
points. These results strongly support our central claim that reliable skill evolution benefits from combining library expansion with bidirectional boundary correction.
Table 4: Effect of the Evidence Gate on ALFWorld task performance and revision reliability. Non-regressive revisions do not worsen Disc, FNR, or BAcc on replay evidence. Passing the full gate additionally requires satisfying all remaining acceptance conditions. Regression counts are not mutually exclusive.

Task perf.
Revisions
Retrospective audit
Metric regressions
↓
\downarrow
Variant
Success (%)
↑
\uparrow
Committed
Non- regressive
Pass full gate
Disc
FNR
BAcc
w/o Evidence Gate
Full Skill-V
Evidence Gate filters regressive skill revisions.
Structural validity alone does not guarantee that a revision preserves contract reliability. Without evidence-based validation,
of the
committed revisions regress on at least one replay metric, and only
satisfy the complete acceptance criteria under retrospective evaluation. In contrast, all revisions committed by full Skill-V pass the complete gate. Consequently, enforcing this validation improves the overall task success rate from
75.0\%
to
95.3\%
. This substantial gain provides consistent downstream evidence that preventing unsupported revisions critically impacts library evolution.
Table 5: Effect of the LLM applicability judge on ALFWorld. Isolates the contribution of LLM-based applicability judgment.
Variant
Embed. Retr.
Contract Check
LLM Judge
Success (%)
↑
\uparrow
Semantic Retr. Only
✓
\checkmark
×
\times
×
\times
w/o LLM Judge
✓
\checkmark
✓
\checkmark
×
\times
Full Skill-V
✓
\checkmark
✓
\checkmark
✓
\checkmark
Table 6: Effect of rubric-based process reward. The default policy uses only the environment task reward.
Method
Success (%)
↑
\uparrow
Δ
\Delta
vs. Default
Skill-V (default)
+ Process reward
−
Applicability-aware routing improves skill use.
Relying solely on semantic retrieval severely limits the success rate to
71.9\%
(Table 6). Retaining deterministic contract checks recovers performance to
89.1\%
, omitting the LLM judge still drops success from the full
95.3\%
. Throughout training, this judge labels
29.6\%
of retrieved candidates as confidently inapplicable, confirming that semantic similarity frequently surfaces irrelevant skills that misguide the policy. These stepped ablations separate the critical contributions of both deterministic and contextual filtering.
Skill-V performs strongly without additional reward shaping.
Although Skill-V uses rubrics to diagnose and revise skill contracts, these rubrics could theoretically be converted into process rewards to directly supervise the policy. This raises the alternative hypothesis that the benefits of Skill-V stem from reward shaping rather than improved external knowledge. We examine this possibility by augmenting the default Skill-V objective with a rubric-based process reward (Table 6). Incorporating this dense reward yields a slightly lower success rate of
93.8\%
, compared to
95.3\%
for the default configuration. Consequently, we retain the simpler task-reward-only objective for our main experiments. Although process rewards might prove beneficial in other contexts, this comparison confirms that Skill-V achieves its strong performance through verifiable knowledge evolution rather than dense reward shaping.
5 Conclusion
We introduced Skill-V, a verifiable self-evolving skill library that shifts agent learning from pure knowledge accumulation to rigorous knowledge maintenance. By representing skills as falsifiable contracts, our framework uses task failures to drive skill addition and leverages contract-environment disagreements to trigger targeted boundary revisions. An evidence gate ensures these self-generated updates remain entirely non-regressive. During inference, an applicability-aware filter effectively excludes confidently inapplicable candidates, preventing irrelevant skills from misguiding the policy. Empirical evaluations across ALFWorld and WebShop demonstrate that Skill-V achieves state-of-the-art performance while maintaining a highly compact library, successfully circumventing the catastrophic forgetting that plagues growth-oriented methods. As interactive agents advance toward recursive self-improvement, the ability to safely verify and correct procedural memory becomes critical. By prioritizing continuous maintenance over unrestrained expansion, Skill-V provides a principled foundation for reliable and autonomously improving agents.