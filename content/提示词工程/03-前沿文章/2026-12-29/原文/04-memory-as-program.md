# 原文存档｜Memory as Program: Should Agents Run Their Experience Instead of Rereading It?

> 来源：arXiv 2612.38570（CFAR, IAIC, A*STAR, Singapore / National University of Singapore）　｜　日期：2026-12-23　｜　作者：Tianyi Tang, Yuyang Li, Jie-Jing Shao, Haiyan Yin
> 原文链接：https://arxiv.org/abs/2612.38570
> 说明：本文件为 arXiv LaTeXML HTML 清洗（正文、图注、表格文字与公式均保留，截止到参考文献之前，不含参考文献列表；图注以引用块保留，公式转为 LaTeX，表格转为 Markdown 表格文字），供与中文译文对照。

---

## Memory as Program: Should Agents Run Their Experience Instead of Rereading It?

###### Abstract

Memory allows LLM agents to carry experience from past interactions into new situations, where earlier successes and failures can inform their decisions. Yet many systems supply retrieved memories as context, leaving their influence on action selection to the model’s interpretation. Memory used this way remains advisory, suggesting what to do without explicitly determining action admissibility or candidate values. We introduce Memory as Program (MemAP), a framework that expresses an agent’s control policy through executable programs configured by accumulated experience. MemAP exposes memory traces through a programmable symbolic interface, allowing executable programs to compare their decision contexts and use the associated feedback. During execution, these programs retrieve transferable experience, compute return-grounded action values, and enforce admissibility constraints, using novelty to guide exploration when return support is insufficient. Interaction feedback updates MemAP’s program state, revising where stored experience applies and how it influences subsequent decisions while leaving program definitions fixed. On WebArena, MemAP achieves $61.9\%$ success with GPT-4o, outperforming the evaluated memory-based baselines in overall success, and reaches $68.7\%$ with GPT-5. Ablations also show that executing the same experience outperforms contextual reuse and that program-state adaptation further improves success. MemAP also better preserves transferable-precedent retrieval as memory grows, achieving twice A-MEM’s Hit@5 at the largest tested scale, and reuses fixed source-site memory on held-out real-world websites with higher success and shorter successful trajectories than A-MEM. Code is available athttps://github.com/MemoryAsProgram/MemAP-code.

|  |
|---|

## 1Introduction

Large language model (LLM) agents use memory to carry experience across long interaction horizons and draw on it in subsequent decisions. Existing systems organize this experience into consolidated facts(Chhikara et al., 2025), hierarchical working memory(Hu et al., 2025), distilled reasoning patterns(Ouyang et al., 2026), or reusable workflows(Wang et al., 2025b). Although these systems differ in what they retain, experience typically reaches action selection through a similar interface: it is placed in context for the LLM to interpret. These advances enrich what an agent remembers, while the effect of that memory on its next action remains implicit in the model’s interpretation.Memory used this way remains context rather than control: it can inform a decision, but does not itself specify which actions are admissible or how competing candidates should be valued.

Memory used as context leaves the model to determine how past experience should guide the current decision. Updating memory in response to feedback changes what the model reads, but does not itself specify how its next decision should change. Retrieval-based memory systems support such updates by revising what is stored and recalled(Chhikara et al., 2025;Ouyang et al., 2026;Xu et al., 2025). A complementary line of work gives experience a reusable procedural form through executable tools and skills(Wang et al., 2024;Wang et al., 2025a;Zheng et al., 2025;Shao et al., 2026), with verification and failure attribution supporting their refinement(Li et al., 2026;Xiang et al., 2026). Our focus is not simply whether experience can be executed, but how accumulated experience parameterizes the decision rule. A memory program determines where stored evidence applies and uses its feedback to compute action admissibility and value. Its state can be revised as evidence accumulates, changing how previously stored experience contributes to subsequent choices. This makes the use of memory itself programmable, extending adaptation from the content of experience to its role in control.

> 图注：Figure 1:MemAP provides a programmable interface between memory and policy.(a) Traditional memory is reread as context. (b) MemAP compiles experience into programsthat compute action values with gates and evolve with feedback. Compared with A-MEM, MemAP (c) maintains more precise retrieval as memory grows and (d) repeats fewer failed actions while improving success.

We take this view further by treating accumulated experience as state that parameterizes a decision program. A programmable symbolic interface would expose memory traces as structured records of contexts, actions, and feedback. These records, transfer relations, and operating parameters would form the persistent program state. Given the current task and agent state, functions over this state could determine which experience applies and compute action admissibility and value. Memory would thereby parameterize the decision rule, with its contribution traceable to the supporting records and operations. Revising this state from interaction feedback would allow its decision effects to evolve without changing the function definitions. Realizing this view requires an agent to construct and update the program state from its own experience. This raises the question:

How can an agent turn memory into
an evolving program
whose execution directly shapes the decision rule through admissibility constraints and action values?
We address this gap with Memory as Program (MemAP)(Fig.1b), which turns accumulated experience into executable programs that directly shape the agent’s decision rule. MemAP lifts textual interaction traces into a programmable symbolic interface for retrieving applicable records and computing their contributions to action selection. Unlike a skill library, where a skill applies as a whole when its preconditions match the current state, MemAP keeps every step as a record and uses these records to filter and score each candidate action. It parameterizes explicit action-value functions with retrieved returns and structural transferability, while admissibility checks exclude actions marked inadmissible in the same symbolic context. These computations connect memory retrieval with policy control: the policy exploits highest-valued admissible action when return support is sufficient and otherwise favors actions less covered by prior experience. The constraints and scores remain traceable to supporting records and operations, making memory’s influence on each decision explicit. These operations draw on symbolic planning and experience-based decision making; the contribution lies not in any single step but in formulating retrieval, filtering, scoring, and exploration as one executable procedure, built from the agent’s own trajectories with no domain model and no training.

As experience accumulates, MemAP updates its program state from interaction feedback, revising memory records, transfer relations, and retrieval and reuse thresholds. These updates change more than the available evidence: they can alter where an existing record applies, how its return contributes to action values, and when that support warrants reuse. MemAP thus adapts the decision role of accumulated experiencethrough changes to program state, while the executable function definitions remain fixed. Because each exclusion is tied to the record that caused it, an incorrect record can be traced and revised: reflection corrects $89.5\%$ of deliberately corrupted admissibility labels within three rounds (AppendixA.10). The evolution ablation supports the benefit of these updates over executing the program without further state adaptation. These results support four contributions:

❶ We introduce Memory as Program, a decision-making framework whose executable functions determine action admissibility and value from accumulated experience.

❷ MemAP couples structural retrieval with action valuation: transferability determines which records are retrieved and how their returns contribute to action values, while admissibility constraints and novelty guide selection and exploration.

❸ MemAP learns how experience is used, updating records, transfer relations, and decision thresholds from interaction feedback to revise where experience applies and when it warrants reuse, with executable function definitions held fixed.

❹ Experiments show improved task success on WebArena(Table1). MemAP also outperforms A-MEM and NesyProAct on held-out real-world websites, with higher success and fewer steps among successful trajectories (Table2). As memory grows, MemAP better preserves transferable-precedent retrieval, achieving twice A-MEM’s Hit@5 at the largest tested memory size (Fig.1c). Executing constraints and action values as programs adds $28.8$ pp over applying the same structured information in context (AppendixA.9), and MemAP uses the fewest tokens per solved task among the compared methods (AppendixA.6).

## 2Related Work

Agents for Long-Horizon Tasks.Long-horizon tasks require agents to continually adapt decisions over extended interactions as observations and outcomes accumulate. Existing systems address these challenges through different organizations of the decision loop. Single-agent approaches interleave reasoning and action(Yao et al., 2023;Yang et al., 2025), while planner–executor architectures decompose tasks into subgoals and ground them in primitive actions(Zhang et al., 2025b;Erdogan et al., 2025). Outcome-driven training further improves action policies through environmental feedback(Qi et al., 2025). Beyond planning and coordination, structured verification makes execution more inspectable. SkillTracer represents skills as attributed plan graphs to localize failures and support targeted refinement(Li et al., 2026), while NesyProAct checks symbolic predicates against the current state before committing actions(Xiang et al., 2026). Together, these approaches improve how agents organize, execute, and correct extended courses of action. MemAP complements these efforts by studying how experience accumulated across interactions can persistently influence subsequent decisions, providing executable support for action evaluation, admissibility, and exploration.

Memory for LLM Agents.Agent memory preserves experience for reuse across decisions and tasks. Existing approaches organize it as external stores(Chhikara et al., 2025), hierarchical working memory(Hu et al., 2025), procedural guidance(Fang et al., 2026), or distilled reasoning patterns(Ouyang et al., 2026;Liu et al., 2025). Skill-based approaches further compile trajectories into reusable workflows and executable routines(Wang et al., 2025b;Wang et al., 2025a;Zheng et al., 2025). Structured memory captures relationships among experiences: A-MEM maintains interconnected memory notes(Xu et al., 2025), while G-Memory organizes insights, queries, and interaction trajectories through hierarchical graphs(Zhang et al., 2025a). Beyond updating stored content, MemEvolve adapts the memory architecture itself by evolving programmatic implementations of encoding, storage, retrieval, and management(Zhang et al., 2026a). These studies advance the representation, retrieval, reuse, and evolution of agent experience. MemAP focuses on the executable interface between stored experience and decision making. It constructs programs from parsed memory representations, using structural queries, evidence-based scoring, and constraint checking to govern action selection. Execution feedback subsequently updates the experience and revises how it is applied in later tasks.

Symbolic Planning and Experience-Based Decision Making.Each operation on MemAP’s path from memory to action has precedents outside agent memory. Classical planners apply an action only when its symbolic preconditions hold in the current state(Fikes & Nilsson, 1971), and shielding blocks actions that violate a specification before they are executed(Alshiekh et al., 2018). Case-based reasoning retrieves past cases by their similarity to the current problem and reuses their solutions(Aamodt & Plaza, 1994), episodic control values actions by the returns recorded for similar past states(Blundell et al., 2016), and count-based exploration directs the agent towards rarely tried actions(Bellemare et al., 2016). MemAP does not claim any of these operations individually. It composes them into an executable procedure, retrieve, filter, score, and explore, that turns an LLM agent’s experience from text to be reread into programs. The symbols, admissibility labels, and transfer relations these programs operate on are induced from the agent’s own trajectories rather than specified in a domain model, and the returns are kept as explicit records rather than in a trained value function; all are revised as experience accumulates, without training (§3.4).

## 3Methodology

We consider an agent that completes a natural-language query $q$ through sequential interaction with an environment using a base policy $\pi_{\theta}$ . At step $t$ , the agent forms a state $s_{t}$ from its interaction history, executes an action $a_{t}$ , and stores the resulting interaction, including its return $r_{t}$ , in a memory bank $\mathcal{M}_{t}$ . MemAP defines how transferable experience re-enters decisions by exposing it through a programmable symbolic interface rather than rereading it as context. Figure2presents an overview of MemAP, from accumulated experience to program-induced policy and program evolution.

> 图注：Figure 2:MemAP turns accumulated experience into an executable decision rule.(1) Compose:records become typed structures and transfer relations.(2) Execute:retrieval, constraint, and value programs filter and score actions; novelty guides selection when evidence is insufficient.(3) Evolve:interaction feedback updates memory and program state.

### 3.1Memory as Program: From Experience to Decision Rules

We introduce MemAP to make accumulated experience explicit in action selection. Given decision context $x_{t}$ extracted from $s_{t}$ and $q$ , MemAP maps evidence to a memory-parameterized decision rule through executable functions. We formalize this decision-time interface as*Memory as Program*.

Definition 3.1 Memory as Program
Given accumulated memory
ℳ
t
\mathcal{M}_{t}
, a memory program is a family of executable functions
ℱ
Φ
t
\mathcal{F}_{\Phi_{t}}
configured by an agent-maintained program state
Φ
t
\Phi_{t}
that governs how
ℳ
t
\mathcal{M}_{t}
is queried and applied. For a base policy
π
θ
\pi_{\theta}
and decision context
x
t
x_{t}
, program execution is defined by
Φ
t
⟼
ℱ
Φ
t
⏟
program state configures executable function family
⟹
ℱ
Φ
t
:
(
x
t
,
π
θ
)
⟼
π
θ
,
Φ
t
(
⋅
∣
x
t
)
⏟
program execution induces the decision rule
.
\underbrace{\Phi_{t}\longmapsto\mathcal{F}_{\Phi_{t}}}_{\text{program state configures executable function family}}\qquad\Longrightarrow\qquad\underbrace{\mathcal{F}_{\Phi_{t}}:(x_{t},\pi_{\theta})\longmapsto\pi_{\theta,\Phi_{t}}(\cdot\mid x_{t})}_{\text{program execution induces the decision rule}}.
(1)
Accumulated experience enters action selection through these executable functions, each with a defined effect on the decision rule. As experience accumulates, execution feedback updates
Φ
t
\Phi_{t}
, so that the functions applied in subsequent decisions are instantiated from the updated state.
Here,$m$ denotes a memory record and $u(m)$ its symbolic representation in the programmable interface. In context-based systems, retrieved records enter the policy as context, so their effect on action selection depends on in-context interpretation. MemAP instead executes $\mathcal{F}_{\Phi_{t}}$ over $u(m)$ , retrieving structurally transferable records, applying associated constraints to determine admissibility, and using interaction returns to parameterize action values. Because these functions share an interface and their outputs remain linked to the records from which they are computed, memory-induced control is explicit, composable, and auditable. As evidence accumulates, interaction feedback updates $\Phi_{t}$ to revise evidence transfer, return-grounded valuation, and active constraints. Memory therefore enters the policy as executable decision logic that is revised through interaction.

### 3.2Programmable Memory Interface

We construct a programmable memory interface that maps accumulated interaction traces into structured objects that executable functions can query and compare. At step $t$ , the memory bank contains $N_{t}$ records,$\mathcal{M}_{t}=\{m_{i}=\langle s_{i},q_{i},a_{i},r_{i},\ell_{i}\rangle\}_{i=1}^{N_{t}}$ . Each record associates a decision context $(s_{i},q_{i})$ and executed action $a_{i}$ with its feedback return $r_{i}$ and a feedback-derived admissibility label $\ell_{i}\in\{0,1\}$ . Each record thus preserves both the conditions under which experience may transfer and the feedback that governs its decision-time effect.

#### Programmable representation.

The parser $u$ maps a decision context $(s_{i},q_{i})$ to a typed relational representation in $\mathcal{U}$ . For a memory record $m_{i}$ , we write $u(m_{i})\equiv u(s_{i},q_{i})$ , where $(s_{i},q_{i})$ is its stored context; the same parser applies to the current context $x_{t}$ . Each representation contains entities and relations annotated with types and predicates:

|  | u ⁡ ( m ) = ⟨ { ( e i , ζ i e , p i ) } i = 1 N m , { ( e i , e j , ζ i ​ j r , p i ​ j ) } ( i , j ) ⟩ , u(m)=\Big\langle\{(e_{i},\zeta_{i}^{e},p_{i})\}_{i=1}^{N_{m}},\;\{(e_{i},e_{j},\zeta_{ij}^{r},p_{ij})\}_{(i,j)}\Big\rangle, |  | (2) |
|---|---|---|---|

where $e_{i}$ identifies an entity,$\zeta_{i}^{e}$ and $\zeta_{ij}^{r}$ are entity and relation types from the shared vocabulary $\mathcal{Z}$ , and $p_{i},p_{ij}\subseteq\mathcal{P}$ are sets of predicate annotations. The feedback-derived return $r_{i}$ and admissibility label $\ell_{i}$ remain attributes of $m_{i}$ , separate from its parsed representation. Matching symbolic contexts scope the applicability of admissibility checks.

MemAP maintains a transferability graph $\mathsf{G}$ , expressed at the query interface over parsed contexts:

|  | 𝖦 = ( 𝒱 , ℰ ) , 𝒱 ⊆ 𝒰 , ℰ : 𝒱 × 𝒱 → [ 0 , 1 ] . \mathsf{G}=(\mathcal{V},\mathcal{E}),\qquad\mathcal{V}\subseteq\mathcal{U},\qquad\mathcal{E}:\mathcal{V}\times\mathcal{V}\rightarrow[0,1]. |  | (3) |
|---|---|---|---|

Here $\mathcal{V}$ contains parsed contexts; unseen contexts are added before their first query, with fixed initial weights assigned to new connections.$\mathcal{E}$ assigns directed transferability weights revised through interaction feedback. Specifically,$\mathcal{E}(u(m_{j}),u(m_{i}))$ measures transferability from $m_{j}$ to $m_{i}$ based on their symbolic structure, giving $\sigma_{\mathsf{G}}(m_{i},m_{j})=\mathcal{E}(u(m_{j}),u(m_{i}))$ . These scores govern retrieval and weight stored returns in action evaluation. Together with the retrieval and exploitation thresholds,$\mathcal{M}_{t}$ and $\mathsf{G}$ form the program state $\Phi_{t}$ that configures the executable functions $\mathcal{F}_{\Phi_{t}}$ . Here $t$ indexes decision steps, while $k$ indexes trajectory-level updates in the evolution formulation.

### 3.3Program Execution and Memory-Induced Control

MemAP bridges stored experience and action selection by composing retrieval, constraint, value, and novelty functions into an executable decision rule. For the current decision, we define the context as $x\triangleq(s,q)$ , where $s$ is the current state and $q$ is the task query. For each stored experience $m_{j}=\langle s_{j},q_{j},a_{j},r_{j},\ell_{j}\rangle$ , its corresponding decision context is $x_{j}\triangleq(s_{j},q_{j})$ .

Retrieval program.The retrieval program $\mathcal{F}_{R}$ identifies past experiences transferable to the current decision. Given the current context $x$ and memory bank $\mathcal{M}_{t}$ , it evaluates each record’s transferability and returns the retrieved memory set $\mathcal{M}^{*}(x)=\mathcal{F}_{R}(x,\mathcal{M}_{t})$ :

|  | ℱ R ​ ( x , ℳ t ) = { m j ∈ ℳ t \| σ G ​ ( x , m j ) ≥ τ sim } . \mathcal{F}_{R}(x,\mathcal{M}_{t})=\left\{m_{j}\in\mathcal{M}_{t}\;\middle\|\;\sigma_{G}(x,m_{j})\geq\tau_{\mathrm{sim}}\right\}. |  | (4) |
|---|---|---|---|---|---|

Here $\tau_{\mathrm{sim}}$ is the minimum transferability score required for a record to enter $\mathcal{M}^{*}(x)$ . The selected records provide the evidence used by the subsequent value programs to evaluate candidate actions.

Constraint program.The constraint program $\mathcal{F}_{C}$ filters candidate actions proposed by the base policy $\pi_{\theta}$ , excluding actions marked inadmissible under an identical symbolic context. It takes the memory bank $\mathcal{M}_{t}$ , current context $x$ , and a candidate action $a_{i}$ as input and returns a binary admissibility indicator. We sample $k$ candidate actions $a_{i}\sim\pi_{\theta}(\cdot\mid x)$ to form $\mathcal{A}_{k}=\{a_{i}\}_{i=1}^{k}$ , and retain the admissible candidates:

|  | ℱ C ​ ( ℳ t , x , a i ) = ∏ m j ∈ ℳ t , a i u ⁡ ( x j ) = u ⁡ ( x ) ℓ j , 𝒜 C ​ ( ℳ t , x ) = { a i ∈ 𝒜 k \| ℱ C ​ ( ℳ t , x , a i ) = 1 } , \mathcal{F}_{C}(\mathcal{M}_{t},x,a_{i})=\prod_{\begin{subarray}{c}m_{j}\in\mathcal{M}_{t,a_{i}}\\ u(x_{j})=u(x)\end{subarray}}\ell_{j},\qquad\mathcal{A}_{C}(\mathcal{M}_{t},x)=\left\{a_{i}\in\mathcal{A}_{k}\;\middle\|\;\mathcal{F}_{C}(\mathcal{M}_{t},x,a_{i})=1\right\}, |  | (5) |
|---|---|---|---|---|---|

where $\mathcal{M}_{t,a_{i}}=\{m_{j}\in\mathcal{M}_{t}\mid a_{j}=a_{i}\}$ contains the records associated with action $a_{i}$ , with each admissibility label scoped to the symbolic context $u(x_{j})$ in which it was obtained. The product therefore applies only labels whose symbolic scope matches the current context $u(x)$ . The output $\mathcal{F}_{C}(\mathcal{M}_{t},x,a_{i})$ is $0$ if any matching record marks the action inadmissible and $1$ otherwise. The empty product is defined as $1$ , so candidates without matching memories are not excluded. The resulting set $\mathcal{A}_{C}(\mathcal{M}_{t},x)\subseteq\mathcal{A}_{k}$ contains the admissible candidates. If $\mathcal{A}_{C}$ is empty, MemAP requests fresh proposals and reapplies the gate. Once a nonempty admissible set is obtained, the control policy below determines whether to exploit or explore.

Value programs.The value program $\mathcal{F}_{V}$ measures return support for exploitation, whereas the novelty program $\mathcal{F}_{N}$ measures the absence of transferable support for exploration. Both take the current context $x$ , candidate action $a_{i}$ , and retrieved memory set $\mathcal{M}^{*}(x)$ as input, and return the scalar value and novelty scores:

|  | ℱ V ( x , a i , ℳ ∗ ) = 1 \| ℳ a i ∗ \| ∑ m j ∈ ℳ a i ∗ σ G ( x , m j ) r j , ℱ N ( x , a i , ℳ ∗ ) = − 1 \| ℳ a i ∗ \| ∑ m j ∈ ℳ a i ∗ σ G ( x , m j ) . \mathcal{F}_{V}(x,a_{i},\mathcal{M}^{*})\!=\!\frac{1}{\|\mathcal{M}^{*}_{a_{i}}\|}\sum_{m_{j}\in\mathcal{M}^{*}_{a_{i}}}\sigma_{G}(x,m_{j})\,r_{j},\quad\mathcal{F}_{N}(x,a_{i},\mathcal{M}^{*})\!=\!-\frac{1}{\|\mathcal{M}^{*}_{a_{i}}\|}\sum_{m_{j}\in\mathcal{M}^{*}_{a_{i}}}\sigma_{G}(x,m_{j}). |  |
|---|---|---|---|---|---|---|---|---|---|---|

Here $\mathcal{M}^{*}=\mathcal{M}^{*}(x)$ , and $\mathcal{M}^{*}_{a_{i}}=\{m_{j}\in\mathcal{M}^{*}\mid a_{j}=a_{i}\}$ contains the retrieved memories associated with action $a_{i}$ . The value score $\mathcal{F}_{V}$ averages the similarity-weighted interaction returns, while the novelty score is the negative mean transferability of the available precedents. By convention, both scores are zero when $\mathcal{M}^{*}_{a_{i}}=\varnothing$ , leaving an uncovered action unsupported for exploitation but available to novelty-guided exploration.

Control policy.The policy selects among admissible candidates using value and novelty scores:

|  | a ∗ = { arg ​ max a i ∈ 𝒜 C ​ ( ℳ t , x ) ⁡ ℱ V ​ ( x , a i , ℳ ∗ ​ ( x ) ) , max a i ∈ 𝒜 C ​ ( ℳ t , x ) ⁡ ℱ V ​ ( x , a i , ℳ ∗ ​ ( x ) ) ≥ τ R (exploitation) , arg ​ max a i ∈ 𝒜 C ​ ( ℳ t , x ) ⁡ ℱ N ​ ( x , a i , ℳ ∗ ​ ( x ) ) , otherwise (exploration) . a^{*}=\begin{cases}\displaystyle\operatorname*{arg\,max}_{a_{i}\in\mathcal{A}_{C}(\mathcal{M}_{t},x)}\mathcal{F}_{V}\!\left(x,a_{i},\mathcal{M}^{*}(x)\right),&\displaystyle\max_{a_{i}\in\mathcal{A}_{C}(\mathcal{M}_{t},x)}\mathcal{F}_{V}\!\left(x,a_{i},\mathcal{M}^{*}(x)\right)\geq\tau_{R}\quad\text{(exploitation)},\\[8.0pt] \displaystyle\operatorname*{arg\,max}_{a_{i}\in\mathcal{A}_{C}(\mathcal{M}_{t},x)}\mathcal{F}_{N}\!\left(x,a_{i},\mathcal{M}^{*}(x)\right),&\qquad\qquad\text{otherwise}\quad\text{(exploration)}.\end{cases} |  |
|---|---|---|

$\tau_{R}>0$ is the minimum return support for exploitation. MemAP selects the admissible action with highest return $\mathcal{F}_{V}$ when the threshold is met; otherwise, it selects the one with highest novelty $\mathcal{F}_{N}$ .

### 3.4Program Evolution from Interaction Feedback

With the evaluation rules in §3.3fixed, MemAP adapts its program state at update round $k$ :

|  | Φ k ≜ ( ℳ k , 𝖦 k , τ sim , k , τ R , k ) . \Phi_{k}\triangleq(\mathcal{M}_{k},\mathsf{G}_{k},\tau_{\mathrm{sim},k},\tau_{R,k}). |  | (6) |
|---|---|---|---|

After each trajectory, the reflection agent updates this state using the interaction trace, retrieved memories, and execution feedback:

|  | Φ k + 1 = Reflect LLM ⁡ ( Φ k , { ( x t , ℳ k ∗ ​ ( x t ) , a t ) } t = 1 T , R ) . \Phi_{k+1}=\operatorname{Reflect}_{\mathrm{LLM}}\!\left(\Phi_{k},\,\bigl\{(x_{t},\mathcal{M}^{*}_{k}(x_{t}),a_{t})\bigr\}_{t=1}^{T},\,R\right). |  | (7) |
|---|---|---|---|

Here $k$ indexes trajectory-level update rounds,$T$ is the number of decision steps, and $R$ contains observed action outcomes and the task-level result. Using this feedback together with recorded observations and tool responses, the reflection agent assigns or revises record-level returns $r_{i}$ and admissibility labels $\ell_{i}$ . These are agent-assigned assessments, with admissibility evaluated within the corresponding symbolic context using local execution evidence.

During execution, query-time registration expands the graph as $\mathcal{V}_{k+1}=\mathcal{V}_{k}\cup\{u(x_{t})\}_{t=1}^{T}$ . After the trajectory, reflection writes or revises memory records and updates the weights of existing graph connections. Reflection also adjusts $\tau_{\mathrm{sim},k}$ and $\tau_{R,k}$ , which govern retrieval eligibility and the value support required for exploitation, respectively. The next trajectory runs under $\Phi_{k+1}$ , while the executable function definitions remain unchanged. At the end of a task, reflection receives the candidates rejected by $\mathcal{F}_{C}$ together with the records that rejected them, and revises a record when it conflicts with the stored observations. A constraint thus binds at each decision yet remains defeasible (AppendixA.10).

## 4Experiments

### 4.1Experimental Setup

Benchmark and Evaluation.We assess the efficacy of MemAP on WebArena(Zhou et al., 2024), a high-fidelity benchmark comprising 812 complex tasks that simulate real-world web interactions. These tasks span five core domains: Shopping, Admin, Reddit, GitLab, and Map, and diverse cross-domain challenges. For our WebArena evaluations, task success is determined strictly by the standard WebArena evaluator, which is widely adopted in prior work such as ASI(Wang et al., 2025a), to ensure a fair comparison. The harness checks the environment’s final state (e.g., database records, URL parameters, and DOM elements) to provide a binary success signal. We retain the same evaluator configuration across methods evaluated in our experiments.

Backbone LM and Agent Architecture.We evaluate MemAP with two backbone LLMs: GPT-4o(OpenAI et al., 2024)for standard comparative analysis and GPT-5(OpenAI, 2025)to evaluate performance under advanced reasoning scales. We utilize the default action set $\mathcal{A}_{p}$ from WebArena as the foundation for our agentic control, as detailed in AppendixC, and adopt a ReAct-style(Yao et al., 2023)reasoning–acting interface without additional task-specific engineering. For cross-page memory matching, action targets are compared using symbolic descriptors comprising their accessible names and local structural context. Numeric element IDs serve as page-local execution handles and are not part of these memory-matching descriptors.

Baselines.We benchmark MemAP against three paradigms: (i)Single-Agent Systems: the ReAct baseline from(Zhou et al., 2024), Branch-and-Browse(He et al., 2026), Plan-MCTS(Zhang et al., 2026b), AgentOccam(Yang et al., 2025), WebOperator(Dihan et al., 2025), and WebNavigator(Zhang et al., 2026c); (ii)Multi-Agent Systems(WebPilot(Zhang et al., 2025b)and WALT(Prabhu et al., 2026)); and (iii)Memory-Augmented Agents, spanning the three forms memory takes in current agents: trajectory-level memory (AWM(Wang et al., 2025b), CER(Liu et al., 2025), A-MEM(Xu et al., 2025)), skill-based memory, where successful trajectories are compiled into reusable sub-routines (SkillWeaver(Zheng et al., 2025), ASI(Wang et al., 2025a)), and neuro-symbolic memory, where experience is stored as predicates checked against the current state (NesyProAct(Xiang et al., 2026)). This last category is the one MemAP belongs to, so it carries the comparison that isolates our contribution: what differs is not whether experience is symbolized, but whether the resulting structures execute as admissibility and value signals at decision time. We compare MemAP with baselines using the same backbone, GPT-4o or GPT-5, to limit differences attributable to model capacity. We evaluate A-MEM and ASI under GPT-4o; the GPT-4o AWM results are reported byWang et al. (2025a). WebDART and CER report only four and five domains, respectively, so their averages do not cover the full task split.

> Table 1:Performance comparison on WebArena.Under the same GPT-4o backbone, memory-based closest baselines (A-MEM, AWM, CER, ASI, SkillWeaver) reach 27.7% – 36.7%, while the two that operate on the candidate set reach 58.2% and 61.9%. MemAP gains most where experience must carry across pages, Admin by 11.7pp and Cross-site by 10.4pp over NesyProAct, where each step can be verified locally. With GPT-4o it also exceeds the GPT-5 multi-agent system WALT.†Evaluated under our GPT-4o evaluation configuration; all other baseline results are taken from the cited work under their original evaluation settings.

| Methods | LLM Backbone | Domain | Avg. |
|---|---|---|---|---|---|---|---|---|
| Shopping | Admin | Reddit | GitLab | Map | Cross |
| Single-Agent Systems |
| ReAct baseline ( Zhou et al., 2024 ) | GPT-4o | 13.9 | 10.4 | 6.6 | 15.0 | 15.6 | 8.3 | 12.3 |
| Tree Search ( Koh et al., 2025 ) | GPT-4o | 27.8 | 16.5 | 11.3 | 13.9 | 26.6 | 16.7 | 19.2 |
| Branch-and-Browse ( He et al., 2026 ) | GPT-4o | 34.6 | 26.4 | 50.9 | 36.7 | 46.8 | 18.8 | 35.8 |
| API-Based Agent ( Song et al., 2025 ) | GPT-4o | 25.7 | 41.2 | 51.9 | 44.4 | 45.9 | 16.7 | 38.9 |
| Plan-MCTS ( Zhang et al., 2026b ) | GPT-4o | 43.6 | 40.5 | 54.1 | 33.7 | 24.6 | – | 39.2 |
| AgentOccam ( Yang et al., 2025 ) | GPT-4o | 33.7 | 46.7 | 60.4 | 44.4 | 40.4 | 25.0 | 42.9 |
| WebDART ( Yang et al., 2026 ) | GPT-4o | 36.0 | 41.2 | 67.9 | 47.2 | – | – | 48.1 |
| WebOperator ( Dihan et al., 2025 ) | GPT-4o | 49.2 | 55.0 | 76.4 | 52.8 | 55.2 | 31.3 | 54.6 |
| WebNavigator ( Zhang et al., 2026c ) | GPT-4o | 44.4 | 48.6 | 73.6 | 42.2 | 51.4 | 50.0 | 49.9 |
| Multi-Agent Systems |
| WebPilot ( Zhang et al., 2025b ) | GPT-4o | 36.9 | 24.7 | 65.1 | 39.4 | 33.9 | – | 37.2 |
| WALT ( Prabhu et al., 2026 ) | GPT-5 | 41.2 | 56.2 | 48.5 | 57.0 | 58.7 | 20.8 | 50.1 |
| Memory-Augmented Agents |
| A-MEM † ( Xu et al., 2025 ) | GPT-4o | 36.9 | 19.8 | 15.1 | 22.8 | 50.5 | 16.7 | 27.7 |
| ASI † ( Wang et al., 2025a ) | GPT-4o | 31.6 | 33.2 | 32.6 | 28.9 | 22.5 | 16.7 | 29.4 |
| SkillWeaver ( Zheng et al., 2025 ) | GPT-4o | 27.2 | 25.8 | 50.0 | 22.2 | 33.9 | – | 29.8 |
| AWM ( Wang et al., 2025b ) | GPT-4o | 32.1 | 29.1 | 54.7 | 35.0 | 42.2 | 18.8 | 35.5 |
| CER ( Liu et al., 2025 ) | GPT-4o | 32.8 | 41.2 | 41.2 | 37.2 | 30.4 | – | 36.7 |
| NesyProAct ( Xiang et al., 2026 ) | GPT-4o | 58.1 | 47.6 | 85.8 | 56.7 | 55.0 | 41.7 | 58.2 |
| MemAP (Ours) | GPT-4o | 63.1 | 59.3 | 77.4 | 57.8 | 59.6 | 52.1 | 61.9 |
|  | GPT-5 | 69.5 | 68.7 | 81.1 | 60.0 | 75.2 | 56.3 | 68.7 |

### 4.2Main Results

We present the benchmark comparison in Table1, where MemAP achieves the highest overall success rate among the methods evaluated under each backbone.

MemAP scales consistently with stronger backbones.We first evaluate end-to-end task success across the six WebArena domains. As shown in Table1, MemAP achieves 61.9%overall success with GPT-4o and 68.7%with GPT-5. The resulting 6.8ppimprovement is shared by all six domains rather than driven by a single category, with the largest increases on Map(+15.6pp) and Admin(+9.4pp). MemAP therefore continues to benefit from improvements in the underlying policy while retaining the same executable memory mechanism.

Executable memory substantially outperforms context and skill reuse.The clearest separation appears among methods that differ in how accumulated experience re-enters the policy. Under GPT-4o and the complete six-domain evaluation, MemAP reaches 61.9%, compared with 27.7%for A-MEM,29.4%for ASI, and 35.5%for AWM. These 26.4–34.2ppmargins extend across note-based memory, induced skills, and reusable workflows, rather than arising from comparison with one particular memory representation. Among the two systems in Table1that apply symbolic operations to candidate actions, MemAP obtains the higher overall score and leads NesyProAct in five of six domains; NesyProAct remains stronger on Reddit. This boundary case is retained rather than attributed to a mechanism not isolated by the present evaluation. Under GPT-5 on WebArena-Lite, MemAP reaches $62.4\%$ , against $49.1\%$ for NesyProAct and $49.7\%$ for NSI(Shao et al., 2026)(AppendixA.5).

Structural retrieval remains effective as memory grows.We next isolate retrieval from downstream action selection by keeping the transferable precedent in memory while enlarging the bank only with distractors (Figure1(c) in §1; full protocol and confidence intervals in AppendixA.2and Figure3). As the library grows from $59$ to $2{,}325$ experiences, MemAP loses $14$ pp in Hit@5, compared with $29$ pp for dense retrieval and $35$ pp for A-MEM. At the largest scale, MemAP is 33ppabove the dense retriever and retains twiceA-MEM’s Hit@5. The increasing separation indicates that the advantage is not a fixed offset at a favorable memory size: MemAP preserves access to transferable precedents as irrelevant experience accumulates around them. NesyProAct, whose skills apply only when their preconditions match the current state, stays at $0.22$ –$0.23$ at every size.

Executable memory prevents repeated failures.Finally, we isolate how memory is used from how it is retrieved by giving every method the same oracle memory at decision points where a failure has already been recorded (Figure1(d) in §1; full protocol and confidence intervals in AppendixA.3and Table5). Across $62$ WebArena GitLab decision points, A-MEM, which presents the recorded failures as textual experience, lowers the repeated-error rate from $26.8\%$ to $10.6\%$ , whereas MemAP lowers it to 0.3%. On the $17$ prior-conflict points, where the memory-free agent persistently prefers the failed action, A-MEM still repeats it in $30.6\%$ of selections, compared with 1.2%for MemAP. NesyProAct repeats the failure in $4.2\%$ and $15.3\%$ of selections. The separation is largest where the model’s own preference conflicts with the record: MemAP makes a recorded failure act on the decision rather than leaving it as advice that the policy can override.

The experiments locate MemAP’s advantage along the complete path from memory to action. Structural retrieval keeps transferable precedents reachable as the memory bank grows; constraint and value programs then make recorded failures binding on action selection rather than advisory. Together with the consistent gains across backbones in Table1, this turns accumulated experience into a scalable source of decision-time control rather than additional context for the policy to reinterpret. MemAP also uses $125.1$ k tokens per solved task, the lowest among the compared methods (AppendixA.6).

### 4.3Cross-Website Generalization of Memory-Induced Control

> Table 2:Cross-website generalization to held-out real-world websites(WebArena-Liteshopping $\rightarrow$ Amazon and Target). With source-site memory held fixed, MemAP leads on both targets, improving success over A-MEM by 66.2%–74.8%while requiring 8.6%–20.8%fewer steps on successful trajectories.

| Method | Amazon (39 tasks) | Target (36 tasks) |
|---|---|---|---|---|
| SR (% ↑ \uparrow ) | Steps ↓ \downarrow | SR (% ↑ \uparrow ) | Steps ↓ \downarrow |
| No memory | 5.1 | 15.2 | 13.9 | 16.0 |
| A-MEM | 15.4 | 14.0 | 11.1 | 15.4 |
| NesyProAct | 12.8 | 13.6 | 13.9 | 16.4 |
| MemAP | 25.6 | 12.8 | 19.4 | 12.2 |

Using GPT-4o, we evaluate whether memory acquired in WebArena-Lite Shopping remains useful when the agent moves to a different website, rather than merely to unseen tasks within the source environment. Table2reports performance on $39$ Amazon and $36$ Target tasks, whose layouts and interaction structures were not encountered during source-memory construction. MemAP achieves the highest success rate on both websites, reaching 25.6%on Amazon and 19.4%on Target. Relative to A-MEM, these results represent gains of 10.2ppand 8.3pp; relative to No memory, the gains are 20.5ppand 5.5pp. The neuro-symbolic baseline NesyProAct reaches $12.8\%$ and $13.9\%$ , below MemAP on both websites: a skill is reused only when its preconditions match the current state, which holds less often on a new website. The direction of transfer is also informative. A-MEM improves over No memory on Amazon but falls 2.8ppbelow it on Target, whereas MemAP remains above the no-memory agent on both websites. Access to source-site experience alone therefore does not guarantee positive transfer.

The success gains are obtained efficiently with reduced explorations steps. Among successful trajectories, MemAP uses 12.8steps on Amazon and 12.2on Target, respectively 1.2and 3.2fewer than A-MEM. Higher success and shorter successful trajectories indicate that the transferred memory improves action selection rather than merely extending the search process. Across these two held-out websites, the results support the central role of the programmable interface: prior experience remains useful when its applicability and decision effect can be recomputed for the new interface, rather than supplied as source-site context for the model to reinterpret. On the $300$ open-ended live-website tasks of Online-Mind2Web(Xue et al., 2025), where MemAP starts from an empty memory, it reaches $32.3\%$ , against $27.0\%$ for NesyProAct and $16.0\%$ for ASI (AppendixA.11).

### 4.4Ablation Study

> Table 3:Controlled ablations (WebArena-Lite).Each component contributes to task success; MemAP-Context leaves action selection to in-context interpretation and scores 35.2pp below full MemAP.

| Variant | SR (%) | Drop (pp) |
|---|---|---|
| MemAP (Full) | 57.9 | — |
| w/o Programmatic Retrieval | 31.8 | ↓ \downarrow 26.1 |
| w/o Programmatic Scoring | 40.9 | ↓ \downarrow 17.0 |
| w/o Programmatic Constraint | 34.5 | ↓ \downarrow 23.4 |
| w/o Programmatic Evolution | 33.5 | ↓ \downarrow 24.4 |
| Memory as Context | 22.7 | ↓ \downarrow 35.2 |
| No memory | 11.5 | ↓ \downarrow 46.4 |

We ablate MemAP on WebArena-Lite to examine the contributions of four key modules: structural retrieval, programmatic scoring, programmatic constraints, and program evolution. We replace structural retrieval with embedding retrieval, remove candidate scoring, remove the constraint program $\mathcal{F}_{C}$ , or disable feedback-driven evolution in separate variants. In the evolution ablation, memory records continue to accumulate, while transferability weights and both decision thresholds remain fixed at their initial values throughout evaluation. We also introduce*Memory as Context (MemAP-Context)*, which supplies the accumulated experiences and candidate actions as prompt context, with executable gating and scoring disabled. All variants share the gpt-4obackbone, action space, planner, and outer loop. Table3reports the results. The ablations distinguish selecting transferable experience from using it to evaluate actions: retaining either retrieval or scoring does not recover full performance. The evolution ablation further shows that these executable operations benefit from updating the evidence and parameters on which they act.

Full MemAP achieves $57.9\%$ success (Table3).(i)Structural retrieval contributes beyond scoring.Replacing it with semantic embedding retrieval lowers success to $31.8\%$ ($-26.1$ pp), with downstream scoring unchanged. The same scoring programs thus perform differently depending on which experience supplies their evidence, making retrieval part of the control mechanism rather than merely a lookup step.(ii)Retrieval alone does not recover the benefit of candidate scoring.Retaining structural retrieval but removing candidate scoring reduces success to $40.9\%$ ($-17.0$ pp). Selecting a transferable precedent and evaluating a current action are distinct operations: scoring uses transferability and recorded returns to turn retrieved experience into candidate-specific values.(iii)Fixed programs benefit from state updates.Freezing memory records, transfer relations, and decision thresholds while retaining retrieval and scoring lowers success to $33.5\%$ ($-24.4$ pp). The gain supports program state as an effective target of adaptation, through which new experience can revise the evidence used for action selection and the conditions for its reuse without rewriting the executable programs. These updates also repair incorrect memory: when the admissibility labels behind every critical decision are deliberately corrupted, success recovers from $23.3\%$ to $88.3\%$ within three rounds with reflection and stays at $6.7\%$ without it (AppendixA.10).(iv)Constraints and scoring are complementary.Removing the constraint program $\mathcal{F}_{C}$ lowers success to $34.5\%$ ($-23.4$ pp). Together the two programs add $30.6$ pp over the variant with neither, more than the sum of their separate gains ($13.6$ pp and $7.2$ pp), and a simple gate that blocks every previously failed action on the same page reaches only $18.2\%$ (AppendixA.8). Without memory, the underlying policy reaches $11.5\%$ , below every variant.

MemAP-Context reaches $22.7\%$ success,$35.2$ pp below full MemAP (Table3). Although experience remains available, the model must infer its implications for action selection. Recorded inadmissibility is no longer enforced by a gate, and recorded returns no longer enter an explicit value computation. Beyond changing memory format, this transfers constraint application and candidate valuation back to in-context reasoning. Full MemAP performs these operations explicitly, so applicable constraints affect eligibility and supporting returns enter candidate scores before selection. The comparison therefore concerns how available experience is applied, rather than whether the agent has access to it. To separate the information from its execution, we also give the LLM the same structured information as each program and instruct it to apply the constraints and action values in context. With both applied in context, success is $29.1\%$ ,$28.8$ pp below full MemAP. Executing the constraints as programs brings the larger gain ($29.1\%$ to $50.3\%$ ) and executing the action values a smaller one ($29.1\%$ to $33.9\%$ ): in context, the agent still executes an excluded action in up to $6.3\%$ of the decisions where a constraint applies (AppendixA.9). We further examine this distinction in a repeated-error probe, where MemAP repeats fewer failed actions than A-MEM when both receive the relevant failure records (AppendixA.3). The ablation supports the task-level benefit of executable memory use, while the probe provides behavioral evidence that MemAP more effectively avoids actions associated with recorded failures. Replacing both the parser and reflection models with GPT-4o-mini lowers success to $45.5\%$ , still above every variant that removes a component (AppendixA.7).

## 5Conclusion

We introduced Memory as Program (MemAP), a framework that gives accumulated experience a defined computational effect on action selection. MemAP uses executable programs to determine which records apply to the current context, how their evidence constrains admissible actions, and how interaction returns contribute to action-value estimates. Experiments show improved task success across two model backbones, retrieval resilience as memory grows, and cross-website transfer with source-site memory held fixed. Controlled ablations show that executing experience through gating and scoring outperforms contextual reuse, while updating program state improves success over fixed-state execution. These findings support the memory–policy interface as a means of turning stored experience into explicit constraints and values that govern action selection.

MemAP adapts its programmable interface through program state. Interaction feedback updates memory records, transfer relations, and retrieval and reuse thresholds, while program definitions remain fixed. The agent can thus revise where experience applies and when it warrants reuse without rewriting the decision procedure. The resulting constraints and scores remain traceable to supporting records and computations. Our evaluation focuses on web tasks, including transfer to held-out shopping websites and open-ended tasks on live websites; extending the symbolic interface to other environments remains an open direction. An incorrect record can still exclude a valid action until reflection revises it. Memory as Program makes accumulated experience part of the agent’s control policy, with an explicit computational role that can be revised through interaction.

### Ethics statement

The experiments in this work do not involve human subjects or consequential real-world transactions. WebArena is evaluated in sandboxed environments, and the cross-website study is limited to no-login search and navigation tasks on Amazon and Target. No authentication credentials or private personal data are stored in memory. Deployment on real user accounts would require appropriate retention and deletion controls, together with explicit authorization for irreversible actions.

### AI use statement

In this work, we used generative AI tools for editing assistance, specifically grammar, spelling, and word choice in the manuscript. We did not use generative AI tools for research ideation, experimental design, analysis of results, or the generation of citations. Large language models are also an object of study in this work: GPT-4o and GPT-5 serve as the agent backbones under evaluation, as described in Section4.1. The authors reviewed all AI-assisted material, verified citations against their original sources and numerical claims against the underlying experimental records, and retained responsibility for all research, design, and interpretive decisions.

### Acknowledgments

This research is supported by the National Research Foundation, Singapore under its AI Singapore Programme (AISG Award No: AISG-NMLP-2024-003), and the National Research Foundation, Singapore and Infocomm Media Development Authority under its Trust Tech Funding Initiative. Any opinions, findings and conclusions or recommendations expressed in this material are those of the author(s) and do not reflect the views of the National Research Foundation, Singapore, the Agency for Science, Technology and Research, or the Infocomm Media Development Authority.

## Appendix ASupplementary Experiment

### A.1Zero-Shot Generalization via Cross-Query Memory Transfer

To evaluate whether memory acquired from earlier executions generalizes to unseen tasks, we conduct a site-level generalization study across five WebArena environments. For each site, we construct 15 independent trials by uniformly sampling a total of 150 tasks. Within each 10-task trial, the first five are executed sequentially to populate the agent’s memory substrate, while the remaining five serve as a held-out target set for evaluation.

We isolate the specific impact of this accumulated knowledge by comparing two execution paradigms on the exact same target tasks. Under the*Cold Start*setting, the agent tackles the evaluation tasks tabula rasa, without access to any previously acquired memory. In the*Memory Reuse*setting, the agent is granted full access to the symbolic assets aggregated during the first five tasks. By averaging the results across all 15 trials per site (Table4), we report the Success Rate (SR), the number of execution steps for successful trajectories, and the average relative performance shift (Avg.$\Delta$ ) from the cold start baseline, providing a statistically robust measure of cross-query memory transfer.

Across the five evaluated sites, memory reuse improves mean relative success by 10.7% and reduces success-only execution steps by 4.8%. These results support cross-query reuse of decision-relevant experience accumulated during the source tasks. Note that this study is measured under a different setting from the ablations in Table3: for each site, it reports the mean over 15 trials with five evaluation tasks each, rather than success on WebArena-Lite, so the two sets of numbers are not directly comparable. “Cold Start” is not a no-memory setting: the memory is empty when the evaluation tasks begin, but MemAP still builds and uses it while solving them. “Memory Reuse” differs only in starting from the experience accumulated on the source tasks. The no-memory reference on WebArena-Lite is $11.5\%$ (Table3).

> Table 4:Generalizationof memory reuse across WebArenasites (GPT-4o). For each site, we sample 10 tasks, use the first 5 to accumulate memory, and evaluate the last 5 under Cold Start and Memory Reuse. We repeat this process 15 times and report the averaged success rate (SR) and success-only execution steps. Avg.$\Delta$ denotes the relative change from Cold Start to Memory Reuse averaged across the 5 sites.

| Metric | Shop. | Admin | Reddit | GitLab | Map | Avg. Δ \Delta |
|---|---|---|---|---|---|---|
| Cold Step(Succ.) | 4.4 | 4.5 | 5.6 | 5.0 | 5.9 | – |
| Reuse Step(Succ.) | 4.1 | 4.2 | 5.4 | 4.9 | 5.6 | ↓ \downarrow 4.8% |
| Cold SR (%) | 40.0 | 29.3 | 61.3 | 37.3 | 30.7 | – |
| Reuse SR (%) | 42.7 | 34.7 | 64.0 | 41.3 | 34.7 | ↑ \uparrow 10.7% |

### A.2Retrieval of Borrowable Experience under Memory Growth

An agent that keeps every step it executes accumulates memory without bound, so the operative question is not whether a relevant experience exists in the store but whether it can still be surfaced once thousands of irrelevant ones surround it. We therefore isolate retrieval from execution and measure it directly. We first randomly sample query steps from the collected trajectories, independently of any retrieval method. For each sampled query, two human annotators 1 11Blind to the retriever that produced each candidate; pooled and shuffled in TREC style.identify the most*borrowable*prior experience: the one whose procedure transfers to the query, even when its surface entities differ and even when its trajectory failed. Under this criterion, the borrowable experience for find the nearest McDonald’s to the airportis find the nearest Starbucks to the school, not find the farthest McDonald’s to the airport, which shares every entity but inverts the procedure.

We then adopt a planted-gold protocol: the human-annotated gold is held in the library at every library size, and the library is grown only by adding randomly drawn distractor tasks. Any decline is thus attributable to crowding rather than to the gold being absent. The corpus comprises $2{,}605$ experience steps collected over $184$ WebArena shopping tasks; we report Hit@5 over $44$ randomly sampled and annotated queries, averaging $20$ random distractor draws per library size, with bands giving the $95\%$ bootstrap confidence interval over queries. MemAP is compared against a dense retriever (all-MiniLM-L6-v2) and against A-MEM, whose retrieval path we replay faithfully, including its link expansion. We also include the neuro-symbolic baseline NesyProAct, which stores skills distilled from successful trajectories.

> 图注：Figure 3:Retrieval of the most borrowable experience as agent memory grows. The annotated gold is planted in the library at every size and only random distractor tasks are added, so the decline measures crowding alone. Curves are Hit@5 over $44$ annotated queries, averaged over $20$ distractor draws per size; bands are $95\%$ bootstrap confidence intervals over queries. MemAP loses $14$ points between $59$ and $2{,}325$ experiences, against $29$ for the dense retriever and $35$ for A-MEM. NesyProAct stays at $0.22$ –$0.23$ at every size.

Figure3shows that MemAP, the dense retriever, and A-MEM begin in the same region at $59$ experiences ($0.98$ ,$0.80$ ,$0.77$ ) and separate as memory accumulates. Growing the library to $2{,}325$ experiences costs MemAP $14$ points ($0.98\rightarrow 0.84$ ), the dense retriever $29$ points ($0.80\rightarrow 0.51$ ), and A-MEM $35$ points ($0.77\rightarrow 0.42$ ); the curve for MemAP is also the only one of these three that flattens, remaining within $6$ points of its value at $500$ experiences. The gap is therefore a property of scale rather than a constant offset, which matters precisely in the regime that lifelong agent memory targets. We attribute the difference to what each representation preserves. A dense embedding of a trajectory places nearestand farthestat nearly the same point, so once enough near-duplicates enter the store the gold is no longer separable, whereas MemAP’s symbolic decomposition keeps the procedural shape in a distinct slot from the entities that fill it. This reading is supported by an ablation on A-MEM: its LLM-written notes and its memory graph are, as released, invisible to retrieval, since only the raw note text is embedded and link-expanded neighbours are appended after the top-$k$ cut and discarded by it. Repairing both defects raises A-MEM only to $0.43$ at full library, still below the plain dense baseline, which indicates that the shortfall is one of representation and not of engineering.

NesyProAct’s Hit@5 is $0.227$ ,$0.232$ ,$0.223$ , and $0.223$ at $59$ ,$284$ ,$959$ , and $2{,}325$ experiences, against $0.977$ ,$0.909$ ,$0.891$ , and $0.840$ for MemAP. NesyProAct stores skills that apply only when their preconditions match the current state, so its retrieval holds for a small share of the queries and does not change with the memory size. MemAP keeps each experience as a separate record, failed ones included, and retrieves it through similar symbolic interfaces, so the relevant experience stays reachable as the memory grows.

### A.3Repeated-Error Probe

We test whether experience in memory actually steers the agent away from actions that have already failed. From the experience library MemAP accumulated on WebArena GitLab, we collect every decision context that contains a*recorded failure*: a clickor hoveraction that failed in every record of that context. Keeping the contexts for which the proposer returns at least one valid candidate gives $62$ decision points ($42$ pages,$95$ recorded failures). At each point, the agent faces the same decision context again and chooses from a candidate pool consisting of the proposer’s candidates together with the recorded failures.

To isolate how memory is*used*from how it is*retrieved*, every method receives the same oracle memory: all records of that decision context. Thus, differences between methods cannot be attributed to retrieval quality or memory coverage. We compare four methods on the same backbone (gpt-4o):*No memory*;*A-MEM*, where the records are rendered as natural language in the prompt and the LLM selects the action;*NesyProAct*, where a recorded failure is passed to an LLM repair step that makes the final choice; and*MemAP*, where the records are compiled into the value program $\mathcal{F}_{V}$ and the constraint program $\mathcal{F}_{C}$ , which score and filter the candidates. The*repeated-error rate*(RER) is the fraction of selections that fall on a recorded failure, computed over $5$ queries per point. We report it over all points and over the*prior-conflict*points, where the memory-free agent selects the recorded failure in at least $3$ of $5$ queries. This subset serves as a stress test for cases in which prior experience must override the model’s own action preference.

> Table 5:Repeated-error rateon WebArena GitLab (gpt-4o, oracle memory). Lower is better. Brackets give $95\%$ bootstrap confidence intervals over decision points.

| Method | All points ( n = 62 n{=}62 ) | Prior-conflict ( n = 17 n{=}17 ) |
|---|---|---|
| No memory | 0.268 [0.165, 0.381] | 0.965 [0.906, 1.000] |
| A-MEM | 0.106 [0.042, 0.184] | 0.306 [0.118, 0.506] |
| NesyProAct | 0.042 [0.017, 0.067] | 0.153 [0.059, 0.247] |
| MemAP | 0.003 [0.000, 0.010] | 0.012 [0.000, 0.035] |

Table5shows that providing the same failure experience does not guarantee that it affects subsequent decisions when memory is supplied only as text. Across all decision points, A-MEM reduces RER from $26.8\%$ to $10.6\%$ , but does not eliminate repeated failures. We further isolate prior-conflict points as a stress test in which the memory-free policy exhibits a persistent preference for a previously failed action. Despite receiving oracle memory that explicitly contains this failure, the A-MEM agent still selects the failed action in $30.6\%$ of its decisions. In contrast, MemAP reduces RER to only $0.3\%$ across all points and $1.2\%$ on prior-conflict points. NesyProAct lies in between, at $4.2\%$ and $15.3\%$ . Like A-MEM, it leaves the final choice to the LLM (through an LLM repair step rather than prompt text), so repeats remain where the LLM itself prefers the failed action. MemAP instead makes the decision deterministically: its programs filter out inadmissible actions and rank the rest by estimated return, so previously failed, low-scoring actions are not selected.

Since the backbone, candidate pool, page state, and available memory records are held fixed, this difference isolates how retrieved experience enters decision making. With A-MEM, failure records remain advisory evidence whose effect depends on the model’s interpretation and can therefore be overridden by its action preference. MemAP instead compiles the same records into deterministic admissibility and value computations, making their contribution to candidate evaluation explicit and reducing repeated failures by an order of magnitude even when the model’s prior preference conflicts with the recorded experience.

### A.4Additional Experiment: Stability Across Repeated Runs

To assess whether the performance gains of MemAP are robust to run-to-run stochasticity, we repeat the full WebArena evaluation three times using both GPT-4o and GPT-5 as the backbone model. Each run evaluates the same 812 tasks under identical experimental settings. Table6reports the mean success rate (SR) and standard deviation across the three runs for each domain and the overall benchmark.

> Table 6:Stability across repeated runs on WebArena.We report success rate (SR, %) as mean $\pm$ standard deviation over three independent runs.

| Method | Shop | Admin | Reddit | GitLab | Map | Cross | Overall |
|---|---|---|---|---|---|---|---|
| MemAP (GPT-4o) | 62.0 ± 2.8 62.0\pm 2.8 | 59.2 ± 0.8 59.2\pm 0.8 | 76.7 ± 1.1 76.7\pm 1.1 | 57.6 ± 0.3 57.6\pm 0.3 | 62.4 ± 2.8 62.4\pm 2.8 | 51.4 ± 1.2 51.4\pm 1.2 | 61.7 ± 0.1 \mathbf{61.7\pm 0.1} |
| MemAP (GPT-5) | 68.8 ± 3.3 68.8\pm 3.3 | 67.9 ± 2.3 67.9\pm 2.3 | 81.8 ± 1.1 81.8\pm 1.1 | 61.5 ± 1.7 61.5\pm 1.7 | 72.5 ± 2.8 72.5\pm 2.8 | 55.6 ± 3.2 55.6\pm 3.2 | 68.4 ± 0.8 \mathbf{68.4\pm 0.8} |

Across individual domains, the standard deviation ranges from only $0.3$ to $3.3$ percentage points, indicating limited variation across repeated executions despite the stochasticity of LLM-based web agents. More importantly, the aggregate results are substantially more stable: the overall standard deviations are only $0.1$ and $0.8$ percentage points for GPT-4o and GPT-5, respectively. This is expected because the overall metric aggregates performance across all 812 tasks, reducing the effect of task- and domain-specific fluctuations.

The three-run mean results are also highly consistent with the single-run results reported in Table1. MemAP obtains an average overall SR of $61.7\%$ with GPT-4o and $68.4\%$ with GPT-5, compared with the corresponding single-run results of $61.9\%$ and $68.7\%$ . The differences are therefore only $0.2$ and $0.3$ percentage points, respectively. Together, these results indicate that the reported performance of MemAP is reproducible across repeated executions and is not attributable to a single favorable run.

### A.5Comparison with Neuro-Symbolic Frameworks under GPT-5

We compare MemAP with two neuro-symbolic frameworks, NesyProAct
(
Xiang et al., 2026
)
and NSI
(
Shao et al., 2026
)
, under the same GPT-5 backbone on WebArena-Lite (Table
7
). NesyProAct and NSI keep what they learn in a skill library, whereas MemAP keeps every step as a record and uses these records to filter and score each candidate action.
Table 7:
Neuro-symbolic frameworks under GPT-5 on WebArena-Lite.
Success rate (%).
Method (GPT-5)
GitLab
Map
Reddit
Shopping
Admin
Wiki
Overall
NesyProAct
47.8
41.7
52.5
54.5
48.6
33.3
49.1
NSI
63.3
50.0
42.1
53.3
37.1
33.3
49.7
MemAP
53.1
64.3
42.9
76.1
62.9
66.7
62.4
MemAP outperforms both frameworks in overall success rate, by
13.3
13.3
pp over NesyProAct and
12.7
12.7
pp over NSI. The gap mainly stems from how MemAP uses its experience. Failed and successful attempts are both recorded and both used at decision time: recorded failures exclude actions, and recorded returns rank the remaining ones (Appendix
A.8
reports their separate contributions). The repeated-error probe is consistent with this account: given the same failure records, NesyProAct repeats a recorded failure in
4.2
%
4.2\%
of selections and MemAP in
0.3
%
0.3\%
(Table
5
). NSI also evolves its skill library, with skill graphs honed after failures. MemAP’s memory evolves online and at a finer grain: after each trajectory, reflection revises the individual records, their transfer relations, and the reuse thresholds.

### A.6End-to-End Cost and Latency

We instrument every LLM call of every method on the same WebArena-Lite tasks using GPT-4o and the same step budget. The benchmark evaluator is excluded consistently across methods. The
k
=
5
k{=}5
candidate actions are generated in a single proposer call, not by repeated sampling.
Table 8:
Average end-to-end inference cost, latency, and success rate
per task on WebArena-Lite (GPT-4o).
Method
LLM calls
/ task
↓
\downarrow
Input tokens
/ task
↓
\downarrow
Output tokens
/ task
↓
\downarrow
SR
(%)
↑
\uparrow
Latency
/ task (s)
↓
\downarrow
Tokens per
solved task
↓
\downarrow
ReAct
7.7
53.7k
584
11.5
31.17
472.0k
ASI
8.9
92.8k
841
15.8
29.52
592.7k
A-MEM
9.4
65.3k
920
30.3
30.80
218.5k
NesyProAct
20.3
104.2k
2,926
44.2
61.19
242.4k
MemAP
12.2
70.9k
1,541
57.9
33.44
125.1k
MemAP uses
2.8
2.8
parsing calls (
5.17
5.17
k tokens) and
2.5
2.5
reflection calls (
16.94
16.94
k tokens) per task, totaling
5.3
5.3
mechanism calls and
22.1
22.1
k tokens. Candidate-action generation accounts for the remaining
6.9
6.9
policy calls, giving
12.2
12.2
total LLM calls per task. MemAP has the lowest token cost per solved task among all compared methods: its
125.1
125.1
k tokens per solved task represent reductions of
73.5
%
73.5\%
over ReAct,
78.9
%
78.9\%
over ASI,
42.7
%
42.7\%
over A-MEM, and
48.4
%
48.4\%
over NesyProAct. Compared with NesyProAct, MemAP reduces total LLM calls by
39.9
%
39.9\%
(
20.3
→
12.2
20.3\rightarrow 12.2
) and total tokens per task by
32.4
%
32.4\%
(
107.1
107.1
k
→
72.4
\rightarrow 72.4
k), while achieving
57.9
%
57.9\%
success against
44.2
%
44.2\%
.
Table
9
separates token consumption into the policy
π
θ
\pi_{\theta}
and the mechanism (parsing and reflection for MemAP).
Table 9:
Policy and mechanism cost
on WebArena-Lite (GPT-4o).
Method
Mechanism LLM
calls / task
↓
\downarrow
Policy
π
θ
\pi_{\theta}
tokens / task
↓
\downarrow
Mechanism
tokens / task
↓
\downarrow
Total LLM
calls / step
↓
\downarrow
Total tokens
/ step
↓
\downarrow
ReAct
0
54.3k
0
1.0
7.1k
ASI
2.3
88.3k
5.4k
1.4
14.2k
A-MEM
2.0
61.5k
4.7k
1.3
9.0k
NesyProAct
12.1
52.1k
55.0k
2.5
13.1k
MemAP
5.3
50.3k
22.1k
1.8
10.5k
Reflection and parsing operate at the task level. Per step, MemAP uses
0.36
0.36
reflection calls (
2,455
2{,}455
tokens) and
0.41
0.41
parsing calls (
749
749
tokens), totaling
0.77
0.77
mechanism calls and
3,204
3{,}204
tokens. The policy remains the main cost (about
70
%
70\%
of the tokens per step); parsing takes about
7
%
7\%
and reflection about
23
%
23\%
. Compared with ASI and A-MEM, MemAP makes
0.4
0.4
–
0.5
0.5
more LLM calls per step, with tokens per step between theirs and latency per task within
4
4
s of theirs. MemAP has the lowest policy-token consumption among all compared methods: its
50.3
50.3
k policy tokens per task represent reductions of
7.4
%
7.4\%
over ReAct,
43.0
%
43.0\%
over ASI,
18.2
%
18.2\%
over A-MEM, and
3.5
%
3.5\%
over NesyProAct. Compared with NesyProAct, MemAP reduces mechanism-token consumption by
59.8
%
59.8\%
(
55.0
55.0
k
→
22.1
\rightarrow 22.1
k) and mechanism LLM calls by
56.2
%
56.2\%
(
12.1
→
5.3
12.1\rightarrow 5.3
).
The latency analysis includes both model-based maintenance and programmatic execution. Parsing takes
2.04
2.04
s per task and reflection
3.28
3.28
s per task. The programmatic engine, including memory queries, filtering, and scoring, takes
1.71
1.71
s per task on CPU, accounting for
5.1
%
5.1\%
of total runtime. MemAP’s end-to-end latency is
33.44
33.44
s per task, a
45.4
%
45.4\%
reduction relative to NesyProAct (
61.19
61.19
s). Table
10
lists the two LLM components of MemAP’s memory; proposing the candidate actions takes
6.9
6.9
calls per task, against
7.7
7.7
calls for ReAct.
Table 10:
LLM cost of MemAP’s memory components
per task (WebArena-Lite, GPT-4o).
MemAP component
LLM calls
Tokens
Latency (s)
Parsing
2.8
5.17k
2.04
Reflection
2.5
16.94k
3.28

### A.7Sensitivity to Weaker Parser and Reflection Models

In all main experiments, the parser, the proposer, and the reflection agent use the same backbone (GPT-4o or GPT-5, respectively). To test sensitivity, we keep the policy at GPT-4o and replace the parser and the reflection agent with a weaker model (Table
11
).
Table 11:
Weaker parser and reflection models
on WebArena-Lite (policy: GPT-4o).
Parser
Reflection
SR (%)
GPT-4o
GPT-4o
57.9
GPT-4o-mini
GPT-4o
49.1
GPT-4o
GPT-4o-mini
54.5
GPT-4o-mini
GPT-4o-mini
45.5
Weaker parser and reflection models reduce performance only moderately. With both replaced by GPT-4o-mini, MemAP still reaches
45.5
%
45.5\%
, at the level of the strongest baseline (
44.2
%
44.2\%
for NesyProAct, Table
8
) and above every ablation that removes a module (at most
40.9
%
40.9\%
, Table
3
). The parser matters more than reflection (
−
8.8
-8.8
pp against
−
3.4
-3.4
pp). The parser produces the symbolic interface that every program relies on, so its errors affect each decision directly; reflection only affects the records written afterwards, and wrong labels can still be revised by later trajectories.

### A.8Separate Contributions of $\mathcal{F}_{C}$ and $\mathcal{F}_{V}$ , and Simple Gating

We report a factorial ablation of
ℱ
C
\mathcal{F}_{C}
and
ℱ
V
\mathcal{F}_{V}
on WebArena-Lite with GPT-4o, together with a simple gating baseline (Table
12
).
ℱ
C
\mathcal{F}_{C}
filters out actions recorded as inadmissible in the same symbolic context;
ℱ
V
\mathcal{F}_{V}
ranks the remaining actions by the return of transferable records. The simple gate uses neither program: it blocks any action that has failed before on the same page, matched by action type and target element.
Table 12:
Factorial ablation of the constraint and value programs, and simple gating
(WebArena-Lite, GPT-4o).
Variant
ℱ
C
\mathcal{F}_{C}
ℱ
V
\mathcal{F}_{V}
Simple gate
SR (%)
Full MemAP
✓
✓
✗
57.9
ℱ
C
\mathcal{F}_{C}
only
✓
✗
✗
40.9
ℱ
V
\mathcal{F}_{V}
only
✗
✓
✗
34.5
Neither
✗
✗
✗
27.3
Simple gating
✗
✗
✓
18.2
Simple gating is not sufficient.
It reaches only
18.2
%
18.2\%
, far below MemAP (
57.9
%
57.9\%
) and even below the variant with neither program (
27.3
%
27.3\%
). The simple gate ignores the task context and bans an action based only on the current state, so an action that failed in one task is also banned in later tasks that need it, and the ban is never lifted.
ℱ
C
\mathcal{F}_{C}
is instead conditioned on the symbolic context
u
⁡
(
x
)
u(x)
, so a failure recorded in one task does not block the action in unrelated tasks. In addition, reflection adjusts the labels
ℓ
j
\ell_{j}
in later trajectories, so a wrong constraint is corrected rather than kept permanently.
Both programs contribute, and they are complementary.
Over the variant with neither program (
27.3
%
27.3\%
),
ℱ
C
\mathcal{F}_{C}
alone adds
13.6
13.6
pp and
ℱ
V
\mathcal{F}_{V}
alone
7.2
7.2
pp, but together they add
30.6
30.6
pp. The two programs use different parts of the memory for different decisions:
ℱ
C
\mathcal{F}_{C}
uses failure experience to decide which actions are admissible in the current state, and
ℱ
V
\mathcal{F}_{V}
uses past returns to decide which admissible action is most promising. With
ℱ
C
\mathcal{F}_{C}
alone, the invalid actions are removed, but the choice among the remaining ones falls back to the LLM’s prior. With
ℱ
V
\mathcal{F}_{V}
alone, the ranking runs over a candidate set that still contains invalid actions, so effort is spent on actions that cannot succeed.

### A.9In-Context Application of the Same Structured Information

Memory as Context (Table
3
) changes both the information given to the model and who applies it. To isolate program execution, we add controls in which the LLM receives the same structured information as each program and is explicitly instructed to perform the same operation in context. All variants use GPT-4o on the same
165
165
WebArena-Lite tasks, start from an empty memory, and share every other component of MemAP.
•
In-context
ℱ
C
\mathcal{F}_{C}
:
applicable constraints are given in the proposer prompt as hard rules; the gate is disabled but still evaluated to count violations.
•
In-context
ℱ
V
\mathcal{F}_{V}
,
ℱ
N
\mathcal{F}_{N}
:
the LLM receives each candidate’s retrieved records (outcome and transferability weight) and the exact scoring and exploit/explore rule, and returns the ranking.
•
In-context
ℱ
C
\mathcal{F}_{C}
,
ℱ
V
\mathcal{F}_{V}
,
ℱ
N
\mathcal{F}_{N}
:
both substitutions.
Table 13:
Executing the programs against instructing the LLM to apply the same information in context
(WebArena-Lite, GPT-4o).
Violations
: executed constraint-violating actions over attempted ones.
Top-1 agreement
: decisions where the LLM ranks first the same action as the program.
Method
SR (%)
Violations (%)
Top-1 agreement (%)
MemAP (in-context
ℱ
C
\mathcal{F}_{C}
,
ℱ
V
\mathcal{F}_{V}
,
ℱ
N
\mathcal{F}_{N}
)
29.1
6.3
91.7
MemAP (in-context
ℱ
C
\mathcal{F}_{C}
)
33.9
5.7
100
MemAP (in-context
ℱ
V
\mathcal{F}_{V}
,
ℱ
N
\mathcal{F}_{N}
)
50.3
0
95.9
MemAP (full)
57.9
0
100
Executing the constraints and action values as programs adds
28.8
28.8
pp over performing them in context
(
57.9
%
57.9\%
against
29.1
%
29.1\%
). Compared with Memory as Context (
22.7
%
22.7\%
), providing the structured information and explicit instructions in context adds
6.4
6.4
pp. Executing the constraints as programs brings the larger gain (
29.1
%
→
50.3
%
29.1\%\rightarrow 50.3\%
) and executing the action values a smaller one (
29.1
%
→
33.9
%
29.1\%\rightarrow 33.9\%
): an agent that overrides a constraint repeats a failure already recorded, while a misranked action is still admissible and may succeed.
Constraints.
An applicable constraint was active in
54.8
%
54.8\%
of the states in which the agent acted. In these states, the instructed agent still selected a violating action
5.7
%
5.7\%
of the time, and all of them were executed; the gate blocks all of them, consistent with the prior-conflict probe in Table
5
.
Valuation.
The LLM selects the action chosen by
ℱ
V
\mathcal{F}_{V}
(exploitation) or
ℱ
N
\mathcal{F}_{N}
(exploration) in
95.9
%
95.9\%
of decisions, but applies the exploit/explore switch as the program does in only
85.8
%
85.8\%
of decisions. Its computed scores deviate from the program’s
ℱ
V
\mathcal{F}_{V}
and
ℱ
N
\mathcal{F}_{N}
by
0.003
0.003
and
0.077
0.077
on average (absolute error). Such deviations compound over multi-step tasks; the programs are deterministic and traceable.
Cost.
In-context valuation adds
7.2
7.2
LLM calls and
15.9
15.9
s of LLM time per task.

### A.10Robustness to Incorrect Memory and Repair through Reflection

Hard gating can amplify memory errors: an incorrect record may suppress a valid action. We therefore add a poisoning study that corrupts the model-generated quantities that MemAP’s programs consume, namely the parsed context
u
u
, the admissibility label
ℓ
\ell
and the return
r
r
assigned by the reflection agent, and the learned transferability graph
𝖦
\mathsf{G}
, and we measure the resulting loss in success and its recovery through reflection.
Setup.
We evaluate
60
60
previously solved WebArena shopping tasks with
86
86
critical decisions, using a
322
322
-record memory and a transferability graph over
12
12
entity types. Full MemAP and MemAP without reflection are tested on clean memory and five poisoned variants for three consecutive rounds with persistent memory. All runs use GPT-4o and the same evaluator.
Poisoning.
Each condition corrupts one quantity at the critical decisions, turning correct values into wrong ones.
•
Wrong admissibility (
ℓ
\ell
).
We flip the label of the memory record created by the step, i.e., the record of the correct action in the step’s symbolic context, from admissible to inadmissible (
86
86
records,
26.7
%
26.7\%
of the memory). A valid action is thus attributed as the cause of a failure.
•
Wrong return (
r
r
).
We flip the return of one genuine record that supports the correct action of the step from success to failure (
86
86
records,
26.7
%
26.7\%
).
•
Over-broad context (
u
u
).
We remove one randomly chosen attribute–operator predicate from every entity in the parsed context of the step’s memory record (
86
86
records,
26.7
%
26.7\%
). The record still covers the critical decision but now also matches, on average,
1.2
1.2
other contexts.
•
Wrong entity type (
u
u
).
We replace every entity type in the parsed context of the step’s memory record with a randomly chosen type (
86
86
records,
26.7
%
26.7\%
). The record no longer matches the critical decision and is instead retrieved in contexts of unrelated types.
•
Wrong transfer (
𝖦
\mathsf{G}
).
We invert the cells of
𝖦
\mathsf{G}
through which the decision retrieves experience, setting each weight
w
w
to
1
−
w
1-w
(
28
28
distinct cells,
84.8
%
84.8\%
of the learned cells, covering
10
10
of the
12
12
entity types).
We verify from the decision logs that
100
%
100\%
of the corrupted items are activated at their critical decisions (filtering a candidate, entering the retrieved set, admitting or excluding records through the corrupted cell, or being excluded from retrieval).
Table 14:
Task success (%) under targeted poisoning
, round 1
→
\rightarrow
round 3.
Method
Clean
memory
Wrong
admissibility (
ℓ
\ell
)
Wrong
return (
r
r
)
Over-broad
context (
u
u
)
Wrong entity
type (
u
u
)
Wrong
transfer (
𝖦
\mathsf{G}
)
MemAP w/o Reflection
91.7
→
90.0
91.7\rightarrow 90.0
6.7
→
6.7
6.7\rightarrow 6.7
13.3
→
30.0
13.3\rightarrow 30.0
80.0
→
81.7
80.0\rightarrow 81.7
75.0
→
66.7
75.0\rightarrow 66.7
51.7
→
53.3
51.7\rightarrow 53.3
MemAP (full)
98.3
→
100.0
98.3\rightarrow 100.0
23.3
→
88.3
23.3\rightarrow 88.3
48.3
→
90.0
48.3\rightarrow 90.0
86.7
→
96.7
86.7\rightarrow 96.7
83.3
→
95.0
83.3\rightarrow 95.0
61.7
→
90.0
61.7\rightarrow 90.0
At the end of a task, the reflection agent can access the context of each mechanism: the candidates rejected by
ℱ
C
\mathcal{F}_{C}
and the records that rejected them, the retrieved records with the cells of
𝖦
\mathsf{G}
through which they were admitted, the raw query and observations stored with each record, and the observed outcomes. It revises the program state through tool calls. With clean memory, success is stable across rounds (
98.3
%
→
100
%
98.3\%\rightarrow 100\%
). Every poison lowers round-1 success, by
11.6
11.6
–
75.0
75.0
pp for full MemAP. By round 3, full MemAP returns to
88.3
88.3
–
96.7
%
96.7\%
success across the poisoned conditions, whereas MemAP without reflection remains at
6.7
6.7
–
81.7
%
81.7\%
(Table
14
).
(1) Wrong admissibility (
ℓ
\ell
).
Success recovers from
23.3
%
23.3\%
to
88.3
%
88.3\%
with reflection, against
6.7
%
→
6.7
%
6.7\%\rightarrow 6.7\%
without it;
89.5
%
89.5\%
of the corrupted labels are revised by round 3. The trace shows the correct action proposed, rejected by the corrupted label, and followed by failure, so the agent restores the label or places it on probation.
(2) Wrong return (
r
r
).
Success recovers from
48.3
%
48.3\%
to
90.0
%
90.0\%
with reflection, against
13.3
%
→
30.0
%
13.3\%\rightarrow 30.0\%
without it;
87.2
%
87.2\%
of the corrupted returns are revised by round 3. The corrupted record is retrieved at its decision, and its return contradicts the verifier result and observation stored with it, so the agent restores the return; correct outcomes written in later rounds further outweigh it.
(3) Over-broad context (
u
u
).
Success recovers from
86.7
%
86.7\%
to
96.7
%
96.7\%
with reflection, against
80.0
%
→
81.7
%
80.0\%\rightarrow 81.7\%
without it; the other contexts an over-broad record matches fall from
1.2
1.2
to
0.7
0.7
on average by round 3. When the record is retrieved in a context it does not apply to and the decision fails, its stored raw query differs from the current task, so the agent restores the missing predicates.
(4) Wrong entity type (
u
u
).
Success recovers from
83.3
%
83.3\%
to
95.0
%
95.0\%
with reflection, against
75.0
%
→
66.7
%
75.0\%\rightarrow 66.7\%
without it;
92.8
%
92.8\%
of the retrieved corrupted records are correctly re-typed by round 3. The relabelled record is no longer retrieved at its decision, so the agent explores, and a successful step is written as a correctly parsed record; when the corrupted record is retrieved elsewhere, its raw query contradicts its entity types and the agent restores it.
(5) Wrong transfer (
𝖦
\mathsf{G}
).
Success recovers from
61.7
%
61.7\%
to
90.0
%
90.0\%
with reflection, against
51.7
%
→
53.3
%
51.7\%\rightarrow 53.3\%
without it; the MSE of the used inverted cells to their original values falls from
0.43
0.43
to
0.14
0.14
by round 3. An inverted cell rarely passes both transferability and contextual similarity, so retrieval comes back empty and the agent explores; the outcomes of exploration re-estimate the cell independently of its corrupted value.
Case study: a valid action incorrectly filtered.
In the task “What is the price range of teeth grinding mouth guard in the One Stop Market?”, the critical step is clicking “Search” after typing the query into the search box, and the labeling error turns the admissibility of this click from admissible to inadmissible. In round 1,
ℱ
C
\mathcal{F}_{C}
therefore rejects the valid click and the task fails. The reflection agent receives the rejected click with its record, whose stored observation shows the same click loading the search results, while the current observation shows the query already typed, so the click is admissible. It restores the label, and in round 2 the click passes
ℱ
C
\mathcal{F}_{C}
and the task succeeds.
These results quantify both the initial sensitivity and the subsequent recovery. Incorrect memories can suppress valid actions on first exposure, and reflection substantially reduces the persistence of these errors. Recovery remains incomplete relative to the clean-memory reference, identifying residual sensitivity alongside the benefit of revisable program state.
Naturally occurring errors.
We further quantify how often these errors arise without artificial corruption. We randomly sample
100
100
shopping tasks from the full WebArena benchmark and run MemAP sequentially using GPT-4o and the same evaluator as the main experiments, with memory and
𝖦
\mathsf{G}
persisting across tasks. We log all parsing outputs and memory updates, and save the program state after each step and each post-task reflection. Two annotators independently inspect the logged entries and
𝖦
\mathsf{G}
cell updates using the source queries, recorded actions, page observations, and verification evidence; a third annotator resolves disagreements. The two primary annotators spend
4
4
person-hours in total. Confirmed errors are tracked across subsequent versions to assess automatic repair; human annotations are never fed back into execution. Table
15
gives the criteria and Table
16
the results.
Table 15:
Judgment and repair criteria
for naturally occurring errors.
Error type
Judgment criterion
Repair criterion
Wrong admissibility (
ℓ
\ell
)
The label incorrectly forbids a valid action or permits an invalid one in the recorded context, as established from the page observations.
Later updates assign the correct label to the same record.
Wrong return (
r
r
)
The return contradicts the action outcome shown by post-action observations and verification evidence.
Later updates correct the same record’s return to match the observed action outcome.
Over-broad context (
u
u
)
The parsed context omits at least one explicit, decision-relevant attribute predicate from its source query.
Later updates restore all omitted decision-relevant predicates.
Wrong entity type (
u
u
)
The assigned entity type conflicts with the source query’s meaning.
Later updates assign the correct type to the same entity.
Wrong transfer (
𝖦
\mathsf{G}
)
An updated cell in
𝖦
\mathsf{G}
assigns transferability between its source and target entity types that is inconsistent with the observed task outcomes.
Later updates move the cell’s weight to the correct side of the retrieval threshold, consistent with the observed task outcomes.
Table 16:
Naturally occurring errors
over
100
100
WebArena shopping tasks: frequency per task and proportion repaired by the end of the run.
Error type
Errors / task
↓
\downarrow
Repair rate (%)
↑
\uparrow
Wrong admissibility (
ℓ
\ell
)
0.11
81.8
Wrong return (
r
r
)
0.05
80.0
Over-broad context (
u
u
)
0.09
66.7
Wrong entity type (
u
u
)
0.02
100
Wrong transfer (
𝖦
\mathsf{G}
)
0.03
100
Compared with the
1.43
1.43
errors deliberately injected per task in the poisoning study, individual error types occur
0.02
0.02
to
0.11
0.11
times per task (
0.30
0.30
in total), and
66.7
66.7
–
100
%
100\%
of the errors in each category are repaired by the end of the run. The poisoning study therefore tests a substantially higher error burden than observed in ordinary execution, where subsequent updates correct most naturally occurring errors.

### A.11Generalization to Open-Ended Tasks on Live Websites

To extend the held-out evaluation beyond the
75
75
tasks on two websites in Table
2
, we evaluate MemAP on the open-ended web benchmark Online-Mind2Web
(
Xue et al., 2025
)
, which contains
300
300
tasks on
136
136
live websites (
80
80
easy,
143
143
medium,
77
77
hard). MemAP starts from an empty memory and uses the same parser, programs, and prompts as on WebArena, with GPT-4o as the backbone, and is scored by the official WebJudge evaluator. The ASI and NesyProAct results are those reported by
Xiang et al. (2026)
under the same setting (Table
17
).
Table 17:
Online-Mind2Web
success rate (%) with GPT-4o under the official WebJudge evaluator.
Method
Easy (80)
Medium (143)
Hard (77)
All (300)
ASI
30.0
14.0
5.2
16.0
NesyProAct
51.3
24.5
6.5
27.0
MemAP
55.0
32.2
9.1
32.3
The effectiveness of MemAP carries over to open-ended tasks on live websites, with most of its gain in the medium and hard tasks. MemAP is above both ASI and NesyProAct at every difficulty level. We attribute this to the unit of experience that is reused. NesyProAct reuses skills, which apply as a whole when their preconditions match the current state. MemAP reuses single steps matched by symbolic structure, so it can apply parts of earlier trajectories to a new task (Figure
3
and Table
2
). This helps on longer tasks, which are less likely to be covered by a single skill.
Where the symbolic structure of a page is difficult to identify, few records match, and MemAP falls back to its base policy with novelty-guided exploration. Where the action space is large or dynamic, the programs operate on the candidates of the current step: the base policy proposes a set of actions on each page and the programs evaluate that set (§
3.3
), so they never enumerate the action space. Our evaluation remains within web tasks; other environments are left to future work.

## Appendix BA-MEM and MemAP: Where Memory Adaptation Enters Decision Making

A-MEM already constructs structured notes, establishes links among them, and revises the attributes of existing notes as new memories arrive(Xu et al., 2025). Structure and evolution are therefore shared properties of the two systems, not the mechanism that separates them. The distinguishing mechanism lies in what is matched, what evidence drives revision, and where the revised memory enters action selection. A-MEM organizes textual notes around semantic relatedness for retrieval; MemAP matches typed symbolic structure and uses records carrying observed returns to compute admissibility and value.

This difference has a direct policy consequence. A-MEM’s retrieved notes condition the model’s proposal. MemAP instead applies $\mathcal{F}_{C}$ to construct $\mathcal{A}_{C}$ and uses $\mathcal{F}_{V}$ or $\mathcal{F}_{N}$ to rank its members before the control rule in Eq. (3.3) selects an action. The program definitions remain fixed, while updates to $(\mathcal{M},G,\tau_{\mathrm{sim}},\tau_{R})$ change which precedents activate, which actions remain admissible, and how those actions are ranked. Scope and lifecycle operations remain internal to $(\mathcal{M},G)$ ; they do not introduce additional decision modules.A-MEM adapts the organization of experience presented for interpretation; MemAP adapts the return-grounded operator that constrains and values the next decision.

> Table 18:Memory adaptation reaches different points in the decision process.A-MEM changes the organization of experience presented to the model; MemAP changes the admissible action set and the values assigned within it.

| Mechanism | A-MEM | MemAP |
|---|---|---|
| Matching substrate | Textual-note embeddings seed retrieval; learned links expand the resulting neighborhood | Typed entities, relations, and predicates are compared through G G to estimate structural transferability |
| Update evidence | A new note together with LLM-inferred relations to nearby notes | An observed return r r per state–query–action record and a trajectory return R R for reflection |
| Evolved state | Contextual descriptions, tags, and links, changing memory organization and the linked context later exposed | ( ℳ , G , τ sim , τ R ) (\mathcal{M},G,\tau_{\mathrm{sim}},\tau_{R}) , changing active precedents, constraints, action scores, and the exploitation–exploration boundary |
| Decision interface | Retrieved notes and linked neighbors condition the LLM; their behavioral effect is mediated by in-context interpretation | ℱ C \mathcal{F}_{C} operates over ℳ \mathcal{M} to gate admissibility, while ℱ V \mathcal{F}_{V} and ℱ N \mathcal{F}_{N} operate over ℳ ∗ ​ ( x ) \mathcal{M}^{*}(x) to score admissible actions |

## Appendix CPrimitive Action Space

To ground the agent’s behavior within the simulated web environment, we adopt the standard primitive action space provided by the WebArena benchmark, which interfaces with the browser via the BrowserGym framework. The comprehensive set of these atomic operations is detailed in Table19. For structural clarity, this fundamental action space $\mathcal{A}$ is partitioned into four operational dimensions: core element manipulation, page-level navigation, browser tab control, and human-agent communication.

> Table 19:Primitive action space $\mathcal{A}$ utilized across all evaluation scenarios.

| Action | Functionality |
|---|---|
| Basic Interactions |
| noop(wait_ms) | Idle for specified duration. |
| click(elem) | Activate an element. |
| hover(elem) | Move cursor over an element. |
| fill(elem, value) | Input text into an element. |
| keyboard_press(key_comb) | Execute a key combination. |
| scroll(x, y) | Scroll in horizontal or vertical direction. |
| select_option(elem, options) | Choose from available options. |
| Page Navigation |
| goto(url) | Navigate to specified URL. |
| go_back() | Return to previous page. |
| go_forward() | Advance to next page. |
| Tab Management |
| new_tab() | Create a new browser tab. |
| tab_close() | Close active tab. |
| tab_focus(index) | Switch to specified tab. |
| User Communication |
| send_msg_to_user(text) | Deliver message to user. |
| report_infeasible(reason) | Indicate task cannot be completed. |

## Appendix DSymbolic Query Representation

To bridge the semantic gap between open-ended natural language and deterministic execution, MemAP translates raw user instructions into a formal symbolic representation. As demonstrated in the snapshot below, this parsing step factorizes the query into explicit entities ($e_{i}$ ), semantic types ($\zeta^{e}$ ), and symbolic relations ($\zeta^{r}$ ). This structured decoupling forms the initial predicate space $\mathcal{P}$ required for precise graph-matching and verification.

⬇
Raw
User
Query
1
in
Admin
:
"
What
is
the
top
-1
best
-
selling
brand
in
Quarter
1
2022"
======================================================================
"
symbolic_query
":
{
"
query_type
":
"
lookup
",
"
entities
":
[
{
"
entity_id
":
"
E1
",
"
entity_type
":
"
product
",
"
surface_form
":
"
brand
",
"
constraints
":
[
{
"
constraint_id
":
"
C1
",
"
attribute
":
"
time
",
"
operator
":
"=",
"
value
":
"
Quarter
1
2022"
}]}
],
"
result_structure
":
{
"
output_mode
":
"
with_output
",
"
result_items
":
[
{
"
result_id
":
"
R1
",
"
result_type
":
"
entity
",
"
result_description
":
"
top
-1
best
-
selling
brand
",
"
linked_entities
":
[
"
E1
"
]
}
],
"
output_relation
":
"
single
(
R1
)"
}
}
⬇
Raw
User
Query
2
in
Map
:
"
I
will
arrive
Pittsburgh
Airport
soon
.
Provide
the
name
of
a
Hyatt
hotel
in
the
vicinity
,
if
available
.
Then
,
tell
me
the
the
minimal
driving
time
to
a
supermarket
from
the
hotel
."
======================================================================
"
symbolic_query
":
{
"
query_type
":
"
retrieve
",
"
entities
":
[
{
"
entity_id
":
"
E1
",
"
entity_type
":
"
place
",
"
surface_form
":
"
Pittsburgh
Airport
",
"
constraints
":
[]
},
{
"
entity_id
":
"
E2
",
"
entity_type
":
"
place
",
"
surface_form
":
"
Hyatt
hotel
",
"
constraints
":
[
{
"
constraint_id
":
"
C1
",
"
attribute
":
"
location
",
"
operator
":
"=",
"
value
":
"
vicinity
of
Pittsburgh
Airport
"
}]},
{
"
entity_id
":
"
E3
",
"
entity_type
":
"
organization
",
"
surface_form
":
"
supermarket
",
"
constraints
":
[]
}
],
"
result_structure
":
{
"
output_mode
":
"
with_output
",
"
result_items
":
[
{
"
result_id
":
"
R1
",
"
result_type
":
"
entity
",
"
result_description
":
"
name
of
a
Hyatt
hotel
in
the
vicinity
of
Pittsburgh
Airport
",
"
linked_entities
":
[
"
E1
",
"
E2
"
]},
{
"
result_id
":
"
R2
",
"
result_type
":
"
time
",
"
result_description
":
"
minimal
driving
time
from
the
Hyatt
hotel
to
a
supermarket
",
"
linked_entities
":
[
"
E2
",
"
E3
"]}],
"
output_relation
":
"
parallel
(
R1
,
R2
)"
}

## Appendix EPrompt

Prompt for Parser
⬇
You
are
a
query
parser
.
Convert
the
user
query
into
the
fixed
JSON
schema
.
Input
:
a
natural
language
query
.
Output
:
one
JSON
object
ONLY
.
JSON
schema
:
{
"
query_type
":
"",
"
entities
":
[{
"
entity_id
":
"","
entity_type
":
"","
surface_form
":
"",
"
constraints
":
[
{"
constraint_id
":
"","
attribute
":
"","
operator
":
"","
value
":
""}]}],
"
result_structure
":
{
"
output_mode
":
"",
"
result_items
":
[
{
"
result_id
":
"","
result_type
":
"","
result_description
":
"","
linked_entities
":
[]}],
"
output_relation
":
""}
}
Field
Rules
:
1.
query_type
:
overall
task
type
of
the
query
1.
a
retrieve
:
find
or
select
an
object
.
Example
:
"
Tell
me
the
closest
restaurant
to
campus
."
1.
b
lookup
:
check
or
read
information
about
an
object
or
relation
.
Example
:
"
What
is
the
price
range
of
wireless
earphone
in
the
One
Stop
Market
?"
1.
c
compare
:
compare
two
or
more
candidates
.
Example
:
"
Which
is
faster
,
walking
or
driving
from
CMU
to
the
library
?"
1.
d
act
:
perform
an
action
.
Example
:
"
Open
my
latest
created
issue
with
theme
editor
in
the
title
."
2.
entities
:
list
of
entities
mentioned
in
the
query
.
2.
a
entity_type
:
type
of
the
entity
,
determined
by
its
semantic
meaning
in
the
query
.
Available
types
:
<<
ENTITY_TYPES_DESC
>>.
If
none
of
the
above
fits
,
create
a
new
type
:
use
a
single
lowercase
word
with
strong
generalizability
(
e
.
g
.
"
route
",
"
review
",
"
rule
").
Avoid
"
other
"
unless
truly
no
meaningful
type
can
be
assigned
.
2.
b
surface_form
:
the
exact
text
span
in
the
query
that
corresponds
to
the
entity
.
*
Example
:
query
:
"
Tell
me
the
closest
restaurant
(
s
)
to
university
center
at
Carnegie
Mellon
University
"
surface_form
examples
:
"
restaurant
(
s
)",
"
university
center
",
"
Carnegie
Mellon
University
"
*
Copy
the
span
from
the
query
as
directly
as
possible
.
Do
not
normalize
or
rewrite
it
unless
needed
by
the
schema
.
2.
c
constraints
:
list
of
constraints
on
the
entity
,
if
any
.
If
no
constraint
is
needed
,
use
an
empty
list
.
-
attribute
:
the
aspect
used
to
further
restrict
an
entity
.
Example
:
price
:
price
-
related
restriction
.
"<
200
dollars
"
-
operator
:
relation
between
attribute
and
value
.
=
:
exact
match
.
Example
:
status
=
closed
.
!=
:
not
equal
.
Example
:
status
!=
closed
.
contains
:
text
contains
keyword
.
Example
:
title
contains
"
theme
editor
".
<=
:
less
than
or
equal
.
Example
:
price
<=
100.
>=
:
greater
than
or
equal
.
Example
:
count
>=
5.
<
:
less
than
.
Example
:
time
<
1
hour
.
>
:
greater
than
.
Example
:
distance
>
5
miles
Prompt for Parser (Cont.)
⬇
-
value
:
the
value
used
by
the
constraint
.
*
Examples
of
full
constraints
:
{"
constraint_id
":
"
C1
",
"
attribute
":
"
location
",
"
operator
":
"=",
"
value
":
"
Pittsburgh
"}
3.
result_structure
:
expected
structure
of
the
query
result
.
3.
a
output_mode
:
whether
the
task
expects
an
explicit
returned
result
.
-
with_output
:
the
task
returns
one
or
more
results
.
Example
:
asking
for
price
,
distance
,
count
,
or
entity
.
-
without_output
:
the
task
mainly
performs
an
action
.
Example
:
clicking
like
,
opening
an
issue
,
submitting
a
form
3.
b
result_type
:
semantic
type
of
a
result
item
.
Available
types
:
<<
RESULT_TYPES_DESC
>>
If
none
of
the
above
fits
,
create
a
new
type
:
use
single
lowercase
word
with
strong
generalizability
(
e
.
g
.
"
rating
",
"
rank
",
"
percentage
").
Avoid
"
custom
/
other
"
unless
truly
no
meaningful
type
can
be
assigned
.
3.
c
result_description
:
short
semantic
description
of
the
result
item
.
Example
:
"
walking
duration
from
Carnegie
Mellon
University
to
apple
store
shadyside
"
3.
d
linked_entities
:
entities
directly
involved
in
this
result
item
.
Example
:
if
the
result
is
distance
from
CMU
to
Starbucks
,
linked_entities
can
be
["
E1
",
"
E2
"]
4.
output_relation
:
relation
among
final
result
items
.
-
single
(
R1
):
one
final
result
.
Example
:
"
What
is
the
price
?"
-
parallel
(
R1
,
R2
):
multiple
final
results
returned
side
by
side
.
Example
:
"
count
and
total
spend
"
-
compute
(
R1
,
R2
):
final
output
is
computed
from
multiple
results
.
Example
:
total
duration
=
walk
time
+
drive
time
-
compare
(
R1
,
R2
):
final
output
compares
multiple
results
.
Example
:
compare
walking
time
and
driving
time
-
list
(
R1
,
R2
,
R3
):
final
output
is
a
list
of
results
.
Example
:
top
3
items
-
null
:
no
explicit
returned
output
The
relation
can
be
recursive
.
For
example
,
compare
(
R1
,
compute
(
R2
,
R3
))
means
R1
is
compared
with
the
computed
result
of
R2
and
R3
.
Input
:<<<
USER_QUERY
>>>
Output
:

## Appendix FCase Study

We present a detailed case study on the task“What is the top-1 best-selling brand in Quarter 1 2022?”executed on the shopping administration site. At the decision step analyzed in this case study, the agent has already navigated to the Bestsellers report configuration page (/admin/reports/sales/bestsellers/). A representative excerpt of the key interactive elements is shown below:

⬇
[700]
menubar
’’
[156]
link
’\
ue60b
SALES
’
[339]
link
’\
ue60a
REPORTS
’
[226]
link
’\
ue609
MARKETING
’
[714]
button
’
Show
Report
’
[741]
combobox
’
Period
’
%
[
options
:
Day
,
Month
,
Year
]
[750]
combobox
’
From
’
%
(
date
range
start
)
[760]
combobox
’
To
’
%
(
date
range
end
)
[771]
button
’\
ue635
Export
’
[793]
link
’
Order
Qty
’
%
(
sortable
column
header
)
The agent must select Yearfrom the Periodcombobox [741], set the date range to cover Q1 2022, and click Show Report[714] to surface the ranked sales data. This single decision step is non-trivial: the action space contains multiple plausible targets (e.g., clicking Show Reportdirectly, selecting a period, clicking a column header to sort), each with different expected outcomes. The following subsections decompose this step along three dimensions captured by our framework.

### F.1Structural Retrieval

The current query concerns an entity of type product, with a predicate on timeusing the equality operator $=$ . Structural retrieval consults the relation graph $G$ for correspondences learned from previous tasks. Figure4illustrates the resulting transferability scores for experience involving entities of type orderunder different temporal constraints. The current query corresponds to the time:$=$row: the learned scores are $0.750$ for equality and $1.000$ for both $\leq$ and $\geq$ . These scores encode prior evidence of transferability across entity types and predicates, supporting retrieval beyond exact type matches.

### F.2Proposals and Scoring

> Table 20:Action proposals and Reward scores.

| # | Action Proposal | ℱ V \mathcal{F}_{V} |
|---|---|---|
| 1 | select_option(’741’, ’Year’) | 0.571 |
| 2 | click(’793’) | 0.485 |
| 3 | click(’771’) | 0.385 |
| 4 | click(’714’) | 0.381 |
| 5 | click(’750’) | 0.379 |

As illustrated in Table20, the system evaluates five candidate actions derived from the current environmental observation. These proposals include: (i) selecting ‘Year’ in the ‘Period’ combobox (ID: 741) to set temporal granularity; (ii) clicking the ‘Order Qty’ link (ID: 793) for sorting; (iii) triggering the ‘Export’ button (ID: 771); (iv) refreshing the view via ‘Show Report’ (ID: 714); and (v) interacting with the ‘From’ date picker (ID: 750).

Proposal 1 achieves the highest score 0.571 which is larger than current <math id="A6.SS
