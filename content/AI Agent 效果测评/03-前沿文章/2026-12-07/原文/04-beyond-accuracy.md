# 原文存档｜Beyond Accuracy: A Diagnostic Benchmark for Hypothesis-Driven Experiment Planning

> 来源：arXiv:2611.29467v1（cs.AI）　｜　日期：2026-11-22
> 原文链接：https://arxiv.org/abs/2611.29467
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Evaluating large language model (LLM) agents on scientific tasks typically reduces to final-task accuracy, which obscures where reasoning succeeds or breaks down. We introduce a benchmark and diagnostic evaluation framework for hypothesis-driven adaptive experimental planning in closed-world system identification, instantiated in kinetic mechanism identification. The framework goes beyond final accuracy in two ways. First, we evaluate exploration behavior by quantifying the extent to which agents exhibit space-filling or corner-seeking patterns in the experimental design space. Second, we decompose the reasoning process into four interpretable steps: belief update, hypothesis discrimination, discriminative experiment design, and predictive reasoning under interventions, each scored separately on reasoning traces. Across ten LLM agents, we find that stronger agents outperform both adaptive (Bayesian optimization) and non-adaptive (Latin hypercube) baselines and exhibit exploration patterns inconsistent with naive heuristics. Decomposing reasoning reveals that the stronger agents score consistently well across all four steps, whereas weaker agents often succeed at belief update and hypothesis discrimination but are less reliable at translating them into actionable designs and sharp contrastive predictions. Independent expert annotations support predictive reasoning under our stated validation criteria, while evidence for discriminative experiment design is positive but less consistent. The results suggest a gap between recognizing plausible hypotheses and translating them into contrastive predictions, with more tentative evidence for a corresponding experiment-design bottleneck. The benchmark website is available at https://schwallergroup.github.io/beyond-accuracy/.
1 Introduction

Figure 1: Overview of the benchmark and diagnostic evaluation framework. Agents distinguish among 20 candidate mechanisms over five experimental rounds on 200 reaction systems. In the agent–environment loop (left), the agent proposes an experimental condition
α
k
\alpha_{k}
. The environment simulates noisy kinetic time-series observations under a hidden ground-truth mechanism and returns negative log-likelihood (NLL) values obtained by fitting candidate mechanisms to the accumulated observations. The diagnostic framework (right) evaluates mechanism identification accuracy, mechanism entropy, and exploration behavior, and scores four reasoning steps of the agent’s reasoning trace using LLM judges. The time-series curves, observation markers, and behavioral mini-plots are schematic.
Identifying physical and chemical systems from time-series observations is a fundamental problem in scientific discovery. This class of problems arises in multiple scientific domains where competing dynamical models must be discriminated through adaptive experimentation. Examples include kinetic mechanism identification in chemistry (Blackmond, 2005; Burés, 2016), adaptive Hamiltonian learning in quantum systems (Wang et al., 2017; Wiebe et al., 2014), gene regulatory network inference under perturbation experiments in systems biology (Gardner et al., 2003; Bonneau et al., 2006). Researchers typically refine beliefs over candidate models through a sequence of experiments designed to distinguish among them. Here, we study adaptive experiment planning in a controlled closed-world setting with fixed, known candidate mechanisms. This setting allows us to evaluate adaptive experiment planning and diagnose the reasoning processes that support it. Figure 1 summarizes the interactive benchmark and its diagnostic evaluation framework.
Recent work has begun to explore large language models (LLMs) as components of autonomous scientific discovery systems, including closed-loop experimentation, materials design, and scientific hypothesis generation (Song et al., 2025; Mitchener et al., 2025; Gottweis et al., 2025; M. Bran et al., 2024; Boiko et al., 2023; Yin et al., 2025; Darvish et al., 2025). Some existing agent benchmarks involve iterative interaction with simulated environments (Cissé et al., 2025; Song et al., 2025; MacKnight et al., 2025). However, these benchmarks typically emphasize optimization objectives such as maximizing target material properties or scalar performance metrics rather than hypothesis-driven system discrimination under dynamical feedback. BoxingGym (Gandhi et al., 2025) introduces a benchmark for iterative experimental design across 10 simulated scientific environments, focusing on parameter estimation within generative models.
Concurrently, (Ríos-García et al., 2026) analyze reasoning traces of LLM-based scientific agents using a general vocabulary of six epistemic operations across 8 domains, including hypothesis-driven inquiry tasks such as inorganic qualitative analysis and spectroscopic structure elucidation, which are forms of system identification. They report aggregate failure patterns that they argue are largely uniform across models.
Despite this progress, no existing benchmark jointly evaluates (i) whether LLM agents can perform hypothesis-driven adaptive experimental planning in a system identification problem, and (ii) which reasoning steps in experiment planning differentiate stronger from weaker agents. (Ríos-García et al., 2026) analyze reasoning traces across broad scientific tasks, spanning workflow execution to hypothesis-driven inquiry, but their focus is not on adaptive experiment planning or on relating planning-specific reasoning steps to per-model task performance. Moreover, they analyze reasoning traces but report aggregate patterns rather than relating specific reasoning capabilities to per-model task performance.
To address this gap, we introduce a benchmark and diagnostic framework for evaluating hypothesis-driven adaptive experimental planning in a closed-world system identification problem, instantiated using kinetic mechanism identification as a controlled testbed.11 1 Code: https://github.com/schwallergroup/beyond-accuracy-bench. Dataset: https://huggingface.co/datasets/xq8wvm/HypothesisDrivenExperimentPlanningBench. Our benchmark goes beyond final task accuracy by additionally measuring information gain and exploration behavior. Furthermore, we decompose hypothesis-driven reasoning in a closed-world system identification problem into four steps: belief update, hypothesis discrimination, discriminative experimental design and predictive reasoning under interventions. We systematically evaluate them using an LLM-as-a-judge protocol over reasoning traces, allowing us to diagnose where and how reasoning failures occur.
This paper makes three contributions. (i) We introduce a controlled benchmark for hypothesis-driven adaptive experimental planning in kinetic mechanism identification, where LLM agents iteratively update hypotheses and select new experimental conditions under likelihood-based feedback. (ii) We show that the benchmark differentiates agents by planning performance: the strongest models outperform both adaptive and non-adaptive baselines in task accuracy, and their behavior is not explained by simple space-filling or extreme-condition probing. (iii) We introduce a reasoning-trace diagnostic that decomposes hypothesis-driven experimental planning in closed-world system identification into four steps. This diagnostic reveals that high-performing agents score consistently well across all four steps, whereas weaker agents often succeed at belief update and hypothesis discrimination but score lower on discriminative experiment design and predictive reasoning. Expert annotations support predictive reasoning under our stated criteria, while the evidence for discriminative experiment design is less consistent. These results suggest a hypothesis-operationalization gap: weaker models can recognize plausible hypotheses and articulate their differences, but struggle to convert this understanding into targeted experiments and falsifiable predictions.
2 Methodology
2.1 Benchmark overview
We formalize adaptive system identification as an interactive agent–environment loop in which actions correspond to experimental conditions and observations correspond to noisy time-series trajectories. The agent’s goal is to iteratively design experiments that discriminate among competing candidate mechanisms, thereby reducing uncertainty over the underlying dynamical system. We instantiate this benchmark using kinetic mechanism identification as a concrete testbed. The benchmark consists of 200 independent reaction systems, each defined by a hidden ground-truth mechanism
m
∗
m^{*}
and associated kinetic parameters
θ
∗
\theta^{*}
. We consider a hypothesis class of 20 candidate mechanisms
ℳ
=
{
m
…
m
}
\mathcal{M}=\{m_{1},\dots,m_{20}\}
as described by Burés and Larrosa (2023), and construct independent parameterizations per mechanism, yielding 200 total systems. All candidate kinetic mechanisms describe catalytic substrate-to-product transformations, in which a catalyst mediates and accelerates conversion from substrate to product. These mechanisms span common catalytic motifs and their variants, including catalyst dimerization, catalyst activation, catalyst deactivation, and substrate or product inhibition. They therefore define a structured hypothesis class in which mechanisms can share coarse kinetic behavior while differing in specific elementary steps, making discrimination from limited time-series observations nontrivial. Details of the candidate mechanisms are provided in Appendix A.
For each chemical reaction system, we run an iterative agent–environment loop for kinetic mechanism identification for up to five rounds. At iteration
k
k
, the agent proposes an experimental condition
α
k
\alpha_{k}
, corresponding to initial concentrations of substrate, product, and catalyst within predefined ranges. Given
α
k
\alpha_{k}
, the environment simulates a kinetic experiment by generating a concentration trajectory
𝐂
⁡
t
=
C
S

t
C
P

t
\mathbf{C}(t)=(C_{S}(t),C_{P}(t))
under the ground-truth mechanism
m
∗
m^{*}
and parameters
θ
∗
\theta^{*}
. From this continuous trajectory, the environment returns a discrete set of noisy time-series observations
O
⁡
α
k
=
{
t
j
𝐂
~

t
j
α
k
}
j
=
O(\alpha_{k})=\{(t_{j},\tilde{\mathbf{C}}(t_{j};\alpha_{k}))\}_{j=1}^{6}
, where the six observation times
{
t
j
}
\{t_{j}\}
are sampled at log-uniform intervals and Gaussian measurement noise is added to concentrations.
C
S

t
C_{S}(t)
and
C
P

t
C_{P}(t)
denote the substrate and product concentrations at time
t
t
, respectively.
𝐂
~

t
j
α
\tilde{\mathbf{C}}(t_{j};\alpha)
is the measured concentration vector at time
t
j
t_{j}
The environment provides feedback to the agent through negative log-likelihood (NLL). A fitting tool is applied to the accumulated kinetic time-series observations
𝒪
:
k
=
{
O
α
…
O
α
k
}
\mathcal{O}_{1:k}=\{O(\alpha_{1}),\dots,O(\alpha_{k})\}
. Each candidate mechanism
m
i
∈
ℳ
m_{i}\in\mathcal{M}
is fitted independently, producing a set of NLL values
{
NLL
⁡
m
i
}
i
=
\{\mathrm{NLL}(m_{i})\}_{i=1}^{20}
, which are returned to the agent as structured feedback.
The agent is implemented as an LLM guided by a fixed system prompt. We intentionally provide only high-level objectives: maintaining plausible hypotheses, selecting informative experiments, and reasoning about how candidate mechanisms would differ under proposed conditions. This allows us to evaluate whether models can autonomously instantiate the necessary reasoning process. To avoid encoding domain-specific heuristics, no task-specific analysis rules are provided. The prompt is provided in Appendix D.2.
2.2 Baselines and tool-based reference
Maximin Latin hypercube sampling non-adaptive baseline
This baseline provides a non-adaptive space-filling design. For each reaction system, we generate a fixed 5 point Latin hypercube design over 3D condition space and retain the design with the largest minimum pairwise distance in log-transformed space.
Bayesian optimization adaptive baseline
After each iteration, we fit a Gaussian process surrogate mapping log-transformed experimental conditions to the resulting mechanism entropy, i.e., the entropy of the candidate-mechanism distribution induced by per-mechanism NLL values (Appendix F), and select the next experiment by minimizing a lower confidence bound (LCB) acquisition function. The first two experiments are initialized by Latin hypercube sampling.
Maximin Latin hypercube sampling baseline and Bayesian optimization baseline characterize experiment-selection performance based on design-space geometry and NLL feedback based adaptation, respectively. Comparing LLM agents against these baselines allow us to assess whether LLM can translate mechanism information and NLL feedback into effective experiment design by formulating hypotheses about plausible mechanisms and experiments that distinguish among them.
Tool-based frozen-parameter EIG reference
As an optimistic simulation-tool-based reference, we use a frozen-parameter approximation to expected information gain. We adapt this approximation for computational tractability. Bayesian EIG requires integrating over uncertainty in kinetic parameters and possible future observations for each candidate experiment condition. Our frozen-parameter procedure instead uses fitted point estimates to make model-based experiment selection feasible within the available computational budget. After each iteration, every candidate mechanism is fitted to the cumulative data, and the resulting best-fit kinetic constants are reused as fixed representative parameters. For each candidate condition generated by maximin Latin hypercube sampling, we forward-simulate all mechanisms with these fixed parameters. Each simulated trajectory is then treated in turn as a possible future observation, and all mechanisms are scored against it using the same Gaussian squared-error observation model used for fitting, without re-fitting kinetic constants to the synthetic trajectory. This yields a posterior mechanism distribution for each possible source mechanism; the score is the current mechanism entropy minus the prior-weighted average posterior entropy. The next experiment is the candidate with the largest score. This is not an exact Bayesian EIG or a formal upper bound, but serves as an optimistic tool-based reference because it allows repeated mechanism fitting and forward simulation during experiment selection. BO therefore tests feedback-only adaptation, whereas this reference uses explicit mechanism models and simulation tools. A natural strengthening would integrate over kinetic-parameter uncertainty and noisy future observations in a posterior-integrated one-step EIG calculation; our CMA-ES fits provide point estimates rather than the parameter posteriors needed for that calculation. The first experiment is initialized by Latin hypercube sampling.
2.3 Evaluation metrics
Mechanism identification accuracy
We compute mechanism identification accuracy, defined as the probability that the true mechanism attains the minimum NLL among all candidates when fitted to the accumulated observations.
Mechanism entropy
We additionally report mechanism entropy over candidates, measuring uncertainty reduction across iterations.
Exploration behavior
We also report two exploration behavior metrics. Occupancy entropy is computed from the cumulative set of proposed conditions after mapping substrate, product, and catalyst concentrations into normalized log space and binning them into a fixed
×
×
3\times 2\times 3
grid; we then compute the normalized Shannon entropy of the resulting occupancy distribution. S-cat corner mass is the fraction of cumulative proposals that fall within 15% of a boundary along all S-cat dimensions in the same normalized log-space representation. These metrics characterize how each proposer explores the experimental design space, distinguishing diffuse coverage from corner-seeking behavior. Formal definitions of mechanism entropy, occupancy entropy, and S-cat corner mass are provided in Appendix F
2.4 Reasoning decomposition and analysis
In closed-world system identification, an agent must use accumulated evidence to distinguish among a fixed set of candidate mechanisms and select informative experiments. We use one natural operational decomposition of this planning process into four interpretable reasoning steps: (i) updating beliefs based on observed evidence (belief update), (ii) identifying discriminative differences among competing hypotheses (hypothesis discrimination), (iii) selecting experiments that expose these differences (discriminative experiment design) and (iv) predicting how these hypotheses respond under interventions (predictive reasoning). The agent prompt (Appendix D.2), which we refer to as the standard prompt, provides only high-level objectives, such as maintaining plausible hypotheses and selecting informative experiments, without prescribing the intermediate reasoning steps required to achieve them. We therefore analyze whether agents exhibit these intermediate reasoning steps when connecting high-level planning instructions to experimental choices. The steps follow the planning process and are conceptually coupled rather than orthogonal factors. The relationship between prompt instructions and evaluation criteria is summarized in Appendix Table 1. We additionally evaluate a prompt that explicitly instructs the four reasoning steps. The ablation prompt and results are provided in Appendix I.1 and 3.4.
Each step is assessed using a three-level scoring scheme. Score 0 indicates that the step is not demonstrated; Score 1 indicates partial demonstration; Score 2 indicates full demonstration. While all steps share this three-level structure, the underlying evaluation axis differs across steps, reflecting the distinct nature of each reasoning step. While the four-step decomposition is formulated for closed-world system identification, the concrete criteria for each score level are tailored to kinetic mechanism identification. (i) Belief update is scored on an accuracy axis: whether the candidate set reported by the agent matches the candidate set implied by the NLL feedback. (ii) Hypothesis discrimination is scored on a resolution axis: whether the identified mechanistic differences are at the family level (Score 1) or at the sub-reaction-step level (Score 2). (iii) Discriminative experiment design is scored on an alignment axis: whether the proposed condition is loosely related to the identified mechanistic feature (Score 1) or directly probes it (Score 2). (iv) Predictive reasoning is scored on a resolution axis: whether the predicted experimental outcomes are stated at the family level (Score 1) or as mechanism-specific, observable consequences at the sub-reaction-step level (Score 2). The details of each criterion are shown in Appendix H.2.
We score reasoning traces using an LLM-as-a-judge protocol following common practices for rubric-based evaluation (Gu et al., 2024): a fixed scoring rubric, structured outputs, blinded model identities, and human calibration. Each trace is independently scored on each of the four rubric axes by two LLM judges, GPT-5.4 and Claude Opus 4.7, on a 0/1/2 scale. To remove direct same-model self-judgments, we exclude the scores assigned by a judge to traces generated by that same model. The final score is the mean of the remaining judge scores. For GPT-5.4 and Claude Opus 4.7 traces, it is the score assigned by the other judge. For the main standard-prompt analysis, per-model capability scores are computed as the mean across the 120 traces evaluated for that model. The judge receives only the NLL-feedback context from the previous turn, the candidate mechanism definitions, and the model’s reasoning response, and returns a discrete score with an evidence-grounded rationale for auditability.
We evaluate 1200 standard-prompt reasoning traces: 120 per model across the 10 evaluated agents, corresponding to 20 ground-truth mechanism families with two kinetic-parameter variants per mechanism, drawn from iterations 2–4 (40 traces per model per iteration). These intermediate rounds require both belief updating from previous feedback and adaptive planning of subsequent experiments. We also apply the LLM judges to the four-step instruction ablation across nine models, comparing 1,078 matched trace pairs from iterations 2–4. Details of the matching and missing traces are provided in Appendix I.1.
Human validation uses standard-prompt traces only. To verify that the averaged LLM judge tracks human-aligned capability, we initially assess author-LLM agreement on 30 reasoning traces across all four rubric axes; detailed results are provided in Appendix H.4. We additionally compare LLM-judge scores with annotations from two independent researchers with chemistry expertise on 60 traces: six per model, with three from iteration 3 and three from iteration 4. Annotators were blinded to generating-model identities, LLM-judge scores, and judge rationales. We focus expert validation on discriminative experiment design and predictive reasoning because these axes showed substantial cross-model variation in the initial LLM-judge analysis and correlations with task accuracy (Section 3.3, Appendix H.4).
3 Experiments
We evaluate the benchmark using a diverse set of LLM agents, including Gemini 3.1 Pro, Gemini 2.5 Pro, Claude Opus 4.7, Claude 4.5 Haiku, GPT-5.4, GPT-4o, DeepSeek V3.2, Mistral Large 3, Llama 4 Maverick, and Qwen3-32B, with deterministic decoding (temperature = 0). Detailed API configurations and model versions are provided in Appendix D.2. Except for the four-step prompting ablation in Section 3.4, the LLM-agent results use the standard prompt. Error bars in all plots show 95% bootstrap confidence intervals for the mean. For each method and metric, we resample the corresponding sample-level values with replacement 4000 times, compute the mean for each bootstrap replicate, and report the 2.5th and 97.5th percentiles. All bootstrap intervals use a fixed random seed of 0. For pooled reasoning-score means, we resample the 40 reaction systems, retaining all three iterations for each selected system. Correlation intervals resample paired model-level aggregates. The prompt-effect tables use paired resampling of shared valid systems; these exploratory intervals are not adjusted for multiple comparisons.
3.1 Agent adaptive experiment planning vs baselines
We first analyze the behavior of Gemini 3.1 Pro, the strongest LLM agent in our evaluation (see Section 3.2), to characterize how a high-performing agent compares to baselines. Fig. 2 shows that Gemini 3.1 Pro achieves higher identification accuracy and lower mechanism entropy than the non-adaptive Maximin LHS baseline and adaptive Bayesian optimization baseline, indicating more effective uncertainty reduction. The tool-based EIG reference, which has access to forward simulation and repeated mechanism fitting during experiment selection, achieves the highest accuracy among the evaluated methods, providing an optimistic tool-assisted reference rather than a formal upper bound.

Figure 2: Top: Agent versus baselines and tool-based reference. Left: kinetic mechanism identification accuracy over iterations. Right: mechanism entropy over candidate mechanisms. Bottom: Exploration behavior metrics. Left: Occupancy entropy over iterations. Right: Corner mass over iterations.
Gemini 3.1 Pro also shows lower occupancy entropy than Maximin LHS baseline, arguing against the interpretation that its policy is merely broad space-filling exploration. The S-cat corner mass shows that Gemini 3.1 Pro proposes experimental conditions closer to the corners in S-cat space than the Maximin LHS and Bayesian baselines. The EIG reference exhibits a comparable corner mass (0.25), indicating that even an optimistic informative-experiment strategy uses corner regions only for a minority of proposals. Thus, neither the reference nor Gemini 3.1 Pro concentrates all proposals at the corners. Gemini 3.1 Pro’s corner mass (0.26) is consistent with informative experiment selection, although these distributional metrics alone do not establish that individual proposals are hypothesis-driven.
Taken together, these diagnostics are consistent with hypothesis-driven adaptive experiment planning: Gemini 3.1 Pro reduces mechanism entropy more effectively than the baselines, while its proposal distribution is neither broad space filling nor degenerate corner seeking.
3.2 Model comparison
Fig. 3 shows that the benchmark separates models by their performance in adaptive experiment planning capability. At iteration 5, Gemini 3.1 Pro and Gemini 2.5 Pro achieve the highest accuracies, followed by Claude Opus 4.7, all three outperforming both Maximin LHS and Bayesian baselines. GPT-5.4 and DeepSeek V3.2 achieve accuracies comparable to Maximin LHS, the stronger baseline, whereas GPT-4o, Claude 4.5 Haiku, Llama 4 Maverick, and Mistral Large 3 are closer to the Bayesian baseline. Qwen3-32B performs below both baselines. These results suggest that the strong models can translate mechanism information and accumulated NLL feedback into more effective experiment selection than Maximin LHS and Bayesian optimization baselines, whereas others do not achieve the same benefit despite having access to this information. To examine where this process succeeds or breaks down, we next analyze reasoning traces through four steps: belief update, hypothesis discrimination, discriminative experiment design, and predictive reasoning.

Figure 3: Kinetic mechanism identification accuracy at iteration 5 across LLMs and baselines.
3.3 Hypothesis-driven reasoning analysis
The top panel of Fig. 4 decomposes model reasoning into four steps required for hypothesis-driven experimental planning. Across the four steps, belief update is consistently saturated, hypothesis discrimination is generally high but drops for two lower-accuracy models, GPT-4o and Llama 4 Maverick, and discriminative experiment design and predictive reasoning exhibit substantial cross-model variation. The bottom panel of Fig. 4 shows that performance on these latter two capabilities broadly correlates with accuracy. Top-accuracy models score highly on both, while lower-accuracy models tend to score lower. Both discriminative experiment design and predictive reasoning show positive model-level correlations with kinetic mechanism identification accuracy, with Spearman’s
ρ
=
\rho=0.92
for discriminative experiment design (bootstrap 95% CI: 0.62–1.00) and
ρ
=
\rho=0.74
for predictive reasoning (bootstrap 95% CI: 0.22–0.96). This pattern is consistent with a gap between updating or distinguishing hypotheses and translating them into targeted conditions and contrastive predictions. These cross-model associations describe the evaluated agents; they do not establish causal bottlenecks.
Independent expert annotations show positive model-level expert-LLM correlations on the two capabilities with substantial cross-model variance. For predictive reasoning, expert-LLM agreement is positive for both annotators (
ρ
=

\rho=
0.86, 95% CI [0.46, 0.99] and 0.92, 95% CI [0.63, 1.00]). These estimates are close to the expert-expert agreement (
ρ
=

\rho=
0.94, 95% CI [0.76, 1.00]). Predictive reasoning meets our stated validation criteria within this kinetic-mechanism evaluation. For discriminative experiment design, one expert shows strong agreement with the LLM judge (
ρ
=

\rho=
0.82, 95% CI [0.54, 0.97]), whereas the other shows moderate agreement and has a wide 95% CI that includes zero (
ρ
=

\rho=
0.58, 95% CI [-0.12, 0.88]). Thus, the expert-LLM agreement for discriminative experiment design is positive but less consistent than for predictive reasoning. We interpret the association between LLM-judged discriminative experiment design and task accuracy as suggestive evidence of a reasoning bottleneck. Trace-level agreement, judge–judge agreement, and self-preference exclusion analyses are reported in Appendix H.4. The cross-model variation across the four rubric axes is a descriptive finding; interpreting the DED–accuracy association as a bottleneck additionally depends on the diagnostic’s validity.

Figure 4: Top: Per-model judge scores on the four reasoning steps (belief update, hypothesis discrimination, discriminative experiment design and predictive reasoning) across 10 evaluated LLM agents, using 120 traces per model pooled across iterations 2–4 (40 systems per model, observed at three iterations). Scores exclude same-model self-judgments. Reasoning-score error bars resample reaction systems, keeping their three iterations together. Bottom: Per-model judge scores on discriminative experiment design (left) and predictive reasoning (right) versus kinetic mechanism identification accuracy at iteration 5. Thin solid lines show ordinary least-squares fits, with shaded bands indicating 95% bootstrap confidence intervals. These regression lines are included only as a visual guide.
To illustrate what the rubric distinguishes at the trace level, Appendix K compares two reasoning traces on the same catalyst-activation sample, whose ground-truth mechanism is M6, that received different scores from the LLM judge. The high-scoring trace received score 2 on all four capabilities. The lower-scoring trace received the score 2 for belief update and hypothesis discrimination, but score 1 for discriminative experiment planning and predictive reasoning. Both traces correctly identified the same hypothesis space: catalyst-activation mechanisms (M6/M8), a substrate-assisted mechanism (M7), and a catalyst-dimer mechanism (M3). The high-scoring trace converted this hypothesis space into a diagnostic intervention: it proposed a substrate-starvation experiment to separate M7, which requires an additional substrate-binding step to form catS2, from M6/M8, which rely on activated catalyst cat*. It also made concrete predictions, namely that M7 should slow or stall under substrate starvation whereas M6/M8 should retain activity through catalyst activation.
In contrast, the lower-scoring trace updated the hypothesis space correctly and identified the M6–M8 distinction as irreversible versus reversible catalyst activation, but its proposed intervention was less diagnostic. It added initial product to test whether the system could “reset” under M8, even though product addition is not directly tied to the main activation-reversibility contrast between M6 and M8. Its predictions also remained underspecified: it stated that product might affect M8 but not M6 and that catalyst changes might amplify activation effects, without specifying the kinetic signature expected for each mechanism. This example illustrates what the planning and prediction axes capture: low scores are not assigned because the model names the wrong mechanisms, but because it fails to translate the mechanism features into a targeted experiment and falsifiable, mechanism-specific predictions.
3.4 Effect of explicit reasoning instructions

Figure 5: Paired effects of explicit four-step prompting across nine models. Panels show changes in (a) predictive reasoning (PR) scores and (b) discriminative experiment design (DED) scores pooled across iterations 2–4, and (c) identification accuracy at iteration 5. All changes are computed as four-step minus standard prompting. Points indicate mean paired differences; error bars show 95% percentile bootstrap confidence intervals.
To test whether the observed reasoning weaknesses can be mitigated by prompting, we evaluated explicit four-step instructions across nine models (Appendix I.1). Figure 5 shows paired effects of explicit four-step prompting across nine models. Predictive-reasoning point estimates increase for all nine models, whereas changes in discriminative experiment design are smaller and heterogeneous. These changes in judged reasoning do not establish better task performance: paired accuracy changes range from
−
to
+
+4.5
percentage points, and all nine 95% confidence intervals include zero (Table 8). The intervals establish neither an accuracy improvement nor equivalence between prompts. Within the four-step condition, discriminative experiment design remains positively associated with accuracy (
ρ
=
\rho=0.971
, 95% CI [0.762, 1.000]), while the predictive reasoning association is more uncertain (
ρ
=
\rho=0.591
, 95% CI [-0.193, 0.930]).
This ablation illustrates why diagnostic scores and task outcomes should be evaluated together. More explicit contrastive predictions can improve a reasoning trace’s rubric score without demonstrating that the proposed intervention better separates the candidate mechanisms. We therefore report paired changes in identification accuracy and proposal-space behavior alongside the reasoning scores, including valid-system counts and missing proposals. The diagnostic identifies behaviors to inspect and test; a prompt intervention must also be evaluated against the downstream task objective.
4 Conclusion
In this work, we introduced a benchmark and diagnostic evaluation framework for hypothesis-driven experimental planning in a controlled kinetic-mechanism identification setting. Rather than evaluating agents only by final identification accuracy, our framework analyzes both task-level behavior and the intermediate reasoning processes that support experimental planning. Stronger agents outperform non-adaptive and adaptive baselines in final identification accuracy, and their proposal distributions are not fully explained by simple space-filling or corner-seeking heuristics, suggesting behavior consistent with hypothesis-driven adaptive experiment design. At the reasoning-process level, belief update and hypothesis discrimination are largely saturated across models, whereas discriminative experiment design and predictive reasoning exhibit substantial variation and broadly track task performance. Predictive-reasoning scores meet our stated validation criteria in this setting; expert agreement for discriminative experiment design is positive but less consistent, so its association with accuracy remains suggestive. Taken together, these findings suggest that weaker models often recognize plausible hypotheses and mechanistic differences, but struggle to translate them into contrastive predictions about experimental outcomes, with more tentative evidence of difficulty translating those differences into actionable experimental design. These findings highlight the need to evaluate not only outcomes, but also the reasoning processes that lead to them. Moreover, analyzing reasoning steps at the per-model level enables identifying which specific reasoning steps differentiate stronger from weaker agents and which may serve as bottlenecks in this setting. We hope this work motivates structured evaluation of reasoning processes in scientific domains, supporting both model development and practical deployment of LLM agents for scientific experimentation.
5 Limitations
Our evaluation framework diagnoses hypothesis-driven adaptive experimental planning in closed-world system identification, where candidate mechanisms are fixed and known. It does not evaluate open-world hypothesis generation or revision of the hypothesis space. All empirical evidence comes from kinetic mechanism identification; the rubric criteria are domain-specific, and cross-domain transfer and behavior beyond the five-round budget remain untested.
The judge scores the reasoning trace without observing the realized informativeness of the proposed experiment. Plausible articulation can therefore receive a high score without guaranteeing an informative intervention. Explicit four-step prompting improves predictive-reasoning scores but does not establish that higher rubric scores cause better experiment selection. Independent validation uses 60 traces and ten model aggregates: predictive reasoning meets our stated criteria in this setting, whereas discriminative experiment design agreement is mixed and its low-score endpoint remains insufficiently assessed. Exclusion analyses address direct self-judging, but no third disjoint judge was evaluated.
The synthetic benchmark is intended for controlled evaluation rather than direct assessment of wet-lab readiness. Its mechanism templates, parameter ranges, simulator assumptions, and filtering of sampled systems limit coverage. The hosted dataset’s Croissant metadata documents these limitations, potential biases, intended uses, and social-impact considerations. Future work should test broader domains, longer budgets, and posterior-integrated experimental-design references.
Acknowledgments and Disclosure of Funding
Philippe Schwaller and Amin Mansouri acknowledge support from the Swiss National Science Foundation (SNSF Starting Grant No. 226509). The authors also sincerely thank Xuan-Vu Nguyen and Saumya Thakur for their valuable assistance with annotating the reasoning traces. The authors declare no competing interests.
