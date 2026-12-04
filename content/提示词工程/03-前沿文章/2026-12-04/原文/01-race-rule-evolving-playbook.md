# 原文存档｜RACE: Rule-evolving Agentic Context Engineering

> 来源：Shanghai Jiao Tong University / Peking Union Medical College　｜　日期：2026-12-02
> 原文链接：https://arxiv.org/abs/2612.03366
> 说明：本文件为原文存档（arXiv HTML 清洗），自 Abstract 起、至 References 前截止，供与中文译文对照。

---

## Abstract

Large language model agents can solve increasingly complex tool-using tasks, yet adapting them to specialized domains remains difficult when model weights are fixed and task-specific supervision is limited. Recent context optimization methods improve agents by updating external prompts or playbooks based on past executions. However, existing methods often either rewrite monolithic playbooks, which risks eroding domain knowledge, or accumulate new guidance in an append-only manner, which inflates context length and dilutes relevant guidance. We introduce RACE (Rule-evolving Agentic Context Engineering), a framework that reconceptualizes playbook maintenance as rule-level evolutionary optimization: each rule is treated as an individual with empirically estimated utility, and the playbook evolves through principled variation, evaluation, and selection. Concretely, tree-structured rollouts expose contrastive behavioral evidence across execution branches for extracting reusable rule-level insights, an Upper Confidence Bound (UCB)-guided leave-out valuation estimates each rule’s empirical utility, and a gated protocol ensures that only beneficial edits survive. We evaluate RACE on three specialized tasks: our newly introduced GDVBench, a benchmark grounded in Gene-Disease Validity curation that requires agents to extract experimental evidence from scientific papers following expert-defined criteria; biomedical search-based question answering, where agents retrieve evidence from biomedical sources to answer domain-specific questions; and retrosynthesis planning, where agents use an available product library and a single-step retrosynthesis model to construct feasible synthesis routes. Across these tasks, RACE improves task performance while maintaining compact guidance, yielding a favorable trade-off between performance and context length. Code is available
at https://github.com/ChenZihao0121/RACE.

> 图注：Figure 1: 
Overall evaluation across three tasks.
We compare the Base agent, GEPA, ACE, and RACE (Ours) on GDVBench, Search-QA, and retrosynthesis planning.

## 1 Introduction

Large language model (LLM) agents have achieved strong empirical success across a wide range of domains, including interactive search, long-document understanding, and scientific discovery, by combining language reasoning with sequential decision making and tool use [1, 2, 3, 4, 5, 6, 7]. In practical deployments, such agents are typically built on top of a general-purpose frontier or open-weight LLM that serves as the base model for planning, acting, and integrating external feedback [2, 4, 6]. However, adapting these agents to a target task via large-scale task-specific training is often impractical due to constraints on annotation, compute, latency, and maintenance. Recent works [8, 9, 10, 11, 12, 13, 14] have increasingly explored prompt learning, which improves task performance without updating model parameters, but instead by optimizing prompts, instructions, memory, or other forms of runtime context. These works show that LLM agents can improve on a target task through iterative reflection over their own executions. For example, GEPA [10] optimizes prompts by reflecting on sampled trajectories and combining complementary updates from the Pareto-frontier of candidate prompts. ACE [11] further extends this idea by summarizing execution-time insights into a structured and evolving playbook.

However, existing context optimization methods still inherit playbook maintenance paradigms that are poorly matched to long-horizon agent improvement. GEPA treats the optimized context largely as a
prompt-as-document: each iteration can rewrite a monolithic artifact, which may produce concise updates but can also erode previously acquired task knowledge. ACE instead treats the playbook
as a playbook-as-log: execution-time insights are appended from single sampled trajectories, which preserves earlier knowledge but produces an increasingly long and noisy context built on narrow
behavioral evidence [15, 16]. Both paradigms lack an explicit rule-level mechanism for estimating which pieces of procedural knowledge actually improve downstream agent behavior. As a result, valuable rules may be silently overwritten in the document paradigm or buried among redundant entries in the log paradigm. These limitations suggest that context optimization for agents should not only decide what knowledge to add, but also maintain a selective population of rules whose utility can be empirically estimated, compared, and revised over time.

In this paper, we present RACE (Rule-evolving Agentic Context Engineering), a context optimization framework that reconceptualizes playbook maintenance as rule-level evolutionary optimization. Rather than rewriting a monolithic prompt or accumulating an unbounded playbook log, RACE maintains an active rule population in which each rule carries an empirically estimated utility score, enabling selective refinement over wholesale rewriting or append-only accumulation. Each training episode implements an integrated evolutionary loop with three coupled stages. Tree-structured rollouts generate contrastive behavioral evidence from shared decision prefixes, exposing where and why agent behavior diverges. UCB-guided valuation empirically estimates rule utility through targeted leave-out evaluations, allowing the system to distinguish helpful rules from harmful or redundant ones. A gated acceptance protocol then commits only edits that demonstrably improve deterministic rollout performance. These stages are tightly coupled: without contrastive evidence, the LLM lacks grounded behavioral signals for extracting reusable insights; without per-rule utility estimates, the LLM lacks reliable guidance for preserving or revising rules; and without selective acceptance, noisy revisions can accumulate and destabilize the rule pool.

Recent benchmark efforts have advanced the evaluation of AI systems for scientific reasoning by moving beyond narrow question-answer toward more realistic scientific reading and evidence assessment settings [17, 18, 19, 20]. For example, CGBench [19] evaluates language models on discerning and classifying scientific evidence in clinical genetics artifacts. However, benchmarks tailored to realistic agentic workflows in clinical genetics remain limited. In particular, CGBench is primarily text-based, which may overlook important evidence conveyed through figures and other non-textual scientific artifacts. This gap motivates an agent-oriented benchmark that more faithfully reflects real-world use cases, where agents are required to understand scientific papers and use the extracted evidence to support downstream decision making in clinical genetics.

To support this study, we further introduce GDVBench, a benchmark grounded in the ClinGen Gene-Disease Validity (GDV) workflow [21, 22]. In this setting, an agent is required to read scientific papers, curate experiment-level evidence, and assign structured classifications and scores according to the standard operating procedure (SOP). Beyond GDVBench, we evaluate our framework on diverse benchmarks including PaperSearchQA [23], BioASQ [24, 25], Retro* [26], and ChEMBL-1000 [27]. Across these settings, RACE consistently improves task performance over strong baselines while maintaining a compact additional context budget.

Our contributions are as follows:

- •

We propose RACE, a context optimization framework that maintains a utility-scored active rule pool and selectively refines it through contrastive trajectory evidence, bandit-guided rule valuation, and gated acceptance.

- •

We introduce GDVBench, a benchmark based on the ClinGen GDV workflow, where agents must understand scientific papers, curate experimental evidence, and perform SOP-guided scoring and classification.

- •

We demonstrate strong performance on GDVBench, PaperSearchQA, BioASQ, Retro*, and ChEMBL-1000, showing that our method improves accuracy while incurring only moderate additional
context overhead.

## 2 Benchmark and Motivation

### 2.1 GDVBench

> 图注：Figure 2: 
Overview of GDVBench.
(a) Task definition.
Given an SOP, a gene, a disease, a mode of inheritance (MOI), and a scientific paper, the agent interacts with the paper content to extract experimental evidence for gene-disease validity curation.
(b) Data collection pipeline.
(c) Benchmark agent framework.
Each paper PDF is parsed into structured text and page images. The agent interacts with the parsed paper through a toolbox before producing the final experimental evidence.

Gene-disease Validity (GDV) curation is a core task in clinical genetics, where curators assess the strength of evidence supporting or refuting the claim that variation in a gene causes a particular monogenic disease. ClinGen [21, 22] formalizes this process through standard operating procedures (SOPs), under which genetic, experimental, and contradictory evidence from the literature is collected and used to assign a GDV classification [28, 29]. Recent work such as CGBench [19] frames this process as a challenging scientific reasoning task for language models, requiring models to extract relevant experimental results, follow detailed curation guidelines, and reason over evidence from scientific publications. Building on this setting, we introduce GDVBench, a benchmark focused on experimental evidence extraction for GDV curation.

As shown in Figure 2 (a), each instance contains an SOP, a gene, a disease, a mode of inheritance (MOI), and an open-access scientific paper. The agent is asked to interact with the paper and extract the experimental evidence. Figure 2 (b) summarizes our data construction pipeline. We collect SOPs, open-access papers, and gene-disease-MOI metadata from ClinGen GDV records, and align each record with its referenced paper. We then remove cases whose evidence relies on multiple papers and apply LLM-assisted cleaning to discard annotations that cannot be verified from the paper content, yielding ClinGen records paired with paper PDFs and experimental evidence annotations. As illustrated in Figure 2 (c), each PDF is parsed by MinerU2.5 [30] into structured text and page images. The agent uses a toolbox to interact with the paper: Search retrieves relevant passages by keyword, while Get-Page inspects a specified page with a VLM instruction. Detailed data processing, annotation filtering, and tool implementation are provided in Appendix B.

### 2.2 Problem Statement

> 图注：Figure 3: 
Analysis of ACE playbooks and pruning effects.
Left: statistics of bullets in the playbook after ACE training. Positive denotes bullets with helpful counts no smaller than harmful counts, Negative denotes bullets with harmful counts greater than helpful counts, and Unmarked denotes bullets without recorded feedback.
Right: performance on GDVBench before and after removing Negative and Unmarked bullets from the playbook.

ACE [11] improves agent behavior by iteratively maintaining a playbook of natural-language bullets distilled from past trajectories. A key component of ACE is its LLM-based evaluation mechanism: after rollouts, the model reviews the current playbook and identifies which bullets appear helpful or harmful for the outcome. These judgments are accumulated as bullet-level feedback, such as helpful and harmful counts, and are implicitly treated as signals of rule utility for subsequent playbook updates. However, this evaluation mechanism depends on the LLM’s own explicit recognition of bullet usage. A bullet is recorded as helpful or harmful only when the model can explicitly identify and attribute its effect during reflection. As a result, the recorded feedback provides only a surface-level proxy for utility, rather than a reliable estimate of a bullet’s actual contribution to downstream performance. Based on this observation, we identify two major limitations of ACE-style playbook optimization.

#### Observation 1: Playbook bloat leads to increasing context overhead.

As shown in Figure 3, the final ACE playbook contains only a small number of bullets with explicit positive or negative feedback, while the majority remain unmarked. These bullets nevertheless stay in the prompt context, causing substantial token overhead and making the playbook increasingly long and noisy.

#### Observation 2: Explicit helpful/harmful feedback does not reliably reflect true utility.

A natural strategy is to prune bullets that are either negatively marked or never positively supported by recorded feedback. However, Figure 3 shows that removing all Negative and Unmarked bullets greatly reduces token usage but also leads to clear performance degradation on GDVBench. This indicates that many useful bullets influence agent behavior implicitly, even though the LLM does not explicitly recognize them as helpful during rollouts.

## 3 Method

> 图注：Figure 4: 
Overview of our RACE framework.
The agent renders an active rule pool, extracts insights from tree-structured rollouts, estimates rule utility through UCB-guided leave-out evaluation, and commits LLM edits through deterministic gating.

#### Problem setup.

Given a training set $\mathcal{D}_{\mathrm{train}}=\{(x_{i},y_{i})\}_{i=1}^{n}$ and a frozen agent $A_{\theta}$ with base prompt $p_{0}$, we seek a reusable rule pool $\mathcal{R}$ that maximizes the expected task score $s(\hat{y},y)\in[0,1]$:

$\mathcal{R}^{*}=\arg\max_{\mathcal{R}}\;\mathbb{E}_{(x,y)\sim\mathcal{D}}\bigl[s\!\left(A_{\theta}(x;p_{0},\mathcal{R}),\,y\right)\bigr].$
(1)

Unlike weight optimization, RACE updates only the external rule pool while keeping $A_{\theta}$ unchanged.

#### Overall training workflow.

As shown in Algorithm 1 and Figure 4, each training step starts from one example $(x,y)$. RACE first selects a small subset of active rules $\mathcal{S}$ by bandit-guided leave-out selection and forms a sub-playbook
$\mathcal{R}^{-}$ by removing $\mathcal{S}$. It then runs two processes in
parallel: a branch rollout under the full playbook $\mathcal{R}$, which returns a tree-structured trajectory $\mathcal{T}$ and the seed score $v_{\mathrm{pre}}$, and a deterministic leave-out rollout under $\mathcal{R}^{-}$, which returns $v_{\mathrm{sub}}$. The score difference is used to update the selected rules’ utilities. Finally, an LLM reflects over $\mathcal{T}$, proposes rule edits, and accepts them only if a deterministic post-update rollout improves over $v_{\mathrm{pre}}$ or solves the sample.

#### Contrastive trajectory evidence.

Instead of sampling only one independent trajectory, RACE constructs a rollout tree via online branching. A deterministic seed trajectory is decoded at temperature $0$; after each non-terminal step $t$, a child branch may be spawned (with nonzero temperature) that shares the prefix up to step $t$ and continues independently. The branch probability grows with the gap since the last split:

$p_{\mathrm{branch}}(t)=\min(p_{\max},\,1-\exp(-\lambda d_{t})),$
(2)

where $d_{t}$ counts turns since the last branch and $\lambda,p_{\max}$ are hyperparameters. The resulting tree collapses shared prefixes, letting the LLM compare branches that diverge at the same decision point and isolate which action or reasoning choice led to success or failure. The LLM outputs a compact reusable insight and a general rule-level lesson.

#### Bandit-guided leave-out rule valuation.

To estimate per-rule utility, RACE performs a lightweight leave-out evaluation alongside the main rollouts. Let $M$ be the number of active rules. At each training step, we choose $k=\max(1,\lfloor\sqrt{M}\rfloor)$ rules from the active pool according to an upper-confidence bound score [31]. For rule $r_{i}$ with mean estimate $\mu_{i}$, pull count $n_{i}$, and total pulls $T{=}\sum_{j}n_{j}$:

$b_{i}=\beta\sqrt{\tfrac{\log(T{+}1)}{\max(1,n_{i})}},\qquad\mathrm{UCB}_{i}=\mu_{i}+b_{i},\qquad\mathrm{LCB}_{i}=\mu_{i}-b_{i}.$
(3)

Unpulled rules are prioritized for exploration. The selected rules are removed as a group and the agent is re-evaluated deterministically on the same sample. The grouped leave-out reward is

$q=\mathrm{clip}\!\left(0.5+0.5(v_{\mathrm{pre}}-v_{\mathrm{sub}}),\;0,\;1\right),$
(4)

and each selected rule is updated via EMA:

$\mu_{i}\leftarrow(1-\alpha)\,\mu_{i}+\alpha\,q,\qquad n_{i}\leftarrow n_{i}+1.$
(5)

The rendered playbook displays $\mathrm{LCB}_{i}$ as a conservative value score to guide downstream rule editing.

#### Rule variation and gated selection.

Each rule $r_{i}\in\mathcal{R}$ is a versioned record (id, section, text, lineage, $\mu_{i}$, $n_{i}$). The playbook shown to the agent contains only active family heads; modifying a rule retires the old version and creates a new one, preserving attribution for utility estimates.
A LLM receives the playbook with Lower Confidence Bound (LCB) scores, the reflected insight, and the task context, then proposes Add, Modify, or Delete operations.
Edits are accepted only if a deterministic post-update rollout satisfies $v_{\mathrm{post}}>v_{\mathrm{pre}}$ or $v_{\mathrm{post}}=1$;
otherwise the LLM is retried up to $B$ times, after which the pre-curation state is restored.
Newly committed rules are initialized with $\mu_{0}=\mathrm{clip}(0.5+0.5(v_{\mathrm{post}}-v_{\mathrm{pre}}),\,0,\,1)$ and one pseudo-pull.

> 图注：Algorithm 1 RACE training loop

1:
 
 
 Training set $\mathcal{D}_{\mathrm{train}}$, initial playbook $\mathcal{R}_{0}$

 2:
 
 
 Optimized playbook $\mathcal{R}$

 3:
 
 
 $\mathcal{R}\leftarrow\mathcal{R}_{0}$

 4:
 
 
 for each training example $(x,y)\in\mathcal{D}_{\mathrm{train}}$ do

 5:
 
 
   $m\leftarrow|\textsc{ActiveRules}(\mathcal{R})|$

 6:
 
 
   $k\leftarrow\max(1,\lfloor\sqrt{m}\rfloor)$

 7:
 
 
   $\mathcal{S}\leftarrow\textsc{BanditSelect}(\mathcal{R},k)$

 8:
 
 
   $\mathcal{R}^{-}\leftarrow\textsc{RemoveRules}(\mathcal{R},\mathcal{S})$

 9:
 
 
 Parallel rollout and rule valuation:

 10:
 
 
   $(\mathcal{T},v_{\mathrm{pre}})\leftarrow\textsc{BranchRollout}(\mathcal{R},x,y)$

 11:
 
 
   $v_{\mathrm{sub}}\leftarrow\textsc{DeterministicRollout}(\mathcal{R}^{-},x,y)$

 12:
 
 
   $\mathcal{R}\leftarrow\textsc{UpdateRuleScores}(\mathcal{R},\mathcal{S},v_{\mathrm{pre}},v_{\mathrm{sub}})$

 13:
 
 
   $z\leftarrow\textsc{Reflect}(\mathcal{T},y)$

 14:
 
 
   for $b=1$ to $3$ do

 15:
 
 
    $\Delta_{b}\leftarrow\textsc{DecideRuleEdits}(\mathcal{R},z,x,y)$

 16:
 
 
    $\widetilde{\mathcal{R}}_{b}\leftarrow\textsc{ApplyEdits}(\mathcal{R},\Delta_{b})$

 17:
 
 
    $v_{\mathrm{post}}\leftarrow\textsc{DeterministicRollout}(\widetilde{\mathcal{R}}_{b},x,y)$

 18:
 
 
    if $v_{\mathrm{post}}>v_{\mathrm{pre}}$ or $v_{\mathrm{post}}=1$ then

 19:
 
 
      $\mathcal{R}\leftarrow\textsc{CommitAndBootstrap}(\widetilde{\mathcal{R}}_{b},v_{\mathrm{pre}},v_{\mathrm{post}})$

 20:
 
 
      break

 21:
 
 
    end if

 22:
 
 
   end for

 23:
 
 
 end for

 24:
 
 
 return $\mathcal{R}$

## 4 Experiments

### 4.1 Tasks and Baselines

#### Tasks and datasets.

We evaluate our method across three types of tool-using reasoning tasks.
Our primary benchmark is GDVBench, an SOP-guided clinical genetics curation benchmark that requires agents to understand complex clinical and genomic documents and extract structured biomedical information following expert-defined standard operating procedures.
We further evaluate on PaperSearchQA [23] and BioASQ [24, 25], two biomedical search-based question answering benchmarks where the agent must retrieve relevant evidence from a PubMed abstract corpus and synthesize the final answer. For these search-QA tasks, we use Search-R1 [3] as the base agent.
Finally, we evaluate on Retro* [26] and ChEMBL-1000 [27], two retrosynthesis planning tasks in which the agent is given access to an available product library and must call a single-step retrosynthesis model to construct a feasible synthesis route. For these chemistry planning tasks, we use Retro-R1 [32] as the base agent.

We construct controlled splits for each benchmark.
For GDVBench, we sample 100 examples for training, 100 examples for validation, and 200 examples for testing. For PaperSearchQA, we preserve the original category proportions and sample 100 examples for training, 100 examples for validation, and 200 examples for testing. For BioASQ, we sample 200 examples stratified by question category for evaluation. For Retro*, we sample 50 examples for training, 50 for validation, and 100 for testing. For ChEMBL-1000, we sample 100 examples as the test set. Across all methods and benchmarks, we instantiate the LLM component with the same backbone, DeepSeek-V3.2 [33], to control for differences in model capability. More experiment details are provided in Appendix C.

#### Baselines.

We compare our method with two recent context optimization methods, GEPA [10] and ACE [11].
Both baselines aim to improve the behavior of a fixed agent by optimizing external textual guidance rather than updating model weights, making them directly comparable to our rule-pool learning setting.
For a fair comparison, all methods are built on the same task-specific agents. We use the same training data, evaluation splits, and tool environments across methods unless otherwise specified.

### 4.2 Main Results

Table 1: Main results on GDVBench. We report extraction quality, point-based scoring accuracy, and additional context tokens. For Jaccard, precision, recall, and trend accuracy, values are reported as percentages, and values in parentheses denote absolute changes relative to the base agent.

| Method | Evidence extraction Jacc. $↑$ | Prec. $↑$ | Rec. $↑$ | Point scoring Trend $↑$ | MAE $↓$ | Add. context tokens $↓$ |
|---|---|---|---|---|---|---|
| Base agent | 36.94 | 39.32 | 69.13 | 46.56 | 0.2031 | – |
| GEPA [10] | 36.57 (-0.37) | 38.68 (-0.64) | 63.58 (-5.55) | 45.64 (-0.92) | 0.1824 (-0.0207) | 2083 |
| ACE [11] | 45.80 (+8.86) | 50.31 (+10.99) | 65.58 (-3.55) | 48.89 (+2.33) | 0.1715 (-0.0316) | 17507 |
| RACE (Ours) | 46.28 (+9.34) | 52.32 (+13.00) | 64.23 (-4.90) | 50.76 (+4.20) | 0.1660 (-0.0371) | 7643 |

Table 2: Main results on biomedical search-based question answering benchmarks. For PaperSearchQA and BioASQ, we report answer accuracy and additional context token count. Accuracy values are reported as percentages, and values in parentheses denote absolute changes relative to the base agent.

| Method | Search-QA PaperSearchQA Acc. $↑$ | BioASQ Acc. $↑$ | Avg. Acc. $↑$ | Add. context tokens $↓$ |
|---|---|---|---|---|
| Base agent | 53.5 | 38.0 | 45.75 | – |
| GEPA [10] | 60.5 (+7.0) | 43.5 (+5.5) | 52.0 (+6.25) | 1325 |
| ACE [11] | 67.5 (+14.0) | 44.5 (+6.5) | 56.0 (+10.25) | 8284 |
| RACE (Ours) | 70.0 (+16.5) | 50.0 (+12.0) | 60.0 (+14.25) | 3532 |

Table 3: Main results on retrosynthesis planning benchmarks. For Retro* and ChEMBL-1000, we report synthesis success rate as Pass@1 and additional context token count. Values in parentheses denote absolute changes relative to the base agent.

| Method | Retrosynthesis planning Retro* (Pass@1) $↑$ | ChEMBL-1000 (Pass@1) $↑$ | Avg. $↑$ | Add. context tokens $↓$ |
|---|---|---|---|---|
| Base agent | 0.82 | 0.56 | 0.69 | – |
| GEPA [10] | 0.64 (-0.18) | 0.53 (-0.03) | 0.585 (-0.105) | 1392 |
| ACE [11] | 0.79 (-0.03) | 0.59 (+0.03) | 0.69 (+0.00) | 6857 |
| RACE (Ours) | 0.83 (+0.01) | 0.61 (+0.05) | 0.72 (+0.03) | 2566 |

Figure 1, Table 1, Table 2, and Table 3 summarize the main results across GDVBench, biomedical search-based question answering, and retrosynthesis planning. Overall, our method improves the base agent on most metrics and achieves particularly clear gains across the tasks. We report additional context tokens as the number of extra prompt tokens added before the agent starts working, relative to the base agent. Across settings where ACE has been evaluated, our method uses substantially fewer additional context tokens, suggesting that the learned active rule pool provides a more compact source of task guidance.

#### Task performance with shorter playbooks.

On GDVBench, RACE uses 56.3% fewer playbook tokens than ACE and achieves a similar mean Jaccard score (46.28% versus 45.80%), with higher precision and lower recall (Table 1). On biomedical Search-QA, the RACE playbook is 57.4% shorter than ACE’s, and mean accuracy rises from 56.0% to 60.0%, with gains of 2.5 percentage points on PaperSearchQA and 5.5 points on BioASQ (Table 2). Retrosynthesis shows the largest reduction in playbook length (62.6%), with mean Pass@1 of 72% for RACE and 69% for ACE (Table 3). Of the three performance differences, only the Search-QA gain has a paired 95% confidence interval entirely above zero (Table 12).

#### Offline optimization cost.

Table 4 reports the time spent optimizing the playbook on each task. Over the same number of steps, RACE took 25% longer than ACE on GDVBench, 38% longer on Search-QA, and 33% longer on retrosynthesis. The cost is incurred once per learned playbook. Appendix D reports the additional context supplied when the frozen playbook is used at inference time.

Table 4: Offline playbook optimization time, summed over the recorded optimization steps.

| Task | Steps | ACE (h) | RACE (h) | RACE/ACE time |
|---|---|---|---|---|
| GDVBench | 100 | 14.23 | 17.76 | $1.25\times$ |
| Search-QA | 100 | 4.17 | 5.75 | $1.38\times$ |
| Retrosynthesis | 50 | 9.22 | 12.23 | $1.33\times$ |

### 4.3 Ablation Studies

We examine three questions about the design of RACE.
First, how do tree-structured trajectories and gated updates affect
task performance? Second, does the final LCB ranking identify groups
of rules that can be removed from a frozen playbook while retaining
performance? Third, how do the scores shown to the curator and the
policy used to select leave-out probes affect the learned playbook?

Table 5: Component ablation on Search-QA and GDVBench. All configurations use UCB-guided rule selection. All metrics except normalized MAE are percentages.

| Components UCB selection | Tree traj. | Gated updates | Search-QA accuracy $↑$ Paper SearchQA | BioASQ | Avg. | GDVBench Jacc.$↑$ | Prec.$↑$ | Rec.$↑$ | Trend$↑$ | Norm. MAE$↓$ |
|---|---|---|---|---|---|---|---|---|---|---|
| ✓ | – | – | 65.0 | 47.5 | 56.25 | 45.94 | 50.95 | 64.54 | 47.83 | 0.1816 |
| ✓ | ✓ | – | 68.0 | 47.5 | 57.75 | 44.79 | 48.67 | 65.54 | 49.17 | 0.1791 |
| ✓ | – | ✓ | 65.5 | 46.0 | 55.75 | 43.31 | 47.73 | 61.71 | 43.83 | 0.1991 |
| ✓ | ✓ | ✓ | 70.0 | 50.0 | 60.0 | 46.28 | 52.32 | 64.23 | 50.76 | 0.1660 |

#### Tree-structured trajectories and gated updates.

Table 5 compares four configurations
with the same UCB probing policy. Adding tree rollouts to UCB alone
raised mean Search-QA accuracy from 56.25% to 57.75%. The gain
came from PaperSearchQA, where accuracy rose from 65.0% to 68.0%.
On GDVBench, the same change yielded the highest recall among the
four configurations (65.54%), while Jaccard fell from 45.94%
to 44.79%. The effect of gating depended on whether the optimizer used tree
rollouts. On Search-QA, adding the gate to UCB alone reduced mean
accuracy from 56.25% to 55.75%. Adding it to UCB with tree rollouts
raised mean accuracy from 57.75% to 60.00%. On GDVBench, the full
configuration achieved the highest Jaccard (46.28%), precision
(52.32%), and trend accuracy (50.76%), as well as the lowest
normalized MAE (0.1660).

Table 6: Effect of removing rules from frozen playbooks. Full gives the original main result. Low, Middle, and High give the score after independently removing the corresponding third of rules ranked by final LCB.

| Task | Full | Group removed Low | Middle | High | Low $-$ High |
|---|---|---|---|---|---|
| GDVBench (Jaccard) | 46.28 | 45.58 | 45.79 | 43.01 | $+2.57$ |
| PaperSearchQA (EM) | 70.00 | 68.50 | 66.00 | 66.00 | $+2.50$ |
| Retro* (Pass@1) | 83.00 | 92.00 | 90.00 | 86.00 | $+6.00$ |
| Equal-task mean | 66.43 | 68.69 | 67.26 | 65.00 | +3.69 |

#### Removing rules by their final LCB.

We ranked the active rules in each frozen playbook by final LCB and divided them into three groups. Starting from the full playbook, we removed each group separately and evaluated the remaining rules without further updates. On all three source tasks, removing the low-LCB group yielded a higher score than removing the same number of high-LCB rules (14 each on GDVBench, 11 on PaperSearchQA, and 7 on Retro*), with a mean difference of 3.69 percentage points when weighting tasks equally (Table 6). The largest gap was on Retro*, where Pass@1 reached 92% after removing the low-LCB group and 86% after removing the high-LCB group, both above the full-playbook score of 83%. On GDVBench, removing the middle group yielded a slightly higher Jaccard score than removing the low group (45.79% versus 45.58%). These results support using final LCB as a coarse guide for pruning groups of rules on the source tasks.

Table 7: Effect of curator feedback and leave-out probing on Search-QA.

| Curator feedback | Probe policy | PaperSearchQA | BioASQ | Mean | Rules |
|---|---|---|---|---|---|
| Rule-specific LCB | UCB | 70.0 | 50.0 | 60.00 | 32 |
| Hidden scores | UCB | 63.5 | 47.5 | 55.50 | 46 |
| Shuffled LCB | UCB | 62.0 | 48.5 | 55.25 | 48 |
| Rule-specific LCB | Random | 66.0 | 45.5 | 55.75 | 56 |
| Rule-specific LCB | Greedy-EMA | 65.5 | 47.0 | 56.25 | 55 |
| Rule-specific LCB | Round-robin | 67.0 | 48.5 | 57.75 | 53 |

#### LCB feedback to the curator.

Table 7 compares the original
RACE run with five variants trained on the PaperSearchQA. We first held the UCB probing policy and the
internal score update rule fixed and varied only the scores shown
to the curator. Hiding the scores reduced mean exact match from
60.00% to 55.50%. Shuffling the same LCB values across rules
reduced it to 55.25%. The resulting playbooks contained 46 and
48 active rules, respectively, compared with 32 for full
RACE. Because shuffling preserved the score values available
at each step, the 4.75-point drop supports the value of showing
the curator which score belongs to each rule.

#### UCB selection for leave-out probes.

We then kept the correct rule-specific LCB scores visible to the
curator and varied how rules were selected for leave-out probes
during training. Random probing sampled rules uniformly, greedy-EMA
selected rules with the highest moving-average scores, and round-robin
cycled through the active rules. UCB achieved 60.00% mean exact match across PaperSearchQA and
BioASQ, compared with 55.75% for random probing, 56.25% for
greedy-EMA, and 57.75% for round-robin
(Table 7). Round-robin came closest
to UCB, with a gap of 2.25 percentage points. UCB also produced
the smallest playbook, with 32 active rules compared with 53–56
for the three alternatives.

### 4.4 Cross-Model General Studies

Table 8: Transfer of frozen DeepSeek-V3.2 playbooks to three target models. Each row compares the base agent with ACE and RACE. Changes are in percentage points for all metrics except normalized MAE. Green indicates improvement and red indicates deterioration.

| Target model | Dataset or metric | Base agent | + ACE [11] | + RACE (Ours) |
|---|---|---|---|---|
| Qwen3-8B | PaperSearchQA acc. $↑$ | 43.0 | 49.0 (+6.0) | 49.5 (+6.5) |
| Qwen3-8B | BioASQ acc. $↑$ | 31.5 | 37.0 (+5.5) | 39.5 (+8.0) |
| Gemma-4-E4B-it | PaperSearchQA acc. $↑$ | 36.0 | 44.5 (+8.5) | 46.5 (+10.5) |
| Gemma-4-E4B-it | BioASQ acc. $↑$ | 24.5 | 33.5 (+9.0) | 32.5 (+8.0) |
| Qwen3.7-Plus (GDVBench) | Jaccard $↑$ | 42.85 | 50.27 (+7.42) | 48.99 (+6.14) |
| Qwen3.7-Plus (GDVBench) | Precision $↑$ | 46.44 | 56.13 (+9.69) | 55.71 (+9.27) |
| Qwen3.7-Plus (GDVBench) | Recall $↑$ | 59.79 | 58.17 (-1.62) | 58.29 (-1.50) |
| Qwen3.7-Plus (GDVBench) | Trend accuracy $↑$ | 41.12 | 43.61 (+2.49) | 41.88 (+0.76) |
| Qwen3.7-Plus (GDVBench) | Normalized MAE $↓$ | 0.2205 | 0.1983 (-0.0222) | 0.1889 (-0.0316) |

Table 8 evaluates whether playbooks learned with DeepSeek-V3.2 transfer to other agents without further optimization. On Search-QA, both ACE and RACE improved over the base agent on Qwen3-8B [34] and Gemma-4-E4B-it. RACE outperformed ACE in three of the four model–dataset combinations. The exception was BioASQ on Gemma-4-E4B-it, where ACE achieved 33.5% and RACE achieved 32.5%.

On GDVBench, we evaluated Qwen3.7-Plus with the base prompt and each transferred playbook. All three conditions used Qwen3-VL-Plus for page inspection and a 20-turn limit. The RACE playbook raised Jaccard from 42.85% to 48.99% and precision from 46.44% to 55.71%. ACE achieved the highest Jaccard (50.27%), while RACE had the lowest normalized MAE (0.1889).

## 5 Conclusion and Discussion

#### Conclusion.

We presented RACE (Rule-evolving Agentic Context Engineering), a context optimization framework for tool-using LLM agents. RACE improves frozen agents through an integrated loop of contrastive evidence generation, bandit-guided rule valuation, and gated selection over a utility-scored active rule pool. We also introduced GDVBench, a realistic biomedical agent benchmark based on ClinGen Gene-Disease Validity curation. Experiments on GDVBench, biomedical search-based question answering, and retrosynthesis planning show that RACE improves task performance while maintaining a compact additional context budget.

#### Limitations.

Our method has two main limitations. First, for efficiency, tree-structured rollouts are generated with random online branching, which may produce branches that are not sufficiently diverse and can introduce instability in the reflected insights. And these branches are not compressed before being passed to the LLM, the longer context may also weaken insight extraction. Future work could use exploration-based or entropy-based branching and trajectory summarization to improve both diversity and efficiency. Second, LLM-based reflection may be less effective on examples that are either too easy or too difficult, making the learned rules sensitive to the ordering and difficulty of training samples. Curriculum learning [35] or adaptive sample scheduling may help improve the robustness of rule evolution.
