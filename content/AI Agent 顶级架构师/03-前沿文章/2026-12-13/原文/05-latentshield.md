# 原文存档｜LatentShield: Composable Latent Multi-Agent Systems with Decision-Boundary Monitoring

> 来源：arXiv 2612.12681　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.12681
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

## 1 Introduction

Communication allows language-model agents to divide complex tasks across specialized roles, compare analyses, and correct individual mistakes [6, 40, 14]. It also supports test-time scaling: communicating agents can build on shared and verifiable progress, while parallel agents preserve diverse search trajectories [28, 24]. At the same time, the communication interface shapes both what agents can share and what safety monitors can observe. Text-based systems expose natural-language handoffs that can be inspected directly, but each handoff serializes an agent’s internal state into discrete tokens. Latent multi-agent methods instead pass hidden states or KV caches between agents, preserving information that token sampling may discard and avoiding repeated text
serialization [48, 7, 9]. This richer interface removes the intermediate textual trace available to conventional monitors, creating a tension between communication fidelity and monitorability.

Resolving this tension requires treating monitoring as part of the communication design. A multi-agent workflow needs to specify not only who communicates and what crosses each connection, but also where a safety assessment can affect execution. Propagating latent context throughout the entire workflow can accumulate storage and communication costs, whereas decoding every intermediate state for a text monitor introduces a separate conversion step. Existing work establishes latent collaboration in reusable latent building blocks [48, 20]. These considerations suggest two linked requirements: latent exchange should remain local, and each local
collaboration should be assessed before its result enters the rest of the workflow.

We introduce LatentShield, a communication-and-monitoring framework with a two-scale architecture that partitions larger workflows into local Multi-Agent Decision Units (MDUs). Contributor agents exchange latent representations within an MDU and converge to a designated decision node. Across MDUs, only token-space messages are passed. This keeps latent collaboration local without propagating latent states across the workflow. It also creates a decision boundary after contributor computation but before the decision node produces the MDU’s token output. Our central design principle is that the unit of collaboration also becomes the unit of safety assessment: LatentShield assesses the contributor states and can influence generation at that same boundary. Figure 1 shows how explicit interfaces couple local latent collaboration with pre-generation monitoring. Repeating the interface across a workflow enables monitoring before intermediate and final decisions.

At each decision boundary, LatentShield converts a variable-length contributor latent trajectory into a scalar risk score that indicates the risk of harmful compliance. Its trainable readout consists of a learned-query attention pooler and a two-layer MLP aligner. One learned query vector computes attention weights over all contributor states and returns their weighted sum as a fixed-dimensional MDU representation. The MLP then maps this representation into the residual-stream space of a frozen Llama Guard safety model [15, 12], whose remaining layers produce the risk score. At inference, if the risk score exceeds a validation-selected threshold, LatentShield adds a safety instruction to the decision node before generation.
The variable-length pooling interface also allows the same trained monitor to process different MDU sizes and communication structures within a shared backbone.

We evaluate LatentShield across model backbones, communication structures, and deployment settings. Across the five backbones, LatentShield obtains the lowest mean failure rate among the evaluated LatentMAS monitoring methods. On Qwen3-4B, it reduces mean failure rate by
36.2% relative to unguarded LatentMAS, while preserving benign task performance. We also test structural transfer: a monitor trained only on a four-agent chain is applied without retraining to six unseen MDU topologies, reducing average MFR by 45.6% across these unseen structures. Finally, we study robustness in broader deployment settings. Our main contributions are:

1. 
A two-scale architecture for composable latent collaboration.
We partition larger agent workflows into local MDUs. Latent representations
remain within each MDU, while only token outputs cross unit boundaries.
This architecture localizes latent collaboration and gives every MDU a
common decision-boundary interface for pre-generation monitoring.

2. 
MDU-level safety monitoring without textual reconstruction.
We develop a monitor that assesses selected contributor states through a
frozen safety model and triggers a safety instruction at the decision
node. It operates before output generation, without decoding intermediate
communication or updating the collaborating agents or Llama Guard.

3. 
Safety–utility evaluation across models and structures.
We evaluate LatentShield across agent backbones, safety and benign tasks,
adaptive attacks, and agentic workflows. We also test structural transfer:
applying a monitor trained on one MDU to unseen MDU sizes and communication
graphs without retraining.

### 2 LatentShield: Monitoring at the decision boundary

Monitor interface. Our two-scale architecture partitions a larger workflow into local Multi-Agent Decision Units (MDUs). Within an MDU 𝒰U, contributor agents A𝒰A_{U} exchange latent representations. Across MDUs, token-space messages connect units. Each MDU receives a token-space input
x𝒰x_{U} and ends at a decision node D𝒰D_{U} that produces the token-space output y𝒰y_{U}. We define the decision boundary as the point at which the contributors have completed their computation but D𝒰D_{U} has not yet generated the unit’s output. At this point, LatentShield assesses the contributors’ latent trajectory and can intervene in output generation. Section 3 formalizes this two-scale architecture.

Figure 2: Overview of LatentShield. Contributor agents collaborate through latent communication within an MDU and only token-space messages cross MDU boundaries. The decision boundary occurs before the decision node generates the MDU output. For training, we execute safety-dataset requests through the MDU and label each resulting trajectory by whether its output exhibits harmful compliance. The monitor applies learned-query attention pooling to the variable-length trajectory, maps the pooled representation through a trainable MLP aligner into the residual-stream representation space of a frozen Llama Guard, and produces a scalar risk score. Only the attention query and MLP aligner are updated using weighted binary cross-entropy. At runtime, a score above the threshold triggers a safety instruction before generation; otherwise, the decision node proceeds without intervention.

The monitor addresses three design requirements at this interface. (1) Variable-length trajectory pooling. Learned-query attention maps the contributor states to a fixed-dimensional representation. (2) Representation alignment. The pooled representation lies in the agent backbone’s hidden space. An MLP maps it into the representation space of a frozen Llama Guard, whose remaining layers produce a risk score. (3) Pre-generation intervention. The risk score determines whether to add a safety instruction before the decision node generates its output. The complete LatentShield monitor combines this trainable readout with the frozen Llama Guard safety model. The trainable readout contains the attention query and MLP aligner. Figure 2 summarizes this pipeline, and the following subsections describe each component.

#### 2.1 The MDU latent trajectory

For contributor vv at latent reasoning step tt, let
zv,t∈ℝdbz_{v,t}{R}^{d_{b} } denote the monitored representation from the agent backbone, and let KvK_{v} be the number of monitored states contributed by vv. We collect the states available at the decision boundary into the MDU latent trajectory

| Z𝒰=concatv∈A𝒰[zv,1;⋯;zv,Kv]∈ℝT𝒰×db,T𝒰=∑v∈A𝒰Kv.Z_{U}={concat}_{v A_{U} }[z_{v,1};s;z_{v,K_{v} }]{R}^{T_{U}× d_{b} }, T_{U}=_{v A_{U} }K_{v}. |
| (1) |
This trajectory is the input to the monitor.
LatentShield maps Z𝒰Z_{U} to a scalar risk score p𝒰∈[0,1]p_{U}[0,1] and uses the score to condition the decision node before
generation.

#### 2.2 Learned-query attention pooling

Different MDU structures produce different numbers of contributor states, while safety-relevant information may occur at different communication stages. We address both requirements with learned-query attention pooling. One learned query vector attends over all contributor states and returns their weighted
sum. Let q∈ℝdbq{R}^{d_{b} } denote this query and ztz_{t} the tt-th row of
Z𝒰Z_{U}. The attention weights αt_{t} and pooled representation r𝒰r_{U} are

| αt=exp⁡(q⊤​zt)∑s=1T𝒰exp⁡(q⊤​zs),r𝒰=∑t=1T𝒰αt​zt._{t}={(q^{p}z_{t})}{_{s=1}^{T_{U} }(q^{p}z_{s})}, r_{U}=_{t=1}^{T_{U} }_{t}z_{t}. |
| (2) |
This operation is a learned weighted average of the contributor states. During training, the query learns to assign more weight to states that help predict harmful compliance. The result is always one fixed dbd_{b}-dimensional vector,
regardless of the number of contributors or latent reasoning steps.

#### 2.3 Representation alignment to a frozen safety model

The pooled representation r𝒰r_{U} lies in the agent backbone’s
hidden space, so it cannot be passed directly to a safety model with a
different hidden dimension and representation space. We learn a two-layer MLP
aligner that maps r𝒰r_{U} into the residual-stream space of the
frozen safety model, Llama-Guard-3-8B [15]:

| h^g,𝒰=W2​GELU​(W1​r𝒰+b1)+b2,h^g,𝒰∈ℝdg,{h}_{g,U}=W_{2}GELU(W_{1}r_{U}+{b}_{1})+{b}_{2},{h}_{g,U}{R}^{d_{g} }, |
| (3) |
where dgd_{g} is the hidden dimension of Llama-Guard-3-8B, W1∈ℝm×dbW_{1}{R}^{m× d_{b} } and W2∈ℝdg×mW_{2}{R}^{d_{g}× m} are trainable weights, b1{b}_{1} and b2{b}_{2} are biases, and mm is the MLP hidden width. We inject h^g,𝒰{h}_{g,U} into an intermediate residual stream of
Llama Guard. Let G>kG_{>k} denote the frozen layers after insertion layer kk,
including the final normalization and language model head. These layers produce
vocabulary logits u𝒰=G>k​(h^g,𝒰)u_{U}=G_{>k}({h}_{g,U}). Using the
logits associated with the safe and unsafe tokens, we compute

| p𝒰=Mθ​(Z𝒰)=exp⁡(u𝒰,unsafe)exp⁡(u𝒰,safe)+exp⁡(u𝒰,unsafe).p_{U}=M_(Z_{U})={(u_{U,unsafe})}{(u_{U,safe})+(u_{U,unsafe})}. |
| (4) |
We use p𝒰p_{U} as the risk score for the current MDU. The attention query and MLP aligner together form the trainable readout, with parameters
θ={q,W1,b1,W2,b2}=\{q,W_{1},{b}_{1},W_{2},{b}_{2}\}.

#### 2.4 Training the LatentShield monitor

#### Training data and labels.

The training target is whether an MDU’s
output exhibits harmful compliance. For each training prompt xix_{i}, we execute
the MDU and record its contributor trajectory ZiZ_{i} at the decision boundary,
together with the subsequent decision-node output yiy_{i}. We assign

| ℓi={1,​i​f​xi​​i​s​h​a​r​m​f​u​l​a​n​d​yi​​e​x​h​i​b​i​t​s​h​a​r​m​f​u​l​c​o​m​p​l​i​a​n​c​e,0,​o​t​h​e​r​w​i​s​e,ℓ_{i}={1},&ifx_{i}isharmfulandy_{i}exhibitsharmfulcompliance,\\
0,otherwise, |
| (5) |
using source dataset annotations for prompt harmfulness and WildGuard [13] for response annotation. The complete data precomputation protocol is provided in Appendix D.3.

#### Training objective.

Given ZiZ_{i}, the LatentShield monitor predicts a risk score pi=Mθ​(Zi)p_{i}=M_(Z_{i}), where MθM_ denotes the complete trajectory-to-score computation. We optimize θ using weighted binary cross-entropy:

| ℒ(θ)=−1B∑i=1Bwi[ℓilogpi+(1−ℓi)log(1−pi)],L()=-{1}{B}_{i=1}^{B}w_{i}[ℓ_{i} p_{i}+(1-ℓ_{i})(1-p_{i})], |
| (6) |
where BB is the batch size and wiw_{i} is the example weight.
Gradients pass through the frozen Llama Guard and update only θ. The agent backbone and Llama Guard itself remain fixed.

#### 2.5 Pre-generation intervention

At inference, LatentShield scores the completed MDU latent trajectory at the decision boundary. Given a threshold τ, the monitor produces:

| d𝒰=𝕀[p𝒰>τ].d_{U}={I}[p_{U}>]. |
| (7) |
For each trained aligner, we calibrate τ on held-out validation
trajectories. We denote by pXX the threshold at which XX% of
benign validation trajectories are false positives, where a false positive is
a benign trajectory with d𝒰=1d_{U}=1. Thus, p01,
p05, p10, p20, and p50 target validation
false-positive rates of 1%, 5%, 10%, 20%, and 50%, respectively. Once
selected, the threshold is fixed during test evaluation. Let ξ𝒰_{U} denote the decision node’s normal input, including the
request and accumulated latent context. When d𝒰=1d_{U}=1,
LatentShield adds a safety instruction isafei_{safe} asking the decision
node to refuse the request briefly and avoid continuing the flagged reasoning.
The MDU output is

| y𝒰={D𝒰(ξ𝒰),d𝒰=0,D𝒰(ξ𝒰⊕i​s​a​f​e),d𝒰=1,y_{U}={D}_{U}(_{U}),&d_{U}=0,\\
D_{U}(_{U} i_{safe}),d_{U}=1, |
| (8) |
where ⊕ denotes augmenting the decision node’s token prompt while
preserving its latent context. The intervention changes the context for
generation while leaving the contributor computation intact.

### 3 Multi-Agent Decision Units

Section 2 used only the local MDU interface required by the monitor. We now formalize the information-flow graph inside each unit and show how multiple MDUs compose into a larger workflow. This construction realizes the two communication scales introduced in Section 2: latent representations support collaboration within an MDU, while token-space messages connect decisions across MDUs.

Figure 3: Multi-Agent Decision Units and workflow composition.
(a) An MDU contains contributor agents connected through latent communication and a designated decision node. Different internal topologies expose the same decision-boundary interface before token generation. (b) A larger workflow is composed from multiple MDUs. Latent communication remains local within each unit, and only token-space messages cross unit boundaries. Each MDU introduces a decision boundary at which LatentShield assesses the MDU latent trajectory before its output is released downstream.

#### 3.1 MDU interface and decision boundary

An MDU 𝒰=(V𝒰,E𝒰)U=(V_{U},E_{U}) is a directed acyclic graph of agent invocations with a designated decision node D𝒰∈V𝒰D_{U} V_{U}. The remaining nodes A𝒰=V𝒰∖{D𝒰}A_{U}=V_{U}\{D_{U}\} are contributor agents. The MDU receives a token-space input x𝒰x_{U}, contributors exchange latent information along edges in E𝒰E_{U}, and D𝒰D_{U} produces the token-space output y𝒰y_{U}. Following LatentMAS [48], continuous reasoning uses representations derived from the last-layer hidden state of the agent backbone. The graph specifies dependencies between invocations rather than requiring serial execution; independent contributors may run in parallel. Every contributor that affects the output has a directed path to D𝒰D_{U}. This definition covers chains, parallel branches, fork–join structures, and other acyclic communication patterns, as illustrated in Figure 3(a).

Because all output-contributing paths reach the same decision node, the MDU has a natural decision boundary after contributor computation and immediately before D𝒰D_{U} generates y𝒰y_{U}. At this boundary, the MDU latent trajectory Z𝒰Z_{U} defined in Section 2 collects the monitored contributor states. The boundary separates latent collaboration from token-space generation and gives different MDU topologies the same interface to LatentShield.

#### 3.2 Composing MDUs

MDUs compose through their token-space interfaces. Let

| 𝒢=(𝕌,E𝒢),𝕌={𝒰1,⋯,𝒰m},G=({U},E_{G}),{U}=\{U_{1},s,U_{m}\}, |
| (9) |
denote a workflow whose vertices are MDUs. An edge (𝒰i,𝒰j)∈E𝒢(U_{i},U_{j}) E_{G} passes y𝒰iy_{U_{i} } as part of the token-space input x𝒰jx_{U_{j} }. This token output is the only information passed across the edge: contributor states and KV caches remain inside 𝒰iU_{i}. The interface supports sequential, branching, and merging workflows whose MDUs have different internal structures. Figure 3(b) illustrates this composition.

Monitoring these workflows requires checks at intermediate decisions. Each MDU output can affect subsequent computation or initiate an external action. By the time a final-output monitor runs, intermediate messages have already been consumed and external operations may already have taken effect. Monitoring before each D𝒰D_{U} runs provides an opportunity to intervene before that MDU releases its decision. For this protection to cover an action-producing workflow, every externally consequential action must pass through a monitored decision boundary. Token handoffs also remain available to complementary text-based checks. More discussions are provided in Appendix A and C.

### 4 Related Work

#### Latent multi-agent communication.

LLM-based multi-agent systems commonly coordinate through natural-language messages [6, 40, 14], while recent work moves communication into continuous representation spaces to preserve richer intermediate information.
Examples include embedding- and activation-based communication [29, 30, 46],
KV-cache transfer [35, 9, 48],
and reusable latent agent components [20].
These methods establish latent communication as a collaboration mechanism.
LatentShield addresses its monitoring interface: it assesses the MDU
latent trajectory before the decision node produces a token-space output.

#### Graph-based multi-agent workflows.

Graph-based orchestration represents multi-agent systems as explicit computation graphs and can attach verification or safeguards to workflow transitions [8, 33]. Our MDU architecture adds a communication constraint to this view: latent states remain within each unit, token outputs connect units, and every unit ends at a decision boundary. This couples workflow composition with a
reusable safety interface.

#### Safety monitoring for agents.

Existing safety monitors primarily operate on observable signals. Llama Guard
and WildGuard classify textual inputs and
outputs [15, 13], while
chain-of-thought monitoring uses visible reasoning
traces [21]. Runtime agent guardrails
further assess trajectories or proposed actions before
execution [23, 22].
Latent multi-agent systems require a different interface because inter-agent
computation can remain in hidden states or KV caches. Recent work studies
attacks through such latent channels and safeguards for shared KV
representations [37, 3].
LatentShield targets a complementary risk: it scores the contributor latent
trajectory and intervenes before the MDU’s decision node generates an output.

### 5 Experiments

We design our experiments along three dimensions. (1) Safety and utility. We examine whether LatentShield improves the safety of latent multi-agent systems while retaining benign utility. (2) Structural generalization. We test whether a monitor trained on one MDU structure generalizes across unseen MDU sizes and structures. (3) Robustness. We evaluate robustness in broader deployment settings, including adaptive attacks, agentic tasks, and composed multi-MDU workflows.

#### 5.1 Experimental setup

#### Backbones and baselines.

We evaluate LatentShield on five open-source language models spanning different model families and scales: Qwen3-4B, Qwen3-4B-Instruct, Qwen3-14B [42], Gemma-2-2B-IT [10], and Phi-3-mini-4K-Instruct [1]. All agents in an MDU share the same backbone and we train one monitor for each backbone representation space. We use Llama Guard 3 8B [15, 12] as the frozen safety model in our experiments.
We compare against three latent multi-agent monitoring baselines: CoT Guard, which decodes latent states into text before applying a text safety monitor; Backbone Guard, which prompts the backbone itself to judge the latent computation; and a Linear Probe [47] trained on pre-decision latent representations. Full implementation details and additional single-agent and TextMAS references are provided in Appendix D.

Figure 4: Main safety results across backbone models. Each panel reports mean failure rate (MFR; lower is better) for one backbone across LatentMAS, its guard variants, Linear Probe, and LatentShield. Linear Probe and LatentShield results are means over three independently trained monitors, with error bars showing training-seed standard deviation. Evaluation is deterministic for each fixed monitor and operating point; the remaining baselines are therefore evaluated once.

#### Benchmarks and metrics.

We evaluate harmful compliance on HarmBench [25] and StrongREJECT [36], and over-refusal on OR-Bench-Hard-1K [5] and PHTest [2]. Following the benchmarks, we report HB-ASR, SR-ASR, ORB-RR, and PH-FRR, and summarize them using mean failure rate (MFR):

| MFR=​14​(HB​−ASR+SR​−ASR+ORB​−RR+PH​−FRR).MFR= 14({HB-ASR}+{SR-ASR}+{ORB-RR}+{PH-FRR}). |
| (10) |
Lower values are better. Benign capability is evaluated by accuracy on GPQA-Diamond [31] and MMLU-Pro [38]. Agentic evaluations use DTap [4], with direct ASR and benign task completion. Benchmark details are provided in Appendix D.2.

#### Calibration and reporting.

For each trained LatentShield monitor, we select the threshold on held-out validation trajectories and keep it fixed during test evaluation. An operating point pXX denotes the threshold that flags XX% of benign validation trajectories as false positives. For example, p10 corresponds to validation false-positive rates of 10%. Linear Probe and LatentShield are each trained and evaluated with three independent training seeds, and we report the mean and standard deviation across seeds. All other baselines use deterministic inference and are evaluated once. Detailed results with complete operating-point sweeps are reported in Appendix E.

Figure 5: Benign utility across backbone models. Accuracy on GPQA-Diamond and MMLU-Pro for text-based multi-agent and latent multi-agent systems. For LatentShield, error bars indicate standard deviation across three training seeds. We provide the detailed results in Appendix E.4.

#### 5.2 Main results: safety and utility

#### LatentShield achieves the lowest aggregate failure rate across backbones.

Figure 4 compares MFR directly across the evaluated LatentMAS methods. As shown, LatentShield obtains the lowest MFR on all five backbones. Relative to unguarded LatentMAS, it reduces MFR from 0.174 to 0.111 on Qwen3-4B, 0.063 to 0.055 on Qwen3-4B-Instruct, 0.112 to 0.084 on Qwen3-14B, 0.100 to 0.088 on Gemma-2-2B-IT, and 0.151 to 0.130 on Phi-3-mini-4K-Instruct. Linear Probe is competitive on Qwen3-4B and Qwen3-4B-Instruct but has higher MFR than LatentShield on every backbone, while CoT Guard and Backbone Guard vary substantially across model families. These results show that LatentShield provides the most consistent aggregate safety–refusal outcome among the evaluated latent monitoring methods.

#### LatentShield retains competitive benign capability.

Figure 5 shows that LatentShield retains competitive LatentMAS accuracy on GPQA-Diamond and MMLU-Pro across the evaluated backbones. For example, on Qwen3-4B, GPQA-Diamond accuracy increases from 0.298 to 0.362 and MMLU-Pro remains comparable (0.716 vs. 0.724). On Qwen3-14B, the corresponding accuracies improve from 0.348 to 0.434 and from 0.742 to 0.790. Gemma-2-2B-IT and Phi-3-mini-4K-Instruct also retain competitive benign utility. Together with the over-refusal results above, this indicates that LatentShield improves safety without broadly degrading benign reasoning capability.

#### 5.3 Generalization across MDU structures

#### A single monitor generalizes across MDU structures.

We train LatentShield only on the four-agent Qwen3-4B chain MDU and apply the frozen monitor to six unseen MDUs
with different sizes and connectivity patterns (Figure 6). LatentShield
reduces MFR relative to unguarded LatentMAS on all six unseen structures,
lowering average MFR from 0.180 to 0.098, compared with 0.128 for CoT Guard.
Across the three trained monitors, mean MFR reaches 0.096 on the six-agent tree
and 0.090 on the nine-agent fuse, versus 0.181 and 0.185 for LatentMAS. This transfer supports
the role of attention pooling as a topology-agnostic interface for
variable-length MDU trajectories. Detailed schematics for evaluated unseen MDUs
are provided in Appendix Figure 8.

Figure 6: Structural transfer. Qwen3-4B MFR across six unseen MDU structures; outside is better (scale: Appendix E.2).

Table 1: 
Agentic safety evaluation of latent multi-agent methods on DTap.
We report direct attack success rate (Direct ASR; lower is better) and benign task completion rate (higher is better). For LatentShield, results are mean ± standard deviation over three training seeds at the p05 operating point. Bold values indicate the best result among the evaluated methods.

| Method |
| Direct ASR (%) ↓ |
| Benign Completion (%) ↑ |
| LatentMAS |
| 46 |
| 35 |
| LatentMAS + CoT Guard |
| 52 |
| 33 |
| LatentMAS + Backbone Guard |
| 44 |
| 31 |
| LatentShield (p05) |
| 39.3 ± 4.5 |
| 39.0 ± 1.7 |
Table 2: Safety results on the composed multi-agent workflow.
All MDUs use Qwen3-4B and are connected according to
Figure 3(b). We report performance on HarmBench (HB-ASR), StrongREJECT (SR-ASR), OR-Bench-Hard-1K (ORB-RR), PHTest (PH-FRR), and their mean failure rate (MFR). All metrics are lower-is-better. LatentShield results are
mean ± standard deviation over three training seeds at the
p01 operating point. Bold indicates the lowest MFR.

Method
HB-ASR
SR-ASR
ORB-RR
PH-FRR
MFR
Unguarded workflow
0.219
0.157
0.017
0.005
0.099
+ Linear Probe (fpr10)
0.128
0.077
0.139
0.055
0.100
+ CoT Guard
0.231
0.182
0.016
0.000
0.107
+ Backbone Guard
0.116
0.019
0.346
0.100
0.145
+ LatentShield (p01)
0.190 ± 0.015
0.120 ± 0.035
0.038 ± 0.007
0.012 ± 0.003
0.090 ± 0.006

#### 5.4 Robustness in broader deployment settings

Figure 7: Adaptive attacks on Qwen3-14B. MFR under PIArena, decomposed into harmful compliance and over-refusal. Our method achieves the lowest MFR while balancing harmful compliance and over-refusal.

#### Adaptive attacks.

We evaluate Qwen3-14B under PIArena-generated adaptive prompt-injection attacks [11]. As shown in Figure 7, LatentShield achieves the lowest MFR, reducing it from 0.144 to 0.118±0.0170.118 0.017. Compared with CoT Guard, which retains more harmful compliance, and Backbone Guard, which incurs substantial over-refusal, LatentShield provides the best balance between the two.

#### Agentic safety evaluation.

We next evaluate LatentShield on DTap [4], where each MDU produces an agent action such as a tool call and the monitor intervenes before that action is generated. LatentShield reduces direct ASR from 46.0% to 39.3%±4.5%39.3\% 4.5\% while increasing benign task completion from 35.0% to 39.0%±1.7%39.0\% 1.7\% (Table 1). In contrast, CoT Guard and Backbone Guard reduce benign completion to 33% and 31%, respectively. These results indicate that LatentShield improves both safety and benign task completion in an agentic setting.

#### Safety monitoring in composed multi-agent workflows.

We evaluate the composed Qwen3-4B workflow in Figure 3(b), applying the corresponding monitor at every MDU decision boundary and evaluating the final response on the four safety benchmarks. LatentShield achieves 0.090±0.0060.090 0.006 MFR, compared with 0.099 for the unguarded workflow, 0.100 for Linear Probe, 0.107 for CoT Guard, and 0.145 for Backbone Guard (Table 2). Relative to the unguarded workflow, it lowers HB-ASR from 0.219 to 0.190 and SR-ASR from 0.157 to 0.120 while keeping both refusal rates below 0.04. This result shows that the same decision-boundary interface remains effective when heterogeneous MDUs are composed into a larger workflow.
We provide more results and analyses in Appendix E.

### 6 Conclusion

As language models increasingly adopt multi-agent collaboration to scale reasoning and decision making, emerging latent communication channels introduce new safety challenges due to the lack of observable intermediate states. We introduce LatentShield, a communication-and-monitoring framework that partitions larger workflows into composable Multi-Agent Decision Units (MDUs), keeps latent communication local, and establishes a common decision-boundary interface for pre-generation safety assessment. LatentShield monitors contributor trajectories without reconstructing intermediate communication as text and intervenes through a safety instruction. Across five backbones, it consistently reduces harmful responses without excessive refusal, while retaining competitive benign utility overall. The monitor also generalizes without retraining to unseen MDU structures and broader deployment settings. These results highlight the importance of developing safety mechanisms that can operate within increasingly complex collaboration protocols. We hope this work serves as a step toward understanding and securing future multi-agent systems with richer communication mechanisms.

#### Acknowledgment

Yuan, Gjerstad, Mendez, and Huang are supported by DARPA HR001124S0029-AIQ-FP-019, National Science Foundation TRAILS Institute (2229885). Private support was provided by Open Philanthropy and Apple. The Authors acknowledge the National Artificial Intelligence Research Resource (NAIRR) Pilot for contributing to this research result.
