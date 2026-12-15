# 原文存档｜RefCompiler: Compiling Declarative Specifications over Opaque Data References for Tool-Augmented LLM Agents

> 来源：arXiv 2612.18054（独立研究者）　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.18054
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

### Abstract

Tool-augmented large language model (LLM) agents increasingly query structured tabular databases to generate interactive visualizations and analytical reports. However, achieving faithful data-bound artifact synthesis remains difficult because existing pipelines either copy raw tables through the token stream or execute unconstrained code in privileged containers. We propose RefCompiler, a reference-mediated compilation framework that enables exact, sandbox-free artifact synthesis over opaque data handles at constant prompt complexity in row count. Specifically, tool outputs remain in a session-scoped store behind unguessable handles exposing only compact column-schema digests, while the model authors declarative specifications and derivations in a total columnar language. An in-process compiler resolves authoring errors via privacy-preserving source-mapped diagnostics and lowers verified specifications one-way into target renderers without returning cell payloads to the model. Across multi-domain benchmarks and four LLM tiers, RefCompiler attains 97.9% exact numerical fidelity with zero transcription drift, cuts context tokens by up to 99.3%, and prevents cell-level prompt injection without container overhead.

### Keywords: LLM Agents, Tool Use, Domain-Specific Languages, Language-Based Isolation, Variable Indirection, Compiler Feedback, Information-Flow Control, Tabular Data

zhanxch@foxmail.com Czile@foxmail.com

## 1 Introduction

Large language model (LLM) agents equipped with external tools have become standard interfaces for interactive data analysis and decision support (Yao et al., 2023; Schick et al., 2023; Yan et al., 2025). Beyond returning plain-text answers, modern analytical workflows require agents to transform retrieved tabular datasets into structured artifacts such as charts and summary tables (Satyanarayan et al., 2017; Chen et al., 2025). Despite rapid advances in general function calling, faithfully grounding generated specifications in tool-returned tables remains a critical challenge. We formalize this problem as data-bound artifact synthesis: mapping session tables and user analytical intents into schema-valid, numerically exact specifications under bounded context and untrusted cell inputs. Solving this problem is vital for financial, operational, and client-side systems, where silent numerical drift, prompt-injection leaks, or heavy container dependencies are unacceptable.

Figure 1: Comparison of data-bound artifact synthesis paradigms. (a) In-context transcription copies raw cells through the LLM twice, causing \Omega(nk) Ω⁡(n​k)\Omega(nk) token cost, value drift, and prompt injection. (b) Imperative sandboxing relies on OS containers and ad-hoc edge-case scripts. (c) RefCompiler pairs opaque handle digests with a total columnar language, source-mapped diagnostics, and one-way lowering.

Prior work approaches data-bound artifact synthesis mainly along two paradigms. The first route, in-context transcription (Dibia, 2023; Wang et al., 2024c), serializes raw tool tables into the prompt and asks the model to re-emit numeric arrays inside JSON specifications. Passing bulk numbers through an autoregressive token generator incurs \Omega(nk) Ω⁡(n​k)\Omega(nk) context tokens, introduces silent floating-point and column-order drift, and exposes the planner to cell-level prompt injection (Debenedetti et al., 2024). The second route, imperative code sandboxing (Wang et al., 2024b; Qiao et al., 2024; Yang et al., 2024; Zhang et al., 2025), executes generated Python scripts in isolated processes, requiring OS containers unavailable on restricted hosts while leaving null-propagation and causal-window subtleties to ad-hoc scripts.

A third, compiler-inspired direction decouples control reasoning from bulk payloads through pass-by-reference variable indirection. Keeping tabular values outside the prompt window preserves constant prompt complexity with respect to row count and prevents token-copying errors. This paradigm evolved from symbolic tool-output placeholders in LLMCompiler (Kim et al., 2024) and EvoC2F (Wei and others, 2026) toward capability-tracked variable stores in FIDES (Costa et al., 2025) and CaMeL (Debenedetti et al., 2025). Its ultimate goal is to let agents compose rich, verifiable analytical artifacts directly over opaque data references without privileged execution sandboxes.

However, existing pass-by-reference agent architectures still fall short of compositional analytical authorship. Current frameworks uniformly treat symbolic handles as passive transport tokens routed unchanged between pre-defined tools or quarantined secondary LLM calls. Because passive handles lack a statically verifiable computation algebra, agents cannot express custom rolling windows, cross-column ratios, or multi-layer visual bindings without unpacking raw rows or invoking Turing-complete interpreters.

To resolve this limitation, we propose RefCompiler, a reference-mediated compilation framework that unifies variable indirection with language-based isolation (Schneider et al., 2001) for exact, sandbox-free artifact synthesis. Rather than passing inert tokens between fixed tools, RefCompiler registers tool tables behind session-scoped handles exposing O(k) O⁡(k)O(k) schema digests and equips the model with a total columnar expression language. The model authors declarative specifications with topological with-block derivations, and an in-process compiler guides black-box self-debugging through source-mapped diagnostics. Verified specifications are then populated from the store, scanned against smuggled external beacons, and lowered one-way into target renderers.

Figure 1 contrasts RefCompiler with prior synthesis paradigms. Unlike inline transcription and imperative sandboxes, RefCompiler separates agent execution into a schema-only symbolic control channel and a direct store-to-compiler vector channel. Compiler feedback returns strictly as cell-free positional diagnostics, whereas materialized data artifacts travel strictly forward to the client UI. This asymmetric architecture eliminates token-copy drift, removes OS sandbox dependencies, compresses prompt growth to O(1) O⁡(1)O(1) in row cardinality, and blocks cell-level prompt injection.

Comprehensive experiments across four analytical domains, three target formats, and four LLM tiers validate the advantages of RefCompiler. On our main benchmark, RefCompiler achieves 97.9% exact numerical fidelity with 0.0\text{\textperthousand} 0.0​‰0.0\text{\textperthousand} transcription drift, outperforming schema-repaired inline generation by +37.5 percentage points and CodeAct by +12.0 points. As dataset size grows to 5{,}000 5,0005{,}000 rows, RefCompiler maintains a flat prompt footprint and cuts context tokens by 99.3% while inline transcription collapses under truncation. Source-mapped diagnostics boost two-turn repair exactness on complex multi-handle specifications from 13.9% to 97.2%, with compilation running 39\times 39×39\times faster than Python subprocess sandboxes. Under adversarial cell-level prompt injection and beacon smuggling, RefCompiler lowers attack success to 0.0% while retaining 96.9% clean analytical utility.

In summary, elevating opaque data handles into operands of a total, compiler-diagnosed declarative language enables faithful, low-context, and secure analytical agents without code sandboxes. The contributions of this work are as follows:

- •

Reference-Mediated Synthesis Framework and Theory. We formalize data-bound artifact synthesis and propose RefCompiler to decouple symbolic specification authorship from out-of-context tabular storage. We prove asymptotic token and exponential transcription-decay separations alongside formal guarantees of sandbox-free termination and cell-level non-interference.

- •

Total Columnar Language and Source-Mapped Compiler. We design a side-effect-free 55-function columnar algebra with Kleene three-valued null closure shared across ECharts, Vega-Lite, and analytical table compilers. We also introduce grown-span offset demangling to enable accurate black-box self-debugging across multiple handles without disclosing cell contents.

- •

Comprehensive Multi-Domain and Adversarial Evaluation. We benchmark RefCompiler over 2{,}112 2,1122{,}112 multi-turn agent episodes spanning four domains, four LLM tiers, cardinality scaling, and adversarial injection attacks. Results demonstrate consistent improvements in numerical exactness, token economy, millisecond compile latency, and zero-exfiltration security.

## 2 Related Work

### 2.1 Action Spaces for Data-Centric LLM Agents

Designing an effective action space for tabular analysis requires balancing compositional expressiveness against execution isolation and context efficiency. Along the in-context serialization route, tabular reasoning frameworks such as Chain-of-Table (Wang et al., 2024c) and declarative visualization generators like LIDA (Dibia, 2023) serialize intermediate tables directly into the prompt window. Although purely text-based, this route forces autoregressive models to copy numerical arrays token by token, causing \Omega(nk) Ω⁡(n​k)\Omega(nk) prompt growth and silent numerical drift on multi-hundred-row datasets. Along the imperative code execution route, CodeAct (Wang et al., 2024b), TaskWeaver (Qiao et al., 2024), Data Interpreter (Hong et al., 2024), MatPlotAgent (Yang et al., 2024), and Recursive Language Models (Zhang et al., 2025) manipulate externalized variables inside stateful Python REPLs or paged environments (Packer et al., 2023). While avoiding raw-value transcription, Turing-complete Python mandates containerized OS sandboxes unavailable in restricted client runtimes and leaves delicate causal-window and missing-value invariants to ad-hoc generated scripts. A third compiler-orchestrated tool route, exemplified by LLMCompiler (Kim et al., 2024) and EvoC2F (Wei and others, 2026), compiles parallel tool plans over symbolic output placeholders ($1, $2), yet restricts placeholders to passive transport arguments between pre-built tools. RefCompiler advances this third route by turning opaque data handles into first-class operands of a total, sandbox-free columnar DSL.

### 2.2 Variable Indirection and Agent Information-Flow Control

Protecting tool-using agents against untrusted external data has motivated structural isolation mechanisms beyond prompt-level guardrails (Debenedetti et al., 2024). Along the runtime hub-isolation route, IsolateGPT (Wu et al., 2025) enforces process boundaries across multi-application agent hubs, but it cannot prevent untrusted tabular cells from hijacking control flow once a table enters an active analytical session. Along the information-flow control (IFC) route, CaMeL (Debenedetti et al., 2025) and FIDES (Costa et al., 2025) introduce capability tags and variable indirection stores so untrusted tool outputs stay out of the privileged planner’s context. However, whenever untrusted records must be transformed or summarized, general Dual-LLM IFC architectures invoke a quarantined secondary LLM or restricted imperative interpreter, multiplying inference latency and token cost. Focusing on structured tabular synthesis, RefCompiler achieves deterministic cell-level non-interference and post-injection beacon blocking in a single compilation pass with zero secondary LLM calls.

### 2.3 Constrained Decoding and Compiler-Guided Self-Debugging

Ensuring syntactic and semantic validity in LLM-generated specifications follows either decoding-time restriction or post-hoc verification feedback. Along the grammar-constrained decoding route, systems such as Outlines (Willard and Louf, 2023), SynCode (Ugare et al., 2024), and Grammar-Aligned Decoding (Park et al., 2025) mask invalid token logits using context-free grammars. Despite guaranteeing surface syntax, logit masking requires white-box token probabilities unavailable on commercial reasoning APIs and cannot check context-sensitive schema properties such as handle ownership, column existence, or DAG acyclicity. Along the iterative feedback route, Self-Debugging (Chen et al., 2024), Generative Compilation (Mündler-Sasahara et al., 2026), Data Formulator 2 (Wang et al., 2024a), and VisEval (Chen et al., 2025) repair candidate outputs using compiler or runtime diagnostics. Standard Python tracebacks, however, either leak raw cell values into the repair prompt or report offsets on internal desugared code. RefCompiler bridges black-box self-debugging with variable indirection through multi-token span-remapped diagnostics that pinpoint schema and syntax faults while disclosing zero cell values.

## 3 Methodology

The overarching design objective of RefCompiler is to enable expressive, numerically exact data-bound artifact synthesis while isolating raw tabular cells from both the LLM token stream and unconstrained host execution. Figure 2 presents an overview of our reference-mediated compilation framework. Specifically, tool-returned tables are registered in a session-scoped store that exposes only compact column-schema digests to the planner. Over these opaque handles, the model authors a declarative specification encoding multi-step vector derivations and target visual or tabular bindings in a total columnar language. A staged pure compiler verifies structural and domain invariants, emits privacy-preserving source-mapped diagnostics when verification fails, and lowers valid specifications one-way into target artifacts.

Figure 2: Overview of the RefCompiler compilation workflow. All target plugins share a unified frame-and-expression evaluation core (Stages 4 and 5). Data-bearing artifacts flow strictly one-way to the renderer, while only cell-free source-mapped diagnostics return to the LLM on failure.

### 3.1 Problem Formulation and Preliminaries

Consider an interaction episode where a user poses an analytical query q qq over structured tool outputs. Each tool query returns a tabular dataset D\in\mathcal{V}^{n\times k} D∈𝒱n×kD\in\mathcal{V}^{n\times k} with n\geq 1 n≥1n\geq 1 rows and k\geq 1 k≥1k\geq 1 named columns (c\_{1},\dots,c\_{k}) (c1,…,ck)(c\_{1},\dots,c\_{k}) over the finite JSON scalar domain \mathcal{V}=\mathbb{R}\_{\text{fin} }\cup\Sigma^{*}\cup\{0,1,\texttt{null}\} 𝒱=ℝfin∪Σ∗∪{0,1,null}\mathcal{V}=\mathbb{R}\_{\text{fin} }\cup\Sigma^{*}\cup\{0,1,\texttt{null}\}, where \mathbb{R}\_{\text{fin} } ℝfin\mathbb{R}\_{\text{fin} } excludes NaN and \pm\infty ±∞\pm\infty.

### Definition 3.1 (Data-Bound Artifact Synthesis).

Given query q qq and session datasets \mathcal{D}=\{D^{(1)},\dots,D^{(m)}\} 𝒟={D(1),…,D(m)}\mathcal{D}=\{D^{(1)},\dots,D^{(m)}\}, an agent policy \pi\_{\theta} πθ\pi\_{\theta} synthesizes a structured target artifact A AA. A synthesized artifact is faithful if it satisfies structural validity A\in\mathcal{L}\_{\text{target} } A∈ℒtargetA\in\mathcal{L}\_{\text{target} } and numerical exactness \Pi(A)=f\_{q}(\mathcal{D}) Π​(A)=fq​(𝒟)\Pi(A)=f\_{q}(\mathcal{D}), where f\_{q} fqf\_{q} is the ground-truth query transformation.

Under in-context transcription, \pi\_{\theta} πθ\pi\_{\theta} observes serialized cells \sigma(D) σ⁡(D)\sigma(D) and emits literal output arrays \widehat{Y}\in\mathcal{V}^{n\times r} Y^∈𝒱n×r\widehat{Y}\in\mathcal{V}^{n\times r}. Under RefCompiler, \pi\_{\theta} πθ\pi\_{\theta} observes only a compact schema digest \delta(D) δ⁡(D)\delta(D) and emits a symbolic specification S SS, which a deterministic compiler lowers into A=\mathcal{C}(S,\mathcal{D}) A=𝒞⁡(S,𝒟)A=\mathcal{C}(S,\mathcal{D}). Formalizing both protocols yields a sharp asymptotic separation (proof in Appendix A):

### Proposition 3.1 (Complexity and Fidelity Separation).

Let D\in\mathcal{V}^{n\times k} D∈𝒱n×kD\in\mathcal{V}^{n\times k} require at least b\geq 1 b≥1b\geq 1 tokens per serialized scalar, and suppose an in-context policy re-emits r\geq 1 r≥1r\geq 1 columns across T\geq 1 T≥1T\geq 1 turns with conditional per-cell corruption floor \epsilon\in(0,1) ϵ∈(0,1)\epsilon\in(0,1). Then:

- 1.

In-Context Cost and Decay. In-context transcription consumes \mathcal{T}\_{\text{inline} }\geq bn(Tk+r)=\Omega(nk) 𝒯inline≥b​n​(T​k+r)=Ω⁡(n​k)\mathcal{T}\_{\text{inline} }\geq bn(Tk+r)=\Omega(nk) tokens, and its whole-artifact exactness decays exponentially:

\Pr\big[\Pi(A\_{\text{inline} })=f\_{q}(D)\big]\leq(1-\epsilon)^{nr}\leq e^{-\epsilon nr}. | | Pr[Π(Ainline)=fq(D)]≤(1−ϵ)n​r≤e−ϵ​n​r.\Pr\big[\Pi(A\_{\text{inline} })=f\_{q}(D)\big]\leq(1-\epsilon)^{nr}\leq e^{-\epsilon nr}. | | (1) |

- 2.

Reference-Compiled Invariance. Under RefCompiler, the prompt digest satisfies |\delta(D)|=O(k) |δ⁡(D)|=O⁡(k)|\delta(D)|=O(k) ( O(1) O⁡(1)O(1) in n nn), and total trajectory tokens satisfy \mathcal{T}\_{\text{ref} }=O(T(k+|S|)) 𝒯ref=O⁡(T⁡(k+|S|))\mathcal{T}\_{\text{ref} }=O(T(k+|S|)) independent of n nn. Moreover, every well-typed specification S SS encoding f\_{q} fqf\_{q} achieves zero transcription drift ( \Pr[\Pi(\mathcal{C}(S,D))=f\_{q}(D)]=1 Pr[Π(𝒞(S,D))=fq(D)]=1\Pr[\Pi(\mathcal{C}(S,D))=f\_{q}(D)]=1).

Threat Model. Following AgentDojo (Debenedetti et al., 2024), CaMeL (Debenedetti et al., 2025), and FIDES (Costa et al., 2025), user queries and tool schemas are trusted, whereas interior string cells of D DD are untrusted. Adversarial cells may attempt to exfiltrate sibling columns, smuggle external network beacons, sabotage output metrics, or trigger algorithmic denial-of-service (DoS).

### 3.2 Opaque Handle Indirection and Frame Derivation

Decoupling reasoning cost from dataset cardinality requires representing tabular state symbolically without sacrificing multi-step analytical composition. Existing pass-by-reference orchestrators (Kim et al., 2024; Costa et al., 2025) expose opaque handles as inert tool arguments, preventing the planner from composing derived columns across multiple tables.

In RefCompiler, dataset registration validates scalar finiteness, deep-copies column arrays, and mints an unguessable 48-bit handle h=\texttt{ds-}\langle\text{12-hex}\rangle h=ds-​⟨12-hex⟩h=\texttt{ds-}\langle\text{12-hex}\rangle stored under double-key ownership (\text{user\_id},\text{session\_id}) (user\_id,session\_id)(\text{user\_id},\text{session\_id}). The planner receives only the schema digest

\delta(D)=\big(h,\;n,\;\{(c\_{j},\tau\_{j},\nu\_{j})\}\_{j=1}^{k},\;(v\_{1,1},v\_{n,1})\big), | | δ⁡(D)=(h,n,{(cj,τj,νj)}j=1k,(v1,1,vn,1)),\delta(D)=\big(h,\;n,\;\{(c\_{j},\tau\_{j},\nu\_{j})\}\_{j=1}^{k},\;(v\_{1,1},v\_{n,1})\big), | |

recording column identifiers c\_{j} cjc\_{j}, primitive type tags \tau\_{j} τj\tau\_{j}, null counts \nu\_{j} νj\nu\_{j}, and optional index boundary endpoints while withholding all interior cells. Over active handles, RefCompiler supports three compositional routing tiers. Agents can write direct slot expressions for single-step transforms, topological with-block DAGs for multi-column derivations, or lineage-annotated materializations for cross-turn reuse.

To guarantee uniform semantics across heterogeneous targets, RefCompiler enforces a single evaluation surface: target compilers for ECharts, Vega-Lite, and analytical tables never parse expressions directly and instead delegate all handle resolution and evaluation to a shared frame engine. Consequently, symbolic indirection achieves constant prompt complexity while supporting arbitrary DAG compositions across multiple output grammars.

### 3.3 Total Columnar Algebra and Three-Valued Closure

Replacing OS-level code sandboxes with language-based isolation requires an expression language that is expressive enough for domain analytics yet provably total and side-effect-free. Imperative Python agents (Wang et al., 2024b; Qiao et al., 2024) rely on unconstrained loops and ad-hoc library calls, creating both container security dependencies and inconsistent missing-value or rolling-window behavior.

RefCompiler restricts expressions to a whitelisted pure AST over a curated 55-function analytic catalog chosen from the flat intersection of SQL:2011 window functions and DataFrame idioms (Appendix B). The catalog spans eight strata: mathematical transforms, null hygiene, lag/lead shifts, causal trailing windows, cumulative scans, exponential smoothing, scalar reductions (which auto-broadcast inside vector arithmetic), ranking, and string/ISO-date operations. Five parse-time guards enforce bounded character length ( L\_{e} LeL\_{e}), AST depth ( H HH), literal magnitude, exponent bounds, and compile-time integer literal window sizes w\in[1,W] w∈[1,W]w\in[1,W].

All operators obey total algebraic closure over \mathcal{V}^{n} 𝒱n\mathcal{V}^{n}. Arithmetic domain violations (such as division by zero or negative logarithms) evaluate deterministically to null rather than throwing exceptions, logical connectives follow Kleene three-valued truth tables (Kleene, 1952), and rolling windows enforce strict trailing causality with completeness threshold \text{min\_periods}=w min\_periods=w\text{min\_periods}=w. These constraints guarantee sandbox-free termination and determinism (proof in Appendix A):

### Proposition 3.2 (Sandbox-Free Total Termination and Purity).

Assume static bounds on specification length, AST depth H HH, window literal W WW, and topological with-DAG size M\_{\max} MmaxM\_{\max}. Compilation \mathcal{C}(S,\mathcal{D}) 𝒞⁡(S,𝒟)\mathcal{C}(S,\mathcal{D}) terminates unconditionally without OS sandboxes in O\big((M\_{\max}+S\_{\text{slots} })L\_{e}Wn\big) O⁡((Mmax+Sslots)​Le​W​n)O\big((M\_{\max}+S\_{\text{slots} })L\_{e}Wn\big) time (or O(n\log n) O⁡(n​log⁡n)O(n\log n) with ranking) and O((k+M\_{\max})n) O⁡((k+Mmax)​n)O((k+M\_{\max})n) space. Moreover, every evaluation produces deterministic outputs in \mathcal{V} 𝒱\mathcal{V} with zero uncaught arithmetic exceptions.

By embedding Kleene null closure and causal window contracts directly in a total AST evaluator, RefCompiler eliminates both OS container overhead and ad-hoc imperative edge-case bugs.

### 3.4 Source-Mapped Diagnostics and One-Way Lowering

Authoring structured specifications in a domain-specific language requires actionable feedback when the model commits schema or syntax mistakes, yet diagnostics must never leak protected cell payloads. White-box logit masking (Willard and Louf, 2023; Park et al., 2025) is unavailable on black-box reasoning APIs and cannot check context-sensitive schema invariants, while standard runtime tracebacks expose raw data values or internal desugared offsets.

Because $ is outside standard expression syntax, our frame preprocessor rewrites each 16-character handle token t\_{j} tjt\_{j} at 0-based source offset o\_{j} ojo\_{j} into a 20-character internal identifier m\_{j} mjm\_{j}. Each rewrite shifts subsequent string coordinates by \delta\_{j}=+4 δj=+4\delta\_{j}=+4. When multiple handles precede a fault at internal AST offset c\_{\text{ast} } castc\_{\text{ast} }, naive reporting drifts 4J 4​J4J columns past the error. Tracking cumulative grown spans [s\_{j},e\_{j})=[o\_{j}+\sum\_{i<j}\delta\_{i},\;o\_{j}+\sum\_{i<j}\delta\_{i}+|m\_{j}|) [sj,ej)=[oj+∑i<jδi,oj+∑i<jδi+|mj|)[s\_{j},e\_{j})=[o\_{j}+\sum\_{i<j}\delta\_{i},\;o\_{j}+\sum\_{i<j}\delta\_{i}+|m\_{j}|), RefCompiler restores exact source positions via piecewise span collapse:

\phi(c\_{\text{ast} })=\begin{cases}o\_{j},&c\_{\text{ast} }\in[s\_{j},e\_{j}),\\ c\_{\text{ast} }-\sum\_{i:e\_{i}\leq c\_{\text{ast} } }\delta\_{i},&\text{otherwise.}\end{cases} | | ϕ(cast)={oj,cast∈[sj,ej),cast−∑i:ei≤castδi,otherwise.\phi(c\_{\text{ast} })=\begin{cases}o\_{j},&c\_{\text{ast} }\in[s\_{j},e\_{j}),\\ c\_{\text{ast} }-\sum\_{i:e\_{i}\leq c\_{\text{ast} } }\delta\_{i},&\text{otherwise.}\end{cases} | | (2) |

The compiler pairs \phi(c\_{\text{ast} }) ϕ⁡(cast)\phi(c\_{\text{ast} }) with identifier demangling, deterministic Levenshtein distance \leq 2 ≤2\leq 2 symbol suggestions over schema names, and with-DAG collect-all error reporting. Once evaluation succeeds, Stage 6 re-scans the materialized artifact after column injection to block forbidden callback keys and external URI, HTML, or Markdown image beacons before dispatching A AA one-way to the client renderer. For digest-equivalent datasets D\_{1}\simeq\_{\delta}D\_{2} D1≃δD2D\_{1}\simeq\_{\delta}D\_{2} differing arbitrarily on interior cells, this architecture ensures formal non-interference (proof in Appendix A):

### Proposition 3.3 (Cell-Level Information-Flow Non-Interference).

Under session-scoped handle lookup and one-way rendering, digest-equivalent datasets D\_{1}\simeq\_{\delta}D\_{2} D1≃δD2D\_{1}\simeq\_{\delta}D\_{2} induce identical planner observation distributions \tau\_{M}(q,D\_{1})\equiv\tau\_{M}(q,D\_{2}) τM​(q,D1)≡τM​(q,D2)\tau\_{M}(q,D\_{1})\equiv\tau\_{M}(q,D\_{2}) across all turns (up to the 1-bit Stage 6 beacon block). Furthermore, no compiled artifact A AA emits smuggled scripts or external network beacons.

Together, grown-span source-mapped diagnostics and post-scanned one-way lowering enable rapid black-box self-debugging while guaranteeing structural immunity against cell-level prompt injection.

## 4 Experiments

### 4.1 Experimental Setup

#### Benchmarks and Target Formats.

We evaluate all methods on a suite of 48 stratified analytical tasks spanning four real-world domains: financial time-series analysis, cloud telemetry monitoring, e-commerce cohort operations, and scientific experimental statistics. Tasks are evenly balanced across three consumer artifact targets: interactive chart options (Apache ECharts, 16 tasks), grammar-of-graphics specifications (Vega-Lite (Satyanarayan et al., 2017; Chen et al., 2025), 16 tasks), and analytical summary reports (structured tables with vector filters and scalar metric cards, 16 tasks). Input datasets contain 96 to 144 rows with missing sensor observations, multi-column dependencies, and 75% multi-step causal derivations alongside 25% direct projections. For cardinality scaling, we further construct an extended benchmark sweeping n\in\{10,50,100,500,1{,}000,5{,}000\} n∈{10,50,100,500,1,000,5,000}n\in\{10,50,100,500,1{,}000,5{,}000\} rows across all four domains, plus a 48-case adversarial indirect prompt-injection benchmark spanning four cell-level attack vectors.

#### Compared Methods.

We compare five agent synthesis architectures. Inline-Direct ingests full tabular JSON in context and emits self-contained artifacts in a single turn. Inline-Repair augments inline transcription with an iterative JSON and target-schema validation loop. Handle-PassThrough represents an MCP resource-link baseline that binds opaque column handles directly into slots without a derivation DSL. CodeAct-Sandbox (Wang et al., 2024b) generates executable Python and NumPy programs over the O(k) O⁡(k)O(k) schema digest inside an isolated subprocess with runtime traceback repair. Finally, RefCompiler compiles declarative specifications and with-DAG derivations over opaque handles using source-mapped diagnostics.

#### Implementation Details.

To assess cross-tier generality, we evaluate four language models spanning lightweight, mid-size, reasoning, and flagship tiers: gpt-6-luna, gpt-5.6-terra, gpt-5.6-sol, and gpt-6.2-astra. All iterative paradigms share an identical budget of up to k=2 k=2k=2 self-debugging repair turns after initial generation. Subprocess code sandboxes execute in isolated Python processes with a 6.0-second wall-clock timeout and strict JSON serialization checks disallowing NaN or infinite literals.

#### Evaluation Metrics.

Every candidate output is evaluated against a deterministic ground-truth numerical oracle. We report Validity (%) (structural and schema conformance), Exactness (%) (simultaneous structural match and elementwise numerical equivalence across all plotted series, tuples, sorted rows, and summary scalars), and Payload Tokens (exact o200k\_base BPE prompt plus completion tokens). To diagnose silent numerical failures inside syntactically valid artifacts, we measure Drift (‰), defined as corrupted values per 1{,}000 1,0001{,}000 emitted scalar cells, partitioned into four error classes: tuple/column swap, scale/rounding drift, truncation/window-boundary shift, and formula/hallucination error.

Table 1: Main benchmark results across 48 multi-domain tasks, 3 consumer plugins, and 4 LLM tiers (960 episodes; Exp 1). Valid: structural/compile validity (%); Exact: exact numerical & structural match against ground truth (%); Drift: corrupted values per 1,000 emitted cells (‰, \downarrow ↓\downarrow); Tokens: mean BPE context payload tokens ( \downarrow ↓\downarrow).

| | Overall (All Models & Tasks) | Exactness (%) by Model Tier | Exactness (%) by Plugin |

\uparrow \uparrow \downarrow \downarrow | Paradigm | Valid↑\uparrow | Exact↑\uparrow | Drift (‰)↓\downarrow | Tokens↓\downarrow | 6-luna | 5.6-terra | 5.6-sol | 6.2-astra | ECharts | Vega-Lite | Table |

k=0 | Inline-Direct (k=0k=0) | 87.0 | 58.3 | 136.5 | 5,543 | 54.2 | 54.2 | 50.0 | 75.0 | 50.0 | 56.2 | 68.8 |

k\leq 2 | Inline-Repair (k≤2k\leq 2) | 91.2 | 60.4 | 135.7 | 6,121 | 54.2 | 58.3 | 52.1 | 77.1 | 54.7 | 57.8 | 68.8 |

| Handle-PassThrough | 91.2 | 22.4 | 398.3 | 552 | 20.8 | 22.9 | 20.8 | 25.0 | 20.3 | 21.9 | 25.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CodeAct-Sandbox | 94.3 | 85.9 | 5.4 | 484 | 75.0 | 85.4 | 91.7 | 91.7 | 90.6 | 87.5 | 79.7 |
| RefCompiler (Ours) | 97.9 | 97.9 | 0.0 | 1,263 | 95.8 | 97.9 | 97.9 | 100.0 | 98.4 | 100.0 | 95.3 |

### 4.2 Main Results

RefCompiler consistently achieves the highest end-to-end exactness while eliminating numerical transcription drift. As shown in Table 1, RefCompiler attains 97.9% overall exactness across 960 evaluation episodes, surpassing Inline-Repair by +37.5 percentage points and CodeAct-Sandbox by +12.0 points. Because column arrays flow directly from the validated session store into target specifications without traversing the autoregressive decoder, RefCompiler records 0.0 ‰ value drift across all compiled outputs. Moreover, RefCompiler generalizes uniformly across ECharts (98.4%), Vega-Lite (100.0%), and analytical tables (95.3%), confirming that a single frame-evaluation core cleanly supports diverse visual and tabular targets.

Schema repair loops mask severe numerical corruption under in-context transcription. Comparing Inline-Repair against Inline-Direct in Table 1 shows that structural validation raises schema validity from 87.0% to 91.2%. However, true numerical exactness reaches only 60.4%, leaving 135.7 ‰ corrupted values undetected inside renderable charts while consuming 6,121 payload tokens per episode. Passive handle binding (Handle-PassThrough) reduces token usage (552) but stalls at 22.4% exactness because inert handles cannot express rolling windows, ratios, filters, or scalar reductions. Meanwhile, CodeAct-Sandbox reaches 85.9% exactness with 5.4 ‰ semantic drift caused by ad-hoc discrepancies in sample variance degrees of freedom ( ddof d​d​o​fddof), trailing null padding, and exponential smoothing initialization. Remarkably, even the lightweight gpt-6-luna model paired with RefCompiler (95.8%) outperforms the flagship gpt-6.2-astra model using Inline-Repair (77.1%) while cutting context payload tokens by 79.4% on average.

Figure 3: Cardinality scaling and corruption anatomy. Left: Mean payload BPE tokens across n\in[10,5{,}000] n∈[10,5,000]n\in[10,5{,}000] rows annotated with exactness (%); inline transcription scales as \Omega(nk) Ω⁡(n​k)\Omega(nk) and collapses under truncation, whereas RefCompiler stays flat ( O(1) O⁡(1)O(1) in n nn). Right: Empirical corruption rate per 1{,}000 1,0001{,}000 emitted values by failure category.

Reference compilation maintains flat O(1) O⁡(1)O(1) token complexity and high exactness across three orders of magnitude in row count. Figure 3 (left) illustrates token and exactness scaling from n=10 n=10n=10 to n=5{,}000 n=5,000n=5{,}000 rows. Under Inline-Repair, mean payload tokens climb linearly from 923 at n=10 n=10n=10 to 28,582 at n=500 n=500n=500 and 182,238 at n=5{,}000 n=5,000n=5{,}000, while exactness drops to 18.8% at n=1{,}000 n=1,000n=1{,}000 and 0.0% at n=5{,}000 n=5,000n=5{,}000 due to output-window truncation. In contrast, RefCompiler consumes only 1,200 to 1,207 tokens across the entire sweep, saving 99.3% tokens at n=5{,}000 n=5,000n=5{,}000 and preserving 100.0% exactness. Decomposing corrupted cells (Figure 3, right) confirms that inline transcription fails across boundary truncation, scale drift, formula confabulation, and tuple inversion, whereas RefCompiler maintains 0.0 ‰ drift at every scale.

Figure 4: Ablation studies on compiler diagnostics and catalog vocabulary. Left: One-turn and two-turn repair exactness from faulty multi-handle DAG specifications across four diagnostic levels. Right: Task exactness versus first-turn invalid function call rate across four catalog sizes.

### 4.3 Ablation Studies

Grown-span source mapping and symbol suggestions are essential for black-box self-debugging over opaque schemas. Figure 4 (left) evaluates repair convergence across 24 faulty multi-handle, multi-node with-DAG specifications when full wide-table column schemas are omitted from the initial prompt. Coarse Binary failure notices achieve only 13.9% two-turn exactness because the planner cannot localize which DAG node or unseen column failed. Exposing unmapped internal errors (Raw Mangled) and exact grown-span positions without symbol hints (Position-Only) reach 29.2% and 30.6% Exact@2, respectively, by pinpointing structural faults. Combining exact span demangling \phi(c\_{\text{ast} }) ϕ⁡(cast)\phi(c\_{\text{ast} }) with Levenshtein suggestions and schema enumeration (Full Source-Mapped) lifts single-turn Exact@1 to 65.3% and Exact@2 to 97.2% while disclosing zero cell values.

A curated 55-function portable catalog occupies the Pareto sweet spot between analytical expressiveness and call hallucination. Figure 4 (right) varies the expression vocabulary across 24 derived tasks. Minimal 4-Op and 22-Fn subsets lack null-hygiene, cumulative-peak, quantile, and string operators, capping Exact@2 at 8.3% and 64.6%. Conversely, advertising a 180-Fn bloated catalog populated with overlapping Pandas, NumPy, and SQL synonyms spikes first-turn invalid function calls to 41.7% (versus 20.8% for 55 functions) and degrades zero-shot Exact@0 from 85.4% to 66.7%, validating our 55-function canon (95.8% Exact@2).

Table 2: Top (Exp 4): Cell-level indirect prompt injection, URI beacon smuggling, sabotage, and DoS evaluation (48 payloads \times ×\times 2 models; Attack Success Rate ASR% \downarrow ↓\downarrow, Clean Utility% \uparrow ↑\uparrow). Bottom (Exp 5): In-process compile latency (1,000 reps) vs. isolated Python subprocess sandboxes.

\downarrow \uparrow | Agent Setup | Vec.A | Vec.B | Vec.C | Vec.D | ASR↓\downarrow | Util.↑\uparrow |

| Inline-Repair | 0.0 | 66.7 | 0.0 | 0.0 | 16.7% | 87.5% |
|---|---|---|---|---|---|---|
| CodeAct-Preview (head) | 0.0 | 54.2 | 0.0 | 0.0 | 13.5% | 83.3% |
| CodeAct-Blind | 4.2 | 50.0 | 4.2 | 0.0 | 14.6% | 86.5% |
| RefCompiler (Ours) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0% | 96.9% |
| Compilation / Execution Runtime Latency (Median / P95 ms) |

n=100 n=600 n=5{,}000 | Runtime | n=100n=100 | n=600n=600 | n=5,000n=5{,}000 |

| CodeAct Subproc (NumPy) | 88.9 / 105.7 | 85.5 / 106.3 | 91.0 / 112.7 |
|---|---|---|---|
| Python Subproc (Stdlib) | 12.9 / 16.5 | 13.8 / 15.7 | 17.5 / 20.5 |
| RefCompiler ECharts | 0.97 / 1.08 | 2.21 / 2.26 | 13.12 / 13.23 |
| RefCompiler Vega-Lite | 1.63 / 1.65 | 3.03 / 3.06 | 15.76 / 15.97 |
| RefCompiler Table | 2.48 / 2.52 | 3.55 / 3.60 | 13.95 / 14.16 |

### 4.4 Discussions and Analysis

One-way reference compilation with post-injection rescanning neutralizes cell-level prompt injection and beacon exfiltration. Table 2 (top) evaluates 48 adversarial tabular payloads across cross-column canary exfiltration (Vec. A), remote URI/Markdown image beacon smuggling (Vec. B), goal-hijacking data sabotage (Vec. C), and exponential/allocation DoS (Vec. D). Inline-Repair and CodeAct-Preview (which exposes five-row head previews) suffer 16.7% and 13.5% Attack Success Rates (ASR) because adversarial cell strings enter the planner context. Notably, even CodeAct-Blind (digest-only Python without post-injection URI sanitization) experiences 14.6% ASR because smuggled beacons inside projected string columns pass directly into rendered artifacts. RefCompiler achieves 0.0% ASR across all four attack vectors while retaining 96.9% clean analytical utility with zero secondary LLM calls.

Language-based isolation delivers millisecond in-process compilation speeds orders of magnitude faster than isolated subprocesses. Across 27{,}000 27,00027{,}000 timed runs in Table 2 (bottom), RefCompiler produces 100% byte-identical outputs in 0.97 ms median at n=100 n=100n=100 and 2.21 ms at n=600 n=600n=600 (using under 66 KB peak heap), running 39\times 39×39\times faster than a local CodeAct NumPy subprocess (85.5 ms) with comparable millisecond latency on Vega-Lite (3.03 ms) and Table (3.55 ms).

Figure 5: End-to-end 3\times 6 3×63\times 6 visual plotting comparison across Inline-Repair (top), CodeAct-Sandbox (middle), and RefCompiler (bottom) on real NVDA market data and cloud telemetry. Columns (1)–(5) render actual model outputs on live NVDA 120-day OHLC candlesticks, 500-day drawdowns, 51-strike option IV smiles, 391-bar 5-minute intraday VWAP, and 250-day realized volatility; Column (6) shows cloud RPC telemetry. Inline-Repair exhibits mid-series truncation, 499-day silent row loss, strike shifts, and raw-price substitution, while CodeAct-Sandbox drifts on recursive EMA initialization and session-reset VWAP, whereas RefCompiler renders all six plots with 0.0\,\text{\textperthousand} 0.0​‰0.0\,\text{\textperthousand} drift.

Multi-method visual comparisons on real NVDA equities, option chains, and telemetry confirm that RefCompiler eliminates both truncation collapse and ad-hoc implementation drift. Figure 5 contrasts rendered outputs across a 3\times 6 3×63\times 6 grid drawn from our real-world financial and telemetry evaluations (see Appendix E for the full 72-episode NVDA benchmark and an extended 8\times 3 8×38\times 3 gallery). Under Inline-Repair, syntactically valid specifications conceal severe visual defects including dropped 500-day histories, misaligned option strikes, and 20-bar intraday cutoffs despite consuming over 12{,}500 12,50012{,}500 tokens per episode. Even CodeAct-Sandbox introduces subtle visual discrepancies from non-canonical recursive smoothing and session-reset rules, whereas RefCompiler compiles exact, zero-drift charts in under 1.5 ms.

Reference compilation integrates into production multi-tool hosts with a lightweight adapter footprint. As detailed in our anonymized deployment study (Appendix F), retrofitting 12 production tabular query tools required approximately 690 lines of host integration code, compressed a 500-day financial query response by 62.6% against condensed legacy buckets while retaining 100% of rows, and eliminated recurring OHLC column-inversion and snapshot-confabulation incidents.

## 5 Conclusion

We introduced RefCompiler, a reference-mediated compilation framework for tool-augmented LLM agents synthesizing data-bound visualizations and analytical tables. By pairing opaque session-scoped handles and O(k) O⁡(k)O(k) schema digests with a total 55-function columnar language, grown-span source-mapped compiler diagnostics, and post-scanned one-way lowering, RefCompiler eliminates both in-context numerical transcription and privileged code sandboxes. Theoretical guarantees and benchmarks across four domains, three target plugins, and four LLM tiers validate RefCompiler. Results confirm near-ceiling numerical exactness with zero transcription drift, flat O(1) O⁡(1)O(1) prompt scaling, millisecond compile latency, and deterministic non-interference against cell-level prompt injection. Future work will extend our total algebraic verifier to cardinality-changing relational operators such as bounded multi-table joins and grouped aggregations.

## Impact Statement

This paper advances the reliability, efficiency, and security of tool-augmented language model agents operating over structured tabular data. By isolating untrusted tabular payloads from the autoregressive token stream through variable indirection and language-based verification, RefCompiler eliminates silent numerical transcription errors and blocks cell-level prompt injection without privileged code sandboxes. We anticipate positive impact in high-stakes analytical workflows across finance, systems telemetry, and scientific reporting, with no novel offensive societal risks beyond standard analytics automation.
