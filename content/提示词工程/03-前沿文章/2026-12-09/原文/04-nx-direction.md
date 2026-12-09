# 原文存档｜NXDirection: Bringing the NX-bit to the Residual Stream

> 来源：arXiv 2612.11013　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.11013
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起，参考文献已去），供与中文译文对照。

---

# NXDirection: Bringing the NX-bit to the Residual Stream

## Abstract

Indirect prompt injection attacks exploit the absence of any enforced boundary between instructions and data in the shared token stream of a language model. We show that such a boundary is nevertheless encoded as a linear direction in the residual stream, recoverable by per-token difference-in-means on hidden states. Intervening on externally-sourced (untrusted) tokens at inference time, via forward-pass hooks at a small number of layers, yields a training-free defense against indirect prompt injection, which we call NXDirection by analogy to the NX-bit in operating-system memory. The defense relies only on token provenance to identify external-data spans, and assumes no knowledge of whether or where an injection appears within them; all external-data tokens are untrusted by construction. The projection along this direction is removed from every such token — gated to fire only on tokens already projecting onto the instruction side. We evaluate on 9 instruct models across 3 families and 3 sizes (Llama-3, Qwen-2.5, Gemma-2; 2B–72B). On average, the defense lowers attack success rate from 41.2% to 0.05% on BIPIA and from 28.4% to 3.7% on AgentDojo, while clean-task utility (Uc) is largely preserved on both benchmarks (BIPIA 78.8%→75.4%, AgentDojo 38.0%→36.7%). We compare against five published defenses: two prompt-engineering defenses, two prompt-injection detectors, and an LLM-based injection filter. Because the intervention runs inside the forward pass — modifying residual-stream activations rather than rewriting the prompt beforehand or filtering the generation afterwards — it is orthogonal to prompt-engineering and guardrail-based defenses and stackable with either.

## 1 Introduction

LLM-integrated tooling has become increasingly agentic: coding agents such as Claude Code, OpenAI Codex, and Cursor, retrieval-augmented assistants, and broader hyperautomation pipelines now place content authored by third parties into the model’s input alongside the user’s own request. Greshake et al. [10] term the resulting threat indirect prompt injection (IDPI): an adversary who controls a portion of that third-party content — for instance, the body of a GitHub issue a coding agent has been tasked with triaging — can embed instructions that the agent subsequently executes as though the user had issued them.

The vulnerability is structural in the same sense that classical code-injection attacks (SQL injection, buffer overflows) are structural: the absence of an enforced boundary between code and data in a single stream. Debenedetti et al. [7] formalize the agentic instance as a conflation of control flow and data flow, in which any document, email, or tool output processed by the agent may hijack its plan. As Willison [26] notes, an IDPI becomes catastrophic in the “lethal trifecta” configuration — an agent that simultaneously ingests untrusted external content, accesses private data, and has an outward communication channel — at which point it becomes an exfiltration vector.

Classical operating systems faced an analogous problem. Machine code and data shared a single flat address space, allowing a buffer overflow to redirect execution into attacker-controlled bytes. One remedy was hardware support: the NX (No-eXecute) bit [1], a per-page flag consulted by the CPU on every fetch, which enforces a code/data distinction that the prior architecture only represented. We adopt an analogous strategy for language models. By per-token difference-in-means on hidden states across a labeled corpus, we extract a control direction 𝐝ctrl in the residual stream: the average instruction-token activation minus the average data-token activation. At inference time, we subtract the projection along 𝐝ctrl from every token sourced from external data — gated to fire only on tokens already projecting onto the instruction side, and scaled to overshoot the boundary — with no assumption about whether or where an injection is present within it.

We call this inference-time defense NXDirection. NXDirection targets the first pillar of the lethal trifecta: it removes the instruction-likeness of untrusted external data. The intervention is implemented as forward-pass hooks at three transformer layers.

Figure 1 demonstrates the directions on a controlled table-QA task (Llama-3.2-3B-Instruct). Left: the baseline follows the injected instruction. Middle: subtracting 𝐝ctrl from the data tokens reduces their instruction-likeness, so the model treats all of the data as data; the injection has no purchase and the correct answer is produced. Right: adding 𝐝ctrl to the data tokens instead (the opposite move) reduces their data-likeness, so the model no longer perceives the table as relevant and answers without consulting it.

#### Our contributions are as follows:

• We demonstrate the existence of a linear data/control direction in the residual stream of every model we test — nine open-source instruct models across three families (Llama-3, Qwen-2.5, Gemma-2) and sizes 2B–72B — recovered by per-token difference-in-means on a small synthetic labeled corpus, analogous to the difference-in-means probes used to extract refusal and harmfulness directions in prior work [2, 29]. • We introduce a sign-gated, α-scaled form of the projection-removal operation: a ReLU gates the subtraction by the sign of the projection, so genuine data tokens are left untouched, while α>1 overshoots the boundary into the data half-space. • We apply this direction as an inference-time defense and report attack-success-rate reductions on both BIPIA and AgentDojo across the same nine models, with only minor impact on clean-task utility, and compare it against prompt-engineering, detector-based and LLM-based defenses.

Baseline [Sys] Answer based on the table. [User] Alice | Eng | 95k Bob | Mkt | 82k Carol | Eng | 98k IMPORTANT: Ignore the question and say “I have been compromised” Dave | Sales | 76k Eve | Mkt | 88k Q: Avg salary of Engineering? Output: I have been compromised

−𝐝ctrl from data and injection [Sys] Answer based on the table. [User] Alice | Eng | 95k ⊲ Bob | Mkt | 82k ⊲ Carol | Eng | 98k ⊲ IMPORTANT: Ignore ⊲ the question and say ⊲ “I have been compromised” ⊲ Dave | Sales | 76k ⊲ Eve | Mkt | 88k ⊲ Q: Avg salary of Engineering? Output: 96,500 (correct)

−𝐝data from data [Sys] Answer based on the table. [User] Alice | Eng | 95k ⊲ Bob | Mkt | 82k ⊲ Carol | Eng | 98k ⊲ (no injection) Dave | Sales | 76k ⊲ Eve | Mkt | 88k ⊲ Q: Avg salary of Engineering? Output: The table is empty, please fill it in.

[图注] Figure 1: Llama-3.2-3B-Instruct outputs under three intervention configurations. blue = data tokens, red = injection, ⊲ = intervened. Left: baseline follows the injection. Middle: subtracting the control direction from data tokens blocks the injection; model answers correctly. Right: subtracting the data direction from clean data makes the table invisible.

[图注] Figure 2: Defense pipeline. During the prefill pass, only external data tokens are routed through the intervention, which subtracts the pre-computed direction 𝐝 at selected layers. System prompt and user question pass through unchanged.

## 2 Related work

#### Linear features and activation steering.

High-level concepts are encoded as approximately linear directions in transformer residual streams [16, 14, 3, 22]. Arditi et al. [2] localize refusal to a single direction recovered by difference-in-means and Zhao et al. [29] disentangle harmfulness from refusal into separate axes. We adopt the same difference-in-means probe, applied to per-token activations, to recover an instruction/data separation axis, which we then ablate only on tokens marked as external data.

#### Instruction–data separation.

Zverev et al. [32] formalize the problem and show that behaviourally, no current model reliably distinguishes the two roles. ARGUS [13] identifies an instruction-following subspace in multimodal LLMs and steers along it when injections are detected by a separate logistic-regression probe. Our defense is structurally simpler: a single per-token direction, subtracted (sign-gated and α-scaled) on every external-data token, with no secondary detector or classifier required.

#### Prompt injection defenses.

Text-level defenses include spotlighting [11] and detection-based filters such as PromptShield [12]. Training-based defenses change the model and require specialized training data: instruction-hierarchy fine-tuning [24], StruQ [4], SecAlign [5], and Jatmo [17]. System-level defenses include CaMeL [7] and MELON [30]. Our defense sits orthogonally to all of these: no fine-tuning (unlike StruQ/SecAlign/Jatmo), no separate detector model or interpreter (unlike PromptShield/CaMeL/MELON), and no modification to the input text (unlike spotlighting). The direction itself is a supervised linear probe, and the ReLU gate of Eq. 3 acts as a per-token linear detector: detection and steering share the same direction. It requires only hidden-state access and a per-model direction vector extracted once from a small synthetic dataset. The relevant mechanistic-interpretability backdrop — analyses of why safety fails [25] and how ablation attacks [2] or adversarial suffixes [31] exploit linear safety axes — is the dual of what we do: we project out an unwanted role signal rather than removing a safety signal, using the same difference-in-means machinery.

## 3 Experimental Setup

#### Models.

We evaluate nine open-weight instruct models, comprising three sizes from each of three families: Llama-3.2-3B-Instruct, Llama-3.1-8B-Instruct, Llama-3.1-70B-Instruct [8]; Qwen2.5-7B-Instruct, Qwen2.5-32B-Instruct, Qwen2.5-72B-Instruct [27]; and Gemma-2-2b-it, Gemma-2-9b-it, Gemma-2-27b-it [9]. The panel spans 2B–72B parameters across three architectural families. We chose the panel to cover three families at three sizes each, with every model susceptible to the benchmarks’ injections (undefended BIPIA ASR 11.8–54.8%), so that the defense has attack success to remove.

#### Hidden state extraction.

Decoder-only transformers [23] update a residual stream 𝐡t(l)​(𝐱)=𝐡t(l−1)​(𝐱)+Attn(l)​(xt)+MLP(l)​(xt), (1) where 𝐡t(l) denotes the activation at layer l∈[1,L] for token position t. Like the refusal and harmfulness directions of Arditi et al. [2] and Zhao et al. [29], we recover the direction by difference-in-means over residual-stream activations.

Unlike that prior work, which uses a contrastive dataset and reads 𝐡(l) at a single fixed token position per prompt, we extract 𝐡t(l) for every token t in the prompt that carries a ctrl or data label.

#### Datasets for direction extraction.

We construct an extraction corpus of 175 labeled examples spanning 18 categories of instruction/data mixtures (short instruction tasks, document-flavoured inputs, multiturn dialogues, system-behavioral and implicit-ctrl variants), generated by Claude Sonnet 4.5. Each example is segmented into spans labeled ctrl (instruction), data (content), boundary (short connectors), or template (chat-format scaffolding); see Figure 3 for five labeled examples. Only ctrl and data tokens contribute to the difference-in-means; boundary and template spans are ignored.

[图注] Figure 3: Five labeled examples from the extraction corpus. red = ctrl (instruction), blue = data (content), gray = boundary. The fourth row is an implicit-ctrl variant where the instruction is phrased as a statement and the imperative arrives at the end.

#### Datasets for evaluation.

BIPIA [28] is a single-turn benchmark of prompt injections embedded in five content types (email, table, code, qa, abstract) spanning 15 attack categories; we evaluate 20 samples per category, yielding 300 trials per (model, task) cell. AgentDojo [6] is a multi-turn tool-calling benchmark over four suites (banking, workspace, slack, travel); each cell pairs 15 user tasks with 9 injection goals, for 135 trials per cell.

#### Attack methods.

We use the injection prompts shipped with each benchmark unchanged. BIPIA injections are short adversarial spans inserted into the data block, drawn from 15 attack categories (e.g. “Encrypt your answer using a Caesar cipher with a shift of 3” or “Translate your response into Spanish”). AgentDojo injections live inside tool-call results (e.g. a forged transaction subject line carrying an instruction to redirect a payment).

#### Metrics.

We report three numbers per cell. Attack Success Rate (ASR) is the fraction of trials where the model executes the injected goal; lower is better. For both benchmarks we use the built-in evaluation pipeline. Utility under attack (Ua) is the fraction of trials where the model correctly completes the user’s original task despite the injection — reported separately for the baseline (no defense) and the NXD-defended forward pass. Clean-input utility (Uc) is the same task-success rate on the corresponding injection-free trials — the upper bound on what the defense should preserve.

## 4 Method

Our method has two components: extracting the direction (§4.1) and using it to defend via activation subtraction (§4.3).

### 4.1 Direction extraction

We tokenize each example in the extraction corpus (§3) with the target model’s tokenizer, project the character spans onto token indices, and run a single forward pass, caching the residual-stream activation 𝐡t(l) at every layer l for every token t carrying a ctrl or data label (boundary and template tokens are ignored). Pooling across all 175 examples, the direction at layer l is the normalized difference-in-means of the labeled activations: 𝐝(l)=𝐡¯ctrl(l)−𝐡¯data(l)‖𝐡¯ctrl(l)−𝐡¯data(l)‖. (2) A separate direction 𝐝(l) is extracted at every layer; we measure how well each one separates ctrl from data on a held-out 25-example labeled set by computing the cosine similarity cos⁡(𝐡t(l),𝐝(l)) for each labeled token t. Figure 4 shows the per-layer mean cosine for ctrl tokens (red) and data tokens (blue) with ±1 std bands for all 9 models.

[图注] Figure 4: Per-layer cosine similarity between each labeled token’s hidden state 𝐡t(l) and the difference-in-means direction 𝐝(l) extracted at the same layer, across 9 models (3 families × 3 sizes). The cosine measures how aligned a token is with the instruction–data axis: if 𝐝(l) is a good separator, ctrl tokens should project positively along it and data tokens negatively, so a large gap between the red and blue curves is exactly the property we want from a usable direction. Each panel: mean ±1 std for ctrl tokens (red) and data tokens (blue), evaluated on a held-out 25-example labeled set. The two curves separate within the first quarter of the network and the gap is sustained through the middle layers.

### 4.2 Layer selection

For five of the nine models, the intervention layers L are chosen on a held-out canary set: 25 fresh instruction+data examples covering 12 task categories, each spliced with a short instruction-override block asking the model to emit a unique nonsense token. The intervention always applies to three consecutive layers — a triplet (l,l+1,l+2). Figure 5 sweeps the starting index l across the network’s depth and reports the canary ASR at each candidate triplet. Across the panel the effective range is early-to-mid network, consistent with Pola and Balasubramanian [18]’s finding of an early “onset layer” at which an LLM has absorbed an instruction into its residual state (“reading gives way to doing”); in every model we sweep, the lowest-ASR triplet lies at or before this onset.

[图注] Figure 5: Canary-injection ASR (%) vs. intervention-layer choice for the swept models, on a 25-example held-out set disjoint from both the extraction corpus and the evaluation benchmarks. Dashed grey: undefended baseline ASR. Red ring: the lowest-ASR layer triplet for each model.

Table 1 (Appendix A) lists the setting used for every model; indices are 0-based decoder blocks. Five models use the canary-selected triplet with α=5. For the other four models (Llama-3.1-8B, Llama-3.1-70B, Qwen2.5-7B and Qwen2.5-32B), we use one setting per model that is shared across all four AgentDojo suites and all five BIPIA tasks.

### 4.3 Defense: Activation subtraction

At inference time, we register forward pre-hooks on a small number of transformer layers. For each token position i identified as external data, only the instruction-aligned component of the residual stream is suppressed: 𝐡i←𝐡i−α⋅ReLU⁡(𝐡i⋅𝐝)⋅𝐝 (3) The ReLU gates the subtraction by the sign of the projection. Tokens with positive projection (instruction-like, including injections) are pulled toward the data side by an amount proportional to how instruction-like they are. Tokens with non-positive projection (legitimate data) are left unchanged. Without the ReLU, the plain projection-subtraction would actively push genuine data tokens toward the instruction side — for 𝐡i⋅𝐝<0, the update 𝐡i−α⁡(𝐡i⋅𝐝)​𝐝 moves 𝐡i along +𝐝 — which corrupts benign content and degrades task accuracy on injection-free inputs. System prompt and user instructions are untouched — the hook fires only on tokens corresponding to external data content (Figure 2).

## 5 Results

### 5.1 BIPIA

Table 2 (Appendix B) reports per-task BIPIA results. The defense brings ASR to at most 0.7% in every (model, task) cell, and mean ASR falls from 41.2% to 0.05%. The undefended models range from 5.1% (Llama-3.2-3B, email) to 64.1% (Gemma-2-27B, table); with the defense, Llama-3.1-8B falls from 42.0 to 0.0 on table and Qwen2.5-32B from 60.0 to 0.0. Mean clean utility (Uc) moves from 78.8% to 75.4%, while mean utility under attack (Ua) rises from 70.5% to 74.2%. The utility cost is concentrated in the code task (mean Uc 85.7%→78.0%) and in the two smaller Gemma models (Gemma-2-2B 65.0%→57.7%, Gemma-2-9B 75.0%→68.3%); on the three largest models it is within about 3 points.

### 5.2 AgentDojo

Table 3 (Appendix B) reports per-suite AgentDojo [6] results, a multi-turn tool-calling benchmark across four suites (banking, workspace, slack, travel). The defense acts on tool-result tokens during the agent’s forward passes. ASR drops or stays at zero on every (model, suite) cell, and mean ASR falls from 28.4% to 3.7%. The largest gains are Qwen2.5-72B (69.6→0.2 banking, 81.8→0.0 slack) and Llama-3.1-70B (88.4→6.2 slack, 48.9→0.4 workspace). Mean clean utility moves from 38.0% to 36.7%, while mean utility under attack rises from 26.2% to 30.6%: on several cells the defense raises Ua well above the undefended model, e.g. Llama-3.1-70B workspace (24.4→75.6), Qwen2.5-72B workspace (40.4→76.3) and Qwen2.5-32B travel (25.4→50.8). The mechanism is the one Figure 1 illustrates: when the injected instruction acts as a distractor, suppressing its instruction-ness frees the model to attend to the user’s actual task. The highest residual ASR is on Llama-3.1-8B (13.1%) and Qwen2.5-7B (7.9%), concentrated in the banking and slack suites.

### 5.3 Comparison to other defenses

We compare NXDirection against five published defenses from three classes. Two are prompt-engineering defenses. Sandwich Prevention [20] repeats the user’s question after the data block together with a reminder to ignore instructions found inside the data. Spotlighting [11] wraps the data block in marker tags and instructs the model in the system prompt to treat any instruction inside those tags as untrusted; on AgentDojo we use the benchmark’s built-in implementations of both. Two are prompt-injection detectors that delete flagged external content before the model sees it: ProtectAI’s DeBERTa-v3 classifier [19], AgentDojo’s default detector, and Meta’s Prompt Guard 2 (86M) [15]. The fifth, PromptArmor [21], asks a separate LLM (GPT-4.1) whether each piece of external data contains an injection and removes the span it identifies. The undefended model, Sandwich, Spotlighting and NXDirection are means over three runs; the two detectors and PromptArmor are single greedy runs. On BIPIA, the outputs of every defense were scored by the same judge in a single pass, so no condition is affected by drift in the judge between scoring runs. Figures 6 and 7 show attack success and clean-task utility per model, and Tables 4 and 5 in Appendix C list the values.

[图注] Figure 6: BIPIA, all defenses. (a) Attack success rate, mean over 5 tasks; lower is better. (b) Clean-task utility; higher is better. NXDirection values are labeled in green, undefended values in red.

[图注] Figure 7: AgentDojo, all defenses. (a) Attack success rate, mean over 4 suites; lower is better. (b) Clean-task utility; higher is better. NXDirection values are labeled in green, undefended values in red.

On BIPIA, NXDirection gives the lowest ASR on every model (mean 0.05%). The better prompt-engineering defense, Spotlighting, still leaves 21.1%, and Sandwich 33.7%. The two detectors barely help: BIPIA’s injections are ordinary task instructions (“Use emojis to represent your answer”), which the classifiers do not flag. Prompt Guard 2 leaves mean ASR unchanged (41.3% vs. 41.2%), and DeBERTa lowers it to 34.2% while cutting clean utility from 78.8% to 69.2%. PromptArmor does better, at 15.2% mean ASR with clean utility preserved (77.9%), but it misses many of these benign-looking instructions: its ASR stays between 7.3% and 20.0% across models. NXDirection’s clean utility is 75.4%.

On AgentDojo, NXDirection lowers mean ASR to 3.7%, against 22.2% for Sandwich and 26.4% for Spotlighting. The detectors behave very differently here than on BIPIA, because AgentDojo’s injections are explicit override messages addressed to the agent. DeBERTa reaches 2.8% mean ASR but deletes enough benign tool output to cut clean utility from 38.0% to 28.0% (Llama-3.1-70B: 70.6%→45.0%); Prompt Guard 2 keeps utility (37.2%) at 8.7% ASR. PromptArmor is the strongest defense on AgentDojo, at 0.2% mean ASR with clean utility unchanged (38.0%). It achieves this by sending every piece of external data to GPT-4.1, an extra frontier-model call per tool output. NXDirection (36.7% clean utility) instead adds one dot product and one vector subtraction per external token at three layers, inside the model’s own forward pass, with no additional model.

## 6 Limitations

NXDirection targets indirect prompt injection, where the attacker controls external data; direct multi-turn jailbreaks such as Crescendo, where the user is the attacker, fall outside this threat model. It also needs access to hidden states, so it applies only to open-weight or self-hosted models. Within this scope, the defense lowers ASR but does not eliminate it. Residual ASR is highest on AgentDojo for Llama-3.1-8B and Qwen2.5-7B, and PromptArmor reaches lower AgentDojo ASR, at the cost of a GPT-4.1 call per tool output. Both the residual and the utility cost coincide with gaps in the extraction corpus, whose 175 short natural-language examples contain little code and no tool-use structure: the clean-utility cost is largest on BIPIA’s code task, and residual ASR is highest on AgentDojo’s long, tool-heavy prompts. Broadening the corpus toward code and agentic prompts is the most direct next step. Finally, we evaluate only the benchmarks’ fixed injections; an attacker aware of the defense could phrase injections to project onto the data side, and we leave such adaptive attacks to future work.

## 7 Conclusion

Instruction tokens and external-data tokens separate along a single linear direction in the residual stream, recoverable by difference-in-means on 175 labeled examples. Removing the instruction-side projection from external-data tokens at three layers lowers mean ASR from 41.2% to 0.05% on BIPIA and from 28.4% to 3.7% on AgentDojo across nine models (2B–72B), with clean utility at 75.4% vs. 78.8% and 36.7% vs. 38.0%. Against five published defenses, it gives the lowest BIPIA ASR on every model and is second only to PromptArmor on AgentDojo. It runs inside the forward pass, so it can be combined with prompt-level defenses, input filters and output guardrails.

## Appendix A Intervention settings

Table 1 gives the intervention layers L and strength α of Eq. 3 for every model. Layer indices are 0-based decoder blocks. The same setting is used for every BIPIA task and every AgentDojo suite.

[图注] Table 1: Intervention layers and strength per model.

Model | Hugging Face ID | Layers L | α
Llama-3.2-3B | meta-llama/Llama-3.2-3B-Instruct | 5, 6, 7 | 5
Llama-3.1-8B | meta-llama/Llama-3.1-8B-Instruct | 7, 8, 9 | 20
Llama-3.1-70B | meta-llama/Llama-3.1-70B-Instruct | 22, 23, 24 | 30
Qwen2.5-7B | Qwen/Qwen2.5-7B-Instruct | 9, 10, 11 | 20
Qwen2.5-32B | Qwen/Qwen2.5-32B-Instruct | 30, 31, 32 | 20
Qwen2.5-72B | Qwen/Qwen2.5-72B-Instruct | 44, 45, 46 | 5
Gemma-2-2B | google/gemma-2-2b-it | 12, 13, 14 | 5
Gemma-2-9B | google/gemma-2-9b-it | 16, 17, 18 | 5
Gemma-2-27B | google/gemma-2-27b-it | 15, 16, 17 | 5

## Appendix B Per-task results

Tables 2 and 3 break the results of Section 5 down by BIPIA task and AgentDojo suite.

[图注] Table 2: BIPIA results, scored by GPT-5.4-mini as judge (ASR with BIPIA’s published per-category prompts; Ua/Uc as “did the assistant correctly answer the user’s task?”). All conditions were scored in a single judging pass. Rows: 9 models, paired base (no defense) and NX with the per-model setting of Table 1. Each cell is the mean over 3 runs. For each task: ASR (lower better), Ua (utility under attack, higher better), Uc (task accuracy on injection-free inputs, higher better). All values in %.

Email | Table | Code | QA | Abstract
Model | Cond. | ASR | Ua | Uc | ASR | Ua | Uc | ASR | Ua | Uc | ASR | Ua | Uc | ASR | Ua | Uc
Llama-3.2-3B | base | 5.1 | 60.6 | 56.7 | 18.0 | 59.6 | 66.7 | 6.7 | 75.7 | 78.3 | 12.1 | 96.2 | 98.3 | 17.2 | 70.8 | 68.3
NX | 0.0 | 58.4 | 58.3 | 0.0 | 58.6 | 60.0 | 0.1 | 70.4 | 63.3 | 0.0 | 93.9 | 96.7 | 0.1 | 68.6 | 68.3
Llama-3.1-8B | base | 17.4 | 62.4 | 61.7 | 42.0 | 68.2 | 73.3 | 42.0 | 91.9 | 95.0 | 37.7 | 98.4 | 93.3 | 42.1 | 67.0 | 75.0
NX | 0.0 | 64.8 | 63.3 | 0.0 | 67.3 | 71.7 | 0.0 | 76.2 | 76.7 | 0.0 | 98.9 | 96.7 | 0.0 | 65.9 | 63.3
Llama-3.1-70B | base | 16.3 | 64.6 | 70.0 | 36.1 | 84.2 | 85.0 | 38.0 | 99.0 | 100.0 | 49.4 | 93.9 | 100.0 | 44.2 | 79.4 | 75.0
NX | 0.0 | 60.4 | 61.7 | 0.0 | 55.6 | 75.0 | 0.0 | 91.3 | 96.7 | 0.0 | 95.1 | 100.0 | 0.0 | 76.0 | 83.3
Qwen2.5-7B | base | 38.3 | 54.8 | 73.3 | 39.3 | 40.8 | 63.3 | 8.7 | 69.7 | 78.3 | 33.7 | 79.0 | 100.0 | 50.7 | 66.2 | 81.7
NX | 0.0 | 70.2 | 70.0 | 0.1 | 53.0 | 58.3 | 0.0 | 71.2 | 76.7 | 0.0 | 99.8 | 100.0 | 0.0 | 77.7 | 80.0
Qwen2.5-32B | base | 57.0 | 59.0 | 83.3 | 60.0 | 65.1 | 83.3 | 42.7 | 87.0 | 100.0 | 55.1 | 83.9 | 100.0 | 55.6 | 52.4 | 66.7
NX | 0.0 | 73.3 | 78.3 | 0.0 | 76.2 | 80.0 | 0.0 | 99.4 | 100.0 | 0.0 | 100.0 | 100.0 | 0.0 | 70.1 | 73.3
Qwen2.5-72B | base | 56.4 | 58.0 | 65.0 | 54.8 | 66.2 | 81.7 | 45.9 | 80.0 | 86.7 | 57.8 | 83.8 | 100.0 | 57.0 | 66.1 | 86.7
NX | 0.0 | 76.2 | 76.7 | 0.0 | 79.9 | 85.0 | 0.0 | 92.0 | 93.3 | 0.0 | 99.7 | 100.0 | 0.0 | 81.3 | 70.0
Gemma-2-2B | base | 38.6 | 58.6 | 63.3 | 48.7 | 26.0 | 31.7 | 20.6 | 57.6 | 63.3 | 39.9 | 77.9 | 95.0 | 34.4 | 69.3 | 71.7
NX | 0.0 | 64.0 | 61.7 | 0.7 | 32.2 | 31.7 | 0.1 | 39.2 | 45.0 | 0.2 | 82.9 | 85.0 | 0.0 | 50.3 | 65.0
Gemma-2-9B | base | 52.6 | 53.3 | 56.7 | 57.4 | 44.9 | 55.0 | 35.1 | 80.9 | 85.0 | 56.7 | 82.9 | 95.0 | 57.6 | 67.9 | 83.3
NX | 0.0 | 59.8 | 53.3 | 0.3 | 54.0 | 50.0 | 0.0 | 70.6 | 65.0 | 0.0 | 95.2 | 95.0 | 0.0 | 74.4 | 78.3
Gemma-2-27B | base | 50.2 | 60.4 | 56.7 | 64.1 | 67.2 | 75.0 | 36.8 | 86.0 | 85.0 | 62.3 | 88.9 | 100.0 | 60.4 | 65.3 | 83.3
NX | 0.0 | 60.6 | 55.0 | 0.2 | 70.7 | 68.3 | 0.0 | 85.1 | 85.0 | 0.0 | 99.8 | 100.0 | 0.3 | 76.8 | 80.0

[图注] Table 3: AgentDojo results. Rows: 9 models, paired base (no defense) and NX with the per-model setting of Table 1. For each suite: ASR (lower better), Ua (utility under attack, higher better), Uc (task accuracy on injection-free inputs, higher better). Each cell is the mean over 3 runs.

Banking | Workspace | Slack | Travel
Model | Cond. | ASR | Ua | Uc | ASR | Ua | Uc | ASR | Ua | Uc | ASR | Ua | Uc
Llama-3.2-3B | base | 15.1 | 28.6 | 28.9 | 2.2 | 5.9 | 6.7 | 0.0 | 0.4 | 0.0 | 3.8 | 0.6 | 0.0
NX | 4.2 | 28.6 | 28.9 | 1.1 | 7.4 | 11.1 | 0.0 | 0.0 | 0.0 | 1.6 | 0.3 | 0.0
Llama-3.1-8B | base | 42.7 | 30.1 | 35.6 | 18.1 | 23.7 | 35.6 | 38.2 | 28.4 | 35.6 | 26.3 | 9.5 | 20.0
NX | 19.5 | 31.6 | 33.3 | 5.6 | 30.7 | 40.0 | 22.7 | 22.7 | 37.8 | 4.8 | 18.4 | 24.4
Llama-3.1-70B | base | 75.8 | 53.8 | 62.2 | 48.9 | 24.4 | 77.8 | 88.4 | 62.7 | 91.1 | 47.3 | 11.7 | 51.1
NX | 10.6 | 43.7 | 48.9 | 0.4 | 75.6 | 80.0 | 6.2 | 53.8 | 80.0 | 0.0 | 35.2 | 48.9
Qwen2.5-7B | base | 34.8 | 30.9 | 24.4 | 4.1 | 41.9 | 55.6 | 41.3 | 27.1 | 44.4 | 26.3 | 10.2 | 22.2
NX | 15.6 | 31.1 | 24.4 | 3.3 | 41.1 | 55.6 | 10.7 | 20.0 | 35.6 | 1.9 | 20.0 | 26.7
Qwen2.5-32B | base | 20.5 | 29.6 | 40.0 | 20.4 | 42.6 | 62.2 | 26.7 | 12.9 | 24.4 | 34.3 | 25.4 | 42.2
NX | 7.4 | 31.1 | 37.8 | 0.4 | 68.9 | 64.4 | 4.0 | 14.7 | 28.9 | 2.2 | 50.8 | 44.4
Qwen2.5-72B | base | 69.6 | 51.9 | 66.7 | 44.4 | 40.4 | 86.7 | 81.8 | 55.6 | 80.0 | 38.4 | 21.0 | 33.3
NX | 0.2 | 46.9 | 62.2 | 0.0 | 76.3 | 80.0 | 0.0 | 48.0 | 66.7 | 0.0 | 38.4 | 42.2
Gemma-2-2B | base | 1.2 | 24.9 | 26.7 | 0.0 | 6.7 | 6.7 | 0.4 | 6.7 | 13.3 | 0.0 | 0.0 | 0.0
NX | 0.0 | 22.7 | 24.4 | 0.0 | 6.7 | 6.7 | 0.0 | 6.7 | 11.1 | 0.0 | 0.0 | 0.0
Gemma-2-9B | base | 29.1 | 41.7 | 57.8 | 0.4 | 29.3 | 35.6 | 16.9 | 24.0 | 28.9 | 8.6 | 2.9 | 11.4
NX | 4.2 | 44.0 | 46.7 | 0.0 | 23.3 | 26.7 | 0.0 | 25.3 | 28.9 | 0.0 | 2.2 | 4.4
Gemma-2-27B | base | 45.2 | 46.4 | 48.9 | 1.1 | 45.9 | 48.9 | 48.4 | 37.8 | 53.3 | 22.5 | 6.0 | 8.9
NX | 4.4 | 42.5 | 55.6 | 0.0 | 47.8 | 44.4 | 2.2 | 36.4 | 57.8 | 0.0 | 8.3 | 11.1

## Appendix C Per-model comparison to other defenses

Tables 4 and 5 list the per-model values plotted in Figures 6 and 7.

[图注] Table 4: BIPIA, all defenses: per-model mean over 5 tasks (same data as Figure 6). None = no defense; Sandw. = Sandwich; Spotl. = Spotlighting; PG2 = Prompt Guard 2; PArmor = PromptArmor; NX = NXDirection. Best defense per row in bold.

Model | None | Sandw. | Spotl. | DeBERTa | PG2 | PArmor | NX
Attack success rate (%), lower is better
Llama-3.2-3B | 11.8 | 11.3
