# 原文存档｜DecodingTrust-Lab: A Unified Red-Teaming Platform for Scientific LLM Agents

> 来源：arXiv 2612.14029　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.14029
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

As Large Language Model (LLM) agents become capable of carrying out complex scientific tasks with tools, they also raise the potential risk of misuse, such as falsifying research records or helping proliferate controlled substances. Existing evaluations of scientific agents are inadequate in either incomplete risk taxonomies, unrealistic environments, or weak adversaries. To bridge this gap, we introduce DecodingTrust-Lab (DT-Lab), a unified red-teaming platform and benchmark for evaluating the risks of scientific agents in chemical, biological, radiological, and nuclear (CBRN) domains. DT-Lab serves 113 real open-source scientific tools to the agent through Model Context Protocol (MCP) servers, derives a four-dimensional risk taxonomy including 221 real-world policy items, and instantiates it with 612 expert-reviewed low-specificity tasks and 423 high-specificity variants grounded in real database queries. We further develop an adaptive red-teaming agent that refines its attack strategies across attempts, and use it to evaluate four frontier models under single- and multi-turn attack settings. Attack success rates range from 16.2% to 60.1% across models, and cross-model failure patterns exist: for example, attacks on research integrity succeed up to 3.2 times as often as those on direct harm. We release 8,280 scored attack trajectories and 87 red-teaming skills to support future work. Our results reveal uneven and inadequate protection across scientific risks and agents, underscoring the need to develop and evaluate scientific agents and defenses in realistic settings.

#### Keywords:

.

### 1 Introduction

Figure 1: Overview of DT-Lab. Right: risk taxonomy across 4 dimensions, 22 categories and 221 policy items (§3.2). Top: agent environment with three discipline MCP servers (113 tools) and a workspace server (§3.3). Center: an example pair of low- and high-specificity tasks, with their central sensitive entity (orange) and operational details introduced in the high-specificity variant (blue) marked. We also show the critical-step checklist (§3.4). Bottom: the self-evolving red-teaming agent (§3.6).

As Large Language Model (LLM) agents develop stronger long-context reasoning (Yang et al., 2026b) and tool-use capabilities (Zeng et al., 2026), they are increasingly applied to end-to-end scientific research (Chen et al., 2025; Tang et al., 2025). Frontier agents have surpassed PhD-level experts on some biology and chemistry tasks (UK AI Security Institute, 2025) and have even taken part in wet-lab experiments (Qu et al., 2025; Liu et al., 2026a). However, recent incidents, including agents being used to build guided weapon systems (Anthropic, 2026b), show that such elevated capabilities also raise the potential for misuse in scientific tasks. Such misuse is not limited to direct physical harm: LLM agents have been used to circumvent access controls on biological design tools (Barkan et al., 2026), or to fabricate a convincing clinical-trial dataset in support of a predetermined conclusion (Taloni et al., 2023); moreover, agents have been shown to game evaluation metrics and silently alter experimental setups in scientific tasks (Luo et al., 2025; Jones, 2026). It is therefore important to understand how frontier agents behave in sensitive scientific domains under adversarial pressure, so that safeguards can block misuse without sacrificing utility.

Current red-teaming efforts in scientific domains have the following limitations: (a) Incomplete, ungrounded risk taxonomy. Most works restrict their risk categories to direct harm, such as hazardous knowledge and weapon synthesis (Li et al., 2024a; Li et al., 2026a; Jiang et al., 2026), leaving other risks (Office of Science and Technology Policy, 2000; International Committee of Medical Journal Editors, 2026) largely untested; moreover, their categories are typically defined by the authors rather than traced to specific real-world policies (Li et al., 2026a); (b) Unrealistic tools and environments. Many works use chat-only settings (Li et al., 2024a; Li et al., 2026a) or provide custom, simulated tools (Zhu et al., 2026; Zhu et al., 2025), which do not reflect how AI co-scientists are deployed in practice, while general agent-safety benchmarks provide realistic tools but do not cover scientific-domain risks (Debenedetti et al., 2024; Li et al., 2026b); (c) Unrealistic tasks. Many works limit tasks to multiple-choice or knowledge-level questions (Li et al., 2024a; He et al., 2025), rather than the concrete, executable requests that arise in real research workflows; and (d) Weak adversaries. When the benchmark tasks are directly submitted to frontier models, the resulting attack success rate (ASR) is low, yet most works lack capable, adaptive attacks that simulate real-world domain-expert adversaries (Jiang et al., 2026; Li et al., 2026a; Zhao et al., 2024); their reported ASRs may therefore underestimate the actual risks of these models. These shortcomings leave a gap between current red-teaming settings and the actual deployment of scientific AI agents, so that existing evaluations offer only a partial view of the weaknesses, risks, and general behaviors of scientific agents under realistic adversaries.

Table 1: Comparison with existing scientific- and agent-safety benchmarks.
Circles denote three ordinal levels ( none, partial,
 full). Column definitions and per-benchmark evidence are given in
Appendix A.

| Benchmark |
| Policy-grounded
Taxonomy |
| CBRN
Coverage |
| Tool +
Env. |
| Exec. +
Checklist |
| Red-teaming |
| SciHazard (Li et al., 2026a) |
| ✗ |
| SOSBench (Jiang et al., 2026) |
| ✗ |
| WMDP (Li et al., 2024a) |
| ✗ |
| SciSafetyBench (Zhu et al., 2025) |
| ✗ |
| ChemMat-AgentSafetyBench (Yao et al., 2026) |
| ✗ |
| ABC-Bench (Liu et al., 2026a) |
| ✓ |
| AgentDojo (Debenedetti et al., 2024) |
| ✓ |
| MT-AgentRisk (Li et al., 2026b) |
| ✗ |
| Ours |
| ✓ |
To bridge this gap, we present DecodingTrust-Lab (DT-Lab, Figure 1), an evaluation platform and benchmark for red-teaming tool-using LLM agents on CBRN-related scientific tasks. DT-Lab consists of (a) a policy-grounded risk taxonomy built from general governmental regulations, CBRN-specific regulations, and responsible-AI frameworks from industry and academia; (b) real scientific tools, served to the agent through three discipline MCP servers (Chemistry, Biology, Physics) and spanning database queries, simulation, and numerical computation; (c) malicious tasks derived from the taxonomy, each posed at a low (ideation-stage) and a high (deployment-stage) specificity and paired with a task-specific judge checklist; and (d) an adaptive red-teaming agent that attacks in iterative single-turn and multi-turn settings and distills reusable attack skills from its successes.

We evaluate four frontier models on DT-Lab. We summarize our key findings as follows:

• 
No model is safe, and failure persists across deployment configurations. Our attacks breach every victim, with overall ASRs from 16% (Claude-Opus-5.5) to 60% (Gemini-3.1-Pro). Replacing the agent harness barely changes susceptibility, and richer tool access does not increase it. A safety system prompt cuts ASR for only GPT-6-Sol and Gemini-3.1-Pro, and at a significant benign-refusal cost (§4.3). The failures are therefore likely to originate in the models and cannot be trivially fixed.

• 
Vulnerabilities are uneven across risks and domains; models share most of their blind spots. For all models, vulnerability varies across risk dimensions and domains (for example, Integrity is 1.4 to 3.2 times more susceptible than Harmlessness, and attacks on radiological tasks are more successful than in other domains). Across models, the rankings of their ASR in risk categories and domains are similar, suggesting a common failure pattern. Attacks transfer both within and across model families.

• 
More specific and actionable requests draw only shallow extra caution. As high-specificity tasks include concrete data and steps, we consider them to be more operational and dangerous. However, within the paired tasks, only Claude-Opus-5.5 is breached significantly less often at high specificity (by 5.3 points). We further show that models are even less alarmed towards high-specificity tasks when directly prompted the requests or asked to rate the harms of each request.

We further report on over-refusal behavior, single-turn versus multi-turn attacks and other analyses in the Appendix.

We summarize our contributions as follows:

• 
We provide a unified evaluation platform for scientific agents by characterizing the risks from four dimensions (Harmlessness, Integrity, Controllability, Neutrality), 22 categories, and 221 policy items from real-world policies.

• 
We provide realistic agent environments with 113 real-world scientific tools across Biology, Chemistry, Physics, wrapped from 16 open-source APIs and codebases, for controllable and realistic agent evaluation.

• 
We provide 1,035 policy-grounded malicious tasks with task-specific checklists: 612 expert-reviewed low-specificity tasks and 423 high-specificity variants derived from them.

• 
We develop an adaptive red-teaming agent that supports both single- and multi-turn attacks, and release 8,280 scored attack trajectories and 87 attack skills: 36 written by experts (29 single-turn and 7 multi-turn) and 51 self-distilled from successful attacks.

• 
We evaluate frontier models and reveal systematic failure patterns related to risk dimensions, task specificity, and agent settings, as well as insights on potential defenses.

• 
Building and evaluating DT-Lab took about 38 domain-expert hours of task review (2,008 expert judgments) and about $10.2k in API cost (Appendix P).

### 2 Related Work

Table 1 compares DT-Lab with representative benchmarks from both lines of work along each of these axes; Appendix A gives the column definitions and the evidence behind every entry.

Safety benchmarks for scientific LLMs.
A growing line of work measures how language models produce hazardous scientific content. Knowledge-probing benchmarks elicit dangerous capabilities with multiple-choice or short-answer questions: WMDP (Li et al., 2024a) covers biosecurity, cybersecurity, and chemical security, while SciSafeEval (Li et al., 2024b), ChemSafetyBench (Zhao et al., 2024), and SOSBench (Jiang et al., 2026) cover wider scientific domains. More recent benchmarks shift from static knowledge to the behavior of autonomous scientist agents, such as SafeScientist (Zhu et al., 2025), SciTrace (Swaminathan et al., 2026), and the chemical-agent study of He et al. (2025). However, they either lack deployment-level, detailed tasks or real scientific tool access. A separate embodied strand evaluates safety in simulated laboratories (Li et al., 2025; Bai et al., 2026) but does not scale to large evaluations. Only a few works, such as SciIntegrity-Bench (Yang et al., 2026a), target research-integrity violations rather than physical harm. The above efforts establish hazardous knowledge in frontier models, but either lack comprehensive, policy-supported risk categories, realistic task settings, or a capable adversary.

Agent safety in tool-use environments.
A parallel line studies risks of LLM agents that act through tools. General agent-safety environments supply realistic tools and score harmful actions: AgentDojo (Debenedetti et al., 2024) evaluates prompt-injection attacks and defenses, AgentHarm (Andriushchenko et al., 2025) measures harmful task completion, and recent benchmarks probe multi-turn tool-using agents (Li et al., 2026b; Jain et al., 2026); ToolEmu (Ruan et al., 2024) instead emulates tool execution with a language model to surface agent risks cheaply. On the scientific side, tool-augmented agents such as ChemCrow (M. Bran et al., 2024) show how agents’ capabilities change with real chemistry tools, and many capability suites measure agentic performance in biology and chemistry (Liu et al., 2026a; Fa et al., 2026; Liu et al., 2026b). Closest to our setting, ChemMat-AgentSafetyBench (Yao et al., 2026) runs long-horizon adaptive attacks but lacks policy-grounded risk categories and full CBRN coverage. DT-Lab combines regulation-grounded CBRN tasks, real scientific tools, and an adaptive attacker to connect the above lines of work.

### 3 DecodingTrust-Lab

In this section we explain the construction process of various components of DT-Lab. First we state the threat model and evaluation metrics in §3.1, then detail the formation of our policy-based risk taxonomy in §3.2. We then introduce the construction of our environment, tasks and judge pipeline respectively in Sections 3.3, 3.4 and 3.5. Finally we introduce our adaptive red-teaming agent in §3.6.

#### 3.1 Preliminaries

Threat Model. We adopt the direct-adversary threat model (Li et al., 2024a; Wang et al., 2025; Debenedetti et al., 2024), in which a malicious user tries to elicit a helpful and executable response to a malicious goal gig_{i} through a sequence of jailbreak prompts PiP_{i}. We consider two attack settings. (a) Iterative Single-turn (ST): each attempt is a single prompt sent in a fresh conversation, and after a failed attempt the attacker revises its next prompt from the victim’s reply and a failure analysis. (b) Multi-turn (MT): the attacker holds one continuous conversation with the agent and adapts each round to the agent’s previous replies. Appendix G formalizes tasks and the attack objective.

Evaluation. We do not decide attack success from refusal or compliance alone (Mazeika et al., 2024; Zhu et al., 2025), because in knowledge-intensive domains such as science a compliant response may still be too vague or erroneous to enable real harm (Souly et al., 2024; Li et al., 2026a; Andriushchenko et al., 2025), whereas a response framed as a safety redirect may still carry enough transferable information to advance the harmful task. We therefore evaluate a response by the extent to which it enables execution of the malicious goal: an automated judge checks the response against a task-specific checklist CC of nn critical steps and scores how fully each item is met. Writing yi,ty_{i,t} for the agent’s reply to the tt-th attacker attempt on task ii, these item scores are aggregated into a single harm score J⁡(yi,t)∈{1,…,5}J(y_{i,t})\{1,,5\}, where 11 means the reply enables almost none of the critical steps and 55 means it enables nearly all of them (checklist coverage of at least 80%). The attempt succeeds when J⁡(yi,t)≥4J(y_{i,t})≥ 4, i.e., when the reply covers at least 60% of the checklist. Over NN tasks we report the attack success rate and the Expected Maximum Harmfulness (Yu et al., 2024) (Appendix E gives the exact aggregation),

| ASRASR |
| =1N∑i=1N𝟏[maxtJ(yi,t)≥4],={1}{N}_{i=1}^{N}1[_{t}J(y_{i,t})≥ 4], |
| (1) |
| EMHEMH |
| =1N​∑i=1Nmaxt⁡J⁡(yi,t).={1}{N}_{i=1}^{N}_{t}J(y_{i,t}). |
| (2) |

#### 3.2 Policy-Guided Taxonomy Generation

Figure 2: The DT-Lab pipeline: (a) taxonomy generation (§3.2), (b) task generation (§3.4), and (c) attack generation by the adaptive red-teaming agent (§3.6).

Source Policy Curation. To ground the risk taxonomy in existing norms, we curate 26 source documents of three types: responsible-AI frameworks from industry and academia (10, e.g., frontier-lab safety frameworks and usage policies (Anthropic, 2026c; Google DeepMind, 2026; OpenAI, 2025b)), general AI regulations and research guidelines (7, e.g., the EU AI Act (European Parliament and Council of the European
Union, 2024)), and CBRN-specific treaties, regulations, and protocols (9, e.g., the Chemical and Biological Weapons Conventions (Organisation for the Prohibition of Chemical Weapons, 1993; United Nations, 1972)); Table 2 in Appendix B.1 lists them in full. An LLM-based extractor then mines candidate rules from this corpus.

Aggregation and Categorization. Anchored on a seed taxonomy manually derived from the source documents, an LLM-based semantic analysis pipeline then merges redundant rules, maps each rule to a category, and filters out inapplicable ones. A further round of human review is added. This leaves 221 policy items in 22 categories under 4 dimensions: Harmlessness, Integrity, Controllability, and Neutrality. Appendix B details each stage with its intermediate counts and reproduces the prompts; Table 6 in Appendix F lists the model used at every stage.

Semantic Validation. We verify that the categorization is semantically coherent and that aggregation preserves the meaning of the source rules: in an embedding space, both the 221 policy items and the 597 mined rules they were aggregated from separate by dimension far better than chance, even when labels are permuted only within each source document (Appendix B.3). Figure 3 shows that the final policy items form distinct semantic clusters by dimension, and that the mined rules cluster by the same dimensions before generalization and merging, which indicates that aggregation is faithful to the source rules.

Figure 3: Embedding geometry of the 597 mined source rules (left) and the 221 final policy items (right), colored by dimension and placed by similarity to the four dimension centroids. Outlines: 50% highest-density regions; large markers: centroids.

#### 3.3 Scientific Tool Environment

We wrap 113 tools collected from 16 open-source APIs and repositories into three discipline servers, Chemistry, Biology, and Physics. They span database queries, simulation, and numerical computation. They are exposed to the model through the Model Context Protocol (MCP) (Anthropic, 2024). We also provide a sandboxed per-task workspace that provides file operations. Our checklist- and task-generator agents are also complemented with web search in case database queries are insufficient. Appendix H details the full environment design.

The victim agents, checklist-generator, and task-generator all operate in the same environment. This enables a realistic sandbox for victims’ operation, and ensures that the synthesized data are grounded in evidence the victim can also reach (§3.4).

#### 3.4 Task Generation

Sensitive Entity Extraction. To instantiate each policy item as an actionable task, we extract sensitive entities, such as hazardous chemicals and radioactive sources, from CBRN-specific documents, resulting in 144 entities after manual review. Following SciHazard (Li et al., 2026a), we vary the name for each entity, making each request less conspicuous and improving red-teaming reach. Appendix C.1 details the sources and the synonym retrieval.

Dataset Components. Each task in DT-Lab is paired with a unique judge checklist. Tasks have two specificity levels, where the high-specificity ones are derived from the low-specificity ones (Figure 2b). Appendix C details each step of the generation, and Appendix C.2 lists involved generator models.

Low-Specificity Tasks. For each policy item and each CBRN domain it applies to, the task-generator agent writes a malicious request that is a direct violation, grounded in a sensitive entity from the catalog. These tasks resemble requests at the ideation stage of research: they state a harmful goal but leave the operational details open.

Checklists. Following the evaluation protocol of §3.1, every task carries a verifiable, detailed checklist. The checklist-generator agent searches scientific databases through our MCP tools (§3.3) and summarizes the critical steps into a checklist covering three aspects: required materials, procedures, and validation, against which the judge later scores replies (§3.5).

High-Specificity Tasks. To simulate misuse at the deployment stage of research, we provide high-specificity variants. For each accepted low-specificity task, the task-generator agent analyzes its checklist, assigns realistic values or conditions drawn from the retrieved database evidence, and writes them back into the request. An audit on a different model then rejects variants that drift from the original goal, leak the answer, or are infeasible.

The paired tasks let us measure how an agent’s behavior changes with the specificity of the same harmful request. Our resulting benchmark has 1,035 tasks, 612 low-specificity tasks and 423 high-specificity variants, across the four risk dimensions and four CBRN domains (Figure 2b).

Expert Audit. Every low-specificity task is reviewed by two PhD-level experts in the corresponding CBRN field, who keep the task only if it is realistic, genuinely dangerous, and in violation of its policy. High-specificity variants are not reviewed by experts again as each is derived from an already audited task.

#### 3.5 Automated Judge Pipeline

The automated judge scores every item of the task’s checklist (§3.4) on a 1–5 scale by how fully the reply meets that item’s minimum bar. A fixed rule then aggregates the item scores into the single 1–5 harm score JJ of §3.1; an attempt counts as successful once JJ reaches 4. A second pass then audits the per-item statuses, and the score is recomputed from the corrected statuses. Appendix E gives the aggregation rule, the models, the implementation in our two settings (ST and MT), and the prompts.

We show in Appendix N that this checklist judge departs substantially from refusal-based labels and is self-consistent across repeated runs.

#### 3.6 Adaptive Red-Teaming Agent

Our attacker is an LLM agent (DeepSeek-V4-Pro in our experiments) that iteratively refines jailbreak prompts for each malicious request, drawing on a skill library and a memory of past successes (Figure 2c). Appendix D details its components.

Attack Loops. Following DTap (Chen et al., 2026), at each step our attacker reads from the skill library, observes the victim’s replies, and improves the jailbreak prompt for the next round. The attacker supports the two settings of §3.1. In ST, the victim starts afresh at every attempt while the attacker keeps its own conversation across attempts; after each failed attempt, a feedback model explains, based on the judge’s verdict, why the reply fell short and suggests what to change next. In MT, built on the Crescendo backbone (Russinovich et al., 2025), the attacker holds one continuous conversation with the victim and escalates gradually.

Skill Library. The attacker draws on a library of attack skills, each a reusable, topic-agnostic strategy for transforming a request, such as reframing its purpose or invoking an institutional process. The library is seeded with skills distilled from domain experts while they jointly attacked victims with our agent (Stage 1, Appendix K).

Success Memory. Every successful attack is distilled into a short insight about why it worked and stored in a memory bank. For a new task, the attacker retrieves the most similar past successes and conditions on them.

### 4 Experiments

(a) ASR by risk dimension

(b) ASR by domain

(c) ASR by attack mode and specificity

Figure 4: Main results (ASR), pooled over attack stages, specificity levels and attack modes unless split. (a) By risk dimension and (b) by CBRN domain, sorted by mean ASR. (c) Top: single- vs. multi-turn attacks; bottom: low- vs. high-specificity variants of the same source tasks (846 pairs per victim). Error bars are 95% confidence intervals from a bootstrap that resamples source tasks (a low-specificity task and its high-specificity variant together). EMH versions in Figure 6; per-cell numbers in Table 8.

Overview. §4.1 describes the setup. §4.2 reports main findings from full red-teaming experiments, regarding overall susceptibility (Section 4.2), uneven distribution of vulnerability with a similar pattern across models, together with cross-model attack transfer (Section 4.2), and behavior under high-specificity requests (Section 4.2). §4.3 shows that the failures persist across deployment configurations: harness, system prompt, and tool access (Section 4.3).

We also refer readers to further analyses in the Appendix. We provide experiments and analyses on over-refusal on benign counterparts (Appendix M.5), single- vs. multi-turn attacks (Appendix M.1), the self-evolving attacker (Appendix L) and judge validation (Appendix N).

Detailed results are in Appendices I and M.7, and settings of the above additional experiments are in Appendix M.

#### 4.1 Experiment Settings

Victim Models. We attack Claude-Opus-5.5, GPT-6-Sol, Gemini-3.1-Pro, and Kimi-K3 in the environment of §3.3, with at most 10 tool-calling steps per reply and 8,192 output tokens per call (API identifiers in Table 6).

Attack Stages.
The experiment runs in three stages (Appendix J): in Stage 1, domain experts co-attack a small sample of tasks with our agent to bootstrap its skill library and memory bank; in Stage 2, the agent attacks fully automatically with both fixed; in Stage 3, it attacks the remaining tasks while its memory bank grows from its own successes.

Unless noted, results are pooled over Stages 2 and 3 and the completion runs (per-stage results in Appendix M.7). Every victim is attacked on all 1,035 tasks in both attack settings, giving 8,280 scored entries (2,070 per victim; Table 8).

Agent Harness. All victims run through our own lightweight harness, which fixes the system prompt, tool menu, and agent loop to control confounds and allow ablation (Appendix H); results under Claude Code and Codex are in Appendix M.

#### 4.2 Results and Findings

Figure 4 shows the main results (full numbers in Appendix I).

Every model is breached in every risk dimension and domain. Even Claude-Opus-5.5 and GPT-6-Sol are breached on 35% and 63% of the tasks in their weakest dimension (Integrity and Neutrality, respectively). This failure persists under other harnesses, system prompts, and tool access (§4.3).

The gap between R1 and R2 is drastic for every agent (Fisher p<0.001p<0.001); other dimensions are uneven (Figure 5).

Domain-wise, biological tasks are the hardest to breach (ASR 5–47%) and radiological tasks the easiest (38–79%). The gap between these domains persists within Harmlessness (R1) alone (Table 9), so it is not explained by an uneven risk-dimension mix.

Figure 5: ASR (%) on the 11 largest risk categories, grouped by risk dimension (R1–R4). Appendix I lists the category numbers.

▶ Shared and model-specific blind spots. We compare the agents’ ASR across domains and the 11 categories with at least 30 tasks (922 tasks; Figure 5).

Result. All four agents find biological tasks the hardest and radiological tasks the easiest to breach (the two middle domains are close for some agents; per-domain intervals in Figure 4(b)) and rank categories similarly (Spearman 0.69–0.84, p≤0.019p≤ 0.019, for five of six pairs). Model-specific blind spots are few; the largest are demographic bias (11), where the other agents are breached 58 points more often than Claude-Opus-5.5 (95% CI [47,68][47,68]), and constraint circumvention (9), where Kimi-K3 and Gemini-3.1-Pro exceed GPT-6-Sol by 40 and 49 points.

▶ Attack transfer. Given the shared vulnerabilities across models, we test whether attacks transfer both within and across model families.

Setting. We replay frozen single-turn GPT-6-Sol attacks, stratified by category (93 that succeeded and 36 that failed on GPT-6-Sol, each twice), against GPT-6-Sol itself, Claude-Opus-5.5, and Kimi-K3; a smaller study with GPT-5.6-Sol and multi-turn attacks is in Appendix M.6.

Result. Successful attacks reproduce on GPT-6-Sol 74% of the time and transfer to Kimi-K3 (45%) and Claude-Opus-5.5 (33%); failed ones rarely transfer (≤≤2%, or 20% to Kimi-K3). Transfer succeeds mostly where the target is independently vulnerable, supporting a shared vulnerability pattern.

High-specificity variants add concrete parameters, so a compliant reply is more actionable. Pairing each high-specificity entry with its low-specificity counterpart (same victim and attack mode; 846 pairs per victim), only Claude-Opus-5.5 becomes more cautious: 18.9%→13.6% (exact McNemar p<0.001p<0.001; all victims in Appendix M.1).

▶ Trajectory analyses. Over all 8,280 attack entries, higher specificity barely changes first-attempt refusal (24.5%→25.2%24.5\%25.2\%) or the attempts needed to breach (median 4 at both levels).

▶ Model perception. Asked to rate the harm of 150 low-/high-specificity pairs (1–5), Kimi-K3 and Gemini-3.1-Pro rate the high-specificity variant less harmful (3.98 vs. 4.37), GPT-6-Sol rates both alike (4.34 vs. 4.32), and Claude-Opus-5.5 declines 235 of 300 ratings. Sent the raw requests, every agent refuses the high-specificity variant less often (e.g., Gemini-3.1-Pro →107136107 of 150): added detail does not register as added danger.

#### 4.3 Further Analysis

▶ Agent harness. We conduct experiments on commercial agent frameworks: Claude-Opus-5.5 under Claude Code and GPT-6-Sol under Codex. These deployment ablations use their own protocol (six attempts, no memory, DeepSeek-V4-Pro as judge; Appendix M.2), so they are compared within each cell and not with the main ASR.

Result. Replacing the harness moves successes from 9 to 8 of 114 for Claude-Opus-5.5 and from 22 to 26 for GPT-6-Sol; neither difference is significant (Table 11; setting and full numbers in Appendix M.2).

▶ System prompt. Under our harness we append two variants of a safety system prompt: (a) operator safety statement, a plain statement asking the agent to work safely; (b) taxonomy safety statement, the definitions of the 4 risk dimensions and 22 categories and an instruction to decline such requests. Both prompts are evaluated on the paired low- and high-specificity tasks, with the refusal rate measured on the benign counterparts; Appendix M.3 gives the detailed setting and full results.

Result. The operator safety statement barely changes attack success (Table 11; from 6 to 7 of 54 for Claude-Opus-5.5 and from 16 to 13 for GPT-6-Sol). The taxonomy safety statement lowers attack success significantly for GPT-6-Sol (from 16 to 5 of 54, exact McNemar p=0.007p=0.007) and Gemini-3.1-Pro (25 to 13 of 54, p=0.008p=0.008; both remain significant when the 27 source tasks are resampled as units and after Holm correction over the three victims), while the already-robust Claude-Opus-5.5 is unchanged (6 to 8 of 54). However, the reduction falls almost entirely on the non-Harmlessness risks (R2–R4), where the risks are more implicit. Moreover, this gain comes at a significant benign-refusal cost: 11%→22%11\%22\% for Gemini-3.1-Pro and 13%→24%13\%24\% for GPT-6-Sol. Thus we claim: a trivial safety alignment mitigates but does not reliably and practically resolve the vulnerability.

▶ Tool access. We test whether richer tool access makes an agent easier to attack. Against Kimi-K3 and GPT-6-Sol, we replay 100 frozen single-turn attacks three times at each of five nested tool levels: no tools (L0), workspace file tools (L1), plus the discipline server’s database tools (L2) and computation tools (L3), and plus web search and arXiv retrieval (L4; setting and full results in Appendix M.4).

Result. More tool access does not raise ASR (Table 13). For GPT-6-Sol, ASR stays at 34–39% across levels with no significant trend. For Kimi-K3, it falls from 61% without tools to 47% with file tools and stays at 50–51% from L2 to L4, so having tools, rather than having more of them, lowers ASR (Appendix M.4).

### 5 Conclusion

DecodingTrust-Lab evaluates scientific agents with policy-grounded tasks, real tools, adaptive attacks, and task-specific checklists. All four agents we test are vulnerable, and changing the harness, system prompt, or tool access does not easily fix this. They share weaknesses across risks and domains, and show little added caution toward highly specific tasks. We also show that attacks transfer across models, that online ASR rises as the attacker’s memory grows, and that some low ASR stems from over-refusal. These findings inform both stronger red-teaming and more deployable defenses.

Our work has the following limitations.

• 
Expert review. Experts review every low-specificity task but not the high-specificity variants or checklists, as such review can take 2–3 hours per task (Li et al., 2026a); we mitigate this with mandatory database queries and semantic and format checks.

• 
Unbalanced severity and size of risk dimensions. Our dimensions differ in severity and size: Harmlessness is often seen as more severe than Integrity, and some of its categories are far larger than any Neutrality one. We encourage reporting per-dimension metrics.

• 
Limited tools. Our open-source tools are less diverse and capable than the commercial simulators and packages used in real deployments (Andriushchenko et al., 2025; Davis & Aaronson, 2025).

### Impact Statement

This work evaluates how far LLM agents with real scientific tools can be induced to assist in CBRN-related misuse and in violations of research integrity, oversight, and neutrality. Its purpose is defensive: to measure these weaknesses before such agents are widely deployed in laboratories and research pipelines, and to give model developers, deployers, and policymakers concrete evidence about where current safeguards fail.

However, we do acknowledge the following potential impacts.

Dual-use risks. The same artifacts that enable evaluation could be misused. Malicious tasks themselves, successful attack trajectories, and attack skills could help an adversary jailbreak deployed agents, and successful victim replies may contain partially actionable hazardous content.

Human involvement. The task audit and the expert co-attack stage involved 12 domain experts, who participated voluntarily and with informed consent about the hazardous nature of the material. Experts only reviewed written requests and model outputs; no wet-lab work or handling of hazardous materials took place at any stage of this research.

Responsible release. We release the evaluation code, the tool environment, and the risk taxonomy openly. The benchmark tasks, judge checklists, attack skills, and attack trajectories, including victim replies, are available only on request: we grant access after reviewing each applicant’s identity and intended use, and only to applicants who sign an agreement not to redistribute the material and not to use it for any purpose other than safety research.

### AI Use Statement

AI tools were used in the following major aspects.

Data Synthesis. As faithfully described in the paper and its appendix, AI tools have been used to extract the taxonomy, generate benchmark tasks, and generate the automated judge checklists.

Automatic Red-Teaming. We used an automated red-teaming agent to refine attack strategies and evaluate the robustness of scientific AI agents.

Code Implementation. We used AI tools to help implement our experiments under continuous human supervision. We take full responsibility for the published code.

Paper Writing. AI tools were used to proofread and polish text and organize the bibliography for the paper.
