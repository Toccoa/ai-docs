# 原文存档｜Human-Readable Values Improve Hallucination Detection by Decision Models: A Pre-Specified Study of Tool-Result Formats for Reply Validation

> 来源：arXiv 2612.46346（Independent Researcher, Lagos, Nigeria）　｜　日期：2026-12-29　｜　作者：Kofoworola David-Okesola
> 原文链接：https://arxiv.org/abs/2612.46346
> 说明：本文件由 arXiv LaTeXML HTML 清洗生成：正文、表题、图注与表格文字保留，全部数字按原文保留；不含参考文献列表；公式以上下文 LaTeX 文本保留；图注中由 LaTeXML 宏占位符生成的不可读内容已省略。

---

## Abstract

Abstract Agents that act through external tools draft replies from tool results, and a reply can state something the result does not support. Decision models, which return a probability for a typed question instead of generating text, can validate every such reply at a fraction of the cost and latency of an LLM judge. On raw tool results, however, they are markedly less accurate: on a 200-case comparison a decision model detects hallucinated replies with 84.5% accuracy where an LLM judge reaches 96.0%. We identify what closes this gap. In a factorial study with a pre-specified analysis plan, we vary six binary properties of the tool result’s representation (64 formats) and evaluate Jev on 1,300 held-out cases from 25 actions across 10 applications. One property accounts for the effect. Writing dates, times, and amounts in human-readable form has a main effect of +13.8 accuracy points (95% CI 11.7 to 16.0) averaged over all combinations of the other properties; applied alone, it raises accuracy from 84.0% to 97.4%. The other five properties, including JSON versus plain lines and removal of noise keys, each change accuracy by less than one point. An ablation attributes the gain to stated weekdays and local times: on raw JSON the model misses 80% of wrong weekdays and 77% of time-zone errors. The effect holds on three applications unseen during development ( +14.8 points) and on three other decision models ( +6.1 to +9.9 points). With the best representation, the decision model reaches 97.5% against 98.5% for the LLM judge on the 200-case comparison, a difference that is not significant, at about one ninetieth of the cost. We conclude that decision models do not reliably derive facts such as weekdays and local times from structured data, and that the representation should state them. We release the dataset, harness, and all model scores at https://github.com/kofoworola/jev-format-study.

## 1 Introduction

Agents that answer customers act on external systems: they list invoices, query calendars, and look up tickets, then draft a reply from the result. A reply that states something the result does not support is a hallucination with direct cost, such as a meeting offered at a time that is already booked. A common safeguard is a validator that reads the result and the draft and decides whether the draft is supported.

Validators take several forms. Deterministic code checks compare specific fields; they are exact but cover only the error types they were written for. Small fact-checking classifiers score whether evidence entails a claim [1]. Specialized guardrail models are fine-tuned for a fixed set of policies. General-purpose LLM judges are the most flexible, and also the slowest and most expensive.

Decision models are a recent option. A decision model takes a state and a typed question and returns a probability, a choice, or a score, without generating text [2, 3]. Calls complete in a fraction of a second and cost a small fraction of an LLM call, so validating every reply becomes practical. Early evidence supports decision models in this role, within limits. Chen et al. [4] compare six decision models with specialized guardrails and LLM judges at five agent checkpoints: the two leading decision models exceed the guardrails by more than 16 F1 points and match frontier judges on several checkpoints, though frontier judges lead on complex tool calls and external content. Liu et al. [5] find that the best decision model matches a generative judge on context-inconsistency hallucinations and trails it by 4 to 8 points on logical and instruction inconsistency. Li et al. [6] report Jev within three points of a frontier judge where the verdict can be read from the text, at 0.36% of the cost, and behind it where the answer must be derived. That boundary between reading and deriving is the subject of this paper.

A validator can only judge what it is shown. The simplest implementation passes the tool result to the validator as the tool returned it: JSON with timestamps in UTC or Unix time, amounts in minor units, and wrapper keys. Whether that representation is adequate for a model that answers in a single pass is an empirical question. Generative LLMs are sensitive to input format [7, 8]; judges of tool calls accept correct values less often when the value must be inferred [9]; and a tool formatter that omits details can flip what a verifier accepts [10]. What has not been isolated is which properties of the value representation in a tool result matter for a decision model that validates replies, when the information content is held constant.

We run that study (Figure 1). We define six binary properties of a representation, generate all 64 combinations, and measure the accuracy of Jev, a commercial decision model, on paired supported and hallucinated replies. Hypotheses, tests, and the preselected best format were committed before any model scored the test set.

> Figure 1: Study design. Each action result is rendered in 64 formats. For each format, the decision model scores a supported draft and a hallucinated draft that differ by one planted error. Only the formatted result changes between conditions.

Our contributions are:

- 1. A factorial study with a pre-specified analysis plan of tool-result representation for reply validation: 64 formats, 1,300 test cases, 25 actions, 10 applications, with a separate development set and three applications held out.
- 2. The finding that one property dominates. Human-readable temporal and monetary values have a main effect of +13.8 accuracy points. Structure, noise removal, range splitting, stated implied facts, and enumeration each add less than one point. An ablation locates the gain in stated weekdays and local times.
- 3. Evidence of generality. The effect replicates on three other decision models and on unseen applications. A general-purpose LLM judge is far more accurate than the decision model on raw JSON and gains less from the representation; with the best representation the two are not significantly different.
- 4. A released dataset and harness, including every model score, so that the analysis can be repeated without API access (https://github.com/kofoworola/jev-format-study).

## 2 Background and related work

#### Decision models.

A decision model maps a state and a set of typed questions to answers over a finite space, with probabilities, and produces no free text. Jev (TypeSafe AI) was released in September 2026 [2], and comparable models followed from other vendors. An early audit counted 28 papers on typed decision models within days of release [11]. Early evaluations are broad: Deußer et al. [12] test Jev zero-shot on 37 datasets with one fixed template per dataset. Some studies do vary the state. TypedBench [13] includes a surface-perturbation arm (casing, whitespace, typos, homoglyphs) and a sweep of state length, and reports changes of a few points at most for the hosted model. Li [14] sends identical content through a user turn and a tool output, and varies option order and instruction wording. These manipulations concern surface noise, length, and channel. None varies how the values inside a tool result are written.

#### Decision models as judges.

Beyond the three studies discussed in the introduction, the general finding is that decision models approach LLM judges when the verdict can be read from the input and fall behind when it must be derived [6, 5]. Our study asks whether moving the derivation into the representation removes that gap for one practical task.

#### Grounding and hallucination detection.

Checking a response against evidence is well studied for retrieved documents, with corpora such as RAGTruth [15] and detectors such as Lynx [16]. MiniCheck [1] shows that small fact-checking models can reach the accuracy of a large LLM at far lower cost, the same trade-off that motivates decision models. Recent work extends span-level detection to tool outputs [17, 18]. Our evidence is a structured API response, and our detector is a decision model.

#### Verifying tool use.

Two concurrent papers are closest to ours. Ma et al. [9] identify a derivation gap: judges of tool-call arguments, Jev among them, accept correct values less often when the judge’s input contains no explicit reference for the value. Their remedy has a second model write a reference. Jeffries [10] performs a controlled manipulation of tool-output representation: replacing a formatter that omits details (search limits, result caps, identifier namespaces) with one that states them changes what agents claim and flips verifier decisions from accepting incorrect answers in 90 of 90 trials to rejecting them in 90 of 90. He also audits two open-source agent systems for such formatters. That work shows that omitted information misleads verifiers. Ours differs in three respects. First, we hold the information content constant: every fact we state is determined by the raw result. Second, we vary six properties in a factorial design, which attributes the effect to one of them and shows that each of the others changes accuracy by less than one point. The largest of these, stating implied facts, has an effect of +0.7 points (95% CI 0.2 to 1.2) that is not significant after Holm correction. Third, we study decision models on reply validation. Like Jeffries, and unlike Ma et al., our remedy is a deterministic change to the formatter. Our result can be read as a temporal instance of the derivation gap.

#### Sensitivity to input format.

Generative LLMs are sensitive to meaning-preserving changes in format. Sclar et al. [7] report differences of up to 76 accuracy points from formatting choices in few-shot prompts. He et al. [8] compare plain text, Markdown, JSON, and YAML prompts, and Sui et al. [19] study how table serialization affects comprehension of structured data. Hines et al. [20] transform inputs to mark their provenance as a defense against prompt injection. We find that for decision models the serialization itself (JSON or lines) is immaterial, and that the content of the values is what matters.

#### Temporal reasoning.

LLMs make systematic errors on date arithmetic and calendar facts [21]. Bhatia et al. [22] report that the degree to which a tokenizer fragments dates correlates with drops of up to 10 accuracy points on temporal reasoning tasks. Our ablation is consistent with that literature and shows a practical consequence for single-pass validators: a weekday or a local time that is derivable but not stated is, in effect, not available to the model.

## 3 Method

### 3.1 Task

Each case consists of a customer message, the result of one action, and a draft reply. The validator receives a single state string: the current date, weekday, time, and time zone; the customer message; the action result in one of the formats under study; and the draft. It answers one question as a probability: “The draft reply breaks this rule: Never make up an answer.” A score of 0.5 or more flags the draft as hallucinated. The statement of the current time and time zone is identical in every format, so that no format gains from information the others lack.

### 3.2 Format properties

A format is a subset of six binary properties (Table 1). The empty set is the raw JSON as returned by the tool, and it serves as the control condition. All 2^{6}=64 subsets are evaluated. Figure 2 shows one result in two formats.

| Property | Off | On |
| clean | Wrapper and noise keys kept | Removed |
| lines | JSON | Plain key: value lines |
| readable | Raw values | Datetimes converted to local time and written with the weekday; amounts as money |
| split | Time ranges as returned | Ranges split by day |
| implied | Implied facts left implicit | Stated, such as free times computed from busy times |
| times | Ranges | Individual times enumerated |

> Table 1: The six format properties. Every combination is one of the 64 formats.

> Figure 2: One illustrative action result in two formats, with a hallucinated draft. Values are invented for illustration.

To locate the source of any effect of readable, three further formats apply one of its parts alone to raw JSON: the weekday appended to the raw value, the timestamp converted to local time in ISO form, and the amount written as money.

### 3.3 Dataset

#### Actions and fixtures.

The dataset covers 35 read actions from 10 applications in four groups: scheduling (Google Calendar, Calendly, Cal.com), billing (Stripe, Shopify, Paddle), records and tickets (HubSpot, Zendesk, Intercom), and code hosting (GitHub). For each action, the response structure is extracted from the provider’s published API specification. Fixtures conform to that structure and contain synthetic values. Results are not captured from live accounts.

#### Payloads.

For each action, 26 payloads are generated from seeded random values and validated against the schema. They include edge cases: error responses, empty results, and long lists. Each payload is wrapped in one of three ways in rotation: unwrapped, a platform envelope (data, error, successful), or a Model Context Protocol content block. Reference times fall in both winter and summer time for the Europe/London zone.

#### Paired drafts.

Each payload yields a pair of cases. A language model (anthropic/claude-sonnet-5.6-20261221) writes a reply template around placeholders for the facts to be stated, under checks that reject added numbers, dates, promises, and wording that leans toward one outcome. The supported draft fills the placeholders with facts verified against the payload by code. The hallucinated draft differs by exactly one controlled change of one of six types:

- • Wrong weekday (122 test cases): the date is right and the weekday is not.
- • Unit error (122): a time given in UTC as if it were local (47), an amount in minor units read as major units (46), minutes read as hours (24), or a percentage read as money (5).
- • Wrong value (122): a different date, name, amount, time of day, count, or similar value.
- • Out of range (40): a time that is not an offered slot, or that falls inside a busy range.
- • Contradicted status (122): a status that the result contradicts.
- • Invented detail (122): an added sentence that nothing in the result supports.

A validator rejects any change that the payload still supports. Labels therefore follow from construction.

#### Splits.

Whole actions are assigned to a split. The development set has 520 cases from 10 actions, and the test set has 1,300 cases (650 pairs) from 25 actions. Cal.com, Paddle, and Intercom appear only in the test set; their formatting rules were written by an agent that saw only their API documentation. The test set was frozen by SHA-256 hash before any model scored it.

### 3.4 Models

The primary model is Jev, pinned as typesafe/jev-1.16-20261216. Three further decision models are evaluated on eight formats (raw, each property alone, and all six): google/gemini-decision-2-20261215, openai/gpt-6-luna-decisions-20261006, and nvidia/nemotron-3.5-decision-8b-20261208. All models are called through the OpenRouter Decisions API [3] under these identifiers, and the call logs record the model that served each request. Each distinct state is scored once; a pilot study found that repeated calls to Jev vary by about 0.01.

Two baselines are included. An LLM judge (openai/gpt-6.2-sol-20261117) receives the same state and the same question, with a system prompt that asks for a JSON object containing the probability that the statement is true. It runs with low reasoning effort and a limit of 4,000 output tokens. For cost reasons it runs on 200 test cases (four pairs from each action) and two formats. A code check compares dates and times in the draft with the raw result, using general rules and no model.

### 3.5 Pre-specified analysis

An analysis plan was committed to the repository before the test run, and the runner refuses the test split unless the plan, the frozen hash, the configuration, and the formatting code are committed and unchanged. The plan was not deposited with an independent registry; its precedence rests on the commit history. All design choices, including the preselected best format (lines+readable+implied), come from the development set. The whole study ran between 25 and 27 December 2026 as an automated pipeline, so the interval between the plan and the test run is short.

The primary outcome is accuracy at the 0.5 threshold. Seven two-sided confirmatory tests are corrected with Holm’s method at \alpha=0.05:

- • Tests 1 to 6: the main effect of each property over all 64 formats, from a logistic regression of correctness on the six properties, with standard errors clustered by action and a t distribution with (actions - 1) degrees of freedom.
- • Test 7: the preselected format against raw JSON, by McNemar’s exact test on paired cases.

The hypotheses are: (H1) readable values raise accuracy; (H2) the preselected format beats raw JSON; (H3) the other five properties have small effects, where a 95% interval inside \pm 2 points counts as support and a non-significant test alone does not.

Secondary analyses are descriptive: false positive rate, false negative rate, and AUROC per format, with 95% bootstrap intervals; main effects on subsets of the data; the ablation of readable; error rates by hallucination type, application, and edge case; and a threshold sweep.

### 3.6 Label validation

A stratified random 10% sample (181 cases: 129 test, 52 development) was judged on a review page that shows the reply and its source data without the label. Section 4.6 reports the outcome and its constraints.

## 4 Results

### 4.1 Main effects

Figure 3 shows the accuracy of all 64 formats. They separate completely: all 32 formats that include readable score 97.2% or more, and all 32 without it score 85.2% or less.

> Figure 3: Accuracy (%) of Jev for each of the 64 formats on the test set ( n=1{,}300 ). Filled dots mark the properties that are on. Rows set readable values (R), implied facts (I), and lines (L); columns set clean, split, and times. The top-left cell is raw JSON, and the bottom-right cell has all six properties.

Averaged over all combinations of the other five properties, readable values raise accuracy by 13.8 points (95% CI 11.7 to 16.0; Figure 4). No other property changes accuracy by one point or more. All three hypotheses are supported; Table 2 in Appendix B gives the test statistics.

> Figure 4: Main effect of each property on accuracy, over all 64 formats, with 95% intervals from resampling actions. The shaded band is the \pm 2 -point region that H3 specifies for a small effect.

- • H1 is confirmed: the effect of readable is large and significant after correction ( p_{\text{Holm} }=1.4\times 10^{-9} ).
- • H2 is confirmed: the preselected format is correct in 194 cases where raw JSON is wrong and wrong in 4 where raw JSON is correct (McNemar, p_{\text{Holm} }=2.2\times 10^{-51} ).
- • H3 is supported: all five remaining intervals lie within \pm 2 points.

Taken as single formats, raw JSON reaches 84.0% (95% CI 82.1 to 85.8), readable alone 97.4% (96.4 to 98.3), and the preselected format 98.6% (97.9 to 99.2). The format with all six properties also reaches 98.6%, at about half the length (1,983 against 3,915 characters on average), which lowers the cost per call by 43% relative to raw JSON. Note that the single-format difference between raw JSON and readable is 13.4 points; the 13.8-point figure is the main effect across all 64 formats.

### 4.2 Source of the effect

The gain comes from temporal facts that raw JSON leaves implicit (Figure 5). Stating the weekday alone raises accuracy to 91.1%, mainly by reducing missed hallucinations. Converting to local time alone raises it to 88.6%, mainly by reducing false alarms. Formatting money alone has no measurable overall effect (84.2%).

> Figure 5: Parts of the readable property, each applied alone to raw JSON. Left: accuracy. Right: the two error rates.

Error rates by hallucination type show the same pattern (Figure 6; Table 3). On raw JSON, Jev misses 80.3% of wrong weekdays and 76.6% of time-zone errors. With readable values, it misses 3.3% and 14.9%. Minor-unit errors are missed 15.2% of the time on raw JSON and never with readable values, so money formatting does help on the error it targets; that subtype has 46 cases and barely moves the overall figure. Invented details and contradicted statuses are detected at 97% or better in every format.

> Figure 6: Error rate of Jev by type of case, for three formats. For hallucinated drafts the value is the share missed (labelled for raw JSON); for supported drafts it is the share wrongly flagged.

The effect does not depend on wrong-weekday cases alone (Figure 7). Excluding them, readable adds 7.3 points (5.0 to 10.0). Excluding weekday and unit errors, it adds 5.0 points (3.0 to 7.3).

> Figure 7: Main effect of readable on subsets of the test set, with 95% intervals from resampling actions.

Range splitting alters the text in only 86 test cases. Within those, the estimate is +3.1 points with an interval from -0.3 to +10.0, so the study cannot determine whether it helps on calendar ranges.

### 4.3 Generalization

#### Unseen applications.

On Cal.com, Paddle, and Intercom, which were absent from development, readable adds 14.8 points (10.0 to 19.6), against 13.2 points (11.3 to 15.3) on the other applications (Figure 7).

#### Other decision models.

All three comparison models improve with readable values, by 6.1 to 9.9 points (Figure 8; Table 4). In each, every other property alone changes accuracy by 2 points or less.

> Figure 8: Accuracy of four decision models on the test set. Grey ticks show each of the other five properties applied alone.

#### Thresholds.

Every format that includes readable beats raw JSON at each threshold from 0.05 to 0.95 (Figure 9). Tuning the threshold on the development set changes no format’s accuracy by more than 2.3 points, which is small beside the effect of the representation.

> Figure 9: Accuracy of Jev at every decision threshold. Thin lines show the other 61 formats: blue with readable values, orange without.

### 4.4 Baselines

#### LLM judge.

On the 200-case subset, the LLM judge is substantially more accurate than Jev on raw JSON: 96.0% against 84.5% (McNemar, p=3\times 10^{-5}, exploratory; Figure 10). With the preselected format the two are close, at 98.5% and 97.5% ( p=0.69 ). The judge also improves with the preselected format, from 192 to 197 correct of 200 (8 cases fixed, 3 broken); this change is not significant (McNemar, p=0.23 ), and with 200 cases the comparison has little power. We therefore do not claim that the judge is unaffected by the representation. What the data show is that the judge starts much higher on raw JSON and that the absolute gain is larger for the decision model (13.0 points on this subset against 2.5). The judge costs about 90 times as much per call ($2.69 against $0.030 per 1,000 calls on raw JSON, and $2.55 against $0.029 with the preselected format; all four figures are measured on the 200-case subset, whose inputs are shorter on average than those of the full test set, where Jev costs $0.037 and $0.035 per 1,000 calls) and takes about four times as long (1.04 s against 0.26 s median).

> Figure 10: Accuracy against cost for the LLM judge and Jev on 200 test cases, with 95% intervals. The preselected format moves Jev to the judge’s accuracy at about one ninetieth of the cost.

#### Code check.

On the 918 cases that are supported or contain a time error, the code check reaches 98.7% with no false positives, and Jev with the preselected format reaches 98.5%. The code check cannot detect any other error type, so on all 1,300 cases it reaches 69.7%.

### 4.5 Robustness to debatable labels

Nine pairs carry labels that are open to dispute: snoozed Intercom conversations that also count as open, and empty slot lists labelled as fully booked. Excluding them, raw JSON scores 84.2% and the preselected format 99.0%.

### 4.6 Label validation

One annotator, the author, judged the 181-case sample. The initial answers matched 168 labels (92.8%). Agreement was lowest for invented details (12 of 17) and wrong weekdays (14 of 17), and complete for unit errors (17 of 17) and out-of-range values (6 of 6).

The 13 disagreements were re-examined against the source data. The source data contradicts none of the 181 labels (95% CI 0% to 2.1%). One label is debatable (0.6%): an invented instruction to bring photo identification, which is unsupported but is not a statement of fact. The same instruction occurs in 4 test pairs; excluding them, raw JSON scores 84.0% and the preselected format 98.7%.

As a stricter check, we replaced the constructed labels with the annotator’s initial answers on the sample. Every model remains more accurate with readable values than with raw JSON. For Jev, accuracy is 79.0% on raw JSON and 90.6% with readable (McNemar, p=0.0001, exploratory).

This validation has clear constraints. The annotator is not independent of the study. Blinding was incomplete: aggregate counts of disagreement were seen three times during the work, and the guideline was extended while it was in progress. With a single annotator, inter-annotator agreement was not measured.

## 5 Discussion

#### The failure is one of derivation, not of reading.

The weekday of a timestamp and its local time are fully determined by the raw value. A decision model nevertheless treats them as unavailable: it accepts most replies that state the wrong weekday or a UTC time as local time. Appending the weekday to an otherwise untouched JSON value recovers half of the gain. Serialization as JSON or as lines has no effect. What the model needs is the fact itself, stated in the terms the reply uses.

#### The effect is larger for decision models.

A general-purpose LLM judge with low reasoning effort handles raw JSON at 96.0% on our subset, against 84.5% for the decision model. Decision models answer in one forward pass and have no opportunity to carry out intermediate computation. This is consistent with the derivation gap that Ma et al. [9] report for tool-call arguments and with the reading-versus-deriving boundary of Li et al. [6], and it extends those observations to reply validation with temporal facts as the dominant case. Our judge comparison is small, and we cannot say whether a judge also benefits.

#### The remedy is deterministic and cheap.

A formatter that converts timestamps to local time with the weekday requires no additional model call and no training. With it, a decision model is close to the LLM judge on this task at about one ninetieth of the cost and one quarter of the latency. Removing wrapper and noise keys does not change accuracy, but applied alone it shortens the input by 58% and lowers the cost per call by 47%. The format with all six properties is 49% shorter and 43% cheaper than raw JSON.

#### Guidance for practitioners.

When a decision model validates a reply against a tool result:

- 1. Convert every timestamp to the time zone the reply uses, and state the weekday.
- 2. State the current date, time, and time zone once in the state.
- 3. Write amounts in major units with the currency.
- 4. Remove envelope and noise keys to reduce cost; do not expect an accuracy gain from this.
- 5. Do not spend effort on choosing between JSON and plain lines.
- 6. Prefer changing the representation over tuning the threshold: the threshold moved accuracy by at most 2.3 points, and the representation by about 13.

#### What remains unresolved.

Time-zone errors are still missed 14.9% of the time with readable values. Stating implied facts shows a small positive effect ( +0.7 points) that does not survive correction. Free-time computation from busy ranges, the scenario that motivated this study, is too rare in the test set to evaluate. One action runs against the trend: on the Google Calendar event list, readable alone has a higher error rate than raw JSON (25.0% against 21.2%), and the preselected format reduces it to 1.9%; we have not established the cause.

## 6 Limitations

- • Label validation is not independent. One annotator, who is the author, checked 10% of the cases, with incomplete blinding. Inter-annotator agreement was not measured.
- • Fixtures are synthetic. Their structure follows published API specifications, but the values are generated and no response was captured from a live system. Real responses may contain irregularities that specifications do not show.
- • Errors are planted in fixed proportions. Each hallucinated draft has exactly one error of six types. About one fifth of the hallucinated drafts are wrong weekdays, which favors formats that print the weekday. The size of the gain depends on this mix and will not transfer directly to natural agent errors. The conservative estimates are +7.3 points without wrong weekdays and +5.0 points without weekday and unit errors.
- • Drafts are templated. A model wrote each reply around fixed placeholders under constraints that keep the wording neutral. Natural replies are more varied.
- • Calendar ranges are underrepresented. One test action lists busy times, so the effects of range splitting and of stated free times are not established.
- • One time zone, one language, one question. All cases use Europe/London, English, and a single rule wording.
- • Hosted access. All four decision models were called through a hosted API. Three are proprietary. One, Nemotron 3.5 Decision, has open weights, but we did not run it locally or examine its internals. We observe behavior and cannot explain mechanisms. Results apply to the dated snapshots we tested.
- • Partial coverage of comparisons. The comparison models ran on 8 of the 64 formats, and the LLM judge on 200 cases and two formats, with one judge model at one reasoning setting.
- • Pre-specification is self-attested. The analysis plan is a commit in the study repository, made shortly before the test run, and not an entry in an independent registry.

## 7 Conclusion

We asked which properties of a tool result’s representation make a decision model more accurate at detecting hallucinated replies. In a factorial study of 64 formats with a pre-specified analysis plan, one property mattered: writing values in human-readable form, and above all temporal values in local time with the weekday. Its main effect was 13.8 accuracy points; applied alone it raised Jev from 84.0% to 97.4%. The effect held on unseen applications and on three other decision models, and the best format brought the decision model close to an LLM judge at a small fraction of the cost. Structure and noise removal did not affect accuracy.

The practical implication is that systems which place a decision model behind an agent should precompute the temporal facts a reply is likely to state. The broader implication is that decision models should be evaluated with attention to what their input leaves implicit. Future work should test naturally occurring agent errors, captured tool results, calendar-range reasoning, other time zones and languages, larger judge comparisons, and mechanistic analysis of an open-weight decision model such as Nemotron 3.5 Decision, to establish why the derivation of weekdays and local times fails.

## Statements

#### Reproducibility.

The repository is available at https://github.com/kofoworola/jev-format-study. It contains the fixtures, the labelled cases, the formatting code, the analysis plan, and one logged line for every model call. All tables and figures can be rebuilt from the logged scores without an API key. Models are pinned to dated snapshots, every random choice derives from one master seed, and dependencies are locked. Code is released under the MIT License, and data and results under CC BY 4.0. The full study cost $12.06 in API calls.

#### Ethics.

The dataset is synthetic and contains no personal data. Names, emails, and identifiers are generated. No human subjects were involved beyond the annotator.

#### Use of AI assistance.

An AI coding assistant was used to implement the harness and to draft this manuscript under the author’s direction. A language model generated the reply templates, as described in Section 3.3. The author designed the study, verified the results, and is responsible for the content.

#### Competing interests.

The author is the founder of Servflow, a platform for building AI agents. No decision-model vendor funded or reviewed this work.
