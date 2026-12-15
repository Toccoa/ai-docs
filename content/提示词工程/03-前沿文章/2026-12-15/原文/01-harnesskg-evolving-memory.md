# 原文存档｜HarnessKG: Evolving Hypergraph Memory for LLM Context Engineering

> 来源：arXiv 2612.19018（波尔图大学 FEUP / SYSTEC-ARISE）　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.19018
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

### Abstract

Large language models (LLMs) have demonstrated remarkable capabilities, but continue to exhibit structural limitations. They do not inherently learn continuously or maintain persistent memory, and their reasoning can be limited and difficult to audit. The performance of LLM-based systems depends both on model weights and on their harness, the set of mechanisms that determines what information is stored, retrieved, and presented to the model. Context engineering seeks to optimize these inputs at inference time, but harness design still depends heavily on manual decisions.

We introduce HarnessKG, a method that improves an LLM’s performance by evolving its external memory, structured as a knowledge hypergraph. The system uses an evolutionary loop in which memory candidates are modified, evaluated by the model itself on validation data, and selected only when there is empirical evidence that the change improves performance. In this way, the structure and content of memory themselves become objects of search and optimization.

Across medical, chemical, and legal benchmarks, HarnessKG improves accuracy over prompting the frozen model without memory. It achieves the highest observed accuracy on each benchmark among the retrieval methods evaluated and the highest average accuracy among the harness optimization methods evaluated under a shared protocol. The selected knowledge hypergraphs also improve a second frozen model’s average accuracy when transferred unchanged. These findings show that task knowledge acquired through experience can be inspected and reused across models.

1Faculty of Engineering, University of Porto, Portugal

2SYSTEC-ARISE, University of Porto, Portugal

joaoviterbovieira@gmail.com, jpcarvalho@fe.up.pt, apra@fe.up.pt

## 1 Introduction

A Large Language Model (LLM) system depends on more than its parametric weights: at inference time, instructions, demonstrations, retrieved evidence, and external memory also shape its behavior, adapting it substantially without parameter updates (Brown et al. 2020; Lewis et al. 2020; Mallen et al. 2023). We call the mechanisms that create this inference environment the harness: they decide what to retain, how to organize and retrieve it, and how to render it as context; even with a fixed model, harness design changes accuracy, context cost, and generalization (Lee et al. 2026).

Most harnesses are designed by hand, but recent systems automate this. Agentic Context Engineering (ACE) evolves textual playbooks from execution experience (Zhang et al. 2026b); GEPA combines natural-language reflection with Pareto-based prompt evolution (Agrawal et al. 2026); Meta-Context Engineering (MCE) co-evolves context-engineering skills and artifacts (Ye et al. 2026); and Meta-Harness searches harness source code directly (Lee et al. 2026). Together they establish inference-time context and control logic as optimization targets, but they share a constraint: every candidate costs model calls, so search budgets are small and overfitting to limited development data is a risk.

Figure 1: The HarnessKG pipeline. An LLM builder authors a typed specification from training data, and a deterministic compiler turns it into a hypergraph. Validation scores from the frozen executor drive the evolutionary search. The selected graph is frozen before test and serves one retrieve–render–answer call per query.

These methods, however, optimize prompts, playbooks, files, or procedures; we study a different optimization target, the external memory itself. Passage retrieval largely treats evidence as independent segments. Graph-based retrieval instead makes entities and relations explicit (Edge et al. 2024; Guo et al. 2025; Gutiérrez et al. 2024), while hypergraphs keep n-ary relations intact as single hyperedges and preserve structured evidence for retrieval (Luo et al. 2025; Panda et al. 2024). Existing graph and hypergraph-based retrieval-augmented generation (RAG) systems, however, treat construction as a fixed preprocessing step and optimize retrieval or generation over the result, not the memory graph itself against downstream predictive performance. We hypothesize that directly optimizing structured external memory improves task performance, particularly when discriminative information depends on explicit cross-label distinctions that retrieval alone struggles to recover. Unlike GraphRAG and HyperGraphRAG, which optimize retrieval over a fixed graph, HarnessKG treats the memory graph itself as the optimization target and searches for graph content that maximizes downstream validation accuracy under fixed context and evaluation budgets.

We introduce HarnessKG, which evolves an external knowledge hypergraph for a frozen language model. Candidate graphs encode label semantics, discriminative cues, cross-label relationships, disambiguation rules, representative instances, and corrections derived from execution errors. The frozen executor’s predictions score each candidate, and its evaluation traces guide later revisions, so the builder gains experience across the search: it revises specifications from past failures and recombines those that succeeded. The graph remains external to the executor, so it can be inspected, modified, and reused independently. At inference, HarnessKG retrieves a query-relevant subgraph and renders it deterministically as budget-capped context for one answer call: the goal is a compact memory that improves the executor within a fixed context budget, not maximal graph size or retrieval volume.

We evaluate HarnessKG using a frozen executor on medical (S2D), chemical (USPTO), and legal benchmarks (LawBench): disease prediction, retrosynthesis, and criminal-charge prediction. No-memory prompting, fixed demonstrations (Brown et al. 2020), BM25 (Robertson and Zaragoza 2009), and dense retrieval (Reimers and Gurevych 2019) share the executor, splits, context budget, and evaluator. Held-out test sets are never used for construction, search, or selection. We find that:

- •

Structured memory, not more context. HarnessKG lifts the frozen executor from 29.3 to 54.0% average accuracy over no-memory prompting (24.7 pp), with the paired per-task gain significant on all three tasks (§6.1).

- •

Best average among re-run harness optimizers. On one shared protocol and serving lane, HarnessKG achieves the best average against ACE, MCE, and Meta-Harness, a margin of +11.4 pp over ACE (§5).

- •

Transfers unmodified to a second executor. Served to DeepSeek-V4-Flash (DeepSeek-AI 2026) with no rebuilding or reselection, the frozen artifacts gain +27.0 +27.0+27.0 pp on average and improve every task on every seed (§6.5).

- •

Score-guided memory search helps when similarity retrieval is insufficient. HarnessKG matches dense retrieval on S2D but wins substantially on LawBench (55.0 vs. 22.0), where class-discriminative structure matters; ported graph- and hypergraph-RAG baselines do not outperform BM25 on average (§5).

We make the following three contributions: (i) hypergraph external memory formulated as a search object optimized by a frozen model’s downstream accuracy; (ii) a procedure for finding effective graph configurations under a small, fixed evaluation budget; and (iii) an evaluation of evolved structured memory against no-memory, few-shot, conventional-retrieval, and leading context- and harness-engineering baselines (ACE, MCE, Meta-Harness) across three regimes.

## 2 Related Work

#### Inference-time adaptation and harness optimization.

Language models acquire parametric knowledge during training and non-parametric knowledge from inference context (Mallen et al. 2023), including instructions and demonstrations (Brown et al. 2020), retrieved evidence (Lewis et al. 2020), and stored instances accessed through nearest-neighbor or learned-exemplar methods (Khandelwal et al. 2020; Liu et al. 2022; Rubin, Herzig, and Berant 2022). Unlike fine-tuning, distillation, and weak-to-strong training (Hinton, Vinyals, and Dean 2015; Burns et al. 2024), these approaches leave the model fixed, making their artifacts inspectable and reusable across models. Early work searched over prompts, declarative language-model programs, and agent architectures (Yang et al. 2024; Khattab et al. 2024; Yuksekgonul et al. 2025; Hu, Lu, and Clune 2025). More recently, LLM-guided evolution has discovered improved algorithms and self-improving agents (Novikov et al. 2025; Zhang et al. 2026a), while Meta-Harness searches harness source code directly with the model fixed (Lee et al. 2026). These methods optimize prompts, programs, policies, or procedures. In contrast, HarnessKG targets a complementary object: the structured external memory supplied to a fixed executor and inference procedure.

#### Evolving contexts and memory.

Recent work adapts inference context through output refinement, experience accumulation, and persistent memory. Reflexion and Self-Refine revise outputs from natural-language feedback; ExpeL and STaR distil experience into reusable insights or rationales (Shinn et al. 2023; Madaan et al. 2023; Zhao et al. 2024; Zelikman et al. 2022); Dynamic Cheatsheet and Voyager accumulate knowledge and skills at inference (Suzgun et al. 2026; Wang et al. 2024); MemGPT pages external memory in and out of context (Packer et al. 2023). ACE evolves itemized playbooks through generation, reflection, and curation (Zhang et al. 2026b); GEPA evolves prompts from execution traces with Pareto-based selection (Agrawal et al. 2026); MCE co-evolves context-engineering skills and their artifacts (Ye et al. 2026). All treat persistent context as a search object, but represent it as text. Separately, agent memory has moved toward dynamically linked, revised graphs (Xu et al. 2025; Anokhin et al. 2025), and SAGE improves graph memory through reader–writer feedback (Wang et al. 2026): adaptation by interaction or retrieval signals. HarnessKG instead makes alternative task-memory configurations an explicit search population, selected by the held-out predictive accuracy of a frozen classifier.

#### Graph and hypergraph memory.

Graph-based RAG makes entities and relations explicit. GraphRAG builds an entity graph with community summaries (Edge et al. 2024); LightRAG combines local and global relational retrieval (Guo et al. 2025); HippoRAG retrieves associative evidence with Personalized PageRank, with HippoRAG 2 extending it to continual memory (Gutiérrez et al. 2024; Gutiérrez et al. 2025); Zep and MRAgent target temporally evolving agent memory (Rasmussen et al. 2025; Ji, Li, and Hooi 2026). Yet binary-relation graph RAG can underperform flat retrieval when the query needs no multi-hop composition (Luo et al. 2025; Xiang et al. 2026): structure must justify its cost in each regime. Prior work on n-ary knowledge formats studies the representation intrinsically, learning embeddings that predict missing links (Rosso, Yang, and Cudré-Mauroux 2020; Galkin et al. 2020; Feng et al. 2019), whereas HarnessKG uses qualifier-bearing relations extrinsically, rendered as symbolic context and scored through a downstream executor. Prior work thus explores hypergraph representation (Luo et al. 2025) and adaptive graph memory (Wang et al. 2026) separately; to our knowledge, none optimizes the hypergraph memory artifact itself with frozen-executor performance as the search objective. §6.2 tests what the graph structure adds.

## 3 HarnessKG: Evolving Hypergraph Memory

HarnessKG optimizes external, non-parametric memory for a frozen language-model executor in three stages (Fig. 1). An LLM builder writes a typed specification from the training split, a deterministic compiler converts it into a hypergraph, and an evolutionary search scores the resulting candidates on validation data through the frozen executor. The selected artifact is frozen before test and used in one retrieve–render–answer call. Scoring functions, caps, constants, and the full search procedure are in the appendix.

### 3.1 Problem Setting and Objective

Given training, validation, and test splits D\_{\mathrm{tr} },V,D\_{\mathrm{te} } Dtr,V,DteD\_{\mathrm{tr} },V,D\_{\mathrm{te} } over inputs \mathcal{X} 𝒳\mathcal{X} and labels \mathcal{Y} 𝒴\mathcal{Y}, the executor is a frozen model f:\mathcal{T}\rightarrow\mathcal{Y} f:𝒯→𝒴f:\mathcal{T}\rightarrow\mathcal{Y} over textual prompts \mathcal{T} 𝒯\mathcal{T}, fixed throughout construction, selection, and inference. A memory artifact is a triple M=(G,\rho,\ell) M=(G,ρ,ℓ)M=(G,\rho,\ell): a memory graph G=(N,E) G=(N,E)G=(N,E) with typed nodes N NN and qualifier-bearing relations E EE, a retrieval operator \rho ρ\rho returning a query-relevant subgraph \rho(x,G) ρ⁡(x,G)\rho(x,G), and a renderer \ell ℓ\ell serializing that subgraph to text; \mathcal{M} ℳ\mathcal{M} denotes the space of such candidate artifacts. For query x xx the rendered context is c\_{x}(G)=\ell(\rho(x,G)) cx​(G)=ℓ⁡(ρ⁡(x,G))c\_{x}(G)=\ell(\rho(x,G)), and the predicted label \hat{y} y^\hat{y} is obtained with one executor call

\hat{y}=f\bigl(c\_{x}(G)\oplus x\bigr), | | y^=f⁡(cx​(G)⊕x),\hat{y}=f\bigl(c\_{x}(G)\oplus x\bigr), | | (1) |

with \oplus ⊕\oplus denoting deterministic concatenation. Two budgets constrain the problem: a per-query context budget L\in\mathbb{N}\_{>0} L∈ℕ>0L\in\mathbb{N}\_{>0} on rendered memory, and a search budget B\in\mathbb{N}\_{>0} B∈ℕ>0B\in\mathbb{N}\_{>0} in executor item-evaluations (one call on one validation item for one candidate).

Let m(\hat{y},y) m⁡(y^,y)m(\hat{y},y) be the item-level metric, defined as \mathbf{1}\{\hat{y}=y\} 𝟏{y^=y}\mathbf{1}\{\hat{y}=y\} for single-label classification and as the task-specific instance-level score otherwise. The validation score is J(M)=|V|^{-1}\sum\_{(x\_{i},y\_{i})\in V}m(\hat{y}\_{i},y\_{i}) J⁡(M)=|V|−1​∑(xi,yi)∈Vm⁡(y^i,yi)J(M)=|V|^{-1}\sum\_{(x\_{i},y\_{i})\in V}m(\hat{y}\_{i},y\_{i}), where \hat{y}\_{i} y^i\hat{y}\_{i} is given by Eq. (1). A search plan \pi=\bigl(T,\{M\_{t}\}\_{t\leq T},\{V\_{t}\}\_{t\leq T}\bigr) π=(T,{Mt}t≤T,{Vt}t≤T)\pi=\bigl(T,\{M\_{t}\}\_{t\leq T},\{V\_{t}\}\_{t\leq T}\bigr) evaluates T TT candidates M\_{t}=(G\_{t},\rho,\ell)\in\mathcal{M} Mt=(Gt,ρ,ℓ)∈ℳM\_{t}=(G\_{t},\rho,\ell)\in\mathcal{M} on validation subsets V\_{t}\subseteq V Vt⊆VV\_{t}\subseteq V and returns one of them, \hat{M}\_{\pi} M^π\hat{M}\_{\pi}. HarnessKG solves the budgeted problem

\displaystyle\max\_{\pi} \displaystyle J(\hat{M}\_{\pi})\quad\text{s.t.}\quad|c\_{x}(G\_{t})|\leq L\quad\forall x,\ t\leq T, | | maxπ\displaystyle\max\_{\pi} | J⁡(M^π)s.t.|cx​(Gt)|≤L∀x,t≤T,\displaystyle J(\hat{M}\_{\pi})\quad\text{s.t.}\quad|c\_{x}(G\_{t})|\leq L\quad\forall x,\ t\leq T, | | (2) |

\displaystyle\textstyle\displaystyle\sum\_{t=1}^{T}|V\_{t}|\leq B,\qquad V\_{t}\subseteq V. | | | ∑t=1T|Vt|≤B,Vt⊆V.\displaystyle\textstyle\displaystyle\sum\_{t=1}^{T}|V\_{t}|\leq B,\qquad V\_{t}\subseteq V. | |

The last constraint confines all search feedback to validation. Because \rho ρ\rho and \ell ℓ\ell are fixed deterministic procedures parameterized by G GG, the search changes graph content, not model parameters. The search space is therefore the graph plus a bounded retrieval-policy block (§3.3).

#### Leakage control.

The search uses validation feedback both to revise memory artifacts and to select candidates. To separate these roles, validation is partitioned once into an authoring fold F\_{0} F0F\_{0} and a disjoint selection fold V\_{\mathrm{sel} } VselV\_{\mathrm{sel} }. Mutation and crossover receive failure traces and label-level credit from F\_{0} F0F\_{0} only, while V\_{\mathrm{sel} } VselV\_{\mathrm{sel} } provides numerical scores that are never verbalized back to the builder. The search controller may still use these scores for archive membership, parent and complementary-pair choice, screening, promotion, and final selection. Thus, the separation restricts builder-facing feedback, not adaptive selection. Test-set discipline is stated with the protocol in §4.

### 3.2 Authoring and Compilation

The builder does not write graph structure directly. Given the label inventory, the full training split ( D\_{\mathrm{tr} } DtrD\_{\mathrm{tr} }) as \langle ⟨\langleindex, text, label \rangle ⟩\rangle records, and one of four diversity directives, it returns a typed specification \sigma σ\sigma: per-label blocks of discriminative cues, training exemplar indices, distinguish rules naming a confusable label and the deciding difference, and optional task-wide rules.

Figure 2: A compiled hypergraph memory (Symptom2Disease). Each region is one hyperedge. Solid: a label (hexagon) with its discriminative cues (blue) or one exemplar. Dashed: two confusable labels and the rule (red diamond) that separates them. Squares: task-wide rules.

A deterministic compiler maps \sigma σ\sigma to G=\Gamma(\sigma,D\_{\mathrm{tr} }) G=Γ⁡(σ,Dtr)G=\Gamma(\sigma,D\_{\mathrm{tr} }). Cue blocks and confusion rules become typed supports\_label and confusion\_cluster relations in Fig. 1 (Fig. 2 shows a compiled graph); exemplars attach to their true training label, not a builder-proposed one. A normalizer caps cues, rules, and block sizes and, on closed-label tasks, canonicalizes labels against the inventory, so hallucinated labels cannot enter the graph. Because \Gamma Γ\Gamma is deterministic, \sigma σ\sigma is the reproducible, hashable genome used for caching and recombination. §6.2 tests whether the compiled structure matters beyond content by re-rendering the same information without graph traversal.

### 3.3 Retrieval and Rendering

The retrieval–rendering pair (\rho,\ell) (ρ,ℓ)(\rho,\ell) in Eq. (1) is deterministic, model-free, and fixed across tasks; retrieval combines exemplar similarity with graph-guided expansion over confusable labels. For a query, \rho ρ\rho strips the literal prefix and suffix shared by all training items, then ranks exemplar nodes by inverse document frequency (IDF)-weighted lexical overlap on word tokens and character trigrams; the searchable policy block can instead specify BM25, dense, or fused sparse–dense scoring. Retrieval keeps at most 2 exemplars per label, drawn only from the 14 labels with the highest-ranked best exemplar, preserving label diversity when near-duplicates of one label dominate the ranking.

Retrieval additionally traverses the graph when it contains at least 0.5 confusion\_cluster edges per label, a quality gate against expanding structure-poor memories; all reported artifacts pass it (2.32, 0.98, and 0.60 on S2D, USPTO, and LawBench). Starting from top-ranked exemplars and query-matching cues, traversal collects same-label demonstration hyperedges, follows leading labels to their confusable siblings, and returns one boundary exemplar and one distinguishing rule per sibling. Remaining budget is filled from the similarity ranking, so traversal only adds evidence; without an applicable sibling, \rho ρ\rho reduces to the similarity-only flat counterfactual in §6.2.

The renderer \ell ℓ\ell serializes the retrieved subgraph in a fixed order under budget L LL: cue and distinguish blocks for retrieved labels, global rules, selected exemplars, and finally boundary cases. It admits blocks greedily, drops whole blocks rather than truncating them, and orders exemplars by ascending similarity so the nearest demonstration sits adjacent to the query.

### 3.4 Evolutionary Search

The search maintains evaluated candidates, an item-level scoreboard s[c,i] s⁡[c,i]s[c,i], and an archive of complementary error profiles. It alternates between generating candidate specifications, evaluating them under a fixed budget, and promoting only candidates that keep outperforming their reference parent. It is seeded by 2 diverse Build calls on D\_{\mathrm{tr} } DtrD\_{\mathrm{tr} }, each evaluated on all of V VV.

#### Archive and parents.

A fully evaluated candidate enters the archive if it alone answers some validation item correctly, preserving complementary behavior rather than only the best mean. Parent sampling favors candidates covering more of this instance frontier (Agrawal et al. 2026; Mouret and Clune 2015); with the failure-driven revisions below, the builder thus retains and recombines what succeeded and rewrites what did not.

#### Mutation and recombination.

Model-authored edits are whole-specification rewrites, not diffs or graph commands, so recompilation keeps every candidate well formed. For parent p pp, the builder receives its specification and an F\_{0} F0F\_{0} failure pack (each error’s input, gold and predicted labels, gold-label presence in retrieved context, and ranked confusion pairs) and returns at most 3 strategy-diverse revisions within the same size envelope, forcing replacement or sharpening rather than accumulation. Only content-hash-novel revisions survive; with no F\_{0} F0F\_{0} failures, the builder instead compresses the specification while preserving decisions. Recombination requires no model call: with probability p\_{x}=0.6{} px=0.6p\_{x}=0.6{}, the search performs deterministic label-block crossover between the two archive members with the least-overlapping win sets, exchanging whole semantic units.

#### Budgeted screening.

Executor calls dominate cost, so candidates are deduplicated by content hash and evaluated on a successive-halving ladder that spends the full budget only on early evidence of improvement (Jamieson and Talwalkar 2016). Validation is partitioned once per seed into folds of \kappa=\min(25{},\lfloor|V|/2\rfloor) κ=min⁡(25,⌊|V|/2⌋)\kappa=\min(25{},\lfloor|V|/2\rfloor) items, the first being the authoring fold F\_{0} F0F\_{0} of §3.1; every candidate consumes the folds in the same order, so candidates at equal depth are scored on identical items. Each candidate is gated only against its reference, the incumbent it must beat (the parent of a mutation, the stronger member of a crossover, the incumbent for a restart build), by its paired wins minus losses \Delta Δ\Delta on the items both have been scored on. It is first screened on a failure-biased, 10-item minibatch and admitted iff \Delta\geq 1{} Δ≥1\Delta\geq 1{}; it then climbs one fold at a time, from F\_{0} F0F\_{0}, while \Delta\geq 0{} Δ≥0\Delta\geq 0{}, and otherwise spending on it stops permanently. A candidate that clears every fold has been scored on all of V VV (promotion).

#### Selection.

Only candidates scored on all of V VV are eligible, a set never empty because the seed builds are. A candidate halted on the ladder is discarded, never compared on a truncated mean, so an optimistic partial score cannot win. We rank the eligible candidates by a shrunk mean over the items outside the authoring fold,

\hat{\mu}\_{c}=\frac{\sum\_{i\in O\_{c} }s[c,i]+n\_{0}\bar{\mu} }{|O\_{c}|+n\_{0} }, | | μ^c=∑i∈Ocs⁡[c,i]+n0​μ¯|Oc|+n0,\hat{\mu}\_{c}=\frac{\sum\_{i\in O\_{c} }s[c,i]+n\_{0}\bar{\mu} }{|O\_{c}|+n\_{0} }, | | (3) |

where O\_{c} OcO\_{c} is the set of items outside F\_{0} F0F\_{0} on which c cc was scored ( V\_{\mathrm{sel} } VselV\_{\mathrm{sel} } for every eligible candidate), \bar{\mu} μ¯\bar{\mu} is the population mean, and n\_{0}=8{} n0=8n\_{0}=8{} is a pseudo-count fixed across tasks and seeds (Blum, Kalai, and Langford 1999; Dwork et al. 2015); ties favor less rendered context. Excluding F\_{0} F0F\_{0} is consequential: ranking by the mean over all of V VV would have selected a different artifact in six of our nine completed searches. Shrinkage, by contrast, cannot reorder eligible candidates, which share O\_{c} OcO\_{c} and \bar{\mu} μ¯\bar{\mu}; it only calibrates the reported validation estimate and ranks partially scored candidates when leftover budget completes the most promising one.

## 4 Experimental Setup

#### Tasks and metrics.

We reuse the tasks and the fixed train/validation/test split files distributed with Meta-Harness, which originate from MCE. Symptom2Disease (S2D; 200/50/212) maps English symptom narratives to one of 22 diagnoses, scored by accuracy (Barman 2023). USPTO-50k (50/30/100) is single-step retrosynthesis, scored by canonicalized exact set match on the reactant SMILES (Schneider, Stiefl, and Landrum 2016). LawBench (200/50/100) maps Chinese case facts to a subset of the 202-charge CAIL2018 catalog; search optimizes per-item atomic F1, and we report exact-set accuracy and micro-F1 (Fei et al. 2024).

#### Models.

Every system, including the re-run ACE, MCE, and Meta-Harness baselines, uses the same frozen gpt-oss-120b executor (OpenAI 2025) on one serving lane, with one answer call per item at temperature 0. This is the setting used for construction and validation, so every artifact is tested exactly as selected. The builder is Claude Sonnet 5 (Anthropic 2026b), invoked as an agentic CLI subprocess; it reads training files and the F\_{0} F0F\_{0} failure pack (§3.1), never test items. For LawBench charges absent from the training subset it may add conservative definitions from pretrained knowledge (§6.6). Re-run baselines keep their official optimizers: ACE uses the executor model for all roles; MCE and Meta-Harness use Claude Opus 4.8 (Anthropic 2026a) agents.

#### Budgets and baselines.

Each task receives B=9|V| B=9​|V|B=9|V| executor item-evaluations (450/270/450), shared between minibatch screens and full validation passes. HarnessKG and Meta-Harness each make 9 authoring calls per task; ACE and MCE run their official configurations. HarnessKG’s rendered memory is capped at L=9{,}000 L=9,000L=9{,}000 characters, and injected executor tokens are reported as Ctx. The measured baseline panel shares our executor, splits, evaluator, and single-call protocol: no memory, fixed demonstrations (unbounded, diagnostic only), BM25, dense retrieval (Robertson and Zaragoza 2009; Reimers and Gurevych 2019), and the structured retrievers of §2.

#### Protocol.

Search sees training and validation data only. Test data is touched only after an artifact is frozen: each system receives one primary held-out evaluation, and later diagnostics reuse the frozen artifacts without rebuilding or reselection. Results are means over three authoring seeds (42, 43, 44) unless a seed is given. Search orchestration is deterministic given cached model outputs (fixed hash seed; specifications, artifacts, and scores cached by content hash). All retrieval, rendering, and search constants are harness-level defaults, identical across tasks, seeds, and candidates; none was tuned per dataset or on test data, and the searchable retrieval policy (§3.3) is left at its default in every reported run. Exact model identifiers, decoding settings, and the value, function, and provenance of every constant are in the appendix.

## 5 Results

We follow the Meta-Harness text-classification evaluation (Lee et al. 2026), itself built on ACE and MCE (Zhang et al. 2026b; Ye et al. 2026), under the protocol of §4. Construction cost and the full online panel are in the appendix.

| | Datasets | Avg. |
|---|---|---|
| Harness | S2D | USPTO | LawBench | Acc. |

\pm \pm \pm \pm | ACE | 76.4 ±\pm 0.9 | 12.0 ±\pm 4.6 | 39.3 ±\pm 2.1 | 42.6 ±\pm 1.5 |

\pm \pm \pm \pm | MCE | 81.0 ±\pm 2.7 | 23.7 ±\pm 2.1 | 49.7 ±\pm 1.5 | 51.4 ±\pm 0.6 |

| Meta-Harness‡ | 88.2 | 18.0 | 49.0 | 51.7 |

\pm \pm \pm \pm | HarnessKG (ours) | 87.4 ±\pm 1.4 | 21.3 ±\pm 2.5 | 53.3 ±\pm 3.8 | 54.0 ±\pm 1.7 |

- | Paired difference (pp), HarnessKG −- baseline, on the shared items; item-clustered 95% CI |

| vs. MCE | +6.4 [+3.1, +10.1] | -2.3 [-6.0, +1.0] | +3.7 [-0.7, +8.3] | +2.6 [+0.4, +4.9] |
|---|---|---|---|---|
| vs. ACE | +11.0 [+7.1, +15.1] | +9.3 [+4.3, +14.7] | +14.0 [+6.7, +21.7] | +11.4 [+8.1, +14.8] |

Table 1: Primary multi-seed offline comparison with re-run baselines (test accuracy, %): mean \pm ±\pm sample s.d. over the three seeds; ‡ marks the single-seed Meta-Harness anchor. All systems score the same held-out items on one serving lane. The bottom block estimates paired HarnessKG - −-baseline differences with an item-clustered bootstrap (10,000 resamples); per-seed cells in the appendix. The memory-free floor on these same items and lane is 66.5 \pm ±\pm 0.9 / 12.0 \pm ±\pm 1.7 / 9.3 \pm ±\pm 2.1 (triad 29.3 \pm ±\pm 0.5)

#### Primary offline comparison.

All baselines are re-run from their official implementations under the shared protocol and lane (Table 1). HarnessKG improves over ACE on all three tasks (average +11.4 pp, every paired interval excluding zero) and has the highest three-task average (54.0 \pm ±\pm 1.7 versus MCE’s 51.4 \pm ±\pm 0.6). Against the stronger MCE the picture is mixed: the S2D gain is clear (+6.4 pp, item-level sign test p<0.001 p<0.001p<0.001), whereas USPTO (-2.3 pp, CI [-6.0, +1.0]) and LawBench (+3.7 pp, CI [-0.7, +8.3]) are statistically indistinguishable. LawBench per-seed differences ( +7 +7+7, -2 −2-2, +6 +6+6 pp) are volatile, and we do not claim the triad-average margin over MCE (+2.6 pp): its item-clustered and seed-level intervals disagree. One asymmetry favors the baselines: our memory is authored by Claude Sonnet 5, while the re-run MCE and Meta-Harness optimizers use the stronger Claude Opus 4.8 (§4).

Every seed scores every held-out item, so we emphasize paired comparisons on shared items, which give tighter intervals than marginal ones. With three seeds, the \pm ±\pm values are descriptive, not inferential.

| | Datasets | Avg. |

\downarrow | Retriever | S2D | USPTO | Law | Acc | Ctx ↓\downarrow |

| No memory | 65.1 | 8.0 | 6.0 | 26.4 | 0.04k |
|---|---|---|---|---|---|
| Few-shot (all) | 78.8 | 13.0 | 29.0 | 40.3 | 12.5k |
| BM25 | 85.8 | 18.0 | 33.0 | 45.6 | 2.65k |
| Dense retrieval | 87.3 | 14.0 | 22.0 | 41.1 | 2.46k |
| GraphRAG | 71.7 | 12.0 | 17.0 | 33.6 | 2.80k |
| LightRAG | 77.4 | 9.0 | 15.0 | 33.8 | 3.08k |
| HippoRAG | 84.0 | 15.0 | 23.0 | 40.7 | 2.35k |
| HyperGraphRAG | 69.3 | 12.0 | 15.0 | 32.1 | 3.22k |
| SAGE | 86.3 | 17.0 | 24.0 | 42.4 | 2.49k |
| HarnessKG (no evolution) | 84.9 | 19.0 | 52.0 | 52.0 | 4.34k |
| HarnessKG (offline) | 88.7 | 24.0 | 55.0 | 55.9 | 4.30k |

Table 2: Retrieval and structured-RAG baselines (test accuracy, %; seed 42). HarnessKG (no evolution) is generation 0 of the run whose selected artifact is reported in the last row; the two rows are item-paired on one serving lane. Ctx denotes mean injected executor tokens.

#### Retrieval and structured-RAG baselines.

Each structured retriever in Table 2 uses its paper’s recommended configuration. BM25 is the strongest baseline retriever on average: explicit entities and relations alone do not beat lexical retrieval here. HarnessKG has the best point estimate on every task, and its value tracks the task regime. On near-ceiling S2D, similarity retrieval already finds the discriminative signal and the graph only matches it. On USPTO, copying neighbors fails while authored reaction cues succeed. On LawBench, a large closed vocabulary and fine-grained multi-label distinctions make the answer contract, label cues, and confusion rules most useful; part of this margin over corpus-only retrievers reflects charge definitions the builder adds from pretrained knowledge (§4). The generation-0 memory already exceeds BM25 on average (52.0 vs. 45.6), and population search adds a further 3.9 points at nearly identical injected context (4.34k vs. 4.30k tokens). The last two rows differ only in whether the population search ran; it is never worse on any task, and pooled over the 412 shared items it fixes 29 predictions and breaks 13 ( p=.020 p=.020p=.020, exact McNemar). Test accuracy also rises monotonically with the builder’s training-data dose after raw validation saturates, so more source data improves generalization beyond the first validation-optimal candidates (appendix). §6.2 isolates the structural part of the gain.

#### Robustness in the online setting.

HarnessKG targets offline authoring, but the same substrate supports streaming: the online variant keeps only the builder, dropping the population, archive, and validation selection, and revises the graph every 10 items, applying every revision as emitted. Under Zhang et al. (2026b)’s prequential protocol (memory begins empty; every prediction is scored before its label is revealed), online HarnessKG averages 52.1% against Meta-Harness’s reported 48.6% on less than one-third the injected context (3.6k vs. 11.4k tokens), winning the two harder tasks. The comparison is descriptive, not causal: reported harnesses freeze memory after updating on the labeled training stream, a laxer protocol (Lee et al. 2026).

#### Generality: self-authoring.

§6.5 tests dependence on the executor; here we test dependence on the builder by replacing Sonnet with gpt-oss-120b, so builder and executor are the same frozen model. This recovers most of the benefit, matching S2D near ceiling and trailing on the harder tasks (appendix).

## 6 Ablations and Analysis

Each subsection reuses the frozen artifacts of §5 without rebuilding or reselection. They use the seed-42 artifacts, except executor transfer and LawBench coverage, which use all three seeds. Table 3 collects the paired counterfactuals; contingency tables and selection calibration are in the appendix.

\Delta | | Δ\Delta accuracy (pp) | | |

w/l p | Counterfactual | S2D | USPTO | Law | Pool | w/lw/l | pp |

1.2\!\times\!10^{-24} | No memory | +20.3 | +13.0 | +46.0 | +24.8 | 109/7 | ×10−241.2\!\times\!10^{-24} |

| Flat rendering | +2.1 | +1.0 | +3.5 | +2.2 | 45/27 | .044 |

- | Binarized | −-0.2 | +3.0 | +5.5 | +1.9 | 52/36 | .109 |

6.9\!\times\!10^{-5} | Text memory | +3.8 | +6.0 | +12.0 | +6.3 | 34/8 | ×10−56.9\!\times\!10^{-5} |

N | Best-of-NN | +4.7 | +3.0 | +1.0 | +3.4 | 27/13 | .038 |

Table 3: Paired counterfactuals (seed 42): HarnessKG minus each counterfactual on the same held-out items. w/l w/lw/l: pooled discordants (HarnessKG-only/counterfactual-only correct); p pp: exact McNemar. Flat and binarized rows pool both decoding temperatures.

### 6.1 Removing the Selected Memory

Selected memory drives the gains (Table 3): relative to the no-memory ablation, it fixes far more items than it breaks on every task. All exact McNemar tests (McNemar 1947) reject equal discordance, with effects large by Cohen’s convention. They are near the ceiling on USPTO and LawBench, where the ablated arm almost never wins (109/7 pooled discordants). Every regression occurs on an item whose correct answer was already present in context, which indicates executor interference, not missing evidence. No fixed USPTO item contains the gold reactant SMILES verbatim, so gains come from authored regularities, not memorized copying. They also come from how the representation organizes that content (§6.2–6.3).

### 6.2 Does the Graph Structure Contribute?

Removing all memory mixes the authored content with the graph structure that stores it. A content-identical usage counterfactual separates them: it serializes the same content without graph traversal and compares the two renderings item by item (Table 3).

The structural contribution is confined to LawBench: graph-guided rendering beats flat serialization by 3.5 pp (13/6 discordants). On the two single-label tasks the counterfactual is not distinguishable from zero, and pooling the three tasks is inconclusive ( + ++2.2 pp; the item-clustered 95% CI [0.0, + ++4.4] touches zero, as shots reuse items). LawBench alone has set-valued targets, so it is the only task whose output gives relational grouping something to preserve.

We also binarized the winning hypergraphs, projecting every hyperedge of arity above two onto its pairs with identical content and retriever: the pooled difference favors the hypergraph but is not significant ( + ++1.9 pp, 52/36 discordants, p=.109 p=.109p=.109).

### 6.3 Is the Representation Load-Bearing?

§6.2 re-renders a single graph, so it cannot exclude text as an equally effective container. We therefore re-ran the entire search with a structured-markdown memory in place of the compiled hypergraph, holding everything else fixed (builder, splits, budget, prompt scaffold, context cap, exemplar retrieval, executor lane, and evaluation items). An audit confirms that the winning text artifact contains no concept nodes, no confusion\_cluster relations, and no hyperedges of arity greater than two.

The graph wins on every task and by +6.3 pp pooled (Table 3). Per task, the interval clears zero on USPTO and LawBench and touches it on S2D ( p=.115 p=.115p=.115).

### 6.4 Does the Evolutionary Search Matter?

Generation 0 (Table 2) removes the search but also most of its authoring calls. A budget-matched best-of- N NN control keeps them: N{=}9 N=9N{=}9 independent specifications from the same builder, with the same item budget, fold partition, and selection statistic, but no failure feedback, crossover, archive, or successive halving. It averages 53.0% against 55.9% for the search at similar injected context (4.29k vs. 4.30k tokens). The paired gain of the search is +3.4 pp pooled (Table 3), but no task resolves it alone ( p=.052 p=.052p=.052, .375, and 1.0). The control is single-seed, so we claim only that the search as a whole improves on repeated sampling, and we attribute the gain to no individual operator.

### 6.5 Is the Memory Tied to Its Authoring Executor?

Everything so far holds the executor fixed, so the authored content could encode gpt-oss-120b idiosyncrasies. The frozen winners of Table 1 are therefore served unmodified to a second frozen executor, DeepSeek-V4-Flash (Table 4).

\Delta w/l | Task | No mem. | HarnessKG + DSV4 | Δ\Delta | w/lw/l |

\pm | S2D | 71.2 | 86.5 ±\pm 2.6 | +15.3 | 131/34 |

\pm | USPTO | 12.0 | 26.0 ±\pm 4.4 | +14.0 | 51/9 |

\pm | LawBench | 13.0 | 64.7 ±\pm 1.5 | +51.7 | 156/1 |

\pm | Avg | 32.1 | 59.0 ±\pm 1.2 | +27.0 | 338/44 |

Table 4: Portability to a second executor (test accuracy, %): frozen HarnessKG winners served unmodified to DeepSeek-V4-Flash (DSV4) against a paired no-memory arm. Mean \pm ±\pm sample s.d. over the three seeds; w/l w/lw/l: pooled discordants over 1,236 paired shots. All nine per-seed exact McNemar tests reject equal discordance ( p\leq.049 p≤.049p\leq.049).

The transferred memory helps on every task and seed, with losses confined to a handful of items on the two harder tasks, and LawBench set-level micro-F1 rises from .239 to .728 \pm ±\pm .015. Gains match the memory-removal effect on the authoring executor (§6.1) even though DeepSeek-V4-Flash starts from a stronger no-memory floor. The search thus selects transferable task knowledge, not a prompt tuned to one model’s quirks, though searching directly against DeepSeek-V4-Flash could do better still.

### 6.6 Coverage and Generalization on LawBench

The LawBench split files are fixed (§4), so the seed only permutes them and the coverage partition is the same in every run; we pool the three independently searched memories over it. Exact accuracy falls monotonically from fully observed charge sets (72.6) to new combinations (48.5) to a train-unseen charge (30.3). Even so, memory solves 20/84 pooled cases containing a charge that appears in neither the training nor the validation file, and recovers 30/93 (32.3%) of atomic charge instances it never saw. The memory-free arm solves 0/28 such cases and recovers 0/31 unseen atomic charge instances: the answer contract and authored definitions generalize beyond training.

## 7 Limitations

The primary comparison rests on three authoring seeds on one lane (Meta-Harness stays a single-seed anchor); intervals cluster on items, so results generalize to new items, not new authoring runs, and the USPTO/LawBench differences against MCE are unresolved. Operators are not ablated individually: searching this artifact class beats building once, though the population machinery need not be the budget’s best use. Text-memory control (§6.3) uses a single seed. Native-temperature-1 replay shifts the triad average from 54.0 \pm ±\pm 1.7 to 53.8 \pm ±\pm 1.6 (a robustness bound, not a comparison); the study covers single-call prediction tasks with one primary executor and a proprietary builder.

## 8 Conclusion

HarnessKG evolves external graph memory for a frozen language model: an LLM builder writes typed specifications, a deterministic compiler creates hypergraphs, and item-level Pareto search selects artifacts using validation predictions. When re-run against ACE, MCE, and Meta-Harness on the same executor and serving lane, HarnessKG achieves the best average across three task regimes, while paired removal tests attribute the gains to the selected memory. The graph is inspectable, the frozen artifact transfers unchanged across executors, and the search requires neither human feedback nor gradients. Moreover, the executor can author its own memory, demonstrating that evolved graph memory is a practical improvement axis alongside weight updates.

## Ethical Statement

This work uses only public benchmarks and involves no human subjects or personal data. Although two tasks concern medical diagnosis and legal charge prediction, our systems are research artifacts, not validated for clinical or legal use. Memory authored from training data may inherit its biases; since every rule is an inspectable graph node, it can be audited or removed.

## Acknowledgments

This work was partially supported by SYSTEC – Systems and Technologies Center (UID/00147 | || DOI 10.54499/UID/00147/2025) and ARISE – Associate Laboratory Advanced Production and Intelligent Systems (DOI 10.54499/LA/P/0112/2020), both funded by Fundação para a Ciência e a Tecnologia (FCT), through the national funds; and in part by the Project F2forALL, co-financed by European Union through the Programa Regional do Norte (NORTE 2030), within Portugal 2030, under Grant NORTE2030-FEDER-02700700.
