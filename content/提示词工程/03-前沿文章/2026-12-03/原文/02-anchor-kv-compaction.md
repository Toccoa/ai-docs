# 原文存档｜Anchor: Amortized KV-Cache Compaction for Procedural Skills

> 来源：Hasso Plattner Institute / University of Potsdam；Amazon（第一作者的工作完成于 Amazon 实习期间）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.02283
> 说明：本文件为原文存档（arXiv HTML 纯文本清洗），供与中文译文对照。

---

## Abstract

LLM agents increasingly rely on long procedural skills: prompts packaging tool schemas and invocation instructions that consume extensive context on every request. KV-cache compaction promises to reclaim this budget by emitting a compacted KV prefix for unseen skills in a single forward pass, yet existing methods perform poorly on procedural skills, producing missing or inaccurate tool calls. We identify a key training mechanism behind this, the anchoring effect: when knowledge-preservation (reconstruction) and instruction-following (tool-calling) objectives are trained sequentially, the second stage erases most of what the first stage stored, leading to sub-optimal final tool-call accuracy. We therefore present Anchor (Amortized Neural KV Compaction with Held-On Reconstruction), an emitter network trained with on-policy distillation anchored by a low-weight reconstruction objective that keeps stored knowledge intact while improving tool-call fidelity. We also find that evaluating skill compaction also remains an open problem: on some existing agentic benchmarks, strong base models score nearly as well without the skill in context, leaving no headroom to measure what a compacted prefix preserves. We therefore propose DomainBench: 716 tasks from 100 procedural skills, answerable only with the skill in context and graded on tool calls at three nested granularity: tool name, argument keys, and argument values. At 4× compaction Anchor recovers 65.1% and 58.9% of full-context tool-use fidelity on two LLM backbones against 5.5–45.0% for four prior methods.

## 1 Introduction

Skill documents are becoming increasingly important for LLM agents to execute specialized work (Li et al., 2025; Lu et al., 2026). These skills often contain tool-calling knowledge like tool schemas, interaction templates and invocation instructions that LLM agents must follow (Schick et al., 2023; Qin et al., 2023; Patil et al., 2023; Yao et al., 2023), and we refer them as Procedural Skills. In real-world agent systems, such skills can be substantially long to sufficiently steer the system towards the optimized user experience (Li et al., 2026). Holding these long procedural skills in plain KV-cache consumes extensive context window for every user request (Pope et al., 2022). To mitigate the problem, KV-cache compaction methods reclaim the context budget by compressing the skill KV cache into a fixed length prefix or at a given compression ratio. However, we empirically find that the existing methods do not optimize for tool-calling scenarios and thus perform poorly on compacting long procedural skills, leading to missing or inaccurate tool calls.

To fill this gap, we propose to meta-trains an emitter network to produce a compacted KV cache for procedural skills in a single forward pass. This amortization allows fast adaption to unseen procedural skills and thus is a more realistic setting (Mu et al., 2024; Ge et al., 2024; Chevalier et al., 2023; Zhang et al., 2024b; O'Neill et al., 2026) than per-document optimization (Eyuboglu et al., 2025; Hardalov et al., 2026). We adopt a two-stage training pipeline where the first stage focuses on preserving the knowledge in the skill document and the second stage trains for instruction-following. Crucially, we observe a tension between these two learning tasks. We find that when the two stages are performed sequentially, the instruction-following task erases most of the knowledge-preservation ability built from the first stage within the early steps. This is problematic because verbatim knowledge-preservation is important essentially for tool-calling skills (Dong et al., 2026; Shan et al., 2025). Based on the insight, we propose Anchor (Amortized Neural KV Compaction with Held-On Reconstruction). As shown in Figure 1, keeping the knowledge-preservation objective active at second stage sufficiently fixes the above problem, retaining reconstruction token F1 to the level where the first stage left it and improving the final instruction-following performance. Our discovery also resonates with the study of catastrophic forgetting (McCloskey and Cohen, 1989; Kirkpatrick et al., 2017) and continual-learning (Li et al., 2018; Rebuffi et al., 2017).

Figure 1: Left: Overview of the training pipeline. A frozen LLM encodes the skill file into per-layer hidden states H; Anchor reuses the base model's own key/value projections to emit a short KV prefix that seeds the same frozen LLM. L\_KP asks the model to regenerate the document from the prefix (knowledge-preservation), and L\_IF asks it to emit the right tool call (instruction-following). Top right: the two objectives are in tension if trained sequentially. IF-only stage 2 erases the stored knowledge, whereas keeping reconstruction active (IF + KP) reaches higher tool-call F1 and holds the reconstruction token F1 stage 1 established; training from scratch (open markers) reach neither. Bottom right: on the same held-out suite, an LLM judge (1–5) places Anchor at 3.34 against a full-context reference of 3.8 and a no-skill floor of 1.41, ahead of four tuned compaction baselines.

A second gap is the absence of a reliable evaluation setup for procedural skill compaction. First, on existing skill usage benchmarks a skill in context sometimes barely moves the agent above the no-skill baseline due to the advancing tool-calling ability of the base model (Han et al., 2026; Chacko et al., 2026; Pysklo et al., 2026). As a result, there is no headroom to show how much a compacted KV prefix can still preserve. Second, few benchmarks measure the tool-call correctness at the granularity which the skill file specifies. Mostly a tool-call is graded by an LLM judge or simple success rate (Qin et al., 2023; Guo et al., 2025), providing limited insight into the diagnosis signal. We therefore present DomainBench, which places the base model genuinely on the performance floor and grades the performance at three granularity levels of tool name, argument keys and argument values. We carefully curate 716 tasks from 100 procedural skills and the base model without the skill documents has a F1 score below 0.003 on average, while the full-context reference lifts the score over 0.75. In that range Anchor recovers 65.1% and 58.9% of full-context tool-use fidelity at 4× compaction on our two backbones, against 5.5% to 45.0% for four previous methods at the same level of compaction. Anchor also shows strong compaction capability on two public agentic benchmarks, exceeding the best baseline on each backbone by 5.0–11.7 points on the benchmark metrics. We also show that our approach performs on par with the per-skill optimized method on a long document information retrieval benchmark. On two further public benchmarks with human-written documents, MedCalc-Bench (Khandekar and others, 2024) and APIBench (Patil et al., 2023), Anchor is the best compactor in 4 of 6 settings and the only one that never falls below the no-document baseline. Our contributions are as follows.

- We study the anchoring effect in KV-cache compaction for procedural skills: training instruction-following on top of a finished knowledge-preservation stage erases what was stored, undermining the final performance.
- We propose DomainBench, 716 procedural tasks graded on tool-call fidelity at three nested granularities, the tool name, the argument keys and the argument values, and answerable only with the skill in context.
- We propose Anchor, an amortized compaction model that emits a per-layer KV prefix for a frozen base model in one forward pass. Extensive experiments across two LLM backbones, four benchmarks and four previous compaction methods demonstrate the superior performance of Anchor, scoring the best on 6 out of 8 experiment setting, and on 4 of 6 further settings with human-written documents.

## 2 Related Work

**Compacting KV caches.** Different studies have explored various approaches to compact KV caches, covering both training-free and training-based methods. Attention Matching compacts a cache in a training-free manner (Zweiger et al., 2026). Its values are synthesized in closed form, but its keys remain a subset of the original ones. It sits in a line of cache surgery research direction that prunes, evicts, or merges a cache that already exists (Zhang et al., 2023; Li et al., 2024; Xiao et al., 2024; Bouyahiaoui et al., 2026; Tian et al., 2025), whose limits are being charted as a rate-distortion problem (Colaco and Lahjouji, 2026) and whose performance is sensitive to the queries (Luo et al., 2026). Cartridges (Eyuboglu et al., 2025), instead treats the cache as free parameters and distills a corpus into them by gradient descent in the manner of context distillation (Snell et al., 2022), and extending to collections of documents (Hardalov et al., 2026). But for every new document a new round of training is needed, making this approach not practicable for fast changing skill content.

**Amortized compaction.** Amortized methods instead meta-train one emitter and run only one forward pass per new document. SKIM learns to compress procedural skills into adaptive soft tokens through a compactor and a LoRA adapter for the base model (Wang et al., 2026). Activation Beacon interleaves beacon tokens that condense a long context into per-layer activations, reusable across queries with the base frozen (Zhang et al., 2024b). KV-Distill amortizes selection itself, training a scorer to decide which original rows survive and an additional LoRA (Chari et al., 2025), so it carries both the rate bound of selection and a modified consuming model. Still is the closest predecessor to our approach, which utilizes a per-layer Perceiver to synthesize compressed KVs (O'Neill et al., 2026). However, the output artifact is fixed in length and the focus remains knowledge-level compaction. Anchor fills the gap by training for length-adaptive procedural skill KV compaction. Table 1 places the methods we discuss on four axes that matter for this setting.

Table 1: Method comparison. Amortized means the method generalizes to unseen documents in a single forward pass. KV-param means it emits key–value states directly. Procedural means it targets or evaluates procedural tool-use tasks with executable scoring. Length-adaptive means the emission budget scales with document length rather than occupying a fixed token count. Rows in bold are the four methods we select as baselines. We choose SKIM over Activation Beacon and KV-Distill because it is a follow-up work directly targeting procedural skills.

| Method | Amortized | KV-param | Procedural | Length-adaptive | Core mechanism |
| --- | --- | --- | --- | --- | --- |
| Attention Matching [ICML26] | ✗ | ✓ | ✗ | ✓ | Key selection + Value synthesization |
| Cartridges [ICLR26] | ✗ | ✓ | ✗ | ✗ | Per-Context gradient descent on KV |
| **SKIM [arXiv 2026.06]** | ✓ | ✗ | ✓ | ✓ | Adaptive soft tokens learning |
| Activation Beacon [ICLR2025] | ✓ | ✓ | ✗ | ✓ | Per-layer beacon activations |
| KV-Distill [arXiv 2025.03] | ✓ | ✓ | ✗ | ✓ | Trained scorer selects + LoRA refines |
| **Still [arXiv 2026.06]** | ✓ | ✓ | ✗ | ✗ | Per-layer Perceiver cross-attention |
| Anchor (ours) | ✓ | ✓ | ✓ | ✓ | Windowed pool + linear head |

## 3 Method

### 3.1 Setup

Let θ be a frozen LLM with n layers and hidden dimension d. A procedural skill c is a token sequence of length L\_c = |c|. Given a query q, the standard approach samples a response y = (y\_1, …, y\_T) from p\_θ(y | c, q). We train an emitter with parameters φ to map the skill to a compact per-layer cache

Z\_φ(c) = ( ( K\_φ^ℓ(c), V\_φ^ℓ(c) ) )\_{ℓ=0}^{n-1},   (1)

where each key and value tensor contains m = m(c; r) active slots (defined in equation 3). The goal is

p\_θ( · | Z\_φ(c), q ) ≈ p\_θ( · | c, q ),   (2)

with only φ optimized and θ fixed.

### 3.2 Architecture

Figure 2: The skill's hidden states are partitioned into disjoint windows and are average-pooled wrt. a learned softmax weights. A linear per-layer head reshapes each slot (equation 5), and the base model's frozen key and value projections turn the slots into cache entries, which keeps synthesized entries on the manifold attention expects.

The compaction pipeline can be decomposed into four steps.

**(1) Encoding.** The frozen LLM first reads c in one pass and we record the hidden state of every token t at layer ℓ as h\_t^ℓ ∈ R^d. Stacking gives H ∈ R^{L\_c × n × d}.

**(2) Length-adaptive windowed pooling.** Given ratio r, the slot budget is

m\_i = ceil( L\_c / r ),   (3)

so the artifact scales with document length rather than occupying a fixed budget. The reduction is where information is lost, so it is where we place learned capacity. Let W\_j be slot j's window over the real tokens; each slot is a weighted sum over its own window, with weights from a scorer s\_ψ:

p\_j^ℓ = Σ\_{t ∈ W\_j} [ exp( s\_ψ(h\_t^0)\_ℓ ) / Σ\_{t' ∈ W\_j} exp( s\_ψ(h\_t'^0)\_ℓ ) ] · h\_t^ℓ,   s\_ψ(h) = W\_ψ h + b\_ψ,   (4)

with W\_ψ ∈ R^{n × d} and b\_ψ ∈ R^n. The scorer is shared across slots, while its n output coordinates provide layer-specific scores. Zero-initializing W\_ψ and b\_ψ makes weighting uniform, so the initial operator is exactly windowed mean pooling.

**(3) Emission head.** The emission head contains an affine transform with W ∈ R^{n × d × d} plus a residual to each layer's pooled slots:

p̃\_j^ℓ = p\_j^ℓ + W\_ℓ p\_j^ℓ + b\_ℓ.   (5)

W\_ℓ and b\_ℓ are shared across slots with zero-initialization. The scorer decides what enters a slot, and the emission head determines how the pooled state is updated.

**(4) Cache construction.** Let P̃^ℓ = ( p̃\_1^ℓ, …, p̃\_m^ℓ ). We route these states through the frozen base LLM. Although the slots are new, every emitted key and value traverses the same layer norm and projections as a real token, so the result lies on the manifold attention expects. Slots carry no positional encoding because pooled slots do not correspond to token positions and our ablations show the prefix is content-addressable rather than order-addressable.

### 3.3 Training objective

All cross-entropy terms use the standard token-level autoregressive loss. We upweight tokens belonging to schema identifiers (tool names and argument keys) by α = 3.

**Stage 1: Knowledge preservation.**

L\_KP(φ) = E\_c [ CE( c | Z\_φ(c) ) ],   (6)

where reconstruction is teacher-forced over all L document tokens and only the emitter parameters φ are updated.

**Stage 2: Instruction following with a reconstruction anchor.**

Warm-started from stage 1, we distill the instruction-following signals into the emitted cache. For each training triple (c, q, y*), the current student first produces an on-policy rollout ỹ = ( ỹ\_1, …, ỹ\_T̃ ) ~ p\_θ( · | Z\_φ(c), q ). At rollout step t, define teacher and student next-token distributions over vocabulary item v on the same history:

p\_{T,t}(v) = p\_θ( v | c, q, ỹ\_{<t} ),
p\_{S,t}^φ(v) = p\_θ( v | q, ỹ\_{<t}, Z\_φ(c) ).   (7)

The on-policy distillation loss is the mean forward KL along this rollout:

L_KD(φ) = E\_{(c, q), ỹ} [ (1 / T̃) Σ\_{t=1}^{T̃} D\_KL( p\_{T,t} ‖ p\_{S,t}^φ ) ].   (8)

The rollout is sampled without differentiating through its discrete tokens; gradients enter through the student's scores in equation 8. Because an initially weak student may visit unhelpful trajectories, a separate teacher-forced pass supplies exact supervision on the gold response:

L_gold(φ) = E\_{(c, q, y*)} [ CE( y* | Z\_φ(c), q ) ].   (9)

Finally, Stage 2 replays the same whole-document reconstruction objective on its skill examples:

L_anchor(φ) = E\_c^{stage2} [ CE( c | Z\_φ(c) ) ].   (10)

The complete objective is

L\_IF = L_KD + λ L_gold,   L\_stage2 = L\_IF + μ L_anchor,   (11)

where L\_IF carries the label "instruction following" and the second term of L\_stage2 carries the label "knowledge preservation". Thus, the KL and gold terms teach behavior, while the low-weight anchor prevents the emitted cache from losing the decodable skill content acquired in Stage 1. We set λ = 1 and μ = 0.2 in our experiments. Each training row has one gold answer, and only L_gold pulls the student toward that reference. L_KD uses no reference: it matches the student to the teacher reading the full skill on the student's own samples, so it rewards any solution the teacher would produce. Appendix G.6 shows that the gold term also helps when task completion is judged by LLMs that accept alternative valid solutions.

### 3.4 Training data

Training can be done on any data that provides samples as (skill or instruction (c), task (q), ground truth (y*)) tuples. We construct a dataset from various sources, including Super-NaturalInstructions (Wang et al., 2022), Unnatural Instructions (Honovich et al., 2022), and a large synthetic corpus of procedural skills we build from xLAM (Zhang et al., 2024a; Liu et al., 2024). To construct the synthetic corpus, we start from an xLAM training-family toolset, use Gemma-4-31B-it to propose additional in-domain tools, retain only well-formed JSON schemas with unique tool names, and render the accepted tools into a structured procedural skill c. Conditioned on c, Gemma then proposes a task q and simulates an agentic trajectory to produce the grounded answer y*. Qwen3.6-35B-A3B cross-validates each task and answer, after which deterministic checks enforce schema validity, required arguments, cross-call referential integrity, response grounding, and task-type conformance. Queries are globally deduplicated and evaluation families are held out from training. Across the four sources, the resulting full training corpus contains over 61k unique skill files and 640,833 task–answer pairs; Appendix B gives the full breakdown. This dataset is used to train Anchor and the baseline methods as well.

## 4 DomainBench

DomainBench answers the question of whether a compacted skill still steers behavior, and it is built with two properties existing benchmarks lack. The first is sufficient headroom. The tested base models scores on average below 0.003 F1 without the skills in context, while the same model reading the skill files in context reaches 0.763 on Qwen3-4B and 0.825 on Gemma-4-E4B. Any nonzero score is therefore attributable to the compacted document rather than to parametric knowledge. Figure 3 shows that the two conditions differ by 0.056 on LongBench v2, 0.026 on SOP-Bench, and 0.007 on SWE-Skills-Bench. The second property is granularity. We grade a call the way a skill document specifies it, by tool name, then argument keys, then argument values, which localizes where compaction fails instead of collapsing the failure into one pass or fail.

To construct DomainBench, we carefully curate 716 tasks over 100 procedural skills. Each skill document is opening with an identity, then a framework of interaction rules, then a typed API specification of the tools, and closing with numbered operating instructions. Tasks are generated from each skill's available tool set, summing up to 436 single tool-call tasks and 280 multi tool-call tasks. We leverage the strong gemma-4-31B-it to generate skill files, tasks, and also answers. Every task and answer must then survive a three-judge majority vote and is finally audited by a human annotator. A predicted tool call is compared to gold at three nested levels. Tool requires the tool name to match, Schema additionally requires the argument-key set to match, and Call additionally requires every argument value to match, so Call ≤ Schema ≤ Tool. Values are compared character-exactly after whitespace and case normalization at every level. Although DomainBench skills are synthesized by the same teacher as part of the training split, we guarantee the tool-families are distinct and thus prevent the data leakage problem. The tools are not invented from scratch: each skill is built around a tool family of the xLAM function-calling dataset (Liu et al., 2024), and synthesis lets us control the quality and complexity of the tasks while keeping the headroom above. Call-F1 is order-free by design; Appendix G.1 adds an order- and dependency-aware evaluation, and Appendix G.7 a schema-only baseline that receives the tool definitions without the procedural instructions. DomainBench is released at https://huggingface.co/datasets/phoeniwwx/DomainBench.

Figure 3: Headroom on each benchmark's own metric evaluated on Qwen3-4B. Only DomainBench leaves a range wide enough to separate compaction methods.

## 5 Experiments

**Baselines and benchmarks.** We choose four methods from Table 1 as baselines. Attention Matching (AM) (Zweiger et al., 2026) selects a subset of keys and synthesizes the corresponding values so as to best match the full-context attention output and mass; Cartridges (Eyuboglu et al., 2025) runs gradient descent on learnable KV parameters per document; Still (O'Neill et al., 2026) meta-trains an amortized per-layer Perceiver compactor; and SKIM (Wang et al., 2026) compacts skill files into soft tokens rather than into cache entries. Each baseline is swept on our training set and reported at its best configuration. Our primary benchmark is DomainBench; we additionally report results on three public benchmarks: SWE-Skills-Bench (Han et al., 2026), real agentic coding in which each task's requirement document is graded by pytest suites generated from its acceptance criteria and executed in a container; SOP-Bench (Li et al., 2025), seven domains of multi-turn procedure following with expert-written SOPs, scored by pass rate, which we macro-average over domains; and LongBench v2 (Bai et al., 2025), adversarial four-way multiple choice that tests factual long-context recall. Detailed protocols are in Appendix D. Section 5.1 further reports MedCalc-Bench (Khandekar and others, 2024) and APIBench (TF Hub) (Patil et al., 2023), whose documents are human-written.

**Implementation.** Our backbones are Qwen3-4B-Instruct-2507 (Yang et al., 2025) and Gemma-4-E4B-it (Team et al., 2026). Gemma-4 interleaves 35 sliding-window layers with 7 full-attention layers and we expose the compacted cache only to the full-attention layers that own a KV cache (Appendix D gives the layer coverage of every method). Decoding uses nuclear sampling, and all training and evaluation ran on 8×H200 nodes. Unless stated otherwise, we compact at a ratio of r = 4 for Anchor and AM; the three methods with a fixed emission length use 768 tokens, an effective ratio around 4 on DomainBench; Appendix G.4 controls this budget difference against Still. Anchor, SKIM and Still are trained for an identical budget of 7,200 global steps, while Cartridges follows its default per-document recipe. Other details are reported in Appendix C.2.

### 5.1 Main Results

Table 2 reports the overall comparison across all settings. On DomainBench, the four baselines recover between 5.5% and 45.0% of the available headroom, and they perform differently on two backbones: Cartridges is the strongest baseline on Qwen3-4B at 45.0% yet the second weakest on Gemma-4-E4B at 18.3%, whereas SKIM moves in the opposite direction, from 31.6% to 37.5%. Anchor recovers 65.1% and 58.9%, exceeding the best baseline on each backbone by +0.153 and +0.176 Call-F1. Table 3 breaks these results down by metric. AM already fails at tool naming, the coarsest of the three levels. This likely reflects the difficulty of retaining a complete procedural specification by selection alone: for declarative knowledge, retaining the right keywords can already preserve much of what a document says, whereas a procedural skill demands more than that. Among the trained baselines, SKIM and Cartridges perform comparably, indicating that an amortized compactor is not necessarily inferior to per-context optimization. Anchor remains the strongest method throughout, and tasks requiring multiple tool calls are generally harder than single-call ones.

Table 2: Compaction fidelity across four benchmarks. Scores are averaged from 3 seeded runs. Recovery is max((score − base) / |reference − base| × 100%, 0). On SWE-Skills no methods can exceed base, so we report Δ base instead. Bold indicates the best skill method and underline the second-best. Qwen3-4B-Instruct-2507:

| Method | DomainBench Call-F1 | Recovery | SOP-Bench Macro TSR | Recovery | LongBench v2 Accuracy | Recovery | SWE-Skills Pass Rate | Δ base |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base (no skill) | 0.001 | 0.0% | 0.244 | 0.0% | 0.302 | 0.0% | 0.405 | 0.000 |
| Full-context reference | 0.763 | 100.0% | 0.270 | 100.0% | 0.358 | 100.0% | 0.412 | 0.007 |
| Attention Matching | 0.072 | 9.3% | 0.078 | 0% | 0.341 | 69.6% | 0.118 | −0.287 |
| Still | 0.125 | 16.3% | 0.253 | 34.6% | 0.328 | 46.4% | 0.239 | −0.166 |
| SKIM | 0.242 | 31.6% | 0.241 | 0% | 0.311 | 16.1% | 0.157 | −0.248 |
| Cartridges | 0.344 | 45.0% | 0.211 | 0% | 0.351 | 87.5% | 0.211 | −0.194 |
| **Anchor** | **0.497** | **65.1%** | **0.307** | **242.3%** | 0.337 | 62.5% | **0.356** | **−0.049** |

Gemma-4-E4B-it:

| Method | DomainBench Call-F1 | Recovery | SOP-Bench Macro TSR | Recovery | LongBench v2 Accuracy | Recovery | SWE-Skills Pass Rate | Δ base |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Base (no skill) | 0.002 | 0.0% | 0.196 | 0.0% | 0.211 | 0.0% | 0.422 | 0.000 |
| Full-context reference | 0.825 | 100.0% | 0.368 | 100.0% | 0.345 | 100.0% | 0.438 | 0.016 |
| Attention Matching | 0.047 | 5.5% | 0.031 | 0% | 0.232 | 15.7% | 0.101 | −0.321 |
| Still | 0.231 | 27.8% | 0.201 | 2.9% | 0.247 | 26.9% | 0.233 | −0.189 |
| SKIM | 0.311 | 37.5% | 0.185 | 0% | 0.224 | 9.7% | 0.135 | −0.287 |
| Cartridges | 0.153 | 18.3% | 0.221 | 14.5% | **0.301** | **67.2%** | 0.194 | −0.228 |
| **Anchor** | **0.487** | **58.9%** | **0.271** | **43.6%** | 0.278 | 50.0% | **0.344** | **−0.078** |

Anchor also remains strong on the two public agentic benchmarks. On SOP-Bench, AM and SKIM emit prefixes noisy enough to leave the model worse off than the no-skill base. On SWE-Skills-Bench, no method produces a compacted skill that helps the base model, which we attribute to the difficulty of the benchmark and to the density of code blocks in its documents. Anchor nevertheless incurs the smallest regression; since the full skill itself adds only 0.007 pass rate over no skill on Qwen3-4B, this benchmark mainly measures how much a compacted skill degrades the agent. We further find that existing KV-compaction methods perform well on LongBench v2, a long-context knowledge-recall benchmark; although Anchor is not trained for such tasks, it performs on par with the best baselines. Section 5.1 and Appendix G report further experiments beyond these four benchmarks.

Table 3: Call-F1 is broken out over tasks whose gold sequence is a single call and those requiring multiple calls. Recovery is 100(Call − base) / (oracle − base). Anchor is shown at both r = 4 and r = 8. Bold indicates the best skill method and underline the second-best.

| Method | Tool-F1 | Schema-F1 | Call-F1 all | single | multi | Recovery |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3-4B-Instruct-2507 | | | | | | |
| Base (no skill) | 0.009 | 0.001 | 0.001 | 0.001 | 0.001 | 0.0 |
| full-context reference | 0.944 | 0.805 | 0.763 | 0.783 | 0.732 | 100.0 |
| AM (r = 4) | 0.164 | 0.101 | 0.072 | 0.078 | 0.063 | 9.3 |
| Still | 0.219 | 0.149 | 0.125 | 0.130 | 0.117 | 16.3 |
| SKIM | 0.433 | 0.263 | 0.242 | 0.244 | 0.239 | 31.6 |
| Cartridges | 0.410 | 0.366 | 0.344 | 0.363 | 0.314 | 45.0 |
| **Anchor (r = 4)** | **0.613** | **0.531** | **0.497** | **0.518** | **0.464** | **65.1** |
| Anchor (r = 8) | 0.520 | 0.424 | 0.325 | 0.344 | 0.295 | 42.5 |
| Gemma-4-E4B-it | | | | | | |
| Base (no skill) | 0.009 | 0.002 | 0.002 | 0.000 | 0.005 | 0.0 |
| full-context reference | 0.918 | 0.867 | 0.825 | 0.865 | 0.763 | 100.0 |
| AM (r = 4) | 0.138 | 0.083 | 0.047 | 0.060 | 0.026 | 5.5 |
| Still | 0.301 | 0.274 | 0.231 | 0.234 | 0.226 | 27.8 |
| SKIM | 0.441 | 0.360 | 0.311 | 0.355 | 0.242 | 37.5 |
| Cartridges | 0.317 | 0.219 | 0.153 | 0.160 | 0.142 | 18.3 |
| **Anchor (r = 4)** | **0.557** | **0.499** | **0.487** | **0.529** | **0.422** | **58.9** |
| Anchor (r = 8) | 0.446 | 0.375 | 0.334 | 0.353 | 0.304 | 40.3 |

Figure 4: Compaction ratio against Call-F1 on DomainBench, for both backbones. Anchor and AM scale their budget with document length and so trace a curve; SKIM and Still emit a fixed number of entries and appear as horizontal lines.

Figure 4 traces Call-F1 against the compaction ratio on DomainBench. At 1×, AM and Anchor perform at roughly the same level, around 85% of the full-context reference. Beyond 2×, however, AM degrades sharply on both backbones, whereas Anchor declines more gradually. This reinforces the observation that retaining only a fraction of the context is damaging for procedural skills and indicates further investigation. The fixed-length methods SKIM and Still operate at an effective ratio of 4× and perform comparably to, or slightly better than, Anchor at 8×.

Table 4: Third-party benchmarks with human-written documents (accuracy). Bold marks the best compaction method in each row.

| Backbone | Benchmark | No doc. | Full doc. | AM | Still | SKIM | Cartridges | Anchor (r = 4) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3-4B | MedCalc-Bench | 0.354 | 0.822 | 0.185 | 0.327 | 0.115 | **0.694** | 0.635 |
| Qwen3-4B | APIBench TF Hub, request's card | 0.127 | 0.896 | 0.000 | 0.111 | 0.000 | 0.258 | **0.283** |
| Qwen3-4B | APIBench TF Hub, domain's cards | 0.120 | 0.301 | 0.001 | 0.253 | 0.000 | 0.239 | **0.262** |
| Gemma-4-E4B | MedCalc-Bench | 0.367 | 0.827 | 0.342 | 0.046 | 0.231 | 0.100 | **0.522** |
| Gemma-4-E4B | APIBench TF Hub, request's card | 0.286 | 0.965 | 0.079 | 0.241 | 0.000 | 0.128 | **0.369** |
| Gemma-4-E4B | APIBench TF Hub, domain's cards | 0.295 | 0.588 | 0.219 | 0.253 | 0.000 | **0.421** | 0.361 |

**Human-written documents.** To test documents written by people and applications outside our training distribution, we add MedCalc-Bench (Khandekar and others, 2024) and APIBench (TF Hub) (Patil et al., 2023), the latter with either the requested API's card or all cards of its domain as the document (Appendix G.2). Anchor is the best compaction method in 4 of 6 settings and second to the per-document Cartridges in the other two (Table 4). It is also the only compaction method that never falls below the no-document baseline, which, together with SOP-Bench's expert-written SOPs, indicates that the gains are not specific to synthetic skills.

**Order, schemas and task completion.** Call-F1 is order-free, so we evaluate the 76 order-dependent DomainBench tasks with one call per round, where a call receives a tool result only if it matches a remaining gold call: Anchor solves 0.301 of them, against 0.103 for Cartridges and at most 0.040 for the other baselines (full context 0.437). A schema-only baseline that receives the tool definitions but no procedural instructions reaches Call-F1 0.329, below Anchor's 0.497, and adding the schemas verbatim to Anchor's prompt raises it further to 0.565. Under three LLM judges that accept alternative valid solutions, including gpt-oss-120b from a model family not used to build the gold, Anchor completes 0.41–0.49 of the tasks against at most 0.24 for the other compaction methods, and the method ranking matches Call-F1 (Appendix G.8).

**Efficiency.** On one H200, Anchor compacts a skill in 138 ms, 49 ms more than full context baseline. And it retains 102.6 MiB of KV per skill against 422.1 MiB for full context, adds 0.88 GiB of emitter weights, and matches full context's TTFT and decoding speed after the build; Cartridges needs 487 s of training per skill (Appendix G.5).

Figure 5: All experiments are warm-started from the same stage 1 checkpoint and are evaluated on DomainBench. (a) measures knowledge-preservation across Stage 2; identifier match percentage tells how many critical words (tool name, argument key and values) are matched when the skill document is reconstructed from the emitted prefix. (b) compares the final F1 scores of different anti-drift constraints.

### 5.2 Analysis: What the Anchor Does

The objective of Section 3.3 keeps knowledge preservation active while Stage 2 distills behavior into the prefix. We interrogate that choice through three questions: when preserved knowledge is lost, whether retaining it changes downstream behavior, and whether the mechanism is reconstruction in particular or anti-drift regularization of any kind. Figure 5(a) shows that the stored knowledge is lost early in Stage 2 but is recovered once the anchor is present, while the remaining arms stay flat for the rest of training. Figure 5(b) shows that the anchored arm surpasses the instruction-following-only arm at every level of granularity, and most markedly on the fine-grained Call-F1, where it more than doubles the score. Beyond the reconstruction anchor, we also implement a generic L2-norm variant; it outperforms the unconstrained arm but still trails the explicit anchor by a wide margin. We therefore conclude that an explicit anchor preserves the knowledge acquired in the earlier stage, and that this preservation translates into better downstream performance. We also see that without the anchoring term our method performs similar to SKIM and worse than Cartridges. This means that the superior performance of Anchor is largely achieved by the training objectives.

### 5.3 Ablations

Table 5: Ablations on training objectives. Note that the last two blocks are warm started from stage-1 init.

| Condition | Judge ↑ | Tool ↑ | Schema ↑ | Call ↑ |
| --- | --- | --- | --- | --- |
| Base (no skill) | 1.41 | 0.000 | 0.000 | 0.000 |
| Full-context reference | 3.80 | 0.802 | 0.667 | 0.559 |
| Stage-1 init | 1.47 | 0.034 | 0.034 | 0.017 |
| Stage-2 cold start | 2.98 | 0.486 | 0.391 | 0.311 |
| **Terms on and off** | | | | |
| L_KD | 2.20 | 0.164 | 0.045 | 0.034 |
| L_gold | 2.90 | 0.364 | 0.221 | 0.152 |
| L_KD + L_anchor | 2.52 | 0.266 | 0.158 | 0.147 |
| L_gold + L_anchor | 3.02 | 0.492 | 0.362 | 0.254 |
| L_KD + L_gold | 3.01 | 0.474 | 0.324 | 0.254 |
| **L_KD + L_gold + L_anchor** | **3.34** | **0.580** | **0.471** | **0.398** |
| **Anchor weight μ** | | | | |
| μ = 0.4 | 3.35 | 0.564 | 0.414 | 0.325 |
| μ = 0.6 | 3.24 | 0.432 | 0.347 | 0.298 |
| μ = 0.8 | 3.21 | 0.475 | 0.379 | 0.262 |

We now ablate our architectural and training-objective choices. All experiments use Qwen3-4B-Instruct-2507 at a 4× compaction ratio and are evaluated on a held-out test set; judge scores are assigned by gemma-4-31B-it on a 1–5 scale, assessing whether the model follows the given natural or unnatural instructions, and Tool/Schema/Call-F1 follow the protocol introduced above. This held-out set is sampled from the same four training sources of Section 3.4, with its skills and tool families excluded from training, so it isolates the effect of each design choice under a distribution matched to training; its absolute values are consequently not comparable with the DomainBench results of Table 3, which additionally carry a domain shift. Table 5 presents the ablation over loss terms and objective choices. Neither KL alone nor gold-CE alone performs well; adding the anchor term on top of either lifts every metric, a fourfold improvement in the case of KL alone. The combination of all three terms is the best configuration. The anchor is also most effective at a low weight: raising μ from 0.2 to 0.8 increasingly harms performance.

Table 6: Training and architecture choices.

| Condition | Judge ↑ | Tool ↑ | Schema ↑ | Call ↑ |
| --- | --- | --- | --- | --- |
| **KL direction** | | | | |
| Forward | 2.20 | 0.164 | 0.045 | 0.034 |
| Reverse | 1.60 | 0.073 | 0.006 | 0.000 |
| **Anchor input** | | | | |
| H | 3.34 | 0.580 | 0.471 | 0.398 |
| original K\|V | 3.00 | 0.469 | 0.345 | 0.315 |
| **Positional embedding** | | | | |
| NoPE | 3.34 | 0.580 | 0.471 | 0.398 |
| RoPE | 3.15 | 0.490 | 0.401 | 0.374 |
| **Pooling strategy** | | | | |
| w. s\_ψ | 3.34 | 0.580 | 0.471 | 0.398 |
| w/o. s\_ψ | 3.28 | 0.520 | 0.45 | 0.334 |

Table 6 ablates the key architectural design choices. First, in our setting forward KL is substantially better than the reverse KL used in SDFT (Shenfeld et al., 2026). We attribute this to the fact that reverse KL is most effective once the student already produces meaningful outputs for the teacher to grade on, whereas our student is very weak at the beginning; we therefore adopt the forward direction and add a ground-truth forcing path. Second, pooling the encoder's hidden states rather than the base model's own K|V keeps all operations in a space that the per-layer head can still reshape, which leads to better performance on every metric. We also find that positionless embedding for the compacted slots performs better than RoPE on every metric, probably because the shortened prefix becomes now more content-addressable rather than position-addressable. Finally, leaving out the learned weights for pooling does not cost the LLM judge score much but affects the actual tool-calling metrics a lot, meaning that the weights we learned is more useful for actual procedural actions than general instruction following.

## 6 Conclusion

LLM agents increasingly rely on procedural skill documents, yet we find that existing KV-cache compaction methods handle them poorly on both instruction-following and tool-calling fidelity. Prior work has separately studied amortized KV synthesis, procedural soft-token compression, and reconstruction-based latent compression. We show that, for amortized KV compaction of unseen procedural skills, behavior distillation rapidly erases schema information, and that retaining reconstruction during this stage substantially improves executable tool-call fidelity. We also address the absence of a benchmark that offers both fine-grained tool-call evaluation and a clear headroom between the full-context reference and the no-skill base, and propose DomainBench to fill that gap. Evaluated on two backbones and four benchmarks, Anchor recovers 65.1% and 58.9% of full-context fidelity at 4× compaction, the strongest result among the methods we compare.

### AI use statement

In this work, we used generative AI tools for generating synthetic data for training and for benchmark. Data generation prompts are hand-written then refined by LLMs. Benchmark data are cross-validated by human annotators, while training data is validated by another LLM. We also use LLMs to aid paper writing in terms of grammar and writing check. We have reviewed all AI-assisted work. We did not use AI tools for idea formulation and literature review. We take responsibility for the final content of this work, including text, claims or artifacts produced with the aid of generative AI.

### G.7 Order, schemas and task completion（摘录）

The no-skill floor lacks both the procedural instructions and the API definitions. To separate the two, we add (i) a schema-only baseline, in which the frozen model receives only the skill's tool schemas (12.6% of the skill's tokens) and no procedural instructions, and (ii) Anchor ++ schema, in which Anchor compacts the whole skill document exactly as before and the same tool schemas are additionally given verbatim in the prompt. Anchor alone is the original setting, where the model receives the skill only through the compacted KV slots.

A schema-only baseline that receives the tool definitions but no procedural instructions reaches Call-F1 0.329, below Anchor's 0.497, and adding the schemas verbatim to Anchor's prompt raises it further to 0.565. Under three LLM judges that accept alternative valid solutions, including gpt-oss-120b from a model family not used to build the gold, Anchor completes 0.41–0.49 of the tasks against at most 0.24 for the other compaction methods, and the method ranking matches Call-F1 (Appendix G.8).

---

> （以下为附录：A DomainBench 构造、B 训练数据构成、C 实现细节与超参数、D 完整实验设置、E 一个完整的 DomainBench 样例、F 数据构造提示词、G 补充实验（含 Table 11–17），为构造细节、伪代码、样例与表格，存档从略。）
