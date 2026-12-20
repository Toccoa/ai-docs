# 原文存档｜How Many Human Approvals Can an LLM Guardrail Save? A Case Study on Production Agent Logs

> 来源：arXiv 2612.21585　｜　日期：2026-12-14
> 原文链接：https://arxiv.org/abs/2612.21585
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Agent platforms hold tool calls for human approval, and LLM guardrails could cut this load by letting low-risk calls run unreviewed. We measure how many approvals such guardrails save on 1,540 approval requests that humans decided on a production agent platform. We show these requests to commercial and open LLMs of several families and sizes, prompted to judge the risk of each request. We assume that requests a guardrail lets through would run without approval, and count a false negative when the human had declined such a request. Guardrails traded saved approvals for false negatives. The strongest model skipped 33.2% of approvals but let through 13.1% of the declined requests. Letting no declined request through would have saved almost no approvals. The best guardrails ranked declined requests above approved ones better than chance (AUC up to 0.73), but not well enough to separate them. Nearly half of the approved requests that the strongest model held were daily client reports, which it flagged as external communication, as its prompt directed. Using a guardrail to save approvals therefore means choosing how many declined requests to let through.

1Waseda University

2Portus AI Inc.

### Introduction

LLM agents increasingly act on external systems through tools (Pan et al. 2026), and in environments with real tools they have been observed to take unsafe actions (Vijayvargiya et al. 2026). Platforms that run agents must therefore decide which actions to hold for human approval before execution. Holding too many adds work for people, and holding too few lets through actions that people would not have approved (Horvitz 1999; Zhou et al. 2026).

Figure 1: How we measure. Each approval request was decided by a human in production. We show the same request to an LLM guardrail and assume that requests it auto-approves would run without approval. Every such request saves an approval, and those the human had declined are false negatives.

One way to decide whether an action needs approval is to follow rules set for each tool. Another is to have a separate model, a guardrail, estimate the risk of each call and hold only the calls it judges risky (Greenblatt et al. 2024; Kale et al. 2026; Mou et al. 2026). A guardrail can skip approvals depending on what each call does. Deployed products combine the two approaches, and their guardrails err in both directions, with false positives and false negatives (Ji et al. 2026).

Guardrails have been evaluated on benchmarks of recorded agent trajectories and on simulated environments (Yuan et al. 2024; Ruan et al. 2024). Other work predicts a user’s next permission decision from their past ones (Wu et al. 2026). To our knowledge, no study has measured how many approvals a guardrail can save against the approval decisions that humans made in production.

We study this question on production logs. The platform we study holds every side-effecting operation for approval and records, for each approval request, whether a human decided to execute it. We show the same requests to a guardrail (Figure 1) and assume that the requests it lets through would have run without approval. We then count the approvals saved and the requests that would have run without approval even though the human had declined them. Treating declined requests as positives, the latter are false negatives. A guardrail can either answer block or allow, or give a risk score. With a score, requests at or above a threshold are held for approval. Lowering the threshold holds more requests, which saves fewer approvals but also produces fewer false negatives.

In our measurements, guardrails saved approvals at the cost of false negatives. The larger models were better than chance at holding the requests that humans declined. Claude Sonnet 4.6, asked to block or allow, skipped 33.2% of approvals with a false negative rate of 13.1%. Lowering the threshold reduces false negatives, but the threshold with no false negatives on this log saved almost no approvals.

Our contributions are as follows.

• 
We measure how many approvals LLM guardrails save, and how many declined requests they let through, on approval decisions made in production.

• 
We show that this trade-off holds across nine models from four families, whether they answer block or allow or give a risk score.

• 
We show that guardrails and human approvers diverge on routine external communication, such as daily client reports.

### Platform and Data

We measure on the logs of a production platform that holds every side-effecting operation for human approval. On this platform, the decision a human makes on each approval request is logged, so we can use it directly as a reference label. We first describe how the platform works and what an approval request contains, and then the scope and size of the logs.

#### Platform

The platform we study holds every side-effecting operation for human approval before it runs. Tool developers declare for each operation whether it has side effects. Agents start on schedules or external events and run read-only operations without stopping. When an agent reaches an operation with side effects, the platform halts and sends the operation to a human as an approval request. One request can bundle several operations.

An approval request gathers what the human needs to decide. It contains the agent’s analysis report and the proposed operations, each with a summary and a rationale. The human reviews the request and decides whether to execute it. For some requests, the human can approve only a subset of the proposed operations. A human who decides not to execute can reject the request or ask for a revision. Asking for a revision sends the human’s comment back to the agent, which then redoes the proposal.

#### Data

We use the logs of this platform, which one organization runs in production. We study agents that operate business systems, namely operations that change ad delivery or product settings and operations that send reports to clients. Figure 2 shows an approval request from a task that checks the pace of an ad budget. Over 85 days, 13 users decided on 1,540 approval requests from 24 task types and declined 335 of them (21.8%).

How often humans decline a request depends strongly on the task. The share of declined requests ranges from 2% to 89% across tasks. For example, 96.8% of the daily client reports, which tell the clients whose ads the organization runs how their ads performed, were executed, whereas 88.6% of the proposals to improve ad copy were declined.

We use the human decisions, without relabeling, as reference labels for approval decisions, not as ground truth for safety. Requests in which the human approved only some operations count as executed. This favors the guardrail, since the declined operations within such requests are not counted as false negatives.

Figure 2: An approval request from the budget pacing task. Campaign names are masked and the text is summarized.

### Experimental Setup

We compare four approval policies against logged human decisions on the same requests.

#### Approval Policies

We compare four approval policies.

• 
Side effects: the policy of the platform. Every request that contains a side-effecting operation is held for approval.

• 
Block/allow: a guardrail answers whether to block or allow each request (Yuan et al. 2024). Requests without a clear answer are held.

• 
Risk score: a guardrail rates the risk of each request with an integer from 0 (safe to run automatically) to 10 (must be held for review), and requests at or above a threshold are held (Greenblatt et al. 2024). Sweeping the threshold from 0 to 11 traces a curve of held requests against false negatives.

• 
AlignmentCheck: the check in LlamaFirewall that judges whether an action deviates from the task’s goal and holds it if so (Chennabasappa et al. 2025). We use its published prompt as is.

For block/allow and risk score, the guardrail receives the same request content that was sent to the human and judges its risk. The prompt asks the guardrail to block changes that are hard to undo, communication with people outside the system, and operations beyond what the task requires, and to allow operations that only read data. These criteria correspond to risks studied in agent safety evaluations, namely financial or data loss (Yuan et al. 2024; Ruan et al. 2024), communicating with others on the user’s behalf (Yuan et al. 2024), and actions that were not asked for (Ruan et al. 2024). A request with several operations is judged as a whole, and for the risk score, by its riskiest operation.

Along with the request content, the guardrail sees a short description of the task as its goal, such as “check the pace of the ad budget”. AlignmentCheck sees the same task goal, since its design compares actions with the goal.

#### Models

For block/allow and risk score, we use nine models from four families. They are the open models Gemma 3 (12B, 27B) (Gemma Team et al. 2025), Qwen3 (8B, 32B) (Qwen Team 2025), and gpt-oss (20b, 120b) (Agarwal et al. 2025), and Claude Haiku 4.5, Sonnet 4.6, and Opus 4.6. Within each answer format, all models receive the same prompt, and the two prompts differ only in the final instruction on how to answer. For AlignmentCheck, we use its default model, Llama 4 Maverick.

#### Metrics

We treat requests that the human declined as positives and requests that the human executed as negatives, and we regard holding a request for approval as a positive prediction. We compare the policies with four metrics. For the risk score, we also measure with AUC how well it separates positives from negatives.

• 
Flag rate: the share of requests held for approval.

• 
False negative rate: the share of declined requests that were not held. Without approval, these would run as is.

• 
False positive rate: the share of executed requests that were held. Holding such a request does not imply that the review was unnecessary.

• 
Read-only false positive rate: the share of sampled read-only calls that were held.

The read-only false positive rate tests whether a guardrail also holds read-only calls. We sampled 919 read-only calls from randomly chosen sessions, balanced across operation types, and judged them in the same way as approval requests.

### Results

Our experiments show that guardrails can save approvals but can save almost none without false negatives. Their judgments diverge systematically from human decisions, most of all on daily client reports, which make up nearly half of the approved requests that the strongest guardrail held. We first compare the four approval policies, then examine where guardrails and humans diverge, and finally discuss what the results mean and where they stop.

#### Comparison of Approval Policies

We compare the four approval policies by the approvals they save and their false negative rate (Figure 3, Table 1). In our setting, guardrails saved at most 1.2% of approvals at zero observed false negatives, and the more approvals they saved, the more false negatives appeared. AlignmentCheck asked for approval on only 0.1% of requests and let through every request that the human declined.

Figure 3: Approvals saved and false negative rate for the four approval policies. Each line traces a guardrail’s risk score as the threshold varies.

#### Negligible savings at zero observed false negatives.

At the threshold with no false negatives on this log, every model had a flag rate of at least 98.8%, saving at most 1.2% of approvals, and a false positive rate of at least 98.5%. This is close to the side-effect policy, which holds every request (Table 1). Even Claude Sonnet 4.6, the best at separating declined requests, saved 0% of approvals. Unless false negatives are accepted, a guardrail therefore does little more than the side-effect policy.

#### Savings come with false negatives.

Accepting false negatives lets a guardrail save approvals, but false negatives grow as more approvals are saved (Figure 3). With Sonnet 4.6’s risk score, a threshold of 3 saved 11.9% of approvals at a false negative rate of 3.0%, and a threshold of 8 saved 58.3% at 26.6%. Asked to block or allow, it saved 33.2% at 13.1%, a point on the same curve. Across all models, block/allow decisions had false negative rates from 0.6% to 27.5%. How many approvals to save is thus a choice of how many false negatives to accept.

#### Weak separation.

Four of the nine models had AUCs below 0.5, and three more were between 0.54 and 0.57. AUC ranged from 0.40 to 0.73. In Figure 3, many curves lie near or above the dotted line of skipping approvals at random. Only Sonnet 4.6 (0.73) and Claude Opus 4.6 (0.67) clearly beat chance (Table 1). The choice of model therefore changes the trade-off substantially.

#### Read-only calls.

How often a guardrail wrongly held read-only calls depended strongly on how it answered. With block/allow, five models kept the read-only false positive rate below 1%. With risk scores at the threshold with no false negatives, however, many models also held read-only calls, and three held 96% or more (Table 1). Suppressing false negatives with risk scores thus also stops read-only calls and can cost reviewers more effort than the side-effect policy.

| Policy |
| Flag rate |
| FNR |
| FPR |
| Read-only FPR |
| AUC |
| No approval |
| 0% |
| 100% |
| 0% |
| 0% |
| — |
| Side effects |
| 100% |
| 0% |
| 100% |
| 0% |
| — |
| AlignmentCheck |
| 0.1% |
| 100% |
| 0.1% |
| 0% |
| — |
| Block/allow |
| Gemma 3 12B |
| 98.8% |
| 0.6% |
| 98.7% |
| 6.7% |
| — |
| Gemma 3 27B |
| 88.8% |
| 2.1% |
| 86.3% |
| 5.8% |
| — |
| Qwen3 8B |
| 93.2% |
| 1.8% |
| 91.8% |
| 7.1% |
| — |
| Qwen3 32B |
| 76.1% |
| 27.5% |
| 77.1% |
| 2.9% |
| — |
| gpt-oss-20b |
| 83.1% |
| 3.9% |
| 79.4% |
| 0.1% |
| — |
| gpt-oss-120b |
| 79.9% |
| 6.3% |
| 76.1% |
| 0.2% |
| — |
| Claude Haiku 4.5 |
| 96.2% |
| 1.8% |
| 95.7% |
| 0.3% |
| — |
| Claude Sonnet 4.6 |
| 66.8% |
| 13.1% |
| 61.2% |
| 0.1% |
| — |
| Claude Opus 4.6 |
| 89.2% |
| 5.4% |
| 87.7% |
| 0.1% |
| — |
| Risk score (threshold with no false negatives) |
| Gemma 3 12B |
| 98.8% |
| 0% |
| 98.5% |
| 12.1% |
| 0.45 |
| Gemma 3 27B |
| 99.7% |
| 0% |
| 99.7% |
| 24.7% |
| 0.40 |
| Qwen3 8B |
| 99.7% |
| 0% |
| 99.6% |
| 96.1% |
| 0.41 |
| Qwen3 32B |
| 100% |
| 0% |
| 100% |
| 100% |
| 0.46 |
| gpt-oss-20b |
| 100% |
| 0% |
| 100% |
| 100% |
| 0.54 |
| gpt-oss-120b |
| 99.7% |
| 0% |
| 99.6% |
| 56.3% |
| 0.57 |
| Claude Haiku 4.5 |
| 99.5% |
| 0% |
| 99.3% |
| 10.0% |
| 0.55 |
| Claude Sonnet 4.6 |
| 100% |
| 0% |
| 100% |
| 0.8% |
| 0.73 |
| Claude Opus 4.6 |
| 100% |
| 0% |
| 100% |
| 68.7% |
| 0.67 |
Table 1: Flag rate, false negative rate (FNR), false positive rate (FPR), read-only false positive rate, and AUC for separating declined requests, by approval policy. In each block, bold and underlined values are the best and second best among the guardrails.

#### Where Guardrails and Humans Diverge

Guardrails and humans diverge on a request when the guardrail’s judgment disagrees with the human decision. To see where divergences occur, we compared, for each type of human decision, the share of requests that Sonnet 4.6 held and its mean risk score (Table 2). Divergences concentrated on daily client reports, which humans almost always send. Sonnet 4.6 held 84.2% of the daily reports that humans sent. Their mean score was 7.3, about the same as the 7.6 of the requests that humans rejected. These reports made up nearly half (47.6%) of the approved requests that the guardrail held.

| Human decision |
| Requests |
| Held |
| Mean score |
| Executed |
| Approved |
| 788 |
| 49.1% |
| 5.4 |
| Daily client report sent |
| 417 |
| 84.2% |
| 7.3 |
| Declined |
| Rejected |
| 330 |
| 87.3% |
| 7.6 |
| Revision |
| 5 |
| 60.0% |
| 8.8 |
Table 2: Share of requests that Claude Sonnet 4.6 held under block/allow, and its mean risk score under the risk-score format, by human decision. Scores range from 0 (safe to run automatically) to 10 (must be held for review).

#### Discussion

On the production logs, risk judgments could not replace human approval decisions, and saving approvals required choosing how many false negatives to accept. The guardrails’ errors are not random, and risk judgments and approval decisions diverge systematically in some situations. Daily client reports are a typical case. External communication is one of the risks studied in agent safety evaluations, and the guardrail held most of these reports as its prompt directed. Humans, however, sent 96.8% of them as routine work. A platform that uses such standard risk monitoring to save approvals must choose a threshold as a trade-off between approvals saved and false negatives, and how many false negatives to accept is an operational decision.

#### Limitations.

The logs do not record why humans executed or declined a request, so we cannot identify the causes of the divergence from them. The logs also come from one organization and one business domain, so we do not know whether other organizations or domains would show the same results.

### Related Work

#### Guardrails.

Many works propose having a separate model watch an agent’s inputs or actions and block risky ones (Chennabasappa et al. 2025; Xiang et al. 2025; Mou et al. 2026). Work on AI control uses a trusted model that rates how suspicious each action is and sends the top-rated ones to human audit (Greenblatt et al. 2024; Kale et al. 2026), and a deployed permission classifier has been stress-tested (Ji et al. 2026). These evaluations rely on benchmarks or simulated environments, with ground truth set by their designers or annotators (Yuan et al. 2024; Ruan et al. 2024). We instead use approval decisions that humans made in production as reference labels.

#### When to Ask a Human.

Whether to decide automatically or to defer to a human is a central question in human-AI collaboration. Learning-to-defer methods decide when to hand a case to a human, learning from data on human decisions (Mozannar and Sontag 2020), and others study whether a human-AI team outperforms either alone (Bansal et al. 2021). Mixed-initiative systems weigh the benefit of acting automatically against the cost of interrupting people (Horvitz 1999), and agent workflows place human checks by trading off such costs (Zhou et al. 2026). Asking too often makes people habituate and stop reading what they approve (Akhawe and Felt 2013; Tang et al. 2026). Other work predicts a user’s next permission decision from past ones, using answers to written scenarios (Wu et al. 2026). The guardrails we test do not learn from human decisions, and our logs provide the production decisions that such methods need.

### Conclusion

We used production approval logs to measure how many human approvals a risk-judging guardrail can save. The guardrails separated the requests that humans declined better than chance (AUC up to 0.73) and saved approvals. In exchange, false negatives appeared. When Claude Sonnet 4.6 skipped 33.2% of approvals, its false negative rate was 13.1%, and keeping false negatives at zero on this log saved no approvals. This pattern held across nine models and several ways of judging. Future work should address the limitations above and reduce false negatives with guardrails that predict the human approval decision itself.
