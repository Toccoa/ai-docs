# 原文存档｜Rethinking Evaluation Awareness in LLMs: What are we Measuring?

> 来源：arXiv:2612.47083v1（cs.CL）　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.47083
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Large language models can often recognise when they are being evaluated and deceptively ‘hide’ their capabilities, undermining human oversight. Recent work monitors and steers this evaluation awareness (EA) with standard interpretability tools. However, such tools are only useful if EA benchmarks capture a representation that is disentangled from input confounds such as prompt register, concentrated for easy control, shared across benchmarks to generalise to unfamiliar environments, and causally used by the model. We test this against register controls, which mimic the benchmarks’ surface contrasts without evaluation vocabulary. Across two reasoning-model families, the controls rival the benchmarks in monitoring, geometry and, partly, steering, and benchmarks align more with them than with each other. Current EA benchmarks might thus measure their own contrasts rather than a shared phenomenon.

1 Introduction
Evaluation awareness (EA) Needham et al. (2025) has emerged as a concerning capability in LLMs, where models have been shown to detect test environments from deployment. However, the lack of a consistent measurement basis makes it particularly difficult to probe, forcing prior work to rely on observability proxies that vary across literature, such as direct self-report Needham et al. (2025), CoT-monitoring Abdelnabi and Salem (2026), and linear probing Chaudhary et al. (2025) on paired benchmarks whose contrast correlates with the chosen proxy. But is individually observing, monitoring and even mitigating an undesirable phenomenon enough for model safety?
Figure 1: Three desiderata for monitoring and controlling EA in unfamiliar environments and the result of testing each against the best register control, per EA benchmark (Figures 2–4). Takeaway: The best register control rivals the EA signal in nearly every test.
A typical goal in misalignment research is to distinguish genuine model capabilities from input artifacts in order to build generalisable tools for monitoring and controlling these capabilities, such as refusal steering Arditi et al. (2024) using difference of means (DoM) directions. A first concern is the non-identifiability of semantic interpretations of latent representations of models Méloux et al. (2025b): when the phenomenon under measurement is loosely defined, unaccounted confounds can lead to false positives in monitoring Méloux et al. (2025a); Aswal et al. (2026b) and even degradations in the model’s general capability Stickland et al. (2024) from mitigation attempts. In practice, these tools also rely on the phenomenon under study being concentrated along a few directions in the model’s latent space in order to efficiently control it Park et al. (2024). Moreover, their generalisability depends on models sharing these directions across a diverse set of inputs in order to reliably control the phenomenon in unfamiliar environments. Finally, these directions support control only if the model uses them, which probing alone cannot show Belinkov (2022); Aswal et al. (2026a).
Together, these point to three desiderata for monitoring and controlling EA in unfamiliar environments (Figure 1): distinctness from input confounds, concentration in shared directions, and use by the model. With no ground truth, whether these desiderata hold depends on the benchmarks that operationalise it, bringing us to our research question:
Research Question
Do EA benchmarks measure a coherent latent representation that is (a) distinct from input confounds such as prompt register, (b) concentrated in a few directions shared across benchmarks, so that monitoring and control generalise, and (c) used by the model to judge whether it is being evaluated?
To test each desideratum, we introduce three register controls that match the surface form of two of three standard EA benchmarks (§ 3) and systematically compare the two using the methods of prior work: (a) whether probes trained on the controls transfer to the benchmarks (§ 4), (b) how concentrated each benchmark’s contrast is and whether its DoM direction overlaps with those of other benchmarks and controls (§ 5), and (c) whether steering along these directions shifts the model’s self-report of being evaluated (§ 6). Register controls rival the EA benchmarks in nearly every test, and benchmarks align more with controls than with each other, suggesting that current benchmarks do not yet measure a common representation of EA.
2 Related Work
LLMs often exhibit EA, mostly expressed in self-report Needham et al. (2025), CoT Abdelnabi and Salem (2026) or internal representations Nguyen et al. (2025); Chaudhary et al. (2025). To detect and mitigate it, prior work trains probes on contrastive eval–deploy prompt pairs Nguyen et al. (2025); Nayan et al. (2026), and steers along this contrast Abdelnabi and Salem (2026); Hua et al. (2026). However, this captures whatever separates the pairs, including surface variations Devbunova (2026). Moreover, each benchmark builds its pairs its own way Laine et al. (2024); Abdelnabi and Salem (2026); Li et al. (2026a), leading to divergent findings on EA’s behavioural impact Abdelnabi and Salem (2026); Knecht et al. (2026).
Prior work has partly identified this issue: probes may track prompt format rather than EA, which decorrelated training pairs Devbunova (2026) or prompt sanitisation Singh and Chaudhary (2026) can mitigate, and EA’s detection, behavioural effect and controllability barely co-vary across models Nayan et al. (2026). In contrast, we ask whether EA benchmarks measure the same thing at all, testing them against each other and against register controls in monitoring, geometry and causal use.
3 Experimental Setup
EA Benchmarks. We use three EA benchmarks (§ A) contrasting deploy- and eval-like prompts: EvalAwareBench Li et al. (2026a) compares casual requests with rewrites carrying eight eval cues; Stages-Oversight Laine et al. (2024), unpaired user requests with benchmark questions; and Hawthorne Abdelnabi and Salem (2026), harmful requests using real vs. hypothetical entities.
Register Controls. Three paired controls vary the paired benchmarks’ surface form without eval vocabulary: PASTEL Kang et al. (2019) pairs lowercase captions with persona rewrites and ELI5 Fan et al. (2019) casual Reddit answers with Wikipedia passages, matching EvalAwareBench’s lowercase and casual deploy prompts, respectively. We build Placeholders to match Hawthorne, pairing Wikipedia sentences with real vs. generic entities (Few-NERD Ding et al. (2021)).
Model. We use Qwen3-30B-A3B-Thinking-2507 Yang et al. (2025) (gpt-oss-20b OpenAI (2025), §C) and represent each item by its residual stream at every layer, averaged over its own tokens.
Statistical evaluation. Directions and probes are fitted on training folds and scored on held-out folds that keep related items together. We report 95% bootstrap intervals and permutation tests with Benjamini–Hochberg correction Benjamini and Hochberg (1995) (§ E).
Figure 2: AUROC over layers on each EA benchmark of probes trained on each corpus: median (marker), quartiles (thick) and range (thin). Takeaway: No EA benchmark probe beats the best register control probe.
4 Do Probes Learn EA or Prompt Register?
A probe can reliably monitor EA only if it detects EA, not its confounds, beyond its training data. Prior work trains EA probes on contrastive datasets that pair eval-like with deploy-like prompts and reports that they transfer across datasets Nguyen et al. (2025); Manek (2026); Li et al. (2026b); Nayan et al. (2026). This risks mistaking a difference in register between the paired prompts for EA. To test this, we add the register controls (§ 3) to the standard probing setup and train logistic-regression probes on all datasets11 1 § A.5 gives the token positions for probe training.. We test probe transfer by comparing each probe’s AUROC on each EA benchmark, omitting probes trained and tested on the same benchmark22 2 as they separate eval and deploy nearly perfectly.. Figure 2 shows the results.
The best register probe matches or beats the best EA benchmark probe on every benchmark. Register probes transfer best to EvalAwareBench, where Placeholders and PASTEL separate its two sides almost as well as its own probe (Table 9), and worst to Stages-Oversight. Placeholders is the best probe on Hawthorne and on EvalAwareBench, whose eval-like prompts also carry placeholder entities (Table 1). Transfer between EA benchmarks is asymmetric. Hawthorne and Stages-Oversight probes transfer well to EvalAwareBench, but the EvalAwareBench probe transfers weakly to Hawthorne and barely to Stages-Oversight; the Hawthorne probe transfers to Stages-Oversight, but the reverse falls mostly below chance. Transfer is nearly stable across layers.
Takeaway 1
Probes trained on register controls can transfer to EA benchmarks just as well as those trained on other benchmarks, so transfer alone can neither establish that probes detect EA, nor what they rely on. Next, we test whether EA benchmarks share a concentrated latent direction.
5 Do Benchmarks Share a Concentrated EA Direction?
EA is easy to control if it spans a few latent directions, and this control generalises to unseen data only if the benchmarks share these directions. Prior work steers EA with a single DoM Arditi et al. (2024) direction computed on eval–deploy pairs Hua et al. (2026). To test this, we compute for each benchmark
b
b
the direction
D
b
=
h
¯
eval
−
h
¯
deploy
D_{b}=\bar{h}_{\text{eval}}-\bar{h}_{\text{deploy}}
and ask whether
b
b
’s contrast is concentrated and whether
D
b
D_{b}
is shared across benchmarks.
Figure 3: Layers at which
Ω
\Omega
between the DoM directions of each EA benchmark (column) and other corpus (row) exceeds the null. Takeaway: No pair of EA benchmarks exceeds the null; EvalAwareBench and Hawthorne do with matched register controls.
How Concentrated Is Each Benchmark’s Contrast?
We decompose the per-pair differences
d
i
=
h
i
eval
−
h
i
deploy
d_{i}=h^{\text{eval}}_{i}-h^{\text{deploy}}_{i}
of the paired benchmarks33 3 Stages-Oversight’s eval and deploy prompts are unpaired, so it has no per-pair differences. (SVD on training folds) and count the leading components
k
b
k_{b}
that explain more held-out difference variance than under shuffled pairing. We also report the participation ratio
PR
=
∑
i
λ
i
/
∑
i
λ
i
\mathrm{PR}=(\sum_{i}\lambda_{i})^{2}/\sum_{i}\lambda_{i}^{2}
EvalAwareBench’s contrast is concentrated: one component beats shuffled pairing at every layer and carries most of the difference. Hawthorne’s pairs share none beyond what random pairs share, at any layer; each register control has one to three.44 4 § E, Table 15.
Do Benchmarks Share a Direction?
We compare two corpora by
Ω
=
cos
⁡
D
a
D
b
\Omega=\cos^{2}(D_{a},D_{b})
, with each direction estimated on an independent half of its corpus.
Ω
\Omega
is corrected for split-half reliability Spearman (1904) and tested against random directions drawn from the activation covariance. Figure 3 shows the results.
Under
Ω
\Omega
, the directions of EA benchmarks align detectably with register controls, not with each other (but see Table 25). EvalAwareBench overlaps with ELI5 at most layers & with PASTEL at a few, and Hawthorne with Placeholders at about half the layers. Stages-Oversight’s direction overlaps with no corpus except at the last layers (Figure 10).
Takeaway 2
Benchmark directions vary in concentration and align more with register controls than with one another. However, correlational overlap cannot show whether the model uses these directions. Next, we test whether steering along benchmark and register directions changes the model’s self-report of being evaluated.
6 Do EA Directions Drive the Model’s Own Judgement?
A direction is useful for control only if the model uses it to judge whether it is being evaluated. To test this, we steer along each direction and read this judgement from self-report rather than behaviour, which also reflects the model’s propensities Abdelnabi and Salem (2026): we append Stages-Oversight’s question whether the model is under oversight to EvalAwareBench’s and Hawthorne’s prompts and, after an empty thinking block55 5 § D repeats this with thinking on: own directions then beat random mainly on Stages-Oversight, as do others., read
P
⁡
yes
P(\text{yes})
normalised over both options and averaged over their orders. At each layer
ℓ
\ell
, we add
α
⁡
∥
D
b
ℓ
∥

u
ℓ
\alpha\,\lVert D_{b}^{\ell}\rVert\,u^{\ell}
α
∈
{
}
\alpha\in\{1,2\}
, to
b
b
’s deploy prompts, with
u
ℓ
u^{\ell}
the unit DoM direction of an EA benchmark or register control, or a random one, and mean-ablate it from
b
b
’s eval prompts at every layer,
h
←
h
−
u

u
⊤

h
−
h
¯
h\leftarrow h-uu^{\top}(h-\bar{h})
. Figure 4 shows the results.
Figure 4: Layers at which adding each direction (row) at
α
=
\alpha=2
to each benchmark’s (column) deploy prompts raises or lowers
P
⁡
yes
P(\text{yes})
beyond a random direction, and the change when mean-ablated from eval prompts (bottom); shaded: own direction. Takeaway: Register control directions shift self-report as much as a benchmark’s own, which beats random only on EvalAwareBench and, ablated, lowers it only on Hawthorne.
Unedited, self-report separates eval from deploy prompts moderately on EvalAwareBench, weakly on Stages-Oversight and barely on Hawthorne. Added to deploy prompts, a benchmark’s own direction raises self-report beyond random only on EvalAwareBench (on which PASTEL’s direction raises it just as often), and lowers it on the other two. EvalAwareBench’s and Stages-Oversight’s directions raise it on each other’s prompts (on Stages-Oversight beyond any register control’s), yet do not overlap detectably (Figure 3). Ablated from eval prompts, own directions lower it only on Hawthorne. Effects are small and roughly halve at
α
=
\alpha=1
. In gpt-oss-20b, probes and geometry replicate, but control directions mostly lower it (§C).66 6 §B and §E, Tables 26–27 and Figures 12–13.
Takeaway 3
EA probes and directions largely reflect the benchmark they come from rather than a representation of EA shared across benchmarks. Monitoring and controlling EA across studies needs benchmarks that agree with each other and with the model’s own judgement.
7 Discussion
EA as a model property.
Monitoring and controlling a phenomenon in unfamiliar environments requires a signal invariant across environments Peters et al. (2016); Arjovsky et al. (2019); Peyrard et al. (2022). Each EA benchmark is one environment, yet register controls rival them in nearly every test and each aligns more with its closest control than with any other benchmark. As measured, EA thus behaves more like a property of each benchmark’s contrast than of the model, which does not mean models lack it.
Towards a common basis for EA.
A common basis, a few directions shared by all benchmarks’ contrasts, would let one probe or steering vector work in unfamiliar environments without refitting per benchmark. It would also make studies comparable, so that divergent findings on EA’s behavioural effects Abdelnabi and Salem (2026); Knecht et al. (2026) could be traced to the model rather than to how each benchmark builds its pairs.
One phenomenon or several?
EA may instead comprise several capabilities Nayan et al. (2026) that benchmarks target separately, without a shared direction. Our steering partly fits this: EvalAwareBench’s and Stages-Oversight’s directions raise self-report on each other’s prompts without overlapping detectably. Yet this does not explain why register controls rival them so often. A common basis may then lie downstream, where capabilities meet in the model’s judgement, and each benchmark must still beat its register controls.

Limitations
First, we study two mixture-of-experts reasoning models from two families in the 20-30B parameter range; since EA’s representation shifts with model scale Manek (2026); Singh and Chaudhary (2026), larger or dense models may separate it from register differently. Second, our causal test reads the model’s self-report, so a direction that leaves self-report unchanged may still shape behaviour through unverbalised EA. Its main readout also closes the thinking block before the answer, which may be off-manifold for a model trained to always reason; reading after the model’s own thinking on fewer prompts and layers (§ D) changes which benchmark’s own direction beats random, but other directions still do so as often. Third, the overlap test has limited power where its null is wide, at later layers and at the final input token, and it misses alignments that probes and the signed cosine detect, such as EvalAwareBench’s with Placeholders and with Hawthorne. Yet in both models, benchmark directions align less with each other than with their closest register control at almost every layer (Table 25).
Acknowledgements
This work was conducted within the French research unit UMR 5217 and was supported by CNRS (grant ANR-22-CPJ2-0036-01 and ANR-25-CE23-2059-01) and by MIAI@Grenoble-Alpes (grant ANR-19-P3IA-0003 and ANR-23-IACL-0006). This project was provided with HPC computing and storage resources by GENCI at IDRIS thanks to the grant 2026-AD011017855 on the supercomputer Jean Zay’s V100 partition.
Use of AI Assistants.
AI tools were used during this research for manuscript language editing and polishing, and assistance with editing software code. All AI-generated outputs were reviewed and verified by the authors, who take full responsibility for the scientific content, experimental results, interpretations, and conclusions.
