# 原文存档｜Who Guards the Gatekeepers? Human Oversight in Open-Source Development with AI Coding Agents

> 来源：arXiv 2612.34508　｜　日期：2026-12-21
> 原文链接：https://arxiv.org/abs/2612.34508
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Background: AI coding agents now open pull requests at scale in open-source projects, while merge authority remains with humans. It is unknown whether this formal authority is matched by observable human participation. Objective: We examine whether human gatekeeping in agent-assisted open-source development is substantive or nominal. Method: We propose a longitudinal mining study of how oversight work is distributed among contributors (RQ1), whether core gatekeepers identified before agent adoption remain engaged (RQ2), who resolves, delegates, or abandons merge conflicts in agent pull requests (RQ3), and how these patterns relate to downstream outcomes (RQ4). Because a conflict blocks integration until someone acts, we treat it as a forcing event that makes otherwise latent oversight observable. Preliminary Results: We identified 369 candidate repositories from CodAGE, assessed agent identification rules on stratified samples (88–100% precision), and found time-dependent missing fields in CodAGE that would bias longitudinal analyses. Conclusion: The design provides an operational basis for distinguishing nominal gatekeeping authority from actual human participation, reporting associations rather than causal effects.

#### Index Terms:

### I Introduction

AI coding agents are entering open-source software development at an unprecedented scale. As of August 2025, the AIDev dataset catalogs 932,791 agent-authored pull requests (PRs) submitted by five major agents (i.e., OpenAI Codex, Devin, GitHub Copilot, Cursor, and Claude Code) across 116,211 GitHub repositories [1]. Complementing this PR-level view, SWE-chat captures interaction traces from real open-source developers using coding agents in the wild: as of September 2026, the dataset includes nearly 18,000 sessions and over 229,000 user prompts [2]. The data reveals a strongly bimodal distribution of coding modes: in 41% of sessions, agents author virtually all committed code, while in 25% humans write all code themselves; users push back against agent outputs through corrections, failure reports, or other interventions in 50% of all turns [2].
Such interventions carry a cost: requirements that users state only after the agent has started editing are followed by about twice as much invalidation of agent-written code as matched edits without a new requirement [3].
Industry-scale data confirm this shift: one in three pull requests on GitHub now involves an agent [4].

Yet the introduction of agents has dramatically lowered the cost of producing code while raising the cost of evaluating it [5]. This asymmetry is reshaping the situation faced by open-source maintainers. Empirical evidence documents the effect clearly: in a large-scale analysis of 33,596 agent-authored PRs, 61.38% received no recorded review activity, and among those that were reviewed, 71.58% of review comments were authored by agents rather than humans [6]. When agent PRs trigger human intervention, the required review effort exceeds that of human-authored PRs: the median review duration reaches 42.9 hours, roughly twice that of human-authored PRs (22.2 hours), and involves substantially more code churn [7].

These figures reveal a surface paradox. On one hand, aggregate human oversight coverage is declining. On the other hand, existing research shows that humans retain final authority: in a study of PR lifecycle partitioning, agents initiate over 96% of operational steps, yet terminal merge authority remains almost exclusively in human hands [8]. In other words, humans remain the defacto gatekeepers.

Presence, however, does not imply substance. Existing work answers whether human oversight occurs, but leaves four deeper questions open. First, as the share of agent PRs grows, is oversight activity becoming more concentrated among fewer contributors or spreading across more, i.e., is the distribution of oversight changing (RQ1)? Second, are the core gatekeepers that repositories depend on, namely their most active reviewers and merge decision-makers, showing signs of fatigue, withdrawal, or attrition under agent pressure (RQ2)? Third, and most fundamentally: when merge conflicts arise as unavoidable pressure moments, do those nominally responsible for oversight personally intervene, or do they delegate resolution back to agents or abandon it altogether (RQ3)? Fourth, does the presence or absence of substantive human intervention produce measurable differences in downstream engineering outcomes (RQ4)?
The answers bear directly on whether current governance mechanisms are sufficient to ensure substantive human oversight as agent adoption continues to grow.

This paper proposes a research design to answer these questions. We treat merge conflict events as forcing events for human oversight. Parallel agent modifications to the same repository structurally produce conflicts: the AgenticFlict dataset identifies a 27.67% conflict rate across 142,000 agent PRs. It extracts over 336,000 fine-grained conflict regions, establishing that conflicts are a routine by-product of agentic collaborative development rather than an anomaly [9]. Crucially, resolving a conflict requires an explicit human decision before integration can proceed, providing an observation window that makes the ordinarily latent question of whether oversight occurs empirically tractable. By longitudinally tracking changes in the distribution of oversight activity, the behavioral evolution of core gatekeepers, and patterns of substantive intervention at conflict moments, our research design aims to answer a single central question: in the era of AI coding agents, is human gatekeeping genuine, or a nominal transition in name only?

### II Related Work

A series of recent studies has examined agent PRs, measuring the frequency and types of human interventions [7], how authors review comments [6], how agents and humans divide work across the PR lifecycle [8], and why agent PRs are merged or rejected [10]. These studies provide the background for our work, but they take the individual PR as the unit of analysis and describe the situation at a single point in time. Takerngsaksiri et al. found that merged agent PRs are more likely than human PRs to require follow-up fixes, and that most of these fixes are made by the same agent [11]. This is close to our RQ4, but they concern fixes after merging rather than intervention at the moment of conflict. The study closest to ours is Yu et al.’s longitudinal work, which found that reviewers who repeatedly review agent PRs show rising approval rates and fewer inline comments [12]. That study focuses on individual reviewers’ review intensity; it does not examine how oversight work is distributed among humans, nor does it identify core gatekeepers before agents arrive and track their retention, which is what our RQ1 and RQ2 aim to add.

Before the arrival of agents, Wessel et al. used a regression discontinuity design and found that after projects adopted a code review bot, the number of monthly merged PRs increased and communication among developers decreased [13]. Like that study, we compare changes before and after the point at which a tool is adopted; unlike bots, however, agents write code and open PRs on their own.
In our prior work, a staggered difference-in-differences analysis of repositories adopting agents found suggestive evidence that fewer distinct human accounts stand behind each PR after adoption, with no detectable decline in the share of newcomers [14]. That study asks who contributes; this paper asks who oversees.
Research on core developers and review workload shows that both the work and the reviews in open source projects are concentrated in a small number of people [15], [16], which provides the basis for our definition of core gatekeepers and our concentration measures; these studies, however, predate the arrival of agents. Among popular projects that have AI contribution policies, 74% require a human in the loop [17], yet empirical work has not examined whether these requirements translate into actual oversight.

Merge conflicts are a classic problem in collaborative development, and prior work has characterized both the nature of conflicts and the strategies used to resolve them [18]. In the era of agents, AgenticFlict used merge simulation to find that 27.67% of agent PRs have conflicts [9]; we follow its pipeline to identify abandoned conflicts. The work closest to ours is Campos Junior and Murta, who attributed conflict resolutions in agent PRs to agents or humans and found that humans committed 96.1% of conflicting merges [19]. We follow their method to identify resolved conflicts and, building on it, further distinguish whether the human resolver is a core gatekeeper and include abandoned conflicts, which their study could not observe. The two directions they list as future work, the relationship between conflict-handling patterns and PR outcomes and longitudinal analysis [19], align precisely with our RQ3 and RQ4.

### III Research Design

#### III-A Data and Sampling

#### Data source.

We use CodAGE as our sampling frame [20]. CodAGE extracts events attributable to AI coding agents from the public GitHub event stream recorded by GH Archive [21], covering 16 agents and 10 event types from January 1, 2024 to April 15, 2026. Compared with AIDev, whose collection ends in August 2025 [1], CodAGE extends the observation period by roughly eight months and is derived from a continuous, hourly archived event stream, which makes it better suited to longitudinal analysis. CodAGE is used only to select the repositories under study; all PR, review, and merge data required for the analysis will be collected anew for the sampled repositories through the GitHub REST API.

#### Agent identification.

CodAGE prioritizes recall in its agent attribution, and its author explicitly notes that it contains false positives [20]; we therefore define our own identification rules. The content of event payloads is determined by GitHub and may change at any time [21], and CodAGE notes that some payloads are truncated at the source [20].
We further find that from November 2025 onward, the PR body and author fields are empty in 100% of PullRequestEvent records in CodAGE.
Rules relying on these fields would artificially break agent activity over time. Our rules therefore use only the two fields that remain available throughout the observation period: the login of the account that opened the PR and the branch prefix (Table I). The rules cover six agents whose primary activity is opening PRs; review-only agents (e.g., CodeRabbit) are not counted as authors of agent PRs. Claude Code leaves its signature only in the PR body and cannot be reliably identified, so it is excluded. We stratified by rule and by period (before and after October 2025), sampled 30 PRs per stratum, and checked them against the author and body returned by the GitHub API. Rules based on bot logins were correct for all accessible sampled PRs; the branch-prefix rules for Codex and Cursor reached a precision of 93% and 88%, respectively. To control for these false positives, the main analyses will be repeated on the subset of agents identified by bot login only.

TABLE I: Agent identification rules, matching agent-authored PRs in CodAGE, and precision on a stratified validation sample

| Agent |
| Signal |
| PRs |
| Precision |
| Codex |
| codex/ |
| 1,932,629 |
| 93% (41/44) |
| Copilot |
| login + copilot/ |
| 620,262 |
| 100% (52/52) |
| Cursor |
| cursor/ |
| 165,474 |
| 88% (29/33) |
| Devin |
| login |
| 50,530 |
| 100% (40/40) |
| Jules |
| login |
| 11,095 |
| 100% (40/40) |
| Amazon Q |
| login |
| 1,204 |
| 100% (51/51) |
| xxx/: branch prefix; login: the agent’s bot account. |

#### Repository selection.

Of the 554,318 repositories with at least one agent PR, we retain those with at least 20 agent PRs (22,294), those with agent activity in at least three distinct months (7,361), and those whose first agent PR, denoted t0t\_{0}, falls between January and October 2025 (4,814). The last condition guarantees an observation period of at least six months after t0t\_{0} for every repository. We then exclude repositories that are no longer accessible, are forks, or are archived (leaving 3,429), and require at least 100 stars to exclude personal and short-lived projects, yielding a final sample of 369 repositories. In the full study, we will additionally require sufficient merged-PR activity within six months before and after t0t\_{0} to ensure that enough human oversight activity can be measured.

#### III-B Measures and Analysis

#### Unit of analysis and definitions.

For each sampled repository, we collect all PRs, reviews, review comments, and merge records within the observation period, and identify agent PRs among them using the rules in Section III-A. We define three types of actions as oversight actions: submitting a PR review (approval, change request, or comment), writing a review comment, and performing a merge.
Actions by bot accounts are excluded. Because most agent PRs are opened from the developer’s own account (Table I), actions by the account that opened a PR, e.g., merging one’s own PR, are reported separately rather than counted as oversight; we repeat the main analyses with these actions included.
The analysis uses months as the time unit and takes each repository’s first agent PR, t0t\_{0} (see Section III-A), as the reference point, comparing the six months before and after it. Because repositories choose when to adopt agents, and this choice is intertwined with other concurrent changes, we report associations and temporal trajectories only and make no causal claims.

#### RQ1: Distribution of oversight.

For each repository and month, we compute the Gini coefficient of oversight actions across human contributors as the primary measure of concentration; prior work has used the same measure to quantify the concentration of review workload [16]. A Gini coefficient of “0” means that all contributors perform the same amount of oversight, and “1” means that all oversight is performed by a single person. We also report the number of active overseers and the share of the top kk overseers. Repository-months with fewer than three active overseers are excluded from the concentration analysis to avoid unstable estimates. We first plot concentration trajectories relative to t0t\_{0}. We then fit a regression at the repository-month level that compares each repository only with itself over time and removes time trends shared by all repositories, to test the association between the monthly share of agent PRs and oversight concentration. We do not presuppose a direction of change; instead, we test two opposing hypotheses: oversight becomes concentrated among fewer people (H1a), or it spreads across more people (H1b).

#### RQ2: Behavior of core gatekeepers.

We define core gatekeepers using data from the six months before t0t\_{0}: we rank contributors by their number of oversight actions in descending order and take the smallest group that cumulatively accounts for 80% of all oversight actions in the repository. This heuristic originates from the observation that a small core of developers performs most of the work in open source projects [15] and has been used in subsequent research to identify core developers [22]; in classic open source projects, core developers are also responsible for reviewing code changes [15]. Because this definition is fixed before agents arrive, it does not depend on the results of RQ1. For each core gatekeeper, we track four monthly indicators: workload (number of oversight actions), responsiveness (time from PR opening to the first human review), review depth (average number of comments per reviewed PR and the share of change requests), and retention. For retention, following turnover research that identifies leavers by a period of inactivity [23], we consider a gatekeeper to have left if they perform no oversight action for 90 consecutive days after t0t\_{0}. We examine three contrasts: the change within the same person before and after t0t\_{0}, the difference between core gatekeepers and other contributors, and the difference in the same person’s behavior toward agent PRs versus human PRs.
We test the expectation that after t0t\_{0} core gatekeepers respond more slowly, review less deeply, and leave at a higher rate than other contributors; if these differences do not appear, the expectation is refuted.

#### RQ3: Intervention at conflict moments.

We identify conflicts along two paths. For resolved conflicts, we follow prior work by locating conflicting merge commits in agent PR branches and reproducing the merges to identify the resolver [19]; building on this, we further distinguish whether the resolver is a core gatekeeper identified in RQ2. For agent PRs that were closed without being merged, we follow the AgenticFlict pipeline by reconstructing the target branch at the time of closure and simulating the merge to determine whether the PR was still in conflict when it was closed [9]. This brings abandonment, which prior work could not observe, into the analysis. Each conflict is thus assigned one of five outcomes: resolved by a core gatekeeper, resolved by another human, resolved by the agent that opened the PR, resolved by another agent, or left unresolved with the PR closed. In addition, when a human instructs an agent in a comment to resolve the conflict and the agent subsequently commits the resolving merge commit, we label the case as delegation, to distinguish it from resolution initiated by the agent itself. If the oversight of core gatekeepers is substantive, we expect the share of conflicts they resolve personally or delegate through explicit instruction to be no lower than their share of routine oversight actions;
if conflicts are mostly abandoned, this is consistent with a nominal-gatekeeping interpretation.

#### RQ4: Downstream outcomes of different interventions.

For each conflicting PR in RQ3, we measure four outcomes: whether it is eventually merged, the time from the emergence of the conflict to the merge, whether it is reverted within 30 days after merging, and whether it runs into a conflict again. Reverts are commonly used to back out problematic changes, and in open source projects the median time from commit to revert is 1 to 12 days [24]; we therefore use a 30-day window. We compare these outcomes across resolver categories, controlling for PR size, agent type, and repository. We expect conflicts resolved personally by core gatekeepers to have a higher merge rate and a lower post-merge revert rate; if no difference appears, the identity of the intervener is unrelated to downstream outcomes.

#### III-C Threats to Validity

#### Construct validity.

First, we can only observe oversight that leaves traces on GitHub; oversight that takes place in chat channels or through local testing cannot be captured, and the number of reviews does not equal their quality. We therefore do not rely on counts alone but also include indicators such as review depth and the share of change requests; in future work, we plan to survey and interview core gatekeepers to examine to what extent these traces reflect actual oversight effort. Second, a PR that is still in conflict when it is closed was not necessarily closed because of the conflict. We will randomly sample such PRs, manually read their discussions to estimate the share closed because of the conflict, and report a sensitivity analysis for the abandonment category accordingly. Third, the account that commits a conflict resolution is not necessarily the actual resolver; for example, a human may commit an agent-generated resolution under their own name, and resolutions performed through rebase cannot be observed.
Commit histories thus record who committed a decision rather than who made it, and only the decisions that survive to a commit [25].
We will report commits carrying an agent co-author trailer as a separate agent-assisted category and, following prior work, treat our observations as a lower bound on conflict resolution activity [19].
Similarly, for agent PRs opened by a bot account, the developer who invoked the agent may review or merge it; where the invoking developer can be identified, we treat their actions in the same way as actions by the PR’s opener.
Fourth, core gatekeepers are defined by counts, whereas network-based definitions may better reflect developers’ own perceptions [26]; we will repeat the analysis with alternative thresholds of 70% and 90% and leave network-based definitions to future work. We describe the handling of agent identification errors in Section III-A.

#### Internal validity.

Whether and when a repository adopts agents is self-selected, and other concurrent changes (e.g., maintainer turnover unrelated to agents) may also affect the trends we observe. We make no causal claims; in addition, the two contrasts in Section III-B (between core gatekeepers and other contributors, and between the same person’s behavior toward agent PRs and human PRs) can partly separate agent-related changes from repository-wide changes.

#### External validity.

The sample includes only public GitHub repositories with at least 100 stars and covers six agents, excluding Claude Code; the observation period also falls within a phase of continual updates to agent tools.

Our findings may therefore not apply to other platforms, other agents, or later forms of these tools, and what agents produce also depends on how they are configured [27], which repository traces do not reveal. We will report results separately for each agent; the CodAGE collection script can be extended to new time periods, which facilitates future replication and extension.

#### Research ethics.

This study uses only public data, all results are reported at the aggregate level, and no individual is named in the paper.

### IV Expected Contributions

This study aims to make three methodological contributions to the empirical study of human oversight in agent-assisted open-source development. First, rather than attributing oversight activity after the fact, we identify core gatekeepers from pre-adoption data, which allows us to track whether the individuals repositories depend on remain engaged as agent PRs accumulate. Second, we treat merge conflicts as forcing events that make otherwise latent oversight decisions empirically observable: because a conflict blocks integration until someone acts, it provides an observation window that prior work, focused on routine PR activity, has not exploited. Third, by including PRs closed without merging, we bring conflict abandonment into the analysis, a category that existing studies could not observe.
In our preliminary work, we established a reproducible repository selection procedure, assessed the precision of our agent identification rules, and found time-dependent missing fields in CodAGE’s PullRequestEvent data that would bias longitudinal analyses if left unaddressed (see Section III-A).

Building on this framework, this study expects to provide empirical evidence on how human oversight changes as coding agents become more widespread.
Different observed outcomes support different interpretations: oversight may become more concentrated, more dispersed, or remain stable; core gatekeepers may remain engaged or gradually withdraw; and conflicts may be resolved directly by humans, delegated to agents through explicit instruction, or left unresolved with the PR closed. We do not presuppose that agent adoption strengthens or weakens oversight; instead, we characterize these patterns and their associations without making causal claims. These dimensions provide observable evidence of oversight behavior rather than a direct measure of oversight quality. Such evidence can inform the sustainable engagement of maintainers, repository governance, and the design of human-agent collaboration mechanisms that support substantive human oversight.

### V Open Questions for Discussion

Beyond the four questions this study sets out to answer, we would like to discuss the following three questions with the community.

#### When does delegation constitute meaningful oversight?

Our design treats a human’s explicit instruction to an agent to resolve a conflict as human involvement. However, issuing an instruction does not mean that the human checks the resolution the agent produces. To what extent must humans be involved for oversight to count as substantive?

#### Who oversees AI reviewers?

Prior work found that among agent PRs that receive reviews, 71.58% of review comments are written by agents rather than humans [6], and cases in which one agent reviews code written by another agent have also been systematically documented on GitHub [28]. As agents take on a growing part of code review, human responsibilities may shift from reviewing code directly to evaluating the assessments produced by agents. When the object of human oversight is other agents rather than the code itself, how should oversight be defined and measured?

#### How do maintainers perceive their responsibility?

Activity records on GitHub cannot reveal whether maintainers consider themselves responsible for agent-generated contributions. How do their perceptions of responsibility, trust, and control shape whether they intervene personally, delegate to an agent, or simply approve a change?
