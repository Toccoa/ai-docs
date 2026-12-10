# 原文存档｜From Prompt Engineering to Context Engineering: A Practical Guide for Contemporary AI Tools

> 来源：arXiv 2612.12444（University of Texas Southwestern Medical Center）　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.12444
> 说明：本文件为原文存档（arXiv PDF 文本提取并按节重整，正文自 Abstract 起，致谢与参考文献已去），供与中文译文对照。

---

# From Prompt Engineering to Context Engineering: A Practical Guide for Contemporary AI Tools

Abstract

**Background:** Since the advent of AI chatbots, marked by the public release of ChatGPT in late 2022, prompt engineering has taught users how to phrase a request to a generative AI system. In 2025 and 2026 the leading AI assistants changed shape. They now keep memories, hold project files, connect to email and cloud drives through standard protocols, load reusable skills, browse the web, work inside computer folders, and in robotics, sense the physical world. The quality of an answer now depends less on the wording of one prompt and more on everything the model can see when it acts.

**Purpose:** This article offers a practical, user-centered guide to context engineering, which we define as the deliberate design, assembly, maintenance, and governance of all the information, tools, and environmental signals available to an AI system at the moment it acts, so that the task becomes plausibly solvable.

**Approach:** We trace the shift from prompt to context engineering, review the fast-growing literature, and compare the context features of ChatGPT, Claude, Gemini, Perplexity, Grok, and Microsoft Copilot as of December 2026.

**Contributions:** We introduce three reusable tools for practitioners. The CONTEXT stack names seven layers a user can engineer (Charter, Objects, Notes, Tools, Environment, eXchange, Trail). The 5C lifecycle (Capture, Curate, Compose, Compress, Carry over) describes how to manage context across sessions. The context maturity ladder (L0 to L6) places a workflow on a path from a single prompt to embodied agents. We add a taxonomy of seven context failure modes, tool-specific tips, a context card template, and worked examples for research, teaching, software, and office work. Conclusion: Prompt engineering remains useful, but it is now one layer inside a larger discipline. Users who engineer context deliberately get more accurate, more personal, and more resumable results, and they also take on new duties for privacy and security.

## 1 Introduction

### 1.1 From prompts to contexts

When ChatGPT reached the public in late 2022, the most visible skill for getting good results was prompt engineering, the craft of writing clear, specific, and well-structured instructions [1]. Practical guides on roles, examples, constraints, and step-by-step reasoning spread quickly, and research on in-context learning and chain-of-thought prompting gave these habits a scientific footing [2-6]. The prompt was the main lever a user could pull, because the model knew nothing about the user beyond the text typed into one chat window. That situation no longer holds. By late 2026 a typical AI assistant can remember facts from earlier conversations, read a folder of project files, search the web, open a user's email or calendar through a connector, load a packaged skill, or work directly inside a folder on the user's computer [7-12]. A short prompt such as "draft the next section" can produce excellent work in one setting and poor work in another. The difference lies in what surrounds the prompt. Practitioners began to call this broader craft context engineering in mid-2025 [13], and engineering teams and researchers adopted the term within months [14, 15]. A simple analogy helps. A prompt is like the question a manager asks a new colleague. Context is everything that colleague knows when the question arrives, such as the project brief, past emails, the shared drive, the team's rules, the tools on the desk, and even the room they are standing in. A brilliant question to a colleague with no briefing still produces a weak answer. A plain question to a well-briefed colleague usually produces a strong one.

### 1.2 Why context engineering matters now

Three trends make context the new center of gravity. First, context windows grew from a few thousand tokens to hundreds of thousands and, for some models, about one million tokens. A bigger window does not guarantee better use, however. Models attend unevenly to long inputs, recall facts in the middle of a long context less reliably than facts at the edges, and degrade as irrelevant material piles up [16-18]. Anthropic's engineers describe this as an attention budget that every extra token spends [14]. Second, assistants became agents. They plan, call tools, and act across many steps, so each step depends on what earlier steps left in context [19-23]. Third, open standards such as the Model Context Protocol (MCP) and Agent Skills made it cheap to plug new data sources and procedures into many different assistants [24-26]. Context has become something users can build, share, and reuse.

### 1.3 Related work and the gap this guide fills

The research literature on context engineering is young but growing fast. Mei et al. published a broad technical survey that organizes the field into context retrieval and generation, context processing, and context management, together with system implementations such as retrievalaugmented generation, memory systems, and multi-agent systems [15]. Hua et al. placed context engineering in a longer history of human-computer interaction and proposed eras defined by machine intelligence [27]. Zhang et al. treated contexts as evolving playbooks that agents refine through generation, reflection, and curation [28]. Mohsenimofidi et al. studied how 466 open-source projects write and maintain AI context files for coding agents [29]. Other work has examined enterprise multi-agent architecture [30], a structured methodology for human-AI collaboration [31], and domain needs in healthcare and precision oncology [32, 33]. Classic research on context-aware computing offers an older and still useful definition of context as any information that characterizes the situation of an entity relevant to an interaction [34, 35]. Most of this work speaks to system builders, researchers, or one domain. Far less guidance exists for the much larger audience of everyday users, such as students, researchers, clinicians, engineers, teachers, and managers, who meet context engineering through product features like projects, memory, connectors, and skills. These users need to know what each tool offers, how to set up context once, and how to pick up work days later without starting over. This article addresses that gap with a practical, tool-oriented guide written for everyday users.

### 1.4 Contributions and structure

This article makes five contributions. (1) It gives a concise definition of context engineering and contrasts it with prompt engineering. (2) It proposes the CONTEXT stack, a seven-layer framework that maps every major product feature to a layer a user can engineer. (3) It compares the context features of six widely used AI assistants as of December 2026. (4) It provides the 5C lifecycle, tool-wise tips, a reusable context card, a failure-mode taxonomy, and worked examples. (5) It extends the discussion to physical and embodied context in robotics and sensing. Section 2 defines the field. Section 3 presents the CONTEXT stack. Section 4 reviews the tools. Sections 5 to 7 cover techniques, tips, and examples. Section 8 discusses failure modes and safety. Section 9 addresses physical context. Section 10 discusses maturity, limitations, and future work, and Section 11 concludes.

## 2 Defining Context Engineering

### 2.1 A working definition

In practice, "context" means every token and signal a model can use when it produces its next output. We propose the following working definition. Context engineering is the deliberate design, assembly, maintenance, and governance of all the information, tools, and environmental signals available to an AI system at the moment it acts, so that the task becomes plausibly solvable, efficient to compute, and safe to execute. The definition has four parts. "Design and assembly" refers to choosing what goes in. "Maintenance" covers keeping it current across sessions. "Governance" covers privacy, permissions, and security. "At the moment it acts" stresses that context is dynamic, since an agent's context changes after every tool call. This framing agrees with the practitioner view that the core skill is to provide all the context needed for the task to be plausibly solvable [13] and with the engineering view of context as a finite resource to be curated [14]. It also accommodates the survey view of context engineering as the systematic optimization of information payloads [15].

### 2.2 Prompt engineering versus context engineering

Prompt engineering and context engineering are not rivals. Prompt engineering is a subset that optimizes one layer, the immediate instruction. Context engineering optimizes the whole environment in which that instruction lands (Fig. 1). Table I summarizes the main differences. A useful rule of thumb is that prompt engineering asks "How should I say this?" while context engineering asks "What does the AI need to know, have, and be allowed to do even before I say anything?"

Fig. 1: Prompt engineering versus context engineering. (a) Prompt engineering optimizes a single message. (b) Context engineering treats the prompt as the core of a layered context that includes standing instructions (Charter), source material (Objects), memory (Notes), tools, and the environment. Table I: Prompt engineering versus context engineering. Dimension Prompt engineering Context engineering Unit of design A single message or prompt template Everything the model can perceive when it acts Core question How should I phrase this request? What must the AI know, have, and be allowed to do? Time horizon One turn or one chat Many sessions, days, or weeks Main levers Wording, role, examples, format, reasoning cues Instructions, files, memory, tools, environment, dialogue, handoff notes Typical failure Vague or ambiguous wording Missing, stale, excessive, leaked, or poisoned context Who does it Mostly the user, in the chat box User, product settings, developers, and the agent itself Evaluation Quality of one response Quality, consistency, and resumability across a workflow Main risks Hallucination, bias Also privacy, security, prompt injection, over-permissioned tools

A short example shows the difference. A user types "Write a reminder email to my team about the deadline." With no context, the assistant must invent the team, the deadline, the project, and the tone, and the result is a generic template. Now suppose the same user works inside a project whose instructions say "I lead a five-person imaging lab. Emails are friendly, brief, and

signed with my first name," whose files include the grant timeline, and whose connected calendar shows the submission date. The identical prompt now yields a specific, correctly dated, ready-to-send email. The prompt did not change. The context did.

### 2.3 The context window as a budget

Users often assume that more context is always better. Evidence shows otherwise. Language models retrieve information placed in the middle of long inputs less reliably than information at the beginning or end [16]. Benchmarks find that the effective context length of many models is shorter than the advertised length [17], and a 2025 evaluation of 18 models reported that performance becomes less reliable as input length grows, even on simple tasks [18]. Hallucination, the generation of fluent but unsupported content, is a known failure of language models, and noisy or conflicting input is among its recognized sources [36]. The practical lesson is that context should be treated as a budget. Good context engineering seeks the smallest set of high-signal information that makes the task solvable [14], and it uses retrieval, summarization, and compression to stay inside that budget [37-39].

## 3 The CONTEXT Stack: A Framework for Users

To make context engineering teachable, we group product features into seven layers that spell CONTEXT (Fig. 2). Each layer answers one question a user can ask before starting work.

Fig. 2: The CONTEXT stack. Seven layers that a user can engineer (Charter, Objects, Notes, Tools, Environment, eXchange, Trail), with typical product features for each layer.

### 3.1 Charter: what are the standing rules?

The charter holds durable instructions such as role, audience, goals, style, constraints, and red lines. Product features include custom instructions, project instructions, custom GPTs and Gems, and context files such as AGENTS.md or CLAUDE.md for coding agents [29]. A good charter is short, specific, and stable. It describes how to work, not what to do today.

### 3.2 Objects: what material does the task depend on?

Objects are the files, documents, datasets, images, and sources the task relies on. Project files, notebooks, and uploads place objects in context, while retrieval systems fetch only the relevant parts at run time [37, 38]. Users should prefer a few authoritative documents over many loosely related ones.

### 3.3 Notes: what should the AI remember?

Notes are persistent memories about the user, the project, and past decisions. Research systems such as MemGPT and generative agents showed how external memory can extend a model beyond its window [40-43]. Consumer assistants now offer saved memories, recall of past chats, and project-scoped memory [7, 8, 11]. Notes need regular review, because stale memories mislead as easily as missing ones.

### 3.4 Tools: how can the AI fetch fresh data and act?

Tools include web search, code execution, connectors to services such as email, calendars, drives, and code repositories, MCP servers, plugins, and skills. MCP standardizes how an assistant discovers and calls external tools and data [24, 25]. Agent Skills package the instructions, scripts, and reference files for a specific task into a reusable folder [26]. Tools turn a static context into a live one.

### 3.5 Environment: where is the AI working?

The environment is the digital or physical setting the AI can sense, such as a browser tab, a desktop folder, a screen, a camera feed, a microphone, or a robot's sensors. Desktop agents that work inside a chosen folder and browser agents that read, analyze, and act on web pages by clicking, uploading, or downloading are examples [9, 23]. Section 9 extends this layer to the physical world. 3.6 eXchange: what is still unclear? The exchange layer covers the two-way dialogue that fills gaps before and during work, such as clarifying questions, proposed plans, approval checkpoints, and feedback. Modern assistants and agents increasingly ask the user short questions before acting. Treating these questions as part of context, rather than as interruptions, improves first-pass quality.

### 3.7 Trail: how will the work resume?

The trail is the state that allows work to continue later, such as checklists, decision logs, handoff notes, summaries, version history, and checkpoints. Agents that write structured notes outside the context window can recover after the window is cleared [14]. For human users, a one-page handoff note is often the single most valuable piece of context engineering.

## 4 Context Engineering in Major AI Tools

Table II compares the context features of six assistants as of December 2026, and Fig. 3 shows a timeline of key milestones. The comparison shows strong convergence. Every major assistant now offers some form of standing instructions, project spaces, memory, file grounding, connectors, and agentic action. Table II: Context features of major AI assistants mapped to the CONTEXT stack (snapshot as of December 2026; availability varies by plan and region). Layer ChatGPT Claude Gemini Perplexity Grok Copilot Charter Custom instructions; project instructions; custom GPTs Profile preferences; project instructions; CLAUDE.md Personal instructions; Gems; notebook instructions Project instructions; default mode and model Custom instructions; project instructions Custom instructions; workspace settings Objects Project files; uploads Project files; uploads; local folders (Cowork) Notebooks synced with NotebookLM; Drive files Persistent project file system; local files on desktop Project files; uploads Microsoft OneDrive files; workspaces with documents and images Notes Saved memories; chathistory reference; project memory Memory from chat history; memory import Memory from past chats Brain, a selfimproving project memory Conversation memory Saved memories with admin retention Tools Apps and connectors (MCP); deep research; Agent Skills MCP connectors; Agent Skills; plugins Google app connections; Deep Research Over 400 connectors; skills Connectors; custom MCP; X and web search Microsoft 365 connectors; agents and plugins Environment Agent mode virtual computer and browser Cowork desktop agent; Claude in Chrome browser extension; computer use Gemini in Chrome; live camera and screen; robotics models Computer agent; Comet browser Web and X in real time Windows and Microsoft 365 apps eXchange Clarifying questions; plans in agent mode Clarifying questions; plans and approvals Clarifying questions in agentic tasks Approval rules in project instructions Conversational follow-up Approval before write-back Trail Project chats; memory Project chats; notes and files written by agents Notebook history Project summary updated by Brain Project chats Workspace history Distinctive strength Broad ecosystem and agent mode Long-running agentic work in files and code Google ecosystem and multimodal input Cited, searchgrounded research Real-time social and news context Enterprise Microsoft 365 data

Fig. 3: Selected milestones in the shift from the prompt era to the context era, 2020 to 2026 (positions are approximate within each year).

### 4.1 ChatGPT (OpenAI)

ChatGPT offers custom instructions for account-wide preferences and a memory system that combines saved memories with reference to past chats. OpenAI introduced memory in 2024 and expanded it in April 2025 so that ChatGPT can draw on earlier conversations [7]. Projects group chats, files, and project-level instructions, and project memory keeps that context separate from other work. Custom GPTs package instructions, knowledge files, and tools for reuse. Apps and connectors bring in data from services such as cloud drives and email, and they build on MCP. Agent mode, launched in July 2025, lets ChatGPT browse, run code, and act in connected services from a virtual computer [23]. Deep research produces cited reports, and ChatGPT is among the platforms that adopted the open Agent Skills format [26].

### 4.2 Claude (Anthropic)

Claude organizes work in Projects that hold files and instructions shared by every chat in the project. In March 2026 Anthropic made memory from chat history available to all users, including free users, and added a tool to import memories from other assistants [8]. Connectors based on MCP, which Anthropic later donated to an open foundation, link Claude to external services [24, 26]. Agent Skills, launched in October 2025 and released as an open standard in December 2025, package the instructions, scripts, and reference material that teach an agent a task [26]. Claude Code uses Markdown context files such as CLAUDE.md that describe a codebase [29], and Cowork, launched in January 2026, brings a similar agent to nonprogrammers by working directly in folders on the user's computer [9]. Anthropic also published a practitioner guide to context engineering, which describes compaction, structured note-taking, sub-agents, and just-in-time retrieval [14].

### 4.3 Gemini (Google)

Gemini's distinguishing strength is its integration with Google's ecosystem. Users can save personal instructions, allow Gemini to use past chats, and connect Google apps such as Gmail, Calendar, Drive, and Docs. Gems offer reusable custom assistants. In April 2026 Google added notebooks to the Gemini app. These give users a project space with custom instructions and source files that sync with NotebookLM [10]. Deep Research can draw on both the web and a user's own documents. Gemini also leads in multimodal and physical context, with live camera and screen sharing in its assistant and the Gemini Robotics models for embodied reasoning [44].

### 4.4 Perplexity

Perplexity began as an answer engine that grounds every response in cited web sources, which makes source selection its most important context control. Users can restrict searches to particular domains or to academic sources. In July 2026 Perplexity renamed Spaces to Projects. A Project now has a persistent shared file system, instructions, reusable skills, more than 400 connectors, and a self-improving memory called Brain that reviews past sessions and files between tasks so that each task starts with context from earlier work [11]. Its Computer agent edits files in place inside a Project.

### 4.5 Grok (xAI)

Grok's distinctive context source is real-time access to posts on X together with web search, which suits questions about breaking news and public sentiment. Grok offers memory of past conversations, projects with files and instructions, and file analysis. In May 2026 xAI added connectors for services such as Google Workspace, Outlook, OneDrive, SharePoint, Notion, and GitHub, and a "bring your own MCP" option for custom servers [12]. Users should weigh real-time social data carefully, because it is fast but noisy.

### 4.6 Microsoft Copilot and other tools

Microsoft Copilot grounds answers in Microsoft 365 data such as mail, files, meetings, and chats. In 2026 Copilot Notebooks evolved into Copilot Workspaces, shared spaces that accept documents and images as grounding context, and a Cowork mode takes on complex, multi-step tasks [45]. Coding assistants such as GitHub Copilot, Cursor, and Claude Code rely heavily on repository context files, and Agent Skills now run on more than 70 agent platforms [26, 29].

### 4.7 Convergence through open standards

Two open standards explain much of the convergence. MCP gives assistants a common way to reach tools and data [24, 25], and Agent Skills give them a common way to load procedures [26]. Both are now governed by the Agentic AI Foundation under the Linux Foundation [26]. For users this means that well-built context, such as a skill folder or an MCP connection, increasingly travels between tools. It also means that context engineering skills learned on one assistant transfer to the others.

## 5 Techniques and Best Practices: The 5C Lifecycle

Context is not set once. It evolves within a session and across sessions. We describe five recurring activities, the 5C lifecycle (Fig. 4).

Fig. 4: The 5C context lifecycle. Capture, Curate, Compose, Compress, and Carry over repeat within and across sessions so that work stays focused and can resume without starting over.

One simple and underused technique helps at every stage of the lifecycle, which is to ask the AI to ask first. Adding a line such as "Before you start, ask me up to five questions that would most improve the result" moves missing context from the AI's guesswork to the user's knowledge. It also reveals hidden assumptions early, when they are cheap to fix.

### 5.1 Capture

Capture gathers what the task needs. This includes the goal, the audience, the deliverable, success criteria, constraints, key files, and one or two examples of good output. A quick test is to ask whether a capable human colleague could start the task with only this material. If not, the AI cannot either.

### 5.2 Curate

Curate removes what is irrelevant, outdated, duplicated, or untrusted. Users should keep one authoritative version of each document, delete stale memories, and avoid pasting whole folders when one file suffices. Curation also means deciding which connectors and permissions a project truly needs.

### 5.3 Compose

Compose arranges the material so the model can use it. Durable rules go in the charter. Reference material goes in project files. Today's request goes in the prompt. Because models use information at the start or end of a long input more reliably than information in the middle [16], placing the most important instruction there reduces the risk of it being overlooked. Clear headings, labeled sections, and explicit priorities help both humans and models.

### 5.4 Compress

Compress keeps the context inside its budget. Useful techniques are to ask the AI to summarize a long thread before continuing, to start a fresh chat with that summary, to retrieve only relevant passages, and to delegate side tasks to sub-agents that return short results [14, 39]. A practical sign that compression is needed is when the assistant repeats itself, forgets early decisions, or contradicts earlier answers.

### 5.5 Carry over

Carry over prepares the next session. At the end of a work block, users can ask the assistant to write a handoff note that lists the goal, decisions made, open questions, next steps, and file locations. The note can be saved in the project files or memory and pasted into the next session. This one habit turns long projects from a series of fresh starts into a continuous collaboration.

## 6 Tool-Wise Practical Tips

Table III lists practical tips for each assistant. Several principles apply to all of them. Keep account-wide instructions short and generic, and put task-specific rules in projects. Create one project per long-running goal rather than per topic. Review memory monthly. Grant connectors the narrowest access that works. Keep a handoff note in every project. Use temporary or incognito chats for one-off tasks that should not shape memory. Finally, test the context, not just the prompt. When an answer is poor, ask "What did the AI not know?" before rewriting the request. Table III: Practical tool-wise tips for context engineering. Tool Best suited for Set up once Watch out for ChatGPT General work, writing, analysis, agentic web tasks One project per goal with instructions and files; review saved memories; connect only needed apps Memory from unrelated chats shaping answers; use temporary chats for one-off tasks Claude Long documents, writing, coding, file-based agentic work Project with instructions and key files; CLAUDE.md for code; skills for repeated procedures; choose folders for Cowork carefully Granting broad folder access; keep a handoff note in each project Gemini Work inside Google apps, multimodal input Personal instructions; connect Gmail, Drive, and Calendar; notebooks with sources Over-broad app access; check that the right account is connected Perplexity Cited research and literature tracking Project with source preferences, reading lists, and connectors Mixing peer-reviewed and lowquality sources; always open the citations Grok Breaking news and public sentiment Project with instructions and files; connectors where needed Noisy or unverified social posts; cross-check facts Copilot Enterprise work in Microsoft 365 Workspaces with team documents; organizationapproved connectors Permissions inherited from files; sensitive data in shared spaces

Table IV offers a reusable context card. Users can fill it in once per project and paste it into the project instructions of any assistant. Because it follows the CONTEXT stack, it also works as a checklist for what may be missing. Table IV: A reusable context card that follows the CONTEXT stack. Fill it in once per project and paste it into the project instructions. Layer Question to answer Example entry (research manuscript) Charter Who is the AI for, and what are the rules? Co-writer for a preprint; Vancouver style; DOIs for all references; plain academic English; no invented citations Objects Which files are authoritative? outline.docx (v3), results_table.xlsx, template.docx, five key papers Notes What should be remembered? Target journal shortlist; preferred terms; decisions on figure style Tools Which connectors and skills are allowed? Web search for literature; reference manager; no email access Environment Where will work happen? Project space plus the local manuscript folder eXchange When should the AI ask or wait? Ask up to three questions before each section; approve before any external action Trail How will work resume? Update handoff.md after each session with decisions, open issues, and next steps

## 7 Worked Examples

The following examples show the same principles across different tools and fields. Each example lists the context set up once and the prompt used later.

### 7.1 Writing a research manuscript over several weeks (Claude or ChatGPT project)

Setup. The user creates a project named after the paper. The charter states the target venue, citation style, word limit, and writing rules, for example "Vancouver style, DOIs for all references, no more than 7,000 words, plain academic English". The objects are the outline, the data summary, key prior papers, and a formatting template. Memory is set to remember the author's preferred terminology. Prompt. "Using the outline and the results table in this project, draft Section 4. Ask me up to three questions first." Resume. At the end of each session the user asks, "Write a handoff note with decisions made, open issues, and the next three steps, and save it as handoff.md." The next session starts with "Read handoff.md and continue." The user never has to re-explain the paper.

### 7.2 Tracking new literature (Perplexity)

Setup. A Perplexity Project for "medical image segmentation literature" holds instructions to prefer peer-reviewed and arXiv sources from the last 12 months, to report each paper's title, authors, venue, and DOI, and to flag preprints clearly. Earlier reading lists are added as files. Prompt. "Find papers on deep learning for medical image segmentation published since my last list. Exclude anything already in reading-list.md." Why it works. The instructions define source quality, the file defines what is already known, and project memory avoids repeating earlier results.

### 7.3 Maintaining a software project (coding agent)

Setup. The repository holds a short AGENTS.md or CLAUDE.md file with build commands, test commands, code style, folder layout, and things the agent must never do, such as editing production configuration [29]. Repetitive procedures, such as releasing a new version, become skills. Prompt. "Fix the failing date-parsing test. Run only the affected tests, then summarize the change." Why it works. The agent does not need to rediscover how the project works, and the context file prevents risky actions.

### 7.4 Managing email and calendar (Gemini or Copilot)

Setup. The user connects mail and calendar and adds an instruction such as "I am a lab manager. Treat messages from the safety office as urgent. Never accept meetings before 9 a.m." Prompt. "Summarize this week's unread messages that need a reply from me and propose times for the three meeting requests." Caution. Connected inboxes can contain messages written to manipulate the assistant. The user should review drafts before sending and keep the assistant from acting on links in untrusted mail [46].

### 7.5 Teaching a course (ChatGPT project or Gemini notebook)

Setup. The instructor uploads the syllabus, the learning outcomes, and a grading rubric, and writes a charter such as "Students are second-year engineering technology majors. Use worked examples. Align every activity to a listed outcome." Prompt. "Create a 50-minute lab activity on PID control for week 9 with a three-question exit quiz." Why it works. The rubric and outcomes make the output consistent across the whole term, which no single prompt could ensure.

### 7.6 Resuming after a long break (any assistant)

Setup. None beyond an existing project and handoff note. Prompt. "I am returning after two weeks. Read the handoff note and the latest files, tell me in five bullets where we stand, list anything that may now be outdated, and propose the next step." Why it works. The request asks the AI to rebuild its own context and to check for staleness before acting.

### 7.7 A physical context example (home or lab robot)

Setup. A mobile assistant robot in a laboratory stores a map of the room, a list of objects it may handle, safety rules such as "never open the chemical cabinet," and the user's preference for where samples are placed. Prompt. A spoken request, "Bring the blue sample box to my desk." Why it works. The robot resolves "blue sample box" and "my desk" from camera input and its stored map, checks the request against its safety rules, and confirms before moving if more than one box matches. Without that physical and remembered context, the same sentence would be ambiguous or unsafe [44, 47].

## 8 Context Failure Modes and Safety

### 8.1 A taxonomy of context failures

When an AI tool produces a poor result, the cause is now more often a context failure than a wording failure. Table V presents seven common failure modes with symptoms and remedies. Context starvation occurs when key information is missing. Context flooding occurs when too much material dilutes attention [16, 18]. Context drift occurs when memories or files become outdated. Context bleed occurs when information from one project leaks into another. Context conflict occurs when instructions or sources disagree. Context amnesia occurs when decisions are lost between sessions. Context poisoning occurs when untrusted content inserts instructions or false facts [46].

### 8.2 Security, privacy, and governance

Richer context brings richer risks. Indirect prompt injection lets text inside a web page, email, or document redirect an assistant that reads it [46]. MCP servers and third-party skills can carry vulnerabilities or malicious instructions, so users should install only trusted ones and review the permissions they request [24, 25]. Memory raises privacy questions, especially when sensitive health, financial, or family details are stored. Users should know where memory settings live, use temporary chats for sensitive one-off tasks, and separate personal and professional work into different projects or accounts. Organizations should define which connectors are allowed and who approves agentic actions.

Table V: Taxonomy of context failure modes with symptoms and remedies. Failure mode Typical symptom Common cause Remedy Starvation Generic or invented details Key facts, files, or goals not provided Capture step; context card; invite clarifying questions Flooding Ignores key instruction; slow, unfocused answers Too many files or a very long thread Curate and compress; retrieve only relevant parts; fresh chat with summary Drift Uses outdated facts or decisions Stale memory or superseded files Review memory; keep one current version; date documents Bleed Details from another project appear Shared memory across unrelated work Separate projects; projectonly memory; temporary chats Conflict Inconsistent style or contradictory answers Instructions or sources disagree Single charter; state priorities explicitly Amnesia Re-asks settled questions; repeats past mistakes No trail between sessions Handoff notes; decision log; saved summaries Poisoning Unexpected actions or false claims from documents Untrusted web pages, emails, files, or tools Trusted sources only; leastprivilege connectors; human approval

## 9 Physical and Embodied Context

Context is not limited to text and files. Research in ubiquitous computing long ago described context as location, identity, activity, and time [34, 35]. Today, multimodal assistants accept live camera and screen input, and robots combine language models with perception and control. Language models grounded in robotic affordances can choose actions a robot can actually perform [47]. Embodied multimodal models take sensor data as part of their input [48], and vision-language-action models translate visual context and instructions directly into motor commands [49-51]. Recent models add explicit embodied reasoning and transfer skills across robot bodies [44]. Fig. 5 shows a physical context loop. Sensors capture the scene, perception turns raw signals into objects and states, a context store keeps the map, task state, safety rules, and user preferences, the model plans, and actions change the world that sensors observe next. The CONTEXT stack still applies. The charter becomes safety rules and task goals. Objects become maps and manuals. Notes become remembered user habits. Tools become actuators. The environment becomes the physical scene. The exchange becomes spoken confirmation before risky actions. The trail becomes logs that allow a task to resume after interruption. As AI moves into homes, clinics, factories, and vehicles, physical context engineering will require new attention to consent, safety, and the reliability of sensors.

Fig. 5: The physical context loop. Sensors, perception, a context store, and a vision-languageaction model connect the physical world with user instructions and digital context.

## 10 Discussion

### 10.1 A context maturity ladder

Fig. 6 summarizes a maturity ladder that helps users and organizations locate their current practice. At L0 a user writes isolated prompts. At L1 the user adds standing instructions. At L2 the work is grounded in files and examples. At L3 memory carries knowledge across sessions. At L4 connectors, MCP, and skills bring live data and procedures. At L5 the AI plans and acts in apps, folders, and browsers. At L6 the AI senses and acts in the physical world. Each step raises potential value and the need for governance. Most individual users today work between L1 and L3, while L4 and L5 are spreading quickly in professional settings.

### 10.2 Implications for education and research

Practical guides made prompt engineering accessible to a wide audience [1]. Context engineering deserves the same attention. Students should learn to build a project charter, select sources, manage memory, and write handoff notes, since these skills transfer across tools and will outlast any single product. For researchers, context engineering raises new questions on reproducibility. A result produced by an assistant with memory, connectors, and skills depends on context that is hard to share. Reporting the context card used for a task, alongside the prompt, may become good practice.

### 10.3 Limitations and future work

This article is a practitioner guide, not a systematic review or a controlled experiment. Product features change monthly, so the tool comparison reflects publicly documented features as of December 2026 and may include regional or plan-level differences. The frameworks proposed here are conceptual and have not yet been validated in user studies. Future work should test whether the CONTEXT stack and 5C lifecycle improve task outcomes, measure how memory affects accuracy and privacy, develop benchmarks for resumable multi-session work, and study context engineering for embodied systems.

Fig. 6: The context maturity ladder from L0 (prompt-only) to L6 (embodied). Each level adds context and autonomy and increases the need for governance.

## 11 Conclusion

The shift from prompt engineering to context engineering reflects a change in what AI tools are. They are no longer blank chat boxes. They are collaborators that have memory, files, tools, and working environments, and in robotics they also have physical bodies. Good results now depend on what the AI knows, has, and is allowed to do before the user types a word. The CONTEXT stack, the 5C lifecycle, the maturity ladder, and the failure taxonomy presented here give users a shared vocabulary and a practical method for building that context deliberately. The best prompt is still worth writing, but it works best when it lands in a well-engineered context.
