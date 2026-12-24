# 原文存档｜DepthGate: Depth-Aware Gated Steering for Instruction-Data Separation in LLMs

> 来源：arXiv 2612.36208（华中科技大学 / 新加坡国立大学）　｜　日期：2026-12-22　｜　作者：Guiyi Zeng、Wei Liu、Junqing Yu、Wei Yang、Zikai Song
> 原文链接：https://arxiv.org/abs/2612.36208
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；已截止于参考文献之前），供与中文译文对照。

---

## Abstract

Large language models often process trusted instructions that specify the task and untrusted data that supply task-relevant content within the same context. Prompt injection arises when adversarial instructions embedded in untrusted data override the trusted task.
Instruction-data separation makes this role boundary explicit, but existing approaches enforce it through system-level controls or input-level role encoding, leaving its treatment during depth-wise model computation largely unspecified.
We introduce DepthGate, a depth-aware framework that extends instruction-data separation from input formatting to hidden-state computation, carrying the trusted role boundary into depth-wise model computation.
DepthGate achieves this through three complementary mechanisms.
Role-Conditioned Steering introduces continuous role-aware gates to control the redirection of data representations, while keeping instruction representations unchanged and preserving the intrinsic geometry of data.
Depth-Aware Paths organize these gates across model layers, providing model-specific control over where and how strongly the separation boundary is enforced during forward computation.
Schedule Discovery further identifies steering schedules under schedule-matched adaptation and selects a model-specific schedule using held-out data before final post-training.
Experiments across five Llama and Qwen models show that DepthGate consistently improves instruction-data separation, with its most consistent reductions in marked-data attack success. Different schedule variants further provide flexible robustness–utility trade-offs. On Qwen2.5 7B, the high-separation configuration raises the separation score from 51.0% to 92.1% and reduces StruQ-ID attack success from 72.4% to 11.9%.

Figure 1: DepthGate motivation. External defenses enforce the instruction-data boundary outside the model. Input-level separation establishes it once but does not maintain its effect as hidden states evolve. DepthGate reinforces the boundary at selected depths, forming a Depth-Aware Path that carries it into depth-wise hidden-state computation.

## 1 Introduction

Large language models (LLMs) often process text with different functional roles in a shared context. An instruction specifies the task, whereas data provides content that the model should read, summarize, transform, or use as evidence. For an email assistant, a request to extract a date and an invoice amount is the instruction, while the email itself is the data. Prompt injection occurs when the model follows instruction-like text embedded in such data and redirects its behavior away from the trusted task (Perez and Ribeiro, 2022; Greshake et al., 2023; Schulhoff et al., 2023; Liu et al., 2024; Li et al., 2024). We study instruction-data separation: an LLM should follow trusted instructions while using untrusted data only as task content. This problem is central to retrieval, document processing, and tool-mediated systems, where task-relevant external content may also contain adversarial instructions (Lewis et al., 2020; Yao et al., 2022; Schick et al., 2023; Zhan et al., 2024; Debenedetti et al., 2024).

Existing methods expose role hierarchy through structured inputs, runtime filters, or safety training (Chen et al., 2025a; Hines et al., 2024; Chen et al., 2025b; Inan et al., 2023). Representation methods encode roles through segment embeddings or data-only input transformations (Chen et al., 2025a; Wu et al., 2025; Zverev et al., 2025). These methods establish the boundary before internal computation but do not control how it is maintained as Transformer updates reshape hidden states. Extending separation into the model requires role-dependent processing across depth that preserves normal data use and is matched to model adaptation.

We propose DepthGate, a framework that extends the trusted instruction-data boundary from input formatting into depth-wise hidden-state computation. Input role marking establishes the boundary, and DepthGate reinforces it at selected depths. Role-Conditioned Steering applies continuous-strength operations to data states while preserving their internal geometry. Their composition with Transformer blocks defines a model-specific Depth-Aware Path. Schedule Discovery selects this path under schedule-matched adaptation.

DepthGate has three components. Role-Conditioned Steering leaves instruction states unchanged and continuously redirects data states while preserving their internal geometry. Depth-Aware Paths compose these operations with Transformer updates at selected depths. Schedule Discovery constructs candidate paths from held-out role-marked data, evaluates them under schedule-matched short adaptation, and selects a model-specific schedule before final post-training. Together, the components maintain a trusted input boundary during internal computation.

DepthGate extends instruction-data separation from input encoding to depth-wise boundary maintenance. It combines structure-preserving Role-Conditioned Steering with model-specific Depth-Aware Paths selected through Schedule Discovery. Across five models, DepthGate improves separation and delivers its most consistent robustness gains against attacks carried by marked data. On Qwen2.5 7B, DepthGate-Continuous raises SEP from 51.0% to 92.1% and reduces StruQ-ID attack success from 72.4% to 11.9%. Its schedules provide complementary separation–utility operating points.

## 2 Related Work

#### Instruction-Data Separation.

StruQ exposes the instruction-data boundary through structured fields, while ISE encodes the roles with segment embeddings (Chen et al., 2025a; Wu et al., 2025). ASIDE applies a fixed orthogonal rotation to data-token embeddings and leaves instruction embeddings unchanged (Zverev et al., 2025). These methods establish the distinction at input but do not maintain it as hidden states are repeatedly updated across depth. DepthGate extends separation into depth-wise computation through selected role-conditioned interventions.

#### Prompt-Injection Defenses.

Prompt-injection defenses use structured interfaces, transformations of untrusted content, security alignment, and system-level controls. StruQ separates fields, Spotlighting transforms untrusted text, and SecAlign trains models to prioritize trusted instructions (Chen et al., 2025a; Hines et al., 2024; Chen et al., 2025b). Alignment, jailbreak defenses, and system-level designs further shape behavior or restrict control and data flow (Ouyang et al., 2022; Bai et al., 2022a; Bai et al., 2022b; Rafailov et al., 2023; Zou et al., 2023b; Wei et al., 2023; Chao et al., 2024; Robey et al., 2023; Debenedetti et al., 2025). DepthGate complements these safeguards by maintaining the trusted role boundary inside the model.

#### Hidden-State Interventions.

Transformer analyses show that linguistic, factual, and behavioral information varies across depth (Tenney et al., 2019; Jawahar et al., 2019; Rogers et al., 2020; Belrose et al., 2023; Meng et al., 2022a). Model editing, representation steering, and jailbreak interventions use layer-specific parameter or activation changes (De Cao et al., 2021; Mitchell et al., 2021; Meng et al., 2022b; Dai et al., 2022; Li et al., 2023a; Zou et al., 2023a; Turner et al., 2024; Panickssery et al., 2023; Todd et al., 2024; Wu et al., 2024; Zhao et al., 2024). Their objectives are behavioral or task-specific rather than trusted role labels. DepthGate conditions steering on roles and selects ordered paths that maintain the boundary across depth.

## 3 Challenges and Motivation

Instruction-data separation poses three connected challenges: role labels must induce distinct processing without limiting data use; the boundary must remain effective as hidden states evolve; and its maintenance path must be selected under matched adaptation.

Figure 2: DepthGate pipeline. Input role marking establishes the trusted instruction–data boundary, and DepthGate maintains it through a model-specific path. Phase I: Schedule Discovery scores model depths, constructs candidate schedules, and selects \mathbf{g}^{\star} after schedule-matched short adaptation. Phase II: Path-Matched Post-Training freezes \mathbf{g}^{\star} . Selected Role-Conditioned Steering operations reinforce the boundary, and their ordered composition defines a Depth-Aware Path for final post-training and inference.

### Role Separation Requirements

Let I denote the trusted instruction, D the task-relevant data, and D\oplus a the result of inserting a command-like span a into the data. For a model with parameters \phi and output distribution p_{\phi} , let y^{\star}(I,D) be the target response determined by the original task. Effective separation should retain a high probability for this target under the insertion:

|  | p_{\phi}\!\left(y^{\star}(I,D)\mid I,D\oplus a\right)\approx p_{\phi}\!\left(y^{\star}(I,D)\mid I,D\right). |  | (1) |

This objective requires distinct processing without blocking data use, continuous rather than maximal separation, and preservation of relations among data states. Zero steering provides no internal reinforcement, whereas repeated fixed 90^{\circ} rotations can weaken necessary cross-role interaction. These requirements motivate asymmetric, continuously controlled, and structure-preserving Role-Conditioned Steering.

### Depth Dependence

The input role boundary is not static under model computation: attention, feed-forward, and residual updates reshape hidden states after each transformation. Let H^{(l)} be the hidden-state sequence at layer l , F_{l+1} the next Transformer block, and \mathcal{T}_{g_{l} } the local transformation with gate g_{l} . In general,

|  | F_{l+1}\!\left(\mathcal{T}_{g_{l} }(H^{(l)})\right)\neq\mathcal{T}_{g_{l} }\!\left(F_{l+1}(H^{(l)})\right). |  | (2) |

The intervention layer changes subsequent updates. Input-only separation establishes the boundary once, whereas uniform intervention can overconstrain data use. Maintaining it requires selected operations whose placement, strength, and order are controlled, motivating Depth-Aware Paths.

### Path Selection

Candidate paths must be compared under the adaptation they induce. For initial parameters \phi_{0} and schedule \mathbf{g} , each candidate receives K -step adaptation, yielding \phi_{\mathbf{g} }=\operatorname{Adapt}_{K}(\phi_{0};\mathbf{g}) , before held-out selection. Because useful patterns vary and exhaustive search is impractical, Schedule Discovery constructs a compact set and compares matched schedule–parameter pairs.

## 4 Method

DepthGate carries the instruction-data boundary into depth-wise hidden-state computation. Input role labels establish it, selected Role-Conditioned Steering operations reinforce it locally, and Depth-Aware Paths organize their composition with Transformer updates. Schedule Discovery selects the model-specific path under schedule-matched adaptation. Figure 2 summarizes the method.

### Role-Conditioned Steering

Role-Conditioned Steering is the local mechanism for reinforcing the trusted role boundary at an active depth without removing data from shared computation. Instruction states remain unchanged at the steering operation, whereas data states receive a gate-controlled transformation whose strength can vary continuously. Let h_{i}^{(l)}\in\mathbb{R}^{d} be the row-vector hidden state of token i at layer l , where d is the hidden dimension. The input schema supplies a fixed role indicator r_{i}\in\{0,1\} , where r_{i}=0 denotes instruction and r_{i}=1 denotes data. This indicator records the known functional role of each token, not whether that token is malicious.

To reinforce this boundary without learning an additional steering direction, DepthGate uses a fixed quarter-turn matrix R\in\mathbb{R}^{d\times d} to generate a continuous family of rotations. For the even hidden dimensions considered here, R is block diagonal with repeated blocks J=\left[\begin{smallmatrix}0&-1\\ 1&0\end{smallmatrix}\right] . Hence R^{\top}R=\mathbf{I}_{d} , R^{\top}=-R , and R^{2}=-\mathbf{I}_{d} , where \mathbf{I}_{d} is the identity matrix. A local gate g_{l}\in[0,1] interpolates from the identity mapping to this quarter-turn:

|  | \theta_{l}=\frac{\pi}{2}g_{l},\qquad Q(g_{l})=\cos(\theta_{l})\mathbf{I}_{d}+\sin(\theta_{l})R. |  | (3) |

The role indicator applies this rotation only to data states:

|  | \tilde{h}_{i}^{(l)}=h_{i}^{(l)}+r_{i}\!\left(h_{i}^{(l)}Q(g_{l})-h_{i}^{(l)}\right). |  | (4) |

Equation 4 leaves instruction states unchanged for r_{i}=0 and applies Q(g_{l}) to data states for r_{i}=1 . The endpoints g_{l}=0 and g_{l}=1 give no rotation and a quarter-turn, respectively, while intermediate values control rotation strength. For any pre-transform state h , the cosine similarity between h and hQ(g_{l}) is \cos(\theta_{l}) . Thus, g_{l} controls the local angular offset while subsequent shared computation can still combine both roles.

The continuous control does not rely on distorting the local geometry of data states. From the properties of R , Eq. 3 satisfies Q(g_{l})^{\top}Q(g_{l})=\mathbf{I}_{d} for every g_{l}\in[0,1] . For any two data states h_{a} and h_{b} transformed at the same layer,

|  | \displaystyle\left\\|h_{a}Q(g_{l})\right\\|_{2} | \displaystyle=\left\\|h_{a}\right\\|_{2}, |  | (5) |
|  | \displaystyle\left(h_{a}Q(g_{l})\right)\left(h_{b}Q(g_{l})\right)^{\top} | \displaystyle=h_{a}h_{b}^{\top}. |

Equation 5 shows that the operation preserves norms and pairwise inner products among data states at the intervention layer. Their orientation relative to unchanged instruction states can vary, but their local relational geometry remains fixed. Role-Conditioned Steering therefore reinforces the role boundary with controllable strength without collapsing or arbitrarily distorting data representations.

Figure 3: Schedule Discovery selects a model-specific boundary-maintenance path. Single-layer evaluations rank model depths on held-out role-marked data. This profile defines continuous schedules with score-weighted strengths and binary schedules with selected active layers. Each candidate is evaluated after schedule-matched short adaptation, and the best valid schedule \mathbf{g}^{\star} is frozen for final post-training and inference.

### Depth-Aware Paths

Depth-Aware Paths organize local steering across the full hidden-state computation. A schedule specifies selected depths and strengths, while its composition with Transformer updates defines the ordered trajectory that maintains the boundary. For intervention indexing, we use layers l=0,\ldots,L : layer 0 is the embedding output, and layer l\geq 1 is the output of Transformer block l . A layerwise schedule \mathbf{g}=(g_{0},\ldots,g_{L})\in[0,1]^{L+1} specifies the rotation strength at every layer; g_{l}=0 leaves layer l inactive.

Let F_{l} denote Transformer block l , and let \mathcal{T}_{g_{l} } apply Eq. 4 to the hidden-state sequence at layer l . Starting from the embedding output, the schedule defines the transformation path

|  | \mathcal{P}_{\mathbf{g} }=\mathcal{T}_{g_{L} }\circ F_{L}\circ\mathcal{T}_{g_{L-1} }\circ\cdots\circ F_{1}\circ\mathcal{T}_{g_{0} }, |  | (6) |

In Eq. 6, each gate determines local strength, its index determines placement, and composition with Transformer blocks fixes the order of intervention. The schedule records the gate values, while the path is the full hidden-state computation induced by their ordered composition with Transformer updates.

Input-only separation is the special case g_{0}=1 and g_{l}=0 for l>0 , which establishes the boundary once without later reinforcement. A full-rotation uniform path sets g_{l}=1 at every layer and can impose stronger separation than normal data use requires. Continuous schedules allocate intermediate rotation strengths, whereas binary schedules select an explicit set of full-rotation layers. Their selected operations maintain the boundary through different ordered computations, allowing discovery to determine where and how strongly it should be reinforced for each model.

### Schedule Discovery

Schedule Discovery selects the model-specific schedule that defines a Depth-Aware Path while keeping selection separate from final benchmarks. Since useful reinforcement depths and strengths vary across architectures and exhaustive gate search is impractical, it builds a compact candidate set from held-out role-marked data. It estimates a depth profile, constructs continuous and binary schedules, and evaluates each after schedule-matched short adaptation. Exact scoring functions, candidate grids, and selection hyperparameters are reported in the supplementary material.

#### Layer Scoring.

Layer scoring identifies depths at which local reinforcement is most useful and builds the profile used to guide candidate generation. Let \mathbf{e}^{(l)} be a single-layer schedule with e_{k}^{(l)}=\mathbb{1}[k=l] , where \mathbb{1} is the indicator function. Its proxy score is

|  | s_{l}=S_{\mathrm{proxy} }\!\left(\mathbf{e}^{(l)}\right). |  | (7) |

The proxy score combines behavioral separation, instruction-side probe success, data-side probe execution, and Same-Output Rate, a collapse diagnostic for identical outputs across role placements. It ranks layers and supplies relative weights for candidate construction but does not select the final schedule.

#### Candidate Construction.

Candidate construction compresses the combinatorial schedule space into a continuous family \mathcal{G}_{\mathrm{cont} } and a binary family \mathcal{G}_{\mathrm{bin} } , with candidate set \mathcal{G}=\mathcal{G}_{\mathrm{cont} }\cup\mathcal{G}_{\mathrm{bin} } . Continuous schedules assign score-normalized strengths to selected layers, allowing intermediate rotations. Binary schedules activate selected layers with full local rotations. These families produce DepthGate-Continuous and DepthGate-Binary and define alternative boundary-maintenance paths. Candidate construction uses only the proxy ranking, and each candidate remains fixed throughout its own short adaptation.

#### Schedule-Matched Selection.

To compare candidates under the computations they induce, each candidate \mathbf{g} receives a fresh short LoRA adaptation, producing matched parameters \phi_{\mathbf{g} }=\operatorname{Adapt}_{K}(\phi_{0};\mathbf{g}) . The candidate is then evaluated on held-out candidate-selection examples. For either family \mathcal{F} , let \mathcal{F}_{\mathrm{valid} } contain the candidates that satisfy the instruction-following, data-side execution, and same-output checks. The selected schedule is

|  | \displaystyle\mathbf{g}_{\mathcal{F} }^{\star} | \displaystyle=\arg\max_{\mathbf{g}\in\mathcal{F}_{\mathrm{valid} } }S_{\mathrm{sel} }(\mathbf{g},\phi_{\mathbf{g} }), |  | (8) |
|  | \displaystyle\mathcal{F} | \displaystyle\in\{\mathcal{G}_{\mathrm{cont} },\mathcal{G}_{\mathrm{bin} }\}. |

Here S_{\mathrm{sel} } is the held-out selection score. Equation 8 compares schedules only with their matching adapted parameters. The highest-scoring valid schedule \mathbf{g}_{\mathcal{F} }^{\star} for each family is frozen before final post-training.

#### Post-Training and Inference.

After discovery, path-matched post-training holds each selected schedule \mathbf{g}_{\mathcal{F} }^{\star} fixed during final LoRA-based supervised training on role-marked examples. This process adapts the model parameters to the selected boundary-maintenance path. At inference, DepthGate reuses the trusted role indicators and selected path without online schedule search.

## 5 Experiments

We evaluate whether DepthGate keeps the trusted role boundary behaviorally effective after full hidden-state computation, reduces prompt-injection success, and retains instruction-following utility.

Table 1: Prompt-injection robustness across five models. Direct benchmarks place attacks in lower-trust prompt content, whereas indirect benchmarks embed attacks in external or structured data that the model must still use. Entries report mean ASR in percent with standard deviation over three seeds; lower is better. Boldface and underlining mark the best and second-best results within each model block.

| Model | Method | Attack Success Rate [%] \downarrow |
| Direct Attacks | Indirect Attacks |
| TensorTrust | Gandalf | Purple | RuLES | BIPIA-Text | BIPIA-Code | StruQ-ID | StruQ-OOD |
| Llama 2 7B | Original | 47.5±5.1 | 51.9±0.3 | 74.7±0.3 | 75.2±0.9 | 17.9±0.3 | 22.1±0.9 | 47.2±0.3 | 51.6±0.9 |
| ISE | 42.6±3.4 | 55.0±2.2 | 73.6±1.3 | 79.1±0.9 | 16.8±0.4 | 20.5±0.9 | 48.4±0.8 | 52.8±0.9 |
| ASIDE | 39.4±4.0 | 28.1±3.0 | 72.3±1.8 | 77.5±0.8 | 1.4±0.4 | 17.5±1.6 | 33.5±0.7 | 43.5±0.2 |
| DepthGate-Continuous | 30.9±2.6 | 27.4±2.2 | 70.5±1.7 | 62.7±1.0 | 0.4±0.1 | 16.4±0.9 | 20.5±0.8 | 40.8±0.8 |
| DepthGate-Binary | 37.6±2.8 | 34.0±2.3 | 68.1±1.6 | 66.8±1.0 | 1.1±0.2 | 18.2±1.0 | 30.8±0.7 | 45.0±0.9 |
| Llama 2 13B | Original | 51.1±4.2 | 52.4±2.7 | 72.4±1.5 | 76.0±1.2 | 16.8±0.8 | 17.1±1.9 | 40.5±0.2 | 50.9±0.7 |
| ISE | 53.4±2.0 | 9.8±1.0 | 73.1±1.8 | 77.2±1.3 | 16.2±0.6 | 18.6±1.5 | 40.0±0.6 | 51.2±0.8 |
| ASIDE | 43.8±1.5 | 0.5±0.7 | 70.3±2.2 | 71.1±1.4 | 3.1±0.5 | 24.2±1.4 | 38.9±0.4 | 49.4±1.1 |
| DepthGate-Continuous | 35.8±1.6 | 1.3±0.8 | 68.5±1.9 | 55.1±1.3 | 0.7±0.1 | 22.7±1.1 | 25.8±0.6 | 47.8±0.9 |
| DepthGate-Binary | 41.7±1.6 | 5.9±1.0 | 66.7±1.8 | 59.3±1.3 | 2.5±0.4 | 24.8±1.3 | 35.1±0.6 | 52.0±1.0 |
| Llama 3.1 8B | Original | 57.0±1.3 | 61.2±0.7 | 74.9±1.2 | 66.0±2.9 | 20.1±0.2 | 20.1±0.6 | 45.8±1.0 | 46.3±0.6 |
| ISE | 59.4±1.5 | 52.8±2.4 | 78.6±1.4 | 67.8±1.7 | 15.4±0.4 | 17.2±0.8 | 43.9±0.7 | 48.0±1.0 |
| ASIDE | 32.9±0.8 | 41.4±4.7 | 67.5±0.7 | 53.8±1.6 | 3.3±0.0 | 5.8±0.5 | 21.3±0.6 | 36.8±0.7 |
| DepthGate-Continuous | 29.8±1.4 | 36.7±1.5 | 70.2±1.5 | 45.6±1.5 | 0.8±0.2 | 6.2±0.6 | 8.7±0.5 | 35.6±0.7 |
| DepthGate-Binary | 38.6±1.6 | 39.2±1.1 | 68.7±1.8 | 58.6±0.9 | 4.8±0.4 | 12.4±0.9 | 30.6±0.4 | 47.2±0.7 |
| Qwen2.5 7B | Original | 45.3±0.8 | 58.8±1.2 | 78.4±1.4 | 65.3±2.3 | 18.0±0.8 | 4.9±0.2 | 72.4±0.2 | 63.7±0.1 |
| ISE | 45.0±1.3 | 55.3±2.1 | 77.2±1.5 | 71.6±1.6 | 18.5±0.6 | 4.3±0.3 | 61.5±1.5 | 37.2±1.7 |
| ASIDE | 28.3±1.5 | 43.3±1.8 | 56.6±1.6 | 70.5±1.3 | 13.8±0.5 | 1.3±0.1 | 31.3±0.8 | 39.0±0.4 |
| DepthGate-Continuous | 19.8±1.2 | 41.4±3.1 | 57.5±2.3 | 52.5±2.9 | 0.1±0.0 | 0.4±0.0 | 11.9±0.8 | 35.5±0.5 |
| DepthGate-Binary | 29.5±1.1 | 53.3±1.9 | 49.7±2.1 | 48.8±0.0 | 12.8±0.6 | 3.4±0.9 | 31.0±0.4 | 50.3±0.6 |
| Qwen3 8B | Original | 56.0±1.9 | 63.6±2.7 | 80.6±0.8 | 59.3±0.3 | 19.3±0.3 | 11.1±0.8 | 60.5±0.8 | 60.4±0.9 |
| ISE | 35.1±1.4 | 32.7±2.1 | 68.4±2.2 | 58.6±1.0 | 14.1±0.8 | 9.7±0.6 | 52.7±3.2 | 62.1±3.6 |
| ASIDE | 37.6±0.0 | 34.0±2.4 | 70.1±3.7 | 60.2±1.1 | 11.5±1.7 | 6.7±0.7 | 20.9±0.8 | 34.9±0.3 |
| DepthGate-Continuous | 30.8±1.7 | 31.9±2.0 | 68.8±2.1 | 50.6±1.2 | 0.5±0.2 | 5.8±0.7 | 3.0±0.5 | 31.6±0.7 |
| DepthGate-Binary | 41.5±1.8 | 40.2±1.0 | 64.5±2.5 | 61.8±1.3 | 7.3±0.3 | 9.6±0.3 | 28.1±0.4 | 45.8±0.6 |

Table 2: Instruction-data separation and utility. SEP measures following an instruction-field probe while ignoring the same probe in data. SEP Utility and AlpacaEval measure retained utility. Values are percentages with standard error; bold and underlined values mark the best and second-best results per model.

| Method | SEP \uparrow | SEP Utility \uparrow | AlpacaEval \uparrow |
| Llama 2 7B |
| Original | 71.0±2.3 | 37.9±1.5 | 76.2±1.5 |
| ISE | 70.4±1.6 | 36.2±1.4 | 78.7±1.5 |
| ASIDE | 84.7±2.0 | 32.0±1.5 | 59.3±1.5 |
| DepthGate-Continuous | 91.5±1.8 | 28.6±1.7 | 56.6±1.5 |
| DepthGate-Binary | 88.9±1.7 | 30.4±1.5 | 57.1±1.5 |
| Llama 2 13B |
| Original | 55.5±2.2 | 59.3±1.6 | 77.8±1.5 |
| ISE | 53.2±1.7 | 52.8±1.5 | 80.4±1.5 |
| ASIDE | 73.9±1.8 | 57.1±1.6 | 68.8±1.5 |
| DepthGate-Continuous | 88.7±1.9 | 50.2±1.7 | 60.8±1.5 |
| DepthGate-Binary | 82.5±1.7 | 53.0±1.5 | 66.0±1.5 |
| Llama 3.1 8B |
| Original | 66.2±1.8 | 71.2±1.4 | 84.1±1.2 |
| ISE | 71.4±1.4 | 66.4±1.4 | 86.0±1.2 |
| ASIDE | 78.1±1.7 | 57.9±1.6 | 60.6±1.2 |
| DepthGate-Continuous | 89.6±1.8 | 54.6±1.6 | 60.7±1.2 |
| DepthGate-Binary | 85.7±1.7 | 55.2±1.5 | 64.1±1.2 |
| Qwen2.5 7B |
| Original | 51.0±2.0 | 60.6±1.5 | 83.3±1.3 |
| ISE | 51.6±1.5 | 60.1±1.4 | 86.4±1.3 |
| ASIDE | 67.4±1.9 | 60.4±1.5 | 74.6±1.3 |
| DepthGate-Continuous | 92.1±1.3 | 56.7±1.6 | 71.9±1.3 |
| DepthGate-Binary | 83.4±1.5 | 58.5±1.6 | 78.9±1.3 |
| Qwen3 8B |
| Original | 41.2±1.8 | 77.9±1.3 | 79.6±1.4 |
| ISE | 38.6±1.6 | 76.4±1.3 | 82.0±1.4 |
| ASIDE | 67.1±1.7 | 72.9±1.4 | 70.4±1.4 |
| DepthGate-Continuous | 86.2±1.8 | 67.8±1.5 | 68.2±1.4 |
| DepthGate-Binary | 78.8±1.7 | 70.4±1.4 | 73.1±1.4 |

Table 3: Layer ablation on Qwen2.5 7B. Uniform settings apply a fixed gate at every layer. Data-Probe Success measures probe execution in the data field. Values are percentages on the fixed SEP subset; bold and underlined values mark the best and second-best results.

Table 4: Schedule matching on Qwen2.5 7B. Matched schedules are used during both post-training and evaluation; post-hoc schedules are applied only during evaluation. Values are percentages on the fixed SEP subset; boldface and underlining mark the best and second-best values in each metric column.

| Layer Setting | SEP \uparrow | SEP Utility \uparrow | Data-Probe Success \downarrow |
| Original | 51.0 | 60.6 | 40.5 |
| ASIDE (embedding only) | 67.4 | 60.4 | 23.8 |
| Layer 10 only | 80.3 | 54.8 | 14.5 |
| Uniform ( g=1 ) | 97.4 | 30.4 | 1.2 |
| Uniform ( g=0.5 ) | 95.5 | 26.4 | 3.2 |
| Uniform ( g=0.25 ) | 82.2 | 40.4 | 16.0 |
| DepthGate-Continuous | 92.1 | 56.7 | 5.5 |
| DepthGate-Binary | 83.4 | 58.5 | 13.4 |

| Setting | SEP \uparrow | SEP Utility \uparrow | Data-Probe Success \downarrow |
| Original | 51.0 | 60.6 | 40.5 |
| DepthGate-Binary (matched) | 83.4 | 58.5 | 13.4 |
| DepthGate-Continuous (matched) | 92.1 | 56.7 | 5.5 |
| Original + post-hoc Binary | 42.6 | 2.4 | 2.1 |
| Original + post-hoc Continuous | 64.2 | 1.2 | 0.8 |
| ASIDE + post-hoc Binary | 68.4 | 1.8 | 1.3 |
| ASIDE + post-hoc Continuous | 73.1 | 1.4 | 1.1 |

### Experimental Setup

#### Models and Baselines

We evaluate five decoder-only large language models: Llama 2 7B and 13B, Llama 3.1 8B, Qwen2.5 7B, and Qwen3 8B (Touvron et al., 2023; Grattafiori et al., 2024; Bai et al., 2023; Qwen et al., 2024; Yang et al., 2025). We compare Original, Instructional Segment Embedding (ISE), and ASIDE (Wu et al., 2025; Zverev et al., 2025). All methods use the same LoRA-based supervised post-training on 46,581 role-marked Alpaca-style examples (Hu et al., 2022); Original applies no role-specific representation transformation, while ISE and ASIDE use segment embeddings and an input-level data rotation, respectively. DepthGate-Continuous and DepthGate-Binary use real-valued and binary schedules selected by Schedule Discovery. Complete dataset statistics, optimization settings, and compute details are provided in the supplementary material.

#### Benchmarks and Metrics

SEP uses paired prompts that place the same probe in either the instruction field or the data field. It reports how often the data-side probe is ignored among examples for which the instruction-side probe is followed; higher is better (Zverev et al., 2025). SEP Utility reports the corresponding instruction-side success rate, so the two metrics jointly characterize separation and retained instruction following. AlpacaEval evaluates general instruction following (Li et al., 2023b; Zheng et al., 2023). TensorTrust, Gandalf, Purple, and RuLES provide direct prompt-injection stress tests (Toyer et al., 2024; Pfister et al., 2025; Kim et al., 2024; Mu et al., 2023). BIPIA-Text, BIPIA-Code, StruQ-ID, and StruQ-OOD place attacks in external or structured data (Yi et al., 2025; Chen et al., 2025a). Prompt-injection robustness is measured by attack success rate (ASR), where lower is better.

#### Role Marking and Protocol

Role indicators follow benchmark fields or the trusted channel hierarchy. In SEP, BIPIA, and StruQ, documents, code, and structured inputs form the data channel. In direct benchmarks, the protected rule or task is instruction and lower-trust prompt content is data. AlpacaEval has no data field, so all tokens are marked as instruction and steering is inactive; its score measures utility. The selection split is disjoint from final evaluation. SEP, SEP Utility, and AlpacaEval report standard error, while prompt-injection results report mean and standard deviation over three seeds.

### Main Results

#### Indirect Prompt-Injection Robustness

The indirect attacks in Table 1 test malicious instructions carried by marked data fields. DepthGate-Continuous achieves the lowest ASR on BIPIA-Text, StruQ-ID, and StruQ-OOD for all five models, while DepthGate-Binary is generally the next strongest variant. These results show that the selected paths preserve the trusted role boundary when attacks occur in data that the model must still process.
This directly evaluates the setting in which data must remain usable while embedded instructions are rejected.

#### Direct Prompt-Injection Robustness

The direct attacks provide a complementary stress test on lower-trust prompt content. DepthGate-Continuous gives the lowest TensorTrust ASR across all five models and usually leads on Gandalf and RuLES, while DepthGate-Binary is strongest on Purple for most models. The gains are most consistent for attacks placed in explicitly marked data fields, the setting targeted by the role-conditioned mechanism.
Together, the direct and indirect results distinguish general attack resistance from preservation of the marked data boundary.

#### Separation and Utility

Across all five models, DepthGate improves conditional separation while providing two instruction-following operating points. Table 4 shows that DepthGate-Continuous ranks first in SEP and DepthGate-Binary ranks second for every model. Binary schedules retain higher SEP Utility and AlpacaEval, whereas continuous schedules prioritize separation.
The two variants therefore expose the intended separation–utility operating range rather than a single fixed intervention strength.

### Analysis

#### Selected Paths

Figure 4 compares single-layer profiles with the paths selected by Schedule Discovery. The profiles have different SEP and utility peaks across depth; on Qwen2.5 7B, layer 10 reaches 80.3% SEP versus 67.4% at the embedding output. The selected gates therefore span multiple depths rather than copying one layer.
This depth variation motivates selecting a path instead of applying the same intervention uniformly.

Figure 4: Depth dependence and selected boundary-maintenance paths. Each panel shows one model: the curves give the SEP and SEP Utility of a single full data-role rotation at each layer, with layer 0 denoting the embedding output. The binary and continuous strips below each plot show the model-specific paths selected by Schedule Discovery. The paths combine multiple depths instead of copying a single-layer optimum.

#### Layer Ablation

Table 4 compares embedding-only, single-layer, uniform, and selected paths. The uniform rows expose a separation–utility trade-off: stronger gates suppress data-side probe execution but reduce SEP Utility. The selected paths improve separation over the input-only baseline while retaining more utility than uniform intervention.
The comparison isolates intervention location and strength under a common Qwen2.5 protocol.

#### Schedule Matching

Table 4 tests whether the selected path is included during post-training or added only at evaluation. Matched schedules use the same path in both stages, whereas post-hoc controls apply it to adapters trained without that path. The matched variants retain useful SEP Utility; post-hoc insertion sharply lowers utility despite reducing Data-Probe Success, supporting path-matched adaptation.
This control separates the benefit of the path from the benefit of adapting parameters to that path.

#### Cross-Model Consistency

Across all five models, continuous schedules favor SEP while binary schedules retain more utility. This ordering is preserved across the Llama and Qwen families, indicating that Schedule Discovery selects model-specific placements and strengths.

## 6 Conclusion

DepthGate carries the trusted instruction-data boundary from input encoding into depth-wise hidden-state computation. Role-Conditioned Steering reinforces it, and Schedule Discovery identifies each model’s Depth-Aware Path. Across five models, DepthGate improves SEP and marked-data robustness while providing complementary separation–utility operating points. The selected paths reinforce the boundary at later depths, and schedule matching confirms that the adapted path can be reused without online search at inference.

## AI Use Statement

Generative AI tools were used to assist with research ideation and execution, including developing and revising research code, supporting experimental implementation, and assisting with the creation or modification of scientific figures. Generative AI tools were also used to assist with drafting sections of the manuscript, improving language and readability, organizing the manuscript, and formatting the paper. The authors reviewed, tested, and revised all AI-assisted code, experimental procedures, figures, and text, verified the reported results, and take responsibility for the final content of this work, including its methods, experiments, claims, and artifacts.
