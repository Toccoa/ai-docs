# 原文存档｜Trace-Aligned Diagnostics for Agentic AI Pipelines

> 来源：arXiv:2612.05659v1（cs.AI）　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.05659
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Agentic AI systems are increasingly deployed within complex pipelines, where failures often arise from interactions across reasoning steps, tool calls, and external environments. In such settings, understanding system behavior requires diagnostics grounded in execution traces rather than post-hoc, high-level explanations. To assess this requirement, we study trace-aligned diagnostics for monitoring and debugging agentic AI pipelines. Using the TRAIL benchmark, we implement a lightweight span-level model that identifies and localizes failures, and compare its performance to LLM-based baselines. Our results show that trace-aligned methods outperform LLM-based approaches (0.48 vs. 0.39 category F1 and 0.61 vs. 0.55 localization accuracy on GAIA) without suffering from context-length issues, highlighting the importance of execution-grounded analysis for trustworthy AI systems.
Keywords:
Agentic AI, trace debugging, large language models (LLMs), trace diagnostics, AI Pipelines
I Introduction
Modern AI systems are increasingly deployed as part of end-to-end pipelines, where models interact with external tools, APIs, and dynamic environments over extended sequences of actions. In such settings, system behavior emerges from the interaction of multiple components rather than a single prediction, and failures often arise from subtle errors that propagate across steps. Ensuring the reliability and trustworthiness of these systems therefore requires not only accurate outputs, but also mechanisms for monitoring, diagnosing, and understanding failures at the level of execution.
Agentic AI systems exemplify this challenge. Unlike single-step predictive models, agentic systems operate over time, maintain internal state, invoke external tools, and adapt their behavior based on intermediate observations [1]. Their outputs emerge from temporally extended executions involving multiple interacting components. As a result, failures are often localized: an incorrect tool invocation, a misinterpreted observation, or an erroneous state update may propagate through subsequent steps and ultimately lead to incorrect outcomes. Identifying where and why such failures occur is essential for debugging, auditing, and improving agentic workflows.
Beyond one-off analysis, such diagnostic capabilities are essential for adaptive AI pipelines, where systems must be continuously monitored, debugged, and improved over time. Trace-aligned diagnostics provide a mechanism for maintaining transparency and observability across all stages of the agent lifecycle, from execution to evaluation and iteration.
Explainability techniques are often used to support understanding of AI systems, including feature attribution methods and more recently LLM-based natural-language explanations  [2, 3, 4, 5]. However, these approaches typically operate at a high level of abstraction and are not constrained by the system’s actual execution. In agentic settings, this can lead to explanations that are coherent but not faithful to the underlying sequence of actions, limiting their usefulness for debugging and system improvement. This limitation raises a fundamental question: are high-level explanation methods sufficient for diagnosing agentic systems, or is explicit alignment with execution traces required?
To answer this, we investigate diagnostic methods that operate directly over execution traces and produce outputs explicitly grounded in execution events, such as reasoning steps, tool invocations, and state transitions, while preserving temporal structure. This leads to the following research question:
RQ: How do trace-aligned diagnostic methods compare to high-level LLM-based approaches in supporting trace-level debugging of agentic AI systems?
In this work, we argue that diagnostic faithfulness should be a primary requirement for any diagnostic or explanation system operating over agentic AI pipelines. A diagnostic method that cannot reliably support failure localization or trace-level debugging is insufficient on its own for understanding agentic behavior, regardless of its narrative quality. From this perspective, trace-level diagnostics are not an auxiliary benefit of an explainable AI system, but a necessary condition for its adequacy in real-world agentic workflows.
We conduct an empirical comparison using the TRAIL benchmark [6], which provides execution traces annotated with error categories and locations. We evaluate methods on trace debugging tasks, treating debugging performance as a proxy for diagnostic faithfulness, and compare trace-aligned approaches with high-level LLM-based baselines.
II Related Work
Our work addresses the problem of trace debugging in agentic AI pipelines. We position it at the intersection of (i) methods for evaluating and diagnosing agentic AI systems, and (ii) trace- and log-based diagnostic approaches.
II-A Evaluating and Diagnosing Agentic AI Systems
The emergence of LLM-powered agents has enabled systems capable of performing complex, multi-step tasks involving planning, tool use, and interaction with external environments [7, 8, 9]. While these systems demonstrate strong task-level performance, understanding and diagnosing their behavior, particularly in failure cases, remains challenging.
A common approach relies on high-level interpretation, including natural-language explanations generated by LLMs or post-hoc analysis techniques [4, 5, 10]. These methods provide flexible and human-readable summaries, and are often used in evaluation and debugging workflows. However, they typically operate at a high level and are not explicitly grounded in the system’s execution process. As a result, they may produce plausible but unfaithful explanations, limiting their diagnostic utility.
II-B Trace-Based and Log-Based Diagnostics
To address these limitations, recent work has emphasized the importance of execution traces, logs, and telemetry for analyzing complex AI pipelines. In agentic settings, traces capture the sequence of actions, tool invocations, and intermediate states that can explain system behavior, enabling fine-grained analysis  [11, 12, 13].
Several approaches leverage LLMs to analyze such data, including applications in log analysis, root-cause diagnosis, and monitoring  [14, 15, 16, 17]. While effective in some contexts, these methods treat traces as unstructured inputs and rely on natural-language reasoning rather than explicitly exploiting their structured, execution-level properties.
The TRAIL benchmark [6] formalizes trace-level debugging as a task, requiring models to identify both error categories and their locations within execution traces. Results on TRAIL show that state-of-the-art LLMs perform poorly on this task, particularly in localization, highlighting a gap between high-level reasoning and execution-grounded diagnostic capability. Subsequent work has focused on improving LLM performance through prompting and architectural changes [18, 19].
II-C Research Gap
Despite growing interest in trace-level evaluation, most existing approaches rely on high-level reasoning over execution data. This raises a key question: whether improving high-level pipelines is sufficient, or whether effective diagnosis requires explicit alignment with execution traces.
In contrast to prior work, we investigate whether diagnostic performance fundamentally depends on such alignment. By empirically comparing LLM-based approaches with trace-aligned diagnostic methods on the same benchmark, we show that even simple execution-grounded models can substantially outperform high-level methods in trace debugging tasks. This highlights the importance of structured, execution-level analysis for diagnosing failures in agentic AI systems.
III Methodology
We formulate trace-level failure analysis in agentic AI systems as a diagnostic task operating over execution traces. Our goal is to evaluate whether methods grounded in execution-level information provide greater utility for debugging and monitoring agentic pipelines than high-level, post-hoc explanation approaches. Our methodological choices are guided by a key design principle: isolating the effect of trace alignment from model complexity. Rather than relying on large or highly expressive models, we intentionally adopt a lightweight and interpretable classifier to test whether diagnostic performance depends primarily on access to execution-level information. This allows us to attribute performance differences to representation and alignment with the trace structure, rather than to model scale or prompt engineering.
III-A Problem Setting and Task Definition
We consider an agentic system whose execution is recorded as a structured trace. Each trace consists of a sequence of spans corresponding to reasoning steps, tool invocations, and system operations.
Given a trace, the diagnostic task is to: (i) detect whether one or more errors are present, (ii) classify the error category from a predefined taxonomy, and (iii) localize each error to the responsible span(s).
This formulation reflects a realistic debugging scenario in which developers must identify both the nature and the source of failures. We treat performance on this task as a proxy for diagnostic faithfulness, i.e., the ability of a method to produce verifiable, execution-grounded insights into system behavior.

Fig. 1: Trace-aligned diagnostic pipeline. An execution trace is transformed into a structured Causal Execution Trace (CET) and processed at the span level to predict error categories and localize failures. The output is explicitly grounded in trace elements, enabling verifiable diagnostics.
III-B Benchmark
We evaluate our approach using the TRAIL benchmark [6], a dataset designed for trace-level reasoning and debugging in agentic systems. The dataset contains 148 traces comprising 1,987 OpenTelemetry spans, of which 575 are annotated with at least one error.
The traces are drawn from two complementary domains: GAIA [20], which focuses on open-world information-seeking and tool use, and SWE-Bench [9], which captures software engineering workflows. Each trace is annotated with both an error category and the exact span responsible for the failure.
Unlike traditional benchmarks that focus on input–output behavior, TRAIL requires reasoning over sequences of execution events, making it well suited for evaluating diagnostic capabilities in agentic pipelines.
III-C Trace Representation
Execution traces are recorded using OpenTelemetry and converted into a normalized Causal Execution Trace (CET) representation. Each trace is flattened into a temporally ordered sequence of spans, where each span represents a single execution step.
Each span includes:
•	• structural metadata (e.g., span_id, parent span, timestamps),

•	• semantic attributes (e.g., span kind, operation name, tool name, service),

•	• truncated input and output payloads.

Gold error annotations are mapped to spans via span_id, enabling precise supervision for both classification and localization. This representation ensures that all predictions are directly grounded in observable execution data.
An overview of the full trace-aligned diagnostic pipeline is shown in Figure 1, illustrating how execution traces are transformed into span-level representations and processed to produce category predictions and localized errors.
III-D Data Processing and Label Construction
We transform each trace into a span-level dataset. Each span is assigned a multi-hot label vector indicating the presence of one or more error categories. Since errors are sparse, we apply per-trace negative sampling during training: all positive spans are retained, while a limited number of negative spans are sampled per trace. This reduces class imbalance and computational cost while preserving trace structure.
Train and validation splits are created at the trace level to avoid leakage, ensuring that all spans from a given trace belong to a single split.
III-E Diagnostic Model
We implement a lightweight, trace-aligned diagnostic model operating at the span level. The model predicts error categories independently for each span using a one-vs-rest formulation.
Each span is represented using a combination of:
•	• Textual features: TF–IDF representations of span metadata and input/output content, optionally augmented with local neighbor context (preceding and following spans),

•	• Numeric and pattern-based features: indicators for error-related patterns (e.g., exceptions, rate limits, authentication failures), input/output lengths, and span-type flags (e.g., tool vs. LLM).

A logistic regression classifier is trained with class balancing to address label sparsity. This choice is deliberate: rather than maximizing predictive performance through model complexity, we aim to isolate the contribution of trace alignment. By using a simple linear model over sparse features, we reduce the risk that performance gains arise from implicit reasoning or model capacity, and instead test whether access to execution-level information alone is sufficient for effective diagnosis.
This provides a conservative evaluation setting: if a lightweight model can achieve strong performance on trace debugging, it suggests that the primary bottleneck lies in representation and alignment with execution traces, rather than in model sophistication.
III-F Inference and Aggregation
At inference time, the logistic regression classifier produces per-span probabilities for each error category. Trace-level predictions are obtained by aggregating span scores using a max operation, i.e., for each category, the trace-level score corresponds to the highest predicted probability among its spans. This reflects the structure of the task: a trace exhibits a given error category if any span contains that error, making max aggregation a natural and interpretable choice.
Error localization is performed by ranking spans according to their predicted probability for each category. This ranking-based formulation aligns with practical debugging workflows, where developers inspect a small set of likely failure points rather than relying on a single prediction.
Binary trace-level predictions are obtained via thresholding over the aggregated scores produced by the classifier. Thresholds are tuned on the validation set to account for class imbalance and fixed prior to evaluation to ensure comparability across methods.
III-G Baseline Comparison
We compare the proposed approach against LLM-based explainers, using results reported in the TRAIL benchmark and follow-up work [6, 19]. In these settings, LLMs are prompted to analyze execution traces and produce error diagnoses.
We primarily report the same evaluation metrics used in the TRAIL benchmark, namely category-level micro-F1 and location accuracy (which we also refer to as hit@1), in order to allow direct comparison with LLM-based baselines. In addition, we report localization hit@3 and hit@5 metrics to provide a more detailed analysis of model behavior, as more extenesively discussed in the results section.
We note that prompts, trace serialization, and decoding settings follow the referenced works and are not re-tuned in this study. This ensures that comparisons reflect differences in methodological approach rather than prompt engineering.
IV Experimental Setup
The experimental choices in this Section directly operationalize the design principles of Section III: trace-level splits (Section IV-A) prevent leakage as motivated in Section III-D; the choice of logistic regression over more expressive models (Section IV-C) isolates the contribution of trace alignment over model complexity as stated in Section III-E; and threshold tuning on the development set (Section IV-D) reflects the inference strategy outlined in Section III-F.
IV-A Data Processing
We construct a span-level dataset from CET traces by mapping gold annotations (gold_errors) to spans via span_id, yielding multi-hot labels per span. To control dataset size and mitigate imbalance, we apply per-trace negative sampling: all positive spans are retained, while up to 10 negative spans are sampled per positive span within the same trace. For validation and evaluation, negative sampling is disabled so that all spans are scored.
Train/dev splits are created at the trace level using GroupShuffleSplit (dev_size=0.2, seed=0), ensuring no trace-level leakage.
IV-B Feature Representation
Each span is encoded using a combination of textual and numeric features.
Textual Features.
We serialize each span by concatenating its name, kind, tool_name, service, and input/output fields. Neighbor context augments this representation with metadata from adjacent spans (preceding and following), providing local execution context without requiring full-trace serialization. Text is featurized using TF–IDF with word n-grams in the range
and min_df=2.
Numeric and Pattern-Based Features.
We include a small set of interpretable indicators: (i) regex-based flags capturing common execution patterns (e.g., errors, exceptions, rate limits, authentication failures), (ii) input/output length features, and (iii) structural indicators such as tool usage and span type (LLM vs. non-LLM). These features are concatenated with TF–IDF representations via sparse stacking.
IV-C Model and Optimization
We train a span-level one-vs-rest logistic regression classifier with class-weighted loss to address label imbalance. Class balancing is applied independently for each binary classifier in the one-vs-rest formulation, with weights inversely proportional to class frequency. Optimization uses L-BFGS, which provides stable convergence for high-dimensional sparse features. Alternative stochastic solvers such as SAGA [21] were explored but exhibited less stable validation behavior under sparse positives and negative sampling. All model hyperparameters are summarized in Table I. Most hyperparameters follow standard defaults from the scikit-learn logistic regression implementation, with only minimal adjustments (e.g., class weighting and maximum iterations) to ensure convergence under class imbalance. Preliminary experiments over a small range of alternative settings showed no significant performance differences. We therefore retain default configurations to prioritize reproducibility and isolate the effect of trace-aligned representations.
TABLE I: Hyperparameters of the span-level diagnostic model.
Component
Setting
Classifier
One-vs-rest logistic regression
Solver
L-BFGS
Regularization
ℓ
\ell_{2}
C
=
C=1.0
Class weighting
balanced
Negative sampling
10 negatives per positive span
TF–IDF n-grams
Max TF–IDF features
Neighbor context
Enabled
Dev split size
20% (trace-level)
Threshold tuning
Dev set, macro-F1
IV-D Inference and Thresholding
The classifier outputs per-span probabilities for each error category. As illustrated in Fig. 1, trace-level scores are obtained via max aggregation over spans, while localization is performed by ranking spans according to predicted probability.
Binary trace-level predictions are produced via thresholding over the aggregated scores. Thresholds are tuned on the development set using a grid search to account for class imbalance and score calibration. We consider two strategies: (i) a single global threshold shared across categories, optimized for macro-F1 over a predefined range, and (ii) per-category thresholds, each independently tuned to maximize per-class F1.
The use of per-category thresholds is motivated by the heterogeneous prevalence and difficulty of error categories, which can lead to poorly calibrated probabilities under a single global threshold. Unless otherwise stated, we report results using the thresholding strategy that yields the best validation performance, with thresholds fixed prior to evaluation to avoid overfitting.
V Results
Following the TRAIL benchmark, we report trace-level category F1 and localization accuracy (hit@1) as the primary metrics for comparison with prior work. Category F1 is reported using a micro-averaged formulation, reflecting performance under class imbalance. In addition, we report hit@k (
k
∈
{
}
k\in\{3,5\}
) to provide a more detailed view of localization behavior.
V-A Comparison with LLM Baselines
We first compare the diagnostic performance of our trace-aligned model against LLM baselines, using the benchmark-standard metrics (Tables II and III). All LLM results are taken directly from the TRAIL benchmark [6] and subsequent work [19].
TABLE II: Comparison of LLM baselines to our trace-aligned model, GAIA benchmark. Higher is better for both metrics.
Model
Cat. F1
Loc. Acc.
TRAIL (GAIA)- High-level LLM explanations
LLaMA-4-Scout-17B-16E-Instruct [6]
LLaMA-4-Maverick-17B-128E-Instruct [6]
GPT-4.1 [22] [6]
OpenAI o1 [23] [6]
OpenAI o3 [24] [6]
Anthropic Claude-3.7-Sonnet [25] [6]
Gemini-2.5-Pro-Preview-05-06 [26] [6]
Gemini-2.5-Flash-Preview-04-17 [26] [6]
FAGI-AgentCompass [19]
Low-level trace-aligned model
Span-level linear classifier (TF-IDF + structure)
TABLE III: Comparison of LLM baselines to our trace-aligned model, SWEBench benchmark. Higher is better for both metrics. CLE indicates models that failed to produce valid predictions due to insufficient context length.
Model
Cat. F1
Loc. Acc.
TRAIL (SWEBench)- High-level LLM explanations
LLaMA-4-Scout-17B-16E-Instruct [6]
LLaMA-4-Maverick-17B-128E-Instruct [6]
GPT-4.1 [22] [6]
CLE
CLE
OpenAI o1 [23] [6]
CLE
CLE
OpenAI o3 [24] [6]
CLE
CLE
Anthropic Claude-3.7-Sonnet [25] [6]
Gemini-2.5-Pro-Preview-05-06 [26] [6]
Gemini-2.5-Flash-Preview-04-17 [26] [6]
FAGI-AgentCompass [19]
Low-level trace-aligned model
Span-level linear classifier (TF-IDF + structure)
Across both GAIA and SWE-bench, the trace-aligned model consistently outperforms LLM-based baselines on the benchmark metrics. On GAIA, it achieves a category F1 of 0.476 compared to 0.389 for the strongest LLM baseline, Gemini-2.5-Pro, representing a 22% relative improvement, while improving localization accuracy to 0.613. Although FAGI-AgentCompass [19] achieves slightly higher localization accuracy on GAIA (0.657 vs. 0.613), this comes at the cost of substantially lower categorization performance (0.309 vs. 0.476), suggesting that its localization gains may reflect a different optimization trade-off rather than superior overall diagnostic capability.
The performance gap is larger on SWE-bench, where the proposed model reaches 0.594 category F1 and 0.469 localization accuracy, outperforming all LLM baselines that produce valid predictions. Notably, several LLMs fail entirely on SWE-bench due to insufficient context length (CLE), as reported in the TRAIL benchmark. This is not a marginal limitation: it represents a structural failure mode that prevents these models from producing any diagnostic output on longer traces, regardless of their reasoning capability. The span-level architecture of the trace-aligned model is inherently immune to this problem, as it processes traces decomposed into individual spans rather than serializing the full trace into a single context window. This architectural advantage is likely to become more pronounced as agentic traces grow longer and more complex in real-world deployments.
We emphasize that LLM results are inherited from prior work and reflect the evaluation setup of the TRAIL benchmark. While more advanced LLM pipelines (e.g., chunking or retrieval-based approaches) may mitigate context limitations, these results highlight a fundamental challenge for high-level, sequence-based methods when applied to long, structured execution traces.
In contrast, the trace-aligned approach operates at the span level, decomposing execution traces into localized units. This avoids reliance on a single global context window and enables consistent performance even for long or complex traces.
V-B Localization Performance and Diagnostic Resolution
We next examine localization performance in greater detail. Table IV reports hit@k metrics, which measure whether the correct error span appears among the top-
k
k
ranked spans for a given error category.
TABLE IV: Localization performance of the trace-aligned model. Hit@k reports whether the gold error span appears among the top-
k
k
ranked spans for a given (trace, category) pair.
Dataset
hit@1
hit@3
hit@5
GAIA
SWE-bench
While hit@1 reflects strict localization accuracy, allowing additional candidate spans substantially improves performance. In particular, hit@5 exceeds 80% on both GAIA and SWE-bench, indicating that the correct failure point is typically ranked among a small set of highly probable spans. This behavior is desirable in practical debugging settings, where developers inspect a shortlist of candidate locations rather than relying on a single prediction. These results indicate that localization errors are often near-misses and that the model produces well-calibrated diagnostic rankings.
V-C Interpretability of Learned Features
To assess whether the model learns semantically meaningful diagnostic patterns, we inspect the highest-weighted features for each error category. Across categories, the top-ranked features consistently correspond to domain-relevant terms, tool names, library identifiers, and error-specific lexical cues.
For example, in the GAIA subset, the authentication errors category is dominated by features such as 403, error 403, and URL-related tokens, reflecting access control failures in execution traces. Similarly, context handling failures are characterized by tool-specific terms such as page_down and associated argument patterns, indicating improper handling of tool state or pagination context. Other categories exhibit comparable alignment between learned features and intuitive failure modes. These results suggest that the model captures meaningful diagnostic patterns directly from execution traces, despite its simplicity.
V-D Computational Cost and Practicality
In addition to diagnostic performance, the proposed approach offers substantial computational advantages. Training and inference rely on a lightweight linear model over sparse features and can be performed entirely on CPU. Inference for a single trace typically completes in under one second, including feature extraction and localization. By contrast, LLM-based methods require full-trace serialization and autoregressive generation, often incurring inference times of several seconds to tens of seconds per trace, depending on model size and API latency. This efficiency makes trace-aligned methods well suited for large-scale evaluation and deployment in practical debugging pipelines.
VI Discussion
VI-A Answering the Research Question
Our results provide a clear answer to the research question: trace-aligned methods outperform high-level LLM-based approaches on both error categorization and failure localization. On GAIA, the span-level classifier achieves a category F1 of 0.476 versus 0.389 for the strongest LLM baseline, and a localization accuracy of 0.613. On SWE-bench, the advantage is more pronounced (F1: 0.594), with several LLMs failing entirely due to context length constraints. These findings confirm that execution-grounded alignment is not merely beneficial but necessary for reliable trace-level diagnostics in agentic AI pipelines. High-level natural language reasoning, even from frontier models, is insufficient as a standalone diagnostic mechanism.
VI-B Match and Contribution
Agentic AI systems represent a rapidly emerging deployment paradigm, and the ability to monitor, diagnose, and correct their behavior is becoming a practical necessity for organizations relying on them. Yet tooling for managing these systems at the execution level remains underdeveloped. This work contributes directly to addressing that gap: by demonstrating that lightweight, trace-aligned methods can reliably identify and localize failures in complex agentic pipelines, we provide a concrete and deployable path toward more manageable and trustworthy AI systems.
Beyond the technical results, the broader implication is that effective governance of agentic AI does not necessarily require large, expensive models. A simple, interpretable classifier grounded in execution traces can outperform frontier LLMs on diagnostic tasks, completing inference in under one second per trace. This has practical value for teams that need to monitor agentic systems continuously and at scale, without incurring the latency and cost of LLM-based analysis. Trace-aligned diagnostics thus offer a realistic foundation for building operational oversight into agentic pipelines from the ground up.
VII Conclusion
VII-A Limitations
Several limitations should be considered when interpreting the results. First, the proposed approach may benefit from explicit lexical signals present in execution traces, such as error messages, status codes, or exception strings. While these signals are valid components of real-world debugging, they may partially simplify the task compared to failure modes that do not produce explicit error indicators (e.g., incorrect tool selection or suboptimal reasoning with successful executions). Future work could include controlled ablations (e.g., masking explicit error tokens) to better quantify the reliance on lexical cues and generalize to subtler failure modes, where explicit error indicators are insufficient.
Second, the evaluation relies on a relatively small benchmark, and results may be sensitive to data splits and threshold selection. Although we follow the standard TRAIL protocol, additional robustness analysis across multiple splits or larger datasets would strengthen confidence in the findings.
We also acknowledge that LLM baselines in [6] are evaluated in a zero- or few-shot prompting setup. Fine-tuned or retrieval-augmented LLM pipelines may narrow the performance gap. However, our goal is not to establish an upper bound for LLM-based methods, but rather to test whether a simple, trace-aligned model can match or exceed their out-of-the-box diagnostic performance, creating a setting reflective of common deployment scenarios where fine-tuning labeled trace data may be limited or unavailable.
Finally, cross-domain generalization remains challenging. Models trained on one subset of the dataset (e.g. only GAIA) show reduced performance on others. The cross-domain performance drop indicates that some learned patterns are domain-specific rather than reflecting universally generalizable diagnostic signals. This is expected given the structural differences between open-world information-seeking traces (GAIA) and software engineering workflows (SWE-bench). Improving cross-domain robustness, through domain-invariant feature representations or multi-task training, remains an open challenge.
VII-B Concluding Remarks
This work studies diagnostic methods for agentic AI systems through the lens of trace-level analysis. By comparing large language models with trace-aligned approaches on the TRAIL benchmark, we show that high-level, natural-language LLM explanations are insufficient for reliably identifying and localizing execution-level failures. In contrast, trace-aligned methods provide stronger and more consistent diagnostic performance, even when implemented using simple models. These results suggest that effective system understanding in agentic settings requires mechanisms grounded in execution rather than post-hoc narratives. Trace-level diagnosis with identification of error categories and failures localization emerges as a practical and necessary capability for debugging, auditing, and improving agent behavior.
VII-C Future Work
Looking forward, trace-aligned diagnostics can be extended through structured representations such as knowledge graphs, as well as through integration with LLMs to produce outputs that are both verifiable and communicative. More broadly, grounding system analysis in execution traces provides a promising direction for building more reliable, debuggable, and trustworthy AI pipelines in real-world deployments. Such methods also enable continuous monitoring and iterative improvement of agentic systems, supporting adaptive pipelines where transparency is preserved throughout a system’s lifecycle. Furthermore, the current evaluation is purely quantitative and does not assess whether diagnostic outputs are actionable or useful to developers in practice. Future work can include a user study involving practitioners debugging agentic systems with and without trace-aligned diagnostics, aiming to provide valuable evidence of real-world utility.
Acknowledgements
Research work reported in the paper was funded via Horizon Europe project AIXPERT, ID 101214389.