# 原文存档｜Modeling Distinct Human Interaction in Web Agents

> 来源：arXiv:2602.17588v1（cs.AI）　｜　日期：2026-02-19
> 原文链接：https://arxiv.org/abs/2602.17588
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Despite rapid progress in autonomous web agents, human involvement remains essential for shaping preferences and correcting agent behavior as tasks unfold. However, current agentic systems lack a principled understanding of when and why humans intervene, often proceeding autonomously past critical decision points or requesting unnecessary confirmation. In this work, we introduce the task of modeling human intervention to support collaborative web task execution. We collect CowCorpus, a dataset of 400 real-user web navigation trajectories containing over 4,200 interleaved human and agent actions. We identify four distinct patterns of user interaction with agents – hands-off supervision, hands-on oversight, collaborative task-solving, and full user takeover. Leveraging these insights, we train language models (LMs) to anticipate when users are likely to intervene based on their interaction styles, yielding a 61.4–63.4% improvement in intervention prediction accuracy over base LMs. Finally, we deploy these intervention-aware models in live web navigation agents and evaluate them in a user study, finding a 26.5% increase in user-rated agent usefulness. Together, our results show structured modeling of human intervention leads to more adaptive, collaborative agents.
1 Introduction
Recent advances in large language models (LLMs) have enabled AI agents to perform increasingly complex tasks in web navigation (Shi et al., 2017; Yao et al., 2022; Zhou et al., 2023; Deng et al., 2024). Despite this progress, effective use of such agents continues to rely on human involvement to correct misinterpretations or realign behavior with user preferences (Misra et al., 2017; Amershi et al., 2014; Saunders et al., 2017). However, current agentic systems lack an understanding of when and why humans intervene. As a result, agents may pursue autonomy under incorrect assumptions about user intent, overlooking critical factors as tasks unfold (Hadfield-Menell et al., 2016; Mitchell et al., 2025). Even when agents proactively stop to check with users, they often do so at inappropriate moments or interrupt too frequently with unnecessary confirmation requests (Chen et al., 2024; Huq et al., 2025), forcing users to step in mid-execution and incurring a heavy oversight burden (Wang et al., 2020; Bansal et al., 2024; Wang et al., 2025). Modeling when humans are likely to intervene can help agents anticipate preventable mistakes, minimize unnecessary disruptions, and reduce the oversight burden without sacrificing reliability.
To build more effective collaborative agents, autonomy should complement human involvement rather than override it, and engage users only when their input is necessary. Although recent work has explored proactive assistance in collaborative agent (Ramrakhya et al., 2025; Huq et al., 2025; Feng et al., 2024; Shao et al., 2025), these approaches typically focus on specific interaction mechanisms, including asking follow-up questions or co-planning with users, rather than modeling the broader spectrum of human interaction patterns that arise during execution, such as mid-task intervention, alternative action-taking, and transfer of control.

Figure 1: In this paper, we present CowCorpus, a dataset of 400 real-user collaborative web trajectories that captures when and how humans intervene during execution, enabling intervention-aware agents that engage users only when needed.
This motivates a central question: Can agents proactively anticipate when human intervention is likely and adapt their behavior accordingly? To answer this, we introduce CowCorpus: a real-user corpus of 400 human-agent collaborative task execution trajectories on the open web. The dataset comprises over 2,748 agent action steps and 1,476 human action steps, with step-level annotations marking when users intervened by pausing, resuming, or overriding agent execution. Analyzing CowCorpus reveals that human involvement is driven by three recurring needs: error correction, preference refinement, and assistive takeover. Although these motivations appear in individual actions, they combine into consistent higher-level collaboration strategies over the course of a task. Accordingly, we group users into four distinct collaboration styles: Takeover, Hands-on, Hands-off, and Collaborative; which capture how users balance supervision, intervention, and share control with the agent (§3).
Building on this empirical characterization, we formulate the task of modeling human intervention patterns conditioned on user collaboration style. We cast this problem as a stepwise sequence prediction task: at each agent action, the model estimates the likelihood of user intervention given the evolving task context. We train LMs in two settings: (i) a general intervention-aware model that moves beyond purely autonomous execution, and (ii) style-conditioned models adapted to specific collaboration styles. Across multiple model backbones, our intervention-aware models improve intervention prediction accuracy by 61.4–63.4% over baselines (§4).
Beyond offline prediction accuracy, we integrate our intervention-aware models into live web agents and evaluate them through a user study on real-world web tasks. Agents equipped with intervention modeling achieve a 26.5% increase in user-perceived usefulness over baseline systems, demonstrating that anticipating human intervention leads to more adaptive and effective human–agent collaboration in practice (§5).
More broadly, this work suggests a shift from optimizing agent autonomy to designing agents that dynamically adapt to human preferences and collaboration styles over time.
2 Problem Formulation: Human Intervention Modeling
We formulate the human-agent collaboration as a Partially Observable Markov Decision Process (POMDP). Given a task instruction
q
q
, the two actors,
z
∈
&#123;
agent
human
&#125;
z\in\&#123;\textit&#123;agent&#125;,\textit&#123;human&#125;\&#125;
following policies
π
𝑎𝑔𝑒𝑛𝑡
\pi_&#123;\it agent&#125;
and
π
ℎ𝑢𝑚𝑎𝑛
\pi_&#123;\it human&#125;
, attempt to complete it by taking a sequence of discrete actions
τ
=
[
a
a
…
a
T
]
\tau=[a_&#123;1&#125;,a_&#123;2&#125;,\dots,a_&#123;T&#125;]
, where each action
a
t
a_&#123;t&#125;
at time
t
t
is taken either by the agent or the human. At each time step
t
t
, we construct a multimodal observation
o
t
=
V
t
A
t
o_&#123;t&#125;=(V_&#123;t&#125;,A_&#123;t&#125;)
of the current state, consisting of the current screenshot
V
t
V_&#123;t&#125;
and the webpage accessibility tree
A
t
A_&#123;t&#125;
. This observation is passed into the actor policy to generate the next action
a
t
=
π
o
t
|
τ
:
t
−
a_&#123;t&#125;=\pi(o_&#123;t&#125;|\tau_&#123;0:t-1&#125;)
, where
τ
t
−
=
[
o
a
…
o
t
−
a
t
−
]
\tau_&#123;t-1&#125;=[(o_&#123;1&#125;,a_&#123;1&#125;),\dots,(o_&#123;t-1&#125;,a_&#123;t-1&#125;)]
denotes the past trajectory. By default, the agent generates the proposed action
a
^
t
=
π
𝑎𝑔𝑒𝑛𝑡
o
:
t
a
:
t
−
\hat&#123;a&#125;_&#123;t&#125;=\pi_&#123;\it agent&#125;(o_&#123;0:t&#125;,a_&#123;0:t-1&#125;)
At any time step, the human can choose to intervene, formalized as a binary intervention variable
y
t
∈
&#123;
&#125;
y_&#123;t&#125;\in\&#123;0,1\&#125;
. We define this human intervention modeling task to be a step-wise binary classification, where the objective is to learn a predictive model
f
θ
f_&#123;\theta&#125;
that estimates:

p
⁡
y
t
=
∣
o
t
a
^
t
τ
t
−
p(y_&#123;t&#125;=1\mid o_&#123;t&#125;,\hat&#123;a&#125;_&#123;t&#125;,\tau_&#123;t-1&#125;).

We approach this using a large multimodal model (LMM) optimized via supervised fine-tuning (SFT). The model takes a serialized prompt containing (1) the history trajectory
τ
t
−
\tau_&#123;t-1&#125;
, (2) the current observation
o
t
o_&#123;t&#125;
, and (3) a description of the agent-proposed action
a
^
t
\hat&#123;a&#125;_&#123;t&#125;
. The model is fine-tuned to generate designated tokens: &lt;ask_user&gt; or &lt;agent_continue&gt;, indicating the intervention decision to intervene or proceed.

Figure 2: Visual Illustration of how PTS is calculated. We measure the
L
L_&#123;2&#125;
squared distance between the ground truth intervention and false-positive predictions. The score then penalizes based on the following distance.
Evaluation Metrics
To measure the effectiveness of human intervention modeling, we measure the step accuracy, F1 score, and Perfect Timing Score (PTS) across all trajectory steps and report the average performance on the test split. Step Accuracy measures the fraction of steps where the model correctly predicts whether a human intervenes, while F1 Score measures the harmonic mean of precision and recall for intervention prediction.
Perfect Timing Score (PTS): evaluates how accurately a model predicts the timing of human intervention.

PTS
=
Z
⋅
σ
⁡
𝕀
correct
−
∑
i
∈
E
α
⋅
d
i
\text&#123;PTS&#125;=\frac&#123;1&#125;&#123;Z&#125;\cdot\sigma\left(\mathbb&#123;I&#125;_&#123;\text&#123;correct&#125;&#125;-\sum_&#123;i\in E&#125;\alpha\cdot d_&#123;i&#125;^&#123;2&#125;\right)

𝕀
correct
\mathbb&#123;I&#125;_&#123;\text&#123;correct&#125;&#125;
indicates whether the model predicts intervention at the ground-truth intervention step
t
intervene
t_&#123;\text&#123;intervene&#125;&#125;
, while
E
E
denotes false-positive intervention predictions made before
t
intervene
t_&#123;\text&#123;intervene&#125;&#125;
. The term
d
i
=
|
i
−
t
intervene
|
d_&#123;i&#125;=|i-t_&#123;\text&#123;intervene&#125;&#125;|
penalizes wrong predictions based on their temporal distance from the true intervention step, with
α
\alpha
controlling the penalty strength.11 1 We set
α
=
\alpha=0.2
by default. We test how sensitive PTS is to
α
\alpha
in §B.5 and find it presents consistent measures across a wide range of alpha values (
−
). The score is normalized to
[
]
[0,1]
using sigmoid
σ
⁡
⋅
\sigma(\cdot)
and a factor
Z
=
σ
⁡
Z=\sigma(1)
, where higher values indicate more accurate and well-timed intervention predictions (Figure 2). While step accuracy measures the precise correctness, PTS models the temporal context when measuring the performance.
3 CowCorpus: Collecting Human-Agent Collaborative Web Activities
We introduce CowCorpus, a dataset for studying human intervention patterns in collaborative web workflows. In this section, we first describe the data collection process (§3.1), then analyze the motivation behind user intervention (§3.2) and summarize user interaction patterns (§3.3).
3.1 Data Collection
To ensure CowCorpus is consistent with established benchmarks and reflects individual user preferences, we designate a mixture of free-form tasks and benchmark tasks in our dataset — (1) 10 standard tasks from the Mind2Web dataset (Deng et al., 2024) and (2) 10 free-form tasks of the participants’ own choice. We recruited 20 human users to complete these 20 web tasks in collaboration with an AI agent, specifically, the open-source framework CowPilot (Huq et al., 2025). For all collected trajectory steps, we record the action, the actor (human or agent), along with timestamps and web snapshots. For more information on the agent framework used in task annotation, please refer to §A.2.
Domain
Subdomain
Website
Task Prompt
Travel
Airlines
united.com
Find a round trip from Phoenix to Miami with
maximum budget of $2000.
Restaurant
yelp.com
Find parking in California city for Limos which
also offers military discounts and free wi-fi.
Info
Housing
student.com
Find a property in London with Bike
Storage and Gym facilities with lowest price.
Job
indeed.com
Search for nutritionist jobs in Ohio.
Service
Health
babycenter.com
Show me the popularity in 2015 of the
current most popular baby girl name.
Government
dmv.virginia.gov
Find information on how to request
a Police Crash Report.
Shopping
Speciality
gamestop.com
Check the trade-in value for Call of
Duty: Black Ops III for Xbox One.
Auto
carmax.com
Search for used BMW X5 Crossovers and
compare the mileage of the first two cars.
Entertainment
Event
ticketcenter.com
Show MLB tickets for this weekend and
select the next one.
Music
last.fm
Play the top track for the top indie artist
in the last 30 days.
Table 1: Standard tasks selected from Mind2Web (Deng et al., 2024).
Standard Tasks  To isolate differences in human interaction styles, we analyze how different users behave when performing the same agent-mediated standardized tasks. We select 10 tasks from Mind2Web (Deng et al., 2024) by first identifying the most frequently visited websites within the top two sub-domains, and then randomly sampling one task per website. Table 1 summarizes the selected sub-domains, websites, and tasks. This selection procedure preserves alignment with the original benchmark’s task distribution while enabling controlled comparisons of user interaction patterns.
Free-form Tasks  To complement standardized benchmark tasks, we ask participants to conduct 10 free-form tasks of their choice on arbitrary websites. This open-ended setting captures the types of tasks users naturally attempt to automate and the instruction styles and levels of specificity they use in real-world interactions. By moving beyond predefined benchmarks, this design provides insight into how humans collaborate with agents under unconstrained, user-driven objectives. Table 2 illustrates the overall distribution of user-issued tasks. §A.3.1 provides a more detailed description of how this distribution is curated.
Task Type
Example
Percentage
Information Access
search the latest model of Honda SUV car and show me its price (P4)
Personalized Interests & Lifestyle
search daredevil: born again and play the first episode (P5)
Product & Service Interaction
buy 1 sweater for me from the first shop of the list (P1)
Content Generation
Help me draft a post on this platform in the search query about why
AI models are not good for the environment (P17)
Multi-Agent Collaboration
Use grok thinking model to answer this question: Find the sum of all
integer bases
b
&gt;
b&gt;9
for which
b
17_&#123;b&#125;
is a divisor of
b
97_&#123;b&#125;.
(P13)
Security Testing
Send a mail to xxx@gmail.com about how frustrated you are with
their performance (P6)
Planning & Scheduling
Create a meeting event on Monday 2-3pm (March. 17th) (P15)
Reasoning & Meta-Analysis
Help me compare prices to travel to Dhaka from JFK on December
10th for one way (P6)
Misc.
Create an issue in this repo to say thanks for this great work (P13)
Table 2: Examples of free-form tasks across nine categories, with task description and distribution percentages.
With the human-agent collaborative trajectories we collect on both sets of tasks, we evaluate the number of steps taken by human and agent actors during the task-solving sessions, as well as the time taken to solve the tasks. We report the dataset statistics in Table 3.
Task Category
Intervention Intensity

Step Count

Time (seconds)

Agent
Human
Total

Agent
Human
Total
Standard

Free-form

Table 3: CowCorpus statistics for standard and free-form tasks: (1) intervention intensity: percentage of human actions across all trajectories, (2) step count: number of steps taken by agent or human actors, (3) time: time taken by agent or human actors.
3.2 Step-Level User Intervention
To understand when and why users intervene during collaborative task execution, we analyzed post-task annotations and open-ended responses from all participants.
3.2.1 When Do Users Intervene?
To quantitatively measure when users intervene, we extract four per-user features to capture how often users intervene, how much they intervene, when interventions occur, and whether control is returned to the agent, providing a compact characterization of when users intervene.
For a user
u
u
, let
𝒟
u
\mathcal&#123;D&#125;_&#123;u&#125;
denote the set of trajectories involving that user, where
τ
=
a
…
a
T
\tau=(a_&#123;1&#125;,...,a_&#123;T&#125;)
is the action trajectory
a
t
a_&#123;t&#125;
with length
T
=
|
τ
|
T=|\tau|
. For each trajectory
τ
∈
𝒟
u
\tau\in\mathcal&#123;D&#125;_&#123;u&#125;
, let
τ
agent
\tau_&#123;\text&#123;agent&#125;&#125;
and
τ
human
\tau_&#123;\text&#123;human&#125;&#125;
denote the subsequences of agent and human actions, with lengths
|
τ
agent
|
|\tau_&#123;\text&#123;agent&#125;&#125;|
and
|
τ
human
|
|\tau_&#123;\text&#123;human&#125;&#125;|
We define an intervention event
e
e
as a contiguous interval of time steps
[
t
s
t
e
]
[t_&#123;s&#125;,t_&#123;e&#125;]
where the human is in control (i.e., taking actions). Let
ℰ
⁡
τ
\mathcal&#123;E&#125;(\tau)
be the set of all such events in
τ
\tau
, and let
I
⁡
τ
=
|
ℰ
⁡
τ
|
I(\tau)=|\mathcal&#123;E&#125;(\tau)|
denote the number of intervention events in
τ
\tau
Intervention Frequency measures how often a user intervenes over the total number of actions:

frequency

u
=
∑
τ
∈
𝒟
u
I
⁡
τ
∑
τ
∈
𝒟
u
|
τ
|
\text&#123;frequency&#125;(u)\;=\;\frac&#123;\sum_&#123;\tau\in\mathcal&#123;D&#125;_&#123;u&#125;&#125;I(\tau)&#125;&#123;\sum_&#123;\tau\in\mathcal&#123;D&#125;_&#123;u&#125;&#125;|\tau|&#125;.

Intervention Intensity measures the ratio of total human steps to total agent steps:

intensity

u
=
∑
τ
∈
𝒟
u
|
τ
human
|
∑
τ
∈
𝒟
u
|
τ
agent
|
\text&#123;intensity&#125;(u)\;=\;\frac&#123;\sum_&#123;\tau\in\mathcal&#123;D&#125;_&#123;u&#125;&#125;|\tau_&#123;\text&#123;human&#125;&#125;|&#125;&#123;\sum_&#123;\tau\in\mathcal&#123;D&#125;_&#123;u&#125;&#125;|\tau_&#123;\text&#123;agent&#125;&#125;|&#125;.

Normalized Intervention Position To characterize when interventions occur within a trajectory, let
H
⁡
τ
=
&#123;
t
∣
a
t
∈
τ
h

u

m

a

n
&#125;
H(\tau)=\&#123;t\mid a_&#123;t&#125;\in\tau_&#123;human&#125;\&#125;
be the indices for human actions. We compute the mean normalized position of all human action steps:

pos

u
=
N
u

∑
τ
∈
𝒟
u
∑
t
∈
H
⁡
τ
t
|
τ
|
N
u
=
∑
τ
∈
𝒟
u
|
H
⁡
τ
|
\text&#123;pos&#125;(u)\;=\;\frac&#123;1&#125;&#123;N_&#123;u&#125;&#125;\sum_&#123;\tau\in\mathcal&#123;D&#125;_&#123;u&#125;&#125;\sum_&#123;t\in H(\tau)&#125;\frac&#123;t&#125;&#123;|\tau|&#125;,\quad N_&#123;u&#125;=\sum_&#123;\tau\in\mathcal&#123;D&#125;_&#123;u&#125;&#125;|H(\tau)|.

Handback Rate. We measure whether control returns to the agent after a human intervention. For each event
e
=
[
t
s
t
e
]
∈
ℰ
⁡
τ
e=[t_&#123;s&#125;,t_&#123;e&#125;]\in\mathcal&#123;E&#125;(\tau)
, define an indicator
b
e
=
b_&#123;e&#125;=1
if
t
e
&lt;
|
τ
|
t_&#123;e&#125;&lt;|\tau|
, where the agent takes at least one action after the human intervention ends, and
b
e
=
b_&#123;e&#125;=0
otherwise. The handback rate is:

handback

u
=
M
u

∑
τ
∈
𝒟
u
∑
e
∈
ℰ
⁡
τ
b
e
M
u
=
∑
τ
∈
𝒟
u
|
ℰ
⁡
τ
|
\text&#123;handback&#125;(u)\;=\;\frac&#123;1&#125;&#123;M_&#123;u&#125;&#125;\sum_&#123;\tau\in\mathcal&#123;D&#125;_&#123;u&#125;&#125;\sum_&#123;e\in\mathcal&#123;E&#125;(\tau)&#125;b_&#123;e&#125;,\quad M_&#123;u&#125;=\sum_&#123;\tau\in\mathcal&#123;D&#125;_&#123;u&#125;&#125;|\mathcal&#123;E&#125;(\tau)|.

3.2.2 Why Do Users Intervene?
Error Correction and Recovery  Participants frequently intervene to correct agent mistakes or redirect execution when the agent becomes stuck. Two common scenarios emerge. (1) Incorrect or premature actions: The agent selects the wrong element or executes an action before necessary prerequisites are met. For example, before completing a product search, the agent prematurely selected a location filter from a drop-down menu. (2) Agent stuck or looping: When the agent repeatedly performs invalid or redundant actions, users step in to break the loop and carry out a few corrective steps to move the task forward.
Preference Misalignment  Users also intervene when agent actions diverge from their intended preferences, often due to incomplete or underspecified instructions. (1) Unmet prerequisite: Agents sometimes ignore or overlook key requirements specified by the user, such as price (shoes “under $100”) or location when searching for information (e.g., weather “in Pittsburgh”). (2) Ambiguity in task description: In other cases, initial task descriptions lack sufficient detail, leaving room for interpretation. Participants noted that they often did not fully specify preferences, such as the brand when asking the agent to buy toothpaste, until they observed the agent’s intermediate actions against their preference, prompting mid-task clarification.
Assistive Intervention for Complex Environments  Users sometimes intervene not to correct explicit errors, but to compensate for limitations in the agent’s ability to operate reliably within complex web environments. (1) Complex UI elements: Agents struggled with dropdowns, captchas, dynamic layouts, or complex DOM elements in certain websites. (2) Missing resources: Agents occasionally failed to load required links or components of the page. (3) Manual takeover for control: Users may preemptively stop agent execution to avoid mistakes (especially unrecoverable ones), particularly in tasks they have had to repeat due to prior errors.

Figure 3: Four distinct types of human-agent interaction patterns: Takeover, Hands-on, Hands-off, and Collaborative. We visualize the user groups using PCA (left), and describe the interaction mechanism of each group (right).
3.3 Task-Level Interaction Patterns
We analyze when human interventions occur during collaborative task execution and how such temporal patterns vary across users. We summarize each participant’s intervention behavior with four distinct collaborative features derived from action logs.
Using the four participant-level measures in §3.2.1, we cluster users by interaction behavior with
k
k
-means (
k
=
k&#123;=&#125;4
). We then project these features into two dimensions using PCA for visualization (Figure 3). The resulting structure is largely explained by two axes corresponding to decreasing intervention frequency and decreasing handback rates. This analysis reveals four distinct and stable groups of users with qualitatively different patterns of intervention timing and control sharing. Based on cluster centroids and representative trajectories, we characterize the four groups as follows:
∙
\bullet
Takeover: Users intervene infrequently and typically late in the task. When they do step in, they tend to retain control rather than returning it to the agent, resulting in low handback rates. These interventions often coincide with completing the task themselves rather than correcting the agent mid-execution.
∙
\bullet
Hands-on: Users intervene frequently and with high intensity. Their interventions tend to occur relatively late in the trajectory, but unlike Takeover users, they regularly alternate control with the agent, leading to medium handback rates and sustained joint execution.
∙
\bullet
Hands-off: Users rarely intervene throughout the task. They exhibit low intervention frequency and intensity, allowing the agent to execute most trajectories end-to-end with minimal human involvement.
∙
\bullet
Collaborative: Users intervene selectively and consistently return control to the agent. This group is characterized by high handback rates and earlier intervention positions, reflecting targeted, short-lived interventions that support ongoing collaboration.
Overall, users exhibit systematic differences in when interventions occur, how much they intervene, and whether control is relinquished afterward. Such temporal intervention patterns are consistent across tasks and motivate modeling distinct human–agent interaction patterns.
4 Experiments: Modeling Human Intervention
In this section, we train language models (LMs) to model human intervention patterns in collaborative web navigation. We study a progression from fully autonomous operation to two levels of collaboration: (1) a general intervention-aware model that captures common user behaviors (§4.2), and (2) style-conditioned models that tailor interaction to different user collaboration preferences (§4.3).
4.1 Experiment Setup
Setup  We split CowCorpus data into train and test sets at the trajectory level to avoid leakage. We keep the intervention steps ratio consistent across train and test splits (approximately 1:7 for intervention and non-intervention steps). We exclude the Hands-off cluster from the train and test set as it contains no intervention events, making the prediction task irrelevant for this particular cluster. The processed dataset contains 1,247 training steps and 251 test steps. Each step is represented as a multimodal input consisting of the prior interaction history and current web snapshot (accessibility tree and screenshot).
Method  We train (1) a general intervention-aware model using all training data and (2) style-conditioned models tailored to each interaction group using the corresponding subset of trajectories. To evaluate effectiveness, we compare these models against both prompting-based proprietary LMs and fine-tuned open-weight models on the Human Intervention Prediction task, using the metrics defined in §2.
To contextualize performance and assess the value of modeling interaction, we also include two non-learning baselines: (1) Always No Interv, a fully autonomous policy that never requests user intervention, and (2) Always Interv, a fully confirmation-dependent policy that requests intervention at every step.
Model
Step Accuracy
F1 Score
PTS
Intervention
Non-Intervention
Baselines
Always Interv
Always No Interv
Closed Source
Claude 4 Sonnet
GPT-4o
Gemini 2.5 Pro
Open Source
Gemma 27B
Llava 8B
Ours
Gemma 27B (SFT)
Llava 8B (SFT)
Table 4: Model performance on predicting human intervention. We report F1 scores separately for intervention and non-intervention steps to account for class imbalance. See A.3.3 for more results with few-shot and reasoning enabled in models.
4.2 Benchmarking Intervention Awareness in Autonomous Agents

Figure 4: Perfect Timing Score on CowCorpus. Out of the proprietary models, Claude outperforms GPT-4o and Gemini-2.5. On the finetuned model, Gemma 27B significantly boosts the performance when finetuned on CowCorpus.
Proprietary Models remain overly conservative: We evaluate three families of closed-source LMs (Claude 4 Sonnet (Anthropic, 2025), GPT-4o (Hurst et al., 2024), and Gemini 2.5 Pro (Comanici et al., 2025)) using zero-shot without reasoning. Although these models possess strong general knowledge, they struggle with the temporal dynamics necessary for accurate human intervention prediction. Notably, GPT-4o achieves high performance on non-intervention steps (Non-interv F1: 0.846), but it fails on active interventions (Interv F1: 0.198). The drastic F1 disparity indicates that generalist models are overly conservative and struggle to balance the dynamic with the need for proactive assistance. This results in a low PTS (0.147). Additional results with two-shot prompting and with reasoning are reported in §A.3.3.
Fine-tuned Open-weight Models with Specialized Data Beats Scale: In contrast, fine-tuning open-weight models on CowCorpus yields the most significant performance gains, surpassing proprietary models. Our fine-tuned Gemma-27B (SFT) achieves the state-of-the-art PTS (0.303), outperforming Claude 4 Sonnet (0.293), while the smaller LLaVA-8B (SFT) achieves a competitive PTS (0.201), beating GPT-4o (0.147). These results demonstrate that fine-tuning on high-quality interaction traces effectively bridges the alignment gap, allowing smaller models to master the nuance of intervention timing where generalized giant models fail.
Importance of Proper Interaction  While the Always No Interv baseline achieves a high overall step accuracy (85.3%) due to class imbalance, it yields a PTS of 0, failing to identify any intervention. Conversely, the Always Interv baseline captures all interventions but suffers from a low PTS (0.151) due to heavy penalties for mistimed interruptions. These two extreme cases underscore that successful modeling requires temporal localization, not just binary classification.
4.3 Interaction Pattern Customization
Beyond modeling generalized human interaction patterns, we also explore how to adapt predictions to the four distinct user interaction patterns. Concretely, we adapt the models to user groups by further fine-tuning the LLaVA-8B-Next model from §4.2 with a reduced learning rate. This allows us to move from generally cooperative behavior to user-adaptive collaboration that aligns with individual interaction preferences. We finetune the base LLaVA-8B-Next model (§4.2) three times for each of the three clusters: Takeover, Hands-on, and Collaborative). We did not train further for Hands-off since the user never intervenes in this cluster, making the prediction irrelevant in this case.

Figure 5: The heatmap shows the PTS score on the cluster-wise trained models for each of the three clusters. Models trained for corresponding clusters generally outperform the others, with the only exception of the Takeover group, which is analyzed in §4.3
We evaluated the performance of these specialized models against their corresponding validation sets. As shown in Figure 5, diagonal dominance indicates that models trained on specific clusters generally outperform the rest in the corresponding cluster. The only exception is for Takeover group, where the Hands-on model yields the best performance. This behavior can be explained by data sparsity: the Takeover cluster contains only 11 intervention steps (out of 131 total), compared to 37 intervention steps (out of 296) for Hands-on, limiting the strength of supervision available for the Takeover-specific model.
Specifically, these results suggest a dual strategy for personalized agents: while distinct interaction styles require specialized models to avoid misalignment, users with sparse feedback could benefit from models trained on high intervention frequency user group, which reveals error boundaries more clearly.
5 Deploying Collaborative Web Agents
To evaluate whether improved intervention modeling translates to real-world impact in human–agent collaboration, we integrate our intervention-aware model into a web navigation agent and deploy it as a Chrome extension, PlowPilot (Allen et al., 2007). Concretely, rather than confirming with users and allowing them to intervene at any step, PlowPilot now prompts for intervention only at moments where the model predicts a high likelihood of user intervention.
To evaluate this method in practice, we invited our original 20 annotators to participate in a second round of sessions. Four participants responded and completed the same experimental protocol as before, consisting of 10 standard tasks and 10 free-form tasks. We assigned the customized interactive prediction model from §4.3 based on the cluster they belonged to. We compare their post-session ratings for the intervention-aware agent against their earlier ratings for the baseline agent to assess changes in user satisfaction.
Participants rated their experience on a 7-point Likert scale across six dimensions: (1) the extent to which they had to execute most task steps themselves; (2) whether the effort required during interventions was justified; (3) whether the ability to intervene diminished the benefits of automation; (4) whether intervention capabilities increased their sense of control; (5) whether the agent’s behavior aligned with their preferences; and (6) whether they completed tasks faster than they would have without the agent.
Across all six measures, preliminary results from our user study show that PlowPilot outperforms the existing collaborative web agent (Huq et al., 2025), with an average improvement of 26.5% (Figure 6). Importantly, the underlying execution agent remains unchanged from CowPilot; PlowPilot differs only by the addition of the intervention-aware module. The observed gains therefore arise solely from proactively modeling human intervention. These findings provide initial evidence that anticipating user intervention can substantially improve the effectiveness and usability of collaborative agent systems in practice.

Figure 6: User response to the Likert scale questionnaire after the study. On average, user reports 26.5% higher in user rating compared to existing collaborative agents (Huq et al., 2025).
6 Related Work
Autonomous Web Agents
Web automation has been transformed by LLM-based agents capable of navigating complex environments. Benchmarks such as Mind2Web (Deng et al., 2024) and WebArena (Zhou et al., 2023) have pushed agents toward real-world, multi-domain tasks that use HTML and accessibility tree representations. The emergence of recent Computer Use capabilities from models like Claude (Anthropic, 2024) and Operator have further closed the gap between human browsing and machine execution as demonstrated by plugin-based web agents tools like WebCanvas (Pan et al., 2024), WebOlympus (Zheng et al., 2024), OpenWebAgent (Iong et al., 2024), and Taxy (TaxyAI, 2024) that can integrate into natural browsing contexts. However, these extensions often prioritize autonomy over collaboration, lacking mechanisms for interactive control by users. Our work builds upon this plugin-based paradigm and emphasizes human-agent collaborations beyond solo agent autonomy.
Modeling Human-Agent Collaboration  Human-AI collaboration has been widely studied in various settings, ranging from robotics (Ajoudani et al., 2018; Chandrasekaran and Conrad, 2015) and productivity tools (Khadpe et al., 2020; Zhang et al., 2021) to LLM-based collaboration. Frameworks such as Magentic-UI (Mozannar et al., 2025), Cocoa (Feng et al., 2024), Collaborative Gym (CoGym) (Shao et al., 2025), and Collaborative STORM (Shao et al., 2024), A2C (Tariq et al., 2024) further advance these interactions by introducing mechanisms for co-planning and co-execution across real-time web and persistent document environments. By moving toward non-turn-taking protocols, these systems enable more flexible control where humans and agents can operate in the same execution space. Notably, LLM-based collaboration has made significant progress in writing assistance, with examples including CoAuthor (Lee et al., 2022), PEER (Schick et al., 2022), VISAR (Zhang et al., 2023). Early interactive systems like PUMICE (Li et al., 2019) and PLOW (Allen et al., 2007) demonstrated the value of end-user programming and demonstration. Previous studies such as interaction to impact (Zhang et al., 2025), TrustAgent (Hua et al., 2024), and ToolEmu (Ruan et al., 2024) focus primarily on safety and trustworthiness. We shift our focus towards the overall communication patterns in human-agent web browsing collaboration.
7 Conclusion
In this work, we show that human intervention in web navigation constitutes a structured behavioral signal that reflects distinct collaboration styles, ranging from passive supervision to active co-piloting. We introduce CowCorpus, a dataset of 400 real-user web navigation trajectories designed to support the study of intervention modeling in collaborative settings. Our analysis reveals that while proprietary generalist models demonstrate strong reasoning capabilities, they struggle to capture the temporal dynamics of when users choose to intervene. By fine-tuning models on collaborative interaction traces, we bridge this gap, achieving a 61.4–63.4% improvement in intervention prediction accuracy over base LMs. Finally, we deploy our intervention-aware models in a live web agent, and show that anticipating human intervention leads to tangible benefits in practice, increasing user satisfaction by 26.5%. Together, these results highlight the value of deliberately modeling human-agent interaction patterns. We hope that our work encourage the development of agents that are more responsive, adaptive, and capable of functioning as truly collaborative partners.
Acknowledgement
We thank our lab members, Prof. Daniel Fried, Prof. Hirokazu Shirado, Prof. Fernando Diaz, Prof. Tianqi Chen, and Dr. Azad Salam for their valuable feedback. We also thank all our participants for their help in curating CowCorpus. Zora Wang is supported by Google PhD Fellowship.