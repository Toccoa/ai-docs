# 原文存档｜On Randomness in Agentic Evals

> 来源：arXiv:2602.07150v3（cs.AI）　｜　日期：2026-02-06
> 原文链接：https://arxiv.org/abs/2602.07150
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Agentic systems are evaluated on benchmarks where agents interact with environments to solve tasks. Most papers report a pass@1 score computed from a single run per task, assuming this gives a reliable performance estimate. We test this assumption by collecting 60,000 agentic trajectories on SWE-Bench-Verified, spanning three models and two scaffolds. We find substantial variance: single-run pass@1 estimates vary by 2.2 to 6.0 percentage points depending on which run is selected, with standard deviations exceeding 1.5 percentage points even at temperature 0. This variance has critical implications: reported improvements of 2–3 percentage points may reflect evaluation noise rather than genuine algorithmic progress. Through token-level analysis, we show that trajectories diverge early, often within the first few percent of tokens, and that these small differences cascade into different solution strategies. To enable reliable evaluation of agentic systems, we recommend three concrete practices: (1) estimate pass@1 from multiple independent runs per task, especially when measuring small improvements, (2) use statistical power analysis to determine the number of runs needed to detect expected effect sizes, and (3) consider metrics like pass@k (optimistic bound) and passˆk (pessimistic bound) with
k
>
k>1
to better characterize the full performance envelope. While these practices increase evaluation cost, they are essential for distinguishing genuine scientific progress from statistical noise.

Inference   Analysis   Data
1 Introduction
Agentic systems that use tools and interact with environments are becoming increasingly capable. Measuring their performance reliably is essential: evaluation scores guide critical decisions about which models to deploy, whether algorithmic changes provide genuine improvements, and leaderboards are commonly used to quantify how much progress the field is making (Kwa et al., 2025). These decisions have substantial engineering and business consequences. A reported 3% improvement might justify adopting a new model, investing in a particular research direction, or making deployment decisions affecting millions of users. But how reliable are the evaluation scores we use to make these decisions?
Today, most agentic evals follow the approach established for code generation (Kulal et al., 2019; Chen, 2021). Agents are tested on benchmark tasks like SWE-Bench-Verified (Jimenez et al., ) and scored using pass@1 – the probability that a task is solved in a single attempt. Despite the name suggesting a statistical estimator, in practice, most researchers run the agent exactly once per task and report the fraction that succeeded. This single-run approach has become standard practice across research papers, model releases, and community leaderboards (Yang et al., 2024).
However, single-run evaluation is methodologically unsound for several reasons. First, estimating pass@1 from a single binary outcome per task provides a high-variance estimate of the true success probability. Second, sampling with temperature

>
>0
introduces stochasticity that can produce different outcomes across runs of the same agent on the same task. Third, beyond sampling, environment interactions might introduce further non-determinism through tool execution or timing effects.
In this paper, we quantify how randomness affects agentic evals. We conduct ten independent runs (instead of the standard single run) of six agent configurations on SWE-Bench-Verified, systematically varying models and scaffolds. In total, we collect 60,000 agent trajectories, generating over 25.58B tokens and 1.88M tool calls, and systematically analyze their outcomes, performance distributions and divergence points. We demonstrate substantial randomness in evaluation outcomes: single-run pass@1 estimates vary by 2.2 to 6.0 percentage points depending on which run is observed, with standard deviations exceeding 1.5 percentage points even at temperature 0. This variance persists across all configurations, including theoretically deterministic settings (temperature 0), where non-determinism from inference engines and environments still clearly produces measurable variance. Through token-level trajectory analysis, we find that runs diverge early, often within the first few percent of tokens, and these initial differences cascade into fundamentally different solution strategies through the autoregressive conditioning mechanism of agentic loops. Using pass@k (the probability that at least one of
k
k
attempts succeeds) (Chen, 2021) and passˆk (the probability that all
k
k
attempts succeed) (Yao et al., 2025), we find gaps up to 24.9 percentage points between best-case and worst-case performance, revealing how much success depends on stochastic exploration rather than deterministic problem-solving capability.
These findings have critical implications for interpreting progress in agentic AI. Many papers claim small improvements based on single-run pass@1 scores; our results demonstrate that differences of this magnitude often fall within the natural variance of the evaluation process itself. A reported one-run improvement from, say, 31% to 33% could reflect sampling a favorable run from the same underlying distribution rather than genuine algorithmic progress. To enable sound evaluation of agentic systems, we recommend three concrete practices: (1) estimate pass@1 from multiple independent runs per task, especially when measuring small improvements, (2) using statistical power analysis to determine how many runs to do, and (3) consider multiple metrics like pass@k (optimistic bound) and passˆk (pessimistic bound) with
k
>
k>1
to characterize the full performance envelope.
To summarize, our contributions are: (1) a large-scale empirical study quantifying variance in agentic evals across three models, two scaffolds, and two temperature settings (60,000 trajectories total, 25.58B tokens, 1.88M tool calls); (2) token-level divergence analysis revealing when and how agent trajectories split into different solution strategies; (3) characterization of performance bounds using pass@k and passˆk metrics, demonstrating gaps up to 24.9 percentage points between optimistic and pessimistic scenarios; and (4) concrete, actionable recommendations for reliable evaluation practices that enable sound scientific progress in agentic AI.
2 Characterizing Randomness in Agentic Evals
Our goal is to characterize the randomness happening in evals or agentic systems, and understand its sources. This is essential for interpreting reported scores on leaderboards: total randomness would mean that rankings are unsound and insignificant for decision making. We design and perform systematic experiments where we run several agents (i.e., model-scaffold pairs) ten times each and analyze the distribution of outcomes and the agentic trajectories. We perform these experiments with both theoretically deterministic sampling (temperature=0.0), as well as with the sampling hyper-parameters suggested by the authors of each model, which is the temperature typically used in leaderboards.
2.1 Experimental Setup
We consider agentic coding as the domain of choice for our experiments, as it is one of the most popular and active domains for agentic research. Agentic coding tasks are often highlighted in model cards and used to make claims about trends in AI development (Kwa et al., 2025). Particularly, we focus on the software engineering issue resolution tasks from the SWE-Bench-Verified benchmark (Jimenez et al., ). This is the most widely used benchmark for agentic coding, and is massively used in model cards and research papers. In SWE-Bench-Verified, the agents are tasked with resolving a GitHub issue and their success is validated through automated unit tests.
We exhaustively evaluate six different agents, where an agent is defined as a model-scaffold pairs. We consider the following models:
•	• Qwen/Qwen3-32B Yang et al. (2025) is a medium sized model commonly used by researchers in agentic coding experiments with, at the time of writing, over 1.2M downloads over 300 fine-tuned versions available on Hugging Face. This model is a common model used for research on agentic models (Luo et al., ; Tang et al., 2025; Cao et al., 2025; Qian et al., 2025).

•	• agentica-org/DeepSWE-preview Luo et al. () is a fine-tuned variant of Qwen/Qwen3-32B specifically for agentic coding. For us, this model is meant to represent fine-tuned models for agentic coding.

•	• mistralai/Devstral-2-123B-Instruct-2512 (Rastogi et al., 2025) is a large open-weights model specifically fine-tuned for agentic coding, achieving state-of-the-art performance amongst open-weights models on SWE-Bench-Verified. It enables us to give perspective on the DeepSWE-preview results, both models being fine-tuned for agentic coding.

And the following scaffolds:
•	• nano-agent is our own minimal scaffold for agentic coding experiments, providing a simple yet functional environment for agent-task interaction. We use it because it is guaranteed to not have been used in the training of any models we evaluate, allowing us to reason about scaffold independence with guarantees.

•	• R2E-Gym is a code agent scaffold proposed by Jain et al. and used during the training of DeepSWE-preview. This scaffold is more feature-rich than nano-agent and allows us to inspect the effect of evaluating a model on its specific training scaffold.

Our selection of models and scaffolds is designed to mitigate potential implementation-specific artifacts that could confound our variance measurements. Specifically, we introduce diversity across two dimensions: (1) scaffold implementation, using both our own nano-agent and the independently developed R2E-Gym, and (2) model deployment infrastructure, where Qwen3-32B and DeepSWE-preview are deployed locally with vLLM while Devstral-2 is accessed through Mistral’s hosted API. This orthogonal variation ensures that observed variance patterns are not artifacts of bugs or idiosyncrasies in any single implementation, but generalize well.
Both scaffolds use append-only conversation contexts without any context truncation, compaction, or summarization strategies. This property is important for our trajectory divergence analysis and token accounting methodology (see Section 2.3), as these measurements assume the complete conversation history is preserved throughout the interaction. Studying the randomness induced by compaction is left to future work.
2.2 Agent Trajectories
To understand the mechanisms underlying randomness in evals, we need to analyze agent trajectories at the token level. We formalize the concepts of trajectories and token usage below. These definitions apply to scaffolds with append-only conversation contexts.
An agentic run consists of
K
K
interaction steps. At each step
k
k
, the model receives a context
C
k
C_{k}
containing all prior messages and generates a response
G
k
G_{k}
(which may include reasoning tokens, text, and tool calls). The environment then provides a response
R
k
R_{k}
(e.g., tool execution results).
Trajectory. We define the trajectory
τ
j
\tau_{j}
for run
j
j
as the complete linearized sequence of all messages in chronological order, including both model-generated tokens and environment-generated tokens (tool responses):

τ
j
=
C
⊕
G
⊕
R
⊕
G
⊕
R
⊕
⋯
⊕
G
K
⊕
R
K
\tau_{j}=C_{1}\oplus G_{1}\oplus R_{1}\oplus G_{2}\oplus R_{2}\oplus\cdots\oplus G_{K}\oplus R_{K}

where
⊕
\oplus
denotes concatenation and
C
C_{1}
includes the initial system and user prompt. The trajectory includes both model-generated tokens and environment-generated tokens, as both influence subsequent model behavior through autoregressive conditioning.
2.3 Metrics
We employ several complementary metrics to characterize agent performance, each capturing different aspects of agent behavior. We consider a benchmark with
N
N
tasks and
m
m
independent evaluation runs on each task (in our case,
N
=
N=500
and
m
=
m=10
). Let
c
i
c_{i}
denote the number of successful attempts for task
i
i
across all
m
m
runs.
Single-run resolution rate: Let
r
j
r_{j}
denote the resolution rate from run
j
j
, computed as the fraction of tasks solved in that run:

r

j
=
|
{
i
:
task

i

solved in run

j
}
|
N
r_{j}=\frac{|\{i:\text{task }i\text{ solved in run }j\}|}{N}

When we perform
m
m
independent runs, we obtain
m
m
different values
r
r
…
r
m
r_{1},r_{2},\ldots,r_{m}
. The mean
r
¯
=
m

∑
j
=
m
r
j
\overline{r}=\frac{1}{m}\sum_{j=1}^{m}r_{j}
and standard deviation of these values quantify the expected performance and run-to-run variability. In Table 1, we report these statistics to characterize the distribution of outcomes across runs.
pass@k and passˆk: With multiple evaluation runs on each task, we can compute two complementary metrics to characterize agent capabilities. The pass@k metric (Chen, 2021) estimates the probability that at least one of
k
k
randomly selected attempts succeeds. The passˆk metric (Yao et al., 2025) estimates the probability that all
k
k
attempts succeed:

pass

@

k
=
N

∑
i
=
N
[
−
m
−
c
i
k
m
k
]

and

pass
∧

k
=
N

∑
i
=
N
[
c
i
k
m
k
]
\text{pass}@k=\frac{1}{N}\sum_{i=1}^{N}\left[1-\frac{\binom{m-c_{i}}{k}}{\binom{m}{k}}\right]\quad\text{and}\quad\text{pass}^{\wedge}k=\frac{1}{N}\sum_{i=1}^{N}\left[\frac{\binom{c_{i}}{k}}{\binom{m}{k}}\right]

where
a
b
\binom{a}{b}
denotes the binomial coefficient.
The pass@k metric answers: “If we randomly select
k
k
of our
m
m
attempts for each task, what fraction of tasks would be solved at least once?” For
k
=
k=1
, this estimator reduces to
N

∑
i
=
N
c
i
m
=
r
¯
\frac{1}{N}\sum_{i=1}^{N}\frac{c_{i}}{m}=\overline{r}
, which is exactly the mean of single-run resolution rates. Thus,
pass@1
=
r
¯
\texttt{pass@1}=\overline{r}
represents the pooled estimate of first-attempt success probability across multiple runs. For
k
>
k>1
, the pass@k estimator properly accounts for the combinatorics of sampling and differs from simply averaging empirical success rates. It also represents an optimistic bound of model capabilities. Complementarily, passˆk measures consistency and robustness, also representing a pessimistic bound of model capabilities. A high passˆk indicates that the agent reliably solves tasks across multiple attempts, while a low passˆk relative to pass@k suggests success depends heavily on stochastic exploration.
In many related works: 1) pass@1 is reported as the only metric; 2) too often based on a single run; 3) too rarely, the number of runs used to estimate it is reported.
First token divergence (
τ
div
\tau_{\text{div}}
): To understand when and how agent runs diverge, we measure the first position at which two trajectories differ. Using the trajectory formalism from Section 2.2, for two runs
i
i
and
j
j
on the same task with tokenized trajectories
τ
i
=
[
t
i
t
i
…
]
\tau_{i}=[t_{1}^{i},t_{2}^{i},\ldots]
and
τ
j
=
[
t
j
t
j
…
]
\tau_{j}=[t_{1}^{j},t_{2}^{j},\ldots]
, we define:

τ
div

i
j
=
min
⁡
{
k
:
t
k
i
≠
t
k
j
}
\tau_{\text{div}}(i,j)=\min\{k:t_{k}^{i}\neq t_{k}^{j}\}

This metric captures when trajectories begin to explore different solution paths, which is critical for understanding variance propagation in agentic evals.
2.4 Experimental Results
Our experiment yields 60,000 agent trajectories in total, from 120 experimental runs (6 configurations
×
\times
10 runs each
×
\times
2 scaffolds). These runs consumed 25.58B tokens, generating 1.88M tool calls. In this section, we quantify the randomness in evaluation outcomes, as well as try to understand the mechanisms behind it.
2.4.1 Quantifying Randomness in Evaluation Outcomes
Table 1: Resolution rates across 10 independent evals on SWE-Bench-Verified. Each row shows statistics of
r
j
r_{j}
(single-run resolution rates) computed over 10 separate runs with identical configuration. Mean values (
r
¯
\overline{r}
) are equivalent to pass@1 estimated by pooling all runs (see Section 2.3), while standard deviation quantifies run-to-run variability. The substantial ranges (min to max) demonstrate the presence of randomness in evaluation outcomes, even with identical settings and temperature 0.
Model
Temp
nano-agent
r2e-gym
r
¯
±
\overline{r}\pm
Std
Min
Max
r
¯
±
\overline{r}\pm
Std
Min
Max
Qwen3-32B
±
16.4\%\pm 0.7\%
±
23.9\%\pm 1.4\%
DeepSWE-preview
±
31.4\%\pm 1.0\%
±
34.4\%\pm 1.5\%
Devstral-2
±
63.5\%\pm 1.1\%
±
34.9\%\pm 1.5\%
Qwen3-32B
±
16.4\%\pm 1.2\%
±
22.3\%\pm 1.8\%
DeepSWE-preview
±
20.4\%\pm 1.0\%
±
19.2\%\pm 1.5\%
Devstral-2
±
63.8\%\pm 1.6\%
±
35.4\%\pm 1.7\%
Table 1 presents the single-run resolution rates
r
j
r_{j}
(percentage of tasks successfully resolved) for each model-scaffold-temperature combination, aggregated across 10 independent evals per agent under test. We report the mean (
r
¯
=
pass@1
\overline{r}=\texttt{pass@1}
), standard deviation, minimum, and maximum values to characterize the distribution of outcomes. Across all conditions, we observe substantial run-to-run variability. For example, DeepSWE-preview on nano-agent with temperature 1.0 achieves
r
¯
=
±
\overline{r}=31.4\pm 1.0\%
(pass@1), with individual runs ranging from 28.8% to 32.4% (a 3.6 percentage point spread. Similarly, Qwen3-32B on R2E-Gym with temperature 0.6 shows a mean of
±
23.9\pm 1.4\%
, ranging from 21.4% to 26.4% (a 5.0 percentage point spread). Across all twelve configurations in the table, the ranges span 2.2 to 6.0 percentage points, representing substantial variability where a single run could report performance anywhere within this window. This variability is significant enough that improvements measured with a single run might be purely due to randomness in the evaluation process rather than a genuine improvement.
“Deterministic” sampling. In theory, evals can be run deterministically with temperature 0. In practice, determinism is not achievable (Yuan et al., 2025; He & Lab, 2025): modern LLM inference engines introduce various sources of non-determinism including floating-point precision, parallelization, hardware-specific optimizations, and batching strategies. We study the extent of the problem at temperature 0 (bottom half of the table). Clearly, this variance persists even with theoretically deterministic sampling (temperature 0.0). For instance, DeepSWE-preview on nano-agent (temp zero) achieves
±
20.4\pm 1.0\%
(range: 18.2%–21.4%), and Qwen3-32B on R2E-Gym achieves
±
22.3\pm 1.8\%
(range: 19.8%–25.2%). Counter-intuitively, the variance never decreases and sometimes increases with temperature zero (eg 0.7% variance for Qwen3-32B x nano-agent at temperature 0.6 to 1.2% variance at temperature 0). To sum up, temperature 0 does not result in determinism.
Statistical significance of temperature effects. The impact of temperature on performance varies significantly across models, highlighting the importance of statistical testing rather than relying solely on single-runs or mean differences. For DeepSWE-preview, temperature 1.0 achieves 31.4%
±
\pm
1.0% on nano-agent versus 20.4%
±
\pm
1.0% at temperature 0.0 (11.0 percentage point difference). Given the standard deviations, this difference is statistically significant, indicating that stochastic exploration genuinely improves the problem-solving capability of this model. In contrast, Devstral-2 shows no statistically significant difference: on nano-agent, temperature 0.2 achieves 63.5%
±
\pm
1.1% versus 63.8%
±
\pm
1.6% at temperature 0.0. Despite the slightly higher mean at temperature 0.0, the 0.3 percentage point difference is well within the noise given the large standard deviations (1.1% and 1.6%). These examples demonstrate that statistical testing is essential to distinguish genuine effects from random variation, as we further develop in Section 3.2 and Appendix A.
Implications. Our results demonstrate substantial randomness in agentic evaluation outcomes, even under identical configurations. The practical implications are significant: single-run scores in technical reports and articles can be misleading without statistical bounds. Consider evaluating whether a model improves performance. Observing a 3 percentage point increase on a single run could be purely due to randomness in the evaluation process rather than a genuine improvement. This affects how we interpret progress in the field: a newly released model claiming a 2-3 point improvement over its predecessor might simply be reporting a favorable outcome from the same underlying distribution. To enable sound decision-making, for research, development, or deployment, evaluation results should be reported with variance estimates over multiple runs rather than point estimates from single runs.
2.4.2 What do pass@1, pass@k, and passˆk reveal about agent randomness?

Figure 1: Performance bounds revealed by pass@k and passˆk for DeepSWE-preview on r2e-gym and Devstral-2 on nano-agent. The vertical distance between curves quantifies how much performance depends on random choices. DeepSWE-preview exhibits wider gaps (high sensitivity to randomness), while Devstral-2 shows narrower gaps (more consistent solutions), though both demonstrate substantial dependence on stochastic exploration as
k
k
increases.
Randomness in agentic trajectories has a good aspect: it can be leveraged to increase performance via retrying. We now examine the extremes. What is the best performance we could achieve if we exploit this randomness via retries? What is the worst performance we can expect when randomness is maximally unfavorable?
We analyze three metrics that capture different aspects of this question, see Section 2.3. A large (pass@k - pass@1) gap indicates the agent has the potential to solve many tasks, but needs multiple attempts to find the right path. A large (pass@1 - passˆk) gap indicates the agent’s success is highly sensitive to which random choices are made and might not be able to reliably produce consistent solutions. Together, these metrics bound the agent’s capabilities.
Figure 1 shows those three metrics for two modelxscafoold pairs. It reveals substantial gaps between these bounds, exposing how much agent performance depends on randomness. For DeepSWE-preview on r2e-gym, the first-attempt success probability (pass@1) is 34.4%, but with five retries, performance reaches 52.9% (pass@5), an 18.5 percentage point improvement representing the optimistic potential. At the other extreme, only 15.5% of tasks (passˆ5) are solved consistently across five attempts, which is less than half of the pass@1 rate. This 18.9 percentage point gap between pass@1 (34.4%) and passˆ5 (15.5%) reveals that part of the agent’s capability depends on favorable random choices.
This pattern generalizes across configurations, though the magnitude varies. Consider Figure 1, where we show the pass@k and passˆk curves for DeepSWE-preview on r2e-gym and Devstral-2 on nano-agent (other model-scaffold pairs are provided in the appendix)). Devstral-2 on nano-agent shows a narrower range: pass@1 is 63.5%, pass@5 reaches 76.2% (12.7 point gap to optimistic bound), and passˆ5 is 49.1% (14.4 point gap to pessimistic bound). These narrower gaps indicate that higher-performing models exhibit more consistent solution strategies, yet they still benefit significantly from stochastic exploration. Across all twelve configurations, the maximum improvement from pass@1 to pass@5 is 24.9 percentage points (Devstral-2 on r2e-gym at temperature 0), demonstrating that scaffold choice and model-scaffold interaction significantly impact the degree of stochastic dependence.
In summary, the gap between pass@k (optimistic bound) and passˆk (pessimistic bound) quantifies how much agent performance depends on favorable stochastic exploration. This dependence is substantial across all configurations and demonstrate that randomness is not a minor perturbation but a fundamental component of agent performance, with implications for evaluation methodologies and interpretation of results.
2.4.3 Understanding the Mechanism: When Do Trajectories Diverge?

Figure 2: Distribution of first token divergence across different models under nano-agent. In blue, we show the distributions with temperature 0, while in orange we show the distributions with the suggested temperatures. On top, we plot by absolute token position, while on bottom, we plot by relative position (percentage through the trajectory). The distributions are shown for all pairs of divergent runs, one per model-scaffold pair.
To qualitatively understand the underlying randomness in agentic outcomes, we analyze when and how runs diverge at the trajectory level. Once a single token differs between two runs, the probability distribution (logits) computed by the LLM for subsequent tokens also changes, since the model conditions on the full context including the divergent token. This creates a butterfly effect: a single early difference can propagate through the trajectory, affecting ever more tokens, tool calls, observations, and ultimately the final outcome.
Figure 2 shows the distribution of first token divergence position with (blue) and without (red) deterministic sampling, across all pairs of runs, one per model-scaffold pair. The top plots show the distribution of divergence by absolute token position, while the bottom plot shows the distribution by relative position (percentage through the trajectory), revealing whether divergence is consistently early regardless of trajectory length.
Early divergence. Figure 2 shows that the distribution of first token divergence reveals that trajectories typically diverge very early, within the first tokens (top figure) immediately after the common system and user prompts. Relative to the size of the trace, the first divergence always happen in the 1% of the total trajectory (bottom of the figure). For example, for DeepSWE-preview on nano-agent, the median first token divergence occurs at token position 5 with default temperature (1.0), that is at 0.5% of the total trajectory length.
Temperature effect on trajectories. Deterministic sampling (temperature 0.0) shifts divergence substantially later, as expected. For DeepSWE-preview on nano-agent, the median first token divergence position increases from 5 (default temperature 1.0) to 56 when using temperature 0.0. Similarly, Qwen3-32B on nano-agent exhibits median divergence at token 9 with default temperature (0.6), increasing to token 32 at temperature 0.0. The same phenomenon is observed for Devstral-2. So, temperature does have a little positive impact.
Yet, confirming the results of Section 2.4.1, deterministic sampling only delays divergence, but does not suppress it. Since trajectory divergence happens early, we expect that the longer the trajectories, the more likely they are to also diverge semantically, because of cascading effects in the next token probability distributions. As the community moves towards more complex and long-horizon tasks, the importance of measuring variance will only increase.
Case study. Figure 3 illustrates a concrete example of how early divergence in reasoning cascades into drastically different outcomes. On task django__django-9296, two independent runs of Qwen3-32B on nano-agent at temperature 0 generated identical reasoning for the first 93 tokens. At token 94, within the model’s internal reasoning trace, a subtle difference emerged: run 1 reasoned “Let me search for the Paginator class” while run 2 reasoned “Let me check the Django source code.” This seemingly minor phrasing difference propagated through the autoregressive conditioning to lead to different first tool calls, where the first searches for the Paginator class in a specific file while the other searches in an entire directory, leading to different tool call outputs. At the end, this cascades into fundamentally different problem-solving strategies, and with opposite outcomes. Run 1 found the correct file but applied an incorrect patch that inserted the new method in the wrong location breaking Python syntax, failing the task. Run 2’s broader search led to more careful analysis of the code structure, ultimately finding the correct insertion point and successfully resolving the task. Even at temperature 0, randomness causes divergent reasoning that compounds through autoregressive conditioning into fundamentally different problem-solving strategies with opposite outcomes.
Task: django__django-9296  Model: Qwen3-32B (temp=0)  Scaffold: nano-agent

<|im_start|>assistant
<think>
Okay, let’s see. The user wants to modify the Paginator class to implement the __iter__ method so that iterating over it goes through all pages using page_range. The current approach uses page_range, but they think it’s more natural to use Python’s standard iteration.
First, I need to find where the Paginator class is defined. Since the user mentioned it’s related to Django, the Paginator is likely in Django’s core.
Run 1:   Let me search for the Paginator class in the Django source code.
…I’ll use the shell command to search for ’class Paginator’ in the Django repository…
Run 2:   Let me check the Django source code. Using the shell tool, I can search…
…I’ll start by using the ’find’ command to locate the file. Alternatively, using ’rg -l’…
</think>

Run 1:
{
"name": "shell",
"arguments": {"cmd": "rg ... django/core/paginator.py"}
}
Approach: Assumes file path, searches within specific file
Outcome: Applies patch at wrong location
→
\rightarrow
Fails
Run 2:
{
"name": "shell",
"arguments": {"cmd": "rg ... django/core/"}
}
Approach: Searches directory, explores code more widely
Outcome: Finds correct buggy location
→
\rightarrow
Succeeds
Figure 3: A subtle reasoning divergence at token 94 cascades into opposite outcomes. Both runs share identical reasoning through the first paragraph, understanding the task of adding an __iter__ method to Django’s Paginator class. At token 94, the reasoning diverges: run 1 reasons “Let me search…” while run 2 reasons “Let me check…Using the shell tool…”. This difference leads to a different first tool call, which propagates through subsequent steps, with only run 2 succeeding. Even at temperature 0, non-determinism causes trajectory divergence that compounds into fundamentally different problem-solving strategies.
To sum up, early divergences have important implications for long-horizon agentic tasks. Since divergence occurs early and propagates through the remainder of the trajectory via the autoregressive conditioning mechanism, longer trajectories exhibit amplified variance. In agentic evals, more than zero-shot prompting, small initial perturbations lead to increasingly divergent outcomes as the trajectory lengthens.
3 Implications and Mitigation Strategies
3.1 False sense of progress
The variance documented in this paper has immediate consequences for how we interpret progress in agentic systems. Single-run evaluations can lead to researchers not being able to determine whether observed differences represent genuine capability gaps or merely different samples from overlapping performance distributions. This problem extends beyond individual papers to affect the broader scientific ecosystem. Leaderboards that rank systems based on single-run scores may reflect evaluation noise rather than true capability ordering. Research directions may be chosen based on apparent improvements that are not statistically distinguishable from noise. Organizations making deployment decisions, deciding whether to adopt a new model or agentic tool, or allocating engineering resources, face similar challenges. The scores guiding these decisions may not reliably reflect underlying performance differences.
The problem is particularly acute because evaluation practices have not kept pace with the evolution of agentic systems. While the pass@1 metric originated in code generation settings with relatively short, independent generations like HumanEval (Chen, 2021), agentic tasks involve long-horizon, multi-step trajectories where early divergence cascades through subsequent actions. Our trajectory analysis (Section 2.2) demonstrates that this cascading effect might amplify variance. As the field moves toward longer-horizon tasks with more complex tool use, this amplification effect is likely to intensify further.
3.2 Recommendations
Table 2: Required runs per agent to detect improvements at different variance and significance levels (power = 80%).
Improvement
Std Dev (
σ
\sigma
n
n
p
<
p<0.05
n
n
p
<
p<0.01
n
n
p
<
p<0.001
To enable reliable evaluation, we recommend running multiple runs per agent under test, and estimating the performance metrics from them. The required number of runs depends on the magnitude of improvement to detect and the desired statistical power (the probability of correctly identifying a real improvement when it exists). Table 2 shows the required number of runs per agent under test for detecting different improvement magnitudes at various significance levels, assuming a normal distribution of randomness.11 1 We verified this assumption via Shapiro-Wilk tests (Shapiro & Wilk, 1965) across all 12 configuration–scaffold groups (
n
=
n=10
runs each); 11 of 12 passed at
p
≥
p\geq 0.05
. See Appendix B for details. The table presents three variance scenarios corresponding to the minimum (
σ
=
\sigma=0.7\%
), median (
σ
=
\sigma=1.5\%
), and maximum (
σ
=
\sigma=1.8\%
) standard deviations observed across our experiments.
Detecting a 2% improvement at
p
<
p<0.05
with 80% power requires approximately 9 runs per agent under test, while detecting a 1% improvement requires 36 runs. A study like ours, in which 10 runs are made per agent under test, can reliably detect improvements

≥
\geq 2
percentage points but not smaller effects.
Detecting a 1% improvement at median variance levels requires 36 runs, while the same detection at the lowest observed variance (
σ
=
\sigma=0.7\%
) would require only 8 runs. On the other hand, detecting large improvements (e.g., 10%) can be done with a much smaller number of runs and, depending on the desired statistical power and significance threshold, might even be possible with single-runs. Further analysis can be found in Appendix A.
We also suggest characterizing the performance envelope: by always reporting pass@1 (expected performance), pass@k (optimistic bound with retries), and passˆk (pessimistic consistency bound). The pass@k-passˆk gaps reveal how much stochasticity might be detrimental or beneficial for the agent under test.
We acknowledge that multiple runs increase cost, which is a valid concern for GPU-poor organizations, in particular in academic settings like ours. However, this investment is necessary to avoid long term costs due to poorly informed decisions, at local and systemic levels.
4 Related Work
4.1 Randomness in Large Language Models
Recent work has identified multiple sources of non-determinism in large language models. At the infrastructure level, Yuan et al. (2025) and He & Lab (2025) demonstrate that non-associative floating point operations, rounding errors, hardware configuration, and batch size variations impact reproducibility at temperature 0. For code generation specifically, Ouyang et al. (2025) find that repeated queries yield different implementations even with greedy sampling. Prompt sensitivity represents another major source of variance. Zhuo et al. (2024); Sclar et al. (2024); Andersson et al. (2025) show that meaning-preserving changes (spacing, punctuation, example ordering, case) cause substantial performance shifts. All sources of non-determinism impact agentic evaluation scores.
Most directly related to our work, Mustahsan et al. (2025) proposes using intraclass correlation to quantify evaluation stability in agentic systems, showing that stability varies with task complexity and model capability. Biderman et al. (2024) document broader reproducibility challenges in few-shot language model evals, and propose a harness for standardized assessment. Madaan et al. (2024) propose methods for quantifying and understanding variance in evaluation benchmarks. Pimentel et al. (2024) conduct an analysis exposing how different evaluation frameworks introduce variability in LLM evals. Heineman et al. () propose a framework for distinguishing between meaningful signal and noise in evals using a signal-to-noise ratio. Shen et al. (2026) apply the same signal-to-noise ratio to assess the reliability of their agentic training findings, and find a median standard deviation of 1.2% in their experiments with SWE-Bench-Verified.
Work on agent diversity (Audran-Reiss et al., 2025) demonstrates that behavioral diversity is an important factor in achieving higher performance by enabling creative search of diverse solutions to the same problem. Wang et al. (2023) propose self-consistency to exploit variance beneficially by sampling multiple reasoning paths. These works recognize that variance exists in large language model inference, and leverage it to improve performance on a certain task. Complementing these, our work highlights the importance of accounting for this variance when interpreting agentic evaluation scores. We provide the first extensive analysis of when and why multi-step agent trajectories diverge.
4.2 Reproducibility in Machine Learning
Reproducibility challenges are pervasive in science (Collaboration, 2015; Baker, 2016). Machine learning research is no exception. Henderson et al. (2018) report difficulties in reproducing baselines and Agarwal et al. (2021) show that the shift to computationally expensive benchmarks led to the detrimental practice of evaluating on a small number of runs per task. In the large language model domain, similar concerns have led to proposals for standardized reporting with multiple runs and confidence intervals (Dodge et al., 2019; Biderman et al., 2024; Miller, 2024). Our work extends these methodological insights for LLM prompting to multi-step agentic evals, which also suffer from single or too small number of runs, misleading researchers and practitioners alike.
5 Conclusion
We have demonstrated that randomness fundamentally affects the reliability of agentic evals. Through 60,000 trajectories and 25.58B tokens across six agentic systems (three models and two scaffolds), we quantified substantial variance in single-run pass@1 estimates (2.2–6.0 pp ranges, persisting at temperature 0). We traced the problem to early trajectory divergence (median within first 1% of tokens) that cascades through autoregressive conditioning. We characterized performance envelopes showing gaps up to 24.9 pp between optimistic and pessimistic bounds. Future work should investigate how dynamic context strategies (e.g., context compactation), widely used in production systems but excluded from our study, affect evaluation variance, and extend this analysis to longer-horizon tasks, where cascading effects may amplify our findings.
Acknowledgments
This work was partially supported by the WASP program funded by Knut and Alice Wallenberg Foundation. Some computation was enabled by resources provided by the National Academic Infrastructure for Supercomputing in Sweden (NAISS).