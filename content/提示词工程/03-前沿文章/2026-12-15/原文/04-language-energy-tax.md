# 原文存档｜The Language Energy Tax: Tokenization, Prompt Language, and Inference Cost in Multilingual LLMs

> 来源：arXiv 2612.18774（AXA AI Research）　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.18774
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

### Abstract

Multilingual LLMs impose structurally unequal computational burdens across languages: speakers of Arabic, Indic, CJK, and other non-Latin-script languages can need more tokens for the same task, receive shorter effective context windows, and experience lower output quality than English speakers using the same models and APIs. We formalize this disparity as a language energy tax—the excess compute and energy required to process semantically equivalent content with language-dependent token counts—and provide a reproducible multilingual measurement framework connecting tokenizer overhead to deployment-side costs. We conduct (i) a cross-lingual tokenization survey over FLORES+ (14 languages, 6 tokenizers), (ii) a context-budget projection from those token counts, (iii) a primary multilingual comprehension benchmark using Belebele with two API-accessed models across three languages and four native/non-native conditions, and (iv) a local native/non-native benchmark with seven open-weight models on a fixed node with direct GPU telemetry; we retain MLQA as a secondary robustness check. On short prompts, prompt and completion counts explain 92.6–98.9% of within-model energy variation; completion tokens cost roughly 4.1–4.5 J each versus 0.02–0.05 J per prompt token, while a language indicator adds at most 0.061 percentage points to R^{2} R2R^{2}. Thus the observed energy differences are overwhelmingly mediated by token counts, although small model-specific residual effects remain. The result is a reproducible audit for connecting per-language token overhead to deployment energy and context burden.

AXA AI Research

{boris.ruf, marcin.detyniecki}@axa.com

Code — https://github.com/borisruf/language-energy-tax

## Introduction

Compute is now a central constraint for NLP systems at scale, and energy is increasingly the binding operational cost (Luccioni et al. 2024; Schwartz et al. 2020). Public remarks by industry leaders, including Sam Altman, suggest that long-run AI economics may be dominated by energy availability and price (Altman 2025). At the same time, global projections indicate rapid growth in data-center electricity demand driven by AI workloads (International Energy Agency 2024; Goldman Sachs Research 2024).

This paper investigates a specific and actionable mechanism: multilingual tokenization inefficiency. Prior work shows that equivalent content can require markedly different token counts across languages under mainstream tokenizers (Ahia et al. 2023; Petrov et al. 2023). Because transformer inference and training scale with token count (Vaswani et al. 2017; Hoffmann et al. 2022), such disparities can induce language-dependent energy overheads.

Our contribution is not to re-establish token inflation in the abstract. Rather, we place tokenizer overhead, context-window pressure, API token accounting, and direct GPU-board telemetry in a single evaluation pipeline so that prior multilingual tokenization disparities can be translated into concrete deployment-side overhead estimates under matched prompting conditions.

Beyond operational efficiency, these disparities carry a fairness dimension. Token-based API pricing means that non-English speakers pay more for semantically equivalent tasks (Ahia et al. 2023). The most affected language groups—Arabic, CJK scripts, Indic scripts, Thai—are spoken by billions of people, many of them in regions where affordable AI access is already constrained by cost. Establishing concrete, reproducible measurements of these overhead gaps is therefore not merely a systems engineering task, but a prerequisite for evidence-based policy and for tokenizer design decisions that affect equitable AI access globally.

We make four contributions:

- 1.

We formalize a language energy tax on semantically parallel content that links tokenizer-induced token overhead to inference energy, context pressure, and cross-language cost asymmetries.

- 2.

We provide a reproducible multilingual measurement framework over FLORES+ (14 languages, 6 tokenizers) and use it to quantify cross-language token overhead and context-window saturation for semantically matched content.

- 3.

We benchmark native and non-native prompting across nine models in API and local settings, combining quality evaluation with token, latency, and direct GPU-energy measurements, and show that token counts explain nearly all within-model energy variation on the evaluated short prompts.

- 4.

We release our measurement pipeline and per-language overhead estimates to support evidence-based decisions in multilingual AI deployment and tokenizer equity assessments.

## Background

### Tokenization Overhead

Prior work quantifies cross-language token inflation on parallel text: Ahia et al. (2023) compare the average number of tokens per sequence, and Petrov et al. (2023) define a tokenization premium as the ratio of token counts for the same sentence in two languages. Word-based fertility (tokens per word) is not comparable across whitespace-delimited, CJK, and Thai scripts, so we follow the parallel-sentence approach: we count tokens in professionally translated parallel sentences and normalize each language by the same tokenizer’s English count. This segmentation-free ratio is defined as \Omega\_{\ell,T} Ωℓ,T\Omega\_{\ell,T} below.

### Energy Model

Let E EE denote inference energy for one sample, N\_{\mathrm{in} } NinN\_{\mathrm{in} } and N\_{\mathrm{out} } NoutN\_{\mathrm{out} } its prompt and completion token counts, and a aa and b bb their fitted energy costs under a fixed model–hardware setting. Following prior inference-energy measurements (Samsi et al. 2023) and the distinct prompt-processing and token-generation phases reported by Patel et al. (2024), we test the two-term model

E\approx\beta\_{0}+aN\_{\mathrm{in} }+bN\_{\mathrm{out} }+\gamma I\_{\mathrm{non\mbox{-}native} }+\epsilon, | | E≈β0+a​Nin+b​Nout+γ​Inon​-​native+ϵ,E\approx\beta\_{0}+aN\_{\mathrm{in} }+bN\_{\mathrm{out} }+\gamma I\_{\mathrm{non\mbox{-}native} }+\epsilon, | | (1) |

where \beta\_{0} β0\beta\_{0} is an intercept, I\_{\mathrm{non\mbox{-}native} } Inon​-​nativeI\_{\mathrm{non\mbox{-}native} } identifies the non-native prompt condition, \gamma γ\gamma captures residual language-condition energy after controlling for token counts, and \epsilon ϵ\epsilon is unexplained variation. Prefill and autoregressive decode have different costs, and quadratic attention and KV-cache effects can matter at long context. The fitted samples contain 72–604 prompt tokens (1st–99th percentile: 97–469), so conclusions are limited to this short-prompt regime.

## Related Work

#### Tokenization, cost, and multilingual bias.

Ahia et al. (2023) show that token-based API pricing can systematically overcharge users of many non-English languages while also yielding lower task utility. Petrov et al. (2023) report large tokenizer-induced disparities across languages, with tokenized lengths of the same text differing by up to 15 times. More recently, Kanjirangat et al. (2025) relate tokenization parity and information parity to downstream performance on dialectal tasks, finding task-dependent correlations that are strongest for extractive question answering. Our work complements these analyses by connecting token overhead to direct inference measurements.

#### Cross-lingual transfer and alignment dynamics.

Beyond token counts, multilingual efficiency depends on how well models align representations across languages. Ansell et al. (2023) present a unified view of transfer under resource scarcity and show that combining adaptation and translation-based techniques improves performance in low-resource settings. Wang et al. (2024) further show that cross-lingual neuron overlap during training is strongly correlated with zero-shot transfer quality. These findings motivate our comparisons between prompting in a model’s primary training language and in other languages as a practical stress test of cross-lingual alignment under fixed decoding and deployment conditions.

#### Energy costs in NLP.

Strubell et al. (2019) first drew attention to the energy and environmental costs of training large NLP models; Patterson et al. (2021) extended this to large-scale neural network training; and Bender et al. (2021) to broader societal risks including environmental harm and language community exclusion. Recent systems studies characterize LLM inference energy (Samsi et al. 2023), including distinct prefill/decode behavior and serving tradeoffs (Patel et al. 2024; Stojkovic et al. 2024); Chitty-Venkata et al. (2023) survey inference optimization techniques. We contribute a per-language analysis validated by direct GPU telemetry.

#### Architectural mitigations.

Tokenization disparities can be addressed through morphology-aware byte encoding such as MYTE (Limisiewicz et al. 2024), vocabulary replacement or adaptation (Minixhofer et al. 2024), and byte-level or dynamically patched models such as ByT5 and BLT (Xue et al. 2022; Pagnoni et al. 2025). These approaches can shorten sequences or remove fixed vocabularies, but their effect on energy depends on both prefill compression and the decode-side computation our measurements show to dominate short generations.

## Language Energy Tax

Let r rr be a reference language (English), \ell ℓ\ell a comparison language, and T TT a tokenizer. Let N\_{\ell,T} Nℓ,TN\_{\ell,T} and N\_{r,T} Nr,TN\_{r,T} be token counts for semantically parallel content under T TT. We define token overhead as

\Omega\_{\ell,T}=\frac{N\_{\ell,T} }{N\_{r,T} }. | | Ωℓ,T=Nℓ,TNr,T.\Omega\_{\ell,T}=\frac{N\_{\ell,T} }{N\_{r,T} }. | | (2) |

This formulation builds on prior measures of language-dependent token inflation (Petrov et al. 2023; Kanjirangat et al. 2025) and evidence of the resulting cost asymmetries (Ahia et al. 2023). \Omega\_{\ell,T}>1 Ωℓ,T>1\Omega\_{\ell,T}>1 indicates excess token burden for semantically comparable content and directly predicts context consumption. Its energy implication is conditional: from the two-term model, the energy ratio also depends on completion length and model-specific prefill/decode coefficients. Thus \Omega Ω\Omega approximates an energy ratio only when completion terms are comparable or prefill dominates; Experiment 4 tests this limitation for short generations.

This formulation suggests three potential operational effects:

- •

higher per-request energy and cost,

- •

lower effective context length for equal semantic payload,

- •

increased training compute for fixed semantic coverage.

## Experimental Design

### Data

Experiments 1 and 2 use FLORES+, the Open Language Data Initiative’s continuation of the professionally translated FLORES-101 and FLORES-200 parallel corpora (Goyal et al. 2022; NLLB Team 2024). We evaluate 997 sentences across 14 typologically diverse languages covering Latin, Cyrillic, Arabic, Devanagari, Han, Hangul, Japanese, and Thai scripts. Experiments 3 and 4 use two benchmarks: Belebele (Bandarkar et al. 2024), adapted for open-generative evaluation as described below, and MLQA (Lewis et al. 2020) as a secondary extractive robustness check. For Experiments 3 and 4, we sample 500 items per language/model condition to balance coverage with compute budget.

### Experiment 1: Cross-Language Tokenization Survey

Data: FLORES+ subset with 14 languages and 997 sentences per language. Models/tokenizers: o200k\_base, cl100k\_base, Qwen2.5 tokenizer, Llama tokenizer, BLOOM tokenizer, and DeepSeek tokenizer. Metrics: tokens per parallel sentence, characters per token, and normalized token overhead \Omega\_{\ell,T} Ωℓ,T\Omega\_{\ell,T} versus English. We do not compare regex-based tokens-per-word fertility across languages because word segmentation is not comparable for CJK and Thai. This experiment serves as a controlled baseline for the rest of the paper. Prior work has already shown multilingual token inflation; here we re-measure it on the same parallel corpus and overlapping tokenizer families used to motivate the downstream API and local-inference experiments, so that later energy and latency comparisons can be interpreted against a matched tokenization reference rather than against heterogeneous prior setups.

### Experiment 2: Context-Budget Projection

Using the same parallel-sentence counts as Experiment 1, project how much of a fixed context window equivalent semantic content consumes across languages and tokenizers. This is a deterministic operational restatement of the token survey, not independent evidence.

### Belebele Adaptation for Generative Evaluation

Belebele (Bandarkar et al. 2024) is originally a four-option multiple-choice reading-comprehension task in which models select an answer letter (A–D). For our purposes, letter selection is uninformative: it largely decouples output length from prompt language and provides little signal about generation cost.

We therefore recast Belebele as an open generative task with the following adaptations:

- 1.

Options withheld. The prompt contains only the passage and question, and the model must generate a short free-text answer phrase.

- 2.

Gold answer as text. The target is the full correct option text rather than the option label.

- 3.

MLQA-style scoring. We use token-overlap F1 against the gold answer text following MLQA (Lewis et al. 2020); exact match is omitted for the free-form setting, with judge-based semantic scoring added separately.

- 4.

Anti-leakage instruction. The system prompt tells the model to output only a short answer phrase and ignore option-like or instruction-like patterns in the passage.

This preserves Belebele’s multilingual parallel structure while making token generation volume—and thus energy consumption—meaningfully dependent on prompt language. It also removes letter-prediction shortcuts and aligns evaluation more closely with the MLQA extractive-span setup.

### LLM-as-Judge Protocol

We report token-overlap F1 and semantic judge accuracy. Answers are typically 2–5 words, for which sentence-level BLEU/METEOR are unstable and lack comparable linguistic resources across our languages. The judge assigns binary semantic equivalence following recent evaluator practice and caveats (Zheng et al. 2023; Liu et al. 2023). We use gpt-4.1-mini with near-deterministic decoding ( T=0 T=0T=0, max tokens =3 =3=3), strict 0/1 parsing, and context, question, gold answer, and prediction as input. Unresolved outputs ( -1 −1-1) are excluded. As a consistency check on the 7,000 local Belebele rows, P(\mathrm{judge}=1\mid\mathrm{F1}\geq 0.5) P⁡(judge=1∣F1≥0.5)P(\mathrm{judge}=1\mid\mathrm{F1}\geq 0.5) ranges from 0.946 to 0.995 across the seven evaluated languages. A second gpt-4.1 judge agrees on 90.8% of the 6,985 rows resolved by both judges (Cohen’s \kappa=0.783 κ=0.783\kappa=0.783; per-language agreement 88.1–93.3%). We did not collect human agreement labels, so judge reliability rests on these two automatic checks. Cached hash-based reuse supports reproducible reruns.

### Models Used (API and Local)

We separate API-accessed models (Experiment 3) from locally hosted open-weight models (Experiment 4) to disentangle provider-level portability from hardware-measured energy behavior.

#### API models (Experiment 3).

We use two API-accessed instruction-tuned models:

- •

gpt-4o-mini (EN-native; tokenizer: o200k\_base, tiktoken BPE, 200,019-token vocabulary),

- •

DeepSeek-V3-0324 (ZH-native; DeepSeek tokenizer family).

These runs provide an Azure-served, cross-model case study of native versus non-native prompting under fixed decoding settings.

#### Local models (Experiment 4).

We evaluate locally hosted open-weight models. The evaluated local model families, together with their tokenizers, are:

- •

Llama-3.1-8B-Instruct (EN-native; Llama 3 tiktoken BPE tokenizer, 128,256-token vocabulary),

- •

Qwen2.5-7B-Instruct (ZH-native; Qwen2.5 tiktoken BPE tokenizer, 151,936-token vocabulary),

- •

ALLaM-7B-Instruct-preview (AR-native; Arabic-extended Llama SentencePiece BPE tokenizer; non-native comparison: ZH),

- •

EXAONE-3.5-7.8B-Instruct (KO-native; EXAONE BPE tokenizer; non-native comparison: AR),

- •

Llama-3.1-Swallow-8B-Instruct-v0.1 (JA-native; Llama 3 extended tokenizer; non-native comparison: AR),

- •

llama-3-typhoon-v1.5-8b-instruct (TH-native; Llama 3 extended tokenizer; non-native comparison: AR),

- •

YandexGPT-5-Lite-8B-instruct (RU-native; Russian-adapted BPE tokenizer; non-native comparison: ZH).

Two further models, Airavata (Hindi) and Turkcell-LLM-7b (Turkish), were run on the same node but are not part of the seven reported here; their per-sample logs are included in the artifact. Airavata follows the pattern reported below (two-term R^{2}=0.983 R2=0.983R^{2}=0.983), whereas Turkcell reaches the 48-token cap on every sample, leaving no completion-length variation to fit ( R^{2}=0.11 R2=0.11R^{2}=0.11). The Llama 3, Qwen2.5, o200k\_base, and a DeepSeek-family tokenizer are also evaluated in Experiment 1, facilitating cross-experiment comparison of tokenizer efficiency and inference overhead. These models are compared under matched generation settings to isolate prompt-language effects on quality, token usage, latency, and measured GPU Joules.

#### Within-model language comparison.

We use native as operational shorthand for a model family’s advertised target or adaptation language, and non-native for the comparison language; it does not assert a known majority share of proprietary pretraining data. Within Experiments 3 and 4, each model is tested under both language conditions with decoding parameters held constant (temperature, max tokens). In both conditions the passage and question are identical and stay in the dataset language (the model’s native language for Belebele); only the instruction wrapper—system prompt, field labels, and answer instruction—is written in the comparison language. The non-native condition therefore shifts each model’s prompt length by a constant (e.g., +178 +178+178 tokens for ALLaM, -18 −18-18 for Swallow), and F1 is always scored against gold answers in the passage language. This holds model identity, content, and deployment fixed, but language condition still bundles tokenizer alignment and training-language competence, particularly for quality outcomes.

#### Statistical reporting.

We report 95% percentile bootstrap intervals (10,000 resamples, seed 42) for F1 and judge accuracy in the tables and for per-million-request energy in the text. Token, latency, and per-sample energy columns are descriptive means.

#### Implementation details and reproducibility.

API experiments use an Azure OpenAI-compatible chat-completions interface with deployment identifiers fixed in the experiment configuration (gpt-4o-mini and DeepSeek-V3-0324; API version 2024-10-21). Requests use near-deterministic decoding ( T=0 T=0T=0), a 60-second timeout, and exponential-backoff retries on transient 429/5xx failures; prompt and completion token counts are taken from provider-reported usage metadata. Local experiments use the Hugging Face transformers generation stack (AutoTokenizer, AutoModelForCausalLM.generate) in bfloat16 on CUDA with chat templates when available and a fallback instruction wrapper otherwise. We keep decoding fixed across native/non-native conditions within each experiment (temperature =0 =0=0; max new tokens =48 =48=48 for both Belebele and MLQA). All local runs use one NVIDIA A100 80 GB GPU. GPU-board energy is measured from NVML power telemetry sampled every 10 ms; NVML reports power in milliwatts, which we convert to watts and integrate over the per-sample generation interval using the trapezoidal rule. These Joules exclude CPU, RAM, cooling, and power-conversion overhead and are therefore lower bounds on system energy. The account-specific Azure resource name is omitted; the public artifact includes a template configuration with the required fields.

### Experiment 3: API Native/Non-Native Inference (Primary: Belebele)

Run native and non-native prompting through API-accessed models under fixed decoding settings on Belebele using the generative adaptation described above. This experiment is a deployment-side case study: it tests whether the tokenization disparities seen in Experiments 1–2 remain visible in provider-reported token accounting and answer quality under matched prompts, without claiming broad universality across all cloud APIs.

### Experiment 4: Local Inference (Primary: Belebele)

Run native and non-native prompting on fixed hardware (single NVIDIA A100 GPU node) with direct GPU telemetry via NVML, using the generative Belebele adaptation as the primary task. We report task accuracy, generated token count, wall-clock latency, and GPU Joules. We additionally run MLQA as a secondary, untabulated robustness probe.

## Results

We report results in increasing deployment specificity. Experiments 1–2 establish tokenizer-level overhead and context pressure on parallel text, Experiment 3 asks whether the same tendencies appear in API-served inference with provider token accounting, and Experiment 4 tests whether they persist under fixed hardware with direct GPU-board energy measurement. This organization separates descriptive tokenizer effects from deployment-side measurements rather than treating them as interchangeable evidence.

### Experiment 1: Cross-Language Tokenization Survey

Across 13 non-English languages, mean segmentation-free overhead ranges from 1.46  \times ×\times (o200k\_base) to 2.96  \times ×\times (DeepSeek). Individual language–tokenizer pairs range from 0.94  \times ×\times to 8.14  \times ×\times. These values normalize token counts for professionally translated parallel sentences by each tokenizer’s English count.

Representative results are shown in Table 1. Relative to cl100k\_base, Qwen2.5 reduces tokens per parallel sentence by 36.85% for Japanese, 44.82% for Mandarin, 44.22% for Wu Chinese, and 40.07% for Thai. BLOOM improves substantially for Mandarin (50.15%) and Hindi (72.72%), while Llama reduces counts for Hindi (47.12%), Japanese (33.07%), Thai (49.33%), and Wu Chinese (31.06%). DeepSeek is mixed: near parity with English for Mandarin and Wu Chinese, but 8.14  \times ×\times English for Thai.

| Language | o200k | cl100k | Qwen2.5 | Llama | BLOOM | DeepSeek |
|---|---|---|---|---|---|---|
| Japanese (jpn\_Jpan) | 1.66 | 2.27 | 1.41 | 1.52 | 1.79 | 2.50 |
| Wu Chinese (wuu\_Hans) | 1.36 | 2.03 | 1.11 | 1.40 | 1.09 | 1.14 |
| Mandarin (cmn\_Hans) | 1.27 | 1.89 | 1.02 | 1.30 | 0.94 | 1.02 |
| Arabic (arb\_Arab) | 1.38 | 3.03 | 1.63 | 1.66 | 1.16 | 3.81 |
| Korean (kor\_Hang) | 1.47 | 2.37 | 1.64 | 1.49 | 2.78 | 3.95 |
| Thai (tha\_Thai) | 1.94 | 4.33 | 2.55 | 2.20 | 4.58 | 8.14 |
| Hindi (hin\_Deva) | 1.58 | 4.79 | 4.44 | 2.54 | 1.30 | 6.00 |
| German (deu\_Latn) | 1.30 | 1.57 | 1.55 | 1.57 | 1.68 | 1.90 |
| French (fra\_Latn) | 1.35 | 1.58 | 1.56 | 1.58 | 1.19 | 1.84 |

Table 1: Experiment 1: Tokens per parallel FLORES+ sentence normalized by English ( \Omega\_{\ell,T} Ωℓ,T\Omega\_{\ell,T}). Lower is better.

### Experiment 2: Context-Budget Projection

We re-express Experiment 1’s counts as context consumption for the fixed semantic payload (997 FLORES+ sentences per language). Table 2 reports absolute average tokens per parallel sentence; unlike the English-normalized ratios in Table 1, these values show the context capacity implied by each tokenizer directly.

Context-window results show a similar high-level pattern. Against cl100k\_base, Qwen2.5 requires fewer tokens per sample for high-tax languages such as Japanese (36.85% fewer), Wu Chinese (44.22% fewer), Mandarin (44.82% fewer), and Arabic (45.31% fewer). BLOOM is also consistently better than cl100k\_base on Arabic (61.59% fewer), Mandarin (50.15% fewer), and Hindi (72.72% fewer), and Llama also reduces context use across the same high-tax set, including Arabic (45.30% fewer), Hindi (47.12% fewer), Japanese (33.07% fewer), Thai (49.33% fewer), and Wu Chinese (31.06% fewer). French and German provide lower-overhead contrast cases in which most tokenizers remain much closer together in absolute context usage. DeepSeek is again mixed: it is lower for Mandarin (44.58% fewer) and Wu Chinese (42.35% fewer), but substantially higher for Arabic, Hindi, Japanese, Korean, and Thai. Overall, tokenizer efficiency gains appear script- and language-specific rather than globally monotonic; Kanjirangat et al. (2025) similarly report near-parity for Latin-script languages and wide variation elsewhere. These token-level differences directly instantiate the \Omega\_{\ell,T} Ωℓ,T\Omega\_{\ell,T} framework: a language requiring twice the tokens to encode an equivalent sample occupies twice the effective context window for a fixed budget, with proportional implications for throughput and cost.

| Language | o200k | cl100k | Qwen2.5 | Llama | BLOOM | DeepSeek |
|---|---|---|---|---|---|---|
| Japanese (jpn\_Jpan) | 42.55 | 58.64 | 37.03 | 39.25 | 46.54 | 66.33 |
| Wu Chinese (wuu\_Hans) | 34.75 | 52.50 | 29.29 | 36.20 | 28.43 | 30.27 |
| Mandarin (cmn\_Hans) | 32.41 | 48.90 | 26.98 | 33.65 | 24.38 | 27.10 |
| Arabic (arb\_Arab) | 35.41 | 78.46 | 42.91 | 42.91 | 30.13 | 101.27 |
| Korean (kor\_Hang) | 37.70 | 61.35 | 43.18 | 38.58 | 72.41 | 104.85 |
| Thai (tha\_Thai) | 49.64 | 112.15 | 67.21 | 56.82 | 119.33 | 216.32 |
| Hindi (hin\_Deva) | 40.39 | 124.04 | 117.05 | 65.59 | 33.83 | 159.39 |
| German (deu\_Latn) | 33.36 | 40.74 | 40.79 | 40.62 | 43.73 | 50.50 |
| French (fra\_Latn) | 34.48 | 40.97 | 40.98 | 40.80 | 31.07 | 48.96 |

Table 2: Experiment 2 (context-budget projection): average tokens per parallel FLORES+ sentence across six tokenizers. Lower is better.

### Experiment 3: API Native/Non-Native Inference (Primary: Belebele)

Using API-accessed models, we evaluate native and non-native prompting on Belebele using the generative adaptation under fixed decoding settings (temperature =0 =0=0, max tokens =48 =48=48). Table 33(a) reports token usage, token-overlap F1, and semantic judge accuracy (binary equivalence via gpt-4.1-mini).

| Model (native) | Prompt language | Input tokens | Output tokens | F1 | Judge Acc |
|---|---|---|---|---|---|
| gpt-4o-mini (EN) | EN | 155.00 | 8.23 | .456 [.42, .49] | .796 [.76, .83] |
| gpt-4o-mini (EN) | ZH | 159.00 | 8.39 | .186 [.16, .22] | .733 [.69, .77] |
| DeepSeek-V3-0324 (ZH) | ZH | 142.47 | 7.92 | .478 [.45, .51] | .752 [.71, .79] |
| DeepSeek-V3-0324 (ZH) | AR | 161.47 | 11.10 | .385 [.35, .42] | .740 [.70, .78] |

(a) Belebele primary (500 samples/condition).

| Model (native) | Prompt language | Input tokens | Output tokens | F1 | Judge Acc |
|---|---|---|---|---|---|
| gpt-4o-mini (EN) | EN | 283.38 | 8.11 | .779 [.75, .81] | .898 [.87, .92] |
| gpt-4o-mini (EN) | ZH | 291.36 | 8.37 | .447 [.41, .49] | .879 [.85, .91] |
| DeepSeek-V3-0324 (ZH) | ZH | 207.20 | 7.26 | .684 [.65, .71] | .819 [.78, .85] |
| DeepSeek-V3-0324 (ZH) | AR | 221.20 | 9.00 | .463 [.42, .50] | .814 [.78, .85] |

(b) MLQA robustness (500 samples/condition).

Table 3: Experiment 3 (API, native vs non-native prompting). Token values are averages per sample; F1 is token-overlap F1; Judge Acc is semantic accuracy via LLM judge. Brackets are 95% bootstrap CIs (10,000 resamples).

In the API Belebele setting (500 samples/condition), the main signal is not only that F1 is a harsher metric for free-form answers. The experiment also shows that instruction-language mismatch remains visible in provider-reported token usage: the non-native wrapper adds a constant 4 (gpt-4o-mini) and 19 (DeepSeek) prompt tokens, and the ZH-native model shows a marked rise in output length under the AR wrapper (7.92 \rightarrow →\rightarrow 11.10 tokens/sample). Judge accuracy for native prompts is 0.796 (EN) and 0.752 (ZH); for non-native prompts it is 0.733 (EN under ZH) and 0.740 (ZH under AR), with overlapping confidence intervals for the ZH-model pair. F1 falls much further than judge accuracy because models often answer in the instruction language while the gold answer is in the passage language: 61% of gpt-4o-mini’s answers under the ZH wrapper contain Chinese characters although passage and gold answer are English. The non-native F1 drops therefore largely reflect answer-language switching rather than lost comprehension. As a robustness check, the MLQA rows in Table 33(b) (max tokens =48 =48=48) show the same pattern: output tokens increase 3–24% under non-native prompting and F1 drops strongly (EN: 0.779 \rightarrow →\rightarrow 0.447; ZH: 0.684 \rightarrow →\rightarrow 0.463), again with frequent answer-language switching (44% and 40% of non-native answers contain instruction-language script).

### Experiment 4: Local Inference (Primary: Belebele)

On locally hosted models running on fixed hardware (single NVIDIA A100 GPU node), we report primary native/non-native prompting outcomes on Belebele (500 samples/condition, temperature =0 =0=0, max tokens =48 =48=48) with direct GPU energy measurement. Table 4 reports task quality (F1), token usage, latency, and Joules.

| Model (native) | Prompt lang | Input tok | Output tok | Energy (J) | Latency (s) | F1 | Judge Acc |
|---|---|---|---|---|---|---|---|
| Llama-3.1 (EN) | EN | 203.79 | 8.09 | 38.29 | 0.247 | .433 [.40, .47] | .739 [.70, .78] |
| Llama-3.1 (EN) | ZH | 215.79 | 7.15 | 33.48 | 0.219 | .356 [.32, .39] | .742 [.70, .78] |
| Qwen2.5 (ZH) | ZH | 188.16 | 6.74 | 29.84 | 0.189 | .482 [.45, .52] | .716 [.68, .76] |
| Qwen2.5 (ZH) | AR | 221.16 | 8.42 | 36.46 | 0.235 | .436 [.40, .47] | .704 [.66, .74] |
| ALLaM (AR) | AR | 194.45 | 7.22 | 29.12 | 0.194 | .332 [.30, .37] | .712 [.67, .75] |
| ALLaM (AR) | ZH | 372.45 | 6.87 | 31.11 | 0.196 | .345 [.31, .38] | .662 [.62, .70] |
| EXAONE (KO) | KO | 225.04 | 12.82 | 53.89 | 0.381 | .325 [.29, .36] | .730 [.69, .77] |
| EXAONE (KO) | AR | 315.04 | 17.03 | 74.59 | 0.510 | .269 [.24, .30] | .685 [.65, .73] |
| Swallow (JA) | JA | 285.45 | 10.62 | 48.24 | 0.321 | .220 [.18, .26] | .645 [.60, .69] |
| Swallow (JA) | AR | 267.45 | 11.94 | 53.88 | 0.359 | .200 [.17, .24] | .632 [.59, .67] |
| Typhoon (TH) | TH | 366.33 | 27.28 | 119.66 | 0.807 | .107 [.08, .13] | .638 [.60, .68] |
| Typhoon (TH) | AR | 336.33 | 23.69 | 102.61 | 0.704 | .112 [.09, .14] | .576 [.53, .62] |
| YandexGPT (RU) | RU | 149.12 | 16.74 | 66.54 | 0.483 | .282 [.25, .31] | .736 [.70, .77] |
| YandexGPT (RU) | ZH | 150.12 | 15.53 | 60.54 | 0.444 | .289 [.26, .32] | .726 [.69, .76] |

Table 4: Experiment 4: local Belebele native/non-native prompting (500 samples/condition; NVIDIA A100). Token, energy, and latency values are means; brackets are 95% bootstrap CIs for F1 and judge accuracy.

#### Energy decomposition.

Within each model, prompt and completion token counts explain R^{2}=0.926 R2=0.926R^{2}=0.926– 0.989 0.9890.989 of per-sample GPU Joules. Fitted prompt-token costs are 0.019–0.046 J and completion-token costs are 4.128–4.511 J. Adding the non-native indicator changes R^{2} R2R^{2} by at most 0.000606. HC3-robust intervals nevertheless identify small residual effects for Llama ( -0.86 −0.86-0.86 J, 95% CI [-1.42,-0.31] [−1.42,−0.31][-1.42,-0.31]), Qwen ( -1.51 −1.51-1.51 J, [-2.10,-0.92] [−2.10,−0.92][-2.10,-0.92]), and Yandex ( -1.02 −1.02-1.02 J, [-1.72,-0.31] [−1.72,−0.31][-1.72,-0.31]); intervals for the other four models include zero. Token counts therefore mediate nearly all observed energy variation, although a small residual language-condition effect remains for three models. The mean EXAONE difference illustrates the decomposition: +20.7 +20.7+20.7 J comprises +1.7 +1.7+1.7 J from prompt tokens, +17.8 +17.8+17.8 J from completion tokens, and +1.1 +1.1+1.1 J residual. Typhoon’s -17.1 −17.1-17.1 J difference is likewise dominated by -15.3 −15.3-15.3 J from completion tokens, while ALLaM’s 178 additional prompt tokens (the Chinese wrapper) contribute only +3.1 +3.1+3.1 J. At these short lengths the regime is decode-dominated; longer contexts can shift the balance toward prefill.

At one million requests, native/non-native GPU-board energy is, in kWh (95% bootstrap CI): ALLaM 8.09 [7.69,8.49]/8.64 [8.12,9.18]; EXAONE 14.97 [13.85,16.16]/20.72 [19.16,22.32]; Llama 10.64 [10.08,11.19]/9.30 [8.77,9.83]; Qwen 8.29 [7.73,8.87]/10.13 [9.37,10.93]; Swallow 13.40 [12.34,14.52]/14.97 [13.78,16.19]; Typhoon 33.24 [31.72,34.78]/28.50 [26.80,30.17]; and Yandex 18.48 [17.15,19.82]/16.82 [15.59,18.11]. These setting-specific lower bounds exclude CPU, memory, and cooling energy and are not monetary price estimates.

The secondary local MLQA run (500 samples/condition; not tabulated) shows heterogeneous degradation. MLQA has no Korean, Japanese, Thai, or Russian split, so only ALLaM (Arabic) and Qwen (Chinese) read native-language passages; the other five models read English passages and differ only in wrapper language. Llama, Swallow (v0.3 here), and Typhoon are reported from a rerun, because their outputs in the initial run were malformed (Llama and Swallow generated to the token cap). Under the non-native wrapper, energy stays within 0.87–1.03 \times ×\times for Llama, Swallow, Typhoon, and Yandex, with F1 changes of at most 0.07. EXAONE uses 1.72 \times ×\times the energy (F1 0.687 \rightarrow →\rightarrow0.608), ALLaM (AR \rightarrow →\rightarrowZH) 2.43 \times ×\times with judge accuracy falling 0.775 \rightarrow →\rightarrow0.482, and Qwen (ZH \rightarrow →\rightarrowAR) 2.85 \times ×\times with F1 falling 0.577 \rightarrow →\rightarrow0.209; in all three the increase follows completion length (e.g., Qwen 13.3 \rightarrow →\rightarrow36.2 tokens).

## Discussion

The tokenization survey and its context-budget projection (Experiments 1–2) re-establish, on a matched corpus and tokenizer set, language-dependent overhead ratios of 0.94–8.14 \times ×\times. The novelty is not multilingual token inflation itself, which prior work already documented, but the measurement pipeline and decomposition connecting those disparities to context budgets, API tokens, latency, and direct GPU energy. Experiment 4 shows that prompt and completion lengths explain 92.6–98.9% of within-model energy variation and that decode dominates at the evaluated short lengths. The local results remain heterogeneous: non-native prompting produces Joules/sample ratios from 0.86 \times ×\times (Typhoon TH \rightarrow →\rightarrowAR) to 1.38 \times ×\times (EXAONE KO \rightarrow →\rightarrowAR), while the local MLQA penalties are largest for ALLaM and Qwen2.5, the two models reading native-language passages, moderate for EXAONE, and absent for the other four.

Energy differences are largely attributable to token counts, but quality differences are not similarly disentangled: prompt language, tokenizer alignment, and training-language competence all vary together. A controlled tokenizer-swap study is needed before assigning quality changes specifically to tokenization. The API case study shows F1 drops of up to 0.332 (EN MLQA: 0.779 [.75,.81] \rightarrow →\rightarrow 0.447 [.41,.49]), while judge accuracy changes far less; much of the F1 drop reflects answers given in the instruction language rather than the passage language.

Under token-based API pricing, non-native instruction wrappers that elicit more output tokens (2–40% on Belebele and 3–24% on MLQA in the API case study) directly increase operational cost, consistent with prior pricing-disparity analyses (Ahia et al. 2023). A GPU-free parallel-text audit measures context and prefill inequity, but cannot by itself predict generation energy because completion behavior dominates these short tasks. This conclusion applies to dense, non-reasoning models in the measured length range; mixture-of-experts and reasoning models are out of scope, although the same pipeline can separately measure their altered decode costs.

## Conclusion

Tokenization-induced overhead varies sharply across tokenizer families and language groups. On short prompts, separate prompt and completion counts explain nearly all measured energy variation, with decode tokens roughly two orders of magnitude costlier; small model-specific residual effects remain. The framework therefore connects parallel-text audits to context capacity, provider token budgets, and direct GPU-board energy. Limitations include API measurements without hardware observability, local telemetry limited to GPU-board power, short prompts, one hardware platform, dense non-reasoning models, an LLM judge without human validation, and quality confounding between tokenizer and training-language competence. The reported values are setting-specific and should not determine pricing or policy without broader replication.

## Ethical Statement

The efficiency disparities measured here affect Arabic, CJK, Indic, and Thai speakers and add to existing cost and resource disparities across languages (Ahia et al. 2023; Joshi et al. 2020). They arise from model and tokenizer design, not languages themselves, and can be mitigated through fairer encodings, vocabulary adaptation, byte-level models, and matched routing (Limisiewicz et al. 2024; Minixhofer et al. 2024; Xue et al. 2022).

## Acknowledgments

Generative AI tools (GitHub Copilot and Anthropic’s Claude) were used to assist with editing the manuscript and with writing the experiment and analysis code. The authors reviewed all content and take full responsibility for it.
