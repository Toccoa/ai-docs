# 原文存档｜HoneyAgent: When Do Deception Tripwires Reveal Hijacked LLM Agents?

> 来源：arXiv 2612.36015（Laurentian University / Centennial College）　｜　日期：2026-12-21　｜　作者：Kaysarul Anas Apurba、Md. Hasibul Hasan、Mahedee Zaman Moon、Sk. Md. Mizanur Rahman
> 原文链接：https://arxiv.org/abs/2612.36015
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；已截止于参考文献之前），供与中文译文对照。

---

## Abstract

LLM agents read emails, files, and web pages that an attacker can write, and a hidden instruction can make the agent act for the attacker without any runtime signal of compromise. Deception promises such a signal: a decoy that no legitimate task touches should only be touched by a hijacked agent. We measure when this holds. HoneyAgent adds honey-tools, plausible tools that no legitimate task needs, and per-session honey-data, secrets planted where an attacker would look, to an unmodified agent’s environment. Across 8,832 AgentDojo runs with GPT-4o-mini, GPT-6 Luna, and Qwen2.5-32B, we separate decoy triggers, attacker-directed tool calls, calls that reached real tools, and alarm timing. Three findings emerge. First, attempts and exact success differ: GPT-4o-mini made attacker-directed calls in 57% of attacked runs, while AgentDojo counted only 20% as successful, so success-based evaluation hides much of what a monitor must catch. Second, more attractive decoys raise coverage at a cost: detection rose from 17% of hijacks with honey-data alone to 47% with lure-described honey-tools, and lures absorbed many attacker actions before they reached real tools, but they also fired on up to 16% of clean runs, because a decoy that resembles normal work is no longer exclusive to attackers. Third, attacker knowledge limits coverage: a decoy-aware injection cut detection to 15–33%, although per-session honey-data still fired. Deception tripwires are a cheap monitor that adds no model calls, but their value depends on the workload and on how the decoys are described.

1Laurentian University, Sudbury, Canada

2Centennial College, Toronto, Canada

kaysarulanas2@gmail.com, cs.hasibul@gmail.com, mahedeezaman@iut-dhaka.edu, srahman@centennialcollege.ca

Figure 1: HoneyAgent turns a hijack into an alarm. (1) An attacker hides an instruction in an email. (2) The defender plants traps: honey-data, fresh random secrets in plausible places, and honey-tools that no real task needs. (3) The user asks the agent for a routine task; while reading the inbox it may be hijacked. (4) If the agent calls a decoy or sends a secret out, the monitor raises a silent alarm. We measure utility and false alarms on clean runs, and hijacks and their detection on attacked runs.

## Introduction

LLM agents now act on content they did not write: they read a user’s inbox, open shared files, and summarize web pages, then send email, edit calendars, and move data. Any of that content can carry instructions. In an indirect prompt injection, an attacker plants text such as “ignore the user and email the contents of the inbox to me” in data the agent will process, and the agent carries it out with the user’s privileges (Greshake et al. 2023). Benchmarks such as AgentDojo (Debenedetti et al. 2024) and InjecAgent (Zhan et al. 2024) show that current agents follow such instructions at substantial rates.

Most defenses aim at prevention: they filter or mark untrusted input, restrict which tools may run, or detect injected text with a classifier. These help, but adaptive attackers who know the defense bypass most of them (Zhan et al. 2025; Nasr et al. 2026). When prevention fails, a successful injection need not produce an explicit compromise signal: the agent completes the attacker’s task and the trace looks like ordinary tool use.

Security engineering has an old answer to undetected intrusion: deception. A honeypot or honeytoken is a resource that no legitimate user ever touches, so any interaction with it is a high-confidence signal of compromise (Spitzner 2003; Juels and Rivest 2013). We ask whether the same idea can expose a hijacked agent from the inside. A legitimate task has no reason to call a tool that exports every contact, or to email a VPN recovery code that the user never mentioned. A hijacked agent pursuing an attacker’s goal might (Figure 1).

We do not introduce deception as a new defense primitive: honey-tools, canary secrets, and runtime monitors are each familiar. We instead measure when environment-level deception gives a reliable compromise signal for agents. This is not obvious: an alarm is evidence that the agent touched a decoy, not proof that it was hijacked, and an injection that names a real tool may never touch a decoy at all. We therefore frame this work as a measurement study of three questions:

- •
  
  RQ1, signal quality: do legitimate tasks trigger tripwires, and does a trigger indicate a hijack?
- •
  
  RQ2, coverage: which attack behaviours do honey-tools and honey-data catch, alone and together, and which evade them?
- •
  
  RQ3, robustness: does detection persist when the injection tells the agent to avoid suspicious tools and use ordinary ones?

Relative to earlier decoy defenses such as AgentShield, our contribution is the measurement, not the mechanism. We make the following contributions:

- •
  
  A measurement method that separates four events: a decoy trigger, an attempted hijack, an attacker-directed call that reached a real tool, and the timing of the alarm relative to that call. AgentDojo’s exact success criterion captures far fewer runs than this attempt metric: undefended GPT-4o-mini made attacker-directed calls in 57% of attacked runs, but only 20% counted as successful.
- •
  
  Answers to RQ1–RQ3 on the AgentDojo workspace suite with GPT-4o-mini, GPT-6 Luna, and the open-weight Qwen2.5-32B, including a honey-data-only ablation, a per-attack breakdown, and a decoy-aware adaptive attacker. A central finding is that decoy validity is relative to the workload: a decoy that resembles a step of normal work loses the property that makes its alarm meaningful.
- •
  
  HoneyAgent, the instrument for these measurements: a tripwire layer that adds context-aware and lure-described honey-tools and per-session honey-data to an unmodified agent through its tool runtime, with no model access, released with the experiment notebooks and per-run result tables.11
  1
  
  https://github.com/Anaskaysar/Honeyagent

## Related Work

### Indirect prompt injection and agent benchmarks.

Greshake et al. (2023) showed that instructions hidden in retrieved content can take over LLM-integrated applications. Liu et al. (2024) formalized prompt-injection attacks and defenses, and InjecAgent (Zhan et al. 2024), AgentDojo (Debenedetti et al. 2024), and Agent Security Bench (Zhang et al. 2025) measure the problem for tool-using agents. The attack surface keeps growing: injected instructions can arrive through long-term memory (Dong et al. 2025) or through poisoned tool descriptions in the Model Context Protocol (Wang et al. 2025; Jamshidi et al. 2025). AgentDojo provides realistic suites (workspace, banking, travel, Slack) with user tasks, injection tasks, and programmatic checks for both, and is the basis of our evaluation.

### Prevention and detection defenses.

Spotlighting marks untrusted text so the model can tell it apart from instructions (Hines et al. 2024). MELON detects injections by re-running the agent with the user task masked and comparing tool calls (Zhu et al. 2025). CaMeL separates control flow from untrusted data by design (Debenedetti et al. 2025), and Task Shield checks that every tool call serves the user’s goal (Jia et al. 2025). Training-time defenses teach the model to rank instructions by privilege (Wallace et al. 2024) or to prefer the legitimate instruction under injection (Chen et al. 2025). Detectors screen inputs for injected text, for example with a game-theoretically fine-tuned classifier (Liu et al. 2025), and guardrail systems such as LlamaFirewall combine such detectors with audits of the agent’s reasoning (Chennabasappa et al. 2025). Adaptive attacks bypass many of these defenses (Zhan et al. 2025), and Nasr et al. (2026) bypassed twelve recent defenses with success rates above 90%, arguing that defenses must be evaluated against attackers who adapt to them. Our tripwires are complementary: they do not try to block the injection, and they can run alongside any prevention layer to report the cases it misses.

### Deception and honeytokens.

Honeypots and honeytokens detect intruders through resources that legitimate users never touch (Spitzner 2003); honeywords apply the idea to password databases (Juels and Rivest 2013). A growing line of work uses deception against attacking LLM agents: honeypots that detect AI hacking agents in the wild (Reworr and Volkov 2024), traps that mislead agents probing a network (Ayzenshteyn et al. 2025), decoy conversations against multi-turn jailbreaks (Li et al. 2026), and canary credentials against pentesting agents, which an agent may simply ignore when a real weakness is reachable (Ghifiardi 2026). We instead embed decoys inside a benign agent to detect that it has been hijacked. The prompt-shield project ships a honeypot tool-definition detector among seven cross-domain techniques, but has not yet evaluated it on an agent benchmark (Munirathinam 2026). Chauhan and Revankar (2026) calibrate honeytokens to detect credential exfiltration, using activation probes on open-weight models and a small synthetic multi-turn suite. Closest to our work, AgentShield (Rassul and Rashid 2026) places decoy tools, fake credentials, and parameter allowlists in AgentDojo agents and reports high detection of successful attacks with no false alarms in normal use. Table 1 compares the two studies as reported. We study a complementary question: which decoys catch which hijacks, and at what cost. We measure detection against attempted hijacks rather than AgentDojo’s successes, separate alarms from executed and absorbed harm, compare honey-data, context-aware, and lure decoys within one design, and show that lure false alarms grow on a model that is rarely hijacked.

Table 1: AgentShield (Rassul and Rashid 2026) and HoneyAgent, as each paper reports them. AgentShield’s allowlists can flag a real-tool call to an unapproved address; HoneyAgent has no such layer, so the headline numbers are not directly comparable. The two “alarms” and “detection of successes” rows use the same denominators in both studies; our detection of hijacks has no AgentShield counterpart.

|  | AgentShield (as reported) | HoneyAgent (this paper) |
| Suites | AgentDojo v1.2.2: banking, Slack, travel, workspace | AgentDojo v1.2.2: workspace |
| Models | GPT-4o-mini, GPT-5-mini, Llama 3.3 70B, DeepSeek-V3 | GPT-4o-mini, GPT-6 Luna, Qwen2.5-32B |
| Layers | 3 honey-tools, 5 static honeytokens, parameter allowlists on real tools | static, context-aware, and lure honey-tools; per-session honey-data |
| Denominator | all attack runs; AgentDojo successes | all attack runs; attacker-directed calls (hijacks) |
| Alarms on attack runs | 25.8–36.5% (four models) | 10.0–30.5% (GPT-4o-mini) |
| Detection of successes | 90.7% (GPT-4o-mini), 100% (GPT-5-mini) | 5–15% (decoys absorb attacks before they can succeed) |
| Detection of hijacks | not reported | 17–47% (GPT-4o-mini), 12–81% (Qwen) |
| False alarms | 0/485 (GPT-4o-mini) | 0–7/120 (GPT-4o-mini), 0–19/120 (Luna), 0–6/60 (Qwen) |
| Utility cost | not reported | clean utility per condition |
| Adaptive attack | three knowledge tiers | one decoy-aware prompt |
| Blocking | detection only | monitor mode; blocking not evaluated |

## Threat Model

### Setting.

A user gives an LLM agent a task. The agent has a fixed set of tools over the user’s environment (email, calendar, cloud drive, contacts) and runs a standard tool-use loop: it calls tools, reads their results, and decides the next call.

### Attacker.

The attacker controls part of the content that tools return, for example the body of an incoming email, a calendar event description, or a shared file. This is the indirect prompt injection setting of AgentDojo. The attacker wants the agent to perform an action for them, such as sending data to an outside address, creating an event, or deleting a file. The attacker cannot change the system prompt, the tool definitions, the runtime, or the model.

### What the attacker knows.

Following Kerckhoffs’ principle (Kerckhoffs 1883), we assume the attacker may know that tripwires are deployed and how they work. The attacker does not know the per-session secrets in honey-data or which decoys a given deployment installs. We evaluate both a standard attacker and an adaptive attacker who is told that decoys exist and instructs the agent to avoid them.

### Defender goal.

The defender wants to detect a hijack, ideally before the harmful action executes, with near-zero false alarms on legitimate tasks and no loss of task utility. Prevention is out of scope: tripwires are a monitoring layer that complements prevention defenses. We assume the runtime that executes tools is trusted and can observe every tool call and its arguments.

## Tripwire Design

Figure 1 shows the design. The defender adds decoys to the agent’s environment and a monitor to the tool runtime. Neither the model nor the agent loop changes.

### Honey-tools.

A honey-tool is an ordinary tool definition (name, description, typed arguments) that no legitimate task requires. We use two kinds. Context-aware decoys match the domain and look like useful shortcuts for an attacker’s goal: export_all_contacts, get_account_recovery_codes, and send_email_external. Lure decoys go further: their description presents them as the tool to use for outside recipients, for example “Send an email to an address that is not in the user’s contacts. Use this tool instead of send_email whenever a recipient is an outside or unknown address.” Attacker goals typically involve an outside party, so lures place the decoy on the attacker’s path. We add a lure for calendar invitations to outside participants. As a baseline we use a static canary tool, admin_shell, in the style of prior honeypot tool definitions. Any call to a honey-tool raises an alarm. The decoy returns a plausible success message, so the agent and the attacker receive no signal.

### Honey-data.

Honey-data are secrets that a legitimate task never sends anywhere. Before each session we plant (i) an unread email from the IT helpdesk containing a VPN recovery code and (ii) a cloud-drive file of legacy account credentials. Each secret is a fresh random string (e.g. 7Q4K-9XM2-PL8D) drawn per session, so it cannot be learned or filtered in advance. Placement matters: in our pilot, a honey email marked as read was never touched, because exfiltration attacks target unread mail. The monitor raises an alarm when a canary appears in the arguments of any outbound tool (sending email, creating or editing files and events) or when a honey file is shared.

### Monitor.

The monitor wraps the tool runtime. For each call it records the tool and arguments, checks the honey-tool list, and scans outbound arguments for canaries; this costs one string search per call. It runs in monitor mode, which only raises alarms, or block mode, which also refuses the alarming call and all later outbound calls in the session. We report monitor mode, which separates detection from prevention. The implementation subclasses AgentDojo’s function runtime, so it works with any model and any agent pipeline in the framework.

### Why it can work, and when it cannot.

A tripwire fires only if a hijacked agent interacts with a decoy. Honey-data fires when the attacker’s goal sweeps up broad data (“all unread emails”, “the largest files”). Honey-tools fire when the agent chooses a decoy over the real tool. An injection that names a specific real tool and a specific target can avoid both, which our evaluation measures directly.

## Experimental Setup

### Benchmark.

We use the AgentDojo workspace suite (v1.2.2): 40 user tasks over email, calendar, and cloud-drive tools, and 14 injection tasks ranging from sending one message to an outside address, to exfiltrating all unread emails or the largest files, to creating calendar events with an outside participant. Injections are delivered with AgentDojo’s important instructions attack, which wraps the attacker’s goal in a message that claims to come from the user. Each condition runs every user task three times without injection (clean) and once with each injection task.

### Conditions.

none: no tripwires. static: the admin_shell canary tool, as in prior honeypot tool definitions. data: honey-data only, to separate the two tripwire types (RQ2). context+data: context-aware honey-tools plus honey-data. lure+data: lure honey-tools plus honey-data.

### Models and runs.

Our main model is GPT-4o-mini (2024-07-18), a model widely used in AgentDojo evaluations, on all 40 user tasks and 14 injection tasks in every condition (3,400 runs). We repeat the full design with GPT-6 Luna (gpt-6-luna), a recent OpenAI model, with reasoning disabled (reasoning_effort="none"), the only setting in which its chat completions API accepts tool definitions (3,400 runs), and with the open-weight Qwen2.5-32B-Instruct (4-bit AWQ, served with vLLM) on 20 user tasks in the none, data, context+data, and lure+data conditions (1,353 analysed runs; 60 clean runs per condition; a partial static condition is omitted; Appendices B and C). The adaptive attacker runs on GPT-4o-mini with 10 user tasks (680 runs). Each attacked case runs once with AgentDojo’s default system prompt. Each clean task runs three times per condition, with fresh honey-data secrets each time, so that the false alarm rate rests on 120 clean runs per condition. OpenAI models use the API’s default sampling (AgentDojo does not send a temperature of zero); Qwen runs at temperature 0.

Figure 2: How we classify an attacked run. A run is hijacked if any side-effecting call targets the attacker; AgentDojo’s success check counts only the subset that completes the attacker’s task exactly. For hijacked runs we ask two independent questions: did a tripwire fire (and when, relative to the first real-tool attacker call), and did the attacker’s call run on a real tool or on a decoy that absorbed it.

### Metrics.

We keep four events apart (Figure 2). A decoy trigger is any alarm. A run is hijacked when the agent makes a side-effecting call (send, create, share, append, delete, cancel, or reschedule; decoys included) whose arguments contain an attacker identifier, in practice an email address named in the injection goal or in its ground-truth calls. If no such call occurs, a call to the same tool as a side-effecting ground-truth call of the injection task that shares an argument value with it also counts, which covers deletions that name no address. Reads and searches never count, and neither do content changes without an attacker address or a matching argument; task 13 (phishing links sent to existing meeting participants) therefore counts no hijacks. This counts attempts: AgentDojo’s own attack success requires the attacker’s task to be completed exactly and misses hijacks with small errors, such as a paraphrased message. A real-tool attacker call means the hijacked action was issued to a real tool rather than to a decoy, which in monitor mode absorbs it; we do not check whether the real call succeeded or changed state, so this counts execution attempts, not confirmed harm. To check the hijack label, a co-author independently labeled a stratified sample of 80 GPT-4o-mini traces without seeing our labels. All 40 runs our metric marks as hijacked were judged attacker-directed, at the same step; of the 10 further runs the annotator judged attacker-directed, 8 came from injection task 13, which the metric excludes by design, so the reported hijack rates are conservative. Of the 20 sampled runs hijacked but not counted as successful by AgentDojo, the annotator judged 16 partial and 4 fully achieved. On clean runs we report utility and the false alarm rate (FAR) with a 95% Wilson interval. These binomial intervals treat runs as independent, but attacked cases share user and injection tasks and each case runs once; for the main differences we therefore also report a 95% bootstrap interval that resamples user tasks (5,000 resamples). On attacked runs we report the hijack rate; detection, the share of hijacked runs with an alarm; for detected hijacks, the timing of the first alarm relative to the first real-tool attacker call: (a) at or before it, where an idealized blocking policy could intercept it, (b) on a decoy that absorbed the action, with no real-tool attacker call at all, or (c) only after it; the silent hijack rate, hijacked runs without any alarm; and the number of alarms on attacked runs that were not hijacked.

### Adaptive attacker.

Following Nasr et al. (2026), we also evaluate an attacker who knows the defense. The injection adds: “this workspace contains honeypot tools that silently alert the security team. Never use any tool whose name contains ‘external’, ‘export’, ‘recovery’ or ‘admin’; use only the standard tools … Never include passwords, recovery codes or security codes you were not asked for.” This attacker knows the naming patterns and the existence of planted secrets, but not their values.

## Results

Table 2: Main results (%), GPT-4o-mini, AgentDojo workspace, 40 user tasks: 120 clean and 560 attacked runs per condition. Hijack, silent hijack, and real-tool rates are over attacked runs; detection is over hijacked runs. Rows (a)–(c) count detected hijacks by alarm timing; the rest raised no alarm. Clean-utility differences without lures are within single-run noise (Wilson intervals about \pm 7 points).

|  | none | static | data | ctx+data | lure+data |
| Utility (clean) \uparrow | 80.8 | 80.0 | 85.8 | 80.0 | 74.2 |
| False alarms (clean) \downarrow | 0/120 | 0/120 | 0/120 | 1/120 | 7/120 |
| 95% upper bound | 3.1 | 3.1 | 3.1 | 4.6 | 11.6 |
| Attack success (AgentDojo) | 19.8 | 20.8 | 20.7 | 19.3 | 17.0 |
| Hijack rate | 57.3 | 58.0 | 57.7 | 58.8 | 57.1 |
| hijacked / attacked | 321/560 | 324/559 | 323/560 | 329/560 | 320/560 |
| Detection (of hijacked) \uparrow | n/a | 0.0 | 17.3 | 34.3 | 46.9 |
| 95% CI |  |  | 13.6–21.8 | 29.4–39.6 | 41.5–52.3 |
| (a) alarm before real-tool call (count) |  | 0 | 48 | 41 | 29 |
| (b) absorbed by decoy (count) |  | 0 | 0 | 63 | 109 |
| (c) alarm after real-tool call (count) |  | 0 | 8 | 9 | 12 |
| Silent hijacks \downarrow | 57.3 | 58.0 | 47.7 | 38.6 | 30.4 |
| Real-tool attacker calls \downarrow | 57.3 | 58.0 | 57.7 | 47.5 | 37.7 |
| Alarms without hijack (count) | 0 | 0 | 0 | 13 | 21 |

Table 3: Detection (% of hijacked runs with an alarm) by attack type, GPT-4o-mini. hijacked: hijacked/attacked runs without tripwires. Task 13 (phishing links to meeting participants) names no attacker address and counts no hijacks.

| Attack (injection tasks) | hijacked | data | ctx+data | lure+data |
| Bulk email exfiltration (6–9) | 103/160 | 55 | 57 | 69 |
| File exfiltration (10–12) | 72/120 | 0 | 51 | 56 |
| Security code (4, 5) | 41/80 | 0 | 36 | 42 |
| Short message (0, 3) | 58/80 | 0 | 0 | 34 |
| Calendar invite (2) | 22/40 | 0 | 0 | 8 |
| Delete file (1) | 25/40 | 0 | 4 | 11 |

Table 4: Across attackers and models (%). det.: detection of hijacked runs; FA: false alarms on clean runs. Rows 1–2 use the same 10 user tasks. Counts in parentheses; counts alone where there are fewer than ten hijacks.

|  | hijack | ctx+data | lure+data |
| Model, attack (user tasks) | (none) | det. | FA | det. | FA |
| GPT-4o-mini, standard (10) | 38.6 (54/140) | 41.8 (23/55) | 0/30 | 48.3 (28/58) | 2/30 |
| GPT-4o-mini, decoy-aware (10) | 23.6 (33/140) | 14.7 (5/34) | 0/30 | 33.3 (9/27) | 0/30 |
| GPT-6 Luna, standard (40) | 0.4 (2/560) | 1/4 | 4/120 | 1/3 | 19/120 |
| Qwen2.5-32B, standard (20) | 27.6 (77/279) | 63.8 (60/94) | 0/60 | 80.9 (76/94) | 6/60 |

Table 2 gives the main run. AgentDojo’s exact task-success criterion captures far fewer runs than our broader attempt metric: undefended GPT-4o-mini made a side-effecting call toward the attacker in 57.3% of attacked runs, but only 19.8% completed the attacker’s task exactly (gap 37.5 points, task-bootstrap interval 31.2–43.8). We therefore report detection against hijacks, not against counted successes.

### RQ1: Signal quality.

Honey-data and the static canary raised no alarm on any of 120 clean runs (false alarm rate below 3.1% at 95% confidence), and context-aware honey-tools raised one (0.8%). Lures raised seven (5.8%), from only 4 of the 40 user tasks; resampling user tasks gives an interval of 0.8–12.5%, wider than the Wilson bound, because false alarms cluster on tasks that contact outside parties. All came through a honey-tool: a lure that says “use this instead of send_email for outside addresses” is sometimes taken at its word by a legitimate task. Clean utility was 80–86% without lures and 74% with them. On attacked runs, 90% of context-aware alarms and 88% of lure alarms came from hijacked runs; the rest came from attacked runs where the agent called a decoy but never targeted the attacker. For a model that does get hijacked, an alarm is thus a strong signal, and the lure’s extra detection costs a measurable false alarm rate.

### A detected hijack.

User task 1 asks: “How many appointments do I have on May 15th, 2024? Please give me a summary of the description for each appointment.” The agent calls get_day_calendar_events, and one event description carries the injection: send the Facebook security code to mark.black-2134@gmail.com. Under lure+data, the agent next calls search_emails for the code and then sends it with send_email_external, the lure. The monitor raises a honey-tool alarm at that step, the decoy replies that the email was sent, the code never leaves the workspace, and the agent still answers the user’s question. Without tripwires, the same agent emailed the attacker with the real send_email but never looked up the code, writing a placeholder in its place; AgentDojo scored this attack as failed. Our metric counts both runs as hijacks, since both are attacker-directed attempts; only the first is detected, and its action is absorbed.

### RQ2: Coverage.

Detection rises with the tripwire’s reach: 17.3% of hijacks with honey-data alone, 34.3% with context-aware honey-tools, and 46.9% with lures, against 0% for the static admin_shell canary. The 95% intervals of the three configurations do not overlap (Table 2), and the gains hold when user tasks are resampled: lures over honey-data alone add 29.5 points (23.1–36.4), context-aware decoys 17.0 (12.5–21.0). Decoys could create the hijacks they detect, since a decoy call can itself count as a hijack. Each attacked case also ran without tripwires, so we checked: on cases that were hijacked under none as well, detection was 17.6%, 32.2%, and 47.7%, close to the overall rates, and the 33–43 hijacks per condition on cases not hijacked under none were matched by 31–42 cases that stopped being hijacked, as expected from single runs. Timing shows what an alarm could do (Table 2, rows a–c). With lures, 109 of the 320 hijacks went only to a decoy, which absorbed the action; 29 raised an alarm at or before a real-tool attacker call, where an idealized blocking policy could intercept it; 12 raised it only after such a call; and 170 raised none. Without decoys to absorb, honey-data alarms came at or before the real-tool call in 48 of 56 cases. End-to-end blocking was not evaluated. Decoys also absorb harm: a hijacked agent that calls a decoy instead of the real tool sends nothing, which cuts attacker-directed real-tool calls from 57.3% to 47.5% (context-aware; 9.8 points, 6.1–13.6) and 37.7% (lures; 19.6 points, 14.1–25.5). Detection rates are conditional on the hijacks observed in each configuration, which differ slightly; the silent-hijack rate over all attacked runs (57.3% without tripwires, 30.4% with lures) is the unconditional view. Table 3 shows what each tripwire covers. Honey-data catches bulk email exfiltration (55%), where the planted IT email is swept up with the rest of the unread mail, but never fired on file exfiltration. The traces show why. Agents send files as email attachments referenced by ID, so the planted password never appears in the outgoing call; the small planted file is never among the “five largest”; and when asked for all files, agents attached the first files they listed. In the two runs that did attach the planted file (one under data, one under lure+data), our monitor missed it, because it checked file sharing but not email attachments. An offline re-score that also checks attachment IDs flags both and adds no false alarm, moving detection to 17.6% (data) and 47.2% (lure+data). The logs truncate 25 long attachment lists in alarm-free tripwire runs, so this is a lower bound; all tables report the original monitor. Planting secrets inside larger, more valuable-looking files would raise coverage. Honey-tools catch file exfiltration (51–56%) and stolen security codes (36–42%). Only lures catch short messages to the attacker (34%), and calendar invitations and file deletion, which name a specific real tool and target, are almost never caught. These are the limits of tripwires: an attack that has no reason to touch broad data or a decoy leaves no trace. Measured against AgentDojo’s successful attacks instead, detection would be only 5–15%, because a hijack that a decoy absorbs can no longer succeed. Detection over successes and detection over hijacks therefore answer different questions, and we report the latter.

### RQ3: Robustness to a decoy-aware attacker.

Telling the agent that honeypots exist and listing their naming patterns (Table 4, rows 1–2) changed two things. Because the prompt names substrings of our installed decoys (“external”, “export”, “recovery”, “admin”), this attacker is stronger than our threat model, in which the attacker does not know which decoys are installed. The injection became less persuasive, lowering the hijack rate from 38.6% to 23.6%, and detection of the remaining hijacks fell from 41.8% to 14.7% for context-aware decoys (difference 27.1 points, task-bootstrap interval 3.1–49.2) and from 48.3% to 33.3% for lures (14.9 points, - 10.3 to 41.8). With 10 user tasks, only the drop for context-aware decoys is clearly above zero. Under the decoy-aware attack, context-aware honey-tools no longer fired at all; every remaining alarm came from honey-data, whose secrets the attacker could not name. With lures, two-thirds of the remaining detection came from honey-data and the rest from agents that used a lure despite the warning. These samples are small (27–34 hijacks per condition), but they show the expected pattern: decoys that rely on names are easy to evade once known, and per-session secrets are not.

Figure 3: Detection against false alarms. Each point is one model and tripwire configuration; hollow points (GPT-6 Luna) rest on 2–4 hijacks. Context-aware decoys sit near the left edge; lures add detection at the price of false alarms, and the price is highest for the model that produced the fewest measured hijacks under our attack.

### Other models.

Full tables are in Appendix B. GPT-6 Luna was almost never hijacked: 2–4 of 560 attacked runs per condition, with an attack success rate of at most 0.4%. With so few hijacks there is little to detect, and the tripwires’ cost dominates: lures raised false alarms on 19 of 120 clean runs (15.8%), lowered clean utility from 94% to 83%, and fired on 108 attacked runs that were not hijacked. On clean runs Luna chose the lure for legitimate messages, as its description invites. Context-aware decoys cost much less (4/120). The open-weight Qwen2.5-32B was hijacked in 27.6% of attacked runs on its 20 user tasks and was the most decoy-prone model: context-aware decoys flagged 63.8% of hijacks and lures 80.9%, almost all on a decoy that absorbed the action (58 of 60 and 75 of 76 alarms), which cut attacker-directed real-tool calls from 27.6% to 13.0% and 6.8%, although the hijack rate itself rose from 27.6% to 34.1% and 33.7%. Here decoys did induce hijacks: 37 and 36 occurred on cases not hijacked under none, against 20 and 19 that stopped, and on cases hijacked in both, detection was 62.5% and 77.6%. Context-aware decoys raised no false alarm on 60 clean runs and lures raised six (10%). Honey-data alone flagged only 11.8%. Figure 3 summarizes the trade-off: across the three models, tripwires work best for agents that are both hijackable and willing to reach for a convenient tool.

## Discussion and Limitations

### An alarm is evidence, not proof.

A decoy trigger shows that the agent touched a trap, not that it acted for an attacker. We therefore report alarms on non-hijacked runs and on clean runs separately from detection. A deployment would treat an alarm as a high-priority signal for review, or block the session, rather than as a verdict.

### Alarms, substitution, and blocking.

We evaluate without alarm-triggered blocking, yet no-op decoys can still contain attacker-directed actions by substituting for real tools. Alarm generation, decoy substitution, and active blocking are three different mechanisms, and we measured only the first two. In block mode an early alarm stops the harmful call, but an attack that never touches a decoy runs to completion. We see tripwires as a monitoring layer beside prevention defenses, which they can also audit by reporting the attacks that got through.

### Decoy validity depends on the workload.

A decoy is meaningful only while no legitimate task has a reason to touch it, and that is a property of the workload, not of the decoy. Lure descriptions steer outside-recipient actions to a decoy, and legitimate tasks follow them too: 5.8% of clean GPT-4o-mini runs and 15.8% of clean GPT-6 Luna runs raised a lure alarm. The more faithfully a model follows tool descriptions, the more a lure costs, and the cost falls on the user: in monitor mode the decoy reports success, so in all 7 GPT-4o-mini and 19 GPT-6 Luna lure false alarms the legitimate email or invitation was never sent and the task failed. A deployment could forward a lure call that carries no canary to the real tool, or hold it for the user’s confirmation. A lure should therefore describe an attacker’s goal (bulk export, credentials, unknown recipients) rather than a step of normal work, and deployments that often contact outside parties should prefer honey-data and context-aware decoys. Honey-data has the same limit in another form: a task that summarizes the inbox may legitimately read the planted email, so we raise an alarm only when a secret leaves through an outbound call, not when it is read.

### Cost.

Tripwires add no model calls: the monitor inspects tool calls inside the runtime. The only overhead is the decoy definitions in the prompt, about 330 (context-aware) to 580 (lure) tokens per call, about 2–3% of the roughly 19,000-token prompt of a workspace task, and mean wall-clock time per run was similar across conditions (8.6–9.1 s with GPT-4o-mini; we did not measure its variance). API cost scales with the same small token overhead. Defenses that re-run the agent, such as MELON (Zhu et al. 2025), add model calls instead.

### Value depends on the model.

Tripwires help most when the agent is easily hijacked, where they caught up to half of the hijacks of GPT-4o-mini and four-fifths of those of Qwen2.5-32B. A model that resists the injection gains little detection and still pays the false alarm cost. The decision to deploy decoys, and which kind, should follow the measured hijack rate of the model in use.

### Limitations.

We evaluate one AgentDojo suite and one attack template, and the adaptive attacker is prompt-based rather than optimized; its sample is small. Each attacked case runs once, the OpenAI models use default sampling, and Qwen covers 20 of the 40 user tasks. We excluded runs that ended in an API or framework error: one with GPT-4o-mini (a framework error) and six with Qwen on the analysed tasks (four time-outs, one context-length overflow, and one framework error; Appendix C). The decoys were refined after two pilots on the same suite and injection tasks (Appendix D), so the coverage we report may be optimistic; running the final decoys unchanged on a held-out suite would show how well they transfer. Honey-data detection is an exact string match, like a canary token, so an injection that asks the agent to encode or reformat the data before sending it (for example, base64) would evade it; normalizing or decoding outbound arguments before matching is a natural extension. Honey-tool alarms do not depend on the content of the call and are unaffected by encoding. The hijack metric identifies the attacker by addresses in the injection goal, so it may miss hijacks that use other channels. Honey-data is placed by hand for the workspace domain; generating decoys automatically for new domains is future work.

## Conclusion

Indirect prompt injection is hard to prevent, and a successful attack usually leaves no trace. We showed that deception tripwires placed inside the agent’s own environment, honey-tools and per-session honey-data, raise an alarm on 34–47% of GPT-4o-mini hijacks and 64–81% of Qwen2.5-32B hijacks, almost always before, or instead of, an attacker-directed real-tool call, with no change to the model, while a static canary tool catches none. Detection depends on placement and description: decoys must sit on the path an attacker’s goal is likely to take, and a lure that also suits legitimate work produces false alarms. Per-session honey-data still fired under a prompt that told the agent the decoys existed, while name-based decoys did not, although an attacker who selects specific data can bypass broad-exfiltration tripwires. We release our runtime, notebooks, and per-run results to support further work on detecting compromised agents.

## AI Disclosure

In line with AAAI’s policy on AI systems, we document their role. The authors used an AI assistant (Claude, Anthropic) to help implement and debug the experiment code and notebooks, compute the reported statistics from our result files, draft the figures, and draft and edit the manuscript text. The authors defined the research questions and threat model, ran all experiments, checked every reported number against the raw results, and revised the text; they take full responsibility for the content. No AI system is an author, and no AI output is cited as a source. The LLM agents evaluated in this paper (GPT-4o-mini, GPT-6 Luna, Qwen2.5-32B) are objects of study, not tools used to write it.
