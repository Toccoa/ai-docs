# 原文存档｜Forget Freely, Grep Later: Lossless, Index-Free Memory for Long-Horizon LLM Agents

> 来源：arXiv 2611.25123　｜　日期：2026-11-18
> 原文链接：https://arxiv.org/abs/2611.25123
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Long-horizon LLM agents often exceed their context windows, forcing them to discard information that may be needed later. Existing context management strategies rely on summarization, masking, or structured memory, requiring decisions about what to preserve or how to retrieve it before future needs are known. However, these methods can introduce lossy compression, potentially discarding details needed for future tasks. To address this limitation, we introduce GrepMem, a simple, lossless, and index-free memory mechanism built on two components: an append-only plain-text log of the agent’s complete history and a regular-expression search tool for on-demand recall. Unlike structured memory systems, GrepMem requires no embeddings, retrieval index, memory extraction, or additional models. We train Qwen3.5-9B with reinforcement learning under five context management strategies and evaluate on multi-question research sessions, long-stream recall, and agent-trajectory question answering. GrepMem achieves 95–97% accuracy on ContextBench, versus at most 21% for lossy baselines, and outperforms SUPO’s summarization by 8.8 percentage points on BCP-Multi. GrepMem scales effectively to increasingly long input streams while remaining on the accuracy–token-cost Pareto frontier across all five evaluation tasks. Our results show that a plain-text log and grep provide a simple but competitive approach to long-horizon agent memory, without requiring complex structured memory infrastructure.

### 1 Introduction

Figure 1: Mean Accuracy vs. Token Cost After RL. We compare four context management strategies by their mean accuracy and token usage across five evaluation tasks. SUPO compresses context through summarization, while Masking discards older tool outputs to free context space. MemGPT maintains editable working memory, archival memory, and searchable message history. Our method, GrepMem, combines summarization with a lossless, searchable history log, enabling on-demand retrieval through grep without a retrieval index. Token usage includes prompt and generated tokens across all model calls. Figure 5 reports per-task results.

Long-horizon LLM agents accumulate interaction histories that eventually exceed their context windows, forcing them to make room for new observations while retaining useful information.
In deep research, for example, an agent may inspect many documents before combining its findings into a final answer (Wei et al., 2025; Chen et al., 2026; Gao et al., 2026).
An identifier or fact encountered early may become relevant only after several later searches, making it difficult to decide which details to retain when reducing context. Keeping the entire trajectory in context is expensive and eventually exceeds the window; even within that window, models do not reliably use all available information (Liu et al., 2024).
Therefore, the challenge is not only to manage the working context but also to preserve the ability to recover previously observed information on demand.

Existing approaches address this challenge through compression or external memory but can incur additional computational overhead while risking the loss of important information needed for future tasks. Yet unlike human memory, digital storage allows agents to preserve complete interaction histories beyond the limited context window at relatively low cost. Recent studies further suggest that simple lexical search over raw histories can rival structured memory systems (Li et al., 2026a; Sen et al., 2026), offering a lightweight way to recover past information on demand. Taking this idea to its logical extreme, we revisit the boundary between short-term context management and long-term memory in LLM agents: can a complete digital record and a simple search tool provide effective agent memory without a structured store or retrieval index?

We introduce GrepMem, which separates the agent’s bounded working context from its persistent history (Figure 2).
We build on the summarization loop of SUPO (Lu et al., 2026), a reinforcement learning (RL) algorithm that jointly optimizes tool use and context summarization. When the context reaches a length threshold, the agent summarizes its interaction history and resumes from the initial prompt and the summary.
GrepMem extends this loop by automatically appending every message and tool output to a persistent plain-text log.
After the first compaction, the agent can retrieve earlier observations through a single tool, grep_history, which searches the log using regular expressions and supports both
retrieving and counting matching lines. In GrepMem, summaries provide context for ongoing reasoning, while the lossless log preserves all details omitted during compaction.
No embeddings, retrieval index, memory extraction, or additional models are required.

Figure 2: GrepMem Overview.
(a) The basic agent loop generates responses and tool calls from
its active context, while GrepMem additionally appends these interactions and tool results to a persistent history log.
(b) Context compaction generates a summary when the working context reaches the compaction limit, allowing the agent to resume execution with a compacted context. GrepMem builds on SUPO’s summarization loop.
Extending this framework, GrepMem enables (c) on-demand retrieval through grep_history and (d) a lossless, append-only full history log containing user messages, tool calls, tool results, summaries, and agent responses. By combining context summarization with a log preserving every message and tool output verbatim, GrepMem enables grep_history to retrieve matching log lines after the first compaction without embeddings, a retrieval index, or an additional model.

We train Qwen3.5-9B (Qwen Team, 2026) under five context management strategies: ReAct (Yao et al., 2023), observation masking (Lindenbauer et al., 2025), SUPO (Lu et al., 2026), MemGPT-style memory (Packer et al., 2024), and GrepMem (Table 1) using the same RL recipe, training data, and task tools (§4). We evaluate each strategy before and after RL training on multi-question research with BCP-Multi, constructed from BrowseComp-Plus question triples (Chen et al., 2026); long-stream recall on ContextBench (Shao et al., 2026); and agent-trajectory question answering on AMA-Bench (Zhao et al., 2026). Together, these settings test both retaining findings for known questions and recovering details for questions revealed later.

Overall, GrepMem improves accuracy while remaining on the accuracy–token-cost Pareto frontier for all five evaluation tasks (§5.4, Figures 1 and 5). Its greatest advantage emerges when exact details must remain accessible beyond the active context window. GrepMem achieves 95–97% accuracy on ContextBench, compared with at most 21% for SUPO’s summarization (Lu et al., 2026) and observation masking (Lindenbauer et al., 2025).
On BCP-Multi, it improves accuracy by 8.8 percentage points over SUPO and 7.0 over MemGPT. These gains come at competitive token costs: on ContextBench, GrepMem uses only 29% as many tokens as MemGPT while achieving substantially higher accuracy on Log Triage.

Our contributions are threefold:

• 
Lossless memory without an index. We introduce GrepMem, which pairs lossy context summarization with a lossless trajectory log preserving the full interaction history, enabling the agent to recover omitted details through a single search tool, grep_history (Figure 2).

• 
Pareto-optimal accuracy–token-cost trade-offs. We compare five context management strategies before and after RL training across three complementary settings. GrepMem lies on the accuracy–token-cost Pareto frontier across all five evaluation tasks, achieving higher accuracy than summarization-based baselines at competitive token costs (Figures 1 and 5, Table 3).

• 
Scalable and accurate recall over long histories. GrepMem maintains high accuracy on ContextBench’s KV Store and Log Triage tasks (Table 2) even as input streams grow far beyond the model’s context window, enabling accurate and scalable long-horizon recall without complex memory infrastructure (Figure 4).

### 2 Related Work

| Method |
| How it works |
| Scales past
the window |
| Keeps
everything |
| Recall |
| No index |
| ReAct (Yao et al., 2023) |
| keeps all, stops when full |
| ✗ |
| ✓ |
| ✗ |
| ✓ |
| Masking (Lindenbauer et al., 2025) |
| hides old tool outputs |
| ✓ |
| ✗ |
| ✗ |
| ✓ |
| SUPO (Lu et al., 2026) |
| summarizes and restarts |
| ✓ |
| ✗ |
| ✗ |
| ✓ |
| MemGPT (Packer et al., 2024) |
| summarizes, manages memory |
| ✓ |
| ✓ |
| ✓ |
| ✗ |
| GrepMem (ours) |
| summarizes, greps raw log |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
Table 1: Comparison of Context Management Strategies. We compare how five strategies manage context, preserve interaction history, and support retrieval.
GrepMem augments SUPO with an automatically appended plain-text history log and a grep tool, preserving the full history for retrieval without an index.

#### Compressing the working context.

Context management strategies extend agent trajectories by selecting what remains in the active context.
Observation masking (Lindenbauer et al., 2025) replaces older tool outputs with placeholders while preserving the agent’s reasoning and actions, retaining recent observations within a fixed window, while ReSum (Wu et al., 2026) and SUPO (Lu et al., 2026) use summaries to continue beyond the window.
Learned alternatives update bounded memory states (MemAgent and MEM1; Yu et al., 2026; Zhou et al., 2026), compress sub-trajectories (Context Folding and AgentFold; Sun et al., 2026; Ye et al., 2026), or edit the context directly (Context Language Models; Shao et al., 2026).
These mechanisms determine which details remain available in context. Following SUPO’s summarization loop, GrepMem separates working context compression from access to past experience: summaries maintain a compact working context, while the original history remains searchable so that omitted details can be recovered.

#### Organizing external memory.

External stores preserve information beyond the working context, but differ in representation and access.
MemGPT (Packer et al., 2024) combines searchable message history with working and archival memory; Generative Agents (Park et al., 2023) retrieve recorded experiences by recency, importance, and relevance.
Other systems organize linked notes (A-MEM; Xu et al., 2025), extracted facts (Mem0; Chhikara et al., 2025), or knowledge graphs (Zep and HippoRAG; Rasmussen et al., 2025; Gutiérrez et al., 2024). These approaches introduce decisions about memory
organization and retrieval in addition to solving the task
(Yang et al., 2026).
LongMemEval (Wu et al., 2025a) and MemoryAgentBench (Hu et al., 2026) also evaluate complementary aspects of long-term memory. Unlike prior approaches, GrepMem retrieves information directly from a plain-text history log through a single index-free search tool.

#### Searching history and learning to recall.

Recursive Language Models (Zhang et al., 2026) expose long inputs to programmatic inspection, and coding agents interact with files and environments through code and specialized tools (Yang et al., 2024; Song et al., 2026).
Closer to our setting, Sen et al. (2026) compare grep with vector retrieval over chat archives, while ReFind (Li et al., 2026a) uses agent-controlled lexical search over unmodified conversations.
These studies motivate raw-history retrieval but do not train agents to search their own growing trajectories.
RL has also been used to train agents for tool-based research (Jin et al., 2025; Li et al., 2025; Wu et al., 2025b; Gao et al., 2026; Shi et al., 2026a).
Related work improves RL training efficiency through adaptive curricula (Shi et al., 2026b) and agent generalization through reusable skills extracted from successful trajectories (Xu et al., 2026).
We bring these directions together by training recall alongside task actions and summarization, and comparing five memory mechanisms.

### 3 GrepMem

Algorithm 1 GrepMem: one research episode

#### 3.1 Bounded Context, Persistent History

As discussed in the introduction, memory is essential for long-horizon agents, yet existing approaches face a trade-off: context compression risks losing information beyond the context window, while long-term memory systems often introduce additional complexity in memory retrieval. These limitations highlight the potential of combining context compaction with simple, long-term access to the complete interaction history to address both information loss and retrieval complexity.

GrepMem revisits the relationship between short-term context management and long-term memory by maintaining a bounded working context alongside a lossless interaction history. Algorithm 1 summarizes the overall procedure in detail. Building on the summarization loop of SUPO (Lu et al., 2026), our context compaction mechanism generates a
summary when the working context approaches its limit, allowing the agent to resume from the original prompt and summary.
Meanwhile, an append-only log preserves all interactions, including messages,
tool calls, outputs, and summaries, making the interaction history lossless: nothing
is discarded, even after the working context is compacted.
Together with on-demand grep retrieval,
this gives the agent a compact working context and a complete, searchable
history (Figure 2). During an episode, the agent iteratively generates responses and invokes task-specific tools to interact with its environment. Each tool call returns an observation to the working context, while the harness appends the agent’s messages, tool calls, and outputs to the persistent history log. These two representations serve complementary purposes: the working context supports ongoing reasoning through summarization, while the lossless history enables on-demand recovery of details omitted during compaction. Appendix B describes how summarization input fits within the context window.

#### 3.2 On-Demand Recall with Grep

After the first compaction, grep_history becomes available during subsequent task execution. The agent decides when to invoke it, subject to the interaction budget. The tool searches the persistent history log using case-insensitive regular expressions. By default, it returns matching lines in chronological order, with surrounding context and their original locations in the history, enabling recovery of details omitted during compaction.

To limit response size, results are paginated, and the agent can request additional pages to access the remaining matches. The tool also supports a count-only mode that reports the total number of matching lines without returning their contents. Because retrieval relies on regular-expression matching rather than semantic similarity, the agent must formulate search patterns that match relevant text in the history log. These patterns may be simple keywords, such as names or identifiers, or more complex regular expressions. Appendices A and B give the tool schema, output limits, and examples.

#### 3.3 Learning with Reinforcement Learning

Since GrepMem preserves complete histories and enables on-demand retrieval, effective memory use requires the agent to decide when and how to retrieve relevant information. We therefore use reinforcement learning to teach agents these capabilities by jointly optimizing task actions, context summarization, and memory retrieval through a shared episode-level reward, without separate supervision for summaries or grep queries. We evaluate GrepMem both before and after RL training, with details provided in
Section 4 and Table 3.

### 4 Experimental Setup

We evaluate GrepMem with four baselines across five tasks spanning multi-question research, recorded-trajectory analysis, and recall over long input streams. GrepMem achieves the highest average accuracy both before and after RL training (Table 3) and lies on the accuracy–token-cost Pareto frontier across all five tasks (§5.4).

#### 4.1 Context Management Strategies

We compare five context management strategies, summarized in Table 1.
ReAct (Yao et al., 2023) retains full history until the context limit is reached.
Masking (Lindenbauer et al., 2025) replaces older tool observations with placeholders.
SUPO (Lu et al., 2026) summarizes and resumes the context.
MemGPT-style memory (Packer et al., 2024) combines a notepad with searchable message history and archival memory.
GrepMem augments SUPO with a lossless, append-only history log and an index-free grep interface as described in §3. Implementation details appear in Appendices B and C.

#### 4.2 Training and Shared Settings

To ensure a fair comparison, we separately train Qwen3.5-9B (Qwen Team, 2026) with thinking enabled under each context management strategy using the same GRPO-based RL recipe (Shao et al., 2024). All strategies use a 32,768-token context window and the same interaction budgets.

Our training set contains 4,000 episodes: 70% single-question OpenResearcher tasks (Li et al., 2026b), 15% three-question sessions constructed from the OpenResearcher training split, and 15% synthetic ContextBench-style streams (Shao et al., 2026). This mixture targets complementary capabilities: research and tool use in single-question tasks, retention of findings across questions in multi-question sessions, and precise lookup and counting over long histories in synthetic streams. OpenResearcher tasks use binary correctness rewards, averaged across questions in multi-question sessions. Details on optimization, data construction, and interaction budgets appear in Appendix D.

| Task |
| Questions |
| Timing |
| BCP-Multi |
| 828 |
| before |
| AMA-Bench file |
| 2,496 |
| before |
| AMA-Bench stream |
| 2,268 |
| after |
| ContextBench KV |
| 576 |
| after |
| ContextBench Log |
| 480 |
| after |
Table 2: Evaluation Task Sizes. Questions are totals per evaluation run. Timing indicates whether questions are revealed before or after the relevant input.

#### 4.3 Evaluation Tasks

We evaluate GrepMem on BCP-Multi, AMA-Bench file and stream (Zhao et al., 2026), and ContextBench (Shao et al., 2026), as summarized in Table 2. These tasks are distinguished by whether questions are revealed before or after the relevant input. When questions are known in advance, agents can use them to guide retention and search. This setting tests whether agents can retain findings while investigating multiple research questions (BCP-Multi) or search recorded
trajectories with a shared search tool (AMA-Bench file). When questions are revealed after the input, agents must process the input without knowing future needs, so answering depends on whether relevant details remain available in the working context or, for strategies supporting retrieval, through memory search (AMA-Bench stream and ContextBench).

#### Questions provided before the input.

BCP-Multi extends single-question evaluation to test retention across research questions. We group three questions into one episode so that findings from earlier searches must remain accessible while the agent investigates other questions and prepares a joint final answer.
We construct it from BrowseComp-Plus (Chen et al., 2026) by shuffling its 830 BrowseComp questions (Wei et al., 2025) with a fixed seed into 276 disjoint triples, omitting the remaining two questions.
All three questions are provided together in the initial prompt and are answered together within 60 turns over the original 100K-document corpus. The agent retains its context across all three questions in each episode. AMA-Bench file uses recorded agent trajectories and associated question–answer pairs provided by the benchmark (Zhao et al., 2026), with the source trajectories kept outside the model’s working context and accessible through grep_trajectory. We evaluate 208 trajectories, with the agent answering all 12 questions for each trajectory in a single session with a shared budget of 60 turns. We provide all context management strategies with grep_trajectory, a tool that searches recorded actions and observations using regular expressions and returns matching lines grouped by step. Unlike grep_history, which searches the agent’s own interaction history, grep_trajectory searches the benchmark-provided fixed source trajectory.

#### Questions revealed after the input.

ContextBench (Shao et al., 2026) evaluates whether agents can recall information from long sequences of key–value records or service logs. The agent receives these records incrementally, then answers 24 questions about them. KV Store requires retrieving exact values, while Log Triage requires finding specific log entries and counting entries that satisfy given conditions. We evaluate input sequences ranging from 33K to 968K tokens across 11 length levels, with four random seeds per level.
AMA-Bench stream evaluates question answering over recorded agent trajectories presented incrementally. Unlike AMA-Bench file, which stores the source trajectory as a searchable file, AMA-Bench stream feeds each trajectory into the agent’s context in successive chunks of approximately 12K characters. We evaluate 189 trajectories, each containing at most 128K tokens. After the agent has processed an entire trajectory, we save its final context and memory state. Each of the trajectory’s 12 questions is then answered independently, starting from an independent copy of the final context and memory state. Both settings hide questions during input processing, preventing question-guided retention.

#### 4.4 Metrics and Reporting

We evaluate the model before and after RL training. OpenResearcher, BCP-Multi, and AMA-Bench answers are graded by gpt-5.6-sol (OpenAI, 2026) against references; ContextBench uses its official programmatic graders. We report 95% confidence intervals for accuracy. These intervals reflect variation across test items, not across training runs. We report total token cost across all model calls, including summarization and recall (Appendix E).

### 5 Results and Analysis

| Questions known before the input |
| Questions revealed after the input |
| Strategy |
| BCP-Multi |
| AMA-Bench file |
| AMA-Bench stream |
| ContextBench KV |
| ContextBench Log |
| Avg. |
| After RL |
| ReAct |
| 0.2 |
| 38.3 |
| 26.6 |
| 0.0 |
| 0.0 |
| 13.0 |
| SUPO |
| 38.1 |
| 45.5 |
| 45.2 |
| 13.9 |
| 6.6 |
| 29.8 |
| Masking |
| 34.8 |
| 44.5 |
| 44.9 |
| 20.7 |
| 6.6 |
| 30.3 |
| MemGPT |
| 39.9 |
| 46.4 |
| 45.4 |
| 99.9 |
| 50.0 |
| 56.3 |
| GrepMem |
| 46.9 |
| 46.3 |
| 46.1 |
| 97.4 |
| 95.3 |
| 66.4 |
| Before RL |
| ReAct |
| 0.0 |
| 22.4 |
| 26.2 |
| 0.0 |
| 0.0 |
| 9.7 |
| SUPO |
| 45.2 |
| 45.5 |
| 41.7 |
| 10.9 |
| 6.6 |
| 30.0 |
| Masking |
| 18.6 |
| 42.3 |
| 42.1 |
| 13.3 |
| 5.5 |
| 24.4 |
| MemGPT |
| 34.4 |
| 45.4 |
| 46.1 |
| 95.8 |
| 48.9 |
| 54.1 |
| GrepMem |
| 40.9 |
| 46.9 |
| 45.8 |
| 93.9 |
| 75.0 |
| 60.5 |
Table 3: Accuracy Before and After RL Training.
We compare the accuracy (%) of five context management
strategies using Qwen3.5-9B before and after training with
the same RL recipe (§4).
Within each block, bold marks the best value
in each column, and underlining marks the second best.
For ContextBench, we report exact-value accuracy on KV Store
and exact-answer accuracy on Log Triage.
Avg. denotes the mean accuracy across five tasks.

Figure 3: Evaluation Performance of Five Context Management Strategies During RL Training. Scores are averaged over the evaluation samples available at each checkpoint. Evaluation details are provided in Appendix E.

We evaluate the effectiveness of different context management strategies in terms of accuracy, token cost, and how their performance changes with RL training. Table 3 compares accuracy before and after RL, while Figure 3 tracks performance throughout training. Building on these results, we further examine when GrepMem improves accuracy, how RL affects different context management strategies, how performance varies with stream length, and the trade-off between accuracy and token cost.

#### 5.1 Where Does GrepMem Improve Accuracy?

#### Questions known before the input.

On BCP-Multi, the RL-trained GrepMem achieves 46.9% accuracy, outperforming SUPO by 8.8 percentage points and MemGPT by 7.0 points. Although all three questions are provided in the initial prompt, the agent must retain findings from earlier searches while investigating subsequent questions.
SUPO and GrepMem average 25–27 context compactions per episode, testing whether these findings remain accessible after repeated summarization. GrepMem can recover findings omitted during compaction by searching its interaction history.
On AMA-Bench file, by contrast, all strategies can revisit the original trajectory through a shared search tool, while all strategies except ReAct perform similarly, suggesting that searching the agent’s own history provides the greatest benefit when the original information is no longer directly accessible.

#### Questions revealed after the input.

The largest gains over lossy baselines occur on ContextBench, where KV Store and Log Triage require exact values or individual log entries that summarization can discard, making them well suited to lossless recall.
After RL, GrepMem achieves 97.4% accuracy on KV Store and 95.3% on Log Triage, compared with just 6.6–20.7% for SUPO and Masking. However, revealing questions after the input does not by itself make lossless recall beneficial.
On AMA-Bench stream, all strategies except ReAct differ in accuracy by at most 1.2 percentage points after RL, and GrepMem’s lead over SUPO narrows from 4.1 points before RL to 0.9 points after RL.
Even on trajectories exceeding the context window, the gain is not statistically significant. Unlike ContextBench, many AMA-Bench stream questions concern causes or state changes that summaries can preserve, rather than exact values or log entries. These results suggest that the value of lossless recall depends more on whether a question requires details omitted by summarization than on when the question is revealed.

#### 5.2 How Does RL Affect Context Management Strategies?

Figure 4: ContextBench Performance Across Stream Lengths. We evaluate how stream length affects ContextBench performance before (dashed) and after RL (solid) training.

Figure 5: Per-Task Accuracy vs. Token Cost After RL. We compare the accuracy and token usage of RL-trained strategies on each evaluation task. Cost is the number of tokens processed per episode (prompt and generated tokens over all LLM calls; ContextBench: per stream), on a log scale. Dashed: the Pareto frontier.

As shown in Table 3, RL improves the average accuracy of most context management strategies, with GrepMem gaining 5.9 percentage points to achieve the highest post-RL average accuracy of 66.4%. The largest improvement occurs on ContextBench Log Triage, where accuracy increases by 20.3 points
since it requires lookup and counting over service logs. RL may improve query formulation and evidence aggregation, enabling GrepMem to retrieve and utilize historical information more effectively. On ContextBench KV Store, accuracy increases by 3.5 points.
Since this task requires exact-value
retrieval for a given key, RL may help GrepMem formulate
more effective search queries.
On BCP-Multi, accuracy improves by 6.0 points.
As agents must retain and reuse
findings across multiple questions in a shared session,
RL may improve search timing, query formulation,
and evidence reuse. In contrast, AMA-Bench file and stream show
almost no improvement after RL (-0.6 and +0.3 points,
respectively). These tasks require reasoning about
state transitions and causal relationships across
agent trajectories, which retrieval optimization alone may not sufficiently address.

These results suggest that RL gains depend not only on whether historical information remains accessible, but also on whether the task’s required operations can be improved through optimizing the agent’s tool-use and evidence-utilization behavior.

#### 5.3 How Does Performance Scale with Stream Length?

As shown in Figure 4, GrepMem maintains strong performance on both KV Store and Log Triage as stream length increases, demonstrating its ability to scale to longer input streams. In contrast, SUPO and masking exhibit substantial performance degradation as stream length grows, with accuracy approaching zero in some settings. MemGPT maintains relatively stable performance on Log Triage but remains substantially below GrepMem, with accuracy around 50%. These widening gaps suggest that preserving searchable history becomes increasingly valuable as input length grows.
Furthermore, RL improves GrepMem’s performance on Log Triage at longer stream lengths, while its KV Store accuracy remains high both before and after training. These results suggest that GrepMem’s searchable history enables effective scaling to longer input streams by preserving access to relevant information, while RL further improves evidence utilization. Such capabilities are valuable for long-running agents, where historical information accumulates beyond the model’s context window.

#### 5.4 What Does Grep Cost?

GrepMem lies on the accuracy–token-cost Pareto frontier across all five benchmark settings: no evaluated strategy is both cheaper and more accurate (Figures 1 and 5).
Compared with SUPO, it uses only 6% more tokens on BCP-Multi and 5% fewer on AMA-Bench file while achieving higher accuracy. On ContextBench, it substantially outperforms SUPO with only 19% additional token usage and consumes only 29% as many tokens as MemGPT. The notable exception is AMA-Bench stream, where GrepMem uses 2.3× as many tokens as SUPO for a small improvement in accuracy and calls grep roughly 19 times per trajectory. These results suggest that recall incurs additional retrieval cost, but it is worthwhile and most cost-effective when the retrieved evidence materially improves the final answer.

### 6 Conclusion

We introduce GrepMem, a simple, lossless, and index-free memory mechanism that combines context summarization with a complete, searchable interaction history. Our results demonstrate that GrepMem supports accurate long-horizon recall, scales effectively to increasingly long input streams, and lies on the accuracy–token-cost Pareto frontier across all five evaluation tasks. Comparisons before and after RL training further show that RL can improve how agents retrieve and utilize historical information, with benefits varying across tasks and context management strategies.

Our work reexamines the boundary between short-term context management and long-term memory in LLM agents. What should an agent forget when it can remember everything, and how much complexity does remembering truly require?
By preserving complete histories alongside compact working contexts, GrepMem suggests that lossless preservation and lossy compaction can serve complementary purposes. Looking ahead, we envision GrepMem as a simple but competitive baseline for evaluating future methods, inspiring principled memory designs for reliable long-running agents.

### Limitations

Our evaluation focuses on controlled benchmarks and a single model, leaving open how GrepMem generalizes to broader agent settings. However, these benchmarks cover diverse memory requirements, from multi-question research to exact recall over long histories, providing evidence for the benefits of lossless memory. GrepMem also relies on lexical search, which may be less effective when relevant information cannot be identified through explicit search patterns. Nevertheless, our goal is not to replace more sophisticated memory systems in every setting, but to demonstrate that preserving raw history and retrieving it with a simple tool can already provide strong performance without structured memory infrastructure. Finally, the benefits of lossless recall depend on the task: when summaries retain sufficient information, additional retrieval may introduce unnecessary overhead. This suggests that an important future direction is to determine when simple, lossless retrieval is most valuable and how to use it selectively.

### Ethics Statement

Our experiments use established benchmarks, fixed offline corpora, and publicly available agent trajectories, without involving human subjects or collecting new personal data. GrepMem preserves complete interaction histories, which may contain sensitive information in real-world deployments. This concern is shared by other memory systems that retain historical interactions, rather than being unique to our approach. As with any persistent memory mechanism, appropriate access controls and data retention policies should be applied according to the deployment setting. Our work focuses on improving long-horizon agent reliability through a simple and transparent memory mechanism. To support transparency and reproducibility, we will release our code, prompts, and trained model checkpoints.
