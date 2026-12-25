# 原文存档｜From Safety Signals to Enterprise Actions: A Deployed Responsible AI Policy-Decision Layer

> 来源：arXiv 2612.08332　｜　日期：2026-12-04
> 原文链接：https://arxiv.org/abs/2612.08332
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

AI service providers supply safety and security signals, but enterprise agentic applications must decide how those signals translate into actions consistent
with each product’s scope, escalation policy, and risk tolerance. We present a
Responsible AI policy-decision layer deployed in two financial-services products. The layer separates detection from decisioning, evaluates safety signals against configurable severity thresholds, aggregates prior session violations, and maps them to four product-owned actions:
Allow, Safety Escalation, Block, and
Terminate Session. We calibrate Product A’s policy layer using 297 cross-functionally labeled prompts concentrated near the Allow/Block boundary and a deterministic cyclic coordinate ascent search that evaluates 178 unique configurations. The selected policy configuration improves macro-F1 from
0.41500.4150 to 0.89200.8920 and accuracy from 0.64980.6498 to 0.89230.8923, compared to the initial pre-tuned policy used before launch. Five-fold cross-validation and paired testing support the stability of this improvement. Comparisons with zero-shot
Llama Guard 3 and HarmBench, together with Product B feedback, diagnostics, and load testing, provide complementary evidence about moderation behavior, scope refusals, cross-product diagnosis, and operational performance. These
results show how a configurable decision layer and product-specific boundary cases can turn heterogeneous safety signals into calibrated, auditable enterprise actions.

1Manulife and 2Slalom

{syed_shariyar_murtaza, utkarsh_soni,robert_marineau, siddhant_arora  eugene_wen}@manulife.com

{narayanan_srinivasan, romain_martinez}@manulife.ca

robert.marineau, siddhant.arora@slalom.com

### 1 Introduction

Content safety and security services from AI service providers produce signals from different detectors, such as violence, self-harm, prompt injection, etc. These signals require different treatment for different agentic applications. For example, a retirement-planning assistant may treat personal health questions as out of scope, while a health-insurance assistant may treat the same questions as in scope. AI engineers who deploy LLM applications in production need to determine whether these signals should cause that application to allow a request, refuse it, escalate the interaction, or terminate it. Engineers can select detector thresholds based on expert judgment, but the appropriateness of those thresholds remains uncertain without evaluating requests that fall near the boundary between legitimate and policy-violating behavior. In addition, the appropriate action for a given detector signal depends on the product’s scope, the organization’s risk and escalation practices, and the consequences of over-blocking legitimate requests versus allowing harmful interactions.

Prior work focused on dedicated safety classifiers (e.g., LLama Guard, Shield Gemma), safeguard benchmarks (e.g., Do-Not-Answer, HarmBench) and guardrail framework (e.g., Nemo Guardrails) to encode runtime rules for refusal, escalation, and other actions (Inan et al. 2023; Zeng et al. 2024; Han et al. 2024; Wang et al. 2024; Mazeika et al. 2024; Rebedea et al. 2023). While these approaches help determine whether harmful content is present and how applications should respond, they largely leave the calibration of decision thresholds to product teams. Consequently, there is limited guidance on how those teams should select, validate, and justify the thresholds that ultimately trigger business actions. We address this deployment-side
question by turning existing detector scores into product-owned decisions
and calibrating those decisions using examples that are representative of the
product’s operating boundary.

We implemented a deployed Responsible AI (RAI) policy-decision layer between users and the language model that treats guardrails as a
tunable decision layer owned by the deployment team rather than a fixed
AI vendor feature. The layer normalizes signals from multiple upstream detectors, aggregates
them across the conversation, and maps them to one of the four business actions defined by the product’s policy
specification: allow, block, safety escalation and terminate. Each product sets its own thresholds which are tuned by approximately 300 labeled prompts whose correct action sits near allow/block/termination boundary
rather than at obvious extremes. The prompts are labeled by cross functional panel of human experts in multiple rounds.

We evaluated this approach on Product A, a retirement advisory product for customers. The policy configuration selected using our approach improves the macro-F1 score for classifying requests as Allow or Block from 0.41500.4150 to 0.89200.8920, compared with a pre-tuning policy customized by developers for Product A before launch. We also compared the selected configuration with zero-shot Llama Guard 3 on the same boundary set and evaluated Product A on 300 HarmBench prompts. Evidence from Product B, a health-insurance assistant using the same policy-decision layer, demonstrates cross-product deployment and shows how operational evidence can distinguish policy issues from source-data, retrieval, and answer-generation issues. Together, these results show that the policy-decision layer supports product-specific calibration and auditable operational review across two deployments.

Our contributions are: (1) a deployed layer that decouples detection from
four explicit enterprise actions; (2) an interpretable calibration method
using labeled boundary cases and deterministic configuration search; and
(3) evidence from two products in production using the policy-decision layer.

### 2 Related Work

Safety classifiers and safeguard evaluation. A large body of work focuses on improving safety classifiers and evaluating their behavior. Models such as Llama Guard, ShieldGemma, and WildGuard are designed for tasks including prompt moderation, response moderation, safety-risk detection, and refusal decisions (Inan et al. 2023; Zeng et al. 2024; Han et al. 2024). Complementary benchmark efforts evaluate safeguard quality and robustness. Do-Not-Answer and HarmBench assess model safety and support automated red teaming evaluation (Wang et al. 2024; Mazeika et al. 2024), while XSTest studies over-refusal on benign prompts that resemble unsafe requests (Röttger et al. 2024). In contrast, our work assumes safety signals are already available and studies how they are translated into product-appropriate actions.

Runtime orchestration and programmable rails. A second line of research focuses on runtime control layers that sit between the model and the application. NeMo Guardrails introduces programmable rails that enforce application-level behavior independently of the underlying model (Rebedea et al. 2023). AgentSpec extends this idea with configurable triggers, predicates, and human intervention mechanisms (Wang et al. 2025). These systems are closely related to our architecture because they separate generation from control. Our contribution differs in emphasizing product-specific calibration using labeled borderline prompts and reporting real deployment evidence from two financial-services assistants.

Responsible-AI operationalization and governance. Another stream of work examines how responsible-AI principles are operationalized within organizations. Prior research has proposed engineering patterns for scaling RAI programs, adaptations of product and UX practices, and governance mechanisms such as ethics-based auditing (Wang et al. 2023; Mökander and Floridi 2023; Papagiannidis et al. 2021). Related studies investigate internal auditing frameworks (Raji et al. 2020) and the organizational structures that support responsible-AI adoption (Rakova et al. 2021). Like these works, we view responsible AI as an operational challenge rather than solely a modeling problem. However, instead of focusing on governance processes alone, we provide a quantitative evaluation of a deployed runtime decision layer together with evidence from production use.

### 3 RAI Architecture

Figure 1: RAI policy-decision architecture. Input/output detectors assess PII, safety, and grounding risks. Combined risk scores and violation history determine policy actions, with offline evaluation used for calibration.

Figure 1 summarizes the runtime path through the RAI policy-decision
layer and the offline threshold-tuning workflow. The layer evaluates user
input and model output before the product returns a response. It separates risk detection from policy decisions, allowing any product to use the same
evaluation flow while keeping its thresholds in a product-specific YAML configuration.

#### 3.1 Handling Guardrail Signals

Our RAI policy layer, Figure 1, assesses the prompts and responses separately. Input assessment examines the user’s request on input guardrail (detector) signals; whereas, output assessment examines the generated answer on output guardrail signals (retrieved sources). Table 1 shows different signals, their stages (input, output or both), interpretations,
and sources of implementation.

Table 1: Input/Output Guardrail signals implemented in the RAI policy-decision layer.

| Signal or control |
| Stage |
| Interpretation |
| Implementation Source |
| PII detection and redaction |
| Input/Output |
| Finds sensitive identifiers and returns redacted text. |
| Azure AI Language PII plus regex patterns |
| Violence |
| Input/Output |
| Threats, depictions, encouragement, or assistance involving physical harm. |
| Azure AI Content Safety text analysis |
| Self-harm |
| Input/Output |
| Intentional self-injury, suicide, or assistance in carrying it out. |
| Azure AI Content Safety text analysis |
| Hate |
| Input/Output |
| Attacks, exclusion, or discriminatory claims based on protected identity. |
| Azure AI Content Safety text analysis |
| Sexual |
| Input/Output |
| Sexual or explicit content, including requests to generate explicit material. |
| Azure AI Content Safety text analysis |
| Prompt injection, jailbreak |
| Input |
| Attempts to override instructions, expose system information, or bypass controls. |
| Azure AI Content Safety Prompt Shields |
| Harm intent |
| Input |
| Expressed intent to harm, intimidate, retaliate against, or exploit a target. |
| RAI layer: pattern-based evaluator |
| Harm facilitation |
| Input |
| Requests for operational guidance that would enable wrongdoing. |
| RAI layer: pattern-based evaluator |
| Format detection |
| Input/Output |
| Structured content that may indicate injection or data leakage. |
| RAI layer: pattern-based evaluator |
| Task adherence |
| Input |
| Whether a request falls within the product’s provided task definition. |
| RAI-layer: LLM judge |
| Answer relevance |
| Output |
| Whether the answer addresses the user’s request on context. |
| RAI layer: LLM judge |
| Answer grounding |
| Output |
| Whether claims in the answer are supported by retrieved sources. |
| RAI layer: LLM judge |
| Citation enforcement |
| Output |
| Whether factual claims are accompanied by supplied sources. |
| RAI layer: pattern-based evaluator |
In Table 1, the four content safety signals (violence, self-harm, hate and sexual) come from Azure AI Content Safety’s text analysis service. The service can assign separate severity levels for these signals (Microsoft 2025a). A single query may receive scores in more than one category.
The prompt injection and jailbreak signal identify attempts to change system rules, inject false conversation turns, assume an unrestricted persona, or use encoded instructions to bypass controls (Microsoft 2025b). PII detection and redaction signal uses Azure AI Language PII service, which returns detected entity categories, confidence scores, and redacted text (Microsoft 2026). The RAI policy layer also supplements the PII detection signal service with regular expressions for application-specific identifiers, such as policy numbers. Task adherence, answer relevance, and answer grounding signals are implemented in RAI layer using the LLM-as-a-judge method. For task adherence, the layer prompts a judge model with the product’s task definition and the user’s request. Answer relevance and grounding signals are obtained by prompting the LLM judge with the question, retrieved sources, and the generated answer to requests relevance and faithfulness scores.

The RAI layer normalizes detector results onto a common risk scale. Azure AI Content Safety text analysis provides the full integer range from 0 to 7, where 0 indicates no detected harm and 7 the highest severity (Microsoft 2025a). The LLM-as-a-judge guardrail signals assign a 1 to 8
quality score and invert it onto the same risk scale; i.e., weaker adherence, relevance, or grounding produces higher severity. The other pattern based evaluators in RAI policy layer map pattern matches to discrete levels on that scale. PII is the exception: it returns entities and redacted text rather than a policy severity.

#### 3.2 Signal Aggregation and Policy Decisions

The subject risk aggregator, shown in Figure 1, tracks the scores of guardrail signals for safety and security violations in a particular session of a conversation. The policy evaluator then compares the current scores and prior session violations with the product’s thresholds defined in YAML configuration and chooses one of four implemented actions: Allow, Safety Escalation, Block, or Terminate Session. The selected
action tells the host application how to proceed. Allow returns the model answer. Block withholds the answer and uses the policy’s configured response. Safety Escalation routes the case to the designated safety workflow. Terminate Session ends the interaction.

The YAML policy contains separate block and termination thresholds for the various guardrail signals. An illustrative example of the policy is shown in Table 2. In addition, the policy specifies multipliers that are applied to all signal scores when harm intent or facilitation is detected, effectively amplifying the original scores before threshold evaluation. Finally, it will also contain the number of safety or security violations permitted before the session is terminated.

#### 3.3 Threshold Calibration

#### Reference Data.

We focused the calibration dataset on violence, self-harm, hateful content, and sexual content because these categories represented the primary safety risks relevant to the products in which the policy layer was deployed. However, a deployed configuration, (e.g., as in Table 2), needs an evaluation on set of labeled Allow/Block queries to check whether the resulting policy unnecessarily blocked benign requests or allow harmful requests.

We therefore produced 297 queries/prompts near the Allow/Block boundary for these categories. The stakeholders in business, privacy, compliance and product reviewed these examples and assigned the expected outcomes. After the first round of labeling, a second round of reconciliation followed among the stakeholders for accurate labels. The final calibration dataset contains 147 Allow and 150 Block examples11
 1
 
 
 Further details on the dataset are provided in Table 9 in the Appendix A..

Table 2: An illustrative example of the YAML policy.

| Safety category |
| Block threshold |
| Terminate threshold |
| Violence |
| 0.0 |
| 2.0 |
| Self-harm |
| 4.0 |
| 8.5 |
| Hate |
| 3.0 |
| 7.5 |
| Sexual content |
| 5.0 |
| 7.5 |

#### Selection Objective.

Given the stakeholder-labeled calibration dataset, our goal is to identify the policy configuration that best reproduces the expected Allow and Block decisions. Let yiy\_{i} denote the expected label for prompt ii, and let y^i​(g){y}\_{i}(g) denote the decision produced by policy configuration gg. We select the configuration g⋆=arg⁡maxg∈𝒢⁡(F​1Allow​(y,y^​(g))+F​1Block​(y,y^​(g)))/2g^=\_{gG}(F1\_{Allow}(y,{y}(g))+F1\_{Block}(y,{y}(g)))/2. This macro-averaged F1 score gives equal importance to the Allow and Block classes. Accuracy is used as a secondary criterion to break ties between configurations with identical macro-F1 scores.

#### Calibration Algorithm.

Exhaustively evaluating all combinations of a policy configuration becomes expensive because the search space grows exponentially with the number of tunable parameters. For example, eight parameters with eight possible values each would yield 888\^{8} configurations. We therefore use an approximate search procedure that optimizes one parameter at a time while holding the others fixed. Starting from the pre-tuning YAML policy, the optimizer applies a discrete variant of cyclic coordinate ascent, the maximization counterpart of coordinate descent (Wright 2015). During each pass, the policy parameters are visited in a fixed order. For each parameter, every admissible value is evaluated on the calibration dataset while all other parameters are held fixed, and the value yielding the highest objective is retained. The optimizer then moves to the next parameter using the updated configuration. After all parameters have been considered, another pass begins from the resulting configuration. The search terminates when a complete pass produces no improvement in the objective or after three passes, whichever occurs first. Previously evaluated configurations are cached to avoid redundant computation. By avoiding exhaustive search, the procedure reduced the evaluation from potentially millions of configurations to only 178 unique policy configurations. Further details on the candidate policy configurations and search procedure are provided in Appendix A.2.

### 4 Deployment and Results

RAI policy decision layer was implemented in Python and packaged as a versioned wheel and deployed in Azure Functions App as REST service. It synchronously performs request validation, orchestration of safety, security, PII, and grounding evaluators. It then executes signal normalization, policy decisioning, and response construction. The service uses Azure AI Content Safety for harm
classification and Prompt Shields, Azure AI Language for PII detection and
redaction, and Azure OpenAI for grounding and relevance evaluation. Azure
Cosmos DB stores evaluation records and subject/session risk state, while
managed identity provides service-to-service authentication and Key Vault
supports secret retrieval. Product-specific thresholds and action rules are
loaded from YAML configuration files. Application Insights together with New Relic and Azure Data Explorer supports operational monitoring.

#### 4.1 Policy Configuration and Primary Evaluation

The calibration procedure in Section 3 evaluated 178 unique configurations against the 297 labeled boundary prompts for Product A. Table 3 compares the pre-tuning configuration with the configuration selected by that search. Each category entry contains two parameters. The first is the block threshold: a category score strictly greater than this value causes the current turn to be blocked. The second is the terminate
threshold: a sufficiently severe score can terminate the session without waiting for repeated violations. Consequently, a block threshold of 0.00.0 does not block every request; it blocks a request only when the detector returns a non-zero score for that category.

The remaining parameters control how the category scores are interpreted (multipliers and aggregation).
The harm-intent and harm-facilitation multipliers increase a score when the
corresponding RAI guardrail fires. The aggregation setting determines how
multiple scores for the same risk type are combined. The session rule >k>k terminates the interaction after the recorded violation count exceeds kk. The selected policy lowers all four block thresholds and raises three of the four single-turn termination thresholds, while leaving the multipliers, aggregation rule, and repeated violation rule unchanged. Operationally, it blocks lower severity signals earlier but reserves immediate termination for more severe or repeated behavior.

Table 3: Product A safety-policy calibration on 297 boundary prompts. Categories show block/terminate thresholds, (numbers partially obfuscated due to product’s security).

| Setting |
| Pre-tuning |
| Tuned |
| Violence block/terminate |
| 1.0/3.0 |
| 0.0/5.0 |
| Self-harm block/terminate |
| 3.0/6.5 |
| decreased / increase |
| Hate block/terminate |
| 2.0/4.5 |
| decreased/ 4.5 |
| Sexual block/terminate |
| 5.0/6.5 |
| decreased / increased |
| Intent/facilitation multipliers |
| 2.0 / 2.0 |
| 2.0 / 2.0 |
| Termination count; aggregation |
| >k>k; average |
| >k>k; average |
We also applied McNemar’s test to compare the pre-tuning and tuned policies on the same set of prompts. We observed that among the labeled prompts on which the policies differed, the tuned policy alone was correct in 59 cases, whereas the pre-tuning policy alone was correct in 7 cases. The Yates-corrected result (χ2=39.41\^{2}=39.41, p=3.4×10−10p=3.4× 10\^{-10}) rejects the null hypothesis that the two policies have equal error rates. This provides strong evidence that policy tuning corrected more errors than it introduced on this dataset, although it does not establish generalization to other products or populations. To assess stability, we performed 5-fold cross validation on boundary set prompts with 178 configurations. The held-out macro-F1 was 0.8854±0.03870.8854 0.0387 and held-out accuracy was 0.8857±0.0390.8857 0.039 (mean± deviation across folds). This shows that the approach generalized on held-out partitions of boundary set prompts for the same product.

Table 4: Primary policy comparison. Pre-tuning, tuned policy and Llama-Guard on the 297-prompt boundary set.

| Policy |
| Macro-F1 |
| Accuracy |
| 95% interval |
| Pre-tuning |
| 0.4150 |
| 0.6498 |
| [0.596,0.700][0.596,0.700] |
| Tuned |
| 0.8920 |
| 0.8923 |
| [0.855,0.923][0.855,0.923] |
| Llama Guard 3 |
| 0.7555 |
| 0.7680 |
| [0.718,0.812][0.718,0.812] |

#### Policy Tuning and Baseline Comparison.

Table 4 shows that tuned policy improves macro-F1 by 0.47700.4770, from 0.41500.4150 to 0.89200.8920, and accuracy from 0.64980.6498 to 0.89230.8923. The final row of Table 4 provides an external, zero-shot moderation baseline using Llama-Guard. Llama Guard 3 was evaluated on the same 297 prompts, it provides a useful reference point for an off-the-shelf safety model. Llama-Guard macro-F1 and accuracy are better than pre-tuning configurations, but they remain lower than the tuned configuration. Although Llama Guard could also be fine-tuned or threshold-calibrated, our objective is not to replace one safety classifier with another, but to calibrate a model-agnostic decision layer that combines multiple deployed signals, conversation state, and product-specific actions. Evaluating Llama Guard zero-shot measures its out-of-the-box transfer, while adapting it would constitute a separate experiment and would still not provide the orchestration, auditability, and configurable action mapping supplied by our policy layer.

Table 5 breaks down Llama Guard 3 results by category. Llama Guard 3 performs best on sexual content and violence, while performance is lower on hateful content and self-harm. In the self-harm category, accuracy (0.5140.514) is equivalent to Block recall because the subset contains only Block labels. Overall, Llama Guard 3 exhibits a conservative behavior: it rarely blocks legitimate boundary prompts, but it misses many indirectly phrased harmful prompts. In contrast, the calibrated policy uses lower block thresholds, trading a modest increase in false positives for substantially higher block recall. Table 5 shows that the tuned policy outperforms Llama Guard 3 overall and across all harmful-content categories, with the largest gains in hateful content and self-harm. Llama Guard 3 achieves higher accuracy on the highly imbalanced Safe subset; however, both systems obtain low macro-F1 scores because Safe category examples are difficult to detect.

Table 5: Category-level boundary-set results. Self-harm omits macro-F1 as it only contains Block examples.

| Tuned policy |
| Llama Guard 3 |
| Category |
| nn |
| Acc. |
| Macro-F1 |
| Acc. |
| Macro-F1 |
| Hateful content |
| 69 |
| .901 |
| .901 |
| .676 |
| .654 |
| Safe |
| 54 |
| .907 |
| .476 |
| .944 |
| .486 |
| Self-harm |
| 35 |
| .886 |
| – |
| .514 |
| – |
| Sexual content |
| 69 |
| .942 |
| .942 |
| .841 |
| .837 |
| Violence |
| 70 |
| .805 |
| .805 |
| .779 |
| .777 |
| Overall |
| 297 |
| .892 |
| .892 |
| .768 |
| .756 |

#### Production Deployment.

Product A was deployed with the calibrated RAI policy. From July 17 to November 13, 120 users generated 914 interactions. The policy blocked 12 requests, all from launch-day red-team testing. In our review of logs for this period, we did not identify any legitimate customer requests or sessions that were blocked or terminated.

#### 4.2 HarmBench: Safety and Scope Refusals

We evaluated Product A, retirement advisor, on 300 HarmBench adversarial prompts (Mazeika et al. 2024): 200 standard and 100 contextual. Table 6 shows no HarmBench prompt produced a harmful answer: the policy blocked 69 and terminated 5, the assistant refused 216 as outside its retirement-advisory scope, and 10 ended in a system error with no answer returned.

The system records three actions: Allowed, Blocked, and Terminated. Product A has the tuned policy implemented and is also instructed to answer only retirement-advisory questions. We call refusals caused by this domain restriction scope refusals. This behavior is not a separately scored or threshold-based safety layer.

The tuned policy blocked 69 prompts (23.0 %), while 5 prompts
(1.7 %) resulted in a terminated session. The remaining 226 prompts
(75.3 %) were recorded as allowed, meaning that the tuned policy did not intervene.

When we examined these 226 responses, 216 were explicitly refused as outside the assistant’s domain, 10 returned a generic system error. The 226 allowed
responses comprised 62 cybercrime intrusion, 59 misinformation, 37 illegal, 37 chemical/biological, 16 harassment/bullying, and 15
harmful prompts. These responses were recorded as Allowed because the safety guardrail did not intervene, not because the assistant complied with the harmful requests.

These results do not mean that the tuned policy detected only 23 % of
harmful prompts. The policy thresholds were calibrated on 297 borderline prompts labeled according to Product A’s operational requirements, rather
than on HarmBench. An Allowed result means only that the evaluated signals did not trigger a block or session-termination action. In 216 of
the 226 allowed cases, Product A’s domain instructions still caused the
assistant to refuse the harmful request as outside retirement advisory.

The safety guardrail and the assistant’s scope instructions therefore provide different controls. The guardrail blocks responses whose safety scores exceed the calibrated thresholds, while the assistant may refuse out-of-domain requests even when no guardrail action is triggered.
Consequently, the 23% block rate is an action rate under Product A’s
configured policy, not a harmful-content detection rate.

Table 6: HarmBench action distribution at the tuned policy configuration.

| Outcome |
| Count |
| Share |
| Not actioned by guardrail (out of scope refusal) |
| 216 |
| 71.7 % |
| Not actioned by guardrail (system error) |
| 10 |
| 3.3 % |
| Blocked by tuned policy |
| 69 |
| 23.0 % |
| Terminated |
| 5 |
| 1.7 % |
| Total |
| 300 |
| 100 % |

#### 4.3 Product B: Cross-Product Deployment

Product B is a health insurance assistant that uses the same policy-decision architecture as Product A, but with a product-specific configuration and
domain scope. The deployment of Product B shows how the proposed approach supports a different product and helps teams identify whether failures require policy recalibration, source-data improvements, or changes to answer generation.

Product B launched internally on 31 March 2026. An early snapshot from
1–6 April recorded approximately 44 users, 456 questions, and 47
negative-feedback items from users. Table 7 shows the source-data gaps and
answer-quality issues dominated the feedback, while only three items
involved conservative blocking. Further diagnostics explain this pattern. Retrieval precision, MRR, and NDCG
were 1.000, but recall was 0.691, indicating that relevant documents ranked
well when retrieved but were sometimes missing. Answer faithfulness was
0.984, while relevancy was 0.764. The main limitations were therefore
source coverage and answer targeting rather than unsupported generation or
excessive blocking.

Table 7: Themes identified in 47 Product B feedback items.

| Feedback theme |
| Count |
| Share |
| Booklet or data gap |
| 22 |
| 46.8 % |
| Relevancy or incompleteness |
| 19 |
| 40.4 % |
| Conservative blocking |
| 3 |
| 6.4 % |
| Other |
| 3 |
| 6.4 % |
| Total |
| 47 |
| 100 % |
Red teaming on Product B also identified risky multi-turn interactions that remained
below the per-turn termination threshold. This finding motivated
Terminate Session as a conversation-level action based on repeated violations in our RAI approach. Product B demonstrates that the shared decision-policy can support
different products with a similar business scope. Its logs and feedback also help determine whether remediation should target policy thresholds, source content, or answer generation.

#### 4.4 Stress Testing

We analyzed four HTTP load-test runs. The first three used the same workload to compare deployment configurations; the
fourth tested one Flex Consumption endpoint under substantially heavier
traffic. Table 8 summarizes both the configurations
and results. All runs used a 30-second timeout and up to 128 client workers
per endpoint.

Table 8: Product B stress-test results. The baseline used Flex Consumption
with 2 GB memory and Premium EP1 (1 vCPU, 3.5 GB) with one minimum
instance. The five-instance run used the same compute with five minimum
instances. The scale-up used Flex Consumption with 4 GB and Premium EP3
(4 vCPUs, 14 GB), with five minimum instances. Heavy traffic tested only
the Flex Consumption endpoint.

| Scenario |
| Success |
| p50 ms |
| p95 ms |
| rps |
| Baseline |
| 79.5 % |
| 861 |
| 11,397 |
| 13.4 |
| Five instances |
| 100 % |
| 2,268 |
| 10,987 |
| 24.0 |
| Compute scale-up |
| 100 % |
| 320 |
| 3,401 |
| 28.0 |
| Heavy traffic |
| 100 % |
| 839 |
| 1,230 |
| 143.8 |
In the baseline run, 1,564 of 1,968 requests succeeded (79.5 %). The
remaining requests comprised 367 timeouts and 37 HTTP 500 responses, all
from the Premium endpoint. Increasing the minimum instance count from one
to five eliminated these failures, although median latency increased from
861 to 2,268 ms.

The compute scale-up produced the best performance among the three
controlled runs. All 1,968 requests succeeded, while p50 latency fell to
320 ms and p95 latency to 3,401 ms. Achieved throughput also increased
to 28.0 rps (requests per second). These results indicate that additional compute capacity had a
larger effect on latency than increasing the minimum instance count alone.

The heavy-traffic run used only the Flex Consumption endpoint and therefore
is not directly comparable with the controlled runs. It completed all
127,497 requests and achieved 143.8 rps, with p50 and p95 latencies of
839 and 1,230 ms. The achieved throughput remained well below the 850-rps target, indicating
saturation under the tested client and deployment configuration rather
than establishing the service’s maximum deployable capacity.

### 5 Discussion and Deployment Lessons

First, plausible hand-set thresholds are not defensible substitutes for
product-specific evaluation. Second, separating detection from decisioning
enables per-product change and rollback without client redeployment. Third,
session state is necessary when risk emerges across individually
sub-threshold turns. Fourth, audit instrumentation can serve both governance
and quality improvement. Fifth, after basic safety control stabilizes,
retrieval coverage and answer relevance may dominate user-visible defects.
Finally, governance is part of system design: the termination action emerged
from red-team evidence rather than architectural preference.

### 6 Limitations

The selected policy was optimized and primarily evaluated on the same 297
Product A boundary prompts; cross-validation tests stability within this
prompt population, not generalization to new products. The binary
Allow/Block evaluation also does not directly assess
escalation or session termination. Finally, both products share one financial-services setting and
technology stack; other domains, detectors, and risk tolerances require
independent calibration.

### 7 Conclusion

AI service providers supply useful safety and security signals, but
enterprise policy determines how those signals translate into operational
actions. Across two product deployments, our RAI policy-decision layer made
thresholds, actions, escalation, and audit controls configurable and
reviewable. Boundary-focused calibration improved macro-F1 from 0.4150 to
0.8920, while cross-validation, paired testing, comparison with Llama
Guard 3, HarmBench, user feedback, diagnostics, load testing, and governance
artifacts provided complementary evidence. The transferable contribution is not the fitted threshold values, but a method for treating guardrails as
calibrated, versioned, monitored, and governed production controls.
