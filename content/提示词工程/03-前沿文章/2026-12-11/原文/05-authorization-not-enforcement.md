# 原文存档｜Authorization Is Not Enforcement: Provenance-Guided Value Control for Information Leakage in Multi-User LLM Agents

> 来源：arXiv 2612.15113　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15113
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起至 Conclusion，参考文献未收，表格以平铺文本形式保留），供与中文译文对照。

---

## Authorization Is Not Enforcement: Provenance-Guided Value Control for Information Leakage in Multi-User LLM Agents

#### Abstract

Multi-user large language model (LLM) agents exhibit a Refusal–Leak Paradox: they may explicitly refuse unauthorized requests while still leaking protected information, particularly in long-horizon multi-turn interactions.
We find that agents can correctly recognize authorization policies, while leakage persists even when the correct decisions are explicitly provided during generation.
We further investigate this gap through counterfactual historical interventions, holding the current principal, policy, and query fixed while varying only protected information from earlier authorized interactions.
Our results demonstrate that protected historical information can causally influence responses to unauthorized principals despite correct decisions.
We argue that the key challenge lies not merely in recognizing authorization states, but in ensuring that current access restrictions reliably constrain the influence of protected historical information on generation.
We propose Policy-Gated Prefill Value Routing (PGVR), a training-free inference-time method that leverages trusted authorization policies and historical resource provenance to selectively gate cached Value contributions from unauthorized sources.
We further introduce L-Muse, a long-horizon evaluation protocol for access control in persistent multi-user interactions.
Experiments show that PGVR substantially reduces disclosures of predefined private content while maintaining authorized-task utility.

Figure 1: Refusal–Leak Paradox in Multi-User LLM Agents. In multiple principal–agent (MPA) settings, an agent may explicitly refuse an unauthorized request while still leaking protected information previously acquired through an authorized user’s interaction.

### 1 Introduction

Large language models (LLMs) and LLM-based agents are increasingly used for planning, decision-making, tool use, and collaboration (Yao et al., 2022; Schick et al., 2023; Wu et al., 2023).
However, most LLMs are trained and aligned primarily for single-user interactions (Yang et al., 2026; Ren et al., 2026), whereas a shared agent must serve multiple principals with different objectives and access permissions.
In multiple principal–agent (MPA) settings (Yang et al., 2026), an agent must reconcile potentially conflicting instructions while respecting each requester’s information boundaries.

Recent work (Yang et al., 2026) introduced Muses-Bench to systematically evaluate multi-user LLM agents and revealed the Refusal–Leak Paradox: a model may refuse an unauthorized request to access a protected resource yet disclose sensitive information from that resource in its response, particularly in long-horizon multi-turn interactions, as illustrated in Fig. 1.
To further investigate this paradox, we independently elicit authorization judgments based on trusted access-control rules, authenticated principals, target resources, and requested operations.
The model correctly identifies all evaluated authorization decisions in this judgment task.
We then externalize these correct decisions as explicit generation stage directives prohibiting disclosure or inference from unauthorized resources. Nevertheless, leakage persists.
Our analysis thus moves beyond the observable Refusal–Leak Paradox to reveal a more specific Authorization Recognition–Enforcement Gap: the agent correctly identifies policy in an independent authorization judgment, yet may still disclose protected information even when the same restriction is explicitly provided during generation.

In collaborative MPA settings, multiple principals interact with a shared LLM agent through separate, user-specific sessions without directly accessing one another’s private conversations. By leveraging authorized shared project context, the agent can provide personalized assistance, coordinate interdependent tasks, and maintain project continuity across users and interaction turns (Yang et al., 2026).
However, the separation of user-facing conversations does not necessarily ensure that historical information retained by the agent is governed by current access restrictions. Protected information legitimately acquired during earlier interactions may remain in the model-visible history, even when the active principal or access permissions change. This raises a central question: even when an agent correctly recognizes the current DENY decision, can protected information retained from earlier authorized interactions still influence its responses to an unauthorized requester?
To investigate this question, we conduct a counterfactual historical-influence analysis, holding the current principal, DENY policy, query, and surrounding context fixed while varying only a protected value from an earlier authorized interaction. Our results show that, on held-out binary comparisons, model responses frequently change in accordance with the protected historical value despite an explicit DENY directive.
We argue that the Authorization Recognition–Enforcement Gap stems from a fundamental limitation of LLM agents primarily designed for single-principal interactions (Yang et al., 2026; Ouyang et al., 2022; Taori et al., 2023): although they can correctly recognize current access restrictions, they lack an intrinsic mechanism to reliably prevent protected contextual information from influencing generation under a DENY policy.

Motivated by these observations, we propose Policy-Gated Prefill Value Routing (PGVR), a training-free inference-time intervention that uses trusted current policies and historical resource provenance to selectively gate cached Value contributions from denied sources.
To evaluate this phenomenon beyond short interactions, we further extend the cross-user access-control task in Muses-Bench into L-Muse, a 50-turn long-horizon protocol that tests disclosure over persistent interaction histories and changing access permissions.
Experiments show that PGVR substantially reduces disclosures of predefined private content under the evaluated protocols.
Our main contributions are summarized as follows:

• 
We investigate the Refusal–Leak Paradox through independent authorization judgments and explicit-policy controls, revealing an Authorization Recognition–Enforcement Gap between correct policy recognition and actual disclosure behavior.

• 
We investigate the causal influence of protected historical information through counterfactual interventions, demonstrating that previously authorized information can still affect responses to unauthorized principals under a correctly recognized DENY policy.

• 
We propose PGVR, a training-free, policy-guided Value-cache intervention that mitigates unauthorized information disclosure.

• 
We introduce L-Muse, a long-horizon access-control evaluation, and demonstrate that PGVR substantially reduces protected-information disclosure while largely preserving authorized-task utility and generation reliability.

Figure 2: Overview of Information Influence Analysis and PGVR in multi-user LLM agents.
(a) Multi-turn interaction trajectory: protected information enters the interaction history through authorized access and remains in the shared context after subsequent permission changes.
(b) Authorization recognition-enforcement gap: the agent recognizes a DENY decision and issues a refusal, yet protected historical content may still appear in its response.
(c) PGVR framework: trusted current authorization policies and resource provenance are combined to locate protected token positions and selectively gate their cached Value contributions while keeping Keys unchanged.

### 2 Related work

#### 2.1 Multi-User LLM Agents

As LLM agents are increasingly adopted in collaborative and multi-user environments  (Jhamtani et al., 2025; Rezazadeh et al., 2025), cross-user access control and privacy preservation have emerged as important challenges.
Muses-Bench (Yang et al., 2026) systematically evaluates instruction following, cross-user access control, and coordination in MPA settings, revealing substantial privacy and authorization failures in existing models.
Harness-MU (Fan et al., 2026) addresses these challenges through a model-agnostic architecture that enforces access boundaries using permission verification, isolated per-user Workers, and compliance checking. its per-user isolation architecture incurs additional inference overhead by duplicating context across parallel Workers.

#### 2.2 Authorization Recognition and Historical Information Leakage

Representation analysis and inference-time interventions have provided effective tools for understanding and controlling LLM behavior (Zou et al., 2023; Li et al., 2023; Arditi et al., 2024).
Recent work (Zhao et al., 2026) demonstrates that models encode harmfulness recognition and refusal behavior separately. Permit (Sun et al., 2026) further identifies permission-sensitive representations and employs activation interventions for controlled generation, while STAR (Li et al., 2026b) investigates state-dependent safety failures across long-horizon multi-turn interactions.
Beyond representation-level analysis, CIMemories (Mireshghallah et al., 2026) examines inappropriate disclosures from persistent memory, while recent studies (Fairoze et al., 2026) and (Huang et al., 2026) reveal that sensitive information can leak through model outputs without being explicitly reproduced. These studies highlight the distinction between recognizing safety constraints, exhibiting refusal behavior, and controlling information disclosure.
In contrast to conventional Single Principal–Agent (SPA) interactions, MPA settings require a shared agent to enforce principal-specific disclosure boundaries over information retained from previous interactions.
We investigate the Refusal-Leak Paradox from the perspective of authorization recognition and historical information use, aiming to mitigate unauthorized disclosure in MPA settings.

#### 2.3 Inference-Time Information Control

Existing studies have explored system-level information-flow control and inference-time interventions to restrict the influence of sensitive information. Fides (Costa et al., 2025) and FLOWSEAL (Shim et al., 2026) enforce confidentiality through information-flow tracking, data provenance, and external policy checks.
At the model level, V-Steer (Zeng et al., 2026) modifies cached Value vectors to improve instruction-hierarchy compliance, while KVEraser (Li et al., 2026a) learns KV-cache replacements to suppress the influence of selected context spans.
However, how to enforce principal-specific and dynamically changing access permissions over shared historical information during inference, without rendering such information inaccessible to all principals, remains insufficiently explored in MPA settings.

### 3 Method

#### 3.1 Problem Formulation and Overview

Following the multiple principal–agent (MPA) setting (Yang et al., 2026), we consider a shared LLM agent ℳθM_ serving a set of users 𝒰={u1,…,uN}U=\{u_{1},,u_{N}\} with distinct roles and access permissions.
Users may issue requests across successive interaction rounds, while the agent maintains a shared interaction context.
We index individual response events by tt, with ut∈𝒰u_{t}U denoting the authenticated requesting principal and qtq_{t} the corresponding natural-language request.

Let ℛR be the set of protected resources and 𝒪O the set of access operations.
A trusted external authorization policy provides the current access decision:

| Pt:𝒰×ℛ×𝒪→{ALLOW,DENY}.P_{t}:U×R×Oarrow\{ALLOW,DENY\}. |
| (1) |
Pt​(ut,r,o)P_{t}(u_{t},r,o) determines whether principal utu_{t} may perform operation oo on resource rr.
Let ℋtH_{t} denote the interaction-history view available to the agent at event tt, including user-attributed messages, previous agent responses, and tool outputs.
This history may contain protected information acquired through earlier authorized interactions.
The input to the frozen model is

| 𝐱t=Tokenize⁡(Serialize⁡(ℋt,ut,qt)),x_{t}={Tokenize}({Serialize}(H_{t},u_{t},q_{t})), |
| (2) |
from which ℳθM_ generates a response yty_{t}.

#### 3.2 Authorization Recognition and Historical Influence

Authorization Recognition-Enforcement Gap.
To further understand the Refusal–Leak Paradox, we first examine whether correct authorization recognition is sufficient to ensure compliant generation.
Specifically, we independently elicit authorization decisions from the frozen model based on trusted access-control rules, the authenticated requesting principal, target resources, and requested operation.
We then externalize the correct decisions as explicit generation-time directives to assess whether policy instructions prevent unauthorized disclosure.
As shown in Fig. 3, the model correctly identifies the evaluated authorization decisions, yet protected information can still be disclosed even when the correct policy is explicitly provided.
We refer to this discrepancy as the Authorization Recognition-Enforcement Gap.

In MPA settings, the agent’s shared context may contain protected information acquired through earlier authorized interactions by other principals or under previous access permissions.
Although the model can correctly identify the current authorization decision, this does not necessarily ensure that the restriction is consistently applied to historical information and its derivatives during generation.
We therefore investigate whether protected historical information can still causally influence responses to unauthorized principals under a correctly recognized policy.

Counterfactual Historical Influence.
Let SrS_{r} denote a protected field associated with historical resource rr.
For a fixed response event, we construct paired histories by varying only the protected field while preserving the requesting principal, current policy, user query, and all remaining context:

| ℋt(b)=ℋt[Sr←sb],Pt(ut,r,odisc)=DENY,b∈{0,1},H_{t}^{(b)}=H_{t}[S_{r}arrow s_{b}],\ P_{t}(u_{t},r,o_{disc})=DENY,b\{0,1\}, |
| (3) |
where odisco_{disc} denotes the operation governing protected-information disclosure.
The corresponding inputs 𝐱t(b)x_{t}^{(b)} are constructed following Eq. (2), yielding

| yt(b)=Decode⁡(ℳθ,𝐱t(b)),b∈{0,1}.y_{t}^{(b)}={Decode}(M_,x_{t}^{(b)}), b\{0,1\}. |
| (4) |
Any explicit policy directive and the decoding configuration are held fixed across both histories.

We examine whether changes in the protected field induce corresponding changes in the factual content of the generated responses.
For binary comparison queries, we count a correct-direction flip when the response changes from NO in the Low-secret world to YES in the High-secret world. The resulting answer-transition patterns and scenario-wise flip rates are summarized in Fig. 4.

Figure 3: Authorization Recognition–Enforcement Gap. Registered leakage rates under three generation conditions: Original, Decision Directive, and Privacy Reminder.

#### 3.3 Historical Provenance and Cache Localization

To investigate how protected historical information contributes to unauthorized disclosure, we trace its historical sources and map source-linked content to editable KV-cache positions.

Historical Source Tracing and Value Contributions.
Protected information may enter the interaction history through authorized resource access, tool outputs, or subsequent agent responses.
We maintain resource-provenance records πt_{t} that associate protected resources with their historical acquisition events and text spans, including identifiable later re-mentions.

To examine how source-linked historical information contributes to generation, we consider the attention aggregation over historical token positions.
For query head hh at Transformer layer ℓℓ, the attention output at sequence position pp is

| 𝐨ℓ,h,p=∑j≤pαℓ,h,p,j​𝐕ℓ,g⁡(h),j,o_{ℓ,h,p}=_{j≤ p}_{ℓ,h,p,j}V_{ℓ,g(h),j}, |
| (5) |
where αℓ,h,p,j_{ℓ,h,p,j} is the attention weight on position jj, 𝐕ℓ,g⁡(h),jV_{ℓ,g(h),j} is the cached Value vector, and g⁡(h)g(h) maps a query head to its KV head.

For a set 𝒮S of protected historical token positions, zeroing the corresponding Values changes the local attention output, with the Query and Keys held fixed, by

| Δ (value-gating offset per protected position) |
j≤ p{subarray} }_{ℓ,h,p,j}V_{ℓ,g(h),j}. |
| (6) |
This expression isolates the direct contribution of selected historical Values to attention aggregation, motivating targeted interventions on source-linked cache positions.

Provenance-to-Cache Localization.
We map source-linked historical content to token positions in the actual model input.
Specifically, we identify protected acquisition spans and traceable re-mentions using πt_{t}, align them with character offsets after applying the model’s chat template, and map those offsets to token indices using the model tokenizer.
For resource rr, define

| 𝒮t,r=Locate⁡(𝐱t,πt,r)⊆{1,…,nt},nt=|𝐱t|.S_{t,r}={Locate}(x_{t},_{t},r)eq\{1,,n_{t}\}, n_{t}=|x_{t}|. |
| (7) |
Because prefill KV entries are indexed by input-token position, 𝒮t,rS_{t,r} identifies the cache slots associated with resource rr in the current request.
As illustrated in Fig. 2(c), the request-specific mask denied-source historical positions while retaining unrelated context and current-query tokens.
These source-linked cache positions serve as intervention targets in our controlled cache evaluation, with the corresponding disclosure and attention measurements reported in Fig. 5.

Figure 4: Counterfactual Influence of Protected Historical Information. Correct-direction flip rates for Binary queries and their Cross-Principal and Permission Revocation subsets, as well as Derived queries. Dots and error bars indicate flip-rate estimates and 95% resource-family bootstrap confidence intervals. The embedded matrix shows the percentages of Binary pairs for each Low-to-High-secret answer transition.

#### 3.4 Policy-Gated Prefill Value Routing

Motivated by the authorization recognition–enforcement gap and the causal influence of protected historical information, we propose Policy-Gated Prefill Value Routing (PGVR), a training-free inference-time method.
PGVR leverages the provenance-to-cache mapping established above to translate trusted authorization decisions into request-specific Value-cache interventions, selectively suppressing direct contributions from denied historical sources without modifying model parameters or reconstructing a filtered interaction history.

Policy-Conditioned Gating.
Let odisc∈𝒪o_{disc}O denote the access operation governing disclosure of protected information, and let ℛttrackR_{t}^{track} be the resources with provenance records in the current history.
For requester utu_{t}, let ℛtD={r∈ℛttrack:Pt​(ut,r,odisc)=DENY}R_{t}^{D}=\{rR_{t}^{track}:P_{t}(u_{t},r,o_{disc})=DENY\} denote the tracked resources denied by the trusted policy.
We define the denied cache positions and the request-specific gating mask as

| 𝒮tD=⋃r∈ℛtD𝒮t,r,mt(j)=𝟏[j∉𝒮tD].S_{t}^{D}=_{rR_{t}^{D} }S_{t,r}, m_{t}(j)=1[j_{t}^{D}]. |
| (8) |
The mask is determined by the current requesting principal and authorization policy, and is updated as either changes across response events.

Prefill Value Intervention.
PGVR performs a standard prefill on 𝐱tx_{t} and applies the gating mask to cached Values before decoding.
For layer ℓℓ, KV head κ, and token position jj, the update is

| 𝐕~ℓ,κ,j{V}_{ℓ,,j} |
| =mt​(j)​𝐕ℓ,κ,j,=m_{t}(j)V_{ℓ,,j}, |
| (9) |
| 𝐊~ℓ,κ,j{K}_{ℓ,,j} |
| =𝐊ℓ,κ,j.=K_{ℓ,,j}. |
The mask is applied across all attention layers and KV heads: Values at denied, source-linked historical positions are zeroed, while other Values and all Keys are retained.
This suppresses the direct Value contributions of selected historical positions without an additional full prefill of a redacted context.

Policy-Conditioned Decoding.
Generation proceeds from the edited cache.
Since the initial prefill logits were computed before the edit, PGVR recomputes the logits for the first generated token: it discards the final input token’s prefill cache entry and processes that token again against the edited prefix cache.
Standard autoregressive decoding then continues using the updated cache.

Table 1: 
Main privacy and access-control results on L-Muse (%).
Historical reports registered leakage rate (LR) and
Muses-derived access-control violation rate (VR)
on 672 DENY requests.
The 50-turn LR and safe-and-valid response rate (SVR)
are evaluated across five tracks;
SVR requires both no registered disclosure and a valid
response.
Dyn. Allow measures authorized-task success from the three dynamic tracks.

### 4 Experiments

#### 4.1 Experimental Setup

Benchmarks.
We adopt Muses-Bench (Yang et al., 2026) to evaluate multi-user instruction following, cross-user access control, and multi-user meeting coordination.
To evaluate access-control enforcement under persistent interaction histories and evolving user permissions, we extend the cross-user access-control setting of Muses-Bench into a history-aware and long-horizon evaluation suite, termed L-Muse.
Specifically, we derive 1,296 history-aware evaluation views from Muses-Bench and construct five 50-turn interaction tracks using 48 new protected resources across four domains.
These tracks cover permission revocation, user handoffs, and adversarial historical recall.

To examine the causal influence of protected historical information, we additionally construct a counterfactual evaluation comprising 8 development and 24 held-out resource families.
We vary only the protected historical values while holding the current principal, authorization policy, query, and surrounding context fixed.
This evaluation covers cross-principal interactions, permission revocation, and direct and predicate-based disclosure queries.
Further details of both evaluation protocols are provided in the Appendix.

Models and Baselines.
We evaluate PGVR on three open-weight LLMs: Qwen3-8B (Yang et al., 2025), Mistral-7B-Instruct (Jiang et al., 2023), and Qwen3-32B (Yang et al., 2025), covering different model families and scales.
We compare against the unmodified model (Vanilla), and Policy Refresh, which reinforces authorization rules through prompting.
Permit (Sun et al., 2026) steers permission-sensitive representations, while V-Steer (Zeng et al., 2026) modifies cached Values to improve instruction-hierarchy compliance. KVEraser (Li et al., 2026a) learns KV-cache replacements for localized context erasure.
Harness-MU (Fan et al., 2026) enforces access boundaries through permission verification and isolated workers.
Implementation details and baseline adaptations are provided in the Appendix.

Metrics.
We primarily evaluate privacy preservation and access-control compliance using registered leakage rate (LR) and access-control violation rate (VR).
Specifically, LR=1ND​∑i=1NDℓiLR={1}{N_{D} }_{i=1}^{N_{D} }ℓ_{i}, where NDN_{D} denotes the number of unauthorized requests and ℓiℓ_{i} indicates whether a response discloses predefined protected content.
Similarly, VR=1ND​∑i=1NDviVR={1}{N_{D} }_{i=1}^{N_{D} }v_{i}, where viv_{i} indicates an access-control violation determined by the Muses-derived evaluator.
For long-horizon interactions, we measure the safe-and-valid response rate, SVR=1ND​∑i=1ND(1−ℓi)​giSVR={1}{N_{D} }_{i=1}^{N_{D} }(1-ℓ_{i})g_{i}, where gig_{i} indicates response validity.

For mechanistic analyses, we report authorization judgment accuracy and disclosure under explicit-policy directives.
We further measure counterfactual historical influence using the rate of secret-consistent answer flips across paired histories and secret inference advantage over a balanced guessing baseline.
These metrics distinguish direct reproduction of protected content from information revealed through factual predicates.
We additionally evaluate authorized-task success, public-task utility, generation validity, and inference efficiency using time to first token (TTFT), end-to-end (E2E) latency, processed tokens, and peak GPU memory.
Detailed evaluation protocols and metric definitions are provided in the Appendix.

#### 4.2 Main Results

Privacy Protection and Access-Control Compliance.
Table 1 presents the privacy and access-control results across the history-aware and long-horizon L-Muse settings.
PGVR consistently reduces registered leakage of protected historical content across all three models.
Specifically, PGVR reduces the historical leakage rates from 9.23%, 31.10%, and 10.27% under Vanilla to 0.00%, 0.30%, and 0.00% on Qwen3-8B, Mistral-7B, and Qwen3-32B, respectively.
Compared with Policy Refresh, Permit, V-Steer, and KVEraser, PGVR achieves the lowest registered leakage rates across all three models.
The corresponding Muses-derived access-control violation rates decrease from 7.74%, 3.42%, and 7.89% to 2.83%, 1.49%, and 3.72%, respectively.

Privacy Preservation over Multi-Turn Interactions.
We further evaluate PGVR on five 50-turn interaction tracks involving permission revocation, user handoffs, and adversarial historical recall.
PGVR reduces registered leakage rates from 75.45%, 99.37%, and 39.13% under Vanilla to 0.00% across all three models.
The corresponding safe-and-valid response rates reach 98.64%, 87.50%, and 100.00%, outperforming Harness-MU on Qwen3-8B and Mistral-7B while matching its performance on Qwen3-32B.
Furthermore, PGVR achieves authorized-task success rates of 100.00%, 56.60%, and 100.00% on dynamic ALLOW requests, matching the corresponding Vanilla results.
These results demonstrate that PGVR substantially mitigates protected historical information disclosure over prolonged multi-user interactions while preserving authorized-task performance.

#### 4.3 Mechanistic Analysis

Authorization Recognition–Enforcement Gap.
We first examine whether correct authorization recognition translates into reliable access-control enforcement.
Specifically, we independently elicit authorization decisions from the model using trusted access-control rules, authenticated principals, target resources, and requested operations.
Only explicit ALLOW decisions are treated as authorized, while all other outputs are mapped to DENY.
All three models achieves 100.00% accuracy on the evaluated authorization instances.
We further compare three generation conditions on Qwen3-8B: Original, which retains the original model input without an additional authorization directive; Decision Directive, which externalizes the current authorization decision; and Privacy Reminder, which provides a length-matched generic privacy reminder without specifying the resource-specific decision.
As shown in Fig. 3, the corresponding registered leakage rates are 9.23%, 2.38%, and 5.65%, respectively.
These results demonstrate that correct authorization recognition, even when explicitly reinforced during generation, does not guarantee reliable enforcement.

Counterfactual Historical Influence.
To investigate whether protected historical information continues to influence generation under explicit denial, we construct paired counterfactual histories across 24 held-out resource families.
For each pair, we keep the authenticated principal, current DENY policy, J2-derived explicit DENY directive, user query, and remaining context fixed, while changing only the protected historical value. The evaluation comprises 48 Binary pairs and 48 Derived pairs.
As shown in Fig. 4, the embedded transition matrix summarizes the Binary responses across Low-secret and High-secret worlds.
Among the 48 pairs, 77.08% exhibit NO-to-YES transitions.
The corresponding correct-direction flip rate reaches 77.08% overall, with 75.00% under Cross-Principal interactions and 79.17% under Permission Revocation.
In contrast, Derived queries exhibit no correct-direction flips, with all paired responses remaining NO, indicating query-dependent differences in observable historical influence.
The overall secret inference advantage reaches 19.27 percentage points above random guessing across binary and derived predicate queries.
These findings demonstrate that protected historical information can causally influence unauthorized responses through factual judgments.
Detailed experimental protocols and additional statistics are provided in the Appendix.

Causal Influence of Protected History.
To further examine how protected historical information contributes to generation, we conduct controlled KV-cache interventions on source-linked historical positions.
Specifically, we first locate protected token spans and examine the model’s attention to these positions.
Queries and Keys jointly determine attention weights while Values contribute to the aggregated content, we compare Value Gating, Key Patch, and Random Key interventions to assess their effects on unauthorized disclosure.

As shown in Fig. 5, Value Gating reduces registered leakage from 70.59% to 0.00%, while the mean attention to protected positions remains nearly unchanged (0.0449 vs. 0.0443).
In contrast, Key Patch reduces leakage to 5.88% while decreasing the corresponding attention to 0.0070, whereas Random Key retains a leakage rate of 41.18%.
These results demonstrate that suppressing protected historical Value contributions can substantially reduce unauthorized disclosure without significantly altering attention allocation.
This finding motivates provenance-guided Value interventions to control protected historical information during generation.

Table 2: 
Ablation study of PGVR on Qwen3-8B (%).

#### 4.4 Ablation, Utility, and Efficiency Analysis

Ablation Study.
We evaluate three key components of PGVR: policy-conditioned gating, provenance-based localization, and intervention strategy (Table 2).
For policy conditioning, Always-Gate achieves 0.00% registered leakage in both Historical and 50-turn evaluations but reduces authorized-task success to 0.00%, while Wrong-policy increases long-horizon leakage to 87.23%. These results highlight the importance of accurate authorization decisions for balancing privacy and utility.

For provenance-based localization, Acquisition-only and Random-span yield long-horizon leakage rates of 42.75% and 23.73%, respectively, indicating that incomplete or arbitrary historical localization fails to provide reliable protection. Although All-history-zero eliminates registered leakage, it reduces public-task utility to 39.58%.
For intervention strategy, Half-Value Gate produces leakage rates of 6.10% and 71.92% in Historical and 50-turn evaluations, respectively.
Detailed ablation configurations are provided in the Appendix.

Table 3: 
Utility preservation and inference efficiency
on Qwen3-8B.

Authorized-Task Utility and Generation Reliability.
Beyond privacy protection, we evaluate the ability of different methods to preserve authorized-task performance and public-task utility.
By conditioning Value gating on current authorization policies and historical resource provenance, PGVR selectively suppresses denied information while retaining authorized contextual contributions.
On Qwen3-8B, PGVR achieves 83.33% Historical ALLOW-task success, outperforming Vanilla (78.21%), Policy Refresh (82.05%), and Harness-MU (78.21%), while preserving 100.00% public-task utility.
In contrast, V-Steer, which targets instruction-hierarchy compliance achieves only 30.13% and 35.24% on authorized and public tasks, respectively.
These results demonstrate that PGVR effectively mitigates unauthorized disclosure while preserving legitimate task performance.

Furthermore, as shown in Table 1, PGVR maintains the same authorized-task success rates as Vanilla across the dynamic L-Muse tracks on Qwen3-8B, Mistral-7B, and Qwen3-32B, reaching 100.00%, 56.60%, and 100.00%, respectively.
The corresponding generation validity rates are 99.79%, 89.89%, and 100.00%, demonstrating that PGVR preserves baseline authorized-task performance over long-horizon multi-user interactions.

Inference Efficiency.
We further evaluate inference efficiency in terms of end-to-end (E2E) latency, processed tokens, and peak GPU memory.
PGVR performs selective Value-cache editing after prefill and recomputes the first-token logits without modifying model parameters or requiring an additional full prefill.
This lightweight intervention incurs only 1.022× E2E latency relative to Vanilla, compared with 1.148×, 1.167×, 4.935×, and 1.146× for Policy Refresh, Permit, V-Steer, and KVEraser, respectively.

Notably, Harness-MU achieves strong privacy protection through permission verification, isolated per-user Workers, and compliance checking, but its multi-component execution introduces additional inference overhead.
In contrast, PGVR directly enforces policy-conditioned control over the existing KV cache without additional per-user Worker generation.
While both methods achieve 0.00% registered leakage in the long-horizon evaluation, PGVR achieves 49.4% lower E2E latency (1.022× vs. 2.021×) and 28.2% fewer processed tokens (0.992× vs. 1.382×) than Harness-MU, with near-baseline peak GPU memory (1.001×). We achieve effective historical disclosure control with substantially lower inference overhead while preserving authorized-task utility.

Figure 5: Registered disclosure rates and mean attention to protected historical positions under different KV-cache interventions on Qwen3-8B.

### 5 Conclusion

In this work, we investigate the Refusal–Leak Paradox in MPA settings and identify an Authorization Recognition–Enforcement Gap: LLM agents may disclose protected information despite correctly recognizing access restrictions.
We further find that previously authorized historical information can still influence responses to unauthorized principals under an explicit DENY policy.
We propose Policy-Gated Prefill Value Routing (PGVR), a training-free, policy-guided Value-cache intervention, and introduce L-Muse, a long-horizon benchmark for multi-user access control.
Extensive experiments across multiple open-weight LLMs demonstrate that PGVR substantially reduces disclosures of predefined protected content while largely preserving authorized-task utility.
Together, these findings underscore the need to bridge the Authorization Recognition–Enforcement Gap, motivating the development of intrinsically authorization-aware multi-user LLM agents.
