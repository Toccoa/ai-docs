# 原文存档｜ViBES: Learning Budgeted Multimodal Evidence Selection for Agentic Reasoning

> 来源：arXiv 2611.39967　｜　日期：2026-11-29
> 原文链接：https://arxiv.org/abs/2611.39967
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Recent advances in agentic retrieval-augmented generation (RAG) enable models to iteratively search and reason over external evidence, while multimodal agents further extend these capabilities through visual inspection. However, selecting relevant image–text records and fine-grained visual evidence under limited tool budgets remains challenging, and how these decisions affect the predictability of answer correctness is not well understood. We introduce ViBES, an open-weight multimodal agent for evidence-grounded reasoning over indexed image–text collections that integrates iterative retrieval, record inspection, and targeted visual cropping. We train the agent through supervised fine-tuning and reinforcement learning using a reward that combines answer correctness with recall of annotated supporting records. We further develop ViBES-Lens, a reasoning-conditioned visual region selector that combines the agent’s reasoning state with image-patch features to identify informative regions without bounding-box annotations. We evaluate ViBES on two general-purpose benchmarks, MC-Search and WebQA, and SAGE, a specialized plant-disease benchmark that allows us to examine the value of fine-tuning smaller models for domain-specific reasoning. At the 8B scale, ViBES improves average answer accuracy by 13.6 percentage points and gold-evidence recall by 20.2 points over matched one-shot RAG, with gains largely retained across two external agent harnesses without retraining. Notably, on SAGE, our fine-tuned 8B agent outperforms all evaluated external agents, including a 32B model. ViBES-Lens’s single-box variant improves trajectory-level correctness-discrimination AUROC by 0.061 on average across six dataset–model configurations while maintaining comparable accuracy.

Figure 1: ViBES at a glance. Left: three runs on one SAGE test question. (A) The zero-shot agent answers with the first disease retrieved; (B) ViBES and (C) ViBES-Lens are correct; in (C), a probe of the attention view gives a confidence. Right: accuracy and confidence AUROC (Tables 2, 4).

### 1 Introduction

Retrieval-augmented generation (RAG) has emerged as an effective approach for enhancing language models with external knowledge [12, 16, 18]. Building upon this paradigm, multimodal retrieval-augmented generation (MM-RAG) extends knowledge retrieval to heterogeneous collections containing both textual and visual information [5, 8, 31, 30]. Recent advances in agentic reasoning have further extended retrieval-based methods from single-step retrieval to iterative information-seeking processes, where models formulate queries, examine retrieved results, and refine subsequent retrieval actions based on previously acquired evidence [10, 14, 22, 29].

Search-based methods, such as MMSearch-R1 [29] and WebWatcher [10], train VLMs to interact with external search tools and perform multi-step information retrieval. For indexed multimodal knowledge bases, MC-Search [22] investigates structured multi-hop retrieval over image–text collections and introduces Search-Align to improve evidence acquisition. In parallel, active visual perception methods have demonstrated the effectiveness of selectively inspecting image regions during reasoning. DeepEyes [36] employs reinforcement learning (RL) to enable adaptive image cropping, while SenseSearch [6] and DeepMMSearch-R1 [21] integrate visual inspection with multimodal web search. More recently, MCite-RL [35] combines iterative retrieval and region-level inspection over visually rich documents to improve answer grounding and citation quality. These methods establish the utility of iterative retrieval and targeted visual exploration within multimodal agents. However, interaction between fine-grained visual inspection and iterative evidence acquisition over indexed image–text collections remains important setting for further investigation.

Reasoning over such collections presents several challenges. First, the evidence required to answer a question may not appear in the initial retrieval results, requiring multiple retrieval steps guided by previously acquired information. Second, relevant visual details may occupy only a small portion of an image, making targeted inspection necessary to expose information that may be overlooked in the original representation. Third, the information needed for reasoning may be distributed across multiple visual regions, requiring the agent to identify and examine complementary details. These decisions must also be made under a limited tool-call budget, making it important to acquire relevant evidence within the available interactions. Moreover, because evidence is progressively acquired through a sequence of retrieval and inspection decisions, errors can arise at different stages of the reasoning process. An agent may fail to retrieve relevant records, inspect an uninformative region, or generate an incorrect answer despite accessing sufficient evidence. This raises an additional question beyond improving answer accuracy: whether the resulting execution trajectory provides sufficient information to distinguish correct answers from incorrect ones.

In this paper, we introduce Visual Budgeted Evidence Selection (ViBES) for multimodal agentic reasoning, an MM-RAG framework that integrates iterative multimodal retrieval, evidence inspection, and targeted visual cropping over indexed image–text collections (Figure 2). A VLM-based policy selects retrieval, inspection, cropping, and answering actions based on the question and its observation history, allowing subsequent decisions to build upon previously acquired evidence. We train the policy through supervised fine-tuning (SFT) followed by Group Relative Policy Optimization (GRPO) [25], using a reward that combines final-answer correctness with the recall of annotated gold evidence, encouraging the acquisition of relevant evidence within fixed tool-call budget. To support fine-grained visual inspection, we further introduce ViBES-Lens, a reasoning-conditioned, attention-guided region selector that combines agent’s reasoning representation with patch-level visual features to identify informative image regions.

To study the aforementioned question, we compare trajectories generated using ViBES-Lens with those obtained using ViBES, building on trajectory-based confidence estimation [33]. This comparison separates two aspects of visual tool use: whether a cropping mechanism helps an agent produce a correct answer, and whether the resulting trajectory makes that correctness easier to predict, which we measure with the AUROC, ECE and Brier score.

We evaluate ViBES on two generic benchmarks, MC-Search [22] and WebQA [4], and on SAGE [1], a plant-disease benchmark that represents a deep domain-specific problem. With two model sizes, the trained agent improves final-answer accuracy by 13.6 points and gold-evidence recall by 20.2 points over matched one-shot MM-RAG baselines, and this advantage persists in two external agent harnesses. On SAGE, ViBES and a fine-tuned one-shot RAG baseline, both at 8B, outperform every external agent we evaluate, including a 32B model, showing the utility of fine-tuning small models for domain-specific problems. Under the shared 10-call limit, ViBES also retrieves more gold evidence within its first three tool calls than the comparable baselines retrieves after ten calls on WebQA and SAGE. Building on ViBES, ViBES-Lens raises the AUROC of final-answer correctness prediction with mean +0.061+0.061.

Our main contributions are summarized as follows:

1. 
We introduce ViBES, an agentic MM-RAG framework for evidence acquisition and visual inspection over indexed image–text collections, trained with SFT and RL on rewards for answer correctness and evidence acquisition under a limited tool-call budget.

2. 
We propose ViBES-Lens, a reasoning-conditioned region selector that returns a single box, a mask or several boxes and is trained without bounding-box annotations. The single-box mode of ViBES-Lens achieves accuracy comparable to that of ViBES and produces trajectories whose final-answer correctness is easier to predict.

3. 
We study trajectory-level correctness prediction in agentic multimodal RAG on three benchmarks and two model sizes. ViBES-Lens improves on ViBES in the AUROC of final-answer correctness prediction and achieves comparable answer accuracy.

### 2 Related Work

Multimodal Retrieval-Augmented Generation. Retrieval-augmented generation (RAG) enhances language models by incorporating information retrieved from external knowledge sources [12, 16, 18]. Multimodal RAG extends this paradigm to collections containing both textual and visual evidence. Early approaches, including MuRAG [5] and RA-CM3 [30], integrate retrieved images and text into multimodal generation, while ColPali [8], VisRAG [31], and ViDoRAG [28] investigate retrieval over visually rich documents. Methods such as Search-R1 [14], MMSearch-R1 [29], WebWatcher [10], and VSearcher [34] investigate multi-step retrieval over textual and web-based resources, while MC-Search [22] studies structured multi-hop retrieval over indexed image–text collections and introduces Search-Align to improve evidence acquisition.

Beyond evidence retrieval, recent studies have explored active visual inspection to support fine-grained reasoning. DeepEyes [36] enables VLMs to adaptively crop image regions through reinforcement learning, while Visual-ARFT [20] investigates code-based visual manipulation, including cropping and rotation, during reasoning. SenseSearch [6] and DeepMMSearch-R1 [21] integrate visual inspection with multimodal web search, whereas MCite-RL [35] combines iterative document retrieval, recursive cropping, and citation-oriented rewards to improve answer grounding. Our work builds upon these advances by integrating iterative retrieval and reasoning-conditioned region selection over indexed image–text collections, while further investigating the implications of visual inspection for trajectory-level correctness prediction.

Confidence Estimation in Agentic Systems. Estimating the correctness of language-model outputs has received increasing attention, particularly as models are deployed in multi-step, tool-using environments. Liu et al. [19] investigate uncertainty calibration in tool-using language agents. Duan et al. [7] study uncertainty propagation in multi-step agentic decision-making. More recently, Zhang et al. [33] introduce Agentic Confidence Calibration and propose Holistic Trajectory Calibration (HTC), which extracts process-level features from complete execution trajectories to predict agent success and failure. However, they do not directly characterize how different visual evidence inspection mechanisms affect the informativeness of trajectories for predicting final-answer correctness.

Table 1: Comparison of multimodal search and visual-tool agents. Methods differ in evidence sources, iterative retrieval, visual operations, and training strategies. Non-web evidence sources are fixed collections.

| Method |
| Evidence |
| Iter. |
| Visual operation |
| Training |
| RA-CM3 [30] |
| Image–text KB |
| ✗ |
| None |
| Pretraining |
| Search-R1 [14] |
| Text index |
| ✓ |
| None |
| RL |
| MMSearch-R1 [29] |
| Live web |
| ✓ |
| None |
| RL |
| WebWatcher [10] |
| Live web |
| ✓ |
| OCR |
| SFT + RL |
| VSearcher [34] |
| Live web |
| ✓ |
| None |
| SFT + RL |
| Visual-ARFT [20] |
| Live web |
| ✓ |
| Code (crop, rotate) |
| RL |
| DeepMMSearch-R1
[21] |
| Live web |
| ✓ |
| Crop for image search, 1 grounded box |
| SFT + RL |
| SenseSearch [6] |
| Live web |
| ✓ |
| Crop, 1 model box |
| SFT + RL |
| DeepEyes [36] |
| None |
| ✗ |
| Crop, 1 model box |
| RL |
| Search-Align [22] |
| Image–text KB |
| ✓ |
| None |
| SFT |
| MCite-RL [35] |
| Document pages |
| ✓ |
| Crop, 1 box (box-supervised) |
| SFT + RL |
| ViBES (ours) |
| Indexed collection |
| ✓ |
| Crop, own box |
| SFT + RL |
| ViBES-Lens (ours) |
| Indexed collection |
| ✓ |
| Crop, learned regions; multimodal UQ |
| SFT + RL |
Confidence in Multimodal RAG. CLIMB [9] introduces an evidence-grounded confidence estimation mechanism that guides iterative answer refinement using complementary retrieved evidence. However, existing approaches primarily employ confidence to guide evidence selection or answer refinement, rather than examining how the mechanisms used to acquire and inspect visual evidence influence subsequent confidence estimation. In contrast, our work investigates the relationship between visual inspection strategies and trajectory-level correctness discrimination.

Figure 2: Overview of ViBES and ViBES-Lens. The agent iteratively retrieves and inspects multimodal evidence. At a crop request, the reasoning-conditioned region selector ViBES-Lens identifies informative image regions using attention over visual patches. The agent and selector are trained sequentially.

### 3 Method

ViBES has three components (Figure 2). An agent policy parameterized by θ∈ℝd{R}^{d}, πθ_, gathers evidence from an indexed collection by
retrieving, inspecting and cropping records (Section 3.1). The policy is trained with supervised
fine-tuning and GRPO, under a reward that scores both the answer and the annotated evidence the episode retrieves
(Section 3.2). The learned region selector, ViBES-Lens, replaces the agent’s crop box with one box, a mask or NN boxes,
chosen from an attention map over image patches that is conditioned on the agent’s state (Section 3.3).
Finally, Section 3.4 defines how the correctness of a trajectory is predicted at its crop steps, and how
this prediction is compared between ViBES-Lens and the agent’s own box.

#### 3.1 Problem Formulation

Task. Given a question qq, optionally with an image xx, the agent answers by gathering evidence
from an indexed collection 𝒞C of records, each with an identifier and an image, a text, or both. The evidence
a question needs may be spread over several records, and a decisive detail may occupy a small part of an image. Over
several turns, the agent therefore decides what to retrieve, which records to inspect in full, and which image regions
to crop before it commits to an answer. What the agent sees, and so what it can answer, depends on this sequence of
actions.

Observation and action spaces. The agent accesses 𝒞C only through four tools.
Retrieve takes a text, image or text-plus-image query and returns a short list of record cards; a card shows the
record identifier and a text snippet, plus a caption and thumbnail for an image record. Inspect returns an
expanded view of a record in the history. Crop takes an image in the history (the input image xx, an inspected
image or an earlier crop) and a box bb, and returns that region as a new view. Answer ends the episode with the
final answer y^{y} and the cited record identifiers. The history HtH_{t} stores every query, card, view and crop box;
it starts as H0=∅H_{0}=, or holds skill instructions when the agent is given any. At turn t≥1t≥ 1 the policy
samples one action at∼πθ(⋅∣q,x,Ht−1)a_{t}_( q,x,H_{t-1}), the executor returns an observation oto_{t}, and
Ht=Ht−1⊕(at,ot)H_{t}=H_{t-1}(a_{t},o_{t}). Per-tool budgets KR,KI,KCK_{R},K_{I},K_{C} and a total budget KK bound the episode: a tool that
reaches its budget is disabled, and an episode that exhausts KK ends with a forced answer (Algorithm 1).

Trajectories and correctness. An episode yields a trajectory τ=(a1,o1,…,aT)=(a_{1},o_{1},,a_{T}) whose last
action aTa_{T} is Answer; we write y^​(τ){y}() for the final answer it returns and y⋆y^ for the gold
answer. The correctness of τ is δ⁡(τ)=Acc𝒟​(y^​(τ),y⋆)∈{0,1}()=Acc_{D}({y}(),y^)\{0,1\},
where Acc𝒟Acc_{D} is the accuracy protocol of dataset 𝒟D (see Appendix). We
study two properties of a system: its accuracy, 𝔼⁡[δ⁡(τ)]{E}[()], and how well a confidence score c⁡(τ)c()
computed from the trajectory separates correct from incorrect answers, measured by the area under the ROC curve
(AUROC) of cc against δ.

#### 3.2 Policy Learning with an Evidence-Aware Reward

Cold-start fine-tuning. We first fine-tune low-rank adapters on teacher episodes. The teacher is the
base model running the same loop, with a private description of the gold records added to its system prompt. We keep
only teacher episodes that answer correctly with valid citations. The student never receives the teacher’s prompt.

Evidence-aware reward. The benchmarks annotate the supporting records 𝒢⁡(q)⊆𝒞G(q)eqC
of each question, and we write 𝒢⋆​(q)G^(q) for the subset the index can return. Because 𝒞C is fixed,
whether an episode saw the supporting evidence can be measured separately from whether it answered correctly; the
annotations need not cover every record that supports an answer. Let S⁡(τi)S(_{i}) be the set of records shown to episode
τi_{i} in any card or view. The reward adds the recall of retrievable gold records to the answer’s token F1,

| Ri=F1⁡(y^​(τi),y⋆)+λ​|S⁡(τi)∩𝒢⋆​(q)||𝒢⋆​(q)|.R_{i}=F1({y}(_{i}),y^)+{|S(_{i})^(q)|}{|G^(q)|}. |
| (1) |
The recall term scores the set of records an episode has seen. It does not depend on their rank or on the step at
which they appeared, unlike rank-based retrieval rewards such as nDCG [35], and it needs no box
annotation. Gold identifiers enter only the reward and scorer, never the policy’s input.

Optimization. We train with GRPO [25]. For each question we sample GG episodes and
normalize the rewards within the group, Ai=(Ri−R¯)/max⁡(σR,0.1)A_{i}=(R_{i}-{R})/(_{R},0.1). Log-probabilities are taken only over
tokens the policy generates, so tool observations are masked. We take one optimizer step per rollout batch such that the
importance ratio is one and the update follows 1G​∑iAi​∇θ​log⁡πθ​(τi){1}{G}_{i}A_{i}__(_{i}).

#### 3.3 Reasoning-Conditioned Visual Region Selection

With the agent frozen, the learned region selector ViBES-Lens replaces the box the agent writes (the own box) at a crop
request on the input image or an inspected image.

Reasoning-conditioned attention. At crop request tt, one forward pass of the frozen agent gives the
last-token final-layer state 𝐳tz_{t} and the patch tokens 𝐯1,…,𝐯Pv_{1},,v_{P} of the target image
(32×3232{×}32-pixel patches). After PCA, small networks map them to a query 𝐪q and keys
𝐤ik_{i} of dimension dd:

| ℓi=𝐪⊤​𝐤i/d,Ai=softmaxi​(ℓi).ℓ_{i}=q^{p}k_{i}/{d}, A_{i}=softmax_{i}(ℓ_{i}). |
| (2) |
Because 𝐳tz_{t} encodes the question and everything read so far, the same image receives different maps at
different turns.

Visual region selection. Based on the reasoning-conditioned attention map, ViBES-Lens has three
output modes mm, each a selector gϕ,mg_{,m} with parameters ϕ that returns the region RtR_{t}
shown to the agent. One box selects a single region centered at the highest-scoring
attention patch, with a learned size predictor determining its spatial extent. A skip head keeps the own box when it
predicts no crop. Mask retains the top k%k\% of visual patches while masking the remaining image regions in
gray. NN boxes extends region selection to multiple
regions by greedily selecting attention peaks outside previously covered areas and returning the corresponding crops
of fixed side s𝒟s_{D} in a single tool call. All three modes share the
same attention-guided formulation but differ in their visual outputs and optimization objectives. The one box and the
mask act at every crop request, and the NN boxes at the first crop request of an episode.

Training the region selectors. The agent policy remains frozen while the region selectors are
optimized with GRPO on crop requests of training-split episodes, without bounding-box annotations. The single-box and
mask variants use a teacher-forced answer-likelihood improvement objective: the standardized gain over no crop in the
frozen agent’s teacher-forced score of the gold answer, minus 0.10.1 times the box’s share of the image for the one box
(at 4B, the mask uses the decoded answer’s score except on WebQA). The NN box variant is optimized using final-answer
correctness after the agent continues reasoning with the selected regions. These variants are trained
separately, with checkpoints, kk and NN chosen on development data (see Appendix).

#### 3.4 Correctness Prediction at the Crop Step

A crop mechanism changes what the agent sees only at crop requests, so we read the agent’s confidence there. For a
trajectory produced with a visual region-selection mechanism mm (Section 3.3), let 𝒯⁡(τ)T() be
the crop requests at which its selector gϕ,mg_{,m} is called (on the input image or an inspected image). At each t∈𝒯⁡(τ)tT(), we append one user turn to the cached conversation. The turn shows a
region view VtV_{t} and asks another question uu:
“Is the information needed to answer the original question visible in this view? Reply with only Yes or No.” The
frozen agent’s log-odds, with context κt=(q,x,Ht−1,Vt,u)_{t}=(q,x,H_{t-1},V_{t},u) is as follows:

| ψ⁡(Vt)=log⁡pθ​(Yes∣κt)−log⁡pθ​(No∣κt),(V_{t})= p_({Yes}_{t})- p_({No}_{t}), |
| (3) |
which is teacher-forced and do not change the episode. The trajectory’s confidence is the mean,
c⁡(τ)=1|𝒯⁡(τ)|​∑t∈𝒯⁡(τ)ψ⁡(Vt)c()={1}{|T()|}_{tT()}(V_{t}). Like P(True)
self-evaluation [15], the probe needs no fitted calibrator for AUROC; ECE [11]
and Brier score [3] use a cross-fitted Platt scaling [23] of cc.

Matched comparison. For a learned mechanism, Vt=M⁡(At)V_{t}=M(A_{t}), where At=(A1,…,AP)A_{t}=(A_{1},,A_{P}) is its attention map (Eq. (2)) at
request tt and the mask MM keeps the 25% of patches with the highest 3×33{×}3-smoothed logits ℓiℓ_{i}, crops to their
bounding box and grays the other patches. For the own box,
𝒯⁡(τ)T() holds all of the agent’s crop requests of the same kind and VtV_{t} is the agent’s own crop. The probe views differ by design: the learned selector provides targeted patch-level attention, whereas the agent’s own cropping provides only a bounding box. Both systems run the same frozen agent on the same questions and use the probe of Eq. (3) with the same weights. Each
trajectory is scored against its own correctness label. On the questions where both systems
issue such a crop request, we report

| Δ​AUROC=AUROC⁡(cL,δL)−AUROC⁡(cO,δO),=AUROC(c^{L},^{L})-AUROC(c^{O},^{O}), |
| (4) |
where cS=c⁡(τS)c^{S}=c(^{S}) and δS=δ⁡(τS)^{S}=(^{S}), and τL^{L} and τO^{O} are the learned-mechanism
and own-box trajectories. This separates whether a mechanism changes accuracy,
𝔼⁡[δ]{E}[], from whether it makes correctness easier to predict.

Algorithm 1: ViBES agent execution, visual region selection, and correctness probing.
Input: qq, xx, collection 𝒞C, policy πθ_, selector gϕ,mg_{,m} (optional),
mode m∈{one box,mask,N​ boxes}m\{one box,mask,N boxes\},
budgets KR,KI,KC,KK_{R},K_{I},K_{C},K (⊕: append)
1
H←H0Harrow H_{0} empty, or skill instructions
2
while fewer than KK tool calls do
3
a∼πθ(⋅∣q,x,H)a_( q,x,H) 
4
if retrieve: H←H⊕Retrieve𝒞(a.query,a.mode)Harrow H{Retrieve}_{C}(a.query,a.mode)
5
if inspect, a.id∈Ha.id H: H←H⊕View(a.id)Harrow H{View}(a.id)
6
if crop, a.id∈Ha.id H:
7
ψt←ψ⁡(Vt)_{t}arrow(V_{t}), Eq. (3) (teacher-forced) 
8
Rt←gϕ,m​(𝐳t,{𝐯i})R_{t}arrow g_{,m}(z_{t},\{v_{i}\}) if called, else a.boxa.box 
9
H←H⊕Crop(a.id,Rt)Harrow H{Crop}(a.id,R_{t}) crops, or masked view
10
if answer: return answer, cited ids,
c⁡(τ)=meant​ψtc()=mean_{t}_{t}
11
end while; return forced answer from HH
 Agent: SFT on teacher episodes,
then GRPO with Eq. (1)
 Selector: GRPO on crop requests, per mode mm; πθ_ frozen
 Confidence: Δ of c⁡(τ)c(), learned vs. own box

### 4 Experimental Setup

Table 2: End-to-end answer accuracy (%) on three benchmarks. In-house baselines and released external checkpoints. 8B and 4B: our execution loop; Pi and OC: 8B models in the pi and OpenCode harnesses. –: no model of that size exists for the setting. ∗32B model shown in the 8B column. Each cell is one run; bold: best, underline: second best.

| MC-Search |
| WebQA |
| SAGE |
| Size |
| Harness (8B) |
| Size |
| Harness (8B) |
| Size |
| Harness (8B) |
| Group |
| System |
| 8B |
| 4B |
| Pi |
| OC |
| 8B |
| 4B |
| Pi |
| OC |
| 8B |
| 4B |
| Pi |
| OC |
| In-house |
| Closed-book |
| 6.6 |
| 6.6 |
| 4.9 |
| 1.1 |
| 42.9 |
| 40.0 |
| 35.6 |
| 34.2 |
| 24.9 |
| 21.4 |
| 28.8 |
| 22.6 |
| One-shot RAG |
| 28.9 |
| 27.0 |
| 28.9 |
| 27.8 |
| 55.7 |
| 58.3 |
| 55.8 |
| 55.8 |
| 26.2 |
| 24.5 |
| 23.7 |
| 20.2 |
| RAG-SFT |
| 27.9 |
| 24.0 |
| 28.9 |
| 28.9 |
| 63.5 |
| 61.4 |
| 62.8 |
| 63.2 |
| 41.3 |
| 37.9 |
| 24.2 |
| 20.6 |
| Agent, zero-shot |
| 37.1 |
| 36.0 |
| 41.5 |
| 39.9 |
| 64.3 |
| 59.8 |
| 63.0 |
| 60.8 |
| 36.7 |
| 28.6 |
| 31.7 |
| 33.6 |
| Agent + SFT |
| 37.9 |
| 32.9 |
| 42.3 |
| 40.7 |
| 65.9 |
| 58.2 |
| 64.6 |
| 62.4 |
| 33.1 |
| 31.2 |
| 28.1 |
| 30.0 |
| External |
| DeepEyes + cards [36] |
| 20.8 |
| – |
| 23.2 |
| 21.3 |
| 28.3 |
| – |
| 54.0 |
| 51.2 |
| 22.0 |
| – |
| 22.1 |
| 19.7 |
| Qwen2.5-VL [2] |
| 23.8 |
| – |
| 22.4 |
| 23.0 |
| 44.3 |
| – |
| 44.0 |
| 42.2 |
| 19.9 |
| – |
| 19.0 |
| 18.2 |
| Qwen2.5-VL-32B-AWQ (4-bit) [2] |
| 24.4∗ |
| – |
| 17.4 |
| 31.3 |
| 38.7∗ |
| – |
| 28.8 |
| 48.6 |
| 21.5∗ |
| – |
| 21.8 |
| 21.1 |
| DeepEyes weights [36] |
| 31.3 |
| – |
| 25.3 |
| 22.2 |
| 53.1 |
| – |
| 51.4 |
| 49.2 |
| 25.6 |
| – |
| 22.5 |
| 23.2 |
| MMSearch-R1 weights [29] |
| 27.8 |
| – |
| 24.3 |
| 25.6 |
| 52.2 |
| – |
| 44.4 |
| 44.0 |
| 22.3 |
| – |
| 20.9 |
| 20.9 |
| SenseNova-MARS weights [6] |
| 40.8 |
| – |
| 37.9 |
| 36.5 |
| 69.4 |
| – |
| 67.7 |
| 65.5 |
| 35.0 |
| – |
| 31.7 |
| 30.5 |
| ViBES (ours) |
| 42.7 |
| 38.6 |
| 43.1 |
| 40.1 |
| 66.4 |
| 65.0 |
| 67.2 |
| 67.2 |
| 42.5 |
| 36.9 |
| 42.7 |
| 42.4 |
| ViBES-Lens (ours) |
| 42.7 |
| 38.6 |
| 43.1 |
| 40.1 |
| 66.8 |
| 65.4 |
| 68.4 |
| 67.4 |
| 42.2 |
| 39.1 |
| 43.6 |
| 42.9 |
Datasets. We evaluate on four image–text collections. MC-Search [22] asks
long-form, multi-fact questions (see Appendix). WebQA [4] asks short-answer
questions; we use its image questions for the ViBES cells, the matched comparisons and the crop analyses.
SAGE [1] asks for exact disease label of a plant photograph, a domain-specific task that general-purpose agents are not trained for, and MultiModalQA [27]
contains image–text questions without tables.

Implementation. The policy is Qwen3-VL-Instruct [24] with 8B or 4B parameters.
Qwen3-VL-Embedding-2B indexes every record by its text, its image and both. This index is the only source of evidence
for every system, including the external methods; no system uses web search. In all experiments, H0H_{0} holds one
seeded retrieval with (q,x)(q,x), which is also the input of one-shot RAG. The budgets are KR=3K_{R}{=}3 (including the seeded
retrieval), KI=3K_{I}{=}3, KC=4K_{C}{=}4 and K=10K{=}10. The system prompt states these limits and every observation reports the
remaining budget, for every system run in our loop. The tools, the scoring, statistics and confidence-evaluation protocols, and the deviations from preregistration are
described in the Appendix.

Training recipe. SFT trains LoRA adapters (r=16r{=}16) [13] on the filtered teacher
episodes of Section 3.2. GRPO [25] then samples G=8G{=}8 episodes per question at temperature
0.8, with 32 questions per step, a learning rate of 2×10−52{×}10^{-5}, λ=0.5{=}0.5 and no Kullback–Leibler term.

Baselines. Each in-house baseline removes one component of ViBES (Table 2).
Closed-book answers from question and input image alone. One-shot RAG answers in a single call from
the five records of the seeded retrieval, and RAG-SFT fine-tunes this answer step on the same training
questions, which separates answer training from iterative search. Agent, zero-shot runs the base model with our
tools and budgets, and Agent + SFT stops before GRPO.

External agent harnesses. We also serve the 8B checkpoint to two general-purpose agent harnesses,
pi [32] and OpenCode [26]. Their tools call our executor, so retrieval and budgets are
unchanged. Each harness keeps its own system prompt and reads the answer from a final line, so harness answers carry no
citations.

### 5 Results

We first examine agentic evidence acquisition (Section 5.1), then visual region selection
(Section 5.2) and its effect on correctness prediction (Section 5.3), and close with tool use,
cost and portability (Section 5.4).

Table 3: Effect of visual region selection on answer accuracy (%). The agent is fixed while varying the cropping mechanism. MC-Search 8B uses the zero-shot agent with cropping enabled. Each cell reports one run.

| MC-Search |
| WebQA |
| SAGE |
| 8B, zero-shot |
| 4B |
| 8B |
| 4B |
| 8B |
| 4B |
| Method |
| Crop regions |
| Loop |
| Pi |
| OC |
| Loop |
| Pi |
| OC |
| Loop |
| Pi |
| OC |
| Loop |
| Pi |
| OC |
| Loop |
| Pi |
| OC |
| Loop |
| Pi |
| OC |
| ViBES |
| own box |
| 38.9 |
| 40.2 |
| 38.5 |
| 41.8 |
| 37.0 |
| 37.7 |
| 66.4 |
| 67.2 |
| 67.2 |
| 65.0 |
| 63.8 |
| 62.6 |
| 42.5 |
| 42.7 |
| 42.4 |
| 36.9 |
| 32.6 |
| 36.7 |
| ViBES-Lens |
| one box |
| 38.6 |
| 42.1 |
| 38.2 |
| 41.1 |
| 35.8 |
| 37.9 |
| 66.0 |
| 66.4 |
| 65.8 |
| 64.4 |
| 62.6 |
| 62.2 |
| 43.1 |
| 43.4 |
| 42.5 |
| 38.4 |
| 34.6 |
| 36.9 |
| ViBES-Lens |
| mask |
| 39.5 |
| 41.4 |
| 38.0 |
| 41.4 |
| 35.4 |
| 39.5 |
| 66.2 |
| 67.8 |
| 65.4 |
| 65.0 |
| 62.4 |
| 61.6 |
| 41.7 |
| 40.8 |
| 42.2 |
| 36.9 |
| 32.6 |
| 35.8 |
| ViBES-Lens |
| N=4N=4 boxes |
| 38.5 |
| 42.7 |
| 39.5 |
| 41.8 |
| 36.3 |
| 38.2 |
| 66.8 |
| 68.4 |
| 67.4 |
| 65.4 |
| 63.0 |
| 63.4 |
| 42.2 |
| 43.6 |
| 42.9 |
| 39.1 |
| 34.8 |
| 36.9 |

#### 5.1 Agentic Evidence Acquisition

ViBES improves accuracy over one-shot RAG. On matched questions in our loop, ViBES is 13.6 accuracy points
above one-shot RAG (Table 2); the MC-Search agents of this
table never crop, so the ViBES-Lens row repeats ViBES there. The zero-shot agent already
recovers about half of this gain, so the interactive loop helps before any training, and GRPO beats the SFT agent
in every loop column, by 0.5 to 9.4 points at 8B.

Fine-tuning small models matters most in the specialized domain. On SAGE, ViBES and RAG-SFT at 8B exceed the best
external agent, the SenseNova-MARS weights, by 7.5 and 6.3 points and the 32B model by about 20, whereas on WebQA the
SenseNova-MARS weights remain ahead (Table 2).

Accuracy follows the retrieved evidence. ViBES raises gold-evidence recall by 20.2 points over
one-shot RAG (see Appendix for the recall of every system), and the gain is largest where
the one-shot retrieval misses the gold records. On MC-Search and SAGE, its accuracy
rises from at most one in five questions without any gold record to about three in four with all of them (see
Appendix). A fixed-observation replay points the same
way: with the answerer fixed, the observations collected by the GRPO agent raise SAGE accuracy more than changing the
answerer does (see Appendix). These findings identify iterative evidence acquisition as a major
contributor to answer accuracy, and motivate a separate look at how the agent selects and inspects visual regions.

#### 5.2 Visual Region Selection

Controlled comparison. Table 3 keeps the agent fixed and changes only the
region-selection mechanism of Section 3.3; the 8B MC-Search cells use the zero-shot agent, because the
trained 8B agent has no crop tool. Averaged over the nine columns of each model size, ViBES-Lens with one box is level with the own box, with a
mask it is 0.3 and 0.4 points below it, and with NN boxes it is 0.7 points above it at 8B and 0.5 points at
4B, with the best accuracy in 13 of the 18 columns (see Appendix).

Coverage and controls. With NN boxes, ViBES-Lens shows more of the image: the union of its boxes covers a median of
about two thirds of it (see Appendix). On WebQA and SAGE, it also scores above gray and size-matched random
boxes in every cell. Larger coverage does not by itself indicate better
localization. The best source still changes across
datasets and harnesses, and recall stays within two points of the own box, so
no learned mechanism gives a clear and consistent accuracy gain over the agent’s own box. We next ask whether the mechanisms change how well a trajectory confidence signal predicts answer correctness.

Table 4: Correctness prediction across visual inspection mechanisms. Learned minus own box in AUROC, ECE and Brier score (0–1 scale) of the visibility probe, on same set of questions, each scored against its own correctness. Teal: learned better; orange: worse. Mean: over datasets. Each cell uses one split; see Appendix for both systems’ values.

| 8B |
| 4B |
| Dataset |
| Δ↑ |
| Δ↓ |
| Δ↓ |
| Δ↑ |
| Δ↓ |
| Δ↓ |
| ViBES-Lens, one box |
| WebQA |
| ++0.036 |
| ++0.024 |
| ++0.004 |
| ++0.022 |
| ++0.022 |
| ++0.002 |
| SAGE |
| ++0.069 |
| −-0.049 |
| −-0.020 |
| ++0.073 |
| −-0.010 |
| −-0.029 |
| MC-Search |
| ++0.029 |
| −-0.018 |
| −-0.005 |
| ++0.136 |
| ++0.020 |
| ++0.004 |
| Mean |
| ++0.045 |
| −-0.014 |
| −-0.007 |
| ++0.077 |
| ++0.010 |
| −-0.008 |
| ViBES-Lens, mask |
| WebQA |
| ++0.052 |
| ++0.011 |
| −-0.001 |
| ++0.062 |
| ++0.014 |
| 0.000 |
| SAGE |
| ++0.065 |
| ++0.058 |
| −-0.003 |
| ++0.016 |
| −-0.015 |
| −-0.013 |
| MC-Search |
| ++0.108 |
| −-0.003 |
| −-0.015 |
| ++0.018 |
| −-0.041 |
| ++0.002 |
| Mean |
| ++0.075 |
| ++0.022 |
| −-0.006 |
| ++0.032 |
| −-0.014 |
| −-0.004 |
| ViBES-Lens, N=4N=4 boxes |
| WebQA |
| ++0.011 |
| ++0.008 |
| 0.000 |
| ++0.014 |
| ++0.011 |
| −-0.003 |
| SAGE |
| −-0.008 |
| −-0.016 |
| ++0.001 |
| ++0.041 |
| −-0.042 |
| −-0.023 |
| MC-Search |
| ++0.003 |
| −-0.037 |
| −-0.007 |
| −-0.010 |
| −-0.002 |
| −-0.005 |
| Mean |
| ++0.002 |
| −-0.015 |
| −-0.002 |
| ++0.015 |
| −-0.011 |
| −-0.010 |
Figure 3: Answer accuracy versus tool usage. Test accuracy and mean tool calls per question for 8B-class systems under a shared 10-call limit. WebQA evaluations use different question subsets across systems.

Figure 4: Tool-use behavior during inference and training. (a) Mean retrieval, inspection, and cropping calls per question for 8B-class systems. (b) Evolution of tool usage during RL training of the 8B agent. Results are on WebQA and SAGE.

Figure 5: Transfer across agent execution harnesses. Test accuracy of 8B systems in pi and OpenCode using the same model checkpoints. Axis ranges differ across benchmarks.

#### 5.3 Visual Inspection and Correctness Prediction

Protocol. We compute the AUROC, ECE and Brier score of the probe of Section 3.4 on
questions where both systems crop, each against its own correctness (Table 4).

ViBES-Lens with one box gives the strongest and most consistent AUROC gain. It raises AUROC over the own box in
all six dataset–size pairs, with a mean Δ of +0.061+0.061 and a range of +0.022+0.022 to +0.136+0.136, while its
accuracy stays level with the own box (Section 5.2).

Mechanisms with similar accuracy differ in correctness discrimination. The mask mode also raises
AUROC in all six pairs (mean +0.054+0.054, largest +0.108+0.108 on MC-Search at 8B), whereas the NN-box mode does so in four
of the six pairs, with a mean of only +0.009+0.009. The AUROC advantage therefore comes from the one-box and
mask modes, not from the NN-box mode, even though the NN-box mode has the highest average accuracy in
Table 3.

Calibration changes are small and mixed. Mean changes lie between −0.015-0.015 and +0.022+0.022 for ECE and
between −0.010-0.010 and −0.002-0.002 for Brier score; the one-box mode lowers both on SAGE but raises both on WebQA.

Interpretation. The one-box and mask modes discriminate correctness better without an accuracy
gain or a consistent calibration gain, so visual inspection strategies should be evaluated on both accuracy and
correctness discrimination.

#### 5.4 Tool Use, Cost and Portability

ViBES uses more of its tool budget and reaches the evidence earlier. All systems in our loop share the same limits of 10 tool calls and 3 retrievals and are shown them in the prompt, but only ViBES and Agent + SFT were trained under them (see Appendix). ViBES makes the most tool calls per question on every dataset, 5.8 to 8.4 of the 10 allowed, and is the most accurate system on MC-Search and SAGE (Figure 3). The DeepEyes and MMSearch-R1 weights stop after about 2 calls on SAGE and 3 to 5 calls on MC-Search and WebQA, and score within 4 points of one-shot RAG. The extra calls reach the evidence early: after three tool calls ViBES has retrieved 64.4% of the WebQA gold records and 54.3% on SAGE, more than the zero-shot agent retrieves after ten (61.7% and 48.6%; see Appendix). During reinforcement learning, retrievals per rollout rise to the limit of 3 on WebQA and SAGE, and crops per rollout rise from 0.6 to 2.3 on WebQA (Figure 4). The cost is high: ViBES processes 10 to 19 times as many prompt tokens per question as one-shot RAG and more than every external model in our loop (see Appendix), and it keeps calling tools after the evidence is complete because the reward does not penalize calls. On WebQA, the SenseNova-MARS weights are more accurate than ViBES with fewer calls when evaluated on all questions. Each point in Figure 3 is a different system under the same limits, so the figure does not show how accuracy changes with the budget, and the call counts of the external weights describe their behavior in our loop, not under their own protocols.

ViBES remains more accurate in two other agent harnesses. We moved the 8B weights and tools into pi
and OpenCode without retraining (Figure 5; Table 2, Pi and OC). ViBES is more accurate
than every in-house baseline in five of the six harness–dataset cells (Agent + SFT is 0.6 points higher in OpenCode on
MC-Search), 15.1 points above one-shot RAG and 12.3 above RAG-SFT in the same harness on average. Each harness also
changes system prompt, tool protocol and image placement, so these runs show portability to two integrations,
not harness invariance.

### 6 Conclusions

We presented ViBES, an agentic multimodal retrieval-augmented generation (RAG) framework that integrates iterative evidence retrieval, record inspection, and visual cropping under a fixed tool-call budget. ViBES improves answer accuracy by 13.6% and gold-evidence recall by 20.2% over matched one-shot RAG baselines across three benchmarks. Our analysis indicates that improved evidence acquisition accounts for a large part of these gains, which largely persist across alternative agent execution harnesses without retraining. We also introduced ViBES-Lens, a reasoning-conditioned visual region selector, and investigated trajectory-level confidence estimation in agentic multimodal RAG. We compared visual inspection mechanisms and showed that ViBES-Lens improves the correctness-discrimination AUROC relative to ViBES in all six evaluated dataset–model configurations. The tool interface of ViBES, consisting of evidence retrieval, record inspection, and visual cropping, can be applied to other collections that pair text records with images (for example, scientific articles, technical manuals, or clinical reports). ViBES-Lens is trained without bounding-box annotations, so same training procedure can be used in domains that lack such annotations. These findings show that agentic multimodal reasoning should be evaluated beyond answer accuracy, and they can be used to study effect of visual evidence inspection on the reliability of trajectory-level correctness prediction.

#### Limitations.

We construct the supervised training data only from successful teacher-generated trajectories, so these data may underrepresent challenging evidence-acquisition scenarios and limit the diversity of learned reasoning behaviors. ViBES-Lens improves trajectory-level correctness discrimination but does not consistently improve answer accuracy. We will investigate constructing more diverse training trajectories and improving visual region selection to increase answer accuracy.

### LLM Usage Statement

Large language models were used to support the development and preparation of this work, including answer scoring, debugging baseline training code, optimizing data-loading scripts, and improving manuscript clarity and grammar. Any AI-assisted code was reviewed and validated through unit tests, numerical checks, and empirical comparisons with established baselines. The experimental design was developed by the authors, who take full responsibility for the correctness of the manuscript, experimental results, and codebase.
