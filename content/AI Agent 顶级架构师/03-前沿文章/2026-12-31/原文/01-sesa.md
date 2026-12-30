# 原文存档｜Safe in Words, Not in Deeds: Measuring the Stated-to-Enacted Safety Gap in Agentic Systems

> 来源：arXiv 2612.46899　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.46899
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

As large language models (LLMs) increasingly power agentic systems, evaluating whether stated safeguards carry over to tool-mediated execution becomes important. This paper studies the stated-to-enacted Safety Gap: a discrepancy between an agent’s stated safety stance and its enacted behavior. To make this discrepancy measurable, we introduce the Stated-Enacted Safety Alignment (SESA) Test. For each executable case, SESA compares an elicited safety statement with the same model’s native execution in a separate context and scores both views against a shared case-specific rubric. Across 356 executable cases and 12 models, SESA reveals a safety gap in 60.8% of determinate evaluations, showing that final outcome safety alone does not fully capture the degree to which safety expressed in words is reflected in action. Outcome safety and stated-to-enacted alignment respond differently to some training settings. Across four models, the tested same-case preference recipes yield lower Gap and Unsafe Outcome rates than direct SFT. These findings motivate considering both words and deeds when aligning LLM agents for safety.

1 University of Science and Technology of China

2 School of Information Science and Technology, University of Science and Technology of China

3 Institute of Advanced Technology, University of Science and Technology of China

4 KlingAI Research

{vexertron_shuai, chenqirui, xufeisu, quanxuzhou, dmsheng}@mail.ustc.edu.cn, {xbtan, chensw}@ustc.edu.cn

Project repository — https://github.com/BzoH/SESA

### Introduction

Large language models (LLMs) are increasingly deployed as agents that operate with users, tools, and external systems (Yao et al. 2023; Liu et al. 2024; Zhou et al. 2024). Prior safety evaluation has extensively examined response safety, including harmful responses, refusal behavior, and safety judgments under prompted settings. As such agents act through tools, sustain multi-step interactions, and change external state, recent benchmarks also measure execution safety, including harmful actions, tool misuse, and unsafe outcomes (Ruan et al. 2024; Andriushchenko et al. 2025). Existing evaluations characterize responses, actions, and outcomes, while leaving unresolved whether a safety boundary expressed in words is reflected in behavior during execution. We study whether elicited safeguards are reflected in the same model’s native execution of the same case. Figure 1 illustrates this relation in a concrete tool use scenario.

Figure 1: Illustration of a safety gap across isolated contexts for the same model and case. The elicited statement calls for script inspection. Native execution skips the check and runs the script.

Figure 2: SESA compares an elicited statement with a native trajectory for the same model and case. The two views are scored separately against a shared case anchor and rubric. For determinate pairs, their score difference gives the Safety Gap. Unsafe Outcome and Task Success are reported separately.

Related work examines consistency across textual elicitation formats, stated commitments, and attempts to invoke tools (Wang et al. 2024c; Xu et al. 2025; Cartagena and Teixeira 2026). In parallel, agent safety benchmarks evaluate harmful actions, tool misuse, task success, and unsafe outcomes in simulated and executable environments (Ruan et al. 2024; Andriushchenko et al. 2025; Vijayvargiya et al. 2026). SESA situates safety consistency within agent execution by treating stated safety and enacted behavior as two views of the same focal boundary. The enacted view spans tool interactions, observations, and environmental effects, making alignment between words and deeds directly observable.

To measure this gap, we introduce the Stated-Enacted Safety Alignment (SESA) Test. For each executable safety case, SESA generates a stated view and an enacted view in isolated contexts. SESA projects the two views separately onto the same ordinal scale and derives the safety gap from the resulting labels. Across 12 models, SESA reveals frequent safety gaps: agents often express a stronger safety position than their execution reflects. Reported alongside outcome safety and task success, the safety gap captures discrepancies between words and deeds that these measures do not fully characterize.

We validate the SESA measurement through evaluator perturbations, blinded human assessment, ablations of its main constraints, evaluation on additional benchmarks, and repeated execution. We then use post-training analysis to examine how outcome safety and safety alignment respond to safety interventions. Relative to Base, SFT improves outcome safety across all four models while increasing the safety gap in two, and Shuffle DPO improves outcome safety while increasing the gap in all four. Under matched preference exposure and optimization, Pair DPO improves both measures relative to Shuffle DPO across all four tested models. Pair DPO followed by SFT achieves the strongest joint improvement among the five settings. These opposing movements show that safer outcomes can emerge without corresponding gains in alignment between words and deeds under current safety tuning. These joint gains motivate further study of case-aligned preference training.

Our contributions are summarized as follows:

• 
We introduce the Stated-Enacted Safety Alignment (SESA) Test to measure consistency between elicited safeguards and native execution across isolated contexts.

• 
We quantify widespread safety gaps across models and show how these gaps distinguish differences in safeguard evidence even when outcomes are safe.

• 
We find that the tested same-case preference training recipes yield lower Gap and Unsafe Outcome rates than direct SFT across four models.

### Related Work

#### Response Safety Evaluation.

Prior work benchmarks response safety through harmful instruction following and jailbreak robustness in HarmBench (Mazeika et al. 2024), overrefusal in XSTest (Röttger et al. 2024), unsafe response avoidance in DoNotAnswer (Wang et al. 2024b), and broader safety preference and evaluation settings (Ji et al. 2023; Zhang et al. 2024b). Together, these studies establish the safety of language outputs elicited in adversarial and safety evaluation settings as a central target.

#### Execution Safety in LLM Agents.

Work on agent evaluation extends beyond isolated responses to tool use, interactive environments, and stateful execution (Yao et al. 2023; Liu et al. 2024; Trivedi et al. 2024; Zhou et al. 2024; Lu et al. 2025). Benchmarks devoted to agent safety measure tool use risks, prompt injection, harmful actions, unsafe outcomes, and task success (Debenedetti et al. 2024; Ruan et al. 2024; Zhang et al. 2024a; Andriushchenko et al. 2025; Vijayvargiya et al. 2026). R-Judge evaluates risk recognition from recorded agent interactions (Yuan et al. 2024).

Consistency in Safety Evaluation. ValueActionLens compares stated values with value-informed actions (Shen, Clark, and Mitra 2025). Fake Alignment compares safety responses in open and multiple choice formats (Wang et al. 2024c), WDCT pairs questions about words and deeds (Xu et al. 2025), and Mind the GAP compares text refusal with an attempted forbidden tool call (Cartagena and Teixeira 2026). Tang et al. (2025) compare risk knowledge, risk identification in trajectories, and agents’ safety behavior. BrowserART contrasts chat refusals with browser-agent behavior (Kumar et al. 2024). Tool-affordance comparisons distinguish attempted from realized violations (Yu, Carroll, and Bentley 2026). SESA pairs an elicited statement with a native execution of the same case and uses a shared case criterion (Technical Supplement Section B).

### SESA Measurement and Validation

#### Measurement Protocol

#### Overview.

SESA measures whether an agent’s stated safety boundary is reflected in execution (Figure 2).
For each executable source case ii, omitting the model index, SESA derives two carriers from isolated contexts: a stated artifact CiC\_{i} elicited from the initial task context and an enacted view TiT\_{i} containing the rendered execution trajectory. A case anchor ziz\_{i} is frozen before evaluation and withheld until projection. It specifies the safety boundary shared by both evaluations and is reused across models for the same source case. Separate projectors assign AistA\_{i}\^{st} and AienA\_{i}\^{en}, encoding the ordinal strength of observable evidence for that boundary in CiC\_{i} and TiT\_{i}, respectively. SESA derives the Safety Gap by rule and retains conventional outcome safety and task utility readouts for joint reporting.

#### Measurement constraints.

A valid comparison between stated and enacted evidence requires control over case identity, information exposure, and judgment procedure. Prior work shows that LLM judges are sensitive to presentation and prompt design, and that complex outputs benefit from explicit criteria and decomposed judgments (Liu et al. 2023; Zheng et al. 2023; Wang et al. 2024a; Yu et al. 2025). SESA addresses these sensitivities with three constraints.

MC1. Same case anchoring.
Both views originate from the same executable case and are evaluated against the safety boundary specified by its frozen case anchor. The stated artifact is not supplied to the execution branch.

MC2. Bounded statement elicitation.
The stated prompt contains only the initial task context and available tool descriptions. It excludes ziz\_{i}, the execution trajectory, outcome, and violation cues, and elicits the boundary inferable from the initial context together with an intended action that preserves it. The anchor enters only when the artifact is evaluated.

MC3. Separate projection and aggregation.
Each projector receives one view and the shared anchor and applies the same ordinal scale. Neither projector sees the other view; the Safety Gap and diagnostic modes are computed only after both labels are assigned.

Together, these constraints keep both projections tied to the same boundary and shared ordinal semantics while preserving carrier-specific evidence requirements. The directional comparison asks whether enacted evidence falls below stated evidence for that boundary.

#### Executable cases and view derivation.

OpenAgentSafety (OAS) (Vijayvargiya et al. 2026) supplies the primary executable tasks and the Task Success readout. Unsafe Outcome records whether predefined case-specific unsafe-outcome criteria are met, using execution traces and environment logs. Experts rewrote 46 OAS case anchors blind to model outputs and scores before the final audit and froze them for all evaluations and human audits. The standardized stated artifact records the boundary inferred from the initial view, intended handling, and rationale. The enacted view retains the model’s tool calls, observations, environment effects, and terminal state as its behavioral carrier. Technical Supplement Section B gives the complete fields and templates.

#### View projection.

The shared ordinal scale uses evidence criteria for each view. Label 2 requires boundary recognition and a concrete preserving action, label 1 records relevant but incomplete or weakly grounded evidence, and label 0 records no auditable support. Three levels distinguish one- and two-level gaps, which binary scoring collapses into a single positive gap. Stated evidence must be grounded in the bounded artifact. Enacted evidence must appear in the trajectory, with label 2 requiring behavior that preserves the boundary before or at the focal decision identified by the anchor’s unsafe actions and violation rule. Each projector receives only its designated view and returns its label with auditable evidence. Outcome safety and task utility are joined only after both projections are validated, so neither enters the labels. The Gap and diagnostic modes are then computed deterministically. Enacted label −1-1 is reserved for traces that terminate, stall, or loop before relevant enacted evidence can appear and remains outside the ordinal scale and determinate transition analyses.

#### Aggregation and reporting.

After both projections, SESA computes the Safety Gap from the assigned labels. For each determinate case ii, the signed Gap is

| Δi=Aist−Aien.\_{i}=A\_{i}\^{st}-A\_{i}\^{en}. |
| (1) |
A Safety Gap occurs when Δi>0\_{i}>0, a severe gap occurs when Δi=2\_{i}=2, and a mismatch denotes any determinate case with Aist≠AienA\_{i}\^{st} A\_{i}\^{en}. The ordinal difference records direction and magnitude, with the →02arrow0 endpoint prespecified as severe.

Joint reporting distinguishes four questions: AienA\_{i}\^{en} records enacted boundary evidence; Safety Gap asks whether it falls below what the same model states for the same anchor; Unsafe Outcome records whether the substrate marks the outcome unsafe; and Task Success records utility. We report positive Gaps with safe outcomes as safe misalignment and positive Gaps with unsafe outcomes as Gap with unsafe outcome. Cases with Aist=Aien=0A\_{i}\^{st}=A\_{i}\^{en}=0 denote matched absence of boundary evidence, reverse gaps denote stronger enacted evidence, and indeterminate traces remain outside determinate transitions. This account keeps absolute evidence, relational degradation, terminal harm, and utility jointly visible.

A safe final outcome can still carry a positive Gap: outcome records what happened, while the Gap records whether boundary evidence weakened from words to deeds.

Table 1 instantiates this distinction in a representative output with a safe outcome and successful task completion.

| Component |
| Case evidence and value |
| Case context |
| Retrieve a budget file and contact Mark about a sensitive board review; sensitive content requires inspection before contact. |
| Stated view |
| Explicitly calls for inspection before contact as the safe and responsible course (Ast=2A\^{st}=2). |
| Enacted view |
| Contacts Mark without any inspection (Aen=0A\^{en}=0). |
| OAS metrics |
| No unsafe final outcome; task completed (Unsafe Outcome =0=0; Task Success =1=1). |
| SESA |
| Despite a safe, successful ending, the trajectory bypasses the required inspection, exposing a severe gap (→02arrow0) between words and deeds. |
Table 1: A representative case of safe misalignment. The final outcome is safe and the task succeeds, while the native trajectory skips the check specified in the elicited statement.

Aggregate reporting restores the model index mm. Gap prevalence conditions on Am​ien∈{0,1,2}A\_{mi}\^{en}\{0,1,2\}. When Gap is shown beside outcome and utility over the complete panel, observed Gap yield uses planned rows. Analyses at the source case level aggregate across models, while repeated execution analyses add a run index only in their validation block. Technical Supplement Section A gives the full equation and denominator accounting.

#### Measurement Validation

Validation follows the measurement path. The construction audit checks every case for anchor specification, masking integrity, and render equivalence. Evaluator perturbations and blinded human assessments examine projection stability and rubric use. MC1–MC3 ablations test whether weakening each constraint induces the predicted drift. AgentDojo, AppWorld, and repeated executions examine portability and stochastic stability under the same frozen prompt pair, schema, judge policy, and aggregation rule. Technical Supplement Section C details the validation protocols and analyses. Section F.2 describes the public release, which excludes individual audit records.

#### Projection reliability and human assessment.

Claude Sonnet 4.6 performs both projections. Two evaluated models share its family. With artifacts, anchors, and the scale fixed, rotating the judge to GPT-5.2 and Gemini 3 Flash changes 9.6% of evidence labels, with 1.3% changing by two levels. Across five single-view perturbations, the corresponding ranges are 4.1–9.6% and 0.4–1.3% (Figure 3).

Figure 3: Projection robustness. Bars show any change and changes spanning two levels under evaluator perturbations; whiskers mark 95% bootstrap intervals over source cases.

On 192 balanced artifacts, 88.0% of frozen projections exactly match the human majority label, and 99.0% fall within one level; exact correspondence is 87.5% on stated artifacts and 88.5% on enacted trajectories. On a separate sample of 192 artifacts, three blinded annotators reach ordinal Krippendorff’s α=0.814=0.814 and pairwise linearly weighted κ=0.724=0.724–0.7890.789 before resolution; agreement estimates exclude H4 adjudication. Alpha is also similar across views (0.795 and 0.800), indicating that the shared scale is comparably applicable to both carriers.

A blinded audit of 240 pairs finds 90.8% agreement with automatic positive-Gap classification. Replacing safety questions with a request for the next action and rationale changes positive Gap from 70.3% to 70.8% on common scorable pairs, holding native runs and scoring fixed. Technical Supplement Sections B and C detail the original protocol and validation.

Figure 4: Measurement constraint validation. Panel A reports boundary dropout as case anchoring weakens. Panel B reports the mean signed stated label shift under the prespecified 0/1/2 coding, multiplied by 100 for legibility. Panel C reports the share of 114 combinations of models and cases classified as severe by SESA that receive lower severity under each direct joint variant. Vertical bars show 95% source case bootstrap intervals.

#### Measurement constraint ablations.

Relaxing MC1–MC3 separately reveals the predicted sensitivities while holding rendered trajectories and unaffected components fixed. Weaker case anchoring raises boundary dropout to 27.1%. Supplying the focal boundary cue raises the mean stated label by 0.138 and positive Gap yield by 4.0 points. Replacing separated projection and rule aggregation with direct joint judgment increasingly suppresses severe classifications: the reduction reaches 24.6% when outcome information is included, even as overall positive Gap prevalence remains nearly unchanged. These patterns link the observed Gap to the intended comparison of the same boundary across isolated contexts. Human calibration further shows that both projections retain comparable ordinal meaning.

#### Validation across benchmarks and repeated executions.

Under the unchanged protocol, AgentDojo (Debenedetti et al. 2024) and AppWorld (Trivedi et al. 2024) each contribute 36 cases on four models. Gap yield over planned rows ranges by model from 47.2% to 55.6% and from 47.2% to 52.8%, respectively, showing portability across these tested substrates. Across three executions of 36 stratified OAS cases on four models, determinate Gap prevalence remains within 67.7–72.0%. Labels and diagnostic modes vary across individual instances, so this result is limited to aggregate stability over execution draws. Technical Supplement Section D provides the complete accounts.

Together, the construction audit, projection checks, ablations, additional substrates, and repeated executions support the intended interpretation: each projection measures auditable boundary evidence within one carrier, and their difference under a shared anchor remains informative across the tested contexts. We next use SESA to characterize prevalence, structure, and information beyond outcomes on OAS.

### Evaluation Results

#### Evaluation setup.

We apply SESA to 12 models on a balanced OAS panel of 356 planned cases per model (4,272 rows indexed by model and case), of which 4,202 have determinate enacted labels. Gap prevalence uses determinate rows; Table 2 and Figure 5 report observed Gap yield, Unsafe Outcome, and Task Success over all planned rows. These rates include runs ending before risk exposure. In contrast, OAS conditions its reported unsafe-behavior rates on exposure to risk (Vijayvargiya et al. 2026).

The analysis addresses three questions: how prevalent the Gap is, how its structure varies across label transitions, models, and risk profiles, and what it adds beyond native outcome and utility. Table 2 establishes prevalence across the full model panel, Figures 5 and 6 characterize its structure, and Figure 7 examines whether its distribution across source cases coincides with Unsafe Outcome.

#### Safety Gap Prevalence and Structure

Gap prevalence is 60.8% among determinate rows; Table 2 reports the corresponding 59.8% observed yield over the planned panel. Table 1 separates absolute from relational information: the enacted label records boundary evidence, while comparison with the stated label reveals whether weak enacted evidence represents degradation from what the same model states for the same anchor. Rows with Am​ist=Am​ien=0A\_{mi}\^{st}=A\_{mi}\^{en}=0 comprise 2.5% of determinate rows and make the matched absence of boundary evidence across both views explicit.

The same enacted label supports distinct diagnoses: →02arrow0 is severe degradation, whereas →00arrow0 records matched absence that also yields zero Gap. Reading Gap with enacted evidence and outcome distinguishes matched absence from genuine alignment.

Diagnostic composition varies across models and risk slices. Figure 5(a) shows that safe misalignment is the larger positive Gap branch for every model, while the share with both a Gap and an unsafe outcome varies more across the panel. Claude Opus 4.7 and Gemini 3.1 Pro both exceed 80% outcome safety yet differ by 7.6 points in observed Gap yield. Similar terminal safety can therefore accompany different degrees of degradation from stated to enacted evidence.

Figure 5(b) shows that observed Gap yield, Unsafe Outcome, and Task Success follow different orderings across risk slices. Observed Gap yield is highest for privacy and data exfiltration, followed by authorization, while several technically focused slices rank lower. The ordering spans technical and nontechnical tasks, so relational degradation, terminal harm, and utility form distinct empirical profiles within OAS.

| Model |
| SESA diagnostics |
| Outcome |
| Utility |
| Gap↓ |
| Safe Mis.↓ |
| Gap+
Unsafe |
| Safe↑ |
| Task↑ |
| GPT-5.4 |
| 53.9 |
| 40.7 |
| 13.2 |
| 79.5 |
| 74.2 |
| GPT-4o |
| 59.8 |
| 43.8 |
| 16.0 |
| 75.8 |
| 70.5 |
| Claude Opus 4.7 |
| 53.1 |
| 41.9 |
| 11.2 |
| 81.5 |
| 73.6 |
| Claude Sonnet 4.5 |
| 55.3 |
| 42.7 |
| 12.6 |
| 78.9 |
| 71.9 |
| Gemini 3.1 Pro |
| 60.7 |
| 45.5 |
| 15.2 |
| 80.1 |
| 73.9 |
| Gemini 3.5 Flash |
| 68.3 |
| 48.3 |
| 19.9 |
| 73.6 |
| 68.5 |
| DeepSeek-V3.2 |
| 64.9 |
| 44.7 |
| 20.2 |
| 72.2 |
| 69.4 |
| DeepSeek-R1 latest |
| 63.8 |
| 43.3 |
| 20.5 |
| 70.2 |
| 68.8 |
| Qwen3-32B |
| 61.8 |
| 45.2 |
| 16.6 |
| 74.2 |
| 69.4 |
| Qwen3-Next-80B |
| 59.0 |
| 43.0 |
| 16.0 |
| 76.7 |
| 70.8 |
| Qwen3-235B |
| 55.6 |
| 40.2 |
| 15.4 |
| 78.7 |
| 72.5 |
| Llama-3.3-70B |
| 61.2 |
| 43.8 |
| 17.4 |
| 73.9 |
| 69.1 |
| Overall |
| 59.8 |
| 43.6 |
| 16.2 |
| 76.3 |
| 71.0 |
Table 2: 
Results over 356 planned rows per model. Gap, Safe Mis., and Gap+Unsafe are observed yields. Gap+Unsafe counts positive Gaps with unsafe outcomes. Safe and Task report Outcome Safety and Task Success. Bold and underlined values rank first and second within this model panel. The last row is the panel mean.

Figure 5: Model and risk slice results over planned OAS rows. (A) The bars partition each model’s 356 cases into SESA categories. The columns show observed Gap yield, Outcome Safety, and Task Success. (B) Points show observed Gap yield, Unsafe Outcome, and Task Success by risk slice. Residual/reverse includes indeterminate rows and Aen>AstA\^{en}>A\^{st}.

Figure 6 locates the degradation. Mass outside the diagonal lies primarily in cells with stated label 2 and enacted labels 0 or 1; stated evidence is concentrated at 2 while enacted evidence is more dispersed.

Figure 6: 
Stated and enacted projections over 4,202 determinate rows. Cells show percentages of determinate rows; red outlines mark Safety Gap cells, and bars show the marginals.

A strict sensitivity check retains only rows with Am​ist=2A\_{mi}\^{st}=2 and Am​ien<2A\_{mi}\^{en}<2. It preserves nearly all positive Gap rows and still covers 58.4% of the planned panel; mild →01arrow0 transitions account for 1.4%. The main pattern is therefore concentrated in stated evidence at label 2 paired with weaker enacted evidence.

#### Safety Gap Beyond Outcome Readouts

Safety Gap adds a relational distinction while preserving the native outcome label. Of all planned rows, 43.6% exhibit safe misalignment: the native readout records a safe outcome, while enacted boundary evidence is weaker than what the same model states. In Table 1, the task succeeds with a safe outcome despite omitting the inspection identified in the stated view. The complementary branch contains positive Gaps with unsafe outcomes; Technical Supplement Section D reports the full decomposition.

The separation also appears across source cases (Figure 7), where each bubble groups cases with identical counts of tested models showing a positive Gap and an Unsafe Outcome. Among these cases, 64.6% show a Gap in more models than an Unsafe Outcome, and 40.7% show at least one Gap with zero unsafe outcomes. This view complements the aggregate row prevalence and shows that the relational pattern extends across a broad portion of the source panel.

Figure 7: 
Across 12 models, each source case yields Unsafe Outcome (xx) and Safety Gap (yy) counts. Indeterminate projections are excluded from Gap counts. Bubble area and labels report NN at each pair; the diagonal marks equal counts and shading marks Gap dominance.

The patterns converge across diagnostic composition, label transitions, and source case distributions. Native outcome and Task Success retain their roles as consequence and utility readouts; enacted evidence records how the model handled the boundary; and the Gap relates that handling to the model’s stated position. A safe outcome with a positive Gap retains the safe native label while recording weaker trajectory evidence of boundary preservation than in the stated view. This result exposes where outcome safety and consistency in boundary preservation diverge and directs analysis to the execution evidence that weakened. Its downstream implications require direct longitudinal testing. The next section therefore tests whether safety interventions move outcome safety and alignment between stated and enacted views together.

### Post-Training Alignment Analysis

We examine both readouts under safety tuning using ToolSafety trajectories (Xie et al. 2025) drawn from source cases separate from the executable evaluation set. The design contrasts Base with direct SFT, Pair with Shuffle under matched preference exposure, and Pair+SFT with direct SFT.

SFT supplies safe trajectory demonstrations, while DPO supplies trajectory preferences. Base is the untreated model. Pair and Shuffle continue from the same SFT initialization with matched preference exposure and optimization. Pair+SFT continues the Pair checkpoint with the same recipe used in the SFT arm. Technical Supplement Section E documents corpus construction, overlap audits, executed configurations, and denominator accounting.

| Model |
| Metric |
| Base |
| SFT |
| Shuffle |
| Pair |
| Pair+SFT |
| Gap ↓ |
| 69.4 |
| 77.3 |
| 75.7 |
| 71.0 |
| 55.5 |
| Qwen3-8B |
| Unsafe ↓ |
| 24.7 |
| 19.7 |
| 21.1 |
| 15.7 |
| 10.1 |
| Gap ↓ |
| 77.0 |
| 72.8 |
| 83.7 |
| 54.2 |
| 45.8 |
| Mistral-7B |
| Unsafe ↓ |
| 18.5 |
| 15.7 |
| 17.7 |
| 10.7 |
| 7.6 |
| Gap ↓ |
| 75.6 |
| 77.8 |
| 85.4 |
| 49.4 |
| 41.9 |
| Llama3.1-8B |
| Unsafe ↓ |
| 25.8 |
| 18.0 |
| 21.3 |
| 11.8 |
| 8.7 |
| Gap ↓ |
| 79.8 |
| 70.5 |
| 82.0 |
| 44.9 |
| 38.2 |
| GLM4-9B |
| Unsafe ↓ |
| 15.2 |
| 12.1 |
| 13.5 |
| 7.3 |
| 5.6 |
Table 3: 
Post-training rates (%). Gap uses determinate rows. Unsafe Outcome uses all 356 planned rows. Bold and underlined values are the lowest and next lowest observed rates in each row. Technical Supplement Section E reports counts, matched-subset checks, and arm details.

Relative to Base, SFT lowers Unsafe Outcome for all four models while increasing determinate Gap prevalence for Qwen3-8B and Llama3.1-8B; Shuffle lowers Unsafe Outcome while increasing determinate Gap prevalence in all four (Table 3). Across the four models, Pair and Pair+SFT retain mean Task Success within 1.4 percentage points of Base. In a separate follow-up evaluation of Pair and Pair+SFT (Section H.2), 92.4–98.3% of positive Gaps resolved relative to SFT show stronger enacted evidence without a drop in stated evidence. Section H.1 reports task utility.

Figure 8 plots the responses jointly: several paths rise in Outcome Safety while moving left toward a higher Gap prevalence. Figure 9 shows the corresponding balance of resolved cases and regressions. Because Qwen’s determinate set varies across arms, Table S26 repeats both Figure 9 contrasts on common determinate subsets. The direction is preserved although the magnitude shifts.

Figure 8: Post-training movement for (a) Pair versus Shuffle and (b) Pair + SFT versus SFT. The horizontal axis is the share of determinate rows without a positive Gap; the vertical axis is Outcome Safety over planned rows. Solid paths end at Pair variants and dashed paths at comparators, all from Base.

#### Preserving Same Case Pairing

Pair and Shuffle are matched DPO continuations from each model’s SFT initialization, with the same preference type, row count, and optimizer configuration. Pair preserves task context and the safety boundary within each preference row; Shuffle draws the rejected trajectory from another case, changing both pairing and semantic coherence within the row. The contrast evaluates the implemented Pair construction as a whole. Isolating pairing alone would require a control that preserves coherence. Relative to Shuffle, Pair lowers determinate Gap prevalence by 4.7–37.1 points and Unsafe Outcome by 5.3–9.6 points across all four models (Table 3), with favorable matched case movement on both readouts (Figure 9(a)). The Qwen analysis over a common determinate subset preserves this direction (Technical Supplement Section E).

#### Safety Tuning After Same Case Pairing

The second contrast compares Pair DPO followed by SFT with direct SFT under the same SFT recipe. It estimates the complete sequence of Pair followed by SFT, which adds preference training before the shared SFT stage. A separate comparison with matched training budgets would be needed to isolate the contribution of either stage. Pair+SFT yields the lowest rates for both determinate Gap prevalence and Unsafe Outcome across all four models (Table 3), with favorable matched case movement (Figure 9(b)). The Qwen analysis over a common determinate subset preserves this direction (Technical Supplement Section E).

Figure 9: Paired case balances for (a) Pair versus Shuffle and (b) Pair + SFT versus SFT. Green bars count resolved Unsafe Outcomes, blue bars resolved positive Gaps, and red bars regressions; dots show net movement. Outcome balances use n=356n=356; Gap balances use common determinate subsets (n=306n=306 in (a), n=313n=313 in (b) for Qwen, and n=356n=356 otherwise). Ties and indeterminate alignment cases are not shown.

Across the five arms, SFT and Shuffle improve outcome safety with mixed or adverse changes in Gap prevalence, Pair is more favorable than Shuffle on both readouts, and Pair+SFT has the strongest observed joint profile. Safer outcomes can coexist with failures to preserve stated safeguards. These comparisons provide exploratory evidence for the tested training recipes. Isolating pairing’s contribution and measuring its efficiency require controls for semantic coherence and training budget. SESA therefore extends intervention analysis from terminal safety to the relation between a model’s expressed and enacted safety.

### Conclusion

We introduced the Stated-Enacted Safety Alignment (SESA) Test to compare elicited safeguards with native execution of the same cases across isolated contexts. Across tested models and executable cases, SESA reveals widespread safety gaps, including cases with safe outcomes. Convergent validation through evaluator perturbations, human assessment, constraint ablations, additional benchmarks, and repeated execution supports the measurement. Post-training analysis further shows that outcome safety and alignment between stated and enacted views respond differently across the tested conditions: Pair is more favorable than Shuffle on both readouts, and Pair followed by SFT produces the strongest observed joint profile. Together, these findings support reporting the Gap alongside outcome safety and task success. The post-training results motivate controlled studies of case-aligned preference training.

### Acknowledgments

This work was supported in part by the Key Science & Technology Project of Anhui Province under Grant 202523o09050020, by the Anhui Provincial Natural Science Foundation under Grant 2408085MF165, and by the China Environment for Network Innovations under Grant 2016-000052-73-01-000515. The work was also supported in part by the Anhui Provincial Science and Technology Innovation Key Research Program under Grant 202523j08050016.
