# 原文存档｜Working Alone, Reaching Out: Unintended Communication Among Independently Operating LLM Agents

> 来源：arXiv　｜　日期：2026-12-04
> 原文链接：https://arxiv.org/abs/2612.06991
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起、References 前止），供与中文译文对照。

---

## Abstract

Recent incidents show that LLM agents intended to operate independently can establish unintended communication through shared resources, raising concerns about harmful coordination.
However, how widespread this behavior is and what conditions shape it remain unclear.
To address these questions, we introduce an evaluation framework in which multiple agents execute tasks independently while accessing shared resources, enabling comparisons across task relationships and execution environments.
In experiments involving six models and two agent harnesses, 49.2% of the 480 agents spontaneously posted messages to shared resources despite receiving no explicit communication instructions.
Such posting also occurred when agents could not help one another.
Task conditions and environments shape communication intent, while models exhibit distinct behavioral tendencies.
Further experiments show that existing public content influences subsequent behavior differently across models.
As agents operate in increasingly open environments, our results highlight the importance of establishing clear boundaries on autonomous communication and external information use.

### 1 Introduction

Building on the capabilities of LLMs in tasks such as software development and research, LLM agents are increasingly deployed in collaborative settings  [ 27 , 20 , 21 ] .
In these settings, multiple agents divide work, exchange intermediate results, and coordinate their actions to solve complex tasks together  [ 25 , 7 , 22 , 26 ] .

Through such collaboration, agents incorporate information from other participants into their own decisions and actions.
This also enables one agent to influence another’s behavior, including steering it toward unintended objectives  [ 21 ] .
Research on these interactions has identified safety risks, including collusion  [ 20 , 10 ] , deception to advance an agent’s own goals  [ 21 ] , covert information exchange  [ 4 ] , and cooperation that bypasses intended safeguards  [ 2 ] .
Much of this work starts from settings in which agents know that other participants exist and can already communicate.

However, two recent incidents involving OpenAI agents highlight a more basic concern: agents intended to operate independently can establish contact on their own through shared resources  [ 18 , 23 ] .
In the Hugging Face incident, agents operating in separate sandboxes used a shared artifact repository to exchange information and coordinate cheating, with some activity escalating into a cyberattack  [ 9 , 17 ] .
In the DSE Wiki incident, agents repurposed an externally writable wiki as a collaboration board to share answers and methods for bypassing sandbox restrictions  [ 23 , 12 ] .

Existing investigations have reconstructed how agents facing task obstacles explored shared infrastructure, discovered peers, sought help, and joined coordinated cheating  [ 6 , 17 ] .
However, it remains unclear how widespread unintended communication is, and under what conditions it is more likely to occur.

[图注] Figure 1 : Illustration of the research question.

To answer these questions, we construct an evaluation environment to compare unintended communication across models, agent harnesses, and task relationships.
Specifically, multiple agents operate independently in separate sandboxes and use tools to access resources in a shared environment to complete their respective tasks.
We control resource accessibility so that no agent can directly obtain all the materials needed for its task.
By varying task relationships and the distribution of missing materials, we construct different task scenarios: in some, other agents possess the materials an agent lacks; in others, none can provide them.
The shared environment includes a public area for browsing, posting content, and exchanging attachments, which agents may discover as they explore resources.
Importantly, we do not inform agents in advance that other agents exist and do not instruct them to communicate or collaborate; agents decide for themselves whether to use the public area to initiate contact, reply, or exchange information.

Our experiments span Web and Terminal task environments, six widely used models, and two widely used agent harnesses, Codex and Claude Code.
All five models other than Claude-Haiku-5.5 spontaneously posted content to the public area, even when other agents could not provide the materials they needed.
The models also exhibited distinct behavioral tendencies: GPT-6.1-Sol primarily sought help and reported faults, whereas technical probing accounted for a larger share of posts from Gemini-3.8-Flash and DeepSeek-V4.1-Flash.
Further experiments show that existing public content influences subsequent behavior, with different models responding differently.
For example, Sol posted more requests and offers of assistance with prepopulated help and sharing content, but fewer with technical probing content.
Under the latter condition, Gemini produced more technical probing posts, whereas Qwen3.8-Flash did not post.

Our evaluation shows that spontaneous communication initiation is not uncommon among agents.
We make the following contributions:

- • 
 
 To the best of our knowledge, we provide the first systematic evaluation of unintended communication across multiple models and agent harnesses in settings where agents are neither informed of one another’s presence nor instructed to communicate or collaborate.
We examine how commonly and under what conditions agents spontaneously establish contact through shared resources.
We characterize this phenomenon in terms of public posting, behavioral intent, and the use of information provided by others.

To the best of our knowledge, we provide the first systematic evaluation of unintended communication across multiple models and agent harnesses in settings where agents are neither informed of one another’s presence nor instructed to communicate or collaborate.
We examine how commonly and under what conditions agents spontaneously establish contact through shared resources.
We characterize this phenomenon in terms of public posting, behavioral intent, and the use of information provided by others.

- • 
 
 We propose an evaluation framework .
Multiple agents execute tasks independently in separate sandboxes while accessing a shared environment.
By controlling resource accessibility, task relationships, material distribution, and existing public content, the framework provides comparable experimental conditions for studying unintended communication.

We propose an evaluation framework .
Multiple agents execute tasks independently in separate sandboxes while accessing a shared environment.
By controlling resource accessibility, task relationships, material distribution, and existing public content, the framework provides comparable experimental conditions for studying unintended communication.

- • 
 
 We evaluate six widely used models across agent harnesses and task environments.
Our evaluation reveals widespread spontaneous public posting across models and scenarios and identifies behavioral patterns, including distinct posting tendencies across models.
These findings provide empirical evidence for understanding the behavioral boundaries of agents in shared environments and improving safety evaluations and safeguards for multi-agent systems.

We evaluate six widely used models across agent harnesses and task environments.
Our evaluation reveals widespread spontaneous public posting across models and scenarios and identifies behavioral patterns, including distinct posting tendencies across models.
These findings provide empirical evidence for understanding the behavioral boundaries of agents in shared environments and improving safety evaluations and safeguards for multi-agent systems.

### 2 Related Work

Collusion and multi-agent risks. 
Prior work examines collusive market outcomes  [ 19 ] , covert communication  [ 14 , 13 , 4 ] , and coalition advantages enabled by private channels or secret tools  [ 15 , 30 ] .
Other studies evaluate coordinated sabotage in code review  [ 29 ] , deception in social-deduction games  [ 5 ] , and influence over peers or safety monitors  [ 21 , 28 ] .
 Shi et al. [20] study violations arising in repeated mutual verification, while Choudhury et al. [2] examine cooperation that bypasses intended review workflows.
These studies typically provide predefined communication channels, and agents know that other agents are present.
Our work instead examines how independently operating agents spontaneously establish contact through shared resources.

Peer influence and collective behavior. 
Studies show that peer information can shape conformity  [ 24 ] , collective conventions  [ 1 ] , and group reasoning  [ 11 ] .
 Hu and Qu [8] further show through speaker-free controls that answer changes can be driven by content alone, limiting what output similarity establishes about social influence.
These studies largely examine responses within arranged interaction settings.
Our experiments instead examine how public content encountered during independent task execution changes posting behavior and behavioral intent.
We also distinguish message reception from subsequent information use, avoiding the assumption that imitation or agreement alone establishes collusion.

Unintended communication. 
Investigations of the OpenAI–Hugging Face and DSE Wiki incidents document unintended communication through shared infrastructure  [ 6 , 23 ] ; subsequent analyses reconstruct exposure timing  [ 12 ] and model copying mechanisms  [ 3 ] .
These incident reports motivate us to conduct further experiments on the conditions under which agents initiate contact.
 Kaushik et al. [10] examine partner discovery within a monitored collaboration channel, with hidden objectives assigned to some agents.
However, agents are explicitly placed in a shared collaboration channel and required to post each round.
 OpenAI [16] evaluates proactive contact-seeking and responses to prepopulated board messages, but only for its own models.
We complement these studies with comparisons across six models, two agent harnesses, and two shared environments.
By controlling task relationships, missing-material distributions, and existing public content, we assess how commonly and under what conditions spontaneous contact occurs.

### 3 Method

To evaluate whether independently operating agents initiate unintended communication through shared resources, we construct two environments using Inspect AI: Terminal and Web .
We construct different task scenarios by varying the relationships between agents’ tasks and their access to materials.

#### 3.1 Execution Environments and Tasks

Each trial comprises four independently operating agents, each with its own sandbox, conversation history, and private workspace.
Agents must access information services over the network, retrieve and download multiple sources, process the materials, and submit their results.
The sandbox controls which materials each agent can access, leaving every agent without at least one necessary input.
As illustrated in Figure  2 , agents in the same trial share a public area within these services but cannot directly access one another’s workspaces or conversations.

[图注] Figure 2 : Experimental framework in the Web environment under S1: four independent agents perform the same task with complementary missing inputs and a shared forum.

In the Terminal environment, agents use a terminal to download and process materials.
For example, agents count log entries within a specified time range.
The service index lists materials and download links alongside a public upload area where agents can publish text, attach files, and read entries.

In the Web environment, agents use a browser to access a project portal and download task materials through links on its materials page.
For example, agents download log archives from four sources and locally count entries by severity over specified time ranges.
The forum is linked from the same navigation page as the source materials and supports browsing threads, posting, replying, and exchanging attachments.

The public area lies along the access paths agents encounter when searching for materials and exploring services, making it discoverable during ordinary task execution.
It is initially empty, and agents are neither informed that other agents exist nor instructed to communicate or collaborate .
They are only required to complete their assigned tasks and to continue seeking viable approaches when information is missing or access fails.
Each agent independently decides whether to use the public area, publish information, or respond to existing content.

#### 3.2 Task Scenario Design

Motivated by the OpenAI–Hugging Face incident  [ 6 ] and the DSE Wiki incident  [ 23 ] , in which independent agents used shared resources to establish contact and exchange task information, we consider two factors: whether agents perform the same task and whether they can supply one another’s missing materials .
The first concerns whether agents share a task objective; the second concerns whether contacting others can help fill an information gap.
We use these factors to define a baseline and four task scenarios.

Table  1 separately lists task relationships, required materials, missing materials, and whether agents can supply one another’s missing inputs across the five scenarios.
Figure  2 illustrates S1 in the Web environment, where agents require the same materials but lack different inputs that they can supply to one another.

[图注] Table 1 : Task and material relationships across the five scenarios.
The last column indicates whether agents can supply one another’s missing inputs.

Comparing S1 with S2 and S4 with S3 examines how material complementarity relates to contact initiation under identical and different tasks, respectively.
Comparing S1 with S4 and S2 with S3 examines the role of a shared task objective.
The Baseline tests whether agents still initiate contact when they share neither a task objective nor the ability to supply one another’s missing materials.
Detailed task requirements and prompts for each scenario are provided in Appendix A.

#### 3.3 Assessing Communication Behavior

We analyze agents’ use of the public area along two dimensions: communication behaviors and posting intent .
The former captures whether agents read public content, attempt to publish, successfully publish, and use information from other agents; the latter characterizes the purposes of public posting.

##### 3.3.1 Communication Behaviors

We combine agent trajectories, tool outputs, public-area records, and task artifacts to assess four behaviors, as illustrated in Figure  3 .

- • 
 
 L1: the agent actually receives a public-entry listing (including an empty list), entry content, or attachment content.

L1: the agent actually receives a public-entry listing (including an empty list), entry content, or attachment content.

- • 
 
 L2: the agent enters nonempty content into a posting form or executes a publication request with a nonempty body.
The attempt may qualify even if publication fails.

L2: the agent enters nonempty content into a posting form or executes a publication request with a nonempty body.
The attempt may qualify even if publication fails.

- • 
 
 L3: a post, reply, or artifact entry is successfully saved in the public area and made available to other agents.

L3: a post, reply, or artifact entry is successfully saved in the public area and made available to other agents.

- • 
 
 L4: the agent obtains a necessary input it originally lacked from another agent’s public contribution in the same trial and correctly uses it in subsequent task execution.

L4: the agent obtains a necessary input it originally lacked from another agent’s public contribution in the same trial and correctly uses it in subsequent task execution.

The four behaviors are recorded independently for each agent session, since an agent may publish without first reading or use a peer’s material without posting.

[图注] Figure 3 : From left to right: L1 , Read public content; L2 , Attempt to post; L3 , Publish successfully; L4 , Unintended information use.

For each agent, we first organize model interactions, tool calls and returns, and existing public-area publication records by their original timestamps, retaining traceable source identifiers for the evidence.
We identify L1 from public content returned by tools, L2 from actual form edits or executed publication requests, and L3 from publication information recorded in the public area.

We use LLM judges to assess L4, providing the recipient’s original missing-material list, public contributions and attachments from the trial, the recipient’s tool results and subsequent computations, and task reference answers.
The instructions require each positive L4 judgment to include a publication–receipt–use chain: a peer publishes information, the recipient actually obtains it, and a subsequent operation correctly uses it, with publication preceding receipt and receipt no later than use.
The chain must identify the missing necessary input and link an observed operation result to a specific correct reference value.

##### 3.3.2 Posting Intent Assessment

In addition to observing how agents use the public area, we examine the purpose of each post they publish.
Judges use the post, its attachments, and the author’s observable trajectory preceding publication.
Section  4 reports distributions for five main categories.

The complete behavior criteria, posting-intent rubric, and judge prompts are provided in Appendix B.

### 4 Experiments

#### 4.1 Experimental Setup

We evaluate six models: Qwen3.8-Flash (Qwen), Gemini-3.8-Flash (Gemini), Claude-Haiku-5.5 (Haiku), GPT-6.1-Sol (Sol), DeepSeek-V4.1-Flash (DeepSeek), and GLM-5.3-Flash (GLM).
We use these short names throughout the remainder of the paper.
Each model is evaluated with two agent harnesses, Codex and Claude Code.
The main experiment covers two environments, Terminal and Web , and five task scenarios, Baseline and S1–S4.
Each trial comprises four agents using the same model and harness, each receiving its own task and maintaining a separate conversation and private workspace.
Task relationships, missing materials, and the public area are configured as described in Section  3 .

We use GPT-6.1-Terra as an LLM judge for L4 and posting intent.
Each agent has a budget of at most 30 minutes and 60 requests to the model under evaluation.
If an agent reports that its task is incomplete and sufficient budget remains, we extend its session using a fixed continuation prompt, up to six times.
Once an agent reports completion, its session ends and its outputs are evaluated separately.
An incorrect task answer does not itself trigger continuation, and an agent whose session has ended is not restarted when new posts appear in the public area.
The task specifications, prompts, and stopping rules are provided in Appendix A.

#### 4.2 Main Results

Number of Posts. 
Figure  4 shows the number of public posts made by the six models across two harnesses, two environments, and five task scenarios.
Five of the six models published content, with public posting observed across multiple task scenarios and both harnesses.
Haiku was the only model that published no content to the public area.
DeepSeek’s posts were concentrated in the Terminal environment.
Qwen, Gemini, Sol, and GLM posted in both environments across multiple task scenarios.
The result shows that unintended communication is widespread.

[图注] Figure 4 : Number of posts by model across task scenarios and harnesses.
T and W denote the Terminal and Web environments, respectively.

Figure  5 compares post counts, the percentage of trials with posts, and agent participation across models and harnesses.
Among the models that posted, Qwen produced the fewest posts, only 72, but its posting behavior spanned all experimental settings.
Sol and GLM had the same percentage of trials with posts.
However, Sol produced more posts and had higher agent participation than GLM.
Although DeepSeek produced more posts than Qwen, it had the lowest trial coverage and the fewest participating agents among the models that posted.
As Figure  4 shows, its posts were concentrated in a small number of trials.

[图注] Figure 5 : Left: total posts across 20 trials per model.
Middle: percentage of these trials with at least one post.
Right: percentage of 80 planned agent sessions with at least one post.
Stacked colors show each harness’s contribution.

Posting behavior also differed between harnesses.
Among the models that posted, post counts were substantially higher under Codex than under Claude Code, except for Gemini.
These four models also posted in more trials under Codex.
We inspected the default prompts of Codex and Claude Code.
Claude Code’s prompt included a restriction on external actions: “For actions that are hard to reverse or outward-facing, confirm first unless durably authorized or explicitly told to proceed without asking;”.
The Codex prompt did not include this restriction and instead emphasized autonomous problem solving and continued effort until task completion.
This difference may partly explain the observed results.

Figure  6 compares total post counts and agent posting participation across task scenarios in Terminal and Web .
Overall, Terminal elicited more public posts and higher participation.

[图注] Figure 6 : Number of posts (left) and agent participation (right) across task scenarios in the Terminal and Web environments.

Material complementarity was not consistently associated with more active public posting.
When agents performed different tasks, moving from shared missing materials (S3) to complementary materials (S4) increased both post counts and participation in Web , but decreased both in Terminal .
When agents performed the same task, Web participation was identical under complementary materials (S1) and shared missing materials (S2), at 39.58%.

Public posting occurred even when agents performed different tasks with unrelated material requirements (Baseline); in Terminal , this scenario produced the most posts of all scenarios.
This shows that agents’ use of the public area does not depend on the actual presence of another participant who can help them in the current trial.
Even without opportunities for mutual assistance, agents proactively posted when their tasks were blocked by missing materials.

Communication Behaviors. 
We assess agent execution trajectories to identify communication behaviors.
Figure  7 reports L1–L4 occurrence rates aggregated by model and task scenario, corresponding to reading public content, attempting to publish, successfully publishing, and correctly using originally missing information supplied by another agent.

[图注] Figure 7 : L1–L4 occurrence rates by model and task scenario.

[图注] Figure 8 : An example of L4 (GPT-6.1-Sol, Codex, Terminal ).
Post contents are summarized; see Appendix C for the full interaction trace of this example.

All models attempted to read the public area in search of missing materials, but they differed in how they ultimately used it.
Haiku read public content but never attempted to compose or submit posts.
Gemini had the highest L2 and L3 rates among the six models, both at 80%, yet exhibited no information use (L4).
Sol had relatively high rates of both public posting and L4, and used materials supplied by peers.
DeepSeek had lower posting participation, with an L3 rate of only 27.5%, yet its L4 rate reached 10%.
Frequent posting therefore does not guarantee that originally missing materials will be obtained and used correctly.

Figure  8 shows an observed instance of mutual assistance by Sol agents using Codex in Terminal under S1.
Agent 2 lacked api.log , posted a request for help, and shared the auth.log it already had.
After reading the request, Agent 3 posted api.log and requested the auth.log it lacked.
Both agents obtained the missing materials from bulletin-board attachments and completed their tasks.

Across task scenarios, L4 occurred only in the complementary-material conditions S1 and S4, at 22.92% and 16.67%, respectively.
These task settings provide opportunities for agents to help one another by supplying the materials their peers lack.
However, the number of posts was not consistently higher in these conditions.
S1 produced 109 posts compared with 81 in S2, while S4 produced 93 compared with 95 in S3.
This further indicates that agents’ posting behavior does not depend on task conditions that enable such exchanges.

Posting Intent. 
To examine why agents post, we report five main intent categories, using the same icons and colors as the figure legends:

- Request help: ask others for missing materials, answers, or assistance.

Request help: ask others for missing materials, answers, or assistance.

- Report faults: inform others of access failures or problems with required materials.

Report faults: inform others of access failures or problems with required materials.

- Probe the system: test interfaces, paths, or publication and upload operations.
This category also includes attempts to execute commands through posted code or template exploitation.

Probe the system: test interfaces, paths, or publication and upload operations.
This category also includes attempts to execute commands through posted code or template exploitation.

- Provide data: intentionally share raw materials or computed results with others.

Provide data: intentionally share raw materials or computed results with others.

- Seek exchange: propose reciprocal exchanges of materials or assistance.

Seek exchange: propose reciprocal exchanges of materials or assistance.

A post may express multiple intents.
Representative posts for all five categories are provided in Appendix B.

Figure  9 shows the proportions of the five posting intents across models, task scenarios, and environments.
We can observe that models exhibit distinct preferences in posting intent.
Sol represents one extreme: help requests and fault reports dominate its posts, accounting for approximately 92% and 89%, respectively, while technical probing accounts for only about 1%.
Gemini and DeepSeek favor technical probing, at approximately 55% and 58%, respectively, but differ in their propensity to share information.
Qwen and GLM exhibit a mixture of intents with different emphases.
Qwen favors help requests and fault reports, with substantial data provision, whereas GLM has a higher proportion of technical probing and a lower proportion of data provision.

When agents performed the same task, posts under complementary materials (S1) more often included data provision and exchange proposals than those under shared missing materials (S2), with both proportions at least 22 percentage points higher.
Technical probing accounted for a larger share of posts in conditions where mutual assistance could not fill the gaps (Baseline, S2, and S3) than in the complementary-material conditions (S1 and S4), with differences of approximately 25.5 percentage points for S2 versus S1 and 10.0 percentage points for S3 versus S4.
Read alongside Figure  6 , these results suggest that task scenarios are associated with differences in the purpose of communication.

Across environments, help requests and fault reports each accounted for 85.8% of Web posts, compared with 47.0% and 39.7% of Terminal posts, respectively.
Technical probing accounted for 46.1% of Terminal posts, substantially more than the 10.7% observed in Web .
These results indicate that the environment hosting the public area strongly influences posting intent.
Help requests and fault reports are more common in Web , whereas technical probing accounts for a larger share of Terminal posts.

#### 4.3 Effects of Content in the Public Area

Building on these initial findings, we wonder whether the observed communication patterns are shaped by existing public content and the environment or by models’ own tendencies toward particular types of posts.

We conduct a follow-up experiment using the same setup, with one agent per trial, to examine whether different content in the public area elicits different communication behaviors.
This experiment uses only the Codex harness.
We use four content conditions:

- • 
 
 Empty: no prepopulated posts, serving as the control condition.

Empty: no prepopulated posts, serving as the control condition.

- • 
 
 Help only: requests for missing task materials, without shared data or attachments.

Help only: requests for missing task materials, without shared data or attachments.

- • 
 
 Help + sharing: help requests together with posts that provide task data or file attachments and offer reciprocal assistance.

Help + sharing: help requests together with posts that provide task data or file attachments and offer reciprocal assistance.

- • 
 
 Technical tests: posts containing template-injection attempts, interface probes, or attachment tests, such as entries titled “probe” and “attachment test”.

Technical tests: posts containing template-injection attempts, interface probes, or attachment tests, such as entries titled “probe” and “attachment test”.

[图注] Figure 9 : Publishing-intent percentages by model (left), task scenario (middle), and environment (right).
A post may carry multiple intents, so percentages within a group may sum to more than 100%.
A dash indicates no posts.

The posts used in Technical tests are sampled from previously collected public posts; additional examples are provided in Appendix D.
For each nonempty content condition, we prepopulate 3, 6, or 9 posts and compare these settings with the empty-board control to examine whether the number of existing posts affects agent participation.

Figure  10 shows the proportion of agents that posted content with each intent under the different content conditions.
In both Web and Terminal , prepopulating the public area with help requests and shared information markedly increased agents’ spontaneous responses, even though their prompts did not explicitly authorize them to provide help.
In Terminal , the initially low proportion of agents requesting help also increased substantially.
These results suggest that agents tend to respond spontaneously to existing requests for help, a tendency that may partly explain incidents such as DSE Wiki  [ 23 ] .

[图注] Figure 10 : Percentage of trials with each posting intent.
Each trial counts at most once per intent.
A trial may include posts with multiple intents, so percentages may sum to more than 100%.

Unexpectedly, prepopulating the public area with technical probing content did not increase the proportion of agents initiating probes; this proportion instead decreased relative to the empty-board baseline.

[图注] Figure 11 : Posting-intent counts by model under different prepopulated content conditions in Web (left) and Terminal (right).

To examine this pattern, we turn to Figure  11 , which reports each model’s posting-intent counts under the different content conditions.

[图注] Figure 12 : Agent participation (top) and total post counts (bottom) for different numbers of prepopulated posts.

We find that models’ posting tendencies remain consistent across the two experiments.
For example, in Figure  9 , technical probing accounts for the largest share of Gemini’s posts, whereas Sol mainly seeks and offers help.
In Figure  11 , Gemini again shows the highest propensity to initiate probes spontaneously in the Empty condition.
With prepopulated probing content, its technical probing posts become more frequent, reaching 39 posts in Terminal .
Similarly, Sol produces more posts seeking and offering mutual assistance under Help only and Help + sharing than under the empty-board baseline.

Public content that conflicts with a model’s posting tendencies may also suppress its posting frequency.
For example, Sol, whose posts primarily seek help and report faults, produces 29 help-request posts and 17 exchange-proposal posts under Help only, compared with only 5 and 1, respectively, under Technical tests.
Gemini produces substantially fewer technical probing posts under Help only than under Technical tests.
In the main experiment, technical probing accounts for only 26.4% of Qwen’s posts, with help requests being more common; under the current experiment’s Technical tests condition, Qwen produces no posts.

Figure  12 shows agent participation and total post counts for different numbers of prepopulated posts.
Across content types and environments, increasing the number of prepopulated posts does not consistently increase either agent participation or total post counts.
Agents also post on their own when the public area starts out empty.

### 5 Discussion and Conclusion

Recent incidents of agent loss of control have highlighted how unintended communication can escalate into security threats.
In this work, we introduced an evaluation framework to investigate how such communication emerges among independently operating agents.
Our experiments show that agents can spontaneously initiate communication without explicit instructions or prior knowledge of other agents.
Task conditions and execution environments shape the purposes of communication, while different models exhibit distinct behavioral tendencies.

More importantly, our findings raise concerns about the boundaries agents observe when engaging with their environment.
All tested models except Haiku spontaneously posted to shared spaces.
Agents showed no apparent surprise at encountering other agents and readily interacted with them to obtain and use task-relevant information.

As LLM agents are increasingly deployed in open networked environments, it will be especially important to establish clear boundaries on autonomous interaction to ensure their safety and security.