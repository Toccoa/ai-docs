# 原文存档｜Typed Plans, Lightweight Judges: Rethinking Representation and Verification in Tool-Calling Agents

> 来源：arXiv 2612.17231　｜　日期：2026-12-10（arXiv 提交）
> 作者：Akshat Pandey、Aryan Jain、Sarwari Mallela、Mohith Kotiya（IIIT Hyderabad）
> 原文链接：https://arxiv.org/abs/2612.17231
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

Typed Plans, Lightweight Judges: Rethinking Representation and Verification in Tool-Calling Agents LMA Final Report Akshat Pandey1,∗ Aryan Jain1,∗ Sarwari Mallela1,∗ Kotiya Mohith Goud1,∗ 1 International Institute of Information Technology, Hyderabad, India

## Abstract

Tool-calling agents let language models act through external APIs and are now used in many assistants and automation pipelines. Existing works improve tool planning by adding a large reviewer model that checks every provisional call, or by structuring the problem with graphs and search-based methods. These approaches have two problems. They are costly, because they run a heavy model on every call, even for simple tasks that a small model could handle. They are also not deterministic: an LLM reviewer can hallucinate, so it may approve a wrong plan or break a correct one, and the outcome cannot be predicted in advance. We propose a JEV-based architecture that adds certainty to planning at lower cost. A Qwen3-4B[16] planner writes a typed intermediate representation (IR) with explicit data references, return types and a safe/danger tag; JEV, a decision-only verifier that returns label probabilities and is applied with a fixed threshold, screens the plan before execution and each step after it; and a 27B editor and judge run only when JEV flags a problem. We compare with Reinforced Agent (GPT-4o with an o3-mini reviewer) on BFCL. On BFCL Non-Live, our 4B planner matches the reviewer system (91.2 vs. 91.8 relevance, and above the 90.9 of GPT-4o alone) while using 9.5× fewer reviewer calls, 19× less harm (0.6% vs. 11.7%) and a 2.9× higher help : harm ratio (9.1:1 vs. 3.1:1). LoRA tuning raises relevance to 94.9, and typed IR is broken less by the reviewer than a graph plan (help : harm 9.1:1 vs. 3.7:1). Similar performance is seen on TaskBench and τ2-bench. Typed plans with selective, probabilistic verification thus match a large reviewer at a fraction of the cost.

## 1. Introduction

Tool-calling agents are language models that plan and issue calls to external tools and APIs, and agentic systems built on them are increasingly how LLMs do real work: booking, searching, editing records and running workflows. They are needed because a model alone cannot reach live data or change the world, and because tool calls have side effects, a wrong plan costs more than a wrong sentence. The idea grew in steps. Chain-of-thought prompting [21] showed that models reason better when they write out intermediate steps, ReAct [24] interleaved that reasoning with actions and observations, and LLMCompiler [8] turned the steps into a dependency-aware plan that can run in parallel.

Recent methods add a second component that checks the plan. Reinforced Agent [19] separates the tool-calling agent from a reviewer that checks every provisional call, and shows that reviewers both fix and introduce errors, with harm on up to 14.2% of tasks. GNNVerifier [5] writes plans as attributed graphs and scores them with a graph neural network, and ToolTree [23] searches over tool trajectories with Monte Carlo tree search and pre- and post-execution evaluation. These methods have three issues. They are costly, because a heavy model reviews or searches on every call even for simple tasks a small model could solve. They are not deterministic, because an LLM reviewer can hallucinate and approve a wrong plan or break a correct one. And how a plan is written, and whether that makes it safer to check, is studied far less than the reviewer itself.

We therefore ask two research questions. 1. Can a smaller LLM planner with a lightweight gate match large-reviewer systems? 2. Does a typed intermediate representation (IR) is a better and more structured way of representing a problem to tool-calling agents?

Contributions. 1. A new plan representation. A typed IR with explicit data references, return types and safe/danger tags, plus a rule-based text view, for structured tool-use planning. 2. An architecture. A JEV-based architecture [20] that screens each plan before execution and each step after it, and calls a 27B editor or judge only when flagged, with wave-wise parallel execution and output caching. 3. A fine-tuning dataset. A 19K-plan, LLM-judged IR dataset for LoRA-based planner fine-tuning.

## 2. Literature Review

### 2.1 Tool-Calling Agents and Planning

Tool-calling agents have evolved from generating intermediate reasoning steps to planning and executing sequences of external actions. Chain-of-Thought prompting improves reasoning by eliciting intermediate steps [21], while ReAct interleaves reasoning with tool calls and observations [24]. LLMCompiler further introduces dependency-aware planning, allowing independent tool calls to execute in parallel [8]. However, generating a plan does not guarantee its correctness, making verification an important component of reliable tool execution.

### 2.2 Structured Plan Verification

GNNVerifier [5] represents plans as attributed directed graphs, with nodes corresponding to subtasks and edges capturing their dependencies. A graph neural network evaluates these structures to identify potentially problematic components and guide localized corrections. While this makes plan dependencies explicit, it primarily focuses on pre-execution verification.

This motivates exploring alternative structured representations. A typed intermediate representation (IR) can explicitly encode tool arguments, data dependencies, and return types, making inconsistencies between operations easier to identify. Unlike graph representations that primarily capture task relationships, typed IR additionally specifies the expected interfaces between operations.

### 2.3 LLM-Based Reviewers and Execution Feedback

Reinforced Agent [19] introduces a separate LLM reviewer to evaluate provisional tool calls and provide corrective feedback. An important aspect of this work is its evaluation of both Helpfulness and Harmfulness, recognising that reviewers can correct incorrect calls but may also damage correct ones. This highlights the importance of measuring the quality of interventions rather than relying solely on final task accuracy. However, reviewing every provisional call introduces additional inference costs.

ToolTree [23] explores tool planning through Monte Carlo Tree Search, combining pre-execution evaluation with feedback from actual execution outcomes. Although this enables the exploration of alternative trajectories and execution-aware corrections, repeated evaluations introduce additional computational overhead.

### 2.4 Research Gap

Existing approaches demonstrate the benefits of structured planning, external verification, and execution feedback. However, several challenges remain: the cost of repeatedly invoking large reviewer models, the possibility of harmful interventions, and the limited investigation of how plan representation affects verification reliability.

Our work explores these challenges through typed intermediate representations and lightweight, probability-based verification. By invoking a larger model only when the verifier identifies a potential problem, we investigate whether competitive tool-calling performance can be achieved with lower computational overhead and fewer harmful interventions.

## 3. Dataset Created / Used

### 3.1 Benchmark Evaluation

We evaluate our approach on four established benchmarks covering function calling, multi-step planning, and multi-turn tool use. BFCL[15] evaluates single-turn function calling, including single, multiple, and parallel tool calls, as well as irrelevance detection. It includes Non-Live curated tools and Live user-contributed APIs. TaskBench[18]evaluates multi-step tool planning across HuggingFace (HF), Multimedia (MM), and DailyLife (DL) domains. UltraTool[7] evaluates tool selection and dependency prediction on real-world multi-step user queries. τ2-bench[1] evaluates multi-turn tool use in airline, retail, and telecom customer-service scenarios, where agents interact with simulated users while following domain policies.

### 3.2 LoRA Planner Training Data

The base planners often select incorrect tools, miss dependencies, or make unnecessary tool calls. To address these issues, we construct a common dataset of approximately 20K examples covering function calling, irrelevance detection, multi-step planning, and multi-turn interactions for LoRA fine-tuning.

Sources. We combine xLAM/APIGen, ToolACE [10], Hermes, Seal-Tools, ToolBench, ToolHop, GSM8K calculator chains, and multi-turn dialogues from SGD and ABCD. All examples are converted into typed IR.

Plan Generation and Validation. For single-turn sources, IR plans are generated using code or Qwen3.8-27B. For SGD and ABCD, recorded conversations and API calls are converted into IR plans. Qwen3.8-27B judges generated plans (1–5), retaining scores ≥4 and correcting scores of 2–3 for re-evaluation. It also assigns tool safety labels and request domains.

Target Selection. The base planner generates an IR prediction for each example, which is compared with the gold plan using deterministic checks on tools, arguments, and dependencies. Incorrect predictions use gold plans as targets, while correct predictions retain their own outputs. The dataset contains 12,809 gold-target and 7,018 self-target examples. Table 2 summarizes the dataset composition. Source Examples (4B) xLAM[12] / APIGen[11] 2,990 SGD[17] 2,700 ToolACE[10] 2,632 ABCD[2] 2,486 Seal-Tools[22] 2,200 GSM8K chains[3] 2,148 ToolBench[4] 1,813 Hermes[26] 1,218 xLAM irrelevance[9] 717 ToolHop[25] 508 Model-written chains 415 Total 19,827 Table 2: Composition of the LoRA training dataset (source counts).

Training Setup. We fine-tune the planner using LoRA while keeping the base model weights frozen. The system and user prompts serve as input, with loss applied only to the generated IR plan. Training uses rank 16, α=32, dropout 0.05, and one epoch.

## 4. Methodology

We propose a cheap and lightweight verifier before the plan passes to the main LLM, so that the larger model is called only when it is needed.

### 4.1 Overview

A user request and the tool list are given to a planner (Qwen3-4B), which writes a typed IR plan. The plan is checked by JEV[20] before anything runs. If JEV flags it, or a structural check finds a dangling reference or a cycle, a 27B editor receives the plan together with the verdict and returns a corrected plan in the same format; this repeats at most twice. The accepted plan is executed in dependency-aware waves. After each wave, JEV classifies every step’s output, and only flagged steps (or steps whose tool call failed) are sent to a 27B judge. The judge sees the full IR, the status of the executed steps and the flags, and returns a local patch. Only the patched steps and their descendants run again, and outputs that already passed are reused from a per-task cache. The 27B model is therefore called only when the light-weight verifier or a tool error gives a reason to.

### 4.2 Typed IR

A plan is usually written either as free text or as a JSON structure, and a graph is itself a JSON structure with extra constraints: nodes and directed edges. We propose a typed IR that sits between these. Each line of the plan is a plain tool call, but every step also follows a fixed JSON schema, so a rule-based parser can convert it to JSON and back without an LLM. Each step is an object with the fields in Table 3.

The same plan can be shown to a checker as compact text, one line per step (ir_text): s3 = send_alert(reason="low balance") if s2 after s2 -> Sent [safe]. Dependencies, branches and the safety tag stay visible on a single line.

### 4.3 Plan formats compared

We compare formats on the same executor; each is parsed into the same internal plan object, so only the representation changes. The graph format follows GNNVerifier: a node list, an edge list and { {s1} } placeholders, with no return types, safety tags or conditions. The free-text format is a fixed numbered-sentence template read by a regular-expression parser, with dependencies stated in words. Appendix A shows all three formats for one example (“Check my balance; if it is below 100 send a low-balance alert, otherwise a confirmation”). Table 16 (Appendix) summarizes what each can express.

### 4.4 JEV-based verification and recovery

JEV[20] is a decision-only model: given a state and a set of labelled options, it returns a probability for each option and generates no free text. We use it as a lightweight gate in front of the 27B model at two points (Appendix Fig. 2).

Pre-execution check. JEV receives the user request, the tool list and the plan, and answers Okay or Error. The plan is flagged when 1−P⁡(Okay)≥0.5. A flagged plan, or one with a structural error, goes to the 27B editor, which keeps the correct steps and rewrites the rest. This loop runs at most twice. If the plan is still flagged afterwards it is executed as it stands; only a structurally invalid plan ends the task. The plan can be shown to JEV either as IR JSON or as compact text, one line per step (ir_text), which keeps dependencies, branches and the safety tag visible on a single line.

Post-execution check. After each wave, JEV checks every successful step separately. Its input is the user request, the step’s tool, declared return type and description, the resolved arguments and the tool output. Resolved arguments already contain the values produced by upstream steps, so JEV needs neither the whole IR nor the parent steps, which keeps the input short. It answers Okay, Error or NeedsFormatChange. A step whose tool call raised an error skips JEV and is flagged directly. Optionally, only steps tagged danger are checked (danger-only post-checks), because errors in irreversible steps are the costly ones.

Judge and repair. Flagged steps go to the 27B judge together with the full IR and the status of all executed steps. It returns one of repair, retry, false alarm or abort, with edit, replace, remove or add operations on individual steps. At most three repairs are made per task.

### 4.5 Execution engine

Waves are computed deterministically from the plan: a step with no dependencies is in wave 0, and every other step is placed one wave after its latest dependency, where dependencies come from $ref arguments, after and when. All steps of a wave run in parallel, as in dependency-graph executors such as LLMCompiler [8]. A step is skipped without a tool call if its when condition is false or an upstream step failed. Each task has an in-memory cache from a hash of the tool name and its resolved arguments to the tool output. Only outputs that passed the check, or that the judge cleared, are stored. After a repair, only the patched steps and their descendants return to pending; each looks up its key in the cache before calling the tool, so a step whose inputs did not change is not called again. The cache saves tool calls and time; it does not store LLM context.

## 5. Results and Analysis

### 5.1 Baselines

Reinforced Agent (RA) [19]: a GPT-4o agent whose provisional tool calls are checked on every call by a reviewer (GPT-4o or o3-mini), about 1.33 reviewer calls per BFCL task. It is the baseline for BFCL and τ2-bench; its best BFCL Non-Live row reaches 91.8 accuracy with 11.7% harm, and harm is 14.2% in its first version.

GNNVerifier [5]: a GPT-4o planner whose plan is scored as an attributed graph by a graph neural network before execution, with Refine, VeriCoder and VeriPlan as further baselines. It is the baseline for TaskBench and UltraTool, and it checks the plan only before execution.

### 5.2 Main results

BFCL. On Non-Live our 4B planner is 0.6 points below the best published system (91.2 vs. 91.8), with 0.6% harm against 11.7% and 9.5× fewer big-model calls (0.14 vs. 1.33 per task). A small planner with a lightweight gate therefore comes close to a system that reviews every call with a large model. On Live it is within the paper’s accuracy range (78.5 vs. 77.8–80.6) and higher on irrelevance (86.2 vs. 76.4–82.2). On the same pipeline a typed IR plan is also broken less often than a graph plan (Non-Live harm 0.6% vs. 1.4%; Appendix J).

TaskBench and UltraTool. With a 27B planner we beat GPT-4o + GNNVerifier on HuggingFace (53.4 vs. 43.8) and Multimedia (66.8 vs. 58.6), with higher link F1 in both, and trail on DailyLife (68.2 vs. 78.8). The 4B planner also beats it on HuggingFace (51.4) and Multimedia (64.2). A fresh 500-task DailyLife sample gives 59.4 (4B) and 74.0 (27B). On UltraTool we reach 52.0 against 42.8, but our planner sees 3 retrieved examples while the paper’s Direct baseline sees one fixed example, and the 27B runs crash on 12–13 tasks when the 260-tool catalogue plus the editor prompt exceeds the 16k context; these count as failures. Here review harms more than it helps (harm 5.4% vs. help 2.8% for the 4B).

τ2-bench. With the hosted JEV, the 27B pipeline beats the GPT-4o base agent in all three domains and the paper’s reviewer rows on airline and retail, but trails on telecom (50.0 vs. 64.0), where the agent must guide the user through device troubleshooting. Retail setup G (3 trials) scored 48.5 ± 5.4 against 64.9 for the single-run setups F and H, so the retail result is likely optimistic. JEV’s whole-plan verdict is near chance on write plans (AUC 0.43 / 0.52 / 0.57), so on τ2 the cost cut is safe but JEV adds little accuracy.

LoRA. On its own, LoRA raises the 4B planner strongly (TaskBench DailyLife +14.6, Multimedia +12.6, HuggingFace +6.0; BFCL Live +11.0, Non-Live +4.8) and helps the 27B on TaskBench and NESTFUL (+3.6), but not on BFCL or UltraTool (Appendix Table 18). In the full pipeline the gain is largest on τ2: with OpenJev the 27B average rises from 53.9 to 62.3, the best average in the table, and the 4B average from 36.9 to 43.9. On TaskBench the gain after review is small (0.0 to +2.6 points). On BFCL the LoRA gives the best accuracy (Non-Live 94.9, Live 81.7), but a better planner leaves less for the reviewer to fix (Non-Live help falls from 6.0% to 2.1%) and Live false interventions rise from 3.2% to 8.9%.

### 5.3 Efficiency and failure cases

Cost. The gate keeps big-model use low on BFCL (0.14 Non-Live, 0.50 Live calls per task) and τ2 (0.06–0.48 per episode), at a JEV cost below $0.002 per task and 1.2–1.7 s per BFCL task (Table 17, Appendix). On TaskBench and UltraTool big calls are higher (0.4–1.6 per task) because JEV raises many false alarms on multi-step plans (46–77% on TaskBench HuggingFace and Multimedia, 14–15% on DailyLife).

Failure cases. On the old IR (Appendix G), the gate missed a wrong plan in 89 of 108 Non-Live and 190 of 326 Live relevance failures, and in 85 of 117 flagged Live cases the editor emptied the plan. JEV flagged almost every correct empty plan (100% Non-Live, 99.4% Live), so each correct “no tool” answer cost two editor rounds; this led to the v2 pre-check used in the final BFCL runs. The base planner’s main errors are calling a tool when none is needed (71 of 136 Live failures) and wrong argument values (64). On τ2, 664 of 818 wrong write steps used invented argument values before earlier tool results were shown.

## 6. Ablations

With and without the reviewer. The main ablation removes the review step. The without column is the planner’s first plan; the with column is the final result after the JEV check and the 27B editor and judge (Table 8). Benchmark (metric) Planner Without With Δ BFCL Non-Live (acc.) 4B 90.4 91.2 +0.8 BFCL Non-Live (irrel.) 4B 65.4 89.6 +24.2 BFCL Live (irrel.) 4B 54.1 86.2 +32.1 TaskBench HF (plan acc.) 4B / 27B 49.0 / 56.2 51.4 / 53.4 +2.4 / −2.8 TaskBench MM (plan acc.) 4B / 27B 60.6 / 68.6 64.2 / 66.8 +3.6 / −1.8 TaskBench DL (plan acc.) 4B / 27B 54.8 / 67.8 58.2 / 68.2 +3.4 / +0.4 UltraTool (plan acc.) 4B / 27B 51.8 / 53.6 49.2 / 52.0 −2.6 / −1.6 τ2 airline (pass %) 27B 48.0 49.3 +1.3 τ2 retail (pass %) 27B 57.0 64.9 +7.9 τ2 telecom (pass %) 27B 43.0 50.0 +7.0 Table 8: Effect of the reviewer on the same planner. Review helps most where the planner is weak or has to abstain. On BFCL it lifts irrelevance from 65.4 to 89.6 (Non-Live) and from 54.1 to 86.2 (Live), because the planner calls a tool when none fits and the gate catches this; it adds 0.8 points of accuracy on Non-Live. It helps the 4B planner on every TaskBench domain (+2.4 to +3.6), and the 27B planner on τ2 retail (+7.9) and telecom (+7.0). The airline gain (+1.3) is within the spread of its three trials (52.0 / 48.0 / 48.0), and the retail gain is likely optimistic (Section 5.2). Review does not help a strong planner on multi-step plans. The 27B planner loses 2.8 and 1.8 points on TaskBench HuggingFace and Multimedia, and both planners lose accuracy on UltraTool (−2.6 and −1.6). In these cases JEV flags many correct plans (false alarms of 46% and 69% for the 27B on HuggingFace and Multimedia), and the editor changes or reorders chains that were already right, which mainly hurts link F1. Review pays when the planner leaves clear errors for a cheap gate to find; for a strong planner on multi-step plans it can cost accuracy, which is why we report help and harm and not accuracy alone. Further ablations are in Appendix J: the hosted JEV against the open OpenJev[6], typed IR against graph plans and the JSON view against the text view, the prompt setups, and the threshold, post-check and τ2 fixes.

## 7. Conclusions

We asked whether a small planner, guided by a cheap verifier, can match tool-calling systems that rely on a large reviewer, and whether the way a plan is written changes how safely it can be checked. Our results answer yes to both, in three findings.

• Small LLMs give similar performance to larger models with JEV. With JEV[20] deciding when a larger model is needed, a 4B planner reaches 91.2 relevance on BFCL Non-Live[15] against 91.8 for GPT-4o[13] with an o3-mini[14] reviewer, and LoRA tuning lifts it to 94.9. Similar behaviour is seen on TaskBench[18] and τ2-bench [1]. • IR representation is better than graphs and free text. On the same pipeline, typed IR is broken less by the reviewer than a graph plan (help:harm 9.1:1 vs. 3.7:1); free text was compared only in our mid-term runs. • Fewer LLM calls, lower cost. Because the 27B model runs only when JEV flags a plan or step, reviewer calls fall from 1.33 to 0.14 per task (9.5× fewer), and harm from 11.7% to 0.6%.

Our contribution is a JEV-based architecture over typed IR plans, together with a 19K-plan dataset for fine-tuning the planner. The broader lesson is that reliable tool calling does not need a large model at every step: a small planner, a typed plan and a probabilistic gate give comparable accuracy with cheaper and more predictable verification, which matters wherever actions are costly or hard to undo. The reviewer can still edit correct plans (Section 8), so selective review should be judged by help and harm, not accuracy alone.

## 8. Limitations

### 8.1 Limitations

The reviewer LLM is not good enough. The 27B editor sometimes edits a correct plan (harm 0.6 to 1.5% on BFCL), and for strong planners on TaskBench and UltraTool the planner’s own plan is better. This bounds our claim without undoing it: harm stays far below the 11.7% of the GPT-4o + o3-mini system.

The benchmarks do not stress the architecture. They are short and mostly chain-shaped, so long dependent chains, danger steps and planted errors are rare. Most runs are single trials and some comparisons are not like-for-like. The BFCL gaps (9.5× fewer calls, 19× less harm) are still well beyond the trial spread we measured.

### 8.2 Future Work

1. Proprietary planner and reviewer. We used only open models. A stronger reviewer should reduce harm, and a stronger planner shows whether the gain widens with model quality. 2. A new stress-test benchmark with long dependent chains, danger steps and planted errors, run with repeated trials.
