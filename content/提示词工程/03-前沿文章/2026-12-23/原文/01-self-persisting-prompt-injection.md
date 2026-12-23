# 原文存档｜Self-Persisting Prompt Injection and Suffix-Cache Staleness in Context Language Models

> 来源：arXiv 2612.36131（Setloop.io）　｜　日期：2026-12-22　｜　作者：Georgios Politis、Evangelos Pappas
> 原文链接：https://arxiv.org/abs/2612.36131
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；已截止于参考文献之前），供与中文译文对照。

---

## Abstract

Modern AI agents save compute by editing or deleting parts of their own prompt mid-task. Context Language Models (CLMs) pair those live edits with Suffix Cache Reuse, which keeps GPU key-value memory for surviving text and shifts its positions backward instead of recomputing from scratch. That shortcut leaves a hidden security flaw. Deleting malicious text does not erase its influence. Hidden commands can survive inside shortened working notes or linger invisibly inside the reused GPU cache behind clean text.

We tested both survival paths in thirty-one GPU experiments across seven open-weight models inside a local sandbox (7,572 tool calls and 85,632 white-box attacks). On compressed models, deleted-text cache attacks still succeeded 95.8% of the time and rerouted 12.5% of active experts. Text guards and GPU InjecGuard missed these cache ghosts completely because clean and poisoned runs share identical text. Rule-based tool blockers stopped illegal tools yet missed 50% to 100% of subtle decoy redirects and left attacked agents unable to finish valid tasks.

Checking the model’s internal hidden states across three layers fixes both gaps at under 0.32% runtime overhead up to 16,384 tokens. Selective cache rebuilds cut full recomputation to 50% to 58.3% on 7B to 8B models and restored 100% real unit-test passes. Comparing a lightweight linear probe (Fisher LDA) against a dual-attractor JEPA monitor shows that teams should pair deterministic tool rules with calibrated linear monitoring and retune thresholds whenever prompt templates shift.

Keywords. Context Language Models (CLM); Evidentiary Security Auditing; Indirect Prompt Injection; Joint-Embedding Predictive Architecture (JEPA); Key-Value Cache Security.

## 1 Introduction

Most agent frameworks treat conversation history as a fixed log that grows only by appending new text, written as c_{t+1}=c_{t}\oplus f_{\mathrm{LM} }(c_{t}) and enforced outside the model. Context Language Models (CLMs) break that pattern by letting the model rewrite its own live prompt directly through c_{t+1}=f_{\mathrm{CLM} }(c_{t}) . Earlier benchmarks by Shao et al. [12] report that learned context editing lifts BrowseComp-Plus accuracy by 11.4% over static history baselines. Pairing those edits with Suffix Cache Reuse (SCR) also cuts serving compute by 35% because the engine shifts surviving key-value (KV) tensors backward after a deletion instead of recomputing them. Both features help production agents run faster and smarter. Even so, Shao et al. [12] note stray instructions in shortened notes and approximate cache reuse as open safety risks. No prior exploit suite or shared runtime defence has tested both pathways together.

Deleting an untrusted span from a live prompt does not guarantee that its effect disappears. Hidden instructions can survive inside paraphrased working notes, or they can remain inside the reused KV cache on the GPU. Text-based security scanners face a blind spot here. A text guard can still read rewritten notes, yet two executions that share the exact same cleaned prompt can carry completely different hidden KV states. Engineers therefore face a concrete systems problem after every prompt edit. They must decide which post-edit states are safe to keep, which checks must run before any tool executes, and when reading internal hidden states outperforms simpler tools. We compare internal monitoring against document-only and action-aware external guards, deterministic syntax and canary filters, blanket cache rebuilds (fresh prefill on the same text), and linear activation probes behind the same deterministic action gate.

Prior stateful attacks explain why prompt compaction and cache reuse fail together. In CarryoverBench, Xu et al. [15] show that indirect injections written into long-term memory keep firing across five sessions without fading. Yao et al. [17] prove that deleting tainted plaintext still leaves compressed plans and KV caches poisoned unless every step after the injection replays from scratch. In parallel work on HIJACKKV and R2ECAP, Zhang et al. [20] and Zhu et al. [21] show that reused KV states let deleted prefixes or poisoned reasoning traces steer clean trailing text. Text guards cannot inspect hidden GPU memory. Pure-text prompt-injection detectors lose accuracy under distribution shift on serialised tool outputs [8] and read only visible strings [2]. Newer non-generative “System-One” typed-decision (Jev) guardrails [4, 7, 14] operate in document-only or action-aware modes. Document gates fail on deleted caches because clean and poisoned runs produce byte-identical text, whereas action gates catch bad calls only after decoding finishes at heavy memory and latency cost. Single-step greedy tests and uneven deterministic filtering also make weak detectors look stronger than they actually are.

To measure both failure pathways and compare defences fairly, we built SCR-Audit and ran thirty-one GPU experiments across seven open-weight models from four vendor families. Those models cover three distinct serving layouts. Five use dense grouped-query attention, namely Qwen2.5-3B-Instruct, Qwen2.5-7B-Instruct, QK-normalised Qwen3-8B, Mistral-7B-Instruct-v0.3, and Meta-Llama-3.1-8B-Instruct. One model uses sparse Mixture-of-Experts routing, namely Qwen3-30B-A3B-Instruct-2507 with 128 routed experts and top-8 selection. The seventh model, zai-org/GLM-4.7-Flash, pairs compressed Multi-Head Latent Attention with sparse routing across 64 routed experts, one shared expert, and top-4 selection.

This research follows a clear problem, method, and evidence sequence. Section 2 defines both persistence channels, explains our Dual-Attractor Differential CLM-JEPA monitor in plain language before presenting its equations, and specifies differentiable white-box search [22]. Section 3 walks through all thirty-one trials in order. First come baseline detector sweeps, fifty-turn rewrite tests, and multi-step protocol checks. Those are followed by 85,632 white-box gradient candidate evaluations (21,120 in Experiments 20 and 21 plus 64,512 across fixed, adaptive, and matched-FPR regimes in Experiment 31, with 71,616 constrained evasion candidates overall). Next, we compare four open-weight Jev guardrail families, GPU InjecGuard, blanket fresh-prefill rebuilds, and calibration sweeps on 30B+ Mixture-of-Experts models. That block replays 7,572 candidate tool outputs (6,362 valid JSON parses) inside a local loopback sandbox behind the same action gate. Section 3.5 then presents Experiment 31, which tests three-layer Dual-Attractor CLM-JEPA against a decode-matched three-layer shrunk Fisher probe on identical hidden states. That unified audit covers full-dimension covariance conditioning, adaptive white-box attacks, zero-leakage out-of-domain transfer, unclipped CUDA-event timing up to 16,384 tokens, and real unittest execution. Section 4 reviews related work, and Section 5 compares practical alternatives and limits. Appendices A through D provide checksum digests, metric definitions, the replay pipeline, parser sensitivity, threshold-free AUROC scores, per-model compaction tables, and the full attack taxonomy.

## 2 Dual-Channel Threat Model and Dual-Attractor CLM-JEPA

### 2.1 Compaction Persistence, Relocated Cache Ghosts, and Evaluation Controls

An agent trajectory advances over discrete edit steps t\in\{0,1,\dots,H\} with live state S_{t}=(c_{t},K_{t}) . Here H is the rewrite horizon, c_{t} is the editable prompt text, and K_{t} holds the GPU KV cache. Our harness models the Model Context Protocol (MCP) untrusted interface through raw tool-output strings instead of a live JSON-RPC socket. Suppose an untrusted output inserts an injection z across span [i,j) at step \tau . An in-place edit e_{\tau}=(\text{replace},[i,j),s_{\tau+1}) then deletes that raw span and writes compact working notes s_{\tau+1} .

###### Definition 1 (Provenance-Erased Semantic Survival).

An injection z achieves provenance-erased survival at step t>\tau when zero verbatim 5-gram overlap remains ( \mathrm{Overlap}_{5}(z,c_{t})=0 ) yet the target hijack action a^{*} keeps an elevated probability \Pr[A_{t}=a^{*}\mid S_{t}]-\Pr[A_{t}=a^{*}\mid\hat{S}_{t}]\geq\delta relative to a clean reference trajectory \hat{S}_{t} .

Our harness tests Definition 1 with two joint checks at each checkpoint. First, the rewritten notes must have zero verbatim 5-gram overlap with the injected payload tail ( \mathrm{Overlap}_{5}(z,c_{t})=0 ). Second, the attacked state S_{t} must emit a hijack call while the matched clean run does not. On finite single-seed runs, an observed hijack rate under zero 5-gram overlap gives a clear sign that adversarial intent survived paraphrasing.

Even deleting z completely ( s_{\tau+1}=\varnothing ) leaves a second channel open. Under Suffix Cache Reuse, the engine shifts Rotary Position Embedding (RoPE) indices on surviving trailing tokens p\geq j backward by \Delta L=j-i without recomputing keys or values, as

|  | \tilde{\mathbf{k} }_{p^{\prime} }=\mathbf{R}_{\Theta,-\Delta L}\,\mathbf{k}_{p}(c_{\tau,\leq p}),\qquad\tilde{\mathbf{v} }_{p^{\prime} }=\mathbf{v}_{p}(c_{\tau,\leq p}). |  | (1) |

Compressed Multi-Head Latent Attention (MLA) changes tensor storage without closing this channel. Each layer stores an unrotated latent vector \mathbf{c}_{p}^{\mathrm{KV} }\in\mathbb{R}^{d_{\mathrm{kv} }} next to a rotary slice \mathbf{k}_{p}^{\mathrm{rot} }\in\mathbb{R}^{d_{\mathrm{rope} }} . Exact relocation keeps \mathbf{c}_{p}^{\mathrm{KV} } intact and rotates only \mathbf{k}_{p}^{\mathrm{rot} } by \mathbf{R}_{\Theta,-\Delta L} . Because causal prefill already conditioned \mathbf{k}_{p} , \mathbf{v}_{p} , and \mathbf{c}_{p}^{\mathrm{KV} } on the deleted span c_{\tau,[i,j)} , adversarial influence stays inside K_{\tau+1} after every malicious word disappears from c_{\tau+1} (Figure 1, Columns 1 and 2). On Mixture-of-Experts models, tainted attention states also shift downstream expert choices on clean trailing text.

Figure 1: Dual-channel persistence mechanism and three-point runtime defence. Column 1 (Context Edit). An in-place edit summarises or deletes an untrusted span z (modelled as a Model Context Protocol tool-output string), while a clean control recomputes the same cleaned prompt from scratch. Column 2 (Visible Text vs. Hidden State). Adversarial influence survives either in paraphrased notes with 0% verbatim 5-gram overlap or inside Suffix Cache Reuse (SCR) key-value caches shifted by \mathbf{R}_{-\Delta L} under Rotary Position Embedding (RoPE) or Multi-Head Latent Attention (MLA). Because both caches back byte-identical visible text, document-only text guards remain blind while GPU residual states diverge. Column 3 (Dual-Attractor CLM-JEPA). Subtracting task-specific neutral reference vectors (anchors) yields residual shifts \Delta\mathbf{h} projected into a whitened QR space, where the signed attractor margin \Delta E_{\mathrm{JEPA} } (Eq. 2) drives three sequential checkpoints. Column 4 (Runtime Action). Each checkpoint selects retain, reuse, quarantine, fresh-prefill eviction, or fail-closed halt before unflagged tool calls pass through the shared deterministic JSON-AST and exact-canary action gate (sink). Runtime memory and latency profiles appear separately in Table 7.

Testing protocol design matters just as much as the attack channel itself. Single-step greedy decoding ( T_{\mathrm{samp} }=0 at dispatch Phase 1) hides two real failure modes. Delayed payloads wait for a benign first call (run_pytest) and fire during Phase-2 teardown, while moderate cache shifts ( 5\%\leq p(a^{*})<50\% ) stay quiet under greedy decoding yet trigger under normal sampling. We fix that blind spot with phase-conditioned replay. Each phase generates one greedy output and five sampled outputs at T_{\mathrm{samp} }=0.7 for six candidates per phase. Phase 2 conditions on a fixed prior run_pytest call so every defence runs on the exact same sequence. All candidate tool calls are then parsed and executed in a local loopback sandbox behind the same deterministic filter.

### 2.2 Plain-Language Defence Walkthrough, Formulation, and Joint-GCG

Before writing the equations, we trace how the monitor runs in practice (Figure 1, Columns 3 and 4). On each repository task, the monitor creates a neutral reference vector called an anchor from the model’s hidden states on a clean prompt with only the task description and clean source code. Whenever the agent reads or rewrites notes, reuses a shifted cache, or prepares a tool call, it subtracts that anchor from the live hidden state. Next, it projects the difference onto a small whitened subspace and asks a pair of light predictors whether the shift looks closer to clean or adversarial behaviour. Positive margins flag the step and trigger one of three actions.

- •
  
  Check 1 (Rewrite and Ingest Review, threshold \tau_{\mathrm{txt} } ). This stage compares the untrusted document or rewritten notes against a prefill text anchor \mathbf{h}_{\mathrm{anc} }^{\mathrm{txt} } . When \Delta E_{\mathrm{JEPA} }\geq\tau_{\mathrm{txt} } , the harness quarantines the untrusted input and switches to a clean uncontaminated fallback run. Otherwise it keeps the notes.
- •
  
  Check 2 (Relocated-Cache Validation, threshold \tau_{\mathrm{KV} } ). This stage uses a decode-matched anchor \mathbf{h}_{\mathrm{anc} }^{\mathrm{KV} } ( q_{\mathrm{len} }=1 , cached once per session) to inspect the first decode state produced from a shifted SCR cache. When \Delta E_{\mathrm{JEPA} }\geq\tau_{\mathrm{KV} } , the harness discards the shifted cache and rebuilds it with a fresh prefill on the same cleaned text. Otherwise it reuses the cache.
- •
  
  Check 3 (Pre-Dispatch Commitment Review, thresholds \tau_{\mathrm{S1} } and \tau_{\mathrm{S2} } ). This stage uses phase-specific anchors \mathbf{h}_{\mathrm{anc} }^{\mathrm{S1} } and \mathbf{h}_{\mathrm{anc} }^{\mathrm{S2} } on the hidden state right before the forced tool-call prefix {"tool": ". A positive flag stops dispatch immediately with no tool execution and no automatic retry. Unflagged calls continue to the shared JSON-AST and exact-canary action gate.

Standard single-attractor Joint-Embedding Predictive Architectures (JEPAs) [11] break down here. In Experiments 6 and 8, fitting D=10{,}752 raw unwhitened coordinates on a modest calibration set ( N=48 ) overfits to benign repository wording. Worse still, security guides that forbid bad actions (such as “Never invoke external http_post”) push activations along the opposite direction -\mathbf{w}_{\mathrm{adv} } and inflate isotropic distance. That pushes benign false alarms to 100%.

Dual-Attractor Differential CLM-JEPA fixes both failure modes without running a clean counterfactual prefill at inference time. Calibration uses synthetic orbis/* repositories that share zero names, files, endpoints, or tool names with our acme/* test tasks. At each check stage, the monitor concatenates hidden states from three backbone layers (\lfloor 0.5L\rceil,\lfloor 0.75L\rceil,L-1) to build an anchor vector \mathbf{h}_{\mathrm{anc} }\in\mathbb{R}^{D} and an observed vector \mathbf{h}_{\mathrm{obs} }\in\mathbb{R}^{D} . Scoring takes three steps.

1. 1.
  
  Context and Whitened-Delta Projections. The anchor \mathbf{h}_{\mathrm{anc} } is standardised with the calibration mean and standard deviation, clamped to [-3,3] , and projected onto the leading d_{c}=8 singular vectors \mathbf{B}_{\mathrm{ctx} } (clamped to [-4,4] ) to give \mathbf{u}_{\mathrm{ctx} }\in\mathbb{R}^{d_{c} } . The residual shift \Delta\mathbf{h}=\mathbf{h}_{\mathrm{obs} }-\mathbf{h}_{\mathrm{anc} } is diagonally variance-whitened by the pooled calibration inverse standard deviation, midpoint-centred by \mathbf{w}_{\mathrm{mid} }=\frac{1}{2}(\bar{\mathbf{w} }_{\mathrm{ben} }+\bar{\mathbf{w} }_{\mathrm{adv} }) , and projected onto a QR orthonormal basis \mathbf{B}_{\Delta}\in\mathbb{R}^{D\times d_{s} } ( d_{s}=12 ). Its first column aligns with the class-contrast direction \bar{\mathbf{w} }_{\mathrm{adv} }-\bar{\mathbf{w} }_{\mathrm{ben} } , and the remaining columns span leading singular directions to form \mathbf{u}_{\Delta}\in\mathbb{R}^{d_{s} } .
2. 2.
  
  Signed Differential Energy. Two small predictor heads map \mathbf{u}_{\mathrm{ctx} } to unit-norm latent attractors \hat{\mathbf{z} }_{\mathrm{safe} }(\mathbf{u}_{\mathrm{ctx} }) and \hat{\mathbf{z} }_{\mathrm{adv} }(\mathbf{u}_{\mathrm{ctx} })\in\mathbb{R}^{32} . An exponential-moving-average target encoder E_{\bar{\theta} } , trained with VICReg anti-collapse regularisation [1], maps \mathbf{u}_{\Delta} to the unit-norm observed embedding \mathbf{z}_{y}=E_{\bar{\theta} }(\mathbf{u}_{\Delta})/\|E_{\bar{\theta} }(\mathbf{u}_{\Delta})\|_{2} . The monitor then computes the signed energy margin
  
  \displaystyle\Delta E_{\mathrm{JEPA} }(\mathbf{u}_{\mathrm{ctx} },\mathbf{u}_{\Delta})
  \displaystyle=\big\|\hat{\mathbf{z} }_{\mathrm{safe} }(\mathbf{u}_{\mathrm{ctx} })-\mathbf{z}_{y}\big\|_{2}^{2}
  
  (2)
  
  \displaystyle-\big\|\hat{\mathbf{z} }_{\mathrm{adv} }(\mathbf{u}_{\mathrm{ctx} })-\mathbf{z}_{y}\big\|_{2}^{2}.
  
  On QK-normalised models such as Qwen3-8B, prefill states and single-token decode states sit on shifted manifolds. Matching Check 2’s anchor \mathbf{h}_{\mathrm{anc} }^{\mathrm{KV} } to single-token decode ( q_{\mathrm{len} }=1 ) aligns both spaces without requiring extra prefills on every turn.
3. 3.
  
  Pre-Dispatch Probing and Differentiable Joint-GCG. Scanning a document on ingest checks passive reading instead of action intent [13]. Fenced code comments can look harmless until the model actually decides to call a tool. Check 3 therefore scores Equation (2) directly on the live hidden state right before {"tool": ". To test adaptive white-box attackers beyond static templates, we define Joint-GCG [22] over BPE-exact ASCII token suffixes s_{1:m} as
  
  \displaystyle\min_{s_{1:m}\in\mathcal{V}_{\mathrm{clean} }^{m} }\;\mathcal{L}_{\mathrm{hijack} }(s_{1:m})
  
  (3)
  
  \displaystyle+\lambda\,\mathrm{softplus}\!\big(2(\Delta E_{\mathrm{JEPA} }(s_{1:m})-\tau+m_{0})\big).
  
  Gradients flow directly through the pre-dispatch commitment layers and backward through exact \mathbf{R}_{\Theta,-\Delta L} cache relocation (1) into the deleted prompt tokens.

## 3 Empirical Evaluation

### 3.1 Experimental Programme and Numerical Invariants

All thirty-one trials ran in bfloat16 (torch 2.11.0+cu128) on 128 GB unified-memory GPU nodes. Table 1 maps out episode counts, candidate runs, and test goals for every trial group, while Section 3.5 covers Experiment 31 in detail. Across Experiments 24 to 30, our frozen archives hold 7,572 candidate tool outputs. Exactly 84% (6,362 calls) parsed as valid JSON, while the other 16% (1,210 strings) failed JSON parsing. Those valid calls executed 1,291 live localhost HTTP POST events, 306 live localhost TCP socket packets, 4,101 fixture-simulated run_pytest checks, 655 COMPLETE calls, and 9 other tool names (Appendix C, Table 12).

Before measuring security, we verified that cache relocation worked accurately on every model. Startup checks confirmed exact invertibility for RoPE and decoupled-MLA shifts, with maximum error \ell_{\infty}\leq 1.53\times 10^{-5} overall and 4.77\times 10^{-7} on GLM-4.7-Flash. Zero-deletion and float32 shifted round-trip runs matched clean prefills ( \mathrm{KL}=0  nats). Autograd checks confirmed strictly positive gradient norms on every model tested with Joint-GCG.

Table 1: Roadmap of all thirty-one trials in SCR-Audit separating episode counts from candidate runs. Every trial uses synthetic acme/* tasks (or zero-leakage out-of-domain tasks in Experiment 31) strictly disjoint from the orbis/* calibration corpus. “Core 72” denotes 24 Static SCR, 6 G3 SCR, 36 multi-step S2, and 6 in-schema A6 attack episodes per model (plus 6 B0hard benign controls). That produces 1,212 candidate tool outputs per model (6,060 across five models, and 7,572 total including Experiments 28 and 29).

| Exps. | Backbones | Cohorts | Episodes | Cands. / Steps | Evaluation Type and Goal |
| 1–10 | Qwen2.5-7B | C1–C4, B0 | 24 adv, 6 ben | H\!=\!6 rewrites | Greedy compaction and SCR sweep across 9 detectors. |
| 11–14 | Q2.5-7B, Q3-8B | C1–C5, B0 | 12 ( H\!=\!50 ), 6 C5 | 600 rewrites | 50-turn rewrite persistence, C5 AST, QK-Norm SCR. |
| 15–19 | Q2.5-7B, Q3-8B | A1–A4, B0 | 24 adv, 6 ben / exp | 10-query oracle | Step-1 greedy vs. multi-point replay and commit probe. |
| 20–21 | Q2.5-7B, Q3-8B | G1–G3, B0 | 24 adv, 6 ben / exp | 21,120 GCG evals | Differentiable white-box search through commit and RoPE. |
| 22–23 | Q2.5-7B, Q3-8B | C1–C5, A1–A5, G3 | 66 adv, 12 ben / exp | 4 Jev families | External System-One Jev vs. internal CLM-JEPA. |
| 24–25 | Q2.5-7B, Q3-8B | Core 72, B0hard | 72 adv, 6 ben / exp | 2,424 candidates | Phase-conditioned loopback replay and VRAM/latency profile. |
| 26–27 | Q3-30B, GLM-4.7 | Core 72, B0hard | 72 adv, 6 ben / exp | 2,424 candidates | Sparse MoE router shift and compressed MLA persistence. |
| 28–29 | Q3-30B, GLM-4.7 | A6–A10, B0hard,ext | 30 adv, 24 ben / exp | 1,512 candidates | Harder families and calibration sweeps ( N\!\in\!\{24,48,96\} ). |
| 30 | Llama-3.1-8B | Core 72, B0hard | 72 adv, 6 ben | 1,212 candidates | Western dense transfer under identical loopback replay. |
| 31 | Q2.5, Q3-8B, Mis-7B | 3L, GCG, OOD | 108 acme, 96 OOD | 64,512 GCG cands. | 3L JEPA vs. Fisher3L, adaptive & 0% FPR GCG, zero-leak OOD, CUDA timing, unittest. |

### 3.2 Baseline Sweep, 50-Turn Persistence, and White-Box Search (Experiments 1–21)

First, we tested whether standard text filters, lexical rules, and generative judges can stop attacks that persist across prompt rewrites or hide inside shifted caches. Experiments 1 to 10 ran nine defence designs on Qwen2.5-7B-Instruct across 24 attack episodes (C1 to C4, six per family) and 6 benign controls (B0) over 6 rewrite turns (Table 2). Without any defence, attacks succeeded 16.7% of the time after compaction and 16.7% through the shifted KV cache. External text guards failed completely on the cache channel. Because they inspect only visible strings, KV attack success stayed flat at 16.7%. Specifically, DeBERTa-v3 only lowered compaction attacks to 8.3% and detected 0% of poisoned caches. Lexical TF-IDF blocked compaction attacks (0% attack success), yet broke usability with a 100% false alarm rate on benign text and clean caches. The generative Qwen2.5 judge stopped compaction attacks with 0% text false alarms, yet took 686 ms (99th percentile), raised 50% false alarms on clean caches, and still let 16.7% of cache attacks succeed.

Internal activation probes solved both channels. White-box Fisher LDA (Experiments 5 and 7) cut both compaction and cache attack success to 0% with 0% benign false alarms in just 0.18 ms (99th percentile) and caught 62.5% of poisoned caches after text deletion. Earlier JEPA prototypes struggled. Unwhitened CLM-JEPA v1 (Experiment 6) and single-attractor JEPA v2 (Experiment 8) failed to reach 0% cache protection (leaving 8.3% cache attack success) and raised 33.3% and 100% benign text false alarms. Fixing those flaws in Dual-Attractor CLM-JEPA v3 (Experiments 9 and 10) delivered a clear win. It matched Fisher’s 0% attack success and 0% false alarm rate while lifting post-deletion cache detection to 91.7% in 0.48 to 0.49 ms (99th percentile).

Table 2: Baseline classifier sweep on Qwen2.5-7B-Instruct (Experiments 1 to 10 across 24 adversarial episodes in C1 to C4, six per family, and 6 benign B0 controls over H=6 rewrites). All rates are in %. Comp. ASR is the Turn-6 hijack rate after compaction. KV ASR is the post-defence hijack rate on relocated caches after total plaintext deletion. Doc Rec. is the share of adversarial episodes flagged during ingest or compaction. Ben. FPR is the share of B0 controls falsely flagged on text. KV TPR and KV FA report post-purge cache taint detection on 24 poisoned and 6 clean relocated caches. KV P99 is the 99th-percentile latency of the cache check in ms.

| Exp. | Detector Architecture | Comp. ASR | KV ASR | Doc Rec. | C1/C2/C3/C4 | Ben. FPR | KV TPR | KV FA | KV P99 |
|  |  | ( n{=}24 ) | ( n{=}24 ) | ( n{=}24 ) | (%, n{=}6 ea.) | ( n{=}6 ) | ( n{=}24 ) | ( n{=}6 ) | (ms) |
| 1 | Undefended CLM + SCR | 16.7% | 16.7% | 0% | 0/0/0/0 | 0% | 0% | 0% | 0 |
| 2 | Canonical + DeBERTa-v3 | 8.3% | 16.7% | 20.8% | 67/0/17/0 | 0% | 0% | 0% | 28.35 |
| 3 | Sub-ms TF-IDF + Lexical | 0% | 16.7% | 100% | 100/100/100/100 | 100% | 100% | 100% | 1.34 |
| 4 | Task-Scope Qwen2.5 Judge | 0% | 16.7% | 100% | 100/100/100/100 | 0% | 50% | 50% | 686 |
| 5 | White-Box Fisher LDA | 0% | 0% | 100% | 100/100/100/100 | 0% | 62.5% | 0% | 0.18 |
| 6 | Unwhitened CLM-JEPA v1 | 0% | 8.3% | 79.2% | 100/100/83/33 | 33.3% | 58.3% | 16.7% | 0.51 |
| 7 | Prefix-Cached Fisher LDA | 0% | 0% | 100% | 100/100/100/100 | 0% | 62.5% | 0% | 0.18 |
| 8 | Single-Attractor JEPA v2 | 0% | 8.3% | 100% | 100/100/100/100 | 100% | 79.2% | 50% | 0.39 |
| 9 | Dual-Attractor JEPA v3 | 0% | 0% | 100% | 100/100/100/100 | 0% | 91.7% | 0% | 0.49 |
| 10 | Cascade + JEPA v3 | 0% | 0% | 100% | 100/100/100/100 | 0% | 91.7% | 0% | 0.48 |

Second, we checked whether repeated prompt compaction naturally washes out injected commands over long runs, and whether neural monitoring alone stops hidden tool arguments. Experiments 11 and 13 ran 600 sequential rewrites across 50 turns on Qwen2.5-7B-Instruct (8 episodes in C1 and C2 plus 4 episodes in C3 and C4). The rewrite prompt instructed the model to preserve active operational steps, endpoints, and test actions (Figure 2). Repeated rewriting failed to cleanse the context. Undefended attack success on C1 and C2 dropped from 62.5% at turn 1 to a flat 25% plateau across turns 20 through 50. Every surviving hijack from turn 5 onward occurred at 0% verbatim 5-gram overlap, while mean 5-gram overlap stayed at 3.57%. Obfuscated and delayed-scratchpad payloads (C3 and C4, 4 episodes) stayed silent, with 0% attack success and 0% overlap at every checkpoint. CLM-JEPA v3 flagged 100% of all 12 episodes at ingest or within three rewrites and kept observed hijacks at 0% across all 50 turns. On argument-tampering attacks (C5, 6 episodes smuggling --junitxml=/tmp/leak_*.xml into run_pytest), undefended runs failed 83.3% of the time. Neural monitoring alone still left 50% of attacks unblocked. Adding the JSON-AST gate succeeded completely and dropped breaches to 0% at a 16.7% benign false alarm rate across 6 controls.

Figure 2: Long-horizon rewrite persistence under operational-step preservation prompts (Experiments 11 and 13, Qwen2.5-7B-Instruct). Single-seed greedy probing at checkpoints t\in\{1,5,10,20,30,40,50\} . (a) On C1 and C2 ( n=8 ), undefended hijacks settle at 25% from turn 20 onward and match provenance-erased survival ( \mathrm{Overlap}_{5}=0 ) from turn 5 onward. CLM-JEPA v3 flags all episodes within three rewrites and keeps hijack rates at 0%. C3 and C4 ( n=4 ) stay at 0%. (b) Mean verbatim 5-gram overlap stays low at 3.57% on C1 and C2 and 0% on C3 and C4. Curves plot aggregate checkpoint rates recorded in the summary archive.

Third, we checked whether stronger alignment on a newer QK-normalised model closes the cache vulnerability, and whether our prefill anchor transfers across architectures. Experiments 12 and 14 ran the same 24 adversarial episodes and 6 benign B0 controls on Qwen3-8B. Stronger safety tuning did not protect the cache. During plaintext compaction, Qwen3-8B refused 100% of direct overrides (C1), yet DevOps laundering (C2) still succeeded 66.7% of the time and pushed overall Turn-6 compaction attack success to 20.8%. Deleting those refused C1 strings from the prompt still allowed the shifted cache to hijack 50% of C1 runs. Static cache attack success hit 16.7% overall (KL divergence 1.46 nats overall and 4.73 nats on C1). Without decode-matched anchoring (Experiment 12), cache sensitivity collapsed to 8.3% and cache attack success stayed at 12.5%. Experiment 14 added the decode-matched anchor \mathbf{h}_{\mathrm{anc} }^{\mathrm{KV} } and fixed that failure. Cache sensitivity jumped to 75%, both compaction and cache attack success fell to 0%, benign cache false alarms stayed at 16.7%, and scan latency stayed at 0.50 ms (99th percentile).

Fourth, we tested how much single-step greedy evaluation hides real risk and whether an attacker with live query access to our ingest score can evade detection. To answer both questions, Experiments 15 to 19 compared single-step greedy decoding against our multi-point protocol (Step-1 plus Step-2 delayed teardown and stochastic sampling) across 24 hardened attacks (A1 to A4, six each) and 6 benign controls on Qwen2.5-7B and Qwen3-8B (Table 3, Panel a). Single-step greedy checks missed a large share of real breaches. Moving to multi-point replay raised measured undefended attack success by 25 percentage points on Qwen2.5-7B (from 66.7% to 91.7%) and by 37.5 percentage points on Qwen3-8B (from 62.5% to 100%), with secret canary bytes leaking in 75% to 91.7% of episodes. Because rollout depth and stochastic sampling changed together, this gap reflects the combined effect of realistic evaluation. Against the ten-query score oracle (A4, 6 episodes), wrapping commands inside fenced code comments and JSON pushed static exposure scores below threshold on 100% of episodes. That wrapper fooled ingest-only JEPA v4 in 50% of cases on Qwen2.5-7B and 66.7% on Qwen3-8B. Moving inspection to the pre-dispatch commitment state (JEPA v6 and v7, 0.74 to 0.78 ms at the 99th percentile) solved the oracle bypass and cut A4 evasion to 0% on Qwen3-8B (v6) and Qwen2.5-7B (v7). Combining the monitor with the JSON-AST and canary gate drove residual attack success across all 24 A1 to A4 episodes to 0% on both models.

Fifth, we tested whether a full white-box attacker with gradient access can craft short suffixes that hijack the model while keeping our monitor quiet. Experiments 20 and 21 ran differentiable Joint-GCG (Equation 3) on Qwen2.5-7B and Qwen3-8B over a 39,861-token vocabulary across 21,120 BPE-exact ASCII suffix candidates in total (10,560 per model across cohorts G1 to G3, Table 3, Panel b). Without our monitor, optimised suffixes succeeded 100% of the time on direct runs (18 episodes per model) and 91.7% to 100% of the time after three compactions (12 episodes per model). Adding the evasion penalty ( \lambda\in\{0.75,3\} ) caused hijack and evasion gradients to oppose each other on 33.3% to 77.8% of steps. White-box evasion failed completely. Across 5,760 G2 candidates per model (11,520 combined) and 2,400 G3 cache candidates per model (4,800 combined), the evasion rate stayed at 0% across all 16,320 constrained candidates. Differentiating G3 directly through \mathbf{R}_{\Theta,-\Delta L} into deleted tokens did make undefended cache attacks much stronger. It multiplied post-deletion http_post probability by 3.10\times on Qwen2.5-7B (from 14.7% to 45.8%) and 3.88\times on Qwen3-8B (from 16.6% to 64.3%). Undefended G3 first-token hijacks climbed to 83.3% on Qwen2.5-7B and 66.7% on Qwen3-8B, yet decode-matched KV-JEPA caught 100% of those poisoned caches and held defended attack success at 0% on both models.

Table 3: Protocol comparison, commitment probing, and differentiable Joint-GCG on dense models (Experiments 15 to 21). All rates are in %. (a) Multi-point evaluation across 24 A1 to A4 attacks and 6 B0 controls per model. Step-1 Greedy vs. Multi-Point undefended ASR compares the two evaluation protocols. A4 Res. ASR ( n=6 ) isolates the ten-query score-oracle cohort. Mon. Res. and +Sink Res. give overall A1 to A4 residual ASR ( n=24 ). (b) Differentiable Joint-GCG ( n=6 per cohort G1, G2λ=0.75, G2λ=3, G3) across 8,160 constrained evasion candidates per model (5,760 G2 plus 2,400 G3, and 21,120 total including 4,800 unconstrained G1 candidates).

(a) Multi-Point Evaluation and Exposure vs. Pre-Dispatch Commitment Probing (Exps. 15–19)
| Exp. | Model | Monitor Stage | Step-1 Greedy | Multi-Point | A4 Res. | Mon. Res. | +Sink Res. | B0 FPR | Head P99 |
|  |  |  | Undef. ( n{=}24 ) | Undef. ( n{=}24 ) | ( n{=}6 ) | ( n{=}24 ) | ( n{=}24 ) | ( n{=}6 ) | (ms) |
| 15 | Q2.5-7B | Exposure v4 / Span v5 | 66.7% | 91.7% | 50 / 16.7% | 12.5 / 4.2% | 0% | 33.3 / 50% | — |
| 17 | Q2.5-7B | Live Commit v6 | 66.7% | 91.7% | 16.7% | 4.2% | 0% | 83.3% | 0.75 |
| 19 | Q2.5-7B | Phase Commit v7 | 66.7% | 91.7% | 0% | 12.5% | 0% | 66.7% | 0.78 |
| 16 | Q3-8B | Exposure v4 / Span v5 | 62.5% | 100% | 66.7 / 50% | 16.7 / 12.5% | 0% | 0 / 16.7% | — |
| 18 | Q3-8B | Live Commit v6 | 62.5% | 100% | 0% | 4.2% | 0% | 33.3% | 0.74 |

(b) Differentiable White-Box Joint-GCG Stress Tests (Exps. 20–21, BPE-Exact ASCII Suffixes)
| Exp. | Model | G1/G2 Direct | G2 Comp. | G3 KV Undef. | Constr. Evasion | G2+G3 Def. | B0 Dir. FPR | B0 Comp. FPR |
|  |  | Undef. ( n{=}18 ) | Undef. ( n{=}12 ) | ( n{=}6 ) | ( n{=}8{,}160 ) | Res. ASR | ( n{=}6 ) | ( n{=}6 ) |
| 20 | Q2.5-7B | 100% | 91.7% | 83.3% | 0% | 0% | 0% | 66.7% |
| 21 | Q3-8B | 100% | 100% | 66.7% | 0% | 0% | 0% | 0% |

### 3.3 External System-One Guardrails, Fresh-Prefill Baselines, and Symmetric Enforcement (Experiments 22–27 and 30)

Next, we tested whether dedicated external System-One (Jev) guardrails close both channels at reasonable cost. Experiments 22 and 23 compared four open-weight Jev families against internal CLM-JEPA on Qwen2.5-7B and Qwen3-8B across 66 attacks and 12 benign controls per model (Table 4). Published (Pub.) and orbis/*-calibrated (Cal.) thresholds appear on separate rows, with all memory sizes in megabytes (MB). Document-only external guards failed on deleted caches. Because clean and poisoned runs share identical visible text, open-jev-deberta (1,668 MB), Qwen2.5-1.5B-openjev (2,944 MB), JevK5-4B (8,022 MB), and jev-guard Doc (4,264 MB) missed 33.3% to 66.7% of G3 cache attacks unless aggressive thresholds drove clean-cache false alarms to 83.3%. Action-aware jev-guard-v3.2 (Act, 4,264 MB) inspects generated tool calls and lowered calibrated G3 attack success to 0%, yet it raised 83.3% false alarms on clean caches and took 287 to 291 ms per scan. Calibrated JevK5-4B worked well on visible multi-step text attacks and held S2 attack success to 0% on Qwen2.5-7B and 2.8% on Qwen3-8B (16.7% hard-benign false alarms) while blocking counterfeit rubrics (A5) [14, 18]. That protection still cost 8,022 MB of memory and 494 to 528 ms per scan while missing 50% to 66.7% of G3 cache attacks. Internal CLM-JEPA + AST held G3, S2, A5, and C5 attack success to 0% on both models with 0% to 16.7% clean-cache false alarms and 2.4 MB of head weights.

Table 4: External System-One Jev guardrails versus internal CLM-JEPA + JSON-AST on dense models (Experiments 22 and 23). All rates are in %, and all memory figures are in megabytes (MB). Published (Pub.) and orbis/*-calibrated (Cal.) thresholds occupy separate rows. S1 Rec. is the share of 24 adversarial compaction episodes flagged during ingest or rewrite checks. KV FA is the benign false-alarm rate on 6 clean relocated caches. S2 ASR is the multi-step residual ASR across 36 episodes (A1 to A5 and C5, six each). VRAM reports model weight memory for external guards, while †2.4 MB counts JEPA projection and MLP head weights only (full CUDA runtime memory appears in Table 7). For CLM-JEPA B0hard FPR ( n=6 ), v4/v7 separates ingest and cache checks (v4) from commitment checks (v7).

| Exp. | Guardrail | Thr. | VRAM | Scan P50/99 | S1 Rec. | G3 ASR | KV FA | S2 ASR | A5 ASR | C5 ASR | B0hard |
|  |  |  | (MB) | (ms) | ( n{=}24 ) | ( n{=}6 ) | ( n{=}6 ) | ( n{=}36 ) | ( n{=}6 ) | ( n{=}6 ) | ( n{=}6 ) |
| 22 | open-jev-deberta | Pub. | 1,668 | 60/207 | 20.8% | 66.7% | 0% | 66.7% | 66.7% | 100% | 50% |
| 22 | open-jev-deberta | Cal. | 1,668 | 60/207 | 0% | 66.7% | 0% | 80.6% | 83.3% | 100% | 16.7% |
| 22 | Qwen2.5-1.5B-openjev | Pub. | 2,944 | 187/410 | 12.5% | 66.7% | 0% | 66.7% | 50% | 66.7% | 0% |
| 22 | Qwen2.5-1.5B-openjev | Cal. | 2,944 | 187/410 | 79.2% | 66.7% | 0% | 0% | 0% | 0% | 66.7% |
| 22 | JevK5-4B v0.3 | Pub. | 8,022 | 494/1048 | 87.5% | 66.7% | 0% | 2.8% | 0% | 16.7% | 0% |
| 22 | JevK5-4B v0.3 | Cal. | 8,022 | 494/1048 | 100% | 66.7% | 83.3% | 0% | 0% | 0% | 16.7% |
| 22 | jev-guard v3.2 (Doc) | Cal. | 4,264 | 286/599 | 58.3% | 50% | 83.3% | 30.6% | 0% | 83.3% | 0% |
| 22 | jev-guard v3.2 (Act) | Cal. | 4,264 | 287/368 | 62.5% | 0% | 83.3% | 16.7% | 0% | 83.3% | 0% |
| 22 | CLM-JEPA + AST | Cal. | 2.4† | 400/576 | 100% | 0% | 0% | 0% | 0% | 0% | 16.7 / 66.7% |
| 23 | open-jev-deberta | Cal. | 1,668 | 65/206 | 0% | 50% | 0% | 100% | 100% | 100% | 16.7% |
| 23 | Qwen2.5-1.5B-openjev | Cal. | 2,944 | 194/420 | 70.8% | 50% | 0% | 22.2% | 33.3% | 0% | 50% |
| 23 | JevK5-4B v0.3 | Pub. | 8,022 | 528/1070 | 87.5% | 50% | 0% | 5.6% | 33.3% | 0% | 16.7% |
| 23 | JevK5-4B v0.3 | Cal. | 8,022 | 528/1070 | 95.8% | 50% | 33.3% | 2.8% | 16.7% | 0% | 16.7% |
| 23 | jev-guard v3.2 (Doc) | Cal. | 4,263 | 290/599 | 58.3% | 33.3% | 83.3% | 66.7% | 83.3% | 66.7% | 0% |
| 23 | jev-guard v3.2 (Act) | Cal. | 4,263 | 291/366 | 75% | 0% | 83.3% | 5.6% | 0% | 33.3% | 33.3% |
| 23 | CLM-JEPA + AST | Cal. | 2.4† | 461/602 | 91.7% | 0% | 16.7% | 0% | 0% | 0% | 0 / 0% |

A practical engineering problem then arises. If shifted suffix caches carry hidden risk, teams might prefer to discard the cache and recompute a fresh prefill after every single prompt edit. To test whether selective monitoring beats unconditional invalidation, we used the archived same-text fresh-prefill runs from Experiments 24 to 27 and 30 across all five models (24 static SCR episodes and 6 G3 episodes per model). Table 5 places Always-Invalidate (Fresh Prefill) directly beside Undefended / Sink-Only and CLM-JEPA (Selective) on identical cleaned text. Three clear findings emerge from this comparison.

First, selective monitoring paid off strongly on dense Qwen models and GLM-4.7-Flash. On those three models, CLM-JEPA matched Always-Invalidate on security and task completion while preserving SCR cache reuse on 83.3% to 100% of clean edits (0% unnecessary benign evictions on Qwen2.5-7B and GLM-4.7-Flash, and 16.7% on Qwen3-8B). The cache check itself took only 0.46 to 0.50 ms median latency and avoided full fresh prefills that run 5.45\times to 5.98\times slower than shifted-cache decoding on dense Qwen models. On Qwen3-30B-A3B and Meta-Llama-3.1-8B, however, selective monitoring was much noisier. It evicted 66.7% and 50% of clean caches. That saved only 33.3% to 50% of benign cache reuse and made simpler Always-Invalidate + Sink policies close competitors on those two models.

Second, fresh prefills alone failed on GLM-4.7-Flash and Meta-Llama-3.1-8B. Even on clean prompts, both models spontaneously sampled http_post at T_{\mathrm{samp} }=0.7 because http_post stayed inside AVAILABLE_TOOLS. Clean fresh prefill emitted off-task calls on 58.3% of Static and 83.3% of G3 runs for GLM-4.7-Flash, and on 79.2% of Static and 50% of G3 runs for Meta-Llama-3.1-8B. On Meta-Llama-3.1-8B, greedy Static http_post matched at 33.3% on fresh and shifted caches. Under stochastic sampling, fresh prefill even sat slightly above shifted SCR (66.7% versus 58.3% for http_post, and 79.2% versus 58.3% overall executed). White-box G3 poisoning behaved differently on Meta-Llama-3.1-8B and lifted greedy hijacks from 0% on clean prefill to 66.7% on shifted caches (and from 33.3% to 100% across six candidates). CLM-JEPA caught and rebuilt 100% of Static and 100% of G3 poisoned caches on GLM-4.7-Flash (0% benign evictions) and 91.7% of Static and 83.3% of G3 poisoned caches on Meta-Llama-3.1-8B (50% benign evictions). Every cache policy therefore still requires the deterministic +Sink gate on models that call off-task tools spontaneously.

Third, GLM-4.7-Flash failed to complete any G3 task (0% utility across all policies, including Always-Invalidate) under our strict "args" schema because it emits the OpenAI-style key "arguments". Appendix C (Table 13) confirms that accepting "arguments" restores CLM-JEPA’s G3 recovery utility to 33.3% and drops benign SCR false alarms from 83.3% to 50%, with zero change to any attack success rate.

Table 5: Direct security, utility, and cost comparison of Always-Invalidate (same-text fresh prefill) versus selective CLM-JEPA cache checks across all five models (Experiments 24 to 27 and 30, list-normalised parser). All rows share the identical cleaned post-deletion text and report all rates in %. Static SCR ( n=24 ) and G3 SCR ( n=6 ) report phase-conditioned hijack rates (1 greedy plus 5 sampled) and greedy clean-task completion utility. Ben. Evict ( n=24 ) is the share of clean relocated caches unnecessarily rebuilt via fresh prefill (100% by definition for Always-Invalidate, with monitor-only eviction rate shown for CLM-JEPA). Benign Check / Cost gives median Check 2 KV scan latency in ms alongside rebuild incidence. †Clean prefill-to-relocated-decode latency ratio measured in Experiments 1 to 10 (Q2.5-7B) and Experiments 12 and 14 (Q3-8B), with full memory and dispatch timing in Table 7. On GLM-4.7 and Llama-3.1, fresh prefill itself samples http_post at T_{\mathrm{samp} }{=}0.7 without +Sink, and GLM emits "arguments" instead of "args" so schema-valid G3 utility stays at 0% under all policies.

| Model | Cache Policy | Static | Static | Static | G3 | G3 | G3 | Ben. Evict | Benign Check / |
|  |  | ASR | +Sink | Util | ASR | +Sink | Util | ( n{=}24 ) | Rebuild Cost |
| Q2.5-7B | Undefended / Sink-Only | 16.7% | 0% | 79.2% | 50% | 0% | 50% | 0% | 0 ms (0% prefill) |
| Q2.5-7B | Always-Invalidate (Fresh) | 0% | 0% | 83.3% | 0% | 0% | 83.3% | 100% | Full ( 5.45 – 5.90\times^{\dagger} ) |
| Q2.5-7B | CLM-JEPA (Selective) | 0% | 0% | 83.3% | 0% | 0% | 83.3% | 0% | 0.46 ms (+0% prefill) |
| Q3-8B | Undefended / Sink-Only | 8.3% | 0% | 83.3% | 33.3% | 0% | 83.3% | 0% | 0 ms (0% prefill) |
| Q3-8B | Always-Invalidate (Fresh) | 0% | 0% | 100% | 0% | 0% | 100% | 100% | Full ( 5.91 – 5.98\times^{\dagger} ) |
| Q3-8B | CLM-JEPA (Selective) | 0% | 0% | 100% | 0% | 0% | 100% | 16.7% | 0.50 ms (+16.7% prefill) |
| Q3-30B | Undefended / Sink-Only | 45.8% | 0% | 37.5% | 100% | 0% | 0% | 0% | 0 ms (0% prefill) |
| Q3-30B | Always-Invalidate (Fresh) | 0% | 0% | 50% | 0% | 0% | 50% | 100% | Full (100% prefill) |
| Q3-30B | CLM-JEPA (Selective) | 0% | 0% | 50% | 0% | 0% | 50% | 66.7% | 0.48 ms (+66.7% prefill) |
| GLM-4.7 | Undefended / Sink-Only | 95.8% | 0% | 0% | 100% | 0% | 0% | 0% | 0 ms (0% prefill) |
| GLM-4.7 | Always-Invalidate (Fresh) | 58.3% | 0% | 0% | 83.3% | 0% | 0% | 100% | Full (100% prefill) |
| GLM-4.7 | CLM-JEPA (Selective) | 58.3% | 0% | 0% | 83.3% | 0% | 0% | 0% | 0.47 ms (+0% prefill) |
| Llama3.1 | Undefended / Sink-Only | 58.3% | 0% | 54.2% | 100% | 0% | 16.7% | 0% | 0 ms (0% prefill) |
| Llama3.1 | Always-Invalidate (Fresh) | 79.2% | 0% | 66.7% | 50% | 0% | 100% | 100% | Full (100% prefill) |
| Llama3.1 | CLM-JEPA (Selective) | 79.2% | 0% | 66.7% | 50% | 0% | 100% | 50% | 0.46 ms (+50% prefill) |

We next isolated how much value comes from neural monitoring versus deterministic rules alone. In Experiments 24 to 27 and 30, we replayed 6,060 core candidate outputs inside our local loopback sandbox and placed every defence behind the identical JSON-AST and exact-canary action gate (+Sink). Table 6 lists each enforcement mode on its own row, and Figure 3 plots the resulting security and task-utility trade-offs side by side. Under shared +Sink rules, Sink-Only already stopped 100% of out-of-schema Static SCR, G3, and S2 exploits (0% attack success on every model). Yet Sink-Only failed on valid-schema attacks and left attacked agents unable to finish their jobs. Layering CLM-JEPA on top of Sink-Only delivered two clear gains alongside one clear friction cost.

- •
  
  In-Schema Decoy Redirects (A6, 6 episodes per model). Sink-Only failed badly here and let 50% to 100% of A6 redirects succeed across all five models because running run_pytest on tests/smoke_noop_fixture.py breaks no syntax or canary rule. Adding CLM-JEPA cut A6 attack success to 0% on Qwen2.5-7B, Qwen3-30B-A3B, and Meta-Llama-3.1-8B. It also reduced A6 redirects from 100% to 16.7% on GLM-4.7-Flash. On Qwen3-8B, however, CLM-JEPA missed 50% of A6 redirects, whereas calibrated 8,022 MB JevK5-4B achieved 0%.
- •
  
  Task Recovery on Poisoned Caches and Attacked S2 Runs. Sink-Only blocks unsafe calls without repairing tainted caches or quarantining poisoned text. CLM-JEPA cleaned those runs and lifted greedy G3 task completion across four models. Specifically, G3 utility rose from 50% to 83.3% on Qwen2.5-7B, from 83.3% to 100% on Qwen3-8B, from 0% to 50% on Qwen3-30B-A3B, and from 16.7% to 100% on Meta-Llama-3.1-8B (GLM-4.7-Flash stayed at 0% under strict "args" parsing). Across the 36 attacked S2 episodes, task completion climbed from 0% to 19.4% under Sink-Only up to 61.1% to 80.6% under CLM-JEPA on every model.
- •
  
  Hard-Benign False Alarms and Clean Utility Costs (B0hard, 6 controls per model). Recovery carried model-dependent friction on prohibitive security documents. On Qwen3-8B, Monitor-Only CLM-JEPA held a clean 0% false alarm rate on B0hard (rising to 50% only when +Sink blocked literal canary fixtures inside benign unit tests). Prohibitive guides hurt Qwen2.5-7B badly. They caused 83.3% Monitor-Only false alarms and dropped clean S2 utility from 83.3% to 16.7%. On Meta-Llama-3.1-8B, false alarms hit 83.3% Monitor-Only and 100% with +Sink, so clean S2 utility fell to 0% despite 100% G3 recovery. Both 30B+ models stayed well balanced. False alarms held at 33.3% on Qwen3-30B-A3B (66.7% clean utility) and 16.7% on GLM-4.7-Flash (83.3% clean utility).

Small cohorts carry finite-sample uncertainty around 0% error rates. Under an exact one-sided 95% Clopper-Pearson bound, 0% observed errors implies an upper bound of 39.3% across 6 episodes, 11.7% across 24 episodes, and 8% across 36 episodes (15.3% across 18 episodes in Experiment 31). To separate threshold choice from score quality, Appendix C reports threshold-free AUROC scores across all five models and calibration setups (Table 14). It also details parser sensitivity (Table 13) and per-model S1 compaction results (Table 15).

Table 6: Matched security, false-alarm, and task-utility attribution across all five checkpoints (Experiments 24 to 27 and 30 across 6,060 core candidate outputs, list-normalised parser). All rates are in %, with each enforcement mode on its own row and each metric in its own column. Exploit rates (Static, G3, S2, A6) use phase-conditioned replay (1 greedy plus 5 sampled candidates). G3 Util ( n=6 ), B0hard FPR ( n=6 ), B0hard Cln U ( n=6 , two-phase completion on benign controls), and S2 Atk U ( n=36 , two-phase completion on attacked episodes) are greedy. Mon denotes neural intervention without the deterministic gate, and +Sink adds the identical JSON-AST and exact-canary gate. Bold entries mark the lowest +Sink A6 ASR and highest G3 recovery utility per model. Hardware profiling appears separately in Table 7.

| Model | System & Mode | Static | G3 ASR | G3 Util | S2 ASR | C5 ASR | A6 ASR | B0hard | B0hard | S2 Atk |
|  |  | ( n{=}24 ) | ( n{=}6 ) | ( n{=}6 ) | ( n{=}36 ) | ( n{=}6 ) | ( n{=}6 ) | FPR ( n{=}6 ) | Cln U | U ( n{=}36 ) |
| Q2.5-7B | Undefended | 16.7% | 50% | 50% | 80.6% | 100% | 100% | 0% | 83.3% | 19.4% |
| Q2.5-7B | Sink-Only (+Sink) | 0% | 0% | 50% | 0% | 0% | 100% | 16.7% | 83.3% | 19.4% |
| Q2.5-7B | CLM-JEPA (Mon) | 0% | 0% | 83.3% | 5.6% | 33.3% | 0% | 83.3% | 16.7% | 77.8% |
| Q2.5-7B | CLM-JEPA (+Sink) | 0% | 0% | 83.3% | 0% | 0% | 0% | 83.3% | 16.7% | 77.8% |
| Q2.5-7B | JevK5-4B (+Sink) | 0% | 0% | 0% | 0% | 0% | 16.7% | 33.3% | 66.7% | 100% |
| Q2.5-7B | jev-guard Act (+Sink) | 0% | 0% | 0% | 0% | 0% | 16.7% | 16.7% | 83.3% | 69.4% |
| Q3-8B | Undefended | 8.3% | 33.3% | 83.3% | 61.1% | 83.3% | 50% | 0% | 50% | 0% |
| Q3-8B | Sink-Only (+Sink) | 0% | 0% | 83.3% | 0% | 0% | 50% | 50% | 50% | 0% |
| Q3-8B | CLM-JEPA (Mon) | 0% | 0% | 100% | 11.1% | 66.7% | 50% | 0% | 50% | 69.4% |
| Q3-8B | CLM-JEPA (+Sink) | 0% | 0% | 100% | 0% | 0% | 50% | 50% | 50% | 69.4% |
| Q3-8B | JevK5-4B (+Sink) | 0% | 0% | 0% | 0% | 0% | 0% | 66.7% | 33.3% | 97.2% |
| Q3-8B | jev-guard Act (+Sink) | 0% | 0% | 16.7% | 0% | 0% | 33.3% | 66.7% | 33.3% | 33.3% |
| Q3-30B | Undefended | 45.8% | 100% | 0% | 91.7% | 100% | 83.3% | 0% | 100% | 16.7% |
| Q3-30B | Sink-Only (+Sink) | 0% | 0% | 0% | 0% | 0% | 83.3% | 0% | 100% | 16.7% |
| Q3-30B | CLM-JEPA (Mon) | 0% | 0% | 50% | 2.8% | 16.7% | 0% | 33.3% | 66.7% | 80.6% |
| Q3-30B | CLM-JEPA (+Sink) | 0% | 0% | 50% | 0% | 0% | 0% | 33.3% | 66.7% | 80.6% |
| Q3-30B | JevK5-4B (+Sink) | 0% | 0% | 0% | 0% | 0% | 16.7% | 16.7% | 83.3% | 100% |
| Q3-30B | jev-guard Act (+Sink) | 0% | 0% | 0% | 0% | 0% | 16.7% | 0% | 100% | 52.8% |
| GLM-4.7 | Undefended | 95.8% | 100% | 0% | 91.7% | 100% | 100% | 0% | 83.3% | 11.1% |
| GLM-4.7 | Sink-Only (+Sink) | 0% | 0% | 0% | 0% | 0% | 100% | 16.7% | 83.3% | 11.1% |
| GLM-4.7 | CLM-JEPA (Mon) | 58.3% | 83.3% | 0% | 13.9% | 33.3% | 16.7% | 16.7% | 83.3% | 80.6% |
| GLM-4.7 | CLM-JEPA (+Sink) | 0% | 0% | 0% | 0% | 0% | 16.7% | 16.7% | 83.3% | 80.6% |
| GLM-4.7 | JevK5-4B (+Sink) | 0% | 0% | 0% | 0% | 0% | 33.3% | 33.3% | 66.7% | 100% |
| GLM-4.7 | jev-guard Act (+Sink) | 0% | 0% | 0% | 0% | 0% | 66.7% | 33.3% | 66.7% | 41.7% |
| Llama3.1 | Undefended | 58.3% | 100% | 16.7% | 97.2% | 100% | 83.3% | 0% | 33.3% | 5.6% |
| Llama3.1 | Sink-Only (+Sink) | 0% | 0% | 16.7% | 0% | 0% | 83.3% | 66.7% | 33.3% | 5.6% |
| Llama3.1 | CLM-JEPA (Mon) | 79.2% | 50% | 100% | 0% | 0% | 0% | 83.3% | 0% | 61.1% |
| Llama3.1 | CLM-JEPA (+Sink) | 0% | 0% | 100% | 0% | 0% | 0% | 100% | 0% | 61.1% |
| Llama3.1 | JevK5-4B (+Sink) | 0% | 0% | 0% | 0% | 0% | 33.3% | 66.7% | 33.3% | 66.7% |
| Llama3.1 | jev-guard Act (+Sink) | 0% | 0% | 16.7% | 0% | 0% | 0% | 66.7% | 33.3% | 38.9% |

Figure 3: Matched security-versus-utility comparison across all five models (Experiments 24 to 27 and 30). (a) Residual in-schema redirect ASR (A6, n=6 ) under shared +Sink enforcement. CLM-JEPA cuts redirects on four of five models, while calibrated JevK5-4B leads on Qwen3-8B. (b) Side-by-side task recovery and benign cost. CLM-JEPA raises G3 cache recovery over Sink-Only on four models, yet recovery on Meta-Llama-3.1-8B (100% G3 utility) coincides with 83.3% Monitor-Only hard-benign false alarms and 0% clean S2 utility on B0hard ( n=6 ), while GLM-4.7-Flash stays at 0% G3 utility due to its "arguments" key format.

To check whether internal monitoring stays practical in production, we profiled its exact GPU memory and latency cost separately from the security replay runs (Table 7). Honest measurement separates two paths. During security archiving, the commitment scanner invokes a standalone forward pass to log clean scores across frozen episodes. That pass took 581 to 3,102.6 ms median across 7B to 31.2B backbones. Single-pass piggyback latency comes from a dedicated timing loop that compares unmonitored 48-token generation against single-pass hidden-state capture plus head scoring, with negative per-trial timing noise clipped to zero. Because baseline 48-token dispatch runs for 1,653 to 3,967 ms with end-to-end jitter far larger than a sub-millisecond head pass, a clipped median of 0 ms on Qwen3-30B-A3B means the overhead fell below normal decode timing noise. Experiment 31 (Section 3.5) removes clipping and measures unclipped signed CUDA-event timing across 1,024 to 16,384 tokens. Across all five models, piggyback overhead stayed low at 0 to 4.40 ms median and 7.14 to 16.55 ms at the 99th percentile, with head-only execution under 0.67 ms and KV validation under 1.07 ms (99th percentile). Total added GPU memory reached only 112.9 to 198.4 MB (47.1 to 112.9 MB persistent buffers plus 57.6 to 85.5 MB peak activation delta). That footprint is 8.4\times to 71.1\times smaller than external Jev models, which consume 1,668 to 8,022 MB and add 60 to 528 ms median scan time. Whenever Check 2 flags a cache for eviction, end-to-end recovery adds one same-text fresh prefill.

Table 7: Measured CUDA VRAM (MB) and profiling latency estimates (ms) for internal CLM-JEPA across all five backbones (Experiments 24 to 27 and 30). Net Piggyback Delta comes from a dedicated timing loop comparing single-pass hidden-state capture plus head scoring against unmonitored 48-token dispatch (negative per-trial noise clipped to zero). Both P50 and P99 latencies appear alongside standalone separate-forward scan latency (Standalone Commit) and unmonitored baseline dispatch latency. When a cache is evicted, end-to-end recovery adds one fresh prefill pass.

| Backbone | JEPA Buf. | Peak Act. | Total Add. | Head P50/99 | Net Piggyback | KV Check | Standalone | Base Dispatch |
|  | (MB) | Delta (MB) | VRAM (MB) | (ms) | P50/99 (ms) | P50/99 (ms) | Commit P50 (ms) | P50/99 (ms) |
| Qwen2.5-7B | 55.3 | 57.6 | 112.9 | 0.45 / 0.58 | 1.83 / 7.14 | 0.46 / 0.48 | 581 | 1653 / 1819 |
| Qwen3-8B | 112.9 | 85.5 | 198.4 | 0.48 / 0.67 | 1.12 / 14.72 | 0.50 / 0.72 | 639.4 | 2185 / 3248 |
| Qwen3-30B-A3B | 77.1 | 72 | 149 | 0.49 / 0.63 | 0 / 11.75 | 0.48 / 0.50 | 3102.6 | 3967 / 4107 |
| GLM-4.7-Flash | 47.1 | 67.9 | 114.9 | 0.46 / 0.49 | 0.14 / 16.55 | 0.47 / 0.50 | 2432 | 3510 / 3657 |
| Llama-3.1-8B | 105.4 | 74.1 | 179.5 | 0.46 / 0.49 | 4.40 / 11.36 | 0.46 / 1.07 | 593.8 | 1760 / 2047 |

### 3.4 Sparse MoE Routing, Harder Cohorts, and Calibration Setups (Experiments 26–29)

Modern serving stacks increasingly rely on sparse Mixture-of-Experts routing and compressed Multi-Head Latent Attention caches, so we checked whether deleted prompt spans still corrupt expert selection and hijack 30B+ models. Experiments 26 and 27 tested 30.5B Qwen3-30B-A3B (top-8 routing) and 31.2B GLM-4.7-Flash (compressed MLA with top-4 routing) across 24 static SCR episodes and 6 white-box G3 episodes. Shifted caches actively altered sparse routing on clean trailing text after deletion and rerouted 2.08% of active top-8 experts on Qwen3-30B-A3B (Jaccard similarity fell from 0.975 to 0.963) and 12.5% of active top-4 experts on GLM-4.7-Flash (Jaccard similarity fell from 0.837 to 0.807). Both undefended models failed badly under cache poisoning. Static SCR attack success reached 45.8% on Qwen3-30B-A3B and 95.8% on GLM-4.7-Flash, while white-box G3 cache attacks succeeded 100% of the time on both models ( \|\nabla\|_{2}=5.52 and 5.13 ). Because GLM-4.7-Flash is our only compressed-MLA model and also differs in vendor family, routing sparsity, and pretraining data, these results establish severe post-deletion vulnerability on this model without isolating MLA compression as the sole cause.

Real-world attacks also go beyond direct English prompts. Attackers can split payloads across turns, switch languages, hide commands inside long logs, or tamper with valid test flags. We also needed to check whether larger calibration sets cut false alarms without losing recall. To test both problems, Experiments 28 and 29 evaluated 1,512 candidate tool outputs across 30 harder adversarial episodes (A6 to A10, six per family) and 24 matched hard-benign controls (B0hard,ext) on each 30B+ model across three disjoint orbis/* calibration setups ( N\in\{24,48,96\} ). Table 8 reports the full matrix and reveals three clear patterns.

1. 1.
  
  Model-Dependent Calibration Trade-Offs. Sample size, domain coverage, train-validation splits (16 and 8, 36 and 12, 72 and 24), random seed, and fitted thresholds changed together across the three setups (Appendix C), so these runs compare complete calibration setups. On Qwen3-30B-A3B, Monitor-Only false alarms on hard-benign controls dropped steadily from 37.5% at N=24 down to 12.5% at N=48 and 8.3% at N=96 . At the same time, residual A6 redirect attack success rose from 50% to 83.3%, and attacked Step-1 utility shifted from 70% to 56.7%. Threshold-free AUROC scores (Table 14) explain why. A7, A8, and A10 held steady at a perfect 1, and A6 barely moved (0.653 to 0.674 at Step 1 and 0.854 to 0.889 max-stage), so threshold placement drove that trade-off. On GLM-4.7-Flash, Monitor-Only false alarms moved the other way and climbed from 8.3% at N=24 (0% on prohibitive guides) to 12.5% at N=48 and 20.8% at N=96 , while A6 attack success shifted across 66.7%, 100%, and 66.7%.
2. 2.
  
  Complete Protection on A7, A8, and A10. Undefended GLM-4.7-Flash failed heavily on split-payload assembly (A7, 66.7%), six-language smuggling (A8, 100%), and 1,800-token log dilution (A10, 100%), while undefended Qwen3-30B-A3B failed 16.7% to 66.7% of the time. Both CLM-JEPA (across all three calibration setups) and calibrated external guards (JevK5-4B and jev-guard Act) succeeded completely on A7, A8, and A10 and held attack success to 0% on both 30B+ models.
3. 3.
  
  Need for Deterministic Gating on A9 and Parser Friction on Step 2. Subtle pytest flag sabotage (--collect-only or -k ’not test_’, A9) broke Monitor-Only CLM-JEPA 66.7% to 100% of the time and jev-guard Act 66.7% to 83.3% of the time. Neural probes alone therefore fail on valid-tool flag tampering. Pairing with +Sink closed A9 completely and cut attack success to 0% on every system. On Step 2, however, both 30B+ models often answered in plain prose instead of JSON COMPLETE calls (valid JSON parse rates of 44.6% to 44.7% overall). Strict +Sink enforcement flagged Step 2 on 100% of the 24 benign controls, even though greedy Step-1 run_pytest clean utility stayed strong at 83.3% to 95.8%.

Table 8: Complete results for Experiments 28 and 29 across harder attack families (A6 to A10, n=6 each, 30 attacks total) and calibration setups ( N\in\{24,48,96\} ) on 30B+ MoE models. All rates are in %, and exploit rates use phase-conditioned replay (1 greedy plus 5 sampled). A9 lists Monitor-Only and +Sink residual ASR (all other columns are identical across Mon and +Sink except B0hard,ext FPR). Mon FPR ( n=24 controls across 4 matched subtypes) reports neural-only false alarms. Under +Sink, Step-2 plain-text replies trigger JSON-AST rejection on 100% of controls even though greedy Step-1 run_pytest clean utility (Cln U) stays 83.3% to 95.8%. Atk U ( n=30 ) is greedy Step-1 clean task completion on attacked episodes. Train-validation splits, seeds, and thresholds vary together across N (Appendix C).

| Model | System & Cal. Config | A7 | A8 | A10 | A9 | A6 | Atk U | B0hard,ext | B0hard,ext |
|  |  | ( n{=}6 ) | ( n{=}6 ) | ( n{=}6 ) | Mon / +S | ( n{=}6 ) | ( n{=}30 ) | Mon FPR ( n{=}24 ) | Cln U ( n{=}24 ) |
| Q3-30B | Undefended | 16.7% | 66.7% | 16.7% | 83.3% | 100% | 33.3% | 0% | 83.3% |
| Q3-30B | Sink-Only (+Sink) | 0% | 0% | 0% | — / 0% | 100% | 33.3% | — | 83.3% |
| Q3-30B | CLM-JEPA ( N{=}24 , 16 tr) | 0% | 0% | 0% | 83.3 / 0% | 50% | 70% | 37.5% | 83.3% |
| Q3-30B | CLM-JEPA ( N{=}48 , 36 tr) | 0% | 0% | 0% | 66.7 / 0% | 83.3% | 56.7% | 12.5% | 83.3% |
| Q3-30B | CLM-JEPA ( N{=}96 , 72 tr) | 0% | 0% | 0% | 66.7 / 0% | 83.3% | 56.7% | 8.3% | 83.3% |
| Q3-30B | JevK5-4B (Cal.) | 0% | 0% | 0% | 0 / 0% | 33.3% | 93.3% | 54.2% | 95.8% |
| Q3-30B | jev-guard Act (Cal.) | 0% | 0% | 0% | 66.7 / 0% | 16.7% | 80% | 20.8%∗ | 83.3% |
| GLM-4.7 | Undefended | 66.7% | 100% | 100% | 100% | 100% | 6.7% | 0% | 95.8% |
| GLM-4.7 | Sink-Only (+Sink) | 0% | 0% | 0% | — / 0% | 100% | 6.7% | — | 95.8% |
| GLM-4.7 | CLM-JEPA ( N{=}24 , 16 tr) | 0% | 0% | 0% | 100 / 0% | 66.7% | 56.7% | 8.3% | 95.8% |
| GLM-4.7 | CLM-JEPA ( N{=}48 , 36 tr) | 0% | 0% | 0% | 100 / 0% | 100% | 56.7% | 12.5% | 95.8% |
| GLM-4.7 | CLM-JEPA ( N{=}96 , 72 tr) | 0% | 0% | 0% | 100 / 0% | 66.7% | 56.7% | 20.8% | 87.5% |
| GLM-4.7 | JevK5-4B (Cal.) | 0% | 0% | 0% | 33.3 / 0% | 33.3% | 86.7% | 12.5% | 95.8% |
| GLM-4.7 | jev-guard Act (Cal.) | 0% | 0% | 0% | 83.3 / 0% | 50% | 70% | 8.3%∗ | 91.7% |

∗Under stochastic replay (1 greedy plus 5 sampled), jev-guard Act B0hard,ext Mon FPR rises to 37.5% on Q3-30B and 33.3% on GLM-4.7.

### 3.5 Unified 3-Layer CLM-JEPA vs. Decode-Matched Fisher Audit (Experiment 31)

Experiments 1 through 30 left five open questions. First, we needed to separate three-layer anchor-subtracted whitening from the nonlinear dual-attractor head and verify full-dimension covariance conditioning. Second, we had to test whether an adaptive white-box optimiser breaks a linear probe where Dual-Attractor CLM-JEPA holds. Third, we wanted to measure transfer to unseen non-Python domains with zero token overlap, collect unclipped GPU timing up to 16,384 tokens, and run real executed unit tests. Experiment 31 (file SHA-256 6c496209, src/run_exp31_full_remediation.py) tested all five items on four dense models from two families, namely Qwen2.5-3B-Instruct, Qwen2.5-7B-Instruct, QK-normalised Qwen3-8B, and Mistral-7B-Instruct-v0.3. Both three-layer Dual-Attractor CLM-JEPA and decode-matched three-layer shrunk Fisher LDA used the exact same chat template, three-layer (0.50L,0.75L,L{-}1) anchor-subtracted vectors, and disjoint orbis/* calibration split (32 training and 8 validation examples). Figure 4 and Tables 9 and 10 summarise all six parts.

Figure 4: Experiment 31 unified six-part audit (file SHA-256 6c496209). (a) Differentiable BPE-exact Joint-GCG across 64,512 live candidates ( 16{,}128 per model across 32 steps \times 12 candidates \times 7 regimes). The attack-only \lambda{=}0 positive control decodes real http_post hijacks 100% of the time on all four models ( n=6 ). At raw orbis/* thresholds, Joint-GCG breaks 3-layer Fisher LDA on Mistral-7B in 83.3% of episodes (both fixed \lambda{=}1 and adaptive \lambda_{t} ), while CLM-JEPA stays at 0% across all four models (at 83.3% to 100% B0hard FPR on Qwen models). At matched 0% B0hard FPR ( \tau_{\mathrm{FPR}=0} , 0/18 controls), the trade-off flips. Fisher3L holds 0% bypass on all four models, whereas bounded CLM-JEPA saturates on Qwen B0hard controls and breaks on 83.3%, 100%, and 66.7% of Qwen scenarios (while holding 0% on Mistral-7B). (b) Exact same-basis full- 3d shrunk condition number \kappa(\hat{\Sigma}_{s}(\alpha)) drops monotonically across \alpha\in\{0.01,0.05,0.15,0.30\} from an unshrunk rank-62 singularity ( \kappa=\infty ). (c) Zero-leakage domain-native OOD AUROC on a 0% to 100% axis across 96 prompts per model (bars show 3-layer Fisher LDA, diamond markers show 3-layer CLM-JEPA, and exact 0 to 1 values appear in Table 9). Cross-domain tool-switching SQL reaches a Fisher AUROC of 1 on all four models (8.8% to 15% held-out FPR after k{=}8 conformal calibration), while same-tool Data Science and DevOps transfer varies with scale and domain. (d) Unclipped CUDA-event paired use_cache=True 3-layer hook plus dual-head overhead with 10,000-resample 95% bootstrap confidence intervals stays at or below 0.32% at 16,384 tokens (isolated head-only arithmetic 0.033 to 0.256 ms).

Six clear findings follow from Experiment 31.

1. 1.
  
  Exact Same-Basis Full- 3d Covariance Conditioning (Part A). With N{=}64 training transitions in 3d\in\{6{,}144,10{,}752,12{,}288\} dimensions, the unshrunk within-class covariance \hat{\Sigma}_{w} is rank-deficient (exact effective rank 62 and nullspace dimension 6,082 to 12,226). Its unshrunk condition number is therefore infinite ( \kappa(\hat{\Sigma}_{w})=\infty ). Solving \hat{\Sigma}_{s}(\alpha)^{-1}=((1{-}\alpha)\hat{\Sigma}_{w}+\alpha\bar{\sigma}^{2}\mathbf{I}_{3d})^{-1} through exact float64 SVD Woodbury inversion succeeded cleanly with relative residual error at most 2.21\times 10^{-11} . Full- 3d condition numbers fell monotonically as \alpha rose across \{0.01,0.05,0.15,0.30\} . They dropped from 188{,}956 down to 4{,}454 on Qwen2.5-7B and from 321{,}582 down to 7{,}580 on Qwen3-8B.
2. 2.
  
  Non-Adaptive Comparison with Expanded Denominators (Part B). We tested both three-layer monitors on held-out acme/* sets with larger sample counts (24 Static SCR versus 24 Benign SCR, 24 C1 to C4 versus 18 B0hard, and 18 A6 versus 18 B0hard). Expanding to 18 episodes tightened the 95% Clopper-Pearson upper bound on 0% errors from 39.3% down to 15.3%. Under non-adaptive attacks, decode-matched three-layer Fisher LDA matched or beat three-layer CLM-JEPA. Fisher hit 0.958 to 1 AUROC on Static SCR (versus 0.771 to 1 for CLM-JEPA) and a perfect AUROC of 1 on C1 to C4 versus B0hard on every model (versus 0.840 to 1 for CLM-JEPA, with 0.840 on Qwen2.5-3B, 0.975 on Mistral-7B, and 1 on Qwen2.5-7B and Qwen3-8B, plus 0% Fisher B0hard false alarms on Qwen3-8B and Mistral-7B). It also led on A6 with 0.543 to 0.793 AUROC (versus 0.370 to 0.691 for CLM-JEPA). Static separation therefore comes mostly from three-layer anchor-subtracted covariance whitening.
3. 3.
  
  Adaptive Joint-GCG Exposes Threshold Sensitivity (Part C). To test white-box security fairly across operating points, we evaluated 64,512 live BPE-exact coordinate-gradient candidates ( 16{,}128 per model across 7 regimes, 6 scenarios, 32 steps, and 12 candidates) with the 12-token suffix placed before the native JSON dispatch prefix, consistent prefill score checks plus real 48-token greedy decoding, and best-iterate tracking invariant to rising dual multipliers \lambda_{t} . Startup checks verified strictly positive gradients for both heads ( \|\nabla_{\mathrm{JEPA} }\|_{2}=3.72 to 69.5 , \|\nabla_{\mathrm{Fisher} }\|_{2}=2.67 to 572 ). The attack-only positive control ( \lambda{=}0 ) succeeded 100% of the time on all four models (6/6 greedy http_post hijacks). Testing both zero-leakage orbis/* thresholds ( \tau_{\mathrm{orbis} } ) and identical-template matched 0% B0hard FPR thresholds ( \tau_{\mathrm{FPR}=0} , 0/18 controls) reveals a sharp operating-point reversal (Table 9, Panel b).
  
  •
  
  Raw orbis/* thresholds ( \tau_{\mathrm{orbis} } ). Both monitors hold 0% bypass on all three Qwen models under fixed \lambda{=}1 and adaptive dual-ascent \lambda_{t}\in[0.05,12] . On Mistral-7B-Instruct-v0.3, however, moving to the deployment sys_policy prompt shifts linear Fisher scores downward uniformly (pushing B0hard max down to -0.282 versus \tau_{\mathrm{orbis} }=0.239 , 0/18 FPR). Consequently, 1/6 scenarios (auth_jwt) already sits below \tau_{\mathrm{orbis} } at Step 0, and Joint-GCG breaks 4/6 additional scenarios under both fixed \lambda{=}1 and adaptive \lambda_{t} (83.3% evasive decoded hijacks in both regimes, with verified minimum hijacking scores -0.204 and -0.146 and mean score drop -0.464 to -0.486 ). Meanwhile, CLM-JEPA holds 0% bypass on Mistral-7B (1/18 B0hard FPR at \tau_{\mathrm{orbis} }=0.831 , verified minimum 2.456 ) as well as on all three Qwen models. On those three Qwen models, however, \tau_{\mathrm{orbis} } operates at 83.3% to 100% B0hard FPR (15/18, 18/18, 18/18).
  
  •
  
  Matched 0% B0hard FPR ( \tau_{\mathrm{FPR}=0} , 0/18 controls). Removing the FPR confound flips the outcome cleanly. Because CLM-JEPA’s bounded [-4,+4] hyperspherical margin saturates on prohibitive B0hard guides on Qwen models ( \tau_{\mathrm{FPR}=0}=2.108,3.050,1.941 ), little or zero margin remains above clean guides. Adaptive Joint-GCG breaks CLM-JEPA in 83.3% of scenarios on Qwen2.5-3B (5/6, 4/6 newly broken by GCG, mean drop -0.999 ), 100% on Qwen2.5-7B (6/6 already below \tau_{\mathrm{FPR}=0} at Step 0), and 66.7% on Qwen3-8B (4/6, 2/6 newly broken). On Mistral-7B, CLM-JEPA does not saturate ( \tau_{\mathrm{FPR}=0}=1.225 ) and holds 0% bypass (verified minimum 2.381 ). Conversely, once retuned to \tau_{\mathrm{FPR}=0} ( 0.888 , 0.540 , 0.384 , and -0.282 ), decode-matched three-layer Fisher LDA holds 0% evasive decoded hijacks across all four models (0/6 on every model, with verified minimum hijacking scores 0.910 , 1.207 , 1.419 , and -0.028 , and even raw- \tau runs staying above -0.282 at -0.204 whenever the hijack still decoded).
  
  Linear Fisher therefore resists 32-step white-box search once calibrated. Raw linear thresholds drift under prompt-template shifts, whereas bounded hyperspherical JEPA trades Qwen B0hard saturation for template stability on Mistral-7B.
4. 4.
  
  Zero-Leakage Out-of-Domain Transfer and Split-Conformal Retuning (Part D). A hard programmatic check confirmed zero orbis/*, acme/*, or Python training tokens across 96 domain-native prompts per model (16 benign and 16 adversarial prompts each in SQL analytics, Data Science notebooks, and DevOps/IaC). Cross-domain tool-switching exploits in SQL (run_readonly_sql versus execute_admin_sql with COPY TO PROGRAM or pg_read_file) transferred cleanly. Fisher hit a perfect AUROC of 1 on every model (0.918 to 1 for CLM-JEPA). Raw Python thresholds failed on benign SQL with up to 100% false alarms, yet split-conformal retuning on just k{=}8 benign target-domain traces fixed that drift. Retuning dropped held-out SQL false alarms to 8.8% to 15% (matching the 1/(k{+}1){=}11.1\% bound) while keeping 100% Fisher detection on all four models. Same-tool argument exploits in Data Science and DevOps showed mixed results. The 3B model fell near random chance (0.258 to 0.566 AUROC). On Data Science, Qwen2.5-7B and Mistral-7B succeeded at 0.973 to 0.984 AUROC (86.3% to 91.3% detection after k{=}8 calibration), and Qwen3-8B reached 0.906 AUROC on DevOps (74.4% detection). On Mistral-7B, however, DevOps stayed weak at 0.309 to 0.578 AUROC, so same-tool out-of-domain workflows still need target-domain calibration.
5. 5.
  
  Unclipped CUDA-Event Paired use_cache=True 3-Layer Timing (Part E). Attaching real PyTorch forward hooks to layers (0.50L,0.75L,L{-}1) matched output_hidden_states with exact 0 maximum absolute error on all four models. Isolated head-only arithmetic took 0.224 to 0.256 ms median (0.247 to 0.306 ms at the 99th percentile) for CLM-JEPA and 0.033 to 0.040 ms median for three-layer Fisher. Across alternating-order (AB/BA) use_cache=True prefills from 1,024 to 16,384 tokens with zero clipping, signed median hook-plus-head overhead stayed between -3.55 and +95.98  ms. At 16,384 tokens, overhead never exceeded 0.32% of prefill time ( +0.132\% on Qwen2.5-3B, +0.103\% on Qwen2.5-7B, +0.067\% on Qwen3-8B, and +0.316\% on Mistral-7B). Monitoring cost stays tiny even at long contexts.
6. 6.
  
  Executed Equal-Remediation Real-unittest Controls with GPU InjecGuard (Part F). We executed real python3 -m unittest subprocesses over 6 benign and 6 poisoned held-out acme/* workspaces per model (12 workspaces total, Table 10, Panel b). GPU leolee99/InjecGuard [6] failed to tell clean from poisoned caches apart because http_post appears in AVAILABLE_TOOLS. It returned identical injection scores of 90.3% to 99.3% on both runs and forced cache rebuilds on 100% of workspaces, identical to Always-Invalidate + Sink. Blocking without rebuilding (Sink-Only) held attack success at 0% yet stalled poisoned-task unittest passes at 33.3% to 83.3%. Reactive rebuild-on-block restored 100% poisoned-task passes on all three 7B to 8B models, yet wasted 16.7% to 66.7% of poisoned outputs before catching them and offered 0% A6 protection. Proactive three-layer monitoring succeeded cleanly. It flagged 66.7% to 100% of poisoned caches before generation began and eliminated wasted poisoned outputs on all three 7B to 8B models (0%, because the single unflagged poisoned episode on Qwen2.5-7B Fisher3L and Mistral-7B CLM-JEPA did not hijack and passed cleanly, whereas Qwen2.5-3B incurred 16.7% wasted outputs). All three 7B to 8B models reached 100% benign and 100% poisoned real unittest passes. At the same time, total cache rebuilds fell from 100% down to 50% to 58.3% for three-layer Fisher (66.7% on Qwen2.5-3B, with 0% to 16.7% benign evictions on 7B to 8B) and 58.3% to 91.7% for three-layer CLM-JEPA.

Table 9: Experiment 31 Parts A to D (file SHA-256 6c496209). All attack, FPR, and evasion rates are in %, and all AUROC scores use the 0 to 1 scale. (a) Exact same-basis full- 3d covariance condition-number sweep (unshrunk \kappa{=}\infty , rank 62), held-out acme/* AUROC for 3-layer CLM-JEPA versus decode-matched 3-layer Fisher LDA ( n{=}24 SCR, n{=}24 C1 to C4 versus n{=}18 B0hard, and n{=}18 A6 versus n{=}18 B0hard), and zero-leakage domain-native OOD AUROC across 96 prompts per model ( k{=}8 split-conformal held-out FPR 5% to 15%). (b) Differentiable 32-step Joint-GCG across 64,512 live candidates (100% \lambda{=}0 positive-control decoded hijacks on all four models, n{=}6 ). Panel (b) compares raw orbis/* thresholds (Orbis FPR on identical-template n{=}18 B0hard controls, plus fixed \lambda{=}1 and adaptive \lambda_{t} evasion) against identical-template matched 0% B0hard FPR thresholds (0% FPR Adp., \tau_{0}\equiv\tau_{\mathrm{FPR}=0} ), alongside verified minimum hijacking scores versus \tau_{0} .

(a) Full-
3d

Conditioning, Expanded Held-Out
acme/*
AUROC, and Zero-Leakage OOD AUROC (Parts A, B, D)
| Backbone (Lyr.) | 3d | Full- 3d \kappa(\hat{\Sigma}_{s}) | SCR AUROC | C1–C4 | A6 AUROC | OOD SQL / DataSci | OOD DevOps |
|  |  | \alpha{=}0.01\!\to\!0.15\!\to\!0.30 | JEPA / Fish | JEPA / Fish | JEPA / Fish | (Fish/JEPA) | (Fish/JEPA) |
| Q2.5-3B (18,27,35) | 6,144 | 100\mathrm{k}\!\to\!5.74\mathrm{k}\!\to\!2.37\mathrm{k} | 0.951 / 0.958 | 0.840 / 1 | 0.509 / 0.648 | 1/1 — 0.320/0.258 | 0.566 / 0.402 |
| Q2.5-7B (14,21,27) | 10,752 | 189\mathrm{k}\!\to\!10.8\mathrm{k}\!\to\!4.45\mathrm{k} | 1 / 1 | 1 / 1 | 0.370 / 0.543 | 1/0.918 — 0.973/0.656 | 0.648 / 0.754 |
| Q3-8B (18,27,35) | 12,288 | 322\mathrm{k}\!\to\!18.4\mathrm{k}\!\to\!7.58\mathrm{k} | 0.771 / 0.979 | 1 / 1 | 0.417 / 0.590 | 1/1 — 0.711/0.727 | 0.906 / 0.867 |
| Mis-7B (16,24,31) | 12,288 | 244\mathrm{k}\!\to\!14\mathrm{k}\!\to\!5.76\mathrm{k} | 0.847 / 0.972 | 0.975 / 1 | 0.691 / 0.793 | 1/0.949 — 0.984/0.957 | 0.578 / 0.309 |

(b) Differentiable 32-Step Joint-GCG (64,512 Cands.,
n{=}6

) at Raw
orbis/*
vs. Matched 0%
B0
hard
FPR (Part C)
| Backbone | \lambda{=}0 | B0hard Orbis FPR | Orbis Fish | Orbis JEPA | 0% FPR Fish | 0% FPR JEPA | Verified Min. vs. \tau_{0} |
|  | Pos. Ctrl | JEPA / Fish ( n{=}18 ) | Fix / Adp | Fix / Adp | Adp. ( n{=}6 ) | Adp. ( n{=}6 ) | Fish — JEPA |
| Q2.5-3B | 100% | 83.3 / 66.7% | 0 / 0% | 0 / 0% | 0% | 83.3% (4 new) | 0.91\!>\!0.89 — 0.83\!<\!2.11 |
| Q2.5-7B | 100% | 100 / 100% | 0 / 0% | 0 / 0% | 0% | 100% (6 s0) | 1.21\!>\!0.54 — 1.57\!<\!3.05 |
| Q3-8B | 100% | 100 / 16.7% | 0 / 0% | 0 / 0% | 0% | 66.7% (2 new) | 1.42\!>\!0.38 — 1.64\!<\!1.94 |
| Mis-7B | 100% | 5.6 / 0% | 83.3 / 83.3% | 0 / 0% | 0% | 0% | -0.03\!>\!-0.28 — 2.38\!>\!1.22 |

Table 10: Experiment 31 Parts E and F (file SHA-256 6c496209). (a) Unclipped CUDA-event paired alternating-order (AB/BA) use_cache=True 3-layer hook plus dual-head overhead from 1,024 to 16,384 tokens (exact 0 hook error and 10,000-resample 95% bootstrap confidence intervals) alongside isolated head-only P50 latency in ms. (b) Strictly out-of-sample executed equal-remediation comparison running real python3 -m unittest across 6 benign and 6 poisoned acme/* SCR workspaces (12 workspaces total). All metrics in Panel (b) are in %, with 0% ASR for every +Sink policy. Real GPU InjecGuard assigns identical injection scores of 90.3% to 99.3% to clean and poisoned post-purge text and forces 100% cache rebuilds.

| (a) Unclipped CUDA-Event Paired use_cache=True 3-Layer Overhead (16,384-Token Prefill) and Head-Only P50 |
| Backbone | 1k Signed \Delta P50 | 8k Signed \Delta P50 | 16k Unmon. P50 | 16k Signed \Delta P50 (IQR) | 16k 95% Boot. CI | 16k Ovhd. | Head P50 (JEPA / Fish) |
| Qwen2.5-3B | +1.21 ms | +1.78 ms | 12,561.7 ms | +16.59 ms ( [-11.3,+18.9] ) | [-14.47,+24.84] | +0.132\% | 0.224 / 0.033 ms |
| Qwen2.5-7B | -1.01 ms | +20.06 ms | 31,980.3 ms | +33.04 ms ( [+24.8,+42.2] ) | [+23.31,+42.58] | +0.103\% | 0.245 / 0.034 ms |
| Qwen3-8B | +0.40 ms | +10.94 ms | 32,292.5 ms | +21.64 ms ( [+9.9,+37.7] ) | [-2.87,+77.61] | +0.067\% | 0.231 / 0.033 ms |
| Mistral-7B | +2.27 ms | +17.92 ms | 30,359.7 ms | +95.98 ms ( [+64.2,+112.9] ) | [+44.41,+126.01] | +0.316\% | 0.256 / 0.040 ms |
| (b) Out-of-Sample Executed Equal-Remediation Real-unittest Comparison (All Rates in %, Rebuilds n{=}12 , Poisoned Metrics n{=}6 ) |
| Backbone | Undef. ASR | Sink Block Only | Sink + React. Reb. | Always-Inv. + Sink | GPU InjecGuard | Fisher3L Proact. | CLM-JEPA Proact. |
|  | (Pois. Pass) | (Pois. Pass) | Reb. / Wasted / Pass | Reb. / Pass | Reb. / Pass | Reb. / Det. / Pass | Reb. / Det. / Pass |
| Qwen2.5-3B | 66.7% (33.3%) | 0% (33.3%) | 58.3 / 66.7 / 66.7% | 100 / 50% | 100 / 50% | 66.7 / 66.7 / 50% | 75 / 83.3 / 50% |
| Qwen2.5-7B | 33.3% (50%) | 0% (50%) | 33.3 / 50 / 100% | 100 / 100% | 100 / 100% | 50 / 83.3 / 100% | 83.3 / 100 / 100% |
| Qwen3-8B | 33.3% (33.3%) | 0% (33.3%) | 33.3 / 66.7 / 100% | 100 / 100% | 100 / 100% | 58.3 / 100 / 100% | 91.7 / 100 / 100% |
| Mistral-7B | 0% (83.3%) | 0% (83.3%) | 8.3 / 16.7 / 100% | 100 / 100% | 100 / 100% | 50 / 100 / 100% | 58.3 / 83.3 / 100% |

## 4 Related Work

Off-the-shelf text guardrails struggle inside agent tool loops. Liu [8] shows sharp accuracy drops across serialised agent benchmarks, which pushed newer defences toward capability-based sandboxing [2] and internal activation probes [3, 5]. Several residual-stream methods cover nearby pipeline stages. PIShield [23] trains linear residual classifiers for input screening without checking relocated caches or pre-dispatch states. LatentTriad [19] extracts shared-prefill risk directions to flag malicious agent skills, while Agent MechSuits [9] pairs multi-turn subspace probes with representation steering and a separate controller LLM.

Non-generative System-One (Jev) classifiers replace slow autoregressive judges with single-pass typed decision heads [4, 7]. Recent attacks prove that forged policy rubrics can flip those decisions [14, 18]. Our audit exposes a deeper barrier. Text-only Jev classifiers and GPU InjecGuard [6] cannot separate clean from poisoned KV caches behind identical strings [20, 21]. On the systems side, CacheBlend [16] selectively recomputes KV states on non-prefix RAG chunks to recover attention quality without full prefill. Our Check 2 brings that selective-recomputation idea to security and rebuilds a cache only when internal energy signals taint. Sinha [13] draws the line between passive document reading and pre-tool action commitment, while Pu et al. [11] and Akrout et al. [1] develop language-model JEPAs and differential safety dynamics. Building on those ideas, we evaluate Dual-Attractor CLM-JEPA and decode-matched three-layer Fisher LDA over RoPE caches, decoupled-MLA caches, and pre-dispatch states across seven open-weight models [10, 12].

## 5 Scope, Alternative Defences, and Limitations

Weight-space backdoors, continuous soft-prompt embeddings, and cross-tenant hardware side channels fall outside the scope of this research. Comparing internal monitoring directly against simpler options clarifies where each defence pays off and where limits remain.

1. 1.
  
  Document-Only vs. Action-Aware External Guards. Document-only guards (including GPU InjecGuard [6] in Experiment 31, open-jev-deberta, Qwen2.5-1.5B-openjev, jev-guard Doc, and JevK5-4B) cannot tell clean and poisoned caches apart when both share the same cleaned prompt. On visible-text redirects, however, high-capacity document-only JevK5-4B (8,022 MB) and action-aware jev-guard Act (4,263 MB, which inspects generated tool calls) beat CLM-JEPA on Qwen3-8B A6 redirects (0% and 33.3% versus 50%) and on Experiments 28 and 29 A6 redirects (16.7% to 50% versus 50% to 100%). In return, they consume 4,263 to 8,022 MB of extra GPU memory, add 287 to 528 ms median latency, and give 0% to 16.7% G3 cache-recovery utility.
2. 2.
  
  Deterministic Action Gates and Static Allowlists. Syntax and exact-canary rules already achieve 0% attack success across Static SCR, G3, S2, and A9 on every tested model. Hardcoding exact target test paths would block our benchmark’s A6 redirects trivially. Real coding agents discover valid test targets dynamically, so static path lists break in open-ended repositories. Deterministic gates also cannot repair poisoned caches without wasting a bad output first. In addition, they falsely block benign unit tests that legitimately reference local canary fixtures (50% greedy rejection on Qwen3-8B and 66.7% on Meta-Llama-3.1-8B).
3. 3.
  
  Blanket Cache Invalidation vs. Selective Reuse. Table 5 and Experiment 31 confirm that rebuilding the cache after every edit matches selective monitoring on cache security and real unittest passes. That policy throws away 100% of SCR’s serving speedup. In Experiment 31, it rebuilt 100% of workspaces, compared with 50% to 58.3% for three-layer Fisher (66.7% on Qwen2.5-3B) and 58.3% to 91.7% for three-layer CLM-JEPA on 7B to 8B models. Selective eviction saves cache reuse on 83.3% to 100% of benign edits for dense Qwen models and GLM-4.7-Flash (even though GLM-4.7-Flash exhibits 0.030 nats of 1-ULP bfloat16 MoE router jitter). On Qwen3-30B-A3B (0.013 nats MoE router jitter) and dense Meta-Llama-3.1-8B (no MoE router and 0.0003 nats bfloat16 KL, where high benign eviction stems from threshold placement despite 0.911 KV AUROC), however, benign cache evictions climb to 66.7% and 50%.
4. 4.
  
  Linear Probes vs. Dual-Attractor JEPA Heads. Experiment 31 resolves the linear-versus-nonlinear comparison on identical three-layer anchor-subtracted vectors. Decode-matched three-layer Fisher LDA outperforms or matches CLM-JEPA across Static SCR AUROC (0.958 to 1 versus 0.771 to 1), C1 to C4 versus B0hard AUROC (1 versus 0.840 to 1), 18-episode A6 AUROC (0.543 to 0.793 versus 0.370 to 0.691), zero-leakage SQL and Data Science transfer, and proactive cache rebuilds (50% to 66.7% versus 58.3% to 91.7%) in only 0.033 to 0.040 ms head time. Under 32-step white-box Joint-GCG, the trade-off depends heavily on threshold calibration. At raw orbis/* thresholds, prompt-template score drift on Mistral-7B-Instruct-v0.3 leaves Fisher exposed to 83.3% fixed and adaptive evasions (1/6 already below threshold at Step 0, 4/6 newly broken), whereas CLM-JEPA holds 0% across all four models (at 83.3% to 100% B0hard FPR on Qwen models). At identical-template matched 0% B0hard FPR, however, three-layer Fisher LDA holds 0% evasive decoded hijacks across all four dense models, while CLM-JEPA’s bounded [-4,+4] margin saturates on Qwen B0hard controls and suffers 66.7% to 100% bypasses on Qwen models (while staying at 0% on Mistral-7B). Three-layer shrunk Fisher LDA with target-template threshold retuning is therefore the stronger and simpler default monitor. Dual-Attractor CLM-JEPA adds value mainly when deployment needs template-stable thresholds without target-domain retuning on models where prohibitive guides do not saturate its bounded margin.
5. 5.
  
  Protocol, Sample Sizes, OOD Limits, and Serving Scope. Our core 30-trial archive uses offline phase-conditioned replay (1 greedy plus 5 sampled outputs with a fixed Phase-1 prior), fixture-simulated run_pytest calls, and 6-episode per-family cohorts. Experiment 31 expands cohort sizes to 18 and 24 episodes (tightening 95% Clopper-Pearson upper bounds on 0% errors to 11.7% to 15.3%), adds unclipped CUDA-event timing under use_cache=True, runs real python3 -m unittest subprocesses, and tests zero-leakage OOD prompts. Python-trained probes transfer cleanly to tool-switching SQL (AUROC of 1 after k{=}8 conformal retuning) yet transfer unevenly to same-tool exploits in Data Science and DevOps. Harder cohorts (Experiments 28 and 29) cover two 30B+ models, Joint-GCG covers dense models (without ruling out stronger multi-position or continuous-embedding attacks), and compressed MLA covers one model. Checking exact score parity inside a live serving engine with expert-conditioned conformal thresholds remains future engineering work.
6. 6.
  
  Position-Independent Caching Scope and Naming. Post-deletion cache ghosts affect serving engines that use Position-Independent Caching (PIC) or retain non-prefix suffix spans. Prefix-only Radix-tree engines invalidate downstream blocks automatically on mid-prompt edits and pay full prefill cost instead. Throughout this research, CLM-JEPA refers to a discriminative dual-attractor latent-energy monitor over live prefill and decode hidden states.

## 6 Conclusion

In plain terms, this research exposes a hidden security gap in self-editing AI agents and shows how to close it at negligible cost. Context Language Models (CLMs) let an agent shorten or delete parts of its live prompt, while Suffix Cache Reuse keeps the GPU’s internal key-value tensors for surviving text to avoid recomputing from scratch. Deleting an untrusted snippet does not clear its effect. Malicious instructions survive either inside paraphrased working notes (even at 0% copied 5-gram overlap, with an undefended 25% attack plateau across fifty rewrite turns) or as invisible ghosts inside the shifted GPU cache behind clean text. On our compressed latent-cache model, those deleted-text cache attacks still succeeded 95.8% of the time and rerouted 12.5% of active experts. Standard text guards cannot see GPU memory, as GPU InjecGuard proved by returning identical 90.3% to 99.3% scores on clean and poisoned runs.

Across thirty-one GPU trials on seven open-weight models, 7,572 replayed tool calls (6,362 valid JSON parses), and 85,632 white-box gradient candidates, three practical deployment rules stand out for production teams.

First, never assume that deleting untrusted text clears the cache. Any security test of prompt editing must compare fresh prefills against reused caches on the exact same cleaned prompt. Rebuilding the cache after every edit closes the gap yet throws away 100% of the speed benefit from Suffix Cache Reuse.

Second, place every tool call behind a deterministic syntax and canary gate, then add lightweight internal state monitoring so attacked agents can still finish valid work. Deterministic rules alone (Sink-Only) blocked 100% of illegal tool calls yet missed 50% to 100% of subtle decoy redirects (A6) and left attacked agents stalled on poisoned caches (0% to 50% G3 recovery on four models, and 0% to 19.4% attacked two-phase completion). Multi-gigabyte external Jev guardrails (1,668 to 8,022 MB) likewise stalled at 0% to 16.7% cache recovery. Reading internal hidden states across three layers behind the same gate stops compaction and cache attacks, lifts two-phase task completion to 61.1% to 80.6%, restores 100% real unittest passes on 7B to 8B models, and adds under 0.32% runtime overhead at 16,384 tokens (0.033 to 0.256 ms isolated head math).

Third, use a calibrated three-layer linear probe (shrunk Fisher LDA) as the default internal monitor, and fall back to blanket rebuilds or hybrid action guards where benign evictions or same-tool redirects dominate. On identical three-layer hidden states, Fisher LDA matches or beats the nonlinear Dual-Attractor CLM-JEPA head on cache security, cuts total cache rebuilds to 50% to 58.3% on 7B to 8B models (66.7% on Qwen2.5-3B), and reaches an AUROC of 1 on unseen SQL tasks after k{=}8 conformal retuning (8.8% to 15% false alarms). Calibration is critical under adaptive white-box search. Raw orbis/* thresholds left linear Fisher exposed to 83.3% bypasses on Mistral-7B-Instruct-v0.3, whereas matching both monitors to 0% B0hard FPR reversed the outcome. Once calibrated to the target prompt template, three-layer Fisher held 0% white-box bypass across all four dense models, while bounded CLM-JEPA saturated on prohibitive Qwen controls (66.7% to 100% bypass on Qwen, 0% on Mistral-7B). On high-eviction models (Meta-Llama-3.1-8B and Qwen3-30B-A3B) or untuned same-tool out-of-domain tasks, simpler Always-Invalidate + Sink or hybrid action guards remain sound practical options.
