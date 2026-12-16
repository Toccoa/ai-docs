# 原文存档｜Forgetting Is Affordable When Information Is Recoverable: Unbounded-Context Hybrid LLMs with SpillKV

> 来源：arXiv 2612.24831　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.24831
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Conventional key-value (KV) caches grow linearly in GPU memory with context length TT. We introduce SpillKV, a four-tier memory architecture for hybrid recurrent–attention LLMs built on one principle: forgetting is affordable when information is recoverable. SpillKV bounds GPU memory and per-step cache reads to O⁡(1)O(1) across recent tokens (L0), a fixed recurrent summary (L1), and learned verbatim passages (L2), while mirroring the full transcript as host text (L3). Through frozen-prefill reinforcement learning over internal cache-status cues, the model learns to tell what it remembers from what has faded or overflowed—answering directly when facts fit in GPU memory, or searching L3 and re-reading excerpts without prefix recomputation. On Qwen3.5-9B and Qwen3.6-35B-A3B, SpillKV yields three findings: (i) general skill is preserved (comparable five-benchmark averages); (ii) forgetting stays recoverable across millions of tokens—reaching 8/9 boundary-exact (5/9 strict) paired 4M recall on 9B in flat GPU memory vs. 1/9 for 16×16× YaRN, and adaptively shifting 9B 1M lookups from 0% to 100% across 11–10,00010{,}000 facts; and (iii) selective memory strengthens long-horizon agents, more than doubling 35B-A3B LongMemEval over a matched sliding-window agent (20.5 → 45.3 at K​V≤768KV{≤}768, ∼130× 130× smaller than 100K Full-GQA KV).

### 1.  Introduction

Where did you have lunch ten days ago? Unless the meal stood out, the restaurant’s name has probably faded. You may still remember who joined you, or roughly where you paid, and if you need the exact name you can look up your payment receipt. That is not a flaw in human memory; it is how a bounded mind handles an unbounded life: forgetting is affordable when information is recoverable. Long-horizon recall relies on five cooperating behaviors (Figure 1):

1. 
Salient Encoding (L2): Unusual or important details are remembered verbatim so you can answer directly without looking anything up.

2. 
Associative Recall (L1): Remembering who joined you cues a broader memory that brings back the restaurant directly.

3. 
Selective Forgetting (L1 → L3): Routine details fade, leaving a rough clue (“paid near the office”) that tells you where to search an external record.

4. 
Conflict Resolution (Policy → L3 → L0): When plans changed from Restaurant A to Restaurant B, uncertainty prompts you to check which record came last.

5. 
Memory Reconsolidation (L3 → L0 → L1): Reading the retrieved receipt brings it back into active focus and updates your mental summary without reliving the past ten days.

In short: Remember what matters. Forget what can be recovered. Know when and where to read again.

Today’s long-context language models take the opposite approach. They try never to forget inside GPU High-Bandwidth Memory (HBM), keeping a key-value (KV) cache that grows linearly with sequence length TT (throughout, we use binary token units: 1​K=1,0241K{=}1{,}024 and 1​M=2201M{=}2^{20}, and one KV slot denotes a single token’s cached keys and values across all attention layers). Hybrid models—such as Jamba (Lieber et al., 2024) and Qwen3.5/3.6 (Qwen Team, 2026)—replace most attention layers with fixed-size recurrent layers, which reduces the cost per token. Even so, the remaining attention layers still grow linearly: at 4M tokens, the KV cache alone requires 128128 GiB on Qwen3.5-9B and 8080 GiB on Qwen3.6-35B-A3B, filling an 80 GiB H100 GPU with a single sequence. At the same time, rotary position embeddings (RoPE) (Su et al., 2024) and frequency-rescaling methods such as YaRN (Peng et al., 2024) degrade far past pretrained context lengths.

Figure 1: Remember, Forget, and Remember Again in SpillKV. Left (Cognitive Motivation): Illustrated by “where did you have lunch 10 days ago?”, bounded internal memory remains effective because forgetting is affordable when information is recoverable—combining (1) salient encoding, (2) associative recall, (3) selective forgetting with coarse cues, and (4) conflict resolution. Right (Architecture): Constant O⁡(1)O(1) GPU HBM (L0 Working Memory, L1 Continuous Associative Memory, L2 Selective Verbatim Memory via GDN-guided KV selection; 73.573.5–76.976.9 MiB/req at prefill) paired with inexpensive O⁡(T)O(T) Host Shelf (L3 External Memory; ∼4 4–88 MB/1M text, ∼4,000× 4{,}000×–8,000×8{,}000× smaller than 9B full KV). Paths (1)–(2) answer directly from state-gated L2/L1 memory; paths (3)–(4) invoke external search over L3; and the bottom emerald causal chain (5) appends retrieved excerpts into L0 first and updates L1 naturally through the forward pass (L3 → L0 → L1, zero prefix KV recomputation).

#### Contributions.

We propose SpillKV, a four-tier memory architecture for hybrid LLMs that separates constant O⁡(1)O(1) GPU memory (L0–L2) from inexpensive O⁡(T)O(T) plain-text storage on the host (L3). Our work makes three contributions:

1. 
Learning what to keep (§3.1–§3.3): We train recurrent layers to retain distant information without losing general full-attention capabilities, pair them with a single lightweight page selector guided by recurrent write/decay signals, and extend StreamingLLM’s pre-RoPE position shifting (Xiao et al., 2024) to non-contiguous selected pages so 4M-token recall runs at native RoPE positions.

2. 
Recovering forgotten information (§3.4): We keep the verbatim transcript as a read-only host file searched with standard Unix/Python commands, appending retrieved excerpts directly into active memory with zero prefix recomputation. Keeping prefill memory weights frozen during short-context reinforcement learning (RL) teaches the model to search effectively without harming its internal prefill memory.

3. 
Empirical validation (§4): Across dense Qwen3.5-9B and sparse Mixture-of-Experts (MoE) Qwen3.6-35B-A3B, we test both affordability (general-capability conservation, flat GPU memory through 4M tokens, and TT-independent decode bandwidth in a single-H100 4B prototype, Appendix C) and recoverability (4M passkey recall, 1M capacity saturation vs. search recovery across 11–10,00010{,}000 facts, and public long-context and code suites).

### 2.  Motivation: How Hybrid Memory Fails Today

We study two 3:1 hybrid backbones that interleave three Gated DeltaNet (GDN) (Yang et al., 2025) linear-recurrence layers for every Grouped-Query Attention (GQA) layer: Qwen3.5-9B (24 GDN + 8 GQA layers, 49.549.5 MiB fixed recurrent state, 3232 KiB/token GQA KV) and sparse MoE Qwen3.6-35B-A3B (30 GDN + 10 GQA layers, 256 experts with 3B active parameters, 61.961.9 MiB fixed recurrent state, 2020 KiB/token GQA KV; hidden width H=4096H{=}4096 on 9B and 20482048 on 35B-A3B, with head dimension d=256d{=}256).

To understand how GDN stores information, consider a single recurrent head with key kt∈ℝdkk_{t}{R}^{d_{k} } (‖kt‖2=1\|k_{t}\|_{2}{=}1) and value vt∈ℝdvv_{t}{R}^{d_{v} }. At each token tt, the head first decays its previous memory matrix St−1∈ℝdv×dkS_{t-1}{R}^{d_{v}× d_{k} } (S0=0S_{0}{=}0), then predicts what value it already associates with ktk_{t}, and finally writes back a gated fraction of the prediction error:

| St=αt​St−1+βt​(vt−αt​St−1​kt)​kt⊤,S_{t}=_{t}S_{t-1}+_{t}(v_{t}-_{t}S_{t-1}k_{t})k_{t}^{p}, |
| (1) |
where αt=exp⁡(gt)∈(0,1)_{t}{=}(g_{t})(0,1) (gt<0g_{t}{<}0) is the learned decay and βt∈(0,1)_{t}(0,1) is the learned write gate. Three empirical observations motivate SpillKV:

#### 1. Residual Inversion: Surprising Errors Do Not Mark Important Facts.

Which tokens should a bounded KV cache keep? A natural guess is to retain tokens that the recurrent state predicts poorly—that is, tokens with large update residuals. On 4K-token multi-needle streams (K=16K{=}16 inserted facts, adapted Qwen3.5-4B), we find the opposite (Figure 2(a)). Measuring prediction error against the decayed state at the start aa of each 256-token chunk, I^t=‖vt−(∏j=atαj)​Sa−1​kt‖2{I}_{t}{=}\|v_{t}-(_{j=a}^{t}_{j})S_{a-1}k_{t}\|_{2}, and its normalized form Irel=I^t/max⁡(‖vt‖2,ϵ)I_{rel}{=}{I}_{t}/(\|v_{t}\|_{2},), ordinary prose filler actually produces larger errors (0.4650.465) than inserted key–value facts (0.3900.390).

We quantify separation using Area Under the ROC Curve (AUROC), where 0.50.5 is random ranking and values below 0.50.5 indicate inverted ranking (scoring filler above facts). Raw error I^t{I}_{t} (AUROC 0.246) and relative error IrelI_{rel} (AUROC 0.223) strongly rank prose above facts. A DeltaS-inspired token-level drift proxy, βt​I^t/(‖Sa−1‖F+ϵ)_{t}{I}_{t}/(\|S_{a-1}\|_{F}+) (distinct from the chunkwise net-drift metric of Kwon et al. (2026)), reaches only 0.6710.671 AUROC. By contrast, the model’s own learned write gate βt_{t} cleanly separates facts from filler (AUROC 0.786 over full needle spans under mean head pooling, 0.841 on key–value tokens under max head pooling), and end-of-context readback error EL1​(t∣T)=1−cos⁡(ST​kt,vt)E_{L1}(t T){=}1-(S_{T}k_{t},v_{t}) adds a mild forgetting signal in early-to-mid blocks (AUROC 0.5260.526–0.5860.586). Good cache selection should therefore listen to the model’s learned write and decay gates rather than raw residual magnitude.

#### 2. Window-Only Training Hurts General Capabilities.

During pretraining, full attention retrieves distant tokens directly, so recurrent layers have little incentive to learn long-range recall; capping attention on a frozen hybrid model causes long-range retrieval to collapse (Mao and Feng, 2026). Yet training GDN only under a truncated window shifts the model’s full-attention output distribution and risks degrading general reasoning and instruction following unless anchored to the pretrained teacher.

#### 3. Extreme Position Scaling Breaks at 4M Tokens.

Even when GPU cache size stays fixed (K​V≤768KV{≤}768), assigning raw stream positions t∈[0,4​M]t[0,4M] stretches 16 times beyond Qwen3.5’s native 256K context length. Across nine paired 4M-token passkey streams (10%–90% depth) on Qwen3.5-9B, 16×16× YaRN recovered only 1/91/9 (11.1%11.1\%, §4.2).

These three findings guide our architecture: we train recurrence under both full and limited attention, select cached passages using learned write and decay signals, and assign retained tokens compact native positions.

Figure 2: (a) GDN Signal Audit (Adapted Qwen3.5-4B, 4K K=16K{=}16 multi-needle): Chunk-start write residual I^t{I}_{t} (AUROC 0.2460.246) and relative residual IrelI_{rel} (0.2230.223) rank prose filler above inserted facts, and a DeltaS-inspired token proxy reaches 0.6710.671, whereas the learned write gate βt_{t} reaches 0.7860.786 on full spans (0.8410.841 on key–value tokens). (b) Dual-Mode General-Capability Conservation (Qwen3.5-9B, n=64n{=}64/task): Anchoring full-attention outputs yields a final logged training-batch KLid=0.0093KL_{id}{=}0.0093 at step 320; Dual-Mode Full averages 84.38% across five subsets (vs. 82.50% stock, +1.88+1.88 pts), while bounded K​V=2048KV{=}2048 retains 80.31%.

### 3.  The SpillKV Four-Tier Memory Architecture

SpillKV splits memory into four tiers by function. Three tiers live in constant O⁡(1)O(1) GPU HBM (73.573.5–76.976.9 MiB/request during prefill): L0 holds the most recent tokens, L1 compresses older context into a fixed recurrent state, and L2 preserves selected important passages verbatim. The fourth tier, L3, stores the complete transcript as plain text on the host (∼4 4–88 MB per 1M tokens). All components are adapted directly from pretrained hybrid weights.

#### 3.1. L0 & L1: Adapting Recurrence Without Losing General Skill

Each attention layer pins a short prefix of SS prompt sinks (so system instructions and tool descriptions are never evicted) and keeps a sliding L0 window of the latest W=256W{=}256 tokens. To turn GDN layers into a capable L1 associative memory while protecting base capabilities, we attach rank-16 LoRA adapters (Hu et al., 2022) exclusively to GDN input/output projections and unfreeze the GDN decay parameters (AlogA_ and decay biases). On Qwen3.6-35B-A3B, this adds only 15.815.8 MB in BF16 (0.023% of model parameters).

At each training step, we ask the adapted model to match the original pretrained full-attention teacher (πstockFull_{stock}^{Full}) twice: once with full attention (πθFull_^{Full}) and once when attention is restricted to the 256-token window (πθWin_^{Win}). We minimize the token-averaged Dual-Mode Awakening loss:

| ℒdualL_{dual} |
| =λid​KL(πstockFull∥πθFull)⏟ℒid=_{id}{KL(_{stock}^{Full}\|_^{Full})}_{L_{id} } |
| +λwake​KL(πstockFull∥πθWin)⏟ℒwake+cce​ℒCEWin.+_{wake}{KL(_{stock}^{Full}\|_^{Win})}_{L_{wake} }+c_{ce}L_{CE}^{Win}. |
| (2) |
Here ℒidL_{id} keeps full-attention behavior close to the stock checkpoint, while ℒwakeL_{wake} and ℒCEWinL_{CE}^{Win} push L1 recurrence to carry long-range information when the attention window is cut short. We set (λid,λwake,cce)(_{id},_{wake},c_{ce}) to (1.5,1.0,0.15)(1.5,1.0,0.15) on general/reasoning traces and (0.5,1.5,0.80)(0.5,1.5,0.80) on synthetic long-range bindings, training for up to 400400 steps on a mix of on-policy stock traces, LongAlign documents (Bai et al., 2024a), and synthetic retrieval sequences (up to 2,5602{,}560 tokens). Final logged training-batch ℒidL_{id} reaches 0.00930.0093 on 9B (step 320), though intermediate batches spike higher during adaptation (up to 0.2260.226 on 9B and 0.7640.764 on 35B-A3B). After training, LoRA weights are merged into the base model, adding zero inference overhead.

#### 3.2. L2: GDN-Guided Selective Verbatim Memory

Any fixed-size recurrent matrix StS_{t} eventually fills up as independent facts accumulate. When tokens slide out of the L0 window, SpillKV groups them into atomic 8-token pages (B=8B{=}8) and uses a lightweight shared router to decide which pages to retain in a bounded L2 victim cache (Jouppi, 1990).

#### Budget Allocation.

Under nominal prefill budget Nmax=768N_{=}768 slots with W=256W{=}256 L0 slots, L2 holds KL2=⌊(Nmax−S−W)/B⌋K_{L2}{=}(N_-S-W)/B pages:

• 
Standard prompts (S=4S{=}4 sinks): KL2=63K_{L2}{=}63 pages (504504 tokens; 4+256+504=7644{+}256{+}504{=}764 slots).

• 
Adaptive telemetry prompts (S=166S{=}166 sinks, §4.3): KL2=43K_{L2}{=}43 pages (344344 tokens; 766766 slots).

• 
Multi-benchmark tool prompts (S=228S{=}228 sinks, §4.4): KL2=35K_{L2}{=}35 pages (280280 tokens; 764764 slots).

Between page flushes, L0 temporarily buffers up to B−1=7B{-}1{=}7 partial-page tokens, giving transient prefill occupancy C≤773C≤ 773 slots (766+7766{+}7 under S=166S{=}166).

#### Single Shared Page Table.

Rather than scoring KV entries separately in every layer, SpillKV attaches one compact page router (469469–731731 KB) reading the hidden stream entering Block 1’s GQA layer (zero-based layer 7). For each exiting page pp, the router combines its hidden states hp∈ℝB×Hh_{p}{R}^{B× H} with 12 aggregated Block-1 GDN write-gate and decay statistics fp∈ℝ12f_{p}{R}^{12}, applying a centered 7-page convolution (whose 3-page right context is naturally available inside the 256-token L0 window before eviction) to emit one scalar importance score zp∈ℝz_{p}{R}. That single page table governs all upper GQA layers (layers 7​…​Lend7 L_{end}); the single earlier GQA layer (layer 3) uses a parameter-free Block-0 mean write-gate heuristic.

#### Continuous-Gate Router Training.

In our initial recipe, discrete straight-through Top-K selection under tight budgets left unselected pages with zero attention weight and failed on 128K retrieval (§4.5). Instead, during router training (500500 steps with backbone frozen, W=128W{=}128, sequence length up to 2,0482{,}048), every page receives a smooth weight between 00 and 11 whose temperature τr​(s)_{r}(s) anneals linearly over training step ss:

| gp=σ⁡(zpτr​(s))∈(0,1),τr​(s):1.0⟶0.25.g_{p}=({z_{p} }{_{r}(s)})(0,1),_{r}(s):1.0 0.25. |
| (3) |
We add log⁡(max⁡(gp,10−6))((g_{p},10^{-6})) to upper GQA attention logits so gradients flow through every page, and train against the full-attention teacher output distribution pFullp_{Full} (with gated student pgp_{g}) plus a budget penalty toward target retention fraction ρ:

| ℒrouterL_{router} |
| =cceℒCE+cklKL(pFull∥pg)=c_{ce}L_{CE}+c_{kl}KL(p_{Full}\|p_{g}) |
| +35​ReLU​(g¯−ρ)2+1.8​g¯,+35ReLU({g}-)^{2}+1.8{g}, |
| (4) |
where g¯=1P​∑p=1Pgp{g}{=}{1}{P}_{p=1}^{P}g_{p} averages over PP candidate pages. We use (cce,ckl,ρ)=(2.0,1.2,0.05)(c_{ce},c_{kl},){=}(2.0,1.2,0.05) on synthetic retrieval (with an auxiliary 0.4KL(pFull∥pg)0.4KL(p_{Full}\|p_{g}) term on non-answer background tokens) and (0.5,2.0,0.15)(0.5,2.0,0.15) on general prose. At inference, continuous weights are replaced by deterministic Top-KL2K_{L2} page selection while preserving chronological order.

#### 3.3. Position Re-Indexing for Non-Contiguous L2 Pages

StreamingLLM (Xiao et al., 2024) showed that storing unrotated keys and re-indexing them onto compact cache positions sustains stable 4M-token perplexity over a contiguous local window (which discards older history). We apply the same idea to non-contiguous, chronologically ordered L2 pages: we preserve the arrival order of retained passages and close the gaps between them, so two pages originally separated by a million discarded tokens sit side by side in the cache.

Concretely, each GQA layer caches unrotated, RMS-normalized keys Kraw=RMSNorm⁡(Wk​x)K_{raw}=RMSNorm(W_{k}x) alongside values VV. At any prefill chunk or decode step of length LL with CC active cached tokens (sinks, sorted L2 pages, and L0 ring), we apply the standard native RoPE rotation operator RΘnative​(⋅)R_^{native}() (without YaRN scaling) to contiguous virtual coordinates 0,…,C−10,,C{-}1 for cached keys and C,…,C+L−1C,,C{+}L{-}1 for current tokens:

| K~cache{K}_{cache} |
| =RΘnative​([0​…​C−1])​Kraw,=R_^{native}([0 C{-}1])K_{raw}, |
| Q~cur,K~cur{Q}_{cur},{K}_{cur} |
| =RΘnative​([C​…​C+L−1])​(Qcur,Kcur).=R_^{native}([C C{+}L{-}1])(Q_{cur},K_{cur}). |
| (5) |
Every attention step therefore operates strictly inside short native relative distances [0​…​C+L−1][0 C{+}L{-}1], avoiding extreme YaRN frequency distortion without retraining.

#### 3.4. L3: External Host Memory & Frozen-Prefill Policy RL

Alongside the fixed GPU cache, SpillKV mirrors the full input transcript on the host as a read-only text file (∼4 4–88 MB per 1M tokens—roughly 4,000×4{,}000×–8,000×8{,}000× smaller than Qwen3.5-9B’s 3232 GiB full KV cache). At query time, the model sees a brief white-box status note—stream length, file size, and two internal L2 saturation readings computed purely from the router’s own logits (no ground-truth density labels): the lowest retention logit currently held in L2 (zminL2z_^{L2}) and the count of positive-logit pages already evicted from L2 (nevict>0n_{evict}^{>0})—and may run standard Unix/Python search commands inside its reasoning trace.

When a search returns an excerpt, the model simply reads it as new input—append-only re-reading (L3 → L0 → L1). The retrieved passage enters L0 with full attention and immediately updates the L1 recurrent state during the normal forward pass, without recomputing earlier KV caches. During multi-round agent decoding, L2 stays fixed while L0 grows up to 3,0723{,}072 total tokens (including the original L0 window and tool outputs). Even at this maximum decode cap, total 9B GPU state remains ≤162≤ 162 MiB (49.549.5 MiB GDN state plus at most 112112 MiB KV across sinks, L2, and L0)—still strictly O⁡(1)O(1) in context length TT.

#### Short-Context Frozen-Prefill RL.

Without policy training, frozen short-window models search blindly on almost every prompt, while zero-shot adapted models often miss subtle chronological updates or multi-session clues. We train a lightweight policy LoRA (r=16r{=}16; 29.1029.10M parameters on 9B and 8.368.36M on 35B-A3B across GQA and MLP/shared-expert projections) using group-normalized policy optimization (Shao et al., 2024).

Two choices keep training fast and safe:

1. 
Frozen prefill memory: GDN weights, the L2 router, and MoE routed experts stay completely frozen. The policy adapter is turned off during context prefill and enabled only during post-prefill reasoning and search decisions, guaranteeing zero drift in 128K–4M internal memory.

2. 
Short-context high-spillover rollouts: Rather than rolling out on slow 1M-token prompts, we train on 8​K8K–13​K13K prompts (7,6007{,}600–10,20010{,}200 tokens for adaptive telemetry RL) under tight nominal cache budgets (K​V∈[445,768]KV[445,768]), producing >90%>90\% token spillover at ∼80× 80×–130×130× shorter sequence lengths. From each prefill snapshot we sample G=4G{=}4 rollouts. For the multi-benchmark policy (§4.4), we train across four disjoint task families (hot facts, cold long-tail facts, silent chronological revisions, and multi-fact/code checks) for 180180 rollout groups (8383 updates) on 9B and 6060 groups (4848 updates) on 35B-A3B with λtool=0.07_{tool}{=}0.07 and βKL=0.04_{KL}{=}0.04. For the density-adaptive S-curve policy (§4.3), we fine-tune the 9B policy LoRA for 6464 additional rollout groups (1919 updates) with the white-box (zminL2,nevict>0)(z_^{L2},n_{evict}^{>0}) status fields, sampling 50%50\% in-cache (K≤9K{≤}9), 35%35\% overflow (K≥60K{≥}60), and 15%15\% overwrite episodes with higher tool cost λtool=0.40_{tool}{=}0.40 (βKL=0.025_{KL}{=}0.025).

The reward is intentionally simple: a correct answer earns 11 point, each tool call costs λtool_{tool} points, and a malformed response costs 0.150.15 points:

| R=𝕀⁡[correct]−λtool​ntool−0.15​𝕀​[malformed],R={I}[correct]-_{tool}n_{tool}-0.15{I}[malformed], |
| (6) |
optimized with group-normalized advantages and a sampled reverse-KL penalty toward the adapter-off reference model.

Table 1: Five-Benchmark General-Capability Conservation (n=64n{=}64/task). Means are computed from unrounded counts with half-up rounding; bold marks the best Full-GQA score (or tie) per model.

| Model |
| Configuration |
| MMLU-Pro |
| IFEval |
| HumanEval |
| MATH-500 |
| GPQA-D |
| Mean |
| Qwen3.5-9B |
| Stock Full |
| 76.56 |
| 89.06 |
| 96.88 |
| 73.44 |
| 76.56 |
| 82.50 |
| Dual-Mode Full |
| 81.25 |
| 85.94 |
| 98.44 |
| 78.13 |
| 78.13 |
| 84.38 |
| Dual-Mode (K​V=2048KV{=}2048) |
| 75.00 |
| 85.94 |
| 96.88 |
| 71.88 |
| 71.88 |
| 80.31 |
| Qwen3.6-35B-A3B |
| Stock Full |
| 75.00 |
| 79.69 |
| 98.44 |
| 71.88 |
| 79.69 |
| 80.94 |
| Dual-Mode Full |
| 75.00 |
| 79.69 |
| 98.44 |
| 78.13 |
| 84.38 |
| 83.13 |
| Dual-Mode (K​V=2048KV{=}2048) |
| 68.75 |
| 81.25 |
| 98.44 |
| 71.88 |
| 82.81 |
| 80.63 |

#### 3.5. Serving Feasibility Prototype

Because every attention step scans only the constant O⁡(1)O(1) GPU cache (65.865.8–76.976.9 MiB at prefill) and external re-reading appends to L0 without prefix recomputation, SpillKV decouples not only GPU memory but also per-step decode attention bandwidth from total context length TT, and maps cleanly onto paged serving engines. In Appendix C, we evaluate two decoupled single-H100 prototypes on Qwen3.5-4B: (i) a fused Triton Paged-Ring decode kernel that sustains 128128 concurrent 1M-token sequences in 24.6724.67 GiB peak HBM (vs. 22 for full attention before OOM), yielding 119.0×119.0× higher synthetic-cache aggregate decode throughput at unequal batch sizes, and (ii) a standalone single-block vLLM 0.20.2 V1 cache-manager test confirming zero-leak retirement across 128 mixed-length requests. Multi-GPU distributed serving remains outside this paper’s scope.

### 4.  Experimental Evaluation

We evaluate SpillKV on dense Qwen3.5-9B (1×1× H100 80 GiB) and sparse MoE Qwen3.6-35B-A3B (2×2× H100 80 GiB; single 1×1× H200 141 GiB for the 35B no-tool Full-GQA reference) along two pillars: affordability (general-capability conservation and constant GPU memory) and recoverability (4M passkey recall, 1M density saturation vs. external search, and public long-context and code suites).

#### 4.1. General-Capability Conservation

Table 1 and Figure 2(b) test five 64-example benchmark subsets under matched prompts and decoding budgets: MMLU-Pro (Wang et al., 2024) (general knowledge), IFEval (Zhou et al., 2023) (instruction following), HumanEval (Chen et al., 2021) (pass@1 code), MATH-500 (Hendrycks et al., 2021; Lightman et al., 2024) (competition math), and GPQA-Diamond (Rein et al., 2024) (graduate science).

With full attention, Dual-Mode adaptation slightly improves the five-task mean on both scales: from 82.50% to 84.38% (+1.88+1.88 pts) on 9B (320-step checkpoint), and from 80.94% to 83.13% (+2.19+2.19 pts) on 35B-A3B—matching or exceeding stock on all five subsets (including +6.25+6.25 pts on MATH-500 and +4.69+4.69 pts on GPQA-D). Under a bounded K​V=2048KV{=}2048 budget (W=768W{=}768 plus learned L2 router), both models maintain comparable average performance: 80.31% on 9B (−2.19-2.19 pts, evaluated on the 400-step checkpoint) and 80.63% on 35B-A3B (−0.31-0.31 pts overall, matching stock on HumanEval and MATH-500, exceeding stock on IFEval and GPQA-D, with a −6.25-6.25 pt drop on MMLU-Pro).

#### 4.2. 128K Retrieval and 4M Passkey Recall in O⁡(1)O(1) GPU Memory

We first evaluate tool-free SpillKV (L0+L1+L2, no external L3 search) across bounded-cache position geometries at nominal prefill budget K​V≤768KV{≤}768 (73.573.5 MiB on 9B; 76.976.9 MiB on 35B-A3B), comparing measured peak HBM against theoretical O⁡(T)O(T) Full-GQA KV requirements (no measured 4M Full-GQA retrieval baseline is run). Table 2 and Figure 3 cover 128K synthetic retrieval tasks inspired by RULER (Hsieh et al., 2024)—Single-Needle passkey retrieval (S-NIAH), 4-key Multi-Key retrieval (MK-NIAH-4), and four-assignment single-chain Variable Tracking (VT)—and multi-million-token passkey probes up to 4,194,304 tokens (4M).

• 
128K Synthetic Retrieval: On 9B (n=10n{=}10/task, where a question-only control answered 0/30/3 correctly on every task), compact pre-RoPE achieves 100.0% S-NIAH (10/1010/10), 90.0% MK-NIAH-4 (9/109/10), and 100.0% VT (10/1010/10, 96.7%96.7\% three-task mean). On 35B-A3B, an earlier n=3n{=}3/task native-position run scored 100% on both S-NIAH and MK-NIAH-4, whereas a n=2n{=}2/task frozen sliding-window control scored 0% (0/20/2) on both tasks.

• 
Paired 9-Depth 4M Passkey Recall (5,461×5{,}461× GQA Compression): Across 1M–2M tokens (3 depths each, substring match), compact pre-RoPE scores 2/32/3 (66.7%66.7\%) at 1M and 3/33/3 (100.0%100.0\%) at 2M on 9B (under strict numeric-boundary matching, extra trailing digits reduce those earlier 9B 1M/2M probes to 1/31/3 and 2/32/3), and 3/33/3 at 1M, 2M, and 4M on 35B-A3B. To isolate position geometry at 4M on 9B, we ran a paired-input 9-depth control placing identical 7-digit passkeys at 10%, 20%, …, 90% depth across 4,194,304-token streams: compact pre-RoPE achieved 8/9 (88.9%) numeric-boundary recall (5/9, 55.6% strict clean without trailing tokens; 3/9 exact 7-digit with trailing text; missing only the last digit at 60% depth), whereas 16×16× YaRN on the exact same nine streams collapsed to 1/9 (11.1%) (hitting only at 30% depth).

• 
Flat GPU Memory and Speed: From 1M to 4M tokens, peak allocated GPU memory holds flat at 17.03 GiB/device (18.5​K18.5K prefill tok/s; 17.0617.06 GiB and 17.9​K17.9K tok/s across the 9-depth 4M control) on 9B, and 34.17 GiB/device (10.1​K10.1K tok/s) on 35B-A3B. By contrast, full attention KV alone grows from 3232 to 128128 GiB on 9B and 2020 to 8080 GiB on 35B-A3B.

Figure 3: Selective Recall Through 4M Tokens (K​V≤768KV{≤}768, Tool-Free L0+L1+L2). (a) 128K synthetic retrieval mean (96.7%96.7\% on 9B; open diamond marks the n=3n{=}3/task native-position 128K run on 35B-A3B) and 1M–4M passkey recall (5,461×5{,}461× GQA compression at 4M; 1M–2M show substring recall, while 9B 4M shows the 9-depth paired boundary-exact control). On the 9-depth paired 4M 9B control (10%–90% depth), compact pre-RoPE achieves 8/9 (88.9%) boundary-exact (5/95/9 strict) vs. 1/9 (11.1%) for 16×16× YaRN. (b) Constant allocated GPU memory (17.0317.03 GiB) and prefill speed (18.5​K18.5K tok/s) from 1M to 4M on one H100.

Table 2: Tool-Free 128K Retrieval and 1M–4M Passkey Recall (K​V≤768KV{≤}768). 9B 128K uses n=10n{=}10/task (0/30/3 question-only control); 35B 128K uses n=3n{=}3/task native-position (†) vs. n=2n{=}2/task frozen control (‡). 1M–2M rows report substring match (boundary-exact 9B 1M/2M are 33.3/66.7%33.3/66.7\% for compact and 33.3/66.7%33.3/66.7\% for unrotated/YaRN). ∗9-depth paired-input 4M 9B control (10%–90% depth: 1/91/9 YaRN vs. 8/98/9 boundary-exact / 5/95/9 strict compact pre-RoPE); 35B YaRN 4M midpoint probe is 1/11/1 with trailing echo. Dashes mark unmeasured cells.

| Model |
| Configuration |
| 128K (S/MK/VT) |
| 1M |
| 2M |
| 4M |
| HBM/dev |
| Prefill |
| Qwen3.5-9B |
| SpillKV + YaRN |
| — |
| 66.7 |
| 100.0 |
| 11.1∗ |
| 17.02 GiB |
| 19.0K |
| SpillKV + Unrotated L2 |
| — |
| 66.7 |
| — |
| — |
| 17.03 GiB |
| 18.2K |
| SpillKV + Compact Pre-RoPE |
| 100 / 90 / 100 |
| 66.7 |
| 100.0 |
| 88.9∗ |
| 17.06 GiB |
| 17.9K |
| Qwen3.6-35B-A3B |
| Frozen Sliding Window |
| 0 / 0‡ / — |
| — |
| — |
| — |
| — |
| — |
| SpillKV + YaRN |
| — |
| 100.0 |
| 100.0 |
| 100.0∗ |
| 34.17 GiB |
| 10.1K |
| SpillKV + Compact Pre-RoPE |
| 100 / 100† / — |
| 100.0 |
| 100.0 |
| 100.0 |
| 34.17 GiB |
| 10.1K |

#### 4.3. 1M Capacity Saturation and Adaptive Switching (K=1→104K{=}1 10^{4})

To measure when fixed GPU memory fills up and whether one checkpoint can switch from direct GPU recall to external L3 search across densities, we evaluated ≈1​M 1M-token streams (1,048,4171{,}048{,}417–1,048,5001{,}048{,}500 neural tokens at K​V≤768KV{≤}768 on Qwen3.5-9B, strictly token-aligned so host files are decoded from the exact neural prefix) while sweeping uniformly scattered entity–code facts K∈{1,10,100,1000,10000}K\{1,10,100,1000,10000\}. From each prefill snapshot we forked n≤16n{≤}16 questions across four arms (Table 3 and Figure 4). Because tool-enabled arms use exact host search, we compare SpillKV L0–L3 against a matched-budget Frozen SlidingWin+L3 baseline (retaining stock unadapted GDN recurrence, identical S=166S{=}166 pinned sinks, and W=602W{=}602 sliding window).

• 
Direct GPU Capacity vs. Protocol Sensitivity: Under the tool-disabled S=166S{=}166 sweep, pure L0+L1 (W=256W{=}256, no L2/L3) scores 0% across all densities, confirming that fixed recurrent state alone does not retain verbatim 6-digit codes across 1M tokens. Adding the learned L2 cache without tool instructions (S=4S{=}4, 6363 L2 pages; direct-QA prompt, where the K=104K{=}10^{4} stream truncated neural prefix tokens) lifts direct recall to 100% at K=1K{=}1 (3/33/3) and K=10K{=}10 (10/1010/10) with zero lookups before dropping to 0/16 at K≥100K{≥}100. When the same tool-disabled L0+L1+L2 model is instead given the S=166S{=}166 tool-aware prompt with execution disabled, it still attempts shell commands and scores 0%0\% at K=1K{=}1 and 20%20\% at K=10K{=}10 (confirming 0%0\% at token-aligned K=104K{=}10^{4}).

• 
Observed Density-Adaptive Switching (0%→70%→100%0\% 70\% 100\%): Using the adaptive RL checkpoint (S=166S{=}166, 4343 L2 pages, 20.4720.47 GiB flat HBM) that sees the status header (stream length, file size, and (zminL2,nevict>0)(z_^{L2},n_{evict}^{>0})), SpillKV L0–L3 sustains 100.0% accuracy across all five sampled densities while shifting its external lookup rate from 0.0% at K=1K{=}1 (0.000.00 calls; zminL2=−2.37,nevict>0=0z_^{L2}{=}-2.37,n_{evict}^{>0}{=}0) to 70.0% at K=10K{=}10 (0.700.70 calls; zminL2=−0.70z_^{L2}{=}-0.70) and 100.0% (1.001.00 call) for K≥100K{≥}100 (where logged telemetry is +0.02/15+0.02/15 at K=100K{=}100, +0.09/569+0.09/569 at K=103K{=}10^{3}, and −0.29/0-0.29/0 at K=104K{=}10^{4}—so switching reflects both internal cache state and prompt context rather than a fixed threshold on (zminL2,nevict>0)(z_^{L2},n_{evict}^{>0}) alone). By contrast, matched Frozen SlidingWin+L3 (lacking adapted L1 and learned L2) invokes tools on 100% of queries at every density (1.121.12–2.192.19 calls/query, dipping to 93.8%93.8\% at K=103K{=}10^{3}).

• 
Adaptive Checkpoint on 1M Hot, Cold, and Silent Overwrite: On a separate 1M semantic suite (APEX hot passkeys at 10/50/90%10/50/90\%, unflagged locker codes at 10/50/90%10/50/90\%, and datacenter revisions placed at 72/80/88%72/80/88\% after an initial statement at 12%12\%), this adaptive checkpoint achieves 100/100/100% accuracy with selective lookup rates: 0.0% (0.000.00 calls) on Hot passkeys, 66.7% (0.670.67 calls) on Cold details, and 66.7% (0.670.67 calls) on Silent Overwrites.

Figure 4: 1M Density Phase Transition and Observed Adaptive Switching (≈1​M 1M tokens, K​V≤768KV{≤}768, Qwen3.5-9B). (a) L0+L1 alone fails verbatim 1M recall (0%0\%); direct L0+L1+L2 (S=4S{=}4 direct-QA prompt) reaches 100%100\% for K≤10K{≤}10 before dropping to 0%0\% at K≥100K{≥}100; Full SpillKV L0–L3 (Adaptive RL, S=166S{=}166) sustains 100%100\% across all five sampled densities. (b) External L3 tool-call rate (mean calls annotated): Adaptive RL shifts from 0% (0.00×0.00×) at K=1K{=}1 to 70% (0.70×0.70×) at K=10K{=}10 and 100% (1.00×1.00×) for K≥100K{≥}100, whereas matched Frozen SlidingWin+L3 calls tools on 100% of queries (1.12×1.12×–2.19×2.19×) at every density.

Table 3: 1M Density Sweep (≈1​M 1M tokens, K​V≤768KV{≤}768, Qwen3.5-9B). Format: Accuracy% (L3 lookup rate%; mean tool calls/query). Direct L0+L1+L2 (†) uses the S=4S{=}4 (6363 L2 pages) direct-QA prompt (neural prefix truncated at K=104K{=}10^{4}; under the S=166S{=}166 tool-aware prompt with execution disabled, direct accuracy is 0/20/0/0/0%0/20/0/0/0\%). L0+L1 only, Adaptive RL, and matched Frozen SlidingWin+L3 share identical S=166S{=}166 pinned sinks and strictly token-aligned 1,048,4171{,}048{,}417–1,048,5001{,}048{,}500 token streams (20.4720.47–20.7620.76 GiB peak HBM).

| Configuration |
| K=1K{=}1 (n=3n{=}3) |
| K=10K{=}10 (n=10n{=}10) |
| K=100K{=}100 (n=16n{=}16) |
| K=103K{=}10^{3} (n=16n{=}16) |
| K=104K{=}10^{4} (n=16n{=}16) |
| Adapted L0+L1 (W=256W{=}256, no L2/L3) |
| 0.0 (0%; 0.00) |
| 0.0 (0%; 0.00) |
| 0.0 (0%; 0.00) |
| 0.0 (0%; 0.00) |
| 0.0 (0%; 0.00) |
| Adapted L0+L1+L2 (Direct†, no L3) |
| 100.0 (0%; 0.00) |
| 100.0 (0%; 0.00) |
| 0.0 (0%; 0.00) |
| 0.0 (0%; 0.00) |
| 0.0 (0%; 0.00) |
| Frozen SlidingWin + L3 (K​V=768KV{=}768) |
| 100.0 (100%; 2.00) |
| 100.0 (100%; 1.90) |
| 100.0 (100%; 1.88) |
| 93.8 (100%; 2.19) |
| 100.0 (100%; 1.12) |
| Full SpillKV L0–L3 (Adaptive RL) |
| 100.0 (0%; 0.00) |
| 100.0 (70%; 0.70) |
| 100.0 (100%; 1.00) |
| 100.0 (100%; 1.00) |
| 100.0 (100%; 1.00) |

#### 4.4. Public Long-Context and Code Suites with No-Tool Full-GQA References

On realistic long-context tasks, tool-enabled SpillKV L0–L3 (K​V≤768KV{≤}768, decode L0 cap 3,0723{,}072) is compared primarily against matched-budget Frozen SlidingWin+L3 (stock GDN without adapted L1 or learned L2). To situate bounded-memory performance relative to uncompressed O⁡(T)O(T) attention, we also measure a no-tool Full-GQA reference using a standard direct-answer prompt (max_new_tokens=384{max\_new\_tokens}{=}384 on LongMemEval, 512512 on Code.Debug, no tool instructions). Table 4 and Figure 5 evaluate synthetic 1M Hot/Cold/Overwrite probes (n=3n{=}3 each) and four public suites: AA-LCR (Artificial Analysis, 2025) (n=24n{=}24, up to 100K), LongBench-v2 (Bai et al., 2025) (n=24n{=}24: 23 short and 1 medium example, including n=3n{=}3 CodeRepo), ∞ftyBench Code.Debug (Zhang et al., 2024) (n=8n{=}8), and LongMemEval (Wu et al., 2025) (n=24n{=}24: 8 Knowledge-Update, 8 Multi-Session, 5 Single-Session Assistant, 3 Preference). On LongBench-v2, neural prefill is capped at 65,536 tokens while host search inspects the full document; AA-LCR, Code.Debug, and LongMemEval use normalized substring/token-F1 scoring. Because baseline tool arms ran with up to 3 rounds (and YaRN at 1M) while public RL runs allowed up to 4 rounds (3 on 35B Code.Debug and LongMemEval) and compact pre-RoPE at 1M, Table 4 reflects system-level comparisons rather than RL in isolation.

• 
35B-A3B Public Benchmarks (+24.8 pts Over SlidingWin): On the matched n=24n{=}24 LongMemEval slice, the no-tool Full-GQA reference (O⁡(T)O(T) KV, 1×1× H200) scores 56.7 (58.0 across all n=36n{=}36 packed items). Under K​V≤768KV{≤}768 (∼130× 130× KV compression at 100K), Frozen SlidingWin+L3 drops to 20.5 (1.621.62 calls). Zero-shot SpillKV with compact pre-RoPE recovers to 38.3 (+17.8+17.8 pts over frozen), and 60 rollout groups (4848 updates) of RL lift 35B-A3B to 45.3 at 1.881.88 calls/query—+7.0 pts over zero-shot, +24.8 pts (2.21×2.21×) over Frozen SlidingWin+L3, closing 68.5% of the gap toward the 56.756.7 no-tool Full-GQA reference (79.9%79.9\% of its score). 35B-A3B RL also leads both baselines on AA-LCR (13.4 vs. 10.510.5 / 6.76.7) and LongBench-v2 overall (29.2% vs. 25.0%25.0\% / 20.8%20.8\%, tying frozen on CodeRepo at 1/31/3), while Code.Debug remains mixed (1/81/8 RL vs. 3/83/8 frozen).

• 
9B Multi-Benchmark Suite and No-Tool Full-GQA References: On the matched 1M Hot/Cold/Overwrite probes in Table 4, 9B RL answers all 9/9 probes (100/100/100%, tool rates 100%/67%/100%100\%/67\%/100\%). On LongMemEval (n=24n{=}24), 9B RL gains +19.0 pts over zero-shot (26.0→45.026.0 45.0), leading Frozen SlidingWin+L3 on 3 of 4 subtypes (Single-Session Assistant 79.6 vs. 54.2, Multi-Session 49.5 vs. 34.1, Preference 20.8 vs. 13.1), while scoring 1.11.1 pts below frozen overall (45.045.0 vs. 46.146.1 at 2.462.46 vs. 2.212.21 calls) due to Knowledge-Update (27.827.8 vs. 65.365.3). 9B RL also leads on AA-LCR (16.7 vs. 9.39.3), LongBench-v2 CodeRepo (2/3 vs. 0/30/3), and Code.Debug (3/8 vs. 2/82/8). For external context on the larger full-pack splits, the 9B no-tool Full-GQA reference scores 42.5 on LongMemEval (n=36n{=}36) and 90.0% (9/109/10) on ∞ftyBench Code.Debug (n=10n{=}10)—highlighting that holistic whole-repository debugging remains much easier for O⁡(T)O(T) full attention than for bounded-KV shell search at 9B scale.

Figure 5: External Recovery vs. Tool Cost and No-Tool Full-GQA References (K​V≤768KV{≤}768). (a) LongMemEval (n=24n{=}24) score vs. mean external tool calls/query, with dashed lines showing no-tool Full-GQA (O⁡(T)O(T)) references (56.756.7 on 35B n=24n{=}24 / 58.058.0 on n=36n{=}36; 42.542.5 on 9B n=36n{=}36). On 35B-A3B, SpillKV RL reaches 45.3 (+24.8+24.8 pts over Frozen SlidingWin+L3, closing 68.5% of the gap to the Full-GQA reference). (b) Selected 9B benchmarks and LongMemEval subtypes from Table 4.

Table 4: Evaluation of L3 External File Search (K​V≤768KV{≤}768, Decode L0 ≤3,072≤ 3{,}072) with No-Tool Full-GQA References. Format: score (mean tool calls/query; or % using a tool on 1M rows). Tool-enabled SpillKV is compared primarily against matched-budget SlidingWin+L3; Full GQA Ref is a separate no-tool O⁡(T)O(T) direct-prompt reference on the matched n=24n{=}24 35B LongMemEval slice (9B full-pack references are 42.542.5 on LongMemEval n=36n{=}36 and 90.0%90.0\% on Code.Debug n=10n{=}10). 9B RL uses 180 rollout groups (83 updates); 35B-A3B RL uses 60 groups (48 updates) under compact pre-RoPE. Baselines ran up to 3 tool rounds; public RL allowed up to 4 rounds (3 on 35B Code.Debug and LongMemEval). Dashes mark unmeasured cells.

| Model |
| Benchmark (nn) |
| Full GQA Ref |
| No-Tool (O⁡(1)O(1)) |
| SlidingWin+L3 |
| SpillKV (ZS) |
| SpillKV (RL) |
| 9B |
| 1M Hot Needle (3) |
| 32 GiB KV |
| — |
| 66.7 (100%) |
| 66.7 (33%) |
| 100.0 (100%) |
| 1M Cold Tail (3) |
| 32 GiB KV |
| — |
| 33.3 (67%) |
| 66.7 (67%) |
| 100.0 (67%) |
| 1M Overwrite (3) |
| 32 GiB KV |
| — |
| 66.7 (67%) |
| 0.0 (0%) |
| 100.0 (100%) |
| AA-LCR 100K (24) |
| — |
| 2.7 (0.0) |
| 9.3 (2.96) |
| 6.5 (1.67) |
| 16.7 (3.83) |
| LongBench-v2 All (24) |
| — |
| 20.8 (0.0) |
| 25.0 (2.75) |
| 25.0 (1.62) |
| 25.0 (3.58) |
| CodeRepo subset (3) |
| — |
| 0.0 (0.0) |
| 0.0 (—) |
| 0.0 (—) |
| 66.7 (—) |
| ∞ftyBench Code.Debug (8) |
| — |
| 12.5 (0.0) |
| 25.0 (3.00) |
| 0.0 (3.00) |
| 37.5 (4.00) |
| LongMemEval (24) |
| — |
| 8.6 (0.0) |
| 46.1 (2.21) |
| 26.0 (1.04) |
| 45.0 (2.46) |
| 35B-A3B |
| 1M Hot / Cold / Ov (3 ea.) |
| 20 GiB KV |
| — |
| 100/100/100 (100%) |
| 100/67/100 (33% hot) |
| 100/100/100 (100%) |
| AA-LCR 100K (24) |
| — |
| — |
| 10.5 (2.46) |
| 6.7 (2.83) |
| 13.4 (3.21) |
| LongBench-v2 All / Code (24/3) |
| — |
| — |
| 25.0 / 33.3 (1.67) |
| 20.8 / 0.0 (1.92) |
| 29.2 / 33.3 (2.17) |
| ∞ftyBench Code.Debug (8) |
| — |
| — |
| 37.5 (2.88) |
| 0.0 (3.00) |
| 12.5 (2.62) |
| LongMemEval (24) |
| 56.7 (n=36: 58.0) |
| — |
| 20.5 (1.62) |
| 38.3 (1.79) |
| 45.3 (1.88) |

#### 4.5. Component and Recipe Comparisons

Table 5 summarizes the five design choices across Qwen3.5-9B and Qwen3.6-35B-A3B. Adding the full-attention identity anchor yields a final logged training-batch KLid=0.0093KL_{id}{=}0.0093 on 9B (step 320) and an 84.38%84.38\% five-benchmark mean. Switching our L2 router recipe from discrete straight-through Top-K (350 steps) to annealed continuous sigmoid gating (500 steps) lifts 128K S-NIAH and MK-NIAH-4 (n=3n{=}3/task protocol) from 0% on both tasks to 100% on both tasks. Replacing 16×16× YaRN with compact pre-RoPE lifts paired 9-depth 4M passkey recall on 9B from 1/9 (11.1%) to 8/9 (88.9%) boundary-exact (5/95/9 strict). Adding white-box L2 status fields with cost-calibrated RL (19 updates) turns always-100% tool invocation into an observed 0% → 70% → 100% 1M switching curve (and 0% tools on 1M Hot) at 100% accuracy. Finally, frozen-prefill RL with index-free file search lifts LongMemEval over zero-shot from 26.026.0 to 45.045.0 on 9B (vs. 26.726.7 for an indexed BM25 baseline, Appendix B) and from 38.338.3 to 45.345.3 on 35B-A3B (+7.0+7.0 over ZS, +24.8+24.8 over 20.520.5 Frozen SlidingWin+L3).

Table 5: Component and Training-Recipe Comparisons (Qwen3.5-9B and Qwen3.6-35B-A3B).

| Tier / Axis |
| Baseline Variant |
| SpillKV Mechanism |
| Observed Outcome |
| L1 Adaptation |
| Window-Only LoRA |
| Dual-Mode (ℒid+ℒwake+ℒCEL_{id}{+}L_{wake}{+}L_{CE}) |
| Final KLid=0.0093KL_{id}{=}0.0093; Mean 84.38% (9B) |
| L2 Recipe |
| Hard STE Top-K (350 st.) |
| Continuous Sigmoid (500 st.) |
| 128K S/MK (n=3n{=}3): 0% → 100% both (9B) |
| L2 Geometry |
| 16×16× YaRN |
| Compact Pre-RoPE |
| Paired 4M (9 depths): 1/→𝟖/𝟗1/98/9 bnd. (5/95/9 strict) |
| L3 Calibration |
| Always-100% Lookup |
| Telemetry-Aware RL (19 upd.) |
| 1M switching: 0% → 70% → 100% @ 100% acc (9B) |
| L3 Recovery |
| Zero-Shot L3 |
| Frozen-Prefill RL |
| LME: →45.026.045.0 (9B); →45.338.345.3 (35B, +24.8+24.8 vs. SW) |

### 5.  Related Work

KV Eviction and State-Guided Caching. Attention-score eviction methods—H2O (Zhang et al., 2023), SnapKV (Li et al., 2024), PyramidKV (Cai et al., 2025)—drop tokens based on softmax attention, while StreamingLLM (Xiao et al., 2024) keeps fixed sinks plus a local window; QUEST (Tang et al., 2024) speeds up attention via page fetching but still stores O⁡(T)O(T) KV pages. Recent hybrid methods consult recurrent states directly: DeltaS (Kwon et al., 2026) uses chunkwise state drift for training-free video eviction; HOLA (Cui, 2026) gates a bounded cache using a write-gate-weighted residual (β​‖e‖\|e\|); and GateSight (Li et al., 2026a) trains lightweight MLPs over GDN write, decay, and norm features for query-agnostic eviction. SpillKV combines recurrent adaptation, a single shared GDN-guided page table with compact pre-RoPE positions, and RL-trained search over the original transcript.

Position Extrapolation and Pre-RoPE Re-Indexing. RoPE (Su et al., 2024) and YaRN (Peng et al., 2024) degrade far beyond pretrained context lengths. StreamingLLM (Xiao et al., 2024) achieved stable 4M+ perplexity by shifting pre-RoPE coordinates over a contiguous local window, discarding distant text. SpillKV applies chronological pre-RoPE re-indexing to non-contiguous, selected L2 pages, enabling 4M-token selective recall without retraining.

Hybrid Serving and External Agent Memory. PagedAttention (Kwon et al., 2023), vLLM V1 (vLLM Team, 2026), AVMP (Nguyen, 2026), and joint KV/state quantization (Shin, 2026) optimize serving layout or precision while remaining O⁡(T)O(T) in GPU memory. On the agent side, SelfCompact (Li et al., 2026b) triggers prompt-driven trajectory compaction and GrepMem (Yang et al., 2026) pairs compaction with an index-free raw log. SpillKV connects an index-free host log directly to constant O⁡(1)O(1) GPU hybrid memory so the model can answer from GPU memory when facts fit and search the host log when they do not.

### 6.  Limitations and Conclusion

#### Limitations.

• 
External search turns and holistic-context gaps: SpillKV bounds GPU HBM to O⁡(1)O(1) per request while storing the full transcript in inexpensive O⁡(T)O(T) host text (∼4 4–88 MB/1M). When triggered, external lookup adds one search-and-reread turn—host file search itself takes only ∼16 16 ms, so end-to-end latency is governed by reasoning-token decoding throughput—and remains weaker than O⁡(T)O(T) full attention on holistic whole-repository debugging (e.g., 9B ∞ftyBench Code.Debug: 90.0%90.0\% no-tool Full GQA on n=10n{=}10 vs. 37.5%37.5\% for 4-round O⁡(1)O(1) search on n=8n{=}8).

• 
Multi-turn persistence: Append-only re-reading updates L1 immediately during the forward pass, but how long re-read facts persist across long subsequent multi-turn sessions remains to be measured systematically.

• 
Benchmark coverage and scoring: Several public subsets remain modest in size (e.g., LongBench-v2 CodeRepo n=3n{=}3, Code.Debug n=8n{=}8, LongMemEval n=24n{=}24, synthetic 1M probes n=3n{=}3), and AA-LCR, Code.Debug, and LongMemEval are scored via normalized substring/token-F1 rather than an LLM judge.

• 
Serving scope: Our serving experiments validate synthetic-cache single-H100 throughput and standalone single-block vLLM V1 allocation rather than multi-GPU distributed serving.

#### Conclusion.

Forgetting is affordable when information is recoverable. SpillKV keeps GPU memory nearly constant as context grows by retaining recent tokens, a recurrent summary, and selected passages on the GPU while keeping the full transcript as plain text on the host. Across 9B and 35B-A3B evaluations, compact pre-RoPE sustains 8/9 paired 4M recall in flat GPU memory where 16×16× YaRN falls to 1/9; a telemetry-aware 9B RL policy answers 1M queries directly at K=1K{=}1 and on Hot probes (0%0\% lookups) while shifting to 70%→100%70\% 100\% search as facts scale to 10,00010{,}000; and a separate 35B-A3B public RL policy lifts LongMemEval from 20.5 to 45.3, closing 68.5% of the gap toward the 56.7 no-tool Full-GQA reference at ∼130× 130× KV compression (at 100K). Unifying density-adaptive calibration with multi-file code reasoning and multi-turn persistence remains an exciting frontier for future work.
