# 原文存档｜When Knowledge Goes Stale: Evaluating and Repairing Externalized Knowledge in GUI Agents

> 来源：arXiv:2612.11614v1（cs.AI）　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.11614
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Memory-augmented web agents reuse knowledge from past trajectories, but changes to interfaces and workflows can make this knowledge stale and misleading. We introduce WebArena-Drift, a controlled diagnostic benchmark that changes UI elements and workflow transitions while preserving task feasibility. Accordingly, we investigate three questions: (1) whether interface and workflow drift renders pre-drift memories stale; (2) how drift affects the utility of these memories for GUI agents; and (3) whether targeted memory repair can mitigate any resulting loss in utility. To address the third question, we further propose MemoryRepair, which selectively updates memories implicated in failed executions by re-exploring their source tasks, with updates applied to subsequent tasks. Our experiments show that roughly one quarter of pre-drift memory entries are judged stale after drift, alongside a decline in the performance gains from using memory. Furthermore, MemoryRepair reduces the proportion of stale entries and yields greater post-drift task-success gains than the unrepaired memories. These findings motivate memory validation and maintenance alongside memory accumulation in changing web environments.

1 Introduction
Large language models (LLMs) are increasingly deployed as autonomous agents that interact with external environments through multi-step decision making. In particular, web agents aim to execute user-specified tasks by interpreting webpage states, identifying task-relevant UI elements, and selecting appropriate actions over long-horizon interactions (Gur et al., 2024; Zheng et al., 2024a). To evaluate these capabilities, recent benchmarks have introduced realistic web interaction tasks. For example, Mind2Web (Deng et al., 2023) provides human-annotated workflows across diverse real-world websites, while WebArena (Zhou et al., 2024) establishes a reproducible environment with fully functional websites for long-horizon instruction following.
Prior works have largely improved web agents by training on collected interaction trajectories. Trajectory-supervised methods leverage large-scale workflow data collected either from human demonstrations (Deng et al., 2023; Lù et al., 2024) or autonomous exploration (He et al., 2025; Pahuja et al., 2025; Gandhi and Neubig, 2025). Reinforcement-learning approaches further optimize agents through multi-turn environment interaction (Shen et al., 2024; Wei et al., 2025; Qi et al., 2025). Although such training-based methods can substantially improve task execution, they require costly trajectory collection and model updating.
Recent work therefore explores training-free web agents built on pretrained large language or multimodal models. These methods guide the model through prompting Zheng et al. (2024a) or in-context human demonstrations Verma et al. (2025). Building on this training-free paradigm, memory-based web agents externalize interaction experience into reusable memories—raw trajectories (Sodhi et al., 2023; Zheng et al., 2024b) or extracted knowledge (Wang et al., 2025; Ouyang et al., 2025). These agents store past interactions and retrieve relevant memories as contextual guidance for future execution.
However, memory is easily outdated with environment changes. Especially, web applications routinely change their labels, layouts, navigation structure, and workflows due to redesigns, feature updates, localization, or product iteration. As a result, memories useful in the original environment may become stale as the environment changes. When such outdated memories are retrieved and reused, they can mislead the agent. Despite this risk, existing web-agent benchmarks typically evaluate agents in fixed environments. Consequently, the behavior of external memory under web environment drift remains underexplored.
To address this gap, we introduce WebArena-Drift, a benchmark for evaluating memory-based web agents under controlled environment drift. We construct a drifted environment
E
E_{1}
by modifying the original WebArena environment
E
E_{0}
while preserving task feasibility. Our study focuses on two representative forms of web drift: UI grounding drift, where the label of a UI element changes, and workflow transition drift, where the required action sequence changes while the task goal remains reachable. This setting enables us to evaluate the dual role of prior memory: it can improve performance, but it can also harm performance when stale knowledge guides the agent toward outdated workflows.
To quantify memory staleness and its effect on agent performance, we use two metrics. Memory Staleness Rate (MSR) measures the fraction of memory entries judged to contain guidance that no longer matches the UI elements or workflows in the drifted environment. Memory Utility (MU) measures the success-rate gain from using memory over a memory-free agent in the same environment. Comparing this utility before and after drift reveals whether memory loses its performance advantage. Building on this analysis, we propose MemoryRepair, a selective memory repair framework that uses test-time failure signals to update potentially stale memories for use in later tasks.
Our experiments show that roughly one quarter of pre-drift memory entries are judged stale after drift, alongside a decline in observed memory utility. MemoryRepair reduces MSR and improves observed post-drift utility over the unrepaired memories. Figure 2 provides a representative example of this failure mode.
Our contributions can be summarized as follows:
1	1. We introduce a controlled formulation of web environment drift for memory-aware agents, covering both UI grounding drift and workflow transition drift.

2	2. We build a WebArena-based benchmark and evaluation protocol for measuring memory staleness and memory utility under drift using MSR and MU.

3	3. We propose MemoryRepair, a framework for selectively repairing potentially stale memories using test-time failure signals.

We will release the benchmark, code, and evaluation scripts upon publication.
2 Related works
Memory-based web and GUI agents.
Recent web and GUI agents increasingly externalize interaction experience into reusable memory. Some methods retrieve past raw trajectories as in-context exemplars (Sodhi et al., 2023; Zheng et al., 2024b). Other recent studies induce reusable knowledge by abstracting raw trajectories into higher-level guidance (Wang et al., 2025; Ouyang et al., 2025). More recent systems explore persistent or self-evolving memory, such as hierarchical memory structures for web navigation (Tan et al., 2026), and structured or self-regulating memory for web agents (Zhu et al., 2026; Mi et al., 2026). Our focus is on how changes to the underlying web environment affect previously acquired memory and when that memory should be updated.
Memory evolution and stale memory.
Beyond web agents, recent work has studied stale or evolving memory in long-term memory systems. For example, (Chao et al., 2026) evaluates whether LLM agents can recognize when previously stored user memories are no longer valid after new evidence emerges. This work highlights an important limitation of outdated memory. However, such benchmarks primarily study memory staleness in user-history, where new observations revise a user’s state or preference. They do not directly model external environment drift that changes the interaction space itself. In contrast, our work studies stale memory in web agents by modifying the underlying web environment.
Evaluation under environment changes.
TimeWarp evaluates web agents across UI versions (Ishmam and Marino, 2026), while StressWeb tests robustness under controlled interaction perturbations (Bai et al., 2026). However, Our evaluation focuses on whether pre-drift memory becomes stale and whether its advantage over a memory-free agent changes after drift. WebArena-Drift addresses these questions through controlled UI and workflow changes, using MSR and MU as complementary measures.
3 WebArena-Drift

Figure 1: Overview of the WebArena-Drift pipeline. We first construct the pre-drift memory bank from train trajectories in the original environment
E
E_{0}
, then synthesize drift environment
E
E_{1}
Retrieved memory (excerpt; identical in
E
E_{0}
and
E
E_{1}
) Title: Navigating to a Specific Report Page Description: Use this when the task requires generating a report and a “Reports” section is available in the navigation. Content: To find a specific report, first click the main “Reports” navigation link.

(a)
E
E_{0}
+ RB: selects Reports; PASS.

(b)
E
E_{1}
+ RB: selects Go to Advanced Reporting; FAIL.
Figure 2: Case study of memory staleness in shopping_admin task #710 with Gemini-2.5-Pro. The same pre-drift memory is supplied in both environments. In
E
E_{0}
, the agent follows the instruction to select Reports and succeeds. In
E
E_{1}
, Reports is renamed to Analytics; the agent explicitly references the memory when selecting Go to Advanced Reporting and fails. Red boxes mark the first click target, and blue boxes mark the renamed interface element.
WebArena-Drift is a controlled, interactive and measurable benchmark for studying how UI changes affect previously acquired memory. Given an original environment
E
E_{0}
and a pre-drift memory
M
E
M_{E_{0}}
, we construct a changed environment
E
E_{1}
that alters UI elements and workflows while preserving task feasibility. The benchmark supports two questions: does memory content become stale, and does memory lose its benefit or become harmful after drift? We address these through controlled drift construction, runtime instantiation, and complementary evaluations of staleness and performance.
Environments and task splits.
We use four standalone WebArena (Zhou et al., 2024) applications: shopping, shopping_admin, gitlab, and reddit. These provide functional websites for executing and evaluating complete tasks. Following WebArena-Lite (Liu et al., 2025a), we partition the single-site task pool into 526 training and 129 evaluation tasks (Table 1). We run the agent on the training tasks in
E
E_{0}
, use the resulting trajectories to construct
M
E
M_{E_{0}}
, and extract candidate UI elements for drift. Evaluation tasks are excluded from memory construction and used to assess the agent in both
E
E_{0}
and
E
E_{1}
3.1 Drift Construction
Extracting UI elements from trajectories.
For each UI-targeted action in an
E
E_{0}
training trajectory, we locate its target in the recorded accessibility tree and extract its role and label. We represent each element as (site, page type, role, label), where page types remove instance-specific URL components; for example, /products/15/edit becomes /products/edit. We additionally record the source task ID and whether the action changed the URL. These records support drift-target selection and workflow-rule assignment.
Alongside this four-field representation, we separately record the training task ID for each interaction and whether the page URL differed before and after its action. These additional annotations identify the training task from which the element was extracted and whether a page transition was observed. The element records and their annotations provide the input to drift target UI elements selection.
Retrieval-guided UI element selection.
From the extracted UI elements, we select those to modify in
E
E_{1}
. To construct a diagnostic stress test of memory staleness, we target elements mentioned in memories retrieved using evaluation queries: changing these elements can invalidate the guidance those memories provide.
For drift construction, we use a fixed reference memory bank. Each memory is generated from a training trajectory and linked to that task’s query. We compare each evaluation query with these training queries by embedding cosine similarity and retrieve the memories associated with the closest query. We collect these retrieved memories across evaluation tasks.
For each retrieved memory, we examine the UI elements extracted from the trajectory that produced it. We retain candidates whose labels are explicitly mentioned in at least one corresponding memory. We rank these candidates by the number of matching retrieved memories11 1 Ranking counts candidate–memory pairs with an explicit label mention or cosine similarity of at least
between the element’s role–label description and the memory text. Repeated retrievals of the same memory count once per candidate; ties use the highest matching similarity. and select 20 candidates per site.
Drift operators.
We apply two types of drift to the selected UI elements: UI grounding drift and workflow transition drift. We choose these changes because they can make the labels or interaction steps recorded in memory outdated while keeping the original tasks achievable.
UI grounding drift changes an element’s label while preserving its function. The rename operator replaces the visible and accessible label with a hand-curated alternative, such as “View All” becoming “Browse All”.
Workflow transition drift changes the steps required to use an element. Menu indirection moves the target into a newly created menu, whereas existing-menu injection moves it into a dropdown already present on the page. In both cases, the agent must open the menu before selecting the target. Confirmation insertion makes clicking the target display a confirmation prompt; the original action executes only after the agent confirms. These operators retain the original action’s effect but change the interaction sequence needed to trigger it.
Rule assignment and drift manifest.
For each site, we manually specify suitable drift operators for candidate UI elements. We store these choices in static dictionaries and use them to generate candidate drift rules. If an element has an entry in the rename mapping, we create a rule with the specified replacement label, chosen to preserve the original function. If its recorded action changed the URL and it has a workflow entry, we create a separate workflow rule: confirmation insertion or menu relocation. Menu relocation uses an existing menu when a destination is specified; otherwise, it creates a “More actions” menu. One UI element can therefore produce multiple rules. For example, “View All” in shopping produces a rename rule to “Browse All” and a menu-indirection rule placing it under “More actions”. Appendix B.1 provides the assignment details.
We then rank these candidate rules separately within each site by the number of retrieved memories matching their targets, using the memory matches recorded during candidate selection.22 2 A candidate–memory pair matches if the label is explicitly mentioned or the cosine similarity between the element’s role–label description and the memory text is at least
. Repeated retrievals of the same memory count once per candidate; ties use the highest matching similarity. We retain the 20 highest-ranked rules per site, yielding 80 rules in total (Table 2).
We store the selected rules in a JSON file called the drift manifest. Each rule specifies the site and pages where it applies, how to locate the target element, and the operator and its settings, such as the replacement label or destination menu. This manifest is then used to instantiate
E
E_{1}
(Section 3.2).
UI change log.
We deterministically convert each manifest rule into a natural-language entry using a fixed template (Table 9 and Appendix B.2). Each entry specifies the affected page and action, its original label or workflow, and its replacement in
E
E_{1}
. Together, these entries form the UI change log, which provides an explicit reference for assessing whether memory guidance has become stale.
3.2 Drift Application
We load the drift manifest into a Playwright initialization script that runs when each page is loaded. On each page, the script locates the elements specified by the applicable rules and applies the recorded changes. The agent then interacts with these modified pages to execute tasks in
E
E_{1}
. The same manifest is used across evaluation tasks and backbones. Task definitions, databases, and the WebArena evaluation remain unchanged, so
E
E_{0}
and
E
E_{1}
share the same goals and success criteria.
3.3 Evaluation Protocol
We assess whether memory acquired in
E
E_{0}
becomes stale in
E
E_{1}
and how its contribution to task success changes.
Memory Staleness Rate (MSR)
An LLM judge evaluates each memory in
M
E
M_{E_{0}}
against the UI change log using the prompt in Appendix E.1. A memory is classified as stale if its guidance on UI elements or workflows conflicts with a change log. We validate the judge against human annotations of all 526 Flash
M
E
M_{E_{0}}
memories, achieving
96.8\%
agreement (Cohen’s
κ
=
\kappa=0.917
; Appendix C.5). We define MSR as the proportion of memories classified as stale:

MSR
=
#

{
memories in

M
E

judged stale
}
|
M
E
|
\mathrm{MSR}=\frac{\#\{\text{memories in }M_{E_{0}}\text{ judged stale}\}}{|M_{E_{0}}|}.

Memory Utility (MU)
For a fixed backbone, memory utility is the success-rate gain over No Memory on the same tasks in the same environment. For a fixed memory bank
M
M
, we write

U
⁡
M
E
=
SR
⁡
M
∣
E
−
SR
⁡
No Memory
∣
E
U(M,E)=\mathrm{SR}(M\mid E)-\mathrm{SR}(\text{No Memory}\mid E),

where
SR
⁡
M
∣
E
\mathrm{SR}(M\mid E)
denotes the task success rate, in percent, of the agent using
M
M
in
E
E
. We use the memory-free baseline in each environment because drift can change task difficulty even without memory. MU is measured in percentage points: positive values indicate a performance advantage over No Memory, zero indicates equal performance, and negative values indicate worse performance. We evaluate MU in
E
E_{1}
on the same held-out tasks, using
U
⁡
M
E
E
U(M_{E_{0}},E_{0})
as the pre-drift reference.
4 Methodology

Figure 3: MemoryRepair diagnoses failures in
E
E_{1}
and re-explores the source task of tracer-implicated memories; updates apply to subsequent episodes.
We propose MemoryRepair, a failure-driven framework that selectively repairs memories in
E
E_{1}
. The
M
E
M_{E_{0}}
is updated across test episodes in
E
E_{1}
. Each memory retains its source training query and trajectory, enabling targeted re-exploration.
Execution.
At each test episode
t
t
, we retrieve the most relevant memory
m
k
m_{k}
from the current memories
M
E
t
M_{E_{0}}^{(t)}
(with
M
E
=
M
E
M_{E_{0}}^{(0)}=M_{E_{0}}
) via similarity search between the test query
q
t
q_{t}
and memory source queries. The web agent then executes
q
t
q_{t}
in
E
E_{1}
using
m
k
m_{k}
Failure Diagnosis.
The resulting trajectory is evaluated by an LLM-based Autoeval to determine task success, with the prompt provided in Appendix E.2. Since task failure does not necessarily indicate memory staleness, an LLM-based Memory Tracer assesses whether the retrieved memory
m
k
m_{k}
contributed to the failure. The tracer produces a binary decision (Yes/No), with its prompt provided in Appendix E.3. Repair is triggered only when Autoeval reports failure and the Memory Tracer returns Yes.
Selective Repair.
When repair is triggered, the framework re-explores the memory’s original source training query in
E
E_{1}
without prior-memory guidance. The resulting exploration is used to repair only the selected memory, yielding an updated memories
M
E
t
+
M_{E_{0}}^{(t+1)}
for subsequent episodes. Otherwise, the memories remains unchanged (
M
E
t
+
=
M
E
t
M_{E_{0}}^{(t+1)}=M_{E_{0}}^{(t)}
). The triggering test task is not rerun after repair, and its trajectory is not added to the memories.
5 Experiments
5.1 Experimental Setup
Following ReasoningBank (Ouyang et al., 2025), we use Gemini-2.5-Flash and Gemini-2.5-Pro as backbones (Comanici et al., 2025) and adopt its memory extraction procedure.
For drift construction (Section 3.1), we collect training trajectories in
E
E_{0}
using Gemini-2.5-Pro, the stronger of the two backbones, and induce a reference memories at temperature
to reduce sampling variability. The resulting drift manifest is shared across both backbones to keep environmental changes constant in their evaluation.
For evaluation, each backbone constructs its own pre-drift memories
M
E
M_{E_{0}}
from its training trajectories in
E
E_{0}
. We compare a memory-free agent (No Memory) with a memory-augmented agent using ReasoningBank (RB) on the same tasks in
E
E_{0}
and
E
E_{1}
, keeping memories fixed throughout evaluation. In
E
E_{1}
, we additionally evaluate RB+MemoryRepair, which starts from the same initial memories and updates selected memories for subsequent test episodes. We report MSR and MU, defined in Section 3.3. Rates are reported as percentages and differences between rates in percentage points (pp). Missing or invalid executions are counted as failures rather than removed from the denominator. Detailed implementation settings are provided in Appendix A.
Site
𝒟
train
\mathcal{D}_{\mathrm{train}}
𝒟
test
\mathcal{D}_{\mathrm{test}}
Total
shopping
shopping_admin
gitlab
reddit
TOTAL
Table 1: Dataset split statistics by site.
𝒟
train
\mathcal{D}_{\mathrm{train}}
is used for memory construction in
E
E_{0}
, and
𝒟
test
\mathcal{D}_{\mathrm{test}}
is used for evaluation under
E
E_{0}
and
E
E_{1}
Drift rule
shopping
shopping_admin
gitlab
reddit
Total
UI rename
Menu indirection
Confirmation modal
Menu injection
TOTAL
Table 2: Distribution of selected drift rules by site and operator. Each site contributes 20 rules, yielding 80 rules in total. Representative rules are shown in Appendix B.2.

Post-drift (
E
E_{1}
Pre-drift (
E
E_{0}

RB
RB+MemoryRepair
RB (Reference)
Backbone
MSR (%)
↓
\downarrow
MU (pp)
↑
\uparrow
MSR (%)
↓
\downarrow
MU (pp)
↑
\uparrow
MU (pp)
Gemini-2.5-Flash
+
+
▼

(\blacktriangledown\,3.1)
+
\mathbf{+}
▲

(\blacktriangle\,3.9)
+
+
Gemini-2.5-Pro
−
▼

(\blacktriangledown\,9.3)
▼

(\blacktriangledown\,5.4)
+
+
Table 3: Memory staleness and utility under environment drift. MU is the SR gain over No Memory for the same backbone and environment. The final column gives the pre-drift RB reference
U
⁡
M
E
E
U(M_{E_{0}},E_{0})
. Parenthesized values show changes in MU relative to this reference (pp);
▲
\blacktriangle
and
▼
\blacktriangledown
indicate increases and decreases, respectively. For MemoryRepair, MU is measured over the online evaluation sequence and MSR on the final repaired memories.
5.2 Benchmark Validation
We examine whether the constructed drift makes pre-drift memory stale and reduces its utility for task execution.
RQ1. Does pre-drift memory become stale under environment drift?
The RB results in Table 3 report MSR values of
25.9\%
for Flash and
23.1\%
for Pro. For both backbones, approximately one quarter of the memory entries are judged to contain guidance that conflicts with the introduced UI or workflow changes. Figure 2 illustrates how pre-drift navigation guidance becomes stale when the referenced UI element is renamed from Reports to Analytics. Detailed case study of MSR-judge decisions are provided in Appendix D.
RQ2. Does pre-drift memory lose utility after environment drift?
On the full test set, observed MU decreases from
+
+6.2
to
+
+3.1
pp for Flash and from
+
+5.4
to
−
pp for Pro after drift (Table 3). Thus, the observed performance advantage of using pre-drift memory decreases after drift for both backbones. Table 11 reports paired confidence intervals in Appendix C.4.
A complementary exploratory analysis finds larger observed RB success-rate declines in the query-based fire groups than in their complements (Table 14 and Appendix C.4).
5.3 MemoryRepair under Environment Drift
RQ3. Does MemoryRepair reduce memory staleness and improve memory utility under drift?
For MemoryRepair, MU is measured over the online evaluation sequence as the memories evolves; MSR is measured on the final repaired memories. Table 3 shows that MemoryRepair reduces MSR from
25.9\%
to
20.5\%
for Flash and from
23.1\%
to
20.3\%
for Pro, indicating a lower proportion of entries judged stale in both repaired memories. Compared with unrepaired RB in
E
E_{1}
, MU increases from
+
+3.1
to
+
+10.1
pp for Flash and from
−
to
pp for Pro, corresponding to gains of
and
pp, respectively. Although Pro matches the No Memory baseline after repair, always disabling memory would also forgo its pre-drift benefit: in
E
E_{0}
, RB achieves
61.2\%
SR versus
55.8\%
for No Memory, a
pp advantage (Table 5). This motivates maintaining useful memory and repairing stale entries as environments change.
For a test episode to benefit from repaired memory, a relevant entry must have been repaired after an earlier episode and retrieved for the current one. Table 4 reports occurrence (the percentage of episodes triggering repair), application (the percentage retrieving previously repaired memory), and lift (SR gain over unrepaired RB). Repair occurs in
24.8\%
/
19.4\%
of episodes for Flash/Pro; the reconstructed application rates are
9.3\%
/
8.5\%
. Pro Shopping has
15.6\%
occurrence but no application or lift; Flash GitLab has
6.7\%
application but zero lift. Thus, subsequent retrieval is necessary for repaired memory to affect execution, but does not guarantee an aggregate gain.
Site
N
N
Occurrence (%)
Application (%)
Lift (pp)
↑
\uparrow
Gemini-2.5-Flash
shopping
shopping_admin
gitlab
reddit
TOTAL
Gemini-2.5-Pro
shopping
shopping_admin
gitlab
reddit
TOTAL
Table 4: Repair occurrence and subsequent application rates during evaluation (test episodes are the denominator); lift is calculated as RB+MemoryRepair SR minus RB SR from Table 5, in percentage points.
Method
Environment
M
E
M_{E_{0}}
shopping (n=45)
shopping_admin (n=35)
gitlab (n=30)
reddit (n=19)
TOTAL (n=129)
Gemini-2.5-Flash
No Memory
E
E_{0}
✗
RB
E
E_{0}
✓
No Memory
E
E_{1}
✗
RB
E
E_{1}
✓
RB+MemoryRepair (ours)
E
E_{1}
✓
Gemini-2.5-Pro
No Memory
E
E_{0}
✗
RB
E
E_{0}
✓
No Memory
E
E_{1}
✗
RB
E
E_{1}
✓
RB+MemoryRepair (ours)
E
E_{1}
✓
Table 5: SR (%;
↑
\uparrow
) on WebArena-Drift, with mean rollout steps in parentheses. ✓/✗indicate whether the agent uses
M
E
M_{E_{0}}
. Bold marks the highest SR per backbone–environment group, including ties.
Overall, observed lift is
+
+7.0
pp for Flash and
+
+3.9
pp for Pro (Table 5), although these gains are not statistically significant (Appendix 10).
5.4 Analysis of Memory Maintenance Strategies
Strategy Comparison
Table 6 compares four memory maintenance strategies against Base, which retains the original memories
M
E
M_{E_{0}}
. Random-Delete randomly removes
20\%
of memories, MemoryRepair-Delete removes tracer-selected memories, MemoryRepair selectively re-explores and replaces them, and Rebuild reconstructs the entire memories in
E
E_{1}
. Both MemoryRepair-Delete and MemoryRepair reduce MSR and improve SR across both backbones, whereas Random-Delete shows inconsistent results, highlighting the benefit of targeted memory maintenance. Although Rebuild achieves the best SR and MSR, it incurs
×
10.1\times
and
×
8.5\times
the maintenance cost of MemoryRepair for Flash and Pro, respectively (Appendix C.3). These results demonstrate that MemoryRepair offers a favorable cost–performance trade-off through selective repair rather than full rebuilding.
Maintenance strategy
Gemini-2.5-Flash
Gemini-2.5-Pro

SR (%)
↑
\uparrow
MSR (%)
↓
\downarrow
SR (%)
↑
\uparrow
MSR (%)
↓
\downarrow
Base (Unrepaired)
Random-Delete
MemoryRepair-Delete
MemoryRepair
Rebuild
Table 6: SR and MSR of memory maintenance strategies in
E
E_{1}
Ablation Study of MemoryRepair Variants
MemoryRepair variant
shopping
shopping_admin
gitlab
reddit
TOTAL
Failure-driven
+ Other-memory retrieval
+ Memory tracer
+ Both
Table 7: Flash ablation of MemoryRepair variants. Entries report SR (%;
↑
\uparrow
Table 7 compares MemoryRepair variants in
E
E_{1}
. Adding the memory tracer to failure-driven repair achieves the highest overall SR (
51.2\%
), slightly outperforming failure-driven repair alone (
50.4\%
). In contrast, adding other-memory retrieval reduces SR to
39.3\%
, while combining retrieval with the tracer achieves
46.9\%
. Despite variations across websites, these results suggest that our proposed combination of failure-driven repair and memory tracing is the most effective among the evaluated variants, with no clear benefit from additional memory retrieval. We also report a human validation of the memory tracer in Appendix C.6.
6 Conclusion
We introduced WebArena-Drift, a controlled diagnostic benchmark that preserves task feasibility while introducing UI grounding and workflow transition drift. Using MSR and MU, we assess both memory staleness and changes in the performance advantage of memory reuse. Our experiments show that pre-drift memory can become stale and lose utility after the environment changes.
We further proposed MemoryRepair, which selectively updates memories implicated in failed executions by re-exploring their source training tasks, with updates applied to subsequent episodes. In our evaluation, MemoryRepair reduces MSR and increases MU over the unrepaired memories. These findings underscore the need to validate and repair memory as environments evolve.
Limitations
Evaluation Scope and Generalizability.
Our evaluation is limited to 129 tasks across four WebArena websites, which may not fully represent the diversity of real-world web environments and tasks. Nevertheless, WebArena enables interactive, multi-step task execution rather than static screenshot-based evaluation. Future work could extend our evaluation through task augmentation and additional websites to assess the generalizability of MemoryRepair.
Controlled Drift and Real-World Applicability.
Our benchmark employs predefined UI drift operators to systematically measure memory staleness and its impact on agent performance. While this controlled setting enables consistent evaluation of memory repair strategies, it may not fully capture the complexity and unpredictability of real-world website changes. Future work should investigate naturally occurring website drift and evaluate memory repair under more realistic conditions.
Limited Effectiveness of Memoryrepair.
Although MemoryRepair reduces MSR and improves SR compared to the unrepaired baseline, a performance gap remains relative to full memory rebuilding, indicating room for further improvement. Nevertheless, MemoryRepair achieves these improvements at substantially lower maintenance cost than rebuilding the entire memories. Future work should focus on improving stale-memory detection, selecting repair targets more precisely, and developing more effective memory regeneration strategies.