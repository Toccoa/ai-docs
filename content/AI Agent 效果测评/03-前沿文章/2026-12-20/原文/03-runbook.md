# 原文存档｜Human-in-the-Loop Runbook Improvement with Agentic Support Automation

> 来源：arXiv:2611.28441v1（cs.SE）　｜　日期：2026-11-21
> 原文链接：https://arxiv.org/abs/2611.28441
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Operational resilience and timely support are key factors in the success of a software service. Even well-handled incidents can be costly and lead to unpredictable service times, which can erode customer trust.[1] [2] Engineers are investigating ways to take advantage of new advances in machine learning, generative and agentic artificial intelligence (AI), to improve operational excellence and system resiliency. [3] [4] AI implementation results are mixed, and many organizations are failing to move past the proof of concept stage. [5] The promise of AI seems boundless and, anecdotally, leads to paralyzing scope creep. [6] [7] In this study, we demonstrate a successful approach to implementing an Agentic AI foundation in operations by augmenting an existing human workflow in a way that humans are encouraged to share knowledge and are not inherently put in competition with AI. The primary strength of this tool is not in its ability to perform tasks that human operators cannot, but rather in its significantly faster execution. This allows human operators to focus on irreplaceable decision-making processes, since humans will inevitably be held accountable to the results.
A typical operations incident starts with an event and then a detection. Next to follow is the response and a short-term remediation, after which a learn phase happens that includes a debrief and proposal for a long-term remediation. [8]. In the best cases, the remediation extends to updates to the documentation. [9] While the long-term remediation may fix the current problem, other similar problems may arise that are outside the bands of the fix, leaving the system vulnerable, and the incident response cycle will have to be repeated.
One well documented approach to resolving operational incidents is with runbooks. [10] [11] However we cannot expect runbooks to be complete such that every possible variable to an incident can enumerated along with every possible resolution step. We can expect that a human operator has some intuition to fallback on that grants them the ability to make fuzzy judgments and continue to triage to resolution. Large Language Models (LLM) can demonstrate some similar inference. A general description of the LLM inference process is that an embedded input is run through a stack of mathematical calculations called transformers which determine probabilities and eventually distill into an embedded output. [12] [13] This probabilistic approach, coupled with an unfathomable matrix of potential probability equations derived from training incomprehensible amounts of data, can yield distilled responses in a vast array of fuzzy situations. Agentic AI leverages the response abilities of LLMs by combining them with tools, often other LLM based agents, and giving them agency to accomplish tasks. [14]
Incorporating large-language models and agentic AI into incident response is not without its problems. Large language models, as a result of their probabilistic nature, can yield incorrect responses. They are famously known for hallucinating, and are limited in the amount of context they can process at one inference cycle, and may also be unpredictably influenced by the training data that was used to generate the probability equations. [15] [16] Additionally, agentic flow can make irrational decisions based off fuzzy inference leading to indefinite loops, or resource intensive paths that do not yield resolution. These problems can be exacerbated as more tooling options are provided to the agent. [17] [18] While humans can be susceptible to these same issues, they tend to have a better intuition on when to backtrack or stop wasteful processes. [19] Research has shown that humans working in the loop with fuzzy systems can lead to better outcomes in many domains. [20] [21]
In this study we tackle the following questions: Does embedding an agentic runbook assistant reduce the mean time to resolve (MTTR) incidents? Will a post‑incident gap‑audit agent increases run‑book specificity?
We focused on integrating agentic AI into our previously non-automated incident support workflow. This AI is equipped with access to a Retrieval-Augmented Generation (RAG) knowledge base containing the design documents and runbooks for the application. Our goal was to augment human response ability by following human described procedures with agents and performing previously laborious information gathering. The study had two phases, first we implemented the system to respond to incoming tickets with initial assessment. In the second phase we add the step of asking the system to analyze the gap between it’s initial assessment and the documented actions in the ticket that resulted in the resolution. We assume this difference is the presentation of a gap in the knowledge base. From the resulting analysis we tell the agent to suggest edits to the runbook documentation.
In this paper we detail our implementation, describe the metrics we use for measuring success, provide the results from production study, provide analysis and possible next steps.
II Related Work
Recent advancements in AI for IT operations (AIOps) suggest promising directions and a number of companies are developing products in this area. Researching publications we found some products trending in a similar direction. For example, PagerDuty’s “Scribe” [22] an AI with features that can summarize incident data and, with additional prompting, generate runbook steps. Amazon Q Developer and similar generative AI tools from other companies have shown AI’s ability to draft code and documentation. In addition to product based tools, there are public repositories available with prompts and scripting to help develop run-books, such as AWS’s generative-ai-security-runbooks repository on GitHub. [23] We did not perform comparison testing directly against these other products. To the best of our knowledge, these systems largely focus on real-time suggestions or initial runbook creation and they do not close the loop after incidents by systematically auditing what was missing and suggesting updates back into the knowledge base. In contrast, our approach introduces a post-incident gap-analysis agent that does exactly this. Our agentic system reviews each incident, identifies runbook deficiencies, and proposes concrete edits which can be quickly converted by a human operator to pull requests.
III Methods
III-A Implementation
The system was implemented so that our operations bot would listen for incoming incident tickets. Incident tickets could be created both manually by customers (customer tickets) and automatically by our monitoring system (alarm tickets). The tickets contain a freeform text description field that explains the incident. For customer tickets, the interface provides a template to the submitter to help structure the description, however this is not enforced. For alarm tickets, the alarming system submits descriptions in a structured way. Details for alarm tickets include timestamps when the threshold has been breached in the monitored period, the breached thresholds, a description of the alarm, and a link to the runbook page which provides triage steps.
The orchestration agent has access to several tools which it can decide to use while it formulates a response to the incoming ticket. At the foundation of the system is a tool which can retrieve information from the runbook documentation. The runbook has been converted from markdown files to a RAG knowledge base. The second core tool is a memory of previous responses to tickets, in our case implemented in a NoSQL document store. In addition to those core tools are application specific tools which grant access to search various log groups and other components across the application. Since this is a production system, this set of secondary tools was dynamic through out the course of the study. In phase 1 the orchestrator accessed the tools as direct calls to serverless functions by phase 2 these tools had been implemented as agents with their own instructions.
The orchestrator agent which receives the request is instructed to access the runbook first by using the runbook look up tool. Then it is granted agency to use additional tools before responding back to the ticket with a structured response. (Orchestrator instructions provided in the appendix.)
In the second phase we added a second orchestration which also listens to the ticket queue but filters messages so it only receives the ticket when it is resolved. This then triggers the agent to do a review. The agent looks back to the initial agent response on the ticket, performs analysis to compare what the actual resolution of the ticket was, and finally comments to the ticket with a gap assessment in the runbook documentation and suggestions for improvement. (Runbook Analysis instructions provided in the appendix.)

Fig. 1: Agent Flow Implementation Details
III-B System Overview
Model & Embeddings We used Claude Sonnet 3.7 (200k‑token context,
T
=
T=0.2
) for all agent reasoning. Document chunks are embedded with AmazonTitan‑E1‑Text‑v2 (1536‑d).
Vector Store Our embeddings reside in OpenSearch 2.13 (HNSW:
k
=
k=100
e

f

_

s

e

a

r

c

h
=
ef\_search=512
). Top‑5 MMR retrieval (
λ
=
\lambda=0.2
) feeds the orchestrator context.
Layered Architecture We use a layered architecture.
•	• L0 - Ticket Gateway: Event Bus →
\rightarrow

AWS Lambda Function.

•	• L1 - Orchestrator: Sonnet prompt (see Apendix A) enforces run‑book‑first.

•	• L2 - Core tools: RunBookSearch, TicketMemory.

•	• L3 - Plug‑in agents: LogInspector, MetricQuery, discovered at runtime.

•	• L4 - Gap‑Audit: fires on ticket closure, emits suggested runbook edits.

Operational Footprint Median time to first agent comment is 36s (p95 65s); mean incident cost $0.012.
III-C Runbook Organization
The runbook documentation for this implementation consists of Markdown files contained in a git repository. The runbook is primarily delivered to humans via a rendered static website which is created with MDBook.[24] MDBook provides some starting structure including a file called Summary.md in which all runbook pages are indexed as one would index a table of contents for a book. The nested structure of the document allows for files to be chapters and nested sections. When the pages are rendered they flow like a book one unto the next but also can be accessed directly. We have structured our documentation into three main sections. First is the design files which detail data models, architecture, and other design choices. The second section contains the runbook procedures. These pages focus on procedures or collections of procedures for maintaining and working with the application along with contacting dependency teams and communicating with customers. The third section contains the alarm triage pages. Every automated alarm must link to a triage page. In the triage page there is a description of the alarm, a high level of how to verify and resolution, then steps to guide the operator, and finally an annotated history of significant related tickets. Even with this scaffold, the documentation itself is often organic. Some pages are much larger than others depending on the author and their workload at the time.
III-D Description of Study
We ran the study in two eight week phases, and involved eight operators. The on-call operators were asked to respond to the requests from the agent for updating the runbook in a timely manner. Updating documentation based on incident findings is an expected but not enforced part of the on-call work allocation, and has a low priority relative to mitigating active issues. In our study the on-call operators were selected from the development team for the software service, which is the typical policy at the company where the study was implemented. We note this because the operators may or may not have additional knowledge of the software service learned from developing it directly and attempts to replicate the study should take that into account.
III-E Deployment Setting
The deployment was conducted with the software engineering team responsible for an online data reporting service. The team had eight on-call engineers rotating weekly. Prior to introducing the AI, the team followed standard incident response practices: using a paging system, Slack for coordination, and referencing an internal wiki for runbooks. We injected our agentic operations AI for eight weeks of treatment, during which the AI agent was active on all incidents. All engineers received a brief training on how to read the agent output and how to review its documentation PRs. We emphasized that the AI was a copiloting tool and that they remained the decision-makers (addressing any potential reluctance). Throughout, the same set of services and incident types were in scope, to ensure comparability.
III-F Measurements
The study was designed to determine the efficacy of a human in the loop runbook update process driven by agentic AI operations. The system was implemented in a live production environment. In order to determine the efficacy, we set up several measurements to account for the unpredictable nature of incident response in production which makes it difficult to assess empirically.
III-F1 Operational Metrics
The first metric that we tracked was the rate of runbook update code reviews (CR) in relationship to incoming tickets. From this metric we can determine whether having the agent suggest runbook updates would increase the number of updates made by the operators. Since we are monitoring a production system it is possible this metric can be influenced by other adjacent development work unrelated to our experiment, however we make the assumption those outside influences remain consistent enough so that we can still gain insights.
The second metric, mean time to resolve (MTTR) was selected to examine the change in the resolution time of issues over the course of the study. MTTR is a common key performance indicator (KPI) for studying support processes. [25] [8] [26] We do, however, recognize we would need some significant length of time in an event-driven, uncontrolled study to get a real determination of the impact.
III-F2 Textual Metrics
In order to have relevant metrics to evaluate the runbook text we first started with a voice of the customer approach, collecting pain points related to runbook documentation from the operators. The three highest pain-points were: not enough documentation (i.e. Volume), disorganized documentation made information hard to find (i.e. Order) and the documentation was too vague (i.e. Specificity). Since the documentation was stored in a repository, we were able to statically analyze snapshots of text as we entered and concluded the study phases.
We decided to use word count as a measure of Volume, header count as measure of Order, and a rudimentary average Term Frequency - Inverse Document Frequency (TF-IDF) score for Specificity. These were all easily obtained without complex implementation. Header count refers to the sectional headers in the documents. In our case, since our documentation corpus was composed in Markdown, we counting header syntax matching the regular expression: ’#+ ’.
Specificity and vagueness can be measured in documents in numerous ways which are worthy of study on their own accord. [27] [28] [29] We use TF-IDF, with max normalization and smoothing, to calculate the importance of terms, minus stop words, across the document and then generate an average score across the document. [30] [31] [32] This gives us some general idea of specificity by allowing us to track the importance of the terms to documents across the corpus. We interpret that higher TD-IDF average score should indicate that individual runbook files are containing more specific instructions. The algorithm filters 134 stop words and applies tokenization using regex pattern [̱a-z0-9-.:/]+_.
The TF-IDF average algorithm works such that given a corpus
D
=
{
d
d
…
d
N
}
D=\{d_{1},d_{2},...,d_{N}\}
of
N
N
documents and a vocabulary
V
V
of unique terms, the TF-IDF score for term
t
t
in document
d
d
is calculated as:

TF-IDF

t
d
=
TF

t
d
×
IDF

t
\text{TF-IDF}(t,d)=\text{TF}(t,d)\times\text{IDF}(t)

Where:
1	1. Term Frequency (TF) with max normalization:
3	TF

t
d

=
f
t
d

max
t
′

∈
d

⁡
f
t
′

d

\text{TF}(t,d)=\frac{f_{t,d}}{\max_{t^{\prime}\in d}f_{t^{\prime},d}}

6	where f
t
d

f_{t,d}

is the raw frequency of term t
t

in document d
d

7	2. Inverse Document Frequency (IDF) with smoothing:
9	IDF

t

=
+
log
⁡
+
N
+

df

t

+

\text{IDF}(t)=1+\log\left(1+\frac{N+1}{\text{df}(t)+1}\right)

12	where df

t

\text{df}(t)

is the document frequency (number of documents containing term t
t

13	3. Corpus-level TF-IDF aggregation:
15	TF-IDF
corpus

t

=
∑
d
∈
D

TF-IDF

t
d

\text{TF-IDF}_{\text{corpus}}(t)=\sum_{d\in D}\text{TF-IDF}(t,d)

19	4. Document-level average score:
21	Score

d

=
|
V
d

|

∑
t
∈
V
d

TF-IDF

t
d

\text{Score}(d)=\frac{1}{|V_{d}|}\sum_{t\in V_{d}}\text{TF-IDF}(t,d)

24	where V
d

V_{d}

is the vocabulary of document d
d

IV Results
In regard to operational metrics, over the eight week Phase 1 study we had nine customer tickets and 68 alarm tickets. We saw the MTTR for both ticket types trend positively downward after Week 3 as shown in Table I. This could indicate efficacy of the implemented system. However, though runbook updates were notched starting in Week 2 there is no clear indicator using the CR/Ticket metric (Fig. 3c) that the update frequency is driven by ticket count. In Phase 2, which had 135 alarm tickets and 20 customer tickets over nine weeks, the trend continues where the CR/Ticket metric remains less than one to one.
One consideration when reviewing this data is that, particularly for auto-cut alarms, one incident could create more than one ticket which could skew the ratio. We left the data in the raw form as we were not confident that we could accurately identify duplications, and the automation system itself acts on every ticket. A second consideration is that MTTR involves many external factors. In retrospect, we would have liked to have implemented a Mean Time To Diagnosis metric, however the ticketing system was not implemented to track this metric at the time of our study.
As for our textual metrics, the volume of documentation steadily increased through out the study but we didn’t see a noticeable upward trend in header to word (Fig. 3a) or header to files (Fig. 3b) ratios to indicate an increase in order in the documentation. We saw our TF-IDF average decreased slightly in Phase 1, as shown in Table II and again in Phase 2, as shown in Table IV.
While there is a small trend in TF-IDF average across the phases, we are reluctant to read too much into the difference and correlate it as an indicator of the vagueness of the documentation. TF-IDF gives high scores to terms that are used frequently in few documents, and very low scores for terms that are used infrequently in few documents. For example, in Phase 1 Week 8, the term ”data”, which appears in a few documents and many times in the data dictionary document, had a TD-IDF score of 50.0917. In that same week, a column name of one table, which appears one time only and only in the data dictionary document, has a TD-IDF score of .0082. So there is a question of how to interpret these values for runbook efficacy prediction, a specific term in a single document indicates the documentation is specific. Terms having high scores, read as having high importance to few documents, can indicate good organization of the documentation.
Finally, in the operator retrospective at the end of the first phase there was anecdotal praise for the effectiveness of the implementation in helping operators resolve issues in a more timely manner. In the retrospective after the second phase there was a push for long term adoption of the system by the team and interest from other teams.
IV-A Phase 1 Tables and Charts

Alarm Tickets
Customer Tickets
Week
Count
Open*
MTTR*
Count
Open*
MTTR*
Week1
Week2
Week3
Week4
Week5
Week6
Week7
Week8
TABLE I: P1 Weekly Ticket Metrics. *Days rounded down.
W1
W2
W3
W4
W5
W6
W7
W8
Week
MTTR (Days)
Mean Time to Resolution Comparison
Alarm MTTR
Customer MTTR
Fig. 2: P1 MTTR between Alarm and Customer Tickets
Week
Files
Words
Headers
TF-IDF
CRs
CR/Tickets
Week1
Week2
Week3
Week4
Week5
Week6
Week7
Week8
TABLE II: P1 Documentation and Change Request Metrics
W1
W2
W3
W4
W5
W6
W7
W8
Week
Headers/Words Ratio (%)
Headers to Words Density
(a) Headers to Words Ratio Over Time

W1
W2
W3
W4
W5
W6
W7
W8
Week
Headers/Files Ratio
Headers to Files Density
(b) Headers to Files Ratio Over Time

W1
W2
W3
W4
W5
W6
W7
W8
Week
CR/Ticket Ratio
Change Request Density
(c) Change Request to Ticket Ratio Over Time
Fig. 3: P1 Documentation and Change Request Metrics
IV-B Phase 2 Tables and Charts

Alarm Tickets
Customer Tickets
Week
Count
Open*
MTTR*
Count
Open*
MTTR*
Week1
Week2
Week3
Week4
Week5
Week6
Week7
Week8
Week9
TABLE III: P2 Weekly Ticket Metrics. *Days rounded down.
W1
W2
W3
W4
W5
W6
W7
W8
W9
Week
MTTR (Days)
Mean Time to Resolution Comparison
Alarm MTTR
Customer MTTR
Fig. 4: P2 MTTR between Alarm and Customer Tickets
Week
Files
Words
Headers
TF-IDF
CRs
CR/Tickets
Week1
Week2
Week3
Week4
Week5
Week6
Week7
Week8
Week9
TABLE IV: P2 Documentation and Change Request Metrics
W1
W2
W3
W4
W5
W6
W7
W8
W9
Week
Headers/Words Ratio (%)
Headers to Words Density
(a) Headers to Words Ratio Over Time

W1
W2
W3
W4
W5
W6
W7
W8
W9
Week
Headers/Files Ratio
Headers to Files Density
(b) Headers to Files Ratio Over Time

W1
W2
W3
W4
W5
W6
W7
W8
W9
Week
CR/Ticket Ratio
Change Request Density
(c) Change Request to Ticket Ratio Over Time
Fig. 5: P2 Documentation and Change Request Metrics
V Discussion
Our feelings about the study and it’s results are optimistic. While the metrics we tracked for our short study didn’t provide inescapably convincing results to prove that the human in the loop runbook improvement with agentic support automation system compelled operators to make more frequent and higher quality runbook updates, we observed a positive downward trend in MTTR and received anecdotal feedback from the operators that the system is an improvement from their previous workflow. We also didn’t see any obvious regressions in operational or textual statistics. We have a proven initial deployment scope which will benefit others interested in implementing similar systems. There are many immediate actions that we can take to expand the system and it is modular enough that future technological advances can be integrated without great expense.
V-A Lessons Learned
After several iterations we have acquired preferences on how to implement the key components. We suggest that the incident should be processed through a ticketing system that has programatically searchable history. These tickets can be either triggered by some sort of monitoring system or created manually as support requests. There should be a direct link from the ticketing system to the agent so that the agent can be initiated by the incoming ticket. We further suggest the agent has a link to the ticket so it can continue to comment and respond to comments, this can serve as a place for it to store state and to interact with the operator.
The runbook documentation should be treated as code and exist in one or more repositories with a code review process. This allows for proper revision history, CI/CD on the knowledge base, and will provide the ability for the agent to make suggestions for edits directly that can then be reviewed in line with the existing software process. It is important to think about the runbook corpus as a source of decision making logic for the agent, and should be treated the same way one might treat code that handles business logic.
Restrict the agent from accessing it’s own feedback directly. If it is able to produce wrong feedback and read it then it will convince itself to suggest bad solutions.
The agentic system can be more robust and include additional system-specific tooling. We suggest including the ability to query the status of the software service and its dependencies, the ability to review past tickets, and the ability to inspect relevant logs. However, in order to keep with the human operator paradigm, all of these abilities must also be accessible to the operator and describable in the runbook.
Strengths and Benefits
The primary benefit observed was operational speed and efficiency without sacrificing safety. Incidents were resolved faster, as evidenced by the reduction in MTTR, and this was achieved by accelerating human work such as suggesting known fixes, automating checks rather than relying on opaque “black-box” automation. Th operators still followed procedure; the AI simply made following procedure easier.
Another strength was the system’s support for continuous improvement of the knowledge base. Traditionally, process improvement in operations is retrospective and often sporadic. Here, we had a near real-time loop where every incident immediately produced a knowledge artifact. This promotes a culture of constant learning.
Interestingly, even in cases where the AI found no gap (i.e., the runbook was already complete), that in itself served as a useful signal in that it reinforced operator confidence that the documentation was solid and comprehensive.
The system also led to greater consistency of response. Different engineers, when assisted by the same runbook suggestions, tended to converge on similar resolution approaches. This reduction in outcome variance improves reliability and predictability in incident response.
Another notable benefit was the low effort required to maintain documentation with AI assistance. Team leads noted that updating runbooks used to be a deprioritized chore. With the AI, relevant changes were suggested proactively and easily converted to pull requests, dramatically lowering the barrier to documentation upkeep. As runbooks became more complete over time, the effort required per incident decreased creating a compounding benefit.
Lastly, the system aided in onboarding and training New team members who learned procedures more quickly by seeing the AI’s step-by-step suggestions during live incidents, and reading the updated documentation afterward. This aligns with the goals of tools like Nissist [33], which aim to reduce onboarding fatigue by converting unstructured guidance into structured, actionable knowledge.
V-B Limitations
Despite the overall success, there are important limitations to acknowledge:
•	• Scope of Knowledge: The system is only as good as the knowledge in the runbooks and what it can infer from incidents. In a few incidents, the root cause was entirely novel (e.g., a new type of failure no one had seen). In such cases, the AI’s contributions were minimal besides generic advice, and it sometimes gave an irrelevant suggestion from a loosely related runbook. For example, an incident caused by a rogue internal library had no documentation; the AI retrieved a tangential “dependency issues” runbook which wasn’t very helpful. The on-call solved it via intuition and afterward wrote a new runbook (the AI couldn’t because it had no reference). Over time, this will happen less as more scenarios are covered, but the system is not omniscient and it cannot magically handle completely unknown problems.

•	• Quality of AI Suggestions: While most suggestions were accepted, not all were perfect. One example: the AI recommended adding a step to check a log file that turned out not to exist in that context (it over-generalized from another service’s runbook). This suggestion was caught in review and discarded. This highlights that the AI can still hallucinate or make incorrect assumptions if the retrieved context is slightly off. We mitigated this by including incident-specific information in the prompt, but it’s not foolproof. Fortunately, the human review step prevented any incorrect info from making it into the documentation. In practice, this is manageable, but it means the AI is not at a stage where it can update knowledge fully autonomously with 100% accuracy.

•	• CR Overload: With CR to ticket ratio being tracked, one might fear spam of CRs. In our 17 week study, 28 CRs were created. This is a manageable review load for an eight person engineering team. If the system were at scale across many teams, or the volume of incoming tickets were much higher the CR load may become less manageable. There is a risk that if the volume of CRs is too high, humans start ignoring them. Our recommendation is to consolidate changes when possible (the agent could batch minor fixes into a single weekly CR per runbook, for example). We intentionally limited the scope to one peer review per incident to not complicate things but in future a smarter batching might be needed.

•	• Long-Term Maintenance: We have not yet tested the long-term (months, years) impact. Over time, runbooks may accumulate a lot of AI suggested content. There is a possibility of bloat or that some suggestions become outdated as systems change. Ideally, the same agent could also identify obsolete info (a form of cleanup), but we did not implement that. So there is a maintenance consideration: having the human in the loop to review will help with bloat but another mechanism may need to be implemented to address stale advice. Some participants suggested that we schedule the agent to periodically audit runbooks against current system behavior.

•	• Management Policy: AI suggestions from the agentic system were a positive force for addressing runbook gaps however they can not replace a policy mandating or rewarding runbook updates. We saw the weeks with the highest amount of tickets have lower CR/Ticket ratios like Phase 2 Weeks 6 & 7 (see IV). This reduction matches intuition; more work less time to document. On the other hand, we saw weeks with low tickets and low runbook update CRs like Phase 2 Week 2 & 8 (see IV.)

VI Conclusion
There are a number of different visions for how AI can be used in the operations support scenario, the most ambitious of which is complete automation of operations workflows by AI agents. The state of the industry suggests that building systems with this expectation is prone to failure. We have demonstrated that a useful system can be built by examining the human-based workflow of a support operator and augmenting that flow with Agentic AI. By creating a cooperative relationship between the agentic system and the human, the system is able to ask the for the additional knowledge it needs to succeed and the human operator is able to direct that learning.
Future work in this area may focus on enabling the agentic system to be more specific in it’s prompting for knowledge and suggestions to the runbook corpus. This could include directly submitting CRs to the documentation code base from the context of the incident. Another area of interest is how to implement knowledge exchange between agentic systems so that domain expertise can be containerized into the smaller implemented systems but still called upon by the agents of of dependencies.
At the core of the human in the loop agentic AI system is an exchange of feedback between an artificial intelligence and a human operator. The human is ultimately accountable for the results of the system. They artificial intelligence is able to recognize gaps in the knowledge base but the human will be the teacher. Since the process is modeled after human activity judgment can be applied in a natural way to what gets taught. We have demonstrated in our study that a system can be implemented beneficially in production environments and expanded iteratively.
Acknowledgment
We would like to thank and acknowledge Sasikala Singamaneni who is always pushing us to raise the bar and removing obstacles in our path. Rocker would also like to thank Dr. Zhiqian Chen for teaching the difference between experimenting and being an academic. We would like to thank our friends, family, and coworkers who supported us while we wrote the paper.