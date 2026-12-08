# 原文存档｜Rethinking Agent Skill Orchestration: Do we Need to Compile Skills Before Each Execution?

> 来源：arXiv　｜　日期：2026-12-04
> 原文链接：https://arxiv.org/abs/2612.07398
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起、References 前止），供与中文译文对照。

---

# Rethinking Agent Skill Orchestration: Do we Need to Compile Skills Before Each Execution?

## Abstract

As agent skills become widely adopted, the prevailing practice is to retrieve relevant skills for each task and orchestrate them on the fly. When an agent repeatedly solves tasks of the same type, however, recompilng skills for every instance incurs extra LLM calls and latency, and discards the memory accumulated in earlier executions. Prior work compiles skills into dependency graphs or induces reusable skills from trajectories offline, yet still leaves orchestration to test time, performed anew for each task. We observe that successful executions of the same task type follow a highly consistent composition, so composition can be done once, at induction time. Building on this observation, we propose SkillRSI, which compiles an agent’s skill-guided trajectories into one prefab per task type, pairing a slotted, task-level procedure with rules verified against the trajectories. At test time, the agent only selects the matching prefab and fills in its slots. Recompiling prefab-guided trajectories forms a feedback loop for skill-level recursive self-improvement without updating the backbone model. On ALFWorld, ScienceWorld, WebShop and MedCalc-Bench, SkillRSI outperforms existing methods in all evaluation settings with DeepSeek-V3.2, while taking fewer interaction steps than the strongest baseline. Prefabs compiled by a stronger model can also be reused directly by a smaller one, demonstrating cross-model distillation and the benefit of amortizing skill composition across executions.

### 1 introduction

[图注] Figure 1: Skill-augmented trajectories share their structure within a task type.

Agent skills have been widely applied when solving complex tasks in interactive environments  ( Wang et al., 2023 ; Wang et al., 2024 ; Anthropic, 2025 ) . A skill packages procedural knowledge, such as how to operate a tool or how to complete a recurring subtask, into a reusable unit that the agent loads when it is needed. As the containing of skill library grows to hundreds of thousands of skills  ( Liang et al., 2026 ) , existing works treat using of skill as an orchestration problem that will arise immediately for every task. Before execution, agent will retrieve candidate skills from the library, select the relevant ones and compile them into some specific forms for the task. Recent methods make this orchestration increasingly elaborate. GraSP compiles the retrieved skills into a dependency graph and repairs it during execution  ( Xia et al., 2026b ) , Graph-of-Skills and HiSkill retrieve dependency-aware subgraphs of a skill graph  ( Liu et al., 2026a ; Hao et al., 2026 ) , and other methods decode a skill sequence or synthesize a new skill for each test task  ( Zhao et al., 2026 ; Wang et al., 2026a ) .

The orchestration of each task is costly when an agent faces many instances of the same kind of task. Every execution needs retrieval, selection and compiling with additional LLM calls and end-to-end latency, although some orchestrations of earlier instances can be reused. The benefit brought by this process is also limited. When skills are evaluated in realistic settings, their gains degrade consistently and approach the no-skill baseline in the most challenging scenarios  ( Liu et al., 2026b ) . Skills written to transfer across tasks provide too little guidance for any specific task, while skills tailored to one task fail to transfer  ( Zhang et al., 2026a ) . The agent therefore repeats similar orchestration steps for every task, and the experience gained in each execution is discarded once the task ends.

We argue that for recurring task types this orchestration does not need to be repeated. Our key observation is that the trajectories of a skill-augmented agent are highly structured within a task type. The left panel of Figure  1 compares each trajectory with its nearest neighbour. Neighbours of the same task type are far more similar than neighbours of other task types, and most same-type pairs exceed a cosine similarity of 0.9. The right panel shows where this similarity comes from. Four successful trajectories of one same task type differ in their exploratory detours and invalid attempts, yet they share one ordered sequence of successful state-changing actions. The composition that test-time orchestration rediscovers for every instance is therefore a property of the task type rather than of the individual task, and it can be extracted once from past executions and reused for all future instances of that type.

Building on this observation, we propose SkillRSI, which moves skill orchestration before test executions. SkillRSI collects the trajectories that a skill-augmented agent produces and groups them by task type. For each type, it reduces the successful trajectories to their state-changing actions, induces a procedure whose task-specific arguments become named slots, and keeps the candidate that best covers the observed action sequences. It then attaches rules that separate successful from failed trajectories, and keeps a rule only when the recorded outcomes support it. The result is a prefab, a task-level procedure that is assembled once and installed as is for every new instance. At test time, SkillRSI routes the task to its type from the task description, fills the slots of the matching prefab with the entities of the task, and hands the prefab to an unmodified ReAct agent  ( Yao et al., 2022b ) . No skill retrieval, graph construction or repair takes place during execution, and the whole library remains a flat table with one prefab per task type. Because a prefab is plain text, a prefab compiled by one model can be executed directly by another.

We evaluate SkillRSI on ALFWorld, ScienceWorld, WebShop and MedCalc-Bench  ( Shridhar et al., 2020 ; Wang et al., 2022 ; Yao et al., 2022a ; Khandekar et al., 2024 ) with DeepSeek-V3.2  ( Liu et al., 2025 ) , Qwen3-235B and Qwen3-8B  ( Yang et al., 2025 ) as backbones. Our contributions are summarized as follows.

- • 
 
 We identify a redundancy in skill-based agents. Per-task orchestration recomputes a composition that is largely shared by all successful trajectories of a task type, and we verify this structure empirically.

We identify a redundancy in skill-based agents. Per-task orchestration recomputes a composition that is largely shared by all successful trajectories of a task type, and we verify this structure empirically.

- • 
 
 We propose SkillRSI, which compiles skill-augmented trajectories into one prefab per task type and reduces test-time orchestration to selecting a prefab and filling its slots.

We propose SkillRSI, which compiles skill-augmented trajectories into one prefab per task type and reduces test-time orchestration to selecting a prefab and filling its slots.

- • 
 
 SkillRSI outperforms existing skill-based methods in almost all evaluation settings with DeepSeek-V3.2 and takes fewer interaction steps than the strongest baseline on three of the four benchmarks.

SkillRSI outperforms existing skill-based methods in almost all evaluation settings with DeepSeek-V3.2 and takes fewer interaction steps than the strongest baseline on three of the four benchmarks.

- • 
 
 Prefabs compiled by a stronger model can be reused directly by a smaller one, and controlled ablations show that the gains come mainly from selecting the right prefab, whereas test-time composition, search and repair add little.

Prefabs compiled by a stronger model can be reused directly by a smaller one, and controlled ablations show that the gains come mainly from selecting the right prefab, whereas test-time composition, search and repair add little.

### 2 Related Work

Skill libraries let agents reuse procedural knowledge, but most treat composing skills for a task as a problem solved at test time: skills are retrieved and assembled on the fly through dependency graphs  ( Xia et al., 2026b ; Liu et al., 2026a ; Hao et al., 2026 ) , decoded skill sequences or freshly synthesized skills  ( Zhao et al., 2026 ; Wang et al., 2026a ) , or progressive disclosure from a large repository  ( Anthropic, 2025 ; Liang et al., 2026 ) . Even methods that induce skills offline from past trajectories  ( Wang et al., 2023 ; Wang et al., 2025 ; Zheng et al., 2025 ; Wang et al., 2024 ) still leave their composition to test time. SkillRSI instead shows that, within a task type, successful compositions agree closely enough to be fixed once and reused, removing per-task retrieval and assembly.

A growing body of controlled studies finds that skill gains are smaller and less reliable than method papers suggest: curated skills help but self-generated ones often do not  ( Li et al., 2026a ) , retrieval precision collapses as the library grows  ( Jiang et al., 2026c ; Li, 2026 ) , and length-matched placebos reproduce much of the measured gain  ( Huang, 2026 ; Yang and Ding, 2026 ) . We adopt the same placebo control and show that SkillRSI’s gain survives it and comes from selecting the right task-level composition rather than from prompt format.

SkillRSI’s prefabs are a form of procedural memory  ( Sumers et al., 2023 ) , related to verbal reflections  ( Shinn et al., 2023 ) , distilled insights  ( Zhao et al., 2024 ; Fu et al., 2024 ) , and evolving playbooks  ( Zhang et al., 2026b ) , but stored once per task type rather than per task or per trajectory. This connects to a broader line questioning elaborate test-time machinery, where simpler equal-budget baselines often match complex orchestration  ( Xia et al., 2024 ; Jwalapuram et al., 2026 ; Tran and Kiela, 2026 ) . Appendix  A gives an extended discussion of each line and its relation to our findings.

### 3 Preliminary

##### Agent skills.

Agent skills  ( Anthropic, 2025 ; Xu and Yan, 2026 ) package procedural knowledge into modular, file-based units that a general-purpose LLM agent loads on demand. A skill s i = ( m i , b i , ℛ i ) s\_{i}=(m\_{i},b\_{i},\mathcal{R}\_{i}) consists of lightweight metadata m i m\_{i} that states its name and when to use it, an instruction body b i b\_{i} such as a SKILL.md file, and optional resources ℛ i \mathcal{R}\_{i} such as scripts, templates and reference documents. Given a skill library 𝒮 = { s i } i = 1 N \mathcal{S}=\{s\_{i}\}\_{i=1}^{N} , skills are consumed through progressive disclosure . The initial context contains only the query and the metadata, c 1 = [ q ; m 1 , … , m N ] c^{1}=[q;m\_{1},\ldots,m\_{N}] , and the agent decides at run time which skill to load. A trajectory τ = ( c 1 , a 1 , e 1 , … , c T , a T ) \tau=(c^{1},a^{1},e^{1},\ldots,c^{T},a^{T}) then unrolls as

where ⊕ \oplus denotes context concatenation and Env ⁡ ( ⋅ ) \mathrm{Env}(\cdot) returns the observation of a tool or environment action. Skills can be written by hand or learned from agent experience  ( Wang et al., 2023 ; Zhao et al., 2024 ; Xia et al., 2026a ) , yet their benefit depends on quality and selection  ( Li et al., 2026a ) .

[图注] Figure 2: Three paradigms of skill-based LLM agents. (a) Agent skills expose only skill metadata in context and load instructions or resources on demand. (b) Skill orchestration organizes skills into a typed graph, retrieves a task-relevant subgraph for every query and executes it in dependency order. (c) Trajectory reuse abstracts successful and failed trajectories into consolidated knowledge, such as skill patches or error schemata, and selects the relevant part for every new query.

##### Skill orchestration.

Skill orchestration methods  ( Li et al., 2026b ; Hao et al., 2026 ; Xia et al., 2026b ; Liu et al., 2026a ) organize the library into a skill graph 𝒢 = ( 𝒱 , ℰ ) \mathcal{G}=(\mathcal{V},\mathcal{E}) , whose nodes are skills and whose typed edges encode relations such as prerequisite, data flow and co-occurrence, as shown in Figure  2 (b). Given a query q q , the agent retrieves a task-relevant subgraph, orders it and executes the skills accordingly,

where Order ⁡ ( ⋅ ) \mathrm{Order}(\cdot) is typically a topological sort and v k v\_{k} is the currently active skill. These methods differ in how the graph is built and adapted, but all of them recompute Retrieve \mathrm{Retrieve} and Order \mathrm{Order} for every query.

##### Trajectory reuse.

Another line treats historical trajectories as a source of transferable knowledge  ( Shinn et al., 2023 ; Zhao et al., 2024 ; Wang et al., 2024 ; Yu et al., 2025 ) . Given trajectories 𝒯 = { τ j } j = 1 M \mathcal{T}=\{\tau\_{j}\}\_{j=1}^{M} with outcomes r ⁡ ( τ j ) ∈ [ 0 , 1 ] r(\tau\_{j})\in[0,1] , these methods abstract lessons from individual trajectories, consolidate them into a knowledge store 𝒦 \mathcal{K} and select the relevant part for each query, as shown in Figure  2 (c),

In both paradigms, the pieces that serve a query are assembled for that query at test time, and the composition that the agent actually realized on a task type is never stored as a unit. SkillRSI stores exactly this composition, once for each task type.

### 4 SkillRSI

SkillRSI moves skill orchestration from test time to before test time. Figure  3 gives an overview. Given training tasks with task types, SkillRSI first runs a skill-augmented agent and extracts from each trajectory the composition of actions that the agent actually realized (§ 4.1 ). Before any test task is seen, it then compiles the trajectories of each task type into a prefab, a slotted task-level procedure accompanied by verified rules and interface statistics, and stores all prefabs in a flat table (§ 4.2 ). At test time, the agent selects the prefab of the predicted task type, fills its slots and executes it without any further retrieval or composition (§ 4.3 ).

#### 4.1 Skill-Augmented Trajectory Extraction

[图注] Figure 3: Overview of SkillRSI. Left. A skill-augmented agent solves training tasks, and each trajectory is reduced to an execution backbone of state-changing actions. Middle. The backbones of one task type are compiled into a prefab that pairs a slotted procedure with outcome-verified rules, interface priors and an optional exemplar. Right. At test time, a router selects one prefab, its slots are bound from the task description, and an unmodified ReAct agent executes it.

##### Collecting trajectories.

Let 𝒟 = { ( q j , y j ) } j = 1 M \mathcal{D}=\{(q\_{j},y\_{j})\}\_{j=1}^{M} be a set of training tasks, where q j q\_{j} is the task description visible to the agent and y j ∈ 𝒴 y\_{j}\in\mathcal{Y} is its task type. The task type is used only for compilation. It is read from benchmark metadata in our main experiments, and Appendix  C.3 shows that clusters of the task descriptions perform comparably. We run the skill-augmented agent of Eq. ( 1 ) on every training task and record its trajectory τ j \tau\_{j} together with the normalized outcome r j = r ⁡ ( τ j ) ∈ [ 0 , 1 ] r\_{j}=r(\tau\_{j})\in[0,1] returned by the environment. A trajectory is successful when r j ≥ γ r\_{j}\geq\gamma . When the number of successful trajectories for a certain task type is insufficient, additional rollouts are sampled on its failed tasks and only newly verified successes are added. The pool 𝒯 y = { τ j ∣ y j = y } \mathcal{T}\_{y}=\{\tau\_{j}\mid y\_{j}=y\} keeps both successes and failures, ensuring that information can be obtained from both sides.

##### Execution backbones.

A skill-augmented trajectory mixes steps that load skills, steps that inspect the environment or fail, and steps that change the state of the environment. Only the last kind records the composition that the agent realized after reading its skills, so we reduce every trajectory to an execution backbone . Let 𝒜 c \mathcal{A}\_{\mathrm{c} } be the set of state-changing action types and 𝒜 n \mathcal{A}\_{\mathrm{n} } the set of navigation action types of an environment, both read from its action grammar. A step a t a^{t} is kept if it is valid and a t ∈ 𝒜 c a^{t}\in\mathcal{A}\_{\mathrm{c} } , or if it is a valid navigation action followed within four steps by a kept state-changing action. Every maximal run of dropped steps is replaced by a single explore marker, adjacent duplicates are merged, and trailing markers are removed. We write β ⁡ ( τ ) \beta(\tau) for the resulting backbone and v ⁡ ( ⋅ ) v(\cdot) for the sequence of action types of a backbone or a procedure, and v c ​ ( τ ) v\_{\mathrm{c} }(\tau) for the sequence of valid state-changing action types of a trajectory. Skill-loading steps never enter β ⁡ ( τ ) \beta(\tau) , so the knowledge contributed by the loaded skills appears in the backbone only through the actions it caused.

##### Consistency within a task type.

The successful trajectories of one task type are highly consistent, which is the observation behind Figure  1 . We quantify it by the agreement

where 𝒯 y + ⊆ 𝒯 y \mathcal{T}^{+}\_{y}\subseteq\mathcal{T}\_{y} is the set of successful trajectories of type y y and LCS \mathrm{LCS} is the longest common subsequence. A high agreement means that the successful trajectories of a task type follow one ordered composition, which a single procedure can express.

#### 4.2 Prefab Compilation

For every task type y y , SkillRSI compiles its trajectories into a prefab

where P y P\_{y} is a slotted procedure, 𝒰 y \mathcal{U}\_{y} a set of verified rules, Π y \Pi\_{y} a set of interface statistics and X y X\_{y} an optional exemplar. All prefabs form a flat table ℒ = { ( y , 𝒫 y ) } y ∈ 𝒴 \mathcal{L}=\{(y,\mathcal{P}\_{y})\}\_{y\in\mathcal{Y} } with one entry per task type and no edges between entries.

##### Procedure compilation.

From the backbones of 𝒯 y + \mathcal{T}^{+}\_{y} we take a set ℬ y \mathcal{B}\_{y} of multi distinct backbones, preferring those with the fewest state-changing actions so that detours which happened to succeed do not enter the procedure. An LLM receives these backbones and the action grammar and writes a numbered procedure with a maximum number of steps. Each step is one action in the exact syntax observed in the backbones, arguments that vary across backbones become named slots such as {target} , and a repeated action becomes one step with an observable stopping condition. The LLM writes three candidates, one greedy and two sampled, and we keep the candidate that best covers the observed compositions,

This mechanical selection penalizes a candidate that omits an observed phase or invents actions that no successful trajectory took.

##### Outcome-verified rules.

A procedure describes the common path but not the conditions that separate success from failure. Then a proposer agent reads balanced samples of successful and failed trajectories of type y y , together with aggregate statistics of both groups, and writes some imperative rules that are checkable from actions and observations. A separate judge labels a larger balanced sample of trajectories as following, violating or not applicable for each rule. With n u + n\_{u}^{+} and n u − n\_{u}^{-} the numbers of trajectories that follow and violate rule u u and r ¯ u + \bar{r}\_{u}^{+} and r ¯ u − \bar{r}\_{u}^{-} their mean outcomes, the rule is kept only if

Rules proposed for the whole benchmark are verified in the same way and shared by all prefabs.

##### Interface statistics and exemplar.

Π y \Pi\_{y} records, where the environment exposes locations, where successful trajectories of type y y found the objects they used and, for environments with an explicit terminal action, how many steps successful trajectories took before issuing it. The step statistic is added to the prefab only when at least a quarter of the failed trajectories exhausted the step budget without terminating. A prefab whose procedure is weakly supported, with insufficient number of successful trajectories or a coverage below threshold in Eq. ( 6 ), additionally carries as X y X\_{y} the backbone of the successful training task of type y y whose description is most similar to the test task.

##### Verified refinement.

The trajectories of the agent can miss a step that the agent never discovered. For task types whose prefab still leaves failures on training tasks, SkillRSI therefore proposes revised procedures from the failed trajectories and the gold labels of the same training tasks. Each candidate is executed by the agent on held-out training tasks of the type, and it replaces the current procedure only if its verified reward is strictly higher. For the few types whose training trajectories almost never succeed, the procedure is written from the gold labels directly and verified in the same way. The refinement touches only training tasks and happens once, before any test task is seen.

#### 4.3 Inference with Prefabs

##### Prefab selection.

At test time the task type is unknown. SkillRSI fits a router g g on the training pairs ( q j , y j ) (q\_{j},y\_{j}) as a TF-IDF centroid classifier over the task descriptions, and selects the prefab of the predicted type y ^ = g ⁡ ( q ) \hat{y}=g(q) .

##### Slot binding.

The slots of P y ^ P\_{\hat{y} } are filled by a single LLM call that reads the task description and the role description of every slot. A value is accepted only if it is a span of at most four words copied verbatim from q q . Otherwise the slot keeps its role description and the agent resolves it during execution. We write 𝒫 y ^ ​ ( q ) \mathcal{P}\_{\hat{y} }(q) for the rendered prefab, which contains the bound procedure, the rules of 𝒰 y ^ \mathcal{U}\_{\hat{y} } and the shared rules, the statistics of Π y ^ \Pi\_{\hat{y} } and the exemplar when present.

##### Execution.

The rendered prefab is placed in the initial context and an unmodified ReAct agent  ( Yao et al., 2022b ) acts as usual,

Compared with Eq. ( 1 ), no skill is loaded during execution. Compared with Eq. ( 2 ) and Eq. ( 3 ), the per-query Retrieve \mathrm{Retrieve} , Order \mathrm{Order} and Select \mathrm{Select} are replaced by one classification and one slot-binding call, and no graph is traversed or repaired. The procedure guides rather than constrains the agent, which still reads every observation and may deviate when the environment requires it.

### 5 Experiments

#### 5.1 Experimental Setup

##### Benchmarks.

We use ALFWorld  ( Shridhar et al., 2020 ) for household manipulation, ScienceWorld  ( Wang et al., 2022 ) for science experiments, WebShop  ( Yao et al., 2022a ) for product search and MedCalc-Bench  ( Khandekar et al., 2024 ) for clinical calculation, which differ in action space, horizon and reliance on external knowledge. We report the official seen and unseen splits of ALFWorld and ScienceWorld and the official test splits of WebShop and MedCalc-Bench. The score R is the success rate on ALFWorld, the average reward on ScienceWorld and WebShop, and the accuracy on MedCalc-Bench, all scaled to 100. S is the average number of interaction steps. Prefabs are compiled from the training splits only.

##### Baselines.

We compare with three groups of methods. ReAct  ( Yao et al., 2022b ) acts without external knowledge. Reflexion  ( Shinn et al., 2023 ) and ExpeL  ( Zhao et al., 2024 ) reuse experience through verbal reflections and extracted insights. ReAct+Skills appends skill documents retrieved from the SkillNet repository to the ReAct context, SkillNet  ( Liang et al., 2026 ) runs its released pipeline that retrieves skills and synthesizes a controller for each task, and GraSP  ( Xia et al., 2026b ) compiles the retrieved skills into a per-task dependency graph with verification and local repair.

##### Implementation.

We use DeepSeek-V3.2  ( Liu et al., 2025 ) , Qwen3-235B and Qwen3-8B  ( Yang et al., 2025 ) as backbones. Unless stated otherwise, the same model collects trajectories, compiles prefabs and executes them. Skill-augmented trajectories are collected by running ReAct+Skills on the training instances. All methods share the environment harness, the decoding temperature of zero and a budget of 30 interaction steps. Analyses in § 5.5 and § 5.6 use DeepSeek-V3.2 on selection pools drawn from the training distribution and disjoint from the mining instances, where the run-to-run spread is very low on ALFWorld, ScienceWorld, WebShop and MedCalc-Bench(Appendix  C.11 ).

#### 5.2 Main Results

[图注] Table 1: Performance comparison across ALFWorld, WebShop, ScienceWorld, and MedCalc-Bench using different backbone models.

Table  1 reports the results. SkillRSI achieves the best score in almost all settings. Averaged over the six settings, it scores 85.3, 83.3 and 72.3 with DeepSeek-V3.2, Qwen3-235B and Qwen3-8B, which exceeds the strongest baseline of each backbone by 8.9, 14.0 and 18.2 points and ReAct by 21.6, 31.7 and 35.1 points. The largest margins appear on WebShop and ALFWorld, where the tasks of one type share a long and stable composition. The only exception is the unseen split of ScienceWorld with DeepSeek-V3.2, where GraSP scores 81.3 against 79.4.

Per-task orchestration is inconsistent across benchmarks. SkillNet is the strongest baseline on ALFWorld with DeepSeek-V3.2 but trails ReAct+Skills by 8.7 points on ScienceWorld seen, GraSP is strong on ScienceWorld but falls to 78.7 on MedCalc-Bench, and ReAct+Skills scores below plain ReAct on ALFWorld with DeepSeek-V3.2 and Qwen3-8B. SkillRSI ranks first or second in every setting, because a prefab carries the composition that worked for the task type instead of a composition assembled from generic skills for each task.

Prefabs also shorten execution. SkillRSI takes fewer steps than the strongest baseline of the same setting in 12 of the 18 settings, and 9% fewer steps on average. On ALFWorld the reduction ranges from 16% to 32%. At test time, SkillRSI adds one routing decision and one slot-binding call to a ReAct episode, whereas SkillNet and GraSP retrieve skills and synthesize a controller or a dependency graph for every task.

#### 5.3 Comparison with Other Trajectory Reuse Methods

We compare SkillRSI with GraSP  ( Xia et al., 2026b ) , SkillWeaver  ( Zheng et al., 2025 ) , APC  ( Zhang et al., 2026c ) ,
and AWM  ( Wang et al., 2024 ) . All five methods build their reusable artifacts from the same collected skill-augmented trajectories and use DeepSeek-V3.2 as the backbone.

GraSP uses trajectory-derived experience memory to retrieve skills
and compile a task-specific dependency graph on the fly. SkillWeaver synthesizes reusable executable skill APIs, while AWM induces workflow subroutines that guide subsequent actions. APC extracts reusable plan templates and adapts them to the current task context. SkillRSI compiles the skill-induced action composition across trajectories of each task type into one slotted prefab, reducing test-time orchestration.

Table  2 shows that SkillRSI achieves the
highest reward in five of the six settings. Averaged over all six
settings, its reward exceeds the strongest baseline, SkillWeaver, by 3.6 points. These results demonstrate the effectiveness of compiling shared trajectory evidence into task-type-level prefabs.

[图注] Table 2: Comparison with trajectory reuse methods under a shared-trajectory protocol.

#### 5.4 Reusing Prefabs across Models and Trajectory Sources

[图注] Figure 4: Reusability of prefabs. (a) Score of prefabs compiled by DeepSeek-V3.2 minus the score of prefabs compiled by the executing model itself. (b) Score of prefabs compiled from skill-augmented trajectories minus the score of prefabs compiled from plain ReAct trajectories.

A prefab compiled by a strong model transfers to smaller models. Because a prefab is plain text, we give the prefabs compiled by DeepSeek-V3.2 to the two Qwen3 models without any change. Figure  4 (a) shows that Qwen3-8B improves in five of six settings, by 3.4 points on average and by 11.9 points on ALFWorld unseen, which exceeds what it achieves with prefabs compiled from its own trajectories. Qwen3-235B, whose own prefabs are already strong, changes by − - 0.5 points on average.

Skill-augmented trajectories exhibit more pronounced performance improvements for weaker models. Figure  4 (b) compares prefabs compiled from the trajectories of ReAct+Skills with prefabs compiled from plain ReAct. For Qwen3-8B, skill-augmented trajectories improve almost all settings and the average by 3.2 points, with 10.5 points on ALFWorld unseen. For DeepSeek-V3.2 the two sources differ by 0.1 points on average. Skills help most when the model cannot discover the right composition on its own, and SkillRSI turns this help into a prefab that no longer needs the skills at test time.

#### 5.5 Where Does the Gain Come from?

[图注] Figure 5: Content against form on the selection pools. The placebo matches the length, headings and numbered steps of a prefab but contains no information about the environment. † \dagger ReAct on MedCalc-Bench is measured on a separate held-out pool.

[图注] Table 3: Removing or replacing one component of the full prefab on the selection pools.
Each column reports reward / average environment steps after the named change.

The gain comes from what a prefab says, not from its format. We replace the prefab with a placebo of the same length, heading structure and number of steps, whose steps give generic advice such as reading the task carefully. Figure  5 shows that the placebo changes ReAct by + + 2.2, + + 4.2 and − - 6.8 points on ALFWorld, ScienceWorld and WebShop, while the induced procedure alone exceeds the placebo by 20.6, 10.0, 26.3 and 12.2 points on the four benchmarks. The format is thus a small and inconsistent effect, and it even hurts on WebShop, where the real procedure must first recover this loss.

Selecting the right prefab matters more than any text inside it. Table  3 removes or replaces one component at a time. Routing a task to the prefab of another type costs 16.7 and 12.8 points, and serving one global prefab to all types costs 15.5 points on ScienceWorld, where the types differ most. Both losses exceed the combined effect of removing the procedure, the interface priors, the exemplar and the rules. Within the prefab, the procedure and its order matter. Shuffling the steps costs as much as removing them on ScienceWorld, so the prefab conveys an ordered composition rather than a bag of useful actions. Interface priors help where objects must be searched for, as in ALFWorld. The exemplar is attached to only 0 of 180 and 4 of 94 instances, and removing the verified rules changes the score within the run-to-run spread, so neither is a source of the gain.

#### 5.6 Scaling the Flat Table

[图注] Figure 6: Size of the prefab table. Types are removed from the table while the evaluation set is fixed, so tasks of a removed type borrow another prefab. Zero prefabs is ReAct and one prefab is a single global prefab.

Graph-based methods motivate their structure by the difficulty of large skill sets. We therefore remove task types from the table while keeping the evaluation set fixed, so that tasks of a removed type must borrow the prefab of another type. The flat table does not degrade as it grows. Figure  6 shows that the score rises with the number of prefabs, with dips of at most 1.7 points, and peaks with the full table on both benchmarks. On ScienceWorld, whose 24 types differ widely, a single global prefab is no better than ReAct, and the full table adds 15.4 points on top of it. On ALFWorld, whose six types share one skeleton, a single prefab already recovers most of the gain, yet the full table still adds 5.6 points.

#### 5.7 Iterating on Prefab-Augmented Trajectories

We replay the compiled prefabs on the training instances and compile a second round of prefabs from these prefab-augmented trajectories. On ScienceWorld with DeepSeek-V3.2, the second round raises the score from 86.3 to 89.0 on the seen split and from 79.4 to 84.4 on the unseen split. As shown in Figure  7 , the second round either refines the existing procedure or replaces it when the original composition is wrong.

### 6 Conclusion

This paper questions a default of skill-based agents, namely that skills must be retrieved and orchestrated anew for every task. We observed that the trajectories of a skill-augmented agent share one composition within a task type, and we proposed SkillRSI, which compiles these trajectories once into a prefab for each task type and reduces test-time orchestration to selecting a prefab and filling its slots. Across four benchmarks and three backbones, SkillRSI achieves the best score in 17 of 18 settings with fewer interaction steps in most of them, its prefabs transfer from a strong model to a small one, and controlled analyses attribute the gain to selecting the right prefab rather than to the format of the prompt or to the machinery around it. SkillRSI relies on recurring task types whose successful executions agree on one composition. When a type mixes incompatible procedures, or when a long horizon branches in ways that no single procedure covers, per-task orchestration may still earn its cost, and identifying this regime from training trajectories alone is a natural direction for future work.

### Use of Large Language Models

Large language models (LLMs) were used to assist with manuscript preparation, primarily for language polishing, grammatical correction, and improving the clarity and readability of the text. All scientific content, including the research design, methodology, experiments, analysis, and conclusions, was developed and verified by the authors. The authors reviewed and revised all LLM-assisted content and take full responsibility for the final manuscript.