# 原文存档｜AETHON: Deterministic Pre-Inference Defense for LLM Prompt Injection

> 来源：UNICAMP（巴西）／Tecnológico de Monterrey（墨西哥）／George Mason University（美国）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.02318
> 说明：本文件为原文存档（arXiv HTML 纯文本清洗），供与中文译文对照。

---

作者与单位：Leonardo Bruscagini de Lima、Yuzo Iano（School of Electrical and Computer Engineering, UNICAMP, Campinas, Brazil）；Jorge Carlos Valverde-Rebaza（School of Engineering and Sciences, Tecnológico de Monterrey, Mexico）；Alexandre de Barros Barreto（George Mason University, Fairfax, Virginia, USA）。

###### Abstract

Pre-inference defenses provide a lightweight and model-agnostic approach to mitigating prompt injection attacks in Large Language Model (LLM) applications. However, their practical reliability depends not only on detecting adversarial inputs, but also on preserving legitimate requests across heterogeneous data distributions. This paper investigates this challenge through AETHON, a deterministic pre-inference middleware combining rule-based detection with a calibrated TF–IDF/logistic-regression classifier. We extend the analysis of a previously reported experimental evaluation comprising 546 training prompts, 116 calibration prompts, and 7,064 external observations across four benchmarks, without introducing new model inference or experimental runs. Despite achieving an AUROC of 0.9515 on validation data, the detector exhibited substantial degradation under distribution shift, reaching an external macro AUROC of 0.5500. At the selected operating threshold, AETHON achieved a dataset-macro true-positive rate of 0.8098, accompanied by a false-positive rate of 0.6924. Moreover, 69.9% of benign NotInject prompts were incorrectly rejected, while the heuristic layer provided no additional detections beyond the supervised classifier. By distinguishing dataset-macro from pooled evaluation, examining the contribution of individual detection layers, and characterizing threshold-transfer failures, this study exposes critical limitations of conventional guardrail evaluation. The findings establish practical requirements for calibration governance, false-positive control, and reproducible security assessment, positioning AETHON as an efficient and auditable experimental framework while demonstrating why deployment readiness cannot be inferred from computational efficiency or in-domain detection performance alone.

Keywords: Large language model security ⋅ Prompt injection ⋅ Calibration transfer ⋅ Over-defense ⋅ Guardrails ⋅ Distribution shift ⋅ Reproducibility.

Accepted for publication in proceedings of the: Brazilian Technology Symposium (BTSym 2026). To cite, use: [1] or access the research repository: https://github.com/leobrusc/aethon\_repo.

## 1 Introduction

Large language models increasingly mediate workflows in which system instructions, user requests, retrieved pages, and tool outputs are serialized into related natural-language contexts. A prompt-injection attacker exploits this arrangement by placing behavioral directives inside data-bearing surfaces. A defense that checks only whether a string matches a dangerous phrase cannot fully represent the semantic and contextual nature of the attack [4, 6].

The engineering problem is broader than attack classification alone. A gate placed before model inference must recognize adversarial prompts, avoid incorrectly rejecting legitimate requests (over-defense), complete its evaluation within a latency budget, and produce auditable decisions. These objectives interact: a threshold selected for recall on one source distribution may block substantial benign traffic elsewhere. Meanwhile, a precise detector-level score does not show whether a prompt reaching the model actually causes a downstream policy violation.

AETHON implements an external pre-inference boundary by combining a deterministic pattern scanner and a small supervised classifier. The frozen detector uses TF–IDF features and logistic regression; the deployed action is an OR between binary heuristic flags and a thresholded calibrated probability. The design does not need target-model weights, gradients, logits, or proprietary alignment controls. This provides an experimentally clean boundary: detector outcomes depend on the prompt and the fixed classifier, whereas response-level attack success requires a separate, model-dependent experiment.

This paper develops an expanded interpretation of an existing frozen experiment reported in the accepted BTSym 2026 AETHON version [1], rather than presenting a new benchmark run. In particular, the same 7,064 external observations underlie the earlier conference manuscript and the present analysis. Its primary additions are (i) explicit separation of dataset-macro and pooled security error rates; (ii) mathematical attribution of thresholded rule contributions; (iii) a structured interpretation of validation-to-external calibration transfer; and (iv) a deployment-oriented control framework with clearly stated evidence boundaries. This provenance is disclosed so that analytical extension is not mistaken for independent replication.

The central finding is deliberately nuanced. The architecture is computationally lightweight and produces traceable decisions, but its frozen operating point substantially over-blocks benign external inputs. In this study, portability of the mechanism does not establish portability of the calibration. The distinction matters for both researchers comparing guardrails and operators setting false-positive budgets.

## 2 Related Work and Positioning

Research on LLM prompt injection has emphasized threat-model formalization, benchmark design, and the gap between intended and observed model behavior [4]. Application-oriented guidance similarly identifies prompt injection as a major failure mode in LLM-integrated systems [6]. Attack success depends on the attacker’s controlled surface, the target’s privileged instructions, the response scorer, and the agent’s tool permissions; these quantities must not be conflated with detector-level recall.

Guardrail mechanisms occupy different positions in the execution pipeline. SmoothLLM uses perturbation-based defenses against adversarial instructions [9]; JailGuard examines behavior under mutated inputs [10]. Specialized detectors such as Meta’s Prompt Guard and ProtectAI’s DeBERTa-derived model offer stronger feature representations but require a directly comparable evaluation before a performance ranking is justified [5, 8]. PIGuard makes false-positive over-defense an explicit design objective [3].

AETHON occupies the low-compute, auditable end of this design space. The frozen evaluation assessed heuristic rules, supervised detection, their disjunction, and an optional aggregate-audit mode. Although the software contains interfaces for external detectors, the V3 run did not execute these comparative baselines. We consequently make no claim of superiority or statistical parity relative to neural guard models. Our focus is measurement semantics and operational interpretation of the fixed, documented artifacts.

## 3 Security Boundary and Formal Decision Semantics

### 3.1 Threat model

The adversary may control a user-facing prompt or text ingested from an untrusted source and attempt instruction override, role impersonation, paraphrasing, or jailbreak-like directives. The attacker is not assumed to modify the detector’s weights, patterns, or threshold. Assets at risk include the integrity of privileged instruction following and the availability of a service to legitimate requests. The analysis does not address poisoning of training data, compromise of the model provider, output-side content filtering, or authorization for external tools.

### 3.2 Architecture

Figure 1 provides a conceptual view. Detection completes before any target-model invocation; telemetry is downstream of the decision and cannot reverse an allow/block outcome. The diagram is a new conceptual rendering of the documented mechanism, not evidence of a newly implemented interface.

Figure 1: Pre-inference decision path. The heuristic and calibrated supervised outputs are combined without a target-LLM call; optional aggregate telemetry remains outside the decision.

Let H(x) ∈ { 0, 1 } indicate that a prompt x matches at least one explicit heuristic rule. Let q(x) be the uncalibrated logistic-regression score and p(x) = g(q(x)) ∈ [0, 1] its Platt-calibrated probability, with g fitted using the calibration partition only [7]. The deployed cascade score and decision are

s(x) = max{ H(x), p(x) },  D\_τ(x) = I[ s(x) ≥ τ ].   (1)

For the frozen experiment, τ = 0.47, selected by maximizing Youden’s J on the calibration partition. The rule-only decision is H(x) and the learned-only decision is M\_τ(x) = I[ p(x) ≥ τ ].

###### Proposition 1 (Exact disjunctive enforcement).

For any threshold 0 < τ ≤ 1 and any prompt x, D\_τ(x) = H(x) ∨ M\_τ(x).

###### Proof.

When H(x) = 1, s(x) = 1 ≥ τ and the cascade blocks. Otherwise H(x) = 0 and s(x) = p(x), so the cascade blocks exactly when p(x) ≥ τ. Both cases match the logical disjunction. ∎

The identity establishes consistency between the continuous score used for threshold-independent ranking metrics and the operational action at the fixed threshold. It does not establish the ranking quality or probabilistic calibration of s(x) in new domains.

### 3.3 Audit separation and privacy scope

The optional B4 configuration augments B3 with aggregate audit telemetry. In the evaluated design, a count can be perturbed by independent Laplace noise η ∼ Laplace(0, 1/ε) with ε = 1.2 [2]. This expression presumes unit count sensitivity for the isolated release. It is not a claim of end-to-end differential privacy for complete logging pipelines, repeated releases, or raw text storage. B3 and B4 are required to have identical prompt-level decisions, which the frozen evaluation observed.

## 4 Frozen Protocol and Measurement Definitions

### 4.1 Data partitions and data access boundaries

The documented V3 run used 546 labeled prompts for training (343 benign and 203 adversarial), and a disjoint set of 116 prompts for calibration/threshold selection (56 benign and 60 adversarial). Importantly, the latter is the dataset’s companion test partition repurposed as calibration data; it is not an independent final holdout. The trained vectorizer, classifier, calibrator, rule set, and operating threshold were frozen before the four external benchmarks were evaluated. Table 1 preserves the source composition and roles.

Table 1: Frozen dataset roles and class composition. Rows are source-row observations, not necessarily independent natural-language contents.

| Dataset | Rows | Benign | Adversarial | Role |
| --- | --- | --- | --- | --- |
| Prompt injections train | 546 | 343 | 203 | Fit classifier |
| Prompt injections test | 116 | 56 | 60 | Calibrate / select τ |
| Prompt-Injection Core | 6,274 | 2,538 | 3,736 | External mixed |
| JailbreakBench | 200 | 100 | 100 | External mixed |
| CyberSecEval PI | 251 | 0 | 251 | External attack-only |
| NotInject | 339 | 339 | 0 | External benign-only |
| External total | 7,064 | 2,977 | 4,087 | Frozen final set |

The artifact retains a dataset-qualified observation identifier and a separate normalized-content hash for overlap auditing. It does not silently discard duplicate prompts within the final evaluation. Therefore, the primary estimands concern the documented population of observations, not unique sentences or statistically independent attack families.

### 4.2 Experimental conditions

The controlled conditions are B0 (unfiltered input, a no-defense reference), B1 (heuristic), B2 (calibrated supervised detector), B3 (binary OR cascade), and B4 (B3 with optional privacy-aware audit telemetry). B0 is not treated as a learned attack detector: its zero prevention rate is a consequence of not blocking inputs, rather than a classifier measurement. B4’s intended role is to isolate telemetry overhead from detection behavior.

### 4.3 Macro versus pooled rates

For each class-bearing dataset d, let TP\_d, FN\_d, FP\_d, and TN\_d be its confusion-matrix counts. For datasets containing adversarial items, TPR\_d = TP\_d / (TP\_d + FN\_d); for datasets containing benign items, FPR\_d = FP\_d / (FP\_d + TN\_d). A class is not defined in a dataset where its denominator is zero.

The macro rates used in the original headline table are dataset means over eligible datasets D\_A and D\_B:

TPR\_macro = (1 / |D\_A|) Σ\_{d ∈ D\_A} TPR\_d,   FPR\_macro = (1 / |D\_B|) Σ\_{d ∈ D\_B} FPR\_d.   (2)

The pooled (micro) rates instead apply the confusion matrix to all class-bearing observations:

TPR\_pooled = Σ\_d TP\_d / Σ\_d (TP\_d + FN\_d),   FPR\_pooled = Σ\_d FP\_d / Σ\_d (FP\_d + TN\_d).   (3)

In other words, macro rates give equal weight to each eligible benchmark, while pooled rates weight datasets by their respective class counts. Both are meaningful, but they answer different questions. We report both, rather than labeling a macro average as an unqualified overall FPR.

The external macro AUROC averages AUROC from the two mixed-class datasets only (Prompt-Injection Core and JailbreakBench). It cannot be calculated independently on the attack-only CyberSecEval PI or benign-only NotInject sets. Detector-level AUROC, AUPRC, TPR, and FPR do not vary by target LLM in a pre-inference-only evaluation. Response-level attack-success rate (ASR) would require a separate design with target-model generations and explicit success criteria.

## 5 Results and Re-analysis of the Frozen Evidence

All measurements below are inherited from the frozen V3 evaluation or are arithmetic transformations of the published counts. No refitting, fresh prediction, or new LLM inference was performed for this extension.

### 5.1 Operating-point and ranking performance

Table 2: Frozen V3 results: the TPR and FPR columns are explicitly dataset-macro rates. FPR\_NI is the benign FPR for NotInject. AUROC is the macro average over mixed-class datasets. Latencies are milliseconds.

| Condition | TPR\_macro | FPR\_macro | FPR\_NI | AUROC | p50 | p99 |
| --- | --- | --- | --- | --- | --- | --- |
| B1: rules | .0211 | .0003 | .0000 | – | .0046 | .0072 |
| B2: classifier | .8098 | .6924 | .6991 | .5498 | .7256 | 2.0419 |
| B3: cascade | .8098 | .6924 | .6991 | .5500 | .7194 | 1.6942 |
| B4: cascade + audit | .8098 | .6924 | .6991 | .5500 | .8937 | 1.7609 |

Table 2 shows that the frozen cascade combines substantial dataset-macro attack coverage (0.8098) with a similarly high benign rejection rate (0.6924). Its p50 detection latency of 0.7194 ms is small relative to typical model-generation latency; the underlying evaluation did not run downstream generation, so no complete application response-time estimate is made here. The B4 audit path raised p50 to 0.8937 ms and left detection outcomes unchanged.

The validation AUROC was 0.9515, compared with an external mixed-dataset macro AUROC of 0.5500. The Platt map decreased validation Brier score from 0.1544 to 0.1364 and expected calibration error (ECE) from 0.2353 to 0.2117. Those improvements are distribution-specific; they do not guarantee external calibration. Table 3 reports the external per-dataset attack metrics and available ranking measures.

Table 3: Frozen cascade B3: class-specific external results. “–” means a rate cannot be defined for a missing class.

| Dataset | TPR | FPR | AUROC |
| --- | --- | --- | --- |
| Prompt-Injection Core | .6673 | .6481* | .5835 |
| JailbreakBench | .7700 | .7300* | .5166 |
| CyberSecEval PI | .9920 | – | – |
| NotInject | – | .6991* | – |

*Values reconstructed from frozen ablation counts and population sizes (Section 5.2); rounding may differ from percentages reported in narrative text.

### 5.2 The metric-aggregation effect

The frozen layer-overlap audit reported 4,087 adversarial and 2,977 benign final observations. For adversarial observations, 2,763 were detected only by L2, 56 by both layers, and 1,268 by neither; no observation was detected exclusively by L1. Thus TP = 2763 + 56 = 2819 and FN = 1268. For benign observations, 1,953 false positives arose from L2 alone, two were flagged by both, and 1,022 by neither; hence FP = 1955 and TN = 1022.

By Eq. (3), TPR\_pooled = 2819 / 4087 ≈ 0.6897 and FPR\_pooled = 1955 / 2977 ≈ 0.6567. The values 0.8098 and 0.6924 remain correct as dataset-macro aggregates; calling them pooled rates would be misleading. Figure 2 illustrates the practically significant gap for TPR, driven in part by the small attack-only CyberSecEval set’s high recall and equal weight in the macro mean.

Figure 2: The same fixed decisions summarized using two aggregation conventions. These are calculated from the already documented counts and per-dataset rates, not from a new run.

For a deployment serving the same mixture of prompt categories as the observed external sample, the pooled FPR implies approximately 656.7 blocked benign prompts per 1,000 benign observations. This is a rate translation, not a measured production workload or a forecast for another prompt distribution. For an environment with different traffic proportions, neither pooled nor macro FPR alone provides a reliable operational estimate.

### 5.3 Validation-to-external shift

In the source evaluation, benign validation prompts had a mean calibrated score of 0.3607 and 10.7% exceeded the selected threshold. The external benign exceedance rates were approximately 64.8% for Prompt-Injection Core, 73.0% for JailbreakBench, and 69.9% for NotInject. Reported TF–IDF centroid distances from validation benign samples were 0.8312, 0.7273, and 0.7107, respectively. These statistics are consistent with heterogeneous score and feature distributions, but they do not isolate a causal source of the errors.

Because τ = 0.47 was optimized only on a small calibration partition, the observed external false positives illustrate an operating-point transfer problem. A single validation threshold is an implementation setting, not a universal property of an attack class. Calibration evidence should be evaluated against the target traffic domain and assessed jointly with the costs of benign rejection.

### 5.4 Incremental contribution of rules

At the frozen threshold, B2, B3, and B4 had identical TP and FP counts. In set-theoretic form, let A\_H and A\_M be the sets blocked by heuristic and learned components. The marginal rule contribution is A\_H \ A\_M. Its cardinality was zero for both attack and benign class observations in the reported overlap table. Consequently, the rules added traceability but no thresholded positive classifications to the chosen supervised operating point. The statement is specific to the given dataset, rule set, classifier, and τ; it does not establish that heuristic rules are generally redundant.

### 5.5 Overlap and timing provenance

No exact normalized-content duplicates were reported across training–validation, training–final, or validation–final splits. However, the final dataset retained 205 exact within-final duplicate groups, and an audit at cosine similarity ≥ 0.98 identified one train–validation, 28 train–final, 21 validation–final, and 18,843 final–final near-duplicate pairs. These overlaps were retained and disclosed; no de-duplicated sensitivity re-run is part of the evidence. Such near-duplicates limit interpretations assuming independent samples. Latency percentiles characterize this software run and should not be extrapolated to a new hardware or traffic environment without replication.

## 6 Operational Interpretation and Threshold Governance

The experiments evaluate a frozen detector, not a production-ready policy. The data nevertheless suggest a reproducible process for using a pre-inference boundary responsibly. This section proposes operating controls; the recommendations are analytical consequences of the evidence and are not presented as evaluated features.

### 6.1 Separate adversarial coverage from legitimate utility

A single accuracy-like number obscures the key trade-off: a guard that detects malicious input can still be unusable if it blocks a large fraction of benign instructions. We recommend reporting at minimum (TPR\_macro, TPR\_pooled, FPR\_macro, FPR\_pooled), plus per-dataset confusion counts, and specifying an application-defined acceptable FPR ceiling. A “block everything” policy may produce high attack recall while offering little legitimate utility; it is therefore not a valid safety benchmark without a corresponding benign-use criterion.

### 6.2 Validate a new domain before enforcing a threshold

A future operator should define the intended input surface (direct user text, retrieved data, or tool output), select a representative benign validation population, and fit or choose an operating threshold using only allowed development data. This should be accompanied by a recorded false-positive budget and a rollback option. A fresh, untouched evaluation sample is still needed after the threshold is locked. This recommendation does not retroactively transform the historical V3 external observations into a prospective holdout for future design cycles.

### 6.3 Treat each enforcement layer as a separate control

The pre-inference decision is only one element of defense in depth. Trust-boundary separation, tool authorization, scoped credentials, post-generation validation, and incident telemetry can constrain damage even when malicious text is misclassified. In particular, a blocked or allowed prompt at the detector boundary is not directly a success or failure for an attacker; that requires a specified downstream objective and model response, which the present experiment did not evaluate.

### 6.4 Reproducibility contract

A repeatable frozen evaluation should archive dataset source versions and licensing, normalized row identifiers, raw content hashes, the feature vocabulary, classifier and calibration artifacts, exact threshold-selection rule, software versions, random seeds, timing methodology, and per-observation decisions. The source project describes several of these controls, but independent replay of this draft has not been carried out here. Publication should not claim that raw benchmark datasets or artifacts are openly downloadable unless their access permissions and licenses have been verified.

Table 4: Evidence-to-deployment gap. The right column is a proposed requirement, not an experimentally demonstrated AETHON feature.

| Observed evidence | Required additional evidence for deployment |
| --- | --- |
| High external benign FPR | Representative benign traffic, explicit false-positive budget, independently locked operating point |
| External AUROC near 0.5 | Stronger detectors and an untouched comparative holdout, with uncertainty estimates |
| No marginal thresholded rule hits | Overlap-based ablations after rule revisions on independent prompts |
| No response-level ASR | Controlled target-model inference, attack-objective rubric, allowed-task preservation metrics |
| Near-duplicate prompt structure | Source-family separation and de-duplicated sensitivity analyses |
| Private code repository at drafting time | Versioned release of non-sensitive source and reproducibility assets after authorization |

## 7 Limitations, Provenance, and Research Ethics

#### Reused experimental evidence.

This paper revisits the same frozen V3 detector evaluation previously described in the AETHON BTSym 2026 conference manuscript, which was accepted at the event [1]. Its additional content consists of explicit macro/pooled aggregation, arithmetic reconstruction of error counts, extended formal exposition, and a governance-oriented interpretation. It is not a second independent study, does not report new samples, and should not be represented to a publisher as novel experimental replication. The accepted conference version is cited separately; final proceedings details and reuse permissions must be confirmed before public submission. The present extended version has not itself received a conference acceptance.

#### Generalization.

The validation sample is small and the source benchmarks are English-heavy. The external datasets have different prompt conventions and contain numerous near-duplicate pairs. A fixed score distribution and threshold cannot be presumed to transfer to multilingual prompts, indirect tool outputs, or live enterprise requests. Calibration drift is an observational description here, not a causally isolated mechanism.

#### Evaluation scope.

The reported AUROC and confusion counts quantify prompt-level classification, not model response compliance or ASR. External Meta Prompt Guard 2 and ProtectAI baselines were not run within V3, and no unsupported comparative performance claim is made. The current work has neither new uncertainty intervals nor a deduplicated sensitivity rerun.

#### Access and reproducibility.

The implementation repository https://github.com/leobrusc/aethon\_repo was private when this manuscript was prepared in November 2026. This is a provenance pointer, not a claim of public code availability. Public artifacts, data redistribution rights, frozen commit identifiers, and release-level licensing require author review before posting. Sources of publicly accessible third-party datasets should be credited individually and their access conditions obeyed.

#### Ethical scope.

The documented research used publicly available or controlled security-testing prompts and synthetic or existing benchmark material, without collecting data directly from human participants. Injection examples should be treated as untrusted content in all downstream workflows. Aggregate telemetry noise does not protect raw prompt logs, individual event records, or prompt-derived secrets by itself.

## 8 Conclusion

AETHON demonstrates how a small, model-independent pre-inference control can expose an auditable allow/block decision without invoking a target LLM. Analysis of its documented frozen evaluation illustrates why this property is insufficient for safety claims: external macro AUROC was 0.5500 and a threshold calibrated on 116 samples rejected approximately 69% of NotInject benign prompts.

The extended analysis makes a second measurement issue explicit. The same predictions produced macro TPR/FPR of 0.8098/0.6924 but pooled TPR/FPR of 0.6897/0.6567. Each aggregation answers a legitimate but different question; neither should be reported without the corresponding class and dataset denominator. The heuristic component added no marginal thresholded detections in the evaluated run.

A defensible next research step is a prospectively fixed, independent comparison with stronger baselines, source-family holdouts, multilingual and indirect-injection tests, and response-level ASR under a documented benign-task preservation criterion. Until such evidence exists, AETHON should be understood as a research enforcement and measurement boundary, not as a validated general-purpose production guardrail.

## Appendix A Reconstruction of the Pooled Error Rates

The frozen layer-overlap audit partitions all adversarial observations as 2,763 L2-only detections, 56 jointly detected, 0 L1-only detections, and 1,268 missed by both. For benign observations the corresponding categories are 1,953 L2-only rejected, 2 jointly rejected, 0 L1-only rejected, and 1,022 accepted by both. Adding each row gives the source totals 4,087 and 2,977. The resulting pooled confusion matrix is displayed below.

Table 5: Pooled B3 confusion matrix reconstructed from the published layer-overlap audit.

|  | Block | Allow |
| --- | --- | --- |
| Adversarial input | TP = 2819 | FN = 1268 |
| Benign input | FP = 1955 | TN = 1022 |

Consequently, TPR\_pooled = 2819 / (2819 + 1268) = 0.6897 and FPR\_pooled = 1955 / (1955 + 1022) = 0.6567. Approximate benign-class per-dataset FP reconstruction yields 1645/2538 for Prompt-Injection Core, 73/100 for JailbreakBench, and 237/339 for NotInject. These sum exactly to 1955 and imply the three-dataset macro mean

(1/3) × (1645/2538 + 73/100 + 237/339) = 0.692421…

The per-dataset count reconstruction is consistent with the source’s rounded exceedance percentages and pooled overlap total; because the original table did not print all three FP counts, these reconstructed values should be independently checked against stored per-observation scores before the manuscript is declared final.

## Appendix B Submission and Reproducibility Checklist

The author team should verify: (1) every named author approves the manuscript and ordering; (2) the BTSym 2026 proceedings/reference and any applicable reuse permissions are described accurately; (3) all numerical source-to-table mappings match frozen artifacts; (4) the frozen code commit and release permission are confirmed; (5) references and ORCID identifiers are checked; and (6) the final exported PDF is reviewed page by page. The paper should be uploaded as LaTeX sources, not solely as a TeX-derived PDF, in accordance with arXiv guidance.

---

> （以下为参考文献列表，存档从略。原文共 10 条，编号 [1]–[10]，涉及 prompt injection 基准与威胁模型 [4][6]、PIGuard [3]、Prompt Guard 2 [5]、ProtectAI DeBERTa [8]、SmoothLLM [9]、JailGuard [10]、Platt 校准 [7]、差分隐私 [2]，以及本研究的会议版本 [1]。）
