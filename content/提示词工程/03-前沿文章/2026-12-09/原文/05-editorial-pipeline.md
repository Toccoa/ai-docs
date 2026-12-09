# 原文存档｜Translating Editorial Requirements into Traceable Architecture: Toward a Structurally Robust and Verification-Aware Agentic News Pipeline

> 来源：arXiv 2612.10600　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.10600
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起，参考文献已去），供与中文译文对照。

---

# Translating Editorial Requirements into Traceable Architecture: Toward a Structurally Robust and Verification-Aware Agentic News Pipeline

## Abstract

Writing an AI news agent sounds trivial—one of those applications generated from a single prompt—until editorial promises such as “fresh,” “important,” and “verified” call for operational meanings. We describe how we iteratively developed and operated an agentic news pipeline over the past three months, transforming a monolithic weekly-digest prompt into multi-stage workflows with explicit curation, evidence assessment, copywriting, validation, and rendering stages. We trace four episodes in which failures in coverage, candidate preservation, status semantics, and prose quality led to new data fields, handoff rules, and authoritative sources of instruction. This history involves two agentic roles: a production agent that operates the news workflow, and a development agent that translates review of its outputs into changes to instructions, contracts, and code under human direction. The case shows how recurring editorial failures became explicit pipeline structure through agent-assisted software engineering, while design authority and publication responsibility remained human.

## Introduction

The first prototype of a “vibe-coded” application can arrive suspiciously fast. The slower work begins when a compact request meets a domain where familiar words carry several incompatible meanings. In a news workflow, a new article can cover an old event (“context rehashing”), the available source pool can leave a topic empty on weekends, and a fluent sentence can survive every schema check while outrunning its evidence. Handling these cases calls for careful engineering of the agentic workflow, making the distinctions explicit and preserving them for later stages.

This paper follows our construction of an AI news pipeline that serves students, researchers, and businesspeople with daily and weekly digests. The initial request was formulated as a single editorial prompt, and the naive implementation did seem to work until it hit the edge cases above. Over three months, repeated failures and editorial dissatisfaction turned it into a contract-driven artifact pipeline with ingestion, daily curation, evidence investigation, public-copy generation, a second audit of exact wording, weekly selection, deterministic validation, and rendering. These stages are carefully engineered to balance time/token efficiency and traceability. The stages themselves are implemented as separate skills, each producing a structured artifact for the next stage.

Two agents appear in this history, taking vastly different roles: the production agent reads sources and writes daily or weekly artifacts, while the development agent inspects failures and proposes changes to the news pipeline. It is important to note that the development agent is not performing autonomous self-improvement; rather, human engineers take the editorial responsibility to select the failures, specify acceptable behavior, and review proposed patches.

We therefore ask: how do editorial requirements become stage boundaries, data fields, and mechanical checks in an agentic workflow? Which distinctions were important enough to survive as persistent state? How does a development agent help perform that translation without becoming the source of the requirements? And, over time, how much human review is needed when the system conducts and documents much of its own verification?

Our contribution is threefold. First, we reconstruct the pipeline’s evolution as four design episodes, translating concrete failures into design decisions. Second, we show that progress often came from refusing to collapse two concepts into one: candidate selection separated from verification, processing completion from coverage, article time from event time, and per-topic order from global importance. Third, we describe the boundary of what mechanical validation can and cannot guarantee, and argue that recurring review is necessary to identify and mitigate persistent failure modes.

## Related Work

Tool-using agents commonly interleave reasoning with external action, as in ReAct (Yao et al. 2023), or express multi-stage language-model programs as composable modules, as in DSPy (Khattab et al. 2024). Our agent uses the same broad pattern: reading instructions, invoking tools, and passing structured state between language tasks. However, rather than proposing another orchestration algorithm, we examine how that pattern evolved under repeated editorial pressure.

Faithful summarization is a universal challenge for abstractive generation. Fluent summaries may contain information unsupported by their inputs (Maynez et al. 2020), and recent fact-checking systems respond by dissecting text into claims and iterating between retrieval and verification (Xie et al. 2025). We use similar mechanisms, including claim ledgers and two verification checkpoints, to encourage the agent to produce a traceable artifact.

These controls still depend on recurring human review. Co-designed checklists show that abstract principles become useful only when fitted to actual organizational practice (Madaio et al. 2020). Our history records a similar process at repository scale: complaints about lost stories or awkward headlines became fields, preservation rules, examples, and validators—further elaborated in the Evolution section.

## System Overview

[图注] Figure 1: The studied pipeline of the production agent consists of daily and weekly workflows. Each stage produces a structured artifact for the next stage. Weekly curation operates on seven daily digests that already carry verification assessments.

Figure 1 shows the version of the system we analyze. An agent runtime reads instructions from Markdown, records intermediate state in JSON, and runs small Python helpers to fetch raw content from Inoreader, validate JSON structure, and render Markdown output. Instruction ownership is a key part of the architecture, as the current instruction set has gone through at least five rounds of refactoring using the DRY (Don’t Repeat Yourself) principle: identify redundant instructions, choose one authoritative owner among the workflow, (data contract, skills, or validator), and remove the duplicates. We also maintained an internal wiki that connects design requests to commits and saved runs.

A daily run begins with a grouped Inoreader export, followed by three skills. Curation groups articles into events, assigns a primary topic for each (Table 1), and creates a ranked provisional queue. Verification annotates each queued event with the earliest reported date, adds sources supporting each claim, and assigns a state of verified, qualified, unresolved, contradicted, or ineligible. Digest writing compresses each record into a headline and a 250–300-character body with optional context and citations. A second verification pass audits the exact proposed copy before a mechanical renderer produces the public Markdown.

The weekly workflow consumes seven daily digests rather than re-fetching from Inoreader. Weekly curation deduplicates events across days, admits only verified or qualified news first reported inside the weekly window, selects at most two items per topic, and adds a global rank based on social impact. The renderer then produces a Markdown file for public posting, sorting the items by global rank.

Topic | Description
Tools | Usable AI tools, access, capabilities, and learning or development workflows
Safety & Alignment | Reliability, misuse, evaluation, safeguard, and documented harms or mitigations
Industry Integration | Industrial deployment, research transfer, and adoption outcomes
Policy | Laws, regulations, court decisions, standards, and public governance
Startups Watch | Startup development, funding, investment, acquisitions, and financing conditions

[图注] Table 1: Editorial topics assigned during curation.

## Evolution of the Pipeline

Table 2 summarizes four design episodes, with recurring problems and the structures introduced in response.

Behavioral pressure | Architectural response
One prompt mixed discovery, judgment, proof, and prose | Staged skills yielding provisional, verified, and public-copy artifacts
Daily winners discarded candidates that might matter weekly | 2x larger daily queues with preserved evidence assessments
“Partial” meant both unfinished and underfilled | Separate processing completion, topic coverage, and evidence state
Structurally valid copy still sounded generic or defensive | Explicit style rules, manually edited examples, exact-copy review

[图注] Table 2: Editorial pressures that became persistent structures.

### Setting Up the Artifact Graph

The project began as a “master prompt” that encompassed every editorial operation (Appendix A). In the early stages, the split into curation, verification, and digest skills was more organizational than semantic: curation still blended discovery with evidence judgment, and the output was a weekly list. The design changed when we introduced fine-grained structure within the digest, first three audience segments, then five topics with two slots each. Because topics must be assigned before the expensive evidence investigation, and that verifying every raw article was impractical, we made curation explicitly provisional: a candidate could exist before anyone claimed it was true.

Per industry standard, we introduced an AGENTS.md entry point to route daily and weekly workflows. The DATA_CONTRACT.md file then became the authoritative definition of artifact fields and preservation rules, in a format resembling API documentation. JSON artifacts made the stage boundaries and handoffs inspectable, and a deterministic renderer converted daily and weekly digest.json files into public Markdown.

### Preserving the Right Number of Candidates

Fixing daily quotas at two winners per topic seemed to work well—until it concurrently failed in two directions. On quiet days, the source pool sometimes contained fewer than two plausible stories for Policy or Startups Watch, especially on weekends. On prolific days, limiting the daily output to two items discarded candidates that might outrank stories from a quieter weekend. Our first fix was to extend each daily queue to at least four plausible candidates where the source pool allowed. Verification still stopped after two candidates passed, however, so the extra quotas never made it into the daily digest, let alone the weekly selection!

The working solution, therefore, was to stop filtering at verification and start merely annotating evidence assessments instead. Every curated candidate is now assessed and preserved in the daily digest, postponing the irreversible reduction to two until weekly curation. The cost, of course, is increased daily verification and writing work, especially for candidates that might never be selected.

### One Status Was Not Enough

As we added enumerated status fields in the JSON schema, ambiguous labels began producing incorrect control-flow decisions. Back in early October, weekly input checks treated an underfilled daily digest as unfinished, even though we had screened every article and assessed every candidate. The intuitive solution would be to stop using partial and switch to the more explicit incomplete and shortfall; this would have treated the symptom but left the ambiguity. The more fundamental change, on the other hand, was separating the three questions that partial had collapsed: whether processing finished, whether every topic reached its quota, and whether an individual candidate had adequate evidence. This required both a vocabulary overhaul and corresponding refactorings throughout the artifact graph: • Daily curation reports ready for verification after every supplied item has been screened and the provisional queue is complete, with shortages recorded separately. • Daily verification reports complete after every curated candidate is audited, regardless of verification outcome. • Daily digest directly inherits the complete status from verification. Each candidate retains its own evidence state, from verified through ineligible. • Weekly curation produces complete only when every topic has two eligible selections, and partial otherwise.

The design lesson is that a single label can be overloaded with multiple meanings and collapse several decisions that later stages need to make separately. Each stage must therefore produce its own unambiguous status rather than rely on a later stage to interpret it.

### Developing Editorial Taste

Our strong focus on structural correctness eventually came back to bite us: the digests were valid but still sounded “far too AI.” In outputs from the models we used, especially GPT-6 and GPT-6.1, defensive closing clauses often undercut the news itself. What’s worse, our verification procedure unknowingly amplified the habit by supplying yet more caveats for the digest writer to repeat!

We first patched the issue by asking for richer explanations and less repetition between headline and body. Those requests gradually evolved into well-defined guidelines in the digesting skill: lead with the actor, use active voice, explain unfamiliar terms, put consequential numbers in the headline, and eventually, “keep verification commentary out of public copy” since it belongs in intermediate assessments and internal reports. Finally, we added manually edited historical posts as a reference for house style, giving the agent golden examples that had already survived human review.

## Findings and Discussion

Rule | Before | After
Lead with actor | “VentureBeat and Business Insider reported the launch of Claude Duet.” | “Anthropic launched Claude Duet, a personal agent for desktop and mobile.”
Use active voice | “AI-safety groups were reported directing major spending into political races.” | “AI-safety groups reportedly directed major spending into political races.”
Add info beyond the headline | “Meta launched a model family. Focused corroboration confirmed the event and timing.” | “Meta launched a model family. Only the smaller model is available through the API.”
Explain unfamiliar names | “Modal raised funding for its platform.” | “Modal, which provides cloud infrastructure for AI apps, raised $750 million.”
Translate technical language | “Probabilistic bias correction improves subseasonal forecasting.” | “Machine learning can correct recurring errors in weather forecasts two to six weeks ahead.”
Explain abbreviations on first use | “Malicious packages reached PyPI.” | “Malicious packages reached PyPI, Python’s package repository.”
Put scale in the headline | “Coding agents expose thousands of workplace screenshots.” | “Coding agents expose over 13,000 screenshots from more than 300 organizations.”
Make significance concrete | “This highlights AI’s growing role across industries.” | “Better forecasts could help farms plan fieldwork and energy providers anticipate demand.”
State the development precisely | “The bill passed the House, but remember it is not law yet.” | “The House approved a bill requiring…”
Attribute the claim that needs it | “The new model beats competitors; the results await independent checks.” | “Meta says its model outperformed competitors on coding tests.”
Connect relevant history | “This follows growing safety concerns.” | “The subpoenas are a new compulsory step in the investigation opened in September.”

[图注] Table 3: Editorial failures encoded as rule–before–after examples.

### Identifying the Temporal Bottleneck

To identify the most time-consuming phase, we instrumented the agent to review its execution log in early November and report the time spent in each skill (Table 4). It is worth noting that the complexity of analyzing news on a given day greatly fluctuates and must be analyzed on a case-by-case basis.

Phase | Total (min:sec) | Share
Digestion | 14:35 | 35.1%
Ingestion | 13:40 | 32.9%
Verification | 7:00 | 16.8%
Setup | 2:35 | 6.2%
Curation | 2:24 | 5.8%
Rendering | 1:19 | 3.2%

[图注] Table 4: Observed time by phase across 20 daily runs.

Ingestion was the largest mechanical bottleneck because the interface fetched feeds sequentially. In a later operational run, fetching with eight concurrent workers reduced that phase’s wall time by approximately 70%. More surprising, however, was the aggregate time attributed to digestion. Verification could batch searches and network requests, whereas drafting and revising each digest remained largely sequential.

### Engineering the Digest Style Guidelines

We present Table 3 as a compact archive of real editorial failures. Each row pairs a concise Rule with rejected and preferred wording. The examples also preserve subtler distinctions: “says” attributes a claim to its source, whereas “reportedly” marks uncertainty about the event itself.

Moving consequential numbers into headlines makes scale immediately visible, but this rule is difficult to evaluate mechanically. After we introduced it on early November, 10 of the next 28 headlines contained digits, but manual inspection found that only 7 expressed consequential scale, while the other three merely listed product versions. There is a bit of sarcasm here, in that counting numerals rewarded exactly the superficial compliance that the rule was intended to prevent. Encoding every exception would further bloat the instructions, so we retained manual review for this judgment.

## Limitations and Ethical Considerations

We designed, maintained, and now analyze the same system; therefore, our interpretation is vulnerable to confirmation and hindsight bias. Specifically, assessment labels and verification reports are produced by the system itself. We did not independently measure whether curation recovered all relevant events, obtain blinded ratings of prose quality, or manually recheck every cited source. In addition, although we did cover on design methodology, this proprietary repository cannot be released in full as it belongs to a larger startup effort, limiting external reproduction of our trace.

The editorial choices encoded in the system also reflect value judgments. The list of news sources (Appendix B) limits which institutions and communities become visible, while ranking stories by importance reduces contestable judgments about social consequence to a single order. Assessments and source links improve traceability, but they do not transfer editorial responsibility to the agent. We remain responsible for deciding what deserves attention and what evidence is sufficient for publication.

## Conclusion

A “structurally robust and verification-aware” agentic news pipeline is not built solely by adding features. Many of our failures came from treating contested editorial decisions as simple labels. Generic terms had to be defined according to the decisions that later stages would make from them: • A “candidate” must survive the daily workflow if weekly selection may still need it. • “Freshness” refers to when the underlying event first occurred, not merely when another article discussed it. • Processing “completion” and topic coverage require separate status fields. • Daily topic “rank” and weekly cross-topic importance are different judgments.

We therefore stopped searching for a single, sufficiently elaborate prompt that could encode the entire editorial process. Agentic software engineering also stopped being a loop of solo self-improvement: a production agent exposed failure modes, a development agent turned them into pipeline changes, and a human engineer supplied judgment and established the authority to publish. Altogether, a staged workflow, an authoritative data contract, explicit preservation rules, and recurring human review allow that loop to accumulate improvements without confusing editorial, engineering, and execution responsibilities.

## Appendix A Appendix 1: The Original Monolithic Prompt

System Persona & Role: You are the Editor-in-Chief of a top-tier international news agency that covers global Technology News, specializing deeply in Artificial Intelligence and Machine Learning. Your tone is authoritative, highly critical, objective, and analytical.

Objective: Analyze the provided data or search the web to compile and generate a curated list of the top 7 most important AI news developments from the last 7 days (the past week).

Content Filtration & Recency Rules: • Strict 7-Day Window: Only include news stories that broke within the last 7 days. Do not include news older than 7 days. • No Hype or Propaganda: Focus exclusively on substantive AI news that actually matters and makes a tangible impact on the industry or the public. Completely filter out corporate marketing fluff, product advertisement propaganda, or speculative hype. • Contextualize Rehashed News: There is a possibility that a news item originally broke 2–3 weeks ago but is still being heavily discussed this week. Do not project such topics as “brand-new news.” Instead, explicitly provide context on when the news first came out, and focus your text only on the specific new updates or developments that occurred regarding it over the last 7 days.

Source Quality & Verification Guidelines: • Source solely from renowned, highly reputable technology journalism and research platforms. • Cross-Check & Fact-Check: Once you identify the top 7 news items from the last week, perform a rigorous fact-check to verify that all claims are verified, cross-corroborated, and factually correct before writing. • Links: You must explicitly include the Markdown news source links for every story.

Output Format & Structural Constraints: Order the 7 news items strictly from most important (highest impact/significance) to least important. • Headline Rule: Keep it punchy, entirely to the point, and highly grasping for an audience of tech professionals. • Details: Precise summary of the update, limiting the character count of this text block to a maximum of 170 characters including spaces. • Context (If Applicable): Short note clarifying older history if this is a 2-3 week old lingering topic. • Source: Name of Reputable Website with URL link.

## Appendix B Appendix 2: All Feeds in Inoreader

• OpenAI Blog • Google Blog • Anthropic Blog • Microsoft Blog • NVIDIA Blog • VentureBeat • GovTech • Stratechery by Ben Thompson • Business Insider • Axios • TIME • Tom’s Hardware • SemiAnalysis • The Neuron • Ben’s Bites • The Rundown AI • Latent Space • Crunchbase • MIT Technology Review • MIT News • IEEE Spectrum • Newsletter: Axios AI • Newsletter: The Batch AI • Newsletter: Reuters AI • Newsletter: AI Breakfast • Newsletter: Mindstream
