# 原文存档｜WebArena-Pro: A Heterogeneous, Multimodal, Reproducible Benchmark for Web Agents

> 来源：arXiv:2611.17955v1（cs.AI）　｜　日期：2026-11-13
> 原文链接：https://arxiv.org/abs/2611.17955
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Web agents powered by large language and vision-language models are increasingly applied to realistic browser work that spans heterogeneous applications, multimodal content, and stateful workflows. However, existing reproducible web-agent benchmarks cover only a small number of web applications drawn from a few software categories, and restrict modality to text and vision. Live benchmarks broaden site coverage but sacrifice reproducibility, since pages and data drift between runs. Moreover, existing benchmarks do not meaningfully evaluate whether agents can understand and use audio and video content embedded within web tasks. To address these gaps, we introduce WebArena-Pro, a benchmark comprising 300 tasks across 20 self-hosted web applications in six domain categories, spanning distinct interface conventions, workflows, and data models. Across the evaluated agents, the best performance is achieved by both Codex with GPT 6.1 Sol and Claude Code with Claude Opus 5.5 at 62.3%, followed by OpenCode with Kimi 3.1 Pro at 60.7%. The strongest GenericAgent configurations, Gemini 3.1 Pro omni and Gemma4 31B, both achieve 30.3%. Among reproducible, human-curated web agent benchmarks, WebArena-Pro provides the broadest application coverage and the most comprehensive multimodal support to date. The benchmark treats audio and video as core observations alongside text and vision, with dedicated actions for extracting information from each. WebArena-Pro runs each task in isolation and supports reproducible, parallel evaluation. Tasks are authored through a dedicated annotator interface, filtered by LLM-assisted triage, and finally validated by humans before release. Project page: https://webarena-pro.github.io.
1 Introduction

Figure 1: Overview of WebArena-Pro. (A) Domain heterogeneity. WebArena-Pro spans 20 self-hosted web applications across six domain categories (productivity, communication, analytics, business operations, design and media, and travel), each modeled on a widely used service such as Notion, Slack, Spotify, Figma, or Airbnb. The full set of applications and their reference services are listed in Table 2. (B) Multimodal observation and action space. WebArena-Pro extends the agent’s observation space beyond text and vision to include audio and video. Embedded media sources are exposed to the agent through the accessibility tree, and agents invoke transcribe() and extract_frames() actions to convert temporal media into a form usable during browser workflows. If the agents handle native audio and video processing, they invoke listen() and watch() actions.
Web agents driven by large language and vision-language models have moved quickly from synthetic clicking tasks toward broader browser work, including drafting and triaging messages, updating records in business applications, extracting insight from dashboards, editing media, and coordinating across heterogeneous tools (Abuelsaad et al., 2024; Deng et al., 2023; Gur et al., 2023; He et al., 2024). A growing body of benchmarks has supported this progress, offering self-hosted web environments (Zhou et al., 2023; hattami et al., 2025), visually grounded tasks (Koh et al., 2024; Miyai et al., 2025), workplace-style scenarios (Drouin et al., 2024; Xu et al., 2025), computer-use settings beyond the browser (Xie et al., 2024), and increasingly large task pools (Aggarwal et al., 2026). As models improve and the scope of attempted tasks widens, the design of the evaluation itself becomes a central question.
Despite this progress, current self-hosted web-agent benchmarks have limitations relative to the conditions needed for realistic and diverse measurement, as summarized in Table 1. First, prior self-hosted benchmarks cover only a small number of web applications drawn from a few software categories, which limits the heterogeneity of interfaces, workflows, and data models that an agent encounters during evaluation. Second, modality coverage is limited to text and vision, even though many real browser workflows involve temporal media such as audio and video embedded in web pages. A parallel line of live benchmarks operates on real production websites (Deng et al., 2023; Xue et al., 2025; He et al., 2024), broadening site coverage beyond what self-hosted benchmarks offer. However, they sacrifice reproducibility, since pages, content, layouts, and policies drift between runs, making consistent evaluation across rollouts difficult.
To this end, we introduce WebArena-Pro, a benchmark for web agents that addresses these limitations. First, addressing the application coverage gap, WebArena-Pro spans 20 self-hosted web applications across six domain categories (productivity, communication, analytics, business operations, design and media, and travel), with applications modeled on widely used services such as Notion, Slack, Spotify, Figma, and Airbnb (Table 2 lists all 20). Second, addressing the modality gap, WebArena-Pro evaluates audio and video as core observations alongside text and vision, exposing media sources through the accessibility tree and providing transcribe() and extract_frames() actions so that agents can incorporate temporal media directly into browser workflows. Third, addressing the reproducibility limitation of live benchmarks, WebArena-Pro runs each task in isolation against per-task seeded container state, supporting reproducible parallel evaluation that avoids drift between runs.
WebArena-Pro contains 300 tasks categorized by site coverage (204 single-site, 96 cross-site) and modality (221 text/vision, 79 audio/video), as detailed in Table 3. Unlike many prior benchmarks that generate many task instances from a small set of templates, each task in WebArena-Pro has its own dedicated template, which yields a more diverse evaluation (Table 1). Tasks are authored through a dedicated annotator interface and pass through a two-stage filter, in which LLM-assisted triage flags candidates that appear infeasible or trivial and human reviewers make the final acceptance decision. This pipeline keeps task quality grounded in human judgment while using LLM assistance to scale the authoring process. Our contributions are as follows:
•	• Heterogeneous web coverage. We construct a benchmark of 20 self-hosted web applications across six domain categories with distinct interface conventions, workflows, and data models.

•	• Audio and video as core web observations. We extend the web-agent action and observation space to temporal media, exposing audio and video sources through the accessibility tree and providing transcribe() and extract_frames() actions so that agents can use embedded media directly within browser workflows. Omni agents are provided with listen() and watch() actions.

•	• Reproducible, parallel evaluation. We run each task in isolation against per-task seeded container state, supporting reproducible parallel rollouts and avoiding drift between runs.

•	• Human-validated benchmark construction. We release a task creation pipeline that combines an annotator interface, LLM-assisted infeasibility and triviality triage, and final human validation.

2 Related Work
Table 1: Comparing WebArena-Pro to existing reproducible benchmarks for web and computer-use agents. “Isolation” refers to per-task environment reset enabling contamination-free parallel execution. “Human-curated” indicates that tasks are authored or verified by humans rather than auto-generated. A half-circle (◐) indicates partial support. §WorkArena Suite combines WorkArena (33 templates instantiated to 19,912 instances) and WorkArena++ (682 compositional tasks, each sampling from thousands of valid configurations). †OSWorld targets desktop applications rather than websites, with “# Envs” showing its 9 application domains. ‡Gym-Anything’s environments and tasks are LLM-generated at scale rather than human-curated.

Tasks
Modalities
Eval & Execution
Benchmark
# Envs
Templates
Instances
Vision
Audio
Video
Isolation
Human-curated
WebArena (Zhou et al., 2023)
✗
✗
✗
✗
✓
VisualWebArena (Koh et al., 2024)
✓
✗
✗
✗
✓
WebChoreArena (Miyai et al., 2025)
✓
✗
✗
✗
✓
WorkArena Suite§ (Boisvert et al., 2024; Drouin et al., 2024)
✓
✗
✗
◐
✓
TheAgentCompany (Xu et al., 2025)
✓
✗
✗
✓
✓
OSWorld† (Xie et al., 2024)
✓
✗
✗
✓
✓
Gym-Anything‡ (Aggarwal et al., 2026)
10,000+
10,000+
✓
✗
✗
✓
✗
WebArena-Pro (ours)
✓
✓
✓
✓
✓
Self-Hosted Web Benchmarks.
WebArena is the closest predecessor to WebArena-Pro. It introduced a self-hosted benchmark for realistic web navigation over six web applications, with agents completing natural-language tasks by operating a browser (Zhou et al., 2023). VisualWebArena (Koh et al., 2024) extended the setting to visually grounded tasks where success depends on understanding screenshots rather than only DOM text, and WebChoreArena (Miyai et al., 2025) stressed long-horizon, tedious browsing patterns with self-hosted websites as well. While these benchmarks provide valuable foundations for realistic and reproducible web-agent evaluation, WebArena-Pro differs along three axes visible in Table 1. First, it covers 20 applications across six domain categories, the broadest application coverage among self-hosted web benchmarks. Second, it enforces per-task isolation by explicitly resetting application state between tasks. In contrast, these benchmarks retain state across tasks, so backend changes an agent makes while solving one task persist into the next and can contaminate later evaluations. Third, it authors each task as its own dedicated template. In contrast, these benchmarks instantiate many task instances from a smaller template set (e.g., 241 templates for 812 instances in WebArena), which may lead to a less diverse evaluation.
Enterprise Benchmarks.
A parallel line of work pushes toward workplace realism. WorkArena evaluates agents on common knowledge-work tasks in ServiceNow (Drouin et al., 2024), and WorkArena++ extends this direction with compositional planning tasks and automatically generated ground-truth trajectories (Boisvert et al., 2024). TheAgentCompany simulates a small company across a handful of internal services and introduces non-binary partial scoring (Xu et al., 2025). These benchmarks emphasize enterprise workflows, long-horizon planning, and task composition. WebArena-Pro is complementary; rather than centering on one enterprise platform, it spans productivity, communication, analytics, business operations, design and media, and travel applications, while still retaining stateful authenticated workflows.
Live and Computer-Use Benchmarks.
Other benchmarks broaden the evaluation setting in a different direction. Mind2Web studies generalization to real websites using collected human demonstrations (Deng et al., 2023), and OnlineMind2Web (Xue et al., 2025) considers a live variant where the target websites may change over time. Live benchmarks improve ecological validity but make repeatability difficult, since pages, data, policies, and layouts can drift between evaluations. WebArena-Pro instead uses self-hosted applications and seeded data, which makes failures easier to reproduce and enables backend-state evaluation. Beyond the browser, computer-use benchmarks such as OSWorld (Xie et al., 2024) broaden the target from browsers to full desktop environments, and Gym-Anything (Aggarwal et al., 2026) pursues a different scaling axis by using LLMs to configure environments and auto-generate evaluators. WebArena-Pro instead focuses specifically on web software, where browser instrumentation and application-level reset can be made reliable enough for controlled experiments, and keeps task authoring human-validated.
Multimodal Web Benchmarks.
VisualWebArena showed that many web tasks require visual grounding and that text-only agents miss information that is obvious to humans (Koh et al., 2024). WebArena-Pro follows this motivation and extends multimodal support beyond static visual content to include audio and video. To enable this, we add new actions to the action space of the agent, such as transcribe() and extract_frames(). The agent invokes transcribe() to convert an audio source to text and extract_frames() to sample representative frames from a video source. The resulting transcripts are merged into the accessibility-tree observation as synthetic nodes, while extracted frames are returned as image content alongside the AXTree, so the agent perceives temporal media within the same observation structure it already uses for the rest of the page (Figure 1). Finally, VideoWebArena (Jang et al., 2025) keeps the original WebArena websites and adds external tutorial videos that agents must draw facts or skills from. Unlike VideoWebArena, WebArena-Pro builds its audio and video content into the 20 new self-hosted applications, so multimodal understanding is part of the environment itself.
3 WebArena-Pro
Table 2: The 20 self-hosted web applications in WebArena-Pro, grouped by domain. Each application is a self-hosted instance whose interface and workflow patterns are modeled on a widely-used reference application, while data and exact feature scope are controlled by the benchmark.
Domain
Site
Reference application
Description
Productivity
MyDrive
Dropbox
Personal cloud file storage and sharing

NextCloud
Google Drive
Collaborative file storage with calendars, contacts, and chat

Notion
Notion
Notes and knowledge-management workspace

Password-Manager
1Password
Password and credential vault
Communication
Mattermost
Slack
Team messaging with channels and direct messages

Thunderbird
Gmail
Email client with folders and contacts

X-Lite
X (Twitter)
Microblogging and social posting
Analytics
Metabase
Power BI
Business-intelligence dashboards and SQL queries

PipeCRM
Pipedrive
Sales pipeline and contact management
Business ops.
ERP-Next
Salesforce
Customer and supplier chain management

Firefly
Mint
Personal finance and budget management

JobPortal
Handshake
Job postings and application tracking

Minerva-Lite
University LMS
Courses, assignments, and grades

Peppermint
Zendesk
Customer-support ticketing
Design & media
AcidWave
Spotify
Music streaming with lyrics and playlists

Immich
Google Photos
Photo library with albums and search

Penpot
Figma
Web-based design and prototyping

YT-Lite
YouTube
Video hosting and playback
Travel
Flight-Search
Google Flights
Flight search and itinerary planning

TravelMap
Airbnb
Travel and lodging booking
3.1 Web Environments
WebArena-Pro consists of 20 self-hosted web applications grouped into six domain categories, listed in Table 2. Each application runs as a Docker container with seeded data and fixed login credentials, and is reachable at a fixed local URL during evaluation. Before each task, the container state is reset to its seeded baseline, so changes made by an agent during one task do not persist into the next. Local hosting also fixes the application version and the database contents across runs, which removes the drift in pages, data, or policies.
The six domains are productivity, communication, analytics, business operations, design and media, and travel. Within each domain the applications share a broad task family, such as file management in productivity or dashboard analysis in analytics, but differ in interface conventions, authentication flows, and backend state schemas. NextCloud and MyDrive both store files, for example, but they expose distinct REST APIs, distinct folder and permission models, and distinct Document Object Model (DOM) structures, so an agent that has learned to operate one is not guaranteed to transfer to the other. This grouping is what allows WebArena-Pro to test transfer at the level of interface and backend conventions, rather than memorization of a single product.
Each application is modeled on a familiar reference application, listed in the third column of Table 2, which names the workflow pattern reproduced rather than implying data or feature parity.
3.2 Tasks and Action Space
Table 3: Qualitative examples of WebArena-Pro tasks, organized by site coverage (single-site or cross-site) and modality (text/vision or audio/video).
Coverage
Modality
Sites
Example intent
Single-site
Text/Vision
Flight-Search
Set the displayed currency to USD. Find the fastest one-way economy flight from New York (JFK) to Los Angeles (LAX) on 2026-06-15. If multiple flights are tied for the shortest total travel time, choose the first tied flight shown after sorting by Fastest.

Audio/Video
YT-Lite
In the video "Tips for winter biking", does the creator record himself from a first person point of view?
Cross-site
Text/Vision
Notion, Peppermint
Create a Notion page summarizing the VPN drops ticket and naming its assigned owner.

Audio/Video
Mattermost, Acidwave
Send Mike a direct message recommending a rock song suitable for someone going through a breakup.
A task in WebArena-Pro is specified by a natural-language intent, one or more starting sites, an authenticated browser state, and an evaluation specification that determines success and partial credit (Section 3.3). WebArena-Pro contains 300 tasks, with each task authored as its own dedicated template (Table 1).
We categorize these tasks along two independent dimensions, namely site coverage and modality, with qualitative examples in Table 3. Along site coverage, 204 tasks are single-site and require the agent to complete a workflow within one application, while 96 are cross-site and require the agent to coordinate between two or more applications, probing transfer across the interface and backend conventions of Section 3.1. Along modality, 221 tasks rely only on text and vision (text/vision tasks), while 79 are audio/video tasks that require information embedded in temporal media on a page, such as the spoken content of a podcast or the visual content of a video.
The default action space follows the BrowserGym convention (Chezelles et al., 2025), with element-targeted actions (click, fill, select_option, scroll) and navigation actions (goto, go_back). The observation space exposes each page as both a structured accessibility tree and a screenshot, enabling evaluation of text-only and vision-language agents under the same task specifications.
To support audio/video tasks, we extend this default action space by surfacing audio and video sources as nodes in the accessibility tree and introducing four actions that operate on them (Figure 1).
•	• transcribe(url, start, end): Returns a transcript of the audio segment from start to end (in seconds) using a local Whisper model.

•	• extract_frames(url, n, start, end) (vision-language agents only): Returns n
n

evenly spaced frames from the video segment between start and end (in seconds).

•	• listen(url, start, end) (omni models only): Provides the audio segment from start to end (in seconds) as direct audio input to the model.

•	• watch(url, start, end, include_audio) (omni models only): Provides the video segment from start to end (in seconds) as direct video input to the model, optionally including synchronized audio.

The agent invokes these actions when it judges that the audio or video content is needed for the task. The resulting transcripts and extracted frames from transcribe() and extract_frames() are returned as observations in the next step, with transcripts merged into the accessibility tree as synthetic nodes and frames returned as image content alongside the accessibility tree. For omni models, listen() and watch() allow the videos and audio to be sent with the accessibility tree and processed by the model as a different modality.
3.3 Evaluation
We evaluate each trajectory with a rubric-based verifier. Every task is paired with a small set of human-written criteria, tagged as [action] or [outcome]. Action rubrics measure whether the agent performed required steps, such as searching, filtering, or submitting a form. Outcome rubrics measure whether the final state of the website or the final answer satisfies the request, and for question-answering tasks they include a reference answer. We organize the rubrics of a task into a directed acyclic graph (DAG) with one rubric node per criterion. A rubric node that depends on a failed rubric node is counted as failed. A task counts as a success only when all of its rubric nodes pass, and we report the success rate as the fraction of tasks that succeed.
Each grader decides whether a rubric is satisfied, and each rubric node uses one or more graders. There are three kinds of graders. (1) Deterministic graders query the backend state of the website, for example whether a booking exists, or look for required strings in the final answer of the agent. (2) Heuristic graders match patterns in the URLs the agent visited and the actions it took. (3) An LLM judge reads the trajectory and the rubric. When a rubric has an unambiguous expected result, such as an exact name in the answer, a deterministic grader decides whether the rubric node passes or fails on its own. Otherwise, the graders are applied in the order deterministic, heuristic, then LLM judge. If a grader finds the rubric satisfied, the rubric node passes. If not, the next grader is tried, so that a correct but unexpected solution can still be recognized. The LLM judge always comes last and makes the final decision, and it is the only grader for rubrics that cannot be verified from the backend state or the actions of the agent.
Table 4: Qualitative rubric example from the NextCloud task configuration. The judge verifies whether the agent performed actions 1 and 2, and verifies outcomes 3 and 4 at each step.
#
Type
Criterion
Action
The agent viewed the Project Alpha Talk history.
Action
The agent typed “Client Meeting Update” as the name for a new file.
Outcome
The content of the “Client Meeting Update” file states that the client meeting moved to next Thursday.
Outcome
A file named “Client Meeting Update” exists in the Nextcloud file directory.
3.4 Benchmark Construction
Figure 2: Qualitative example of a Qwen3.6-27B agent trajectory in WebArena-Pro. Given a single-site audio/video task on YT-Lite, namely “In the video, Zener Diodes: The Unsung Heroes of Electronics, was there any act of soldering shown?”, the agent first clicks the matching video thumbnail. On the video page, it invokes transcribe() to read the spoken content and extract_frames() to sample 10 representative frames. The transcript does not mention soldering, but the extracted frames at
t
=
t=128.6
s and
t
=
t=144.7
s show a soldering iron, and the agent answers accordingly. The rubric verifier confirms a passing trajectory.
Mock Data and Personas.
Each application is shipped with seeded data so that tasks operate on a realistic, non-empty state. Seed contents are application-appropriate and include documents, files, messages, calendar events, dashboards, listings, support tickets, and similar records, as well as the relations between them, such as channel memberships, file shares, and assignments. Each application is also seeded with one or more user personas, represented by credentials and pre-populated account state, so that tasks begin from an authenticated browser session.
Task Creation Pipeline.
Tasks are authored by an annotator team composed of the authors of this paper. Through a dedicated annotator interface, an annotator writes the natural-language intent, selects the relevant sites, and drafts the evaluation rubric. Each candidate then undergoes an automated triage step that flags trivial tasks by running against an LLM-based agent and discarding those solved correctly on the first attempt. Tasks that pass triage are reviewed by a second annotator on the live application, who confirms feasibility, finalizes the rubric items used for scoring, and confirms the difficulty label. Human validation is the gating step before a task enters the released benchmark, and we do not release tasks that fail any of these checks.
4 Experiments
4.1 Experimental Setup
Environment Setup.
We evaluate agents by running each task in a BrowserGym-compatible browser environment Chezelles et al. (2025). At the beginning of an episode, the benchmark starts a fresh website container, waits for readiness, performs the required UI login, and navigates the browser to the task start URL. The agent receives the natural-language intent, with the list of accessible websites for the task, and then acts in the browser until it calls done() or send_msg_to_user(), or reaches the maximum number of steps. Each task is limited to 50 browser actions. We report success rates using the benchmark’s evaluator output.
Modeling.
We evaluate representative agent architectures paired with different language, vision-language, and omni models. Each agent has its own configuration and action space. For instance, GenericAgent Chezelles et al. (2025); Drouin et al. (2024) is a ReAct Yao et al. (2023) agent that asks for chain-of-thought (Wei et al., 2022) and an action at each step. It uses the BrowserGym Chezelles et al. (2025) harness to obtain observations and act on the web page. In our setup, GenericAgent instances receive the same task intent, browser observation, and high-level action space. GenericAgent instances operate on the accessibility tree, with screenshots augmented with Set-of-Mark Yang et al. (2023). They also use our WebArena-Pro custom action set, which is derived from the bid action set from BrowserGym, and augmented with done(), transcribe(), and extract_frames() actions, which respectively allow finishing the current task, transcribing audio segments, and extracting frames from video segments (Section 3.2). The action space for omni agents includes listen() and watch() instead, for direct modality interaction with both audio and video, respectively.
OpenCode, Codex, and Claude Code are evaluated via the Harbor Harbor Framework Team (2026) harness. These coding agents are provided with a Playwright MCP and an augmented media MCP to allow transcribe() and extract_frames() functions. Playwright MCP handles the observation extraction and action execution on the browser. Detailed setup of these agents is given in Appendix A.
We select twelve models as agent backbones: seven open-source models, including Qwen 3.5 9B, Qwen 3.6 27B, Qwen 3.8 27B, Qwen 3.8 Max Prime, Gemma4 26B A4B, Gemma4 31B (Farabet and Lacombe, 2026), and Kimi 3.1 Pro. And five closed-source models, including Gemini 3.1 Flash Lite, Gemini 3.1 Pro (Pichai et al., 2025), Claude Opus 4.7 (Anthropic, ), Claude Opus 5.5, and GPT 6.1 Sol. We evaluate Gemini3.1 Pro as both a text and an omni model. In the latter, it leverages raw audio and video files returned by the omni action space.
For all models, we enable extended thinking—reasoning effort set to high—and set the temperature to 1.0, following the recommendations of the respective model developers. We also cap the maximum number of tokens per step at 40k Chezelles et al. (2025); Drouin et al. (2024) for GenericAgent runs.
Rubric-based LLM Judge.
We use Qwen 3.6 27B as the LLM judge, the last grader of the rubric-based verifier described in Section 3.3. We chose it over more expensive alternatives, Gemini 3.1 Pro and Kimi 2.6, because it agrees with human annotations nearly as well while being open-weight and cost-efficient (Appendix D).
Metrics.
We report task Success Rate (SR) as our primary metric, defined as the fraction of tasks for which every rubric passes under the rubric-based grader of Section 3.3. To capture partial progress on unsuccessful tasks, we also report a partial-completion score that measures the fraction of rubric items passed per task, in Appendix B.2.
4.2 Main Results
Table 5: Success rates (SR) of agents on WebArena-Pro at 50-step budget, broken down by domain category. Domain columns abbreviate Productivity (Prod.), Communication (Comm.), Analytics (Anlt.), Business Operations (BusOps), Design & Media (Design), and Travel. Success requires a final reward of 1. Domain task counts are 53, 44, 16, 63, 98, and 26, respectively (300 overall). †Omni uses watch() and listen() functions.

Domains SR (%)

Agent
Model
Prod.
Comm.
Anlt.
BusOps
Design
Travel
Overall SR (%)
GenericAgent
Qwen 3.5 9B
Qwen 3.6 27B
Qwen 3.8 27B
Gemma4 26B A4B
Gemma4 31B
Gemini 3.1 Flash Lite
Gemini 3.1 Pro omni†

Claude Opus 4.7
OpenCode
Gemini 3.1 Pro
Qwen 3.8 Max Prime
Kimi 3.1 Pro
Codex
GPT 6.1 Sol
Claude Code
Claude Opus 5.5
Table 5 reports the success rate of each agent at a 50-step budget. Both Codex with GPT 6.1 Sol and Claude Code with Claude Opus 5.5 achieves the highest overall SR at 62.3%, followed by OpenCode with Kimi 3.1 Pro at 60.3%, and OpenCode with Qwen 3.8 Max Prime at 55.7%. Among GenericAgent configurations, Gemma4 31B and Gemini 3.1 Pro with omni support tie for the highest SR at 30.3%, while the Qwen models lag well behind at 5.0% and 15.7%. Even the strongest configuration leaves 38% of tasks without a recorded success. These results demonstrate remaining headroom on WebArena-Pro, while highlighting the wide variation in performance across model and agent configurations.
Performance also varies across domains, which shows the heterogeneity of the benchmark (Section 3.1). Communication yields the highest success rate for each of the five coding-agent configurations: Codex reaches 81.8%, followed by OpenCode with Kimi at 79.5%, Claude Code at 72.7%, OpenCode with Qwen at 70.5%, and OpenCode with Gemini at 65.9%. Codex and Claude Code tie for the lead in Productivity at 60.4%, while Claude Code leads in Design & Media at 65.3% and Business Operations at 57.1%. OpenCode with Kimi leads in Analytics at 68.8%. Travel remains challenging, with the best SR of 57.7% achieved by Codex with GPT 6.1 Sol. No configuration leads outright in every domain, and even the strongest domain-specific results leave room for improvement.
4.3 Site Coverage and Modality
In Table 6, we report the success rate of each agent decomposed along two task axes, site coverage (single-site and cross-site) and modality (text/vision and audio/video). Cross-site tasks consistently yield lower success rates than single-site tasks, but the magnitude of the drop varies across agents. GenericAgent with Gemma4 31B shows the largest gap, falling from 38.2% on single-site tasks to 13.5% on cross-site tasks, a drop of 24.7 percentage points. Codex leads on single-site tasks at 67.2%, but drops to 52.1% on cross-site tasks. Claude Code achieves the highest cross-site SR at 55.2%, compared with 65.7% on single-site tasks, yielding the smallest gap among the five coding-agent configurations at 10.5 percentage points. These results indicate that coordinating actions across multiple applications remains a substantial challenge for current agents.
The modality breakdown reveals a more varied pattern. Within GenericAgent, audio/video tasks yield higher success rates than text/vision tasks for all models except Gemma4 26B A4B. This pattern may partly reflect the structured access provided by transcribe() and extract_frames(), which convert audio/video content into language and image inputs that these models can process. However, this advantage does not hold consistently across coding-agent configurations. OpenCode with Qwen 3.8 Max Prime and Kimi 3.1 Pro, Codex, and Claude Code perform worse on audio/video tasks than on text/vision tasks. OpenCode with Gemini 3.1 Pro instead shows a small audio/video advantage of 1.9 percentage points. Codex and Claude Code tie for the highest SR in both modalities, achieving 64.3% on text/vision tasks and 57.0% on audio/video tasks. Thus, relative performance across modalities varies with the agent–model combination.
Table 6: Success rate (SR) of agents on WebArena-Pro at a 50-step budget, decomposed along the two task axes of Section 3.2. The site coverage axis splits the 300 Test tasks into 204 single-site and 96 cross-site tasks, and the modality axis splits them into 221 text/vision and 79 audio/video tasks. Best values are bold, and second-best are underlined.

Site Coverage
Modality
Agent
Model
Single-site (%)
Cross-site (%)
Text/Vision (%)
Audio/Video (%)
GenericAgent
Qwen 3.5 9B
Qwen 3.6 27B
Qwen 3.8 27B
Gemma4 26B A4B
Gemma4 31B
Gemini 3.1 Flash Lite
Gemini 3.1 Pro omni

Claude Opus 4.7
OpenCode
Gemini 3.1 Pro
Qwen 3.8 Max Prime
Kimi 3.1 Pro
Codex
GPT 6.1 Sol
Claude Code
Claude Opus 5.5
4.4 Media Tools Ablation
Table 7: Media-tool ablations on the Test split with a 50-step cap. Values report full-task SR (%; final reward equals 1). Results are shown for all evaluated tasks and a conservative, post hoc media-content-dependent subset selected by auditing task metadata, thumbnails, and grading criteria. T/F denotes transcribe() and extract_frames(); W/L denotes watch() and listen().

All Tasks
Media-Content-Dependent Subset
Model
Configuration
AcidWave
YT-Lite
Overall
Audio
Video
Overall

n
=
n=35
n
=
n=44
n
=
n=79
n
=
n=20
n
=
n=23
n
=
n=43
Gemini3.1 Pro
No media tools

T/F only

W/L only
Qwen 3.6 27B
No media tools

T/F only
Opus 5.5
No media tools

T/F only
In this section, we report an ablation study on how much media access contributes to agent performance. We compare three configurations. (1) No media tools, where the agent cannot access audio or video content. (2) Tool-based media access (T/F only), where the agent calls transcribe() to obtain transcripts of audio and extract_frames() to obtain frames of videos. (3) Native omni access (W/L only), where the omni model Gemini 3.1 Pro receives the audio and video content directly as input. We evaluate all 79 tasks on AcidWave and YT-Lite, the two websites centered on audio and video. We also report results on a subset of 43 tasks that cannot be solved from titles, metadata, or thumbnails alone. Table 7 shows the results. On this subset, removing the media tools drops Gemini 3.1 Pro and Qwen 3.6 27B to 0% on audio tasks; Gemini 3.1 Pro solves a single video task, which we attribute to a correct guess. Claude Code with Opus 5.5 retains 14.0% without media tools but rises to 48.8% with them.
5 Discussion
Costs.
The cost of each agent run depends on its architecture, harness, and underlying model. We report recorded API costs for a 300-task evaluation, including retries and recovery runs but excluding hosting infrastructure. GenericAgent costs approximately USD 800 with Claude Opus 4.7. For the coding agents, recorded costs including agent inference are USD 386 for Claude Code with Opus 5.5, USD 166 for Codex with GPT 6.1 Sol, USD 689 for OpenCode with Qwen 3.8 Max Prime, and USD 340 for OpenCode with Kimi 3.1 Pro. Judging with Qwen 3.6 27B through OpenRouter accounts for less than USD 4 per 300-task evaluation in these coding-agent runs.
Future work.
The same self-hosted infrastructure that supports parallel evaluation can also serve as a training environment, where the rubric-based verifier provides a per-task reward signal for reinforcement learning or rejection sampling. The controlled environment also supports robustness studies that perturb the underlying web pages to test resilience to UI drift and prompt injection. Finally, expanding the action space to richer temporal modalities such as live voice and streaming video would let the benchmark track agents that move beyond static page interaction.
6 Conclusion
We presented WebArena-Pro, a reproducible benchmark of 300 human-validated tasks across 20 self-hosted web applications spanning six domain categories. It treats audio and video as core observations alongside text and vision, and runs each task in container isolation for reproducible parallel evaluation. Across twelve model backbones and four agent harnesses, the strongest agent, Claude Code with Opus 5.5 and Codex with GPT 6.1 Sol, reach only 62.3% success at a 50-step budget, with cross-site tasks remaining harder than single-site ones, and media-access ablations demonstrate the importance of accessing audio and video content. These results indicate considerable headroom for progress on heterogeneous, multimodal web agents.
Limitations
We note the following limitations to our work.
Limited Temporal Interaction.
Our action-space extension covers only prerecorded audio segments and discrete video frames, leaving richer temporal interaction modalities such as voice dialogue and live video streams to future work.
Evaluation Comparability and Reliability.
Our comparisons evaluate particular combinations of models, harnesses, and tool configurations. Performance differences cannot generally be attributed to model capability or harness design alone. A shared 50-step budget also does not equalize computational resources: agents differ in token consumption, native tool use, observation frequency, and latency. Reported costs depend on provider pricing and cache utilization. Controlled comparisons across harnesses and repeated runs would strengthen conclusions about efficiency and reliability.
Acknowledgements
Xing Han Lù acknowledges the support of the Natural Sciences and Engineering Research Council of Canada (NSERC) [funding reference no. 579403]. Siva Reddy is supported by the Canada CIFAR AI Chair program, an NSERC Discovery Grant, and a Sloan Fellowship. This project is also supported by the ServiceNow–Mitacs Accelerate program. Gunhee Kim, Fatemeh Pesaran Zadeh, Dongjin Kang, and Seyeon Choi are supported by the IITP(Institute of Information & Communications Technology Planning & Evaluation)-ITRC(Information Technology Research Center) grant funded by the Korea government(Ministry of Science and ICT)(IITP-2025-RS-2024-00437633), Institute of Information & Communications Technology Planning & Evaluation(IITP) grant funded by the Korea government(MSIT) [No. RS-2025-25442338, AI star Fellowship Support Program(Seoul National Univ.); No. RS-2021-II211343, Artificial Intelligence Graduate School Program (Seoul National University)], and Basic Science Research Program through the National Research Foundation of Korea(NRF) funded by the Ministry of Education(RS-2023-00274280).