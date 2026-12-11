# 原文存档｜WebLinker: State-Transition Graph Guided Trajectory Synthesis for Autonomous Web Agents

> 来源：arXiv:2612.13085v1（cs.AI）　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.13085
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Large Language Models (LLMs) have advanced the capabilities of Web Agents to handle complex tasks. However, acquiring high-quality scalable trajectory data remains a critical bottleneck for training these agents in dynamic web environments. Conventional human annotation is resource-intensive and inconsistent, while existing synthetic approaches suffer from task hallucination and noisy, stuck trajectories. To address these challenges, we propose WebLinker, a framework mirroring the human cognitive process of Discovery, Trial-and-Error, and Mastery. Specifically, (1) we first construct a skeletal State-Transition Graph by exploring the website to discover its main structure. (2) An experience-augmented loop is then employed to densify the graph through iterative trial-and-error. (3) To master web tasks, a Semantic Walker navigates the graph to sample long-horizon, complex trajectories. By generating instructions from observed interactions, WebLinker delivers highly executable supervision while substantially reducing task hallucination and trajectory noise. Strong empirical results on the WebArena and Mind2Web benchmarks demonstrate the importance of executability and logical coherence in synthetic supervision. The code is released at https://github.com/QMMMS/WebLinker.
1State Key Laboratory of Blockchain and Data Security, Zhejiang University
2Innovation and Management Center, School of Software Technology(Ningbo), Zhejiang University
3Ant Group
{qinmaosheng,wanghaobo}@zju.edu.cn, chenjinglei.cjl@mybank.cn
Introduction
Automated agents powered by Large Language Models (LLMs) have demonstrated remarkable potential in autonomously completing complex web tasks (Fang et al. 2025; Agashe et al. 2025; Li et al. 2025; Yang et al. 2025). Achieving high-level autonomy depends on three core capabilities: accurate intent understanding, strategic long-horizon planning, and precise action execution. Consequently, the development of robust web agents is critically dependent on the availability of high-quality, multi-step interaction trajectories that can serve as effective training supervision (Sun et al. 2025a; Wang et al. 2025; Zheng et al. 2024a).

Figure 1: The motivation of WebLinker. As humans master unfamiliar environment from exploration, trial-and-error to map-based navigation, our framework mirrors this cognitive process by progressively constructs and densifies a State-Transition Graph, utilizing it as a structured memory to sample trajectories.
However, acquiring large-scale, high-quality web trajectories remains a persistent bottleneck. Manual collection is inherently labor-intensive, costly, and difficult to scale due to the dynamic and diverse web interfaces (Gu et al. 2025; Qin et al. 2025; Li et al. 2024). Recent research has shifted towards synthetic data generation and also faces fundamental limitations: (1) Existing graph-based modeling predominantly treats UI state graphs merely as online execution tools or offline retrieval aids (Wu et al. 2024; Guan et al. 2025). However, this under-exploits their potential as highly structured, generative resources for data synthesis. Furthermore, the construction of these graphs often relies on naive exploration strategies (e.g., random walk or automated scripts) (Lin et al. 2025; Sun et al. 2025b), failing to capture the semantic coherence and logical workflow characteristic of authentic human-computer interaction. (2) Task-Driven Synthesis struggles with scalability and data diversity. In contrast, self-synthesis methods suffer from task hallucination and trajectory noise, as they frequently generate unfulfillable goals from static observations or produce wandering paths that require extensive post-repair (Murty et al. 2024; Wang et al. 2025; Pahuja et al. 2025).
Method
Graph
Graph Role
Order
AgentTrek
N/A
Tutorial
→
\rightarrow
Replay
OS-Genesis
N/A
Step Interaction
→
\rightarrow
Task
→
\rightarrow
Trajectory
SynthAgent
N/A
Task
→
\rightarrow
Execution/Refinement
Go-Browse
URL Graph
Frontier Search
URL Frontier
→
\rightarrow
Task
→
\rightarrow
Trajectory
KG-RAG
UTG-derived KG
Retrieval/Planning
Given Task
→
\rightarrow
Retrieved Path
WebLinker
State-Transition Graph
Supervision Source
Trajectory
→
\rightarrow
Graph
→
\rightarrow
Task
Table 1: Comparison of WebLinker with representative synthetic-data and graph-based GUI/Web agent methods.
To address these limitations, we draw inspiration from Fitts and Posner’s Three Stages of Learning (Fitts and Posner 1967). As illustrated in Figure 1, human users adapt new web environments from understanding the layout (Cognitive Stage), to refining interactions through trial-and-error (Associative Stage) and finally internalizing an interconnected network of web pathways to execute complex tasks efficiently (Autonomous Stage). Motivated by the insight that State-Transition Graph is an ideal computational equivalent of human cognitive map, we propose WebLinker, which mimics this learning curve to synthesize training data via three progressive phases: (1) Structural Graph Discovery: The agent first performs broad exploration to rapidly map the website’s backbone structure and layout. (2) Functional Graph Densification: Corresponding to the associative stage, we employ an experience-augmented Planner-Actor-Judger loop to uncover core functionalities, densifying the graph with semantic intents and executable actions. (3) Semantic Walking and Synthesis: Instead of random sampling, a Walker traverses the graph and generates long-horizon, coherent trajectories. Finally, we perform reverse synthesis to derive the corresponding Instructions, Answers and Reasoning. By generating tasks only after a valid trajectory is established, WebLinker delivers highly executable, coherent trajectories with substantially reduced task hallucination and noise.
Empirical evaluations on the WebArena (Zhou et al. 2024) and Mind2Web (Deng et al. 2023) benchmarks demonstrate the efficacy of WebLinker. Our method outperforms strong baselines, elevates the success rate from 23.45% to 30.53% on WebArena, establishing WebLinker as an efficient and scalable synthesis solution across environments.

Figure 2: Pipeline of WebLinker. Phase 1. Guided by diverse topics, the Explorer agent performs structural discovery to map the website and construct a sparse State-Transition Graph. Phase 2. An experience-augmented Planner-Actor-Judger loop densifies the graph by uncovering executable actions and functional transitions. Phase 3. A Walker samples executable trajectories from the graph, and a Synthesizer generates the corresponding instructions and CoT reasoning, yielding high-quality training data.
Related Works
GUI and Web Agents
The field of GUI automation has rapidly evolved from heuristic scripts to autonomous agents powered by Large Language Models (LLMs) (Wei et al. 2025; Liu et al. 2025a; Zhang et al. 2025c). Early research focused on prompting mechanisms, such as ReAct (Yao et al. 2023) and tool-use frameworks (Wu et al. 2023), or integrating world models for environment interaction (Xie et al. 2024). Recently, the frontier has shifted towards end-to-end architectures like UI-TARS (Qin et al. 2025). These systems unify perception and action, operating directly on raw screenshots to achieve robust generalization across diverse web and mobile platforms.
Several works have explored graph-based modeling to construct the state space.MobileVLM (Wu et al. 2024) and AppAgent (Zhang et al. 2025b) utilize random walk algorithms to map applications, representing UI pages as nodes and actions as edges. AutoDroid (Wen et al. 2024) and KG-RAG (Guan et al. 2025) leverage UI Transition Graphs (UTGs) for offline planning and knowledge retrieval, while Go-Browse (Gandhi and Neubig 2026) uses graphs for URL-level frontier management in WebArena trajectory collection. However, many methods use naive exploration (e.g., DroidBot (Li et al. 2017)) that lacks human semantic coherence (Sun et al. 2025b). Moreover, they treat graphs merely as online execution tools rather than generative resources for trajectory synthesis.
Trajectory Synthesis for Agents
Training effective GUI agents requires large-scale, diverse task trajectories. Early datasets, such as Mind2Web (Deng et al. 2023) and AndroidControl (Li et al. 2024), were constructed through human demonstrations. To overcome the high collection costs and labor intensity of human-annotated data, recent research has shifted towards automated data generation (Chen et al. 2025; Hu et al. 2025). AgentTrek (Xu et al. 2025) and TongUI (Zhang et al. 2025a) scale trajectory generation by scraping and converting web tutorials into structured workflows. Other methods leverage environment modeling (Gao et al. 2025) or focus on autonomous skill discovery (Hu et al. 2025).
Despite expanded data scale, generating executable and coherent tasks remains challenging. OS-Genesis (Sun et al. 2025a) pioneered reverse task synthesis through random GUI exploration, but suffers from single-step hallucinations. Explorer (Pahuja et al. 2025) refines initial tasks during execution, but trajectory noise is relatively large due to drift and endless refinement. SynthAgent (Wang et al. 2025) introduces dual refinement of tasks and trajectories to mitigate hallucinations and noise. Table 1 summarizes the key distinction. While prior methods use graphs mainly for retrieval or exploration-frontier management, WebLinker treats the State-Transition Graph as the source of supervision: it synthesizes tasks only after a valid trajectory is established, grounding goals and reasoning in accumulated interaction knowledge to deliver highly executable, coherent supervision.
Method
Problem Formulation
We formulate the web automation task as a Partially Observable Markov Decision Process (POMDP), defined by the tuple
ℳ
=
𝒮
𝒜
𝒪
𝒯
ℛ
𝒬
\mathcal{M}=(\mathcal{S},\mathcal{A},\mathcal{O},\mathcal{T},\mathcal{R},\mathcal{Q})
. The agent processes a user query
q
∈
𝒬
q\in\mathcal{Q}
. At each time step
t
t
, the agent receives an observation
o
t
∈
𝒪
o_{t}\in\mathcal{O}
and makes an action
a
t
∈
𝒜
a_{t}\in\mathcal{A}
conditioned on the cumulative interaction history
h
t
=
o
a
…
o
t
h_{t}=(o_{0},a_{0},\dots,o_{t})
. The objective of our framework is to autonomously synthesize a dataset
𝒟
s

y

n
=
{
q
^
i
τ
^
i
}
i
=
N
\mathcal{D}_{syn}=\{(\hat{q}_{i},\hat{\tau}_{i})\}_{i=1}^{N}
, where
q
^
\hat{q}
denotes the synthesized query and
τ
^
\hat{\tau}
denotes the corresponding verified trajectory. The synthetic dataset is used to train an agent policy
π
\pi
to approximate the optimal policy
π
∗
\pi^{*}
that maximizes the expected task success rate on real-world queries:

π
∗
=
arg
⁡
max
𝜋
𝔼
q
∼
𝒬
[
𝔼
τ
∼
π
⋅
|
q
[
ℛ
τ
]
]
\pi^{*}=\underset{\pi}{\arg\max}\mathbb{E}_{q\sim\mathcal{Q}}\left[\mathbb{E}_{\tau\sim\pi(\cdot|q)}\left[\mathcal{R}(\tau)\right]\right]

where
ℛ
⁡
τ
∈
{
}
\mathcal{R}(\tau)\in\{0,1\}
is a reward function that indicates whether trajectory
τ
\tau
satisfies the query
q
q
As an intuitive analogy, human users typically adapt new web environment through a progressive learning process: they first understand the interface layout, then explore functional interactions, and finally internalize efficient navigation paths. Inspired by this learning pattern, we organize WebLinker into three progressive phases that gradually construct and exploit a State-Transition Graph of the website for trajectory synthesis.
Structural Graph Discovery
In Cognitive Stage, human users navigate unfamiliar websites through a cognitive process of Discovery, where the interface structure is first understood before performing specific tasks. The first phase of WebLinker rapidly explores the website to construct a skeletal State-Transition Graph, establishing the structural backbone for subsequent functional exploration and trajectory synthesis.
Exploration and Annotation
To ensure broad coverage, we initially generate a set of diverse topics
𝒯
t

o

p

i

c

s
\mathcal{T}_{topics}
based on the website’s meta-data. For each episode, the Explorer Agent is conditioned on a specific topic
T
∈
𝒯
t

o

p

i

c

s
T\in\mathcal{T}_{topics}
(e.g., generate sales report). At time step
t
t
, unlike random probing, the agent prioritizes navigational components relevant to
T
T
, sampling an action
a
t
a_{t}
based on the current observation
o
t
o_{t}
and history
h
t
h_{t}
:

a
t
∼
π
explorer

a
t
∣
o
t
h
t
T
a_{t}\sim\pi_{\text{explorer}}(a_{t}\mid o_{t},h_{t},T)

Subsequently, to capture the precise semantics of the transition, a retrospective Observer Agent analyzes the execution tuple
o
t
a
t
o
t
+
(o_{t},a_{t},o_{t+1})
. It synthesizes a verified local intent
I
t
I_{t}
(e.g., submit post) and a concise state summary
S
S
, ensuring that the description is grounded in the actual state change rather than hypotheses. This provides reliable semantic labels for subsequent graph construction:

I
t
S
t
S
t
+
←
Observer

o
t
a
t
o
t
+
(I_{t},S_{t},S_{t+1})\leftarrow\text{Observer}(o_{t},a_{t},o_{t+1})

Graph Construction
The exploration process incrementally constructs the State-Transition Graph:
𝒢
=
𝒱
ℰ
\mathcal{G}=(\mathcal{V},\mathcal{E})
. Each node
v
∈
𝒱
v\in\mathcal{V}
abstracts a unique webpage state, represented as a tuple containing the Accessibility Tree, the URL, and the semantic summary
S
S
generated by the Observer. Correspondingly, each directed edge
e
∈
ℰ
e\in\mathcal{E}
represents a transition
v
i
v
j
a
I
(v_{i},v_{j},a,I)
, explicitly labeled with the executed action
a
a
and the synthesized intent
I
I
To maintain graph compactness despite dynamic web content, we employ a structural similarity mechanism for state merging. For each new observation, we retrieve the top-
k
k
existing candidates via BM25 (Robertson and Zaragoza 2009) and compute the difference in accessibility nodes. States are considered equivalent and merged if the element difference
Δ
e

l

e

m
\Delta_{elem}
is below the threshold; otherwise, a new node is instantiated. This mechanism effectively prunes redundancy, transforming linear exploration traces into a connected, cyclic graph.
Functional Graph Densification
In Associative Stage, learners optimize behavior through trial and error. We introduce a Planner-Actor-Judger loop to transform the skeletal graph into a functionally enriched structure by uncovering executable actions and their semantic purposes, thereby providing a richer set of pathways for subsequent trajectory synthesis.
Intent Proposal
To expand the functional coverage of the current graph
𝒢
\mathcal{G}
, we sample a frontier node
v
s

e

e

d
v_{seed}
to serve as a springboard (e.g., code repository settings page), and an LLM generates a high-level meta intent
I
m

e

t

a
I_{meta}
based on it. Notably,
v
s

e

e

d
v_{seed}
serves as a reference context rather than a restrictive terminal goal, encouraging the agent to explore beyond the current known states.
Planner-Actor-Judger Loop
We employ an iterative loop to ground abstract intent into executable actions and accumulated experience. The process begins with the Planner Agent, which retrieves context
𝒞
\mathcal{C}
consisting of: (1)
𝒞
g

r

a

p

h
\mathcal{C}_{graph}
: existing navigation paths in
𝒢
\mathcal{G}
leading to
v
s

e

e

d
v_{seed}
; and (2)
𝒞
e

x

p
\mathcal{C}_{exp}
: relevant workflows and heuristics retrieved from an evolving Experience Library
ℒ
=
𝒲
ℋ
\mathcal{L}=(\mathcal{W},\mathcal{H})
, where
𝒲
\mathcal{W}
stores successful workflows (e.g., reusable form-filling steps) and
ℋ
\mathcal{H}
stores heuristic rules derived from past trials (e.g., reminder of required fields). The Planner synthesizes a step-by-step plan
P
P
, rectifying hallucinations or infeasible sub-goals by grounding them in retrieved graph paths and prior experiences (a case study is provided in the Technical Supplement):

𝒞

g

r

a

p

h
←
Search

𝒢
→
v

s

e

e

d
k
\displaystyle\mathcal{C}_{graph}\leftarrow\text{Search}_{\mathcal{G}}(\to v_{seed},k)

𝒞
e

x

p
←
Retrieve
ℒ

I
m

e

t

a
k
\displaystyle\mathcal{C}_{exp}\leftarrow\text{Retrieve}_{\mathcal{L}}(I_{meta},k)

P
←
Planner

I
m

e

t

a
𝒞
g

r

a

p

h
𝒞
e

x

p
\displaystyle P\leftarrow\text{Planner}(I_{meta},\mathcal{C}_{graph},\mathcal{C}_{exp})

Subsequently, the Actor Agent executes the plan. Unlike the free exploration in phase 1, the policy here is conditioned on
P
P
to ensure goal-directed interaction, generating a new trajectory
τ
n

e

w
\tau_{new}
:

a
t
∼
π
actor

a
t
∣
o
t
h
t
P
a_{t}\sim\pi_{\text{actor}}(a_{t}\mid o_{t},h_{t},P)

Finally, the Judger Agent evaluates
τ
n

e

w
\tau_{new}
and the terminal observation
o
T
o_{T}
to perform a dual-update to the Experience Library
ℒ
\mathcal{L}
: successful trajectories are abstracted into reusable workflows, while decision points from both successes and failures are distilled into heuristic rules.

ℒ
t
+
←
ℒ
t
∪
Judger

τ
n

e

w
o
T
I
m

e

t

a
P
\mathcal{L}_{t+1}\leftarrow\mathcal{L}_{t}\cup\text{Judger}(\tau_{new},o_{T},I_{meta},P)

This loop creates a virtuous cycle: as
ℒ
\mathcal{L}
expands, the Planner generates increasingly feasible plans, leading to a denser graph. More details and statistics of graph evolution are provided in the Technical Supplement.
Semantic Walking and Synthesis
In Autonomous Stage, human users can efficiently navigate websites by utilizing an internal mental map. In our framework, the constructed graph
𝒢
\mathcal{G}
serves as an externalized map of the website. This stage leverages LLM-guided graph traversal to extract the task-completion knowledge encoded in
𝒢
\mathcal{G}
and synthesize coherent, long-horizon trajectories.
Semantic Walking
Unlike naive random walk that produce locally valid but aimless trajectories, Semantic Walker aims to sample paths accomplishing long-horizon, complex goals. To initiate a walking episode, we sample a seed workflow
w
s

e

e

d
w_{seed}
from the Experience Library
ℒ
\mathcal{L}
to serve as a high-level guide. The walking process maintains a dynamic Refined Intent
I
t

a

s

k
I_{task}
, initialized as empty, which evolves as the agent traverses the graph (see the Technical Supplement for a case study). At each step
t
t
, the Walker Agent perceives the current observation
o
t
o_{t}
and the trajectory history
τ
t
\tau_{t}
. Its objective is to select a logical next step from the set of verified outgoing edges
ℰ
o

u

t

v
t
\mathcal{E}_{out}(v_{t})
, guided by the current intent
I
t

a

s

k
t
I_{task}^{t}
and the seed
w
s

e

e

d
w_{seed}
. It dynamically updates
I
t

a

s

k
t
+
I_{task}^{t+1}
to accommodate available actions. This selection and refinement process is formulated as:

e

n

e

x

t
OPEN
I
t

a

s

k
t
+
←
Walker

τ
t
o
t
ℰ
o

u

t

v
t
I
t

a

s

k
t
w
s

e

e

d
\begin{split}(e_{next},&I_{task}^{t+1})\leftarrow\text{Walker}(\tau_{t},o_{t},\mathcal{E}_{out}(v_{t}),I_{task}^{t},w_{seed})\end{split}

The walking process terminates when the Walker identifies a logical task closure or determines that there is no valid progression. In practice, we adjust the Walker sampling temperature to balance exploration and exploitation.
Phase
API Call
Compute Complexity
Time
𝒪
⁡
N
⋅
L
\mathcal{O}(N_{1}\cdot L)
𝒪
⁡
N
⋅
L
\mathcal{O}(N_{1}\cdot L)
14 h
𝒪
⁡
N
⋅
L
\mathcal{O}(N_{2}\cdot L)
𝒪
⁡
N

V
+
E
+
|
ℒ
|
\mathcal{O}(N_{2}(V+E+|\mathcal{L}|))
51 h
𝒪
⁡
N
⋅
L
\mathcal{O}(N_{3}\cdot L)
𝒪
⁡
N
⋅
L
\mathcal{O}(N_{3}\cdot L)
33 h
Table 2: Time and compute complexity analysis.
Reverse Synthesis
Once
τ
^
=
o
a
…
o
T
\hat{\tau}=(o_{0},a_{0},\dots,o_{T})
is sampled, we perform reverse synthesis to generate training supervision. First, the Synthesizer LLM reads the sequence of page summaries
S
S
and the raw observation
o
T
o_{T}
, infers a high-level user query
q
^
\hat{q}
and the final answer
A
^
\hat{A}
. Subsequently, it rationalizes each transition, adding step-specific Chain-of-Thought (CoT) reasoning to every action. To enforce quality control, an LLM evaluator scores the synthesized task-trajectory pairs based on logical coherence and task completion; only trajectories meeting the quality thresholds are retained. The entry added to our synthetic dataset
𝒟
s

y

n
\mathcal{D}_{syn}
is:

𝒟
i
=
q
^
o
⟨
CoT
a
⟩
…
o
T
A
^
\mathcal{D}_{i}=(\hat{q},o_{0},\langle\text{CoT}_{0},a_{0}\rangle,\dots,o_{T},\hat{A})

By grounding task generation in verified interaction sequences, this paradigm produces highly executable, coherent supervision while reducing trajectory noise and task hallucination.
Policy Training
Following previous works (Gao et al. 2025; Sun et al. 2025a), we adopt a two-stage training paradigm: a TextUI warmup phase followed by joint Planning and Action fine-tuning on our synthesized data. This approach equips the agent with fundamental UI grounding, high-level reasoning for task planning, and robust low-level execution capabilities. Detailed loss formulations and training setups are provided in the Technical Supplement.
Backbone Model
Method
Shopping
CMS
Reddit
Gitlab
Maps
Overall
Gemini2.5-Flash
CoT
GPT-5.1
CoT
Gemma3-12B
CoT
AgentTrek∗
OS-Genesis
SynthAgent
WebLinker
Qwen2.5-7B
CoT
AgentTrek∗
OS-Genesis
SynthAgent
WebLinker
Table 3: Performance comparison on WebArena. OS-Genesis and SynthAgent are re-implemented with GPT-5.1. ∗AgentTrek uses its publicly available final trajectories, since the raw tutorial and tutorial-to-trajectory procedure are not released.
Complexity and Cost
As shown in Table 2, the API call complexity scales linearly with interaction steps across all three phases. The overall algorithmic complexity of our framework is on par with existing synthetic data generation pipelines (Sun et al. 2025a; Wang et al. 2025). Furthermore, the financial cost is modest: our method incurs an average API cost of only $0.23 per high-quality trajectory. Detailed calculations of runtime and cost comparisons are provided in the Technical Supplement.
Experiments
In the main experiments, we evaluate performance on WebArena and Mind2Web against recent synthetic trajectory generation baselines, analyze the quality of synthesized trajectories, and perform ablations. The Technical Supplement provides browser replay, graph-recomposition and synthesis-model ablations, matched-scale comparisons, graph robustness tests, and human audits of correctness, diversity, and workflow complexity.
Experimental Setup
Evaluation Benchmarks
We conduct our evaluation on two benchmarks: (1) WebArena (Zhou et al. 2024), a realistic testbed across diverse domains, including e-commerce (Shopping), content management systems (CMS), social forums (Reddit), software development platforms (Gitlab) and Maps. All websites in WebArena are self-hosted locally using Docker containers. (2) Mind2Web (Deng et al. 2023), which we employ to assess the agent’s out-of-domain generalization on real-world websites across three test splits: Cross-Task, Cross-Website, and Cross-Domain. Generally, WebArena is considered more challenging as it requires agents to execute complex, long-horizon operations.
Model Settings
We use the GPT-5.1 model for data collection and reverse synthesis pipeline. We select two open-weight models as backbone models for constructing web agents: Gemma3-12B-Instruct (Team 2025) and Qwen2.5-7B-Instruct (Yang et al. 2024). Detailed training hyperparameters and synthesis prompts are provided in the Technical Supplement.
Baselines
We compare WebLinker against the following baselines: (1) Chain-of-Thought (CoT), which evaluates the backbone models without fine-tuning to assess inherent capabilities; (2) AgentTrek (Xu et al. 2025), which converts static web tutorials into executable training tasks; (3) OS-Genesis (Sun et al. 2025a), a reverse-synthesis method generating tasks from random exploration snapshots; and (4) SynthAgent (Wang et al. 2025), which introduces dual refinement of tasks and trajectories to mitigate hallucinations and noise. To ensure a fair comparison, we follow prior practice in controlling both the synthesis model and training data scale (Sun et al. 2025a; Wang et al. 2025). Specifically, we regenerate OS-Genesis and SynthAgent data with GPT-5.1 under the same WebArena setup, and uniformly sample 1K trajectories from each method for training. We also use Accessibility Tree observations as the input for all methods.
Method
Cross-Domain
Cross-Website
Cross-Task
Step SR
Op.F1
Ele.Acc
Step SR
Op.F1
Ele.Acc
Step SR
Op.F1
Ele.Acc
Setting 1: Trained on Mind2Web Training Set + Synthetic Data
Mind2Web Only
+ AgentTrek
+ OS-Genesis
+ SynthAgent
+ WebLinker
Setting 2: Trained on Synthetic Data Only
Qwen2.5-7B
+ AgentTrek
+ OS-Genesis
+ SynthAgent
+ WebLinker
Table 4: Out-of-domain generalization performance on the Mind2Web benchmark.
Figure 3: t-SNE visualization of instruction embeddings generated by different methods.
Main Results
WebLinker significantly boosts success rates on complex web tasks.
The overall performance of WebLinker on the WebArena benchmark is summarized in Table 3. From the results, we have the following observations: (1) Fine-tuning with our synthesized data yields substantial and consistent improvements over the few-shot CoT baselines across both Gemma3-12B and Qwen2.5-7B architectures. (2) Our specialized open-source models achieve overall success rates of 30.53% and 30.09%, respectively, successfully outperforming the powerful proprietary model GPT-5.1 (24.34%). (3) When compared to advanced synthetic data methods, it significantly outperforms AgentTrek, whose reliance on static tutorials lacks dynamic grounding and frequently triggers invalid navigation, violating isolated environment constraints. (4) WebLinker effectively surpasses existing reverse-synthesis pipelines, including OS-Genesis and SynthAgent. While OS-Genesis is fundamentally constrained by random exploration and single-step task proposals, SynthAgent attempts to mitigate these issues through the dual refinement of tasks and trajectories. However, WebLinker still maintains a lead over SynthAgent (+8.85% on Qwen2.5 and +7.08% on Gemma3). These results demonstrate the training value of constructing coherent supervision from graph-grounded interaction knowledge.
WebLinker generalizes well on unseen websites.
To evaluate the generalization capabilities on unseen real-world websites, we report the results on the Mind2Web benchmark in Table 4. Under the synthetic-only setting, fine-tuning with our generated trajectories lifts the base model’s performance across all unfamiliarity levels. On the Cross-Domain split, WebLinker achieves a Step SR of 29.65% using purely synthetic supervision, recovering approximately 71% of the performance attained by training on the human-curated Mind2Web training set. We further analyze this transfer behavior with an In-Domain-Adjacent/OOD split in the Technical Supplement. Furthermore, under the Mind2Web-plus-synthetic setting, our synthetic data is complementary to existing human annotations. Combining our generated data with the Mind2Web training set brings additional performance gains, improving the Cross-Domain Step SR from 41.55% to 45.07%. These results confirm that the semantically coherent and executable trajectories synthesized by WebLinker act as effective augmentation for generalizing to open-world web environments.
Figure 4: Comparison of instruction diversity between different synthetic data and human data, measured by average cosine distance.
Method
Coherence
Completion
Avg. Steps
Human
AgentTrek
OS-Genesis
SynthAgent
WebLinker
Table 5: Statistics of trajectory quality across various synthetic datasets and human data, evaluated by GPT-5.1 based on logical coherence and task completion.
Analysis
Synthetic Data Quality
Ensuring the diversity and quality of synthesized tasks is a fundamental prerequisite for training robust and generalizable web agents. To gauge the gap between synthetic tasks and real-world user intents, we additionally incorporate manually curated WebArena instructions from Liu et al. (2025b) as a human data benchmark. For a fair analysis, we randomly sample 500 tasks and their corresponding trajectories from each synthetic dataset and the human data.
Task Diversity.
We quantify instruction diversity by computing the average cosine distance among their text embeddings. As illustrated in Figure 4, WebLinker achieves the highest diversity score (0.889) among synthetic methods, closest to the upper bound of human data (0.894). This conclusion is further corroborated by the t-SNE visualization in Figure 3, where a more dispersed distribution of points signifies greater task diversity rather than redundant clustering. The visual evidence confirms that the instruction distribution of WebLinker is widely dispersed, demonstrating its strong capability in generating highly diverse web tasks.
Trajectory Quality.
To assess trajectory quality, we employ GPT-5.1 as an evaluator to score the sampled trajectories based on two criteria (detailed in the Technical Supplement): Trajectory Coherence (1-5), which assesses the logical flow and efficiency of the sequence, and Task Completion (1-5), which evaluates functional correctness. As shown in Table 5, AgentTrek scores the lowest in completion, as its reliance on static tutorials struggles to adapt to dynamic web environments, frequently resulting in excessively long trajectories that are forcefully truncated. OS-Genesis also suffers from noticeable trajectory noise and lower completion due to its unconstrained random exploration. Human-annotated trajectories also exhibit sub-optimal completion rates, highlighting the inherent difficulty of flawlessly executing long-horizon web tasks. In contrast, WebLinker achieves the highest scores in both Coherence (4.69) and Completion (4.84). These results demonstrate the quality of graph-grounded supervision. An additional browser study achieves 98.8% replay success over 250 trajectories; replay details, human audits, and cross-judge analyses are provided in the Technical Supplement.
Configuration
Shopping
Reddit
Gitlab
Avg.
WebLinker
w/ Random Walk
w/o Densification
w/o Experience Library
w/o Quality Filtering
Table 6: Ablation study of WebLinker on the WebArena benchmark, using Qwen2.5-7B as the backbone.
Ablation Study
To quantify the contribution of each component in WebLinker, we compare the full framework against four degraded configurations (Table 6). (1) w/ Random Walk replaces the Semantic Walker with a naive random walk strategy; this causes the most drastic performance drop to 8.76%, as the sampled trajectories lack long-horizon logic, causing the fine-tuned agent to adopt aimless wandering behaviors when encountering complex states. (2) w/o Densification relies solely on the Explorer Agent for discovery. The graph only captures shallow links with superficial exploration. This restricts the synthesizer to generating simple navigation tasks rather than deep, multi-step interactions. (3) w/o Experience Library disables the persistent memory module in Phase 2. Without accumulating past trials into reusable workflows and rules, the agent lacks prior guidance for subsequent planning. Consequently, the exploration lacks sufficient depth, failing to capture advanced website functionalities or correct procedural sequences, which limits the overall performance to 16.06%. (4) w/o Quality Filtering bypasses the final LLM-based evaluation; training on these unfiltered, noisy trajectories forces the model to learn sub-optimal actions, which directly degrades its execution efficiency and task success rate to 23.36%. Using the same collection logs, graph recomposition achieves 29.93% success versus 18.25% for original-trajectory synthesis; controlled settings and synthesis-model ablations appear in the Technical Supplement.
Figure 5: Performance of WebLinker across varying synthetic data scales on WebArena.
Data Scaling
To evaluate scalability, we train Qwen2.5-7B on 50, 250, 500, and 1,000 synthetic trajectories. As illustrated in Figure 5, the overall success rate consistently improves as the data volume expands, growing from 12.83% at the 5% scale to 30.09% with the full dataset. Remarkably, training with just 50% of the data yields an overall success rate of 25.22%, which already surpasses the performance of the powerful proprietary GPT-5.1 model (24.34%). Matched-scale comparisons in the Technical Supplement further show that 250 WebLinker trajectories outperform 1,000 SynthAgent trajectories (22.57% vs. 21.24%).
Conclusion
We introduce WebLinker, a trajectory synthesis pipeline for web agents. By constructing a verified State-Transition Graph via experience-augmented exploration and employing a semantic walker for trajectory sampling, our approach significantly reduces task hallucination and trajectory noise compared to prior methods, delivering highly executable, coherent supervision grounded in accumulated interaction knowledge. Experiments on the WebArena benchmark demonstrate that our method significantly outperforms strong baselines, highlighting the role of structured memory and rigorous grounding in advancing autonomous web agents.
Acknowledgments
This work is mainly supported by the National Natural Science Foundation of China (NSFC) under Grant No. 62402424. This work is supported by MYbank, Ant Group. Haobo Wang is also supported by the Ningbo Yongjiang Talent Introduction Programme (No. 2023A-399-G).
