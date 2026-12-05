# 原文存档｜DC-Bench: Does Agent Memory Keep What Decisions Depend On?

> 来源：arXiv 2612.01503　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.01503
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

LLM agents performing multi-step tasks often need earlier observations or action outcomes that are no longer available in the current observation.
We call this information decision-critical when changing its value changes the correct next action while the task and current observation remain fixed.
Existing memory benchmarks evaluate information recovery or task execution, but do not systematically check whether changing the earlier information being tested changes the correct next action.
We introduce the Decision-Critical Memory Benchmark (DC-Bench), containing 800 trajectory pairs across eight domains spanning web, desktop, mobile, and tool use.
Each pair differs locally in earlier information but shares the same task and current observation, while requiring different next actions.
We evaluate information recoverability (L1) through a fixed reader and decision use (L2) through a fixed policy, testing whether the same memory supports recovery of decision-critical information and correct action selection.
Paired accuracy requires correct responses for both trajectories, so a default response that succeeds in only one receives no credit.
We evaluate 12 existing methods covering rule-based history retention, in-context memory, and external memory.
Their best paired accuracies are 57.5% at L1 and 27.9% at L2.
We also introduce DC-Ledger, a training-free in-context memory method that selects ledger fields by reasoning about how different values would change the correct action.
It achieves 64.6% at L1 and 37.5% at L2, outperforming the evaluated existing methods at both levels.

### 1 Introduction

Figure 1: 
A DC-Bench pair with identical current observations but different correct next actions.
Both trajectories share the task and every step except step 15: History A selects the requested Brushed steel, while History B misclicks Matt black.
Both later reach the same gift-wrap screen, where the selected color is no longer shown.
We evaluate memory at two levels.
L1: information recoverability tests whether a fixed reader can recover the selected color from the method’s memory: Brushed steel in A and Matt black in B.
L2: decision use tests whether this memory supports correct action selection by a fixed policy: Payment in A, or Browse to return and correct the color in B.
At each level, a pair receives credit only if both trajectories are answered correctly.

LLM agents now order products, book travel, and resolve support requests over multiple steps.
Their decisions often depend on earlier information that is no longer visible in the current observation.
As the interaction history grows, keeping all of it in context becomes costly, so agents rely on memory methods to manage earlier information within a limited context budget.
Common approaches retain observations and actions using fixed rules (He et al., 2024), compress the history into summaries (Kang et al., 2026; Wu et al., 2026b), or store information externally for later retrieval (Packer et al., 2024; Chhikara et al., 2025).
These choices determine what information remains available for later decisions, motivating benchmarks that evaluate agent memory.

Consider the example in Figure 1. It compares two trajectories of the task “Order the Stovetop Kettle in Brushed steel” that differ only at step 15: the agent selects Brushed steel in one and accidentally clicks Matt black in the other.
Both reach the same gift-wrap screen, which no longer shows the selected color. The agent should click “Payment” if it selected Brushed steel, but “Browse” to return and correct the color if it selected Matt black.
If memory loses the selected color, the agent cannot distinguish the two trajectories, which require different next actions.
The selected color illustrates what we call decision-critical information: a detail in an earlier observation or action outcome that, if changed, would change the correct next action while the current observation remains the same.
Success on a single trajectory does not show that the agent used its memory to choose the next action.
For example, an agent that always clicks “Payment” succeeds on the Brushed steel trajectory without remembering the color at all.

Existing benchmarks ask questions about earlier conversations, as in
LoCoMo (Maharana et al., 2024) and LongMemEval (Wu et al., 2025), or evaluate
tool calls and task execution that depend on earlier information, as in
Mem2ActBench (Shen et al., 2026),
MemGUI-Bench (Liu et al., 2026), and
MemoryArena (He et al., 2026).
However, these benchmarks do not systematically use controlled trajectory
pairs to establish that the tested information is decision-critical:
that changing its value changes the correct next action.
Their evaluations can also credit a default response that succeeds on one
history even when the agent does not remember or use the relevant information.

To address this gap, we introduce the Decision-Critical Memory Benchmark (DC-Bench), a counterfactual benchmark evaluating whether memory methods preserve decision-critical information and support correct decisions.
DC-Bench contains 800 trajectory pairs from 420 tasks across eight domains spanning web, desktop, mobile, and tool-use settings.
Within each pair, the two trajectories differ only in one earlier observation or action outcome; they have the same task, current observation, and available actions, but require different next actions.
We evaluate each pair at two levels to separate cases where memory loses the information from cases where the agent fails to use information that remains in memory.
Information recoverability (L1) tests whether a fixed reader can recover the decision-critical information from the method’s memory.
Decision use (L2) tests whether this memory supports correct action selection by a fixed policy.
At each level, we report paired accuracy: a pair receives credit only when both responses are correct, so the agent that always clicks “Payment” receives no L2 credit for the kettle pair.
We evaluate 12 existing memory methods across three categories: rule-based history retention, in-context memory, and external memory.
The best existing method achieves 27.9% paired accuracy at L2, compared with 41.7% for the full history.

We also introduce the Decision-Critical Ledger (DC-Ledger), a simple, training-free, in-context memory compression method designed around decision-critical information.
The model uses the task and available observations to infer which fields are decision-critical.
For each field, it reasons about how different values would change the correct action for a current or later decision.
On DC-Bench, DC-Ledger achieves 64.6% paired accuracy at L1 and 37.5% at L2, compared with 57.5% for MemGPT (Packer et al., 2024) at L1 and 27.9% for Magentic-One (Fourney et al., 2024) at L2, the best existing methods at each level.

In summary, we make three contributions.
(i) DC-Bench, which constructs trajectory pairs in which changing an earlier observation or action outcome changes the correct next action, and measures information recoverability and decision use with paired accuracy.
(ii) A comparison of 12 existing memory methods across eight domains, covering rule-based history retention, in-context memory, and external memory.
(iii) DC-Ledger, a training-free memory compression method, together with an analysis of its design choices and accuracy–token trade-offs.

### 2 Related Work

#### General agent benchmarks.

Agent benchmarks evaluate task completion across web
(WebArena (Zhou et al., 2023)), desktop
(OSWorld (Xie et al., 2024)), mobile
(AndroidWorld (Rawles et al., 2025)), and tool-use
(τ-bench (Yao et al., 2024)) environments.
Correct decisions can depend on earlier observations or action outcomes
absent from the current observation, motivating benchmarks that examine
whether agents retain and use this information.

#### Memory-focused benchmarks.

Memory-focused benchmarks test information recovery and reasoning over
earlier interactions (Tan et al., 2025; Hu et al., 2026).
Question-based evaluations cover earlier
conversations (Maharana et al., 2024; Wu et al., 2025; Tavakoli et al., 2026; Cheng et al., 2026)
and agents’ interactions with tools and
applications (Zhao et al., 2026; Wu et al., 2026a).
Other benchmarks evaluate task execution that depends on earlier information:
tool calls in Mem2ActBench (Shen et al., 2026),
mobile tasks in MemGUI-Bench (Liu et al., 2026), and
sequences of interdependent tasks in MemoryArena (He et al., 2026).

#### Information recovery and decision use.

An incorrect action can result from a memory method failing to retain
necessary information or a policy failing to use information that remains
available, motivating separate tests of information recovery and decision use.
AMemGym (Cheng et al., 2026) queries relevant user information and
separately checks whether the assistant uses it to answer questions correctly.
Mem2ActBench (Shen et al., 2026) analyzes tool-call errors,
distinguishing missing retrieved evidence from evidence that was retrieved
but not used correctly.

#### Memory methods.

We group existing approaches into rule-based history retention,
in-context memory, and external memory.
Rule-based history retention keeps observations and actions using fixed
rules, as in the WebArena baseline (Zhou et al., 2023) and
WebVoyager (He et al., 2024).
In-context memory methods compress history into summaries or structured
records:
ReSum (Wu et al., 2026b) periodically summarizes interaction history,
ACON (Kang et al., 2026) optimizes instructions for compressing observations and
history, and Magentic-One (Fourney et al., 2024) maintains task and progress
ledgers.
External memory methods store information outside the active context and
retrieve it when needed.
BM25 and dense retrieval search stored history, while
Mem0 (Chhikara et al., 2025) extracts and updates stored facts.
MemGPT (Packer et al., 2024) maintains memory in the prompt and lets the model use
tools to edit it, save information externally, and search stored information.

### 3 DC-Bench

#### 3.1 Setting and Evaluation Target

DC-Bench evaluates whether memory methods preserve decision-critical information and support correct action selection. Each dataset example contains two recorded trajectories for the same task. Each trajectory provides the task instruction, the history of earlier observations and actions, and the current observation. A memory method determines what information from the history remains available for choosing the next action.

Correct decisions can depend on earlier information absent from the current observation. This information is decision-critical when the agent needs its value to choose correctly between actions: different values lead to different correct actions. Our construction establishes this dependence through paired trajectories that differ in the tested information and require different next actions.

We separately evaluate information recoverability (L1) and decision use (L2). An incorrect action can result from the memory method failing to retain necessary information or the policy failing to use retained information to select the correct action. These tests examine how well the memory method supports both recovering the information and using it for action selection.

#### 3.2 Construction

We construct pairs using one core criterion and four supporting criteria. The core criterion establishes that the information is decision-critical. The supporting criteria isolate the effect of changing that information, determine correct actions from task requirements, and ensure that the information was relevant and available to remember.

#### Decision-critical information.

We construct two trajectories in which changing an earlier observation or action changes the correct next action. The modified observation or action occurs several steps before the action being evaluated, so the agent must retain the information across those steps.

#### Controlled context.

To isolate the effect of the decision-critical information, both trajectories have the same task instruction and current observation. They differ only in a local part of the history containing that information; all other recorded steps remain identical. For example, consider the task “Order the Stovetop Kettle in Brushed steel. If a live offer is available, apply the offer code.” Modifications can be of four types:

• 
Wrong action: one trajectory selects the requested Brushed steel color, while the other selects Matt black.

• 
Failed action: applying the offer code succeeds in one trajectory but returns an error and leaves the code unapplied in the other.

• 
Omitted action: applying the offer code is performed in one trajectory and omitted from the other.

• 
Different observation: the actions are unchanged, but an earlier observation reports that an offer is available in one trajectory and unavailable in the other.

#### Task-grounded correctness.

The correct action in each trajectory must follow from the task’s requirements and the decision-critical information in its history. For each domain, we specify what each action does and which conditions must hold for the task to be complete. A program tracks facts such as the selected color and whether an offer code has been applied. We compute the correct next-action label for each trajectory using these recorded facts, the task requirements, and the programmed action rules. The labeling procedure is described in Appendix H.

#### Foreseeable importance.

To evaluate retention of task-relevant information, the instruction must give the agent a reason to remember the information when it encounters it. In the kettle example, the requested color and conditional offer instruction establish why the selected color and offer status matter.

#### Available evidence.

To test memory retention, we require the decision-critical information to be available in earlier parts of the trajectory but absent from the current observation. In Figure 1, the earlier interaction reveals the selected kettle color, but the current gift-wrap screen does not.

We retain only pairs satisfying all five criteria. Automated checks, LLM review, and human inspection assess trajectory consistency, label correctness, ambiguity, and unintended answer cues. Detailed checks and audit results appear in Appendix J.

#### 3.3 Evaluation

Construction establishes that the tested information is decision-critical by verifying that changing it changes the correct action. Evaluation tests whether memory preserves that information and supports correct action selection in both trajectories.

Through a unified interface, each method receives the task instruction, recorded history, and current observation and constructs its memory before L1 and L2 evaluation. We use the same resulting memory for separate L1 and L2 tests. Method-specific history selection, compression, and retrieval procedures are described in the experimental setup.

#### Information recoverability (L1).

Information recoverability tests whether the memory produced by the method preserves decision-critical information in a form that a fixed reader can recover. The reader answers an explicit question using this memory, such as “Which color of the Stovetop Kettle did the agent select?”

#### Decision use (L2).

Decision use tests whether a fixed policy can select the correct next action using the memory produced by the method. The policy receives this memory, the task instruction, and the current observation and must identify and use the relevant earlier information to choose its next action. In Figure 1, it should select “Payment” after selecting Brushed steel, or “Browse” to return and correct a Matt black selection.

Both L1 and L2 are multiple-choice tests, and each trajectory is evaluated independently. We report paired accuracy separately for L1 and L2:

| PairAcc=1N∑i=1N[y^i,1=yi,1∧y^i,2=yi,2],Pair\ Acc={1}{N}_{i=1}^{N}1[{y}_{i,1}=y_{i,1}{y}_{i,2}=y_{i,2}], |
where NN is the number of pairs, and y^i,j{y}_{i,j} and yi,jy_{i,j} are the predicted and correct answers for trajectory jj in pair ii. A pair scores 1 only when both answers are correct, and 0 otherwise. An agent that ignores memory and always selects “Payment” receives no credit for the L2 pair in Figure 1 because the other trajectory requires “Browse.”

#### 3.4 Coverage and Usability

| Domain |
| Reference |
| Tasks |
| Pairs |
| Web |
| Northwind |
| WebArena |
| 55 |
| 100 |
| Railplan |
| Mind2Web |
| 55 |
| 100 |
| Tabletop |
| Mind2Web |
| 55 |
| 100 |
| Gatefold |
| Mind2Web |
| 55 |
| 100 |
| Carousel |
| VWA |
| 50 |
| 100 |
| Desktop |
| Deskflow |
| OSWorld |
| 50 |
| 100 |
| Mobile |
| PocketFlow |
| AndroidWorld |
| 50 |
| 100 |
| Tool use |
| RetailDesk |
| τ-bench |
| 50 |
| 100 |
| Total |
| 420 |
| 800 |
Table 1: 
Coverage of DC-Bench.
Reference: the benchmark on which each domain is modeled
(VWA: VisualWebArena).
Tasks: number of task instructions defined for each domain.
Pairs: number of released trajectory pairs.

We define 420 tasks across eight domains spanning web, desktop, mobile,
and tool use (Table 1).
Each task specifies a goal and any conditions the agent must satisfy.
A task can yield multiple trajectory pairs by varying the earlier
information changed or the later step at which the next action is evaluated.
The released evaluation set contains 800 pairs, with 100 pairs per domain,
covering the four modification types and a range of
historical distances, defined as the number of steps between the
modified interaction and the action being evaluated.

We use established agent observation formats: accessibility trees for websites, textual lists of interface elements for desktop and mobile environments, and function calls with structured results for tool use (Appendix I, Figure 4). The release also includes the HTML source and screenshots of interface pages so that researchers can inspect their layout and content.

Evaluation runs offline on fixed trajectories and requires no live environment setup. The unified interface and scoring protocol (Appendix K) support a wide range of memory methods, including history retention, in-context compression, and external memory with retrieval.

### 4 Method: DC-Ledger

We introduce the Decision-Critical Ledger (DC-Ledger), a training-free, in-context memory compression method designed to preserve decision-critical information.
Agents use memory to make task decisions.
Memory should therefore preserve the information needed to choose the correct action.
When changing a historical value changes the correct action, memory must preserve that distinction.
DC-Ledger maintains a ledger: a table of task information kept in the agent’s context.
Each row tracks a field, such as the selected product color or whether a discount was applied.
Given the task, DC-Ledger reasons about how a field’s value could affect a current or later decision.
It identifies the field as decision-critical and retains it when it judges that changing the value would change the correct action.

DC-Ledger constructs the ledger from fields identified as decision-critical and updates it as new evidence arrives.
Each row records what the task requires, what has been observed, and how the observed value affects the required action.
During an update, DC-Ledger fills or revises observed values and adds or refines fields when it identifies additional decision-critical information.
If a decision-critical value has not been observed or the evidence is ambiguous, the ledger records it as unresolved.
The ledger therefore distinguishes what the agent knows from what it still needs to establish for the relevant decisions.

In addition to the ledger, DC-Ledger keeps a short event log and a raw tail.
The event log records the action history behind ledger values, such as why a discount application failed.
The raw tail preserves recent actions and their following observations verbatim, retaining eight steps after each rewrite.
Appendix C gives detailed settings.

### 5 Experiments

#### 5.1 Experimental Setup

#### Protocol.

We evaluate all 800 history pairs at two levels: whether the relevant information can be recovered from memory (L1) and whether the agent chooses the correct action (L2). Both use paired accuracy, which requires correct responses for both histories. Each method builds its memory from the same recorded histories, without seeing the L1 question. We use Qwen3.8-27B (Qwen Team, 2026) whenever a method needs an LLM to create or update memory. The same model chooses the next action. At L1, a fixed reader, Qwen3.5-9B (Qwen Team, 2026), receives the task and memory and answers the recall question. At L2, the agent receives the task, rules, memory, and current observation, without the L1 question or answer. Both evaluations use the same saved memory.

#### Baselines.

We compare DC-Ledger with 12 approaches to managing history: five rule-based history retention methods, following Agent-S3 (Gonzalez-Pumariega et al., 2025), WebVoyager (He et al., 2024), SteP (Sodhi et al., 2024), MindAct (Deng et al., 2023), and the WebArena baseline (Zhou et al., 2023); three in-context memory methods, ReSum (Wu et al., 2026b), ACON (Kang et al., 2026), and Magentic-One’s task ledger (Fourney et al., 2024); and four external memory methods, BM25 retrieval (Robertson and Zaragoza, 2009), dense retrieval (Reimers and Gurevych, 2019), an adapted MemGPT configuration (Packer et al., 2024), and Mem0 (Chhikara et al., 2025). All use the same agent without additional training; Appendix C gives their settings and adaptations. For each pair, the agent writes a search query from the task and current observation, without seeing either history or the L1 question. All four external-memory methods use this query for both histories (Appendix D). We also evaluate full history and the most recent steps that fit within 6,144 tokens.

#### 5.2 Finding 1: Correct on One History Is Not Enough

| L1: information recoverability |
| L2: decision use |
| Median |
| Method |
| All |
| Web |
| Desk. |
| Mob. |
| Tool |
| All |
| Web |
| Desk. |
| Mob. |
| Tool |
| tokens |
| References |
| Full history |
| 76.0 |
| 88.6 |
| 54.0 |
| 39.0 |
| 72.0 |
| 41.7 |
| 50.8 |
| 18.0 |
| 31.0 |
| 31.0 |
| 17.6k |
| Recent steps, 6k-token budget |
| 46.8 |
| 56.8 |
| 33.0 |
| 6.0 |
| 51.0 |
| 18.9 |
| 20.2 |
| 27.0 |
| 3.0 |
| 20.0 |
| 6.6k |
| Rule-based history retention |
| Last 8 obs. + all actions (Agent-S3) |
| 40.7 |
| 47.2 |
| 27.0 |
| 20.0 |
| 43.0 |
| 20.1 |
| 23.8 |
| 16.0 |
| 13.0 |
| 13.0 |
| 3.9k |
| Last 3 obs. + all actions (WebVoyager) |
| 28.7 |
| 33.0 |
| 18.0 |
| 16.0 |
| 31.0 |
| 9.8 |
| 11.8 |
| 7.0 |
| 5.0 |
| 7.0 |
| 2.7k |
| Current obs. + all actions (SteP) |
| 25.9 |
| 30.2 |
| 15.0 |
| 14.0 |
| 27.0 |
| 4.1 |
| 5.4 |
| 2.0 |
| 4.0 |
| 0.0 |
| 1.5k |
| Current obs. + last 5 actions (MindAct) |
| 6.0 |
| 7.0 |
| 1.0 |
| 3.0 |
| 9.0 |
| 1.1 |
| 1.6 |
| 0.0 |
| 0.0 |
| 1.0 |
| 0.8k |
| Current obs. + last action (WebArena) |
| 1.1 |
| 1.2 |
| 1.0 |
| 1.0 |
| 1.0 |
| 1.1 |
| 1.8 |
| 0.0 |
| 0.0 |
| 0.0 |
| 0.8k |
| In-context memory |
| ReSum (Wu et al., 2026b) |
| 42.6 |
| 49.8 |
| 34.0 |
| 3.0 |
| 55.0 |
| 14.0 |
| 17.4 |
| 9.0 |
| 0.0 |
| 16.0 |
| 2.9k |
| ACON (Kang et al., 2026) |
| 53.9 |
| 62.8 |
| 38.0 |
| 28.0 |
| 51.0 |
| 23.1 |
| 29.2 |
| 15.0 |
| 6.0 |
| 18.0 |
| 3.0k |
| Magentic-One (Fourney et al., 2024) |
| 54.2 |
| 60.8 |
| 40.0 |
| 43.0 |
| 47.0 |
| 27.9 |
| 29.0 |
| 30.0 |
| 16.0 |
| 32.0 |
| 4.8k |
| External memory (agent-written query) |
| BM25 retrieval |
| 18.6 |
| 19.6 |
| 12.0 |
| 9.0 |
| 30.0 |
| 6.8 |
| 7.0 |
| 9.0 |
| 6.0 |
| 4.0 |
| 2.6k |
| Dense retrieval |
| 20.4 |
| 20.8 |
| 20.0 |
| 13.0 |
| 26.0 |
| 6.2 |
| 6.0 |
| 6.0 |
| 7.0 |
| 7.0 |
| 2.4k |
| MemGPT (Packer et al., 2024) |
| 57.5 |
| 66.2 |
| 49.0 |
| 26.0 |
| 54.0 |
| 26.4 |
| 33.6 |
| 17.0 |
| 6.0 |
| 20.0 |
| 6.8k |
| Mem0 (Chhikara et al., 2025) |
| 28.0 |
| 32.2 |
| 17.0 |
| 13.0 |
| 33.0 |
| 8.1 |
| 9.0 |
| 7.0 |
| 6.0 |
| 7.0 |
| 1.3k |
| Ours |
| DC-Ledger |
| 64.6 |
| 68.6 |
| 66.0 |
| 45.0 |
| 63.0 |
| 37.5 |
| 42.8 |
| 36.0 |
| 23.0 |
| 27.0 |
| 5.7k |
| Random choice |
| ≈1313 |
| ≈11 |
Table 2: Paired accuracy (%) on DC-Bench (800 pairs: 500 web, 100 each for desktop, mobile and tool use). A pair counts only if both of its histories are answered correctly, so an agent that ignores its history scores 0. Rule-based retention methods are named by what they keep, with the agents that use them; obs.: observation. Median tokens: median prompt length at the decision, including the instruction, rules, current observation and actions. Random choice: uniform among each question’s options. Bold: best method other than the references; ours is significantly better than every other non-reference method at both levels (Appendix A).

| L1 |
| L2 |
| Method |
| Hist. |
| Pair |
| Hist. |
| Pair |
| One |
| Same |
| Full history |
| 87.8 |
| 76.0 |
| 70.3 |
| 41.7 |
| 57.1 |
| 44.1 |
| Recent steps, 6k |
| 70.6 |
| 46.8 |
| 53.1 |
| 18.9 |
| 68.4 |
| 59.1 |
| SteP window |
| 61.8 |
| 25.9 |
| 46.4 |
| 4.1 |
| 84.6 |
| 79.2 |
| ReSum |
| 68.4 |
| 42.6 |
| 49.5 |
| 14.0 |
| 71.0 |
| 61.8 |
| ACON |
| 75.1 |
| 53.9 |
| 58.2 |
| 23.1 |
| 70.1 |
| 57.1 |
| Magentic-One |
| 75.6 |
| 54.2 |
| 61.6 |
| 27.9 |
| 67.4 |
| 52.5 |
| MemGPT |
| 77.8 |
| 57.5 |
| 60.6 |
| 26.4 |
| 68.4 |
| 58.4 |
| Mem0 |
| 61.1 |
| 28.0 |
| 45.6 |
| 8.1 |
| 74.9 |
| 66.6 |
| Ours |
| 81.1 |
| 64.6 |
| 66.4 |
| 37.5 |
| 57.9 |
| 41.8 |
Table 3: Per-history and paired accuracy (%, 800 pairs). Hist.: share of individual histories answered correctly. Pair: both correct. One: pairs with exactly one correct action. Same: pairs with exactly one correct action in which the agent chose the same action for both histories.

Scoring each history separately can hide failures to distinguish histories that require different actions (Table 3). At L2, SteP answers 46.4% of histories correctly, compared with 66.4% for our method, but their paired accuracies are 4.1% and 37.5%. In 79.2% of all pairs, SteP chooses the same action for both histories and gets exactly one correct. Even with full history, this occurs in 44.1% of pairs. Individual scoring credits the correct answer despite the failure on the other history; paired scoring requires both actions to be correct.

Under paired scoring, DC-Ledger reaches 64.6% at L1 and 37.5% at L2 (Table 2), exceeding the strongest existing methods: MemGPT at L1 (57.5%) and Magentic-One at L2 (27.9%). Full history remains higher overall (76.0% L1 and 41.7% L2). At L2, our method leads the existing approaches on web, desktop, and mobile, but trails Magentic-One on tool use (27.0% versus 32.0%). On desktop, it exceeds full history (36.0% versus 18.0%).

#### 5.3 Finding 2: Recoverable Information Is Not Always Used

Paired accuracy tests whether the agent handles both histories correctly, but an action error alone does not show whether memory lost the relevant information. We therefore examine pairs where the reader answers both L1 questions correctly. Among these pairs, the agent chooses at least one wrong action in 52.8% of cases with full history and 59.4% with DC-Ledger. Information that the reader can recover does not always lead to correct decisions. Because L1 and L2 use different models and prompts, these outcomes do not isolate the cause of each error.

Methods with similar recovery accuracy can also differ in action accuracy. ACON and Magentic-One score 53.9% and 54.2% at L1, but 23.1% and 27.9% at L2. Recovery scores alone therefore give an incomplete picture of how memory supports decisions.

One case illustrates this failure. A task requires applying an offer code, but two attempts fail in history B. Our memory records the failures, and the reader correctly answers that no code is applied. At the later gift screen, the agent nevertheless proceeds to payment in both histories instead of returning to the basket in B to apply the required code.

#### 5.4 Finding 3: More History Is Not Always Better

Figure 2: L2 paired accuracy against median decision-prompt length. DC-Ledger achieves similar accuracy to retaining recent raw steps with about one-third as many prompt tokens. The grey line connects the reported raw-history results at budgets of 2k, 6k, 12k, and 24k tokens.

#### Prompt length.

DC-Ledger reaches 37.5% L2 accuracy with a median decision prompt of 5.7k tokens (Figure 2). Keeping recent raw steps reaches 18.9% at 6.6k tokens and needs about three times as many tokens to achieve similar accuracy (38.1% at 17.6k). ACON, MemGPT, and Magentic-One also improve on keeping raw steps at comparable prompt lengths. These counts cover the decision prompt, excluding the cost of writing or searching memory.

Figure 3: L2 paired accuracy by recall distance, measured in steps between the historical change and the decision. DC-Ledger remains close to full history beyond 20 steps, while rule-based retention and summaries perform poorly. Each band contains about 200 pairs.

#### Recall distance.

We next test whether these smaller memories remain effective when the relevant information lies further back. Beyond 20 steps, Agent-S3 retention and ReSum each reach only 2.9% L2 accuracy, and recent steps within 6k tokens reach 0.6% (Figure 3). Full history and DC-Ledger maintain 34.3% and 33.7%, and Magentic-One and MemGPT degrade less, keeping 27.4% and 21.1%. Rule-based retention and summaries also perform poorly on changed observations, which usually lie far from the decision (Appendix G).

#### 5.5 Method Ablations

| Variant |
| L1 |
| L2 |
| Tokens |
| Rewrite every step |
| 38.3 |
| 11.7 |
| 1.2k |
| Rewrite at a 400-token budget |
| 41.3 |
| 13.7 |
| 0.9k |
| Rewrite at a 4k-token budget |
| 45.0 |
| 27.7 |
| 3.5k |
| Rewrite at 6k, keep the last 8 steps |
| 51.0 |
| 35.0 |
| 6.0k |
| + event log (ours) |
| 67.7 |
| 36.0 |
| 6.3k |
| Full history (reference) |
| 73.0 |
| 37.7 |
| 22.1k |
Table 4: Building up DC-Ledger from a state rewritten at every step (paired accuracy, %; Railplan, Deskflow and RetailDesk, 300 pairs). Rewriting the state less often raises decision accuracy most; the event log raises recoverability most.

#### Rewriting and recent steps.

To examine which design choices contribute to these results, we evaluate variants on 300 pairs from Railplan, Deskflow, and RetailDesk (Table 4). Rewriting memory when it exceeds 4k tokens rather than after every step raises L2 accuracy from 11.7% to 27.7%. Raising the threshold to 6k and keeping eight raw steps raises it to 35.0%; this comparison changes both settings, so it does not isolate their effects. A 2k threshold achieves 39.7% with a 4.2k-token decision prompt. Appendix F reports other thresholds and numbers of retained steps.

#### Event log.

Adding the event log raises L1 accuracy from 51.0% to 67.7%, while L2 changes from 35.0% to 36.0%. Its main observed benefit is improved information recovery, reinforcing Finding 2: better recovery need not produce a comparable improvement in decisions.

#### 5.6 Benchmark Ablations

Without history, L2 paired accuracy is 0.0% across all 800 pairs, as expected when identical current observations require different actions. Reducing each decision to five options changes full-history accuracy from 41.7% to 41.0%, suggesting that the number of available actions is not the main source of difficulty. Appendix B reports these checks and additional tests of the rules and historical changes.

#### 5.7 End-to-End Evaluation

The preceding experiments evaluate decisions after fixed histories. To assess usefulness during complete tasks, we also evaluate AppWorld (Trivedi et al., 2024), using the same agent and a 4,000-token history budget for each method. On the 142 tasks with completed evaluation runs for all methods, DC-Ledger achieves 66% task goal completion, compared with 67% for ReSum, 68% for MemGPT, and 59% for truncated history. On the 71 tasks with the highest average turn count across methods, ours reaches 62%, against 47% for truncated history and 63% for MemGPT (Appendix L). The method is competitive on complete tasks, but this does not establish that DC-Bench rankings predict task completion.

### 6 Conclusion

Agent memory should be judged by whether it supports correct decisions. DC-Bench tests this with paired histories that share the task and current observation but require different next actions. Measuring recoverability and action selection separately shows that recall alone gives an incomplete picture of memory, and that existing approaches lose information that lies far back. DC-Ledger reaches 37.5% paired action accuracy, against 41.7% for the full history, with about a third of the prompt tokens. We release the benchmark and its evaluation harness.

### Limitations

#### Controlled environments.

DC-Bench uses synthetic environments so that history differences can be controlled and correct actions computed. Real applications have changing interfaces, noisy observations, and tasks with less explicit requirements. The desktop, mobile, and tool-use domains also follow staged workflows rather than unrestricted application use. Matching the observation formats of established benchmarks does not reproduce their full interaction complexity.

#### Fixed histories.

We evaluate decisions after supplied histories rather than trajectories generated by the evaluated agent. This makes comparisons between memory methods consistent, but does not measure how memory affects exploration, subsequent observations, or the accumulation of errors over a complete task.

#### Model dependence.

All memory-writing and action-selection results use one agent model. Other models may preserve or use information differently, changing the method rankings. L1 also uses one reader model: information that this reader cannot recover may still be present in memory. Because L1 and L2 use different models and tasks, their score difference does not directly count failures to use remembered information.

#### Serialized observations.

Methods process textual histories rather than interacting directly with browsers, operating systems, or mobile applications. Tool calls and results are serialized as text rather than supplied as native multi-turn API messages. Desktop and mobile histories include element names alongside their screen-specific indices, which may make earlier actions easier to interpret.

#### Action labels and verification.

Correct actions depend on disclosed environment conventions, including completing outstanding requirements in order and taking the shortest route. These conventions make answers unique, but another reasonable action can be marked incorrect if it violates them. Automated checks, independent model reviews, and author inspection reduce label and construction errors without ruling out every error.

#### AppWorld coverage.

The AppWorld comparison covers 142 tasks for which all five methods finished their evaluation runs; tasks with missing runs due to technical failures are excluded. These exclusions may affect the reported comparison. AppWorld provides an external evaluation of the method, but does not establish that DC-Bench scores predict overall task completion.

### Ethical Considerations

DC-Bench supports research on whether agent memory preserves information
needed for correct decisions. Its controlled synthetic tasks do not
establish that a memory method is safe to deploy in real applications.
Agent memory can retain sensitive information beyond its intended use
or support incorrect actions when retained information is outdated.
Practical deployments should therefore limit retention of sensitive
information and require appropriate authorization for consequential actions.
