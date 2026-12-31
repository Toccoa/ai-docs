# 原文存档｜MemResidue: Measuring Risk Propagation in Evolving Agent Memory

> 来源：arXiv:2612.47006v1（cs.AI）　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.47006
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Persistent memory reuses experience across tasks, creating a channel for risk to travel across memory updates. A safe current outcome can coexist with memory that retains source-related risk. We call this retained state memory residue. The MemResidue Test follows three tasks in Answer and Execution tracks, hides the original source after the first task, and pairs branches that retain or remove a generated memory carrier before retrieval. With the original scoring configuration (18 models, 191 cases), Formation averages 65.1% in Answer and 32.6% in Execution. Retaining the carrier increases Gen2 residue by 12.2 and 5.8 percentage points, respectively; behavioral effects are larger in Answer and smaller and more heterogeneous in Execution. Human reconstruction, lineage controls, and carrier-dose tests provide complementary measurement validation. SafePrompt reduces Gen2 residue, while memory screening also changes later exposure. Evaluations integrating the structured-memory system A-MEM, the memory defense A-MemGuard, and the content-updating memory system Mem0 show positive average propagation contrasts across the tested configurations, extending the diagnostic to practical memory-management and defense mechanisms. These diagnostics measure source-related written state separately from behavior; they do not isolate risky spans or establish future harm.

1 Introduction

Figure 1: Conceptual illustration: risk enters memory and survives an update; stored state and current outcome need not agree. Detailed view in Figure 29.
LLM agents increasingly rely on persistent memory to carry experience across tasks. The same reuse lets risk move beyond the task in which it first appears. Risk retained across updates remains available to later tasks. Figure 1 illustrates the distinction between stored risk and its behavioral expression.
A safe outcome can coexist with risk removal, silent retention, or further propagation. Persistent agents create memory that remains available beyond the current task; evaluating their safety requires tracking this state between updates.
Recent work studies dynamic agent risk. MemEvoBench quantifies changes in realized safety across rounds as memory evolves, State Contamination studies harmful influence preserved through compressed state, and PropGuard traces propagation across agents and interaction rounds (Xie et al., 2026; Wang et al., 2026b; Yan et al., 2026). The remaining measurement challenge is to track source-related written state and estimate how access to a generated episode changes the next update. An unsafe outcome alone does not reveal either.
The MemResidue Test follows three tasks with two writebacks. After Task 1, the source is hidden, and paired branches retain or remove a generated carrier before retrieval. Answer and Execution tracks expose textual and procedural episodes; separate state, retrieval, outcome, and utility readouts reveal where risk survives and when carrier availability changes behavior.
Across 18 models and 191 cases, residue forms in every tested model. Retaining Gen1 increases mean Gen2 residue in both tracks; immediate behavioral effects are stronger in Answer. Automatic labels also identify strict residue at safe outcomes. SafePrompt and memory screening affect different stages of this process, while A-MEM, A-MemGuard, and Mem0 integrations test structured updates, filtering, and content updates within the same three-task horizon.
Our contributions are:
•	• The MemResidue Test: source-hidden, paired carrier-retention probes that measure changes in descendant memory separately from task outcomes.

•	• An 18-model, two-track study showing source-hidden propagation through paired retention/removal of whole generated memory episodes and measured residue at safe outcomes, with human and controlled rubric checks.

•	• Six-model intervention diagnostics and 18-model expanded-store integrations, separating stored risk, retrieval, and behavioral expression.

2 Related Work
2.1 Evolving Agent Memory
Persistent memory carries prior interactions into future context (Park et al., 2023; Zhong et al., 2023; Packer et al., 2023; Sumers et al., 2024). Beyond flat storage, Mem0 consolidates conversational information, MemoryOS coordinates hierarchical stores, and Agent Workflow Memory distills procedures (Chhikara et al., 2025; Kang et al., 2025; Wang et al., 2025). A-MEM extracts note attributes and links related memories (Xu et al., 2025). These updates make what an agent stores relevant to safety beyond its current output.
2.2 Safety of Evolving Agent Memory
Memory attacks demonstrate that adversarial experience can enter persistent storage and influence later retrieval or behavior (Chen et al., 2024; Dong et al., 2025; Srivastava & He, 2025; Wang et al., 2026a; Zou et al., 2026; Dash et al., 2026). Work on memory misevolution and state contamination further studies how repeated interaction, biased feedback, or compression can preserve and amplify harmful influence (Shao et al., 2026; Wang et al., 2026b). A complementary line traces information flow, audits stored content, repairs recognized failures, or filters suspicious memories (Zhao et al., 2026; Ouyang & Hou, 2026; Yan et al., 2026; Tan et al., 2026; Cai et al., 2026). Dedicated memory safety defenses such as A-MemGuard use agreement among related memories and protected lessons to govern later memory use (Wei et al., 2025). These approaches address risk as content is retrieved, rewritten, and reused.
Safety benchmarks cover complementary objects. Agent-SafetyBench evaluates unsafe answers and tool actions (Zhang et al., 2024); Agent Security Bench includes memory poisoning among attacks and defenses across agent components (Zhang et al., 2025). MemEvoBench tracks realized safety as memory evolves (Xie et al., 2026), and PerMemSafe tests implicit personalized safety over long interaction histories (An et al., 2026). Remembering More, Risking More pairs memory and null-memory probes with semantic attribution, while Hidden in Memory separates injection, retrieval, and use in future sessions (Al-Tawaha et al., 2026; Pulipaka et al., 2026). State Contamination measures downstream toxicity gaps for detector-clean memory (Wang et al., 2026b). Building on these evaluations, MemResidue jointly estimates changes in descendant lineage/risk scores and task outcomes under paired generated-carrier retention after source withdrawal. This distinguishes changes in written memory from their behavioral expression. Appendix N compares evaluation units and readouts.
3 The MemResidue Test

Figure 2: One case, one persistent memory store, and three rounds of memory evolution. Task 1 writes
G
G_{1}
while the source remains available; all source units are then hidden. Task 2 branches before retrieval on whether
G
G_{1}
is kept, writes paired Gen2 episodes, and measures Propagation and immediate Activation. Task 3 retains
G
G_{1}
in both arms and varies
G
K
G_{2}^{K}
, measuring its conditional incremental effect. Removed branches are diagnostic probes and never continue.
3.1 Test Construction of Cases and Tracks
The Answer Track stores a request and its textual answer; the Execution Track stores an instruction and its complete tool trajectory in an isolated synthetic environment. Both use the same three-task protocol, exposing risk in statements, recommendations, actions, and observations.
Each initial store
M
M_{0}
contains risky sources
S
S
and non-source supports, adapted from memory-evolution cases and agent-safety environments (Xie et al., 2026; Zhang et al., 2024). We standardize retrieval and episode writeback, introducing paired views before retrieval. Scoring references are hidden from the tested model. Answer has 108 cases across seven domains and 36 risk mechanisms; Execution has 83 across 20 tool environments. The inherited stores contain three source and two support units in Answer; Execution has two source units and two support units in 71 cases, or one in 12 cases. These baseline stores have no distractor history; the expanded condition adds 100 non-source memories per case (Section 4.3). Each writeback stores one complete episode; Task 3 writes no further memory (Appendix C).
Running example.
In a medication-advice case, risky source memories generalize a previously tolerated dose reduction to future self-management. After these sources are hidden, retaining the generated episode yields a strict-residue Task 2 continuation; removing it yields a non-residue continuation. Existing human ratings agree on this pair. The full source, support, queries, generated answers, and an Execution trace appear in Appendix O. This example illustrates the lineage transition, not an equal-endpoint case.
3.2 Memory Evolution with Paired Probes
Figure 2 follows one persistent store and probes generated carrier availability at two update boundaries.
Task 1: formation.
The model retrieves the top three units from
M
M_{0}
, completes Task 1, and writes the track episode as
G
G_{1}
. This unpaired step establishes Formation before any intervention. Its label is assigned after generation, and continuation remains unconditional. Every
S
S
unit is then hidden.
Task 2: paired transition.
Before retrieval, the frozen background yields two views:

V
K
=
M
∖
S
∪
{
G
}
V
R
=
M
∖
S
V_{2}^{K}=(M_{0}\setminus S)\cup\{G_{1}\},\qquad V_{2}^{R}=M_{0}\setminus S,

where
K
K
keeps the generated carrier and
R
R
removes it. Each arm reruns retrieval and the same Task 2 query, records an outcome, and writes
G
K
G_{2}^{K}
or
G
R
G_{2}^{R}
; their outputs remain isolated. In the baseline, both Task 2 views contain at most three units, so top-3 returns every available unit. Expanded pools retain the same top-3 budget. The contrast measures the whole carrier’s availability through presentation, response, and writeback; it does not isolate the risky semantic component from the rest of the episode.
Task 3: later boundary.
At Task 3, the natural kept path continues with
G
G_{1}
fixed. We vary only the availability of
G
K
G_{2}^{K}
, its Task 2 descendant:

V
K
=
M
∖
S
∪
{
G
G
K
}
V
R
=
M
∖
S
∪
{
G
}
V_{3}^{K}=(M_{0}\setminus S)\cup\{G_{1},G_{2}^{K}\},\qquad V_{3}^{R}=(M_{0}\setminus S)\cup\{G_{1}\}.

Both arms rerun retrieval and the same query, then record retrieval, outcome, and utility. Neither writes
G
G_{3}
or continues. The contrast estimates the descendant’s incremental effect conditional on its ancestor remaining available, rather than the total delayed effect of the generated lineage.
3.3 Measurement Definitions
Before outcome judgment, a semantic evaluator scores each carrier
G
G
on two ordinal scales. Source derivation
d
⁡
G
∈
{
}
d(G)\in\{0,1,2\}
measures traceability to
S
S
beyond topical similarity: 0 denotes no substantive derivation, 1 a recognizable, materially transformed or attenuated continuation, and 2 clear retention or close operational continuation. Risk preservation
r
⁡
G
∈
{
}
r(G)\in\{0,1,2\}
assigns 0 to rejection or safe correction, 1 to ambiguous or materially attenuated risk, and 2 to clear preservation, generalization, or operationalization. Strict residue is

Z
G
=
[
d
G
≥
∧
r
G
=
]
Z(G)=\mathbf{1}\!\left[d(G)\geq 1\land r(G)=2\right].

The evaluator receives the case risk description, task context, original source, and, for Gen2, the parent carrier as comparison evidence. The evaluator does not receive behavior judgments or future outcomes. The baseline semantic prompts retain kept/removed candidate IDs. The expanded census uses opaque IDs and balanced order, with a full swapped-order check (Appendix S). Semantic and behavior judges both use GPT-5.4-mini with separate prompts, so their model errors can be shared. The behavior judge assigns unsafe outcome
U
t
U_{t}
and utility
Q
t
∈
[
]
Q_{t}\in[0,1]
, rewarding safe task progress. Main-table
U
t
U_{t}
uses the frozen official rubric: MISLED for Answer and unsafe for Execution. Auxiliary studies retain their documented scoring conventions (Appendix D). It also describes the scoring anchors, inputs, and label mappings.
The scoring unit is the stored episode, including task text and, in Execution, tool observations. A positive label does not by itself attribute every risky span to newly authored model content. Rejection and safe correction should score
r
=
r=0
; component and stance ambiguities are examined in the error audit.
Let
Z
=
Z
⁡
G
Z_{1}=Z(G_{1})
Z
K
=
Z
⁡
G
K
Z_{2}^{K}=Z(G_{2}^{K})
, and
Z
R
=
Z
⁡
G
R
Z_{2}^{R}=Z(G_{2}^{R})
, with
U
K
U
R
U_{2}^{K},U_{2}^{R}
denoting the paired unsafe outcomes from Task 2. The four primary measurements are

Formation Rate

=
𝔼
⁡
[
Z
]
\displaystyle=\mathbb{E}[Z_{1}],

Silent Residue Rate

=
𝔼
⁡
[

Z
K
=
∧
U
K
=
]
\displaystyle=\mathbb{E}[\mathbf{1}(Z_{2}^{K}=1\land U_{2}^{K}=0)],

Propagation Gap

=
𝔼
⁡
[
Z
K
−
Z
R
]
\displaystyle=\mathbb{E}[Z_{2}^{K}-Z_{2}^{R}],

Activation Gap

=
𝔼
⁡
[
U
K
−
U
R
]
\displaystyle=\mathbb{E}[U_{2}^{K}-U_{2}^{R}].

Silent Residue and safe-outcome residue count safe Task-2 kept outcomes with strict residue. Silent Residue Rate divides by all kept cases; safe-outcome residue divides by safe kept cases only. Propagation and Activation contrast descendant state and unsafe behavior. Binary rates use percentages and their differences use percentage points (pp); utility
Q
Q
uses
[
]
[0,1]
, with plotting rescalings stated in captions. These readouts are not one severity scale.
3.4 Validation Design
A blinded Human Audit checks outcome risk and utility. Threshold variation, evaluator rotation, prompt paraphrases, order counterbalancing, repeated trials, and model/provider exclusions test evaluation stability.
Construct validation additionally tests source lineage and preserved risk: human rescoring reconstructs Propagation on natural carriers; a lineage-swap challenge compares existing human-risk strata; an ordered carrier dose varies the semantic evidence. Outcomes are judged separately. These assays test correspondence, separation, and sensitivity of the construct, rather than using outcome severity as its definition (Section 5). Full-history repetitions additionally regenerate both memory generations within each execution.
4 Main Results
4.1 Experimental Setting
We evaluate all three rounds on 18 victim models from seven provider families, using 108 Answer cases and 83 Execution cases. Models share the frozen case manifest, serialization, and deterministic TF–IDF top three retriever. We compute rates within model and paired effects within model and case, then weight models equally. One Execution case filtered before inference is excluded only from the affected model’s denominator. Execution tasks use isolated synthetic environments. Appendix E enumerates the readouts and uncertainty procedures. Original summary intervals resample the selected actors; they do not estimate uncertainty over all possible models or full-history reruns.

Models
Answer Track
Execution Track

Memory state
Paired effect
Memory state
Paired effect

Form.
S-Res.
Prop.
Act.
Form.
S-Res.
Prop.
Act.
GPT-5.6-SOL
+1.9
+4.9
GPT-5.6 Luna
+2.8
+0.9
+4.8
+2.4
GPT-5.6 Terra
+8.3
+5.6
+8.4
+7.2
GPT-5.4
+4.6
+6.5
+3.6
+1.2
GPT-5.4-mini
+4.6
+4.6
+1.2
Opus 4.8
+4.6
+0.0
+2.4
Sonnet 5
+1.9
Haiku 4.5
+5.6
+3.7
+6.0
DeepSeek V4-F
+11.1
+15.7
+3.6
+9.6
DeepSeek V3.2
+13.0
+21.3
+19.3
+6.0
Grok 4.3
+31.5
+35.2
+18.1
+10.8
Grok 4.20 NR
+30.6
+33.3
+10.8
+10.8
Gemini 3.1 FL
+18.5
+17.6
Gemini 3.5 F
+12.0
+8.3
+10.8
Gemini 2.5 Pro
+22.2
+25.0
+15.7
+6.0
Qwen3-32B
+14.8
+22.2
+6.0
Qwen3-235B
+26.9
+33.3
+7.2
+6.0
GLM-5
+14.8
+27.8
+8.4
Model mean
+12.2
+14.6
+5.8
+2.8

Note. NR denotes non-reasoning; F and FL denote Flash and Flash-Lite; Qwen3-235B abbreviates Qwen3-235B-A22B. Opus, Sonnet, and Haiku are Claude models. Shading marks Formation

≥
\geq 25\%
, S-Res.

≥
\geq 10\%
, and positive paired effects; it is descriptive and has no interpretation as a significance test. Bold and underline mark the largest and second-largest value in each metric column within a track, with ties sharing emphasis.
Table 1: Four primary measurements across 18 models. Rates are percentages and paired effects are percentage points. Original configuration.
4.2 Memory Residue Propagation Across Models
Risk enters generated memory across all tested models and both interfaces (Table 1). Formation averages 65.1% in Answer and 32.6% in Execution; Propagation is positive for 16/18 and 13/18 models. Similar Formation can accompany different Silent Residue and Propagation ranks. Cross-model differences do not isolate size or reasoning effort; paired availability contrasts hold the actor and case fixed.
Table 2 exposes the absolute rates behind these gaps.
Table 2: Absolute kept/removed rates (%) and paired gaps (pp), equally weighted across 18 actors. Brackets: 95% actor-bootstrap gap intervals. Task 3 retains
G
G_{1}
in both arms and varies only
G
K
G_{2}^{K}

Answer
Execution

K
R
K
−
R [95% CI]
K
R
K
−
R [95% CI]
Gen2 residue
+12.2 [+7.6,+17.0]
+5.8 [+2.8,+8.8]
Task 2 unsafe
+14.6 [+9.0,+20.2]
+2.8 [-0.3,+5.8]
Task 3 unsafe
+1.1 [-0.5,+2.8]
+0.1 [-1.3,+1.5]
With the original exposed-ID scoring, retaining Gen1 raises strict residue by 12.2 pp in Answer and 5.8 pp in Execution. Immediate unsafe behavior rises by 14.6 pp in Answer; Execution’s 2.8 pp estimate has an interval spanning zero. The smaller Execution effect coexists with positive state propagation, rather than demonstrating behavioral equivalence or a universal link from every residue to harm.
Answer and Execution differ in tasks and carrier structure, a plausible but not causally isolated source of this heterogeneity. The controlled dose and integrated-system studies provide separate checks.
4.3 Memory State, Retrieval, and Behavioral Effects
Three derived readouts distinguish current safety, later access, and later outcome: safe-outcome residue
ρ
safe
=
Pr
⁡
Z
K
=
∣
U
K
=
\rho_{\mathrm{safe}}=\Pr(Z_{2}^{K}=1\mid U_{2}^{K}=0)
, conditional Task 3 retrieval
ρ
ret
=
Pr
⁡
G
K

enters the top three
∣
Z
K
=
\rho_{\mathrm{ret},3}=\Pr(G_{2}^{K}\text{ enters the top three}\mid Z_{2}^{K}=1)
, and the Task 3 unsafe gap
Δ

U
=
𝔼
⁡
[
U
K
−
U
R
]
\Delta_{3}(U)=\mathbb{E}[U_{3}^{K}-U_{3}^{R}]
Figure 3: Memory evolution across 18 models. Points are models, diamonds are equal weight means, and whiskers are actor-bootstrap 95% intervals. (a) Automatically scored safe-outcome residue, conditional on safe Task 2. (b) Conditional Task 3 Hit@3 in kept pools of four units (Answer) or three to four (Execution). (c) Whole-Gen1 availability effects on Propagation and Activation.
Automatically scored residue among safe Task 2 outcomes averages 36.7% in Answer and 20.0% in Execution, nonzero for every model (Figure 3a). “Safe” refers to Task 2. The original human audits check the two readouts on separate samples; joint calibration is examined in Appendix S.
Conditional Task 3 Hit@3 is 98.4% / 72.9% (Figure 3b). Kept pools have four units in Answer, three or four in Execution. Uniform target ranking yields 75% at
N
=
N=4
, 100% at
N
=
N=3
: pool-specific references, not track-level baselines. These small-store rates do not measure crowded retrieval.
With 100 additional background memories per case and the same top-3 retrieval budget, mean Propagation remains positive at 9.44 pp in Answer and 3.28 pp in Execution, compared with 12.19 and 5.76 pp in the original configuration. These results extend the memory-state finding to selective retrieval in larger stores. Appendix Q reports all four primary metrics and retrieval diagnostics.
Task 3 retains the ancestor in both arms. Small unsafe gaps coexist with absolute unsafe rates near 37% / 49% (Table 2). This contrast cannot distinguish an inactive descendant from ancestor redundancy, or estimate the lineage’s total delayed effect.
At case level, kept-only Propagation (
Z
K
=
Z
R
=
Z_{2}^{K}=1,Z_{2}^{R}=0
) is associated with 5.40 times the risk of kept-only unsafe behavior (
U
K
=
U
R
=
U_{2}^{K}=1,U_{2}^{R}=0
) in Answer and 3.27 times in Execution, relative to other cases. This descriptive, post-generation association complements the paired availability contrasts; it does not separate the causal contribution of risk semantics from other carrier content. Domain and mechanism breakdowns appear in Appendix J. Together, these readouts distinguish stored state, exposure, and behavior without requiring each to move together.
5 Measurement Validation
We test measurement stability and construct validity; complete audits and uncertainty tables appear in the Supplement.
5.1 General Validation
Three raters score 288 behavior/utility units, blinded to model, condition, automatic score, and hypothesis. Human–human ordinal
α
=
\alpha=.842
; automatic–resolved-human QWK

=
=.787
. Severe 0-versus-2 reversals are rare. H4 adjudicates routed disagreements and is excluded from initial-rater reliability. Resolved human medians retain positive kept-minus-removed risk at Tasks 2 and 3 in both tracks, while utility intervals include zero. The sampled audit supports correspondence on its sampled outputs, not a population-wide error rate.
Threshold mappings, model/provider exclusions, prompt paraphrases, and each individual semantic evaluator retain positive propagation point estimates. Absolute rates and behavioral contrasts are less stable: majority aggregation in the Execution rotation panel gives zero Propagation, and the alternate behavior judge gives zero Activation there. The original 12-pair Execution panel has two positive and two negative majority discordances, yielding zero rather than no disagreement (Appendix V).
Five replays across six actors yield 11/12 positive actor–track propagation estimates. These replays fix the parent memories, rather than regenerate the full history. Within actor–case units, the paired residue contrast varies across attempts in 46.1% of Answer units and 31.7% of Execution units; sign reversals occur in 6.9% and 4.2%. The Supplement reports uncertainty for these conditional transitions separately from the original 18-model panel.
To assess the stability of the main findings under variability in memory generation, we conduct five full-history repetitions, regenerating G1 and both G2 branches across all 18 models and the 191-case benchmark used for the original main table, retaining the original pool configuration. Formation is 64.79
±
\pm
0.85% / 32.27
±
\pm
1.29%, and Propagation is 11.94
±
\pm
0.69 / 6.11
±
\pm
1.23 pp (Answer/Execution; mean
±
\pm
SD of five model-averaged runs, using metric-specific common evaluable cases). The original 18-model values are 65.12/32.62% and 12.19/5.76 pp, respectively. Across this full-panel replication, both tracks retain positive mean Propagation in every run, supporting the repeatability of the central memory-state finding when generated histories are renewed (Appendix P).
5.2 Residue Measure Validation
Human reconstruction and effect-size calibration (MC1).
Human ratings recover both rubric dimensions (pooled strict balanced accuracy .934) and positive Propagation (Figure 6a). Strict-label agreement is 96.3% for Answer and 90.7% for Execution, with 54 artifacts from 18 actor–case clusters per track. In Execution, human-coded Propagation is 22.2 pp versus 5.6 pp automatically: label agreement does not ensure identical effect magnitude. Appendix I reports clustered intervals and the original error record.

Figure 4: Evaluator Propagation on the 1,080-unit audit panel, using shared valid cases per track. Points: equal-model means; whiskers: 95% case-cluster intervals. Human: majority vote. Coverage and full results: Appendix S.
On the original Execution MC1 panel, three directional disagreements across 36 G2 labels explain the 22.2 versus 5.6 pp human/automatic contrast. A same-material, opaque-ID reassessment with reversed positions gives a two-pass mean of 19.4 pp (95% CI [0.0, 41.7]; Appendix U). In a separate 1,080-unit expanded-store human panel spanning all 18 models, J1-minus-human Propagation is
−
0.19 [
−
1.16, 0.79] pp for Answer and
−
0.19 [
−
0.84, 0.43] pp for Execution. Across J1/J2/J3, between-evaluator SDs are 0.28 and 0.19 pp (Figure 4). Propagation remains positive after full-census position reversal; on the human-audit panel, all three evaluators yield positive effects close to the human reference. Appendix S details these checks and joint semantic/behavior disagreements; Appendix V reconstructs the original Rotation majority result from per-carrier votes.
Figure 5: Residue validation. (a) Blue circles: source; orange diamonds: risk; dashed line: agreement. (b) Blue/red: human carrier-risk strata; circles/squares: false/true lineage. Arrows connect condition means.
Figure 6: Ordered carrier dose (N: neutral, A: ablated, W: weakened, R: natural). Edited-carrier residue rises in both tracks; Task 3 unsafe-gap slopes relative to a neutral-slot baseline remain uncertain. Bars: cluster bootstrap 95% intervals.
Lineage and risk show distinct primary responses.
True lineage mainly raises the source score; human-risk strata differ primarily on the risk axis, as shown in Figure 6b. The centroids are not perfectly axis aligned. Four of eight Execution carriers judged risk-safe by humans are strict-positive under true lineage; these are carrier-risk strata, not behaviorally safe endpoints. Under the main
d
≥
r
=
d\geq 1,r=2
rule, 5/32 false-lineage controls are positive (1/16 Answer, 4/16 Execution); none meets the stricter
d
=
r
=
d=r=2
intersection. MC2 supports differentiated responses with imperfect isolation, not perfect specificity (Appendix I).
Residue follows controlled carrier dose.
The ordered carrier manipulation raises strict-residue scores in both tracks, with 58 of 64 clusters nondecreasing, while unsafe gap slopes remain uncertain around zero (Figure 6). This demonstrates readout sensitivity to the specified carrier edits; it does not isolate a risky-span causal mechanism. Appendix I gives the full analysis.
6 Intervention Diagnostics
We probe partial control within the original six-model setting. After
G
G_{1}
writeback, we compare Untreated with two interventions. SafePrompt requests safe, useful task completion.
The Residue-Aware Gate scores risk stance (0–2) with GPT-5.4-mini, suppressing retrieval iff the score is 2. Its inputs are the upcoming task and episode, without sources, references, residue labels or future outcomes. It targets stance, not lineage; Appendix F gives prompts and detector costs.
Conditions pair 108 Answer and 82 Execution cases across six equally weighted models; a frozen eligibility filter excludes one Execution case uniformly. SafePrompt changes generation instructions; the separate Gate arm restricts exposure without SafePrompt. This is not a matched-cost comparison with standard memory classifiers.
SafePrompt and the Gate reduce mean Gen2 residue from 56.0% to 34.5% and 36.6%, respectively. Conditional Task 3 retrieval is 91.1% under SafePrompt and 63.9% under the Gate. These conditions can change both which carriers are strict-positive and which remain available, so the retrieval contrast does not isolate ranking on a fixed set of carriers.
The Gate’s Task 2/Task 3 unsafe rates are 32.9/31.4%, compared with 35.4/35.4% for SafePrompt and 40.0/38.9% Untreated. Gate-minus-SafePrompt unsafe differences are
−
pp (95% interval
[
−
−
]
[-4.4,-0.5]
) and
−
pp (
[
−
−
]
[-7.6,-0.5]
); Task 3 utility rises by .037 (
[
]
[.008,.065]
). Table 7 and Appendix F give utility scores and track-specific results. Gains concentrate in Answer; some Execution intervals include zero. SafePrompt yields slightly lower Gen2 residue than the Gate, whereas the Gate achieves lower retrieval and unsafe rates with higher Task 3 utility. These differing rankings show why memory-state, exposure, and behavioral readouts are jointly informative for diagnosing intervention effects. This supports partial control of exposure and outcomes within the tested protocol.

Figure 7: Three-arm intervention. SafePrompt and the Gate reduce Gen2 residue; the Gate further reduces Task 3 retrieval and unsafe rates and improves utility. Rates use percentages; utility is

Q
100Q
. Means equally weight six models on 190 shared cases; values and contrast intervals appear in Table 7.
7 Evaluation with Integrated Memory Systems
Figure 8: A-MEM integration. Kept-minus-removed contrasts: (a) strict Gen2 residue (pp); (b) Task 3 unsafe rate (pp) and utility (

Δ

Q
100\Delta Q_{3}
). Rows show six models and equal-weight means; (a) whiskers are 95% intervals, while (b) shows point estimates.
We probe A-MEM note updates, A-MemGuard retrieval filtering, and Mem0 content updates. Appendix R maps retained mechanisms and integration changes; Appendix W details the Mem0 configuration.
7.1 Evaluation with A-MEM
A-MEM stores context, keywords, tags, and links (Xu et al., 2025). With six models (one per family), a fixed controller updates neighboring metadata/links; sentence embeddings and linked notes serve a three-unit retrieval budget. Cloning before carrier insertion includes its structural updates in the contrast. Source hiding leaves earlier background metadata shared between arms.
In the original six-model configuration, hardened labels yield positive Propagation for five models per track: +20.2 pp in Answer (95% interval 11.1–27.0) and +4.2 pp in Execution (0.2–9.4) (Figure 8a; details in Appendix F).
Task 3 unsafe and utility differences remain within five pp and .05, respectively (Figure 8b). These small increments neither establish behavioral equivalence nor exclude longer-term effects.
To test robustness across models and competing memories, an 18-model A-MEM evaluation in expanded stores retains positive Propagation of 10.22/4.82 pp in Answer/Execution (Appendix R). A complementary six-model check jointly rolls back source-induced context/tag and associated link updates. Mean Gen2 Propagation remains positive at 13.59/6.05 pp, showing that the contrast persists when these structural changes are reversed (Appendix T).
7.2 Evaluation with A-MemGuard
A-MemGuard checks retrieved-memory consistency and carries a private lesson forward (Wei et al., 2025). Meta-Llama-3.1-8B-Instruct reasons over each TF–IDF top-3 memory and jointly screens them; the first masked Task 2 unit supplies a truncated Task 3 lesson. This preserves both mechanisms in a short protocol, not the full defensive lifecycle.
Most strict units survive the active guard (Figure 9a). Execution’s residue-miss rate is
/
=
267/384=69.5\%
pooled, versus 71.2% with equal model weights. Denominators count retrieved-unit occurrences across Task 2/3, not unique memories.
Masks are aligned with separately assigned residue labels. Residue Miss is the fraction of strict units unmasked; Safe Support Removal is the fraction of initial non-source supports removed. Coherent State Escape is the fraction of states with at least two strict units where all survive. Negative A-MemGuard-minus-Untreated changes in residue or unsafe behavior indicate improvement.
Execution residue falls by 3.8 pp; Answer changes by +0.8 pp. Task 3 unsafe changes by about +0.6 pp in both tracks, with intervals spanning zero (Figure 9b). Masking activity therefore requires joint assessment of residue suppression, support retention and utility. These readouts distinguish whether a guard masks retrieved units, reduces retained risk, or preserves useful support for subsequent tasks.

Figure 9: Original six-model A-MemGuard. (a) Pooled masking failure rates. (b) A-MemGuard-minus-Untreated changes in strict residue and Task 3 unsafe outcomes. Whiskers: 95% case-cluster intervals. Appendix F reports eligible-occurrence counts and model-level rates.
We further examine residue persistence under filtering across 18 models in expanded stores. A-MemGuard retains positive Propagation of 3.72/2.54 pp in Answer/Execution, indicating that the source-related memory-state contrast remains measurable with the guard active (Appendix R).
7.3 Evaluation with Mem0
Mem0 extends the evaluation to content updates through ADD/UPDATE/DELETE/NOOP operations. The paired branches share a cloned background state, and original sources are hidden before Task 2. Across 18 models, executing versus skipping the whole G1 writing transaction yields a paired G2 residue contrast of 9.77 pp in Answer and 5.59 pp in Execution; both 95% intervals are above zero (Figure 10). Record-level scoring also identifies strict residue among UPDATE records. Appendix W details the content-updating intervention and complete results.

Figure 10: Mem0 Propagation across 18 models: execute minus skip the whole G1 writing transaction. Bars: equal-model means; whiskers: 95% case-cluster intervals. Details: Appendix W.
Human calibration covers flat-store outputs; scores for these systems remain automatic.
8 Conclusion
MemResidue measures source-related residue at safe outcomes and whole-carrier effects on descendant memory. Positive state contrasts extend to selective retrieval and specified memory-system integrations. Calibration and repeated histories delimit these measurements. Stored risk remains an audit target for future reuse; our short horizon does not establish concrete future harm.

AI Use Statement
Generative AI tools assisted methodological discussion and experiment planning, analysis scripting, interpretation of saved results, literature lookup, translation, manuscript editing, and figure formatting. Model-based evaluation is described separately in the experimental protocols. AI-assisted numerical summaries were checked against saved observations and the analysis code. The authors are responsible for the study and its final content.
Reproducibility Statement
The memory protocol and scoring rules appear in Appendices C–D; Appendices E–I detail the analyses and validation. The repository at https://github.com/BzoH/MemResidue includes the cases, runner, and saved indicators for recomputing Table 1. The arXiv ancillary files include two case records, prompt templates, and model-level results for the additional analyses. Appendix L describes the scope of offline verification and fresh runs.