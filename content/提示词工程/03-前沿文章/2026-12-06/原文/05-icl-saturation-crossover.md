# 原文存档｜When Does Fine-Tuning Overtake Prompting? An Accuracy and Cost Analysis of Small Language Models on Narrow Tasks

> 来源：arXiv 2612.05231（University of Freiburg 等）　｜　日期：2026-12-03（arXiv 提交）
> 原文链接：https://arxiv.org/abs/2612.05231
> 说明：本文件为原文存档（arXiv HTML 清洗），供与中文译文对照。

---

###### Abstract

When small language models (SLMs) are deployed for narrow tasks, adapting them with a small number of labeled samples can substantially improve performance. Three adaptation families compete in this regime: in-context learning (ICL), parameter-efficient fine-tuning, and automatic prompt optimization (APO), yet no prior study compares all three at matched conditions. We compare three ICL selection strategies, fine-tuning using LoRA with per-task hyperparameter optimization, and the APO method GEPA across 17 narrow tasks, three Qwen3 model sizes, and data budgets up to 200 labeled samples. ICL sample efficiency largely saturates by 25–50 examples regardless of selection strategy, while fine-tuning keeps improving across the full budget range. Averaged over our task suite, approximately 50 labeled samples suffice for fine-tuning to overtake all ICL strategies, with the crossover occurring earlier on 0.6B and 1.7B than on 4B, although task category can shift or reverse this ordering. GEPA, in our configuration, is not competitive. A throughput-calibrated two-component cost analysis shows that, under single-task serving with merged adapters, data availability rather than deployment volume is the main driver of the cost-optimal method.

### 1 Introduction

Language models are increasingly deployed not only as general-purpose assistants but as specialized components for tasks like extracting dates from invoices, generating structured API calls, and redacting personally identifiable information. We call such workloads narrow tasks: each operates in a fixed, narrow domain with the same type of input, the same type of output, and the same procedure on every instance. Cross-sample variation lies in surface form alone, not in what the sample asks the model to do. This contrasts with broad benchmark tasks such as MMLU, where each sample requires different subject-matter knowledge, or GSM8K, where each sample is a distinct reasoning problem. Classification with a small label set is narrow by this definition. Small language models (SLMs) enable more cost-efficient and low-latency inference, since a 0.6B to 4B model can run on a single consumer-grade GPU in a local compute infrastructure. To adapt SLMs to a narrow task, three adaptation families compete: in-context learning (ICL), where demonstrations are provided at inference time; parameter-efficient fine-tuning, here LoRA (Hu et al., 2022), which updates low-rank weight matrices while the base model stays shared; and APO, which searches over natural-language instructions (Pryzant et al., 2023; Agrawal et al., 2026).

Existing comparisons operate in adjacent regimes. ICL scaling has been characterized at 7B and above (Agarwal et al., 2024; Bertsch et al., 2025), with non-monotonic scaling documented across model families (Hu et al., 2025; Zou et al., 2025), while ${\leq}$4B evidence is limited to broad benchmarks and classification, with heterogeneous or declining results (Bohnet et al., 2025; Zou et al., 2025). Fine-tuning remains effective at small model scales where ICL fails. Break-even budgets range from ${\sim}$16 to over 100 samples depending on task type and optimization protocol (Mosbach et al., 2023; Pecher et al., 2025; Bohnet et al., 2025). APO has been evaluated predominantly at 7B and above (Agrawal et al., 2026; Cui et al., 2025), with degradation reported at 3B–8B (Shim et al., 2026). Inference costs scale with prompt length (Gim et al., 2024), yet no prior work decomposes setup and per-query costs across deployment volumes for method comparison. The closest comparisons differ from our regime in several dimensions at once. Bohnet et al. (2025) test one size (Gemma-3 4B) without hyperparameter optimization (HPO), APO, or cost analysis, and Pecher et al. (2025) compare 110–125M encoders with classification heads against 7–13B decoders on classification only. The only narrow tasks in this literature are classification, the smallest instruction-tuned targets in the ICL and fine-tuning comparisons are 3.8–4B, and no study measures all three families under matched conditions. Extended related work is provided in Appendix A.

That PEFT can beat ICL with few samples is known from classification-style benchmarks (Liu et al., 2022; Mosbach et al., 2023). We test it where SLM deployment decisions are made: ${\leq}$4B models, narrow tasks beyond classification, and a setup vs. per-query cost decomposition. To our knowledge, this is the first matched comparison of ICL (three selection strategies), LoRA (27-config HPO), and the APO method GEPA across 17 narrow tasks, three Qwen3 model sizes (0.6B, 1.7B, 4B), and data budgets of 5–200 samples. Several tasks are agentic subtasks (function calling, tool use), all models fit a single local GPU, and we report reliability signals (seed agreement, per-category deviations, GEPA’s train-test gap). Our three findings summarize this suite rather than set universal thresholds:
- •

On narrow tasks, ICL saturates at 25–50 examples while LoRA keeps improving. On the 4B model, optimal ICL selection from a pool of 200 barely outperforms a random set of 10. LoRA continues to gain across the full data range on all model sizes.
- •

On average, approximately 50 labeled samples suffice for LoRA to overtake all ICL strategies. By $N{=}$50, LoRA exceeds the best ICL strategy on every model size in the 17-task mean, with the crossover occurring earlier on 0.6B and 1.7B than on 4B, where the gap is significant only from $N{=}100$. Format following and code are exceptions where ICL or GEPA stay competitive.
- •

Under our serving assumptions, the cost-optimal method is determined mainly by data budget. With a throughput-calibrated setup vs. per-query cost decomposition and merged single-task LoRA serving, data budget crossing ${\sim}$50 samples drives the method transition, with deployment volume secondary. GEPA is never cost-optimal.

Code, configurations, prompts, task datasets, and per-task results are available at https://github.com/automl/prompting-vs-finetuning-slm.

### 2 Experimental Setup

We compare five methods: three ICL selection strategies, LoRA, and GEPA, across 17 narrow tasks spanning seven categories (function calling, classification, text extraction, format following, text modification, code generation, PII redaction; Table 1), three Qwen3 model sizes (Qwen Team, 2025), and data budgets $N\in\{5,10,25,50,100,200\}$ labeled samples. All methods share identical data splits: $N$ training samples drawn from the pool with a separate seed and a fixed test set of 300 samples. The primary metric is accuracy: the fraction of test samples evaluated as correct. Results are averaged over two independent seeds (train/validation draws). Task descriptions and evaluators are in Appendix C. All target models are served via vLLM (Kwon et al., 2023) on NVIDIA A6000 48 GB GPUs at temperature 0 with thinking disabled: Qwen3-0.6B, 1.7B (both with YaRN (Peng et al., 2024) context extension to 128K), and 4B-Instruct-2507.

> Table 1: The 17 narrow tasks, grouped by category. Each task has a fixed test set of 300 samples and a pool of at least 1,000 training candidates. Real: published data used directly. Synthetic: LLM-generated samples (sources in Appendix C.2).

| Category | Tasks | # | Data |
| Function calling | ACEBench Hard, ACEBench Medium, SmartHome, GitAssistant | 4 | Synthetic |
| Classification | TREC (5 classes), E-Commerce (4), Injury (7) | 3 | Real |
| Text extraction | Currency, Dates | 2 | Synthetic |
| Format following | Emoji, Emoji+List | 2 | Synthetic |
| Text modification | Replace, Delete, Insert-Before | 3 | Synthetic |
| Code | Text2SQL, Docstring | 2 | Synthetic |
| PII redaction | PII | 1 | Synthetic |

##### In-context learning

We evaluate three ICL strategies that differ in how demonstrations are selected from the training pool. All-samples includes every available training example in the prompt. CV-greedy runs 5-fold cross-validated greedy forward selection: each fold iteratively adds the single candidate that maximizes validation accuracy (stopping when no candidate improves), then aggregates examples across folds by total marginal contribution and returns up to 30 top-ranked examples as a fixed subset. RAG embeds all candidates and test queries with BAAI/bge-m3 (Chen et al., 2024a) and selects the $k{=}10$ nearest neighbors per test query by cosine similarity. All-samples prompts fit the context in every configuration except ACEBench Hard at $N{=}200$ on 0.6B and 1.7B (${\sim}$143K tokens vs. 131K). These two cells are excluded, so their All-samples means cover 16 tasks. All-samples and CV-greedy produce static prompts while RAG produces dynamic prompts that vary per query.

##### Automatic prompt optimization

We use GEPA (Agrawal et al., 2026), a reflective prompt optimizer built on DSPy (Khattab et al., 2024), that iteratively mutates task instructions using LLM-generated feedback from OpenAI gpt-oss-120b as the reflection model. We run in simple mode (no chain-of-thought) with up to 20 full evaluation iterations and $k{=}2$ cross-validation. The fold whose optimized prompt scores highest on the full training set is selected as the representative result. The optimized prompt is a fixed-length instruction deployed without in-context examples.

##### Fine-tuning

We fine-tune with LoRA (Hu et al., 2022) using the Unsloth (Han and Han, 2023) framework and a rank of 64 ($\alpha{=}r$) on all linear layers. We search a 27-configuration grid: learning rate $\in\{10^{-4},\,3{\times}10^{-4},\,5{\times}10^{-4}\}$, batch size $\in\{2,4,8\}$, epochs $\in\{2,4,8\}$. Each configuration is evaluated with 5-fold cross-validation, yielding 135 training runs per (model, task, $N$, seed) combination. The best configuration is selected by mean validation accuracy across folds, and its best fold checkpoint is evaluated on the test set. Training uses AdamW with weight decay 0.1, constant learning rate, and response-only loss masking. We tune LoRA per task because its accuracy depends strongly on the learning rate (Biderman et al., 2024; Lee et al., 2026), and the comparison studies we survey do not report systematic hyperparameter tuning, so default configurations may understate fine-tuning and shift the crossover we measure. CV-greedy and GEPA are tuned through their own mechanisms, namely demonstration selection and instruction search. Optimization budgets are therefore not matched: LoRA uses 135 training runs per setting, RAG a fixed $k{=}10$, CV-greedy at most 30 demonstrations, and GEPA 20 full evaluations (40 on 0.6B, Appendix E.3). The HPO share of LoRA’s advantage is small at $N\geq 50$: a single fixed configuration stays within 1 to 4 pp of the per-task oracle on validation (Appendix E.2).

##### Cost model

We decompose total deployment cost as $C_{\text{total}}(Q)=C_{\text{setup}}+Q\cdot c_{\text{query}}$, where $Q$ is the number of deployment queries. All-samples has zero setup cost. CV-greedy pays a selection-rollout cost in target-model tokens. Per-query cost for the ICL strategies scales with the number of demonstrations in the prompt. LoRA’s setup cost covers HPO in GPU hours, and per-query cost is minimal because the adapter is merged into the base weights before deployment. GEPA’s setup cost covers target-model and reflection-model tokens during optimization, and its per-query cost is the fixed optimized instruction. Per-query cost uses each test query’s measured prompt tokens, and outputs are normalized to the average gold-answer token length across methods (per-task token statistics in Appendix C.7). Target-model tokens are converted to USD via measured vLLM throughput on a single NVIDIA A6000 48 GB GPU and conversion to GPU hours. GPU hours are priced at $1.09/hr. GEPA’s reflection-model tokens are priced at API rates ($0.15/Mtok input, $0.60/Mtok output). Prefix caching is enabled for static strategies. Because RAG prompts vary per query and therefore cannot be prefix-cached, RAG is excluded from the cost analyses. The cost results thus assume single-task, single-user (concurrency 1) serving on one A6000 with merged adapters and prefix caching. They do not cover energy, memory, or edge hardware, and cover latency only through the time-to-first-token measurements in Figure 5. Full methodology is provided in Appendix C.

### 3 Results

> Figure 1: Mean accuracy by method, model size, and data budget. Test accuracy averaged across 17 narrow tasks (2 seeds) for all five methods (three ICL strategies, LoRA, GEPA), three Qwen3 sizes, and data budgets $N{=}$5–200, one panel per $N$. Error bars show the standard error of the mean across the 17 tasks, so they reflect task heterogeneity rather than seed or split uncertainty.

##### ICL saturates, fine-tuning scales

Figure 1 shows how methods differ in exploiting training data. All-samples peaks early and then degrades on 0.6B and 1.7B as demonstrations accumulate in the context window. Selective ICL strategies (CV-greedy, RAG) avoid this degradation but plateau quickly: on ${\leq}$1.7B models, CV-greedy barely improves past a pool of 25–50 samples. Even on 4B, CV-greedy’s full gain from 5 to 200 samples is less than LoRA’s gain from 5 to 50. Only LoRA continuously improves with more data, gaining substantially across the full budget range on all model sizes.

LoRA’s advantage over every ICL strategy grows monotonically with the data budget (Figure 1). CV-greedy narrows the deficit relative to All-samples, but the gap to LoRA still widens with more data. Notably, on the 4B model, optimal example selection from a pool of 200 barely outperforms a random set of 10 examples, bounding the value of ICL selection strategies.

##### ICL and LoRA interact oppositely with model scale

The two adaptation paradigms exhibit opposite interactions with model scale (Figure 1). Under All-samples ICL, the accuracy gap between model sizes widens as training data increases, because 0.6B and 1.7B degrade while 4B plateaus. Under LoRA, the gap narrows sharply: all models improve, and 4B has less room to gain. Each model exhibits an apparent accuracy ceiling under LoRA (0.6B ${\approx}$0.87, 1.7B ${\approx}$0.91, 4B ${\approx}$0.94), with 2–4$\times$ more training data compensating for one model-size step below that ceiling.

##### Task category shifts the ranking

The 17-task mean hides category-level deviations (Appendix E.1). LoRA is indispensable on text modification and PII redaction (up to $+$66.6 pp on 0.6B). On format following, selective ICL stays ahead of LoRA at every $N$ on 1.7B, and on 4B GEPA matches or beats LoRA for $N\geq 10$. GEPA also outranks every ICL strategy on classification from $N{=}25$ on 0.6B and 1.7B, and on code at most budgets of that range. On 4B, methods converge near per-category ceilings.

> Figure 2: Cost-accuracy Pareto frontiers at three deployment volumes. Each panel shows all (method, model, $N$) configurations at $Q{=}$1K, 10K, and 100K queries. Circled points and the connecting step line mark the Pareto frontier. Accuracy is the mean over 17 tasks.

##### The cost-accuracy frontier shifts with deployment volume

Figure 2 shows the cost-accuracy Pareto frontier at three deployment volumes. At low volume ($Q{=}$1K), ICL clusters at the cheap end of the frontier: LoRA’s HPO setup cost dominates its total, so ICL is simultaneously cheaper and more accurate on 4B. At high volume ($Q{=}$100K), this reverses: once the setup cost is amortized, LoRA dominates. A fine-tuned 1.7B then matches or exceeds 4B All-samples ICL accuracy at roughly one-third the cost.

CV-greedy is a strict Pareto improvement over All-samples at $N\geq 100$, achieving both lower cost and higher accuracy by avoiding prompt bloat. GEPA is Pareto-dominated at all but one operating point ($Q{=}$10K, 1.7B at $N{=}$200). Either ICL is cheaper at comparable accuracy or LoRA is more accurate at comparable cost. A doubled GEPA budget on 0.6B gains 0.7 to 4.6 pp but never overtakes selective ICL or LoRA (Appendices E.3, E.6). Under dynamic adapter serving, LoRA’s per-query cost roughly doubles on 4B, and at $Q{=}$100K ICL and GEPA hold the frontier up to ${\sim}$$18 (Appendix E.5).

> Figure 3: Cost-optimal method by data budget and deployment volume. Stars mark the cheapest configuration within tolerance at each operating point (top: 2%, bottom: 5%). Dollar amounts above stars show cost savings over the highest-accuracy candidate. Model size and $N$ below a star indicate the selected configuration uses fewer samples than the budget allows.

##### Deployment volume barely moves the decision boundary

Figure 3 shows the cost-optimal method at each operating point defined by tolerance, data budget, and deployment volume. The selected method is almost entirely determined by the data budget: across both 2% and 5% tolerance, the same method is optimal at all deployment volumes for nearly every budget level. At 2% tolerance, LoRA becomes cost-optimal once approximately 50 labeled samples are available, regardless of whether deployment involves 1K or 100K queries. At 5% tolerance, CV-greedy extends the ICL-preferred regime to approximately 50 samples before LoRA takes over. At 2% tolerance with 50 or more samples, LoRA is simultaneously the most accurate and cheapest option, leaving no cost tradeoff. At 5% tolerance, one exception emerges: at high deployment volume, a fine-tuned 1.7B reaches within tolerance of 4B accuracy at substantially lower cost ($-$$17.24, Figure 3).

Appendix E adds analyses of task category, per-task HPO, Qwen3-8B/14B ICL, doubled-budget GEPA, LoRA+GEPA, adapter serving, and GEPA’s train-test gap.

### 4 Limitations

External validity. We use one model family (Qwen3), and the 4B checkpoint (Instruct-2507, native 256K context) differs from the YaRN-extended 0.6B and 1.7B models, confounding size with checkpoint. The method ordering may transfer to other architectures, but thresholds such as the ${\sim}$50-sample crossover may not, and LoRA saturation beyond 200 samples is open. Of the 17 tasks, 14 use template-like synthetic data without label noise, input drift, or changing output formats, which may favor fine-tuning. We study agentic subtasks, not end-to-end agents, and do not measure capability loss after fine-tuning.

Statistics. Results use two seeds, which agree closely (each method’s 17-task mean shifts by 1.1 to 1.7 pp on average). Error bars reflect variation across tasks. A bootstrap over tasks and seeds gives 95% intervals for the gap between LoRA and the best ICL strategy that exclude zero from $N{=}10$ on 0.6B, from $N{=}25$ on 1.7B, and only from $N{=}100$ on 4B. On 4B at $N{=}50$, the gap is $+3.4$ pp $[-0.7,8.8]$, and LoRA beats All-samples, the best ICL strategy at that budget, on 11 of 17 tasks.

Methods and costs. Budgets are unmatched (Section 2), GEPA runs without chain-of-thought from handcrafted prompts, and thinking is disabled. Tuned ICL, larger GEPA budgets, or other APO methods could raise the ceilings we report. LoRA uses the best fold checkpoint ($4N/5$ samples), which is conservative for LoRA. Accuracy is binary even where evaluators carry partial credit. Costs hold only under the serving assumptions of Section 2.

Sensitive data. The PII task is synthetic and scored by exact match only, without analysis of missed entities (false negatives) or of performance across languages, name origins, or demographic groups. Our results do not show that any method is suitable for redacting real sensitive data.

### 5 Conclusion

We compared ICL, LoRA, and GEPA for ${\leq}$4B language models across 17 narrow tasks. On average, ICL saturates by 25 to 50 examples and GEPA as configured is not competitive, while LoRA keeps scaling and overtakes ICL at ${\sim}$50 labeled samples (on 4B, reliably only from 100), where it is also the cheapest option under merged single-task serving. Task category and serving mode can move this switch point.
