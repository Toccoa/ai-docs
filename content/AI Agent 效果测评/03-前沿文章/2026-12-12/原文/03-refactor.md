# 原文存档｜How AI Agents Refactor, and How We Perceive It

> 来源：arXiv:2612.17282v1（cs.SE）　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.17282
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Artificial intelligence (AI) coding agents are rapidly gaining traction and are increasingly employed across a wide range of software engineering tasks. As AI-assisted refactoring tools become more integrated into development workflows, there remains a limited understanding of how developers articulate their refactoring needs when interacting with these agents in GitHub pull requests (PRs), as well as how AI agents process and respond to such refactoring-related PRs.
Aims. To address this gap, our objective is to understand the practice of refactoring in human and AI agent PRs, from what (documentation), why (intent), how (refactoring operation), and finally impact (review effort).
Method. This paper investigates PRs created by human developers and five widely-used AI agents, including OpenAI Codex, Devin, GitHub Copilot, Cursor, and Claude Code, analyzing 11,345 refactoring-related PRs derived from the AIDev dataset. Our method involves text mining GitHub PRs for refactoring-related changes and examining developers’ and agents’ refactoring practices.
Results. Our main findings indicate that (1) agents document their changes more extensively (4.39 vs. 2.65 distinct patterns per PR) but mostly with generic change verbs, whereas both groups rarely name refactoring explicitly (9.7% vs. 8.5%) and the vocabulary breadth is similar at equal sample size, (2) AI agent PR documentation mentions quality attributes far more often than human PR documentation, (3) the detected refactoring operations reveal language-dependent differences between agent and human PRs, which highlight variations in the volume and composition of detected refactoring operations rather than distinct refactoring strategies or intentions, and (4) agent PRs involve fewer interactions, and when they are reviewed, the reviews also arrive sooner: Reviewer_Responsiveness differs significantly (
p
Holm
<
p_{\text{Holm}}<0.001
), with a medium effect size (
δ
=
−
\delta=-0.463
; median 0.64 vs. 10.40 hours, for the agent and human PRs with at least one review). This indicator measures how long a PR waits for a review, not how much time reviewers spend on it.
Conclusions. Our results deepen our understanding of current agentic refactoring practices and provide insights to streamline the code review process, serving as a foundation for best practices and coding standards.
Keywords:
refactoring agents software quality
1 Introduction
Refactoring has evolved from the act of improving the internal structure of the code without altering its external behavior Fowler et al. (1999), into becoming the backbone of reducing technical debt, and sustaining software quality Arcelli Fontana et al. (2016). Despite its widespread adoption, there is no consensus on how and why developers refactor their code Silva et al. (2016), potentially leading to misused refactoring to push error-prone code Khomh et al. (2012), or to a divergence between refactored code and the intended software design, also known as architectural erosion Terra et al. (2012). Therefore, researchers have been proposing solutions to automate refactoring by identifying refactoring opportunities in the source code, and recommending the appropriate changes that attempt to find the trade-off between various, and often conflicting, structural and semantic metrics Tsantalis et al. (2008).
With the rise of AI coding agents, recent empirical studies have begun to shed light on agentic refactoring. Refactoring provides a particularly informative setting for studying agent contributions because its intended purpose is to improve internal code structure without changing observable behavior. For example, Oueslati et al.introduced RefAgent, a multi-agent LLM-based framework for end-to-end software refactoring Oueslati et al. (2026). Horikawa et al.analyzed the types of refactoring activities performed and their impact on code quality metrics Horikawa et al. (2025). However, these studies focus on code as the primary artifact, leaving a gap in understanding the socio-technical aspects of human-AI collaboration. Therefore, evaluating a refactoring PR requires understanding not only what changed, but also why the restructuring was undertaken. This makes refactoring a useful lens for examining documentation, stated intent, detected operations, and review processes together. We consequently scope our conclusions to the analyzed refactoring-related PRs rather than to agent PRs generally. Although developers can assess the performance of generated code from a functional perspective Feng et al. (2023), little is known about how AI agents refactor code when tasked to do so. Given the subjective nature of refactoring, in which multiple equivalent solutions may exist for a given input, it is essential to examine how AI agents select among refactoring solutions based on implicit reasoning, priorities, and strategies. Analyzing their refactoring decisions reveals key differences from human developers, and understanding these differences can inform more effective use of AI agents in practice. To bridge this gap, our work complements these studies by examining both the code and the collaborative workflow. Therefore, the objective of this study is as follows.

Figure 1: Example of an agent PR about refactoring [44].
Main Objective. The objective of this study is to compare and contrast documentation patterns (RQ1), stated refactoring intent (RQ2), detected refactoring operations (RQ3), and review-process indicators (RQ4) between human and AI-agent refactoring-related GitHub pull requests (PRs).
To achieve this, we need to study their actual practice. Figure 1 illustrates a PR created by an AI coding agent, Devin, that refactors the transformVariablesForStyleDictionary function. Devin provided an updated version of the code, clearly stating that the refactoring was aimed at reducing its “cognitive complexity”. This purpose is also reflected in the title of the PR. From this instance, it is evident that the AI agent targets “complexity” as a quality attribute in its code refactoring process, with the model confirming its quality improvements by reducing complexity from 19 to 15. In addition, Devin reports four main components in the PR description: summary, changes made, verification, and testing. These elements are appropriately documented to indicate the motivation of the proposed refactoring changes. Two human developers eventually approved the AI agent’s proposed changes and integrated them into the codebase. We drive our study using the following research questions (RQs):
RQ1. (Documentation Pattern) How do the refactoring documentation patterns of AI coding agents differ from those of humans in terms of density, diversity, and focus? Effective collaboration relies on clear communication. The PRs description explains the purpose, scope, and reasoning behind changes. To evaluate AI-generated refactoring, we need to understand how agents communicate and how their communication differs from human documentation. By analyzing linguistic patterns, we can determine how AI agents discuss refactoring. This helps reveal the core priorities in agentic refactoring.
RQ2. (Intent) What quality attributes do AI coding agents and humans consider when describing refactoring? Moving from the “what” to the “why”, this RQ examines the semantic content of RQ1’s documentation. Refactoring aims to improve quality attributes. By identifying which attributes AI agents and humans focus on, we can infer their priorities and decision frameworks. This extends RQ1 by investigating what AI agents prioritize when discussing refactoring, as understanding the why helps identify the main drivers of the changes and enables developers to verify whether they align with the actual code changes in practice.
RQ3 (Refactoring Operation) How do refactoring operations of AI coding agents differ from those of humans? Although understanding documentation patterns (RQ1) and intents (RQ2) is crucial, these analyses describe the symptoms and outcomes of refactoring. To understand the differences between agentic and human contributions, we need to investigate the code changes themselves. This requires a granular analysis of the specific refactoring operations performed, which constitute the main units of change in a refactoring-related PR.
RQ4 (Review Effort) How do agentic refactoring reviews compare to humans’ refactoring reviews in terms of code review efforts? The impact of review efforts reflects the effectiveness of collaboration during PRs. Findings from previous research questions lead to the key question: what is the practical consequence of these differences? Prior studies on industry and open-source projects found that reviewing code changes related to refactoring tend to require more intensive review and take significantly longer to approve than other types of changes AlOmar et al. (2021a); AlOmar et al. (2022a). We ask if this pattern holds for AI coding agents by exploring whether agentic refactoring exhibits similar review dynamics.
To answer these research questions, we first extracted a set of 11,345 refactoring-related PRs from previous work Li et al. (2026). Then, we detected refactoring and compared the set in human and agent PRs in terms of time to close, description length, commits, changed files, additions, deletions, code churn, review iterations, total comments, and reviewer responsiveness. Our qualitative analysis indicates that AI agent PR documentation mentions quality attributes far more often than human PR documentation. Furthermore, our quantitative analysis indicates that the detected refactoring operations reveal language-dependent differences between agent and human PRs. Moreover, while agents’ PRs are resolved significantly faster and lead to fewer comments, this speed reflects less visible review rather than more efficient review. Our findings have important implications for practitioners and researchers in establishing review protocols that require agents to explicitly annotate the “why” behind structural changes to prevent inadvertent reversion of safety improvements. They also have implications for tool builders, who can embed intent-aware explanation layers directly into the PR interface to verify the correctness of agentic refactorings.
The main contributions of this paper are:
•	• A pipeline of refactoring-related agent PRs. Building on the AIDev dataset Li et al. (2026), we classify each PR by the authors of all its commits, and apply RefactoringMiner Tsantalis et al. (2020).

•	• An empirical comparison of human and AI-agent refactoring PRs. We compare documentation patterns (RQ1), stated refactoring intent (RQ2), detected refactoring operations (RQ3), and review effort indicators (RQ4) between the two groups.

•	• Interactive web portal. We release the GitHub commit-history collection and analysis scripts along with a companion web portal  (2026) that streamlines browsing the refactoring-related PRs and exploring our empirical results across RQ1–RQ4, enabling researchers and practitioners to inspect the findings and rebuild or extend the dataset.

The remainder of this paper is organized as follows: Section 2 reviews existing studies related to LLM-based and agentic approaches to refactoring. Section 3 outlines our empirical setup. Section 4 discusses our findings, while the research implications are discussed in Section 5. Section 6 captures threats to the validity of our work before concluding with Section 7.
2 Related Work
2.1 LLM-based and agentic approaches to refactoring
This subsection discusses the literature that utilizes LLMs or AI agents for software refactoring. LLM-based refactoring support covers approaches that use LLMs, including direct prompting, interactive assistance, or LLM-driven workflows. Agentic refactoring support refers to AI agents that autonomously or iteratively perform refactoring-related tasks.
White et al.White et al. (2024) presented prompt design techniques for software engineering using patterns to solve common problems when using LLMs. Their study provides a catalog of software engineering patterns that classifies them by the types of problems they solve. Additionally, the authors explored several prompt patterns developed to improve code quality, refactoring, requirements elicitation, and software design. Depalma et al.DePalma et al. (2024) investigated ChatGPT’s ability to refactor Java code. The study examined whether ChatGPT can reliably refactor the code, preserve its original behavior, and generate accurate documentation. AlOmar et al.AlOmar et al. (2024) explored how developers interact with ChatGPT when requesting code refactoring assistance. Their findings contribute to a better understanding of AI-assisted code refactoring and prompt engineering, ultimately improving AI-driven software development practices.
Pomian et al.Pomian et al. (2024) presented EM-Assist, an IntelliJ IDEA plugin that leverages LLMs to provide automated Extract Method refactoring suggestions, which is widely used to break down long, complex methods into smaller, more manageable units. In another study, Dilhara et al.Dilhara et al. (2024) discussed the best practices for harnessing LLMs to generate code variants, and implemented these practices in a tool called pycraft. Their results reveal that pycraft identified correct variations with an F-measure of 96.6%. Shirafuji et al.Shirafuji et al. (2023) investigated the application of LLMs in automated code refactoring. The authors proposed a method utilizing few-shot prompting, where the LLM is provided with selected refactoring examples to enhance its code transformation capabilities. Gao et al.Gao et al. (2025) introduced UTRefactor, a novel framework that leverages LLMs and domain-specific language-based refactoring approach to automatically refactor unit tests in Java projects. Zhang et al.Zhang et al. (2024b) addressed the challenge of refactoring non-idiomatic Python code into idiomatic Pythonic code using a hybrid approach that combines rule-based methods and LLMs. The authors identified three major issues in previous refactoring methods: code misses, incorrect detections, and incorrect refactorings. Liu et al.Liu et al. (2025) investigated the capabilities of LLMs in automated software refactoring. The study determined how effectively LLMs can identify refactoring opportunities and recommend refactoring solutions compared to human experts.
Table 1: Related work on LLM-driven refactoring.
Study Year Prompt Techniques LLMs Language Gehring Gehring (2023) 2023 Zero-shot, Chain-of-thought StarChat, GPT-3.5 Java, Python, JavaScript, COBOL White et al.White et al. (2024) 2023 One-shot, Few-shot, Chain-of-thought, Output constraints, Context-specific GPT-3.5-turbo, GPT-4 Python Shirafuji et al.Shirafuji et al. (2023) 2023 Zero-shot, One-shot, Few-shot GPT-3.5 Python Depalma et al.DePalma et al. (2024) 2024 Zero-shot GPT-3.5 Java AlOmar et al.AlOmar et al. (2024) 2024 Zero-shot, One-shot, Few-shot GPT Python, Java, JavaScript, C++, C#, TypeScript, Go, Ruby Pomian et al.Pomian et al. (2024) 2024 Few-shot, Iterative, Ranking mechanism GPT-3.5, GPT-4, PaLM Java, Kotlin Dilhara et al.Dilhara et al. (2024) 2024 Few-shot, Iterative, Chain-of-thought GPT-3.5, GPT-4, PaLM Python Gao et al.Gao et al. (2025) 2024 Chain-of-thought Llama, GPT-4o Java Zhang et al.Zhang et al. (2024b) 2024 Structured, Three step prompting ARIs, RIdiom, Prompt-LLM Python Choi et al.Choi et al. (2024) 2024 One-shot, Few-shot, Chain-of-thought, Output constraints, Context-specific GPT-3.5-turbo Java Wu et al.Wu et al. (2024) 2024 One-shot, Context-specific GPT-3.5-turbo, GPT-4-turbo, LLAMA3-70B, CodeLlama-34B Java Ishizue et al.Ishizue et al. (2024) 2024 One-shot, Output constraints, Context-specific GPT-3.5-turbo, GPT-4 Python Gautam et al.Gautam et al. (2024) 2024 Few-shot, Output constraints, Context-specific GPT-4-turbo, claude-3.5-sonnet Python Cui et al.Cui et al. (2024) 2024 Few-shot, Output constraints, Context-specific Llama, DeepSeek, GPT-4, GPT-3.5 Java Gao et al.Gao et al. (2024) 2024 Few-shot, Output constraints, Context-specific GPT-2, GPT, CodeGEN, PolyCoder, CodeT5 Java, Python Zhang et al.Zhang et al. (2024a) 2024 Few-shot, Chain-of-thought GitHub Copilot Python Wang et al.Wang et al. (2025) 2025 Few-shot, Chain-of-thought, Output constraints, Context-specific GPT-4 Java Liu et al.Liu et al. (2025) 2025 Output constraints, Context-specific GPT-4, Gemini Java Dong et al.Dong et al. (2025) 2025 Zero-shot, One-shot, Few-shot GPT Java Xu et al.Xu et al. (2025) 2025 Chain-of-thought, Output constraints, Context-specific GPT-4o-mini Java Oueslati et al.Oueslati et al. (2026) 2025 Context-specific GPT-4o, StarCoder2, DeepseekCoder Java Chen et al.Bellur et al. (2025) 2025 Few-shot, Ranking mechanism GPT-4o Java
More recently, Oueslati et al.Oueslati et al. (2026) introduced RefAgent, a multi-agent LLM-based framework for end-to-end refactoring. The authors evaluated RefAgent on eight open-source Java projects, comparing its effectiveness against three techniques: a single-agent approach, a search-based refactoring tool, and historical developer refactorings. Their results show that RefAgent achieves a median unit-test pass rate of 90%, reduces code smells by 52.5%, and improves key quality attributes by 8.6%. Horikawa et al.Horikawa et al. (2025) presented an empirical study in open-source Java projects to examine how often refactoring occurs, the types involved, the purpose (as defined by Kim et al.Kim et al. (2014)), and its effect on quality. Their main findings reveal that agentic refactoring yields small but statistically significant improvements in structural metrics. Ottenhof et al.Ottenhof et al. (2026) identified refactorings and detected code smells before and after refactoring commits. Their results show that agentic refactorings are dominated by annotation changes, in contrast to the structural improvements typical of developers.
Table 1 summarizes the recent literature on LLM-driven refactoring. While prior work has extensively studied how developers manually refactor code in IDE environments Murphy-Hill and Black (2008) and how they prompt LLMs for refactoring assistance AlOmar et al. (2024); AlOmar et al. (2025), our work is the first to analyze the socio-technical aspects of agentic refactoring, by examining not only the code changes, but also the documentation practices, for both developers and agents, and human review dynamics of agentic code changes.
2.2 Closely related AIDev studies
Table 2: Comparison with closely related AIDev studies.
Study Year Refactoring? Textual pattern Intent Operation Review process Quality outcomes Human vs Agent Pham & Ghaleb Pham and Ghaleb (2026) 2026 ✗ ✗ ✗ ✗ ✗ ✗ ✓ Minh et al.Minh et al. (2026) 2026 ✗ ✗ ✗ ✗ ✓ ✗ ✗ Nachuma & Zibran Nachuma and Zibran (2026) 2026 ✗ ✗ ✗ ✗ ✓ ✗ ✗ Ottenhof et al.Ottenhof et al. (2026) 2026 ✓ ✗ ✗ ✓b ✗ ✓ ✓ Horikawa et al.Horikawa et al. (2026) 2026 ✗ ✗ ✗ ✗ ✗ ✓ ✗ Horikawa et al.Horikawa et al. (2025) 2026 ✓ ✗ ✓a ✓b ✗ ✓ ✗ This work ✓ ✓ ✓ ✓ ✓ ✗ ✓ Note: ✓ indicates a dedicated analysis of the dimension; ✗ indicates no dedicated analysis. “Refactoring?” indicates a refactoring-focused analysis, and “Human vs Agent” indicates a direct comparison using human and agent data. a Restricted to categories adapted from Kim et al. Kim et al. (2014). b Restricted to Java. This work analyzes operations across seven languages supported by RefactoringMiner.
While the above-mentioned studies evaluate LLM-driven support for refactoring, recent AIDev-based studies examine changes produced by coding agents from multiple dimensions. We summarize the scope of closely related AIDev studies in Table 2. Although these studies overlap with individual dimensions of our investigation, they differ in their analytical populations, units of analysis, and operationalizations.
Ottenhof et al.Ottenhof et al. (2026) compared agent and human developer Java refactoring operations and code-smell changes, finding that agent operations are concentrated in annotation-related changes. Horikawa et al.Horikawa et al. (2025) studied refactoring prevalence, purposes, operations, and quality effects, identifying maintainability and readability as the main stated purposes. These two studies restricted their refactoring operation analysis to Java. In contrast, our work analyzes operations across seven languages supported by RefactoringMiner: Java, Kotlin, Python, TypeScript, JavaScript, C, and C++. In another study, Horikawa et al.Horikawa et al. (2026) focused on readability, showing that readability-oriented agent commits do not necessarily improve structural-quality metrics. Pham and Ghaleb Pham and Ghaleb (2026) compared agent and human PRs across task types, reporting stronger agent commit-level alignment but weaker PR-level description-to-commit alignment. Their work evaluates communication alignment, whereas our study characterizes how refactoring is documented in PRs. Minh et al.Minh et al. (2026) predicted high review-interaction volume in agent-authored PRs and examined post-feedback abandonment. Nachuma and Zibran Nachuma and Zibran (2026) analyzed collaboration signals associated with agent-PR integration, including review presence, decision latency, and coordination stability. Although the focus is not on refactoring, both examine agent PRs across task types without a human PR comparison group. Our study extends this evidence by directly comparing agent and human refactoring PRs using defined review-process indicators.
Research Gap and Motivation. To summarize, the use of LLMs and agents for code refactoring has been recently explored (see Tables 1 and 2). Although recent studies have examined the effectiveness of LLMs and AI agents in recommending and suggesting refactoring and agent-authored pull requests from several perspectives, a gap remains in understanding refactoring decisions and how AI agents differ from humans. Our study examines the entire collaborative workflow, including the what, why, how, and impact. Furthermore, rather than focusing solely on the effect of agentic refactoring on static code quality metrics, we assess its influence on the human team, specifically review effort and technical workload.
3 Study Design

Figure 2: Overview of our experiment design.
We design our empirical study, which consists of three main steps, based on the guidelines proposed by Runeson and Höst Runeson and Höst (2009), as illustrated in Figure 2.
3.1 Source Dataset
In this study, to identify and analyze agentic contributions in high-quality software environments, we use a list of projects employing agents from the AIDev dataset validated in a previous study Li et al. (2026). This dataset reflects the activities of five coding agents in the real-world (i.e., OpenAI Codex, Devin, GitHub Copilot, Cursor, and Claude Code) and is the first and only large-scale dataset that captures agentic PRs at the time of the study. It includes 939,409 PRs (i.e., 932,791 agent + 6,618 human PRs) from 116,213 GitHub repositories and involves 74,353 developers. We used the complete dataset for our study between December 2024 and July 2025, as the data were originally collected during that time period.
3.2 Data Preprocessing
We access the AIDev dataset through its official Hugging Face repository11 1 Last accessed on November 10, 2026: https://huggingface.co/datasets/hao-li/AIDev. The dataset contains agent PRs and human PRs Li et al. (2026). We adopt the source dataset’s classification of human-authored PRs (which we refer to as human PRs for short) and agent-authored PRs (which we refer to as agent PRs for short) to construct the comparison groups. As we analyze these two sets, we observe the following: (1) primary authorship does not imply exclusive participation. An agent PR may include human prompting, coauthor credit, review, or merging. We therefore distinguish primary authorship from other forms of participation. (2) Bot accounts are not necessarily AI agents. Translation, dependency updates, and CI automation must be distinguished from identified coding agents. (3) Human dataset labels do not rule out AI assistance. We found human-labeled PRs with automation authorship or with explicitly AI-generated descriptions. (4) Incomplete evidence cannot establish the purity of agentic or human PRs. Missing authors or unavailable commits should be flagged as unresolved or unclassified rather than treated as confirmed human or agent authorship. Therefore, to ensure high confidence, we restrict our dataset to the following definition:
3.2.1 Agent-opened, agent-primary-authored PRs
A PR opened by an identified AI agent account for which every PR-contributed commit observable at the collection snapshot is attributed to that same agent as its primary author. To identify this set, we follow these steps:
•	• Separate primary author, committer, and coauthor roles.

•	• Verify the opener’s coding-agent identity. A [bot] username or GitHub Bot account type alone does not establish that an account is an AI agent.

•	• Check every PR-contributed commit. Each commit must have the same identified agent as its primary author, using verified identity mappings rather than display-name similarity alone.

•	• Exclude PRs containing a contributed commit primarily authored by a human, another agent, or non-AI automation.

•	• Treat every commit in GitHub’s commit list for a PR as a PR contribution, including merge commits on the PR branch. A merge commit authored by anyone other than the opening agent removes the PR from the Agent cohort. Commits inherited from the target branch are not counted because GitHub’s PR commit list excludes commits already reachable from the target branch. Merge commits (more than one parent, identified by parent count, not by commit message) and root commits are excluded only from the RefactoringMiner tool Tsantalis et al. (2020) measurement set to avoid duplicate changes, similar to Horikawa et al.Horikawa et al. (2025).

•	• Treat missing or unresolved authorship evidence as unverifiable/unclassified.

3.2.2 Dataset-classified human PRs
A PR assigned to the human category by the source AIDev dataset. Since the source category does not establish the absence of AI production assistance, we record any detected AI assistance, automation, or mixed authorship as separate audit flags, and keep human-only primary authorship.
The same PR can be listed more than once in the source dataset. In the PR table (939,409 records, each with a unique record ID), 56 repository and PR-number pairs occur twice under different record IDs, with different labels (34 hybrid/human, 17 agent/human, 5 human/unclassified). We handle them as follows:
•	• All records of the same repository + PR number are treated as one PR, so no PR is counted twice.

•	• A PR whose records disagree on its authorship and where at least one record identifies an AI agent among its contributions cannot be considered human-authored. A PR whose records disagree on its authorship and where at least one record identifies an AI agent among its contributions cannot be considered human-authored. Six such PRs initially reached the candidate human refactoring set, but then our review excluded them when constructing the final set.

•	• The analysis scripts verify that each PR appears exactly once, by record ID and by repository and PR number, and stop if they find a duplicate with conflicting labels.

The final populations contain every repository and PR number exactly once.
An overview of the project’s statistics is provided in Table 3. Of 939,409 PRs, 6.1% are ‘Agent’ and 0.7% are ‘Human’. 59.9% are ‘Hybrid’ (human and agent contributions), and 33.3% are ‘Unclassified’ because the authorship classifier could not decide whether a PR is Agent, Human, or Hybrid, as the evidence it needs is missing or incomplete. For instance, the commits could not be fetched (the repository or PR was deleted, moved or made private) or the commit authors cannot be linked to a GitHub account, so it is unclear who wrote them. Table 4 shows that 6,618 Human PRs come from 818 repositories. TypeScript and Python make up 57.9% of the PRs. Table 5 illustrates that 57,452 Agent PRs come from 16,248 repositories; TypeScript and Python make up 45.7% of the PRs. “(unknown)” means the dataset has no repository language for the PR. The following subsections detail the activities involved in our data mining and analysis.

Group PRs Merged Unmerged Repositories Agent 57,452 33,322 24,130 16,248 Human 6,618 5,207 1,411 818 Hybrid (human + agent) 562,842 488,626 74,216 74,790 Unclassified 312,497 270,655 41,842 34,220 Total 939,409 797,810 141,599 116,213
Table 3: Dataset overview.

Language PRs % of Human Merged Unmerged % Merged Repositories TypeScript 2,408 36.4% 1,934 474 80.3% 221 Python 1,423 21.5% 1,076 347 75.6% 164 C# 554 8.4% 473 81 85.4% 77 Rust 439 6.6% 349 90 79.5% 47 Go 345 5.2% 254 91 73.6% 70 Ruby 264 4.0% 202 62 76.5% 9 JavaScript 230 3.5% 174 56 75.7% 33 All other languages 955 14.4% 745 210 78.0% 197 Total 6,618 100% 5,207 1,411 78.7% 818
Table 4: Human PRs by programming language.

Language PRs % of Agent Merged Unmerged % Merged Repositories TypeScript 16,567 28.8% 10,307 6,260 62.2% 3,250 Python 9,731 16.9% 6,024 3,707 61.9% 2,528 JavaScript 5,784 10.1% 3,627 2,157 62.7% 1,824 (unknown)a 3,795 6.6% 935 2,860 24.6% 2,048 C# 3,263 5.7% 1,813 1,450 55.6% 842 HTML 3,071 5.3% 1,939 1,132 63.1% 989 Go 2,083 3.6% 1,064 1,019 51.1% 650 Java 1,516 2.6% 722 794 47.6% 524 Rust 1,401 2.4% 840 561 60.0% 364 C++ 1,349 2.3% 772 577 57.2% 344 All other languages 8,892 15.5% 5,279 3,613 59.4% 2,885 Total 57,452 100% 33,322 24,130 58.0% 16,248
Table 5: Agent PRs by programming language.
3.3 Refactoring Detection
To identify refactoring in each PR, we use RefactoringMiner 3.1.622 2 https://github.com/tsantalis/RefactoringMiner/releases/tag/3.1.6, which supports the detection of 107 unique refactoring types with high detection accuracy, achieving an overall F1-score of 99.5% Alikhanifard and Tsantalis (2025). Additionally, it is well-suited for automated studies, as it can be operated via its external API and detects refactoring at the PR level. Since the tool supports seven languages (i.e., Java, Kotlin, Python, TypeScript, JavaScript, C, and C++) at the time of the experiment, we consider PRs with commits associated with these files. We analyze PRs in which RefactoringMiner detected at least one refactoring. This results in 10,207 PRs (containing 16,708 refactoring commits, and 126,961 refactoring types) for agents and 1,141 PRs (containing 3,273 refactoring commits and 50,122 refactoring types) for humans. This includes PRs for which RefactoringMiner completed or completed partially. Partial refers to the tool analyzing some of the PR’s commits but failing on others, so the PR counts as analyzed using only the commits that succeeded. We exclude detection errors due to an unavailable URL for both human and agent PRs.
3.4 Data Analysis
3.4.1 Refactoring documentation patterns and intent extraction
Since our study centers on refactorings, our analysis is limited to PRs in which refactorings were discussed during human-AI agent conversations. We initially extracted all conversations from the source dataset. To confirm that the PRs concern refactoring and to minimize false positives, we concentrated on PRs containing refactorings as detected by the RefactoringMiner tool Tsantalis et al. (2020). Based on the metadata, we collected textual patterns and intents related to refactoring from PR titles and descriptions. For each PR, we use the title and description from the AIDev dataset; empty fields were retrieved from GitHub where available (i.e., 3 PR descriptions). 203 human PRs (13.8%) and 10 agent PRs have no description and are matched on their title only. Our goal is to analyze the documentation (i.e., RQ1 and RQ2), and when applicable, combine that analysis with insights from the source code (i.e., RQ3).
Before the main experiment, a pilot study is performed to remove false positives and ensure that the authors agree on refactoring documentation patterns (i.e., a keyword or phrase). To do so, two authors independently manually reviewed 694 PRs. This quantity roughly equates to a sample size with a confidence level of 95% and a margin of error of 5. After that, the authors met and discussed. The annotator has experience annotating refactoring documentation AlOmar et al. (2019); AlOmar et al. (2021b). In total, we excluded 329 false positives. We noticed that some false positives occur with PRs that have the keyword ‘refactor*’ in the description only. For instance, in PR #3582 [49], there is a checklist for reviewers to highlight the type of code changes. Although refactoring is one of the options, this activity has not been checked, and instead, a ‘New Feature’ option has been selected. Additionally, PR descriptions, particularly those generated by agents, contain text that does not describe the change itself. For example, we consider a human-listed PR AI-involved if an AI agent is the primary author of a commit, a commit carries an AI co-author trailer, or the PR title, description, or a commit message explicitly attributes the code or the description to an AI tool (e.g., “Generated with Claude Code”, agent session links, or AI-generated summaries such as “Summary by CodeRabbit”). A manual check of 30 randomly selected exclusions confirmed explicit AI attribution. Before matching, we removed (i) the tips footer that GitHub Copilot appends to its PRs, (ii) issue-closing references (e.g., “Fixes #123”), and (iii) Markdown headings and checklist or status lines (e.g., “## Changes made”, “- [x] Tests pass”), which reflect description templates rather than the change. The same rules were applied to human and agent PRs. Upon discussion, we decided to exclude these instances from the pool. The Kappa for this process was 0.97. Regarding refactoring documentation patterns, because developers describe refactoring-related problems in different ways, an entirely automated analysis of PR metadata is not practical. Consequently, we followed a three-step process grounded in previous literature AlOmar et al. (2019); Di et al. (2018); Ratzinger et al. (2008); AlOmar et al. (2021b); AlOmar et al. (2022b). First, we gathered refactoring documentation patterns (i.e., Self-Affirmed Refactoring (SAR)) reported across empirical studies on refactoring practices Di et al. (2018); AlOmar et al. (2019) to identify refactoring documentation patterns in PRs written by humans and AI agents. Second, we quantified the frequency of these terms across our dataset of 11,345 agentic PRs and human PRs, computing occurrence counts across three distinct PR sections: title, description, and title combined with description, to capture the breadth and density of documentation coverage. Third, we conducted a manual analysis of the terms. The manual analysis involves reviewing PR titles and descriptions to identify how refactoring is documented in practice. The analysis is performed across PRs authored by both human developers and AI agents, enabling us to compare similarities and differences in the refactoring documentation patterns. To avoid redundancy, we consider only one phrase when we encounter different forms of patterns with the same meaning. For example, if we find patterns such as “improving the code”, “code improvement”, and “improve code”, we add only one of these similar phrases to the list of patterns. Moreover, a pattern matches where a word starts with it (e.g., renam* matches rename, renamed, renaming); quality attributes and code smells match as whole words, with word stems for adjective forms (e.g., readable). This approach helps us maintain a list of the most meaningful and unique patterns. It also makes the patterns more concise and easier for the readers to use.
3.4.2 Refactoring operations characterization
We perform the RQ3 analysis in three steps.
(1) Distribution of refactoring operations. We compare the ten most frequent refactoring operations across seven programming languages (Java, Kotlin, Python, TypeScript, JavaScript, C, and C++), separately for agent and human PRs. For each language and author group, we report the frequency and percentage of each operation relative to the total number of detected refactoring operations. We highlight the most frequent operation in each group to characterize differences in operation distributions.
(2) Normalized refactoring activity. To account for differences in the number of PRs between author groups, we calculate the mean, median, and interquartile range (IQR) of detected refactoring operations per PR, separately for each programming language and author group. The analysis includes only PRs containing at least one refactoring operation detected by RefactoringMiner. Consequently, the reported statistics characterize refactoring activity conditional on the presence of detected refactorings. We additionally calculate refactorings per commit by dividing the total number of detected refactoring operations by the total number of analyzed commits within each language and author group. This provides a complementary normalization that accounts for differences in commit volume.
(3) Uncertainty and outlier sensitivity. To quantify uncertainty in the observed differences between agent and human PRs, we estimate 95% confidence intervals for the difference in mean detected refactorings per PR (Agent minus Human). We perform 5,000 repository-level bootstrap resamples separately within each author group and programming language to account for potential dependence among PRs originating from the same repository. In each bootstrap iteration, repositories are sampled with replacement within each author group, retaining all PRs associated with each sampled repository. We calculate the mean number of detected refactorings per PR by dividing the total refactoring count of the sampled repositories by their total number of PRs. We then calculate the difference between the agent and human means. The 95% confidence interval is obtained from the 2.5th and 97.5th percentiles of the 5,000 bootstrap differences. The same procedure is applied to the pooled analysis across all seven programming languages. Because refactoring counts are highly right-skewed, we additionally assess the sensitivity of the observed differences to extreme PRs using outlier removal and Winsorization Tukey and McLaughlin (1963); Wilcox and others (2012). For outlier removal, we exclude the highest 1% of PRs by detected refactoring count within each language and author group and recalculate the mean differences. For groups with small sample sizes, particularly human-authored Kotlin PRs, we instead perform leave-one-out sensitivity analysis to evaluate the influence of individual observations. We also apply upper-tail Winsorization at the 99th percentile within each language and author group. Refactoring counts exceeding the corresponding percentile threshold are capped at that threshold rather than removed. We then recalculate the differences in mean detected refactorings per PR. By comparing the original, outlier-adjusted, and Winsorized estimates, we assess the extent to which extreme PRs influence the magnitude and direction of the observed differences.
3.4.3 Code review metrics computation
We utilize the extracted data to compare refactoring reviews in human and agent PRs using ten code review metrics. These metrics relate to speed, review process, scope of change, documentation style, and engagement and interaction. As mentioned previously, we first mined refactoring operations using the RefactoringMiner tool. Since the comparison requires a consistent baseline, we only choose the merged PRs, which confirm the refactoring’s approval. This makes merged PRs a trusted ground truth for studying refactoring because time to merge is defined only for merged PRs and their review process is complete; open or closed-unmerged PRs may still be under review or may have been abandoned for reasons unrelated to review. Of the refactoring-related PRs, 7,107 were merged (6,188 agent and 919 human PRs). We collected their review data through the GitHub GraphQL API. GitHub returned no data for 35 PRs and no comment-author data for 3 further agent PRs; we exclude these 38 PRs, leaving 6,156 agent and 913 human PRs. The metrics considered in our study are:
•	• Time_To_Merge: Time between PR creation and merging measured in hours.

•	• Description_Length: Length of the PR description, measured as the number of characters in the text.

•	• Commits: Total number of commits associated with the PR.

•	• Changed_Files: Number of files that were changed (added, modified, or deleted) in the PR.

•	• Additions: Total number of added lines across all changed files in the PR.

•	• Deletions: Total number of removed lines across all changed files in PR.

•	• Code_Churn: Sum of additions and deletions, used for overall change size.

•	• Review_Iterations: Number of distinct review rounds for the PR, approximated from the sequence of review events and states.

•	• Total_Comments: Total count of review comments and PR comments linked to PR.

•	• Reviewer_Responsiveness: Approximate reviewer response time, measured as the average number of hours between when reviewers are requested to review a PR and when they submit their reviews.

Reviewer responsiveness is computed only on PRs with at least one independent review (Agent n = 1,880; Human n = 600); all other measures use all merged PRs (Agent n = 6,156; Human n = 913). When calculating these metrics for both types of reviews, we aim to determine whether the differences observed are statistically significant. First, we assess normality using the Shapiro-Wilk test Taeger and Kuhnt (2014), and find that the distribution of code review activity metrics is not normal. Therefore, we use the Mann-Whitney U test Conover (1998), a non-parametric method, to compare two independent groups. The null hypothesis states there is no difference in metric values between human and agent PRs, while the alternative suggests a difference. We deem results significant if p < 0.05. We report Holm-adjusted
p
p
-values (
p
Holm
p_{\text{Holm}}
) to control the family-wise error rate and reduce the risk of false-positive findings arising from multiple statistical comparisons. Additionally, we apply Cliff’s Delta (
δ
\delta
) Cliff (1993), a non-parametric effect size measure, to quantify the differences between review types, with interpretation guidelines from Romano et al.Romano et al. (2006): Negligible for
∣
δ
∣
<
\mid\delta\mid<0.147
, Small for
≤
∣
δ
∣
<
0.147\leq\mid\delta\mid<0.33
, Medium for
≤
∣
δ
∣
<
0.33\leq\mid\delta\mid<0.474
, and Large for
∣
δ
∣
≥
\mid\delta\mid\geq 0.474
. To explore relationships between these metrics, we conducted a Spearman rank correlation test (
ρ
\rho
) Wissler (1905), appropriate for non-normal data.
4 Experimental Results
4.1 RQ1: How do the refactoring documentation patterns of AI coding agents differ from those of humans in terms of density, diversity, and focus?

Figure 3: Share of human and agent PRs whose title, description, or both mention each of the 20 most frequent refactoring patterns.
For RQ1, we analyze the titles and descriptions of 10,207 agent PRs and 1,141 human PRs in which RefactoringMiner detected at least one refactoring. Table 6 illustrates refactoring documentation patterns in different fields of the documentation in PRs (i.e., title and description) for humans and AI agents. In general, AI agents use refactoring documentation patterns much more frequently. For example, “refactor*” appears in a similar share of titles in both groups (5.0% of agent PRs vs. 3.9% of human PRs), and across titles and descriptions humans use it slightly more often (9.7% vs. 8.5%). Regarding the main focus of the conversations, both humans and AI agents most often describe their changes with “add*” and “chang*”. Agents use “add*” considerably more often (77.6% vs. 50.3% of PRs), whereas “chang*” occurs at a similar rate in both groups (41.0% vs. 37.9%). “remov*” is used somewhat more often by agents (21.1% vs. 16.8%), while “mov*” is rare in both groups (7.3% vs. 3.7%).We conjecture that agents and humans primarily use these keywords because their refactoring activities often occur alongside other modifications, such as bug fixes and feature additions. Several studies have shown that developers perform floss refactoring to achieve a specific goal, such as fixing bugs, and that they do not differentiate refactoring techniques from bug-fixing activities Murphy-Hill et al. (2012). Figure 3 summarizes how often each refactoring pattern appears in human and agent PRs. First, both groups rely on a small set of generic patterns: “add*”, “chang*”, and “fix*” are the three most frequent patterns for humans and, together with “creat*”, for agents. Second, the patterns are concentrated in the description: apart from “add*” and “fix*”, which appear in about a fifth to a quarter of titles in both groups, no pattern occurs in more than about 6% of titles. Third, agents use additive and modifying patterns far more often (e.g., “creat*” 42.8% vs. 17.7%, “enhanc*” 30.5% vs. 9.0%, “modif*” 19.4% vs. 5.5%), whereas humans more often use “introduc*” (11.0% vs. 2.8%) and “merg*” (8.6% vs. 2.6%). To summarize, human and AI agents differ in refactoring PRs with respect to volume, diversity, and focus, as follows.
Volume difference. Normalized by the number of PRs, agent PRs contain more refactoring documentation patterns than human PRs: on average 4.39 distinct patterns per PR (10.30 occurrences) compared with 2.65 (5.96 occurrences) for humans. A larger share of agent PRs contains at least one pattern (92.9% vs. 83.6%). Part of this gap stems from human PRs without a description; among PRs with a non-empty description, 89.3% of human PRs contain a pattern, with 3.02 distinct patterns per PR.
Keyword diversity. Across all PRs, agents use more distinct patterns than humans (135 vs. 79), with 71 patterns shared by both groups. Because the agent group is about nine times larger, we also compared equally sized samples: random samples of 1,141 agent PRs contain on average 82.8 distinct patterns (range 71–93), about the same as the human PRs. The larger overall vocabulary of agents therefore reflects the larger number of agent PRs rather than more diverse documentation.
Focus difference. Both groups most often use generic patterns such as “add*”, “chang*”, and “fix*”. Agents use “add*” considerably more often (77.6% vs. 50.3% of PRs), whereas “chang*” is used at a similar rate (41.0% vs. 37.9%). Beyond these, agents more often use “creat*” (42.8% vs. 17.7%), “enhanc*” (30.5% vs. 9.0%), “improv*” (28.5% vs. 13.2%), and “modif*” (19.4% vs. 5.5%), whereas humans more often describe their changes as introducing (“introduc*” 11.0% vs. 2.8%) or merging code (“merg*” 8.6% vs. 2.6%). The explicit term “refactor*” appears at a similar, low rate in both groups (9.7% vs. 8.5%). These patterns include refactoring operation names following Fowler’s conventions Fowler et al. (1999).
During manual analysis of the refactoring-related PRs, we observed that the behavior-preservation concept was explicitly stated in the agentic PR description, and some PRs were ultimately merged. For example, in PR #1895 [45], the reviewer writes, “I see that the logic has just been reorganized without changing the behavior — looks good to me, LGTM!”. However, we have also noticed several unmerged instances where AI-agentic refactoring explicitly indicated behavior preservation. While this is critical, we realized that the majority of these PRs ended up rejected/not being merged (i.e., ‘open’ (e.g., PR #1 [43]), ‘draft’ (e.g., PR #8 [50]), or ‘closed’ with unmerged commits (e.g., PR #27 [48]). Given that some PRs get rejected without documenting the reason, it is hard for us to conjecture whether there may be a gap between AI’s narrow definition of behavior preservation and humans’ understanding of the codebase’s specific context. Additionally, the overall changes proposed by the AI coding agents might degrade some quality attributes (e.g., “readability”, “performance”, etc). Therefore, humans might lack the confidence/trust to accept and merge changes into the master branch. Based on our manual review of a set of 85 rejected agentic PRs whose denial decision was documented, the most prevalent reason for rejection involves refactoring mechanics, such as reviewers finding logical flaws in the refactored code. Quality issues are also another common issue raised by reviewers, as they identify the introduction of code smells, or duplicate code. Some reviewers have also reported traces of self-admitted technical debt, in the form of “TODO” comments. Lack of testing or integration is another driver for rejecting agentic PRs, especially when their generated test cases lack coverage, or when the refactored code creates merge conflicts or unknown API errors (due to hallucinations). Yet, deeper analysis is part of our future work to better categorize and distill these barriers to PR acceptance in the context of refactoring.
Furthermore, our findings reveal that AI agents not only refactor code but also other related artifacts, such as database elements, Docker files, servers, and test suites, which are less frequently studied in research, further highlighting opportunities for where refactoring needs to advance. This supports earlier findings that, although source code is key to refactoring, Stack Overflow developers face challenges updating related artifacts, such as test cases and databases, during refactoring, leading them to frequently seek assistance Peruma et al. (2022). This sheds light on the need for agentic refactoring to understand multi-language and multi-artifact dependencies.
RQ1 – Summary.
Agent PRs contain more refactoring documentation patterns than human PRs: agent PRs contain more distinct patterns per PR (4.39 vs. 2.65; 3.02 among human PRs with a non-empty description), and more of them contain at least one pattern (92.9% vs. 83.6%; 89.3% of human PRs with a description), as shown in Table 6. However, agents do not draw on a richer vocabulary: at equal sample size, both groups use about the same number of distinct patterns. The difference lies in how the vocabulary is used. Agents use generic change verbs such as “add*”, “creat*”, “enhanc*”, “improv*”, and “modif*” far more often, whereas humans more often describe their changes as introducing or merging code; both groups name the activity explicitly as refactoring at a similar, low rate (9.7% vs. 8.5% of PRs). In short, agents document their changes more extensively, but mostly with generic change vocabulary rather than refactoring-specific terms. For reviewers, agent descriptions can help guide the inspection of a change, but their abundant change vocabulary signals that something was modified, not which refactoring was performed; neither the presence nor the absence of refactoring terminology should be treated as evidence that the description is accurate or matches the code.
Table 6: List of refactoring patterns by category in human and agent PRs.
Human PRs (n = 1,141) Agent PRs (n = 10,207) Title Title fix* add* improv* refactor* remov* fix* add* improv* enhanc* refactor* chang* creat* migrat* enhanc* clean* remov* replac* migrat* creat* mov* merg* mov* replac* renam* cleanup clean* extract* chang* reduc* renam* extend* extract* polish* reduc* introduc* code quality simplif* organiz* cleanup merg* organiz* decompos* refin* remove redundant rework* split* redesign* restructur* remove unused improve code quality Description Description add* chang* fix* creat* remov* add* creat* chang* fix* enhanc* introduc* improv* enhanc* merg* refactor* improv* remov* modif* clean* replac* modif* replac* clean* customiz* mov* reduc* extract* migrat* mov* refactor* renam* migrat* extract* organiz* reduc* organiz* extend* cleanup simplif* code quality simplif* extend* inlin* cleanup rewrit* introduc* merg* renam* separation of concern split* refin* clean-up split* cleaned up removed redundant inlin* removed unused customiz* cleaned up code organization removed unused polish* improved code minor refactor* re-writ* rewrit* restructur* redesign* improved code improving code remove unused removing redundant code clarity code clean code cleanup code style refin* reorganiz* code review code formatting code organization code quality code review decompos* easy to understand polish* encapsulat* rewrot* improves code removed redundant encapsulat* housekeeping* removes unused removing redundant code changing the name reorder* improving code quality clean code code clean improve code quality cleans up code formatting code modification code refactor* cosmetic change removing unused code clarity code cleanup maintain consistency refactored code factoring out get rid of improve code clarity improving code makes maintenance easier easier to maintain decompos* cleans up modulariz* removed dependenc Title and Description Title and Description add* chang* fix* creat* remov* add* creat* chang* fix* enhanc* improv* introduc* refactor* enhanc* merg* improv* remov* modif* clean* replac* replac* clean* modif* customiz* mov* reduc* refactor* extract* migrat* mov* renam* migrat* extract* organiz* reduc* organiz* extend* cleanup simplif* code quality cleanup simplif* extend* inlin* refin* introduc* merg* renam* separation of concern split* rewrit* polish* clean-up split* cleaned up inlin* removed unused customiz* cleaned up code organization removed redundant removed unused improved code minor refactor* re-writ* rewrit* restructur* redesign* improved code improving code remove unused removing redundant code clarity code clean code cleanup reorganiz* refin* code style code review code formatting code organization code quality code review decompos* easy to understand polish* encapsulat* improve code quality rewrot* improves code encapsulat* housekeeping* refactor code remove redundant removes unused removed redundant reorder* code clean code cleanup improving code quality removing redundant code restructur* rework* changing the name cleans up clean code remove unused removing unused code clarity maintain consistency code formatting code modification code refactor* code restructur* cosmetic change refactored code easier to maintain modulariz* decompos* refactor code
4.2 RQ2: What quality attributes do AI coding agents and humans consider when describing refactoring?
Table 7 shows the quality attributes (internal and external) and code smells mentioned in humans’ and AI agents’ PRs. Normalized by the number of PRs, AI agents’ PRs contain about five times more quality-related mentions than humans’ PRs (1.66 vs. 0.34 per PR), and more than two thirds of the agent PRs (68.7%) mention at least one quality attribute or code smell, compared with 21.5% of human PRs (25.2% of human PRs with a non-empty description). Humans most often mention “dependency” (6.4% of PRs) and “functionality” (5.1%), whereas AI agents most often mention “functionality” (41.2%) and “compatibility” (28.7%), followed by “dependency” (15.6%) and “performance” (13.8% vs. 3.1% of human PRs). Next, we discuss the distinction below.
Internal quality attributes. AI agents’ PRs mention internal quality attributes in almost three times the share of PRs (26.4% vs. 9.6%), mostly through “dependency” (15.6% vs. 6.4%) and “size” (8.8% vs. 2.3%). Other internal attributes, such as “complexity”, “abstraction”, or “inheritance”, are rare in both groups (at most 2.3% of PRs). Internal attributes appear mainly in descriptions; few PRs mention them in titles (2.3% of agent PRs vs. 1.0% of human PRs). Relative to their total, however, human mentions more often concern internal attributes: they account for 30.5% of human quality mentions, compared with 18.4% for agents.
Table 7: Summary of refactoring patterns, clustered by categories for human and agent PRs.
Human PRs (n = 1,141)
Agent PRs (n = 10,207)
Internal Quality Attribute
Internal Quality Attribute
Title
Title
size (6)
dependency (4)
messaging (1)
dependency (158)
size (29)
complexity (15)

abstraction (9)
messaging (8)
inheritance (7)

composition (6)
coupling (1)

Description
Description
dependency (69)
size (24)
complexity (4)
dependency (1,587)
size (892)
complexity (231)
abstraction (3)
composition (3)
inheritance (3)
messaging (173)
abstraction (63)
composition (54)
coupling (2)
messaging (2)
encapsulation (1)
inheritance (44)
coupling (36)
encapsulation (22)

polymorphism (4)
cohesion (3)

Title and Description
Title and Description
dependency (73)
size (26)
complexity (4)
dependency (1,597)
size (894)
complexity (232)
abstraction (3)
composition (3)
inheritance (3)
messaging (174)
abstraction (66)
composition (54)
coupling (2)
messaging (2)
encapsulation (1)
inheritance (44)
coupling (37)
encapsulation (22)

polymorphism (4)
cohesion (3)

External Quality Attribute
External Quality Attribute
Title
Title
functionality (9)
performance (5)
compatibility (3)
functionality (407)
performance (211)
compatibility (137)
configurability (3)
flexibility (2)
accessibility (1)
maintainability (50)
configurability (42)
modularity (41)
readability (1)
reliability (1)
robustness (1)
efficiency (26)
accessibility (24)
accuracy (23)

flexibility (20)
readability (18)
reliability (18)

reusability (17)
testability (15)
stability (11)

scalability (8)
robustness (7)
extensibility (5)

usability (4)
productivity (2)
adaptability (1)

correctness (1)
effectiveness (1)
interoperability (1)

reproducibility (1)
traceability (1)

Description
Description
functionality (54)
compatibility (36)
performance (31)
functionality (4,138)
compatibility (2,910)
performance (1,401)
flexibility (16)
reliability (16)
readability (15)
maintainability (668)
reliability (573)
accessibility (544)
configurability (13)
maintainability (13)
reusability (7)
configurability (498)
flexibility (344)
readability (304)
accessibility (6)
modularity (5)
stability (5)
modularity (274)
reusability (253)
accuracy (219)
traceability (4)
usability (4)
accuracy (3)
scalability (216)
efficiency (200)
extensibility (155)
robustness (3)
correctness (2)
extensibility (2)
stability (153)
testability (108)
usability (105)
scalability (2)
simplicity (2)
adaptability (1)
robustness (72)
simplicity (57)
correctness (56)
efficiency (1)
productivity (1)
reproducibility (1)
effectiveness (37)
productivity (31)
fault-tolerance (17)
testability (1)
understandability (1)

traceability (17)
reproducibility (16)
manageability (13)

interoperability (11)
adaptability (6)
repeatability (4)

modifiability (1)
understandability (1)

Title and Description
Title and Description
functionality (58)
compatibility (38)
performance (35)
functionality (4,204)
compatibility (2,925)
performance (1,408)
flexibility (18)
reliability (16)
readability (15)
maintainability (671)
reliability (576)
accessibility (544)
configurability (14)
maintainability (13)
reusability (7)
configurability (502)
flexibility (347)
readability (305)
accessibility (6)
modularity (5)
stability (5)
modularity (280)
reusability (255)
accuracy (223)
robustness (4)
traceability (4)
usability (4)
scalability (217)
efficiency (201)
extensibility (156)
accuracy (3)
correctness (2)
extensibility (2)
stability (156)
testability (120)
usability (107)
scalability (2)
simplicity (2)
adaptability (1)
robustness (73)
simplicity (57)
correctness (56)
efficiency (1)
productivity (1)
reproducibility (1)
effectiveness (37)
productivity (31)
fault-tolerance (17)
testability (1)
understandability (1)

traceability (17)
reproducibility (16)
manageability (13)

interoperability (11)
adaptability (6)
repeatability (4)

modifiability (1)
understandability (1)

Code Smell
Code Smell
Title
Title
(No matching patterns)

duplicate code (22)
antipattern (8)
technical debt (7)

code smell (5)
dead code (5)
redundancy (4)

data class (1)
design flaw (1)

Description
Description
dead code (3)
duplicate code (2)
message chain (1)
duplicate code (164)
dead code (33)
data class (28)
technical debt (1)

technical debt (27)
redundancy (19)
antipattern (13)

code smell (12)
switch statement (7)
large class (3)

long method (3)
design flaw (2)
middle man (2)

blob operation (1)
complex class (1)
long parameter list (1)

old comment (1)

Title and Description
Title and Description
dead code (3)
duplicate code (2)
message chain (1)
duplicate code (164)
dead code (34)
data class (28)
technical debt (1)

technical debt (27)
redundancy (22)
antipattern (14)

code smell (12)
switch statement (7)
large class (3)

long method (3)
design flaw (2)
middle man (2)

blob operation (1)
complex class (1)
long parameter list (1)

old comment (1)

External quality attributes. AI agents’ PRs mention external quality attributes far more often than humans’ PRs: 64.0% of agent PRs vs. 15.2% of human PRs, and about six times more mentions per PR in descriptions (1.31 vs. 0.21). For both groups, the most frequent are “functionality”, “compatibility”, and “performance”; agents additionally often mention “maintainability” (6.6%), “reliability” (5.6%), and “accessibility” (5.3%). Humans may address these qualities implicitly or with less direct wording.
Code smells. Code smells are rarely mentioned by either group, but about five times more often by AI agents (2.9% of agent PRs vs. 0.6% of human PRs; only 7 human PRs mention a code smell). Among agent PRs, “duplicate code” is by far the most frequently mentioned code smell (1.6% of PRs), followed by “dead code”, “data class”, and “technical debt” (0.3% each); human mentions are too few to identify a dominant smell.
Our qualitative analysis shows that reporting the intent is crucial. A recent study reported that targeting code-documentation alignment during maintenance highlights that synchronization continues to be a persistent challenge Pasuksmit et al. (2025). For example, when analyzing code-smell-related PRs, we find cases in which code clones have been successfully extracted (e.g., PR #22 [47]), supporting the agentic PR’s claims. Figure 4a shows that the PR description states that the goal is to “refactor duplicate query logic in AuditEventController.” The code modifications in AuditEventController.java result in fewer lines, reflecting a refactoring aimed at eliminating redundancy. The Extract Method refactoring fillConfigOption was used to eliminate duplication in fillConfigOptionChanges() and fillConfigOptionEvents().
In contrast, there are also cases of code-documentation misalignment. For instance, in PR #21823 [46] shown in Figure 4b, the PR description listed a 7-step incremental refactoring that maintained 100% functional equivalence while steadily improving code quality. Yet, the review comments show prolonged interactions between the human and the Copilot agent. The agent made several errors that did not align with the PR description, necessitating human intervention. Due to space constraints, we discuss some of these issues. First, the agent introduced an unsafe cast from HasElement to Component, which broke an integration test. The reviewer stated, “copilot You can’t rely on HasElement being castable to Component. An IT test is failing due to this issue. Can you fix it?”. Second, the agent used the wrong import for a Jackson class. The reviewer stated, “copilot This is the wrong import, please fix”. Third, the agent modified a test file (ClassesSerializableTest.java) that was unrelated to the changes. The reviewer stated, “copilot Please remove changes to this test class, they are not needed”. Finally, the reviewer stated, “copilot can you continue refactoring AbstractNavigationStateRenderer in this PR to reduce the code complexity a bit more? Maybe three incremental steps more could be fine”. This back-and-forth communication indicates that, although the agent could perform the refactoring, it lacked the contextual understanding to do so without introducing new bugs. Although the PR description refers to this as a safe, “incremental” approach, in reality, it produces substantial noise and complicates the review process of the PR history. This overly optimistic and misleading documentation suggests that the agent is focusing on a success story instead of describing the challenges encountered.
RQ2 – Summary.
Agent PR documentation mentions quality attributes far more often than human PR documentation (68.7% vs. 21.5% of PRs; 25.2% of human PRs with a non-empty description), and the difference is largest for external quality attributes (64.0% vs. 15.2%), led by “functionality” (41.2% vs. 5.1%), “compatibility” (28.7% vs. 3.3%), and “performance” (13.8% vs. 3.1%), as shown in Table 7. Human mentions are fewer and, relative to their total, more often concern internal attributes, mainly “dependency”: internal attributes account for 31% of human quality mentions, compared with 18% for agents, although agents mention “dependency” more often in absolute terms (15.6% vs. 6.4% of PRs). Code smells are rarely mentioned by either group (2.9% vs. 0.6%). The mentioned attributes describe the impacts authors state they seek, rather than demonstrate their underlying priorities or achieved quality improvements. Practitioners should therefore make the intended benefit explicit and provide a basis for checking whether the implementation addresses it; tool builders can support this through rationale fields and links to relevant changes or validation evidence.

a Alignment case (Merged PR).

b Misalignment case (Unmerged PR).
Figure 4: An example of alignment and misalignment cases of code-documentation in an agentic refactoring PR.
4.3 RQ3: How do refactoring operations of AI coding agents differ from those of humans?
We discuss our results based on the analysis mentioned in Section 3.4.2.
Distribution of refactoring operations. Table 8 presents the top-10 most frequent refactoring operations detected by RefactoringMiner in agent and human PRs across seven programming languages: Java, Kotlin, Python, TypeScript, JavaScript, C, and C++.
The results reveal language-specific differences in the distributions of performed refactoring operations. In Java, Remove Attribute Annotation is the most frequent operation among agent PRs (9.0%). On the other hand, Modify Method Annotation comes at the top of human PRs (25.3%). As for Python, Extract Variable is the most frequent agent operation (12.7%), while Modify Method Annotation is the most frequent human operation (41.8%), just like in Java.
In TypeScript, Rename Parameter ranks first for both agent and human PRs, representing 13.2% and 16.1% of their detected operations, respectively. While in JavaScript, Replace Anonymous With Lambda is the most frequent agent operation (16.1%), whereas Rename Variable dominates human PRs (19.4%).
For Kotlin, Move Code is the most frequent operation in agent PRs (17.4%), while Add Parameter ranks first for human PRs (33.0%). In C, Extract Variable is the most frequent agent operation (36.6%), while Add Parameter ranks first among human PRs (15.6%). Finally, in C++, Change Variable Type ranks first among agent PRs (11.2%), whereas Move Attribute ranks first among human PRs (16.2%).
Overall, the predominant refactoring operation varies between agent and human pull requests in six of the seven programming languages, with TypeScript as the exception. The predominant operation represents a greater proportion of identified refactorings in human PRs across six programming languages, while C demonstrates a higher concentration within agent PRs. It is important to note that these findings simply highlight distinctions in the composition of identified refactorings, rather than refactoring intensity.
Normalized refactoring activity. Table 9 presents the mean, median, and interquartile range (IQR) of detected refactoring operations per PR, along with the number of refactorings per analyzed commit. Human PRs demonstrate higher average refactoring counts in five of the seven programming languages: Java, Kotlin, Python, TypeScript, and C++. Agent PRs have higher average values in JavaScript and C.
We observe considerable differences between the mean and median values, suggesting right-skewed distributions. For example, in Java, human PRs have an average of 224.05 detected refactorings per PR, compared with a median of 8.00. A similar observation holds for human PRs in Python and TypeScript, with mean values of 41.83 and 30.36 detected refactorings per PR, respectively, compared with medians of 5.00 and 6.00. These results suggest that a relatively small number of PRs account for a disproportionately large share of the detected refactorings.
We observe that the commit-level rates generally follow the same trend as the mean number of refactorings per PR. For example, human PRs in Python have an average of 4.98 detected refactorings per analyzed commit, compared with 2.00 for agent PRs. A similar observation is valid for TypeScript, with corresponding rates of 4.02 and 2.65. However, for C++, human PRs have a higher mean number of refactorings per PR (31.84 compared with 11.14), while the per-commit rates are relatively close (2.63 compared with 2.46). Thus, PR-level and commit-level normalization provide complementary perspectives on refactoring activity.
Uncertainty and outlier sensitivity. Table 10 summarizes the differences in the mean number of detected refactorings per PR between agent and human contributions, along with the corresponding 95% confidence intervals and outlier sensitivity results. We calculate each difference by subtracting the human mean from the agent mean. Thus, negative values indicate higher mean values for human PRs, while positive values indicate higher mean values for agent PRs.
The original 95% confidence intervals exclude zero for Python, TypeScript, JavaScript, C, and C++, but include zero for Java and Kotlin. Specifically, human PRs have higher mean refactoring counts in Python (
−
, 95% CI [
−
−
]), TypeScript (
−
, 95% CI [
−
−
]), and C++ (
−
, 95% CI [
−
−
]). In contrast, agent PRs have higher mean counts in JavaScript (
+
+6.98
, 95% CI [
]) and C (
+
+21.71
, 95% CI [
]).
We observe that extreme PRs have a considerable impact on several mean differences. For example, in Java, the mean difference changes from
−
to
−
after Winsorization, indicating a substantial reduction in its magnitude. A similar observation is valid for Python and TypeScript, where the differences change from
−
to
−
and from
−
to
−
, respectively. These results indicate that unusually large PRs influence the magnitude of the estimated differences, even when the detected refactoring operations are valid. Thus, it is important to consider the unadjusted differences together with the outlier sensitivity results.
Diversity of refactoring operations. Table 11 summarizes the volume and diversity of the detected refactoring operations in agent and human PRs. To evaluate refactoring volume, we use the mean number of detected operations per PR. For structural diversity, we consider the mean number of distinct refactoring types per PR.
We observe that human PRs have higher mean structural diversity in five of the seven languages, namely Java, Kotlin, Python, TypeScript, and C++. The 95% confidence intervals for the diversity differences exclude zero for Java, Python, TypeScript, and C++. However, the corresponding intervals for Kotlin, JavaScript, and C include zero. Across all languages, human PRs contain an average of 4.56 distinct refactoring types per PR, compared with 2.91 for agent PRs.
Balanced comparison. Table 12 shows the results of a supplementary balanced-sampling comparison of refactoring PRs across the seven programming languages. We calculate each difference by subtracting the human mean from the agent mean. We observe that human PRs have higher mean refactoring counts in Java, Kotlin, Python, TypeScript, and C++. However, agent PRs have higher mean values in JavaScript and C.
Table 8: Top 10 refactoring operations in human and agent PRs across programming languages.
Rank
Human PRs: Operation
Count
Agent PRs: Operation
Count
Java
Modify Method Annotation
Remove Attribute Annotation
Add Method Annotation
Add Attribute Annotation
Rename Parameter
Move Attribute
Change Parameter Type
Change Variable Type
Modify Attribute Annotation
Add Method Annotation
Rename Method
Rename Variable
Add Attribute Annotation
Change Return Type
Modify Class Annotation
Remove Method Annotation
Add Parameter
Extract Variable
Inline Variable
Change Attribute Type

Others
Others
Kotlin
Add Parameter
Move Code
Change Attribute Access Modifier
Add Parameter
Rename Variable
Extract Variable
Remove Parameter
Rename Method
Remove Attribute Annotation
Rename Variable
Change Attribute Type
Move Method
Change Variable Type
Extract And Move Method
Remove Method Annotation
Remove Parameter
Move And Inline Method
Change Attribute Type
Extract Variable
Move Class

Others
Others
Python
Modify Method Annotation
Extract Variable
Change Variable Type
Rename Variable
Rename Variable
Change Return Type
Add Parameter
Add Parameter
Extract Variable
Rename Method
Remove Method Annotation
Remove Parameter
Change Return Type
Add Method Annotation
Rename Parameter
Rename Parameter
Remove Parameter
Extract Method
Rename Method
Modify Method Annotation

Others
Others
TypeScript
Rename Parameter
Rename Parameter
Change Parameter Type
Change Parameter Type
Replace Anonymous With Lambda
Replace Anonymous With Lambda
Rename Variable
Change Attribute Type
Move Method
Rename Variable
Add Parameter
Extract Variable
Move Code
Change Variable Type
Change Attribute Type
Move Code
Rename Method
Add Parameter
Change Variable Type
Rename Method

Others
Others
JavaScript
Rename Variable
Replace Anonymous With Lambda
Replace Anonymous With Lambda
Move Code
Extract Variable
Rename Variable
Rename Parameter
Extract Variable
Change Class Access Modifier
Move Method
Add Parameter
Change Parameter Type
Change Attribute Type
Rename Method
Extract Method
Rename Parameter
Inline Variable
Add Parameter
Rename Method
Parameterize Variable

Others
Others
C
Add Parameter
Extract Variable
Extract Variable
Inline Variable
Remove Method Modifier
Change Variable Type
Add Method Modifier
Rename Variable
Rename Variable
Rename Method
Merge Method
Rename Parameter
Inline Variable
Move Method
Change Return Type
Change Parameter Type
Extract Method
Add Parameter
Replace Conditional With Ternary
Change Return Type

Others
Others
C++
Move Attribute
Change Variable Type
Change Attribute Type
Extract Variable
Move Method
Rename Method
Rename Method
Add Parameter
Change Return Type
Change Return Type
Add Parameter
Rename Variable
Extract Variable
Rename Parameter
Move Class
Change Parameter Type
Change Parameter Type
Remove Parameter
Rename Variable
Change Attribute Type

Others
Others
Table 9: Refactoring operations per PR and per commit across programming languages.
Language Group PRs Mean/PR Median/PR IQR Refactorings/Commit Java Agent 396 22.86 4.00 11.25 5.50 Human 65 224.05 8.00 24.00 16.78 Kotlin Agent 196 13.29 5.00 7.50 3.15 Human 5 20.60 2.00 2.00 3.22 Python Agent 2,891 9.29 3.00 6.00 2.00 Human 391 41.83 5.00 13.00 4.98 TypeScript Agent 4,918 13.30 3.00 6.75 2.65 Human 587 30.36 6.00 14.00 4.02 JavaScript Agent 1,329 11.92 3.00 6.00 2.94 Human 50 4.94 3.00 4.00 0.74 C Agent 131 25.46 2.00 6.50 6.46 Human 12 3.75 2.00 2.25 1.67 C++ Agent 346 11.14 4.00 8.75 2.46 Human 31 31.84 12.00 26.00 2.63
Table 10: Uncertainty and outlier sensitivity of refactoring operations per PR across programming languages.
Language Original Difference 95% CI After Outlier Removal After Winsorization Java -201.19 -707.30 to 10.60 leave-one-out: -204.67 to -1.31 -82.34 Kotlin -7.31 -57.15 to 14.55 leave-one-out: -12.21 to +11.04 -7.75 Python -32.54 -84.85 to -4.35 -14.41 -20.30 TypeScript -17.06 -28.69 to -7.73 -12.30 -14.84 JavaScript +6.98 3.13 to 12.44 leave-one-out: +6.90 to +7.43 +3.33 C +21.71 2.59 to 61.20 leave-one-out: +21.46 to +22.64 +8.47 C++ -20.70 -47.52 to -3.47 leave-one-out: -21.73 to -12.23 -19.95
Table 11: Comparison of refactoring volume and diversity between agent-authored and human-authored PRs across programming languages.
Language Agent Mean Refactorings Human Mean Refactorings Difference (95% CI) Agent Mean Types Human Mean Types Difference (95% CI) Java 22.86 224.05 -201.19 (-711.95 to 10.07) 3.65 5.03 -1.38 (-4.61 to -0.04) Kotlin 13.29 20.60 -7.31 (-56.23 to 14.59) 3.41 4.80 -1.39 (-11.12 to 2.67) Python 9.29 41.83 -32.54 (-86.51 to -4.37) 2.89 4.13 -1.24 (-1.93 to -0.72) TypeScript 13.30 30.36 -17.06 (-28.91 to -8.02) 2.95 4.98 -2.02 (-2.69 to -1.41) JavaScript 11.92 4.94 +6.98 (3.12 to 12.25) 2.53 2.46 +0.07 (-0.26 to 1.19) C 25.46 3.75 +21.71 (2.52 to 61.20) 2.51 2.33 +0.18 (-1.01 to 1.39) C++ 11.14 31.84 -20.70 (-47.88 to -3.74) 3.08 5.32 -2.24 (-4.13 to -0.85) All languages 12.44 43.93 -31.49 (-63.18 to -9.36) 2.91 4.56 -1.65 (-2.09 to -1.24)
Table 12: Balanced comparison of refactoring operations between agent-authored and human-authored PRs.
Language Human PRs Repos. Agent Mean Human Mean Difference 95% CI Draw Range Resamples Java 65 216 22.67 224.79 -202.13 -725.12 to 2.45 -612.43 to 31.37 5,000 Kotlin 5 69 13.18 20.56 -7.39 -80.15 to 34.50 -34.80 to 29.20 4,937 Python 389 1,149 7.67 41.01 -33.34 -90.35 to -5.71 -59.42 to -15.05 5,000 TypeScript 584 1,544 12.30 30.39 -18.09 -30.91 to -6.94 -28.46 to -8.41 5,000 JavaScript 50 628 7.77 4.94 +2.83 -3.23 to 20.76 -2.10 to 18.56 4,999 C 12 71 25.43 3.75 +21.68 -3.00 to 187.23 -2.25 to 167.00 4,969 C++ 25 124 10.64 36.09 -25.45 -57.24 to -3.54 -47.57 to -5.47 5,000 All languages 1,130 3,801 11.31 44.74 -33.43 -65.30 to -10.96 -61.37 to -14.89 5,000
Table 13: Matched comparison of refactoring operations within shared repositories.
Language Shared Repos. Matched Repos. PRs/Group Agent Mean Human Mean Difference 95% CI Draw Range Resamples Enough? Java 3 1 3 – – – Not estimated – – No Kotlin 0 0 0 – – – Not estimated – – No Python 19 12 98 14.57 16.88 -2.31 -47.96 to 9.33 -4.80 to 0.24 5,000 Yes TypeScript 51 26 155 15.24 20.81 -5.57 -25.79 to 2.94 -17.65 to 0.52 5,000 Yes JavaScript 2 1 10 – – – Not estimated – – No C 1 0 0 – – – Not estimated – – No C++ 4 1 3 – – – Not estimated – – No All languages 80 41 269 14.59 18.77 -4.17 -18.31 to 2.89 -11.32 to -0.09 5,000 Yes
We observe that the repository-bootstrap 95% confidence intervals exclude zero for Python, TypeScript, C++, and the pooled comparison. However, the corresponding intervals for Java, Kotlin, JavaScript, and C include zero. The pooled balanced comparison shows a mean difference of
−
refactorings per PR (95% CI [
−
−
]). These results indicate that some differences persist even with balanced sampling. However, the findings remain sensitive to the sample composition and repository characteristics.
Matched comparison and balance. Table 13 shows the results of a stricter matched comparison, where we consider only repositories containing both agent and human PRs. We matched PRs based on the repository, language-specific PR-size quartile, and commit-count category. The revised matched sample includes 269 PRs per author group from 41 repositories.
Python and TypeScript were the only languages with sufficient matched observations for inferential comparisons. In Python, the estimated difference was
−
refactorings per PR (95% CI [
−
]), while in TypeScript it was
−
(95% CI [
−
]). The pooled matched difference was
−
refactorings per PR (95% CI [
−
]), compared with
−
in the balanced comparison.
We observe that all three confidence intervals include zero. Thus, the matched analysis provides no evidence of a clear difference in the mean number of refactorings between the two author groups after matching on the measured characteristics. In addition, this analysis is limited to a subset of repositories and PRs. Consequently, we cannot generalize these findings beyond the matched sample.
Overall, we observe that the differences in the composition, volume, and diversity of detected refactoring operations between agent and human PRs vary across programming languages. Human PRs have higher unadjusted mean refactoring counts in five of the seven languages. However, agent PRs have higher mean values in JavaScript and C. It is important to note that the distributions are highly right-skewed and that extreme PRs have a considerable impact on several observed differences. In addition, the stricter matched comparisons within shared repositories do not provide evidence of consistent differences between the two groups. Thus, these results describe the observed refactoring activity, but do not support the claim that human developers systematically bundle larger structural changes or that AI agents intentionally perform more focused refactorings.
RQ3 – Summary.
The detected refactoring operations reveal language-dependent differences between agent-authored and human-authored refactoring PRs. Human PRs experience higher mean refactoring counts in five of the seven languages and greater mean diversity of detected refactoring types in five languages. However, the observed differences are sensitive to extreme PRs, and the matched comparisons within shared repositories do not establish a clear difference between the two groups after accounting for measured PR characteristics. For maintainers, the results emphasize evaluating refactoring contributions based on the nature, correctness, and context of the transformations rather than frequency alone, since a higher number of detected refactorings does not necessarily indicate greater improvements in code quality.
4.4 RQ4: How do agentic refactoring reviews compare to humans’ refactoring reviews in terms of code review efforts?
RQ4 compares how agent and human refactoring PRs move through code review. Raw review and comment counts include activity that is not review by another person: agents post progress messages and replies on their own PRs, authors answer reviewers, and bots post automated reviews, build reports, or deployment notices. We therefore count only reviews and comments by accounts other than the PR author that are not bots: this excludes, for example, an agent’s progress messages on its own PR, authors’ replies to reviewers, and automated build or review reports. We identify bots by their GitHub account type (Bot) and, after manually inspecting all reviewer and commenter accounts, add five user-type accounts that are clearly automated (e.g., CLAassistant). We call a merged PR merged without independent review if it received no review or comment from any such account. Table 14 presents the statistical summary of refactoring code review metrics for humans and agents. For each PR, we compute ten metrics/indicators. The indicators are highly skewed, so we compare the groups with two-sided Mann–Whitney U tests and adjust the p-values for the ten comparisons using the Holm–Bonferroni procedure. Because large samples make even trivial differences significant, we interpret differences by Cliff’s
δ
\delta
Cliff (1993). We report every comparison together with its adjusted p-value and effect size, and describe differences with negligible effect sizes as not meaningful. As can be seen from the table, we found that reviewing the refactoring changes differs. Agent PRs are resolved significantly faster (
μ
\mu
= 25.72 vs. 176.13 hours) and receive far less feedback (
μ
\mu
= 0.85, 2 comments, respectively). Regarding reviewer responsiveness, when agent PRs are reviewed, the reviews arrive sooner than on human PRs (median 0.64 vs. 10.40 hours;
p
Holm
<
p_{\text{Holm}}<0.001
δ
=
−
\delta=-0.463
, Medium; computed for agent and human PRs with at least one review). The finding reveals a nuanced picture of review activity on agent PRs. They are reviewed less often: they receive fewer reviews and comments from accounts other than their author and bots (comments
δ
=
−
\delta=-0.189
, small), and 59.4% of them are merged without any independent review (i.e., reviews and comments by accounts other than the PR author and bots), compared with 30.9% of human PRs. Yet when they are reviewed, reviewers respond sooner, which may reflect that the developer who launched the agent reviews the result promptly. Neither indicator measures how much effort reviewers spend. One interpretation is that agent PRs reduce the communicative burden of code review (fewer back-and-forth exchanges) but increase the burden (due to verifying large, scattered changes). Unlike human PRs, where the reviewer can engage in dialogue to clarify intent, agent PR reviewers must trace the agent’s logic without a conversational partner, making each review session more time-consuming even if the total number of interactions is lower.
Table 14: Comparison of review-process indicators for merged human and agent refactoring PRs. Reviews and comments by the PR author and by bot accounts are excluded.
p
p
: two-sided Mann–Whitney U test, Holm-adjusted over the ten comparisons. Cliff’s
δ
>
\delta>0
means agent values are larger. †Only PRs with at least one review.

Agent PRs
Human PRs
Statistical Analysis
Metric
Min
Q1
Median
Mean
Q3
Max
Min
Q1
Median
Mean
Q3
Max
p (Holm)
Cliff’s
δ
\delta
Magnitude
Time_To_Merge (Hours)
<
<
−
Medium
Description_Length (Char)
<
<
+
+
Large
Commits
<
<
−
Small
Changed_Files
<
<
−
Negligible
Additions
<
<
+
+
Small
Deletions
<
<
−
Negligible
Code_Churn
<
<
+
+
Small
Review_Iterations
<
<
−
Medium
Total_Comments
<
<
−
Small
Reviewer_Responsiveness (Hours)†
<
<
−
Medium
Agent PRs have longer descriptions (
μ
\mu
= 2,632.40, 1,051.83 characters, respectively), and human PRs have more review iterations (
μ
\mu
= 0.58, 1.80, respectively). This might indicate that agent PRs are merged with few back-and-forths, whereas human PRs require more review cycles. Previous studies on human-driven refactoring found that several actions related to refactoring are extensively discussed before reaching an agreement Coelho et al. (2021); AlOmar et al. (2021a); AlOmar et al. (2022a).
Regarding the statistical test, the agent PRs merge significantly faster, Time_To_Merge shows a significant difference (
p
Holm
<
p_{\text{Holm}}<0.001
) with a “Medium” effect size (
δ
\delta
= -0.469). Agent PRs are larger, Additions show a significant difference (
p
Holm
<
p_{\text{Holm}}<0.001
) with a “Small” effect (
δ
\delta
= +0.171), Review_Iterations shows a significant difference (
p
Holm
<
p_{\text{Holm}}<0.001
) with a “Medium” effect size (
δ
\delta
= -0.383), and Total_Comments also shows a significant difference (
p
Holm
<
p_{\text{Holm}}<0.001
) with a “Small” effect (
δ
\delta
= -0.189).
Moreover, Figures 5a and 5b show the Spearman correlations between the metrics, where lighter, cream-colored cells indicate a strong positive correlation (
ρ
\rho
approaching 1.0) and darker, purple/black cells indicate a weak or no correlation (
ρ
\rho
approaching 0.0). In both groups, most correlations are weak to moderate; strong correlations occur mainly within groups of related metrics. The size metrics are strongly correlated with each other (changed files and code churn:
ρ
=
\rho=0.79
for human and
for agent PRs; additions and code churn:
ρ
=
\rho=0.97
in both groups). Time_To_Merge is moderately associated with review activity (review iterations:
ρ
=
\rho=0.48
for human and
for agent PRs; comments:
ρ
=
\rho=0.50
and
), but only weakly with change size (code churn:
ρ
=
\rho=0.23
and
), and review activity is essentially unrelated to change size in both groups (
|
ρ
|
≤
|\rho|\leq 0.15
). Description_Length is only weakly related to the other indicators (human:
ρ
≤
\rho\leq 0.34
; agent:
ρ
≤
\rho\leq 0.23
). The main difference between the groups is that review iterations and comments are more closely linked in human PRs (
ρ
=
\rho=0.71
vs.
for agent PRs), consistent with human review more often taking the form of multi-round discussion. The strong correlation between Time_To_Merge and Reviewer_Responsiveness (
ρ
=
\rho=0.84
for human and
for agent PRs) is partly by construction, as both are measured on the same PR timeline, and we do not interpret it.

a Human PRs.

b AI agent PRs.
Figure 5: Spearman rank correlations between review-process indicators for (a) human and (b) agent merged PRs.
RQ4 – Summary.
Agent PRs are merged much faster than human PRs (median 0.61 vs. 15.02 hours; Medium effect), but this speed reflects less visible review rather than more efficient review: 59.4% of merged agent PRs receive no review or comment from anyone other than their author or a bot, compared with 30.9% of human PRs, and agent PRs receive fewer reviews and comments. These differences persist for changes of the same size, and the size of the change itself differs only slightly (small or negligible effects). When agent PRs are reviewed, reviewers respond sooner. Human review is thus more often an independent, visible step before merging. Researchers and maintainers should not equate faster merging with lower review effort or higher efficiency: our indicators capture review activity visible on GitHub, and verification that happens in the agent’s interface, or that does not happen at all, cannot be distinguished from them. Claims about efficiency or reviewers’ actual workload require evidence beyond these repository-trace indicators.
4.5 Comparison with related work
Our results are consistent with prior AIDev studies where they overlap. As Pham and Ghaleb Pham and Ghaleb (2026), although their study is not about refactoring, find that agent PRs summarize changes slightly less well at the PR level, we find that agent descriptions contain more refactoring patterns but mostly generic change verbs (RQ1). Like Horikawa et al.Horikawa et al. (2025), who find that agents mainly cite maintainability and readability as motivations, we find that agents state quality intent far more often than humans (68.7% vs. 21.5% of PRs; RQ2). Combined with the finding that readability-motivated agent commits often degrade quality metrics Horikawa et al. (2026), this suggests that stated quality intent in agent PRs does not guarantee an actual quality improvement, which our study does not measure.
Similar to Ottenhof et al. Ottenhof et al. (2026), we observe more diverse refactorings in human PRs (RQ3); however, our repository-matched comparison shows that this difference largely disappears within the same repositories, suggesting that comparisons across different projects may overstate agent-human differences. Moreover Ottenhof et al.found that all five of the most frequent agent refactoring types were annotation-related in contrast to more diverse structural edits by developers, our broader Java sample (Table 8) shows a more balanced profile: annotation operations account for three of the top five operations in both agent PRs (Remove Attribute Annotation, Add Attribute Annotation, and Add Method Annotation) and human PRs (Modify Method Annotation, Add Method Annotation, and Modify Attribute Annotation), along with structural and type-level edits such as Move Attribute and Change Variable Type for agents and Rename Parameter and Change Parameter Type for humans.
Finally, our finding that 59.4% of merged agent PRs receive no independent review is consistent with the instant merge regime reported by Minh et al. Minh et al. (2026), and complements Nachuma and Zibran Nachuma and Zibran (2026) with the human baseline they leave for future work (RQ4).
5 Discussion and Implications
AI agent descriptions are extensive but not specific. In RQ1 and RQ2, we observe that agent PRs contain more refactoring documentation patterns than human PRs. Agent PR documentation mentions quality attributes far more often than human PR documentation, and the difference is largest for external quality attributes. Human mentions are fewer and, relative to their total, more often concern internal attributes. This finding is in line with the recent study that found agentic refactoring focuses on quality attributes such as “maintainability” and “readability” Horikawa et al. (2025). This could suggest a more implicit grasp of these attributes or a documentation style that favors storytelling over structured keywords. Further, we observe that some agents’ PRs follow a conventional documentation specification (e.g., fix: refactor add_alerts_to_incident and remove add_alerts_to_incident_by_incident_id function, feat: refactor ingestr flag builder and extra package management, and refactor: Rename timelineItems to realtimeTimelineItems for clarity). Another important observation is that explicitness in documentation does not imply accuracy. Our RQ1 findings characterize how refactoring is documented, rather than whether the documentation accurately represents the implemented changes. Explicit refactoring terminology can make a claimed change easier to identify, but neither keyword frequency nor documentation length confirms its correctness. When documentation is misaligned with code, as illustrated in Figure 4b, this potential benefit weakens: reviewers should reconcile the stated rationale with the actual changes, and an incorrect description may misdirect their assessment. Thus, greater explicitness should not be interpreted as an unconditional documentation-quality advantage.
For researchers, this provides an insight that the cognitive impact of the explicit versus narrative documentation gap can be explored by empirical evidence to measure how reviewers process AI agents’ explanations versus traditional PR descriptions. This would determine if documentation style affects review approval.
For practitioners and tool builders, these observations motivate documentation that links stated refactoring intent to code changes and supports verification of those intentions. Moreover, agent descriptions can help guide the inspection of a change; neither the presence nor the absence of refactoring terminology should be treated as evidence that the description is accurate or matches the code.
Ensuring code-documentation alignment is critical for verifying the correctness and intent of agentic refactorings. From RQ2 and RQ3, our manual analysis of documented refactoring in PRs and actual code modifications shows some alignment cases. However, there are also discrepancies as documented refactorings by AI agents do not always correspond to code changes. Although refactoring was successful in some PRs, we found cases of misalignment between the PR documentation and the implementation. In the future, we plan to assess whether AI agents improve the accuracy of their change descriptions and to develop validation tools to detect mismatches between documentation and code and to confirm whether documentation claims align with quality outcomes. This is crucial, as reviewers of agent PRs rely on these descriptions to determine whether to approve or request changes. If the PR description does not accurately reflect the actual modifications, it can confuse reviewers, undermine trust in the agent, and complicate the maintenance of code quality. Further, we plan to assess quality before and after agentic refactoring. As shown in Figure 1, AI agents may document improvements in quality metrics. However, an empirical study is needed to validate the correctness.
For tool builders, this indicates the need to focus on creating frameworks that systematically measure code-documentation alignment, as without it, reviewers cannot reliably verify the correctness of agentic refactorings.
For practitioners, this indicates the need to state the rationale separately from the implemented instructions and, where possible, identify evidence supporting the intended benefit. Stating this rationale also gives subsequent reviewers and maintainers a basis for assessing whether a later modification retains the original objective.
For researchers, this indicates the need to distinguish the stated intent from measured quality outcomes when evaluating agentic refactoring.
Intent reporting is crucial not just for documenting what changed, but for preventing the inadvertent removal of important code improvements. Our RQ3 finding reveals that the detected refactoring operations reveal language-dependent differences between agent and human PRs. Without explicit intent reporting, reviewers may misinterpret these quality improvements as arbitrary stylistic choices or unnecessary code churn. Intent reporting is therefore important not only for documenting what changed but also for preventing reviewers from accidentally reverting or rejecting vital enhancements they did not explicitly request. Extensive documentation in agent PRs does not appear to translate into more review: RQ4 findings show that these PRs are merged faster and often without independent review. Teams should treat agent-written descriptions as claims to verify, not as evidence that a change is correct. Further, RQ3 findings show the differences in refactoring distributions between agents and human developers, but their changes may have less structural impact. This distinction is reinforced by Ottenhof et al. Ottenhof et al. (2026), who report annotation-skewed operation profiles for some agents, so maintainers should review agent refactoring PRs by explicitly checking for structural changes rather than assuming large refactoring volumes imply architectural improvement. Additionally, because agent refactorings do not consistently reduce code smells, agent-generated refactoring commits should be subjected to the same quality checks as human-generated ones.
For practitioners, teams can establish protocols that require agents to explicitly report their intent before a PR enters the human review queue to prevent the inadvertent removal of important code improvements during review.
For tool builders, the detected refactoring operation highlights the need to consider verification and priority rather than treating all refactoring PRs as equivalent review tasks. Tool builders can identify the most affected entities and dependencies and associate detected transformations with relevant checks, for example, examining inheritance relationships after class member relocation using Pull Up and Push Down refactoring operations.
For researchers and maintainers, this indicates the need to assess the nature, scope, and stated purpose of the detected transformations rather than interpret a large operation count as evidence of architectural improvement.
Faster integration of agentic refactorings does not necessarily imply more efficient review. Our RQ4 findings reveal that agent refactoring PRs are merged substantially faster than human PRs, despite receiving fewer visible review interactions. Notably, 59.4% of merged agent PRs receive no independent review or comment visible on GitHub, compared with 30.9% of human PRs. This raises questions about whether existing code review practices adequately accommodate agent-generated changes. Although developers may perform additional verification within agent interfaces or local development environments, such activities remain invisible in repository-level traces. Consequently, faster integration should not be interpreted as evidence of reduced review effort, increased trustworthiness, or improved review efficiency.
For practitioners, these findings motivate the establishment of explicit verification and review requirements for agent-generated refactorings, particularly those affecting critical components or multiple dependencies.
For tool builders, there is an opportunity to integrate evidence of agent-side verification, test execution, and human approval into PR workflows to improve the transparency and traceability of the review process.
For researchers, future studies should investigate how agentic refactoring redistributes review effort across development environments, agent interfaces, and repository platforms, rather than relying exclusively on conventional GitHub review metrics.
6 Threats To Validity
In this section, we describe potential threats to validity of our research method, and the actions we took to mitigate them.
External Validity. The first threat relates to the analysis of open-source projects. Although our dataset covers multiple programming languages, our results may not generalize to systems not considered in this study. However, the goal of this paper is not to develop a theory that applies to all systems, but rather to demonstrate that refactoring can influence PR activities. Another potential threat to external validity relates AI agents. The agent group is dominated by Devin and Copilot, so results may not generalize to other agents. Few human PRs mention code smells, so comparisons for that category are based on small numbers. Further, the rapid evolution of AI agents poses a threat to the temporal generalizability of our findings. Although newer versions of the AIDev dataset provide more recent agent-generated contributions, we selected AIDev v3 to maintain temporal comparability between human and agent PRs. While this decision reduces the risk of temporal confounding, it limits the extent to which our findings can be generalized to newer generations of AI agents. Therefore, our findings should be interpreted within the context of the agents and observation period examined. Future longitudinal studies are needed to assess the persistence of these findings as agentic software development continues to evolve.
Internal and Construct Validity. Our analysis is mainly threatened by the accuracy of the refactoring mining tool because the tool may miss the detection of some refactorings. However, previous studies Tsantalis et al. (2020) report that RefactoringMiner has high precision and recall scores compared to other state-of-the-art refactoring detection tools, which gives us confidence in using the tool. Moreover, to avoid personal bias during the manual analysis, two authors conducted each step in the manual analysis, and the results were always cross-validated. Furthermore, since refactorings can be mixed with other changes (i.e., developers make changes alongside refactorings) Murphy-Hill et al. (2012), we cannot claim that the selected refactoring conversations are solely related to the refactoring activities. To assess the effect of removing headings and checklist lines, we repeated RQ1 on the full description text. Percentages increase for both groups (e.g., 4.99 vs. 3.06 distinct patterns per PR), but the direction of the comparisons is unchanged. Two individual patterns are sensitive to this choice: “fix*” reverses (human PRs 42.8% vs. agent PRs 40.6% on the full text), and “refactor*” becomes more frequent in human PRs (15.9% vs. 8.7%), largely due to checklist items in human PR templates (e.g., a “refactor” change-type checkbox). We therefore do not interpret differences in these two patterns. Further, RQ4 does not control for repository; differences in review practices between projects may contribute to the observed differences.
Conclusion Validity. To compare between two sets of PR metrics, we use appropriate statistical procedures with p-value and effect size measures to test the significance of differences and their magnitude. A statistical test was used to measure the significance of observed differences between group values. This test does not assume that the data is normally distributed. In addition, it assumes the independence of the groups under comparison. We cannot verify whether PR requests are fully independent, as some may be reopened or a large code change may be split into several requests. To address this, we verified all PRs we sampled for the test.
7 Conclusions
AI agents have gained popularity and are widely used in many software engineering tasks. These include, but are not limited to, refactoring, testing, and code review. This paper aims to examine the code review refactoring practices between developers and AI agents, with the goal of understanding how developers identify areas for code improvement and how agents respond to their needs. Our method involves analyzing refactoring-related PRs from five coding agents, (i.e., OpenAI Codex, Devin, GitHub Copilot, Cursor, and Claude Code), focusing on refactoring goals. Our results show that (1) AI agents document their changes more extensively than humans, but mostly with generic change verbs (e.g., “add”, “create”, “modify”) rather than refactoring-specific terms, and both groups rarely name refactoring explicitly, (2)Agent PRs mention quality attributes far more often than human PRs (68.7% vs. 21.5%), especially external ones such as functionality, compatibility, and performance. These mentions describe intended benefits, not demonstrated improvements, (3) the detected refactoring operations reveal language-dependent differences between agent-authored and human-authored refactoring PRs, and (4)agent PRs are merged much faster than human PRs, but most of them (59.4% vs. 30.9%) are merged without any review or comment from someone other than their author. Our findings lay the foundation for AI-aware refactoring tools, such as automated verifiers and narrative generators, bridging human-AI collaboration. Future work in this area includes conducting a large-scale empirical study to examine cases of code-documentation alignment and misalignment.
8 Declarations
8.1 Funding
This work was not funded by any agency
8.2 Ethical approval
This work does not involve human or animal subjects and does not require IRB approval. We retain source PR links for selected examples to support verification of the analysis. Consequently, these examples remain linkable to their contributors. We limit quotations to material necessary to explain the findings, omit contributor names from the narrative, and do not use the examples to assess individual competence or performance. Usernames and avatars are redacted from screenshots. This reduces direct identification in the manuscript, but does not guarantee anonymity where the underlying PR remains identifiable through its content or source link.
8.3 Informed consent
This work does not involve human or animal subjects and does not require informed consent
8.4 Data Availability Statement
The data and results can be found in our replication package (2026).
8.5 Conflict of Interests
We have no competing/conflicting interests to report
8.6 Clinical Trial Number
Not Applicable
8.7 Declaration of generative AI and AI-assisted technologies in the writing process.
During the preparation of this work, the authors used the ChatGPT to improve the language and readability of some sections. After using this tool, the author reviewed and edited the content as needed and takes full responsibility for the content of the publication. Additionally, parts of the research pipeline, website, and replication materials were developed and debugged with assistance from Anthropic’s Claude (Claude Opus 5.5, accessed via claude.ai). The authors retained full responsibility for the design of the study, the classification rules, the inclusion criteria, and the interpretation of the results. The authors executed and reviewed all scripts and verified that the released scripts reproduce the reported results using the released dataset.