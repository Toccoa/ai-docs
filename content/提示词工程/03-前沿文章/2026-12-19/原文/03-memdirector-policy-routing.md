# 原文存档｜MemDirector: Instance-Conditioned Policy Routing for Adaptive Long-Term Memory Management

> 来源：arXiv 2612.29028（Beijing Jiaotong University / Midea Group / City University of Macau / PLA General Hospital）　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.29028
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

### Abstract

Long-term memory systems enable LLM agents to retain and reuse information across long-horizon interactions. Existing systems often rely on scenario-specific prompts and manually configured workflows, requiring repeated policy engineering as memory characteristics and task requirements change. We therefore formulate long-term memory management as instance-conditioned policy specialization over a shared space of executable decisions. We present MemDirector, which couples a shared memory execution pipeline with a learnable policy router. Conditioned on memory context and downstream questions, the router selects a six-part structured skill covering writing, conflict, topic, retrieval, fusion, and answer policies. Each component controls its corresponding pipeline stage within a finite, executable, and schema-validatable action space rather than through free-form instructions. Faceted Memory Units (FMUs) and persistent main and secondary topic links provide a common substrate for executing different skills. Because optimal skills are not annotated, we initialize the router with utility-selected teacher demonstrations and further optimize it with Group Relative Policy Optimization (GRPO), using end-to-end question-answering utility and format compliance as rewards. On the complete 120-instance MemoryAgentBench test set, MemDirector uses a unified, source-label-free prompt, achieves the best performance on seven of ten data sources, and obtains a branch-macro score of 0.4503, outperforming the strongest reproduced system-level baseline by 17.5 percentage points.

1Beijing Jiaotong University  2AI Research Center, Midea Group
3Faculty of Data Science, City University of Macau
4Big Data Center, Chinese People’s Liberation Army General Hospital

## 1 Introduction

Large language models (LLMs) are increasingly expected to operate as persistent agents that interact with environments, use tools, and complete tasks over extended horizons (Yao et al. 2022; Schick et al. 2023; Wang et al. 2023; Maharana et al. 2024; Sumers et al. 2023). Long-term memory systems are essential in this setting because they allow agents to retain and update information and reuse prior experience beyond the current context window (Zhang et al. 2025). However, useful long-term memory requires more than preserving additional interaction history. Across the memory lifecycle, a system must decide what information to retain, how stored information should be organized and updated, and how relevant evidence should be retrieved and used for downstream tasks (Hu, Wang, and McAuley 2025). These decisions are also coupled: writing determines what can later be retrieved, organization affects how updates and conflicts are identified and resolved, and downstream requirements determine which evidence should be retrieved and how it should be used. Consequently, effective long-term memory management requires coordinated control over the full memory lifecycle rather than an isolated storage or retrieval mechanism.

Existing memory systems typically encode scenario knowledge in predefined prompts, schemas, or manually configured workflows. Early systems use dedicated rules to record, retrieve, update, or schedule memories (Park et al. 2023; Zhong et al. 2024; Packer et al. 2023), whereas recent approaches build structured, evolving memory stores through task-oriented schemas and update rules (Zeng et al. 2024; Xu et al. 2026; Chhikara et al. 2025; Wang and Chen 2025). Other methods learn individual memory decisions, including memory construction, long-context compression, short- and long-term memory use, and memory-structure selection (Wang et al. 2025; Yu et al. 2026; Yu et al. 2025; Lu et al. 2026). Although effective in their target settings, these designs typically specialize their control logic to particular scenarios or lifecycle stages. Changes in memory characteristics, task requirements, or output formats may therefore require prompts, policy objectives, or workflows to be redesigned or retuned. This raises a central question: Can a shared memory system specialize its executable management policy for each instance without scenario-specific workflow redesign?

Figure 1:
Our proposed MemDirector compared with stage-wise policy engineering.
(a) A learned router selects an instance-conditioned skill to coordinate the shared execution pipeline.
(b) Conventional workflows configure individual stages independently with fixed prompts or rules.

To enable such instance-level adaptation, we formulate long-term memory management as instance-conditioned policy specialization over a shared space of executable decisions. We instantiate this formulation in MemDirector, an adaptive memory-management framework that couples a shared memory execution pipeline with a learnable policy router. The execution pipeline defines the available memory operations and maintains a common memory substrate, while the router determines how these operations should be configured for the current instance. Conditioned on the memory context and downstream questions, the router selects a structured skill specifying the writing preference, conflict policy, topic policy, retrieval mode, fusion policy, and answer policy. Each skill component is then dispatched to its corresponding stage of the execution pipeline. Rather than producing free-form control instructions, the router operates over a finite, executable, and schema-validatable action space, providing a common control interface for instance-specific policy execution.

Within the shared execution pipeline, Faceted Memory Units (FMUs) and persistent main and secondary topic links provide a common substrate for executing different skill configurations. Because optimal skills are not annotated, we initialize the router with utility-selected teacher demonstrations and further optimize it with Group Relative Policy Optimization (GRPO), using end-to-end QA utility and format compliance as rewards. On the complete 120-instance MemoryAgentBench test set, MemDirector uses a single, source-agnostic router prompt, achieves the best performance on seven of ten data sources, and obtains the highest branch-macro score of 0.4503, outperforming the strongest reproduced system-level baseline by 17.5%. These results support instance-conditioned policy specialization across heterogeneous memory tasks.

Our main contributions are summarized as follows:

- •

We formulate long-term memory management as instance-conditioned policy specialization over a shared space of executable decisions, enabling management policies to be specialized for individual instances within a common execution framework.

- •

MemDirector couples a shared memory execution pipeline with a learnable policy router. Faceted Memory Units and persistent topic links provide a common memory substrate, while a finite and verifiable skill space enables coordinated control across different stages of the memory lifecycle.

- •

A router-learning strategy combining utility-selected teacher demonstrations with GRPO enables policy optimization without direct skill annotations. On the complete MemoryAgentBench test set, MemDirector achieves the best performance on seven of ten data sources and a branch-macro score of 0.4503.

## 2 Related Work

Long-term memory for LLM agents has progressed from explicit persistence mechanisms to structured and evolving stores. Reflexion and ExpeL accumulate reusable experience, while Generative Agents, MemoryBank, and MemGPT combine retrieval with reflection and planning, updating and forgetting, or tiered context management (Shinn et al. 2023; Zhao et al. 2024; Park et al. 2023; Zhong et al. 2024; Packer et al. 2023). Later work organizes memory through hierarchical, linked, graph-based, and multi-type structures (Sarthi et al. 2024; Zeng et al. 2024; Xu et al. 2026; Chhikara et al. 2025; Anokhin et al. 2024; Wang and Chen 2025). Although these systems differ in representation and update mechanisms, their schemas and operating rules are typically fixed at design time. They provide strong substrates for persistence and retrieval, but do not address instance-conditioned coordination across the memory lifecycle.

Recent work learns particular memory-management decisions. Mem-\alpha (Wang et al. 2025) optimizes memory construction with downstream QA utility, AgeMem (Yu et al. 2025) manages short- and long-term memory, MemAgent learns memory rewriting for long-context compression, and FluxMem (Lu et al. 2026) selects among memory structures. Adaptive-RAG and Self-RAG learn input-conditioned retrieval, while RouteLLM routes inputs across candidate language models (Jeong et al. 2024; Asai et al. 2024; Ong et al. 2025). These studies establish the value of learned control, but typically optimize a particular lifecycle stage or restricted action family. MemDirector instead performs instance-conditioned policy specialization over a shared executable pipeline, jointly configuring writing, conflict handling, topic organization, retrieval, fusion, and answering.

Figure 2:
Overview of MemDirector.
Each input instance provides a sampled view to the learnable router and the full memory stream to the Memory Agent. The router produces a validated six-part skill that jointly controls memory writing, conflict and topic handling, retrieval, fusion, and answering over topic-linked Faceted Memory Units, while memory evolution updates their fields and relations. The right panel illustrates policy-conditioned hybrid retrieval and grounded multi-hop answering.

## 3 Method

### 3.1 Problem Formulation and Overview

We view long-term memory management as a set of coupled, executable decisions across memory writing, organization, retrieval, and answering. Let an instance be d=(X,Q), where X=\{x_{t}\}_{t=1}^{T} is an ordered stream of memory chunks and Q=\{q_{j}\}_{j=1}^{J} is its set of downstream questions. Let \mathcal{E} denote a shared memory execution pipeline and z\in\mathcal{Z} a configuration of its controllable decisions. Existing systems typically instantiate such a configuration through prompts and workflow rules designed for a target scenario; adapting to another setting may therefore require a different manually engineered configuration. In contrast, instance-conditioned memory management seeks

| | z^{*}(d)=\arg\max_{z\in\mathcal{Z}}\mathcal{U}\!\left(\mathcal{E}(X,Q;z)\right), | | (1) |

where \mathcal{U} measures the downstream utility obtained after the selected configuration has been executed by the complete pipeline. Equation 1 defines the ideal selection objective: at inference, a learned router approximates z^{*}(d) from the memory context and downstream questions without access to execution utility or reference answers. This formulation replaces repeated workflow redesign with policy specialization over a shared executable space.

Operationalizing this formulation requires three elements. The policy space must be expressive enough to coordinate lifecycle decisions while remaining directly executable; different configurations must operate over a common memory state and interface; and policy selection must be learnable without direct skill annotations. As illustrated in Fig. 2, MemDirector realizes these elements through a factorized, schema-validatable skill space, a shared memory execution pipeline, and a policy router optimized by end-to-end utility.

### 3.2 Executable Policy Specialization

##### Factorized Skill Space.

Free-form control instructions provide flexibility but are difficult to validate and dispatch reliably, whereas selecting among complete predefined workflows limits compositional reuse. MemDirector instead represents a memory-management policy as a finite structured skill

| | z=\left\langle z^{\mathrm{wr}},z^{\mathrm{cf}},z^{\mathrm{tp}},z^{\mathrm{ret}},z^{\mathrm{fu}},z^{\mathrm{ans}}\right\rangle\in\mathcal{Z}, | | (2) |

where z^{\mathrm{wr}}, z^{\mathrm{cf}}, and z^{\mathrm{tp}} control memory writing, conflict handling, and topic organization, while z^{\mathrm{ret}}, z^{\mathrm{fu}}, and z^{\mathrm{ans}} control retrieval, evidence fusion, and answering. Table 1 summarizes the high-level choices.

Each skill component is tied to a predefined execution interface rather than serving as a descriptive label. Writing and answer policies are mapped to prompt hints, conflict and topic policies configure memory-state transitions, and retrieval and fusion policies control downstream context construction. Before execution, a schema and dependency gate parses the router output, validates admissible values and cross-field dependencies, and normalizes inactive components. The resulting skill is schema-validatable and directly dispatchable to the shared pipeline.

| Component | High-level choices |

| Writing Preference | Seven generic writing strategies |

| Conflict Policy ∗ | One-to-one or one-to-many replacement |

| Topic Policy | Off, main-topic only, or main plus secondary topics |

| Retrieval Mode | Raw, FMU, or hybrid retrieval |

| Fusion Policy † | Raw-primary, balanced, or FMU-primary fusion |

| Answer Policy | Seven generic answer strategies |

∗Active only under conflict-aware writing.
†Active only under hybrid retrieval.
Table 1: Factorized executable skill space.

##### Instance-Level Policy Routing.

For each instance, the router selects one skill before memory ingestion rather than independently routing individual chunks or questions. It observes an order-preserving, bounded view \widetilde{X} of the memory stream together with a sampled set of downstream questions \widetilde{Q}, but receives no data-source or task-branch label. The router prompt contains only the sampled content, the available policy descriptions, and the required output schema; it does not include reference answers, execution utility, or previously constructed memory state. The router predicts

| | z\sim\pi_{\theta}\!\left(\cdot\mid\operatorname{Prompt}(\widetilde{X},\widetilde{Q})\right). | | (3) |

Once selected, z is fixed throughout memory ingestion and downstream question answering. The Memory Agent processes the complete ordered stream X, rather than only the router’s sampled view, while the components of z are dispatched to their corresponding pipeline stages. Conditioning on both memory characteristics and downstream information needs enables question-conditioned specialization, whereas using a single instance-level skill maintains coherent control across the memory lifecycle.

### 3.3 Shared Memory Execution Pipeline

Instance-specific policies can be executed consistently only if they operate over compatible state representations and interfaces. MemDirector therefore separates policy selection from policy execution: the router specifies how the system should operate, while the shared pipeline maintains the memory state and realizes each policy decision. After processing chunk x_{t}, the state is

| | S_{t}=\left(h_{t},\mathcal{P}_{t},\mathcal{M}_{t},\mathcal{T}_{t}\right), | | (4) |

where h_{t} is the bounded instance-level core summary inherited from (Wang et al. 2025), \mathcal{P}_{t} is a plain-text memory store, \mathcal{M}_{t} contains Faceted Memory Units (FMUs), and \mathcal{T}_{t} maintains persistent topic links over the FMUs. The core summary provides a compact global view, the plain-text store preserves lexically faithful records, and FMUs and topic links expose structured fields for policy-controlled update and retrieval. Together, they allow different skills to operate over a shared state and interface.

##### Memory Construction.

For each incoming chunk x_{t}, a plug-in Memory Agent retrieves relevant state and issues an insert, update, or delete operation through a shared tool-call interface. The selected writing preference z^{\mathrm{wr}} is mapped to a prompt hint that changes how the agent prioritizes and organizes information without modifying the CRUD interface. Each accepted operation updates aligned raw and structured views of the evolving memory state: \mathcal{P}_{t} retains a plain-text record, while \mathcal{M}_{t} maintains its corresponding FMU. The core summary h_{t} is updated through (Wang et al. 2025) separately.

Inspired by faceted search (Tunkelang 2009), an FMU represents each memory item using five operational fields:

| | m_{i}=\left\langle c_{i},\tau_{i},\mathcal{F}_{i},\mathcal{R}_{i},s_{i}\right\rangle,\qquad\mathcal{M}_{t}=\{m_{i}\}_{i=1}^{N_{t}}, | | (5) |

where c_{i} is the canonical memory content, \tau_{i}\in\{\mathrm{semantic},\mathrm{episodic}\} is its type, \mathcal{F}_{i} contains derived metadata facets, \mathcal{R}_{i} records topic and neighboring-memory relations, and s_{i} stores lifecycle status. The metadata facets include generic descriptors such as keywords, semantic labels, and a content summary, together with type-specific attributes such as fact scope or event time. This structured representation exposes stable fields on which writing, conflict, topic, and retrieval policies can operate consistently.

##### Topic Organization.

Vector similarity alone may miss evidence that is connected through a shared subject or a weak multi-hop association. MemDirector therefore organizes FMUs using persistent topic nodes

| | \mathcal{T}_{t}=\{T_{k}\}_{k=1}^{K_{t}},\qquad T_{k}=\left\langle\ell_{k},\mathcal{M}^{\mathrm{main}}_{k},\mathcal{M}^{\mathrm{sec}}_{k}\right\rangle, | | (6) |

where \ell_{k} is a topic label and \mathcal{M}^{\mathrm{main}}_{k} and \mathcal{M}^{\mathrm{sec}}_{k} contain FMUs linked in main and secondary roles. Main links group memories centered on the same subject, providing a local scope for updates and conflict checks, while secondary links retain weaker associations that may support multi-hop retrieval. Each FMU is assigned a main topic and may additionally connect to secondary topics. The topic policy z^{\mathrm{tp}} determines whether topic organization is disabled, restricted to main links, or extended to both relation types, and the same configuration is used during topic-aware retrieval.

##### Conflict Handling and Evolution.

Persistent main-topic links provide a local context for detecting updates and conflicts. Under conflict-aware writing, a frozen LLM judge compares a newly inserted FMU with relevant valid FMUs from its main topic and predicts whether the new content introduces no conflict, replaces existing memories, or remains uncertain. When replacement is required, the conflict policy z^{\mathrm{cf}} determines whether one or multiple existing FMUs are invalidated. This operation follows a recency-oriented assumption for evolving personal memories: a newer statement may update an earlier fact or event state rather than establish universal external truth.

Conflict handling determines which memories remain active but does not repair incomplete metadata or missing relations accumulated during sequential ingestion. Memory evolution therefore examines newly constructed FMUs together with related semantic and episodic neighbors. When refinement is required, a frozen evolution model updates the derived facets \mathcal{F}_{i} and relations \mathcal{R}_{i} and then re-embeds the affected FMUs, while leaving the canonical content c_{i} unchanged. Evolution is a shared pipeline operator rather than an additional router action; its input state is shaped indirectly by the selected writing, topic, and conflict policies.

##### Policy-Conditioned Memory Use.

The retrieval policy z^{\mathrm{ret}} determines which memory representations are used for downstream question answering. Raw retrieval applies BM25 (Robertson and Zaragoza 2009) to \mathcal{P}_{T}, preserving direct lexical access to the memory stream. FMU retrieval first obtains semantic and episodic candidates by vector similarity and then performs topic-aware expansion according to z^{\mathrm{tp}}. The main-topic-only policy retrieves directly associated FMUs, whereas the main-plus-secondary policy additionally incorporates auxiliary evidence for multi-hop reasoning.

For question q, the relevance of topic T_{k} is computed as

| | s_{\mathrm{topic}}(q,T_{k})=\lambda_{\mathrm{topic}}\bar{s}_{\mathrm{emb}}(q,\ell_{k})+(1-\lambda_{\mathrm{topic}})\bar{s}_{\mathrm{BM25}}(q,\ell_{k}), | | (7) |

where \bar{s}_{\mathrm{emb}} and \bar{s}_{\mathrm{BM25}} are normalized semantic and lexical relevance scores, respectively, and \lambda_{\mathrm{topic}}\in[0,1] controls their relative contributions. Highly ranked topics are expanded under bounded per-topic and global context budgets.

Hybrid retrieval executes the raw and FMU paths in parallel and deduplicates their evidence before fusion. The fusion policy z^{\mathrm{fu}} determines how context capacity is allocated between the two channels, while the answer policy z^{\mathrm{ans}} specifies the response strategy and output form. The resulting context combines the core summary with retrieved semantic and episodic FMUs and relevant topic information, which are provided to a shared frozen answer model. Consequently, all six components of z are grounded in executable operations over the same memory state.

### 3.4 Utility-Guided Router Learning

The optimal skill in Eq. (1) is not directly annotated, and its quality can be assessed only after it has been executed by the complete memory pipeline. We therefore train the router in two stages. Utility-selected supervision first provides an executable initialization, after which GRPO directly optimizes the end-to-end utility of pipeline rollouts.

##### Utility-Selected Initialization.

For each training instance d_{i}=(X_{i},Q_{i},A_{i}), where A_{i} contains the reference answers, we construct the same source-label-free prompt p_{i}=\operatorname{Prompt}(\widetilde{X}_{i},\widetilde{Q}_{i}) used at inference. A frozen teacher proposes candidate structured skills, which are augmented with valid heuristic variants, deduplicated, and schema-validated. Each candidate z_{i,k} is executed by the shared pipeline over the complete memory stream X_{i}. Its utility and the selected supervision are

| | \displaystyle U(d_{i},z_{i,k}) | \displaystyle=\frac{1}{|Q_{i}|}\sum_{q_{j}\in Q_{i}}\operatorname{Score}\left(\hat{a}_{i,k,j},a_{i,j}\right), | | (8) |

| | \displaystyle z_{i}^{*} | \displaystyle=\arg\max_{z_{i,k}}U(d_{i},z_{i,k}), | |

where \hat{a}_{i,k,j} is the answer produced after executing z_{i,k} and a_{i,j} is its reference answer. The selected pairs (p_{i},z_{i}^{*}) form the supervised initialization set, on which the router is trained with standard maximum-likelihood supervision. Thus, the teacher only proposes executable candidates, while end-to-end utility determines which candidate becomes the routing label.

##### End-to-End GRPO.

Supervised initialization teaches the router to generate plausible skills but remains limited to a finite set of selected demonstrations. We therefore further optimize it with Group Relative Policy Optimization (GRPO) (Shao et al. 2024). For each prompt, the current router samples a group of outputs that are parsed and validated against the skill schema. Invalid outputs receive zero reward and are not executed, whereas valid skills control complete memory-pipeline rollouts. The sequence-level reward is

| | R_{i,g}=r_{\mathrm{qa}}(d_{i},z_{i,g})+\beta r_{\mathrm{fmt}}(y_{i,g}), | | (9) |

where r_{\mathrm{qa}} is the mean normalized QA score over the instance’s questions, r_{\mathrm{fmt}}\in\{0,1\} indicates schema compliance, and \beta=0.05 is the weight of the auxiliary format reward. Rewards from the same prompt are standardized into group-relative advantages and optimized with the standard clipped GRPO objective and KL regularization. Because rewards are assigned only after a skill has controlled writing, organization, retrieval, fusion, and answering, the router is optimized for coordinated end-to-end behavior rather than agreement with isolated policy labels.

The router uses Qwen3-4B as backbone and is updated using LoRA (Hu et al. 2022), while the Memory Agent, metadata extractor, conflict judge, evolution model, and answer model remain frozen. Router training therefore modifies policy selection without jointly changing the underlying execution models.

## 4 Experiments

| | AR | TTL | LRU | CR | Overall |

| Method | RULER-1 | RULER-2 | LME(S^{*}) | Banking77 | CLINC | NLU | TREC-C | TREC-F | InfBench | Conflict | Branch-macro Avg. |

| BM25-RAG | 0.7100 | 0.4700 | 0.4967 | 0.0000 | 0.1100 | 0.0500 | 0.0800 | 0.0300 | 0.0580 | 0.2588 | 0.2324 |

| Mem0 | 0.6900 | 0.6100 | 0.5333 | 0.1500 | 0.0700 | 0.6100 | 0.0100 | 0.0100 | 0.0199 | 0.3000 | 0.2753 |

| MEM1 | 0.1400 | 0.2200 | 0.2333 | 0.0100 | 0.0100 | 0.0000 | 0.0000 | 0.0000 | 0.0112 | 0.1100 | 0.0807 |

| MemAgent | 0.6200 | 0.4500 | 0.2633 | 0.1300 | 0.0900 | 0.2300 | 0.0100 | 0.0000 | 0.0790 | 0.2575 | 0.2182 |

| MemGPT | 0.3300 | 0.3600 | 0.4367 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0307 | 0.1450 | 0.1378 |

| MemDirector (ours) | 0.7700 | 0.5500 | 0.5267 | 0.8700 | 0.6600 | 0.8100 | 0.8000 | 0.5900 | 0.1410 | 0.2988 | 0.4503 |

Table 2:
Performance on the full 120-row MemoryAgentBench test set under the
unified scoring protocol.
All baselines are evaluated using their corresponding generic
evaluation adapters.

| | Accurate Retrieval | Test-Time Learning | LRU | Overall |

| Method | RULER-1 | RULER-2 | LME(S^{*}) | TREC-C | NLU | TREC-F | CLINC | Banking77 | InfBench | Branch-macro Avg. |

| Long-Context † | 0.280 | 0.270 | 0.292 | 0.640 | 0.740 | 0.340 | 0.860 | 0.770 | 0.125 | 0.359 |

| RAG-Top2 † | 0.690 | 0.450 | 0.581 | 0.690 | 0.650 | 0.210 | 0.700 | 0.750 | 0.065 | 0.413 |

| MemAgent † | 0.070 | 0.160 | 0.050 | 0.370 | 0.260 | 0.210 | 0.250 | 0.370 | 0.043 | 0.143 |

| MEM1 † | 0.070 | 0.180 | 0.090 | 0.180 | 0.000 | 0.000 | 0.090 | 0.000 | 0.029 | 0.065 |

| Mem-\alpha-4B † | 0.740 | 0.680 | 0.520 | 0.710 | 0.710 | 0.410 | 0.730 | 0.700 | 0.129 | 0.476 |

| Fixed-policy branch (ours) | 0.800 | 0.680 | 0.570 | 0.740 | 0.760 | 0.540 | 0.790 | 0.690 | 0.179 | 0.522 |

Table 3: Fixed-policy analysis on the 112-row AR, TTL, and LRU portion of MemoryAgentBench. Results marked with \dagger are reported in the Mem-\alpha paper. The Fixed-policy branch uses the topic-enabled configuration.

### 4.1 Data Preparation

Both SFT and GRPO draw from the Mem-\alpha training split (Wang et al. 2025), but use different subsets. For cold-start SFT, a teacher proposes skills for 120 rows, and pipeline-based utility ranking retains 97 pseudo-labeled demonstrations, 75 of which are used for training and the remainder for validation and held-out evaluation. GRPO instead uses all 200 unlabeled rows: the current router samples skills online and is optimized with QA and format rewards from memory-pipeline rollouts.

### 4.2 Experimental Setup

##### Evaluation Datasets and Metrics.

We evaluate on the complete 120-instance MemoryAgentBench test
set (Hu, Wang, and McAuley 2025), which covers four
branches: Accurate Retrieval (AR), based on RULER
and LongMemEval (Hsieh et al. 2024; Wu et al. 2024);
Test-Time Learning (TTL), based on BANKING77,
CLINC150, NLU, and TREC (Casanueva et al. 2020; Larson et al. 2019; Liu et al. 2021; Li and Roth 2002);
Long-Range Understanding (LRU), adapted from
InfiniteBench (Zhang et al. 2024); and
Conflict Resolution (CR), based on
FactConsolidation and MQuAKE (Zhong et al. 2023).

We use the full benchmark without subsampling and evaluate
the associated questions after ingesting each ordered memory
sequence. We report per-source QA scores and a Branch-macro
average, computed by first averaging sources within each
evaluated branch and then averaging the branch scores equally.
Unless otherwise stated, all scores are normalized to [0,1],
with higher values indicating better performance. Bold and
underlined values denote the best and second-best results,
respectively.

##### Evaluated variants.

MemDirector is our primary model. For each instance, its learned router selects one structured skill using a shared, source-label-free prompt, without receiving source labels or task-specific policy priors. To analyze the shared-memory substrate independently of learned routing, we also consider a Fixed-policy branch that retains the same memory execution pipeline but replaces the learned router with manually specified skills. We report this branch on the 112-instance AR/TTL/LRU portion of MemoryAgentBench.

##### Baselines.

For the main evaluation of MemDirector, we reproduce BM25-RAG (Robertson and Zaragoza 2009; Lewis et al. 2020), Mem0 (Chhikara et al. 2025), MemGPT (Packer et al. 2023), MemAgent (Yu et al. 2025), and MEM1 (Zhou et al. 2025) on the complete 120-instance MemoryAgentBench test set using source-label-free evaluation adapters. For the Fixed-policy branch, we compare against Long-Context, RAG-Top2 (Lewis et al. 2020), MemAgent (Yu et al. 2025), MEM1 (Zhou et al. 2025), and Mem-\alpha (Wang et al. 2025) using the corresponding results reported in the Mem-\alpha paper; these entries are marked with \dagger in Table 3. All reproduced methods process the same ordered chunks and questions, with memory reset between examples. Because the systems use different architectures and backbones, the results constitute a system-level rather than a controlled same-backbone comparison.

### 4.3 Main Results

Our main experiment evaluates whether MemDirector can select and coordinate suitable memory-management skills across heterogeneous tasks using a unified, source-label-free router prompt. We additionally evaluate the Fixed-policy branch as a complementary analysis of whether the shared memory substrate remains effective when task-specific policies are manually specified.

#### MemDirector performance.

Table 2 reports the results under the source-label-free prompt setting. MemDirector achieves the highest Branch-macro average of 0.4503, outperforming Mem0, the strongest reproduced system-level baseline at 0.2753, by 17.5 percentage points. It obtains the best result on seven of the ten data sources, including RULER-QA1 and InfBench, with scores of 0.7700 and 0.1410, respectively. These results indicate that the learned router generalizes across heterogeneous memory tasks without relying on data-source-specific policy prompts.

The most substantial gains appear in Test-Time Learning, where our work outperforms all reproduced baselines on all five datasets. It achieves 0.8700 on Banking77, 0.6600 on CLINC, 0.8100 on NLU, 0.8000 on TREC-C, and 0.5900 on TREC-F. Our work also remains competitive on the other Accurate Retrieval and Conflict Resolution tasks: it ranks second on RULER-QA2 and LongMemEval with scores of 0.5500 and 0.5267, respectively, and obtains 0.2988 on Conflict Resolution, closely matching the best baseline score of 0.3000. Overall, our MemDirector ranks first or second on every evaluated data source, showing broad effectiveness across retrieval, test-time classification, long-range understanding, and conflict resolution.

##### Fixed-policy analysis.

As a complementary analysis, we evaluate the Fixed-policy branch to isolate the shared FMU- and topic-based memory substrate from learned routing. This branch retains the same memory execution pipeline as MemDirector but replaces the learned router with manually specified skills. As shown in Table 3, it achieves a Branch-macro average of 0.522 on the 112-instance AR/TTL/LRU portion of MemoryAgentBench, outperforming Mem-\alpha, the strongest reported comparison system at 0.476, by 4.6 percentage points. It obtains the best or tied-best result on six of nine data sources: RULER-1, RULER-2, TREC-C, NLU, TREC-F, and InfBench. However, it remains weaker than specialized baselines on LongMemEval, CLINC, and Banking77, indicating that manually specified policies do not uniformly outperform specialized baselines across heterogeneous tasks. These results support the effectiveness of the shared memory substrate while motivating the instance-conditioned policy selection provided by MemDirector.

### 4.4 Ablation and Analysis

We first ablate four memory-management components to
quantify their contributions to MemDirector on the complete
120-row MemoryAgentBench test set. We then conduct two
complementary analyses: fixing individual router-selected
policies to examine the value of learned policy selection,
and evaluating the Fixed-policy branch on FactConsolidation
to isolate the conflict-resolution capability of the shared
memory substrate.

| Configuration | AR | TTL | LRU | CR | Avg. | \Delta |

| MemDirector | 0.6156 | 0.7460 | 0.1410 | 0.2988 | 0.4503 | – |

| w/o evolution | 0.3067 | 0.5380 | 0.1123 | 0.1563 | 0.2783 | -0.1720 |

| w/o retrieval fusion | 0.3222 | 0.6340 | 0.1010 | 0.1000 | 0.2893 | -0.1610 |

| w/o topic organization | 0.2789 | 0.6940 | 0.1038 | 0.0550 | 0.2829 | -0.1674 |

| w/o FMU-based QA | 0.3133 | 0.6560 | 0.1216 | 0.1250 | 0.3040 | -0.1464 |

Table 4: Ablation of memory-management components on the
full 120-row MemoryAgentBench test set.

| Configuration | AR | TTL | LRU | CR | Avg. | \Delta |

| MemDirector | 0.6156 | 0.7460 | 0.1410 | 0.2988 | 0.4503 | – |

| Fixed answer policy | 0.3056 | 0.1480 | 0.0786 | 0.0888 | 0.1552 | -0.2951 |

| Fixed writing preference | 0.3700 | 0.7120 | 0.1160 | 0.1575 | 0.3389 | -0.1115 |

Table 5: Analysis of adaptive policy selection on the full
120-row MemoryAgentBench test set. AR and TTL are averaged
within their respective branches. Avg. is the macro-average
over AR, TTL, LRU, and CR, and \Delta is relative to the
full model.Scores follow the
branch-level aggregation in
Table 4.

Figure 3: Conflict-resolution performance on the 262K
FactConsolidation setting of MemoryAgentBench (Hu, Wang, and McAuley 2025),
including HippoRAG-v2 (Gutiérrez et al. 2025). Qwen3-32B uses
only the 32K tail. Annotations show the absolute gains of the
Fixed-policy branch; higher is better.

##### Memory-management ablations.

As shown in Table 4,
removing any memory component reduces performance across
all four branches. Disabling evolution causes the largest
aggregate decrease of 0.1720, while removing topic
organization produces a comparable reduction and the largest
degradation on Conflict Resolution. Retrieval fusion and
FMU-based QA also provide consistent gains, supporting their
joint use in the shared memory execution pipeline.

##### Policy-selection analysis.

Table 5 shows that replacing
either router-selected policy with a fixed alternative reduces
the Branch-macro average. Fixing the answer policy causes the
largest overall drop of 0.2951, indicating that heterogeneous
tasks require different answer strategies. Fixing the writing
preference preserves most of the Test-Time Learning performance
but degrades AR, LRU, and CR, showing that a single writing
strategy is not uniformly effective across memory scenarios.

##### Conflict-resolution analysis.

To isolate the shared memory substrate from learned routing,
Figure 3 evaluates the Fixed-policy
branch on the 262K-token FactConsolidation setting. It outperforms
Qwen3-32B with 32K-tail truncation by 31.5 percentage points
on average, driven by a 61.0-point gain on single-hop conflict
resolution; the multi-hop gain is limited to 2.0 points.
Together with the component ablations, these results support
topic-organized FMUs and memory evolution for conflict
consolidation while identifying multi-hop update propagation
as a remaining challenge.

## 5 Conclusion

We present MemDirector, which formulates long-term memory management as instance-conditioned structured skill routing over a shared execution pipeline. Its learned router coordinates writing, conflict handling, topic organization, retrieval, fusion, and answering, while the FMU-based memory substrate enables these policies to operate over a common and executable memory state. On the complete MemoryAgentBench test set, MemDirector achieves a Branch-macro average of 0.4503 using a unified, source-label-free router prompt, outperforming the strongest reproduced baseline by 17.5 percentage points. Complementary Fixed-policy and ablation analyses further support the contributions of the shared memory substrate and adaptive policy selection. Future work will expand the executable policy space and improve the efficiency of router training and memory execution.
