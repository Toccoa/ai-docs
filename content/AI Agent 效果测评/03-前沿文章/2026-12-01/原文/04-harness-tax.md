# 原文存档｜Harness Tax for GUI Agents

> 来源：arXiv:2611.36377v1（cs.AI）　｜　日期：2026-11-26
> 原文链接：https://arxiv.org/abs/2611.36377
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Graphical user interface (GUI) agents automate tasks across desktop applications through a harness that mediates observations, actions, and interaction history. Despite growing emphasis on increasingly challenging GUI tasks and stable performance across heterogeneous harnesses, cross-harness robustness has yet to be systematically benchmarked. In this paper, we first reveal a Harness Tax: substantial performance degradation when a fixed model is switched from a customized harness to another. To investigate this sensitivity, we introduce
H

a

r

n

e

s

s
Harness^{2}
, a configurable and composable evaluation framework supporting 126 harness configurations across action interfaces, output protocols, and observation–history representations. We also propose the Harness Index (HI) to jointly summarize mean performance and cross-harness variability. Experiments with eight open-weight and closed-source models reveal model-specific interface preferences and lower mean scores under history compression. In an exploratory comparison on 55 fixed tasks, changing only the action interface produces score shifts exceeding 50 percentage points in opposite directions for two models, reversing their ranking. We further examine two mitigation strategies: validation feedback allows the model to recover from the vast majority of format errors within the retry limit, and supervised fine-tuning improves mean scores across all evaluated component settings. We hope these findings motivate evaluation and training across diverse harnesses as a step toward harness-agnostic GUI agents and reliable deployment.

Fig. 1: Harness choices produce model-specific score gaps. For each component, we average each setting’s mean original task score over matched groups using the controls in Sec. 5.3. The blue bar shows the lowest setting mean, and the red hatched extension shows the gap to the highest setting mean. Open marker shapes identify the settings. Models are ordered by mean task score.
1 Introduction
Graphical user interface (GUI) agents translate natural-language requests into computer workflows, enabling users to delegate tasks across desktop and web applications [1, 27, 40, 41]. For these capabilities to be reusable across systems, models must operate effectively through different interaction interfaces. Such interaction is mediated by an agent harness: the software layer that presents observations, exposes executable actions, and organizes interaction history [39, 9, 3]. The harness therefore shapes both the evidence available to a model and the way its decisions are translated into executable actions.
This dependence raises a central question for general-purpose computer use: how reliably can a model solve the same tasks under different harnesses? Harnesses may express the same computer operations through different action schemas and output protocols, and expose different amounts or representations of visual and interaction history. These choices matter when integrating a model into systems with different tool APIs and context budgets [9]. For deployment, understanding their impact helps determine whether an agent’s capabilities can be reused in a new system. For evaluation, it determines how broadly benchmark results can inform model selection. A score obtained under a single harness characterizes a particular model–harness pairing; whether that performance, or the resulting model ranking, carries over to another harness remains an empirical question. Cross-harness robustness is thus an important dimension of GUI-agent capability that requires explicit evaluation.
Existing benchmarks have established a foundation for measuring GUI-agent performance. OSWorld and Windows Agent Arena evaluate agents on desktop and web workflows [39, 7], while more recent benchmarks such as OSWorld2.0 and Agents’ Last Exam (ALE) extend evaluation toward more complex and longer-horizon tasks [46, 35]. These advances broaden task coverage and difficulty. A complementary question is how performance on those tasks depends on the interaction setup. Although model developers increasingly emphasize robustness and generalization across agent harnesses [28, 10, 16], systematic evaluation under controlled changes to action interfaces, output protocols, and interaction histories remains limited. Assessing progress toward general-purpose GUI agents therefore requires examining both the tasks they can complete and the interaction conditions under which their performance holds.
In this paper, we first reveal a Harness Tax: substantial performance degradation when a fixed model is switched from a customized harness to another. Fig. 1 summarizes this sensitivity: the best-worst score gap and the preferred option vary across models and harness components. For example, changing the harness while keeping the model and tasks fixed reduces Kimi K3’s mean score from 87.66% to 32.72%. The same change raises Qwen3.8 Flash Next’s mean score from 28.90% to 81.64%, reversing the models’ ranking. This reversal makes systematic cross-harness evaluation necessary for reliable model comparisons.
To systematically evaluate such sensitivity, we introduce
H

a

r

n

e

s

s
Harness^{2}
, to the best of our knowledge, the first configurable, composable framework for cross-harness robustness evaluation of desktop GUI agents. We vary interaction format through three action interfaces and three output protocols, and observation–history representation through history retention, screenshot count, and input resolution. Supported choices include native tool calls, Python or JSON blocks, and histories ranging from full records to recent turns with briefs of earlier operations or operation briefs alone. Valid combinations of these choices and screenshot budgets of 1, 5, or 10 images yield 126 harness configurations. We also propose the Harness Index (HI) for benchmarking, which combines mean performance and cross-harness variability.
We evaluate eight open-weight and closed-source models across all 126 harness configurations. Within-model comparisons reveal pronounced interface dependence: models with high scores under favorable configurations can suffer large losses after an interface change. Output-format sensitivity varies by model, while replacing full histories with operation briefs lowers mean scores across the evaluated models. For Qwen3.8 Flash Next, this change reduces the mean score from 73.48% to 55.41% with only the current screenshot.
To summarize, our contributions are threefold:
•	• Harness Tax. We identify substantial performance degradation and model-ranking reversals when the same models are evaluated under different harnesses.

•	• Configurable and Composable Harness Evaluation. We introduce H

a

r

n

e

s

s

Harness^{2}

, to the best of our knowledge, the first configurable, composable framework for cross-harness evaluation of desktop GUI agents, with 126 harness configurations and HI to jointly assess performance and cross-harness stability.

•	• Empirical Analysis. We characterize model-specific component sensitivity and failure mechanisms, and investigate mitigation through validation feedback and post-training.

2 Related Work
GUI Agent Models.
Native GUI agents learn perception and action policies from demonstrations and interaction experience [27, 40, 36, 41]. SeeClick, OS-ATLAS, ShowUI, and ShowUI-
π
\pi
address visual grounding and fine-grained interaction, which are essential to successful computer use [8, 38, 18, 15]. Modular systems such as Agent S, Agent S2, and Agent S3 combine model capabilities with specialized interfaces and inference-time planning [1, 2, 12]. Tool integration and self-improvement for general computer agents are investigated in OS-Copilot [37], and recursive improvement of data and models in CUA-Master [45].
Task and Tool-Use Benchmarks.
OSWorld and Windows Agent Arena evaluate desktop workflows [39, 7], while WebArena, VisualWebArena, and AndroidWorld cover web and mobile environments [48, 17, 31]. WorkArena and WorkArena++ target enterprise workflows and compositional planning tasks [11, 6]. AgentBench and ToolBench broaden evaluation to heterogeneous agent environments and real-world APIs [20, 26]. Whereas these benchmarks vary the tasks under a given interaction setup, we keep the desktop tasks fixed and vary the harness through which the model interacts with them.
Harness Design and Evaluation Reliability.
ReAct and SWE-agent illustrate the importance of reasoning–action loops and agent–computer interface design [43, 42]; Agent S4 explicitly evolves interfaces from task experience [3]. BrowserGym and AgentLab provide configurable environments for web-agent research [9], and OSWorld also examines several observation and history settings [39]. FormatSpread shows that even surface-level prompt choices can alter measured performance [32]. StableToolBench addresses instability in tool evaluation, while
τ
\tau
-bench and
τ
\tau^{2}
-bench study reliability in stateful interactions between agents and tools [13, 44, 5]. In contrast, we systematically combine the components of desktop harnesses and aggregate performance at the task level.
3 Harness Tax: Degradation across Harnesses
Harness Tax is the drop in task performance when the same model is switched from a customized harness to an alternative one. Fig. 2 illustrates this effect at two levels: across a fixed set of tasks, the same model loses 52.74 points, and on a single task, it succeeds under one harness but scores zero under the other.
As shown in Sec. 1, Qwen3.8 Flash Next exhibits a substantial performance gap between two action interfaces on 55 selected OSWorld tasks [39]. Switching from the unified-schema API to the primitive API reduces the mean score from 81.64 to 28.90, a 52.74-point Harness Tax relative to the unified-schema API (Fig. 2a). The score decreases on 31 of the 55 tasks, increases on only three, and is unchanged on the remaining 21. All other settings are held fixed: inference parameters, native tool calls, one screenshot, one recent interaction step,

×
1920\!\times\!1080
input resolution, and a budget of 50 decisions. Only the action interface changes, together with its action schemas and coordinate conventions.

Fig. 2: Qwen3.8 Flash Next suffers from a Harness Tax when its interface changes. In both panels, we fix Qwen3.8 Flash Next and compare the unified-schema API (reference, orange) with the primitive API (alternative, blue). (a) On the same 55 tasks, the mean task score falls from 81.64 to 28.90, a loss of 52.74 points. Episodes ending after repeated format errors increase from 2 to 20, and those reaching the decision budget increase from 2 to 16. (b) On one audio-insertion task, the score falls from 100 to zero: the reference trajectory inserts and saves the audio, whereas the alternative ends before any action is executed. Highlighted arrays violate the integer-coordinate requirement of the primitive API. Each configuration is evaluated once, and invalid responses are retried without error feedback.
The task in Fig. 2b asks the model to insert Baseball.mp3 into an Impress presentation. Under the unified-schema API, the model issues a valid computer_use call, inserts the audio, and saves the file, receiving a score of 100 after 13 decisions. Under the primitive API, click instead requires separate integer pixel coordinates, but the model supplies x=[780], y=[126]. All three attempts violate this requirement, so the episode ends at the first decision without executing any action and receives a score of zero. The failure thus occurs at the action interface, before the model can begin the task itself.
H

a

r

n

e

s

s
Harness^{2}
: A Configurable and Composable Framework
To study the interface dependence identified in Sec. 3, we design
H

a

r

n

e

s

s
Harness^{2}
, which separates the harness components from the model, the task, and the evaluation procedure so that each component can be varied independently. Fig. 3 summarizes the configuration space, the shared evaluation procedure, and the aggregation of scores. We use the OSWorld tasks and their evaluation functions [39] and treat each combination of model, task, and harness as one evaluation unit.
4.1 Composable Harness Components
We organize five components into two groups: interaction format and observation–history representation. A configuration specifies the action interface, output protocol, history policy, image budget, and input resolution.

Fig. 3: The
H

a

r

n

e

s

s
Harness^{2}
evaluation framework. (a) Three action interfaces and three output protocols combine with seven valid history–image pairs and two input resolutions, yielding 126 configurations. Image budgets include the current observation, and recent-
K
K
history summarizes earlier operations as briefs. (b) All configurations share the same interaction loop between the model and the desktop and differ only in how the model input is constructed and how its actions are interpreted. (c) Episode scores are aggregated across harnesses within each task, and the task-level HI values are then averaged across tasks.
Interaction format.
The unified-schema API provides a single computer_use tool whose action type is given as an argument, with coordinates normalized to integers in
[
]
[0,999]
. The code-as-action interface accepts PyAutoGUI programs [25] that may contain several actions, together with auxiliary tools for taking screenshots, waiting, and declaring completion. The primitive API provides separate functions, such as click, drag, and type_text, that take pixel coordinates as separate arguments. Independently, the output protocol determines how actions are written in a response: as native tool calls of the model API, as function calls in a Python block, or as JSON objects in a code block. Each protocol can be combined with each interface, giving nine interface–protocol combinations. Python blocks are only parsed into tool calls, not run as code; under code-as-action, the PyAutoGUI program is a string argument that the tool executes. The protocol therefore changes only the syntax of the response, independently of the action interface. All configurations share one prompt template that describes the selected tools, the coordinate convention, and the required output format.
Observation–history representation.
Full history retains all previous turns; recent-
K
K
history retains the last
K
K
turns and summarizes earlier ones as operation briefs; operation-brief history replaces all previous turns with such briefs. Operation briefs are short textual descriptions constructed from the actions previously taken by the model. The image budget limits the context to the 1, 5, or 10 most recent screenshots, including the current one; earlier turns keep their text, but their screenshots are omitted. Full and recent-
K
K
histories support all three budgets, with
K
K
equal to the image budget, whereas operation-brief history uses only the current screenshot, giving seven history–image pairs. Screenshots are provided to the model at

×
1920\!\times\!1080
or

×
1280\!\times\!720
, while the desktop remains at

×
1920\!\times\!1080
; coordinates in the model’s actions are rescaled to the desktop accordingly. In total, these choices define 126 harness configurations.
4.2 Shared Execution and Evaluation Protocol
At each decision, the model receives the task instruction, the selected history, and the retained screenshots. All actions in a response are parsed and validated before any of them is executed; after execution, the model receives a new screenshot. A single decision may therefore contain several actions or a GUI program, and the budget of 50 decisions limits the number of model responses rather than individual actions. If a response is invalid, the same request is sent again, up to three attempts in total, without error feedback or correction of its arguments; if all three attempts fail, the episode ends with a score of zero. Otherwise, an episode ends when the model declares completion or reaches the decision budget, and the OSWorld evaluation function then scores the final state of the desktop.
4.3 HI: Harness Index
Let
s
m
p
h
∈
[
]
s_{m,p,h}\in[0,100]
be the score of model
m
m
on task
p
p
under harness
h
h
, with
H
=
H=126
configurations. We define task-level HI as 100 minus the root mean square deficit from a perfect score:

HI
m
p
\displaystyle\mathrm{HI}_{m,p}

=
−
H

∑
h
=
H
−
s
m
p
h
\displaystyle=100-\sqrt{\frac{1}{H}\sum_{h=1}^{H}(100-s_{m,p,h})^{2}}

=
−
−
μ
m
p
+
σ
m
p
\displaystyle=100-\sqrt{(100-\mu_{m,p})^{2}+\sigma_{m,p}^{2}},

where
μ
m
p
\mu_{m,p}
and
σ
m
p
\sigma_{m,p}
are the mean and population standard deviation of the
H
H
scores. HI lies in
[
]
[0,100]
and equals
c
c
when every harness receives the same score
c
c
. At a fixed mean, greater score dispersion lowers HI, and increasing any individual score cannot lower it. For
P
P
tasks, we report
HI
m
=
P

∑
p
=
P
HI
m
p
\mathrm{HI}_{m}=\frac{1}{P}\sum_{p=1}^{P}\mathrm{HI}_{m,p},
so that the nonlinear transformation is applied within each task and all tasks are weighted equally. HI summarizes performance over all harnesses, whereas Harness Tax measures the loss relative to a specific reference harness.
5 Experiments
5.1 Experimental Setup
Tasks and scope.
We evaluate a fixed subset of 55 OSWorld tasks [39] spanning ten application domains: Chrome, GIMP, LibreOffice Calc, Impress, Writer, multi-application workflows, the operating system, Thunderbird, VLC, and VS Code. App. A reports further analyses of episode length and harness weighting.
Models and inference.
The open-weight models are GLM 5.3 Flash [47], DeepSeek v4.1 Flash [10], Kimi K3 and Kimi K2.6 [23, 22], and Qwen3.8 Flash Next and Qwen3.5 397B [28, 29]; for Qwen3.5 397B, we use the official FP8 weights [30]. We also evaluate the closed-source models GPT 6 Astra [24] and Claude Fable 5 [4]. Each request produces a single response of at most 16,384 output tokens, and we request the highest available reasoning effort for every model. Overall scores reflect these inference settings as well as model capability. For each model, the prompt, serving setup, and inference settings are identical across configurations, so that component comparisons isolate the effect of the harness. In the main evaluation, each task is evaluated once under each configuration, with the decision budget and retry policy of Sec. 4.2.
Scoring and comparisons.
Mean scores and outcome rates are computed over all episodes on a 0–100 scale, including partial credit and the zero scores assigned after repeated format errors. HI is computed from the scores of all task–harness pairs. Paired comparisons use only tasks scored under both conditions and match all other harness components and model settings. The image-budget and screenshot-selection studies of Qwen3.8 Flash Next in Sec. 5.3.1 repeat each condition three times, and we report the mean and sample standard deviation across repeats. Budgets of 1, 5, and 10 screenshots, budgets of 2, 3, and 4 screenshots, and the two selection policies were evaluated in separate groups rather than in randomized order; we therefore interpret these comparisons, like those of the main evaluation, as descriptive.
5.2 Performance and Robustness across Harnesses
Tab. 1 reports mean scores, HI, and the range and spread of per-configuration mean scores, and Fig. 4 shows their full distributions. Strong performance under favorable configurations can coexist with many low-scoring configurations. For Kimi K3, the 90th percentile of configuration means is 90.54, whereas the 10th percentile is only 33.02; for Qwen3.5 397B, the same percentiles are 70.54 and 3.64. Over the same percentile range, GPT 6 Astra spans only 84.27–94.18, while Claude Fable 5 spans 52.45–88.33.
Tab. 1: Performance and robustness across harnesses. Results on 55 tasks across 126 harnesses. In the Mean column, bold and underlined values denote the highest and second-highest means, respectively. The remaining columns summarize the 126 per-configuration means: worst, best, population standard deviation (
SD
cfg
\mathrm{SD}_{\mathrm{cfg}}
), and the range from the 10th to the 90th percentile.

Overall
Across harness configurations
Model
Mean
HI
Worst
Best
SD
cfg
\mathrm{SD}_{\mathrm{cfg}}
P10–P90
Open-weight models
GLM 5.3 Flash
DeepSeek v4.1 Flash
Kimi K3
Kimi K2.6
Qwen3.8 Flash Next
Qwen3.5 397B
Closed-source models
GPT 6 Astra
Claude Fable 5

Fig. 4: Performance varies across harness configurations. Each dot is one configuration’s mean task score; colors identify the action interface. Dark horizontal bars show interquartile ranges, and vertical marks show medians. The dashed line separates the open-weight and closed-source models in Tab. 1.
The best configuration score and HI capture different aspects of performance. Kimi K3 reaches 95.87 under its best configuration, yet its HI is only 38.17. A high score under a single favorable harness is therefore insufficient to characterize cross-harness robustness. Across three evaluations each of Qwen3.8 Flash Next and DeepSeek v4.1 Flash, HI varies by at most 2.75 and 1.50 points, respectively (App. A.3).
5.3 Component Sensitivity and Interactions
To measure sensitivity to each component, we compare pairs of configurations that differ only in that component and average the absolute differences between their mean scores, weighting each pair of component settings equally (Fig. 5a). Comparisons of interface, output protocol, history, and resolution use one screenshot, and comparisons of image budget use full textual history.

Fig. 5: Component sensitivity and screenshot budget. (a) Mean absolute score differences (pp) between configurations that differ in a single component. Axes: action interface (I), output protocol (P), text history (H), image budget (B), input resolution (R); rings at 10, 20, 30 pp. The dot marks each model’s most sensitive component; the dashed polygon is the mean over models. (b) Qwen3.8 Flash Next on 55 tasks: dots show the mean across three repeats; error bars denote
±
\pm 1
sample SD.
Interface dependence.
The action interface produces the largest average absolute changes for six of the eight models. Averaged over 18 matched settings with one screenshot, switching from the unified-schema API to the primitive API raises Kimi K3’s mean score by 38.52 points but lowers that of Qwen3.8 Flash Next by 34.48 points. The opposite preferences observed in Sec. 3 therefore hold beyond a single example.
Protocol–interface interactions.
The output protocol is not always a minor factor: for Kimi K3, the average absolute change in mean score caused by changing the protocol is 21.24 points. Protocol effects also depend on the action interface. For Qwen3.8 Flash Next, averaged over matched settings with one screenshot, switching from native calls to Python blocks lowers the mean score by 2.10 points under the unified-schema API but raises it by 14.52 points under the primitive API. An average over interfaces can therefore obscure opposite effects of the output protocol.
History and visual context.
Replacing full interaction histories with operation briefs lowers mean scores for all eight models when only one screenshot is provided. The average losses range from 6.66 points for Qwen3.5 397B to 24.47 for DeepSeek v4.1 Flash; GPT 6 Astra also loses 11.45 points. Resolution preferences differ as well: the lower input resolution benefits Qwen3.8 Flash Next but harms DeepSeek v4.1 Flash in matched comparisons. These patterns call for analyzing context use separately for each model rather than assuming that a single choice of harness settings is best for all models.
5.3.1 Visual History Budget and Selection
With full textual history, increasing the budget from five to ten screenshots changes mean scores by
−
to
+
+1.88
points across the eight models. For DeepSeek v4.1 Flash, the average change is only 0.01 points, but the average absolute change over 18 setting pairs is 5.62, so gains and losses largely cancel. Building on studies of positional retrieval and multimodal context use [19, 14, 34], we further examine how the number of screenshots and the time span they cover affect performance on GUI tasks.
Fine-grained image budgets.
We evaluate Qwen3.8 Flash Next with 1, 2, 3, 4, 5, and 10 screenshots, fixing the unified-schema API, Python blocks, full textual history, and

×
1280\!\times\!720
input resolution. Each budget, which includes the current screenshot, is evaluated three times on the 55 tasks. Gains are non-monotonic: mean scores rise from 76.85 with one screenshot to 84.92 with three, then remain between 82.47 and 82.64 with four, five, and ten screenshots (Fig. 5b). The highest-scoring budget varies across repeats.
Historical screenshot selection.
Under the same settings, we keep five screenshots at positions
{
}
\{1,2,3,6,7\}
or
{
}
\{1,2,3,9,10\}
, counted from the most recent. Until ten screenshots are available, both policies keep up to the five most recent ones; the textual history and message order are unchanged. Over three repeats, the two policies score
±
83.17\pm 3.60
and
±
85.37\pm 1.28
, respectively, compared with
±
82.63\pm 2.04
when the five most recent screenshots are kept. Together, these studies indicate that the benefit of visual history depends on both the number of screenshots and the time span they cover: at the same budget, combining recent and older screenshots yields higher mean scores than keeping only the most recent ones.
5.4 Failure Mechanisms
We distinguish failures at the action interface from failures that occur during task execution.
Failures at the action interface.
In 34.38% of Kimi K3’s episodes, the model fails to produce a valid response within three attempts, which ends the episode; more than half of these failures occur at the first decision. For Qwen3.5 397B, such failures end 82.75% of episodes under the primitive API, compared with 18.55% under the unified-schema API. The invalid coordinate arguments in Sec. 3 are a concrete example of such a failure. These failures can prevent a model from carrying out a task that it completes under another interface.
Failures beyond output formatting.
Episodes that reach the decision budget account for 19.80% of all episodes for DeepSeek v4.1 Flash and 25.74% for Qwen3.5 397B, compared with 1.27% for Kimi K3. Reaching the budget does not always result in a score of zero: 19.23% of such episodes for DeepSeek v4.1 Flash still receive nonzero scores. Thus, valid actions do not guarantee task completion, and the way an episode ends cannot by itself distinguish errors in perception, planning, or state tracking.
Recovery with validation feedback.
Motivated by feedback-driven refinement [33, 21], we additionally evaluate Qwen3.8 Flash Next on the 55 tasks and 126 configurations with validation feedback. When a response is invalid, the rejected output and an error message describing the violation are added to the request for the next attempt, under the same validity check and limit of three attempts; invalid actions are never executed, and the feedback is removed once the decision is complete. Among decisions whose first response is invalid, 98.70% obtain a valid response within the three attempts.
On the audio-insertion task of Fig. 2, the model with feedback initially places both coordinates in x and omits y (Fig. 6). After receiving the error message, it issues a valid click on the next attempt. It then selects the file and inserts the audio, completing the task with a score of 100 after 41 decisions. In this case, correcting a single format error is sufficient for the model to complete the task.

Fig. 6: Recovery from a format error on the audio-insertion task. The task is the same as in Fig. 2, and this episode uses validation feedback. After a missing-field error, the model produces a valid call; the two requests differ only in the added error message. The final screenshot is taken at decision 41, and the task receives a score of 100.
Format recovery does not guarantee task completion. Among episodes with at least one such recovery, 54.27% receive full credit, 7.80% partial credit, and 37.93% zero. In the three configurations shared with the image-budget study in Sec. 5.3.1, the mean score is also higher with feedback (App. A.2).
5.5 SFT for Cross-Harness Robustness
We further examine whether supervised fine-tuning (SFT) improves the performance of Qwen3.8 27B across harnesses. The training data contain approximately 300K step-level samples, of which about 10% span multiple harnesses, and the model is evaluated on the same 55 tasks and 126 configurations. SFT raises the mean score from 63.19 to 68.30 and HI from 42.78 to 46.86, and it increases the mean score for every setting of each component. Training and evaluation details are given in App. A.4.
6 Conclusion and Future Work
In this work, we identify Harness Tax and show that changing the harness can substantially degrade performance and reverse the rankings of the same models. To characterize this dependence systematically, we introduce
H

a

r

n

e

s

s
Harness^{2}
with 126 composable harness configurations and propose the Harness Index (HI) to jointly assess task performance and cross-harness stability. The benchmark reveals model-specific interface preferences, history sensitivity, and distinct patterns of format and decision-budget exhaustion. We also observe format recovery with validation feedback and broad task-score gains after supervised fine-tuning.
We would like to highlight two directions for future research:
•	• Generalization to Unseen Harnesses. An important next step is to extend gains from fine-tuning to unseen action interfaces, component combinations, and tasks, building on cross-platform GUI learning [40].

•	• Test-Time Adaptation to Harnesses. The observed recovery with validation feedback motivates adaptation mechanisms that use interface specifications and interaction feedback to preserve effective task execution under unfamiliar harnesses [33, 2, 3].

We hope this work motivates the community to pay more attention to the harness tax issue and develop harness-agnostic GUI agents whose capabilities remain reliable across deployment settings.
AI use statement
An AI assistant supported literature organization, manuscript drafting and editing, and the implementation of analysis scripts and visualizations for existing evaluation records. The authors are responsible for reviewing the AI-assisted material and for the final claims, analyses, and conclusions.
