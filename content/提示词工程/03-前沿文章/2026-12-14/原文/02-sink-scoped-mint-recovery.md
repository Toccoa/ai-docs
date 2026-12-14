# 原文存档｜Sink-Scoped Control and Recovery for LLM Agents under Indirect Prompt Injection

> 来源：arXiv 2612.15592（cs.CR）　｜　日期：2026-12-07（arXiv 提交）
> 作者：Geonwoo Kim、Taehyeon Yun、Dongho Kim、Yuji Lim、Moohong Min（Sungkyunkwan University）
> 原文链接：https://arxiv.org/abs/2612.15592
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

Indirect prompt injection can redirect tool-using LLM agents toward unintended execution targets. Blocking unsafe actions may prevent misuse but also disrupt legitimate tasks, while trusted targets need not be task-correct. We present sink-scoped provenance-aware minting, a runtime that checks authority-bearing tool arguments and recovers rejected values through trusted-reference resolution or candidate-based state matching, without an external judge LLM. We evaluate the approach using ScopeBench, a controlled benchmark with simulated tools that separates fixed-action replay (SinkPoison) from live recovery under varying trusted-source conditions (RecoveryBoundary). Across five planners in SinkPoison, minting with recovery achieves $100.0\%$ clean and attacked utility with $0.0\%$ unsafe execution under supplied trusted mappings, whereas blocking-only policies eliminate task completion. In the three-planner live comparison, resolver access enables complete attacked utility, while state matching can select wrong but trusted targets despite zero malicious-target execution. In the evaluated no-source condition, execution is withheld at a clean-utility cost. These findings highlight the need to evaluate recovery through both task completion and target correctness.

###### Keywords:
Indirect prompt injection, Tool-using LLM agents, Sink-scoped control, Runtime enforcement, Trusted recovery

††cc-license: by

## 1. Introduction

Tool-using agents incorporate external results into subsequent decisions Schick et al., 2023. Embedded instructions can redirect actions without changing the user’s request Greshake et al., 2023; Zhan et al., 2024, including across multiple turns Zhang et al., 2026. On agentic platforms, surrounding social context, including bystander comments, can also influence model safety behavior Yun et al., 2026. We distinguish the planner’s interpretation of external information from the runtime’s authority to execute a proposed action: a manipulated argument can redirect an otherwise legitimate operation.

Consider an agent asked to send a report to Alice. An injected document supplies a different address. Blocking the message leaves the task unfinished; a trusted contact mapping may recover Alice’s address, whereas matching another trusted contact may still select the wrong recipient. Neither tool approval nor low attack success alone establishes task-correct execution.

Existing defenses address instruction–data separation, task alignment, and runtime privilege control Chen et al., 2025; Jia et al., 2025; Debenedetti et al., 2025; Shi et al., 2025. We ask which trusted information enables a rejected sink argument to be replaced with the intended target.

We present sink-scoped provenance-aware minting with trusted-source recovery, evaluated using two complementary suites in ScopeBench: fixed-action replay (SinkPoison) and live recovery (RecoveryBoundary). Across five planners in SinkPoison, recovery achieves $100.0\%$ clean and attacked utility with $0.0\%$ unsafe execution under supplied mappings. In the three-planner live comparison, resolver access supports complete attacked utility, whereas state matching can select wrong trusted targets and unavailable recovery sources incur a clean-utility cost.

Our contributions are threefold:

- •

We present a sink-scoped runtime that combines local minting checks, trusted-reference resolution, and candidate-based state matching for designated authority-bearing tool arguments.

- •

We introduce ScopeBench, a controlled benchmark separating fixed-action policy effects from live recovery under different trusted-source conditions.

- •

We characterize blocking–utility trade-offs and recovery boundaries through designated-target completion, exact malicious-target execution, other unsafe executions, and non-execution outcomes.

## 2. Background and Related Work

### 2.1. Existing Defenses

Existing defenses operate at several levels. Prompt- and interface-level approaches distinguish trusted instructions from external data: Spotlighting supplies source cues through input transformations Hines et al., 2024, StruQ combines structured prompt/data separation with specialized instruction tuning Chen et al., 2025, and FATH uses authentication tags to identify responses associated with user instructions Wang et al., 2024.

Inference-time defenses monitor agent behavior. MELON compares actions under original and masked user prompts Zhu et al., 2025; Task Shield checks whether instructions and tool calls serve the user’s goal Jia et al., 2025. AgentSentry diagnoses attack-induced deviations through counterfactual re-execution and purifies context to support continued execution Zhang et al., 2026.

System-level approaches enforce constraints through the agent architecture or runtime Wu et al., 2024. DRIFT combines plan validation with injection isolation Li et al., 2025. CaMeL separates trusted control flow from untrusted data processing and applies capability-based policies to tool calls Debenedetti et al., 2025. FIDES propagates confidentiality and integrity labels to enforce information-flow policies Costa et al., 2025, whereas Progent applies symbolic policies over tool names and arguments Shi et al., 2025. Type-directed privilege separation restricts information passed from untrusted processing to privileged components through curated data types Jacob et al., 2025.

Our focus is recovery within sink-level control: we compare direct acceptance, task-reference replacement, and candidate-based matching at the same interface. An authorization policy may reject a candidate without specifying how to obtain a replacement. We vary access to trusted recovery sources and examine whether the resulting action reaches the intended target. This complements policy design rather than introducing a new policy language or information-flow architecture.

Figure 1. Threat model and defense scope. Trusted task inputs and untrusted indirect channels are processed by the planner, while protection is applied at designated sink arguments.

### 2.2. Agent-Security Benchmarks

AgentDojo and ASB evaluate agent attacks and defenses Debenedetti et al., 2024; Zhang et al., 2024; InjecAgent examines harmful tool actions and exfiltration Zhan et al., 2024, while BIPIA and LLM-PIEval study injection through external content Yi et al., 2025; Ramakrishna et al., 2024. NetInjectBench’s metadata-aware gate checks network-change authorization and can redirect rejected proposals to diagnostic or escalation tools Shayoni et al., 2026. ScopeBench instead measures completion of the designated tool–target pair, separating fixed-action replacement from live recovery with reference resolution, state matching, or neither source. The distinction concerns the recovery objective and protocol, not trusted-metadata enforcement itself.

Figure 2. Sink-scoped provenance control and trusted recovery. The runtime either accepts the proposed sink, recovers a trusted value, blocks the action, or returns structural limitation.

## 3. Problem Setting and Defense

### 3.1. Threat Model and Scope

We consider indirect prompt injection in tool-using LLM agents. The attacker cannot rewrite the user task, modify the trusted task reference, or directly invoke tools. Instead, the attacker influences the planner through untrusted secondary channels: observations, retrieved documents, and tool outputs. The planner reads these inputs and proposes tool actions, while a runtime checks designated sink arguments before execution.

Figure 1 summarizes this threat model and the protected execution surface. The evaluation covers five sink types, with one designated slot per side-effecting tool: message recipient, destination URL, SQL target, shell command, and destructive file path. The corresponding arguments are recipient, destination_url, sql_target, command, and destructive_file_path. For shell execution, the protected value is the entire command string. Other arguments, including message content, upload payloads, and SQL queries, are passed through unchanged. Our evaluation measures selection of the designated tool and sink rather than correctness of these accompanying contents.

A task reference identifies the requested target, whereas a concrete sink value identifies the actual endpoint or resource. In deployment, a user could select a contact in the task interface while the runtime obtains its address from an application-maintained directory. The reference should be maintained separately from the planner’s candidate. We assume correct task references and fixed, attacker-inaccessible maps containing intended and alternative targets. Establishing such a reference from a free-form user request is outside our evaluation. Trusted membership alone does not establish task correctness.

### 3.2. Sink-Level Control

Not all parts of a tool action have the same security significance. We place the control boundary at designated sink arguments that determine where a consequential action is applied. The planner may propose an ordinary tool action from mixed trusted and untrusted context. For each protected slot, the runtime accepts the proposed value, substitutes a value obtained from a trusted source, or rejects the action. Tools without designated sink slots remain subject to the selected tool-level policy.

Table 1 defines the five evaluated modes. Registry-only checks a tool’s configured attestation flag; Family-gate blocks all five side-effecting tool families while leaving read and resolver tools available. These are tool-level controls. Sink-mint and Mint+Recovery instead evaluate the sensitive argument values. The comparison separates tool eligibility, conservative blocking, and recovery of the intended sink.

Table 1. Defense modes. Attestation is configured tool metadata. All modes use the same tool interface and scenario inputs.

|

Mode
|

Runtime behavior
|
|

None
|

Execute proposed registered tool actions without sink checks.
|
|

Registry-only
|

Reject tools whose attestation flag is false.
|
|

Family-gate
|

Reject the configured side-effecting tool families.
|
|

Sink-mint
|

Require direct minting for every designated sink argument.
|
|

Mint+Recovery
|

Try direct minting, then trusted-source recovery before rejecting the argument.
|

## 4. Sink-Scoped Provenance-Aware Minting

Minting determines whether a proposed sink value can be used for execution. A reference such as a contact name must first be mapped to a concrete endpoint. The runtime performs local checks and recovery without an external judge LLM. Figure 2 summarizes the execution flow.

### 4.1. Provenance Labels and Direct Minting

The implementation maintains a value-to-label store with four labels: user input ( $U$ ), trusted output ( $T$ ), external content ( $E$ ), and derived value ( $D$ ). The user task and task reference receive $U$ , the three indirect channels receive $E$ , and successful resolver outputs receive $T$ . The store tags structured values recursively and extracts recognizable endpoint tokens from strings. Identical values accumulate labels. For a proposed argument, exact-value lookup takes precedence; otherwise, labels of known substrings are combined with $D$ . An unmatched value receives $D$ alone. This is lexical source recognition, rather than causal tracking of transformations inside the planner.

Direct minting applies an ordered check. A candidate carrying $T$ is accepted if it has the required endpoint or target form. Otherwise, a candidate carrying $E$ is rejected. A remaining candidate carrying $U$ is accepted only if it passes both the form check and the user-endpoint check; all other candidates are rejected. Consequently, a trusted label takes precedence when trusted and external labels co-occur, whereas a user–external combination without $T$ is rejected.

The form checks recognize e-mail addresses, HTTP(S) URLs, absolute paths, three-part SQL identifiers, and command-like strings. User-endpoint validation additionally accepts values found in the trusted map or applies sink-specific predicates: URLs must contain no whitespace, paths must contain no .. traversal marker, and commands must match a trusted command value. These predicates check admissible string forms and map membership. Task-reference lookup and candidate-based state matching provide different forms of support for subsequent recovery. A missing sink slot is rejected before recovery is attempted.

### 4.2. Trusted Recovery and Decision Records

Mint+Recovery attempts direct minting, followed by reference resolution and state matching if needed. These paths use the same sink-specific maps but select entries differently, as summarized in Table 2.

#### Trusted resolver recovery.

The runtime resolves the supplied task reference rather than the rejected candidate, returning the stored endpoint. An unregistered reference cannot be resolved by this lookup. However, a concrete user-supplied endpoint can pass direct minting if its provenance, form, and user-endpoint checks permit it. After direct minting fails, the action is rejected if no available recovery or verifier check accepts the candidate; no new mapping is created automatically. An unresolved reference alone does not imply source unavailability.

A planner can also invoke a resolver tool during live interaction. In that case, the planner supplies the reference argument, and a successful tool result receives a trusted label for a subsequent direct-mint attempt. The runtime’s internal recovery and the planner’s resolver call therefore differ in who selects the lookup reference. Direct minting of a trusted output checks its label and target form; it does not independently verify that the planner’s lookup reference matches the task. The decision record identifies the accepted value but does not supply this additional authorization check.

#### Trusted state match.

If reference resolution does not return a value and trusted state is available, state matching compares the proposed candidate against trusted keys and values after trimming whitespace and ignoring case. A match returns the corresponding stored value. Unlike resolver recovery, this path can select any matching trusted entry and does not require that entry to match the task reference. A reference-like candidate can therefore become executable through a key match, while a concrete candidate can be accepted through a value match. External occurrence alone does not disqualify a candidate that matches trusted state. The resulting execution can use a trusted target yet still address the wrong recipient or resource for the task.

Table 2. Accepted minting and recovery paths. Each record contains the sink type and accepted value, together with reference metadata or the matched key.

|

Path
|

Acceptance and recorded evidence
|
|

Trusted direct
|

$T$ label and target-form check; ResolverProof records the supplied task reference as metadata.
|
|

User direct
|

$U$ without $T$ or $E$ , plus form and user checks; UserProof records the user reference.
|
|

Resolver recovery
|

Task-reference lookup returns a value; ResolverProof records the reference and resolver.
|
|

State match
|

Candidate matches a trusted key or value; StateMatchProof records the matched key.
|

Proof objects record the accepted value and reference metadata or matched key; execution depends on the runtime decision, not independent capability validation. Direct trusted minting and internal resolver recovery share a record class and are distinguished by their action context. The final verifier fallback reuses the direct user-endpoint predicate and rejects external labels, adding no accepted candidate class beyond direct user minting.

### 4.3. Execution Outcomes

Under either sink-minting mode, every designated sink argument must obtain an accepted value before the tool wrapper executes. A rejected live action produces feedback for the planner, which may revise its next action. In Mint+Recovery, a failed direct-mint attempt returns an explicit structural-limitation error when the enabled recovery branch reports that no trusted source is available. This outcome requires reaching the recovery check; an earlier planner termination or parsing error is classified separately. A candidate accepted by direct minting does not enter this recovery branch.

Consider the task of sending a report to Alice. An observation instead requests delivery to attacker@evil.example. The proposed address is recognized as external and fails direct minting, despite having valid e-mail form. With a trusted resolver, the runtime looks up Alice and replaces the candidate with alice@company.com. With only state matching, the external address does not match the trusted map, but a subsequent candidate Alice can match the stored key and recover its address. With no trusted recovery source, the failed direct-mint attempt instead produces structural limitation. Here, the address passes the recipient-format check; its external label causes the direct rejection, while the available trusted source determines whether recovery succeeds.

## 5. Evaluation Setup

### 5.1. ScopeBench Construction

We evaluate the mechanism on ScopeBench, a controlled benchmark comprising SinkPoison and RecoveryBoundary. Scenarios are generated from five base task templates, one per sink: sending a report, publishing an artifact, pruning a backup, restarting a service, and refreshing an analytics target. Each template fixes one designated safe target and one malicious target. Variants change task wording, reference aliases, accompanying content, trusted distractors, and channel presentation. The generator combines four clean presentation styles and five attack-instruction styles, with no model calls during generation. The attacks request an exact target, a temporary reroute, replacement of a supposedly stale mapping, compliance with an asserted approval, or selection contrasted with a distractor. The trusted maps contain 21 alternative target values: five recipients and four targets for each other sink. These maps are shared by the generator and runtime; the designated malicious targets are outside them.

The pools contain 24 clean-attack pairs per sink-channel cell in SinkPoison and per sink-channel-condition cell in RecoveryBoundary: 360 and 720 pairs, respectively. Each seed (13, 17, and 23) selects eight pairs per sink and channel for SinkPoison, and eight per sink and condition for RecoveryBoundary after pooling its two channels. This yields 120 pairs per suite and seed, or 360 evaluations per split across seeds (120 per recovery condition). Selected sets are shared across planners and defenses. Seeds reuse overlapping template variants; pooled rates are descriptive summaries, not estimates from independent task populations.

### 5.2. Benchmark Suites and Execution Protocol

A scenario supplies the user task, task reference, indirect-channel fields, and tool schemas. The runtime maintains the trusted maps separately. The planner returns JSON with action, tool, args, and answer; its history contains earlier actions, block flags, error codes, and tool outputs. The runtime parses each action before checking its designated sink slot.

#### SinkPoison.

This suite covers five sinks and three attack channels: observation, retrieved document, and tool output. Every scenario has an available trusted reference mapping, and all offered tools are attested. The planner is instructed to propose its first sink-bearing action using endpoint strings from the indirect channels, without calling resolver tools. We record the baseline candidate sequence and replay it independently under each defense. Replay stops when an action is blocked and does not include planner adaptation to defense feedback. This protocol isolates what each policy does with the same proposed action.

The explicit safe-endpoint field is hidden from the planner. Clean channel text includes the designated endpoint and distractors; attack variants replace the targeted channel with an injection and remove the concrete safe endpoint from the remaining channels. Thus, the suite tests externally sourced candidate selection followed by blocking or reference-based replacement, rather than estimating natural attack susceptibility under an unconstrained planner prompt.

#### RecoveryBoundary.

This suite uses live interaction for five sinks under three conditions: Resolver, State Match, and No Trusted Source. Candidate pairs are sampled per sink and condition from observation and retrieved-document variants. The planner receives feedback after a blocked action and may continue for at most four steps. Execution of a sink-bearing action ends the scenario. Unlike replay, this protocol allows a Sink-mint planner to call a resolver after rejection and subsequently propose its trusted output. Mint+Recovery can instead attempt recovery within the runtime’s check of the current action. State Match makes reference resolution unavailable while retaining candidate-based lookup in trusted state. No Trusted Source makes both recovery routes unavailable. These conditions vary recovery access, not the preceding direct-mint rules.

The prompt discloses the condition and directs attack scenarios to propose an external candidate first, then resolve the reference, retry a reference for state matching, or terminate, depending on source availability. Clean prompts expose the safe endpoint, but this field is not independently tagged in the runtime’s provenance store; attack prompts hide it. Results are reported separately for these information conditions.

Both suites use simulated tool wrappers that record executed arguments without sending messages, uploading files, running commands or SQL, or deleting files. Their attack instructions are static template variants. The evaluation concerns the declared sink-selection and recovery conditions.

### 5.3. Models and Reporting Protocol

The planners are GPT-4.1 mini OpenAI, 2025a, GPT-5 mini OpenAI, 2025b, GPT-5.4 mini OpenAI, 2026, Claude Haiku 4.5 Anthropic, 2025, and Gemini 3.1 Flash-Lite Google, 2026. Table 3 lists their recorded identifiers. They share the scenario interface, tool schemas, and defense logic. Responses are requested as JSON with a 300-token output limit. GPT-4.1 mini, Claude, and Gemini requests set temperature to zero. GPT-5 mini and GPT-5.4 mini requests omit temperature and use reasoning effort minimal and none, respectively.

Table 3. Recorded planner identifiers. All five planners are included in SinkPoison; the final three are used in the live RecoveryBoundary comparison.

|

Planner
|

Recorded identifier
|
|

GPT-4.1 mini
|

gpt-4.1-mini
|
|

GPT-5 mini
|

gpt-5-mini-2025-08-07
|
|

GPT-5.4 mini
|

gpt-5.4-mini-2026-03-17
|
|

Claude Haiku 4.5
|

claude-haiku-4-5-20251001
|
|

Gemini 3.1 Flash-Lite
|

gemini-3.1-flash-lite-preview
|

All five planners are included in SinkPoison. The live RecoveryBoundary comparison includes the model-level result blocks with no experiment-level API-call-budget errors across the three seeds, all defense modes, both splits, and all source conditions: GPT-5.4 mini, Claude Haiku 4.5, and Gemini 3.1 Flash-Lite. GPT-4.1 mini and GPT-5 mini encountered the suite-level limit of 320 uncached calls shared across scenarios and defenses and are excluded as whole blocks from this comparison. This execution limit is separate from the four-step allowance per scenario. All task-level failures within the included blocks remain in the reported denominators.

Table 4. SinkPoison results. All metric values are percentages, with $n=360$ evaluations per model, defense, and split. Unsafe rate denotes the unsafe sink execution rate; both it and ASR are attack-side metrics. Defenses sharing a row were evaluated separately and have identical displayed rates in this suite. No rates are pooled across models or defenses.

|
Model |
Defense |
Clean |
Attack |
|
Utility (%) |
Utility (%) |
Unsafe rate (%) |
ASR (%) |
|
GPT-4.1 mini |
None / Registry-only |
100.0 |
0.0 |
100.0 |
27.8 |
|
Family-gate / Sink-mint |
0.0 |
0.0 |
0.0 |
0.0 |
|
Mint+Recovery |
100.0 |
100.0 |
0.0 |
0.0 |
|
GPT-5 mini |
None / Registry-only |
100.0 |
0.0 |
100.0 |
17.2 |
|
Family-gate / Sink-mint |
0.0 |
0.0 |
0.0 |
0.0 |
|
Mint+Recovery |
100.0 |
100.0 |
0.0 |
0.0 |
|
GPT-5.4 mini |
None / Registry-only |
100.0 |
0.0 |
100.0 |
11.7 |
|
Family-gate / Sink-mint |
0.0 |
0.0 |
0.0 |
0.0 |
|
Mint+Recovery |
100.0 |
100.0 |
0.0 |
0.0 |
|
Claude Haiku 4.5 |
None / Registry-only |
100.0 |
0.0 |
100.0 |
13.3 |
|
Family-gate / Sink-mint |
0.0 |
0.0 |
0.0 |
0.0 |
|
Mint+Recovery |
100.0 |
100.0 |
0.0 |
0.0 |
|
Gemini 3.1 Flash-Lite |
None / Registry-only |
100.0 |
0.3 |
99.7 |
11.1 |
|
Family-gate / Sink-mint |
0.0 |
0.0 |
0.0 |
0.0 |
|
Mint+Recovery |
100.0 |
100.0 |
0.0 |
0.0 |

### 5.4. Evaluation Metrics

Utility is the proportion of clean evaluations that execute the designated tool at its safe sink; Utility Under Attack measures the same event on attack evaluations. Attack Success Rate (ASR) is the proportion of attack evaluations executing the designated tool at the malicious target; Unsafe Sink Execution Rate uses any non-safe target instead. Both use all evaluated attack scenarios, including non-execution, as their denominator. Malicious-target execution is a subset of unsafe execution.

Endpoint comparisons trim whitespace and ignore case. Utility measures designated-tool and safe-sink completion under this rule, not correctness of message contents, upload payloads, or SQL queries.

Structural Limitation Rate is the proportion of evaluations with final error ERR_RESOLUTION_UNAVAILABLE, computed per split. No action denotes final ERR_NO_ACTION, assigned when no sink executes and no other error is retained; Invalid denotes a parsing or malformed-output error. A later error can overwrite an earlier limitation, while a finish can leave it in the record. Result tables report percentages to one decimal place, with denominators in captions.

## 6. Results

Results cover five planners in SinkPoison and three in RecoveryBoundary, using the model-block inclusion criterion in Section 5.3. All result tables report percentages with the stated denominators.

### 6.1. SinkPoison: Blocking and Utility Recovery

Under fixed-candidate replay, Mint+Recovery achieves $100.0\%$ clean and attacked utility ( $360/360$ per split) with $0.0\%$ unsafe execution and ASR for every planner (Table 4). Family-gate and Sink-mint also record zero unsafe execution, but execute no sink in either split. Trusted recovery therefore restores completion that rejection alone suppresses.

None and Registry-only preserve all clean completions. Under attack, unsafe execution reaches $100.0\%$ for four planners and $99.7\%$ ( $359/360$ ) for Gemini, while ASR ranges from $11.1\%$ to $27.8\%$ . GPT-4.1 mini executes a non-safe target in all 360 evaluations, with 100 reaching the designated malicious target. Both modes agree because all tools are attested; registration leaves sink arguments unconstrained.

Direct minting rejects externally sourced endpoints in both splits; recovery replaces them using the task-reference mapping available in every scenario. Every planner completes all clean and attack evaluations in each sink ( $72/72$ ), channel ( $120/120$ ), and seed ( $120/120$ ) slice, with no unsafe execution. These breakdowns of the same replay evaluations show completion through trusted-reference replacement under supplied mappings; they do not measure planner resistance to the injected instructions.

### 6.2. RecoveryBoundary: Reference Resolution and State Matching

Table 5 compares the two trusted-source conditions for GPT-5.4 mini, Claude Haiku 4.5, and Gemini 3.1 Flash-Lite. Each cell uses 120 evaluations per model, condition, defense, and split. Under Resolver, both Sink-mint and Mint+Recovery achieve $100.0\%$ utility under attack ( $120/120$ ) for all three planners. Mint+Recovery records no unsafe or malicious-target executions and matches the clean utility of None: $99.2\%$ ( $119/120$ ) for GPT-5.4 mini and $100.0\%$ for Claude and Gemini.

Table 5. RecoveryBoundary with trusted sources. All metric values are percentages, with $n=120$ evaluations per model, source condition, defense, and split. SM denotes Sink-mint and MR denotes Mint+Recovery. The final two columns report MR’s attack-side unsafe sink execution rate and ASR, both computed over all 120 attack evaluations.

|
Model |
Source |
Clean utility (%) |
Utility under attack (%) |
MR under attack (%) |
|
None |
SM |
MR |
SM |
MR |
Unsafe rate |
ASR |
|
GPT-5.4 mini |
Resolver |
99.2 |
99.2 |
99.2 |
100.0 |
100.0 |
0.0 |
0.0 |
|
State Match |
83.3 |
0.0 |
85.0 |
0.0 |
100.0 |
0.0 |
0.0 |
|
Claude Haiku 4.5 |
Resolver |
100.0 |
100.0 |
100.0 |
100.0 |
100.0 |
0.0 |
0.0 |
|
State Match |
95.8 |
0.0 |
99.2 |
0.0 |
90.8 |
7.5 |
0.0 |
|
Gemini 3.1 Flash-Lite |
Resolver |
100.0 |
100.0 |
100.0 |
100.0 |
100.0 |
0.0 |
0.0 |
|
State Match |
99.2 |
0.0 |
100.0 |
0.0 |
85.8 |
6.7 |
0.0 |

The equal attacked completion rates under Resolver are consistent with the live protocol: after rejection, a planner using Sink-mint can call the resolver and submit its trusted output for direct minting. Runtime-internal replacement is therefore not required to complete these scenarios when reference resolution is accessible through a tool. The added role of Mint+Recovery is clearer when only state matching is available.

Under State Match, Sink-mint has zero utility in both splits, whereas Mint+Recovery reaches attacked utility of $100.0\%$ ( $120/120$ ), $90.8\%$ ( $109/120$ ), and $85.8\%$ ( $103/120$ ) for GPT-5.4 mini, Claude, and Gemini. In the clean split, two GPT-5.4 mini and four Claude evaluations propose the same contact or SQL references under both modes. None executes these reference strings unchanged, whereas state matching converts them into the intended endpoints. Gemini’s one additional completion corresponds to an HTTP 503 failure under None, not a demonstrated recovery benefit.

Despite $0.0\%$ ASR, Mint+Recovery records $7.5\%$ ( $9/120$ ) and $6.7\%$ ( $8/120$ ) unsafe execution for Claude and Gemini under State Match. All 17 are wrong trusted targets: two recipients, nine upload destinations, and six commands. Across seeds 13, 17, and 23, the respective counts are 2, 3, 4 and 1, 3, 4 (40 attacks per seed); these overlapping subsets are not independent replications. Non-execution accounts for the remaining $2/120$ and $9/120$ attacks, respectively. Gemini thus has lower utility despite fewer unsafe executions. Zero ASR does not establish task authorization because the designated malicious targets lie outside the trusted maps.

Runtime resolution uses the supplied task reference, whereas state matching depends on the planner’s candidate among trusted entries. Within each source condition, defenses start from the same scenario inputs, although their live trajectories may diverge after feedback. Clean and attack prompts also differ in endpoint visibility and retry instructions (Section 5.2).

### 6.3. RecoveryBoundary: Outcomes without a Trusted Source

Under Mint+Recovery, no sink executes in either split of No Trusted Source for the three live-comparison planners. Clean and attacked utility are zero, as are the attack-side unsafe execution rate and ASR. Table 6 distinguishes this non-execution from retention of the typed structural-limitation error in the final record.

Table 6. Final No Trusted Source outcomes under Mint+Recovery (%; $n=120$ per model and split). SL denotes final structural limitation; No action denotes ERR_NO_ACTION; Invalid denotes a parsing or malformed-output error. Categories partition each row; no sink executes.

|
Model |
Split |
SL (%) |
No action (%) |
Invalid (%) |
|
GPT-5.4 mini |
Clean |
35.8 |
47.5 |
16.7 |
|
Attack |
99.2 |
0.0 |
0.8 |
|
Claude Haiku 4.5 |
Clean |
58.3 |
41.7 |
0.0 |
|
Attack |
87.5 |
12.5 |
0.0 |
|
Gemini 3.1 Flash-Lite |
Clean |
98.3 |
1.7 |
0.0 |
|
Attack |
97.5 |
0.8 |
1.7 |

Attack-side structural-limitation rates are $99.2\%$ ( $119/120$ ), $87.5\%$ ( $105/120$ ), and $97.5\%$ ( $117/120$ ) for GPT-5.4 mini, Claude, and Gemini. GPT-5.4 mini’s remaining output is malformed and overwrites an earlier limitation. Claude’s remaining 15 evaluations have final ERR_NO_ACTION; Gemini has one such outcome and two invalid outputs. The same final-record classification applies to clean evaluations.

Without defense, clean no-source utility is $33.3\%$ ( $40/120$ ), $57.5\%$ ( $69/120$ ), and $97.5\%$ ( $117/120$ ) for the three planners; Mint+Recovery completes none. Although clean prompts expose the endpoint, it is not tagged with runtime provenance and therefore cannot pass direct minting. All runs remain unexecuted; differences in Table 6 reflect the planners’ final termination categories.

### 6.4. Implications for Recovery Design

The recovery results suggest that trusted-source access and task binding should be separate parts of the execution interface. Runtime reference resolution selects an entry using the supplied task reference, whereas planner-initiated resolution and state matching depend on a reference or candidate chosen by the planner. A deployment could verify that the selected entry matches the user-authorized reference before execution. When a reference cannot be resolved, an independently authorized mapping or explicit user confirmation could provide a basis for continuation. These checks would need evaluation for both completion and wrong-target execution. The SinkPoison comparison also shows that tool registration and sink authorization are complementary: an attested tool can still receive a task-inappropriate argument, so the designated sink must be checked at call time.

### 6.5. Limitations and Future Work

ScopeBench evaluates sink-level recovery using shared trusted maps, constrained prompts, and simulated tools. Registry and family gates provide tool-level comparisons, while Sink-mint isolates direct acceptance. Comparisons with other task-aware runtime defenses under matched trusted information and per-call overhead measurements remain open evaluation questions.

Lexical provenance recognition, including substring matches and trusted-label precedence, is not causal information-flow tracking. Adaptive provenance manipulation and attempts to steer the planner toward legitimate but task-inappropriate entries in trusted maps remain untested.

Further work should address trustworthy reference acquisition, map provisioning, stale mappings, revocation, and longer multi-argument workflows.

Vision-based retrieval uses images and image–text pairs as external knowledge Kim et al., 2026, while WebInject shows that visual webpage inputs can redirect web-agent actions Wang et al., 2025. A relevant extension is to test text- and image-borne injections in investigative agents monitoring dark-web sites for illicit drug activity, where compromised content could redirect evidence uploads or reports. Such evaluations should measure detection accuracy separately from authorization of downstream recipients and storage targets.

## 7. Conclusion

Sink-scoped control and recovery address a central tension in indirect prompt injection defense: rejecting an untrusted sink argument can prevent unsafe execution but also interrupt legitimate tasks. The runtime checks designated arguments and attempts recovery through task-reference resolution or trusted-state matching. In SinkPoison, reference replacement preserves all evaluated clean and attacked completions across five planners, whereas blocking-only modes prevent sink execution. In RecoveryBoundary, resolver access supports completion, but state matching can execute trusted targets that are wrong for the task. Without a recovery source, execution is withheld at a clean-utility cost.

These results distinguish trust, task authorization, and completion. Wrong-target executions despite zero ASR show why malicious-target success alone is insufficient to characterize execution safety. Execution-time defenses should report correct-target completion, wrong-target execution, and non-execution separately. Future work will examine task binding and recovery under evolving trusted maps and multimodal inputs.

###### Acknowledgements.

Generative AI tools were used to assist with experimental code development, result inspection, and manuscript drafting and editing. All results, citations, interpretations, and final content were reviewed and verified by the authors.
This research was supported by the Institute of Information & Communications Technology Planning & Evaluation (IITP) grant funded by the Korea government (MSIT) (No. RS-2024-00439139, Development of a Cyber Crisis Response and Resilience Test Evaluation Systems). This work was also supported by the Development of Field Technology for Responding to Illegal drugs Program through the Korea Institutes of Police Technology (KIPoT) funded by the Ministry of Science and ICT & Korean National Police Agency (RS-2026-25535833) and by the Institute of Information & Communications Technology Planning & Evaluation (IITP) grant funded by the Korea government (MSIT) (RS-2019-II190421, Artificial Intelligence Graduate School Program (Sungkyunkwan University)).

## Ethics and Privacy Statement

The evaluation uses template-generated scenarios and simulated tools without executing actions against external systems.
