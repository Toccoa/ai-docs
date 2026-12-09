# 原文存档｜When AI Agents Fall Short: Evaluating Computer-Use Agents for Nonvisual Interaction

> 来源：arXiv 2612.07780　｜　日期：2026-12-04
> 原文链接：https://arxiv.org/abs/2612.07780
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Existing evaluations of computer-use agents (CUAs) largely rely on predefined benchmark tasks and end-to-end success metrics, offering limited insight into everyday use. They seldom consider accessibility, leaving it unclear how effectively CUAs support blind screen-reader users navigating visually complex applications. We present a human-centered evaluation grounded in real-world interaction data from a three-week diary study with 88 blind screen-reader users. Using OLLA, a screen-reader-accessible CUA prototype, participants issued 1,258 commands across 12 desktop applications. We evaluated five CUAs on these participant-generated commands using task outcomes, step-level progress, and execution traces, complemented by interviews. The best-performing agent completed 52.5% of commands, while its partially completed attempts achieved 68.3% of required steps on average. Failures involved interface grounding, constraint tracking, and task termination; participants also emphasized contextual explanations, situated assistance, and control over agent actions. These findings motivate human-centered, accessibility-aware evaluations that assess not only task completion but also the reliability and usefulness of agents in blind users’ everyday computer interaction.

### 1 Introduction

Computer-use agents (CUAs) are emerging as a promising paradigm for automating everyday computer tasks through natural-language interaction. Their capabilities are commonly assessed using benchmarks such as OSWorld (Xie et al., 2024), WebArena (Zhou et al., 2024), and VisualWebArena (Koh et al., 2024), which evaluate agents on predefined tasks across desktop and web environments. While these benchmarks provide standardized and reproducible assessments of agent performance, they primarily emphasize end-to-end task completion and offer limited insight into how agents perform on tasks arising from users’ everyday workflows, what progress they make before failing, and the underlying causes of these failures.

These limitations are consequential for blind screen-reader users, who rely on nonvisual interaction to navigate visually complex computer applications. Prior accessibility research has documented challenges in navigating deceptive web content (Kodandaram et al., 2023), obtaining reliable assistance from AI tools and accessibility forums (Kodandaram et al., 2026b), and interacting with heterogeneous application interfaces. LLM-powered assistive systems have demonstrated the potential to simplify screen-reader interaction through natural-language commands (Kodandaram et al., 2024; Ghosh et al., 2024). More recently, A11y-CUA (Gubbi Mohanbabu et al., 2026) demonstrated differences between conventional agent interactions and assistive-technology-mediated workflows. Nevertheless, understanding how CUAs perform in blind users’ everyday computer activities, including where they fail and what assistance users need beyond automation, remains an important evaluation challenge.

To investigate these gaps, we revisit our previously published study (Kodandaram et al., 2026a), presenting a human-centered evaluation grounded in real-world interaction data collected through a three-week diary study with eight blind screen-reader users. Using 1,258 participant-generated commands across 12 desktop applications, we evaluate five CUAs through task outcomes, step-level progress, and execution-trace analysis,
complemented by participant interviews. Our findings reveal limitations in task completion, recurring execution failures, and user needs for assistance beyond automation, highlighting the importance of accessibility-centered evaluations that capture both agent reliability and the quality of assistance in everyday computer interaction.

### 2 Evaluation Methodology

Human-centered data collection. We conducted an IRB-approved, three-week diary study with eight blind screen-reader users who used OLLA, a screen-reader-accessible CUA prototype, during their everyday Windows desktop activities. Participants issued 1,258 natural-language commands across 12 applications, representing 304 normalized task intents (Appendix A, Figure A1). For each interaction, we collected the user command, screenshots, UI trees, model responses, generated actions, and execution histories.

Cross-model evaluation. OLLA used GPT-5 during the diary study. To evaluate additional CUAs, we replayed the participant-generated commands using Claude Sonnet Computer Use, Gemini 2.5 Computer Use, UI-TARS, and Qwen3-VL. Each command was independently executed in a fresh application instance, while the system prompt, interface observations, action schema, and execution environment were held consistent across models.

Outcome and failure analysis. Four human annotators constructed reference task steps and classified each execution as success, partial completion, or failure (Krippendorff’s α=0.84=0.84). For partially completed tasks, we measured step-level progress as the proportion of required steps successfully executed before breakdown. We further examined execution traces to identify recurring failure mechanisms and analyzed post-study interviews to understand participants’ expectations of CUAs beyond task automation.

### 3 Results and Discussion

Performance Outcomes.
GPT-5 achieved the highest task success rate (52.5%), followed by Claude Sonnet (48.5%), although their difference was not statistically significant (p=.071p=.071). Across models, 33.3–34.9% of attempts resulted in partial completion, with agents completing 53.0–68.3% of required steps on average before failing. These findings demonstrate that substantial intermediate progress does not necessarily translate into successful task completion. Model-wise and application-level results are presented in Appendix B (Figure B1).

Recurring execution failures. Across 3,489 unsuccessful executions, 22.6% involved ungrounded actions and 20.7% involved failures to discover
hidden interface paths. Among 2,148 partially completed executions, 22.4% involved lost user constraints, while 19.1% exhibited termination-recognition failures.
These categories are nonexclusive. These failure modes (Appendix C, Figure C1) illustrate why task success alone cannot fully characterize agent reliability.

Beyond task automation. Participant interviews highlighted blind users’ needs for interface explanations, situated troubleshooting, workflow learning, and control over consequential actions (Appendix D, Figure D1). Together, these findings motivate human-centered, accessibility-aware evaluations that consider task outcomes, intermediate progress, failure mechanisms, and assistance beyond automation. Further analyses and implementation details are available in our paper published in the EMNLP 2026 main conference proceedings (Kodandaram et al., 2026a).
