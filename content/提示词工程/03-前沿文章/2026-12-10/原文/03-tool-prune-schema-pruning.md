# 原文存档｜Tool-Prune: Calibrated Schema Pruning, Sub-Millisecond Offline Quantized Retrieval, and Confidence-Gated Tool Routing for AI Agents

> 来源：arXiv 2612.12523　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.12523
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起，参考文献已去），供与中文译文对照。

---

# Tool-Prune: Calibrated Schema Pruning, Sub-Millisecond Offline Quantized Retrieval, and Confidence-Gated Tool Routing for AI Agents

## Abstract
Attaching large Model Context Protocol (MCP) or SDK tool catalogs (60–443+ schemas) directly to language-model agents inflates prompt length by up to 124k tokens per request, collapses tool selection accuracy on compact local models, and forces an awkward choice between upfront schema injection and multi-turn lexical discovery. At the same time, mutating the active tool list on every user prompt can break provider prefix caching inside stateful agent harnesses.

We present Tool-Prune (v0.4.0), an open-source JavaScript and Python library for calibrated tool selection and schema pruning that unifies three pluggable execution tiers behind a single schema-normalizing interface: (1) TurboQuant, a zero-dependency offline 1024-dimensional retriever combining schema-weighted morphological and literal feature extraction, corpus-IDF Count-Sketch, Fast Walsh-Hadamard rotation, 4-bit symmetric PolarQuant, and 1024-bit branchless SWAR Quantized Johnson-Lindenstrauss (QJL) residual correction (0.040 ms in Rust SIMD via turbovec, 0.106 ms in pure JS, and 0.93–1.45 ms in pure Python on 100 tools); (2) pluggable on-device WebGPU/WASM decision models (webml-kit); and (3) cloud TypeSafe System One (Jev) with calibrated choice probabilities, automatic two-stage TurboQuant Top-200 shortlisting for catalogs exceeding 250 tools, and open-ended generation gating. An uncertainty-aware drop-off filter (autoSelectCandidates) dynamically sizes the candidate set (returning [] on out-of-domain chat), while confidence-gated dispatch() bypasses the LLM entirely when confidence clears τ=0.85 .

Across all 200 single-target queries and 443 unique tools of Gorilla BFCL_v3_multiple, offline TurboQuant achieves 99.0% local distractor Top-1, 99.0% 100-tool Top-5 recall, and 96.5%–97.5% 443-tool Top-5 recall (outperforming identifier-split BM25 at 94.5% / 97.5% / 93.5%), while two-stage TypeSafe Jev reaches 99.5% / 100.0% / 99.5%. On a 60-tool, 79-query agent benchmark spanning seven LLMs, offline TurboQuant cuts prompt tokens by 87% on Claude Haiku 5.5 (2,026 to 270 tokens/turn), Jev Top-3 preserves 97.5% full-context accuracy at -71\% tokens, Jev direct dispatch routes 93.7% of queries at 105 ms P50 with zero LLM turns, and pruning lifts local Gemma 3 1B accuracy from 15.2% to 68.4% (TurboQuant), 87.3% (Jev Top-3), and 96.2% (Jev direct). Finally, across 1,610 live Claude Code 2.1.325 sessions, we document when pruning hurts versus helps: per-query upfront pruning breaks prompt caching on 60 tools ($0.041 to $0.101/task), whereas deferred Jev Top-5 pruning on 443 BFCL schemas halves warm-cache cost ($0.042 to $0.022/task) and cuts prompt tokens by 26% at matched accuracy and latency.

## 1 Introduction

Tool-calling agents routinely connect to dozens of developer, database, cloud, and messaging servers through the Model Context Protocol (MCP) or native function-calling APIs [12, 13, 8]. Passing every tool schema in the system prompt is simple when an agent has five tools, yet it breaks down quickly once catalogs grow to 60 or 443 tools. In our measurements on real Gorilla BFCL v3 parameter schemas, injecting 443 tools upfront consumes 124,534 tokens on the very first request. Even on a modest 60-tool catalog, sending all schemas costs over 2,000 tokens per turn on stateless API calls and causes a 1B-parameter local model (Gemma 3 1B) to collapse to 15.2% routing accuracy.

Practitioners attempting to eliminate schema bloat face four concrete systems bottlenecks:

- 1.

Schema Inflation vs. Small-Model Collapse: Large upfront tool catalogs waste input tokens on frontier models and overwhelm the attention capacity of compact local models, causing them to confuse overlapping tools or misfire on out-of-domain chat.

- 2.

Multi-Turn Discovery Latency: Deferring tools behind an agent-invoked search_tools loop or an interactive REPL (Code Mode) adds one to three extra model round-trips per single-tool request, raising median turn latency by 1.7× – 2.2× .

- 3.

Lexical Blindness vs. Heavyweight Neural Retrievers: Identifier-aware BM25 [11] runs in microseconds offline but misses morphological variants, negation cues, and typed literals (URIs, dates, coordinates). Dense neural retrievers [5] recover recall but ship 100+ MB checkpoints and native runtime dependencies that complicate zero-install CLI and browser distribution.

- 4.

The Prompt-Caching Paradox in Stateful Harnesses: Dynamically rewriting the tool list on every turn saves raw schema tokens on stateless APIs, but invalidates provider prefix caches in stateful coding agents, multiplying cache-write costs by 2.5× – 3.6× unless combined with deferred loading or confidence-gated direct dispatch.

[图注] Figure 1: Tool-Prune three-tier pluggable architecture and confidence-gated routing. Heterogeneous MCP, Anthropic, OpenAI, and dictionary schemas are normalized into a rich criteria map while preserving raw tool objects. ToolPruner dispatches to offline TurboQuant (default), on-device WebGPU/WASM decision engines (webml-kit), or cloud TypeSafe System One (Jev, with automatic TurboQuant Top-200 shortlisting when |T|>250 ), followed by uncertainty-aware schema pruning or zero-turn direct dispatch.

We present Tool-Prune (v0.4.0, Figure 1), an open-source JavaScript and Python library engineered to address all four constraints without hiding their operational trade-offs. Our contributions are threefold:

Zero-Dependency Offline TurboQuant Retrieval: We design a 1024-dimensional offline retriever combining schema-weighted morphological/literal extraction, corpus-IDF Count-Sketch [3], Fast Walsh-Hadamard rotation [1], 4-bit symmetric PolarQuant [14], and 1024-bit branchless SWAR QJL residual correction [15]. Running in 0.040–1.45 ms with zero network calls, it reaches 99.0% 100-tool Top-5 recall and 96.5%–97.5% 443-tool Top-5 recall on BFCL_v3_multiple ( N=200 ).

Pluggable Three-Tier Routing and Uncertainty-Aware Pruning: We unify offline TurboQuant, on-device WebGPU/WASM decision models, and cloud TypeSafe System One (Jev) behind one API, pairing two-stage Top-200 shortlisting ( |T|>250 ) with an uncertainty-aware drop-off filter (autoSelectCandidates) and confidence-gated direct dispatch (dispatch()).

End-to-End Multi-Model and Live Harness Evaluation: We evaluate Tool-Prune across Gorilla BFCL v3 ( N=200 , 443 tools), a 60-tool 79-query multi-model benchmark across 7 LLMs (showing a +72.1 pp accuracy lift on local Gemma 3 1B), and 1,610 live Claude Code 2.1.325 sessions comparing upfront pruning, deferred pruning, direct dispatch, and experimental Code Mode, exposing exact prompt-caching boundaries.

## 2 System Architecture and Schema Normalization

Tool definitions vary widely across agent SDKs: MCP servers expose inputSchema, Anthropic uses input_schema, OpenAI wraps definitions in {type: "function", function: {...}}, and lightweight scripts pass plain key-value dictionaries. To avoid forcing schema rewrites or lossy round-trips, normalizeTools() separates internal retrieval metadata from the caller’s original objects (Figure 1, Zone 1).

### 2.1 Lossless Normalization and Rich Criteria

For every input tool t∈T , normalizeTools() extracts its canonical name, stores the unmodified raw object in a registry map R[name]=t , and synthesizes a concise text descriptor buildRichCriteria(name, def). When a tool defines structured JSON Schema properties under parameters, inputSchema, input_schema, or schema, the normalizer appends up to 12 parameter names ("(params: k1, k2, ...)") to the base description. Downstream methods such as filter() and auto() return the original objects from R untouched, allowing callers to pass the pruned array directly into llm.chat({tools}).

### 2.2 Three-Tier Pluggable Execution Core

The ToolPruner router exposes three methods across identical JavaScript (ESM) and Python interfaces: select(query) for ranked calibrated candidates, filter(query) for schema pruning, and dispatch(query, handlers) for confidence-gated fast-path execution. Three execution tiers plug into the same contract (Figure 1, Zone 2):

- 1.

Tier 1 — Zero-Dependency Offline TurboQuant: Active by default whenever no cloud API key is configured. Implemented natively in pure JavaScript (typed arrays + branchless SWAR popcount) and pure Python standard library (bit-sliced bit-planes + C-level int.bit_count()), with optional accelerated backends via Rust SIMD (turbovec in Python) and WebAssembly (turboquant-search in JS).

- 2.

Tier 2 — On-Device WebGPU/WASM Decision Models: Accepts any local decision engine implementing choice({state, question, options}) or a custom scorer function. In the browser playground (docs/), Tool-Prune integrates webml-kit to run quantized local models (Qwen3 0.6B, MiniCPM5 2B, Qwen3.5 4B) over WebGPU or WASM with zero server calls.

- 3.

Tier 3 — Cloud System One (TypeSafe Jev): Invoked when TYPESAFE_API_KEY is present or engine: ’typesafe’ is requested. A single request returns calibrated choice probabilities over the candidate tools alongside an auxiliary requires_generation probability estimating whether the prompt needs open-ended prose or code generation rather than deterministic tool invocation.

#### Automatic Two-Stage Shortlisting for Large Catalogs.

Sending hundreds of tool criteria to a cloud classifier increases payload size and hits per-request option ceilings. Whenever |R|>250 , _selectTypeSafe() automatically initializes an in-memory TurboQuantEngine, fits the catalog once, shortlists the Top-200 candidates in sub-millisecond local time, and forwards only those 200 criteria to Jev. On the 443-tool BFCL pool, this two-stage cascade preserves 99.5% Top-5 recall while bounding cloud payload width.

[图注] Figure 2: TurboQuant offline quantized retrieval and uncertainty-aware pruning pipeline. Schema-weighted morphological, negation, and literal features are hashed via corpus-IDF Count-Sketch into d=1024 dimensions, rotated via normalized FWHT (SRHT), and scored through parallel 4-bit symmetric PolarQuant and 1024-bit branchless SWAR QJL residual branches before sigmoid calibration and conformal drop-off selection.

## 3 TurboQuant: 4-Bit PolarQuant with QJL Residual Correction

Standard lexical baselines such as BM25 [11] treat tool names and descriptions as flat bags of words, losing structural field hierarchy, morphological roots, negation polarity, and structured query literals. Conversely, dense bi-encoders [5] require heavy neural weights. TurboQuant bridges this gap by combining domain-tuned sparse feature sketching with randomized Hadamard rotation, 4-bit symmetric quantization, and 1-bit residual sign sketching (Figure 2).

### 3.1 Schema-Weighted Morphological and Literal Features

Given a query or tool schema, splitIdentifiers() expands contractions (n’t → not), strips possessives, splits camelCase, PascalCase, snake_case, and dotted identifiers, and filters stopwords and bare integers. For each retained token t , addTokenFeature() emits a lightweight Porter-inspired [9] stem s(t) (weight 1.0 ), raw surface form ( 0.55 ), optional derivational root stripping -ization, -ation, -ition, -tion, -sion, -ment, -ist, -er, -yer ( 0.55 ), character prefixes of length 4 and 5 ( 0.16 each), and adjacent stem bigrams ( 0.65 ).

Three domain cues resolve common tool-routing ambiguities without neural embeddings:

Negation Prefixing: Negation tokens (not, no, never, without) bind to the next content token to emit s:un ( 1.6× ) and w:un ( 1.2× ), separating queries like “changes I haven’t staged” (git_diff_unstaged) from “staged changes” (git_diff_staged).

Query Literal Detection: Regular-expression detectors identify URI schemes (s3://, https:// → scheme 1.4× , url 1.1× ), ISO dates and month names (date 0.85× ), latitude/longitude coordinates (coordinates 0.9× , location 0.55× ), and currency codes (currency 0.85× ).

Schema Field Hierarchy: Tool fields receive fixed structural weights reflecting discriminative power: tool name ( 2.8 ), title ( 2.2 ), criteria ( 1.8 ), domain ( 1.6 ), description ( 1.5 ), summary ( 1.4 ), parameter names ( 1.25 ), string enum values up to 20 entries ( 1.1 ), and parameter descriptions ( 0.7 ).

### 3.2 Corpus-IDF Count-Sketch with Unseen-Stem Damping

When indexing a catalog of N tools, TurboQuant computes BM25-smoothed inverse document frequencies for every feature f with document frequency df(f) :

idf(f)=\!≤ft(1+-df(f)+0.5df(f)+0.5)+0.25 |
(1) |

with default idf_0=(1+(N+0.5)/0.5)+0.25 . Each feature’s sublinear term weight (f)=(1+(f))·idf(f) (for tf≥ 1 ) is accumulated into a fixed d=1024 vector v∈R_d using Count-Sketch [3] with two independent 32-bit FNV-1a hashes (bucket h_1(f) d , sign ± 1 from h_2(f) 2 ).

Crucially, for query vectors, unseen stems (features absent from the catalog’s IDF table) do not vanish silently. Instead, each unseen stem contributes (0.35\,idf_0)_2 to a norm-damping denominator alongside a baseline 0.15\,idf_0_2 :

_q=_q\|v_q\|_2_2+Σ_u∈unseen(0.35\,idf_0)_2+0.15\,idf_0_2 |
(2) |

This damping shrinks out-of-domain chat prompts (e.g., “write a poem about compilers”) cleanly toward zero norm without requiring a separate classifier.

### 3.3 SRHT Rotation, 4-Bit PolarQuant, and QJL Residuals

Sparse Count-Sketch vectors exhibit spiky coordinate distributions that suffer high distortion under uniform scalar quantization. Following Subsampled Randomized Hadamard Transforms (SRHT) [1] and TurboQuant [14], we apply a deterministic Rademacher sign flip D_1∈± 1_d (seeded via an LCG with seed=42) followed by an in-place normalized Fast Walsh-Hadamard Transform (FWHT) in O(d d) :

x=1_dD_1 |
(3) |

Because H_dD_1/ is orthogonal, inner products are preserved exactly while coordinate energy is spread uniformly across all 1,024 dimensions. Each tool vector x_j is then quantized via 4-bit symmetric PolarQuant into integers q_j,i∈-7,…,+7 with scale _j=\|x_j\|_∈fty/7 :

q_j,i=clip\!≤ft(round\!≤ft(_j,i_j),-7,7), r_j,i=x_j,i-q_j,i_j |
(4) |

To eliminate the systematic inner-product bias introduced by 4-bit truncation, we apply a 1024-bit Quantized Johnson-Lindenstrauss (QJL) sign sketch [15] to the residual r_j . Multiplying r_j by a second independent Rademacher diagonal D_2 and applying FWHT yields a 1024-bit sign vector b_j=sgn(H_dD_2r_j) packed into 1024/32=32 unsigned 32-bit words, alongside scalar norm \|r_j\|_2 . At query time, given rotated query x_q and its 32-word QJL sketch b_q=sgn(H_dD_2x_q) , the unbiased inner-product estimate for tool j is:

_j=_j(x_q·q_j)+\|r_j\|_2\|x_q\|_22d\!≤ft(d-2\,Hamming(b_q,b_j)) |
(5) |

In JavaScript, the primary dot product is 4 × -unrolled over contiguous Int8Array buffers and the Hamming distance executes via branchless 32-bit SWAR popcount32. In Python, the standard-library engine packs q_j into bit-sliced integer bit-planes and evaluates both PolarQuant and QJL using C-level int.bit_count(), while the optional turbovec backend dispatches 4-bit packed Rust SIMD kernels.

Finally, when a fallback entry such as unsupported_or_none is registered, TurboQuant promotes it to score 0.32 whenever zero query stems match, _j_j<0.10 , or _j_j<0.16 with stem match ratio ≤ 0.34 . Raw scores map to calibrated probabilities via _j=σ(13((0,_j)-0.21)) .

## 4 Uncertainty-Aware Pruning and Direct Dispatch

Returning a rigid Top- k slice wastes tokens when the top tool is unambiguous (sending 4 irrelevant schemas alongside a clear winner) and still returns noisy schemas on out-of-domain chat. Inspired by conformal prediction sets that expand under uncertainty [2], autoSelectCandidates() dynamically sizes the pruned subset S with |S|≤ k_ ( k_=5 by default).

#### Relevance Floor and Out-of-Domain Abstention.

Let c_1,…,c_m be candidates sorted by descending score s_i (or probability p_i for probability-only engines). If the leading candidate falls below the relevance floor ( s_1<0.08 or p_1<0.20 ), autoSelectCandidates() abstains and returns [] when allowEmpty: true (or minK tools otherwise).

#### Adaptive Uncertainty Widening and Drop-Off Cuts.

When the top score lies in the ambiguous regime ( s_1<0.34 or p_1<0.68 ), the filter widens acceptance thresholds automatically: relative threshold ρ_rel relaxes from 0.68 to 0.48 , adjacent cliff ratio ρ_cliff relaxes from 0.72 to 0.58 , and the score floor relaxes from 0.08 to 0.05 . Iterating i=2,…,(m,k_) , candidate c_i is retained until any of four stopping rules triggers:

- 1.

Floor: s_i<s_floor (or p_i<0.20 ).

- 2.

Dominant Margin: s_1≥ 0.38(s_1-s_i)>0.14 (or p_1≥ 0.70(p_1-p_i)>0.20 ).

- 3.

Relative Ratio: s_i/(10_-6,s_1)<ρ_rel .

- 4.

Adjacent Cliff: s_i/s_i-1<ρ_cliff .

#### Confidence-Gated Direct Dispatch.

In dispatch(query, handlers, {threshold}), if the top tool clears the confidence gate ( ≥τ , default τ=0.85 ) and a handler exists in handlers, Tool-Prune invokes the handler directly with zero LLM round-trips. Otherwise, it invokes handlers.fallback(query, selection), passing selection.autoTools to the LLM. We emphasize an important architectural boundary: direct dispatch performs fast tool-name routing without generating structured JSON arguments, making it suited for zero-argument tools, deterministic regex/CLI handlers, or front-door routing gates.

## 5 Empirical Evaluation

We evaluate Tool-Prune across three complementary benchmarks: (A) tool-name retrieval and schema pruning recall on Gorilla BFCL_v3_multiple [8]; (B) end-to-end agent tool routing across seven LLMs on a 60-tool developer catalog; and (C) 1,610 live sessions inside Claude Code 2.1.325 measuring prompt tokens, turn latency, and prompt-caching economics on both 60-tool and 443-tool catalogs.

### 5.1 Suite A: BFCL v3 Tool Retrieval and Schema Pruning

We evaluate all N=200 single-target multi-tool queries and all 443 unique tool schemas of Gorilla BFCL_v3_multiple across three pool sizes: (1) the query’s native local distractor set (2–4 tools), (2) a deterministic 100-tool catalog combining the native distractors with deterministic distractors from the global pool (0 queries skipped), and (3) the full 443-tool global pool. As a fair lexical baseline, we compare against a pre-indexed identifier-aware BM25 engine that splits camelCase, snake_case, and dotted tool names. Note that Suite A measures pre-LLM tool retrieval and candidate recall, not downstream argument AST generation.

[图注] Table 1: Suite A: Gorilla BFCL_v3_multiple Tool Retrieval and Schema Pruning ( N=200 Queries, 443 Unique Tools). Two-stage TypeSafe Jev uses TurboQuant Top-200 shortlisting for the 443-tool pool. Latency is mean per-query search time on 100 tools.

Engine |
Backend / Runtime |
Local (2–4) Top-1 |
100-Tool Top-1 / Top-3 / Top-5 |
443-Tool Top-1 / Top-3 / Top-5 |
100-Tool Latency |
Network |

TypeSafe (Jev) |
Cloud System One (2-stage at 443) |
99.5% |
— / — / 100.0% |
— / — / 99.5% |
84 ms |
Cloud API |

TurboQuant |
Python Rust SIMD (turbovec) |
99.0% |
— / — / 99.0% |
— / — / 97.5% |
0.040 ms (0.16 ms E2E) |
Offline |

TurboQuant |
Pure Python (stdlib bit-sliced) |
99.0% |
95.0% / 99.0% / 99.0% |
82.5% / 95.0% / 97.0% |
0.93–1.45 ms |
Offline |

TurboQuant |
Pure JS (built-in SWAR) |
99.0% |
94.0% / 98.5% / 99.0% |
81.0% / 95.0% / 96.5% |
0.106 ms |
Offline |

BM25 (Baseline) |
Identifier-split lexical |
94.5% |
89.0% / 95.5% / 97.5% |
76.0% / 89.5% / 93.5% |
0.044 ms |
Offline |

Table 1 reports the results. Across every catalog scale, offline TurboQuant outperforms identifier-aware BM25 by +4.5 pp on local distractor Top-1 (99.0% vs. 94.5%), +5.0 to +6.0 pp on 100-tool Top-1 (94.0%–95.0% vs. 89.0%), and +3.0 to +4.0 pp on 443-tool Top-5 recall (96.5%–97.5% vs. 93.5%). In pure JavaScript, 100-tool search completes in 0.106 ms (0.324 ms on 443 tools); with optional Rust SIMD (turbovec), kernel search drops to 0.040 ms (0.16 ms end-to-end). Cloud TypeSafe Jev achieves 99.5% local Top-1, 100.0% 100-tool Top-5 recall, and 99.5% 443-tool Top-5 recall via automatic TurboQuant Top-200 shortlisting at 84 ms mean latency.

### 5.2 Suite B: End-to-End Multi-Model Agent Benchmark

To measure downstream LLM routing accuracy, token reduction, and latency across model families and sizes, we construct a 60-tool developer catalog spanning filesystem, code analysis, git, SQL databases, web, shell/process, Docker, Kubernetes, AWS/GCP, Redis, security, and Slack/Jira/GitHub tools (bench/catalog.mjs), paired with 79 queries (bench/cases.mjs): 46 direct in-domain queries, 27 overlapping/confusable queries (e.g., git_diff_staged vs. git_diff_unstaged; fs_find_by_filename vs. code_grep_search), and 6 out-of-domain chat prompts expecting no tool call. We evaluate seven models with B=1,000 bootstrap 95% confidence intervals: Claude Opus 5.5, Sonnet 5.5, Haiku 5.5, Fable 5.2, Gemini 4 Argon, Gemini 4 Carbon, and local Gemma 3 1B via Ollama.

[图注] Table 2: Suite B: Paradigm Comparison on Claude Haiku 5.5 (60 Tools, 79 Queries, B=1,000 Bootstrap 95% CIs).

Paradigm |
Accuracy [95% CI] |
P50 Lat. |
Tok/Turn |
Turns |

Tool-Prune Direct |
97.5% [93.7, 100] |
105 ms |
397 |
0 (93.7%) |

Tool-Prune + LLM (Jev-3) |
97.5% [93.7, 100] |
777 ms |
581 ( -71\% ) |
1.0 |

TurboQuant + LLM (Top-5) |
93.7% [88.6, 98.7] |
650 ms |
270 ( -87\% ) |
1.0 |

Full-Context LLM (60 Tools) |
97.5% [93.7, 100] |
683 ms |
2,026 |
1.0 |

Tool-Search (BM25 + LLM) |
93.7% [88.6, 98.7] |
1,185 ms |
469 |
2.0 |

Sim. Code Mode (search+eval) |
57.0% |
1,530 ms |
1,565 |
1.92 |

Table 2 summarizes the paradigm trade-offs on Claude Haiku 5.5. Sending all 60 tools upfront achieves 97.5% accuracy at 2,026 tokens/turn and 683 ms P50. Offline TurboQuant Top-5 pruning cuts tokens by 87% (to 270 tokens/turn) and lowers P50 latency to 650 ms at 93.7% accuracy (bounded by TurboQuant’s 91.1% Top-5 recall on this overlapping catalog, plus 100% accuracy on the 6 OOD prompts). Cloud Jev Top-3 pruning achieves 100% Top-3 recall and matches full-context 97.5% accuracy while cutting tokens by 71% (581 tokens/turn). Tool-Search (BM25 + LLM) matches TurboQuant’s 93.7% accuracy but requires 2 turns, nearly doubling P50 latency to 1,185 ms. Finally, Jev Direct Dispatch ( τ=0.85 ) bypasses the LLM on 93.7% of queries, achieving 97.5% accuracy at 105 ms P50 ( 6.5× faster than full-context Haiku).

[图注] Table 3: Suite B: Multi-Model Generalization Across Seven LLMs (60 Tools, 79 Queries; Accuracy and P50 Latency). “Sim. Code Mode” denotes the repository’s search_tools+execute_code simulation harness (distinct from Claude Code’s native Code Mode in Table 4).

Model |
Full-Context (60 Tools) |
Offline TurboQuant + LLM |
Tool-Prune Jev + LLM |
Tool-Prune Direct |
Sim. Code Mode |

Claude Opus 5.5 |
97.5% (1,106 ms) |
93.7% (1,106 ms) |
97.5% (1,502 ms) |
97.5% (105 ms) |
74.7% (3,360 ms) |

Claude Sonnet 5.5 |
97.5% (843 ms) |
93.7% (854 ms) |
97.5% (989 ms) |
97.5% (105 ms) |
50.6% (1,986 ms) |

Claude Fable 5.2 |
97.5% (2,643 ms) |
93.7% (1,804 ms) |
96.2% (3,008 ms) |
97.5% (105 ms) |
50.6% (4,529 ms) |

Claude Haiku 5.5 |
97.5% (683 ms) |
93.7% (650 ms) |
97.5% (777 ms) |
97.5% (105 ms) |
57.0% (1,530 ms) |

Gemini 4 Carbon |
97.5% (7,575 ms) |
92.4% (7,415 ms) |
96.2% (5,333 ms) |
97.5% (100 ms) |
62.0% (102,403 ms) |

Gemini 4 Argon |
97.5% (3,785 ms) |
92.4% (3,676 ms) |
96.2% (4,121 ms) |
97.5% (100 ms) |
87.3% (16,636 ms) |

Gemma 3 1B (Local) |
15.2% (353 ms) |
68.4% (252 ms) |
87.3% (359 ms) |
96.2% (105 ms) |
N/A |

Table 3 reveals the sharpest contrast on small local models. While frontier models handle 60 stub schemas at 97.5% accuracy, local Gemma 3 1B collapses to 15.2% under full-context prompting (17.4% direct, 14.8% overlap, 0% OOD at 1,344 tokens/turn). Pruning the catalog to 5 tools with offline TurboQuant lifts Gemma 3 1B by +53.2 pp to 68.4% (91.3% direct) while cutting tokens by 86% (to 184 tokens/turn) and latency from 353 ms to 252 ms. Jev Top-3 pruning lifts Gemma 3 1B to 87.3% ( +72.1 pp, 100% direct, 85.2% overlap), and Jev Direct Dispatch reaches 96.2% at 105 ms P50.

### 5.3 Suite C: Live Production Harness (Claude Code 2.1.325)

Stateless Messages API benchmarks omit two realities of production coding agents: built-in MCP tool deferral (ToolSearch) and provider prompt caching. We therefore ran 1,610 live interactive sessions on Claude Code 2.1.325 via pseudo-terminal automation (bench/run_claude_code_eval.mjs, bench/pty_session.py) connected to a real stub MCP server: 632 Sonnet 5.5 sessions and 478 Opus 5.5 sessions on the 60-tool catalog ( N=79 ), plus 500 Sonnet 5.5 sessions on the full 443-tool BFCL catalog with real parameter schemas ( N=100 ).

[图注] Figure 3: Production agent harness trade-offs measured across 1,610 live Claude Code 2.1.325 sessions. Upfront per-query pruning breaks provider prefix caching and raises cost 2.5× – 3.6× ; deferred Jev Top-5 pruning on 443 BFCL tools eliminates the 7.5k-token deferred-name prefix to halve cost ($0.042 to $0.022/task) and cut tokens by 26%; confidence-gated direct dispatch bypasses 93.7% of sessions at 121 ms P50.

[图注] Table 4: Suite C: Live Claude Code 2.1.325 Harness Evaluation on 60 Tools (Sonnet 5.5, N=79 , 632 sessions) and 443 Real BFCL Tools (Sonnet 5.5, N=100 , 500 sessions; warm-cache cost averaged over queries 51–100).

Catalog |
Setup |
Accuracy [95% CI] |
Req/Task |
Start Prompt |
Tok/Task |
P50 Turn |
Cost/Task |

60 Tools |
Stock Claude Code (ToolSearch deferral) |
96.2% [92.4, 100] |
2.95 |
21,169 |
70,315 |
6,559 ms |
$0.029 |

60 Tools |
Schemas upfront (ENABLE_TOOL_SEARCH=false) |
94.9% [89.9, 98.7] |
2.82 |
39,492 |
125,064 |
7,284 ms |
$0.041 |

60 Tools |
Tool-Prune TurboQuant Top-5, upfront |
92.4% [86.1, 97.5] |
2.80 |
39,492 |
111,810 |
6,696 ms |
$0.101 |

60 Tools |
Tool-Prune TurboQuant Top-5, deferred |
92.4% [86.1, 97.5] |
2.90 |
21,169 |
70,726 |
5,612 ms |
$0.032 |

60 Tools |
Tool-Prune Jev Top-3, upfront |
93.7% [88.6, 98.7] |
2.80 |
39,492 |
111,363 |
7,997 ms |
$0.104 |

60 Tools |
Tool-Prune Jev Top-3, deferred |
96.2% [92.4, 100] |
2.89 |
21,169 |
70,254 |
6,161 ms |
$0.032 |

60 Tools |
Tool-Prune Jev Direct Dispatch ( τ\!=\!0.85 )† |
97.5% [93.7, 100] |
0.22 |
n/a |
5,206 |
121 ms |
$0.002 |

60 Tools |
Experimental Code Mode (REPL) |
92.4% [86.1, 97.5] |
4.23 |
16,388 |
87,349 |
7,796 ms |
$0.038 |

443 BFCL |
Stock Claude Code (ToolSearch deferral) |
88% [82, 95] |
2.97 |
28,712 |
86,454 |
4,916 ms |
$0.042 |

443 BFCL |
All 443 schemas upfront |
86% [79, 93] |
1.99 |
124,534 |
247,963 |
3,737 ms |
$0.037 |

443 BFCL |
Tool-Prune Jev Top-5, deferred |
90% [84, 96] |
2.98 |
21,137 |
64,186 |
4,881 ms |
$0.022 |

443 BFCL |
Tool-Prune Jev Top-5, upfront |
89% [83, 95] |
1.99 |
40,476 |
80,695 |
3,893 ms |
$0.108 |

443 BFCL |
Tool-Prune TurboQuant Top-5, upfront |
88% [82, 94] |
1.97 |
40,476 |
79,881 |
3,617 ms |
$0.108 |

†Direct dispatch cost reflects Anthropic API usage only (excludes TypeSafe API charges) and routes tool names without generating arguments.

Table 4 and Figure 3 reveal three findings that stateless benchmarks miss:

- 1.

On 60 tools with deferral, pruning buys nothing; upfront per-query pruning hurts cost. Stock Claude Code already defers 60 stub schemas behind ToolSearch (96.2% accuracy, $0.029/task). Turning deferral off and pruning per query saves 7k prompt tokens per request (46.9k to 40.2k), yet mutating the tool prefix on every prompt causes cache writes to jump from 10.1k to 36k tokens/task, raising cost from $0.041 to $0.101–$0.104/task.

- 2.

At 443 real BFCL schemas, deferred Jev Top-5 pruning halves cost and cuts tokens by 26%. Even with deferral enabled, Claude Code injects all 443 deferred tool names into every fresh session (7,500 tokens written to cache). Pruning the catalog to Top-5 before deferral eliminates that name list, dropping first-prompt size from 28,712 to 21,137 tokens, total prompt tokens from 86,454 to 64,186 ( -26\% ), and warm-cache cost from $0.042 to $0.022/task ( -48\% ) at 90% vs. 88% accuracy and matched latency (4.88 s vs. 4.92 s).

- 3.

Code Mode adds round-trips; Direct Dispatch changes the order of magnitude. On Sonnet 5.5 (60 tools), experimental Code Mode averaged 4.23 model requests/task (7.80 s P50, 92.4% accuracy) vs. 2.95 for stock. On Opus 5.5 (478 sessions), Code Mode closed the accuracy gap (96.2% vs. 96.2% stock) but widened the latency gap (4.54 req/task, 7.90 s vs. 5.28 s P50). By contrast, Jev Direct Dispatch bypassed 93.7% of sessions on both models (0.22 req/task, 121 ms P50, 97.5% Sonnet / 96.2% Opus, $0.002–$0.004 Anthropic cost).

## 6 Failure Modes and Limitations

A grounded deployment guide requires stating clearly where each mechanism fails:

#### Per-Query Prefix-Cache Invalidation.

Whenever an API provider bills prompt-cache writes at a premium over cache reads, changing the upfront tool list on every user turn destroys prefix reuse (Table 4: $0.041 → $0.101 on 60 tools; $0.037 → $0.108 on 443 tools). Upfront per-query pruning is therefore best suited to stateless API calls, short-lived single-turn agents, or constrained local models (such as Gemma 3 1B) where context window and attention capacity dominate. Inside long-lived cached sessions, pruning should operate at session/domain boundaries or ahead of deferred tool registries.

#### Irrecoverable Offline Retrieval Misses.

Once TurboQuant excludes the target tool from Top-5, the downstream LLM cannot recover it. On the 60-tool catalog, TurboQuant’s 3–4 unique misses (94.5% Top-5 recall on the 73 in-domain queries) occurred on purely semantic paraphrases lacking shared stems with the tool schema: e.g., “what files have I changed so far?” (git_status) and “look up the current weather in Tokyo online” (web_search_query). Adding a small synonym/domain hint to the tool’s criteria or escalating ambiguous queries ( s_1<0.34 ) to a semantic tier eliminates these misses (Jev achieved 100% Top-3 recall).

#### Direct-Dispatch Argument Boundary.

Direct dispatch delivers a 54× latency reduction (121 ms vs. 6,559 ms), but it selects only the tool name and does not synthesize structured JSON arguments. In Suite C, scoring tool-name selection without argument extraction flatters direct dispatch relative to full agent turns. Production systems should reserve dispatch() for zero-argument tools, deterministic parsers, or fast routing gates that hand off to a specialized argument extractor.

#### Near-Duplicate Schemas and Single-Call Scope.

Across the 443 merged BFCL tools, all five Claude Code setups plateaued at 86%–90% with overlapping 95% CIs because the merged pool contains near-duplicate tool names (solve_quadratic vs. solve_quadratic_equation) that retrieval alone cannot disambiguate. Moreover, our benchmarks measure single-call routing, where Code Mode’s multi-call fan-out and loop execution advantages cannot manifest. Finally, Claude Code fixes an MCP server’s tool list at connection time; dynamic per-prompt pruning in production requires an MCP proxy that updates exposed tools between turns.

## 7 Related Work

#### Tool-Augmented LLMs and Function Calling.

Toolformer [12] and ReAct [13] established interleaved reasoning and external API invocation, while Gorilla [8] (and its Berkeley Function Calling Leaderboard, BFCL) and ToolLLM [10] scaled evaluation to hundreds and thousands of real-world APIs. ToolLLM relies on a fine-tuned dense neural retriever to shortlist candidate APIs before LLM planning; Tool-Prune complements this line by providing a zero-dependency sub-millisecond offline retriever (TurboQuant) alongside pluggable on-device and calibrated cloud tiers.

#### Sparse, Dense, and Quantized Retrieval.

Lexical retrieval via BM25 [11] remains a strong, fast baseline, whereas retrieval-augmented generation [6] and dense passage retrieval [5] trade model footprint for semantic recall. TurboQuant draws directly on Count-Sketch [3], the Fast Johnson-Lindenstrauss Transform (SRHT) [1], 1-bit Quantized JL residual correction (QJL) [15], and PolarQuant/TurboQuant online vector quantization [14], adapting them to compact, schema-weighted tool retrieval in pure JavaScript, Python, and Rust SIMD.

#### Selective Routing and Conformal Prediction.

Model cascades and learned routers such as FrugalGPT [4] and RouteLLM [7] reduce inference cost by routing easy queries away from frontier LLMs. Conformal prediction [2] formalizes variable-sized prediction sets that expand under ambiguity. Tool-Prune applies both ideas to tool calling: autoSelectCandidates() adapts schema set size to score-distribution uncertainty, and dispatch() short-circuits high-confidence queries before invoking an LLM.

## 8 Conclusion
