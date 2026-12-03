# 原文存档｜Self-Context: Graph-Based Context Self-Management for Long-Horizon Agents

> 来源：arXiv 2612.01681　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.01681
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Effective context management is essential for long-horizon agents because context is a finite resource, and context windows of any size remain subject to context pollution and information relevance concerns.
However, existing approaches assume that keeping critical findings in the interaction history is sufficient for later decisions and struggle with accumulating context noise and irreversible context compaction.
To address these challenges, we propose Self-Context, a graph-based plug-and-play framework between the LLM and its native harness.
It allows the LLM to take over context management through two components: graph management for structured exploration and history management for preserving critical interaction details.
Graph management records exploration attempts and their findings in an editable working graph.
History management uses fold and unfold to replace interaction history with summary notes and restore the original history when needed.
Extensive experiments on three agent tasks show that Self-Context improves both task performance and interaction efficiency by keeping critical findings available for later decisions and maintaining exploration coherence.

Code   
 Project Page

### 1 Introduction

Figure 1: Comparison of context management methods.
The baseline buries critical information under accumulating context noise and loses findings across compaction rounds.
In contrast, Self-Context keeps critical information in focus and preserves findings in a structured graph.

Large language models (LLMs) have enabled agents to solve complex tasks through tool use and interaction with external environments (Yao et al., 2023; Shinn et al., 2023; Jimenez et al., 2024; Yang et al., 2024; Yao et al., 2025; Anthropic, 2025b; Anthropic, 2026b; Team et al., 2026; Qwen Team, 2026b).
However, extending these capabilities to long-horizon tasks requires agents to maintain coherent, goal-directed behavior across many interactions (Anthropic, 2026a; Young, 2025).
Tool results and exploration records accumulate throughout these interactions (Zhou et al., 2026).
The agent must retain useful findings within a finite context window while leaving room for subsequent work (Packer et al., 2024; Anthropic, 2025c).
Larger context windows do not eliminate context pollution or information relevance concerns because longer contexts decrease model attention (Liu et al., 2024; Anthropic, 2025b).
Context management is therefore essential for selecting and maintaining the information available to the model throughout task execution (Shihipar, 2026; O’Connor, 2026; Yao et al., 2026).

In practice, existing context management approaches fall into three categories according to who updates the context.
(1) Direct accumulation appends successive interactions to the context, as in conventional ReAct (Yao et al., 2023).
For long-horizon tasks, the growing history can exceed the context window before the task is completed.
(2) Context compaction lets the harness compress the context near its limit to make room for continued execution (Anthropic, 2025b; Guo, 2026).
Such compaction can discard critical details whose importance becomes apparent only later (Schwartz, 2026; Anthropic, 2026b).
(3) Context self-management lets the task model revise its own context as the task proceeds (Li et al., 2026b; Sun et al., 2026; Li et al., 2026c; Shao et al., 2026).
This allows the model to adaptively decide what is most important to maintain in the context.

Despite these advances, existing approaches largely assume that keeping critical findings in the interaction history is sufficient for later decisions (Anthropic, 2025b).
However, as shown in Figure 1, this assumption overlooks two challenges for long-horizon tasks in practice.
(i) Accumulating Context Noise. Tool results and exploration details remain in the context after they are no longer useful and accumulate over a long-horizon task (Phillips, 2026; Carlini, 2026; Zhou et al., 2026; Li et al., 2026b).
The accumulated noise buries critical information and causes the agent to base later decisions on obsolete tool results.
(ii) Irreversible Context Compaction.
Context compaction overwrites interaction history with summaries, removing the record of which approaches succeeded or failed and the evidence for those outcomes (Zhang et al., 2026a).
Context self-management typically does not keep findings linked to the explored directions or keep original interaction history recoverable.
In a long-horizon task, the agent therefore retries rejected approaches or follows outdated decisions (Mishra-Sharma, 2026).

To address these challenges, we propose Self-Context, a graph-based plug-and-play context self-management framework for long-horizon tasks. It bridges the LLM and its native harness, allowing the LLM to take over context management through two components: graph management for structured exploration and history management for preserving critical interaction details. Specifically, graph management records exploration attempts and their findings in an editable working graph so the model can link findings, retain failure reasons, and revise conclusions as evidence changes. History management uses fold and unfold to replace interaction history with summary notes and restore the original history when needed.
Together, these components retain the structured findings that inform subsequent decisions while reducing noisy interaction details and keeping the original records recoverable.
The model is instructed to generate editing operations for graph management and history management alongside its task actions. Self-Context then applies these operations to construct the next context.
The native harness only executes tool calls, and the model parameters remain fixed throughout execution.

We conduct extensive experiments on three challenging agent tasks to show the problems of existing context management approaches and evaluate our proposed Self-Context.
The three task domains are search, code, and working, evaluated on BrowseComp-Plus (Chen et al., 2026), Terminal-Bench 2.1 (Merrill et al., 2026), and QwenClawBench (Qwen Team and Alibaba Data, 2026), respectively. With two model backbones (Qwen3.6-27B and Qwen3.8-27B), most baselines fall below Vanilla Harness and are effective only on particular tasks.
Self-Context generalizes across different agent tasks and reaches scores of 51.4% and 69.8% on Qwen3.6-27B and Qwen3.8-27B, improving over Vanilla Harness by 3.6 and 5.7 percentage points. Moreover, we conduct component ablations on history and graph management, showing that both are necessary for effective context management.
Our contributions are threefold:

• 
We show that existing context management approaches struggle with accumulating context noise and irreversible context compaction. We present the insight that the agent should jointly maintain structured findings and recoverable interaction history.

• 
We propose Self-Context, a plug-and-play framework between the LLM and its native harness that builds the next context by applying graph and history operations generated by the model.

• 
We evaluate the framework on three agent benchmarks with two model backbones and use component ablations to assess the contributions of history and graph management.

### 2 Related Work

Long-horizon agents need to carry out arbitrarily long tasks within a finite context window, making it essential to retain information needed for later decisions and discard irrelevant content (Guo, 2026; Anthropic, 2025c; Young, 2025).
ReAct accumulates reasoning, actions, and observations in a growing context (Yao et al., 2023), while observation masking and context editing omit older tool results from subsequent inputs (Lindenbauer et al., 2025; Anthropic, 2025a).

To preserve progress, agents consolidate earlier work into summaries or notes (Wu et al., 2026; Li et al., 2026b; Verma, 2026; Zhu et al., 2026) or update compact state each turn (Zhou et al., 2026; Hoy et al., 2026).
Reflection and evidence management further support revising checklists, memory, and conclusions as evidence changes (Anthropic, 2026c; Yao et al., 2026; Huang et al., 2026).
Context isolation also passes selected feedback or subtask results to planning or parent contexts, keeping detailed execution traces separate (Zhang et al., 2026a; Wang et al., 2026; Sun et al., 2026).

Other approaches let models construct subsequent inputs by editing live-context files, writing programs, or issuing editing commands (Shao et al., 2026; O’Connor, 2026; Lin et al., 2026; Deng et al., 2026).
Archives and retrieval tools retain access to omitted material for later queries (Packer et al., 2024; Xu et al., 2026; Li et al., 2026a; Busch et al., 2026; Franke, 2026; Li et al., 2026c).
Observed tool-value reuse or declared episode dependencies can also guide history retention (Kashmira et al., 2026; Semenov and Dorofeev, 2026).
Context-management decisions can be learned through reinforcement learning (Pan et al., 2026; Zhang et al., 2026b) or trajectory supervision (Ye et al., 2026; Liu et al., 2026; Lu et al., 2026).
However, irreversible context compaction separates evolving conclusions from supporting evidence (Anthropic, 2025b; Young, 2025).

### 3 Preliminary

We consider multi-turn tasks in which an agent follows a task instruction qq through repeated interaction with an environment.
The agent comprises a language model πθ_ with parameters θ and a harness ℋH.
Let ctc_{t} denote the model-facing context constructed after step tt.
The initial context c0c_{0} contains the task instruction qq, system instructions ss, and tool definitions.
Following the ReAct paradigm (Yao et al., 2023), at a tool call step tt (1≤t≤T1≤ t≤ T) the model generates a response conditioned on ct−1c_{t-1}:

| (rt,ht,at)∼πθ(⋅∣ct−1).(r_{t},h_{t},a_{t})_( c_{t-1}). |
| (1) |
Here, rtr_{t} denotes the reasoning content in the `<think>` block.
The components hth_{t} and ata_{t} denote assistant content and tool calls, respectively.
The harness executes ata_{t} in the task environment and returns tool results oto_{t}.
Standard ReAct extends the context by directly appending each new interaction:

| ct=ct−1⊕(rt,ht,at,ot),c_{t}=c_{t-1}(r_{t},h_{t},a_{t},o_{t}), |
| (2) |
where ⊕ denotes concatenation.
This formulation includes reasoning when the harness retains it in subsequent inputs; the implementation in Section 4 stores assistant content, tool calls, and tool results in its native history.
For long-horizon agent tasks, directly accumulating interactions decreases model attention (Liu et al., 2024; Anthropic, 2025b) and can exhaust the context window before task completion.
Given a window capacity of BB tokens, the context must satisfy |ct|tok≤B|c_{t}|_{tok}≤ B while leaving room for the model’s response.
The harness can invoke compaction (Anthropic, 2025b) to condense the history with a model that retains key decisions and unresolved issues while removing redundant tool outputs or messages:

| ct=𝒞ℋ​(ct−1⊕(rt,ht,at,ot)),c_{t}=C_{H}(c_{t-1}(r_{t},h_{t},a_{t},o_{t})), |
| (3) |
where 𝒞ℋC_{H} denotes this harness-controlled compaction operation.
Here, compaction follows a predefined harness policy and may irreversibly discard details needed later.
Context self-management (Shao et al., 2026) gives the task model control over when and how to update its context during task execution:

| ct=fθself​(ct−1),c_{t}=f_^{self}(c_{t-1}), |
| (4) |
where fθselff_^{self} denotes the model-controlled context transition.
However, context self-management still faces the challenge of organizing useful findings and failure reasons while limiting noisy exploration details within the context budget.

### 4 Method

To support structured and efficient context self-management, we propose Self-Context as a graph-based plug-and-play framework that operates between the LLM πθ_ and the harness ℋH.
As illustrated in Figure 2, it combines history management 𝒯T (Section 4.2), which preserves access to critical interaction details, with graph management 𝒢G (Section 4.3), which organizes exploration findings.
The model proposes history and graph edits alongside its task response, and Self-Context applies these edits before constructing the next model input.
The procedure is detailed in Algorithm 1.

Figure 2: Overview of Self-Context.
At turn tt, the parser splits the model outputs rt′r^_{t} and ht′h^_{t} into pure reasoning content rtr_{t}, pure assistant content hth_{t}, history operations ut𝒯u_{t}^{T}, and graph operations ut𝒢u_{t}^{G}.
The harness ℋH executes the tool calls ata_{t} to obtain the results oto_{t}, and the turn (ht,at,ot)(h_{t},a_{t},o_{t}) extends the native history Ht−1H_{t-1} into HtH_{t}.
History management updates Ut−1U_{t-1} with ut𝒯u_{t}^{T} to obtain UtU_{t}, which maps HtH_{t} to the critical history FtF_{t}.
Graph management applies ut𝒢u_{t}^{G} to Gt−1G_{t-1} to obtain the working graph GtG_{t}.
The concatenation ct=Ft⊕Gtc_{t}=F_{t} G_{t} is the input to πθ_ at turn t+1t+1.

#### 4.1 Self-Context Pipeline

Self-Context maintains a working graph GtG_{t} to organize findings and explored directions so the model can revise conclusions and retain failure reasons.
The native history HtH_{t} records the interaction turns through step tt as triples (hi,ai,oi)(h_{i},a_{i},o_{i}) for 1≤i≤t1≤ i≤ t.
Let UtU_{t} denote the accumulated history operations.
Applying these operations to HtH_{t} produces the critical history FtF_{t} used to construct the next context.

Formally, we initialize H0=F0=c0H_{0}=F_{0}=c_{0} and U0=∅U_{0}=, and create a goal node containing the task description qq in G0G_{0}.
We extend the system prompt ss to instruct πθ_ to generate context-management operations in a structured format alongside its task response.
The context builder then sets c0←c0⊕G0c_{0}arrow c_{0} G_{0} for the first model call.
At interaction step tt, the LLM πθ_ generates a response conditioned on ct−1c_{t-1}:

| (rt′,ht′,at)∼πθ(⋅∣ct−1),(r_{t}^,h_{t}^,a_{t})_( c_{t-1}), |
| (5) |
where rt′r_{t}^ and ht′h_{t}^ denote the raw reasoning content and assistant content before context-management parsing.
Moreover, the tool call content ata_{t} is provided by the native tool call parser.
Self-Context extracts context-management operations from rt′r_{t}^ and ht′h_{t}^:

| (rt,ht,ut𝒯,ut𝒢)=Parser⁡(rt′,ht′),(r_{t},h_{t},u_{t}^{T},u_{t}^{G})={Parser}(r_{t}^,h_{t}^), |
| (6) |
where rtr_{t} and hth_{t} denote the reasoning content and the assistant content after removing context-management markup, respectively. The ut𝒯u_{t}^{T} and ut𝒢u_{t}^{G} are the history and graph operation sequences extracted from the `<graph>` block (Appendix A.2).
For each operation type, the parser returns an empty sequence when the model emits no such operations or their format cannot be parsed.
Self-Context returns the tool calls ata_{t} to ℋH.
The harness executes native tool calls ata_{t} and returns tool results oto_{t}, or processes hth_{t} as a final response when the task terminates.
We then update the interaction critical history FtF_{t} and working graph GtG_{t} as

| Ht H_{t} |
| =Ht−1⊕(ht,at,ot),=H_{t-1}(h_{t},a_{t},o_{t}), |
| (7) |
| Ut U_{t} |
| =Ut−1⊕ut𝒯,=U_{t-1} u_{t}^{T}, |
| Ft F_{t} |
| =𝒯⁡(Ht,Ut),=T(H_{t},U_{t}), |
| Gt G_{t} |
| =𝒢⁡(Gt−1,ut𝒢),=G(G_{t-1},u_{t}^{G}), |
where ⊕ refers to the concatenation operation.
The reasoning content rtr_{t} participates in response processing but is not stored in HtH_{t}.
History management 𝒯T produces FtF_{t} by applying the accumulated operation sequence UtU_{t} to the native history HtH_{t} (Section 4.2).
Graph management 𝒢G applies the graph operations ut𝒢u_{t}^{G} to update the working graph from Gt−1G_{t-1} to GtG_{t} (Section 4.3).
To keep structured findings accessible and make room for subsequent interactions, we construct the next context as:

| ct=Ft⊕Gt.c_{t}=F_{t} G_{t}. |
| (8) |
Here, ⊕ concatenates FtF_{t} with the serialized working graph GtG_{t}. The resulting ctc_{t} contains the processed critical interaction history and the current structured findings.

#### 4.2 History Management 𝒯T

History management preserves critical information while reducing noisy exploration details in the context. The native history HtH_{t} stores the original interaction history of each turn (hi,ai,oi)(h_{i},a_{i},o_{i}).
The processed history FtF_{t} replaces each folded history with a brief summary note and leaves the rest unchanged.
The accumulated operation sequence UtU_{t} determines how HtH_{t} is transformed into FtF_{t}.
Original interaction history remains in HtH_{t} for subsequent recovery.

To this end, the operation set is 𝒰𝒯={fold,unfold}U^{T}=\{ { {fold} },{ {unfold} }\}.
Specifically, (1) fold replaces each selected history (hi,ai,oi)(h_{i},a_{i},o_{i}) with a brief summary note in FtF_{t}; (2) unfold restores the original (hi,ai,oi)(h_{i},a_{i},o_{i}) from HtH_{t}.
At step tt, the model generates the operation sequence ut𝒯u_{t}^{T} with its arguments.
This sequence is concatenated with Ut−1U_{t-1} to obtain the accumulated sequence UtU_{t}.
The component 𝒯T then applies UtU_{t} to the updated history HtH_{t} to produce FtF_{t}, as defined in Eq. 7.
Restoration is subject to history availability and the context budget.

#### 4.3 Graph Management 𝒢G

Graph management organizes findings and explored directions into an editable working graph Gt=(Vt,Et)G_{t}=(V_{t},E_{t}).
This structured record allows the model to revise conclusions as evidence changes and retain failure reasons for subsequent decisions.
Each node in VtV_{t} has a stable identifier, text content, and optional metadata supplied by the model. The type of each node is chosen by the model to indicate its role in exploration.
The runtime retains retracted node records internally and serializes only visible nodes into the model context.
Directed edges in EtE_{t} represent parent relations and allow a node to connect to multiple lines of exploration.

Graph updates use the operation set 𝒰𝒢={add,edit,link,remove}U^{G}=\{ { {add} },{ {edit} },{ {link} },{ {remove} }\}.
Specifically, (1) add creates nodes for findings, conclusions, or failure reasons;
(2) edit revises node content or attributes;
(3) link adds parent relations between nodes;
(4) remove retracts a node from the graph presented to the model while retaining its internal record.
At step tt, the model generates ut𝒢u_{t}^{G} as a sequence of these operations with their arguments.
The component 𝒢G applies them sequentially to Gt−1G_{t-1} to produce GtG_{t}, as defined in Eq. 7.
An empty sequence leaves the graph unchanged.
Errors are reported in the next context while applicable changes persist.

Together, graph and history management preserve structured findings in GtG_{t} while reducing noisy exploration details in FtF_{t}.

### 5 Experiments

| Method |
| BrowseComp-Plus |
| Terminal-Bench 2.1 |
| QwenClawBench |
| Macro Avg. |
| Acc. (%) ↑ |
| Turns ↓ |
| Success (%) ↑ |
| Turns ↓ |
| Score (%) ↑ |
| Turns ↓ |
| Score (%) ↑ |
| Turns ↓ |
| Qwen3.6-27B Qwen Team (2026a) |
| Vanilla Harness |
| 41.6± 0.541.6{[rgb]{0.5,0.5,0.5}0.5} |
| 15.915.9 |
| 49.4± 1.949.4{[rgb]{0.5,0.5,0.5}1.9} |
| 49.449.4 |
| 52.3± 0.952.3{[rgb]{0.5,0.5,0.5}0.9} |
| 11.711.7 |
| 47.847.8 |
| 25.725.7 |
| Mem1 Zhou et al. (2026) |
| 28.7± 0.728.7{[rgb]{0.5,0.5,0.5}0.7} |
| 24.024.0 |
| 21.3± 1.921.3{[rgb]{0.5,0.5,0.5}1.9} |
| 78.678.6 |
| 31.7± 1.531.7{[rgb]{0.5,0.5,0.5}1.5} |
| 38.238.2 |
| 27.227.2 |
| 46.946.9 |
| Spell O’Connor (2026) |
| 23.8± 1.423.8{[rgb]{0.5,0.5,0.5}1.4} |
| 20.920.9 |
| 30.0± 2.830.0{[rgb]{0.5,0.5,0.5}2.8} |
| 13.513.5 |
| 33.1± 1.733.1{[rgb]{0.5,0.5,0.5}1.7} |
| 8.28.2 |
| 29.029.0 |
| 14.214.2 |
| SLA Zhang et al. (2026a) |
| 34.5± 0.234.5{[rgb]{0.5,0.5,0.5}0.2} |
| 22.822.8 |
| 33.7± 1.133.7{[rgb]{0.5,0.5,0.5}1.1} |
| 74.574.5 |
| 37.9± 3.237.9{[rgb]{0.5,0.5,0.5}3.2} |
| 49.949.9 |
| 35.435.4 |
| 49.149.1 |
| Self-Compact Li et al. (2026b) |
| 33.3± 0.133.3{[rgb]{0.5,0.5,0.5}0.1} |
| 15.015.0 |
| 36.3± 3.636.3{[rgb]{0.5,0.5,0.5}3.6} |
| 56.456.4 |
| 48.6± 1.848.6{[rgb]{0.5,0.5,0.5}1.8} |
| 17.017.0 |
| 39.439.4 |
| 29.529.5 |
| Context-Folding Sun et al. (2026) |
| 49.8± 0.749.8{[rgb]{0.5,0.5,0.5}0.7} |
| 25.225.2 |
| 40.1± 1.740.1{[rgb]{0.5,0.5,0.5}1.7} |
| 46.546.5 |
| 49.3± 0.349.3{[rgb]{0.5,0.5,0.5}0.3} |
| 10.210.2 |
| 46.446.4 |
| 27.327.3 |
| CLM Shao et al. (2026) |
| 46.2± 1.446.2{[rgb]{0.5,0.5,0.5}1.4} |
| 24.524.5 |
| 42.7± 4.142.7{[rgb]{0.5,0.5,0.5}4.1} |
| 54.354.3 |
| 50.2± 1.250.2{[rgb]{0.5,0.5,0.5}1.2} |
| 30.030.0 |
| 46.446.4 |
| 36.336.3 |
| ACM Li et al. (2026c) |
| 43.1± 1.343.1{[rgb]{0.5,0.5,0.5}1.3} |
| 16.416.4 |
| 45.3± 0.645.3{[rgb]{0.5,0.5,0.5}0.6} |
| 55.455.4 |
| 52.5± 2.252.5{[rgb]{0.5,0.5,0.5}2.2} |
| 24.924.9 |
| 47.047.0 |
| 32.232.2 |
| Self-Context (Ours) |
| 47.3± 0.747.3{[rgb]{0.5,0.5,0.5}0.7} |
| 17.517.5 |
| 53.6± 3.653.6{[rgb]{0.5,0.5,0.5}3.6} |
| 40.140.1 |
| 53.2± 0.653.2{[rgb]{0.5,0.5,0.5}0.6} |
| 9.69.6 |
| 51.451.4 |
| 22.422.4 |
| Qwen3.8-27B Qwen Team (2026b) |
| Vanilla Harness |
| 53.1± 1.853.1{[rgb]{0.5,0.5,0.5}1.8} |
| 14.514.5 |
| 74.2± 1.174.2{[rgb]{0.5,0.5,0.5}1.1} |
| 49.349.3 |
| 65.0± 1.165.0{[rgb]{0.5,0.5,0.5}1.1} |
| 17.117.1 |
| 64.164.1 |
| 27.027.0 |
| SLA Zhang et al. (2026a) |
| 40.7± 0.640.7{[rgb]{0.5,0.5,0.5}0.6} |
| 21.721.7 |
| 21.7± 3.621.7{[rgb]{0.5,0.5,0.5}3.6} |
| 90.290.2 |
| 24.0± 0.724.0{[rgb]{0.5,0.5,0.5}0.7} |
| 58.758.7 |
| 28.828.8 |
| 56.956.9 |
| Mem1 Zhou et al. (2026) |
| 36.6± 0.436.6{[rgb]{0.5,0.5,0.5}0.4} |
| 13.513.5 |
| 22.5± 1.122.5{[rgb]{0.5,0.5,0.5}1.1} |
| 83.883.8 |
| 33.0± 1.233.0{[rgb]{0.5,0.5,0.5}1.2} |
| 55.755.7 |
| 30.730.7 |
| 51.051.0 |
| Spell O’Connor (2026) |
| 38.7± 0.438.7{[rgb]{0.5,0.5,0.5}0.4} |
| 19.819.8 |
| 49.1± 4.749.1{[rgb]{0.5,0.5,0.5}4.7} |
| 12.612.6 |
| 46.8± 1.346.8{[rgb]{0.5,0.5,0.5}1.3} |
| 8.88.8 |
| 44.944.9 |
| 13.713.7 |
| Self-Compact Li et al. (2026b) |
| 42.9± 0.742.9{[rgb]{0.5,0.5,0.5}0.7} |
| 11.911.9 |
| 56.9± 2.856.9{[rgb]{0.5,0.5,0.5}2.8} |
| 52.452.4 |
| 61.9± 0.861.9{[rgb]{0.5,0.5,0.5}0.8} |
| 20.420.4 |
| 53.953.9 |
| 28.228.2 |
| Context-Folding Sun et al. (2026) |
| 55.3± 0.955.3{[rgb]{0.5,0.5,0.5}0.9} |
| 22.222.2 |
| 61.4± 0.661.4{[rgb]{0.5,0.5,0.5}0.6} |
| 50.650.6 |
| 61.7± 0.261.7{[rgb]{0.5,0.5,0.5}0.2} |
| 20.320.3 |
| 59.559.5 |
| 31.031.0 |
| CLM Shao et al. (2026) |
| 43.6± 0.243.6{[rgb]{0.5,0.5,0.5}0.2} |
| 18.918.9 |
| 65.2± 1.165.2{[rgb]{0.5,0.5,0.5}1.1} |
| 46.846.8 |
| 64.3± 3.664.3{[rgb]{0.5,0.5,0.5}3.6} |
| 26.226.2 |
| 57.757.7 |
| 30.630.6 |
| ACM Li et al. (2026c) |
| 53.0± 1.253.0{[rgb]{0.5,0.5,0.5}1.2} |
| 15.015.0 |
| 65.9± 3.965.9{[rgb]{0.5,0.5,0.5}3.9} |
| 48.148.1 |
| 69.7± 1.669.7{[rgb]{0.5,0.5,0.5}1.6} |
| 23.423.4 |
| 62.962.9 |
| 28.828.8 |
| Self-Context (Ours) |
| 57.3± 0.357.3{[rgb]{0.5,0.5,0.5}0.3} |
| 15.415.4 |
| 82.0± 1.982.0{[rgb]{0.5,0.5,0.5}1.9} |
| 33.633.6 |
| 70.2± 1.470.2{[rgb]{0.5,0.5,0.5}1.4} |
| 12.812.8 |
| 69.869.8 |
| 20.620.6 |
Table 1: Results on three benchmarks with Qwen3.6-27B and Qwen3.8-27B.
Performance is mean ± standard deviation over three runs, and Turns is the mean number of interaction turns.
Bold marks the best performance.

This section presents a comprehensive evaluation of Self-Context across three agent benchmarks and two model backbones.
Our experiments address the following three research questions.
RQ1 (Main Results): How does Self-Context compare with baselines in task performance and interaction efficiency across domains and model backbones?
RQ2 (Ablation Study): How do history management and graph management contribute individually and jointly to task performance?
RQ3 (Analysis): How does Self-Context influence agents’ exploration and context-management behavior? Furthermore, case studies are provided in Appendix B.

#### 5.1 Experimental Setup

Benchmarks and Evaluation.
We evaluate our proposed Self-Context across three distinct domains using BrowseComp-Plus (Chen et al., 2026) for search, Terminal-Bench 2.1 (Merrill et al., 2026) for code, and QwenClawBench (Qwen Team and Alibaba Data, 2026) for working.
The primary metrics are answer accuracy for BrowseComp-Plus, task success rate for Terminal-Bench 2.1, and the score for QwenClawBench.
All performance metrics are expressed as percentages.
We evaluate Self-Context and all baselines using Qwen3.6-27B and Qwen3.8-27B as model backbones.
For each benchmark, we report performance as mean ± standard deviation over three individual runs.
Interaction efficiency is measured by Turns, the mean number of interaction turns.
Macro Avg. gives equal weight to the three benchmarks for both performance and Turns.
Benchmarks and evaluation details are provided in Appendix C.1.

Baselines.
We compare Self-Context against Vanilla Harness and seven baselines for context management and agent execution.
Vanilla Harness is a ReAct search agent with BM25 retrieval (Robertson and Zaragoza, 2009) on BrowseComp-Plus, mini-SWE-agent (Yang et al., 2024) on Terminal-Bench 2.1, and OpenClaw11
 1
 
 
 
 https://github.com/openclaw/openclaw on QwenClawBench.
We include Mem1 (Zhou et al., 2026) and Self-Compact (Li et al., 2026b) for memory consolidation and adaptive compaction.
Additional context-management baselines are Context-Folding (Sun et al., 2026), ACM (Li et al., 2026c), and CLM (Shao et al., 2026).
We also compare with SLA (Zhang et al., 2026a) and Spell (O’Connor, 2026) as alternative agent execution frameworks.
Baseline details are provided in Appendix C.2.

#### 5.2 Main Results (RQ1)

| Method |
| BrowseComp-Plus |
| Terminal-Bench 2.1 |
| QwenClawBench |
| Macro Avg. |
| Acc. (%) ↑ |
| Turns ↓ |
| Success (%) ↑ |
| Turns ↓ |
| Score (%) ↑ |
| Turns ↓ |
| Score (%) ↑ |
| Turns ↓ |
| Self-Context |
| 57.3± 0.357.3{[rgb]{0.5,0.5,0.5}0.3} |
| 15.415.4 |
| 82.0± 1.982.0{[rgb]{0.5,0.5,0.5}1.9} |
| 33.633.6 |
| 70.2± 1.470.2{[rgb]{0.5,0.5,0.5}1.4} |
| 12.812.8 |
| 69.869.8 |
| 20.620.6 |
| w/o 𝒯T |
| 56.7± 0.556.7{[rgb]{0.5,0.5,0.5}0.5} |
| 13.913.9 |
| 68.9± 0.668.9{[rgb]{0.5,0.5,0.5}0.6} |
| 35.935.9 |
| 66.4± 1.266.4{[rgb]{0.5,0.5,0.5}1.2} |
| 15.615.6 |
| 64.064.0 |
| 21.821.8 |
| w/o 𝒢G |
| 48.5± 0.748.5{[rgb]{0.5,0.5,0.5}0.7} |
| 18.218.2 |
| 68.9± 2.868.9{[rgb]{0.5,0.5,0.5}2.8} |
| 40.240.2 |
| 66.3± 1.766.3{[rgb]{0.5,0.5,0.5}1.7} |
| 17.117.1 |
| 61.261.2 |
| 25.225.2 |
| w/o 𝒯T and 𝒢G |
| 41.0± 1.041.0{[rgb]{0.5,0.5,0.5}1.0} |
| 14.514.5 |
| 76.4± 4.176.4{[rgb]{0.5,0.5,0.5}4.1} |
| 35.735.7 |
| 55.5± 1.355.5{[rgb]{0.5,0.5,0.5}1.3} |
| 12.712.7 |
| 57.657.6 |
| 21.021.0 |
Table 2: Component ablations conducted on Qwen3.8-27B.

Table 1 summarizes the main comparisons across three benchmarks and two model backbones.
RQ1 is addressed by the following three observations.

Self-Context improves overall performance over competing baselines.
Several baselines perform below Vanilla Harness in macro-average score.
For Qwen3.8-27B, ACM and CLM score 62.9% and 57.7%, respectively, compared with 64.1% for Vanilla Harness.
However, Self-Context reaches 69.8% and improves over Vanilla Harness by 5.7 percentage points.
The same trend holds with Qwen3.6-27B, where Self-Context raises the macro-average score from 47.8% to 51.4%.
It also improves over Vanilla Harness on all three benchmarks with both backbones.
These results suggest that jointly organizing exploration findings within a graph and preserving critical interaction details offers an effective design for context management.

Self-Context generalizes across agent domains and model backbones.
We evaluate Self-Context on search, code, and working with BrowseComp-Plus, Terminal-Bench 2.1, and QwenClawBench, respectively.
With both Qwen3.6-27B and Qwen3.8-27B, Self-Context outperforms the other evaluated methods on Terminal-Bench 2.1 and QwenClawBench.
On BrowseComp-Plus, it also outperforms them with Qwen3.8-27B.
It falls below Context-Folding only with Qwen3.6-27B, at 47.3% against 49.8%.
These results indicate that the gain transfers across search, code, and working for both model backbones.

Self-Context achieves a better balance between task performance and interaction efficiency.
The performance gains are accompanied by shorter interaction sequences on Terminal-Bench 2.1 and QwenClawBench.
For Qwen3.8-27B on Terminal-Bench 2.1, success increases from 74.2% to 82.0% while turns decrease from 49.3 to 33.6.
On QwenClawBench, the score rises from 65.0% to 70.2% as turns fall from 17.1 to 12.8.
Relative to Vanilla Harness, macro-average turns are reduced by 12.8% with Qwen3.6-27B and 23.7% with Qwen3.8-27B.
BrowseComp-Plus uses slightly more turns with both backbones while achieving higher accuracy.
Thus, stronger task performance can accompany shorter interaction sequences, particularly in code and working tasks.

Figure 3: Distribution of action types over agent turns.
For each benchmark, Vanilla Harness is plotted above the axis and Self-Context below, both with Qwen3.6-27B.

#### 5.3 Ablation Study (RQ2)

To address RQ2, Table 2 compares Self-Context with three ablated variants using Qwen3.8-27B.
The first two variants disable history management 𝒯T or graph management 𝒢G.
The third removes both components and retains the XML format.

w/o 𝒯T.
We disable history management and keep graph management.
The macro-average score falls from 69.8% to 64.0%.
Terminal-Bench 2.1 accounts for most of this loss. Success falls from 82.0% to 68.9%.
These code tasks run through long terminal interactions, so the unreduced tool results remain in the context used by later commands.
QwenClawBench falls by 3.8 percentage points and BrowseComp-Plus falls by 0.6 percentage points.
History management is therefore needed to limit accumulating context noise.

w/o 𝒢G.
We remove graph management and keep history management.
The macro-average score falls from 69.8% to 61.2%.
Terminal-Bench 2.1 falls from 82.0% to 68.9%.
Later commands in these code tasks depend on which approaches have already failed.
BrowseComp-Plus falls from 57.3% to 48.5%.
Search needs the findings and explored directions that connect retrieved evidence to the current answer.
QwenClawBench falls by 3.9 percentage points.
History management without graph management therefore removes the exploration state that later decisions use.

w/o 𝒯T and 𝒢G.
To examine the effect of additionally introducing the XML format, we remove history management and graph management and retain the XML format.
To ensure format consistency, task actions are submitted inside `<commit>` rather than through the native tool interface.
The macro-average score falls from 69.8% to 57.6%.
Most of this loss comes from BrowseComp-Plus and QwenClawBench, which fall from 57.3% to 41.0% and from 70.2% to 55.5%.
Search and working both lose the structured findings and the managed history that later decisions use.
Terminal-Bench 2.1 falls from 82.0% to 76.4%.
Because the model must follow these extra XML instructions, the macro-average score also falls below Vanilla Harness.
Self-Context therefore depends on strong instruction-following ability.

History management retains the critical history, while graph management organizes what has been explored into a structured graph.
Both contribute to performance on long-horizon agentic tasks.

Figure 4: Counts of context-management operations (left) and working-graph node types (right) of Self-Context with Qwen3.6-27B across three benchmarks.

#### 5.4 Analysis (RQ3)

To address RQ3, we analyze native actions and context-management records with Qwen3.6-27B. Further analysis is given in Appendix C.3.

Self-Context searches more when browsing and uses fewer actions elsewhere, with dominant actions unchanged.
As shown in Figure 3, both Self-Context and Vanilla Harness are dominated by search on BrowseComp-Plus and by execution on Terminal-Bench 2.1.
On QwenClawBench, Read and Write are the main action types for both methods.
On BrowseComp-Plus, Self-Context raises Probe activity by 11.8% and lowers Read activity by 9.6% relative to Vanilla Harness, indicating that the agent searches more broadly and reads more selectively.
On Terminal-Bench 2.1, Execute activity falls by 17.2%.
On QwenClawBench, Read, Write, and Execute activities fall by 15.6%, 17.4%, and 30.4%, respectively.
Mean scores on both benchmarks rise despite these reductions, showing that the agent achieves more with fewer actions.

With Self-Context, the agent prunes and revises its working graph instead of letting it grow.
As illustrated in the left panel of Figure 4, the ratio of remove to add operations is 0.88, which shows that content leaves the graph nearly as fast as it enters.
A further 17.6% are edit operations that correct existing nodes in place rather than appending new ones, suggesting that the agent revises earlier conclusions as new information arrives. Solving a task therefore involves continually pruning and correcting earlier evidence as new findings arrive, not merely accumulating it.

The agent uses the graph to break tasks down and to test hypotheses against evidence.
In the right panel of Figure 4, Goal and Subgoal nodes account for 41.5% of the graph, with a mean of 3.6 Subgoals per Goal, showing that the agent decomposes each goal into smaller steps before acting on it.
Hypothesis and Finding nodes account for 16.1% and 32.6%, respectively, or approximately two Findings per Hypothesis.
This distribution is consistent with hypothesis-driven exploration, in which the agent proposes explanations and then gathers evidence to confirm or reject them.

### 6 Conclusion

We introduced Self-Context, a plug-and-play framework for context self-management that addresses accumulating context noise and irreversible context compaction while retaining native task tools.
Combining an editable working graph with selective history folding lets the model organize findings, revise exploration state, and restore earlier turns when needed.
Experiments on three benchmarks and two backbones show that Self-Context outperforms Vanilla Harness in all domains with fewer turns on code and working tasks, and ablations confirm the role of both components.
Overall, Self-Context offers the research community a promising direction for building long-horizon agents.

### Limitations

Self-Context relies on the task model to select useful findings and follow the context-editing protocol.
The runtime checks operation structure and node references while leaving factual validation to the agent.
Incorrect findings can persist, and premature folding can hide details needed later.
Unfolding can restore folded turns only within the context budget.

Graph serialization, management requests, and repair calls add inference work.
Changes to earlier context can also reduce prefix-cache reuse.
Interaction turns measure environment progress rather than total inference cost.
The capacity safeguard uses previous token usage to estimate request size and can leave an oversized request when fixed content is large.

The evaluation covers two backbones and three agent benchmarks.
Transfer to other model families depends on their instruction-following behavior.
The baseline adapters retain framework-specific budgets and accounting units.
