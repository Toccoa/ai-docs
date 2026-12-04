# 原文存档｜VeriScope: Measuring Verification-Ready Verilog Artifacts

> 来源：arXiv:2612.01356v1（cs.SE）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.01356
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

arXiv:2612.01356v1 [cs.SE] 01 Dec 2026
VeriScope: Measuring Verification-Ready Verilog Artifacts
Wei Zhang Email: zwpride@buaa.edu.cn    Jian Yang    Jiajun Wu    Junhang Cheng    Chufan He   Yihang Lou   Xianglong Liu Affiliation: Beihang University  IQuest Research  Shanghai Jiao Tong University  Peking University*Corresponding author
Abstract
Large language models (LLMs) are increasingly used in hardware-oriented coding workflows, yet open resources for evaluating first-pass RTL beyond execution remain limited. We present VeriScope, an open benchmark and evaluation suite of 568 problems spanning basic combinational gates through module-level designs and a 95-task L4+ top-end slice (92 L4 system tasks plus 3 L5 stress tests). A developer agent receives a natural-language task brief, returns a single RTL draft, and that artifact is evaluated through objective execution plus RTL-level and artifact-level review incorporating waveform and circuit evidence. Across 26 public models plus two 32B calibration baselines, the best systems reach about 84/100 combined score on the full benchmark but drop to the high 70s on L3–L4+. The 60/40 combined leaderboard largely tracks functional execution (Spearman 0.998 with a functional-only ranking), while artifact scores are most useful as a post-simulation screening signal: 29.6% of L3–L4+ simulation-passing submissions receive artifact score below 6 and therefore need additional verification evidence. A 100-sample manual taxonomy of such disagreements finds 70% testbench coverage gaps, 12% real RTL defects, and 18% judge hallucinations (Wilson 95% intervals reported in the analysis), showing that artifact review surfaces both under-tested passes and model defects, but should not be treated as a standalone leaderboard refinement.
1 Introduction
Large language models (LLMs) are now evaluated as code-writing agents on benchmarks such as HumanEval (Chen et al., 2021) and SWE-bench (Jimenez et al., 2023), alongside broader advances in code models (Yang et al., 2026a; Yang et al., 2025b; Hui et al., 2024; Guo et al., 2024). Verilog, the dominant hardware description language (HDL) for digital circuit design, adds a different failure surface: an executable RTL draft can still fail synthesis, lint, waveform inspection, or structural review. In the first-pass agent setting we study, an agent receives a natural-language task brief, produces an RTL draft, and that artifact is immediately compiled, simulated, and inspected before entering downstream verification. What current models can do in this setting, and which generated artifacts warrant further verification rather than only passing bundled tests, remain open questions.
Existing benchmarks leave three aspects of this setting under-tested. (1) Limited scale and diversity. VerilogEval (Liu et al., 2023b) contains 156 problems primarily covering basic combinational and sequential logic. The original RTLLM (Lu et al., 2024) release includes 29 designs (its later v2 release expands to 50). These benchmarks use different task scopes and do not supply the five-level artifact-review protocol studied here. (2) Narrow evaluation metrics. Functional pass/fail is central to many benchmarks, but prior work such as RTLLM also evaluates synthesis and design quality. Our complementary focus is artifact-grounded review: waveform and circuit evidence can expose limited test coverage or structural concerns that a simulation pass alone cannot establish. (3) First-pass artifact setting. We isolate a first-pass regime in which a single draft is executed and inspected before further verification. Unlike iterative compiler-feedback workflows such as AutoChip (Thakur et al., 2023b), this protocol holds generation to one attempt and adds waveform and circuit evidence to post-generation review. We introduce VeriScope (Verilog Scope), an open benchmark and evaluation suite for first-pass Verilog workflows. We use verification-ready narrowly: a draft has enough compile, simulation, RTL, waveform, and schematic evidence to justify downstream verification (formal/regression/lint/synth-QoR), not a guarantee of passing those stages. We make three contributions.
•	• Open hierarchical benchmark: 568 problems across five levels (Table 1); the three-task expert L5 slice is a pilot stress-test sample, merged into L4+ for all quantitative tier claims.

•	• Artifact-aware evaluation as per-problem diagnostic: Icarus execution + RTL-level code judge + vision-language artifact judge over waveforms and Yosys schematics. The 60/40 leaderboard is execution-dominated by design (Spearman 0.998 with functional-only); conditioned on simulation success, the artifact judge flags 29.6% of L3–L4+ submissions as needing additional verification evidence and changes the conditional-quality ordering (qual
cond

{}_{\text{cond}}

, Table 13).

•	• Validation and robustness checks: 26 public models + two 32B calibration baselines, a sharp L3-to-L4+ cliff, artifact quality associated with synthesis/lint outcomes; supported by 320-artifact three-expert re-annotation, two additional VLM judges (Qwen3-VL (Bai et al., 2025) and Gemma-3-27B-IT (Gemma Team, 2025)), score-stream/cap ablations, Yosys/Verilator checks on 5,299 sim-passing artifacts, and a 100-sample taxonomy (70/12/18% coverage-gap/defect/hallucination).

Figure 1: VeriScope framework. Steps 1–4 construct validated bundles from Verilog seeds via reference, expert, and agent-based checks; Step 5 evaluates generated RTL through execution, multi-modal evidence, and score aggregation.
2 VeriScope: Open Benchmark Design
Dataset Construction. All 568 problems are curated by experienced hardware engineers covering the standard digital-design curriculum, from logic gates to graduate-level processor architecture. L1/L2 bundles include statements rewritten from HDLBits (HDLBits, 2024) and other public seed materials (used only as prompt-level scaffolding; reference RTL and testbenches are re-authored), while all L3–L5 system-level bundles are authored from scratch against an internal curriculum. Steps 1 through 4 in Figure 1 trace the pipeline; every bundle is validated by replaying its reference RTL against the testbench (568/568) in Agent Harbor, our deployment-style harness. Figure 2 shows complexity growing structurally with level in prompt length, interface surface, and artifact size.

Figure 2: Benchmark complexity grows structurally with difficulty level: median spec length (cl100k_base tokens), median port count, and median reference.v/testbench.v line count.
Table 1: Five curation levels of VeriScope, ordered by hardware design complexity.
Level
Name
Representative Problems
L1
Basic Comb.
AND/OR/XOR gates, multiplexers, encoders, adders, and shifters
L2
Sequential
Flip-flops, counters, finite-state machines, shift registers, and sequence detectors
L3
Module
ALUs, register files, FIFOs, CRC blocks, SPI controllers, and AXI-Lite peripherals
L4
System
RISC-V CPUs, caches, DMA engines, interrupt controllers, and bus arbiters
L5
Expert
Dual-core out-of-order SoC, pipelined RISC-V CPU, and minimal SoC integration

Figure 3: Benchmark composition across levels: normalized domain mix (left) and absolute counts (right). Lower levels emphasize logic and sequential blocks; upper levels add memories, interfaces, DSP blocks, and full CPU/SoC designs.
Difficulty Levels and Coverage. Table 1 lists the five curation levels and Figure 3 gives per-level domain mix and counts. Coding style tracks the hierarchy. L1 uses combinational assign, L2 uses clocked always @(posedge clk) with non-blocking assignments, L3 introduces parameterized modules, and L4 and L5 require multi-module system integration. For quantitative reporting we merge the three-task L5 slice into L4+ while retaining the five-level view for benchmark construction.
Comparison with Existing Benchmarks. Table 2 positions VeriScope relative to prior work. Prior work differs in both evaluation unit and protocol: RTL-Repo contains over 4,000 repository-context completion samples, while RTLLM includes design-quality evaluation. VeriScope contributes 568 task bundles with graded difficulty and artifact-level review, rather than claiming the largest sample count.
Table 2: Selected prior evaluation resources. Counts refer to the units listed, not a common difficulty scale.
Resource
Count
Evaluation unit
VerilogEval (Liu et al., 2023b)
HDLBits-based problems
RTLLM (original) (Lu et al., 2024)
RTL design tasks
RTL-Repo (Allam and Shalan, 2024)
>
>
Repository-context samples
AutoChip (Thakur et al., 2023b)
HDLBits prompts/testbenches
VeriScope
Graded task bundles
Problem Format. Each released task is a three-file public bundle: problem.md contains the task brief seen by the model, config.yaml records interface metadata, and testbench.v is the benchmark-side execution harness. During benchmark construction, maintainers also replay a verified reference.v against each harness to confirm 568/568 reference pass; this validation anchor is excluded from the default public dataset, and the model under evaluation never sees the harness or reference RTL (section 3). Figure 12 gives the schema, and Appendix B summarizes the release package and access links.
Case Study Preview. Figure 4 previews Problem 229 (Edge Detector, L3), where the model’s RTL is structurally correct yet the bundled testbench exercises one output path for a full clock cycle and the complementary path only at the edge of the simulation window. The artifact-level inspection surfaces this asymmetric stimulus that an execution-only verdict labels as “PASSED”; we revisit it in section 5 as a representative of the broader coverage-gap pattern documented quantitatively in section 5.
⬇
module edge_detector(
input clk, rst, sig_in,
output rising, falling);
reg sig_prev;
always @(posedge clk, posedge rst)
if (rst) sig_prev <= 1’b0;
else sig_prev <= sig_in;
assign rising = sig_in & ~sig_prev;
assign falling = ~sig_in & sig_prev;
endmodule
(a) Generated RTL module.
(b) Waveform: sig_in holds high for
∼
\sim
10 ns and drops only in the last cycle before $finish, so falling pulses for a single clock while rising is exercised for a full cycle.

(c) Synthesized circuit view. Two symmetric AND-NOT cones fed by the flip-flop sig_prev produce rising and falling; only the rising cone sees sustained activity under the bundled stimulus, while the falling cone toggles for a single clock.
Figure 4: Case study, Problem 229 (Edge Detector, L3). The RTL is correct and passes bundled simulation, but waveform/circuit evidence exposes asymmetric stimulus coverage: falling is exercised only at the simulation boundary. Artifact review flags insufficient verification evidence that execution alone does not expose.
3 Artifact-Aware Evaluation Suite
Functional Execution. In Step 5 of Figure 1, agent receives a task brief and submits a single RTL draft. Agent Harbor compiles the draft with Icarus Verilog (Williams, 2024) against the problem’s released testbench, runs it through vvp, and counts passing cases. All benchmark-side harnesses are prevalidated against maintained reference solutions. The execution score is
S
func
=
⋅
n
pass
n
test
S_{\mathrm{func}}=100\cdot\frac{n_{\mathrm{pass}}}{n_{\mathrm{test}}},
where
n
pass
/
n
test
n_{\mathrm{pass}}/n_{\mathrm{test}}
is the pass ratio, with partial credit for partial specification satisfaction.
RTL-Level Assessment. A code-specialized LLM reviews the submitted RTL on the six dimensions
𝒟
rtl
\mathcal{D}_{\mathrm{rtl}}
in Table 3, assigning per-dimension scores
s
d
rtl
∈
[
]
s^{\mathrm{rtl}}_{d}\in[1,10]
and weights
w
d
rtl
w^{\mathrm{rtl}}_{d}
with
∑
d
w
d
rtl
=
\sum_{d}w^{\mathrm{rtl}}_{d}=1
; the RTL-level score is
S
rtl
=
∑
d
∈
𝒟
rtl
w
d
rtl

s
d
rtl
S_{\mathrm{rtl}}=\sum_{d\in\mathcal{D}_{\mathrm{rtl}}}w^{\mathrm{rtl}}_{d}s^{\mathrm{rtl}}_{d}
. This captures first-pass RTL quality beyond executability, covering logical fidelity, synthesizability, and style issues that would usually be corrected before regression, lint, or synthesis. To stabilize judge behavior, deterministic score caps fire on observable execution outcomes. Compilation failure caps correctness and synthesizability at 3, simulation failure caps correctness at 5, inferred latches cap synthesizability at 5, and sequential blocking assignments cap best-practices at 4.
Artifact-Level Assessment. A vision-language LLM evaluates the RTL together with simulation waveform images and Yosys-produced circuit schematics (Wolf and Glaser, 2013), mirroring how engineers inspect agent-generated designs beyond source alone. Over the four artifact dimensions
𝒟
art
\mathcal{D}_{\mathrm{art}}
in Table 3, with
s
d
art
∈
[
]
s^{\mathrm{art}}_{d}\in[1,10]
and weights
w
d
art
w^{\mathrm{art}}_{d}
summing to one, the artifact-level score is
S
art
=
∑
d
∈
𝒟
art
w
d
art

s
d
art
S_{\mathrm{art}}=\sum_{d\in\mathcal{D}_{\mathrm{art}}}w^{\mathrm{art}}_{d}s^{\mathrm{art}}_{d}
. Analogous caps apply. Compilation failure caps functionality and architecture at 3, and waveform anomalies cap functionality at 5 and waveform analysis at 4.
Final Score. Per-dimension judge scores live in
[
]
[1,10]
, so each weighted-mean overall judge score
S
rtl
S
art
∈
[
]
S_{\mathrm{rtl}},S_{\mathrm{art}}\in[1,10]
. The combined quality component is
S
qual
=

S
rtl
+
S
art
∈
[
]
S_{\mathrm{qual}}=5\,(S_{\mathrm{rtl}}+S_{\mathrm{art}})\in[10,100]
(sum of two judge scores in
[
]
[2,20]
, rescaled by

×
\times 5
); the lower bound of 10 follows directly from the per-dimension floor of 1. The combined benchmark score is
S
comb
=

S
func
+

S
qual
S_{\mathrm{comb}}=0.6\,S_{\mathrm{func}}+0.4\,S_{\mathrm{qual}}
. The 60/40 split prioritizes functional correctness while still surfacing RTL quality, but rankings are stable under any 100/0 to 0/100 split (Spearman

≥
{\geq}\,0.987
, top-5 preserved); we therefore treat
S
comb
S_{\mathrm{comb}}
as a presentational convenience and report
S
func
S_{\mathrm{func}}
and the conditional-quality diagnostic separately in all primary analyses. Because the RTL-level correctness dimension partially overlaps with functional execution, the effective weight on behavioral correctness is about 75%.
Table 3: Judge dimensions and evidence used in RTL-level and artifact-level assessment.
RTL-Level Assessment
Artifact-Level Assessment
Dimension
Weight
Focus
Dimension
Weight
Focus
Correctness
Logic matches specification
Functionality
Meets all requirements
Synthesizability
Clean, synthesizable RTL
Architecture
Design structure quality
Best Practices
Proper HDL coding style
Waveform Analysis
Timing correctness
Code Quality
Structure and modularity
Circuit Structure
Structural soundness
Efficiency
Resource utilization
Evidence
Waveforms and schematics
Readability
Naming and formatting
Execution Context
Compile/sim status
4 Experiments
Models. We evaluate 26 public models from nine organizations plus two open-weight 32B calibration baselines (Table 11). Verilog-32B-Instruct and Verilog-32B-Thinking are calibration baselines, not separate contributions; headline ranking claims refer to the 26 public models. Both are 32B variants of the open-weight IQuest-Coder-V1-40B base (Yang et al., 2026a), use public/open-source and open-model-generated Verilog data, are MinHash-deduplicated against the benchmark test set, and serve only as calibration points. The paper aliases Verilog-32B-Instruct and Verilog-32B-Thinking correspond to the public IndustrialCoder and IndustrialCoder-Thinking releases, respectively, under Apache 2.0; direct links and reproduction scope appear in Appendix B. Task Input. Each run reads problem.md (functional description, module interface, optional I/O examples); models see no testbench, reference RTL, or prior-attempt feedback. Decoding. Greedy (temperature=0), one sample per problem, 32,768-token output budget; no repair, self-consistency, retrieval, or tool calls. Output truncation is rare for capable models (

<
<2\%
for Claude/GLM-5/GPT-5.2/GPT-OSS-120B) but explains part of the bottom-tier collapse (Qwen3.5-0.8B hits the budget on 57% of problems; per-model rates in Appendix C). Judging. The default judge is Kimi-K2.5 (Kimi Team et al., 2026) (temperature 0, max_tokens=32,768) over problem.md, the RTL, and the paired waveform + Yosys schematic; per-dimension scores combine via section 3. Because this judge shares lineage with one evaluated family, we additionally run the full 26-model subset with open-weight Qwen3-VL-235B-A22B-Instruct (Bai et al., 2025) and Gemma-3-27B-IT (Gemma Team, 2025), cross-referenced against a 320-artifact three-expert re-annotation (section 5). Functional testing is judge-independent.

Model
Comb.
95% CI
Claude Sonnet 4.6
[82.9, 86.1]
GLM-5
[82.3, 85.9]
GPT-5.2
[81.9, 85.5]
Gemini 3 Pro Preview
[79.8, 84.1]
GLM-4.7
[79.1, 83.3]
Table 4: 95% bootstrap CIs (10,000 resamples over problem IDs) on combined score for the full-benchmark top-5 public models. Intervals are descriptive; L3–L4+ top-5 differs (see text).
Figure 5: Execution pass rates by model tier.
Table 5: Results on VeriScope. Rows group closed-frontier systems, public models, and open-weight calibration baselines; = undisclosed parameter count. MoE sizes shown as totalAactive (e.g., 480BA35B). Comp./Sim. are pass rates; Functional/Quality/Combined are 0–100 scores.
Model
Size
Comp.
Sim.
Func.
Code J.
LLM J.
Qual.
Comb.
Claude Sonnet 4.6

GPT-5.2

Gemini 3 Pro Preview

Kimi-K2.5
1000B
A
{\mathrm{A}}
32B
Kimi-K2-Instruct
1000B
A
{\mathrm{A}}
32B
Kimi-K2-Thinking
1000B
A
{\mathrm{A}}
32B
GLM-5
744B
A
{\mathrm{A}}
40B
DeepSeek-V3.1-Terminus
685B
A
{\mathrm{A}}
37B
DeepSeek-V3.2
685B
A
{\mathrm{A}}
37B
Qwen3-Coder-480B-A35B-Instruct
480B
A
{\mathrm{A}}
35B
Qwen3.5-397B-A17B
397B
A
{\mathrm{A}}
17B
MiniMax-M2.1
240B
MiniMax-M2.5
230B
A
{\mathrm{A}}
10B
GLM-4.7
179B
GPT-OSS-120B
120B
Qwen3-Coder-Next
80B
A
{\mathrm{A}}
3B
Qwen3-Next-80B-A3B-Instruct
80B
A
{\mathrm{A}}
3B
Qwen3-Next-80B-A3B-Thinking
80B
A
{\mathrm{A}}
3B
Seed-OSS-36B
36B
Qwen3-Coder-30B-A3B-Instruct
30B
A
{\mathrm{A}}
3B
Qwen3.5-27B
27B
GPT-OSS-20B
20B
Qwen3.5-9B
9B
Qwen3.5-4B
4B
Qwen3.5-2B
2B
Qwen3.5-0.8B
0.8B
Verilog-32B-Instruct
32B
Verilog-32B-Thinking
32B
Figure 6: Combined scores by tier for the top 8 models, with score distributions across all 28 at each tier. L4 and L5 are shown separately here; primary robustness analyses merge them as L4+.

Figure 7: Per-model combined scores (0–100) across all five tiers for 28 models, with columns sorted by overall score. L5 has only three tasks and is shown separately for completeness; primary robustness analyses merge it into L4+.
Results. Table 5 reports the full 568-problem ranking (26 public models plus two calibration-only 32B baselines; Qwen3-Next-80B-A3B-Thinking is scored on 567 after one timeout). Because 367 L1/L2 problems are textbook-style and L5 has only three tasks, we treat the 201-problem L3 to L4+ aggregate (with L4+ merging 92 L4 system tasks and 3 L5 stress tests into a 95-task top-end slice) as the primary robustness view. Overall Ranking. We report two complementary top-5 views. The full-benchmark top-5 (Table 4) is Claude Sonnet 4.6 (84.5), GLM-5 (84.1), GPT-5.2 (83.7), Gemini 3 Pro Preview (82.0), and GLM-4.7 (81.3), with the leading three clustered near 84 and small gaps relative to bootstrap uncertainty. The L3–L4+ top-5 is GLM-5 (78.1), Claude Sonnet 4.6 (77.9), GPT-5.2 (76.3), GLM-4.7 (71.8), and Gemini 3 Pro Preview (71.4); relative to the full-benchmark view, harder tiers change the ordering inside the top group. An equal-weight L1 through L4+ macro-average preserves this top-5 at Spearman 0.993. Execution and Quality Gaps. Figure 5 shows that compilation pass rates remain above simulation pass rates across tiers (94/81 for top-5, 89/74 for mid-10, and 39/30 for bottom-5), while top-10 code-quality scores still lag functional scores (69 to 75 vs. 82 to 92). Working code therefore remains short of strong RTL style. Difficulty Cliff. Figure 6 shows top models holding the 85 to 91 band through L1 and L2, declining at L3 (73 to 86), and dropping sharply at L4+ (54 to 71). In this benchmark, the largest drop occurs between module-level and system-level design, with the top-8 spread widening from 4 points at L1 to nearly 18 at L4+. Figure 7 shows the same cliff column-wide across all 28 models (full numbers in Table 12). A few models score higher on L2 than L1, likely because sequential templates such as always @(posedge clk) are well represented in training data. Small Models. Smaller models stay below the useful threshold. Qwen3.5-0.8B compiles only 3.7% of problems with functional score 1.4.
5 Analysis
Figure 8: Code Judge vs. LLM Judge scores across all 28 models. Pearson
r
>
r>0.99
Code Quality. Figure 8 compares the two judge scores: the Code Judge is more lenient than the LLM Judge (avg. gap 5.4 pts) but the two correlate strongly at model (
r
>
r>0.99
) and problem level (
r
=
r=0.93
, 15,771 pairs). Among 10,280 sim-passing cases, 1,187 (11.6%) still receive an artifact score

≥
\geq 2
below code-judge, with mean waveform-analysis score 2.9 vs. 7.3 overall—visual inspection surfaces timing/structural mismatches code-only review misses.
Judge Validation. Because Kimi-K2.5 belongs to an evaluated family, we check expert agreement and three-judge stability. We sample 80 problems across five levels
×
\times
four representative models (Claude Sonnet 4.6, GPT-5.2, Qwen3-Coder-480B-A35B-Instruct, Qwen3.5-27B); three hardware engineers score the resulting 320 artifacts with the same rubric. Krippendorff’s
α
ordinal
=
\alpha_{\text{ordinal}}=0.92
; Kimi-K2.5 tracks expert consensus at
ρ
=
\rho=0.84
. Re-running the benchmark with two additional VLM judges—Qwen3-VL-235B-A22B-Instruct (Bai et al., 2025) (Alibaba) and Gemma-3-27B-IT (Gemma Team, 2025) (Google)—yields L3–L4+ artifact-mean Spearman
ρ
Kimi,Qwen
=
\rho_{\text{Kimi,Qwen}}{=}0.92
ρ
Kimi,Gemma
=
\rho_{\text{Kimi,Gemma}}{=}0.73
ρ
Qwen,Gemma
=
\rho_{\text{Qwen,Gemma}}{=}0.60
(n=26). The first two correlations are strong and the Qwen–Gemma comparison is moderate, so we use them as evidence for top-tier robustness rather than exact rank agreement. The common-set bootstrap analysis for the default Kimi judge uses 290 problems (Table 14); it is distinct from the per-judge available-response analysis and is not a 290/272-problem matched comparison. Gemma does not favor Gemini-3 Pro Preview (Gemma ranks Gemini #4 vs. Kimi’s #3). For the selected models in Table 6, L3–L4+ qual

cond
{}_{\text{cond}}
agrees within

≤
\leq 0.5
on a 10-pt scale. Per-judge valid-score sim-passing denominators differ (Kimi
n
=
n{=}2155
, Gemma
n
=
n{=}2177
, Qwen
n
=
n{=}958
). The cross-judge loader excludes errors, missing/zero scores, and scores outside [1,10]; the original diagnostic-mass analysis below excludes errors and missing/zero scores and reports
n
=
n{=}2206
. These aggregates use different filters and are not paired estimates; endpoint dropouts further limit comparison.
Table 6: L3–L4+ qual

cond
{}_{\text{cond}}
(mean artifact score on sim-passing submissions, 1–10 scale) for selected top/family models under three VLM judges. Range = max
−
min across judges; this subset illustrates the scale of cross-judge variation and is not a formal all-model rank test.
Model
Kimi-K2.5 (Moonshot)
Qwen3-VL (Alibaba)
Gemma-3-27B (Google)
Range
Kimi-K2.5
Kimi-K2-Instruct
Kimi-K2-Thinking
Claude Sonnet 4.6
GLM-5
GPT-5.2
Table 7: Artifact-quality robustness checks: stable high-quality cluster; uncertain within-cluster ranks.
Check
Key evidence
Conclusion
Human re-annotation
3 experts / 320 artifacts;
α
ordinal
=
\alpha_{\text{ordinal}}{=}0.92
; expert–Kimi
ρ
=
\rho{=}0.84
Reproducible rubric
Judge triangulation
Kimi/Qwen/Gemma:
ρ
=
/
/
\rho{=}0.92/0.73/0.60
; Kimi/Gemma top-10 identical
Stable top group
Score ablation
Top-5 Spearman vs. default: code-only 0.995; artifact-only 0.998
Not score-stream fragile
Backend checks
5,299 sim-pass; synth 95.1/100.0%; lint 61.4/89.8%; Fisher
p
<
−
p{<}10^{-11}
Tracks backend hygiene
Table 8: Spearman
ρ
\rho
vs. the default 60/40 functional/quality split across alternative weightings, over all 26 public models.
Weight
ρ
\rho
Top-5
100/0 (func only)
same
80/20
same
70/30
same
60/40 (default)
same
50/50
same
40/60
same
0/100 (qual only)
same
Ranking Robustness. Recomputing combined scores with code-only or artifact-only quality preserves the top-5 at Spearman 0.995/0.998 vs. default; Table 8 extends this to seven splits from 100/0 to 0/100, with
ρ
≥
\rho\geq 0.987
and unchanged top-5 in every case. Removing the per-dimension caps of section 3 also leaves the combined leaderboard unchanged (
ρ
=
\rho=1.000
, top-5 stable) and the L4+ qual

cond
{}_{\text{cond}}
ranking near-invariant (
ρ
=
\rho=0.996
, one adjacent swap inside top-15). The

<
<6
threshold is an empirical screening cutoff, not a correctness guarantee implied by the per-dimension caps. For example, functionality

≤
\leq 5
and waveform

≤
\leq 4
still permit an aggregate of 6.8 when the other dimensions score 10. We therefore report threshold sensitivity (Figure 11) rather than treating 6 as a structural boundary. Across 5,299 sim-passing artifacts, backend checks are consistent with the artifact-quality trend: low-quality artifacts (artifact

≤
\leq 5
, gap

≥
\geq 2
) are less likely than high-quality artifacts (artifact

≥
\geq 8.5
, gap

<
<1
) to pass Yosys synthesis (95.1% vs. 100.0%) and Verilator lint-clean (61.4% vs. 89.8%; 28.4-pp gap), Fisher-exact
p
<
−
p<10^{-11}
, monotone across intermediate thresholds. We treat these as backend-correlated checks because the artifact judge also sees Yosys schematics.
Figure 9: Per-tier qual

cond
{}_{\text{cond}}
, top-8 public models. Gemini 3 Pro holds L4+ rank 1.
Conditional Quality Ranking. The leaderboard-level robustness above is a property of the execution-dominated 60/40 score; it is not a claim that the artifact judge is rank-discriminative on top of execution. Diagnostic value surfaces when the artifact judge is conditioned on simulation success: among 2,206 L3–L4+ sim-passing submissions, 29.6% (653) receive an artifact score below 6 under the default Kimi-K2.5 judge (22.8% / 25.8% under Gemma / Qwen at calibrated thresholds), flagging one in three complex submissions as needing additional verification evidence. Ranking by mean artifact score restricted to sim-passing submissions (qual

cond
{}_{\text{cond}}
, full table in Table 13) reorders the high-performing group (Spearman
ρ
⁡
func
qual
cond
=
\rho(\textsc{func},\textsc{qual}_{\text{cond}})=0.37
full,
on L3–L4+; Gemini 3 Pro Preview rises from rank 4 to 2; Figure 9 visualizes the per-tier cliff). On a sample-bias-controlled common 290-problem set where the top-10 functional models all pass simulation, bootstrap 95% rank CIs overlap for the top-9 positions while Qwen3-Coder-480B-A35B-Instruct remains below that cluster; we therefore interpret qual

cond
{}_{\text{cond}}
as identifying a broad high-quality cluster, not as resolving within-cluster order.
Disagreement Subset Taxonomy. On a stratified sample of 100 L3–L4+ disagreement cases (50 per tier; artifact

≥
\geq 2
below code-judge, sim-passing), we replayed each artifact against its bundled reference.v: 70% testbench coverage gaps (the Edge Detector pattern at scale; 84% at L4+), 12% real RTL defects, and 18% judge hallucinations (Wilson 95% intervals: 60.4–78.1%, 7.0–19.8%, and 11.7–26.7%, respectively). Coverage gaps mean the simulation pass is insufficient evidence rather than proof that the RTL is wrong; real RTL defects are model failures; hallucinations are false positives. The artifact judge is therefore best read as a review-targeting signal that execution-only evaluation lacks, with an 18% hallucination share among these selected disagreements; this is not a population false-positive rate.
Table 9: Execution outcomes from the released per-model pass rates, weighted by evaluated task count. Groups are ranks 1–5, 6–15, and the bottom five of all 28 models by combined score; rounding may affect totals.
Error Stage
Top-5
Mid-10
Bot-5
Compilation failure
Compiled, not full pass
Full simulation pass
Error Analysis. Table 9 separates compilation failures, compiled outputs without a full simulation pass, and full passes. For the top five, 6.5% fail compilation and 12.7% compile without a full pass. This partition uses the same released pass rates as the main table and does not infer a partial/full-failure split from aggregate data.
Table 10: Scaling behavior in Qwen3.5.
Model
Compile%
Func.
Combined
Qwen3.5-0.8B
Qwen3.5-2B
Qwen3.5-4B
Qwen3.5-9B
Qwen3.5-27B
Qwen3.5-397B-A17B
Instruct vs. Thinking. Under one-shot greedy decoding, Instruct beats Thinking on all three matched pairs (Kimi-K2 78.4/74.7, Verilog-32B 76.8/73.4, Qwen3-Next-80B-A3B 71.2/69.6); chain-of-thought is likely more beneficial under multi-sample or tool-use protocols.
Model Scaling. The Qwen3.5 series (Table 10) shows a capability threshold near 2B and a non-linear 9B-to-27B jump; MoE 397B-A17B trails the 27B dense model by 2.7 points, cautioning against reading total parameters as a proxy for artifact readiness.
6 Related Work
Code Generation Benchmarks. HumanEval (Chen et al., 2021), MBPP (Austin et al., 2021), BigCodeBench (Zhuo et al., 2024), and SWE-bench (Jimenez et al., 2023) have driven LLM code-gen evaluation, but focus on software (primarily Python) and do not address HDL-specific challenges. Recent evaluations broaden this space to multilingual debugging, repository-level reflection, diagram-grounded programming, and visual game development (Liu et al., 2026; Zhang et al., 2025a; Chai et al., 2026; Zhang et al., 2026).
Verilog and HDL Benchmarks. VerilogEval (Liu et al., 2023b) (156 problems, pass/fail), RTLLM (Lu et al., 2024) (29 original RTL designs), VGen (Thakur et al., 2023a), VeriGen (Thakur et al., 2024), HDLBits (HDLBits, 2024), RTL-Repo (Allam and Shalan, 2024), AutoChip (Thakur et al., 2023b), and OriGen (Cui et al., 2024) cover HDL generation and project-level RTL tasks under varied evaluation protocols. VeriScope focuses on verification readiness by combining execution with RTL-level and artifact-level review. Recent foundation models also target repository-scale and industrial code intelligence, including hardware-oriented scenarios (Yang et al., 2026a; Yang et al., 2026b).
LLM-as-Judge. LLM-as-judge methods evaluate generated responses using model-based assessments, with studies of judge reliability and evaluation biases (Zheng et al., 2023; Dubois et al., 2024). We extend the paradigm to hardware code with domain-specific criteria (synthesizability, HDL coding practices) and multi-modal analysis of simulation artifacts. Adjacent agentic evaluations study executable terminal trajectories, robust function calling, multi-agent diagnosis, and execution-verified data reasoning (Wu et al., 2026; Zhang et al., 2025b; Zhang et al., 2024; Yang et al., 2025a); our focus is verification-ready HDL artifacts.
LLMs for Hardware Design. ChipNeMo (Liu et al., 2023a) and RTLCoder (Liu et al., 2024b) adapt or fine-tune LLMs for chip-design workflows; VeriScope complements them with an evaluation protocol combining execution, RTL review, waveform evidence, and schematic evidence.
7 Conclusion
We release VeriScope, a 568-problem hierarchical Verilog benchmark with artifact-aware evaluation. The 60/40 leaderboard is execution-dominated; after simulation passes, the artifact judge flags 29.6% of L3–L4+ submissions as needing additional verification evidence, shifting evaluation from runnability alone to review-targeted RTL evidence.
Acknowledgments
This work was supported by the National Natural Science Foundation of China (62525601), the Fundamental Research Funds for the Central University (Grant No.GW2025-19) and supported by State Key Laboratory of Complex & Critical Software Environment(Grant No. SKLCCSE-2025ZX-26).