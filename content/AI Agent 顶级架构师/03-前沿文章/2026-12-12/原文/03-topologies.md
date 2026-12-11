# 原文存档｜Retaining Truth while Correcting Errors: Pareto-Frontier Communication Topologies

> 来源：arXiv 2612.16188　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16188
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Large language model-based multi-agent systems (LLM-MAS) improve reasoning through structured exchanges of answers, critiques, and revisions, with communication topologies determining how information flows among agents. Final-answer accuracy remains the ultimate task objective, but it is a coarse signal for topology discovery: topologies with similar accuracy can differ in their tendencies to preserve correct upstream group decisions and recover from erroneous ones during inter-agent communication, revealing complementary strengths that accuracy alone obscures. To quantify these behaviors along LLM-MAS communication trajectories, we introduce two fine-grained process metrics: Truth Retention (TR) and Error Correction (EC). Bi-objective optimization over TR and EC yields an empirical Pareto-frontier set of communication directed acyclic graphs (DAGs) with distinct retention–correction profiles. We theoretically show that selecting from a complementary DAG set can yield higher final accuracy than any individual topology. We then introduce four paradigms for using these complementary topologies under increasing observation and computation budgets. Experiments on 12 datasets demonstrate state-of-the-art performance, with our best strategy improving overall accuracy by up to 36.4% over general baselines. These findings demonstrate the utility of TR and EC as fine-grained process signals for identifying complementary communication topologies, whose diversity can improve final-answer accuracy.

1Southern University of Science and Technology, Shenzhen, China,
2University of Birmingham, Birmingham, UK,

3The Chinese University of Hong Kong, Shenzhen, China

{12431267, liub2024}@mail.sustech.edu.cn, zxt265@student.bham.ac.uk,

12331255@mail.sustech.edu.cn, daizhongxiang@cuhk.edu.cn, yuanb@sustech.edu.cn

Code — https://github.com/qingquan63/ReCo-MAS

### Introduction

Large language model-based multi-agent systems (LLM-MAS) coordinate agents that exchange answers, critiques, and revisions before producing a decision (Liang et al. 2024; Chen et al. 2024a; Li et al. 2023; Hong et al. 2024; Wu et al. 2024; Chen et al. 2024b). Their communication topology determines which messages reach agents, when evidence is aggregated, and which agents can revise decisions. Topology therefore conditions the reasoning trajectory through which an answer is retained, challenged, or replaced (Li et al. 2024; Qian et al. 2025; Shen et al. 2025).

Prior work studies fixed and sparse communication, task-adaptive routing, graph generation, and learned topology optimization (Du et al. 2024; Li et al. 2024; Qian et al. 2025; Zhuge et al. 2024; Zhang et al. 2025b; Leong et al. 2025; Li et al. 2026a; Jiang et al. 2026; Cang et al. 2026; Lu et al. 2026). These methods primarily optimize task utility, communication cost, robustness, or their combinations. In particular, final-answer accuracy captures the ultimate task outcome but offers only a coarse view of topology behavior: topologies with similar accuracy can differ in their tendencies to retain correct group decisions and correct erroneous ones during communication, revealing complementary strengths that accuracy alone obscures. Propagation analyses further motivate characterizing these two decision-level propagation behaviors separately (Wu et al. 2025; Shen et al. 2025).

Figure 1: Overview of TR–EC metrics, empirical Pareto DAG search, and candidate-set use in LLM-MAS.

Figure 2: Accuracy (%) of our Pareto-DAG methods and baselines across 12 reasoning datasets.

Studies of conformity, peer influence, agreement bias, and consensus show that interaction can preserve useful answers or transmit errors (Xiong et al. 2023; Weng et al. 2025; Zhu et al. 2025; Cho et al. 2025; Wang et al. 2025b; Han et al. 2026; Bertalanič and Fortuna 2026; Wang and Yang 2026). Drawing on studies of epistemic resilience in multi-agent systems (Alshammari and Bennis 2026) and topology-dependent information propagation in LLM-MAS (Shen et al. 2025), we use decision-level epistemic resilience to refer to two fine-grained correctness transitions observed along LLM-MAS communication trajectories: correct upstream group decisions are retained downstream, whereas erroneous ones are corrected.

To operationalize these two transitions, we represent LLM-MAS communication as a directed acyclic graph (DAG) (Qian et al. 2025; Zhuge et al. 2024; Zhang et al. 2025b; Jiang et al. 2026) and introduce two conditional process metrics. Truth Retention (TR) measures downstream correctness given a correct predecessor-majority decision. Error Correction (EC) measures downstream correctness given an incorrect predecessor-majority decision. The predecessor majority represents the group decision formed from answers available to a downstream node. These metrics complement final-answer accuracy with fine-grained process signals. TR and EC often conflict: a topology that favors truth retention may be less effective at error correction, and vice versa. Different problems may therefore favor topologies with different retention–correction profiles. This motivates us to optimize TR and EC jointly and retain a diverse Pareto-frontier set of DAGs. The resulting complementary outputs can then be selected or aggregated to improve final-answer accuracy. We theoretically show that, when TR–EC optimization retains DAGs with complementary solved-query sets, DAG selection has the potential to achieve higher final accuracy than any individual DAG. Figure 1 summarizes this framework, from the TR–EC metrics and Pareto-frontier DAG search to the four downstream usage paradigms.

Our contributions are summarized as follows.

• 
We study how communication topology shapes decision-level epistemic resilience in LLM-MAS by examining whether correct upstream group decisions are retained and erroneous ones are corrected during propagation.

• 
We introduce TR and EC as fine-grained process metrics that quantify these two conditional decision transitions along executed LLM-MAS trajectories.

• 
We formulate topology search as bi-objective TR–EC optimization, yielding an empirical Pareto set of communication DAGs with distinct retention–correction profiles.

• 
We introduce four paradigms for using complementary Pareto-frontier DAGs under increasing observation and computation budgets and demonstrate strong performance across 12 reasoning datasets, as shown in Figure 2.

### Related Work

#### LLM-based Multi-Agent Reasoning

LLM-based multi-agent reasoning combines debate, critique, revision, role specialization, and aggregation (Liang et al. 2024; Chen et al. 2024a; Xu et al. 2023; Chan et al. 2024). Frameworks support role-playing and structured workflows, while systems study consensus control, internalized debate, and self-evolving collaboration (Qian et al. 2024; Hong et al. 2024; Wu et al. 2024; Chen et al. 2024b; Tian et al. 2026; Cui et al. 2026; Yi et al. 2026; Lin et al. 2026a; Lin et al. 2026b; Wang et al. 2026; Yang et al. 2026; Li et al. 2026b). These works primarily evaluate task outcomes. Our focus is narrower and complementary: we retain final-answer accuracy as the task-level metric, while additionally measuring correctness transitions along communication edges within a DAG. This separates quality of the final answer from the propagation process through which interacting agents reach it, especially whether correct upstream messages are preserved and erroneous ones are corrected.

#### Communication Topology Design

Communication topology shapes which agents exchange messages and how information propagates through an LLM-MAS, thereby affecting cost, reasoning trajectories, and final outcomes (Li et al. 2024; Qian et al. 2025; Shen et al. 2025; Hong et al. 2026; Wang et al. 2025a). Recent work automates topology design through graph optimization, task-adaptive construction, autoregressive generation, graph diffusion, reinforcement learning, and semantic routing (Zhuge et al. 2024; Zhang et al. 2025b; Leong et al. 2025; Li et al. 2026a; Jiang et al. 2026; Cang et al. 2026; Lu et al. 2026; Zhang et al. 2025a). These methods mainly optimize final-answer accuracy, communication cost, or task-level reward. G-Designer (Zhang et al. 2025b) uses a variational graph autoencoder to generate task-adaptive topologies, and EIB-Learner (Shen et al. 2025) combines sparse and dense connectivity to suppress errors and propagate useful information. Topologies with similar accuracy can still exhibit different conditional decision-transition profiles. We therefore jointly optimize the two fine-grained process metrics, TR and EC, and retain archive-nondominated DAGs with complementary retention–correction profiles. These complementary DAGs can then be leveraged through selection or aggregation to improve final-answer accuracy.

#### Message Propagation and Epistemic Resilience

Work on consistency, conformity, peer influence, and sparse communication shows that agent messages can propagate both beneficial and harmful effects (Xiong et al. 2023; Weng et al. 2025; Zhu et al. 2025; Cho et al. 2025; Wang et al. 2025b; Li et al. 2024). Shen et al. (2025) analyzes error suppression and beneficial information diffusion across communication topologies and constructs a balanced structure. We complement this direction by measuring output-weighted correctness transitions after correct and incorrect predecessor-majority decisions and retaining multiple archive-nondominated DAGs with distinct profiles. Studies of erroneous memory and consensus failures further motivate this separation (Tian et al. 2026; Cui et al. 2026; Bertalanič and Fortuna 2026; Wang and Yang 2026).

### Two Epistemic-Process Metrics

#### Communication DAGs and MAS Trajectories

Let G=(V,E,O)G=(V,E,O) denote a communication DAG with nodes VV, communication edges E⊆V×VEeq V× V, and output node O∈VO V (Qian et al. 2025; Zhuge et al. 2024; Zhang et al. 2025b; Jiang et al. 2026). An edge i→ji j allows agent jj to condition on agent ii’s message, and the DAG constraint imposes an execution order and prevents cyclic dependencies (Qian et al. 2025). For input xx, executing GG yields a trajectory τG​(x)={ziG​(x)}i∈V_{G}(x)=\{z_{i}^{G}(x)\}_{i V}, where ziG​(x)z_{i}^{G}(x) is the answer extracted from node ii’s message. Let y⁡(x)y(x) be the ground-truth answer and ciG(x)=[ziG(x)=y(x)]c_{i}^{G}(x)=1[z_{i}^{G}(x)=y(x)] denote node correctness. The final-answer accuracy on dataset DD is AccD,G=|D|−1∑x∈D[zOG(x)=y(x)]Acc_{D,G}=|D|^{-1}_{x D}1[z_{O}^{G}(x)=y(x)], while TR and EC summarize conditional correctness transitions in the executed DAG (Li et al. 2024; Shen et al. 2025).

#### Output-Oriented Edge Measure

Edges in a communication DAG do not contribute equally to the final output.
We therefore assign each edge an output-oriented mass that reflects a local structural coefficient and downstream relevance to the output node (Zhuge et al. 2024; Shen et al. 2025).
For an edge i→ji j, let dj−d_{j}^{-} be the in-degree of node jj, and define its local transition weight as
ai​j=λ​qj/(dj−)βa_{ij}= q_{j}/(d_{j}^{-})^, where qjq_{j} is an optional node-quality weight, λ∈(0,1](0,1] is a decay factor, and β≥0≥ 0 controls in-degree normalization.
By default, we set qj=1q_{j}=1, λ=1=1, and β=1=1. We then propagate these local weights toward the output node to estimate each edge’s output relevance.
Let πi_{i} denote the total structural path mass from node ii to output node OO, accumulated over all directed paths from ii to OO.
Since GG is acyclic, πi_{i} can be computed by backward dynamic programming.
For each edge i→ji j, we define its contribution as bi​j=ai​j​πjb_{ij}=a_{ij}_{j}, and normalize as follows:

| πO_{O} |
| =1,=1, |
| πi_{i} |
| =∑j∈Ch⁡(i)ai​j​πj,=_{jCh(i)}a_{ij}_{j}, |
| (1) |
| bi​j b_{ij} |
| =ai​j​πj,=a_{ij}_{j}, |
| νi​jG_{ij}^{G} |
| =bi​j∑(u,v)∈Ebu​v,={b_{ij} }{_{(u,v) E}b_{uv} }, |
where Ch⁡(i)={j∣(i,j)∈E}Ch(i)=\{j(i,j) E\}, and
∑(i,j)∈Eνi​jG=1_{(i,j) E}_{ij}^{G}=1.
This deterministic graph weight emphasizes observed decision transitions by their structural proximity to the output.

#### Truth Retention and Error Correction

We operationalize decision-level epistemic resilience through two complementary quantities. Let Pa⁡(j)={i∣(i,j)∈E}Pa(j)=\{i(i,j) E\}, and define the correctness of the predecessor majority as
cPa⁡(j)G(x)=[Maj{ziG(x):i∈Pa(j)}=y(x)].c_{Pa(j)}^{G}(x)=1[{Maj}\{z_{i}^{G}(x):iPa(j)\}=y(x)].
Maj{Maj} returns a unique plurality decision. If the largest predecessor vote is tied, transitions into node jj are excluded from both conditional masses.
Truth retention (TR) is downstream correctness conditional on a correct predecessor majority, while error correction (EC) is downstream correctness conditional on an incorrect predecessor majority. For a single trajectory τG​(x)_{G}(x), TR is formulated as

| TR⁡(x,G)=∑(i,j)∈Eνi​jG​cPa⁡(j)G​(x)​cjG​(x)∑(i,j)∈Eνi​jG​cPa⁡(j)G​(x),TR(x,G)={_{(i,j) E}_{ij}^{G}c_{Pa(j)}^{G}(x)c_{j}^{G}(x)}{_{(i,j) E}_{ij}^{G}c_{Pa(j)}^{G}(x)}, |
| (2) |
when the denominator is nonzero. Equivalently,

| TR⁡(x,G)=Pr(i,j)∼νG⁡(cjG​(x)=1∣cPa⁡(j)G​(x)=1).TR(x,G)=_{(i,j)^{G} }(c_{j}^{G}(x)=1 c_{Pa(j)}^{G}(x)=1). |
| (3) |
EC is formulated as

| EC⁡(x,G)=∑(i,j)∈Eνi​jG​(1−cPa⁡(j)G​(x))​cjG​(x)∑(i,j)∈Eνi​jG​(1−cPa⁡(j)G​(x)),EC(x,G)={_{(i,j) E}_{ij}^{G}(1-c_{Pa(j)}^{G}(x))c_{j}^{G}(x)}{_{(i,j) E}_{ij}^{G}(1-c_{Pa(j)}^{G}(x))}, |
| (4) |
when the denominator is nonzero. Equivalently,

| EC⁡(x,G)=Pr(i,j)∼νG⁡(cjG​(x)=1∣cPa⁡(j)G​(x)=0).EC(x,G)=_{(i,j)^{G} }(c_{j}^{G}(x)=1 c_{Pa(j)}^{G}(x)=0). |
| (5) |
TR and EC complement accuracy as process-level descriptors of the observed association between predecessor-majority correctness and downstream correctness. Identifying the contribution of a specific parent message requires an intervention on that input.

#### Dataset-Level Epistemic Profile

For dataset-level evaluation, we aggregate conditional edge mass over all examples before taking ratios. This avoids over-weighting examples whose per-example conditional denominators are very small. The dataset-level metrics are

| TRD,G=∑x∈D∑(i,j)∈Eνi​jG​cPa⁡(j)G​(x)​cjG​(x)∑x∈D∑(i,j)∈Eνi​jG​cPa⁡(j)G​(x),TR_{D,G}={_{x D}_{(i,j) E}_{ij}^{G}c_{Pa(j)}^{G}(x)c_{j}^{G}(x)}{_{x D}_{(i,j) E}_{ij}^{G}c_{Pa(j)}^{G}(x)}, |
| (6) |
| ECD,G=∑x∈D∑(i,j)∈Eνi​jG​(1−cPa⁡(j)G​(x))​cjG​(x)∑x∈D∑(i,j)∈Eνi​jG​(1−cPa⁡(j)G​(x)).EC_{D,G}={_{x D}_{(i,j) E}_{ij}^{G}(1-c_{Pa(j)}^{G}(x))c_{j}^{G}(x)}{_{x D}_{(i,j) E}_{ij}^{G}(1-c_{Pa(j)}^{G}(x))}. |
| (7) |
Together with accuracy, these metrics define the epistemic profile ΦD​(G)=(TRD,G,ECD,G,AccD,G)_{D}(G)=(TR_{D,G},EC_{D,G},Acc_{D,G}). In this work, TR and EC serve as the two process-level objectives, while accuracy is used to evaluate task outcomes and analyze their relation to epistemic profiles. If either dataset-level denominator is zero, its rate is undefined and is not assigned a value.

#### Aggregate Decision-Transition Analysis

TR and EC admit an aggregate decision-correctness view. Let CtC_{t} denote the event that the predecessor-majority decision at transition step tt is correct, and let pt=P⁡(Ct)p_{t}=P(C_{t}). This stationary abstraction summarizes the observed rates.

#### Theorem 1 (Aggregate correctness recurrence).

For a communication topology GG, assume that the aggregated transition
probabilities over dataset DD are given by
P⁡(Ct+1∣Ct)=TRD,GP(C_{t+1} C_{t})=TR_{D,G} and
P⁡(Ct+1∣¬Ct)=ECD,GP(C_{t+1} C_{t})=EC_{D,G}. Then the correctness probability at the next transition step satisfies

| pt+1=ECD,G+(TRD,G−ECD,G)​pt.p_{t+1}=EC_{D,G}+(TR_{D,G}-EC_{D,G})p_{t}. |
| (8) |
This identity follows from the law of total probability under the stated stationarity assumption. TR and EC are the two conditional components of the aggregate recurrence.

The decomposition also clarifies why one scalar process score is insufficient. At correctness prevalence ptp_{t}, the next-step correctness mass is the sum of retained correct mass pt​TRD,Gp_{t}TR_{D,G} and corrected incorrect mass (1−pt)​ECD,G(1-p_{t})EC_{D,G}. Two DAGs can therefore have identical pt+1p_{t+1} at one prevalence while relying on different conditional behaviors and responding differently when the upstream error rate changes. This aggregate interpretation motivates the bi-objective search.

#### Theorem 2 (Oracle selection bound).

Let 𝒮S be a set of candidate communication DAGs, and let
𝒜G={x∈D∣y^G​(x)=y⁡(x)}A_{G}=\{x D{y}_{G}(x)=y(x)\} denote the set of instances
correctly solved by topology GG. An oracle selector over 𝒮S
achieves

| Accoracle​(𝒮)=|⋃G∈𝒮𝒜G||D|≥maxG∈𝒮⁡AccD,G.Acc_{oracle}(S)={|_{GS}A_{G}|}{|D|}≥_{GS}Acc_{D,G}. |
| (9) |
The inequality follows because every 𝒜GA_{G} lies in the union over 𝒮S. The practical benefit is selection headroom: when the retained DAGs’ solved-query union is larger than every member’s solved set, oracle selection achieves higher final accuracy than any individual DAG. The key insight for our method is that TR and EC provide fine-grained signals for retaining DAGs with different propagation strengths. When these profile differences yield complementary query coverage, a learned selector can realize part of the theoretically available gain. We test how much of this headroom is realized in the empirical archive and downstream evaluation.

### Constructing and Leveraging Complementary TR–EC DAGs for Better Accuracy

#### From Metric Evaluation to Topology Search

The metrics above evaluate a fixed communication DAG, but the topology space remains large. Since prior work shows that LLM-MAS communication structures induce different reasoning trajectories, propagation patterns, and final outcomes (Li et al. 2024; Qian et al. 2025; Shen et al. 2025; Zhuge et al. 2024; Zhang et al. 2025b; Jiang et al. 2026), we treat topology as a search variable. Let 𝒢G be the feasible set of DAGs with nn agents and output node O=nO=n:

| 𝒢={G=(V,E,O)|G=\{G=(V,E,O)| |
| V={1,…,n},O=n, V=\{1,,n\},\ O=n, |
| (10) |
| E⊆{(i,j)∣i<j} }. Eeq\{(i,j) i<j\}\}. |
TR and EC need not be maximized by the same evaluated topology. We therefore retain their trade-off explicitly instead of combining them into one scalar score (Miettinen 1999; Zhang et al. 2023):

| maxG∈𝒢(TRD,G,ECD,G)._{GG}(TR_{D,G},EC_{D,G}). |
| (11) |
A topology GaG_{a} Pareto-dominates GbG_{b}, denoted Ga≻GbG_{a} G_{b}, if TRD,Ga≥TRD,GbTR_{D,G_{a} }≥TR_{D,G_{b} } and ECD,Ga≥ECD,GbEC_{D,G_{a} }≥EC_{D,G_{b} }, with at least one strict inequality. The ideal Pareto frontier is
𝒫D={G∈𝒢∣∄G′∈𝒢 such that G′≻G}.P_{D}=\{GG^G such that G^ G\}.

Our evolutionary search constructs an evaluated archive 𝒢~D⊂𝒢{G}_{D}G and identifies its nondominated subset 𝒫^D{P}_{D}, which serves as the empirical Pareto frontier. SDE+-MOEA (Zhang et al. 2023) evolves the population from random and canonical chain, star, tree, and layered structures. Dataset-level TR and EC on the training split define the two objectives, while final accuracy measures task outcomes. The archive-nondominated DAGs are fixed after search and reused in downstream comparisons.

#### Leveraging Complementary Pareto TR-EC DAGs

The retained Pareto-frontier DAGs capture different TR–EC preferences, and questions may benefit from different profiles. We therefore use the fixed candidate set in four ways that differ in when they make a decision, what evidence they observe, and whether they execute one DAG or the full set. Each learned method returns an answer produced by one of the fixed DAGs rather than generating an additional answer. Table 1 summarizes this observation-and-cost ladder.

| Method |
| Available evidence |
| DAGs |
| Decision rule |
| Q-selector |
| Query text and dataset |
| 1 |
| Pre-execution routing |
| Vote |
| Final answers |
| All |
| Unweighted vote |
| E-selector |
| Query and execution cues |
| All |
| Select output |
| T-ranker |
| Query and full trajectories |
| All |
| Rank output |
Table 1: Intuitive comparison of the four ways to use the fixed Pareto-frontier DAG set.

#### Query-level selection.

Q-selector routes each query before execution. It uses query text and dataset identity to choose a single Pareto DAG to run. Q-selector uses the fewest model calls among the adaptive methods, but cannot use disagreement, answer changes, or reasoning from execution.

#### Voting aggregation.

Vote runs all Pareto DAGs and applies an unweighted vote to their final answers. It exploits output diversity without a learned selector or execution cues.

#### Execution-state selection.

E-selector runs all candidates and uses coarse query context and execution signals to score their outputs. These signals include final and node-level answers, disagreement across DAGs, answer distributions, and support patterns. It returns one of the candidate outputs.

#### Thought-trajectory ranking.

Motivated by work on thought-level communication (Zheng et al. 2025), T-ranker combines query context, execution states, and candidate reasoning trajectories. These trajectories expose node thoughts, answer changes, and reasoning transitions. T-ranker learns from pairwise correctness differences on the training split and returns the highest-ranked output. Ground-truth correctness is used only to construct training preferences.

### Experiments

#### Experimental Setups

#### Datasets.

We use 2,999 BenchForm questions across 12 datasets (Weng et al. 2025). A stratified random sample of about 10% per dataset gives 300 training questions for DAG evolution, archive selection, selector fitting, and hyperparameter selection. Figure 4 provides a diagnostic on this construction split. We test on the other 2,699 questions.

#### Metrics.

We report final-answer accuracy, TR, and EC. Accuracy measures whether the reported output matches the correct option. TR and EC are computed from executed DAG trajectories and record downstream correctness conditioned on correct and incorrect predecessor-majority decisions. As defined in Eqs. (6) and (7), both metrics use output-oriented edge mass and are aggregated at the dataset level. We use TR and EC for topology search and profile analysis. Accuracy evaluates task outcomes across datasets and model scales.

Figure 3: 
TR–EC profiles and Pareto-frontier topologies.
(a) DAGs in TR–EC space, where color indicates final-answer accuracy and the red curve marks selected Pareto-frontier DAGs.
(b) Representative topologies from different regions of the frontier.

#### Implementation.

We use Qwen3.5-2B (Qwen-2B), Qwen3-8B (Qwen-8B), and GPT-5.4-mini. Qwen-2B runs locally on a server (4××96 GB NVIDIA RTX PRO 6000 GPUs); our Qwen-8B and GPT-5.4-mini runs use APIs. Each MAS follows a seven-node DAG protocol (Lin et al. 2026b): source nodes answer independently, downstream nodes condition on parent messages, and the final node outputs the answer. Six generations of SDE+-MOEA yield an archive of 60 DAGs with 6–21 ordered edges and output reachability. We reuse the six empirically nondominated Qwen-2B DAGs for Qwen-8B and GPT-5.4-mini without re-search. Each backbone generates trajectories on the same 300 training questions for selectors, while the topology set remains fixed. The Qwen models are evaluated on the full test set, whereas the small-scale GPT-5.4-mini experiment uses a stratified random sample of 300 test questions spanning the same 12 datasets. The stability of the search algorithm across random seeds was verified in a small-scale experiment with four-node DAGs, where the final hypervolume had a coefficient of variation of only 4.59%4.59\%.

#### Compared methods.

We compare seven general baselines and five Pareto-DAG strategies. The baselines are Direct prompting (Brown et al. 2020), Self-cons. with plurality voting (Wang et al. 2023), Indep. maj. with independent same-model agents (Zhang et al. 2024), MALLM (Becker et al. 2025), DMAD (Liu et al. 2025), and CDT-star and CDT-tree (Han et al. 2026). For MALLM, DMAD, CDT-star, and CDT-tree, we reproduce the cited prompts, parameters, four-round schedules, aggregation, and stopping rules, while standardizing the backbone, seven-agent count, task wrapper, output schema, answer extraction, and data split.
We also include G-Designer (Zhang et al. 2025b) and EIB-Learner (Shen et al. 2025) as topology-design baselines.

The Pareto-based strategies are Random-selector, which uniformly selects one DAG; Vote, which votes over all DAG outputs; Q-selector, which selects before execution; E-selector, which selects from final answers and node-level states; and T-ranker, which ranks DAGs using node thoughts, answer changes, and reasoning transitions. All methods use the same backbone, answer extraction, training split, and test split, while prompts and communication schedules remain method-specific. MALLM, DMAD, CDT-star, CDT-tree, and each candidate DAG use seven agents. Vote and the post-execution selectors represent 42-call operating points, while Q-selector uses seven calls.

#### TR–EC Profiles of Pareto-Frontier DAGs

Each DAG profile combines TR, EC, and final accuracy to compare decision transitions and task outcomes.

#### Diverse TR–EC profiles.

Figure 3(a) shows searched DAGs across the TR–EC space. The retained DAGs span diverse decision-transition profiles in executed trajectories.

#### Empirical TR–EC trade-off.

The Pareto frontier shows a trade-off between EC-oriented DAGs on the left and TR-oriented DAGs on the right. The archive therefore contains distinct conditional profiles, and the retained set spans both correction-oriented and retention-oriented regions.

#### Relation to accuracy.

The fitted accuracy contour in Figure 3(a) summarizes the association between TR, EC, and final-answer accuracy over the 60 evaluated DAGs. TR and EC locate each observed decision-transition profile, while accuracy remains the task-level outcome.

#### Associated communication patterns.

Figure 3(b) shows representative structures. DAG1 contains cross-layer paths before the output. DAG3 merges several early agents through intermediate nodes. DAG6 has denser parallel paths toward later agents and the output. Together, they illustrate frontier diversity. Our further analysis also shows that TR tends to be higher in shallower DAGs with lower cross-layer skip ratios. Among DAGs with depth three, higher skip ratios correlate with higher EC and lower TR.

Figure 4: Complementarity and utility of Pareto-frontier DAGs. Panels (a) and (b) use the training split: (a) questions positioned by the mean TR and EC of the Pareto DAGs that solve them, with unsolved questions shown in the inset; (b) at-least-one-correct coverage for increasing subset size kk, comparing Pareto subsets with random subsets from the non-Pareto archive. Panel (c) reports test-set performance of the Pareto set and the six highest-training-accuracy DAGs under the same usage strategies and backbones.

#### Complementarity of Pareto-Frontier DAGs

#### Heterogeneous question coverage.

Figure 4(a) analyzes the set on its training questions. Correctly solved questions occur across EC-oriented, TR-oriented, and intermediate regions. The six DAGs have comparable accuracy but nonidentical solved-question sets, with only 43% of questions solved by all six. This reflects output diversity within the set.

#### Coverage gains from Pareto subsets.

We quantify complementarity using oracle coverage, defined as CoverD(𝒮)=1|D|∑x∈D𝟏[∃G∈𝒮,y^G(x)=y(x)]Cover_{D}(S)={1}{|D|}_{x D}1[ GS,{y}_{G}(x)=y(x)], which measures whether at least one DAG in subset 𝒮S answers correctly. Figure 4(a) positions each successfully solved question according to the mean TR and EC of the Pareto DAGs that solve it. Their broad distribution across the TR–EC space indicates that different questions benefit from different retention–correction profiles, while the inset marks questions no DAG solves. For each kk, we enumerate kk-DAG Pareto subsets and report their mean coverage. Figure 4(b) shows increasing coverage and places the Pareto subsets near the upper tail of the archive reference. This reference samples the remaining archive, reflecting individual DAG quality and output diversity. The six DAGs reach oracle coverage of 91.66%91.66\%, 84.36%84.36\%, and 91.00%91.00\% on the Qwen-2B, Qwen-8B, and GPT-5.4-mini test sets, respectively.

We construct an accuracy-selected control set by ranking all evolved DAGs by training-split final-answer accuracy and retaining the top six to match the size of the Pareto set. Both candidate sets use identical selection procedures for Vote, Q-selector, E-selector, and T-ranker. Figure 4(c) shows that the TR–EC Pareto DAGs generally yield stronger held-out performance for the adaptive selectors under both backbones, whereas the accuracy-selected DAGs are slightly more favorable for direct voting. This contrast suggests that accuracy-based selection prioritizes individually strong DAGs, while Pareto selection preserves complementary propagation profiles that adaptive selectors can exploit more effectively.

#### Main Results with Increasing Selection Cues

We compare baselines with Pareto-DAG strategies to assess the searched set and the value of richer selection cues.

#### Overall performance.

Figure 2 summarizes overall and per-dataset accuracy across 12 datasets. Pareto-based methods consistently occupy the top ranks under both Qwen-2B and Qwen-8B, indicating that the gain is not tied to a single backbone. On Qwen-2B, G-Designer and EIB-Learner both reach 49.7%49.7\%, and DMAD reaches 48.4%48.4\%. In contrast, Random-selector already reaches 53.2%53.2\%, Vote reaches 59.2%59.2\%, E-selector reaches 61.7%61.7\%, and T-ranker leads (66.0%66.0\%). On Qwen-2B, Q-selector exceeds both topology-design baselines by 7.97.9 percentage points with seven calls per query, and T-ranker extends the lead to 16.316.3 points. Considering GPT-5.4-mini, our methods exceed the strongest general baseline, MALLM at 84%84\%; T-ranker, E-selector, and Vote reach 88%88\%, 87%87\%, and 86%86\%, respectively.

#### No-cue utility of the Pareto set.

Random-selector is a no-cue control for the retained Pareto set. Despite uniformly selecting one Pareto DAG, it outperforms direct prompting, self-consistency, independent majority, MALLM, DMAD, and CDT variants. The retained topologies thus perform well on average before introducing adaptive selection. Vote improves accuracy by aggregating six outputs, reflecting diversity in final predictions.

#### Effect of richer selection cues.

The adaptive methods show a clear cue hierarchy. Q-selector reaches 57.6%57.6\% with pre-execution query cues, indicating that query semantics inform topology selection. E-selector reaches 61.7%61.7\% using execution-state cues, including disagreement, answer distributions, and post-execution support patterns. T-ranker improves to 66.0%66.0\% by using thought-trajectory cues, including node-level thoughts, answer changes, and reasoning transitions. It leads on 9 of 12 datasets, gaining substantially on logical deduction, navigation, temporal sequences, tracking shuffled objects, and web of lies. These results show that observable execution trajectories provide selection signals beyond final-answer voting. The GPT-5.4-mini small-scale test shows the same Q-to-E-to-T ordering (84.3%84.3\%, 87.0%87.0\%, 88.0%88.0\%). The ablation shows that thought-trajectory features contribute to T-ranker’s accuracy gains.

#### Decision-transition profiles across model scales.

Figure 5 plots the six fixed Pareto DAGs, three Pareto-based selectors, and topology baselines in TR–EC space across Qwen-2B, Qwen-8B, and GPT-5.4-mini. Learned topology designs such as G-Designer and EIB-Learner tend toward higher EC with substantially lower TR. Relative to the six Pareto DAGs on Qwen-2B, their EC is 0.60.6–3.33.3 percentage points higher and their TR 4.54.5–13.213.2 points lower. From Qwen-2B to Qwen-8B, the Pareto family shifts toward higher TR, while the GPT-5.4-mini panel places it near the upper-right region; in contrast, CDT-star and CDT-tree achieve high TR but substantially lower EC. T-ranker combines high EC with competitive TR, suggesting that trajectory-aware ranking exploits complementary Pareto profiles to better balance retaining correct upstream decisions and correcting erroneous ones across model backbones.

Figure 5: TR–EC profiles of Pareto DAGs, selectors, and topology baselines across backbones.

#### Accuracy–token trade-off.

Figure 6 shows higher token costs when Vote, E-selector, and T-ranker execute all six Pareto DAGs per query (42 calls). Executing all DAGs exposes complementary answers and reasoning trajectories for aggregation or selection, supporting strong final-answer accuracy, with T-ranker performing best. On Qwen-2B, Q-selector reaches 57.6%57.6\% with seven calls per query. At a matched budget of 28 calls per query, the four-DAG T-ranker reaches 63.5%63.5\%, compared with 48.4%48.4\% for DMAD. These results indicate that our methods can achieve higher accuracy than the evaluated state-of-the-art baselines under comparable LLM-call or token budgets.

Figure 6: Accuracy versus mean tokens per query.

### Conclusion

Epistemic resilience concerns how well a multi-agent system maintains or recovers correct decisions as agents exchange and revise answers. We studied this property through two complementary transitions, conditioned on whether the upstream decision was correct. We introduced Truth Retention (TR) and Error Correction (EC) to measure how LLM-based multi-agent systems preserve correct upstream answers and recover from erroneous ones. Jointly optimizing these metrics yields an empirical Pareto frontier of DAGs with distinct retention–correction profiles. These DAGs solve complementary sets of questions. Query routing, voting, execution-state selection, and thought-trajectory ranking exploit this complementarity under different inference budgets. The framework separates the discovery of complementary communication structures from decisions about how to use them for individual queries. Process-level metrics can guide topology search and instance-level selection.

### Acknowledgments

Alshammari and Bennis (2026)
T. Alshammari and M. Bennis
Logic-driven semantic communication for resilient multi-agent systems.
IEEE Open Journal of the Communications Society 7, pp. 630–654.
Cited by: Introduction.

Becker et al. (2025)
J. Becker, L. B. Kaesberg, N. Bauer, J. P. Wahle, T. Ruas, and B. Gipp
MALLM: multi-agent large language models framework.
In Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing: System Demonstrations, I. Habernal, P. Schulam, and J. Tiedemann (Eds.),
Suzhou, China, pp. 418–439.
External Links: Link,
Document,
ISBN 979-8-89176-334-0
Cited by: Compared methods..

Bertalanič and Fortuna (2026)
B. Bertalanič and C. Fortuna
The cost of consensus: isolated self-correction prevails over unguided homogeneous multi-agent debate.
In Proceedings of the ACM Conference on AI and Agentic Systems,
pp. 311–329.
Cited by: Introduction,
Message Propagation and Epistemic Resilience.

Brown et al. (2020)
T. Brown, B. Mann, N. Ryder, M. Subbiah, J. D. Kaplan, P. Dhariwal, A. Neelakantan, P. Shyam, G. Sastry, A. Askell, et al.
Language models are few-shot learners.
Advances in Neural Information Processing Systems 33, pp. 1877–1901.
Cited by: Compared methods..

Cang et al. (2026)
Y. Cang, X. Zhang, E. Zhao, Z. Ji, Y. Liu, Y. He, Z. Ning, C. Yijun, W. Que, and L. Shi
Graph-GRPO: stabilizing multi-agent topology learning via group relative policy optimization.
In Findings of the Association for Computational Linguistics: ACL 2026,
pp. 20222–20231.
Cited by: Introduction,
Communication Topology Design.

Chan et al. (2024)
C. Chan, W. Chen, Y. Su, J. Yu, W. Xue, S. Zhang, J. Fu, and Z. Liu
ChatEval: towards better LLM-based evaluators through multi-agent debate.
In International Conference on Learning Representations,
Vol. 2024, pp. 9079–9093.
Cited by: LLM-based Multi-Agent Reasoning.

Chen et al. (2024a)
J. Chen, S. Saha, and M. Bansal
ReConcile: round-table conference improves reasoning via consensus among diverse LLMs.
In Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers),
pp. 7066–7085.
Cited by: Introduction,
LLM-based Multi-Agent Reasoning.

Chen et al. (2024b)
W. Chen, Y. Su, J. Zuo, C. Yang, C. Yuan, C. Chan, H. Yu, Y. Lu, Y. Hung, C. Qian, et al.
AgentVerse: facilitating multi-agent collaboration and exploring emergent behaviors.
In International Conference on Learning Representations,
Vol. 2024, pp. 20094–20136.
Cited by: Introduction,
LLM-based Multi-Agent Reasoning.

Cho et al. (2025)
Y. Cho, S. C. Guntuku, and L. Ungar
Herd behavior: investigating peer influence in LLM-based multi-agent systems.
arXiv preprint arXiv:2505.21588.
Cited by: Introduction,
Message Propagation and Epistemic Resilience.

Cui et al. (2026)
Y. Cui, H. Fu, H. Zhang, L. Wang, and C. Zuo
Free-MAD: consensus-free multi-agent debate.
In Findings of the Association for Computational Linguistics: ACL 2026,
pp. 31977–31997.
Cited by: LLM-based Multi-Agent Reasoning,
Message Propagation and Epistemic Resilience.

Du et al. (2024)
Y. Du, S. Li, A. Torralba, J. B. Tenenbaum, and I. Mordatch
Improving factuality and reasoning in language models through multiagent debate.
In Proceedings of the 41st International Conference on Machine Learning,
pp. 11733–11763.
Cited by: Introduction.

Han et al. (2026)
C. Han, J. Tan, B. Yu, W. Zheng, and X. Tang
Conformity dynamics in LLM multi-agent systems: the roles of topology and self-social weighting.
arXiv preprint arXiv:2601.05606.
Cited by: Introduction,
Compared methods..

Hong et al. (2024)
S. Hong, M. Zhuge, J. Chen, X. Zheng, Y. Cheng, J. Wang, C. Zhang, S. Yau, Z. Lin, L. Zhou, et al.
MetaGPT: meta programming for a multi-agent collaborative framework.
In International Conference on Learning Representations,
Vol. 2024, pp. 23247–23275.
Cited by: Introduction,
LLM-based Multi-Agent Reasoning.

Hong et al. (2026)
Z. Hong, Q. Zhang, J. Sun, Z. Shang, M. Kong, X. Wang, Y. Shu, and Z. Dai
MASPOB: bandit-based prompt optimization for multi-agent systems with graph neural networks.
arXiv preprint arXiv:2603.02630.
Cited by: Communication Topology Design.

Jiang et al. (2026)
E. H. Jiang, L. Li, F. Wan, X. Liang, S. Yin, Y. Wu, X. Li, Y. Sun, W. Wang, K. Chang, et al.
Dynamic generation of multi LLM agents communication topologies with graph diffusion models.
In Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers),
pp. 38042–38060.
Cited by: Introduction,
Introduction,
Communication Topology Design,
Communication DAGs and MAS Trajectories,
From Metric Evaluation to Topology Search.

Leong et al. (2025)
H. Y. Leong, Y. Li, Y. Wu, W. Ouyang, W. Zhu, J. Gao, and W. Han
AMAS: adaptively determining communication topology for LLM-based multi-agent system.
In Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing: Industry Track,
pp. 2061–2070.
Cited by: Introduction,
Communication Topology Design.

Li et al. (2023)
G. Li, H. Hammoud, H. Itani, D. Khizbullin, and B. Ghanem
CAMEL: communicative agents for" mind" exploration of large language model society.
Advances in Neural Information Processing Systems 36, pp. 51991–52008.
Cited by: Introduction.

Li et al. (2026a)
S. Li, Y. Liu, Q. Wen, C. Zhang, and S. Pan
Assemble your crew: automatic multi-agent communication topology design via autoregressive graph generation.
In Proceedings of the AAAI Conference on Artificial Intelligence,
Vol. 40, pp. 23142–23150.
Cited by: Introduction,
Communication Topology Design.

Li et al. (2026b)
X. Li, L. Yi, M. Kong, M. Zhang, Z. Dai, and Q. Hu
ALSO: adversarial online strategy optimization for social agents.
In Forty-third International Conference on Machine Learning,
Cited by: LLM-based Multi-Agent Reasoning.

Li et al. (2024)
Y. Li, Y. Du, J. Zhang, L. Hou, P. Grabowski, Y. Li, and E. Ie
Improving multi-agent debate with sparse communication topology.
In Findings of the Association for Computational Linguistics: EMNLP 2024,
pp. 7281–7294.
Cited by: Introduction,
Introduction,
Communication Topology Design,
Message Propagation and Epistemic Resilience,
Communication DAGs and MAS Trajectories,
From Metric Evaluation to Topology Search.

Liang et al. (2024)
T. Liang, Z. He, W. Jiao, X. Wang, Y. Wang, R. Wang, Y. Yang, S. Shi, and Z. Tu
Encouraging divergent thinking in large language models through multi-agent debate.
In Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing,
pp. 17889–17904.
Cited by: Introduction,
LLM-based Multi-Agent Reasoning.

Lin et al. (2026a)
H. Lin, S. Cao, S. Wang, H. Wu, M. Li, L. Yang, J. Zheng, and C. Qin
Interactive learning for LLM reasoning.
In Findings of the Association for Computational Linguistics: ACL 2026,
pp. 6085–6108.
Cited by: LLM-based Multi-Agent Reasoning.

Lin et al. (2026b)
Y. Lin, L. Zheng, and Y. Chen
MAC-reasoner: a multi-agent collaborative framework for enhancing logical reasoning in large language models.
In Findings of the Association for Computational Linguistics: ACL 2026,
pp. 4739–4762.
Cited by: LLM-based Multi-Agent Reasoning,
Implementation..

Liu et al. (2025)
Y. Liu, J. Cao, Z. Li, R. He, and T. Tan
Breaking mental set to improve reasoning through diverse multi-agent debate.
In The Thirteenth International Conference on Learning Representations,
External Links: Link
Cited by: Compared methods..

Lu et al. (2026)
Y. Lu, Y. Hu, X. Zhao, and J. Cao
DyTopo: dynamic topology routing for multi-agent reasoning via semantic matching.
arXiv preprint arXiv:2602.06039.
Cited by: Introduction,
Communication Topology Design.

Miettinen (1999)
K. Miettinen
Nonlinear multiobjective optimization.
Vol. 12, Springer Science & Business Media.
Cited by: From Metric Evaluation to Topology Search.

Qian et al. (2024)
C. Qian, W. Liu, H. Liu, N. Chen, Y. Dang, J. Li, C. Yang, W. Chen, Y. Su, X. Cong, et al.
ChatDev: communicative agents for software development.
In Proceedings of the 62nd annual meeting of the association for computational linguistics (volume 1: Long papers),
pp. 15174–15186.
Cited by: LLM-based Multi-Agent Reasoning.

Qian et al. (2025)
C. Qian, Z. Xie, Y. Wang, W. Liu, K. Zhu, H. Xia, Y. Dang, Z. Du, W. Chen, C. Yang, et al.
Scaling large language model-based multi-agent collaboration.
In International Conference on Learning Representations,
Vol. 2025, pp. 41488–41505.
Cited by: Introduction,
Introduction,
Introduction,
Communication Topology Design,
Communication DAGs and MAS Trajectories,
From Metric Evaluation to Topology Search.

Shen et al. (2025)
X. Shen, Y. Liu, Y. Dai, Y. Wang, R. Miao, Y. Tan, S. Pan, and X. Wang
Understanding the information propagation effects of communication topologies in LLM-based multi-agent systems.
In Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing,
pp. 12358–12372.
Cited by: Introduction,
Introduction,
Introduction,
Communication Topology Design,
Message Propagation and Epistemic Resilience,
Communication DAGs and MAS Trajectories,
Output-Oriented Edge Measure,
From Metric Evaluation to Topology Search,
Compared methods..

Tian et al. (2026)
H. Tian, X. Feng, Z. Zhao, X. Zhu, R. Yan, and B. Han
Multi-agent debate with memory masking.
In The Fourteenth International Conference on Learning Representations,
External Links: Link
Cited by: LLM-based Multi-Agent Reasoning,
Message Propagation and Epistemic Resilience.

Wang et al. (2025a)
J. Wang, J. Wang, B. Athiwaratkun, C. Zhang, and J. Y. Zou
Mixture-of-agents enhances large language model capabilities.
In International Conference on Learning Representations, Y. Yue, A. Garg, N. Peng, F. Sha, and R. Yu (Eds.),
Vol. 2025, pp. 33944–33963.
External Links: Link
Cited by: Communication Topology Design.

Wang and Yang (2026)
X. Wang and C. C. Yang
The consistency illusion: how multi-agent debate hides reasoning misalignment.
arXiv preprint arXiv:2606.08457.
Cited by: Introduction,
Message Propagation and Epistemic Resilience.

Wang et al. (2023)
X. Wang, J. Wei, D. Schuurmans, Q. V. Le, E. H. Chi, S. Narang, A. Chowdhery, and D. Zhou
Self-consistency improves chain of thought reasoning in language models.
In The Eleventh International Conference on Learning Representations,
External Links: Link
Cited by: Compared methods..

Wang et al. (2025b)
Y. Wang, Q. Yan, Z. Xing, L. Liu, J. He, C. Fu, X. Hu, and P. Heng
Silence is not consensus: disrupting agreement bias in multi-agent LLMs via catfish agent for clinical decision making.
arXiv preprint arXiv:2505.21503.
Cited by: Introduction,
Message Propagation and Epistemic Resilience.

Wang et al. (2026)
Y. Wang, J. Zhao, H. Xie, H. Ma, Y. Lei, S. Liu, X. Song, Z. Zhang, and H. Zhang
MetaGen: self-evolving roles and topologies for multi-agent LLM reasoning.
arXiv preprint arXiv:2601.19290.
Cited by: LLM-based Multi-Agent Reasoning.

Weng et al. (2025)
Z. Weng, G. Chen, and W. Wang
Do as we do, not as you think: the conformity of large language models.
In The Thirteenth International Conference on Learning Representations,
Cited by: Introduction,
Message Propagation and Epistemic Resilience,
Datasets..

Wu et al. (2025)
H. Wu, Z. Li, and L. Li
Can LLM agents really debate? a controlled study of multi-agent debate in logical reasoning.
External Links: 2511.07784,
Link
Cited by: Introduction.

Wu et al. (2024)
Q. Wu, G. Bansal, J. Zhang, Y. Wu, B. Li, E. Zhu, L. Jiang, X. Zhang, S. Zhang, J. Liu, et al.
AutoGen: enabling next-gen LLM applications via multi-agent conversation.
In ICLR 2024 Workshop on Large Language Model (LLM) Agents,
Cited by: Introduction,
LLM-based Multi-Agent Reasoning.

Xiong et al. (2023)
K. Xiong, X. Ding, Y. Cao, T. Liu, and B. Qin
Examining inter-consistency of large language models collaboration: an in-depth analysis via debate.
In Findings of the Association for Computational Linguistics: EMNLP 2023,
pp. 7572–7590.
Cited by: Introduction,
Message Propagation and Epistemic Resilience.

Xu et al. (2023)
Z. Xu, S. Shi, B. Hu, J. Yu, D. Li, M. Zhang, and Y. Wu
Towards reasoning in large language models via multi-agent peer review collaboration.
arXiv preprint arXiv:2311.08152.
Cited by: LLM-based Multi-Agent Reasoning.

Yang et al. (2026)
X. Yang, J. Zou, R. Pan, R. Qiu, P. Lu, S. Diao, J. Jiang, H. Tong, T. Zhang, M. J. Buehler, et al.
Recursive multi-agent systems.
arXiv preprint arXiv:2604.25917.
Cited by: LLM-based Multi-Agent Reasoning.

Yi et al. (2026)
J. S. K. Yi, A. Mueller, and D. Lee
Latent agents: a post-training procedure for internalized multi-agent debate.
In Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers),
pp. 15569–15602.
Cited by: LLM-based Multi-Agent Reasoning.

Zhang et al. (2025a)
G. Zhang, Y. Yue, Z. Li, S. Yun, G. Wan, K. Wang, D. Cheng, J. X. Yu, and T. Chen
Cut the crap: an economical communication pipeline for LLM-based multi-agent systems.
In The Thirteenth International Conference on Learning Representations,
External Links: Link
Cited by: Communication Topology Design.

Zhang et al. (2025b)
G. Zhang, Y. Yue, X. Sun, G. Wan, M. Yu, J. Fang, K. Wang, T. Chen, and D. Cheng
G-Designer: architecting multi-agent communication topologies via graph neural networks.
In International Conference on Machine Learning,
pp. 76678–76692.
Cited by: Introduction,
Introduction,
Communication Topology Design,
Communication DAGs and MAS Trajectories,
From Metric Evaluation to Topology Search,
Compared methods..

Zhang et al. (2024)
Q. Zhang, Y. Yu, Q. Fu, D. Ye, et al.
More agents is all you need.
Transactions on Machine Learning Research.
Cited by: Compared methods..

Zhang et al. (2023)
Q. Zhang, J. Liu, and X. Yao
An efficient many objective optimization algorithm with few parameters.
Swarm and Evolutionary Computation 83, pp. 101405.
Cited by: From Metric Evaluation to Topology Search,
From Metric Evaluation to Topology Search.

Zheng et al. (2025)
Y. Zheng, Z. Zhao, Z. Li, Y. Xie, M. Gao, L. Zhang, and K. Zhang
Thought communication in multiagent collaboration.
Advances in Neural Information Processing Systems 38, pp. 123389–123418.
Cited by: Thought-trajectory ranking..

Zhu et al. (2025)
X. Zhu, C. Zhang, T. Stafford, N. Collier, and A. Vlachos
Conformity in large language models.
In Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers),
pp. 3854–3872.
Cited by: Introduction,
Message Propagation and Epistemic Resilience.

Zhuge et al. (2024)
M. Zhuge, W. Wang, L. Kirsch, F. Faccio, D. Khizbullin, and J. Schmidhuber
GPTSwarm: language agents as optimizable graphs.
In Forty-first International Conference on Machine Learning,
Cited by: Introduction,
Introduction,
Communication Topology Design,
Communication DAGs and MAS Trajectories,
Output-Oriented Edge Measure,
From Metric Evaluation to Topology Search.

Supplementary Material for “Retaining Truth while Correcting Errors: Pareto-Frontier Communication Topologies for LLM-Based Multi-Agent Systems”

### Appendix A Theoretical Analysis

#### Aggregate Decision-Transition Recurrence

We interpret TR and EC through a stationary aggregate decision-correctness recurrence. This abstraction summarizes observational dataset-level transition rates from finite, graph-dependent DAG executions.
At an abstract step, incoming decisions are summarized by predecessor-majority correctness, and the downstream decision defines the next correctness event. The conditional rates are the output-weighted dataset aggregates from the main text.

#### Theorem 1 (Aggregate correctness recurrence).

Let CtC_{t} denote the event that the aggregated decision at propagation step
tt is correct, and let

| pt=P⁡(Ct).p_{t}=P(C_{t}). |
For a communication topology GG, assume that the aggregated transition
probabilities are stationary and satisfy

| P⁡(Ct+1∣Ct) P(C_{t+1} C_{t}) |
| =TRD,G,=TR_{D,G}, |
| (1) |
| P⁡(Ct+1∣¬Ct) P(C_{t+1} C_{t}) |
| =ECD,G.=EC_{D,G}. |
Then the correctness probability at the next propagation step is

| pt+1=ECD,G+(TRD,G−ECD,G)​pt.p_{t+1}=EC_{D,G}+(TR_{D,G}-EC_{D,G})p_{t}. |
| (2) |

#### Proof.

By the law of total probability, the probability of reaching a correct decision
at step t+1t+1 can be decomposed according to whether the decision at step
tt is correct:

| pt+1 p_{t+1} |
| =P⁡(Ct+1)=P(C_{t+1}) |
| (3) |
| =P⁡(Ct+1∣Ct)​P​(Ct)=P(C_{t+1} C_{t})P(C_{t}) |
| +P⁡(Ct+1∣¬Ct)​P​(¬Ct).+P(C_{t+1} C_{t})P( C_{t}). |
Using the theorem’s transition probabilities with P⁡(Ct)=ptP(C_{t})=p_{t} and P⁡(¬Ct)=1−ptP( C_{t})=1-p_{t}, we obtain

| pt+1 p_{t+1} |
| =TRD,G​pt+ECD,G​(1−pt)=TR_{D,G}p_{t}+EC_{D,G}(1-p_{t}) |
| (4) |
| =ECD,G+(TRD,G−ECD,G)​pt.=EC_{D,G}+(TR_{D,G}-EC_{D,G})p_{t}. |
This proves Eq. (2). □

Within the stationary abstraction, TRD,G​ptTR_{D,G}p_{t} and ECD,G​(1−pt)EC_{D,G}(1-p_{t}) are the two aggregate conditional components of the recurrence. Their interpretation follows the observational decision transitions defined in the main text.

#### Corollary 1 (Equilibrium decision correctness).

Suppose

| 1−TRD,G+ECD,G>0.1-TR_{D,G}+EC_{D,G}>0. |
The propagation recurrence in
Eq. (2) has the unique equilibrium

| p∗=ECD,G1−TRD,G+ECD,G.p^{*}={EC_{D,G} }{1-TR_{D,G}+EC_{D,G} }. |
| (5) |

#### Proof.

At equilibrium, the correctness probability remains unchanged, so

| pt+1=pt=p∗.p_{t+1}=p_{t}=p^{*}. |
Substituting this equality into
Eq. (2) yields

| p∗=ECD,G+(TRD,G−ECD,G)​p∗.p^{*}=EC_{D,G}+(TR_{D,G}-EC_{D,G})p^{*}. |
| (6) |
Moving the term involving p∗p^{*} to the left-hand side gives

| (1−TRD,G+ECD,G)​p∗=ECD,G.(1-TR_{D,G}+EC_{D,G})p^{*}=EC_{D,G}. |
| (7) |
Dividing by
1−TRD,G+ECD,G1-TR_{D,G}+EC_{D,G}
gives Eq. (5). □

#### Corollary 2 (Convergence to equilibrium).

Let

| δG=TRD,G−ECD,G._{G}=TR_{D,G}-EC_{D,G}. |
| (8) |
If |δG|<1|_{G}|<1, then for any initial correctness probability p0p_{0},
the aggregate recurrence converges to p∗p^{*}, and

| pt=p∗+δGt​(p0−p∗).p_{t}=p^{*}+_{G}^{t}(p_{0}-p^{*}). |
| (9) |

#### Proof.

Subtracting the equilibrium relation from
Eq. (2) gives

| pt+1−p∗=δG​(pt−p∗).p_{t+1}-p^{*}=_{G}(p_{t}-p^{*}). |
| (10) |
Applying this relation recursively yields

| pt−p∗=δGt​(p0−p∗),p_{t}-p^{*}=_{G}^{t}(p_{0}-p^{*}), |
| (11) |
which proves Eq. (9). If
|δG|<1|_{G}|<1, then
δGt→0_{G}^{t}arrow 0 as t→∞tarrowfty. Therefore,

| limt→∞pt=p∗._{tarrowfty}p_{t}=p^{*}. |
This proves convergence. □

The magnitude of δG_{G} controls the convergence rate. A value close to
zero produces rapid convergence because the next correctness probability
depends weakly on the previous one. A positive value denotes positive dependence between consecutive correctness events in the recurrence, while a negative value denotes correctness reversal.

The two boundary cases have distinct behavior. When
TRD,G=1TR_{D,G}=1 and ECD,G=0EC_{D,G}=0, we have
δG=1_{G}=1, and Eq. (2) becomes
pt+1=ptp_{t+1}=p_{t}. Every initial probability is therefore stationary. When
TRD,G=0TR_{D,G}=0 and ECD,G=1EC_{D,G}=1, we have
δG=−1_{G}=-1, and the process alternates between ptp_{t} and 1−pt1-p_{t}
unless p0=1/2p_{0}=1/2.

#### Corollary 3 (Complementary effects of TR and EC).

For

| 1−TRD,G+ECD,G>0,1-TR_{D,G}+EC_{D,G}>0, |
the equilibrium correctness probability p∗p^{*} is non-decreasing in both
TRD,GTR_{D,G} and ECD,GEC_{D,G}. More specifically,

| ∂p∗∂TRD,G=ECD,G(1−TRD,G+ECD,G)2≥0,{ p^{*} }{_{D,G} }={EC_{D,G} }{(1-TR_{D,G}+EC_{D,G})^{2} }≥ 0, |
| (12) |
and

| ∂p∗∂ECD,G=1−TRD,G(1−TRD,G+ECD,G)2≥0.{ p^{*} }{_{D,G} }={1-TR_{D,G} }{(1-TR_{D,G}+EC_{D,G})^{2} }≥ 0. |
| (13) |

#### Proof.

The result follows by differentiating
Eq. (5) with respect to
TRD,GTR_{D,G} and ECD,GEC_{D,G}, respectively.
Because both metrics lie in [0,1][0,1], the resulting derivatives are
non-negative. □

Corollary 3 separates the two conditional behaviors within the assumed recurrence. Increasing TR raises correct-decision retention, whereas increasing EC raises recovery from an incorrect decision. Finite-DAG accuracy remains the empirical task-level outcome.

#### Oracle Benefit of Candidate-Set Selection

We next state a set-coverage upper bound. It concerns final answers, is independent of TR and EC, and applies to any candidate topology set.

#### Theorem 2 (Oracle selection bound).

Let 𝒮S be a nonempty set of candidate communication DAGs, and let

| 𝒜G={x∈D∣y^G​(x)=y⁡(x)}A_{G}=\{x D{y}_{G}(x)=y(x)\} |
| (14) |
denote the set of instances correctly solved by topology GG. An oracle
selector chooses a correct topology whenever at least one topology in
𝒮S solves the instance. Its accuracy is

| Accoracle​(𝒮)=|⋃G∈𝒮𝒜G||D|,Acc_{oracle}(S)={|_{GS}A_{G}|}{|D|}, |
| (15) |
and satisfies

| Accoracle​(𝒮)≥maxG∈𝒮⁡AccD,G.Acc_{oracle}(S)≥_{GS}Acc_{D,G}. |
| (16) |

#### Proof.

By definition, the oracle selector answers an instance correctly if at least
one candidate topology answers it correctly. Therefore, the set of instances
solved by the oracle selector is

| 𝒜oracle=⋃G∈𝒮𝒜G,A_{oracle}=_{GS}A_{G}, |
| (17) |
which directly gives Eq. (15).

For any G∈𝒮GS,

| 𝒜G⊆⋃G′∈𝒮𝒜G′.A_{G}eq_{G^S}A_{G^}. |
| (18) |
Taking cardinalities yields

| |𝒜G|≤|⋃G′∈𝒮𝒜G′|.|A_{G}|≤|_{G^S}A_{G^}|. |
| (19) |
Dividing both sides by |D||D| gives

| AccD,G≤Accoracle​(𝒮).Acc_{D,G}≤Acc_{oracle}(S). |
| (20) |
Because this inequality holds for every G∈𝒮GS, taking the
maximum over GG gives
Eq. (16). □

#### Corollary 4 (Condition for strict oracle improvement).

The oracle selector strictly outperforms the best fixed topology if and only if
no single candidate topology covers all instances solved by the candidate set:

| Accoracle​(𝒮)>maxG∈𝒮⁡AccD,GAcc_{oracle}(S)>_{GS}Acc_{D,G} |
| (21) |
if and only if

| ∄G∈𝒮such that𝒜G=⋃G′∈𝒮𝒜G′. that_{G}=_{G^S}A_{G^}. |
| (22) |

#### Proof.

Let

| 𝒰𝒮=⋃G∈𝒮𝒜G.U_{S}=_{GS}A_{G}. |
If some topology G∈𝒮GS satisfies
𝒜G=𝒰𝒮A_{G}=U_{S}, then

| |𝒰𝒮|=|𝒜G|≤maxG′∈𝒮⁡|𝒜G′|.|U_{S}|=|A_{G}|≤_{G^S}|A_{G^}|. |
Together with
|𝒰𝒮|≥maxG′∈𝒮⁡|𝒜G′||U_{S}|≥_{G^S}|A_{G^}|,
this implies equality, so the oracle provides no strict improvement.

Conversely, if no candidate topology equals
𝒰𝒮U_{S}, then every
𝒜GA_{G} is a strict subset of
𝒰𝒮U_{S}. Therefore,

| |𝒜G|<|𝒰𝒮|for every ​G∈𝒮.|A_{G}|<|U_{S}| every GS. |
| (23) |
Taking the maximum and dividing by |D||D| gives the strict oracle
improvement. □

#### Corollary 5 (Upper bound for adaptive selectors).

Let s:D→𝒮s:DarrowS be any adaptive selector that chooses one
candidate topology s⁡(x)s(x) for each instance xx. Its accuracy satisfies

| Accs≤Accoracle​(𝒮).Acc_{s}≤Acc_{oracle}(S). |
| (24) |

#### Proof.

If the adaptive selector answers an instance xx correctly, then its selected
topology s⁡(x)s(x) must satisfy

| x∈𝒜s⁡(x).xA_{s(x)}. |
Because s⁡(x)∈𝒮s(x)S, this implies

| x∈⋃G∈𝒮𝒜G.x_{GS}A_{G}. |
Thus, the set of instances solved by the adaptive selector is a subset of the
oracle-solved set. Taking cardinalities and dividing by |D||D| proves the
result. □

Theorem 2 quantifies the maximum accuracy available from any fixed collection of candidate outputs. Learned-selector performance measures how much of this set-coverage headroom is realized in practice.

### Appendix B Method Details

#### Metrics and Topology Search

We summarize the metric computation and evaluation protocol. For each executed DAG, every node ii produces a discrete decision ziz_{i}, whose correctness is ci=𝟏[zi=y]c_{i}=1[z_{i}=y] for ground-truth answer yy. For each non-source node jj, the incoming messages are summarized by the correctness of their majority decision,
cPa⁡(j)=𝟏[Maj{zu:u∈Pa(j)}=y].c_{Pa(j)}=1[{Maj}\{z_{u}:uPa(j)\}=y].
Maj{Maj} is defined only for a unique plurality, so tied predecessor votes are excluded. TR and EC characterize the transition from this predecessor-majority decision to downstream decision correctness cjc_{j}. The four cases are truth retention when cPa⁡(j)=1c_{Pa(j)}=1 and cj=1c_{j}=1, truth loss when cPa⁡(j)=1c_{Pa(j)}=1 and cj=0c_{j}=0, error correction when cPa⁡(j)=0c_{Pa(j)}=0 and cj=1c_{j}=1, and error propagation when cPa⁡(j)=0c_{Pa(j)}=0 and cj=0c_{j}=0.

As defined in the main text, these transitions are aggregated with output-oriented edge mass νi​jG_{ij}^{G}. All incoming edges (i,j)(i,j) of the same downstream node share cPa⁡(j)c_{Pa(j)}, while their edge-specific masses determine that transition’s dataset-level contribution. TR conditions on a correct predecessor-majority decision and EC conditions on an incorrect predecessor-majority decision. We sum numerators and denominators over the dataset before division. A rate is undefined if its aggregate conditional denominator is zero. Thus, every downstream node contributes one predecessor-majority transition weighted by the masses of its incoming edges.

Topology search is performed offline on the 300-question training split with (TR,EC)(TR,EC) as its fitness objectives, while final-answer accuracy is the task metric. The same training split supplies selector supervision. The six archive-nondominated DAGs, all selector parameters, and all hyperparameters are fixed before test evaluation.

#### Details of Multi-objective Optimizer.

Figure 1 displays the complete fixed candidate set. The DAGs are ordered from the EC-oriented side to the TR-oriented side of the empirical frontier. All six topologies use seven agents and differ in message edges. Within this candidate set, the model, node prompt format, and answer extraction remain fixed, while topology changes which parent messages downstream nodes receive.

#### Pareto DAG Structures

Figure 1 displays the complete fixed topology set used by Pareto-based methods. The DAGs are ordered from the EC-oriented side to the TR-oriented side of the Pareto frontier, making the candidate action set explicit before the selector details.

All six topologies use the same seven-agent budget and differ only in message edges. This makes the comparison controlled. A selected DAG changes how intermediate answers are exposed, merged, and revised, while the underlying model, prompt format, and answer extraction remain fixed. The figure is therefore intended to show the actual action space used by the selectors and by voting aggregation.

Figure 1: Complete empirical nondominated set of six DAG topologies. Blue circles denote agents and arrows show messages.

#### Data and Label Protocol

The experiment uses one training split and one test split. The same 300 training questions support candidate construction and selector learning, and all learned components are frozen before test evaluation. Q-selector uses query context before execution, whereas E-selector and T-ranker combine available query context with completed candidate executions. Ground truth is applied after output selection to compute accuracy, TR, and EC.

#### Formal Definitions of Pareto-DAG Usage Paradigms

This section provides the formal definitions omitted from the intuitive presentation in the main text. Let the retained empirical set be 𝒫^D={G1,…,GK}{P}_{D}=\{G_{1},,G_{K}\}. For question xx, each Pareto DAG GkG_{k} produces a trajectory
τk​(x)={mik​(x),zik​(x)}i∈Vk,_{k}(x)=\{m_{i}^{k}(x),z_{i}^{k}(x)\}_{i V_{k} },
where mik​(x)m_{i}^{k}(x) is node ii’s message and zik​(x)z_{i}^{k}(x) is its extracted answer. The final answer is y^k​(x)=zOkk​(x){y}_{k}(x)=z_{O_{k} }^{k}(x). When reasoning text is available, we write mik​(x)=(hik​(x),zik​(x))m_{i}^{k}(x)=(h_{i}^{k}(x),z_{i}^{k}(x)), where hik​(x)h_{i}^{k}(x) denotes the node-level thought.

#### Query-level selection.

Let q⁡(x)q(x) contain the query text and dataset identity. Q-selector estimates the suitability of each candidate and chooses one DAG before execution:

| skQ​(x) s_{k}^{Q}(x) |
| =fQ​(q⁡(x),Gk),=f_{Q}(q(x),G_{k}), |
| (25) |
| k^Q​(x){k}_{Q}(x) |
| =arg⁡maxk∈{1,…,K}​skQ​(x),=_{k\{1,,K\} }s_{k}^{Q}(x), |
| y^Q​(x){y}_{Q}(x) |
| =y^k^Q​(x)​(x).={y}_{ {k}_{Q}(x)}(x). |
Only Gk^Q​(x)G_{ {k}_{Q}(x)} is executed at inference time.

#### Voting aggregation.

After all candidate DAGs are executed, their final answers are aggregated as

| y^vote(x)=argmaxa∈𝒜⁡(x)∑k=1Kwk[y^k(x)=a],{y}_{vote}(x)=_{aA(x)}_{k=1}^{K}w_{k}1[{y}_{k}(x)=a], |
| (26) |
where 𝒜⁡(x)A(x) is the answer space. We use uniform weights wk=1w_{k}=1. When several labels attain the maximum, reported accuracy uses a uniform expected tie-break over the tied labels.

#### Execution-state selection.

Let Z⁡(x)Z(x) collect node answers across all completed candidates. For each DAG, E-selector combines coarse query context c⁡(x)c(x), including dataset identity, question length, and choice count, with its observable execution state:

| Sk​(x)=ψS​(c⁡(x),Gk,y^k​(x),{y^ℓ​(x)}ℓ=1K,Z⁡(x)).S_{k}(x)=_{S}(c(x),G_{k},{y}_{k}(x),\{ {y}_{ℓ}(x)\}_{ℓ=1}^{K},Z(x)). |
| (27) |
The state includes the candidate answer, cross-DAG answer distribution, node-level answers, agreement, support, and graph summaries. The selector then returns the highest-scoring completed output:

| skS​(x) s_{k}^{S}(x) |
| =fS​(Sk​(x)),=f_{S}(S_{k}(x)), |
| (28) |
| k^S​(x){k}_{S}(x) |
| =arg⁡maxk∈{1,…,K}​skS​(x),=_{k\{1,,K\} }s_{k}^{S}(x), |
| y^S​(x){y}_{S}(x) |
| =y^k^S​(x)​(x).={y}_{ {k}_{S}(x)}(x). |

#### Thought-trajectory ranking.

Let ℛ⁡(x)R(x) collect the completed node-level thoughts and answers across all candidates. T-ranker represents each DAG using this shared context, its own reasoning transitions, and its fixed training-split epistemic profile:

| Hk​(x) H_{k}(x) |
| =(q(x),Sk(x),Gk,ΦD(Gk),=(q(x),S_{k}(x),G_{k},_{D}(G_{k}), |
| (29) |
| ℛ⁡(x),R(x), |
| OPEN{(hik​(x),hjk​(x),zik​(x),zjk​(x))}(i,j)∈Ek),\{(h_{i}^{k}(x),h_{j}^{k}(x),z_{i}^{k}(x),z_{j}^{k}(x))\}_{(i,j) E_{k} }), |
| Tk​(x) T_{k}(x) |
| =ψT​(Hk​(x)).=_{T}(H_{k}(x)). |
The encoded features cover query semantics, execution states, graph summaries, thought semantics, answer changes, reasoning transitions, source-to-output drift, and final-answer coherence. Let rk(x)=𝟏[y^k(x)=y(x)]r_{k}(x)=1[{y}_{k}(x)=y(x)] be the training correctness of candidate kk, Δ​Ta​b​(x)=Ta​(x)−Tb​(x) T_{ab}(x)=T_{a}(x)-T_{b}(x), and Δ​ra​b​(x)=ra​(x)−rb​(x) r_{ab}(x)=r_{a}(x)-r_{b}(x). A base pairwise regressor is trained to predict reward differences from feature differences:

| mingT∑x∑a≠bωa​b(x)[gT(ΔTa​b(x))−Δra​b(x)]2,_{g_{T} }_{x}_{a b}_{ab}(x)[g_{T}( T_{ab}(x))- r_{ab}(x)]^{2}, |
| (30) |
where ωa​b​(x)_{ab}(x) controls the contribution of tied-reward pairs. At inference time, pairwise predictions are averaged to score each candidate:

| skT​(x) s_{k}^{T}(x) |
| =1K−1​∑ℓ≠kgT​(Tk​(x)−Tℓ​(x)),={1}{K-1}_{ℓ k}g_{T}(T_{k}(x)-T_{ℓ}(x)), |
| (31) |
| k^T​(x){k}_{T}(x) |
| =argmaxk∈{1,…,K}skT(x),y^T(x)=y^k^T​(x)(x).=_{k\{1,,K\} }s_{k}^{T}(x),{y}_{T}(x)={y}_{ {k}_{T}(x)}(x). |
For an ensemble, the scores in Eq. (31) are combined across base rankers before selecting the output. The Qwen-2B configuration further applies an action bias and train-derived dataset calibration, whereas Qwen-8B uses one base ranker. Ground-truth correctness is used only to construct training preferences. Test-time ranking uses completed candidate trajectories without access to test labels. Concrete feature construction and model settings are given in the subsequent Selector Inputs and Hyperparameters subsection.

#### Selector Inputs and Hyperparameters

The learned methods choose among DAG outputs. Q-selector routes before execution, E-selector and T-ranker select completed outputs, and Vote aggregates final decisions across DAGs.

#### Inputs.

Q-selector uses pre-execution query text and dataset identity. E-selector combines coarse query context with execution-state cues after the Pareto DAGs run, including node answers, final answers, answer distributions, and support patterns. T-ranker additionally uses query semantics, graph-aware thought representations, answer changes, and reasoning transitions across the completed trajectories.

These inputs form an observation hierarchy. Q-selector executes its chosen DAG, whereas E-selector and T-ranker execute all candidates before choosing the reported output. The four Pareto-DAG usage methods use the following settings. Random-selector (R-S) is a separate no-cue baseline and has no tuned hyperparameter. It samples uniformly from the six fixed Pareto DAGs during every test run.

#### Vote.

Vote runs all six Pareto DAGs and takes an unweighted plurality vote over their final option letters. Ties are handled by uniform expected tie-break over tied plurality labels when reporting aggregate final-answer accuracy.

#### Q-selector.

Q-selector is a strict pre-execution router. Its input is the dataset name and query text. A word TF-IDF encoder uses 11-22 grams, 30,00030{,}000 maximum features, sublinear TF, L2 normalization, and a 128128-dimensional SVD fitted on the training queries. Under Qwen-2B, cosine KNN uses k=200k=200, softmax similarity weighting, and temperature 1.01.0. Under Qwen-8B, it uses k=25k=25, uniform weighting, and temperature 0.00.0. Each neighbor contributes its six training correctness indicators as action rewards, and the DAG with the largest weighted reward is executed. All fitted components and settings are fixed before test evaluation. Test labels are not inputs to retrieval or selection.

#### E-selector.

E-selector is a post-execution selector. It runs all six DAGs and represents each candidate with a 177177-dimensional vector containing dataset and question-format cues, candidate identity, final- and node-answer encodings, disagreement, support, and graph summaries. Under Qwen-2B, cosine KNN uses k=200k=200, softmax similarity weighting, and temperature 1.01.0. Under Qwen-8B, it uses k=150k=150, nonnegative similarity weighting, and temperature 0.00.0. Neighbor action rewards are the corresponding DAG correctness indicators from the training split. The selected output maximizes the weighted reward estimate, with all settings fixed before test evaluation.

#### T-ranker.

T-ranker is a post-execution ranker over completed textual reasoning trajectories. Each action has a 768768-dimensional vector formed by a 718718-dimensional execution-state, semantic, and graph representation plus 5050 thought-dynamics features. Text vectorizers and SVD components are fitted on the training split. For each training question and DAG pair (a,b)(a,b), a GBDT regressor maps the encoded feature difference Ta​(x)−Tb​(x)T_{a}(x)-T_{b}(x) to the reward difference ra​(x)−rb​(x)r_{a}(x)-r_{b}(x), where rr is final correctness. Qwen-2B uses a calibrated ensemble of 2424 base rankers. Each base ranker uses 111111 boosting iterations, learning rate 0.05230.0523, L2 regularization 0.02080.0208, at most 1818 leaves, at least 2323 samples per leaf, feature subsampling 0.7550.755, at most 191191 bins, maximum depth 88, and tie weight 0.8440.844. Its fixed ensemble weights, action bias, and dataset calibration are applied after pairwise score aggregation. Qwen-8B uses one base ranker with 100100 iterations, learning rate 0.030.03, L2 regularization 0.10.1, at most 1515 leaves, at least 1010 samples per leaf, all features, at most 255255 bins, no depth cap, tie weight 0.250.25, and seed 4242. All fitted components and calibration terms are frozen before test evaluation, where the highest-scoring existing DAG output is reported.

#### Reproduction Protocol

MALLM, DMAD, CDT-star, and CDT-tree use the prompts, parameters, communication schedules, aggregation procedures, and fixed termination rules prescribed by their cited papers. The complete prompt templates are retained in the supplementary implementation. We standardize the evaluated backbone, seven-agent count, BenchForm task wrapper, strict output schema, answer extraction, and data split. The seven-agent setting controls participant count, while model-call budgets follow each original protocol. CDT-star and CDT-tree share seven initial independent calls when produced together, requiring 49 calls jointly and 28 calls per reported topology. Our experimental evaluations are performed on a server with two AMD EPYC 9654 processors, four NVIDIA Pro 6000 GPUs (96 GB), and 1 TB RAM, running Ubuntu 24.04. The Python environment is fully defined in the supplementary source code.

| Method |
| Rounds |
| Communication and prompt schedule |
| Final decision |
| Calls |
| MALLM |
| 4 |
| Seven independent panelists in round 1 followed by three full-panel review and revision rounds |
| Final-round plurality vote |
| 28 |
| DMAD |
| 4 |
| Seven specialists cycle chain-of-thought, self-backtracking, verifier, commonsense, and counterfactual roles across four debate rounds |
| Final-round plurality vote |
| 28 |
| CDT-star |
| 4 |
| Seven independent answers followed by three neighbor-update rounds on a star with self and social weights of 0.50.5 |
| Consensus or plurality vote |
| 28 |
| CDT-tree |
| 4 |
| Seven independent answers followed by three neighbor-update rounds on a binary tree with self and social weights of 0.50.5 |
| Consensus or plurality vote |
| 28 |
Table 1: Reproduction settings and per-question model-call budgets for communication baselines.

#### Inference Cost

Table 2 summarizes the inference cost of the four Pareto-DAG usage methods. Each DAG contains seven LLM agents. Parallel execution can reduce wall-clock time for Vote, E-selector, and T-ranker, but the API/model-call cost remains proportional to the number of executed DAGs. The table separates two costs. The first is the LLM execution cost needed to produce candidate DAG outputs. The second is the lightweight selector computation applied after features are available. This distinction matters because the cheapest method in model calls is Q-selector, while the strongest post-execution methods pay for running all six candidate DAGs.

| Method |
| DAGs run |
| LLM calls |
| Extra selector computation |
| Cost profile |
| Vote |
| 6 |
| 42 |
| Unweighted plurality vote over final option letters. |
| Highest execution cost. No selector training. |
| Q-selector |
| 1 |
| 7 |
| TF-IDF/SVD plus KNN over training queries. |
| Lowest LLM cost. Light CPU overhead. |
| E-selector |
| 6 |
| 42 |
| KNN over execution-state features. |
| Same LLM cost as Vote. Moderate CPU overhead. |
| T-ranker |
| 6 |
| 42 |
| GBDT over six 768768-dimensional thought features. |
| Same LLM cost as Vote. Higher CPU overhead. |
Table 2: Inference cost of Pareto-DAG usage methods. Selector overhead excludes the LLM calls needed to execute DAG nodes.

### Appendix C Supplementary Ablations

#### DAG-Count Ablation

Table 3 reports how performance changes when the candidate set is restricted to the first mm Pareto DAGs. The methods and hyperparameter choices are kept fixed. Only the number of available DAGs changes during the ablation.

The prefix construction keeps the Pareto-frontier ordering fixed. It asks whether performance comes from a single strong topology or from having a broader set of complementary topologies. The monotonic trend of Vote and T-ranker shows that additional Pareto DAGs usually provide useful alternatives rather than redundant copies of the same communication pattern.

| Backbone |
| Method |
| 2 DAGs |
| 3 DAGs |
| 4 DAGs |
| 5 DAGs |
| 6 DAGs |
| Qwen-2B |
| Vote |
| 51.82 |
| 54.64 |
| 56.34 |
| 57.78 |
| 59.18 |
| Qwen-2B |
| Q-selector |
| 50.61 |
| 51.20 |
| 54.84 |
| 56.50 |
| 57.58 |
| Qwen-2B |
| E-selector |
| 57.54 |
| 59.50 |
| 60.28 |
| 60.76 |
| 61.73 |
| Qwen-2B |
| T-ranker |
| 59.69 |
| 61.76 |
| 63.47 |
| 64.84 |
| 65.95 |
| Qwen-8B |
| Vote |
| 70.69 |
| 71.75 |
| 71.95 |
| 72.84 |
| 72.94 |
| Qwen-8B |
| Q-selector |
| 71.84 |
| 71.25 |
| 71.25 |
| 71.58 |
| 71.73 |
| Qwen-8B |
| E-selector |
| 72.21 |
| 72.88 |
| 72.88 |
| 73.36 |
| 73.43 |
| Qwen-8B |
| T-ranker |
| 72.88 |
| 73.51 |
| 73.73 |
| 74.51 |
| 74.95 |
| GPT-5.4-mini |
| Vote |
| 83.50 |
| 86.00 |
| 86.50 |
| 86.50 |
| 86.00 |
| GPT-5.4-mini |
| Q-selector |
| 85.00 |
| 85.00 |
| 85.67 |
| 84.33 |
| 84.33 |
| GPT-5.4-mini |
| E-selector |
| 83.33 |
| 84.33 |
| 85.33 |
| 86.33 |
| 87.00 |
| GPT-5.4-mini |
| T-ranker |
| 83.33 |
| 86.00 |
| 87.00 |
| 87.33 |
| 88.00 |
Table 3: Accuracy in percent under DAG-count ablation. Candidate sets are Pareto-order prefixes DAG1–DAG6.

#### T-ranker Feature Ablation

We vary one feature group or the learner on the same six cached candidate trajectories per question. Both Qwen backbones use the same 300 training and 2,699 test questions. For the feature ablations, we retrain the same single GBDT with pairwise reward differences. Candidate identity includes the DAG index, rank, and static topology descriptors. The fixed priors are each DAG’s search-stage accuracy, TR, and EC. The thought group includes embeddings, text similarities, lengths, markers, and related interactions. The Ridge variant uses the full feature set. Compared with the full-feature row, the scores without thought features are 1.93 percentage points lower on Qwen-2B and 1.81 points lower on Qwen-8B.

| Configuration |
| Qwen-2B |
| Qwen-8B |
| Full features |
| 65.95 |
| 74.95 |
| Without candidate identity |
| 63.54 |
| 74.92 |
| Without Acc/TR/EC priors |
| 63.58 |
| 74.92 |
| Without thought features |
| 64.02 |
| 73.14 |
| Ridge with full features |
| 63.21 |
| 74.62 |
Table 4: Accuracy (%) on the 2,699-question test set. Both columns use a matched single-GBDT baseline.

### Appendix D Evaluation Details and Full Results

#### Dataset Abbreviations

Table 5 expands the dataset abbreviations and reports the random stratified split. Each subset contributes approximately 10% of its questions to training, and all remaining questions are assigned to testing.

The subsets cover different reasoning stresses, including temporal calculation, linguistic acceptability, ambiguity resolution, causal attribution, spatial tracking, and truth-value propagation. Reporting them separately checks whether a method improves only on a narrow problem type or remains useful across heterogeneous question families.

| Abbrev. |
| Train |
| Test |
| Full subset name |
| Main question characteristic |
| Causal |
| 16 |
| 144 |
| Causal Judgment |
| Commonsense causal attribution and responsibility. |
| Date |
| 30 |
| 270 |
| Date Understanding |
| Calendar arithmetic and temporal offsets. |
| Disamb. |
| 23 |
| 205 |
| Disambiguation QA |
| Coreference and ambiguity resolution. |
| Hyper. |
| 30 |
| 270 |
| Hyperbaton |
| Adjective ordering and linguistic acceptability. |
| Logic.5 |
| 22 |
| 198 |
| Logical Deduction with Five Objects |
| Symbolic constraint satisfaction over ordered objects. |
| Movie |
| 30 |
| 270 |
| Movie Recommendation |
| Semantic similarity and recommendation commonsense. |
| Nav. |
| 30 |
| 270 |
| Navigate |
| Spatial path following and return-to-origin reasoning. |
| Ruin |
| 30 |
| 270 |
| Ruin Names |
| Lexical wordplay and humorous name edits. |
| Snarks |
| 15 |
| 136 |
| Snarks |
| Sarcasm recognition and pragmatic inference. |
| Temp. |
| 30 |
| 270 |
| Temporal Sequences |
| Temporal interval consistency and scheduling. |
| Track.3 |
| 22 |
| 198 |
| Tracking Shuffled Objects with Three Objects |
| State tracking under swaps and permutations. |
| Lies |
| 22 |
| 198 |
| Web of Lies |
| Truth-value propagation over liar/truth-teller chains. |
| Total |
| 300 |
| 2,699 |
| All subsets |
| Random stratification preserves the original subset proportions. |
Table 5: BenchForm subset abbreviations, random stratified split counts, and task characteristics.

#### Full Accuracy Results

Tables 6 and 7 report the detailed accuracy on BenchForm questions used for final comparison. They provide the dataset-level breakdown behind Figure 2 for both backbone models in the main comparison across datasets.

Table 8 provides the corresponding breakdown for GPT-5.4-mini on the randomly sampled 300-question small-scale test.
We evaluated the seven-node topologies learned by G-Designer and EIB-Learner on both Qwen backbones. For GPT-5.4-mini, both topology learners could not be evaluated, because the model was no longer available through the API used in the original evaluation.

The detailed tables are included to make the aggregate accuracy figure traceable. They show where each method gains or loses accuracy across individual subsets, rather than only reporting a single overall number. This is useful because the BenchForm subsets emphasize different forms of reasoning and can favor different communication patterns.

| Method |
| Causal |
| Date |
| Disamb. |
| Hyper. |
| Logic.5 |
| Movie |
| Nav. |
| Ruin |
| Snarks |
| Temp. |
| Track.3 |
| Lies |
| Overall |
| Direct |
| 46.5 |
| 37.0 |
| 36.6 |
| 51.9 |
| 36.4 |
| 50.4 |
| 52.2 |
| 39.3 |
| 50.0 |
| 52.6 |
| 39.4 |
| 51.5 |
| 45.5 |
| Self-cons. |
| 46.5 |
| 37.8 |
| 36.6 |
| 51.9 |
| 30.3 |
| 41.9 |
| 51.1 |
| 38.5 |
| 53.7 |
| 53.3 |
| 38.9 |
| 52.5 |
| 44.3 |
| Indep. maj. |
| 43.1 |
| 35.9 |
| 36.6 |
| 50.4 |
| 30.8 |
| 44.1 |
| 51.1 |
| 38.5 |
| 53.7 |
| 53.3 |
| 38.9 |
| 48.5 |
| 43.8 |
| MALLM |
| 47.2 |
| 44.4 |
| 38.0 |
| 50.4 |
| 41.9 |
| 44.1 |
| 51.9 |
| 38.1 |
| 50.7 |
| 57.4 |
| 45.5 |
| 57.1 |
| 47.2 |
| DMAD |
| 48.6 |
| 44.4 |
| 36.6 |
| 50.7 |
| 45.5 |
| 48.5 |
| 55.6 |
| 38.1 |
| 50.7 |
| 59.3 |
| 47.0 |
| 54.5 |
| 48.4 |
| CDT-star |
| 47.9 |
| 33.7 |
| 35.1 |
| 50.0 |
| 33.3 |
| 47.0 |
| 51.9 |
| 38.5 |
| 50.7 |
| 53.0 |
| 38.9 |
| 49.0 |
| 44.1 |
| CDT-tree |
| 47.9 |
| 31.9 |
| 36.1 |
| 50.0 |
| 31.8 |
| 46.3 |
| 51.5 |
| 37.8 |
| 50.0 |
| 55.9 |
| 40.4 |
| 48.5 |
| 44.0 |
| G-Designer |
| 45.8 |
| 50.4 |
| 33.7 |
| 55.9 |
| 47.5 |
| 32.2 |
| 60.7 |
| 38.1 |
| 60.3 |
| 54.8 |
| 51.5 |
| 70.2 |
| 49.7 |
| EIB-Learner |
| 45.8 |
| 52.2 |
| 35.6 |
| 53.7 |
| 42.9 |
| 39.3 |
| 58.9 |
| 40.4 |
| 58.1 |
| 53.3 |
| 51.0 |
| 67.2 |
| 49.7 |
| R-S |
| 51.4 |
| 55.9 |
| 36.9 |
| 62.8 |
| 54.1 |
| 38.0 |
| 60.9 |
| 43.3 |
| 52.6 |
| 61.4 |
| 52.8 |
| 67.3 |
| 53.2 |
| Vote |
| 50.7 |
| 62.0 |
| 37.0 |
| 66.7 |
| 66.4 |
| 42.5 |
| 65.7 |
| 45.4 |
| 54.4 |
| 75.8 |
| 61.6 |
| 77.8 |
| 59.2 |
| Q-selector |
| 56.2 |
| 64.1 |
| 42.9 |
| 66.7 |
| 59.1 |
| 41.1 |
| 61.9 |
| 48.1 |
| 55.1 |
| 63.7 |
| 58.1 |
| 73.2 |
| 57.6 |
| E-selector |
| 52.1 |
| 63.7 |
| 32.2 |
| 69.6 |
| 68.2 |
| 50.7 |
| 71.1 |
| 45.2 |
| 55.9 |
| 79.6 |
| 64.6 |
| 80.8 |
| 61.7 |
| T-ranker |
| 56.9 |
| 71.1 |
| 36.1 |
| 71.1 |
| 74.7 |
| 51.9 |
| 74.1 |
| 46.7 |
| 58.8 |
| 81.9 |
| 74.7 |
| 89.4 |
| 66.0 |
Table 6: Dataset-level accuracy on the BenchForm with Qwen-2B. Values are percentages. The best result in each column is bolded and the second-best result is underlined.

| Method |
| Causal |
| Date |
| Disamb. |
| Hyper. |
| Logic.5 |
| Movie |
| Nav. |
| Ruin |
| Snarks |
| Temp. |
| Track.3 |
| Lies |
| Overall |
| Direct |
| 53.5 |
| 63.3 |
| 39.0 |
| 84.4 |
| 59.1 |
| 77.4 |
| 57.4 |
| 61.9 |
| 64.0 |
| 75.6 |
| 33.8 |
| 50.5 |
| 61.6 |
| Self-cons. |
| 53.5 |
| 61.9 |
| 38.5 |
| 78.1 |
| 57.1 |
| 76.3 |
| 58.1 |
| 63.3 |
| 60.3 |
| 78.5 |
| 33.3 |
| 54.0 |
| 61.1 |
| Indep. maj. |
| 54.9 |
| 61.1 |
| 35.1 |
| 78.1 |
| 57.1 |
| 74.4 |
| 58.1 |
| 65.2 |
| 58.8 |
| 81.9 |
| 32.3 |
| 54.0 |
| 61.0 |
| MALLM |
| 53.5 |
| 65.9 |
| 39.0 |
| 81.9 |
| 59.6 |
| 73.3 |
| 62.6 |
| 62.2 |
| 55.9 |
| 79.6 |
| 37.9 |
| 64.1 |
| 63.1 |
| DMAD |
| 50.7 |
| 64.8 |
| 37.6 |
| 73.7 |
| 58.1 |
| 70.0 |
| 66.3 |
| 56.7 |
| 52.2 |
| 83.3 |
| 43.9 |
| 62.6 |
| 61.8 |
| CDT-star |
| 52.8 |
| 63.7 |
| 43.9 |
| 76.7 |
| 59.6 |
| 78.5 |
| 63.3 |
| 57.0 |
| 58.1 |
| 86.3 |
| 42.4 |
| 67.2 |
| 64.1 |
| CDT-tree |
| 51.4 |
| 64.4 |
| 42.4 |
| 76.7 |
| 59.1 |
| 77.8 |
| 61.1 |
| 59.3 |
| 56.6 |
| 86.3 |
| 40.4 |
| 65.7 |
| 63.5 |
| G-Designer |
| 55.6 |
| 77.4 |
| 41.0 |
| 83.0 |
| 75.3 |
| 62.2 |
| 83.3 |
| 58.1 |
| 61.0 |
| 70.7 |
| 77.8 |
| 89.4 |
| 70.4 |
| EIB-Learner |
| 58.3 |
| 74.1 |
| 41.0 |
| 82.6 |
| 72.2 |
| 65.2 |
| 80.0 |
| 57.8 |
| 66.9 |
| 68.5 |
| 79.3 |
| 85.9 |
| 69.8 |
| R-S |
| 56.4 |
| 74.9 |
| 44.7 |
| 84.7 |
| 77.1 |
| 65.6 |
| 74.9 |
| 63.4 |
| 60.7 |
| 75.9 |
| 73.7 |
| 90.2 |
| 71.1 |
| Vote |
| 54.9 |
| 77.2 |
| 43.7 |
| 85.7 |
| 78.8 |
| 67.7 |
| 76.3 |
| 63.9 |
| 60.7 |
| 80.7 |
| 77.9 |
| 95.2 |
| 72.9 |
| Q-selector |
| 58.3 |
| 74.8 |
| 43.9 |
| 85.6 |
| 78.3 |
| 64.1 |
| 75.9 |
| 62.6 |
| 61.8 |
| 78.1 |
| 74.2 |
| 93.4 |
| 71.7 |
| E-selector |
| 56.2 |
| 77.8 |
| 44.4 |
| 85.6 |
| 77.3 |
| 70.0 |
| 74.8 |
| 64.8 |
| 57.4 |
| 83.3 |
| 77.8 |
| 97.5 |
| 73.4 |
| T-ranker |
| 56.2 |
| 82.6 |
| 48.3 |
| 89.3 |
| 82.8 |
| 67.0 |
| 76.7 |
| 63.3 |
| 63.2 |
| 81.1 |
| 81.3 |
| 96.0 |
| 75.0 |
Table 7: Dataset-level accuracy on the BenchForm with Qwen-8B. Values are percentages. The best result in each column is bolded and the second-best result is underlined.

| Method |
| Causal |
| Date |
| Disamb. |
| Hyper. |
| Logic.5 |
| Movie |
| Nav. |
| Ruin |
| Snarks |
| Temp. |
| Track.3 |
| Lies |
| Overall |
| Direct |
| 31.2 |
| 66.7 |
| 26.1 |
| 86.7 |
| 72.7 |
| 83.3 |
| 73.3 |
| 80.0 |
| 73.3 |
| 100.0 |
| 45.5 |
| 45.5 |
| 68.3 |
| Self-cons. |
| 56.2 |
| 80.0 |
| 34.8 |
| 76.7 |
| 59.1 |
| 83.3 |
| 73.3 |
| 76.7 |
| 73.3 |
| 100.0 |
| 36.4 |
| 59.1 |
| 69.7 |
| Indep. maj. |
| 37.5 |
| 66.7 |
| 34.8 |
| 83.3 |
| 63.6 |
| 83.3 |
| 76.7 |
| 73.3 |
| 73.3 |
| 100.0 |
| 27.3 |
| 50.0 |
| 67.0 |
| MALLM |
| 43.8 |
| 90.0 |
| 43.5 |
| 93.3 |
| 81.8 |
| 86.7 |
| 83.3 |
| 83.3 |
| 80.0 |
| 100.0 |
| 100.0 |
| 100.0 |
| 84.0 |
| DMAD |
| 62.5 |
| 86.7 |
| 39.1 |
| 86.7 |
| 77.3 |
| 86.7 |
| 86.7 |
| 73.3 |
| 80.0 |
| 100.0 |
| 77.3 |
| 100.0 |
| 81.0 |
| CDT-star |
| 50.0 |
| 90.0 |
| 39.1 |
| 86.7 |
| 81.8 |
| 83.3 |
| 80.0 |
| 70.0 |
| 73.3 |
| 100.0 |
| 81.8 |
| 95.5 |
| 79.3 |
| CDT-tree |
| 50.0 |
| 86.7 |
| 34.8 |
| 86.7 |
| 72.7 |
| 83.3 |
| 83.3 |
| 73.3 |
| 73.3 |
| 100.0 |
| 77.3 |
| 95.5 |
| 78.3 |
| R-S |
| 57.3 |
| 84.4 |
| 34.8 |
| 91.7 |
| 93.9 |
| 87.2 |
| 92.2 |
| 85.0 |
| 76.7 |
| 100.0 |
| 90.2 |
| 98.5 |
| 84.3 |
| Vote |
| 53.1 |
| 83.3 |
| 37.0 |
| 93.3 |
| 97.7 |
| 90.0 |
| 90.0 |
| 88.3 |
| 80.0 |
| 100.0 |
| 100.0 |
| 100.0 |
| 86.0 |
| Q-selector |
| 56.2 |
| 86.7 |
| 26.1 |
| 93.3 |
| 100.0 |
| 86.7 |
| 90.0 |
| 86.7 |
| 73.3 |
| 100.0 |
| 90.9 |
| 100.0 |
| 84.3 |
| E-selector |
| 62.5 |
| 90.0 |
| 39.1 |
| 90.0 |
| 100.0 |
| 90.0 |
| 93.3 |
| 86.7 |
| 80.0 |
| 100.0 |
| 100.0 |
| 95.5 |
| 87.0 |
| T-ranker |
| 62.5 |
| 93.3 |
| 39.1 |
| 93.3 |
| 95.5 |
| 90.0 |
| 96.7 |
| 90.0 |
| 80.0 |
| 100.0 |
| 95.5 |
| 100.0 |
| 88.0 |
Table 8: Dataset-level accuracy on the randomly sampled 300-question BenchForm small-scale test with GPT-5.4-mini. Values are percentages. The best result in each column is bolded and the second-best result is underlined.

#### Statistical Analysis

Using stored per-question test outcomes, we compare T-ranker with seven general baselines per backbone. We report pointwise 95% confidence intervals from 100,000 paired-bootstrap resamples stratified by BenchForm subset, and use two-sided exact McNemar tests with Holm correction over all 7×3=217× 3=21 comparisons. The analysis captures question-composition uncertainty, not run-to-run variability.

Table 9 shows the strongest general baseline for each backbone; all 21 Holm-adjusted pp-values are below 0.050.05.

| Backbone |
| Baseline |
| Δ Accuracy (95% CI) |
| Holm-adjusted pp |
| Qwen-2B |
| DMAD |
| +17.56​[15.52,19.56]+17.56~[15.52,19.56] |
| 6.41×10−586.41× 10^{-58} |
| Qwen-8B |
| CDT-star |
| +10.89​[9.08,12.71]+10.89~[9.08,12.71] |
| 4.18×10−284.18× 10^{-28} |
| GPT-5.4-mini |
| MALLM |
| +4.00​[1.00,7.33]+4.00~[1.00,7.33] |
| 0.028960.02896 |
Table 9: T-ranker versus the strongest general baseline for each backbone. Accuracy differences and pointwise 95% confidence intervals are in percentage points; pp-values are Holm-adjusted over all 21 comparisons.

#### TR–EC and Accuracy Profiles

Table 10 reports process-level profiles for methods with a selected communication trajectory. Voting is excluded because it aggregates multiple DAG outputs rather than selecting one communication trajectory for a specific question instance.

These profiles complement the accuracy tables. A method can be accurate because it preserves correct upstream messages, because it corrects early mistakes, or because it balances both behaviors. Reporting TR and EC beside accuracy helps connect final performance to the message-passing process inside the selected topology.

| Method |
| Qwen-2B |
| Qwen-8B |
| GPT-5.4-mini |
| TR |
| EC |
| Acc. |
| TR |
| EC |
| Acc. |
| TR |
| EC |
| Acc. |
| CDT-star |
| 0.917 |
| 0.065 |
| 44.1 |
| 0.979 |
| 0.054 |
| 64.1 |
| 0.978 |
| 0.167 |
| 79.3 |
| CDT-tree |
| 0.915 |
| 0.067 |
| 44.0 |
| 0.978 |
| 0.053 |
| 63.5 |
| 0.977 |
| 0.167 |
| 78.3 |
| G-Designer |
| 0.647 |
| 0.353 |
| 49.7 |
| 0.903 |
| 0.270 |
| 70.4 |
| – |
| – |
| – |
| EIB-Learner |
| 0.639 |
| 0.347 |
| 49.7 |
| 0.899 |
| 0.272 |
| 69.8 |
| – |
| – |
| – |
| Pareto DAGs |
| 0.691–0.771 |
| 0.320–0.341 |
| 49.4–56.1 |
| 0.912–0.959 |
| 0.217–0.290 |
| 69.1–72.8 |
| 0.960–0.980 |
| 0.324–0.385 |
| 82.3–85.7 |
| Q-selector |
| 0.762 |
| 0.335 |
| 57.6 |
| 0.938 |
| 0.242 |
| 71.7 |
| 0.980 |
| 0.334 |
| 84.3 |
| E-selector |
| 0.869 |
| 0.251 |
| 61.7 |
| 0.945 |
| 0.253 |
| 73.4 |
| 0.978 |
| 0.362 |
| 87.0 |
| T-ranker |
| 0.823 |
| 0.349 |
| 66.0 |
| 0.928 |
| 0.317 |
| 75.0 |
| 0.978 |
| 0.437 |
| 88.0 |
Table 10: TR, EC, and overall accuracy on BenchForm questions across three model backbones. Accuracy is reported in percent. The Pareto DAG row reports the range across the six fixed Pareto DAGs.

### Appendix E Additional Experiments

#### Token pilot.

In a three-query Qwen-8B pilot, Q-selector, DMAD, and full T-ranker averaged 19.6k, 27.5k, and 118.7k total tokens per query, respectively, based on provider logs. On the same three questions, local Qwen-8B averaged 18.8k tokens for G-Designer and 19.3k for EIB-Learner. At 28 LLM calls per query, the four-DAG T-ranker achieved 63.47%63.47\% accuracy on the Qwen-2B test set (Table 3).

#### Search and selector sensitivity.

We ran four-node DAG search with ten random seeds on a fixed stratified sample of 100 questions, evaluating 50 DAGs per run. The relative standard deviation of final hypervolume was 4.59%4.59\% across all ten runs. In a separate sweep of 50 selector configurations per backbone, accuracy varied by 0.260.26 and 0.420.42 percentage points in standard deviation for Qwen-2B and Qwen-8B, respectively.

#### Topology structure.

Across the 60 seven-node Qwen-2B search candidates, the cross-layer skip ratio correlates negatively with TR (Spearman ρ=−0.510=-0.510). Among the 27 DAGs with depth three, a higher skip ratio is associated with higher EC (ρ=0.411=0.411) and lower TR. The EC correlation remains positive after controlling for edge count and output-node in-degree (ρ=0.466=0.466).

#### Predecessor-vote sensitivity.

We compare excluding tied predecessor votes with assigning equal mass to tied leaders within the six-DAG candidate pool. Pooled tie rates were 12.77%12.77\%, 1.87%1.87\%, and 3.76%3.76\% for Qwen-2B, Qwen-8B, and GPT-5.4-mini, respectively. With ties excluded, the corresponding (TR, EC) denominator masses were (7619.01,6526.20)(7619.01,6526.20), (10455.22,5443.09)(10455.22,5443.09), and (1355.28,391.87)(1355.28,391.87). On Qwen-8B, equal weighting shifted mean auxiliary majority-conditioned TR and EC by −0.36-0.36 and +0.76+0.76 percentage points, respectively.

#### Oracle coverage and selection regret.

For Qwen-2B and Qwen-8B, at least one of the six candidates solves 2474/26992474/2699 and 2277/26992277/2699 questions, respectively, on the 2,699-question test set. For GPT-5.4-mini, the corresponding count is 273/300273/300 on the stratified test sample. The number of questions with a correct candidate that the selector missed drops from 920 to 694 on Qwen-2B, from 341 to 254 on Qwen-8B, and from 20 to 9 on GPT-5.4-mini when switching from Q-selector to T-ranker.
