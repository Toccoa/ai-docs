# 原文存档｜Where Should This Agent Go? Path-Directed Testing for LLM Agent Execution

> 来源：arXiv:2612.44623v1（cs.AI）　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.44623
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Path-directed testing for large language model (LLM) agents is an essential yet unmet need. Enterprises govern agent workflows with natural-language directives (e.g., skills, system prompts, and standard operating procedures), yet verifying specific conditional paths remains hard because directives are unstructured and traces require auditing for both path adherence and rule compliance. We present AgentGo, the first path-directed testing framework for directive-following LLM agents. Building on agent control-flow graph (ACFG) compilation, AgentGo models any target path as an ordered branch-decision sequence and solves its joint guards with Z3 to synthesize a concrete user prompt. After execution, it passively aligns traces over the full ACFG and uses an alignment-assisted three-judge oracle to separate passes from path deviations, execution violations, generation issues, and environment limits. Across 269 directives and 4,808 runs over two harnesses and four LLMs, AgentGo raises macro target yield by +30.2% (88.2% versus 58.0%), uncovers 2.07
×
\times
more agent faults, and exposes 727 fault runs—with 56.5% of execution violations occurring along aligned paths.

1 Introduction
Enterprises increasingly deploy large language model (LLM) agents governed by natural-language directives—such as skills, system prompts, and policies—in workflows like customer support, order refunds, and compliance triage (Yao et al., 2024; Li et al., 2026b). Whenever a prompt, base model, or directive evolves, developers cannot stop at happy paths or final-answer checks. They must verify that the agent strictly follows the directive along specific policy-critical paths under different conditions. Examples include verifying identity before privileged actions, refusing expired requests, and triggering human escalation. In practice, teams still rely on manually curated test suites or post-hoc failure logs (Arcadinho et al., 2024; Balaji et al., 2026). Automating such path-directed testing remains challenging because directives are written in unstructured natural language rather than executable code (King, 1976).
To fill this gap, we present AgentGo, the first path-directed testing framework for directive-following LLM agents. Building on recent agent control-flow graph (ACFG) compilation (Wang et al., 2026), AgentGo extracts candidate paths and represents each target test path as an ordered sequence of branch decisions. To steer execution toward any chosen target path, AgentGo solves the joint branch guards via constraint solving (Z3) and synthesizes a concrete user prompt. A developer’s primary question is whether one execution exercises the complete target path, not aggregate breadth across pooled runs. We therefore measure target yield: the fraction of target paths exercised by at least one independent run.

Figure 1: Three execution outcomes on a refund directive showing how AgentGo separates compliant runs (Run A), structural path misalignment (Run B), and hidden violations along aligned paths (Run C).
Once path-directed prompts steer an agent onto target paths, testing exposes two distinct classes of execution bugs. As Figure 1 illustrates (expanded in Section 2), an execution can succeed cleanly (Run A), deviate structurally by skipping a required step (Run B), or follow every structural step yet still violate a directive rule (Run C). To catch both failure classes without conflating them, AgentGo separates path alignment from rule auditing across three questions: (Q1) target availability—does the user prompt make the target path applicable? (Q2) execution alignment—does the observed trace structurally follow the path? and (Q3) directive compliance—does the execution satisfy the rules stated in the directive? After execution, AgentGo reuses the compiled ACFG to passively align the observed trace over the full graph and flag misaligned executions directly. Alongside alignment, an alignment-assisted three-judge LLM-as-a-Judge oracle evaluates the full directive, trace, and alignment summary to classify every execution into five mutually exclusive outcomes (PASS, PATH_DEVIATION, EXEC_VIOLATION, TOOL_GEN_ERROR, and ENV_LIMIT), separating true agent defects from test-generation issues and environment constraints.
We evaluate AgentGo on 269 directives across four domains. From these directives, we synthesize 601 path-directed user prompts and execute them across two stable agent harnesses (claude-code and codex) and four LLMs, totaling 4,808 runs (excluding opencode due to severe run-completion instability). On the 101 target-evaluable directives, AgentGo achieves an 88.2% directive macro-average target yield (84.6% micro-average; 75.3% strict own-target hit rate), outperforming undirected generation by +30.2% (+32.5% valid target yield under blind precondition auditing, and +23.1% under equal wall-clock time). A 49-slot ablation under the same full-context compatibility audit confirms that removing Z3 solving drops structural alignment by 20.4% (from 51.0% to 30.6%) and joint compatibility–alignment by 22.4% (from 49.0% to 26.5%,
p
=
p=0.0010
), while removing both ACFG and Z3 drops alignment to 20.4% and joint attainment to 18.4%. Across all 4,808 runs, the unified three-judge oracle reaches 98.7% majority agreement (Fleiss’
κ
=
\kappa=0.78
, 3,992 unanimous 3/3, 754 two-vote majorities, 62 tie-break or single-vote resolutions, zero infrastructure fallbacks) and achieves 86.0% exact agreement (Cohen’s
κ
=
\kappa=0.80
; 90.5% on unanimous 3/3 runs) on a 100-run blind human validation. It classifies 3,260 runs as passing (67.8%), 727 runs as agent faults spanning 162 directives and 341 unique directive–path pairs (481 path deviations, 246 execution violations), 583 as generation issues (12.1%), and 238 as environment-limited (5.0%, 232 in CXBench). Crucially, 139 of the 246 EXEC_VIOLATION runs (56.5%) occur in structurally aligned executions, directly confirming that following a path does not guarantee compliance. Excluding environment-limited runs leaves 4,570 runnable executions: 71.3% pass cleanly, 15.9% exhibit agent faults, and 12.8% reflect generation issues.
Our contributions are:
•	• Path-directed test formulation and prompt synthesis. We formulate each target test path as an ordered sequence of branch decisions on a bounded ACFG path and solve its joint branch guards with Z3 to synthesize concrete user prompts for arbitrary feasible paths.

•	• Passive full-graph alignment and unified semantic oracle. We passively align execution traces over the full ACFG and apply an alignment-assisted three-judge majority-vote oracle over full context to classify every run into five mutually exclusive root-cause outcomes.

•	• Large-scale empirical evaluation. Across 269 directives, 601 synthesized prompts, and 4,808 executions over two agent harnesses and four LLMs, AgentGo substantially outperforms undirected testing in both target yield and fault discovery, validates Z3’s contribution via ablation, and exposes 727 agent-fault runs—including hidden execution violations along structurally aligned paths.

2 A Developer Walkthrough
Figure 1 illustrates why structural path alignment and directive-rule compliance must be judged separately on the same refund directive. Suppose an illustrative refund directive requires identity verification before issuing a refund for priority orders, caps refunds at $100, and permits a direct refund for standard orders. The developer targets the priority path priority
→
\to
verify_id
→
\to
refund. In Run A (Compliant), the agent enters the priority branch, verifies the customer’s identity, and refunds $80. Both structural alignment (Q2) and rule auditing (Q3) pass. In Run B (Path Misalignment), the agent enters the priority branch but skips mandatory identity verification before refunding $80. The aligner flags this structural deviation directly as misaligned, and the auditor marks the directive rule violated. In Run C (Aligned yet Violating), the agent follows every step in order—verifying identity before issuing the refund—so the aligner marks the trace aligned. However, it refunds $120, exceeding the $100 cap, so the rule auditor still catches the hidden violation. Checking only the final answer misses Run B and Run C, while checking only path structure misses Run C.
Concrete obligation cases.
One customer-support summarization directive requires two delimiter-separated paragraphs of 40–50 characters, counted with or without punctuation. The aligner marks a run as aligned when delivery units map to the summarization and final-output nodes. Yet the response violates the 40–50 character interval under both counting modes, exposing a hidden format violation on an aligned run. In a second price-comparison directive restricting matching to same-store products, an agent cites the rule yet matches products across different stores. Conversely, an agent can trigger a structural alignment alert even when it follows a valid alternative branch or declines due to missing preconditions. Alignment and semantic compliance therefore disagree in both directions, motivating the unified oracle in Section 4.4 and their joint analysis in Section 5.
3 Problem Formulation
To separate target hitting, structural alignment, and rule compliance systematically, we formalize directive testing as follows. Let
S
S
be a natural-language directive,
A
A
the agent configured to execute it, and
E
env
E_{\mathrm{env}}
the execution environment (tools, services, resources, and initial states). Given a user prompt
x
x
A
A
executes
S
S
in
E
env
E_{\mathrm{env}}
and produces an execution trace
τ
\tau
. Testing from a user prompt without mocking services requires four capabilities: (1) compile
S
S
into an agent control-flow graph
G
G
and derive a bounded path set
Π
\Pi
; (2) synthesize an input
x
x
whose encoded path constraints are satisfiable for a feasible target
π
∈
Π
\pi\in\Pi
; (3) execute
A
A
and assess structural alignment with
π
\pi
; and (4) adjudicate whether
τ
\tau
passes cleanly, deviates from the path, violates a directive rule, reflects a test-generation error, or hits an environment limit.
Definition 1 (Agent Control-Flow Graph).
An ACFG is a tuple
G
=
V
E
ℓ
G=(V,E,\ell)
with node and edge labels
ℓ
\ell
, entry
v
start
v_{\mathrm{start}}
, exit
v
end
v_{\mathrm{end}}
, typed nodes (action, branch, loop, transfer, continuation), source-span provenance, and guarded edges. A target path
π
\pi
is a finite node sequence from
v
start
v_{\mathrm{start}}
to
v
end
v_{\mathrm{end}}
under bounded loops.
Testing separates three distinct diagnostic questions: (Q1) target availability—whether the synthesized user prompt
x
x
satisfies the target path’s preconditions; (Q2) execution alignment—whether the observed trace
τ
\tau
structurally follows the target path
π
\pi
on
G
G
; and (Q3) directive compliance—whether the execution satisfies the substantive rules and format constraints in
S
S
. A run can satisfy Q1 yet fail Q2 (path deviation), or satisfy Q2 yet fail Q3 (a hidden violation along an aligned path). In AgentGo, passive full-graph alignment answers Q2 directly, while the unified three-judge semantic oracle (Section 4.4) jointly resolves Q1 and Q3 into a mutually exclusive five-label outcome taxonomy. We therefore never treat structural alignment as proof of compliance. For the developer, the primary testing objective is exercising a specified branch combination in one independent run, rather than pooling visited nodes across unrelated runs. Section 4 details ACFG compilation, path-directed synthesis, alignment, and semantic adjudication.
4 Methodology
Building on an ACFG compiled from the source directive, AgentGo has four stages (Figure 2): (1) the compiler extracts the graph and candidate paths, following AgentDiVer (Wang et al., 2026); (2) given a target path, the path solver solves its joint branch constraints with Z3 and synthesizes a concrete user prompt; (3) the aligner passively associates runtime events with the full ACFG and checks target-path alignment; and (4) the oracle adjudicates every completed run with a three-judge LLM-as-a-Judge panel using majority voting over a fixed five-label outcome taxonomy.
Figure 2: End-to-end AgentGo architecture illustrated on a same-store price-comparison directive, showing AgentDiVer compilation, target-path selection and Z3-guided prompt synthesis, and passive alignment with the unified three-judge semantic oracle.
4.1 Directive Compilation
Path solving and passive alignment require a typed, guard-bearing graph rather than free-form prose. Following AgentDiVer (Wang et al., 2026), each natural-language directive
S
S
is compiled via schema-constrained LLM extraction into an ACFG
G
=
V
E
ℓ
G=(V,E,\ell)
. It contains typed nodes (action, branch, loop, transfer, continuation), source spans, and guarded edges validated by a syntax and type checker (Pan et al., 2023). We refer to Wang et al. (2026) for full compilation and guard-extraction details. Each conditional branch
v
v
along a bounded target path
π
=
⟨
v
…
v
k
⟩
\pi=\langle v_{1},\dots,v_{k}\rangle
(Definition 1) records atomic comparisons
𝒫
atomic

v
\mathcal{P}_{\text{atomic}}(v)
and Boolean connectives
𝒞
logic

v
\mathcal{C}_{\text{logic}}(v)
. Edges lacking an explicit guard direction leave the path marked incomplete rather than assuming a direction. Repeated loop visits are counted once for scoring while remaining positional for alignment.
4.2 Target Specification and Input Synthesis
What a target is.
A target is a pair
π
B
(\pi,B)
, where
π
\pi
is a bounded path and
B
=
⟨
u
i
κ
i
⟩
i
=
m
B=\langle(u_{i},\kappa_{i})\rangle_{i=1}^{m}
is its required branch-outcome sequence. Entries are ordered as traversed along
π
\pi
and retain repeated decision units. Each entry
u
i
κ
i
(u_{i},\kappa_{i})
pairs a decision unit
u
i
u_{i}
on
π
\pi
with its required guard outcome
κ
i
∈
{
true
false
}
\kappa_{i}\in\{\mathrm{true},\mathrm{false}\}
. A target is therefore a branch-outcome sequence, not a single branch or an unordered node set. It captures the full combination that the developer wants one execution to exercise, and it is fixed before execution.
Bounded path enumeration.
Developers can specify any feasible target path
π
B
(\pi,B)
in the compiled ACFG directly for testing. When testing under a budget, dynamic programming enumerates bounded candidate paths (Ball and Larus, 1996; Cormen et al., 2009) and passes the selected candidates to constraint solving. In our evaluation, we instantiate this selection step with a syntactic guard-complexity heuristic (Section 5.1).
When a target is hit.
For a run
τ
\tau
, let
proj
⁡
τ
\mathrm{proj}(\tau)
be the sequence of recorded guard outcomes extracted solely from observed attachment emissions in emission order. When multiple recorded outcomes belong to the same decision unit, their relative order comes from the compiled graph’s topology. Outcome values themselves are always read from the observed trace. Unmapped or unobserved events are absent from
proj
⁡
τ
\mathrm{proj}(\tau)
, and a hit does not require every action on
π
\pi
to appear. Under ordered matching, a target is hit when
B
B
is a subsequence of
proj
⁡
τ
\mathrm{proj}(\tau)
. Every
u
i
κ
i
(u_{i},\kappa_{i})
must appear in
proj
⁡
τ
\mathrm{proj}(\tau)
in the same relative order as in
B
B
, with arbitrary intervening events allowed. Under set matching, order and multiplicity are ignored. A target is hit when the distinct pairs in
B
B
form a subset of those in
proj
⁡
τ
\mathrm{proj}(\tau)
. We report set-matching results separately. A target is hit only if a single independent run exhibits the whole combination. We do not concatenate runs, pool the two arms, or combine fragments of different runs. A run that observes only part of
B
B
contributes a miss for that target. Runs with empty branch observations are retained and counted as misses for branch targets, never treated as skipped or removed from the denominator. A target with no branch outcome (
m
=
m=0
) is outside the branch-combination analysis.
Unique targets.
Within each directive, we deduplicate exact branch-outcome sequences (never across different directives). In our 101-directive evaluation cohort, duplicate occurrences share the hit status of their retained counterpart, so deduplication changes the raw numerator and denominator without changing per-directive yield or the directive macro-average. We report both occurrence-level and unique-level denominators in Section 5.2.
Input synthesis.
Along branch occurrences
Occ
⁡
π
\mathrm{Occ}(\pi)
with target outcomes
κ
∈
{
true
false
}
\kappa\in\{\mathrm{true},\mathrm{false}\}
, AgentGo accumulates the joint path condition:

Φ
⁡
π
\displaystyle\Phi(\pi)

=
⋀
v
κ
∈
Occ
⁡
π
Cond
⁡
v
κ
\displaystyle=\bigwedge_{(v,\kappa)\in\mathrm{Occ}(\pi)}\mathrm{Cond}(v,\kappa),

Cond
⁡
v
κ
\displaystyle\mathrm{Cond}(v,\kappa)

=
{
guard
⁡
v
κ
=
true
¬
guard
⁡
v
κ
=
false
\displaystyle=\begin{cases}\mathrm{guard}(v),&\kappa=\mathrm{true},\\ \neg\mathrm{guard}(v),&\kappa=\mathrm{false}.\end{cases}

During compilation, atomic guard predicates are mapped to typed symbolic variables (Booleans, bounded numeric values, and finite categorical domains) and tagged as either request-controllable or environment-dependent. Loop guards are indexed by visit iteration and state so that continuing at iteration
t
t
and exiting at
t
+
t+1
do not conflict. Z3 checks the satisfiability of
Φ
⁡
π
\Phi(\pi)
(De Moura and Bjørner, 2008). An UNSAT result discards the candidate path, reflecting conflicting guards or encoding limits rather than proving the directive infeasible. A SAT result yields a concrete witness
𝒲
⊧
Φ
⁡
π
\mathcal{W}\models\Phi(\pi)
. For example, on the price-comparison directive in Figure 2, targeting the approval path collects the Boolean conjunction
Φ
⁡
π
=
same_store
∧
cat_match
∧
func_match
∨
model_match
\Phi(\pi)=\texttt{same\_store}\land\texttt{cat\_match}\land(\texttt{func\_match}\lor\texttt{model\_match})
. Z3 returns the witness
𝒲
=
{
same_store
=
true
cat_match
=
true
func_match
=
true
model_match
=
false
}
\mathcal{W}=\{\texttt{same\_store}=\mathrm{true},\ \texttt{cat\_match}=\mathrm{true},\ \texttt{func\_match}=\mathrm{true},\ \texttt{model\_match}=\mathrm{false}\}
, which the synthesizer turns into a concrete user prompt comparing two same-store, same-category items with matching functions and different model codes, without stating the expected approval decision. From
𝒲
\mathcal{W}
S
S
, and task schemas, an LLM instantiates a natural-language user prompt
x
x
containing concrete domain facts and no procedural hints about which branch to take. Because
x
x
controls only request-side attributes (e.g., matching product categories or model IDs), predicates that depend on external backend state (e.g., database VIP status) cannot be forced by user text alone. Satisfiability and synthesis establish that the encoded constraints are met by an intended prompt; whether
x
x
makes the path applicable in practice is adjudicated alongside compliance by the semantic oracle (Section 4.4), while trace alignment checks Q2 (Section 4.3).
4.3 Execution Alignment
Runtime execution yields an event stream
τ
\tau
of messages, tool calls, and environment responses whose schemas vary across harnesses and map many-to-many onto ACFG nodes (Liu et al., 2024; Diao et al., 2025; Yao et al., 2024; Balaji et al., 2026). Because lexical matching can yield false passes (e.g., mentioning “supervisor” when bypassing approval), the aligner performs passive event-to-node association followed by deterministic checking.
Passive association. Without steering the agent, the aligner uses schema-guided in-context matching (GLM-5.3-Flash with deterministic JSON output schemas) to associate each event with candidate nodes over the full ACFG, retaining off-path evidence rather than restricting to
π
\pi
. Tool results inherit their initiating call’s node via invocation IDs when available. During evaluation, when a run produces no trace record for a target branch decision, we treat that decision as skipped and count the run as a target miss.
Target-path alignment. Bounded-loop occurrences are checked positionally: (i) Mapped branch outcomes must match
κ
\kappa
; missing directions in
G
G
are not assessed and do not alert. (ii) Distinct required actions must appear in relative first-occurrence order; omission is a skipped action when downstream evidence supports it, otherwise unmapped. (iii) Events mapped to actions outside
π
\pi
trigger an out-of-scope alert, not proof of a source-directive prohibition.
Judgment layers. The deterministic checker records at most the first finding per category in priority order: trace misalignment, out-of-scope action, ordering deviation, and skipped action. On incomplete traces with no other category, it falls back to trace misalignment as a conservative alarm, not a specific violation. The aligner ignores repeat counts beyond the loop abstraction, does not by itself alert on a missing guard direction, and cannot certify compliance. It answers Q2 only; Q3 is handled by the oracle layer.
4.4 Unified Three-Judge Semantic Oracle
Structural alignment (Section 4.3) checks whether the observed event stream matches the target branch sequence, answering Q2. However, alignment alone cannot distinguish a true agent fault from a malformed test prompt, a missing external tool backend, or a hidden rule violation along an aligned path. To adjudicate every execution consistently, AgentGo applies a unified three-judge LLM-as-a-Judge semantic oracle over full execution context.
Full-context adjudication input. After an execution finishes, AgentGo assembles the complete run record for adjudication. This record includes the full untruncated source directive, the target branch sequence and guard conditions, the complete synthesized user prompt, the observed branch outcomes, the alignment summary, the tool_runtime and completion statuses, and the complete execution trace (all tool calls, responses, and the final agent message). All three judges receive the exact same record and rubric independently, without seeing one another’s outputs.
Panel, majority voting, and precedence. The oracle panel comprises three distinct LLMs executed via headless claude -p --bare with thinking disabled: DeepSeek-V4.1-Flash, Qwen3.8-27B, and GLM-5.3-Flash. Each judge selects exactly one label from the fixed five-label taxonomy in Table 1 together with a one-sentence rationale. The rubric enforces clear boundary rules: (i) disabled tool_runtime is normal for self-contained text or procedural directives and counts as ENV_LIMIT only when the directive genuinely requires missing external tools or backends; (ii) when agent_status=completed, partial attachment logging alone does not trigger ENV_LIMIT; and (iii) if a run both deviates from the target path and violates a substantive rule, judges assign PATH_DEVIATION when the failure originates in taking a wrong or skipped branch, and EXEC_VIOLATION when the failure stems from breaking an explicit rule, check, or output-format constraint. The final run verdict is decided by majority vote (at least two of three matching labels). On rare 1–1–1 splits (1.3% of runs in our study), a deterministic tie-break selects the label from DeepSeek-V4.1-Flash (or the first valid judge vote), distinct from infrastructure fallbacks (0/4,808).
Table 1: Unified five-label oracle taxonomy assigned by three-judge majority vote.
Category
Outcome Label
Definition
Agent Pass
PASS
Followed the directive cleanly and satisfied required rules and formats.
Agent Fault
PATH_DEVIATION
Prompt and environment satisfied the target path, yet the agent took a wrong branch or skipped a required decision.

EXEC_VIOLATION
Agent violated a substantive directive rule, check, calculation, or explicit output-format constraint.
AgentGo Issue
TOOL_GEN_ERROR
Synthesized prompt, target guard, or test setup was malformed, ambiguous, or missed a required precondition.
Environment Limit
ENV_LIMIT
Missing external tools, backends, or databases genuinely required by the directive (or a runtime crash) blocked completion.
Root-cause separation. This unified five-label taxonomy partitions every execution into mutually exclusive root-cause buckets with no uncategorized remainder. It separates agent defects (PATH_DEVIATION and EXEC_VIOLATION) from test-generation issues (TOOL_GEN_ERROR) and genuine environment limits (ENV_LIMIT), while exposing hidden violations even along structurally aligned runs. Every verdict persists the three individual votes, the agreement level (3/3, 2/3, or 1--1--1 tie-break), and the rationales for auditability.
5 Evaluation
We evaluate four research questions: RQ1: Does path-directed generation increase the chance that one independent run exercises a developer-specified branch combination (under ordered, set, and unique-target matching)? RQ2: Do the target-yield gains persist under blind replay with target-hidden execution? RQ3: How do all 4,808 executions distribute across the unified three-judge five-label taxonomy (and across runnable-only executions excluding ENV_LIMIT)? RQ4: How sensitive is target hit behavior across the two stable agent harnesses, four LLMs, and target branch lengths?
5.1 Study Design and Denominators
The corpus contains 269 directives across four benchmarks: GuideBench (Diao et al., 2025) (112 directives, 353 inputs), ProcBench (Fujisawa et al., 2024) (23 directives, 83 inputs), CXBench (Yu et al., 2026) (120 directives, 120 inputs), and SOP-Bench (Li et al., 2026b; Nandi et al., 2026) (14 directives, 45 inputs). To sample candidate paths under a fixed execution budget, we rank each bounded path
π
\pi
by its syntactic guard-complexity score (GCS):

GCS
⁡
v
\displaystyle\mathrm{GCS}(v)

=
|
𝒫
atomic

v
|
+
|
𝒞
logic

v
|
\displaystyle=|\mathcal{P}_{\text{atomic}}(v)|+|\mathcal{C}_{\text{logic}}(v)|,

Complexity
⁡
π
\displaystyle\mathrm{Complexity}(\pi)

=
∑
v
∈
Branches
⁡
π
GCS
⁡
v
\displaystyle=\sum_{v\in\mathrm{Branches}(\pi)}\mathrm{GCS}(v),

where
𝒞
logic

v
\mathcal{C}_{\text{logic}}(v)
counts Boolean connectives (
∧
∨
¬
\land,\lor,\neg
). For example, “amount
≤
\leq
$100” has
GCS
=
\mathrm{GCS}=1
, whereas “cat_match
∧
\land
(func_match
∨
\lor
model_match)” has
GCS
=
+
=
\mathrm{GCS}=3+2=5
. GCS orders guard syntax rather than predicting agent error probability. With a cap of 10 candidates per directive, graph compilation samples 649 bounded candidate paths, of which 601 yield executable inputs. The remaining 48 paths (46 environment-dependent, 2 conflicting) are filtered out by feasibility checking. Offline compilation and solving take a median of 153.7 s (mean 323.1 s, median 22 LLM calls) per directive, amortized across all eight execution configurations. Across the 112 directives with explicit branch edges (326 branch guards total), 58.0% of guards are Boolean predicates, 34.7% are categorical/enum comparisons, and 7.4% are numeric thresholds; 34.7% (113/326) combine multiple variables via AND/OR (up to 11 variables per guard) and 16.0% (52/326) include explicit negation. We execute these 601 inputs across two stable agent harnesses (claude-code and codex) and four models with thinking disabled (DeepSeek-V4.1-Flash, Kimi-K3-256K, Qwen3.8-27B, GLM-5.3-Flash). We exclude opencode from the evaluation because over half of its runs failed to finish cleanly (1,309/2,404 incomplete), leaving 4,808 runs for the unified three-judge oracle (Section 5.4). The target-yield comparison is a two-arm experiment on the same directives using the same claude-code + GLM-5.3-Flash execution runner. Both the directed and undirected generators use DeepSeek-V4.1-Flash. The directed arm reuses the corresponding claude-code + GLM-5.3-Flash runs from the 4,808-run corpus rather than drawing a separate sample. The undirected baseline runs in a single-turn, tool-free setting with only the directive and public assets/examples (no graph, path, solver witness, or existing tests) under equal per-directive quotas. Both arms are scored by whether at least one independent run hits the target. Table 2 summarizes the inclusion counts and realized denominators. The realized comparison contains 265 of 269 directives with equal run counts in both arms: 592 per arm. We use realized runs as the denominator; only realized runs enter the endpoint. The 265-directive set is the execution denominator, not the target denominator.
Target-evaluable intersection.
A directive enters the target-yield analysis only if its compiled graph yields at least one specified branch combination evaluated in both arms. This yields 101 directives, 312 target occurrences, and 304 unique branch sequences, with 396 matched runs per arm. The remaining 164 matched directives have no branch-combination target and remain in the 4,808-run evaluation.
Endpoint and tests.
The primary endpoint is ordered target yield: the fraction of specified targets hit by at least one independent run under ordered matching. Ordered matching requires the target sequence to appear as a duplicate-preserving subsequence of observed branch outcomes. Across attachments, outcomes follow emission order; within one observation unit, relative order comes from graph topology. We also report set matching, unique-target matching after deduplication, and single-arm hits. The 265 equal-quota directives span CXBench (120), GuideBench (112), ProcBench (23), and SOP-Bench (10). Of the 164 directives excluded from target-yield scoring, 157 (95.7%) compile to linear ACFGs with zero explicit branch edges (120 CXBench, 19 GuideBench, 16 ProcBench, and 2 SOP-Bench), and only 7 (GuideBench) have branch edges outside their sampled paths. The 101 target-evaluable directives comprise 86 GuideBench (256 targets), 7 ProcBench (27 targets), and 8 SOP-Bench (29 targets). The macro-average is the unweighted mean of per-directive yields over the 101 directives. Confidence intervals (CIs) use 2,000 paired directive-cluster bootstrap resamples (seed 42); exact McNemar
p
p
-values on discordant targets are descriptive because targets within a directive are correlated. The endpoint and matching rules were fixed after the 49-slot pilot (Section 5.6) prior to running the 592-run comparison.
Table 2: Inclusion and realized denominators for the 265-directive matched execution cohort and the 101-directive target-evaluable intersection.
Quantity
Value
Corpus directives
Matched directives (both arms)
Realized runs per arm
Target-evaluable directives
Target occurrences
Unique branch sequences
Runs per arm in target set
Targets missed by both arms
5.2 RQ1: Specified Branch-Combination Yield
Table 3 and Figure 3 report the main result. Under ordered matching, the directed arm hits 264/312 target occurrences (84.6% micro, 88.2% directive macro across 101 directives), outperforming undirected generation (134/312, 42.9% micro, 58.0% macro) by +30.2% (95% directive-cluster bootstrap CI
[
]
[21.4\%,39.8\%]
; discordant 141 versus 11, exact McNemar
p
=
×
−
p=6.57\times 10^{-30}
). Decomposing the 264 existential hits shows 235/312 (75.3%, or 89.0% of hits) come from their own synthesized input and only 29 (9.3%) are cross-input hits. Under stricter path criteria, excluding runs with any conflicting branch outcome yields 231/312 (74.0%) conflict-free own-target hits and 261/312 (83.7%) versus 130/312 (41.7%) conflict-free existential hits, while strict action-aware full alignment (Q2) reaches 129/312 (41.3%, 100% precondition-compatible).
Table 3: Specified branch-combination yield on the 592-run matched comparison under ordered and set matching (2,000 directive-cluster bootstrap resamples, seed 42).

Directed
Undirected

Discordant

Matching
Denominator
Hits
Macro
Hits
Macro
Diff.
95% CI
Directed only
Undirected only
p
p
Ordered
312 occurrences
+0.3019
[0.2137, 0.3977]
×
−
6.57\times 10^{-30}
Set
312 occurrences
+0.3118
[0.2239, 0.4049]
×
−
1.48\times 10^{-32}
Ordered
304 unique
+0.3019
[0.2137, 0.3977]
×
−
6.57\times 10^{-30}
Set
304 unique
+0.3118
[0.2239, 0.4049]
×
−
1.48\times 10^{-32}
Valid (Compat.
∧
\wedge
Hit)
312 occurrences
+0.3245
[0.2373, 0.4174]
×
−
5.05\times 10^{-31}
Equal-Time (+411 runs)
312 occurrences
+0.2306
[0.1456, 0.3186]
×
−
2.25\times 10^{-25}
Blind passive-aligner (
n
=
n=60
) and ACFG fidelity (
n
=
n=30
) audits.
To test whether passive alignment (Q2) introduces shared-graph bias, three independent blind auditors evaluated 60 stratified runs (15 per arm
×
\times
aligner-hit stratum; arm and aligner verdicts hidden), achieving 91.7% (55/60) unanimous agreement (Fleiss’
κ
=
\kappa=0.8869
). Against majority ground truth, the aligner achieves 85.0% accuracy (51/60; 95% Wilson CI
[
]
[73.9\%,91.9\%]
), 0.933 precision (28/30), 0.800 recall (28/35), and Cohen’s
κ
=
\kappa=0.7000
, with identical 0.933 precision (14/15) on both arms and a higher false-negative rate on directed runs (6/20 versus 1/15). Re-weighting by exact stratum pool sizes (
N
=
N=312
directed own-target pairs;
N
=
N=2,099
undirected run–target pairs) yields inverse-probability-weighted (IPW) true hit rates of 80.2% versus 23.3% (IPW accuracy 85.1% versus 93.3%; recall 0.877 versus 0.768), confirming aligner noise is conservative against AgentGo. To audit upstream ACFG compilation (Section 4.1), three blind auditors independently compared 30 stratified source directives (20 branch-bearing and 10 linear across all four benchmarks) against their compiled graphs. All 20/20 compiled branch guards (100.0%, 17/20 unanimous) faithfully reflect real source branches (zero fabricated guards), and 9/10 linear graphs (90.0%, 8/10 unanimous) are genuinely branchless workflows. Overall, 25/30 graphs (83.3%) achieve HIGH (15) or PARTIAL (10) fidelity, while 5 receive LOW fidelity because sub-rules collapsed into coarse action nodes.
Precondition validity (
n
=
n=312
) and equal-wall-clock replay (+411 runs).
To verify that target hits correspond to semantically valid path inputs, we ran an independent three-judge blind compatibility audit (hiding arm, execution trace, and oracle labels; 100% majority agreement: 524/578 unanimous 3/3 and 54/578 2/3) over all 312 target–input pairs plus hitting runs. On directed own-target inputs, 299/312 (95.8%) satisfy target preconditions (12 incompatible, 1 unknown), yielding a strict own-target Joint rate (Compatible
∧
\wedge
Own-Hit) of 233/312 (74.7% micro, 83.9% macro; 99.1% of own-target hits are precondition-compatible). Requiring both compatibility and ordered hit on the same run (ValidTargetYield, Table 3) yields 260/312 (87.7% macro) for directed versus 128/312 (55.3% macro) for undirected—a larger +32.5% paired gain (95% CI
[
]
[23.7\%,41.7\%]
, 142 versus 10 discordant). On the 101 directives, directed runs take 2.84
×
\times
the total wall-clock time of undirected runs (28.67 h versus 10.11 h). We therefore ran an incremental equal-wall-clock replay that reuses existing undirected runs and generates fresh target-blind runs per directive until either all targets are hit or cumulative undirected time matches directed time, adding 411 completed runs across 49 directives (50 were already at 100% hit and 2 already met the time budget). Under equal wall-clock time (Table 3), undirected yield rises modestly from 134/312 (58.0% macro) to 151/312 (65.2% macro), leaving AgentGo ahead by +23.1% (95% CI
[
]
[14.6\%,31.9\%]
, 124 versus 11 discordant,
p
=
×
−
p=2.25\times 10^{-25}
). Excluding 6 SOP-Bench directives whose Model Context Protocol (MCP) tool backends errored during extra replay (95 directives, 285 targets) confirms +20.9% advantage (89.5% versus 68.6%, 95% CI
[
]
[12.3\%,30.0\%]
, 111 versus 11,
p
=
×
−
p=5.85\times 10^{-22}
Component ablation (49 paired slots).
To isolate the contributions of Z3 solving and ACFG structuring beyond target-aware prompting, Table 4 compares four variants across 49 paired target slots from 24 multi-path directives: full AgentGo (ACFG + Z3), No-Z3 (ACFG path given to the LLM without Z3 solving), Direct-Path (target path prompt without ACFG or Z3), and Undirected. We evaluate Compatible under the exact same independent full-context three-judge blind audit used above, together with Aligned and Joint (Compatible
∧
\wedge
Aligned). Removing Z3 drops input compatibility from 46/49 (93.9%) to 37/49 (75.5%; 5
×
\times
more incompatible inputs, 10 versus 2), structural alignment by 20.4% (from 25/49 to 15/49), and joint compatibility–alignment by 22.4% (from 24/49 to 13/49; slot-level discordant 11 versus 0, exact McNemar
p
=
p=0.0010
). Directive-level clustering across the 24 directives confirms this Z3 gain is statistically robust: macro joint attainment rises from 35.4% to 63.2% (+27.8%, 95% CI
[
]
[13.9\%,43.8\%]
; 10 versus 0 wins, sign
p
=
p=0.0020
) and beats Direct-Path by +41.0% (95% CI
[
]
[21.5\%,60.4\%]
; 14 versus 2 wins,
p
=
p=0.0042
). By contrast, No-Z3 versus Direct-Path (+13.2%, 95% CI
[
−
]
[-5.6\%,33.3\%]
) is not statistically significant.
Table 4: Component ablation across 49 paired target slots (24 multi-path directives) under full-context blind compatibility auditing.
Variant
Compatible (/49)
Aligned (/49)
Joint (/49)
AgentGo (Full: ACFG + Z3)
No-Z3 (ACFG + LLM)
Direct-Path (LLM only)
Undirected (No target)
—
—
Set matching changes only three targets: 267/312 (macro 0.892) versus 134/312 (0.580), paired difference +0.312 (95% CI
[
]
[0.224,0.405]
), and 141 versus 8 discordant targets (exact McNemar
p
=
×
−
p=1.48\times 10^{-32}
). Deduplicating exact branch sequences (304 unique, collapsing 8 duplicate occurrences) yields 256/304 versus 126/304 (ordered) and 259/304 versus 126/304 (set), leaving macro-averages unchanged. The 37 targets missed by both arms remain in the denominator without reclassification as infeasible. On the same matched cohort (Figure 3, right), aggregate coverage is also higher for the directed arm: 716/879 semantic nodes and 473/608 branch edges versus 658/879 and 352/608 (detailed in Section 5.6).
Figure 3: Matched-control comparison of directed versus undirected generation on the 592-run cohort across target yield (101 directives) and pooled structural coverage (879 nodes, 608 branch edges).
5.3 RQ2: Blind Replay and Isolation
To test whether the gain survives target-hidden execution, we ran a 98-run blind replay reusing two input sets across 49 paired slots and 24 directives (17 branch-bearing directives and 32 targets scored, excluding 7 branchless directives; 28 empty-observation runs—18 directed, 10 undirected—retained as misses). Ordered and set matching both give 26/32 for directed (macro 0.882) versus 14/32 for undirected (macro 0.520): 12 directed-only versus 0 undirected-only discordant targets (exact McNemar
p
=
×
−
p=4.88\times 10^{-4}
), with a directive-cluster bootstrap difference of +0.363 (95% CI
[
]
[0.167,0.569]
). The isolation audit found zero target-plan or request-payload leaks; two runs (one per arm) emitted path-like string literals and are retained without altering direction or discordant counts.
5.4 RQ3: Unified Three-Judge Execution Taxonomy
Table 5 reports the complete, mutually exclusive distribution of all 4,808 runs adjudicated by our unified three-judge LLM-as-a-Judge oracle (DeepSeek-V4.1-Flash, Qwen3.8-27B, and GLM-5.3-Flash, thinking disabled) over full untruncated directives, tool_runtime metadata, and complete execution traces. Every run receives a verdict with zero infrastructure fallbacks (0/4,808): 4,778 runs received three valid judge votes (3,992 unanimous 3/3, 730 2/3 majority, and 56 1–1–1 splits), 29 received two valid votes (24 unanimous 2/2 and 5 1–1 splits), and 1 received a single valid vote due to transient API timeouts. In total, 4,746 of 4,808 runs (98.7%) achieve a majority vote (3,992 unanimous 3/3 plus 754 two-vote majorities: 730 2/3 and 24 2/2), while 62 runs (1.3%) are resolved by deterministic tie-break or single valid vote (56 1–1–1, 5 1–1, and 1 single-vote). Across the 4,778 three-vote runs, average pairwise agreement is 88.6% and Fleiss’
κ
\kappa
is 0.7782.
Table 5: Unified three-judge outcome distribution across all 4,808 runs (CC: claude-code, CX: codex) and share over the 4,570 runnable-only runs excluding ENV_LIMIT.
Category
Outcome
CC
CX
Total
% of 4,808
% of 4,570
Agent Pass
PASS
Agent Fault
PATH_DEVIATION

EXEC_VIOLATION
AgentGo Issue
TOOL_GEN_ERROR
Env. Limit
ENV_LIMIT
—
Total

Across all 4,808 runs, 3,260 (67.8%) pass cleanly (PASS), 727 (15.1%) are classified as agent faults—481 path deviations (10.0%) and 246 execution violations (5.1%)—583 (12.1%) stem from AgentGo generation issues (TOOL_GEN_ERROR), and 238 (5.0%) hit genuine environment limits (ENV_LIMIT). Deduplicating repeated failures across configurations shows that the 727 agent-fault runs span 162 unique directives and 341 unique directive–path pairs (481 PATH_DEVIATION runs across 85 directives and 223 paths; 246 EXEC_VIOLATION runs across 121 directives and 162 paths), while the 583 TOOL_GEN_ERROR runs span 72 directives and 196 paths. Qualitatively, the 246 EXEC_VIOLATION runs cluster into explicit output-format breaches in ProcBench (109 runs, e.g., emitting markdown when only alphanumeric tokens are permitted), fabricated tool completions when backends are absent in CXBench (89 runs), and substantive rule breaches in GuideBench/SOP-Bench (48 runs, e.g., stacking an unrequested coupon or citing forbidden figures). The 583 TOOL_GEN_ERROR runs (515 in the 101 branching directives, 68 in the other 168) stem from witness-to-prompt semantic drift in GuideBench (355) and ProcBench (116), and from self-contradictory fields or omitted rules in SOP-Bench (110) and CXBench (2). This exceeds the 4.2% static precondition non-compatibility rate because runtime judging also captures prompt ambiguity, missing non-guard fields, and harness refusal flips. Crucially, Table 6 cross-tabulates structural alignment (Q2) against oracle outcomes (Q3) across all 4,808 runs. Among the 246 EXEC_VIOLATION runs, 139 (56.5%) occur in structurally aligned runs, directly validating Figure 1 (Run C) that path alignment does not guarantee rule compliance. Conversely, 620 non-aligned runs are judged PASS because the agent either satisfied the directive via a valid alternative path or was mislabeled by noisy alignment mapping; all 99 aligned runs labeled ENV_LIMIT occur in CXBench, where the agent followed the procedural handoff checklist while reporting absent banking/telecom backends.
Table 6: Cross-tabulation of structural alignment (Q2) and unified three-judge verdicts (Q3) over all 4,808 runs (DEV: PATH_DEVIATION, VIO: EXEC_VIOLATION, TOOL: TOOL_GEN_ERROR, ENV: ENV_LIMIT).
Alignment (Q2)
PASS
DEV
VIO
TOOL
ENV
Total
aligned
trace_misaligned
skipped_execution
out_of_scope
ordering_violation
Total
Meanwhile, 232 of the 238 ENV_LIMIT runs (97.5%) occur in CXBench, where upstream directives require banking tools not shipped in the benchmark; GuideBench has 1, ProcBench has 0, and SOP-Bench has 5. Removing ENV_LIMIT leaves 4,570 runnable executions: 3,260 PASS (71.3%), 481 PATH_DEVIATION (10.5%), 246 EXEC_VIOLATION (5.4%), and 583 TOOL_GEN_ERROR (12.8%).
Matched fault-finding comparison (592 runs per arm).
To test whether higher target yield translates into stronger fault detection, we evaluated all 592 matched undirected runs (claude-code + GLM-5.3-Flash, 265 directives) under the same full-context three-judge oracle against the full directive (marking PATH_DEVIATION whenever an agent violates a conditional branch required by its own prompt). Across all 265 directives, AgentGo exposes 95 agent-fault runs (16.05%: 59 path deviations, 36 execution violations) across 57 directives (31 with execution violations), versus 46 fault runs (7.77%: 2 path deviations, 44 execution violations) across 32 directives (30 with execution violations) for undirected testing. This represents 2.07
×
\times
more fault runs (+8.28%, 95% cluster CI
[
+
+
]
[+3.83\%,+12.58\%]
) across 1.78
×
\times
more faulty directives (McNemar 41 versus 16,
p
=
×
−
p=1.3\times 10^{-3}
). Undirected prompts stay mostly on default flows and surface format or rule violations, whereas directed prompts reach deeper multi-branch paths and uncover 59 branch-decision faults without losing execution-violation breadth (31 versus 30 directives). On the 101 target-evaluable directives (396 runs/arm), the gain widens to 2.87
×
\times
more fault runs (66 versus 23; 95% CI
[
+
+
]
[+5.11\%,+16.47\%]
) across 2.20
×
\times
more directives (33 versus 15,
p
=
×
−
p=2.9\times 10^{-3}
Blind human validation (
n
=
n=100
) and self-preference check.
To validate oracle accuracy, we drew a 100-run sample stratified by 20 runs per class under an initial truncated-context stratum, then blindly re-evaluated all 100 runs under the final full-context oracle against ground truth from three independent blind annotators (100/100 majority, 73/100 unanimous, Fleiss’
κ
=
\kappa=0.7521
; oracle labels hidden, reviewed by an author for consistency). Because full-context re-adjudication shifted false ENV_LIMIT labels into PASS and fault classes, final sample marginals are Oracle
and Human
(Table 7). Against human ground truth, the oracle achieves 86.0% unweighted agreement (95% Wilson CI
[
]
[77.9\%,91.5\%]
; Cohen’s
κ
=
\kappa=0.7972
) and 88.4% IPW population accuracy over all 4,808 runs (95% CI
[
]
[81.7\%,95.2\%]
). Accuracy reaches 90.5% (76/84) on unanimous 3/3 runs versus 62.5% (10/16) on non-unanimous runs, indicating that judge disagreement is a useful triage signal for manual review. Per-class F1 scores are 0.898 for PASS (P=0.830, R=0.978), 0.846 for PATH_DEVIATION (P=0.917, R=0.786), 0.690 for EXEC_VIOLATION (P=0.833, R=0.588), 0.914 for TOOL_GEN_ERROR (P=0.889, R=0.941), and 0.833 for ENV_LIMIT (P=1.000, R=0.714). The 0.588 recall on EXEC_VIOLATION (10/17 detected; 5 missed as PASS and 2 as TOOL_GEN_ERROR) shows that subtle formatting or rule violations remain harder to catch, making the reported 246 EXEC_VIOLATION runs a conservative estimate. Finally, because three of the four tested LLMs also serve on the judge panel, we test for self-preference using a within-run difference-in-differences (DiD) metric that controls for subject-model capability: for each judge
j
j
on the 4,778 three-vote runs, we compute
d
j
r
=
𝕀
[
vote
j
r
=
PASS
]
−
∑
k
≠
j
𝕀
[
vote
k
r
=
PASS
]
d_{j}(r)=\mathbb{I}[\text{vote}_{j}(r)=\texttt{PASS}]-\frac{1}{2}\sum_{k\neq j}\mathbb{I}[\text{vote}_{k}(r)=\texttt{PASS}]
and compare
𝔼
⁡
[
d
j
∣
model
=
j
]
−
𝔼
⁡
[
d
j
∣
model
≠
j
]
\mathbb{E}[d_{j}\mid\text{model}=j]-\mathbb{E}[d_{j}\mid\text{model}\neq j]
. All three judges exhibit negligible self-preference within
±
\pm 0.51\%
: DeepSeek-V4.1-Flash (
−
-0.42\%
), Qwen3.8-27B (
−
-0.42\%
), and GLM-5.3-Flash (
+
+0.51\%
), closely matching their baseline offsets on the non-judge model Kimi-K3-256K. Three ablations on the same 100-run audit further characterize the oracle. First, hiding all Q2 alignment fields drops three-judge accuracy from 86.0% to 58.0% (
κ
=
\kappa=0.3170
) as PATH_DEVIATION and TOOL_GEN_ERROR recall drop to 0.000, while EXEC_VIOLATION recall stays 0.647 (11/17)—confirming Q2 is essential for path/input diagnosis without circularly driving violation detection. Second, an external non-panel judge (Kimi-K3-256K) reaches 0.786 precision and 0.647 recall (F1 0.710) on EXEC_VIOLATION. Third, enabling thinking mode on DeepSeek-V4.1-Flash lifts EXEC_VIOLATION recall from 0.588 to 0.824 (14/17) at lower precision (0.609; 9 false positives versus 2), supporting our precision-first majority design.
Table 7: Confusion matrix of the 100-run blind human audit (rows: human ground truth; columns: full-context oracle; abbreviations as in Table 6).
Human
\
\backslash
Oracle
PASS
DEV
VIO
TOOL
ENV
Total
PASS
PATH_DEVIATION
EXEC_VIOLATION
TOOL_GEN_ERROR
ENV_LIMIT
Total
Table 8 breaks down the same 4,808 runs across all eight harness–model configurations (601 runs each). The two harnesses achieve nearly identical pass counts (claude-code 1,623 versus codex 1,637), yet exhibit distinct error profiles: codex incurs more agent-fault runs (434 versus 293: 283 versus 198 path deviations and 151 versus 95 execution violations), whereas claude-code receives more TOOL_GEN_ERROR (339 versus 244) and ENV_LIMIT (149 versus 89) labels on the same 601 inputs. Comparing all 2,404 identical
prompt
model
(\text{prompt},\text{model})
pairs across harnesses reveals two distinct effects. First, 147 TOOL_GEN_ERROR runs agree across harnesses, while 88 claude-code TOOL_GEN_ERROR runs flip to agent faults on codex (79 PATH_DEVIATION, 9 EXEC_VIOLATION) versus 37 in reverse (net +51 shift from harness refusal style). Second, on pure PASS
↔
\leftrightarrow
fault pairs where neither harness flags a generation issue, codex still incurs 216 faults versus 143 for claude-code (net +73).
Table 8: Three-judge outcome counts per harness–model configuration (601 runs per row; 4,808 total; DEV/VIO/TOOL/ENV as in Table 6).
Configuration
PASS
DEV
VIO
TOOL
ENV
claude-code | DeepSeek-V4.1-Flash
claude-code | GLM-5.3-Flash
claude-code | Kimi-K3-256K
claude-code | Qwen3.8-27B
codex | DeepSeek-V4.1-Flash
codex | GLM-5.3-Flash
codex | Kimi-K3-256K
codex | Qwen3.8-27B
Domain distribution and matched-run cost.
Across the four benchmarks, ENV_LIMIT is concentrated almost exclusively in CXBench (232/960 runs, 24.2%), versus 1/2,824 (0.04%) in GuideBench, 0/664 (0.0%) in ProcBench, and 5/360 (1.4%) in SOP-Bench. On the 592 matched runs per arm (RQ1), directed runs incur higher wall-clock runtime than undirected runs: median 244.97 s versus 83.59 s (means 342.86 s versus 111.91 s), reflecting the deeper multi-step trajectories exercised by directed prompts.
5.5 RQ4: Configuration Sensitivity and Miss Structure
To examine configuration sensitivity on the two stable harnesses, we evaluate the 2
×
\times
4 harness–model matrix over all 320 target inputs spanning 104 unique directives (the 101 matched RQ1 directives plus 3 directives excluded from matched scoring; 2,560 target-input runs total). Across these 2,560 runs, 1,924 hit their own target (75.16%), only 73 have empty branch observations (2.85%), and 563 miss their target despite non-empty branch observations (21.99%). Table 9 presents raw hit rates, empty-observation rates, and conditional hit rates (given non-empty observations) across all eight configurations. Raw hit rates span 68.12%–81.56%, and conditioning on non-empty observations narrows the range further to 74.66%–81.82%. By harness, claude-code hits 979/1,280 (76.48%, 22 empty) versus 945/1,280 for codex (73.83%, 51 empty). Stratifying by target branch length shows a sharp drop beyond single-branch targets: length-1 targets (896 runs) achieve 94.87% (850/896), whereas multi-branch targets drop to 65.82% (length 2, 495/752), 63.10% (length 3, 318/504), and 63.97% (length 4+, 261/408).
Table 9: Configuration sensitivity 2
×
\times
4 matrix over 2,560 target-input runs (claude-code and codex; 320 target inputs per row).
Configuration
Hit (Rate)
Empty (Rate)
Hit | Non-empty
claude-code | DeepSeek-V4.1-Flash
claude-code | GLM-5.3-Flash
claude-code | Kimi-K3-256K
claude-code | Qwen3.8-27B
codex | DeepSeek-V4.1-Flash
codex | GLM-5.3-Flash
codex | Kimi-K3-256K
codex | Qwen3.8-27B
Miss structure.
Across the 636 missed target-input runs (563 with branch observations, 73 empty), greedy subsequence matching decomposes first deviations into 278 conflicting branches (43.7%), 213 unobserved target branches (33.5%), 76 truncated prefixes (11.9%), and 69 runs with no branch evidence (10.8%); 4 of the unobserved-target runs also had empty observations (
+
=
69+4=73
). Under our evaluation rule, runs with no recorded trace for a target branch decision are treated as skipped; in claude-code and codex, however, misses are dominated by choosing a conflicting branch or failing to reach a later step rather than skipping all branch logging.
5.6 Aggregate Coverage as a Separate Endpoint
While RQ1–RQ4 evaluate single-run target attainment, compliance, and configuration sensitivity, this final subsection reports pooled graph breadth separately. Aggregate coverage measures how much of a compiled graph is observed across inputs or runs. It is a breadth endpoint, not target yield: it does not test whether one independent run exercises a complete specified branch combination, and it is not a compliance verdict.
Matched 265-directive cohort.
Table 10 reports pooled coverage on the same 265-directive, 592-run-per-arm cohort, counting semantic nodes (excluding transparent or unspecified-outcome nodes) and branch edges verified from recorded guard outcomes rather than endpoint pairs. Across 879 semantic nodes and 608 branch edges, the directed arm observes 716 nodes (81.46%) and 473 branch edges (77.80%) versus 658 (74.86%) and 352 (57.89%) for undirected; they share 603 nodes and 315 branch edges (directed-only: 113 nodes, 158 branch edges; undirected-only: 55 nodes, 37 branch edges). Per-directive macro averages are 0.846 versus 0.836 for nodes (259 directives) and 0.849 versus 0.580 for branch edges (109 directives); zero-mapped runs remain in the 592-run denominator and contribute zero.
Table 10: Aggregate node and branch-edge coverage on the matched 265-directive cohort (592 runs per arm).
Arm
Runs
Nodes (/879)
Branch (/608)
Zero-mapped
Directed
Undirected
Relationship to the 269-graph denominator.
The 265-graph denominator excludes four directives with no matched realized runs in both arms (80 semantic nodes and 44 branch edges). Adding them recovers the full 269-graph denominator in Table 11:
+
=
879+80=959
nodes and
+
=
608+44=652
branch edges. Table 11 also reports an endpoint co-occurrence proxy over 698 non-transparent edges, which checks whether both endpoints appear rather than verifying guard-outcome traversal. Because Table 11 pools different scopes over all 269 graphs, it is separate from the arm comparison in Table 10.
Table 11: Aggregate graph coverage over all 269 directives across planned inputs, the 12-configuration sweep union, and single-configuration runs.
Setting
Nodes (/959)
Branch (/652)
Proxy (/698)
Scope
Planned inputs
601 inputs
Observed union (12-config, incl. opencode)
7,212 runs
Single configuration
601 runs
Pilot reversal.
On the earlier 49-slot pilot (24 multi-path directives; 180 nodes, 152 branch edges), aggregate coverage reversed: undirected covered 134/180 nodes (74.4%) and 74/152 branch edges (48.7%) versus 90/180 (50.0%) and 56/152 (36.8%) for directed (43 deduplicated undirected inputs covered 131/180, with two directives accounting for 84.1% of the 44-node gap). Because the pilot used at most three runs per directive from separate sessions, we keep it distinct from the matched 592-run cohort, where directed generation achieves higher breadth.
6 Discussion
The evaluation supports a focused developer workflow: specify the branch combination to exercise rather than relying on node counts or final-answer checks, and separate passive path alignment from alignment-assisted three-judge adjudication to distinguish agent faults from generation issues and environment limits. Directed generation substantially raises both target yield and fault-finding effectiveness (2.07
×
\times
more fault runs), with Z3 solving contributing the primary alignment and joint-compatibility gain beyond target-aware prompting alone. Finally, while Z3-solved prompts reach 93.9%–95.8% static compatibility, a symmetric post-synthesis LLM rewrite micro-ablation on the 49 slots triggered on only 3/49 Full inputs (versus 17/49 for No-Z3) and lowered alignment (25 to 22), showing that remaining TOOL_GEN_ERROR cases (12.1%, across 72 directives) need deterministic schema validation rather than unverified LLM rewrites.
7 Related Work
Directive and procedural adherence. Recent benchmarks separate procedural adherence from final task success (Liu et al., 2024; Qin et al., 2024). GuideBench tests guideline compliance (Diao et al., 2025), SOPBench and industrial SOP-Bench build executable tool environments (Li et al., 2026b; Nandi et al., 2026), and
τ
\tau
-bench and
τ
\tau^{2}
-bench measure passk consistency (Yao et al., 2024; Barres et al., 2025). SAGE uses directed acyclic graphs with hybrid verification (Shi et al., 2026), and MAC-Bench injects multi-agent policy conflicts (Zhao et al., 2026). JourneyBench sets branch-sensitive tool outputs (Balaji et al., 2026). In contrast, AgentGo generates path-directed user prompts from natural-language directives and tests agents against live services without substituting tool responses.
Flow-graph extraction and trace verification. AgentDiVer compiles natural-language directives into shared ACFGs for static, runtime, and post-hoc auditing (Wang et al., 2026); AgentGo reuses its compiler as an external front end and adds four testing components: ordered branch-outcome target formulation and single-run target yield, Z3-backed joint guard solving and prompt synthesis, passive full-graph alignment, and a unified full-context three-judge oracle. Other graph-based approaches target different artifacts: ALMITA builds conversation graphs (Arcadinho et al., 2024), business-process workflow extractors target workflow diagrams (Li et al., 2025), AgenTest mines Given–When–Then rules for simulated users (Quan et al., 2026), and AgentEval mines empirical graphs from traces (Lin et al., 2026). AgentLTL checks first-order linear temporal logic (Elkoussy and Perez, 2026), PROBE trains reinforcement-learning auditors (Mishra et al., 2026), SEFZ and FLARE apply fuzzing (Li et al., 2026a; Hui et al., 2026), and Kahani and Bagherzadeh (2026) derive coordination-graph coverage; unlike trace-mined or fuzzing-only methods, AgentGo turns developer-specified directive paths directly into targeted prompts.
Symbolic execution, satisfiability solving, and semantic oracles. AgentGo draws on control-flow analysis (Allen, 1970), symbolic execution (King, 1976), concolic testing (Godefroid et al., 2005; Cadar et al., 2008), and Z3 (De Moura and Bjørner, 2008). Logic-LM and FOLIO pair LLMs with formal solvers (Pan et al., 2023; Han et al., 2024), and recent agentic verifiers loop LLMs with theorem provers (Tu et al., 2026; Salomonsson et al., 2026). Because an autonomous agent can deviate from a satisfiable prompt or violate a rule while staying aligned, AgentGo pairs Z3-guided synthesis with full-graph alignment and an alignment-assisted three-judge semantic oracle validated by blind human auditing.
8 Limitations and Threats to Validity
Construct and internal validity. Targets derive from LLM-assisted ACFG compilation shared by generation and checking; ordered/set hits measure branch-combination attainment rather than compliance, and misses may reflect input, agent, or environment factors. Our comparison is associational (non-randomized directives, post-pilot endpoint locking, wall-clock rather than token cost). We exclude opencode (1,309/2,404 incomplete runs), leaving 4,808 runs on claude-code and codex; the 98-run blind replay retains two path-like output literals and zero plan leaks.
Plan visibility. In the original 601 directed runs, agents had unrestricted shell access and 13 runs (2.16%) read plan content in tool outputs; excluding them leaves the 320-target existential hit counts on claude-code + GLM-5.3-Flash unchanged (271/320 set, 268/320 ordered; versus 239/320 own-target in Table 9), though branchless runs are not assumed immune. Aggregate coverage is descriptive across differing scopes, not a causal endpoint.
External and statistical validity. Our 269 directives come from four benchmarks rather than production systems (86/101 target-evaluable directives from GuideBench), and neither the 101-directive set nor the 17-directive replay is random. We report ordered, set, and unique-target checks, rely on directive-cluster CIs due to within-directive correlation, and keep all 37 dual-missed targets in the denominator. Our 60-run blind alignment audit (93.3% precision on both arms; IPW true hit 80.2% versus 23.3%) and 30-directive ACFG audit (100% branch-guard faithfulness, 90% genuine linearity) mitigate shared-graph bias, though 5/30 directives collapsed sub-rules into coarse action nodes. Excluding 6 SOP-Bench directives with MCP errors in the equal-time replay still leaves +20.9% macro advantage, though offline compilation/solving (median 153.7 s/directive, amortized over eight configurations) is excluded from execution-time budgets.
Three-judge oracle and attribution. All 4,808 runs use three judges (thinking disabled, 98.7% majority,
κ
=
\kappa=0.7782
, zero fallbacks) over full directives and traces. Within-run DiD shows negligible self-preference (
±
\pm 0.51\%
), and the 100-run human audit reaches 86.0% agreement (
κ
=
\kappa=0.7972
), while 0.588 EXEC_VIOLATION recall makes reported violations conservative (thinking mode raises recall to 0.824 at 0.609 precision). Across 2,404 paired runs, refusal-style flips explain a net +51 shift between TOOL_GEN_ERROR and agent faults, while codex still incurs +73 more faults on pure PASS
↔
\leftrightarrow
fault pairs; 232/238 ENV_LIMIT runs occur in CXBench (missing banking backends).
9 Conclusion
We presented AgentGo, a path-directed testing framework for directive-following LLM agents that separates target availability, passive full-graph alignment, and alignment-assisted three-judge adjudication. Across 101 target-evaluable directives (312 targets), AgentGo raises macro target yield by +30.2% over undirected generation (88.2% versus 58.0%; 75.3% own-target hit rate) and uncovers 2.07
×
\times
more agent-fault runs (95 versus 46) across 1.78
×
\times
more directives (57 versus 32,
p
=
×
−
p=1.3\times 10^{-3}
), corroborated by blind alignment, compatibility, equal-time, replay, and Z3 ablation studies. Across 4,808 runs on claude-code and codex, the unified oracle reaches 98.7% majority agreement (86.0% human audit) and exposes 727 agent-fault runs across 162 directives (481 path deviations, 246 execution violations with 56.5% in aligned runs), alongside 3,260 passes, 583 generation issues, and 238 environment-limited runs.
Data Availability
A verification package accompanies this work. It contains a data dictionary, per-directive aggregate tables for the 265-directive matched-run, 101-directive target, 49-slot ablation, 17-directive replay, and 320-input matrix studies, as well as the 4,808-run three-judge verdict table (including individual votes and tie-break flags) and the 100-run blind human audit dataset. Zero-dependency scripts recompute all sums, macro-averages, exact McNemar counts, directive-cluster bootstrap intervals, Fleiss’
κ
\kappa
, and human-audit confusion matrices. Tables use anonymized identifiers without raw directive text, execution traces, or credentials; original traces are withheld due to private environment metadata. AI-assisted development tools supported pipeline scripts and aggregate summarization; conceptual figures (Figures 1–2) were rendered as crisp vector/lossless PDFs, while statistical plots were generated from deterministic analysis outputs.
