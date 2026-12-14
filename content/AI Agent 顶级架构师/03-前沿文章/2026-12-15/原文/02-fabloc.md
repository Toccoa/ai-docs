# 原文存档｜FABLoc: Forward Alarm Triggering and Backward Error Localization for Online Auditing

> 来源：arXiv 2612.17924　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.17924
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Multi-agent systems solve complex tasks through sustained interaction, yet local errors can propagate through execution and ultimately cause task failure.
Most prior work relies on post-hoc failure attribution using complete trajectories, thereby preventing failures from being detected during execution.
Recent studies have begun to audit trajectories online during execution.
With only a growing prefix available, evidence revealing a decisive error may not emerge until later steps.
Existing online approaches to general task failures either identify the alarmed step as the error or return alarm and localization in a single prediction, leaving their temporal gap implicit.
To address this gap, we propose FABLoc, a coupled two-stage framework that decomposes online auditing into forward alarm triggering and backward error localization.
Based on step representations from a frozen text encoder, the forward stage compares each observed state with its normal prediction and models the first alarm from the increase in evidence over its preceding maximum.
The backward stage matches observed deviations to candidate states in the prefix and selectively aggregates their support to localize the decisive error.
Selective gradient coupling allows localization supervision to refine the representations used for alarm triggering.
On AFTraj-2K, FABLoc improves Exact-F1 by 7.89 points and reduces ASS by about 51% over AgentForesight-7B, while achieving an auditing latency of 0.0147 s/step.
It also achieves the best performance on Who&When.

Peking University, Beijing, China

2601210850@stu.pku.edu.cn, yifanwu@pku.edu.cn,
2401112012@stu.pku.edu.cn, li.ying@pku.edu.cn

Code — https://github.com/taiyu-zhu/FABLoc

### Introduction

Multi-agent systems solve complex tasks through sustained interactions among
agents (Wu et al. 2024; Hong et al. 2024; Li et al. 2023). Because each step can
shape later actions, a local error may affect many subsequent
steps (Cemri et al. 2025; Zhang et al. 2025b; Zhu et al. 2026b). Failure
attribution therefore seeks to identify the decisive error in a failed
trajectory (Zhang et al. 2025b; Zhu et al. 2026b; Chen et al. 2026). Existing
methods predominantly operate post hoc, analyzing completed executions through
log analysis, learned localization, replay, or verification through
interventions (Zhang et al. 2025b; Zhu et al. 2026b; Ma et al. 2025a; Xia et al. 2026; Ge et al. 2025; Wang et al. 2026). As shown in
Figure 1A, such attribution explains a failed run, but cannot
avoid the cost of subsequent erroneous execution.

Online auditing instead operates during execution. At step tt, an auditor
must decide from the growing prefix whether the available evidence warrants
stopping the system. If it raises an alarm, it must also identify the decisive
error within that prefix. This shift exposes a question that does not arise in
post-hoc attribution: should the step that provides enough evidence to stop
execution also be treated as the step where the failure began?

Figure 1: 
Online auditing. (A) Post-hoc attribution follows completion.
(B) Prior online approaches to general task failures either identify the alarmed
step as the error or return both decisions within one prediction. (C) FABLoc separates forward alarm
triggering from backward error localization.

The two positions need not coincide. Figure 1B illustrates
the distinction: a decisive error may occur at k⋆k^, while its effect
becomes clear only after subsequent agents act on
it (Cemri et al. 2025; Wang et al. 2026; Li et al. 2026). Waiting for this evidence
can make the alarm more reliable, but the step revealing the failure may then
reflect a downstream consequence rather than its origin.
Triggering too early creates the opposite problem because the decisive error
may not yet be visible. Online auditing must consequently answer two related
temporal questions. Forward alarm triggering asks when the observed evidence
is sufficient to trigger an alarm. Backward error localization asks where that
evidence originated within the visible prefix. Existing online methods detect
abnormal executions or forecast failure risk, but lack a dedicated backward
localization process (Shen et al. 2026; Zhao et al. 2026).
AgentForesight may instead return an earlier error position, but produces alarm
and localization within a single per-prefix generative
verdict (Zhang et al. 2026). Evidence used to justify an alarm
and evidence used for localization are therefore not modeled through separate
processes.

We propose FABLoc, a coupled two-stage framework that explicitly
models these decisions, as shown in Figure 1C. The forward
stage predicts the normal state at each step and treats an increase over the
preceding maximum evidence score as newly emerging risk. It then models the
first alarm as a sequential event conditioned on all preceding steps having
continued. After an alarm, the backward stage matches the observed deviations
against candidate states in the visible prefix and aggregates their support to
localize the decisive error. The two stages share latent state representations,
allowing localization supervision to encourage the separation of the decisive
error from its downstream consequences and refine the representation used for
alarm triggering. To stabilize this coupling, staged warmup first establishes the
normal state reference, after which selective gradients propagate localization
feedback through the shared states while keeping the deviation evidence
detached.

FABLoc achieves the best overall Exact-F1 on AFTraj-2K (Zhang et al. 2026)
and the best localization accuracy on Who&When (Zhang et al. 2025b). On
AFTraj-2K, it improves Exact-F1 by 7.89 points over AgentForesight-7B and
achieves an auditing latency of 0.0147 s/step.

Our contributions are summarized as follows.

• 
We formulate online auditing as forward alarm triggering followed by
backward error localization, explicitly representing the possible temporal
gap between sufficient alarm evidence and the decisive error.

• 
We develop FABLoc with sequential modeling of the first alarm, backward
evidence matching, staged warmup, and selective gradient coupling between
its two stages.

• 
We evaluate FABLoc on AFTraj-2K and Who&When. Main comparisons,
ablations, and fixed alarm analysis show improved exact localization,
effective use of delayed evidence, and low auditing latency.

Figure 2: 
Overview of FABLoc. (a) A frozen encoder and unidirectional LSTM produce causal
step states. (b) The forward stage triggers the first alarm from deviations,
while the backward stage matches them to candidate states to localize the
decisive error. (c) Staged warmup and selective gradients couple the stages
during offline training. (d) During online inference, the forward stage runs at
each step and the backward stage once after an alarm.

### Related Work

#### Post-hoc Failure Attribution.

Post-hoc research uses completed traces to locate responsible agents or steps,
with benchmarks spanning decisive errors, error taxonomies, propagation
structures, and multiple evaluation perspectives
(Zhang et al. 2025b; Chen et al. 2026; Deshpande et al. 2025; In et al. 2026; Liu et al. 2026b; Ma et al. 2025b; Guo et al. 2026).
Methods rely on log reasoning or verification
(Zhu et al. 2026a; Qiao et al. 2026; Kong et al. 2025; Liu et al. 2026a; Barke et al. 2026),
learned temporal or internal signals
(Zhu et al. 2026b; Zhang et al. 2025a; Liu et al. 2026c; Jin et al. 2026), or structured
search over interventions, dependencies, causal relations, and hierarchies
(Ma et al. 2025a; Rafi et al. 2026; Bonagiri et al. 2026; Feng et al. 2026; Ge et al. 2025; Wang et al. 2026; Banerjee et al. 2025).
OAT retrospectively scores deviations from normal dynamics learned on
successful trajectories (Yeh et al. 2026), whereas SDBL narrows a completed
trace through scope delineation before localizing the error step
(Sun et al. 2026). Because both assume complete traces, they do not address
when a growing prefix first warrants an alarm. FABLoc extends attribution
to execution time, using only the observed prefix to decide when to trigger
an alarm and localize the decisive error.

#### Online Failure Monitoring and Auditing.

Online methods act on observed prefixes by detecting deviations from normal
execution (Shen et al. 2026; Liu et al. 2026d) or estimating prefix
failure risk to support early termination
(Zhao et al. 2026; Huang et al. 2026; Ruan et al. 2026; Sharma et al. 2026; Kale et al. 2025).
These methods focus on whether execution should stop and do not separately trace an
alarm to an earlier decisive error. CASPIAN instead attributes the origin,
bridge, and amplifier agents of adversarial cascade attacks from their
propagation paths (Venkatesh et al. 2026), rather than localizing the
decisive error step in general task failures. AgentForesight audits each prefix with a
generative model and may return a decisive error position earlier than the
alarm (Zhang et al. 2026). However, alarm triggering and error
localization remain a single generative decision. FABLoc explicitly models
their temporal gap with dedicated forward and backward stages and couples
localization supervision back into the states used for triggering.

### Preliminaries

#### MAS Trajectories.

Let 𝒩N be the agent set of a multi-agent system (MAS). For task qq, an execution trajectory is τ=(u0,u1,…,uT−1)=(u_{0},u_{1},,u_{T-1}). Each ut=(rt,et)u_{t}=(r_{t},e_{t}) records the unique acting agent rt∈𝒩r_{t}N and execution et=(at,ct)e_{t}=(a_{t},c_{t}), comprising action ata_{t} and generated content ctc_{t}. Outcome Y⁡(τ)∈{0,1}Y()\{0,1\} denotes success (11) or failure (00).

For a failed trajectory, we adopt the counterfactual formulation of Who&When (Zhang et al. 2025b). At position kk, we preserve τ<k=(u0,…,uk−1)_{<k}=(u_{0},,u_{k-1}) and rkr_{k}, replace only eke_{k} with a feasible correction e~k∈ℰk{e}_{k}E_{k}, and continue the same task with the same MAS. We consider failed trajectories for which such a correction yields success at some position and define the decisive error as the earliest such position:

| k⋆=min{0≤k<T|∃e~k∈ℰk,Y(τk←e~k)=1},k^=\{0≤ k<Tdle|{e}_{k}E_{k},Y(^{karrow{e}_{k} })=1\}, |
| (1) |
where ℰkE_{k} is the set of feasible corrections and τk←e~k^{karrow{e}_{k} } is the resulting complete trajectory. The responsible agent is rk⋆r_{k^}; successful trajectories contain no decisive error.

#### Alarm Triggering and Error Localization.

At step tt, the auditor observes only τ≤t=(u0,u1,…,ut)_{≤ t}=(u_{0},u_{1},,u_{t}) and estimates the conditional alarm probability pt=ftrigger​(τ≤t)∈[0,1]p_{t}=f_{trigger}(_{≤ t})[0,1] to decide whether execution should continue. Post-hoc attribution instead uses the full trajectory and outcome after completion. Given threshold θ, the first alarm time is

| t^=min⁡{0≤t<T|pt≥θ}.{t}=\{0≤ t<Tdle|p_{t}≥\}. |
| (2) |
If t^{t} exists, the auditor predicts failure, Y^​(τ)=0{Y}()=0, and localizes the decisive error within the observed prefix:

| k^=flocalize​(τ≤t^)∈{0,…,t^}.{k}=f_{localize}(_{≤{t} })\{0,,{t}\}. |
| (3) |
If no step crosses the threshold, it predicts success, Y^​(τ)=1{Y}()=1, and returns no localization. The predicted responsible agent is r^=rk^{r}=r_{ {k} }. For a failed trajectory, localization is exact if k^=k⋆{k}=k^, while an alarm is on-time, delayed, or premature if t^=k⋆{t}=k^, t^>k⋆{t}>k^, or t^<k⋆{t}<k^, respectively. Any alarm on a successful trajectory is false. The alarm and decisive error positions may differ.

### Methodology

FABLoc separates alarm triggering from error localization, so evidence that emerges after the decisive error can still be used to localize it. As shown in Figure 2, FABLoc consists of four parts. (a) Frozen Step Encoding. A frozen text encoder maps each execution record to a step representation. (b) Forward and Backward Auditing. The forward stage computes the conditional alarm probability ptp_{t} at each step and sets t^{t} at the first threshold crossing; the backward stage then aggregates deviation evidence over the visible prefix to localize the decisive error at k^{k}. (c) Coupled Offline Training. Staged warmup and selective gradients allow localization supervision to improve the state representation used by the forward stage. (d) Online Inference. The forward stage runs at every step, and the backward stage runs once after an alarm.

#### Frozen Step Encoding

As shown in Figure 2(a), a frozen Qwen3-Embedding-0.6B encoder (Zhang et al. 2025c) maps the textual action or content in each execution record ete_{t} to 𝐱t=Etext​(et)x_{t}=E_{text}(e_{t}), following StepFinder (Zhu et al. 2026b). Its parameters remain fixed during training and inference.

#### Forward and Backward Auditing

#### Forward Alarm Triggering

As shown in Figure 2(b), the forward stage processes the step representations in temporal order with a unidirectional LSTM (Graves 2012):

| 𝐡t=fLSTM​(𝐱t,𝐡t−1).h_{t}=f_{LSTM}(x_{t},h_{t-1}). |
| (4) |

#### Normal State Prediction.

An affine projection with layer normalization (Ba et al. 2016), gzg_{z}, produces the current latent state, while a separate affine predictor gng_{n} predicts its normal successor.
Both outputs have unit ℓ2ℓ_{2} norm:

| 𝐳t=norm⁡(gz​(𝐡t)),𝐳^t+1=norm⁡(gn​(𝐡t)).z_{t}=norm(g_{z}(h_{t})),{z}_{t+1}=norm(g_{n}(h_{t})). |
| (5) |
To learn normal dynamics, gng_{n} is trained on all transitions in successful trajectories and those satisfying t+1<k⋆t+1<k^ in failed trajectories. Let 𝒮S contain these transitions. The prediction loss is

| ℒnorm=1|𝒮|​∑(τ,t)∈𝒮[1−cos⁡(𝐳^t+1,sg⁡(𝐳t+1))],L_{norm}={1}{|S|}_{(,t)S}[1-({z}_{t+1},sg(z_{t+1}))], |
| (6) |
where sg⁡(⋅)sg() blocks gradient propagation. Within ℒnormL_{norm}, detaching 𝐳t+1z_{t+1} prevents the reference from moving to reduce this loss.

#### Evidence Increment.

For t≥1t≥ 1, the state 𝐳^t{z}_{t} predicted at step t−1t-1 represents where normal execution should arrive at step tt. We define the difference between the observed and predicted states as deviation evidence and map it to an instantaneous evidence score:

| 𝐝t=𝐳t−sg⁡(𝐳^t),st=𝐰d⊤​𝐝t+bd.d_{t}=z_{t}-sg({z}_{t}),s_{t}=w_{d}^{p}d_{t}+b_{d}. |
| (7) |
No transition-based deviation is available at the initial step, so we set 𝐝0=𝟎d_{0}=0. If the decisive error occurs at this step, later deviations can trigger an alarm and support localization back to position 00. We detach 𝐳^t{z}_{t} so alarm training updates the observed state representation and deviation scorer against a fixed normal reference. 𝐝td_{t} preserves deviation direction, allowing 𝐰dw_{d} to learn which patterns indicate failure.

Error effects may persist or accumulate, so later steps can receive larger absolute evidence scores than the step where risk first rises. Triggering directly from sts_{t} may therefore respond to accumulated downstream effects and delay the alarm. We use the largest preceding score as a reference.

| mt−1=max⁡({0}∪{sg⁡(sj)∣0≤j<t}).m_{t-1}=(\{0\}\{sg(s_{j}) 0≤ j<t\}). |
| (8) |
The evidence increment is ℓt=st−mt−1ℓ_{t}=s_{t}-m_{t-1} and is positive only when the current score sets a new positive maximum. The empty history is initialized to 00, and historical scores are detached so each step’s loss updates its current score against a fixed preceding maximum.

#### Modeling the First Alarm.

A step can be the first alarm only if all preceding steps continued. We map the evidence increment to the conditional alarm probability pt=σ⁡(ℓt)p_{t}=(ℓ_{t}), where σ is the sigmoid function. The probability that the first alarm occurs at step tt is pt​∏j=0t−1(1−pj)p_{t}_{j=0}^{t-1}(1-p_{j}).

All steps in a successful trajectory and the steps before k⋆k^ in a failed trajectory belong to the continue region. Let 𝒞⁡(τ)C() denote these steps. We suppress false and premature alarms with

| ℒcont(τ)=−∑t∈𝒞⁡(τ)log(1−pt).L_{cont}()=-_{tC()}(1-p_{t}). |
| (9) |
For a failed trajectory, steps from k⋆k^ onward form the stop region. We exponentially discount the probability of the first alarm by its delay from k⋆k^:

| ℒstop(τ)=−log∑t=k⋆T−1e−γ⁡(t−k⋆)pt∏j=k⋆t−1(1−pj),L_{stop}()=-_{t=k^}^{T-1}e^{-(t-k^)}p_{t}_{j=k^}^{t-1}(1-p_{j}), |
| (10) |
where γ>0>0 controls the delay penalty and an empty product equals 11. The continue loss already models the absence of an alarm before k⋆k^, so the product here begins at k⋆k^. We set ℒstop​(τ)=0L_{stop}()=0 for successful trajectories and define

| ℒtrigger​(τ)=ℒcont​(τ)+ℒstop​(τ).L_{trigger}()=L_{cont}()+L_{stop}(). |
| (11) |
For training set 𝒟D, the triggering objective is
ℒtrigger=𝔼τ∼𝒟​[ℒtrigger​(τ)]L_{trigger}={E}_[L_{trigger}()].

#### Backward Error Localization

As shown in Figure 2(b), the backward stage uses evidence that emerges after the decisive error to localize it within the visible prefix τ≤t_{≤ t}.

#### Matching Evidence to States.

For each evidence step j∈{0,…,t}j\{0,,t\}, candidate positions are restricted to i∈{0,…,j}i\{0,,j\}, preventing evidence from supporting a position that is future relative to step jj. Separate projections gcg_{c} and geg_{e} map the candidate state 𝐳iz_{i} and deviation evidence 𝐝jd_{j} into a common space. After unit ℓ2ℓ_{2} normalization, their matching score is

| ωj,i=cos⁡(ge​(𝐝j),gc​(𝐳i))ρ+βj−i,_{j,i}={(g_{e}(d_{j}),g_{c}(z_{i}))}+_{j-i}, |
| (12) |
where ρ>0>0 is a fixed temperature and βj−i_{j-i} is a learned scalar for the temporal gap j−ij-i. Normalizing over candidate positions gives

| αj,i=exp⁡(ωj,i)∑i′=0jexp⁡(ωj,i′)._{j,i}={(_{j,i})}{_{i^=0}^{j}(_{j,i^})}. |
| (13) |

#### Localization Objective.

For each failed trajectory, we supervise every prefix endpoint t∈{k⋆,…,T−1}t\{k^,,T-1\}. At endpoint tt, each evidence step j∈{k⋆,…,t}j\{k^,,t\} is trained to match the decisive error k⋆k^:

| ℒlocalize(t)(τ)=−1t−k⋆+1∑j=k⋆tlogαj,k⋆.L_{localize}^{(t)}()=-{1}{t-k^+1}_{j=k^}^{t}_{j,k^}. |
| (14) |
This trains every deviation from k⋆k^ onward to assign attribution mass to the same decisive error. These per-step assignments are the votes later combined during inference.
Let 𝒫P contain all such training pairs (τ,t)(,t). The localization objective is
ℒlocalize=𝔼(τ,t)∼𝒫​[ℒlocalize(t)​(τ)]L_{localize}={E}_{(,t)}[L_{localize}^{(t)}()].

#### Coupled Offline Training

As shown in Figure 2(c), offline training uses complete trajectories labeled with outcomes and k⋆k^, and couples the two auditing stages through staged optimization and selective gradients. Complete trajectories define the supervision only; every step representation and prediction still depends on the visible prefix.

#### Staged Warmup

Both forward alarm triggering and backward error localization depend on the deviation 𝐝td_{t} between the observed state 𝐳tz_{t} and predicted normal state 𝐳^t{z}_{t}. At the start of training, this normal reference is not yet reliable. The normal warmup phase therefore optimizes only ℒnormL_{norm} to learn normal transitions. We then enable ℒtriggerL_{trigger} and ℒlocalizeL_{localize} in a joint warmup phase. The localization branch receives (sg⁡(𝐳i),sg⁡(𝐝j))(sg(z_{i}),sg(d_{j})). During this phase, the forward stage learns its state representation from ℒtriggerL_{trigger} and ℒnormL_{norm}, while ℒlocalizeL_{localize} updates only the matching parameters of the backward stage.

#### Selective Gradient Coupling

After joint warmup, the localization inputs switch to (𝐳i,sg⁡(𝐝j))(z_{i},sg(d_{j})). This localization feedback updates the shared state representation through 𝐳iz_{i}, while the deviation evidence remains detached. The joint objective is

| ℒ=ℒtrigger+λnorm​ℒnorm+λlocalize​ℒlocalize,L=L_{trigger}+_{norm}L_{norm}+_{localize}L_{localize}, |
| (15) |
where λnorm>0_{norm}>0 and λlocalize>0_{localize}>0 weight the prediction of normal states and error localization, respectively.

#### Online Inference

As shown in Figure 2(d), the forward stage applies the computations above to each arriving step. The first step satisfying pt≥θp_{t}≥ becomes the alarm time t^{t}, at which FABLoc stops execution and invokes backward error localization.

#### Evidence Gating and Aggregation.

After an alarm, the backward stage runs once on τ≤t^_{≤{t} }. Training can restrict supervised evidence to steps at and after k⋆k^ because the labeled error position is known. At inference, it considers all visible evidence steps j∈{0,…,t^}j\{0,,{t}\}. The normalized score αj,i_{j,i} describes relative matching across candidate positions but does not encode the evidence strength at step jj. We therefore use the forward-stage score sjs_{j} as a soft gate and obtain

| ψi(t^)=∑j=it^σ⁡(sj)​αj,i._{i}^{({t})}=_{j=i}^{ {t} }(s_{j})_{j,i}. |
| (16) |
The gate scales each vote by its deviation strength, and the sum rewards candidate positions supported consistently by several observed deviations.
The predicted position of the decisive error is

| k^=arg​max0≤i≤t^⁡ψi(t^).{k}={argmax}_{0≤ i≤{t} }_{i}^{({t})}. |
| (17) |
An alarm produces Y^​(τ)=0{Y}()=0 together with k^{k}. If no threshold crossing occurs before execution ends, FABLoc outputs Y^​(τ)=1{Y}()=1.

### Experiments

| Method |
| Math |
| Coding |
| Agentic |
| Overall |
| Exact-F1↑ |
| ASS↓ |
| FAR↓ |
| Exact-F1↑ |
| ASS↓ |
| FAR↓ |
| Exact-F1↑ |
| ASS↓ |
| FAR↓ |
| Exact-F1↑ |
| ASS↓ |
| FAR↓ |
| [0pt][0pt]   Open Source LLMs |
| Llama3.2-3B |
| 8.28 |
| 4.93 |
| 94.83 |
| 11.76 |
| 3.17 |
| 14.81 |
| 17.44 |
| 2.28 |
| 82.46 |
| 12.76 |
| 3.57 |
| 65.09 |
| Qwen3-8B |
| 39.34 |
| 2.15 |
| 43.10 |
| 51.61 |
| 0.96 |
| 3.70 |
| 29.03 |
| 1.61 |
| 26.32 |
| 37.66 |
| 1.67 |
| 24.85 |
| [0pt][0pt]   Proprietary LLMs |
| GPT-4.1 |
| 53.10 |
| 2.78 |
| 62.07 |
| 42.86 |
| 1.89 |
| 27.78 |
| 54.26 |
| 1.02 |
| 50.88 |
| 51.68 |
| 1.86 |
| 47.34 |
| DeepSeek-V4-Pro |
| 61.97 |
| 1.98 |
| 46.55 |
| 60.61 |
| 0.87 |
| 11.11 |
| 49.66 |
| 1.11 |
| 35.09 |
| 56.58 |
| 1.43 |
| 31.36 |
| [0pt][0pt]   Specialized Baselines |
| MASC |
| 33.15 |
| 3.80 |
| 99.43 |
| 45.70 |
| 0.71 |
| 24.07 |
| 30.35 |
| 1.70 |
| 96.49 |
| 34.09 |
| 2.37 |
| 74.36 |
| ProMAS |
| 25.61 |
| 3.48 |
| 98.85 |
| 12.04 |
| 1.93 |
| 73.46 |
| 26.40 |
| 1.62 |
| 96.49 |
| 23.03 |
| 2.39 |
| 89.94 |
| AgentForesight-7B† |
| 77.36 |
| 0.96 |
| – |
| 78.87 |
| 0.18 |
| – |
| 48.70 |
| 0.54 |
| – |
| 66.44 |
| 0.59 |
| 2.37 |
| FABLoc |
| 88.56 |
| 0.08 |
| 1.72 |
| 96.80 |
| 0.00 |
| 1.23 |
| 49.09 |
| 0.68 |
| 10.53 |
| 74.33 |
| 0.29 |
| 4.54 |
Table 1: 
Results on AFTraj-2K. Exact-F1 and FAR are reported as percentages.
The best result is bold, and the second best is underlined.
† denotes results from the AgentForesight paper, which does not
report domain-level FAR.

| Method |
| Alg |
| HC |
| Step↑ |
| Agent↑ |
| ASS↓ |
| Step↑ |
| Agent↑ |
| ASS↓ |
| Llama3.2-3B |
| 18.81 |
| 44.55 |
| 2.66 |
| 4.26 |
| 29.79 |
| 11.43 |
| Qwen3-8B |
| 27.72 |
| 40.59 |
| 2.03 |
| 10.64 |
| 42.55 |
| 10.17 |
| GPT-4.1 |
| 30.69 |
| 44.55 |
| 1.31 |
| 12.77 |
| 40.43 |
| 16.35 |
| DeepSeek-V4-Pro |
| 29.70 |
| 54.46 |
| 1.83 |
| 17.02 |
| 36.17 |
| 8.73 |
| MASC |
| 26.07 |
| 40.59 |
| 2.35 |
| 17.02 |
| 45.39 |
| 8.28 |
| ProMAS |
| 27.39 |
| 48.18 |
| 2.62 |
| 18.44 |
| 44.68 |
| 11.14 |
| FABLoc |
| 32.34 |
| 60.73 |
| 2.60 |
| 23.40 |
| 45.39 |
| 10.14 |
Table 2: 
Results on the Who&When 20/80 splits. Step and Agent denote Step-Acc
and Agent-Acc (%).
The best result is bold, and the second best is underlined.
AgentForesight is omitted because its implementation is unavailable and
its reported results use a different split.

| Variant |
| Exact-F1↑ |
| ASS↓ |
| FAR↓ |
| Full FABLoc |
| 74.33 |
| 0.29 |
| 4.54 |
| [0pt][0pt] Stage |
| Forward Stage Only |
| 53.57 |
| 0.78 |
| 5.72 |
| Forward Stage + Per-step MLP |
| 69.61 |
| 0.33 |
| 5.52 |
| [0pt][0pt] Training Strategy |
| w/o Normal Warmup |
| 69.91 |
| 0.35 |
| 7.30 |
| w/o Joint Warmup |
| 71.69 |
| 0.33 |
| 4.14 |
| [0pt][0pt] Stage Coupling |
| w/o Localization Feedback |
| 54.48 |
| 0.59 |
| 5.33 |
| [0pt][0pt] Forward Stage |
| w/o Preceding Maximum |
| 72.48 |
| 0.32 |
| 5.92 |
Table 3: 
Ablation results on AFTraj-2K. The best value in each column is shown in
bold.

#### Experimental Setup

#### Datasets.

We evaluate FABLoc on two datasets. AFTraj-2K (Zhang et al. 2026) covers Math, Coding, and Agentic tasks and provides trajectory outcomes and the decisive error position k⋆k^ for each failed trajectory. We use its official training and test split.
To test FABLoc across different MAS construction settings, we also use Who&When (Zhang et al. 2025b), which contains only failed trajectories from algorithmically generated (Alg) and handcrafted (HC) MASs with annotations of k⋆k^. Following MASC (Shen et al. 2026) and ProMAS (Zhao et al. 2026), we randomly use 20% of each subset for training and the remaining 80% for testing. We train a separate FABLoc model from scratch for each subset.

#### Baselines.

(1) Open Source LLMs.
Following the prompting and online inference protocol of AgentForesight (Zhang et al. 2026), we evaluate Llama3.2-3B (Grattafiori et al. 2024) and Qwen3-8B (Yang et al. 2025).
(2) Proprietary LLMs.
Under the same protocol, we evaluate GPT-4.1 (OpenAI 2025) and DeepSeek-V4-Pro (Xu et al. 2026).
(3) Specialized Baselines.
We compare FABLoc with AgentForesight-7B (Zhang et al. 2026), MASC (Shen et al. 2026), and ProMAS (Zhao et al. 2026). AgentForesight audits each prefix with an LLM, MASC detects anomalies by reconstructing normal next executions, and ProMAS forecasts failure risk from semantic transition dynamics. MASC and ProMAS do not provide implementations, so we reimplement both from their papers and evaluate them with the same data splits and first alarm protocol.

#### Evaluation Metrics.

On AFTraj-2K, we follow the released AgentForesight evaluator (Zhang et al. 2026) and report Exact-F1, absolute step shift (ASS), and false alarm rate (FAR). Let EE be the number of failed trajectories localized exactly. Let MM and NN count failed trajectories with an incorrect localization and no alarm, respectively, and let AA count successful trajectories with a false alarm. Step precision is E/(E+M+A)E/(E+M+A) and step recall is E/(E+M+N)E/(E+M+N).
Exact-F1 is their harmonic mean and therefore penalizes false alarms, missed failures, and incorrect localization. ASS averages |k^−k⋆||{k}-k^| over failed trajectories that raise an alarm, while FAR is the fraction of successful trajectories that raise an alarm.

Who&When contains only failed trajectories, so we report step accuracy (Step-Acc), agent accuracy (Agent-Acc), and ASS following prior work (Zhang et al. 2025b; Zhang et al. 2026). Step-Acc is the fraction of all test trajectories with k^=k⋆{k}=k^, and Agent-Acc is the fraction with rk^=rk⋆r_{ {k} }=r_{k^}. A trajectory with no alarm is incorrect for both metrics. All Exact-F1, accuracy, and rate values are reported as percentages.

#### Implementation Details.

We conduct all local experiments using Python 3.12 and PyTorch 2.3.0 on Ubuntu 22.04, with CUDA 12.1 and one NVIDIA RTX PRO 6000 GPU (96 GB).
We optimize all trainable FABLoc parameters with AdamW (Loshchilov and Hutter 2017) using a learning rate of 10−310^{-3}.
On AFTraj-2K, the delay penalty is γ=0.3=0.3, and the objective weights are λnorm=λlocalize=0.1_{norm}=_{localize}=0.1.
On AFTraj-2K, 5 normal warmup and 10 joint warmup epochs precede up to 50 coupled training epochs, with early stopping based on Exact-F1 and a patience of 10 epochs. The alarm thresholds are fixed at 0.850.85 on AFTraj-2K and 0.50.5 on both the Alg and HC subsets of Who&When. FABLoc, MASC, and ProMAS are each evaluated over three seeds, and the main tables report their means. Each LLM baseline uses one deterministic complete evaluation run.

(a) Alarm timing.

(b) Fixed alarm control.

Figure 3: 
Alarm timing and backward error localization on AFTraj-2K. (a) Alarm timing
among detected failures. (b) Exact localization from the alarm step and
backward stage with FABLoc alarms fixed. Here, dd is the signed alarm offset
from the decisive error; percentages give each category’s share of detected
failures. AgentForesight is omitted because compatible alarm timestamps are
unavailable.

#### Main Results

#### AFTraj-2K.

Across all three baseline categories in Table Experiments, FABLoc achieves the highest overall Exact-F1 and lowest ASS, with the second lowest FAR.

(1) Prompted LLM auditors.
All prompted LLMs trail FABLoc in overall Exact-F1. The strongest, DeepSeek-V4-Pro, remains 17.75 points lower and has nearly seven times the FAR. On Agentic, GPT-4.1 leads with 54.26% Exact-F1, compared with 49.09% for FABLoc. General purpose LLM reasoning is therefore competitive on open ended agent execution, but does not provide the same reliability across the full benchmark.

(2) MASC and ProMAS.
Both methods make stepwise threshold decisions and use the first alarm as the predicted error position. Neither directly optimizes continued execution throughout a successful trajectory, so any isolated threshold crossing produces a false alarm. Their FAR above 74% indicates that the resulting local scores do not transfer well to strict alarm control at the trajectory level. They also provide no separate localization step for mapping evidence at a later alarm to an earlier error. In contrast, FABLoc reaches 74.33% Exact-F1 with an ASS of 0.29 and a FAR of 4.54%.

(3) AgentForesight.
Against AgentForesight-7B, the strongest specialized baseline, FABLoc improves Exact-F1 by 7.89 points and reduces ASS by about 51%, although its FAR is 2.17 points higher. The gains are concentrated on Math and Coding. On Agentic, the two methods are nearly tied in Exact-F1, and AgentForesight has a lower ASS of 0.54 compared with 0.68 for FABLoc.
At the same overall FAR of 2.37%, FABLoc achieves an Exact-F1 of 72.40%, compared with 66.44% for AgentForesight-7B.

#### Who&When.

Table 2 evaluates only failed trajectories,
removing any benefit from suppressing false alarms on successful runs. FABLoc
improves the strongest Step-Acc baseline by 1.65 points on Alg and 4.96 points
on HC, and achieves the best Agent-Acc on both subsets. Its advantage therefore
persists on a second dataset under a different evaluation setting. GPT-4.1
attains a lower ASS on Alg, with 1.31 compared with 2.60 for FABLoc, while MASC
leads on HC with 8.28 compared with 10.14. FABLoc’s gains are thus concentrated
in exact step and agent identification, while the distance of its remaining
localization errors leaves room for improvement.

#### Ablation Study

Table Experiments ablates one design at a time. Forward Stage Only
removes backward error localization and uses the alarmed step as the predicted
error position. We also replace the backward stage with a parameter-matched
per-step MLP that scores each candidate step from its own state 𝐳iz_{i},
while retaining localization supervision and gradient feedback.
Removing localization feedback keeps
𝐳iz_{i} detached throughout training, while removing the preceding
maximum uses sts_{t} directly in place of the evidence increment ℓtℓ_{t}.

The drop for the forward-only variant highlights the value of separating error
localization from alarm triggering. FABLoc’s advantage over the per-step MLP
supports using later deviations to localize earlier errors. Exact-F1 also drops
without localization feedback, suggesting that localization gradients improve
the shared representation.
The remaining ablations have smaller effects. Removing either normal warmup or
the preceding maximum lowers Exact-F1 and raises FAR, consistent with their
respective roles in establishing the normal reference before alarm learning
and controlling alarms. Joint warmup improves Exact-F1 and ASS at a FAR cost.

Figure 4: 
Exact-F1 and latency on AFTraj-2K. GPT-4.1 has no disclosed count. Latency is API wall
time for proprietary LLMs, the reported H200 measurement for
AgentForesight-7B, and RTX PRO 6000 measurements otherwise.

#### Alarm Timing and Backward Error Localization

As shown in Figure 3(a), FABLoc triggers at
k⋆k^ in 65.86% of detected failures and before it in only 3.18%.
Among its delayed alarms, FABLoc executes only 1.94 additional steps on
average before triggering an alarm.
Llama3.2-3B and MASC mostly raise alarms before the decisive error is visible.
ProMAS raises 51.60% of its alarms after the decisive error, and its lack of
backward localization prevents it from recovering those earlier errors.
FABLoc has the lowest share
of premature alarms among detected failures, while its delayed alarms remain available to
the backward stage.

As shown in Figure 3(b), we isolate the backward
stage by holding the FABLoc checkpoints, detected trajectories, and alarm times
fixed. Directly using the alarmed step as the error
position gives 65.86% conditional exact accuracy, whereas the backward stage
reaches 83.81%. It preserves 98.92% exact accuracy
on on-time alarms and recovers 60.33% of delayed alarms.
These gains show that backward localization exploits later evidence without
delaying alarm triggering.

#### Efficiency Analysis

As shown in Figure 4, FABLoc combines the highest Exact-F1
with the lowest deployment latency. It processes each step in 0.0147 seconds
on an RTX PRO 6000, compared with the 1.03 seconds per step reported for
AgentForesight-7B on an H200. It uses one encoder pass and lightweight sequential
computation per step, invokes backward localization only after an alarm, and
avoids autoregressive generation.

### Conclusion

Online auditing must determine when to trigger an alarm and where the decisive error occurred,
although decisive evidence may emerge only after the error. FABLoc addresses
this mismatch through forward alarm triggering and backward error localization,
coupled by selective gradients. The forward stage raises an alarm from evolving
deviation evidence, after which the backward stage traces evidence in the
observed prefix to the decisive error. Across AFTraj-2K and Who&When, FABLoc
achieves the best exact localization among the evaluated methods and the lowest
latency per observed step. Ablations and controlled analyses show that backward
localization recovers earlier errors from delayed alarms, while its supervision
improves forward alarm triggering. FABLoc therefore enables efficient
auditing during execution without restricting error localization to the
step at which sufficient evidence first becomes available.

### Acknowledgments

This work was supported by the Postdoctoral Fellowship Program of CPSF (No. GZC20251085) and the China Postdoctoral Science Foundation (No. 2025M781445 and No. 2026T190404).
