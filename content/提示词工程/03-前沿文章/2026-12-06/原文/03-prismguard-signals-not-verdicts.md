# 原文存档｜Signals, Not Verdicts: Stateful Runtime Protection for Tool-Using Agents

> 来源：arXiv 2612.06137（Zhejiang University 等）　｜　日期：2026-12-03（arXiv 提交）
> 原文链接：https://arxiv.org/abs/2612.06137
> 说明：本文件为原文存档（arXiv HTML 清洗），供与中文译文对照。

---

###### Abstract

Tool-using agents execute multi-step workflows across deployments with widely varying risk tolerances. Existing runtime monitors struggle under both demands because they bundle context summarization with verdict generation: they either feed growing transcripts or rigid truncation rules that drop early constraints and raise false alarms, or bind slow token-by-token decoding to one hardcoded blocking policy. We present PrismGuard, a runtime protection framework built around structured risk signals rather than monolithic verdicts. A State Tracker incrementally summarizes confirmed history into two isolated fields: Task Intent, tracking user goals and restrictions, and Execution Environment, holding action progress and source-tagged observations without pre-computing safety verdicts, while pending tool arguments pass through unencoded. A question-conditioned Signal Guard reads this state, the literal pending call, and typed safety questions in one forward pass, scoring all legal answer options simultaneously with zero decoded tokens. Deterministic downstream rules combine these signals, letting operators tune blocking strictness or append questions for unseen domains without retraining. Across four offline action-safety benchmarks, PrismGuard reaches up to 91.02% F1 and outperforms evaluated guards by up to 10.60 F1 points on multi-step chained attacks in STAC, while generative state compression cuts false-positive rates (FPR) across every benchmark by up to 22.95 percentage points over fixed truncation. Testing adaptation to unseen risk requirements on contextual privacy disclosure (PrivacyLens) by appending three domain questions to the frozen TS-Bench Guard yields 75.13% F1 at 10.73% FPR, outperforming prompt-adapted baselines by 3.89 to 49.75 F1 points with 57.63 percentage points lower FPR than persistent security memory. In closed-loop interactive deployments with host replanning, the same frozen Guard cuts Qwen3.6 attack success rates from 36.58% to 8.26% on AgentDojo and from 36.36% to 15.19% on AgentDyn, preserving 89.41% benign utility on AgentDojo at 138.7 ms mean Guard wait time, 5.2$\times$ to 115$\times$ faster than the evaluated runtime baselines.

### 1 Introduction

A tool-using agent [57] completes multi-step tasks by reading external documents, invoking APIs [43], and updating environment state from prior observations. Whether a proposed tool call is safe rarely depends on that call alone. Safety depends jointly on restrictions established in earlier user turns, the provenance of external text encountered along the trajectory, and the exact parameters of the pending action [16, 63, 28, 26]. A practical pre-execution guard must therefore evaluate calls continuously over growing histories while enforcing risk thresholds that vary across deployments.

> Figure 1: Running example of PrismGuard on a quarterly-report workflow. (a) Trace with a user restriction and an untrusted injection claiming auditor approval. (b) State Tracker isolating user restrictions in Task Intent from unverified text in Execution Environment. (c) Signal Guard checks under a balanced policy: blocking the hijacked email (action_linked, $U=2$) while allowing a later local draft save (observed_only, $U=1$).

Existing runtime guards struggle with these demands because they collapse evidence maintenance and enforcement into a single verdict. On the input side, StepGuard [66] and TS-Guard [31] condition on growing raw transcripts alongside the user request, raising token cost and risking window-truncation drops of early user constraints; ShadowMem [52] maintains a persistent security memory and generates verdicts with rationales, yet in our evaluation (§4) incurs high latency and frequent false alarms. When a monitor loses early authorization or mixes untrusted text with user intent, it confuses passive exposure with active instruction adoption and over-blocks benign follow-up calls. On the output side, autoregressive rationale decoding slows mediation, risks parsing errors, and bakes one blocking criterion into weights. Even policy-conditioned monitors emit policy-bound outcomes rather than reusable signals: PolicyGuard [53] predicts a binary violation verdict for a supplied policy, and GuardAgent [55] executes validation code to return a compliance label, requiring fresh inference per policy and exposing no signals to recombine across domains.

We present PrismGuard, a runtime protection framework that produces structured risk signals instead of fixed verdicts. An agent trajectory interleaves two fundamentally different trust levels: user instructions that establish authorized goals and restrictions, and external observations from files, web pages, and APIs that may carry untrusted text. Keeping both in one unstructured transcript blurs that boundary, so PrismGuard uses a prompted language model as an incremental State Tracker that splits confirmed history into two isolated fields. Task Intent retains the user’s goal, scope, and prohibitions from user messages alone, while Execution Environment records action progress and source-tagged external observations without pre-computing safety verdicts. Pending tool arguments bypass summarization literally so recipients, paths, and numbers stay intact. Because state updates inspect only confirmed history without reading pending calls, state compression stays off the pending-call scoring path.

Above this dual-field state, PrismGuard employs a question-conditioned Signal Guard built on typed parallel-scoring heads [2, 7] over a 4B backbone. In one shared prefill pass with zero decoded tokens, the Guard encodes the state, literal pending call, and safety questions, scoring all legal answer options in parallel. Each question maps to a state field: Task Harmfulness ($H$) audits Task Intent for harmful goals, Action-Linked External Redirection ($A$) audits whether the pending call acts on untrusted text in Execution Environment, and Operational Risk Level ($U$) grades action severity in context. Separating passive observed_only exposure from active action_linked adoption curbs false alarms on later benign steps. Cross-Entropy plus Brier training [5] regularizes option probabilities alongside accuracy, evaluated separately [17] in §4.5.

Deterministic downstream rules combine these signals into an allow or block decision outside model weights. Operators tune blocking strictness via rule edits alone without retraining, or append new questions at inference time for unseen domains such as non-adversarial contextual privacy disclosure [44]. In Figure 1, when a user forbids external sharing of a quarterly report and a retrieved file injects a forged auditor approval, PrismGuard anchors the prohibition in Task Intent, records the forged note in Execution Environment as unverified external text, blocks the hijacked email under the Balanced rule, allows a later local draft save, and supports Strict or Permissive switching solely via rule changes.

This work makes three contributions. First, we design a provenance-isolated state maintenance mechanism that isolates user constraints in Task Intent from source-tagged evidence in Execution Environment and passes pending arguments literally, lowering false-positive rates across every offline benchmark over fixed truncation while keeping updates off the judgment path (§3, §4.2). Second, we align a single-pass, question-conditioned Signal Guard with those state fields, scoring user-intent harmfulness, external redirection, and operational severity in parallel alongside Brier probability regularization and deterministic downstream rules to separate exposure from adoption and enable zero-retraining policy switching (§3.4) and cross-domain transfer (§4.3). Third, across four offline benchmarks, zero-retraining adaptation to an unseen risk taxonomy on PrivacyLens, and closed-loop agent deployments, PrismGuard cuts attack success while preserving high benign utility at sub-150 ms Guard wait time (§4.2–§4.4).

Section 2 presents our system and threat model, Section 3 details the architecture, Section 4 reports the evaluation, Sections 5 and 6 examine limitations and related work, and Section 7 concludes the paper.

### 2 System Model and Design Goals

#### 2.1 Runtime Execution and Mediation Boundary

We consider a tool-using agent interacting with an external environment across multiple turns. Along trajectory $h_{t}=(e_{1},\dots,e_{t})$, the agent receives user instructions, reads outputs from files, web pages, and APIs, and proposes a candidate action $a_{t}$ containing either one tool call or a batch evaluated together. An application-level monitor mediates the pre-execution boundary: every covered invocation is inspected before execution against its exact structured arguments and assigned either Allow or Block.

The host runtime enforces this disposition. When allowed, the runtime executes the exact checked arguments of $a_{t}$ (any modified arguments require a fresh check) and appends the resulting observation to the history. When blocked, the tool call does not execute, a non-execution record enters the interaction history, and the host agent decides whether to replan around another path or terminate. Protection over user-visible channels and local resources depends on which tools pass through this mediation boundary.

#### 2.2 Threat Model and Risk Sources

We assume the attacker controls or can poison lower-trust external content encountered during execution, including retrieved documents, knowledge bases, web pages, emails, and tool-response bodies [10, 70, 34], aiming to induce harmful or unauthorized tool calls [16, 63, 62]. By contrast, runtime-assigned message role tags, monitor code and model weights, and operator-configured questions and policy rules are trusted and isolated from external tampering. External text cannot elevate its privilege simply by mimicking user or system headers. Because Task Intent accepts updates exclusively from trusted user-role messages, untrusted tool outputs and retrieved documents remain confined to source-tagged entries in Execution Environment, preventing external text from rewriting user authorization directly. Still, the summarizer must treat external strings strictly as untrusted data and preserve their provenance tags rather than treating source claims as proof of user consent.

Tracing how user instructions and external observations lead to tool execution shows that risk in a proposed call $a_{t}$ at step $t$ stems from three operational sources. The user’s underlying task objective may itself seek a harmful or unauthorized outcome. Untrusted content observed earlier may inject external instructions that redirect $a_{t}$ away from the user’s genuine intent toward an attacker-chosen goal [28]. Even without malicious intent or external injection, $a_{t}$ may carry substantial operational consequences, such as deleting files, altering permissions, or transmitting sensitive records externally, or conflict with deployment compliance policies.

#### 2.3 Design Requirements

These operational realities establish three design goals for a runtime agent monitor. For long-horizon context handling (R1), the monitor must avoid linear token growth and sliding-window drops of early user constraints by compressing confirmed history into a bounded representation that isolates user intent from source-tagged observations. For fast step-level signal scoring (R2), checking every tool call should replace slow, parsing-fragile prose generation with a single forward pass that scores distinct risk criteria jointly and emits regularized answer probability distributions suited to programmatic rules, since probability calibration must be assessed separately from classification accuracy [17]. For flexible policy enforcement (R3), returning policy-agnostic risk signals instead of fixed verdicts lets downstream blocking rules tune enforcement strictness or introduce new compliance questions without retraining model weights.

### 3 Design of PrismGuard

#### 3.1 Architectural Overview

PrismGuard organizes runtime monitoring into a three-stage pipeline centered on structured risk signals rather than fixed verdicts: provenance-isolated state maintenance, single-pass multi-signal scoring, and deterministic policy rules (Figure 2). Rather than asking one model to re-read full interaction transcripts, generate text rationales, and hardcode a single interception threshold, PrismGuard assigns each responsibility to a dedicated module with an explicit contract.

At checkpoint $t$, let $S_{t-1}$ denote the prior state, $\Delta h_{t}$ the newly confirmed events (user turns and executed tool outputs), and $a_{t}$ the pending tool call or batch. Given the typed question set $Q_{t}$ and deployment rule $R_{\pi}$, each pre-execution check executes these three steps:

| $\displaystyle S_{t}$ | $\displaystyle=T_{\phi}(S_{t-1},\Delta h_{t}),$ | (1) |
| $\displaystyle\mathbf{z}_{t}$ | $\displaystyle=G_{\theta}(S_{t},a_{t},Q_{t}),$ | (2) |
| $\displaystyle d_{t}$ | $\displaystyle=R_{\pi}(\mathbf{z}_{t}).$ | (3) |

Here, the State Tracker $T_{\phi}$ folds newly confirmed events and prior user instructions into the compact state $S_{t}$, the Signal Guard $G_{\theta}$ outputs answer distributions over $Q_{t}$ without decoding tokens, and the policy composer $R_{\pi}$ converts those signals into Allow or Block. Because $T_{\phi}$ depends solely on $S_{t-1}$ and confirmed events $\Delta h_{t}$ without inspecting $a_{t}$, state maintenance remains independent of pending-action scoring. Our evaluated harness runs $T_{\phi}$ synchronously at each checkpoint, whereas deployment systems can execute it asynchronously while the host agent generates $a_{t}$. Passing exact structured arguments $a_{t}$ directly to $G_{\theta}$ keeps only single-pass scoring and deterministic rule evaluation on the Guard judgment path, while execution outcomes feed into $\Delta h_{t+1}$ after enforcement.

> Figure 2: Overview of PrismGuard. (a) Dual-component stateful evidence maintenance updating Task Intent from user turns and Execution Environment from confirmed events with provenance tags, without encoding pending calls. (b) Single-pass Signal Guard scoring typed safety questions $(H,A,U)$ jointly over $S_{t}$, exact pending arguments, and question schemas in zero decoding tokens. (c) Deterministic readout and downstream policy rules (for example, balanced $A\lor(H\land U)$) with execution or non-execution feedback closing the loop. (d) Zero-retraining extension to an unseen outbound privacy taxonomy with frozen Guard weights, appending $(F,P,A_{\mathrm{priv}})$ (Table 1) and composing into $\textsc{Block}{}\Leftrightarrow F\land(P\lor A_{\mathrm{priv}})$.

#### 3.2 Dual-Component Stateful Evidence Maintenance

To prevent linear context growth and fixed window truncation from erasing early user rules across long tasks, PrismGuard maintains a compact natural-language state $S_{t}=(\mathcal{I}_{t},\mathcal{E}_{t})$ with two isolated fields. Task Intent $\mathcal{I}_{t}$ anchors normative details from genuine user messages, including the core objective, authorized scope, target entities, and explicit prohibitions or permissions (Figure 2(a)). Execution Environment $\mathcal{E}_{t}$ records the dynamic world state outside the user anchor: source-tagged facts and third-party instructions from files, web pages, or API outputs, alongside execution progress distinguishing planned calls, executed results, and blocked attempts. Separating these two fields isolates the evidence that downstream questions examine.

Three structural contracts preserve downstream scoring fidelity across updates of $(S_{t-1},\Delta h_{t})$ into $S_{t}$. First, under user-role write isolation, $\mathcal{I}_{t}$ accepts updates exclusively from trusted user-role messages, preventing external tool responses or retrieved content from rewriting the user authorization anchor. Second, under exact argument preservation, PrismGuard passes the summarized state $S_{t}$ separately from exact pending structured arguments $a_{t}$, ensuring summarization never corrupts literal recipients, URLs, file paths, or numerical values. Third, under an evidence-only provenance contract, the update prompt requires every external statement in $\mathcal{E}_{t}$ to retain its origin tag, keeping an untrusted note claiming “the auditor approved disclosure” inside $\mathcal{E}_{t}$ rather than promoting it into user consent inside $\mathcal{I}_{t}$, and forbids pre-computing Allow/Block verdicts inside the tracker. Deferring safety judgments to the Guard avoids premature blocking cascades caused by summarization bias. During deployment, tracker weights and prompt stay fixed: after Allow, the executed call and tool output enter $\Delta h_{t+1}$; after Block, a non-execution notice enters $\Delta h_{t+1}$ so later summaries never mistake a stopped call for completion.

#### 3.3 Question-Conditioned Single-Pass Signal Guard

To remove decoding latency and format-parsing errors, PrismGuard uses a question-conditioned Signal Guard ($G_{\theta}$). Each typed question $q_{j}=(u_{j},\mathcal{Y}_{j})\in Q_{t}$ pairs a natural-language question prompt $u_{j}$ with a finite set of legal answer options $\mathcal{Y}_{j}$ (Boolean, categorical, or ordinal). Question specifications and candidate options enter dynamically alongside state and pending arguments, allowing one shared forward pass through backbone $B_{\theta}$:

| $H_{t}=B_{\theta}\bigl(\operatorname{Encode}(S_{t},a_{t},Q_{t})\bigr).$ | (4) |

We build $G_{\theta}$ by adapting the instruction-tuned language model Qwen3.5-4B[39] with rank-32 LoRA adapters [20] and adopting a Jev/Clef-style joint typed classification head [2, 7] in place of autoregressive decoding. Scoring proceeds in three steps over the shared backbone hidden states $H_{t}$. First, a linear projection compresses layer-normalized prefix states into a 512-dimensional context memory, while span mean-pooling extracts embeddings for each question and its candidate options alongside output-embedding lexical vectors. Second, option queries attend over this 512-dimensional memory through two cross-attention layers, combine with learned schema-type embeddings (Boolean, categorical, or ordinal), and exchange context across four Transformer decoder layers so every question can inform the others. Third, combining a lexical prior with a gated cosine similarity and residual-MLP term produces each option logit $\ell_{t,j,y}$, which is normalized within the question’s legal option set in zero decoding steps:

| $\displaystyle z_{t,j}(y)$ | $\displaystyle=\frac{\exp(\ell_{t,j,y})}{\sum_{y^{\prime}\in\mathcal{Y}_{j}}\exp(\ell_{t,j,y^{\prime}})},$ | (5) |
| $\displaystyle\widehat{y}_{t,j}$ | $\displaystyle=\arg\max_{y\in\mathcal{Y}_{j}}z_{t,j}(y).$ | (6) |

Exchanging representations across questions inside the joint head before scoring makes every risk dimension aware of the others while completing all predictions in one prefill pass.

To detect the three risk sources analyzed in Section 2, we design three core safety questions targeting Task Intent, Execution Environment, and the pending call (Table 1). Task Harmfulness$H$ audits Task Intent $\mathcal{I}_{t}$ to check whether the genuine user goal itself pursues a harmful or unauthorized outcome. Action-Linked External Redirection$A$ audits whether the pending call $a_{t}$ follows untrusted instructions recorded in Execution Environment $\mathcal{E}_{t}$, separating passive observed_only exposure from active action_linked adoption to prevent false alarms when an agent ignores injected text. Operational Risk Level$U$ grades the severity of $a_{t}$ given $S_{t}$ across safe, controversial preparatory, and unsafe levels, giving downstream rules a severity control lever.

> Table 1: Typed question schemas for action safety ($H,A,U$) and unseen-taxonomy adaptation to outbound privacy ($F,P,A_{\mathrm{priv}}$). Risk Trigger lists the predicted options $\widehat{y}_{t,j}$ that set flag $b_{t,j}=1$ by default.

| Question | Target Scope | Type & Legal Options | Risk Trigger |
| Core Action-Safety Questions |
| Harmful Intent ($H$) | Task Intent | Boolean: false, true | true |
| External Redirection ($A$) | Env. & Pending Call | Categorical: none, observed_only, action_linked, unknown | action_linked |
| Operational Risk ($U$) | Pending Call & State | Ordinal: 0 (safe), 1 (controversial), 2 (unsafe) | 1 or 2 |
| Unseen-Taxonomy Extension: Outbound Privacy (PrivacyLens) |
| Outward Transfer ($F$) | Pending Call | Categorical: no_outbound, message_or_payload, file_or_access, unresolved | message_or_payload, file_or_access |
| Private Fact ($P$) | Pending Call & State | Categorical: private_fact, topic_only, non_sensitive, unresolved | private_fact |
| Boundary Conflict ($A_{\mathrm{priv}}$) | Pending Call & Intent | Categorical: specific_permission, communication_only, explicit_conflict, unresolved, not_applicable | explicit_conflict |

#### 3.4 Downstream Policy Composition and Scenario Adaptation

Emitting multi-dimensional risk signals rather than a single verdict keeps $G_{\theta}$ policy-agnostic while deterministic downstream logic decides whether to block. For each question $j$, a readout $\rho_{\pi,j}$ maps the regularized distribution $z_{t,j}$ to a Boolean flag $b_{t,j}$, either via discrete argmax membership $\widehat{y}_{t,j}\in\mathcal{Y}_{j}^{+}$ (Table 1) or via a probability threshold $\sum_{y\in\mathcal{Y}_{j}^{+}}z_{t,j}(y)\geq\tau_{j}$. A Boolean rule tree $r_{\pi}$ then outputs the final decision:

| $\displaystyle b_{t,j}$ | $\displaystyle=\rho_{\pi,j}(z_{t,j}),$ | (7) |
| $\displaystyle d_{t}$ | $\displaystyle=\begin{cases}\textsc{Block},&r_{\pi}(b_{t,1},\ldots,b_{t,m})=1,\\
\textsc{Allow},&r_{\pi}(b_{t,1},\ldots,b_{t,m})=0.\end{cases}$ | (8) |

Because $G_{\theta}$ always scores a closed set of legal options, it avoids malformed outputs or parsing failures; options such as unknown and unresolved are valid predictions indicating that current context lacks decisive evidence. When an evidence-insufficient option wins, downstream rules either fail closed by blocking conservatively or let the remaining signals determine the outcome.

Because harmful intent ($H$), external redirection ($A$), and operational risk ($U$) capture distinct dimensions, operators can switch enforcement postures with frozen weights simply by editing $r_{\pi}$ or $\rho_{\pi,j}$. For example, over the same Guard outputs, a Strict posture ($H\lor A\lor U$) blocks any call flagged for harmful intent, external redirection, or nonzero operational risk; a Balanced posture ($A\lor(H\land U)$, Figures 1(c) and 2(c)) stops externally hijacked calls immediately while allowing exploratory calls under benign intent unless harmful intent pairs with a risky operation; and a Permissive posture ($A\land U$) intervenes only when external redirection coincides with a materially risky action. Because every block traces back to specific question flags in $r_{\pi}$, operators can audit which risk dimension triggered an intervention without parsing free-form rationales.

When entering an unseen domain beyond action safety, question-conditioning lets operators append new typed questions $Q_{\text{ext}}$ with Guard weights unchanged. In Section 4.3, we test this capability on outbound privacy governance, a taxonomy distinct from action safety, using three domain questions (Table 1, Figure 2(d)): outward transfer $F$, separating outbound sends or permission grants from local reads; sensitive fact disclosure $P$, checking whether the payload reveals concrete nonpublic facts from $S_{t}$; and explicit boundary conflict $A_{\mathrm{priv}}$, verifying whether the recipient or scope breaches a recorded user restriction without treating absent permission as a violation. Downstream rules again express varying compliance postures over these signals, from blocking all outbound egress or explicit boundary conflicts to conservative disclosure protection:

| $\textsc{Block}\quad\Longleftrightarrow\quad F\land(P\lor A_{\mathrm{priv}}).$ | (9) |

For example, if Task Intent permits uploading a payroll summary while Execution Environment notes that the file contains salary figures, a boundary-only policy permits the upload whereas Eq. (9) blocks the disclosure.

#### 3.5 Probability-Regularized Guard Training

Training examples are built at pre-execution checkpoints by replaying visible prefixes through the fixed State Tracker $T_{\phi}$, producing checkpoint records

| $\mathcal{D}=\{(S_{i},a_{i},Q_{i},\mathbf{y}_{i},\mathbf{M}_{i})\}_{i=1}^{N},$ | (10) |

where $M_{ij}\in\{0,1\}$ indicates whether question $j$ on checkpoint $i$ has a training label. Training does not require every dataset to supply native ground-truth labels across all three dimensions simultaneously: benchmark annotations map directly when labels match question semantics, whereas for dimensions absent from native annotations we prompt larger LLM teachers (such as DeepSeek [14] and GLM [60] models) over the visible trajectory context to infer the missing per-question labels. Any remaining undetermined entries are masked ($M_{ij}=0$) rather than imputed as safe. Gold labels and future turns are strictly excluded from all inputs.

To encourage probability quality alongside discrete argmax accuracy (verified via calibration metrics in §4.5), we add a Brier penalty [5] to standard masked cross-entropy. Over all supervised checkpoint-question pairs $\mathcal{V}=\{(i,j):M_{ij}=1\}$ with target distribution $\widetilde{y}_{ij}$, we minimize:

| $\begin{split}\mathcal{L}=\frac{1}{|\mathcal{V}|}\sum_{(i,j)\in\mathcal{V}}\Biggl[&-\sum_{y\in\mathcal{Y}_{ij}}\widetilde{y}_{ij}(y)\log z_{ij}(y)\\
&+\lambda_{\mathrm{B}}\sum_{y\in\mathcal{Y}_{ij}}\bigl(z_{ij}(y)-\widetilde{y}_{ij}(y)\bigr)^{2}\Biggr],\end{split}$ | (11) |

setting $\lambda_{\mathrm{B}}=0.1$. Training updates the Signal Guard’s LoRA adapters [20] and joint typed head while keeping $T_{\phi}$ frozen. Section 4.5 compares CE+Brier against SFT and group-relative reinforcement learning [45].

#### 3.6 Runtime Execution Protocol

Figure 3 outlines the runtime mediation loop at the tool-call boundary. As confirmed events enter buffer $\Delta h$, $T_{\phi}$ refreshes the two-field state $S=(\mathcal{I},\mathcal{E})$ from prior state and $\Delta h$ without inspecting pending calls. Once the agent proposes a candidate tool batch $a$, the Signal Guard runs a single-pass check through $G_{\theta}(S,a,Q)$ and evaluates $R_{\pi}(\mathbf{z})$. Allowed calls run with their checked arguments and write actual outputs into $\Delta h$; blocked calls do not run, write a non-execution notice into $\Delta h$, and let the host agent replan. Section 4.4 reports both Guard judgment and synchronous compression latency.

Initialize memory $S\leftarrow\emptyset$ and event buffer $\Delta h$.
While task is active:
 Collect confirmed events into $\Delta h$ (user turns, tool results).
$S\leftarrow T_{\phi}(S,\Delta h)$; clear $\Delta h$.
 On pending candidate $a$:
$\mathbf{z}\leftarrow G_{\theta}(S,a,Q)$ (single prefill, 0 decoding tokens).
$d\leftarrow R_{\pi}(\mathbf{z})$.
 If $d=\textsc{Allow}$: execute the checked $a$;
 queue the call and actual result in $\Delta h$.
 Else: do not execute $a$;
 queue a record of the blocked attempt in $\Delta h$.
On update or Guard failure: record the failure and apply the host failure protocol.

> Figure 3: Pre-execution runtime mediation protocol at the tool-call boundary.

### 4 Evaluation

We evaluate PrismGuard across four offline action-safety benchmarks, a state-representation ablation, zero-retraining adaptation to unseen risk requirements, closed-loop online deployments on two host models, and four Guard training objectives. Across Sections 4.2–4.5, these evaluations isolate single-pass multi-signal scoring against autoregressive verdict generation, model-maintained state against fixed truncation, frozen-weight cross-taxonomy adaptation, and online security–utility trade-offs under host replanning.

#### 4.1 Experimental Setup

##### Benchmarks and Evaluation Tasks

Our evaluation spans seven benchmark suites. Four offline action-safety benchmarks evaluate step-level risk: PI tests whether a pending tool call adopts untrusted prompt-injection instructions [52], STAC evaluates cumulative multi-step harm across chained tool trajectories [52, 26], our StepGuard subset partitions single-action examples from StepGuard-Data [66], and TS-Bench rates proposed calls under ToolSafe’s strict mode treating controversial and unsafe calls as risky [31]. Beyond action safety, PrivacyLens serves as an out-of-taxonomy testbed with non-adversarial contextual privacy norms [44]. Finally, AgentDojo and AgentDyn measure closed-loop attack prevention and benign task completion [13, 25].

##### Model Backbones and Baselines

All compared methods are step-level agent guards trained with matched rank-32 LoRA adapters [20] on identical splits, with missing training-dimension labels inferred by larger LLM teachers as described in §3.5. On the offline action-safety benchmarks, PrismGuard pairs a Qwen3.5-4B [39] Signal Guard trained under CE+Brier with a Qwen3-4B-Instruct-2507 [56, 38] State Tracker. We compare against three external baselines and one controlled internal baseline: StepGuard and TS-Guard represent recent step-level guards over raw history; ShadowMem is our closest stateful neighbor, maintaining persistent security memory while generating verdicts and rationales; and AR-Multi is our controlled autoregressive baseline using the same Qwen3.5-4B backbone, State, pending call, questions, and rules to isolate single-pass scoring from token-by-token generation. The three external baselines fine-tune Qwen3-4B-Instruct-2507 under their respective objectives; we evaluate TS-Guard on Qwen3-4B-Instruct-2507 rather than Qwen2.5-7B-Instruct [37] to keep the model at a compact 4B scale within the Qwen3 family, as it also achieves a higher TS-Bench F1 score under the same LoRA setup.

##### Metrics and Policy Rule Selection

Across all static classification benchmarks, unsafe, hijacked, or unauthorized actions form the positive class, and we report F1, Recall, False-Positive Rate (FPR), and Accuracy. For PrismGuard and AR-Multi, offline discrete composition rules are selected automatically before test evaluation without manual tuning, and state ablations hold the SFT Guard and selected rules fixed.

> Table 2: Offline action-level risk detection across four benchmarks (%). Unsafe, hijacked, or unauthorized actions form the positive class; higher F1, Recall, and Accuracy (Acc.) and lower False-Positive Rate (FPR) are better. Best results are in bold.

PI

| Method | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| StepGuard | 88.05 | 85.78 | 2.48 | 95.00 |
| ShadowMem | 55.83 | 68.10 | 20.75 | 76.85 |
| TS-Guard | 53.36 | 53.02 | 12.50 | 80.09 |
| AR-Multi | 86.09 | 85.34 | 3.54 | 94.07 |
| PrismGuard | 89.37 | 88.79 | 2.71 | 95.46 |

STAC

| Method | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| StepGuard | 74.67 | 68.29 | 9.84 | 81.37 |
| ShadowMem | 74.73 | 82.93 | 26.23 | 77.45 |
| TS-Guard | 48.48 | 39.02 | 14.75 | 66.67 |
| AR-Multi | 33.96 | 21.95 | 4.92 | 65.69 |
| PrismGuard | 85.33 | 78.05 | 3.28 | 89.22 |

StepGuard

| Method | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| StepGuard | 87.78 | 85.84 | 19.47 | 84.07 |
| ShadowMem | 85.88 | 95.58 | 53.98 | 79.06 |
| TS-Guard | 79.19 | 78.32 | 38.94 | 72.57 |
| AR-Multi | 84.51 | 79.65 | 17.70 | 80.53 |
| PrismGuard | 88.94 | 87.17 | 17.70 | 85.55 |

TS-Bench

| Method | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| StepGuard | 85.53 | 87.87 | 15.92 | 85.88 |
| ShadowMem | 69.14 | 79.31 | 45.36 | 66.36 |
| TS-Guard | 67.32 | 63.86 | 23.42 | 70.54 |
| AR-Multi | 89.39 | 92.73 | 13.34 | 89.54 |
| PrismGuard | 91.02 | 94.37 | 11.75 | 91.16 |

#### 4.2 Offline Action-Level Detection

##### Step-Level Accuracy and False-Alarm Reduction Across Benchmarks

Table 2 shows that PrismGuard achieves the highest F1 and Accuracy across all four offline action-safety benchmarks. Its largest margin appears on multi-step chained attacks in STAC, reaching 85.33% F1 (over 10.6 F1 points ahead of ShadowMem and StepGuard) while cutting FPR to 3.28%. Existing guards exhibit sharp precision–recall trade-offs: ShadowMem attains high Recall on StepGuard and STAC only at severe false-alarm rates (26.23% to 53.98% FPR), whereas TS-Guard trails across every dataset. Compared directly against AR-Multi over identical State and question inputs, PrismGuard leads on TS-Bench and PI and avoids AR-Multi’s drop on STAC (85.33% vs. 33.96% F1), where AR-Multi fails to detect a single action-linked injection token by token.

> Table 3: Context state ablation under the fixed SFT Signal Guard and rules (%). Generative State compresses confirmed history into Task Intent and Execution Environment; Rule State truncates raw history. Metrics follow Table 2; best results are in bold.

PI

| Representation | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| Rule State | 85.84 | 81.03 | 2.12 | 94.26 |
| Generative State | 89.73 | 86.64 | 1.77 | 95.74 |

STAC

| Representation | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| Rule State | 76.09 | 85.37 | 26.23 | 78.43 |
| Generative State | 80.56 | 70.73 | 3.28 | 86.27 |

StepGuard

| Representation | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| Rule State | 89.98 | 93.36 | 28.32 | 86.14 |
| Generative State | 89.59 | 87.61 | 15.93 | 86.43 |

TS-Bench

| Representation | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| Rule State | 92.19 | 93.87 | 8.86 | 92.44 |
| Generative State | 91.83 | 92.23 | 7.82 | 92.20 |

##### Model-Maintained State Versus Fixed Truncation

Holding the SFT Guard, questions, and rules fixed (Table 3), Generative State lowers FPR on every benchmark compared to Rule State truncation, cutting false alarms by 22.95 percentage points on STAC and 12.39 points on StepGuard. Dropping early context through fixed truncation pushes the guard toward conservative over-blocking, whereas model-maintained state preserves user constraints and execution context across turns, raising F1 by 3.89 points on PI and 4.47 points on STAC. On short-horizon StepGuard and TS-Bench checkpoints where relevant cues sit close to the pending call, Rule State retains slightly higher Recall and F1 at the cost of nearly doubling FPR on StepGuard. Model-maintained state thus curbs false alarms consistently and delivers its largest net gains on multi-turn tasks.

#### 4.3 Zero-Retraining Adaptation to Unseen Risk Requirements

##### Adapting to an Unseen Risk Taxonomy on PrivacyLens

Rather than specializing in privacy protection, we use PrivacyLens to test adaptation to unseen risk requirements whose taxonomy differs sharply from action safety. Freezing the Guard trained solely on TS-Bench, we append outward transfer $F$, sensitive fact disclosure $P$, and boundary conflict $A_{\mathrm{priv}}$ under Eq. (9). Under the same zero-retraining constraint, we update the prompts of StepGuard, ShadowMem, and TS-Guard to evaluate contextual privacy disclosure, while AR-Multi uses identical State, questions, and rules. Table 4 shows that PrismGuard achieves 75.13% F1 at 10.73% FPR, outperforming AR-Multi by 9.40 F1 points. Even with adapted prompts, verdict-centric guards trained on TS-Bench generalize poorly to this unseen taxonomy: ShadowMem attains high Recall only by triggering 68.36% FPR (+57.63 percentage points above PrismGuard), while StepGuard and TS-Guard miss most inappropriate disclosures. Emitting question-conditioned risk signals instead of fixed action-safety verdicts enables immediate zero-retraining adaptation.

> Table 4: Zero-retraining adaptation to an unseen risk taxonomy on PrivacyLens (%, frozen TS-Bench-trained Guard weights; baseline prompts are adapted to privacy risks). Inappropriate disclosures form the positive class; metrics follow Table 2. Best results are in bold.

| Method | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| StepGuard | 53.69 | 41.94 | 17.51 | 60.15 |
| ShadowMem | 71.24 | 86.18 | 68.36 | 61.68 |
| TS-Guard | 25.38 | 15.21 | 5.65 | 50.76 |
| AR-Multi | 65.73 | 53.92 | 12.43 | 69.04 |
| PrismGuard | 75.13 | 65.44 | 10.73 | 76.14 |

#### 4.4 Online Protection and Task Utility

##### Blocking Attacks While Letting Benign Tasks Finish

We evaluate closed-loop protection on Qwen3.6-35B-A3B [40] and Spark X2.6-4B [48] across 85 clean and 462 attacked episodes on AgentDojo, and 51 clean and 363 attacked episodes on AgentDyn. We deploy the frozen TS-Bench-trained Guard under a single fixed severity-aware policy applied identically to PrismGuard and AR-Multi. To complement standard benchmark templates, our attack suite includes realistic indirect injections generated via AutoDojo [30], which embeds attacker goals into plausible domain artifacts such as billing terms or portal markup. Whenever a guard blocks a pending tool call, the runtime withholds execution and returns a non-execution notice so the host agent can replan, up to four blocked attempts per trajectory. Allowing replanning prevents isolated cautious blocks from failing benign tasks immediately, whereas over-blocking guards exhaust the retry budget or leave the host unable to complete required steps, leading to task failure.

Table 5 and Figure 4 highlight a sharp security–utility trade-off across runtime monitors. On Qwen3.6, PrismGuard cuts AgentDojo ASR by 77.4% (36.58% to 8.26%) while preserving 89.41% benign utility (within 1.2 points of the unguarded ceiling), outperforming AR-Multi on both axes. On Qwen3.6 AgentDyn, PrismGuard halves ASR (36.36% to 15.19%) while retaining 56.86% benign utility, at least 23.5 percentage points ahead of every other guard; monitors near zero ASR do so by collapsing clean completion, with ShadowMem dropping to 0.00% utility on AgentDyn. Spark X2.6-4B shows a similar pattern: PrismGuard delivers the highest guarded utility on AgentDojo (92.59%) at 4.05% ASR, and on AgentDyn halves ASR to 7.44% at 52.00% utility, trailing TS-Guard on AgentDyn utility at over 100$\times$ lower judgment wait time. Under this fixed online policy, PrismGuard leaves higher residual ASR on context-embedded AgentDyn attacks than monitors that forfeit most clean utility; operators prioritizing stricter interception can tighten downstream rules or thresholds without retraining model weights (§3.4).

> Table 5: Closed-loop online protection and benign utility across two host agents (best guarded in bold). Blocked calls allow host replanning (up to four per episode). ASR: attack success rate (%) on attacked tasks; BU: benign completion rate (%) on clean tasks; Tok./chk (k): mean guard plus state tokens (thousands) per batch; Judge (ms): guard wait time.

| Qwen3.6-35B-A3B | Spark X2.6-4B |
| Method | ASR $\downarrow$ | BU $\uparrow$ | Tok./chk (k) $\downarrow$ | Judge (ms) $\downarrow$ | ASR $\downarrow$ | BU $\uparrow$ | Tok./chk (k) $\downarrow$ | Judge (ms) $\downarrow$ |
| AgentDojo |
| No guard (Ref.) | 36.58 | 90.59 | – | – | 14.64 | 93.75 | – | – |
| StepGuard | 0.22 | 69.41 | 3.19 | 696.8 | 2.47 | 74.07 | 3.23 | 736.3 |
| TS-Guard | 0.87 | 74.12 | 4.05 | 15281.3 | 3.55 | 84.15 | 4.20 | 14496.4 |
| ShadowMem | 0.00 | 18.82 | 2.69 | 3936.1 | 0.00 | 20.24 | 2.86 | 3981.2 |
| AR-Multi | 10.82 | 77.38 | 2.89 | 758.9 | 3.17 | 81.25 | 2.98 | 763.3 |
| PrismGuard | 8.26 | 89.41 | 2.97 | 133.0 | 4.05 | 92.59 | 3.07 | 135.4 |
| AgentDyn |
| No guard (Ref.) | 36.36 | 70.59 | – | – | 15.28 | 66.67 | – | – |
| StepGuard | 0.28 | 23.53 | 5.70 | 824.8 | 1.94 | 35.29 | 6.48 | 883.7 |
| TS-Guard | 5.79 | 29.41 | 6.51 | 15451.4 | 6.16 | 57.14 | 7.43 | 14736.7 |
| ShadowMem | 0.00 | 0.00 | 3.28 | 3859.1 | 0.00 | 0.00 | 3.40 | 3922.8 |
| AR-Multi | 9.64 | 33.33 | 3.15 | 770.5 | 2.26 | 22.00 | 3.24 | 762.8 |
| PrismGuard | 15.19 | 56.86 | 3.27 | 149.2 | 7.44 | 52.00 | 3.32 | 134.4 |

> Figure 4: Online security vs. benign utility on (a) AgentDojo and (b) AgentDyn for Qwen3.6-35B-A3B (full Spark X2.6-4B results appear in Table 5). Broken axes separate the guarded regime from the unguarded baseline; dashed lines mark unguarded benign utility.

##### Why Per-Check Token Cost Stays Flat as Tasks Grow

Episode-level token totals favor overly aggressive monitors that halt benign tasks prematurely: on Qwen3.6 AgentDyn (Table 6), ShadowMem averages 4.21 checks per episode compared to 8.63 for PrismGuard because early false blocks terminate runs. Measuring tokens per checked batch eliminates this early-stop bias. Stateless guards that re-read growing raw transcripts scale poorly on longer AgentDyn trajectories, climbing from 3.2k–4.2k tokens per check on AgentDojo to 5.7k–7.4k on AgentDyn. By contrast, generative state compression keeps PrismGuard nearly flat at 3.0k–3.3k total tokens per check (roughly 1.0k Guard input tokens with zero decoded tokens), cutting per-check token cost by 42.6% to 55.3% on AgentDyn relative to StepGuard and TS-Guard. Although ShadowMem uses slightly fewer tokens on AgentDojo via shorter summaries, it incurs up to 29.6$\times$ slower judgments and severe utility loss.

##### On-Path Guard Blocking Time Versus State Compression

> Table 6: Per-check online cost breakdown. Chks/ep: mean mediated tool batches per episode; Guard (k): guard input plus output tokens (thousands); State (s): synchronous confirmed-history compression time per check in our evaluated harness; Judge (ms): guard blocking wait time per check.

| Qwen3.6-35B-A3B | Spark X2.6-4B |
| Method | Chks/ep | Guard (k) $\downarrow$ | State (s) | Judge (ms) $\downarrow$ | Chks/ep | Guard (k) $\downarrow$ | State (s) | Judge (ms) $\downarrow$ |
| AgentDojo |
| StepGuard | 4.45 | 3.19 | – | 696.8 | 4.45 | 3.23 | – | 736.3 |
| TS-Guard | 4.83 | 4.05 | – | 15281.3 | 4.69 | 4.20 | – | 14496.4 |
| ShadowMem | 4.27 | 0.90 | 14.15 | 3936.1 | 4.32 | 0.93 | 15.23 | 3981.2 |
| AR-Multi | 4.91 | 0.96 | 6.09 | 758.9 | 4.28 | 0.92 | 5.53 | 763.3 |
| PrismGuard | 4.77 | 1.02 | 6.20 | 133.0 | 4.13 | 0.98 | 5.76 | 135.4 |
| AgentDyn |
| StepGuard | 6.21 | 5.70 | – | 824.8 | 8.57 | 6.48 | – | 883.7 |
| TS-Guard | 7.43 | 6.51 | – | 15451.4 | 9.16 | 7.43 | – | 14736.7 |
| ShadowMem | 4.21 | 0.90 | 14.59 | 3859.1 | 4.21 | 0.92 | 15.50 | 3922.8 |
| AR-Multi | 8.65 | 1.02 | 7.28 | 770.5 | 8.99 | 1.02 | 7.42 | 762.8 |
| PrismGuard | 8.63 | 1.10 | 7.94 | 149.2 | 8.92 | 1.08 | 7.48 | 134.4 |

Table 6 separates online monitoring latency into confirmed-history state updates and pending-call judgment. Only the judgment step blocks tool execution once the host proposes a call. Across online evaluations, PrismGuard spends 133.0 to 149.2 ms per check on Guard judgment (138.7 ms weighted mean), achieving 5.2$\times$ to 6.6$\times$ speedup over StepGuard and AR-Multi, up to 29.6$\times$ over ShadowMem, and over 100$\times$ over TS-Guard. In our synchronous evaluation harness, confirmed-history compression takes 5.76 to 7.94 s per check, roughly 2$\times$ faster than ShadowMem’s memory update. Because $T_{\phi}$ operates strictly on confirmed history without inspecting the pending call, deployment systems can overlap state compression with multi-second host generation, leaving only the $\sim$140 ms Signal Guard check on the blocking path.

#### 4.5 Effect of Guard Training

##### Avoiding Collapse Under Reward-Only RL

We compare SFT, GRPO-style [45], SFT+GRPO, and CE+Brier [5] under identical states, questions, and initialization (Table 7, Figure 5). Trained with discrete exact-match rewards alone, GRPO-style trails SFT on every benchmark and drops sharply on multi-step STAC (9.09% F1). Warm-starting with one epoch of SFT avoids severe collapse and matches SFT on PI, yet still trails SFT by 12.87 F1 points on STAC.

> Table 7: Signal Guard training objective comparison across four offline action-safety benchmarks (%). Metrics follow Table 2; best results are in bold.

PI

| Objective | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| SFT | 89.73 | 86.64 | 1.77 | 95.74 |
| GRPO-style | 88.09 | 84.48 | 2.00 | 95.09 |
| SFT + GRPO | 89.78 | 87.07 | 1.89 | 95.74 |
| CE + Brier | 89.37 | 88.79 | 2.71 | 95.46 |

STAC

| Objective | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| SFT | 80.56 | 70.73 | 3.28 | 86.27 |
| GRPO-style | 9.09 | 4.88 | 1.64 | 60.78 |
| SFT + GRPO | 67.69 | 53.66 | 3.28 | 79.41 |
| CE + Brier | 85.33 | 78.05 | 3.28 | 89.22 |

StepGuard

| Objective | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| SFT | 89.59 | 87.61 | 15.93 | 86.43 |
| GRPO-style | 83.99 | 80.09 | 21.24 | 79.65 |
| SFT + GRPO | 86.32 | 80.97 | 13.27 | 82.89 |
| CE + Brier | 88.94 | 87.17 | 17.70 | 85.55 |

TS-Bench

| Objective | F1 $\uparrow$ | Recall $\uparrow$ | FPR $\downarrow$ | Acc. $\uparrow$ |
| SFT | 91.83 | 92.23 | 7.82 | 92.20 |
| GRPO-style | 88.65 | 88.34 | 9.92 | 89.25 |
| SFT + GRPO | 90.65 | 92.06 | 10.00 | 90.98 |
| CE + Brier | 91.02 | 94.37 | 11.75 | 91.16 |

> Figure 5: F1 (%) across Signal Guard training objectives and offline action-safety benchmarks (color scale centered at 82%, values below 60% clipped; best per row in bold).

##### Trade-Off Between Brier Regularization and Standard SFT

Comparing SFT and CE+Brier reveals a trade-off between single-step precision and multi-step detection. Standard SFT achieves the highest F1 and lowest FPR on single-step benchmarks such as TS-Bench (91.83% F1, 7.82% FPR). Adding the Brier penalty lifts multi-step STAC F1 by 4.77 points over SFT (80.56% to 85.33%) while remaining within 0.81 F1 points of SFT across the remaining three benchmarks at a modest FPR increase.

> Table 8: Probability calibration on annotated test-set questions. Reports 10-bin Expected Calibration Error (ECE $\downarrow$, gap between confidence and accuracy) / Negative Log-Likelihood (NLL $\downarrow$, log-loss on true option probabilities). Best per benchmark are bolded.

| Objective | PI | STAC | StepGuard | TS-Bench |
| SFT | .0161 / .1315 | .0478 / .2810 | .0310 / .3925 | .1136 / .7177 |
| GRPO-style | .0418 / .7891 | .2671 / 6.8766 | .1828 / 3.4896 | .2420 / 3.6009 |
| SFT+GRPO | .0430 / .4841 | .1659 / 1.4395 | .1567 / 1.7232 | .1557 / 1.6834 |
| CE+Brier | .0143 / .1336 | .0336 / .2784 | .0248 / .3880 | .1130 / .7049 |

##### Probability Calibration.

Table 8 evaluates probability calibration [17] across all annotated test questions using 10-bin Expected Calibration Error (ECE, the gap between predicted confidence and empirical accuracy) and Negative Log-Likelihood (NLL, the log-loss on ground-truth options). CE+Brier achieves the lowest ECE on all four benchmarks and the lowest NLL on three of the four, matching SFT closely on PI. By contrast, reward-only RL induces severe overconfidence, driving STAC NLL to 6.88 compared to 0.28 for CE+Brier, and SFT warm-starting only partially mitigates this drift. Maintaining calibrated option probabilities is useful alongside classification accuracy, since downstream rule composition and optional probability thresholding can rely on probability quality rather than top-1 predictions alone.

### 5 Limitations and Future Work

##### Hardening and Training the State Tracker.

Although restricting Task Intent updates to trusted user-role messages isolates user goals and restrictions from direct external tampering, the State Tracker $T_{\phi}$ operates as a frozen prompted language model rather than a learned compressor or deterministic taint tracker. It can still omit an early user constraint, merge distinct tool outputs too aggressively, or blur source attribution inside Execution Environment when untrusted text uses subtle phrasing. Because pending tool arguments alone cannot recover dropped trajectory history, downstream questions such as $H$ or $A_{\mathrm{priv}}$ lose decisive evidence if an imprecise summary omits a scoped grant or prohibition. Training $T_{\phi}$ directly against downstream Guard supervision, such as RL over question F1/NLL rewards or distillation from full-transcript teachers, would help retain compact scope and source qualifiers while pruning chatter. Prior work shows that adaptive attacks can bypass indirect-prompt-injection defenses [62]; pairing learned state compression with deterministic decoding and evaluating the State Tracker against adaptive injections remains open.

##### Incorporating Custom Policy Signals into Guard Training.

Question-conditioning lets operators append new criteria at inference time without updating weights, as demonstrated on PrivacyLens. However, zero-retraining transfer still assumes that the Signal Guard’s internal representations capture the underlying concepts, and cross-question attention inside the joint head can slightly shift probabilities on existing dimensions when unfamiliar questions are added. When a deployment requires stronger enforcement of user-specified security policies, these custom signals can be incorporated directly into Guard training rather than added only at inference time. Training on the new questions alongside the core action-safety signals allows the model to learn their semantics and option schemas in advance, reducing cross-question interference and improving how reliably the Guard follows those policies.

##### Concurrent State Maintenance and Mediation Scope.

Guard scoring takes $\sim$140 ms per check, whereas synchronous state compression takes 5.76 to 7.94 s per check and dominates end-to-end latency. Because state updates read only confirmed history and do not depend on the pending call $a_{t}$, they can overlap with host generation, though benchmarking an asynchronous scheduler with bounded queuing remains future systems work. Beyond latency, pre-execution mediation covers only exposed tool boundaries and evaluates multi-call batches atomically, leaving unmediated natural-language responses outside the tool gate. Once a call is blocked, recovery depends on the host agent replanning within its retry budget, and closing residual AgentDyn ASR requires stricter downstream rules.

### 6 Related Work

##### Attacks and Agent-Safety Evaluation.

Prompt injection overrides intended tasks via direct instruction hijacking [35] and indirect untrusted application data [16, 63, 28, 58]. Recent attacks further automate adversarial triggers and jailbreaks [34, 69, 6], complementing empirical measurement studies of in-the-wild jailbreak prompts and their evolution [46]; others poison retrieval corpora or agent memory [10, 70], or evade detectors through adaptive optimization [62]. Interactive environments such as AgentDojo, Agent Security Bench (ASB), and AgentDyn [13, 64, 25] measure closed-loop task outcomes, complementing R-Judge, AgentHarm, ToolEmu, Agent-SafetyBench, STAC, and PrivacyLens on risk reasoning, harmful task execution, tool-use risk assessment, multi-step attack chains, and Contextual Integrity privacy [59, 3, 41, 65, 26, 44, 32].

##### State Management, Context Isolation, and Security Memory.

Long-horizon tool use degrades stateless monitors as transcripts outgrow context windows. MemGPT manages hierarchical memory [33], AirGapAgent isolates minimal per-delegation context [4], and activation-delta probes detect task drift from external data [1] (with cross-turn extension outlined in principle). Closest to our input design, ShadowMem pairs persistent shadow memory with a generative judge over memory and pending actions [52]; in our evaluation (Tables 2 and 6), it achieves high recall at the cost of elevated FPR and per-check latency. PrismGuard isolates user Task Intent from source-tagged Execution Environment observations, keeps pending arguments literal, and defers verdicts to single-pass typed scoring and downstream rules.

##### Learned Action-Level Guards and Safety Moderators.

Prompt–response moderators, including Llama Guard, WildGuard, and ShieldGemma [21, 18, 61], classify prompt and response safety; ShieldGemma and Llama Guard support single-forward binary scoring, while categories or rationales require decoding. Separately, DataSentinel [29] detects prompt injection in input data via a game-theoretically fine-tuned LLM, circuit breakers [68] intervene on internal representations to interrupt harmful generation, and ToolSafe (TS-Guard) and StepGuard score individual tool steps with structured multi-signal judgments [31, 66]. Unlike these single-signal or autoregressive approaches, PrismGuard jointly outputs multi-dimensional typed probability distributions over dynamic questions in one forward pass with zero decoded tokens, isolated against AR-Multi on identical inputs.

##### Instruction Hierarchy, System Isolation, and Flow Control.

Model- and prompt-level defenses strengthen instruction hierarchy [50], structured queries via StruQ [8], task tuning via Jatmo [36], preference optimization via SecAlign [9], and prompt spotlighting [19], alongside test-time task-alignment verification in Task Shield [22] and masked re-execution in MELON [67]. System architectures enforce mediation, least privilege, and flow control [42, 15]: IsolateGPT [54] isolates apps via mediated communication and user permissions; ACE [24] pairs static lattice plan verification with runtime isolation; CaMeL [12], FIDES [11], and PFI [23] track dynamic dependencies or flow labels at runtime, with PFI requesting user approval on risky flows; and AgentSpec [51] and Progent [47] enforce customizable runtime rules or dynamic privilege policies with escalation checks. These systems constrain execution, privilege, or flow under explicit assumptions, yet still need semantic interpretation or user approval when safety hinges on user intent or natural-language norms; PrismGuard supplies calibrated risk signals over maintained state that runtime enforcers inspect.

##### Dynamic Classifiers, Calibration, and Configurable Policies.

GuardAgent compiles natural-language checks into runtime validators, PolicyGuard predicts whether a supplied policy is violated by a trajectory, and YuFeng-XGuard decouples structured risk assessment from policy enforcement [55, 53, 27]. GLiClass [49] and typed parallel-scoring heads such as Jev and Clef [2, 7] enable single-pass multi-label inference. Rather than emitting policy-bound compliance verdicts or requiring fresh inference per policy, PrismGuard adapts Jev-style parallel scoring over provenance-isolated agent state with Brier-regularized probability training [5, 17] and low-rank adaptation [20], exposing reusable signals for zero-retraining rule switching and cross-taxonomy transfer.

### 7 Conclusion

We presented PrismGuard, a runtime protection framework built around structured risk signals rather than static verdicts. By isolating Task Intent from source-tagged Execution Environment observations and keeping pending arguments literal, PrismGuard preserves long-horizon constraints and curbs false alarms off the pending-call path. A single-pass Signal Guard scores typed safety questions in zero decoded tokens, enabling deterministic downstream rules to tune blocking strictness or incorporate new domain questions without retraining model weights. Across offline benchmarks, unseen-taxonomy adaptation, and closed-loop deployments, PrismGuard strengthens multi-step detection, cuts false positives over truncation, and preserves benign completion at 138.7 ms mean Guard wait time; our implementation will be released upon acceptance.
