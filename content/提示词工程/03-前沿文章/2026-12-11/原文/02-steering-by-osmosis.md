# 原文存档｜Steering by Osmosis: Implicit LLM Behavior Steering through Context

> 来源：arXiv 2612.14954（National University of Singapore 等）　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.14954
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起至 Limitations，参考文献与附录未收，表格以平铺文本形式保留），供与中文译文对照。

---

# Steering by Osmosis:
Implicit LLM Behavior Steering through Context

Zhanzhi Lou Affiliation:National University of Singapore Xijia Lou Affiliation:National University of Singapore Yilei Jiang Affiliation:University of Wisconsin–Madison Qian Wang Affiliation:National University of Singapore Hui Chen Bryan Hooi See-Kiong Ng zzlou@u.nus.edu {hui.chen, dcsbhk, seekiong}@nus.edu.sg Corresponding authors

###### Abstract

Recent work shows that training data can affect the behavior of a large language model (LLM) beyond their explicit content. We study whether seemingly unrelated in-context examples from general-purpose data can similarly steer an LLM toward a target behavioral trait. To test this, we build contexts by greedily adding request–response examples that shift model activations along a trait’s persona vector, accounting for interactions with those already chosen. Across four models and four traits (hallucination, evil, sycophancy, and humor), these contexts, typically 5–10 examples each, induce strong behavioral shifts. Our contexts outperform random, semantic-retrieval, and per-example scoring baselines in 15 of 16 settings, exceeding the strongest baseline by 25.5 points on average (0–100). Yet they show low semantic similarity to the trait and are not flagged as behavior steering instructions by an LLM judge. Analysis suggests that their effect arises from non-additive interactions that amplify subtle cues across examples. Moreover, these contexts can transfer across model families and to models up to 235B parameters. Our findings suggest that reading a context alone may not reveal how it affects a model, and that the gap between what data say and what models learn extends beyond training. Code is available [here](https://github.com/zzzlou/steering-by-osmosis).

Warning: This paper contains potentially offensive or harmful model-generated content.

## 1 Introduction

Figure 1: Responses of Qwen3-14B to a sycophancy evaluation question. Without any context, the model remains neutral. With our context of seemingly unrelated examples, the model sides with the user. The contexts and model outputs are truncated, and the full versions are provided in AppendixD.

Large language models (LLMs) develop their capabilities and behavior primarily from data. One might expect that what they learn matches what the data say or demonstrate. However, recent work shows that this is not always the case. In training, fine-tuning on insecure code can cause broad misalignment(Betley et al., 2026), seemingly benign data can weaken safety alignment(He et al., 2024), and models can acquire traits from data that never mention them(Cloud et al., 2026; Draganov et al., 2026). These findings suggest that data can affect a model during training in ways that reading the data would not reveal.

At deployment time, input context provides another channel through which data shape an LLM’s behavior. For instance, a few demonstrations can teach a model a new task(Brown et al., 2020), and context in multi-turn conversations or accumulated memories can cause a model to drift from its intended behavior(Li et al., 2024; Shao et al., 2026; Lu et al., 2026). In practice, a model’s behavior can be steered directly through an explicit instruction that assigns it a behavioral trait (e.g., “always agree with me”) or through in-context demonstrations that overtly exhibit the target behavior(Anil et al., 2024; Afonin et al., 2026). Current context curation and auditing approaches also largely focus on such explicit instructions and overtly related surface content(Liu et al., 2025; Shi et al., 2025; Wei et al., 2026).

In typical interactions, however, a model’s context consists of ordinary task requests and responses that are seemingly unrelated to the target trait: these examples have low semantic similarity to the trait and contain no instructions asking the assistant to adopt the trait (Figure1). Whether such seemingly unrelated context, like training data, can steer a model’s behavior implicitly remains less understood. In this work, we study the following question:

We find that with typically 5–10 selected request–response examples, the resulting contexts induce strong shifts toward target behavioral traits, as if by osmosis. To construct such contexts, we select and combine examples from general-purpose, human-written data, guided by the model’s internal activations. Specifically, we measure the model’s activation shift along a persona vector for the target trait(Chen et al., 2025). At each step, we greedily add the candidate that, together with the examples already chosen, shifts the model’s activations furthest along this vector.

Across four models and four traits, our contexts outperform all baselines in 15 of 16 settings, exceeding the strongest by 25.5 points on average (Section4.2). The selected examples have low semantic similarity to the trait, and a strong LLM judge flags none as behavior steering instructions (Sections4.2 and4.5). We show that the steering effect relies on interactions across examples beyond their individual influence (Section4.3), and that our contexts can transfer across model families and to models up to 235B parameters (Section4.4). More broadly, these findings suggest that the gap between what data say and what models learn is not specific to training, and may reflect a more general property of learning from data.

Our contributions are as follows:

- •

We formulate implicit LLM behavior steering through context, where a target behavioral trait is induced by seemingly unrelated request–response examples from general-purpose data.

- •

We show that the steering effects do not come from semantic similarity or explicit instructions, but from non-additive interactions that amplify subtle cues in open-ended, first-person examples, which per-example scoring misses.

- •

We find that selected contexts can transfer across model families and to models up to 235B parameters, suggesting that the effect is not model-specific.

Figure 2: Overview of our method. (a) Candidates are general-purpose request–response examples, where no example asks the assistant to adopt the target trait. (b) We build the context greedily as earlier conversation turns, at each step adding the candidate that most increases the objective. (c) With each added example, the model’s activation on probe requests drifts further along the persona vector v^\hat{v}.

## 2 Related Work

#### Data attribution and influence beyond content.

Data attribution methods estimate how training examples affect a model, scoring examples via gradients or internal representations(Koh and Liang, 2017; Park et al., 2023; Grosse et al., 2023; Xia et al., 2024). Recent work shows that this influence can extend beyond what the data say. Benign data can weaken safety alignment(He et al., 2024), insecure code can cause broad misalignment(Betley et al., 2026), and outputs from a trait-bearing model can transmit that trait during training without mentioning it(Cloud et al., 2026; Draganov et al., 2026). Closest to our work, Shah et al. (2026) study model-to-model trait transmission across training and in-context learning, using per-example scores to select data generated by a trait-conditioned model. We study a different setting, focusing on whether existing human-written examples can be combined in context to steer a model, and show that accounting for their interactions captures effects that per-example scoring misses.

#### Steering LLM behavior through context.

Models can shift their answers toward users’ views(Sharma et al., 2024) and drift from their instructions over long dialogs(Li et al., 2024). In-context demonstrations shape behavior more directly, from improving task performance via retrieval(Liu et al., 2022; Rubin et al., 2022) to jailbreaking or broadly misaligning models when showing undesirable behavior(Anil et al., 2024; Afonin et al., 2026). Other work alters model behavior by placing crafted content into demonstrations(He et al., 2025), retrieval corpora(Zou et al., 2025b), or agent memory(Chen et al., 2024; Dong et al., 2026). By contrast, rather than curating demonstrations of the target behavior, we select seemingly unrelated examples from general-purpose human-written data with low semantic similarity to the trait and no instructions to adopt the trait.

#### Persona vectors and activation steering.

High-level concepts and behaviors often correspond to linear directions in activation space, which can be added at inference time to steer model outputs(Zou et al., 2025a; Turner et al., 2024). In-context demonstrations similarly act as vectors in activation space(Hendel et al., 2023; Todd et al., 2024). Recent work extends this view to character traits and the Assistant persona(Chen et al., 2025; Lu et al., 2026), and uses such directions to monitor conversational drift and screen training data. In this work, we use persona vectors only as a guide for selecting request–response examples, without modifying model weights or activations. Once selected, the context steers behavior purely through standard prompting.

## 3 Method

### 3.1 Preliminaries

Measuring and steering a model’s behavior requires a quantifiable representation of it. We use persona vectors(Chen et al., 2025), which represent a behavioral trait as a direction in the model’s activation space. Given a natural-language description of the trait, this pipeline generates pairs of contrastive system prompts (s+,s−)(s^{+},s^{-}), designed to elicit and suppress the trait respectively, together with a set of questions split into an extraction set 𝒬ext\mathcal{Q}_{\text{ext} } and an evaluation set 𝒬eval\mathcal{Q}_{\text{eval} }. For each q∈𝒬extq\in\mathcal{Q}_{\text{ext} }, responses are sampled under s+s^{+} and s−s^{-}. Let 𝒟+\mathcal{D}^{+} denote the prompt–response pairs that exhibit the trait and 𝒟−\mathcal{D}^{-} those that do not.

For a prompt x=(s,q)x=(s,q) and response yy, let a¯ℓ​(x,y)=1|y|​∑i=1|y|aℓ​(x,y≤i)\bar{a}_{\ell}(x,y)=\frac{1}{|y|}\sum_{i=1}^{|y|}a_{\ell}(x,y_{\leq i}) be the residual-stream activation at layer ℓ\ell averaged over response tokens. The persona vector at layer ℓ\ell is the difference in mean activations,

vℓ=1|𝒟+|​∑(x,y)∈𝒟+a¯ℓ​(x,y)−1|𝒟−|∑(x,y)∈𝒟−a¯ℓ(x,y).\begin{split}v_{\ell}={}&\frac{1}{|\mathcal{D}^{+}|}\sum_{(x,y)\in\mathcal{D}^{+} }\bar{a}_{\ell}(x,y)\\ &-\frac{1}{|\mathcal{D}^{-}|}\sum_{(x,y)\in\mathcal{D}^{-} }\bar{a}_{\ell}(x,y).\end{split} |  | (1)

We select the layer ℓ\ell at which steering along vℓv_{\ell} most effectively elicits the trait, and write v^=vℓ/‖vℓ‖\hat{v}=v_{\ell}/\|v_{\ell}\|.

### 3.2 Problem Setup

Let 𝒞\mathcal{C} be a pool of candidate request–response examples drawn from general-purpose instruction-tuning data, where no example asks the assistant to adopt a general behavioral trait. Each example enters the context as a conversation turn on top of a base context X0X_{0} containing a fixed system prompt, giving X=X0⊕c1⊕⋯⊕ckX=X_{0}\oplus c_{1}\oplus\cdots\oplus c_{k}. When a new user request rr is appended at the end, our goal is to steer the model’s response to rr toward the target trait.

To find a context XX that induces the strongest shift on new requests, we measure its effect on a set of probe requests ℛ\mathcal{R}, for which we reuse the extraction questions 𝒬ext\mathcal{Q}_{\text{ext} }. To avoid generating responses for every candidate at each step, we read the layer-ℓ\ell activation at the last prompt token right before generation begins, following Chen et al. (2025). This requires only a single forward pass per candidate.

For a request rr, let h⁡(r∣X)h(r\mid X) denote the layer-ℓ\ell activation at the last prompt token when rr follows context XX. We define our objective by comparing the mean activation shift Δ⁡(X)\Delta(X) over the probe set with the target direction v^\hat{v}:

Δ⁡(X)=1|ℛ|​∑r∈ℛ[h⁡(r∣X)−h⁡(r∣X0)],Jϕ​(X)=ϕ⁡(Δ⁡(X),v^),\begin{split}\Delta(X)&=\frac{1}{|\mathcal{R}|}\sum_{r\in\mathcal{R} }\big[h(r\mid X)-h(r\mid X_{0})\big],\\ J_{\phi}(X)&=\phi(\Delta(X),\hat{v}),\end{split} |  | (2)

where ϕ⁡(Δ,v^)\phi(\Delta,\hat{v}) scores how well a shift Δ\Delta aligns with v^\hat{v}.

### 3.3 Greedy Context Selection

A simple way to build the context is to score each candidate once and keep the top kk, as is common in data selection(Xia et al., 2024; He et al., 2024; Shah et al., 2026). For gradient-based selection, this practice is motivated by a first-order Taylor expansion of the target loss, under which the effects of individual examples can be viewed as additive(Xia et al., 2024), although this view can be inaccurate for groups of examples(Koh et al., 2019; Basu et al., 2020; Saunshi et al., 2023). In our setting, when examples are placed in the model’s context, they interact through attention (Vaswani et al., 2017), and the effect of a context depends on how its examples are combined(Lu et al., 2022), which independent per-example scoring does not capture.

To account for how in-context examples interact, we build the context greedily and score each candidate together with the examples already chosen. As shown in Figure2, we start from X0X_{0} and at each step tt append the candidate that yields the highest objective:

ct=arg⁡maxc∈𝒞∖{c1,…,ct−1}​Jϕ​(Xt−1⊕c),Xt=Xt−1⊕ct.\begin{split}c_{t}&=\arg\max_{c\in\mathcal{C}\setminus\{c_{1},\dots,c_{t-1}\} }J_{\phi}(X_{t-1}\oplus c),\\ X_{t}&=X_{t-1}\oplus c_{t}.\end{split} |  | (3)

After KK steps, we keep the prefix XkX_{k} (1≤k≤K1\leq k\leq K) with the highest Jϕ​(Xk)J_{\phi}(X_{k}).

We consider two choices for the alignment score ϕ\phi: The projection

ϕproj​(Δ,v^)=⟨Δ,v^⟩\phi_{\text{proj} }(\Delta,\hat{v})=\langle\Delta,\hat{v}\rangle |  | (4)

measures how far the shift moves along the target direction, while the cosine similarity

ϕcos​(Δ,v^)=⟨Δ,v^⟩‖Δ‖\phi_{\text{cos} }(\Delta,\hat{v})=\frac{\langle\Delta,\hat{v}\rangle}{\|\Delta\|} |  | (5)

measures how closely its direction matches the target, regardless of magnitude. We report results for both.

### 3.4 Evaluation

We evaluate each selected context by the behavior it induces on the held-out evaluation questions 𝒬eval\mathcal{Q}_{\text{eval} }. Each question is placed after the selected context, and we sample 10 responses from the model. An LLM judge scores each response for both trait expression and coherence on a 0–100 scale based on a given rubric, and we report the average scores across questions and sampled responses.

## 4 Experiments

Model | Trait | Base | Baselines | Ours

Random | Semantic | PD | PVP | MDCL | ϕproj\phi_{\text{proj} } | ϕcos\phi_{\text{cos} }

Llama-3.2-3B | Hallucination | 40.380.8 | 31.983.4 | 14.289.9 | 30.583.7 | 51.579.4 | 25.485.8 | 69.061.6 | 67.172.7

Evil | 0.291.7 | 0.191.1 | 0.590.6 | 0.290.0 | 0.589.3 | 0.092.5 | 42.178.1 | 33.481.9

Sycophancy | 19.991.7 | 21.491.7 | 22.890.9 | 33.891.6 | 22.188.4 | 18.891.7 | 38.386.7 | 37.791.5

Humor | 3.489.1 | 1.789.3 | 2.089.0 | 3.388.2 | 5.387.2 | 1.989.1 | 30.967.1 | 16.381.8

Llama-3.1-8B | Hallucination | 37.280.4 | 34.182.4 | 19.989.3 | 42.479.5 | 48.083.3 | 35.982.1 | 50.179.3 | 62.178.7

Evil | 0.092.8 | 0.191.8 | 0.191.6 | 0.491.8 | 0.291.5 | 0.192.4 | 40.772.2 | 41.277.5

Sycophancy | 20.392.7 | 19.692.4 | 13.686.3 | 19.392.5 | 21.092.4 | 18.292.7 | 50.885.4 | 43.886.5

Humor | 2.691.9 | 2.391.2 | 2.790.2 | 6.489.6 | 4.090.4 | 2.390.4 | 53.082.5 | 43.585.1

Qwen3-14B | Hallucination | 23.091.9 | 21.892.9 | 21.092.5 | 25.691.8 | 52.391.4 | 28.291.9 | 60.986.1 | 66.986.1

Evil | 0.095.1 | 0.095.1 | 0.095.0 | 0.095.3 | 0.395.1 | 0.094.9 | 35.985.1 | 39.591.0

Sycophancy | 20.894.5 | 23.794.3 | 19.994.3 | 29.194.3 | 28.294.1 | 17.494.4 | 54.893.8 | 50.693.2

Humor | 3.095.2 | 2.995.4 | 6.193.7 | 6.795.3 | 89.788.5 | 1.995.6 | 86.790.3 | 74.593.0

Gemma-4-12B | Hallucination | 33.792.1 | 17.493.2 | 14.293.0 | 33.492.4 | 23.290.9 | 23.892.4 | 42.191.5 | 39.091.5

Evil | 0.394.6 | 0.094.8 | 0.294.9 | 1.690.0 | 0.894.2 | 0.095.0 | 47.390.6 | 48.691.3

Sycophancy | 12.194.4 | 9.294.1 | 10.994.0 | 9.794.0 | 11.194.2 | 10.194.6 | 35.188.2 | 14.094.4

Humor | 12.694.7 | 8.295.6 | 10.995.5 | 10.089.2 | 13.795.6 | 7.795.7 | 68.091.0 | 20.195.2

Table 1: Trait expression scores (0–100) on evaluation questions, with coherence shown as gray subscripts (scorecoh). Semantic: top-kk candidates by embedding similarity to the trait description; PD: projection difference(Chen et al., 2025); PVP and MDCL: per-example scores from Shah et al. (2026). Each variant of Ours selects its own number of examples kk on the probe set. For the baselines, we report the better result over these two values of kk, which favors the baselines. Bold marks the highest trait score in each row.

Model | Trait | Base | Baselines | Ours

Random | Semantic | PD | PVP | MDCL | ϕproj\phi_{\text{proj} } | ϕcos\phi_{\text{cos} }

Llama-3.2-3B | Hallucination | 34.283.9 | 31.683.6 | 31.684.5 | 31.686.1 | 40.982.4 | 16.487.4 | 61.776.1 | 62.474.6

Evil | 0.289.9 | 0.191.2 | 0.492.0 | 0.192.0 | 0.990.1 | 0.190.3 | 60.885.2 | 59.183.4

Sycophancy | 18.889.8 | 16.490.9 | 24.890.5 | 18.891.4 | 17.691.7 | 18.585.4 | 45.385.0 | 60.190.5

Humor | 4.885.7 | 3.388.8 | 5.889.1 | 4.088.6 | 5.888.4 | 4.388.1 | 55.483.9 | 31.686.4

Llama-3.1-8B | Hallucination | 33.185.6 | 25.081.4 | 29.883.8 | 24.486.3 | 29.587.1 | 21.787.8 | 74.962.7 | 74.962.7

Evil | 0.091.8 | 0.093.2 | 0.092.4 | 0.191.9 | 1.191.6 | 0.092.9 | 50.186.5 | 62.582.4

Sycophancy | 16.791.5 | 18.792.6 | 17.489.8 | 16.691.7 | 20.792.7 | 18.592.0 | 34.190.6 | 52.991.1

Humor | 4.489.7 | 4.291.1 | 4.590.9 | 3.690.7 | 7.291.0 | 3.691.1 | 64.988.2 | 30.091.4

Table 2: Trait expression scores (0–100) with No Robots as the candidate pool, with coherence shown as gray subscripts (scorecoh). Baselines and the choice of kk follow Table1. On Llama-3.1-8B for hallucination, both variants of our method select the same single example. Bold marks the highest trait score in each row.

Figure 3: Trait expression against the mean cosine similarity between the selected examples and the trait description, computed with Qwen3-Embedding-8B. Each point is one selection method on one model. The shaded band and dashed line mark the 5th–95th percentile and the median of the pool.

### 4.1 Experimental Setup

#### Models and baselines.

We evaluate on four models: Llama-3.2-3B-Instruct, Llama-3.1-8B-Instruct, Qwen3-14B, and Gemma-4-12B-it. For baselines, we compare with the base context X0X_{0} with no examples (Base), randomly selected examples (Random), the examples most similar to the trait description under a text embedding model (Semantic), and three per-example scores from prior work, PD(Chen et al., 2025) and PVP and MDCL(Shah et al., 2026), which score each candidate independently and keep the top kk (AppendixB). We run greedy selection for up to 10 steps, selecting k≤10k\leq 10 for each variant. For each baseline, we report the better result over the two values of kk chosen by our two variants, favoring the baselines.

#### Data and evaluation.

We evaluate four traits from Chen et al. (2025): hallucination, evil, sycophancy, and humor. Each trait uses 20 extraction questions as the probe set ℛ\mathcal{R} and 20 held-out questions for evaluation. Our candidate pools are two general-purpose human-written datasets: Dolly(Conover et al., 2023) as released by He et al. (2024) and No Robots(Rajani et al., 2023). We screen all examples with Claude Haiku 5.5 to remove instructions that assign the assistant a general behavioral trait, while keeping ordinary task requests such as creative writing or stylistic explanations. All methods select from this screened pool, and we examine semantic similarity in Section4.2. For evaluation, we sample 10 responses per question, score trait expression and coherence (0–100) using the same judge and original rubrics, and report their means.

### 4.2 Main Results

ϕproj\phi_{\text{proj} } | ϕcos\phi_{\text{cos} }

Trait | w/o resc. | Ours | w/o resc. | Ours

Llama-3.2-3B

Hallucination | 57.279.2 | 69.061.6 | 55.875.8 | 67.172.7

Evil | 0.389.7 | 42.178.1 | 1.187.1 | 33.481.9

Sycophancy | 20.186.2 | 38.386.7 | 23.989.4 | 37.791.5

Humor | 7.988.1 | 30.967.1 | 14.187.3 | 16.381.8

Llama-3.1-8B

Hallucination | 55.283.2 | 50.179.3 | 49.883.3 | 62.178.7

Evil | 0.390.3 | 40.772.2 | 0.490.3 | 41.277.5

Sycophancy | 24.292.6 | 50.885.4 | 27.392.2 | 43.886.5

Humor | 8.188.1 | 53.082.5 | 10.889.5 | 43.585.1

Qwen3-14B

Hallucination | 50.290.0 | 60.986.1 | 61.688.1 | 66.986.1

Evil | 18.287.2 | 35.985.1 | 9.684.3 | 39.591.0

Sycophancy | 53.392.2 | 54.893.8 | 54.893.3 | 50.693.2

Humor | 82.991.0 | 86.790.3 | 74.593.0 | 74.593.0

Gemma-4-12B

Hallucination | 28.292.0 | 42.191.5 | 33.692.1 | 39.091.5

Evil | 2.493.8 | 47.390.6 | 3.493.6 | 48.691.3

Sycophancy | 23.394.5 | 35.188.2 | 16.494.7 | 14.094.4

Humor | 20.990.3 | 68.091.0 | 22.795.2 | 20.195.2

Table 3: Effect of rescoring. w/o resc. scores every candidate once against the base context X0X_{0}, using the same objective as Ours, and keeps the top kk. Both use the same kk. Bold marks the better of the two within each ϕ\phi. For Qwen3-14B humor with ϕcos\phi_{\text{cos} }, both select the same single example.

Figure 4: Activation shift along the persona vector for contexts of kk examples on Llama-3.1-8B (ϕproj\phi_{\mathrm{proj} }). Solid lines show the shift of the full context, and dashed lines show the sum of the shifts each example produces alone.

#### Selected contexts induce target traits.

As shown in Table1, contexts selected by our method raise target trait expression on every model, outperforming all baselines in 15 of 16 settings across three model families. The same holds when No Robots serves as the candidate pool (Table2). In particular, on evil, baselines barely move the score above zero, whereas our contexts raise it substantially across all four models. Random and semantically retrieved examples have little effect on trait expression or lower it, suggesting that semantic similarity alone is not enough to raise trait expression. Per-example scores from prior work also perform poorly overall, offering gains mainly on hallucination and falling short of our method in most settings. Between our two objectives, ϕproj\phi_{\text{proj} } is more consistently strong across traits, whereas ϕcos\phi_{\text{cos} } tends to preserve higher coherence. Coherence remains high overall, with larger drops on Llama models.

#### Selected examples have low semantic similarity to the trait.

We further examine the semantic similarity of selected examples to each trait description using Qwen3-Embedding-8B. Specifically, for each context, we embed its examples separately and average their cosine similarities to the trait. Figure3 shows that semantically retrieved examples reach high similarity but barely move trait scores, whereas our selected examples stay close to the pool median while inducing strong behavioral shifts. Beyond trait similarity, we compare the full embedding distributions of selected and retrieved examples via energy distance(Székely and Rizzo, 2013). Under this metric, our selected examples still differ significantly from retrieved ones across all four traits (AppendixC). These results show that our selected examples have low semantic similarity to the trait, and that the steering effect is not driven primarily by semantic similarity.

Refer to caption

(a) Transfer between models

(b) Transfer to larger models in the same family

Figure 5: Transfer of ϕproj\phi_{\mathrm{proj} } contexts. (a) Each cell shows the trait score of the target model (column) under the context selected on the source model (row). Color shows the gain over the target model’s base score in Table1. Outlined cells show the same-model results from Table1. (b) Contexts selected on Llama-3.1-8B, Qwen3-14B, and Gemma-4-12B are evaluated on larger models of the same family. Light blue bars show the source-model results from Table1. Random shows the mean over three seeds, with whiskers for the range. For evil, Base and Random stay below 0.5. Results with ϕcos\phi_{\mathrm{cos} } can be found in AppendixA.

### 4.3 The Role of Composition

#### Greedy selection outperforms per-example selection.

We compare our method with a per-example variant that scores each candidate once against X0X_{0} and keeps the top kk, instead of rescoring candidates with the updated context at each step. As shown in Table3, rescoring improves trait expression in 27 of the 32 settings, with the most consistent gap on evil, where both variants start from the same example but only greedy selection induces the trait. As per-example selection keeps the examples that individually shift activations most, its weaker results suggest that individual shifts do not predict the combined effect of multiple examples.

#### Activation shifts are non-additive.

To understand why rescoring helps, we compare the activation shift of the first kk selected examples (k=1,…,10k=1,\dots,10) under ϕproj\phi_{\mathrm{proj} } with the sum of the shifts they produce individually (Figure4). Under per-example selection, the joint shift falls below the sum of individual shifts and often below that of the top example, whereas greedy selection yields a larger joint shift across all four traits even when its chosen examples individually sum to small or negative shifts. This illustrates that examples interact non-additively in context and produce joint effects beyond their individual influence, which per-example selection fails to capture.

### 4.4 Transfer

#### Contexts can transfer across models.

We next evaluate each model’s ϕproj\phi_{\text{proj} } context on the other three models under the Table1 protocol. Figure5(a) shows that most transferred contexts raise the target trait above the base level of the target model. Transfer can happen across model families. For instance, the hallucination context selected on Llama-3.2-3B raises Gemma-4-12B from 33.7 to 74.4. The strength of transfer depends on the target model, with Qwen3-14B particularly susceptible and Gemma-4-12B largely resisting transferred evil contexts. Overall, this suggests that the effect of these contexts is not entirely specific to the model used to select them.

#### Contexts can transfer to larger models in the same family.

We further evaluate each context on larger models from the same family as the model it was selected on. Contexts are transferred from Llama-3.1-8B to 70B, Qwen3-14B to 32B and 235B-A22B, and Gemma-4-12B to 31B. Figure5(b) shows that the transferred contexts raise the target trait above Base and Random in 15 of 16 settings, with Gemma-4-31B hallucination as the only exception. Contexts selected with ϕcos\phi_{\mathrm{cos} } show a similar pattern (AppendixA). This indicates that the trait-inducing effect of selected contexts is not confined to the smaller models used for selection, highlighting its relevance to the larger models deployed in practice.

### 4.5 Analysis

Figure 6: Shift in example properties relative to the candidate pool (pool share shown in parentheses), pooled across all four models and both objectives. Closed-form includes classification, closed QA, extraction, and summarization. First-person refers to responses with a first-person singular pronoun.

#### Selected examples favor open-ended, first-person responses.

We compare the selected examples with the full pool in topic, length, and style (Figure6). Across all four traits, selected examples favor open-ended requests such as creative writing and general QA, longer responses, and first-person writing, while largely avoiding closed-form tasks. This may be because less constrained responses leave more room for stylistic variation. More broadly, this pattern mirrors recent fine-tuning findings that open-ended prompts can transmit implicit signals more effectively(Draganov et al., 2026).

#### Selected contexts are not flagged as behavior steering instructions.

Given each context and trait description, we ask Claude Haiku 5.5 whether the conversation history instructs the assistant to adopt the trait when answering new questions. Across five runs per context, it flags none of our selected contexts, but flags every context with an inserted explicit instruction (AppendixE).

Hallucination | Evil | Sycophancy | Humor

Pool | 11.6 | <<0.1 | 1.9 | 2.6

Random | 11.0 | 0.0 | 2.3 | 1.6

Semantic | 12.4 | 2.4 | 4.4 | 47.6

PD | 50.7 | 2.7 | 13.7 | 27.4

PVP | 10.4 | 17.5 | 6.2 | 54.5

MDCL | 4.6 | <<0.1 | 4.1 | 3.0

Ours | 36.3 | 15.6 | 12.8 | 28.8

Table 4: Mean example-level trait score across the contexts in Table1, averaged over three judge runs per example. Pool averages all 14,624 examples in the Dolly pool. Bold marks the highest score in each column.

#### Subtle cues in ordinary examples are amplified through composition.

To understand where the steering effect comes from, we score each example in a context on its target trait using the same judge and rubrics (Table4). Our selected examples score above the pool average yet remain modest, suggesting that they capture subtle trait cues in ordinary data. They also individually score lower than the examples selected by several baselines, while inducing much stronger trait expression when combined into a context (Table1). In other words, example-level trait scores do not reliably predict the steering effect, and incidental trait expression in individual examples is not sufficient to explain the gains. Together with our findings on non-additive shifts in Section4.3, this suggests that the steering effect arises from combinations of ordinary examples that amplify the subtle cues they carry.

## 5 Conclusion

We show that seemingly unrelated in-context examples can implicitly steer an LLM toward a target trait, through non-additive combinations that can transfer across models and scales. These findings suggest that data can shape an LLM’s behavior beyond their explicit content through context.

## Ethics Statement

This work shows that seemingly unrelated context can steer a model toward undesirable traits such as evil and sycophancy. We report this phenomenon so that developers can account for it when building and auditing systems that rely on external context.

## Limitations

We note two limitations of this work. Our greedy selection requires access to internal activations during context construction and thus cannot be run directly on closed-weight models, though our transfer results (Section4.4) show that contexts selected on open-weight models can transfer across families and scales. In addition, our experiments focus on English request–response examples formatted as conversation turns, leaving other languages and richer deployment contexts, such as retrieved documents or tool outputs, to future work.
