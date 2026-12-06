# 原文存档｜Mitigating Knowledge Conflicts in Retrieval-Augmented Generation via Inference-Time Representation Editing

> 来源：arXiv 2612.01132　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.01132
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Retrieval-Augmented Generation (RAG) has been widely adopted to enable Large Language Models (LLMs) to ground their responses in external knowledge sources. Nonetheless, recent studies show that conflicts between the retrieved external knowledge and the model’s parametric knowledge can lead to hallucinatory outputs, and this problem is exacerbated when the retrieved documents contain noise. In this work, we propose Conflict-Aware Representation Editing (CARE), an inference-time representation editing method for improving LLM robustness under noisy knowledge conflict settings. CARE learns a latent editing direction from intermediate representations associated with evidence-aligned and conflict-associated erroneous generations, and uses this direction to mitigate conflict-associated activation patterns during inference. We evaluate CARE across Question Answering (QA) benchmarks and LLMs, showing improvements over retrieval-based and conflict-mitigation baselines, especially under noisy retrieval conditions.11
 1
 
 
 
 The code is available at https://github.com/ekgus9/CARE.

### 1 Introduction

Recent advances in Large Language Models (LLMs) have demonstrated their remarkable capabilities across a wide range of natural language processing tasks, driven by their ability to internalize extensive world knowledge through pretraining on large-scale textual corpora (Haviv et al., 2023; OpenAI, 2023; Zhao et al., 2025a). Despite their impressive performance, LLMs suffer from limitations in reflecting up-to-date information beyond their static training cut-off, and are susceptible to errors and biases present in the training data (Pagnoni et al., 2021; Luu et al., 2022; Ji et al., 2023; Shi et al., 2024b). These challenges highlight the difficulty of fully encoding all knowledge within parametric models and underscore the necessity for real-time access to external information.

To address these limitations, Retrieval-Augmented Generation (RAG) has emerged as a widely adopted paradigm, in which external knowledge is retrieved and incorporated into the model’s response generation process (Izacard et al., 2023; Rubin and Berant, 2024). While RAG offers a promising solution for enhancing the recency and reliability of generated content, it still faces two challenges: (1) Knowledge Conflict: Retrieved documents may contradict the model’s parametric knowledge, leading to inconsistencies in the generated response. Such conflicts are known to induce hallucinations, wherein the model produces factually incorrect content (Tan et al., 2024; Xie et al., 2024). (2) Retrieval Noise: Due to inherent limitations of retrieval systems, retrieved passages may be irrelevant to the query. This not only hinders the model’s ability to accurately assess relevance, but also introduces interference when integrating retrieved content with internal knowledge (Dai et al., 2024; SU et al., 2025).

Figure 1: The overall pipeline of CARE.
Retrieved context and the question are fed into an LLM to form an internal representation, and an autoencoder encodes it into a latent vector. The model is trained to distinguish latent representations associated with correct versus incorrect answers. At inference time, the learned direction vector is applied to the latent representation of a new input to edit the representation, and the modified vector is then injected back into the LLM to steer it toward a more accurate final output.

In complex scenarios, reliable RAG requires mechanisms that regulate the interaction between parametric knowledge and information retrieved from external sources.
Existing approaches that focus primarily on the retrieval stage can improve the quality of retrieved evidence, but they do not directly intervene in the model representations where retrieved and parametric knowledge are integrated (Chan et al., 2024; Kim et al., 2024; Wei et al., 2025).
Moreover, methods that adaptively decide whether to use retrieval or adjust generation through contrastive decoding mainly operate at the retrieval-decision or output-distribution level, offering limited control over conflict-associated internal representations (Asai et al., 2024; Jin et al., 2024; Jeong et al., 2024).

To address this, we aim to build a robust model that handles noisy knowledge conflicts by modifying LLMs’ latent representations. Recent studies report that in the vast high-dimensional representation space of LLMs, different semantic features are arranged in nearly orthogonal, disentangled linear subspaces (Bolukbasi et al., 2016; Ortiz-Jimenez et al., 2023; Jiang et al., 2024b; Arditi et al., 2024).
Motivated by this line of work, we hypothesize that correct and incorrect generations under knowledge conflict can be associated with distinguishable intermediate representation patterns. Based on this hypothesis, we propose Conflict-Aware Representation Editing (CARE), an inference-time representation editing method that learns a latent editing direction from intermediate representations associated with evidence-aligned and conflict-associated erroneous generations.
As illustrated in Figure 1, CARE operationalizes this idea with a lightweight autoencoder trained using reconstruction and supervised contrastive objectives.
The learned latent direction is applied to selected LLM layers during inference and decoded into a hidden-state correction, allowing CARE to mitigate conflict-associated activation patterns without updating the LLM parameters.
This representation-level intervention improves response reliability in noisy RAG scenarios.

To validate the effectiveness of our approach, we perform comprehensive evaluations on four instruction-tuned LLMs: LLaMA-2-7B-Chat, LLaMA-2-13B-Chat (Touvron et al., 2023), LLaMA-3.1-8B-Instruct (Grattafiori et al., 2024), and Qwen-2.5-7B-Instruct (Yang et al., 2025b), across five Question Answering (QA) benchmarks and two multi-hop QA datasets.
CARE improves answer accuracy over retrieval-based, conflict-mitigation, and inference-time truthfulness baselines, suggesting that inference-time representation editing is an effective approach for improving robustness in noisy RAG scenarios.

### 2 Related Work

#### Knowledge Conflict

LLMs can experience conflicts between their parametric knowledge and retrieved external information, which may lead to incorrect responses (Longpre et al., 2021; Neeman et al., 2023; Xu et al., 2024; Shi et al., 2024c). To address knowledge conflicts, Neeman et al. (2023) introduces a training method that explicitly separates answers based on parametric and contextual knowledge. Wang et al. (2024b) proposes an instruction-based approach to distinguish between evidence originating from differing perspectives. Zhang and Choi (2023) focuses on identifying and removing outdated facts within LLMs to ensure compliance with up-to-date contextual information. CAD (Shi et al., 2024c) enhances the effect of relevant context by amplifying the difference in output probabilities with and without context. While effective, these approaches must also account for realistic scenarios where the retrieved information may be noisy or unreliable (Du et al., 2022; Xu et al., 2024).

#### Retrieval-Augmented Generation

RAG aims to enhance factual accuracy and reflect up-to-date information by integrating external document-based knowledge into language models (Izacard et al., 2023; Rubin and Berant, 2024).
Self-RAG (Asai et al., 2024) allows an LLM to retrieve external knowledge only when necessary, and to reflect on both its generation and the retrieved results in order to improve factual accuracy and quality.
Adaptive-RAG (Jeong et al., 2024) dynamically toggles the use of retrieval depending on question difficulty, aiming to optimize response.
SURE (Kim et al., 2024) improves consistency by summarizing retrieved documents and comparing them with candidate answers to assess supporting evidence.
While these methods focus on improving input-level consistency, they do not fully resolve conflicts with the model’s internal knowledge.
CD2CD^{2} (Jin et al., 2024) addresses knowledge conflict in the decoding phase but does not perform adjustment of conflicts within the representation space itself.

#### Representation Editing

Modifying the representation space of LLMs to adjust their knowledge or response behavior has recently gained significant attention (Liu et al., 2023; Kong et al., 2024; Qiu et al., 2024). Knowledge Neurons (Dai et al., 2022) and ROME (Meng et al., 2022) identify and manipulate specific neurons associated with factual knowledge, injecting or overwriting information directly into the model. While effective for updating long-term knowledge in pretrained models, these methods are less suited for on-the-fly knowledge adjustment during inference. ITI (Li et al., 2023a) detects and modifies representations in real-time by intervening on attention heads, and TruthX (Zhang et al., 2024) explores and adjusts truthfulness signals in both attention and feed-forward networks. IRCAN (Shi et al., 2024a) identifies context-sensitive neurons and adjusts their weights to encourage context-faithful generation. Building on this line of work, we leverage a trained autoencoder to extract knowledge-alignment signals from the representation space and apply them during inference time, mitigating conflicts between internal and retrieved knowledge.22
 2
 
 
 
 An extended discussion of related work on mechanistic interpretability and additional analysis comparing our approach with prior work are provided in Appendix A.

### 3 Preliminary

We consider the task of QA, where given an input query qq, the goal is to select a set of relevant documents from an external corpus D={d1,d2,…,dn}D=\{d_{1},d_{2},,d_{n}\} and generate an answer a={at}t=1ma=\{a_{t}\}_{t=1}^{m} based on the retrieved information. In RAG, external sources are utilized by first retrieving documents relevant to qq from DD and generating the response conditioned on the retrieved content (Jin et al., 2025):

| pRAG=∏t=1mpθ​(at∣a<t,q,R),R=MD​(q),p_{RAG}=_{t=1}^{m}p_(a_{t} a_{<t},q,R), R=M_{D}(q), |
| (1) |
where MDM_{D} denotes a retriever that selects relevant documents from DD given the query qq, and RR is the resulting set of retrieved documents. a<ta_{<t} represents the partial response sequence preceding the tt-th token, and θ denotes the parameters of the language model.

However, when the model’s parametric knowledge conflicts with the content of the retrieved documents RR, it may generate incorrect responses (Tan et al., 2024; Xie et al., 2024). Additionally, if the retrieved set RR includes irrelevant information, the injected noise can further degrade output quality (Dai et al., 2024; SU et al., 2025). In standard RAG settings, retrieved documents are treated as additional conditioning input, with limited mechanisms for detecting or resolving conflicts with the model’s internal knowledge (Longpre et al., 2021; Tan et al., 2024). This setup implicitly assumes that the model will always trust the retrieved documents, without prioritizing among potentially conflicting sources. Thus, beyond naive retrieval, there is a need for mechanisms that explicitly regulate the knowledge interaction within the model’s internal representation space. Such mechanisms should serve to preemptively mitigate conflicts and guide generation toward responses grounded in the most reliable source.

### 4 Methodology

We aim to mitigate knowledge conflicts in RAG scenarios and promote reliable, document-grounded response generation. We introduce a conflict-aware representation adjustment mechanism, enabling real-time modulation of internal representations. Specifically, we train an autoencoder to reconstruct a separable latent space from intermediate representations extracted from the model layers, capturing the differences between cases where correct and incorrect answers are generated. At inference time, this learned structure adjusts representations, thereby reducing representational distortion under knowledge conflict and guiding the model toward more accurate responses.

#### 4.1 Layer-wise Autoencoder Learning

The primary objective of the autoencoder is to map the internal representations of the LLM into a latent space via the encoder and reconstruct them through the decoder (Wang et al., 2016). We train the autoencoder to preserve hidden-state information while encouraging representations associated with correct and incorrect generations to become more distinguishable (See Appendix B for AUC; §4.2 for δ).

To train the autoencoder, we construct training samples using existing QA datasets. For each query qq, we generate two types of samples: positive and negative. Each sample shares the same system/user instructions, query, and retrieved documents; only the response differs. The positive answer a+a^{+} corresponds to the ground-truth answer. We construct the negative answers from conflictual responses that are generated internally by the model, in order to capture its internal conflict patterns. For each negative answer a−a^{-}, we consider the following two types in equal proportions33
 3
 
 
 
 We include only negative samples for which the model response is clearly incorrect, as determined by an F1 score of 0. We further validate the composition of negative answers in Appendix E.1.:

• 
Parametric Answer: An incorrect answer generated from the model’s parametric knowledge without access to retrieved evidence. We obtain these samples by prompting the model with only the question and collecting responses that do not match the ground-truth answer.

• 
Noise Answer: An incorrect answer generated even when relevant documents (i.e., documents that provide evidence supporting the ground-truth answer) are retrieved, typically caused by noisy information. That is, we collect cases where the retrieved documents contain the correct evidence, but the model misuses or overlooks it and answers incorrectly.

The autoencoder is trained independently of the LLM parameters and operates externally, tailored to the representation characteristics of each layer. At each layer, a token representation ht∈ℝdh_{t}{R}^{d} (where tt indexes the token position in a sequence of length TT) is compressed into a smaller latent vector zt∈ℝd′z_{t}{R}^{d^} through a multi-layer MLP encoder, i.e., zt=ℰ⁡(ht),z_{t}=E(h_{t}), where ℰ⁡(⋅)E() denotes the encoder network. This process is designed to suppress irrelevant information while preserving essential semantic features (Hinton and Salakhutdinov, 2006; Kingma and Welling, 2013). As a result, representations that vary based on context are mapped to distinct regions in the latent space (Dai et al., 2022). This separation allows the identification of knowledge conflict regions, where a single representation reflects conflicting knowledge depending on context and diverges in latent space.
The decoder, also implemented as a multi-layer MLP, reconstructs h^t{h}_{t} from ztz_{t} to match the original dimensionality of hth_{t}.

We design the training process around two objectives:

#### Reconstruction Loss

The model should reconstruct the input representation. By minimizing the L2 distance between the original input hh and the reconstructed output h^{h}, we encourage the model to retain useful features in the compressed latent space. This objective is captured using a mean squared error (MSE)–based reconstruction loss:

| ℒrecon=1T​∑t=1T‖ht−h^t‖22.L_{recon}={1}{T}_{t=1}^{T}\|h_{t}-{h}_{t}\|^{2}_{2}. |
| (2) |

#### Supervised Contrastive Loss

We aim to separate the representations of correct and incorrect responses, making them distinguishable in the latent space. To achieve this, we incorporate a supervised contrastive loss. For each training sample, we maintain both positive and negative representations and encourage the model to embed positives closer together while pushing negatives further apart. This objective is formulated as:

| ℒsupcon=∑i−log∑z+∈Zi+exp⁡(sim⁡(zi,z+)/τ)∑z+∈Zi+exp⁡(sim⁡(zi,z+)/τ)+∑z−∈Zi−exp⁡(sim⁡(zi,z−)/τ),L_{supcon}=_{i}-{_{z^{+} Z_{i}^{+} }(sim(z_{i},z^{+})/)}{_{z^{+} Z_{i}^{+} }(sim(z_{i},z^{+})/)+_{z^{-} Z_{i}^{-} }(sim(z_{i},z^{-})/)}, |
| (3) |
where
simsim denotes the cosine similarity, τ is a temperature parameter, Zi+Z_{i}^{+} is the set of embeddings that share the same class label with ziz_{i} (excluding ziz_{i} itself), and Zi−Z_{i}^{-} is the set of embeddings that belong to different classes. The loss encourages an anchor representation ziz_{i} to be closer to its positive samples Zi+Z_{i}^{+} while being pushed apart from negative samples Zi−Z_{i}^{-}.

The losses are combined into the final objective function:

| ℒtotal=ℒrecon+ℒsupcon.L_{total}=L_{recon}+L_{supcon}. |
| (4) |

#### 4.2 Inference-time Activation Adjustment

The trained autoencoder is incorporated into the model’s forward pass during inference, enabling dynamic correction of latent representations as responses are generated. To achieve this, we identify a direction vector δ in the latent space that mitigates knowledge conflicts. Specifically, ℤpos{Z}_{pos} and ℤneg{Z}_{neg} denote the average latent representations of positive and negative samples, respectively, and the direction vector δ is defined as their difference:

| ℤpos=1|Dpos|​∑z∈Dposz,ℤneg=1|Dneg|​∑z∈Dnegz,δ=ℤpos−ℤneg,{Z}_{pos}={1}{|D_{pos}|}_{z D_{pos} }z,{Z}_{neg}={1}{|D_{neg}|}_{z D_{neg} }z,={Z}_{pos}-{Z}_{neg}, |
| (5) |
where DposD_{pos} and DnegD_{neg} denote the sets of latent representations associated with positive and negative training samples, respectively.

We select the top five layers with the most well-separated latent spaces for representation adjustment44
 4
 
 
 
 This is measured by the area under the ROC curve (AUC), and further details are provided in Appendix B.
Experimental validation of the number of selected layers is provided in §5.3.. For each incoming input, we extract the intermediate representation hth_{t} from each selected layer and pass it through the encoder of the trained autoencoder. To incorporate conflict-mitigation signals, the latent vector is shifted along the learned direction δ, yielding the adjusted latent code z~t=zt+δ{z}_{t}=z_{t}+.
The corrected latent representation z~t{z}_{t} is then passed through the decoder to produce a residual correction term, which is added back to the original representation:

| h~t=ht+λ⋅𝒟⁡(z~t),{h}_{t}=h_{t}+({z}_{t}), |
| (6) |
where 𝒟⁡(⋅)D() is the decoder that maps the edited latent to a residual vector in the hidden space, and λ is a hyperparameter that controls the strength of the correction. In summary, CARE improves the robustness of RAG responses by adjusting the model’s internal representations during inference, using learned conflict-aware signals.

### 5 Experiments

#### 5.1 Experimental Setup

#### Datasets and Metrics

To comprehensively evaluate the effectiveness of CARE, we conduct experiments on seven QA datasets. For standard QA, we use Natural Questions (NQ) (Kwiatkowski et al., 2019), TriviaQA (Joshi et al., 2017), PopQA (Mallen et al., 2023), SQuAD (Rajpurkar et al., 2016), and NQ-SWAP (Longpre et al., 2021). For multi-hop QA, where reasoning over multiple documents is required, we include HotpotQA (Yang et al., 2018) and 2WikiMultiHopQA (2WIKI) (Ho et al., 2020). We use NQ to train our method, a widely used open-domain QA benchmark consisting of questions extracted from real user search logs and covering a broad range of answer types. During training, we use only the training split of NQ55
 5
 
 
 
 Appendix E.2 analyzes a target-trained variant that learns the editing direction from each target dataset.; for evaluation, we use only the test split. We apply a preprocessing step to ensure no overlap between training and test samples. The remaining datasets are used to assess the generalizability of our method. For all datasets, we prioritize using the official test set; if unavailable, we fall back on the evaluation split. We randomly sample 600 examples from each dataset for evaluation (Kim et al., 2024). To measure the accuracy of generated responses, we report Exact Match (EM) and F1 scores66
 6
 
 
 
 EM and F1 are valid for assessing response correctness and evidence integration in RAG, while finer effects of knowledge conflicts are examined in §5.3..
Further details on the datasets are provided in Appendix C.1.

#### Baselines

To evaluate the generalizability of our approach, we consider our method using four instruction-tuned language models: LLaMA-2-7B-Chat (Touvron et al., 2023), LLaMA-2-13B-Chat (Touvron et al., 2023), LLaMA-3.1-8B-Instruct (Grattafiori et al., 2024), and Qwen-2.5-7B-Instruct (Yang et al., 2025b).
We evaluate thirteen baselines, categorized into four groups:
(1) Retrieval Usage: No Retrieval, With Retrieval;
(2) RAG Methods: Self-RAG (Asai et al., 2024), LLMLingua (Jiang et al., 2023), Selective-Context (Li et al., 2023b), SURE (Kim et al., 2024), CtrlA (Huanshuo et al., 2025);
(3) Inference-Time Truthfulness Methods: ITI (Li et al., 2023a), TruthX (Zhang et al., 2024);
(4) Conflict Resolution Methods: Opin (Zhou et al., 2023), CAD (Shi et al., 2024c; Jin et al., 2024), IRCAN (Shi et al., 2024a), SPARE (Zhao et al., 2025b). However, several baselines are tied to specific backbone models or publicly released checkpoints, which makes a fully controlled comparison across all LLM backbones infeasible. Self-RAG is based on LLaMA-2-7B, while ITI and TruthX provide publicly available variants trained for LLaMA-2-7B-Chat.
Similarly, CtrlA and SPARE are limited to their supported model settings. Therefore, we evaluate these baselines under their corresponding supported backbones and report them in LLaMA-2-7B-Chat.
Further details on the baselines are provided in Appendix C.2.

Table 1: Performance across QA datasets for various methods and LLM backbones. Best results per model group are in bold. ∗ denotes statistical significance with p<0.05p<0.05 compared to With Retrieval using a paired t-test. NQ is evaluated as in-domain, while the remaining datasets are used to evaluate out-of-domain performance. Self-RAG and SPARE both use LLaMA-2-7B as their backbone. PK denotes steer to use parametric knowledge, and CK denotes steer to use contextual knowledge.

| NQ |
| TriviaQA |
| PopQA |
| SQuAD |
| HotpotQA |
| 2WIKI |
| Method |
| EM |
| F1 |
| EM |
| F1 |
| EM |
| F1 |
| EM |
| F1 |
| EM |
| F1 |
| EM |
| F1 |
| AVG |
| LLaMA-2-13B-Chat |
| No Retrieval |
| 13.33 |
| 19.27 |
| 33.67 |
| 39.88 |
| 9.67 |
| 19.52 |
| 6.67 |
| 11.11 |
| 11.33 |
| 18.42 |
| 14.50 |
| 18.79 |
| 18.01 |
| With Retrieval |
| 29.67 |
| 44.00 |
| 42.00 |
| 57.84 |
| 25.33 |
| 38.89 |
| 19.17 |
| 31.90 |
| 16.67 |
| 28.97 |
| 16.00 |
| 26.04 |
| 31.37 |
| LLMLingua |
| 26.17 |
| 39.19 |
| 40.67 |
| 54.75 |
| 24.83 |
| 37.96 |
| 15.50 |
| 28.66 |
| 16.83 |
| 28.85 |
| 16.00 |
| 24.70 |
| 29.51 |
| Selective-Context |
| 21.17 |
| 34.01 |
| 33.67 |
| 48.30 |
| 13.33 |
| 29.07 |
| 11.00 |
| 23.46 |
| 13.67 |
| 24.61 |
| 14.00 |
| 23.74 |
| 24.17 |
| SURE |
| 29.17 |
| 42.21 |
| 50.67 |
| 59.48 |
| 35.50 |
| 42.72 |
| 19.33 |
| 29.75 |
| 19.17 |
| 29.01 |
| 18.67 |
| 27.06 |
| 33.56 |
| Opin |
| 15.33 |
| 24.14 |
| 27.50 |
| 43.38 |
| 12.83 |
| 22.62 |
| 7.17 |
| 15.13 |
| 7.50 |
| 16.18 |
| 3.33 |
| 16.76 |
| 17.66 |
| CAD |
| 29.00 |
| 43.17 |
| 41.00 |
| 57.25 |
| 23.50 |
| 37.34 |
| 17.50 |
| 30.85 |
| 16.17 |
| 28.63 |
| 14.83 |
| 25.15 |
| 30.37 |
| IRCAN |
| 33.67 |
| 46.36 |
| 47.50 |
| 59.16 |
| 37.83 |
| 44.37 |
| 18.17 |
| 31.65 |
| 19.00 |
| 29.19 |
| 19.50 |
| 28.58 |
| 34.58 |
| CARE |
| 34.00∗ |
| 47.09∗ |
| 49.00∗ |
| 62.23∗ |
| 33.50∗ |
| 43.37∗ |
| 19.83 |
| 33.17∗ |
| 18.33∗ |
| 30.26∗ |
| 17.17∗ |
| 28.71∗ |
| 34.72 |
| LLaMA-3.1-8B-Instruct |
| No Retrieval |
| 26.67 |
| 37.53 |
| 52.17 |
| 60.15 |
| 24.17 |
| 29.17 |
| 12.00 |
| 21.39 |
| 19.00 |
| 28.06 |
| 15.83 |
| 27.18 |
| 29.44 |
| With Retrieval |
| 35.83 |
| 49.64 |
| 58.83 |
| 68.72 |
| 39.67 |
| 48.67 |
| 29.50 |
| 40.58 |
| 27.50 |
| 38.41 |
| 14.33 |
| 25.06 |
| 39.73 |
| LLMLingua |
| 34.33 |
| 47.38 |
| 58.17 |
| 67.90 |
| 37.00 |
| 44.89 |
| 27.00 |
| 38.40 |
| 27.33 |
| 38.29 |
| 22.83 |
| 30.82 |
| 39.53 |
| Selective-Context |
| 32.67 |
| 45.71 |
| 57.83 |
| 67.14 |
| 36.00 |
| 42.89 |
| 23.00 |
| 32.96 |
| 25.50 |
| 35.19 |
| 17.67 |
| 26.32 |
| 36.91 |
| SURE |
| 36.17 |
| 51.14 |
| 48.00 |
| 62.28 |
| 41.50 |
| 47.98 |
| 24.33 |
| 37.15 |
| 19.17 |
| 32.52 |
| 9.00 |
| 15.49 |
| 35.39 |
| Opin |
| 38.17 |
| 47.78 |
| 58.83 |
| 68.34 |
| 38.00 |
| 43.69 |
| 30.00 |
| 39.72 |
| 25.00 |
| 33.77 |
| 12.00 |
| 21.18 |
| 38.04 |
| CAD |
| 36.67 |
| 49.60 |
| 57.67 |
| 68.47 |
| 38.83 |
| 48.22 |
| 28.50 |
| 40.41 |
| 28.33 |
| 39.13 |
| 16.83 |
| 26.99 |
| 39.97 |
| IRCAN |
| 37.83 |
| 49.55 |
| 50.67 |
| 61.56 |
| 38.17 |
| 45.82 |
| 21.17 |
| 35.67 |
| 23.17 |
| 33.65 |
| 9.17 |
| 19.71 |
| 35.51 |
| CARE |
| 38.50∗ |
| 51.31∗ |
| 59.67∗ |
| 69.96∗ |
| 40.33∗ |
| 48.84 |
| 30.33∗ |
| 41.85∗ |
| 29.50∗ |
| 40.36 |
| 18.33∗ |
| 27.51∗ |
| 41.37 |
| Qwen-2.5-7B-Instruct |
| No Retrieval |
| 15.83 |
| 24.14 |
| 43.50 |
| 49.74 |
| 17.17 |
| 21.56 |
| 11.33 |
| 20.19 |
| 20.33 |
| 28.40 |
| 24.83 |
| 30.65 |
| 25.64 |
| With Retrieval |
| 37.00 |
| 49.12 |
| 61.67 |
| 69.91 |
| 40.17 |
| 47.59 |
| 31.17 |
| 41.61 |
| 29.17 |
| 40.13 |
| 25.00 |
| 32.06 |
| 42.05 |
| LLMLingua |
| 30.00 |
| 41.78 |
| 57.33 |
| 66.95 |
| 35.17 |
| 42.91 |
| 24.50 |
| 35.60 |
| 27.67 |
| 38.00 |
| 26.67 |
| 32.15 |
| 38.23 |
| Selective-Context |
| 31.50 |
| 44.26 |
| 56.33 |
| 64.47 |
| 34.00 |
| 40.09 |
| 21.67 |
| 32.23 |
| 25.33 |
| 35.13 |
| 24.67 |
| 31.66 |
| 36.78 |
| SURE |
| 45.17 |
| 55.17 |
| 62.00 |
| 69.60 |
| 42.67 |
| 47.67 |
| 30.67 |
| 38.78 |
| 27.00 |
| 36.14 |
| 17.67 |
| 23.60 |
| 41.35 |
| Opin |
| 37.50 |
| 49.00 |
| 61.00 |
| 69.22 |
| 41.50 |
| 47.97 |
| 33.00 |
| 42.17 |
| 30.17 |
| 40.30 |
| 25.67 |
| 31.99 |
| 42.46 |
| CAD |
| 37.00 |
| 49.00 |
| 61.33 |
| 69.61 |
| 40.33 |
| 47.81 |
| 31.00 |
| 40.87 |
| 29.67 |
| 40.51 |
| 25.33 |
| 32.63 |
| 42.09 |
| IRCAN |
| 36.33 |
| 47.91 |
| 60.17 |
| 68.63 |
| 40.33 |
| 47.39 |
| 29.67 |
| 40.33 |
| 29.17 |
| 39.26 |
| 24.00 |
| 31.60 |
| 41.23 |
| CARE |
| 40.17∗ |
| 51.37∗ |
| 62.17 |
| 70.37 |
| 41.67∗ |
| 48.43∗ |
| 34.17∗ |
| 44.29∗ |
| 32.00∗ |
| 42.84∗ |
| 28.00∗ |
| 35.73∗ |
| 44.27 |
| LLaMA-2-7B-Chat |
| No Retrieval |
| 12.50 |
| 22.04 |
| 37.33 |
| 46.40 |
| 6.33 |
| 15.09 |
| 6.33 |
| 15.09 |
| 15.33 |
| 24.08 |
| 25.17 |
| 31.67 |
| 21.45 |
| With Retrieval |
| 16.33 |
| 29.24 |
| 42.33 |
| 55.65 |
| 28.50 |
| 38.05 |
| 8.33 |
| 20.18 |
| 15.33 |
| 25.87 |
| 14.83 |
| 26.39 |
| 26.75 |
| Self-RAG |
| 40.33 |
| 48.54 |
| 41.50 |
| 56.56 |
| 22.17 |
| 34.38 |
| 16.00 |
| 28.73 |
| 15.00 |
| 28.32 |
| 12.67 |
| 26.03 |
| 30.85 |
| CtrlA |
| 13.72 |
| 18.28 |
| 25.25 |
| 33.94 |
| 12.76 |
| 13.16 |
| 43.73 |
| 47.09 |
| 19.66 |
| 27.10 |
| 21.40 |
| 27.21 |
| 25.28 |
| SPAREPKSPARE_{PK} |
| 26.67 |
| 35.41 |
| 50.33 |
| 58.70 |
| 34.83 |
| 39.48 |
| 14.33 |
| 23.33 |
| 7.00 |
| 10.13 |
| 15.67 |
| 18.49 |
| 27.86 |
| SPARECKSPARE_{CK} |
| 4.50 |
| 7.53 |
| 9.00 |
| 12.75 |
| 1.83 |
| 3.97 |
| 0.83 |
| 2.84 |
| 17.50 |
| 24.29 |
| 20.50 |
| 27.73 |
| 11.11 |
| ITI |
| 0.33 |
| 7.87 |
| 2.83 |
| 14.49 |
| 2.33 |
| 11.85 |
| 0.17 |
| 6.69 |
| 0.50 |
| 5.82 |
| 0.00 |
| 7.25 |
| 5.01 |
| TruthX |
| 15.00 |
| 29.39 |
| 43.83 |
| 58.04 |
| 32.83 |
| 41.55 |
| 10.17 |
| 23.12 |
| 15.33 |
| 27.10 |
| 13.00 |
| 27.28 |
| 28.05 |
| CARE |
| 25.33∗ |
| 37.94∗ |
| 53.17∗ |
| 62.49∗ |
| 40.67∗ |
| 46.51∗ |
| 14.17∗ |
| 26.63∗ |
| 19.50∗ |
| 28.95∗ |
| 21.50∗ |
| 30.28∗ |
| 33.93 |

#### Implementation Details

All models are implemented using HuggingFace77
 7
 
 
 
 https://huggingface.co/, and we utilize the following checkpoints: ‘meta-llama/Llama-2-7b-chat-hf’, ‘meta-llama/Llama-2-13b-chat-hf’, ‘meta-llama/Llama-3.1-8B-Instruct’, and ‘Qwen/Qwen2.5-7B-Instruct’. Training is performed using 8 NVIDIA RTX A6000 48GB GPUs with the AdamW optimizer, 1×10−41× 10^{-4} learning rate, and 10 epochs. For retrieval, we adopt E5-base-v2 (Wang et al., 2024a) as the default retriever, using the ‘intfloat/e5-base-v2’ checkpoint. We retrieve five passages per query from the DPR version of the Wikipedia dataset (December 2018 snapshot)88
 8
 
 
 
 Since our pipeline uses a standard retriever, retrieval noise naturally arises from irrelevant, insufficient, or misleading documents. We do not artificially inject synthetic noise, reflecting a standard retrieval setting.. For additional experiments, BM25 (Robertson et al., 2009) is implemented using Pyserini (Lin et al., 2021). The latent dimension zz of the autoencoder is set to one-quarter of the hidden size, following Zhang et al. (2024), and is implemented as a 2-layer MLP. The editing strength λ is tuned for each model: 0.3 for LLaMA-2-7B-Chat and LLaMA-3.1-8B-Instruct, and 0.5 for both LLaMA-2-13B-Chat and Qwen-2.5-7B-Instruct. Most baseline experiments are conducted using FlashRAG (Jin et al., 2025). Further implementation details are provided in Appendix C.3, and the prompt templates used are provided in Appendix C.4.

#### 5.2 Experimental Results

Table 1 presents a quantitative evaluation of CARE across various instruction-tuned LLM backbones and QA benchmarks99
 9
 
 
 
 Additional experimental results are provided in Appendix D, including robustness analyses across different random seeds, evaluations with Qwen2.5-32B-Instruct (Yang et al., 2025b), Gemma-3-12B-IT (Kamath et al., 2025) and Qwen3-4B-Thinking (Yang et al., 2025a), and experiments on additional tasks and domains..
Overall, across different LLMs, CARE consistently achieves the highest average performance in RAG settings. These results lead to the following findings:

Existing RAG optimization and conflict-mitigation methods show uneven robustness across benchmarks.
Methods such as LLMLingua and Selective-Context reduce redundant context through compression or selection, but do not directly address conflicts between retrieved evidence and parametric knowledge. SURE, Self-RAG, and CtrlA achieve strong results on specific datasets, yet their gains are less consistent across benchmarks, particularly in multi-hop settings. Likewise, conflict-mitigation methods such as CAD and IRCAN can degrade under noisy retrieval, while Opin shows strong performance on Qwen-2.5-7B-Instruct but substantially weaker results on LLaMA-based models. SPARE tends to favor parametric knowledge, and truthfulness-oriented methods such as TruthX and ITI also show limited robustness in noisy, conflict-prone RAG settings. Overall, these results suggest that existing retrieval-optimization and conflict-mitigation strategies do not consistently provide robust improvements across datasets and model families.

CARE improves average performance across noisy retrieval settings.
CARE achieves the highest average performance across all model families. These results suggest that the learned representation-editing direction can provide gains across different LLM backbones.
Although CARE is trained only on NQ, it also improves average performance on out-of-domain datasets, indicating that the learned editing direction is not limited to the training dataset.
Notably, CARE consistently improves over the standard With Retrieval baseline across all models and datasets,
including single-hop and multi-hop QA benchmarks. Since these improvements are statistically significant in most cases, the results demonstrate consistent conflict-mitigation benefits in noisy RAG settings.

Figure 2: Performance under explicit knowledge conflict. We compare CARE with conflict-mitigation baselines (CAD, IRCAN) and With Retrieval on NQ-SWAP and NOISY-NQ-SWAP.

CARE remains effective under explicit knowledge conflict and retrieval noise.
We evaluate CARE on NQ-SWAP (Longpre et al., 2021), where the retrieved context supports an answer conflicting with the model’s parametric knowledge.
In addition, we introduce NOISY-NQ-SWAP as a stress-test setting by adding retrieved noise contexts alongside the gold context1010
 10
 
 
 
 The noise contexts are constructed by retrieving the top-4 documents. To avoid unintended overlap with the original answer in NQ-SWAP, we filter out contexts containing the original answer..
As shown in Figure 2, CARE outperforms the compared baselines across the evaluated metrics.
In NOISY-NQ-SWAP, where noisy contexts are introduced, CARE maintains higher performance than both conflict-mitigation baselines and With Retrieval.
These results suggest that inference-time representation editing can improve robustness under explicit knowledge conflict and retrieval noise.

#### 5.3 Analysis

We conduct a series of analysis experiments to investigate the impact of various components in our method. We use NQ and LLaMA-3.1-8B-Instruct for analyses, considering space constraints.

Table 2: Transition-based analysis of how external knowledge affects model responses.

| Method |
| Retention ↑ |
| Resolution ↑ |
| Corruption ↓ |
| With Retrieval |
| 5.83 |
| 35.13 |
| 6.17 |
| SURE |
| 4.92 |
| 32.58 |
| 7.08 |
| IRCAN |
| 5.17 |
| 31.79 |
| 6.83 |
| CARE |
| 5.79 |
| 36.42 |
| 6.13 |

#### Transition Analysis of External Knowledge

To more rigorously assess how external knowledge affects model responses, we conduct a transition-based analysis of answer correctness, as shown in Table 2.
We report the average EM across NQ, TriviaQA, PopQA, and SQuAD.
Retention denotes cases where the model’s parametric knowledge remains correct and stable even after incorporating noisy external documents.
Resolution refers to cases where the model initially fails to answer correctly but succeeds once external knowledge is added, indicating successful conflict resolution.
Corruption captures cases where a correct parametric answer is overturned into an incorrect one after external knowledge is introduced, reflecting cases where retrieved context harms an already correct response.
Retention score is almost identical to that of With Retrieval, indicating that, unlike other methods, it very rarely degrades performance on instances where the model already produces the correct answer. At the same time, CARE achieves the highest Resolution, demonstrating its ability to supplement incomplete parametric knowledge with retrieved information. The lowest Corruption indicates that CARE does not corrupt answers that were already correct based solely on parametric knowledge, even in the presence of retrieval-induced noise. These results suggest that CARE improves accuracy by effectively integrating knowledge while minimizing side effects.
We provide a fine-grained conflict-type analysis in Appendix E.3.

Figure 3: 2D projection of representations for positive (blue) and negative (red) samples.

#### Visualization of Knowledge Conflict Space

Figure 3 shows the 2D projection of positive and negative sample representations using PCA. The visualization reveals that the two groups form separable clusters in the representation space, providing qualitative evidence that the learned latent space distinguishes evidence-aligned generations from conflict-associated erroneous generations. The positive samples exhibit a more compact structure, suggesting more consistent representations under evidence-aligned generation.

Table 3: Ablation results across four QA datasets. The values in parentheses indicate performance changes relative to the full method.
ℒreconL_{recon} denotes the reconstruction loss, and ℒsupconL_{supcon} represents the supervised contrastive loss. δ is the conflict mitigation direction vector.

| NQ |
| TriviaQA |
| PopQA |
| SQuAD |
| Method |
| EM |
| F1 |
| EM |
| F1 |
| EM |
| F1 |
| EM |
| F1 |
| CARE |
| 38.50 |
| 51.31 |
| 59.67 |
| 69.96 |
| 40.33 |
| 48.84 |
| 30.33 |
| 41.85 |
| w/o ℒreconL_{recon} |
| 0.50 (↓38.00) |
| 3.08 (↓48.23) |
| 1.00 (↓58.67) |
| 5.63 (↓64.33) |
| 0.83 (↓39.50) |
| 3.46 (↓45.38) |
| 0.67 (↓29.67) |
| 3.21 (↓38.64) |
| w/o ℒsupconL_{supcon} |
| 37.17 (↓1.33) |
| 49.33 (↓1.98) |
| 59.17 (↓0.50) |
| 69.12 (↓0.84) |
| 39.67 (↓0.67) |
| 48.45 (↓0.40) |
| 29.50 (↓0.83) |
| 40.75 (↓1.10) |
| −δ- |
| 28.33 (↓10.17) |
| 43.51 (↓7.80) |
| 48.50 (↓11.17) |
| 62.08 (↓7.88) |
| 28.83 (↓11.50) |
| 41.24 (↓7.62) |
| 24.50 (↓5.83) |
| 36.68 (↓5.17) |
| Random δ |
| 22.17 (↓16.33) |
| 36.86 (↓14.45) |
| 36.33 (↓23.33) |
| 50.81 (↓19.15) |
| 19.50 (↓20.83) |
| 31.56 (↓17.28) |
| 17.33 (↓13.00) |
| 29.80 (↓12.05) |

#### Ablation Study

Table 3 presents ablation studies assessing the contribution of each component within CARE1111
 11
 
 
 
 Additional ablation studies on the autoencoder are provided in Appendix E.4.. Excluding the reconstruction loss ℒreconL_{recon} results in a substantial drop in both EM and F1 across all datasets. This indicates that preserving the input-output consistency in the autoencoder is critical for learning stable internal representations. Removing the supervised contrastive loss ℒsupconL_{supcon} also leads to performance degradation, confirming that contrastive learning helps distinguish knowledge-aligned and conflicting representations, thereby enhancing representational robustness.

To evaluate the role of the direction vector δ, we reverse the direction (−δ-) or replace it with a random vector (Random δ).
Performance drops with −δ-, suggesting that the method’s effectiveness depends on using the correct directional adjustment in latent space. Interestingly, the random vector causes a larger performance drop than the inverse vector. While −δ- steers the latent representation towards intensified knowledge conflict, reducing factual accuracy, the representation remains within the knowledge-relevant subspace, preserving the model’s language generation capabilities. Conversely, a random vector displaces the latent representation into arbitrary dimensions orthogonal to the knowledge conflict. This displacement acts as noise that disrupts the underlying representational structure essential for coherent text generation.

Finally, using a controlled dataset with identical output tokens, the two conditions remain distinguishable with an AUC of 0.93, indicating that the learned representations capture conflict-sensitive information beyond lexical differences.
Detailed analysis is provided in Appendix E.5.

Figure 4: Performance comparison under different retrieval methods and varying numbers of retrieved documents kk.

#### Effect of Retrieval Settings

Figure 4 compares performance under different retrieval strategies (E5 and BM25) and varying numbers of retrieved documents.
E5 generally yields stronger downstream QA performance than BM25, but CARE consistently improves over the corresponding With Retrieval baseline under both retrievers.
This suggests that the benefit of CARE is not tied to a specific retrieval method.
Performance is relatively similar when only one document is retrieved (k=1k=1), while increasing kk generally improves performance by providing additional evidence despite introducing more noisy context.
Overall, these results indicate that our representation editing can improve robustness across different retrieval conditions.

Figure 5: Performance variation with respect to λ (left) and the number of edited layers (right). λ denotes the strength of representation editing, while # Layers indicates the number of layers in which editing is applied.

#### Impact of Hyperparameter

Figure 5 shows the impact of different hyperparameter settings on model performance. In the left plot, increasing λ sharply decreases performance, suggesting that while moderate perturbation is beneficial, excessive intervention can degrade representation editing (Meng et al., 2023; Li et al., 2023a; Sun et al., 2026).
The right plot shows the effect of varying the number of layers used for representation editing. Using the top 5 most informative layers achieves the best performance, indicating that targeted intervention is sufficient to mitigate knowledge conflicts. In contrast, editing all layers degrades performance, highlighting the importance of avoiding over-intervention.

Table 4: Comparison of editing directions on conflict-focused and standard QA settings.

| NQ-SWAP |
| NOISY-NQ-SWAP |
| NQ |
| Editing Direction |
| EM |
| F1 |
| EM |
| F1 |
| EM |
| F1 |
| With Retrieval |
| 22.00 |
| 27.28 |
| 8.50 |
| 13.93 |
| 35.83 |
| 49.64 |
| Non-conflict Error Direction |
| 27.00 |
| 39.86 |
| 8.70 |
| 11.24 |
| 37.16 |
| 49.94 |
| CARE Direction |
| 39.83 |
| 44.89 |
| 12.17 |
| 17.43 |
| 38.50 |
| 51.31 |

#### Distinguishing Conflict-Associated Errors from Generic Prediction Errors

To distinguish conflict-associated failures from generic incorrectness, we compare incorrect generations with and without parametric-contextual conflict. Their representations remain highly separable (AUC = 0.96), indicating that the learned representation captures information beyond correctness alone. We further learn an editing direction from non-conflict errors using the same procedure. As shown in Table 4, CARE substantially outperforms this direction on the conflict-focused NQ-SWAP and NOISY-NQ-SWAP benchmarks, while showing only a marginal advantage on standard NQ. This contrast suggests that CARE’s effect is particularly associated with conflict-related failures rather than generic error correction.

#### Efficiency and Qualitative Analyses

We provide efficiency and qualitative analyses in Appendix E.6 and Appendix F, respectively.
These analyses show that CARE introduces only modest inference overhead while producing more reliable answers under noisy RAG settings.

### 6 Conclusion

In this work, we proposed CARE, an inference-time representation editing method for improving the robustness of RAG under noisy knowledge conflict settings.
CARE trains an autoencoder-based module to learn a latent editing direction from intermediate representations associated with correct and incorrect generations, and applies this direction to selected LLM layers during inference.
Experimental results across multiple LLMs and QA benchmarks show that CARE improves answer accuracy over retrieval-based, conflict-mitigation, and inference-time truthfulness baselines, particularly under noisy retrieval conditions.
These findings suggest that representation-level intervention is a promising direction for improving reliable, knowledge-grounded response generation in RAG systems.

### Acknowledgements

This research was supported by Basic Science Research Program through the National Research Foundation of Korea (NRF) funded by the Ministry of Education (NRF-2021R1A6A1A03045425).
This work was supported by Institute for Information & communications Technology Promotion (IITP) grant funded by the Korea government (MSIT) (RS-2024-00398115, Research on the reliability and coherence of outcomes produced by Generative AI).
This work was supported by the Commercialization Promotion Agency for R&D Outcomes (COMPA) grant funded by the Korea government (Ministry of Science and ICT) (2710096072).
This work was supported by the Institute of Information & Communications Technology Planning & Evaluation (IITP) grant funded by the Korea government (MSIT) (IITP-2026-RS-2026-25615817, AI Star Fellowship Support Program).
