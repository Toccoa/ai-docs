# 原文存档｜Penro Loop: The Endless Ascent Inside a Finite Context Window

> 来源：arXiv 2612.27532　｜　日期：2026-12-16
> 原文链接：https://arxiv.org/abs/2612.27532
> 说明：本文件为原文存档（arXiv HTML 清洗），供与中文译文对照；已截去参考文献。

---

### Abstract

In a standard agent loop, context grows continuously as a task progresses. Even with prefix KV caching, repeatedly reading an ever-expanding history incurs steep inference cost. Enlarging the context window merely postpones the point at which the run is interrupted by capacity exhaustion, while compressing a longer history into a bounded summary increases the risk of losing critical details. Moreover, irrelevant or superseded history can interfere with model reasoning, so a longer context does not necessarily yield higher task quality.

We introduce Penro Loop, a training-free context self-management method that enables the task-executing model to combine task semantics with inference cost, autonomously deciding when to organize context, what information to retain, and when to recall original text through a multi-level summary directory.

Across our two primary models, Penro Loop increases aggregate multi-turn data-analysis accuracy at a 128K window from 69.0% to 70.3% while reducing cost by 19%, and raises average multi-stage software engineering score at 272K from 0.773 to 0.893 while reducing cost by 41%. At a 1M window, Penro Loop answers 16 and 15 more questions correctly across a continuous 145-question session on the two primary models while reducing cost by 93% and 86%, respectively. Across all four primary 1M runs (two data-analysis sessions and two software migrations), total cost drops by 90%.

Cross-window experiments further show that on both models evaluated across all three window sizes, Penro Loop achieves its highest data-analysis score at 272K. On the lightweight model DeepSeek-V4.1-Flash in the 1M continuous 145-question setting, the default threshold scores lower on average than the native policy; doubling the organization threshold raises the three-run mean from 55.7 (Native) to 58.3 correct answers while lowering average cost by 24%. Code and the frozen paper release (v1.0-paper, preset paper-v1) are available at github.com/muzhi-xie/penro-loop.

## 1 Introduction

In a standard agent loop, a language model chooses its next action from the dialogue history and prior tool outputs. Each step appends a new action and observation to the history, becoming part of the input to the next turn [19, 13]. As a task progresses, the model reads more and more tokens, even though the information genuinely needed for the next step rarely grows at the same rate.

Consider multi-turn data analysis. To answer a single question, an agent may inspect schemas, debug scripts, and verify intermediate tables before obtaining a statistic. The next question may need only that result and the filtering rule used to compute it. Keeping the full trace forces every subsequent call to re-read error logs, discarded scripts, and intermediate tables. Yet reducing the summary to a bare number risks comparing two results computed under incompatible definitions on a later turn.

Enlarging the context window delays capacity exhaustion without eliminating this trade-off. Even when prefix caching hits, repeatedly reading historical tokens still incurs billing charges, and models do not always use long-context evidence effectively [7]. In the example above, leaving obsolete intermediate results alongside corrected conclusions can distract later reasoning. Waiting until the window is nearly full to summarize both interrupts ongoing work and forces a longer trace into a bounded summary, increasing the chance of dropping essential details.

Why not, then, summarize immediately after every subtask? Generating a summary requires inference, and rewriting earlier messages can invalidate cached prefixes. If a task is about to finish, leaving the original trace in place is cheaper. If the same intermediate tables would otherwise be re-read hundreds of times, organizing early can pay off even when the window is far from full. Whether an organization step is economically worthwhile depends on whether future read savings outweigh the costs of editing, cache rebuilding, and any subsequent recall or rework.

The context window determines the maximum information a model can see; context self-management determines what information it should actually see at each step. Inside a finite window, can the task-executing model autonomously decide when to organize, what to keep, and when to retrieve original text—maintaining or improving task quality while lowering the cost of long-horizon execution?

*Table 1: Three problems in agent context.*

```
Research problem | Core question | Representative work
Context Compression | How can a piece of context be represented more compactly? | LLMLingua-2 [9]
Context Management | Which spans should be retained, archived, or restored? | MemGPT [8]
Context Self-Management | Can the task model itself decide what to see on the next step? | AgentFold [20], VISTA [17]
```

Table 1 contrasts these three problems, which overlap in practice. AgentFold learns to fold history at varying granularities, while VISTA exposes span lengths, recency, and remaining budget to the model. Here we investigate a complementary question: when history can be archived losslessly and recalled on demand, when do expected future read savings justify the cost of organizing it?

Every step of the Penrose stairs climbs higher, yet a full circuit brings the walker back to the starting elevation [10, 3]. Inspired by this structure, we propose Penro Loop. After completing each stage, the agent can archive finished work and reclaim space for the next stage, allowing task progress to advance continuously while active context length repeatedly returns to a low baseline.

Penro Loop unifies provider-side KV-cache reuse and pricing, the active context window, a multi-level summary directory, and a lossless local disk archive into a single decision framework. The runtime estimates the expected economic payoff of organizing from cache pricing, active context state, and observed access patterns, and emits an advisory to the model. The task-executing model combines that signal with its current goal to decide whether to accept the advisory, which spans to fold, and which details must remain verbatim.

*Figure 1: Design idea and mechanism of Penro Loop. (A) A finite window paired with a continuously growing archive. (B) The model folds history and recalls original text through the provenance graph (multi-level summary directory). (C) The model issues a read-only consultation to a parallel branch via the version tree.*

Returning to the data-analysis example, the model keeps the statistical conclusion and its filtering rule in the active window while archiving the scripts and intermediate tables. If the user later asks to verify a specific record, the model can expand the multi-level summary directory—even after several rounds of merged summaries—locate the original table, and retrieve the exact row (Figure 1).

In one long-horizon data-analysis run, the agent read 12,339 tokens on call 44. By call 71, after completing multiple additional analysis steps, its input was only 12,292 tokens (Figure 5). Active input length returned nearly to its earlier level while all intervening work remained verifiable through summaries and disk archives.

Main Contributions

- • Context economics. We formulate a cost–benefit framework for context organization that quantifies read savings against editing, cache-rebuild, recall, and rework costs, and derives the minimum number of subsequent calls required to break even (Section 2).
- • Context self-management. We introduce Penro Loop, where a lightweight runtime estimates organization payoff and the task model decides when to fold and what evidence to retain. The model can recall exact text through a multi-level summary directory and revisit prior decision states through a version tree (Section 3).
- • Task quality and execution cost. At a 1M window, compared with Native, Penro Loop helps Astra and Sol 6.1 answer 16 and 15 more questions correctly in the continuous 145-question session while cutting cost by 93% and 86%. On the eight-stage software migration, scores rise from 0.984 to 0.993 and from 0.851 to 0.866 while cutting cost by 85% and 65%. Total cost across all four runs drops by 90% (Section 4).
## 2 Context Economics

If an intermediate table will be read only once more, keeping it verbatim is usually cheapest. If it will be re-read on every subsequent call, archiving the table and keeping only its conclusion and filtering rule can be substantially less expensive. The trade-off hinges on how many tokens are saved per call and how many calls remain.

### 2.1 Finite Windows and Context Cost

Suppose a native policy triggers summarization whenever input length exceeds W\_{\mathrm{th} } tokens. At the start of subtask k, system prompts, tool definitions, user messages, and accumulated history occupy B\_{k} tokens, leaving an effective headroom of W\_{\mathrm{eff},k}=W\_{\mathrm{th} }-B\_{k} below the trigger threshold. If subtask k adds at most w\_{k}^{\mathrm{peak} } new tokens at its peak, the condition for completing the subtask without triggering capacity-driven summarization is

```
 | W_{\mathrm{eff},k}=W_{\mathrm{th} }-B_{k},\qquad w_{k}^{\mathrm{peak} }\leq W_{\mathrm{eff},k}. |  | (1)
```

Both enlarging the window and organizing early increase W\_{\mathrm{eff},k}, but they affect future read cost very differently. Raising W\_{\mathrm{th} } leaves existing history intact. By contrast, organizing early so that resident context shrinks by a net \Delta L tokens reduces the input of every subsequent call by \Delta L tokens whenever that history would otherwise be re-read.

Consider N model calls under a policy \pi. On call i, let U\_{i}, A\_{i}, and O\_{i} denote uncached input tokens, cached input tokens, and billed output tokens, with respective per-token prices p\_{u,i}, p\_{c,i}, and p\_{o,i}. Denoting any auxiliary calls outside these N calls by C\_{\mathrm{extra} }, total inference cost is

```
 | C(\pi)=\sum_{i=1}^{N}\bigl(p_{u,i}U_{i}+p_{c,i}A_{i}+p_{o,i}O_{i}\bigr)+C_{\mathrm{extra} }. |  | (2)
```

Even when a historical segment of length L achieves a 100% cache hit rate over H subsequent calls, carrying it still costs Hp\_{c}L whenever the cached-read price p\_{c}>0. Cache hit rate alone therefore cannot tell whether a policy is cost-efficient.

### 2.2 Net Gain of Context Organization

Prior work has analyzed the minimum compressed context length required to preserve task information within a target error bound [14]. Once original spans can be archived and retrieved on demand, the decision acquires a temporal dimension: will future read savings cover the cost incurred by moving a span out of the active window now?

Taking retention of the original text as the baseline and temporarily holding the next H task calls fixed, let S\_{H} denote the read cost saved over those H calls after accounting for the resident summary. The estimated net gain of an organization step is

```
 | \widehat{G}_{H}=S_{H}-C_{\mathrm{edit} }-C_{\mathrm{lookup} }-C_{\mathrm{rebuild} }-C_{\mathrm{recall} }-C_{\mathrm{rework} }. |  | (3)
```

Here C\_{\mathrm{lookup} } is the cost of locating candidate spans, and C\_{\mathrm{edit} } is the cost of executing the editing call (reading the current context and generating the summary). Modifying an earlier prefix can also invalidate cached tokens downstream, introducing a cache-rebuild cost C\_{\mathrm{rebuild} }. If a later step needs to verify an original table, fetching and reading it back adds recall cost C\_{\mathrm{recall} }; if an omitted filtering rule causes the model to repeat an analysis, that adds rework cost C\_{\mathrm{rework} }.

When \widehat{G}\_{H}>0, organizing early is expected to be cheaper than keeping the original spans resident. Equation (3) evaluates a single candidate edit under a fixed future trajectory; because organization can also change subsequent model reasoning and actions, full policies must ultimately be compared by total cost in Equation (2) together with independent task scores.

### 2.3 Break-Even Condition for Context Organization

Proposition 1 (Minimum calls to break even). Suppose a standalone organization call reads I cached tokens, generates O output tokens, and incurs cache-rebuild cost C\_{\mathrm{rebuild} }, after which each subsequent task call reads \Delta L>0 fewer tokens. Assume the downstream trajectory is fixed, relevant history hits cache after rebuild, unit prices are constant, and no additional lookup, recall, or rework occurs. If p\_{c}>0, recovering the organization cost requires at least

```
 | H_{\mathrm{be} }=\left\lceil\frac{p_{c}I+p_{o}O+C_{\mathrm{rebuild} }}{p_{c}\Delta L}\right\rceil=\left\lceil\frac{I+\kappa_{o}O+\widetilde{C}_{\mathrm{rebuild} }}{\Delta L}\right\rceil, |  | (4)
```

where \kappa\_{o}=p\_{o}/p\_{c} and \widetilde{C}\_{\mathrm{rebuild} }=C\_{\mathrm{rebuild} }/p\_{c}. The second form expresses every cost component in equivalent cached-read tokens.

Proof. Each subsequent call saves p\_{c}\Delta L, yielding cumulative savings Hp\_{c}\Delta L over H calls. Requiring Hp\_{c}\Delta L\geq p\_{c}I+p\_{o}O+C\_{\mathrm{rebuild} } and taking the smallest integer H gives Equation (4).

For example, if output tokens cost 100\times cached input tokens and cache-rebuild cost is negligible, an organization call reading 100K cached tokens and outputting 1K tokens equals 200K cached-read tokens. Saving 5K tokens per call requires 40 calls to break even, whereas saving 65K tokens per call requires only 4. With 10 calls remaining, the same upfront editing cost loses money in the first case and yields a net gain in the second.

In practice, an agent knows neither how many calls remain nor which historical details will later be needed. Section 3 describes how Penro Loop estimates organization payoff from observed access behavior while letting the task model decide which evidence to retain.

## 3 Penro Loop

Section 2 established the break-even condition. At runtime, however, an agent cannot see the remaining horizon or future queries in advance. Penro Loop separates organization into economic judgment and semantic judgment: the runtime estimates the carrying cost of keeping spans active from observed read/write behavior, while the task model uses the current objective to decide what can move to archive and what evidence must stay in place.

### 3.1 Unified Context Self-Management Framework

As illustrated in Figure 1, on each call the model still receives a single ordered list of messages C\_{t}. To make archived information recoverable on later steps, the runtime maintains three auxiliary structures alongside C\_{t}: a lossless disk archive A\_{t} storing verbatim moved spans, a provenance graph G\_{t} recording the hierarchical mapping between summaries and original spans (exposed to the model inside the window as a multi-level summary directory), and a version tree V\_{t} recording prior context states. Together, (C\_{t},A\_{t},G\_{t},V\_{t}) defines the context state at step t, with only C\_{t} directly constrained by the model’s input window.

In Penro Loop, atomic write modifications executed by the task model on C\_{t} via tool calls are termed context edits (or simply edits), primarily comprising summarizing (compressing earlier working spans into a new summary), folding (revising or merging existing summaries, optionally with adjacent spans), and deleting (removing redundant spans outright). The underlying replacement operation can also read text from an existing file. Removed originals are written verbatim to the disk archive A\_{t}. By contrast, read-only operations that leave existing messages untouched—locating spans, recalling archived text through the multi-level summary directory, and contextual time-travel consultations—are tracked separately and not counted as edits. Penro Loop integrates into existing agent loops as a plugin or through a standalone host interface. Consider a freshly returned tool table. First, the runtime decides whether to place the full output in C\_{t} or write it to disk and keep only a preview. As analysis advances, the model can fold multi-step queries and calculations into a summary through an edit; if a later question requires checking an exact number, it expands the multi-level summary directory (provenance graph G\_{t}) to recall the exact source record. Throughout execution, the runtime prices reads and writes under the provider’s cache tariff, while the model performs both task actions and context edits through the same message and tool interface.

### 3.2 When Organization Pays Off

Estimating the fixed cost of an edit. Two edits that remove the same number of tokens can differ drastically in cost: rewriting messages near the beginning of C\_{t} invalidates a longer cached suffix. The controller therefore accounts for both summary generation and edit position.

Expressing costs in equivalent cached-read tokens as in Equation (4), let L be the current input length, O the expected number of billed output tokens for the edit call, and S the suffix length that must be recomputed after the edit. The combined fixed editing and cache-rebuild cost is estimated as

```
 | \widetilde{C}_{\mathrm{fix} }=L+\kappa_{o}O+\kappa_{r}S, |  | (5)
```

where \kappa\_{o}=p\_{o}/p\_{c}, \kappa\_{r}=\max(0,c\_{w}p\_{u}/p\_{c}-1), and c\_{w} is the cache-write multiplier (default 1). The three terms estimate the cached input read of the edit call, summary output generation, and the incremental cost of recomputing the invalidated suffix relative to a cache hit.

Selecting the candidate range. The runtime partitions active messages into completed-turn working records, current-turn working records, and existing summaries. Within a single user turn, complex work may span multiple stages; waiting for the next user message would force finished stages to be re-read across every remaining step.

When the current turn has fewer than two spans, the controller emits no routine intra-turn advisory. Suppose the current turn contains n chronological working spans with token lengths x\_{1},\dots,x\_{n}. The controller evaluates prefixes 1,\dots,k while always keeping the newest span intact. Let D\_{k}=\sum\_{j=1}^{k}x\_{j} be the candidate length and \hat{r} the estimated summary-to-source length ratio. Over an estimated reuse horizon \tau, folding spans 1\dots k saves roughly \tau(1-\hat{r})D\_{k} read tokens. Subtracting the expected recall penalty \widehat{E}\_{k}, the controller selects

```
 | k^{\star}=\min\arg\max_{0\leq k<n}\bigl\{\tau(1-\hat{r})D_{k}-\widehat{E}_{k}\bigr\}. |  | (6)
```

The controller updates \tau from observed file re-read intervals and archive recall events. In \widehat{E}\_{k}, span j carries recency weight \omega\_{j}=e^{-(n-j)/\tau}, favoring retention of newer spans. An empty range has zero net gain, and ties break toward the shorter prefix, so the controller leaves the entire current turn untouched whenever no range is worthwhile. All quantities are computed in a single forward pass (Appendix C).

Deciding when to advise. Equation (6) identifies which spans are worth considering, while Equation (5) estimates the fixed cost of acting. Drawing on online rent-or-buy caching [6], routine advisories pass two gates: (1) accumulated carrying cost—the cumulative read tokens that could already have been saved across prior calls—and (2) a lookahead estimate of the read tokens saved over the next M calls, with M=\max(20,\mathrm{round}(3\tau)) for the current turn. A routine advisory fires only when both gates clear their thresholds.

The first gate suppresses churn on freshly produced material; the second filters out edits whose payback horizon is too long. The initial split rule doubles only the accumulated-savings threshold until the first intra-turn split is permitted (Appendix C). Near physical window limits or pricing-tier boundaries, the runtime additionally checks headroom risk.

Models at different capability tiers vary in how well they tolerate frequent summarization. The controller therefore exposes a separate advisory threshold multiplier \lambda\_{m}\geq 1 that scales routine advisory thresholds proportionally to adjust organization frequency. All primary experiments fix \lambda\_{m}=1; Section 4.4 evaluates raising \lambda\_{m} on a lightweight model.

### 3.3 How the Model Decides What to Keep

A finished analysis script may span thousands of tokens, whereas the filtering rule that makes its output reusable may take only one sentence. Length and recency alone cannot tell which one changes the answer to the next question.

When emitting an advisory, the runtime appends a transient phase map to the end of that request, listing candidate span locations, token lengths, and brief content cues. The model can target an edit directly without spending an extra tool call to locate spans. Before the next request is sent, the runtime strips this map so temporary guidance never enters persistent history or disturbs the cached prefix.

The model may accept the advisory, choose a different range, continue working, or organize proactively without an advisory. Before committing an edit, the runtime validates that all referenced spans exist, preserves the latest user request, and prevents splitting a tool call from its result. If validation fails, the context remains unchanged (fail-closed commit).

In a movie-market data-analysis run, the model had to compare title counts across markets: counting a title spanning three markets as 1 per market versus 1/3 per market yields different rankings. In a single edit, the model folded 13 working spans totaling roughly 12K tokens into an 862-token summary that recorded both the cleaned sample size (7,770 titles) and the equal-split weighting rule across markets. Subsequent questions reused that exact definition without re-reading the cleaning scripts or intermediate tables.

### 3.4 From Exact Recall to Contextual Time Travel

Exact recall. On every fold, the runtime writes the original spans verbatim to the disk archive A\_{t} and links the new summary to its covered spans in the provenance graph G\_{t}. When multiple summaries are later merged, the higher-level summary retains pointers to its child summaries, analogous to hierarchical pointers in LCM [2]. The model can expand the multi-level summary directory layer by layer to locate and read back only the required lines.

For verbose shell outputs, the runtime runs the same cost check before inserting the text into C\_{t}. Whenever a compact preview cuts the output’s footprint by at least half and expected carrying-cost savings exceed the expected cost of reading the full text or relevant lines back, the runtime offloads the full output to disk so the model can retrieve it on demand.

Contextual Time Travel. Asking which markets a specific title belongs to can be answered by recalling one row from the archived table. Asking why equal-split weighting was chosen earlier may require the task requirements, available evidence, and rejected alternatives visible at that time. Whereas the provenance graph G\_{t} answers where a fact came from (Figure 1B), the version tree V\_{t} records what the model could see when a decision was made (Figure 1C).

Whereas GCC organizes agent history with commits, branches, and merges [16], Penro Loop supports three forms of read-only Contextual Time Travel (or simply time travel) over its version tree V\_{t}: querying an ancestor version to reassess an earlier decision, querying a later version to trace why a conclusion changed, or querying a parallel branch for another line of evidence. The runtime answers the question inside the target version’s context and returns only a concise conclusion to the current branch. If the target version’s prefix remains in provider KV cache, the consultation reuses it directly; if the cache has expired, the cost of re-reading that prefix is charged to the consultation.

This operation restores only the model-visible context state; workspace files remain untouched and completed external actions are not rolled back. Section 4.5 compares Contextual Time Travel against direct archive retrieval and native continuation.

## 4 Experiments

Does organizing early pay off even when history is far from filling the window? We compare task score and total cost across multi-turn data analysis and multi-stage software migration, examining the effects of window size, organization timing, and model capability.

### 4.1 Experimental Setup

Tasks. We evaluate two long-horizon task families with distinct historical dependencies. In LongDS-Bench [18], the agent answers sequential questions over the same dataset where earlier filtering rules affect later calculations. We select 24 projects (777 questions per model at 128K), graded question-by-question by a single independent judge model. In Multi-step SWE [21], the agent builds incrementally on its own code edits; at 272K each model completes three repository tasks comprising 8, 6, and 5 stages, scored by taking each repository’s official stage mean and averaging equally across runs.

To study window scaling, we concatenate four LongDS projects—food delivery, American football, earthquakes, and movies—into one continuous 145-question session with no context resets between projects, alongside the eight-stage frontend migration from Multi-step SWE. Nominal windows of 128K, 272K, and 1M provide working input budgets of 112K, 256K, and 984K tokens, respectively.

Models and methods. Primary experiments use GPT-6 Astra (Astra) and GPT-6.1 Sol (Sol 6.1), with DeepSeek-V4.1-Flash (1017, hereafter Flash) testing the same policy on a lightweight model. Standard-window and 1M evaluations compare four methods. The native policy (Native) relies on the host to generate a summary automatically when window pressure reaches its threshold. Billion Context [11] nudges the model to invoke a compression tool based on context growth and window pressure. Penro-Base suggests organizing only when a new user request arrives, without cost estimation or the transient phase map. Penro Loop uses the full method of Section 3 with one frozen parameter set across all primary runs.

Evaluation accounting. Each primary configuration is run once. Because long-horizon LLM agent runs exhibit run-to-run variance, individual cells are best interpreted alongside trends across tasks, models, and window sizes; Sections 4.4 and 4.5 additionally evaluate stability over 3-run and 5-run repeats. Total cost is computed from logged token usage via Equation (2), including all organization and recall calls, under fixed reference unit prices per model across all windows. Relative cost normalizes each task–model–window cell to Native =100\%; cross-model aggregates sum dollar costs before taking ratios. Missing usage and retries are documented in Appendix A, and full cross-window tables appear in Appendix D.

### 4.2 Task Quality and Execution Cost

Standard windows. On 128K data analysis, Penro Loop answers 19 more questions correctly than Native, raising aggregate accuracy from 69.0% to 70.3% while lowering cost by 19% (Table 2). The gain comes primarily from Astra (+20 correct, -22\% cost), whereas Sol 6.1 answers 1 fewer question at +10\% cost. Across the 48 primary data-analysis runs, Native triggers 35 host summaries while Penro Loop triggers zero. Excluding four runs affected by upstream service changes, Penro Loop and Native answer 1,054 and 1,030 questions correctly out of the remaining 1,425.

*Table 2: Task score and relative cost at standard windows. Each model completes 777 data-analysis questions at 128K and 3 software-migration repositories at 272K. Aggregates include Astra and Sol 6.1 only. Bold marks the highest score and lowest cost per row.*

```
Window & Model | Native | Billion Context | Penro-Base | Penro Loop
128K \cdot Astra | 521 / 100% | 536 / 110% | 547 / 80% | 541 / 78%
128K \cdot Sol 6.1 | 552 / 100% | 529 / 148% | 521 / 110% | 551 / 110%
128K \cdot Total (1,554 Q) | 1,073 / 100% | 1,065 / 114% | 1,068 / 84% | 1,092 / 81%
128K \cdot Flash | 447 / 100% | 402 / 67% | 417 / 73% | 420 / 61%
272K \cdot Astra | 0.721 / 100% | 0.814 / 72% | 0.727 / 55% | 0.903 / 55%
272K \cdot Sol 6.1 | 0.825 / 100% | 0.796 / 84% | 0.847 / 75% | 0.883 / 89%
272K \cdot Mean (6 runs) | 0.773 / 100% | 0.805 / 73% | 0.787 / 57% | 0.893 / 59%
272K \cdot Flash | 0.435 / 100% | 0.679 / 99% | 0.566 / 66% | 0.515 / 94%
```

On 272K software migration, Penro Loop lifts the six-run mean score from 0.773 to 0.893 while cutting cost by 41%. Results vary by repository: the Python migration improves by +0.412, frontend migration dips by -0.052, and on the third repository held out during initial parameter selection, both methods average 0.978 while Penro Loop reduces cost by 34%. Across the six runs, Penro-Base achieves the lowest total cost and Penro Loop achieves the highest mean score (Figure 2).

*Figure 2: Task score versus relative cost across four methods. Horizontal axes use a log scale (left is cheaper, up is better); circles mark the Pareto frontier within each group. Panels A and B aggregate the two primary models; panels C and D show per-model results on the 1M 145-question session.*

When window headroom remains. Across the four primary 1M runs, Native triggers summarization only once (on Astra’s 145-question session); peak working input stays below the 984K budget in the other three runs. On Sol 6.1’s data-analysis run, for instance, input peaks at 655K—leaving roughly one-third of the window unused—yet Penro Loop raises correct answers from 90 to 105 while reducing cost by 86%. Organizing early pays off substantially even without hitting window limits.

*Table 3: Continuous 145-question session and eight-stage frontend migration at a 1M window. Each cell reports correct count or stage mean alongside relative cost. The four-run total aggregates Astra and Sol 6.1.*

```
Model & Task | Native | Billion Context | Penro-Base | Penro Loop
Astra Data Analysis | 88 / 100% | 91 / 40% | 91 / 8.5% | 104 / 6.6%
Sol 6.1 Data Analysis | 90 / 100% | 88 / 117% | 101 / 17% | 105 / 14%
Astra Frontend Migration | 0.984 / 100% | 0.869 / 21% | 0.997 / 14% | 0.993 / 15%
Sol 6.1 Frontend Migration | 0.851 / 100% | 0.972 / 55% | 1.000 / 22% | 0.866 / 35%
Four-run total cost | 100% | 39% | 11% | 10%
Flash Data Analysis | 66 / 100% | 50 / 86% | 41 / 66% | 42 / 64%
Flash Frontend Migration | 0.103 / 100% | 0.514 / 118% | 0.459 / 118% | 0.314 / 71%
```

Compared with Native, Penro Loop achieves both higher score and lower cost on every primary 1M run, lowering aggregate four-run cost by 90% (Table 3).

Task boundaries and organization timing. On the 145-question data-analysis session, Penro Loop outperforms Penro-Base on both Astra (+13 questions) and Sol 6.1 (+4 questions) at lower cost, whereas Penro-Base attains the highest score and lowest cost on both 1M frontend migrations. The difference between the two reflects the combined effect of organization timing and the transient phase map, and Equation (4) explains the task-level contrast: in software migration, each new user prompt aligns naturally with a stage boundary, so folding the completed stage immediately harvests savings across the many calls of the next stage; in continuous data analysis, adjacent questions often share filtering definitions, making cost-gated timing better suited to avoid premature folding.

Lightweight model. On 128K data analysis, Flash achieves its lowest cost with Penro Loop but answers 27 fewer questions than Native; on 1M 145-question analysis, cost drops 36% while the number of correct answers falls from 66 to 42. On both software-migration benchmarks, Penro Loop beats Native but trails Billion Context. Section 4.4 examines whether raising the organization threshold improves Flash’s data-analysis performance.

### 4.3 Context Length, Cost, and Wall-Clock Time

Where do savings come from under high cache hit rates? On the 1M 145-question session, Astra under Native reads 448M cumulative tokens with an 83% cache hit rate; cached-read charges alone are 4.5\times Penro Loop’s entire run cost. Penro Loop lowers cumulative input to 31.5M tokens and billed output from 2.1M to 0.65M tokens. Even against an idealized baseline that holds Native’s exact input and output volumes fixed while billing 100% of input at the cached-read rate, Penro Loop’s measured cost is still 85% lower.

*Figure 3: Astra answering 145 continuous questions at a 1M window. (A) Estimated charges split into uncached input, cached reads, and output (USD). (B) Input length and cache hit rate before and after a single context edit.*

Figure 3B zooms into one edit. On the first call after editing, cache hit rate drops from 96% to 39% while input shrinks from 40,266 to 6,579 tokens; by the next call, cache hit rate recovers to 78%. Consistent with Equation (4), payback depends on how many tokens each subsequent call saves and how many calls follow.

Exact recall. Across the 54 primary standard-window runs, Penro Loop achieves a 95% overall cache hit rate; the runtime offloaded 251 verbose tool outputs to disk, eliminating roughly 620K initial input tokens, while models executed 36 archive recalls. In Astra’s 1M session, we followed the summary directory after 44 edits and verified the count of 1,898 food orders on line 124 of the archived history (Figure 1B).

Window size and score. On the continuous 145-question session, both models tested across all three window sizes peak at 272K under Penro Loop (Figure 4A, Table 10). Expanding from 272K to 1M lowers Sol 6.1 from 107 to 105 correct answers and Flash from 60 to 42. On the eight-stage frontend migration, Penro Loop peaks at 272K for Astra and 128K for Sol 6.1 (Table 9).

*Figure 4: Cross-window comparison and end-to-end running time on the continuous 145-question session. (A) Parentheses show relative cost within the same model and window. (B) Matched by identical question order, including model calls, tool execution, and in-run waits while excluding restart gaps after interruptions.*

Does it finish faster? Wall-clock time drops in four of five matched pairs. Sol 6.1 speeds up from 19.5 h to 4.2 h at 128K and from 16.9 h to 3.8 h at 272K while answering 14 and 11 more questions correctly. Flash speeds up from 3.5 h to 1.9 h at 272K (+4 questions). At 128K, Astra speeds up from 9.4 h to 3.0 h with 5 fewer correct answers, while Flash takes about 10 minutes longer with 22 fewer correct answers.

Cumulative output volume. Across the three primary-model timing pairs (Astra and Sol 6.1), Native generates 4.4\times–7.1\times as many billed output tokens (including reasoning tokens) as Penro Loop. On 128K Sol 6.1, cumulative output falls from 4.6M to 0.64M tokens while correct answers rise from 86 to 100.

*Figure 5: Input-length trajectories and distributions across four evaluation groups. (A) Astra on LongDS project 24. (B) Astra on the eight-stage frontend migration. (C) Summary across all 11,744 completed Penro Loop responses.*

Actual active context stays far below nominal window capacity. Mean input per call drops from 66K to 27K in Figure 5A and from 146K to 57K in Figure 5B. Even at a 1M window, all 1,647 completed Penro Loop responses in the primary 145-question runs stay under 128K, and 93% stay under 128K in the eight-stage frontend migration.

### 4.4 Organization Decisions and Ablation Studies

When does the model organize proactively? Across the 54 primary standard-window runs, models completed 286 edits, of which 72 (25%) were initiated proactively with no pending advisory. The controller issued 419 advisories, and models executed an edit before the next advisory or end of turn after 214 of them (51%); on the longer 1M primary runs, this advisory adoption rate rises to 71% (69/97) in data analysis and 93% (26/28) in frontend migration, indicating greater willingness to act on advisories over longer horizons. On the six standard-window software-migration runs alone, 31 of 72 edits occurred mid-stage.

Effect of editing guidance. In an early eight-stage frontend-migration ablation, we compared three prompting conditions: free editing (exposing the context-edit tool with no stage-boundary or retention instructions), stage-only guidance, and stage + retain guidance (adding explicit instructions to preserve key verbatim evidence). Each condition tested four reminder schedules differing in cadence and trigger rules, plus one Native baseline per model, totaling 39 conditions across three models. We count strictly passed stages out of 8.

*Figure 6: Early eight-stage frontend-migration behavioral ablation. (A) Strictly passed stages per configuration and condition means across all 39 runs. (B) Relative cost for Native, Free editing, and Stage + Retain.*

Moving from free editing to stage-only guidance raises mean passed stages from 2.25 to 4.25 on Astra and from 1.75 to 2.25 on Sol 6.1, while dropping from 1.25 to 0.75 on GPT-6 Sol (Sol 6). Adding key-evidence retention guidance lifts all three models to 6.00, 6.50, and 1.75, respectively—exceeding Native on Astra and Sol 6.1, though Sol 6 remains below its 4-stage Native baseline.

Transient phase map and edit execution. On the 1M 145-question session, when Flash runs Penro-Base without the transient phase map, it must locate editable message spans on its own and succeeds on only 1 of 9 edit tool calls (41/145 correct). With Penro Loop’s transient phase map enabled, all 34 of 34 edit calls execute cleanly (42/145 correct). Despite the higher edit success rate, Flash still trailed Native (66/145). Executing an edit successfully does not guarantee that the model preserves the information needed later.

Raising the organization threshold. Delegating summarization to a stronger model cannot reuse the task model’s cached input prefix: by Equation (9) in Appendix C, outsourcing Flash’s 34 edits to Sol 6.1 costs roughly 82\times as much for summarization calls alone as Flash reusing its own cache. We therefore sweep the advisory threshold multiplier \lambda\_{m} from Section 3.2 to test whether organizing less frequently improves lightweight-model accuracy, and include a control adding a fidelity prompt (explicitly instructing the model to preserve exact figures and filtering criteria in summaries) at the default threshold. Each setting is run three times (Native and default include the runs from Table 3), and we use these repeats to compare thresholds and identify the highest-scoring setting.

*Table 4: Flash on the 1M continuous 145-question session (three runs per setting). Sample standard deviations are reported; relative cost is the ratio of three-run mean costs.*

```
Setting | Three-run correct counts | Mean \pm SD | Relative cost
Native | 66 / 45 / 56 | 55.7 \pm 10.5 | 100%
Default threshold (1\times) | 42 / 36 / 70 | 49.3 \pm 18.1 | 63%
2\times | 55 / 65 / 55 | 58.3 \pm 5.8 | 76%
4\times | 39 / 52 / 66 | 52.3 \pm 13.5 | 79%
8\times | 60 / 46 / 51 | 52.3 \pm 7.1 | 69%
Default + fidelity prompt | 52 / 41 / 46 | 46.3 \pm 5.5 | 58%
```

Raising \lambda\_{m} from 1 to 2 lowers the mean edit count from 18 to 6.7, raises mean correct answers from 49.3 to 58.3, and lowers cost by 24% versus Native. The 2\times threshold achieves the highest mean score, while default plus fidelity prompt achieves the lowest cost.

### 4.5 Contextual Time Travel

We evaluate Contextual Time Travel in an exploratory study adapting three task types plus a short-horizon control from public LongMemEval, AMI/QMSum, and SWE-bench materials [15, 1, 22, 5]. We compare three approaches: direct archive retrieval, native continuation (resuming the conversation directly from the saved target context version to answer the query), and Section 3.4’s time travel (read-only consultation inside the target version, returning only a compact receipt to the active branch). Native continuation and time travel access the exact same saved context versions. Each condition is repeated five times and scored strictly on content and citation criteria (full pass counts and costs in Appendix B, Table 5).

Reassessing an earlier decision. In a long dialogue that had undergone four edits, we asked Sol 6 to revisit an earlier decision under new constraints. Direct archive retrieval passed 3/5 times, whereas time-travel consultation to the ancestor version passed 5/5 times. When the target version’s prefix remained cached, time travel cost 14% less than direct retrieval; when the cache was cold and cold prefix preparation (re-reading the target prefix to rebuild cache) was charged to the same answers, cost rose to 2.5\times direct retrieval (246%, Figure 7B).

*Figure 7: Contextual Time Travel. (A) Measured KV-prefix cache reuse during cross-branch time-travel consultation. (B) Cost of the same backward time-travel answers with warm cache reuse versus cold prefix preparation.*

Later decisions and parallel branches. When explaining why a subsequent meeting revised a design plan (ES2002), both Sol 6.1 and Astra passed 5/5 checks under native continuation and time travel, with native continuation costing less. In requirements reviews using time travel to query a parallel implementation branch, Sol 6.1 passed 5/5 with time travel versus 4/5 with native continuation on ES2004, but 2/5 versus 5/5 on ES2003. Across all three meeting scenarios, supplementary runs on DeepSeek-V4.1-Flash passed 0/5 under every method (Appendix B).

Short-horizon control. On a short task adapted from a SWE-bench trajectory asking for the next action, both Astra and Sol 6.1 passed 5/5 under all three methods, and direct retrieval was cheapest.

## 5 Discussion and Conclusion

### 5.1 Implications for Context Self-Management

How much does the model generate after organizing context? Equation (4) in Section 2.3 estimates break-even calls by holding downstream steps fixed and counting only input-read savings. The 145-question experiments in Section 4.3 show that output cost also matters substantially: across the three primary-model timing pairs, Native produced 4.4\times–7.1\times as many billed output tokens (including reasoning tokens) as Penro Loop. Under fixed output pricing, total output spend in Equation (2) reflects both call count and tokens generated per call.

How much of this gap stems from avoiding repeated analysis? Returning to the movie-market example in Section 3.3, the summary preserved the equal-split weighting rule (counting each market as 1/3 for a three-market title). A direct controlled follow-up can supply matched states with that rule either stated or omitted and measure recall calls, repeated calculations, cumulative output, and accuracy.

Which organization decisions can models learn? Penro Loop separates deciding when organization is worthwhile (controller, Section 3.2) from deciding whether to accept an advisory and what evidence to keep (model, Section 3.3). Section 4.4 probed both halves. On 1M 145-question Flash runs, raising \lambda\_{m} from 1 to 2 reduced mean edits from 18 to 6.7, gained 9 correct answers on average, and shifted mean cost from 63% to 76% of Native (Table 4). In the early eight-stage migration ablation, adding verbatim-evidence retention instructions to stage-boundary guidance improved every tested model, raising Sol 6.1 from 2.25 to 6.50 out of 8 stages (Figure 6A).

Recent work has explored per-turn memory updates [4] and direct context-editing models [12]. Together with our ablations, these findings point toward joint quality–cost training: starting from the same history, roll out deferring an edit, summarizing immediately, and summarizing with key verbatim constraints, continue to task completion, and train on low-cost trajectories that meet the quality bar to teach models both advisory acceptance and evidence retention.

When is Contextual Time Travel worth keeping context warm? Contextual Time Travel (Section 3.4) lets an agent return directly to the exact context visible when an earlier decision was made. Ideally, a long-lived personal agent can seal multiple decision versions and keep their prefix KV caches warm—effectively preserving the working scene. When revisiting an earlier decision or comparing parallel options, time-travel consultation reuses those warm scenes directly, improving both accuracy and efficiency for a personal agent. In Section 4.5, Sol 6 passed 3/5 trials with direct retrieval and 5/5 with time travel. With a warm prefix, time travel cost 14% less than direct retrieval. Including prefix preparation for the same answers raised its cost to 2.5\times that of direct retrieval (Figure 7B). If inference providers support persistent, version-keyed KV-prefix snapshots with fast warm-loading, personal agents can trade off keeping scenes warm against rebuilding prefixes or searching archives directly.

### 5.2 Limitations and Future Work

Each primary experiment configuration ran once (Section 4.1), and the best Flash threshold in Table 4 was selected on the same sweep rather than held-out tasks. Under the default threshold in Section 4.4, Flash’s three repeats scored 42, 36, and 70 (Table 4). Because all 145 questions share a single evolving history, future evaluations should repeat full sessions under matched question order to estimate variance in both score and cost.

The Contextual Time Travel tasks in Section 4.5 were adapted from public corpora (Appendix B, Table 5), and standardized benchmarks for multi-branch, cross-temporal version consultation remain lacking. Evaluating multi-week personal-agent workflows will allow tracking how a decision evolves across repeated evidence updates—testing whether agents recover original rationales, detect invalidated assumptions, and update conclusions—while logging revisit timestamps and cache states to measure the cost of keeping sealed versions warm over time.

Conclusion. In Figure 5A, between calls 44 and 71, analysis advanced steadily while input length moved from 12,339 to 12,292 tokens, with all intervening work remaining recoverable. Penro Loop places repeated history reads, context organization, and exact recall inside one decision framework and delegates evidence retention to the task model. Across the four primary 1M runs—three of which never triggered a single native summary—Penro Loop improved score on every run and reduced aggregate cost by 90% (Section 4.2, Table 3). Organizing early delivers substantial gains even when abundant window capacity remains.

## Acknowledgments

We thank the AI models that assisted extensively with this work: Gemini Neon and GPT-6 Astra assisted with system iteration, cross-scale ledger verification, offline telemetry audits, literature checks, and manuscript consistency verification; GPT-6 / GPT-6.2 / GPT-6.3 Astra assisted with independent adversarial review, mathematical/constant and timing audits, and vector figure production. Core figures and cross-file numbers were verified through both automated scripts and manual inspection. Given the author’s limited bandwidth, some oversights or imperfections may remain; reader feedback and corrections are warmly welcomed.
