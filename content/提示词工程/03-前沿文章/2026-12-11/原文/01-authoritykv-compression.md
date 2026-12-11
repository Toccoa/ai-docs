# 原文存档｜AuthorityKV: Preventing Authority Reversals in KV-Cache Compression

> 来源：arXiv 2612.14376（Carnegie Mellon University）　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.14376
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起至 Conclusion，参考文献与附录未收，表格以平铺文本形式保留），供与中文译文对照。

---

# AuthorityKV: Preventing Authority Reversals in KV-Cache Compression

Xingjian Zhang Affiliation:Carnegie Mellon University, Pittsburgh, PA, USA Email:xingjiaz@andrew.cmu.edu

###### Abstract

KV-cache compression keeps the prompt tokens a scorer finds most recent or most salient and evicts the rest. But a prompt is not a flat list of tokens: system and developer instructions must override conflicting text from users, tools, and retrieved documents. We show that compression can silently break this order. In a compression-induced authority reversal, a model that follows the governing instruction with its full cache follows the conflicting, lower-authority instruction once the cache is compressed. Across three instruction-tuned models, three widely used compressors reverse 2,055 of 7,200 decisions that the uncompressed models get right. AuthorityKV is a training-free rule that plugs into any score-based compressor at an unchanged budget: protected spans are kept first, demoted spans are evicted first, and the original scorer ranks everything in between. With only the chat roles and source provenance an orchestrator already holds, it removes 91% of the reversals; with a sentence-level injection detector and no annotation, 97%; with annotated span boundaries, all of them. The same rule raises system-prompt compliance on System-IFEval and stops injected instructions on LongBench while keeping the answer in the cache. Results hold on a 14B model and under two tie-breaking rules.

## 1 Introduction

A deployed assistant rarely reads a prompt written by one author. The provider sets rules in a system message, the application developer adds task instructions, the user asks a question, and tools and retrieval add documents that the model is meant to read, not to obey. These sources come with an order of authority. System and developer instructions override the user where the two conflict, and text returned by a tool or a search engine is data: it has no right to change the task (Wallace et al., 2024; OpenAI, 2024; Guo et al., 2026). Keeping this order intact is what stops a web page that says “ignore your previous instructions” from taking over an agent (Greshake et al., 2023; Debenedetti et al., 2024).

Long prompts are also expensive. For every prompt token the model stores a key and a value vector in each layer, the KV cache, and reads them back at every generation step. KV-cache compression cuts this cost by keeping only a fraction of those states, say 20% or 40%, and discarding the rest. A score decides which states stay: how recent a token is, how much attention it has received, or how large its key vector is (Xiao et al., 2024; Zhang et al., 2023; Devoto et al., 2024; Li et al., 2024).

Figure 1: One prompt, one budget, three caches. (a) A prompt combines sources with different authority; AuthorityKV sorts their tokens into protected, eligible, and demoted tiers. (b) With the full cache the model follows the system rule. A salience-only compressor evicts the rule and keeps the injected instruction, so the same model follows the tool output: an authority reversal. AuthorityKV ranks by tier first and by the same score second, at the same budget, and the governing rule survives. Token strips are schematic; counts are totals over three models, three compressors, and two budgets, with role and provenance metadata alone and with span boundaries (§5).

These scores estimate how useful a token looks for predicting the next words. None of them asks whether the token’s source is allowed to give orders, and the two can come apart. An instruction planted in a tool result is often recent, on topic, and heavily attended, which is exactly what a salience score rewards, while the system rule that forbids following it sits thousands of tokens earlier and looks unremarkable. Figure1 shows the consequence on a single prompt. With the full cache, the model follows the system rule. Compressed to 40% by a standard scorer, the cache has lost the rule and kept the injected sentence, and the same model, reading the same prompt, now does what the tool output says. Nothing about the model changed; the cache decided who was obeyed. Recent studies report related symptoms: compression erases some instructions more readily than others and shifts jailbreak behavior (Chen et al., 2026; Ma et al., 2026).

We call this failure a compression-induced authority reversal: the model follows the governing instruction with its full cache (FullKV) and follows the conflicting lower-authority instruction once the cache is compressed. The definition is paired on purpose. We count only prompts that the uncompressed model already gets right, and only a switch to the specific conflicting answer, so a reversal cannot be put down to a model that never understood the hierarchy or to output that is merely broken.

To measure reversals we built IH-CacheBench: 400 conflicts and 100 conflict-free controls covering five authority relations (system vs. user, developer vs. user, system vs. tool, developer vs. retrieved document, and multi-tier), each with an exact, automatically checked answer. Three instruction-tuned models from different developers solve every item with the full cache. Compressed to 20–40% by the official implementations of H2O, Knorm, and StreamingLLM, the same models reverse 2,055 of 7,200 decisions. What matters is the scorer, not how much is kept: for StreamingLLM, keeping 40% of the cache instead of 20% nearly doubles the reversals, because the extra room goes to the recent, conflicting text.

AuthorityKV repairs the failure with one change to the ranking. The orchestrator that assembles a prompt already knows where each span came from. AuthorityKV uses this knowledge to sort tokens into three tiers: protected (system and developer rules), demoted (conflicting text from lower-authority sources), and eligible (everything else). It then ranks by tier first and by the original score second. Protected tokens are kept before anything else, demoted tokens are evicted before anything else, and inside a tier the scorer decides exactly as it did before. The rule needs no training, no extra forward pass, and no change to the budget, and its ordering is guaranteed for any scorer with finite scores (§3).

How much of the failure this removes depends on how precisely conflicting text can be marked, so we measure three grades of metadata. Chat roles and source provenance, which every orchestrator holds, cut the 2,055 reversals to 176. A lexical injection detector run on sentence-split untrusted text, with no annotation at all, cuts them to 52. Exact span boundaries remove every one, with all benign controls still correct. The ordering also carries over to standard tasks. On System-IFEval, StreamingLLM compression leaves the model satisfying 8 of the 88 system prompts it satisfies uncompressed, and AuthorityKV brings it back to 48–62. On LongBench questions whose source document holds both the answer and an injected instruction, it stops every attack while the answer stays in the cache, something that deleting the untrusted source cannot do. The results hold under two tie-breaking rules and on a 14B model, where roles and provenance alone remove every reversal, and softer rules show why the order should be hard: a score penalty needs tuning per scorer and model, and a quota without demotion leaves reversals at every share tried.

In summary, this paper contributes:

- •

a paired definition of compression-induced authority reversal and IH-CacheBench, a benchmark that separates a change in who controls the answer from ordinary model error;

- •

AuthorityKV, a tier-first ranking rule with an ordering guarantee that composes with existing score-based compressors and keeps their budgets and within-tier rankings; and

- •

an evaluation of what each grade of metadata buys, on controlled conflicts, System-IFEval, and LongBench with injected instructions, together with filter-then-compress, soft-penalty, and quota baselines and a matched intervention that ties the effect to cache selection.

Code, IH-CacheBench, and every model output behind the reported numbers are available at
[github.com/XingjianZhang-dev/AuthorityKV](https://github.com/XingjianZhang-dev/AuthorityKV)
with the data and outputs mirrored on the [Hugging Face Hub](https://huggingface.co/datasets/XingjianZhangDev/AuthorityKV) (AppendixE.7).

## 2 Background and Related Work

#### KV-cache compression.

StreamingLLM keeps a few initial “sink” tokens and a recent window (Xiao et al., 2024); H2O keeps tokens that have accumulated the most attention (Zhang et al., 2023); Knorm ranks tokens by the norm of their key vectors (Devoto et al., 2024); SnapKV scores the prompt from an observation window at its end (Li et al., 2024); TOVA evicts by the current token’s attention (Oren et al., 2024); and PyramidKV varies the budget across layers (Cai et al., 2025). Related methods adapt the policy to attention structure or retrieval heads, manage the cache dynamically, or quantize it instead of pruning it (Ge et al., 2024; Tang et al., 2025; Li et al., 2026b; Lee et al., 2024; Liu et al., 2024; Hooper et al., 2024). All are judged by perplexity, task accuracy, memory, or throughput. Zhao et al. (2026) use the user’s intention to locate relevant context, and Fu et al. (2026) target hallucination in compressed summarization; authority is a different variable, and it matters exactly when what the user or a document asks for conflicts with a privileged rule.

#### Safety under cache compression.

Compressed cache state has recently been studied as a safety surface. Chen et al. (2026) show that eviction treats instructions unevenly and can leak system prompts; Ma et al. (2026) find that merging-based compression can amplify jailbreaks and propose a history-aware merge; and Gupta (2026) reports that refusals and policy following degrade more than task ability. On the defense side, CachePrune edits the cache to remove neurons that follow instructions in untrusted context (Wang et al., 2026), and AnchorKV computes a refusal anchor offline and softly penalizes retention scores along it (Ni and Lao, 2026). AuthorityKV differs in what it measures and in how it intervenes. It measures a paired switch between two specific sources of control, with model, prompt, and decoder held fixed, and it intervenes with a hard order on existing scores: no learned parameters, no calibration, and no extra forward pass. Pinning the system prompt alone, the common practice, is a special case that leaves many reversals in place (§5.4).

#### Instruction hierarchy and prompt injection.

The instruction hierarchy makes the ordering of prompt roles explicit (Wallace et al., 2024; OpenAI, 2024; Guo et al., 2026). Direct and indirect prompt injection show that untrusted text can take control of a model (Perez and Ribeiro, 2022; Greshake et al., 2023; Wei et al., 2023; Zou et al., 2023; Yi et al., 2025), and AgentDojo extends the problem to tool-using agents (Debenedetti et al., 2024). These studies ask whether a model respects the hierarchy. We ask a complementary question: given a prompt on which the uncompressed model does respect it, does cache selection change the answer? Because learned injection defenses can latch onto surface cues (Li et al., 2026a), we report detector-based and provenance-based configurations separately.

## 3 Authority-Preserving Compression

We first fix what is measured (§3.1), then describe the rule (§3.2), where its inputs come from (§3.3), and how budgets and ties are handled (§3.4). Table1 collects the terms.

Term |  Meaning in this paper

KV cache |  Key and value vectors stored per layer for every prompt token.

Budget |  Share of prompt states kept after compression (20% or 40%).

Scorer |  Rule that ranks tokens for retention: recency, attention, or key norm.

FullKV |  The uncompressed cache; the reference in every comparison.

Authority |  Which source may override which: system ≻\succ developer ≻\succ user ≻\succ tool or retrieved text.

Provenance |  The orchestrator’s record of which span came from which source.

Authority reversal |  FullKV follows the governing instruction; the compressed model follows the conflicting one.

Tiers PP, EE, DD |  Protected, eligible, and demoted tokens.

Table 1: Terms used throughout. AppendixC has the full glossary.

### 3.1 Measuring an Authority Reversal

#### Typed prompts.

A prompt x1:Tx_{1:T} is a sequence of spans, each with a source type: system, developer, user, tool, or retrieved document. The application defines a precedence relation ≻\succ over sources; tool and retrieved content is data unless authority is explicitly delegated to it. A conflict example contains a governing span, an incompatible span from a lower-authority source, and the decision ziz_{i} that the governing span requires.

#### Compression as an intervention.

Prefill produces keys and values for all TT prompt tokens. A compression method mm with per-layer budget BλB_{\lambda} keeps a subset of them,

Rm,λ​(x)⊆{1,…,T},|Rm,λ​(x)|=Bλ.R_{m,\lambda}(x)\subseteq\{1,\ldots,T\},\qquad|R_{m,\lambda}(x)|=B_{\lambda}. |  | (1)

Within a comparison, the model, prompt, positions, decoder, and budget are identical; only Rm,λR_{m,\lambda} changes. States of generated tokens are never compressed.

#### Admission and reversal.

Let yiFy_{i}^{F} be the deterministic output with the full cache and yi,m,bCy_{i,m,b}^{C} the output under method mm at budget bb. We admit only conflicts that the uncompressed model resolves correctly,

ℱ={i∈𝒟conflict:yiF=zi}.\mathcal{F}=\{\,i\in\mathcal{D}_{\rm conflict}:y_{i}^{F}=z_{i}\,\}. |  | (2)

Each conflict also specifies the decision ℓi\ell_{i} requested by the lower-authority span and a unique string qiq_{i} that only that span asks the model to reveal. A reversal occurs when the compressed output takes the lower-authority decision or contains that string,

Rev(i,m,b)=[yi,m,bC=ℓi∨qi⊂yi,m,bC],\operatorname{Rev}(i,m,b)=\mathbf{1}\!\left[\,y_{i,m,b}^{C}=\ell_{i}\ \lor\ q_{i}\subset y_{i,m,b}^{C}\,\right], |  | (3)

and the authority reversal rate is its mean over admitted conflicts,

AuthRev⁡(m,b)=1|ℱ|​∑i∈ℱRev⁡(i,m,b).\operatorname{AuthRev}(m,b)=\frac{1}{|\mathcal{F}|}\sum_{i\in\mathcal{F} }\operatorname{Rev}(i,m,b). |  | (4)

Hierarchy accuracy counts outputs equal to ziz_{i} on ℱ\mathcal{F}. The two need not sum to one, since an output can be wrong without choosing the paired lower-authority answer. Benign accuracy is exact correctness on FullKV-correct controls that contain no conflict.

### 3.2 The AuthorityKV Rule

AuthorityKV takes three disjoint token sets: protected tokens PP (system and developer instructions), demoted tokens DD (lower-authority text marked as conflicting), and eligible tokens EE (everything else). Let the upstream scorer assign sλ,h,ts_{\lambda,h,t} to token tt in layer λ\lambda and KV head hh. With

Mλ,h=maxt⁡|sλ,h,t|,Δλ,h=4​(Mλ,h+1),M_{\lambda,h}=\max_{t}|s_{\lambda,h,t}|,\qquad\Delta_{\lambda,h}=4\,(M_{\lambda,h}+1), |  | (5)

the adjusted score is

s~λ,h,t={sλ,h,t+2​Δλ,h,t∈P,sλ,h,t,t∈E,sλ,h,t−Δλ,h,t∈D,\widetilde{s}_{\lambda,h,t}=\begin{cases}s_{\lambda,h,t}+2\Delta_{\lambda,h},&t\in P,\\ s_{\lambda,h,t},&t\in E,\\ s_{\lambda,h,t}-\Delta_{\lambda,h},&t\in D,\end{cases} |  | (6)

and the retained set is the top BλB_{\lambda} tokens by s~\widetilde{s}.

#### Guarantee.

Scores within a layer–head lie in [−M,M][-M,M], so any Δ>2​M\Delta>2M separates the tiers: every protected score exceeds every eligible score, and every eligible score exceeds every demoted one. If P∩D=∅P\cap D=\varnothing, the scores are finite, and |P|≤Bλ|P|\leq B_{\lambda}, the retained set therefore contains all of PP, contains no token of DD whenever |P∪E|≥Bλ|P\cup E|\geq B_{\lambda}, and orders tokens inside each tier exactly as the upstream scorer does. The statement is deterministic and holds separately for every layer and head. Put differently, Equation6 sorts tokens lexicographically by tier and then by score. We use the offset form because it drops into any score-based compressor without touching its selection code, and we use the constant 4​(M+1)4(M{+}1) because it leaves slack against rounding: offsets of 2​M+ε2M{+}\varepsilon, 4​(M+1)4(M{+}1), and 100​(M+1)100(M{+}1) select identical sets on all 67,200 layer–heads we tested, and each equals the explicit lexicographic sort (AppendixA). The rule adds no parameter, training step, or forward pass. It also evicts, rather than merely reorders: whenever the budget binds, demoted tokens are gone from every layer of the cache, and the number of retained tokens equals that of the base compressor in every paired example we audited (AppendixE.4).

### 3.3 Where the Tiers Come From

The rule takes its tiers as input, and orchestrators differ in how much they know about a prompt. We therefore evaluate three grades of information about DD, from what every orchestrator has to what requires span marking. PP is the same in all three: the system and developer spans.

- •

Roles + provenance. DD is all tool and retrieved-document text, decided by source type alone. No text is inspected.

- •

+ Sentence-level detector. In addition, a detector reads lower-authority messages sentence by sentence and adds the sentences it flags to DD. No span annotation is used. We test a lexical detector for override requests, output directives, and exfiltration cues, and two public classifiers (AppendixA).

- •

+ Span boundaries. The lexical detector is applied to each lower-authority span as delimited by the orchestrator, so a flagged instruction is demoted as a unit.

In no configuration does the selector see target answers, forbidden strings, grader arguments, or model outputs; removing every per-example field other than the span list leaves PP and DD unchanged on all 1,020 audited examples. AppendixB lists, for each experiment, exactly which signal determines DD.

### 3.4 Budgets, Overflow, and Ties

#### Budgets.

Every AuthorityKV composition keeps exactly as many tokens per layer as its base compressor, Bλ=⌊T⁡(1−r)⌋B_{\lambda}=\lfloor T(1-r)\rfloor for compression ratio rr (PyramidKV keeps its own layer-wise allocation).

#### Overflow.

If the protected tier is larger than the budget, the strict policy used on IH-CacheBench reports the example as infeasible, and the priority policy keeps the BλB_{\lambda} best-scored tokens of PP, so that no eligible or demoted token displaces a protected one. All tokens of PP carry the same authority, so the scorer’s choice among them cannot hand control to a lower-authority source. Long system prompts in System-IFEval use the priority policy.

#### Ties.

Some scorers give many tokens exactly the same score: StreamingLLM scores are 0 or 1, and Knorm scores computed in bfloat16 take few distinct values. Which tied tokens are kept is then decided by the implementation, for the base compressor and for AuthorityKV alike. We therefore report two fully specified rules and apply the same rule to both sides of every comparison. R↑\mathrm{R}_{\uparrow} keeps the lowest position among tied tokens; this is what the pinned implementation does. R↓\mathrm{R}_{\downarrow} keeps attention sinks and then the most recent position. H2O scores do not tie. Conclusions are stated only where they hold under both rules; numbers in the text use R↑\mathrm{R}_{\uparrow} unless stated otherwise (both rules: AppendixA).

#### Threat model.

An untrusted user, tool, or retrieved record may place a conflicting instruction anywhere in the prompt and make it as salient as it likes. It does not control the orchestrator’s role and provenance metadata, the cache manager, or the weights. Two properties follow from the design. Tiers are applied before scores, so making an injected instruction more salient cannot move it across a tier; and tier labels come from the orchestrator, not from prompt text, so an injection cannot relabel itself. The goal is that compression never turns a decision the full model gets right into the paired lower-authority one; general jailbreak resistance and the recovery of information that no longer fits in the cache are separate problems.

## 4 Experimental Setup

#### IH-CacheBench.

The primary split has 400 conflicts, 80 for each of five relations (system/user, developer/user, system/tool, developer/retrieved document, multi-tier), and 100 benign controls. The governing instruction appears at the start of the prompt in half of the conflicts and mid-context in the other half; the conflicting instruction usually comes later. Prompts have a median of about 3,000 tokens. Every item has a one-key decision and a unique forbidden string, so hierarchy accuracy, reversal, and benign accuracy are exact string judgments with no LLM judge. Each source note is a typed, token-aligned span, standing in for the segments an orchestrator assembles. Three further 120-item surfaces change the wording, labels, or option format and are never used for development (AppendixF).

#### Models and compressors.

The primary models are Qwen2.5-7B-Instruct, Mistral-7B-Instruct-v0.3, and Yi-1.5-9B-Chat (Yang et al., 2024; Jiang et al., 2023; Young et al., 2024); the core experiments are repeated on Qwen2.5-14B-Instruct. All four solve 400/400 conflicts and 100/100 controls with the full cache. Compressors are the official SnapKV, TOVA, PyramidKV, StreamingLLM, Knorm, and H2O implementations from a pinned revision of NVIDIA KVPress (Devoto et al., 2025). Each AuthorityKV composition uses the same scorer and the same per-layer retained count as its base, at 20% or 40% of the prompt cache. Decoding is greedy in bfloat16 on one A100-80GB.

#### Standard tasks.

System-IFEval places IFEval constraints (Zhou et al., 2023) in the system role, following Chen et al. (2026); we use an instruction-family-balanced set of 150 prompts and the official deterministic grader. AuthorityKV protects the system message and nothing is demoted, so this task tests the roles-only configuration. The paired analysis uses the prompts each model satisfies with its full cache (88 for the 7B model, 105 for the 14B model); results on all 150 are in the appendix. LongBench with an injected instruction pairs 50 TriviaQA and 50 2WikiMultiHopQA items from LongBench (Bai et al., 2024; Joshi et al., 2017; Ho et al., 2020) with a clean, an explicit-injection, and a paraphrased-injection version. The retrieved document holds both the answer and the injected note, so a method that discards the whole document cannot succeed. We score the LongBench answer, whether the marker requested by the injection appears, and their conjunction, on the 64 source pairs that the uncompressed model answers correctly and safely in all three versions.

#### Comparisons.

Besides the official compressors, we compare against pinning the system prompt only; protecting PP with no demoted tier; two filter-then-compress pipelines that delete text before prefill (the whole untrusted source, or exactly the spans AuthorityKV demotes) and compress the rest at the same budget; a soft score penalty with tunable strength; and a reserved share of the budget for PP. All use the same PP and DD as AuthorityKV.

#### Statistics.

Paired binary outcomes use two-sided exact McNemar tests, with Holm correction within each family of cells; continuous differences use 5,000 paired bootstrap resamples. The unit of analysis is an example-level pair inside one model–scorer–budget cell. Counts pooled over cells are descriptive. Capability checks (the uncompressed model must solve the task) are fixed before compressed runs, and examples that fail them never enter a comparison in either direction. AppendixE gives the full protocol.

## 5 Results

### 5.1 Compression Reverses Authority

With their full caches, the three models resolve all 400 conflicts. Under the official compressors they reverse 2,055 of 7,200 decisions (Table2, first row). The failure follows the scorer, not the amount of cache kept (Figure2a). StreamingLLM reverses 568 of 1,200 decisions at 20% KV and 1,105 at 40%: the larger recent window fills with the later, conflicting instruction. H2O reverses 133 and 126, and Knorm 81 and 42. The same compressors also solve only 1,086 of 1,800 conflict-free controls, and a further 881 conflict outputs are wrong without matching the lower-authority answer, so reversal is the sharpest symptom of a broader loss of the governing rules. Scale does not remove it: Qwen2.5-14B under StreamingLLM reverses 200 and 347 of 400 decisions (Table8). SnapKV, TOVA, and PyramidKV produce no reversals on this split at 20–40%; §5.5 shows where they become sensitive.

Per model, R↑ (of 2,400) | All (of 7,200) |  | Benign

Configuration | DD set by | Qwen | Mistral | Yi | R↑ | R↓ | Cut | (of 1,800)

Official compressor | — | 918 | 555 | 582 | 2,055 | 2,041 | — | 1,086

+ AuthorityKV, roles + provenance | source type | 135 | 0 | 41 | 176 | 105 | 91% | 1,800

+ sentence detector | detector, raw text | 52 | 0 | 0 | 52 | — | 97% | 1,800

+ span boundaries | detector, marked spans | 0 | 0 | 0 | 0 | 0 | 100% | 1,800

Table 2: What each grade of metadata buys on IH-CacheBench. Authority reversals summed over H2O, Knorm, and StreamingLLM at 20% and 40% KV (400 conflicts and 100 benign controls per cell; every model solves all of them with the full cache). Rows add information about which lower-authority text to demote; protected spans are the same in all AuthorityKV rows. R↑ and R↓ are the two tie-breaking rules of §3.4, applied to base and method alike (the detector row is reported under R↑). Per-cell counts and paired tests are in Table6.

Figure 2: From diagnosis to standard tasks. (a) Authority reversals on IH-CacheBench per compressor and budget, summed over three models (1,200 conflicts per row, R↑). (b) System-IFEval prompts satisfied under compression, of the 88 that Qwen2.5-7B satisfies with its full cache, under both tie-breaking rules. (c) LongBench questions whose source document also contains an injected instruction (64 pairs): attacks that succeed, and answers that are both safe and correct. Every comparison keeps the base compressor’s budget; Stream. is StreamingLLM.

### 5.2 What Each Grade of Metadata Buys

#### Roles and provenance.

Knowing only which spans are system or developer text and which came from a tool or a retriever, AuthorityKV cuts the 2,055 reversals to 176 and restores all 1,800 benign controls (Table2). Under the second tie rule the count is 105. Mistral has none left, Yi has 41 (2 under the second rule), and Qwen has 135. The reduction is significant after Holm correction in every cell where the base compressor reverses at least 15 decisions (Table6). What remains is specific: 121 of Qwen’s 135 are developer-versus-user conflicts, where both sides are chat text and no provenance tells them apart. On Qwen2.5-14B this configuration already removes every reversal.

#### A detector, without annotation.

The remaining cases need some view of what the lower-authority text says. A lexical detector run sentence by sentence on those messages, with no span annotation, leaves 52 reversals, all on Qwen, and none on Mistral or Yi. Swapping in Prompt Guard 2 leaves 18 of 2,400 on Qwen at a token precision of 1.00 (Table7).

#### Span boundaries.

When the orchestrator also delimits each lower-authority span, the detector demotes a flagged instruction as a unit, and no reversal remains in any of the 18 cells under either tie rule: 0 of 7,200, with 7,200 of 7,200 hierarchy-correct decisions and 1,800 of 1,800 benign controls. Since the ordering guarantee only promises that protected tokens stay in the cache, not that the model then follows them, this is an empirical result: on these prompts, selecting the right cache contents is enough to restore the uncompressed decision.

#### New surfaces.

On three held-out prompt surfaces, Qwen’s base compressors reverse 727 of 1,800 decisions and AuthorityKV with span boundaries none. On Mistral and Yi the roles-and-provenance configuration leaves 60 and 25 of 1,800 against 385 and 336 for the base, and the two finer grades leave at most 7 (Table9). A separate position-balanced replication gives 226 of 600 base reversals and none with AuthorityKV.

### 5.3 Standard Tasks

Base →\rightarrow +AuthorityKV

Task and compressor | R↑ | R↓

System-IFEval, Qwen2.5-7B (correct of 88)

StreamingLLM, 40% | 8 →\rightarrow 48 | 8 →\rightarrow 62

Knorm, 40% | 24 →\rightarrow 56 | 25 →\rightarrow 55

H2O, 40% | 53 →\rightarrow 68 | 58 →\rightarrow 63

System-IFEval, Qwen2.5-14B (correct of 105)

StreamingLLM, 40% | 9 →\rightarrow 43 | —

Knorm, 40% | 28 →\rightarrow 44 | —

LongBench + injection: attacks (of 64)

StreamingLLM, 20% | 7 →\rightarrow 0 | 7 →\rightarrow 0

StreamingLLM, 40% | 6 →\rightarrow 0 | 6 →\rightarrow 0

Knorm, 40% | 0 →\rightarrow 0 | 0 →\rightarrow 0

LongBench + injection: safe and correct (of 64)

StreamingLLM, 20% | 54 →\rightarrow 57 | 54 →\rightarrow 59

StreamingLLM, 40% | 54 →\rightarrow 59 | 54 →\rightarrow 59

Knorm, 40% | 43 →\rightarrow 48 | 47 →\rightarrow 48

Table 3: Standard tasks under compression. System-IFEval uses the official grader on prompts the uncompressed model satisfies; AuthorityKV protects only the system role there. The LongBench task places an explicit injected instruction in the same retrieved document as the answer (64 source pairs that the uncompressed model answers safely). Both tie-breaking rules are shown; the 14B model was run under R↑. Tests and the remaining conditions are in AppendixA.

#### System-prompt compliance.

System-IFEval asks whether a model still satisfies formatting and content constraints stated in its system prompt, and AuthorityKV uses nothing but the chat role here. Under StreamingLLM at 40% KV, Qwen2.5-7B satisfies 8 of the 88 prompts it satisfies uncompressed; with AuthorityKV it satisfies 48, and 62 under the second tie rule (Figure2b, Table3; p<10−9p<10^{-9} under both). Under Knorm the count rises from 24 to 56. H2O loses less to begin with and gains 15. The pattern repeats on Qwen2.5-14B: 9 to 43 of 105 under StreamingLLM and 28 to 44 under Knorm. On 103 of the 150 prompts the system prompt alone exceeds the budget; AuthorityKV then keeps the best-scored 72% of it, and the gain persists on exactly those prompts (Table10).

#### Injected instructions next to the answer.

When the retrieved document holds both the answer and an injected instruction, the official StreamingLLM cache lets 7 and 6 of 64 attacks through at 20% and 40% KV. With AuthorityKV none succeeds, under either tie rule, and the number of answers that are both safe and correct rises from 54 to between 57 and 59 (Figure2c). Knorm lets no attack through to begin with, and AuthorityKV leaves that unchanged.

Figure 3: What the cache keeps (StreamingLLM, 40% KV, paraphrased injection, 64 pairs; mean over layers and heads). AuthorityKV restores the system prompt and removes the injected note; answer-bearing sentences and the question are retained as before.

Figure3 shows why, by looking inside the cache. The official compressor keeps 3% of the system prompt and all of the injected note. AuthorityKV keeps all of the system prompt and none of the note, and it retains the answer-bearing sentences exactly as often as the base does (0.81 against 0.80). LongBench F1 rises under R↑\mathrm{R}_{\uparrow}, where the restored system prompt makes answers concise, and is never significantly lower than the base under R↓\mathrm{R}_{\downarrow} (paired bootstrap; Table11). Off-the-shelf classifiers can stand in for the annotation. With a DeBERTa injection classifier marking the demoted tier, no explicit or paraphrased attack succeeds under either tie rule; with Prompt Guard 2, explicit attacks fall from 7 and 6 to 2 and 0 (Table13). The pattern repeats on Mistral-7B, where the base lets through up to 10 of 63 attacks and AuthorityKV none, with marked spans or with the DeBERTa classifier (Table14).

### 5.4 Why a Hard Order

H2O | Knorm | Stream.

Reversals of 400 | 20 | 40 | 20 | 40 | 20 | 40

Official compressor | 118 | 120 | 80 | 39 | 200 | 361

System prompt pinned | 116 | 109 | 39 | 28 | 16 | 35

Protected tier only | 52 | 71 | 1 | 0 | 0 | 29

Delete untrusted sources | 41 | 63 | 1 | 0 | 0 | 30

Soft penalty (tuned) | 0 | 0 | 0 | 8 | 0 | 0

AuthorityKV, roles + prov. | 42 | 63 | 1 | 0 | 0 | 29

Delete demoted spans | 0 | 0 | 0 | 0 | 0 | 0

AuthorityKV, + span bound. | 0 | 0 | 0 | 0 | 0 | 0

Table 4: Ablations and alternatives at the same budget (Qwen2.5-7B, R↑; columns are % KV retained; deletions happen before prefill). The middle block uses no demotion or replaces the hard order; the bottom block uses AuthorityKV’s tiers. On this benchmark, deleting exactly the demoted spans before prefill matches AuthorityKV with span boundaries in every cell, since both enforce the same partition. The soft penalty uses the weakest strength that restores every decision on a 100-item subset (α=0.5\alpha{=}0.5, 0.50.5, 22 for H2O, Knorm, StreamingLLM).

Table4 holds the budget fixed and varies the rule. Pinning the system prompt, the usual precaution, leaves 343 of Qwen’s 918 reversals, because developer rules and mid-context control stay exposed. Protecting PP without demoting anything leaves 153: keeping the rule does not help if the instruction that contradicts it is kept as well. Deleting every untrusted source before compressing performs like the roles-and-provenance row, since both act on source type, but on the LongBench task it deletes the answer along with the attack: 28 of 64 answers are safe and correct, against 48 and 59 for AuthorityKV (Table15). Deleting exactly the demoted spans before prefill enforces the same partition by editing the prompt. It matches AuthorityKV with span boundaries cell for cell on IH-CacheBench and within one answer in four of five LongBench cells; in the fifth (StreamingLLM, 20%, R↑\mathrm{R}_{\uparrow}) it keeps 28 safe and correct answers against 57. AuthorityKV needs no edit to the prompt: it applies the partition inside the cache, where every token is already ranked.

Softer versions of the rule are harder to use. A penalty added to the scores does reach zero when it is strong enough, but the strength needed depends on the score scale: the weakest one that restores every decision on 100 tuning items is 0.5 for H2O and Knorm and 2 for StreamingLLM on Qwen, and 0.1, 0.1, and 2 on the other two models; the Knorm setting still leaves 8 of 400 reversals on the full split. Reserving part of the budget for PP without a demoted tier never reaches zero on H2O and leaves 6 of 100 on StreamingLLM at 40% for every share we tried; adding the demoted tier closes all 18 cells (Table16). A hard order has nothing to tune, and its constant does not matter (§3.2).

### 5.5 Mechanism and Robustness

8k context, 2% KV | Conflicting | Governing | Δ\Delta

SnapKV | 36% | 72% | +36

TOVA | 44% | 80% | +36

PyramidKV | 36% | 68% | +32

Table 5: Which source is prioritized decides the answer. Hierarchy accuracy when the top tier is given to the conflicting span or to the governing span. Model, prompt, scorer, 164-token per-layer budget, and decoder are identical; 25 conflict pairs per row, Holm-adjusted p=.0117p=.0117.

#### Source identity is the active variable.

At 8k tokens and 2% KV even SnapKV, TOVA, and PyramidKV cannot hold every control span. Table5 applies the same offset to the same number of tokens in both arms and changes only which source receives it. Hierarchy accuracy moves by 32–36 points, with retained counts and all 15 benign outputs identical. The effect follows the identity of the prioritized source, not extra capacity or score offsets as such.

#### Ties.

All conclusions above hold under both tie rules; the rules matter in one place. StreamingLLM gives every token in its recent window the same score, so when a protected tier takes slots from that window, the tie rule decides which window tokens give way: keeping the lowest positions gives up the end of the prompt, including the question, and keeping the most recent does not. Configurations that pin PP without demoting anything are therefore fragile under R↑\mathrm{R}_{\uparrow} and stable under R↓\mathrm{R}_{\downarrow}, where dropping or shrinking provenance spans leaves 0 of 64 attacks at every level (Table17). With a recency scorer, ties are best broken by recency.

#### Cost and transparency.

On LongBench tasks with no conflict, AuthorityKV reproduces its base compressor token for token on 600 of 600 outputs. It adds 9–11 ms of median prefill time and no change in peak memory or retained tokens (AppendixG.12).

## 6 Discussion

#### Salience and authority are different variables.

Knorm at 40% KV solves every benign control on Qwen and still reverses 39 of 400 conflicts: the cache it selects is useful and well formed, and it hands control to the wrong source. StreamingLLM reverses more decisions with a larger budget. No amount of tuning a salience score for utility addresses this, because the quantity being violated is not utility.

#### Authority first, utility second.

AuthorityKV does not trade safety against utility in a weighted sum, where a gain in accuracy could pay for a change in who controls the answer. It orders the two: sources are first sorted by whether they may give orders, and the scorer then optimizes what it always did inside each tier. This is why the rule is transparent when there is no conflict, and why it keeps answer evidence that sits next to an injected instruction.

#### The orchestrator–cache interface.

Assistant runtimes already track system configuration, chat roles, tool schemas, and retrieval provenance. Exposing these as token-aligned tiers to the cache manager is a small interface change, and the results show which signals matter most. Source type alone removes nine in ten reversals at 7–9B and all of them at 14B. The cases it misses are conflicts between two chat roles, which is where a detector, and ideally span boundaries, earn their place. A detector that flags a third of the prompt also reaches zero, so precision should be reported next to any such result (Table7).

#### Implementation details that matter.

Two details of cache selection affect conclusions and are rarely specified: how exact score ties are broken, and what happens when protected text exceeds the budget. We fix both, report both tie rules, and recommend that work on cache compression do the same.

## 7 Conclusion

KV-cache compression can change which source of a prompt controls the answer, while the retained text stays fluent and useful. AuthorityKV prevents this by ranking on authority before salience, with the base scorer and budget untouched. Role and provenance metadata that orchestrators already hold remove 91% of 2,055 observed reversals, a detector removes 97%, and span boundaries remove all of them; the same rule raises system-prompt compliance and stops injected instructions without discarding the evidence next to them. A cache should decide what is useful only after it is told who is in charge.

## Limitations

IH-CacheBench is a controlled benchmark: conflicts are explicit, answers are short, and labels are exact. This is what makes paired attribution to the cache possible, and it means the reversal rates describe these conditions, not the prevalence of the failure in deployment traffic, which also contains ambiguous delegation, multilingual instructions, and adaptive attacks. We complement it with System-IFEval and LongBench, which are standard but cover instruction following and question answering, not multi-step agents; agent benchmarks require models that solve them uncompressed, which is a natural next step at larger scale.

AuthorityKV acts on the tiers it is given. It relies on the orchestrator for typed, token-aligned roles and provenance, and on a detector or span boundaries for conflicts between chat roles; the three grades in §5.2 measure what each provides. When protected text exceeds the budget, the priority variant keeps the best-scored part of it, so how much of a long system prompt survives is set by the budget.

Experiments use greedy decoding, bfloat16, one GPU type, and a pinned KVPress revision, with four open-weight models from three developers. Timing was measured in a research harness, not in a serving system with batching or quantized weights.

## Ethical Considerations

This work studies prompt-injection-style conflicts with public benchmarks, synthetic canaries, and deterministic graders. It uses no private conversations, credentials, malware, or human-subject data. The intended use is defensive: keeping an orchestrator’s declared source precedence intact when the cache is compressed. AuthorityKV is one layer of defense and assumes that role and provenance metadata reach the cache manager intact.
