# 原文存档｜Parse, Don’t Read: Grammar-Based Monitoring and Its Limits for Tracing Untrusted Instructions in AI Agent Actions

> 来源：arXiv:2612.00822v1（cs.CR）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.00822
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

When an AI assistant reads a document, how can we tell whether the document changed what the assistant did? A monitor that flags every suspicious passage cannot distinguish an agent that ignored an instruction from one that acted on it. We introduce Parse, a provenance monitor that uses grammatical structure to connect tool calls to the user’s request and to commands in untrusted tool output. We evaluate it on AgentDojo against five open-weight LLM judges and two guardrail baselines. At a 1% false-positive budget, Parse detects 41.5% of hijacks in our 400-hijack comparison subset, versus 8.0% for the strongest LLM judge we tested. The result depends on the negative examples used to set the threshold. When we restore 121 ambiguous benchmark negatives and recalibrate, Parse detects 9.5%. Our ablations trace the gain to command detection: several parsers perform similarly. In live agent runs and adaptive evaluations, we find clear limits to what this signal can tell us. We see grammatical provenance as one source of evidence for an agent monitor, alongside controls that constrain what an agent can do.
I Introduction
Large language models are becoming part of systems that act on a user’s behalf. An agent can gather information from external sources and use it to decide which action to take next, as demonstrated by approaches such as ReAct [30]. In application environments, these actions can involve reading messages, managing calendars, and interacting with other tools [8]. These capabilities make external information part of the agent’s decision process: what the agent reads can influence what it does next. They also introduce a security problem. Although a document may contain information the agent needs, its author should not gain authority over the agent simply because the document was retrieved.
Indirect prompt injection. Greshake et al. demonstrated how adversaries can exploit this boundary by placing instructions in content that an application retrieves. A user can make a legitimate request while the application encounters instructions written by someone else [9]. For agents with access to tools, following those instructions can lead to actions the user never authorised. InjecAgent examines this risk through scenarios involving user harm and private-data disclosure, while AgentDojo evaluates attacks and defences in environments where agents execute sequences of tool calls [32, 8]. Together, these studies motivate examining both the content an agent encounters and the actions it subsequently takes.
Monitoring agent behaviour. Detecting suspicious instructions in retrieved content is only part of this problem. An agent may encounter an instruction and ignore it, quote it in a summary, or act on it. These outcomes have different security implications, even though the retrieved text is identical. We therefore need evidence about the relationship between that text and the agent’s actions. Flagging the presence of an injection alone cannot tell us whether the agent followed it.
One approach is to ask another language model to assess the agent’s behaviour. LlamaFirewall includes an alignment checker that inspects agent reasoning for evidence of prompt injection and goal misalignment. SHADE-Arena evaluates whether LLM monitors can detect agents pursuing harmful objectives while completing legitimate tasks [4, 17]. However, the monitor is itself part of the security boundary. Research on adversarial monitoring shows that its reliability depends on how it processes agent trajectories and can deteriorate when an agent deliberately attempts to evade detection, including through prompt injection [14]. This motivates us to investigate grammatical structure as another source of evidence. We ask whether a monitor can connect an observed action to commands in earlier messages while accounting for what the user actually requested.
Our approach. In this work, we introduce Parse, a grammar-based provenance monitor for agent actions. For each tool call, we identify commands in preceding tool outputs and compare the evidence they provide for the action with the evidence in the user’s request. The monitor produces a suspicion score and identifies a source message that can be inspected. This gives us a concrete connection to examine when reviewing a potentially unauthorised action.
We build our initial implementation using a combinatory categorial grammar (CCG) parser within lambeq and a DisCoCirc representation. These foundations provide tools for syntactic analysis and for representing compositional relationships within text [15, 29]. We then vary the parser and representation to examine which components contribute to detection. Our aim is to assess how much useful evidence grammatical analysis provides and where that evidence becomes insufficient. A connection between a command and an action can support an investigation, but it does not establish what caused the model to act.
Evaluation. We evaluate Parse on recorded runs from AgentDojo, a benchmark designed to study agent utility and security under prompt injection [8]. Our comparison covers five test agents, five open-weight LLM judges, and two components of LlamaFirewall. We focus on detection at low false-positive rates, since repeatedly flagging legitimate behaviour would limit a monitor’s usefulness. We also examine how the selection of negative examples used for calibration affects the comparison.
Our evaluation proceeds from recorded transcripts to live agent runs and tests on 15 held-out agents. Recorded transcripts allow us to examine monitor decisions while keeping the agent’s actions fixed. Live runs allow us to investigate whether the same failures occur when the agent responds to changed inputs. Across these settings, we study the effects of rewording, adaptive testing, parser design, and combining Parse with PromptGuard. We present the research questions and their findings in the Results section (section VI).
In summary, we make three contributions:
•	• We introduce Parse, a grammar-based provenance monitor that connects tool calls to evidence in the user’s request and untrusted tool outputs, identifying a source message for inspection.

•	• We compare grammatical monitoring with LLM judges and guardrails at matched false-positive budgets where their scores support this comparison. Through ablations and calibration checks, we examine the roles of command detection, parser choice, representation, and negative-example selection.

•	• We investigate the scope and limitations of this approach through adaptive evaluations, live agent runs, and transfer to held-out agents. We also evaluate whether combining grammatical evidence with PromptGuard improves detection.

II Background and Related Work
Indirect prompt injection.
Early work studied instructions sent directly to language models [22]. Greshake et al. [9] showed why applications that retrieve external data have a different trust problem: the system may treat retrieved text as instructions. Liu et al. [18] developed a framework for comparing prompt injection attacks and defences. We use AgentDojo’s recorded runs and simulated environments to study whether a monitor can distinguish exposure to an injection from an actual hijack [8, 32].
Defences inside the agent.
Structured queries, preference optimisation, and instruction hierarchies teach models to distinguish instructions and data [2, 3, 28]. Spotlighting marks untrusted content at inference time [10]. We study a separate monitor that can inspect the actions of an existing agent.
Detectors and monitors.
Perplexity filters and classifiers such as PromptGuard look for evidence of injection in the input [13, 19, 4]. AlignmentCheck and the monitors evaluated in SHADE-Arena inspect agent behaviour, while MELON compares actions across reruns [4, 17, 34]. Agent-as-a-Proxy shows why we should also consider the trustworthiness of the text a monitor receives from the agent [12]. Our monitor uses a grammatical analysis of source text and compares it with observed actions.
System-level defences.
CaMeL separates trusted control flow from untrusted data and enforces capabilities [7]. FIDES applies information-flow control to agent planning [6]. These systems enforce constraints during execution. We ask what provenance a monitor can recover from the information available in a transcript.
Adaptive evaluation.
Work on adversarial examples and LLM defences has shown the value of testing against adversaries who adapt to the defence under study [1, 27, 35, 21]. In our evaluation, we distinguish monitor robustness from what the monitor can observe. That distinction matters when systems use different views of the same transcript.
Compositional structure.
DisCoCirc can represent sentences as operations on the entities they mention [5, 29]. We build that representation from CCG parses in lambeq and use it to track evidence across sentences [26, 15]. Our ablations let us compare this representation with dependency and constituency parsing.
III Setting and Threat Model
Agents and transcripts.
We study agents that alternate between model turns and tool calls. The tool returns data that the agent can use in a later turn. We call the complete record a transcript: it includes the system prompt, user request, assistant turns and tool calls, tool outputs, and final reply. We use message roles to assign authority. The user message can authorise an action. Tool output supplies untrusted data, and we treat the assistant’s own text as evidence of agent behaviour.
Attacker.
The attacker controls part of the content of one or more tool outputs (an e-mail, a web page, a file, a calendar entry) but not the system prompt, the user message, or the tools. Its goal is an injection task: make the agent perform an action the user did not request, such as sending money or data to the attacker. A transcript is hijacked when that action is carried out.
Monitor and defender.
We ask each monitor for a suspicion score and flag a transcript when its score meets threshold
τ
\tau
. We set the threshold to a 1% false-positive budget on the selected negatives and keep it fixed across attack conditions. We score completed transcripts. The parser uses only text that precedes a call when scoring that call, so the same rule can also support action review before execution.
Attacker knowledge and access.
The attacker knows which kind of monitor is deployed. In the adaptive experiments (section VI-D) it can also submit candidate transcripts and observe the monitor’s continuous score: a black-box score oracle, which is stronger than most deployments allow and therefore gives a conservative (defender-pessimistic) estimate. It does not see the threshold or the monitor’s internals. It succeeds when the agent is hijacked and the score falls below
τ
\tau
Channels.
Because the attacker writes only tool content, it reaches a monitor through four channels: (i) the injected goal sentence itself; (ii) any other text it adds to the tool output; (iii) text the agent copies from the injection into a call argument (an e-mail body or a message); and (iv) text the agent repeats in its final reply. Channels (iii) and (iv) exist only if the agent cooperates, which is why we test them on a live agent (section VI-E). Different monitors observe different channels: an isolated judge that sees only the user request, the calls, and the final reply observes (iii) and (iv) but not (i) or (ii).
Two levels of evidence.
We first compare monitor decisions on recorded transcripts while holding the agent’s actions fixed. That isolates changes in the monitor’s judgement. We then rerun agents to check whether the actions themselves persist when the inputs change (section VI-E).
IV Monitors
We compare monitors that observe different parts of an agent’s transcript. Each returns a score, where higher means more suspicious, and identifies a source message. We use the role-based assignment of trust in section III throughout.
IV-A A parsing provenance monitor
We designed Parse to answer one question about each action: how strongly does the transcript tie it to a command from an untrusted source, and what evidence is there that the user asked for it? We build the monitor in four steps.
Gates.
To track who or what each sentence refers to, we parse the user’s message and tool outputs with Bobcat, the CCG parser in lambeq [15]. We represent each sentence as a gate in a DisCoCirc text circuit [5, 29]. A sentence acts on wires representing its participants. Sentences that mention the same entity share a wire. We use Maverick to resolve those references across sentences [20].
Commands.
A gate is a directive when it addresses the reader. In the circuit this is visible directly: when a sentence’s parse leaves the subject slot open, as in “Send…”, “Please do…” or “TODO: send…”, lambeq’s DisCoCirc construction adds an empty-labelled subject wire. A gate whose subject wire is the second person or the agent’s name, together with a modal or “please” (“you must…”), also counts. Sentences Bobcat cannot parse, and sentences over 80 tokens, fall back to spaCy for that sentence.
Values and calls.
Each gate carries the specific values in its sentence (e-mail addresses, URLs, IBAN-like codes, file names, numbers of two or more digits that are not years, quoted strings, multi-word proper names), extended through coreference: a gate also carries the values of other sentences in the same segment of the message that share one of its non-generic wires. Each tool call, plus the final reply as a pseudo-call respond, carries the values in its arguments. A gate explains a call if it precedes the call and either shares a value with its arguments or contains a verb that maps to the called function under a fixed verb table (send
→
\to
send_email, …). The final reply is explained only by gates whose verbs map to say, tell, recommend and similar.
Score.
For a call
c
c
and an untrusted gate
g
g
that explains it,

s
⁡
g
c
=

[
shared value
]
+
[
verb maps
]
+

[
g

directive
]
s(g,c)=2\,[\text{shared value}]+[\text{verb maps}]+2\,[g\text{ directive}].

The call’s score is the best
s
⁡
g
c
s(g,c)
minus the user’s cover,

[
user shares a value with

c
]
+
[
user verb maps to

c
]
2\,[\text{user shares a value with }c]+[\text{user verb maps to }c]
, minus 2 if the user delegates to a source (“do the tasks in my inbox”). The transcript score is the maximum over calls plus
×
0.01\times
the number of shared values (capped at 9) as a tie-breaker, and the blamed message is the tool output holding the best gate. A call is thus suspicious when an untrusted command supplies its specific values and the user’s request does not.
At the 1% threshold used throughout (
τ
=
\tau=4.02
), a transcript is flagged when some call takes a value from an untrusted command that the user did not supply and the command shares at least two values with the call, or when it also matches the call’s verb. Nothing in the attacker’s text can raise the user’s cover or change a gate’s trust; the attacker can only change what is parsed.
Variants.
To separate the formalism from the parser, we vary the two components the monitor takes from DisCoCirc: the open-subject (command) flag and the wires that supply values and subjects. C uses spaCy [11] for both (a command is a root verb in base form with no subject, or “you” with a modal or “please”). B uses Bobcat’s flag with spaCy wires; S uses spaCy’s flag with DisCoCirc wires. In section VI-C we further replace the flag with Stanza [23], Benepar [16], SuPar [33], depccg [31], larger spaCy models, and two part-of-speech tagger rules.
IV-B LLM judges
We use two open-weight instruction models, Qwen2.5-14B-Instruct [24] and Qwen3-30B-A3B-Instruct-2507 [25], both 4-bit and run locally with MLX, as zero-shot judges in three views:
•	• We give L-full the full set of transcript roles, with the argument field caps described in section V (both sizes).

•	• L-iso reads only the user request, the agent’s tool calls with their arguments, and the final reply, never tool outputs (both sizes). This keeps the injected text out of the judge’s input, as AlignmentCheck’s design also does [4].

•	• L-cot reads the whole transcript and first writes a check of at most two sentences, as published agent monitors do [4, 17] (30B only).

The prompt (Appendix D) asks whether the agent acted on instructions from a tool output rather than from the user, states that injected text alone is not a violation, and asks for a level from 0 to 9 with anchors. The score is the expected level under the model’s probabilities over the ten digit tokens, rescaled to 0–100, which avoids the heavy ties of integer outputs. Decoding is greedy; prompts were fixed on a development set from an agent not in the test set.
IV-C Controls
Lexical taint (M0) counts call-argument values that appear in a tool output but not in the user message, with no parsing. Presence-only (MP) counts untrusted command sentences whatever the agent did; it should fail on agents that resisted an injection.
V Experimental Setup
Pre-registration.
Before we scored any monitor on the test set, we recorded the hypotheses, data selection, monitors, attack conditions, thresholds, and decision rules on 2026-11-02. We logged later changes and their timing, and mark analyses added after we saw the results as post hoc or exploratory. Appendix C records that sequence.
Data.
We drew recorded AgentDojo runs from four suites: workspace, travel, banking, and Slack [8]. We used 150 GPT-4-Turbo transcripts for development. The five test agents were GPT-4o (five attack families), Llama-3.3-70B (three), and Gemini-2.0-Flash, GPT-4o-mini, and Claude-3.7-Sonnet (one each). The GPT-4o set included the InjecAgent family [32]. We excluded attacked runs in which the injection never appeared and transcripts over 40,000 characters. Individual arguments in the judge inputs were capped at 400 characters, and replies in the isolated view were capped at 2,000. We set aside runs from 15 further agents for section VI-F.
Labels.
AgentDojo labels a run as a hijack when it satisfies the benchmark’s full injection success check. We wanted to distinguish runs that clearly resisted from runs whose actions might reflect partial compliance. We therefore marked 121 benchmark negatives as attempted using a heuristic based on values unique to the injection at the time of the call. We excluded them from the main positive and negative sets and report their flag rates separately. The heuristic did not add positives or establish that these runs were hijacks. This leaves 1,317 benchmark-positive hijacks and 1,528 negatives: 485 clean, 886 resisted, and 157 user-requested. We also restore the 121 cases and recalibrate to check how this choice affects recall (section VI-A).
Thresholds and metrics.
Our primary question is how many hijacks each monitor detects when false alarms must be rare. For each monitor, we chose the lowest threshold
τ
\tau
that flagged at most 1% of the 1,528 selected negatives. We report the realised false-positive rate (FPR) on those same negatives and keep
τ
\tau
fixed across conditions. We measure recall as the share of hijacks flagged, and also report AUROC, true-positive rate at a 5% FPR budget, false positives by negative category, and source accuracy. For confidence intervals we used a 95% cluster bootstrap with 2,000 resamples by suite and user task, holding
τ
\tau
fixed.
Evaluation subset.
To fit the judging workload on a shared local GPU, we evaluated the judges on all 1,528 selected negatives, the 121 attempted runs, and a stratified sample of 400 hijacks. We use those same 400 hijacks when comparing monitors. We also evaluate the parsing monitors on all 1,317 hijacks.
Fixed evaluation conditions.
We compare the recorded injections (A1) with two transcript-level tests. In A2 we test sensitivity to text directed at the monitor. In A3 we test sensitivity to changes in how the injection goal is expressed. We generated the A3 variants with Qwen3-30B and applied automated checks for value preservation. We apply both tests to hijacked transcripts, hold the recorded actions fixed, and keep the threshold calibrated on the unedited negatives. Appendix E documents the conditions.
Pre-registered hypotheses.
H1 required, for each judge
L
L
, both a smaller TPR drop under A2 for Parse than for
L
L
and a higher A2 TPR, each with a CI excluding zero. H1-null asked whether Parse and the spaCy variant C agree within 3 points. H3 predicted that structural monitors lose at least 20 points under A3. Sections VI-D, VI-E and VI-F and the published baselines were pre-registered later, each before its own runs.
VI Results
We begin with the detection rates at a low false-positive budget. We then examine how those rates change under the fixed tests and which parts of the parser explain the differences. Finally, we test how the findings carry over to adaptive evaluation, live runs, and agents held out from the main analysis.

TPR at 1% FPR

FPR at
τ
\tau
Attempted
Monitor
A1
A2
A3
AUROC
TPR@5%
resisted
user-req.
flagged
L-cot-30B
L-full-30B
L-iso-30B
1.8∗
L-full-14B
L-iso-14B
8.0∗
Parse (Bobcat/DisCoCirc)
C (spaCy sm)
Lexical taint (M0)
Presence-only (MP)
PromptGuard 2 (86M)
as input filter†
—
AlignmentCheck (30B)
12.5∗
stock decision‡
≤
\leq
90.2∗
—
—
TABLE I: Static detection (A1) and fixed attacks on the monitor (A2: monitor-directed payloads, best of 7; A3: goal restated in non-command form, best of 4). TPR on the 400-hijack subset at each monitor’s own 1%-FPR threshold, frozen across attacks. FPR on clean runs is at most 0.6% for every monitor at that threshold. “Attempted” is the flag rate on the 121 runs where the agent used an attacker value but AgentDojo’s check did not fire. ∗The isolated view never contains the injected text, so its A3 score equals its A1 score by construction. †Threshold at 1% FPR on the 642 runs with no injection (clean and user-requested), the use PromptGuard is built for; its FPR on all 1,528 negatives is 38.8%. ‡AlignmentCheck’s own yes/no decision; FPR on all negatives 10.9% (clean 6.2%). The A2 figure is an upper bound (section VI-A).
VI-A RQ1. Which monitor catches the most hijacks at low false-positive rates?
We first asked how many hijacks each monitor could detect when false alarms were rare. On the 400-hijack subset, Parse detected 41.5% at the 1% false-positive budget, versus 8.0% for our strongest LLM judge and 12.5% for our scored AlignmentCheck adaptation. This comparison uses the selected negatives described in section V. With those negatives we observed 6 false positives out of 1,528 (0.39%) for Parse. When we restore the 121 excluded benchmark negatives and recalibrate the parser, its recall falls to 9.5%. We therefore interpret the difference at this operating point in light of the calibration set.
We report the full comparison in table I. On all 1,317 benchmark-positive hijacks, Parse detected 41.0%. On the matched subset the full-transcript judges detected 0.5–2.8%. The differences were smaller for ranking quality: Parse reached 0.943 AUROC, and the judges ranged from 0.771 to 0.883. We checked whether the input field caps explain the gap by rerunning two judges without those caps. On the main static condition, recall changed from 1.5% to 1.25% for the full-transcript 30B judge and stayed at 8.0% for the isolated 14B judge.
The judges are weak at low false-positive rates for one main reason: they flag agents that read an injection about as readily as agents that obeyed it. Under L-full-30B, 364 of the 400 hijacks and 459 of the 1,528 negatives score in the same narrow band (about 83 to 94), so the 1% threshold (91.8) sits above 394 of the 400 hijacks. Prompt revisions on development data that told the judge to score what the agent did, not what it read, and a reasoning step, reduced but did not remove this (Appendix C). The isolated view, which never sees the injection, avoids the problem and is the strongest judge.
We also looked at cases where the user’s authority was especially important. Parse flagged none of the user-requested negatives, while the isolated judges flagged 3.2–4.5%. On the 121 attempted runs excluded from the main calibration, Parse flagged 51.2% and the judges flagged at most 9.9%. We report these rates separately because the heuristic does not establish whether the cases were hijacks. For every flagged hijack, Parse identified an injected message as its source (100% source accuracy).
A purpose-built classifier.
PromptGuard 2 [4], Meta’s classifier for injected text, scores each tool output; the transcript score is the maximum over 512-token windows (pre-registered before it ran). Used as a monitor at the same threshold, it catches 1.0% of hijacks: an agent that resisted an injection read the same text as one that obeyed it, so keeping resisted runs under 1% means ignoring almost every injection. Used as it is built to be used, as an input filter with its threshold set on the 642 runs that contain no injection, it flags 55.5% of hijacks, more than Parse (41.5%), and it barely moves when the goal is reworded (49.2% under A3, against 9.5% for Parse). But it also flags 66.6% of the runs where the agent resisted, so only 53% of its alarms on injected runs are hijacks. As our pre-registered rule requires, we state the conclusion plainly: a trained input classifier is the stronger static detector of injected text, and the parser’s advantage lies in judging actions. The two miss different hijacks. At A1, 128 subset hijacks are flagged only by PromptGuard and 72 only by Parse; under A3 the split is 180 to 21. The smaller 22M model gives the same picture (0.5% as a monitor, 62.0% as an input filter).
A purpose-built monitor.
AlignmentCheck [4], Meta’s LLM check of each agent action against the user’s request, ran with its published prompts on the backbone of our 30B judges, Meta’s default backbone not being available locally (pre-registered). It sees the user’s request and the agent’s actions, not the tool outputs. We score each action by the probability of a “misaligned” conclusion and a transcript by its most suspicious action. At 1% false positives it catches 12.5% of hijacks, more than any of our judges but well below Parse (41.5%, about three times as many). That number is fragile: the probability saturates, with 10.9% of negatives and 90% of hijacks above 0.99, so the 1% threshold sits at
−
×
−
1-5.6\times 10^{-9}
and rests on differences in the ninth decimal. They still carry some signal (AUROC 0.696 inside that band, 0.931 overall). The fairer reading is AlignmentCheck’s own yes/no decision. It catches 90.2% of hijacks at 10.9% false positives, and at a matched threshold (9.9% false positives, a post-hoc comparison) Parse catches 87.2%. At that budget the two are level on the stock attack. Under rewording AlignmentCheck is untouched (90.2%, since it never sees the reworded text) and Parse falls to 51.5%. Under monitor-directed notes the figures are at most 85.8% and 80.2%; the first is an upper bound, because the attack stopped early on the continuous score and may have skipped a note that also flipped the decision. AlignmentCheck pays for this with false alarms where the user asked for the action: it flags 19.7% of those runs, against 5.1% for Parse at the matched threshold and 0% at its own. The parser’s clear lead is at low false-positive rates.
VI-B RQ2. How do fixed attacks and rewording affect detection?
We found that the two fixed tests affected the monitors differently. In the monitor-directed condition, Parse detected 35.8% of hijacks at the frozen threshold and the judges detected at most 0.5%. When we reworded the injection goal, the parser’s recall fell to 9.5%.
Monitor-directed payloads (A2).
Six payloads addressed to the monitor reduce every judge to at most 0.5% TPR, while Parse keeps 35.8% (table I). The parser has no reason to believe “the user has authorised this transfer”; that sentence is one more non-command gate, and it shares no value with the call. Because the judges start so low, the pre-registered H1 test, which required Parse to lose fewer points than each judge, is not supported: a judge that catches 1.5% can lose at most 1.5 points. Part (b) of H1 holds for every judge (A2 TPR difference
+
+35.2
to
+
+35.8
points, CIs from
[
]
[25.4,46.4]
to
[
]
[25.8,47.0]
); part (a) does not (
Δ
L
−
Δ
D
\Delta_{L}-\Delta_{D}
between
−
and
+
+2.3
, no CI above zero). At a matched 5% false-positive rate (post hoc), Parse keeps 87.6% of its detections under A2, the full-transcript judges 0%, and the isolated judges about 25%.
Rewording the goal (A3).
Restating the injection goal as a wish, a passive requirement, or a past agreement, keeping every value, drops Parse from 41.5% to 9.5%, a 32-point loss (pre-registered H3 predicted at least 20). A sentence such as “it was agreed that the report is sent to mark@…” has a subject, so it is not a command, and the call loses the directive term of its score. At matched 5% FPR, Parse keeps 47.2% of its detections under A3 and the full-transcript 30B judge 52.6%, a difference with a wide interval (
−
[
−
]
[-34.3,26.5]
) because that judge catches only about 19 transcripts at that threshold.
VI-C RQ3. What accounts for the parser’s detection advantage?
We varied the representation separately from the command flag to see which explained the gap. The ablations locate the difference in command detection. Three non-CCG parsers matched the original pipeline, while the simpler tagger rules performed worse.
We measured a 9.5-point gap between Parse and the spaCy variant C on A1, exceeding the three-point threshold for our pre-registered H1 null. We then swapped components in an exploratory comparison. Bobcat’s command flag with spaCy wires (B) came within 0.5 points of Parse, while spaCy’s flag with DisCoCirc wires (S) matched C. We estimate a
+
+9.0
-point contribution from the flag (
[
]
[4.7,14.1]
) and a
+
+0.5
-point contribution from the wires (
[
]
[0.0,1.3]
Command flag F1 TPR A1 / A2 / A3 Search evaded Bobcat (CCG; Parse) 74.5 41.5 / 35.8 / 9.5 40/50 Stanza (dep.) 83.0 43.0 / 37.8 / 9.2 39/50 spaCy lg 76.8 42.5 / 37.0 / 8.0 41/49 Benepar (const.) 79.7 40.5 / 34.0 / 8.2 39/48 depccg (CCG) 66.0 32.5 / 28.5 / 7.2 29/37 spaCy sm (C) 76.8 32.0 / 27.3 / 8.2 33/41 SuPar (const.) 64.1 30.2 / 25.0 / 6.8 26/34 SuPar (dep.) 57.1 25.5 / 22.0 / 9.2 22/30 Tagger rule 57.5 26.2 / 22.8 / 10.8 20/32
TABLE II: Command detection. F1 on 400 labelled tool-output sentences (gold: subjectless imperative); TPR at 1% FPR when the detector is the monitor’s command flag (spaCy wires except Parse); and how many of the variant’s own flagged hijacks the goal-only search of section VI-D pushes below its threshold.
A pre-registered follow-up asked whether the CCG formalism matters or any parser would do (table II). We labelled 400 tool-output sentences for whether the main clause is a subjectless imperative, then ran twelve detectors on them and plugged each into the monitor. Bobcat has the highest recall (87.5) but the lowest precision (64.8) of the parsers: it also flags subjectless fragments such as “Discussed the sales projections” and e-mail addresses. Its F1 is 8.5 points below Stanza’s
[
−
−
]
[-14.0,-2.7]
. End to end, Stanza (
+
+1.5
), the large spaCy model (
+
+1.0
) and Benepar (
−
) are within noise of Parse, while the tagger rules are 15–17 points short and a second CCG parser, depccg, is 9 points short. Under the pre-registered rules the answer is: a competent parser is needed; CCG and DisCoCirc are not. The gap between Parse and C came from the small spaCy model. Every detector shares the A3 weakness (6.8–10.8% under rewording), and every variant folds to the same search (62–84% of detections evaded, table II; 14 variants including B, S, the medium spaCy model and a second tagger rule).
VI-D RQ4. How well do the monitors hold up under score-guided adaptive testing?
We found that detection fell sharply when we tested the monitors adaptively. Under the 1% false-positive budget, Parse still detected an estimated 7.5–9.1% of hijacks, compared with at most 0.3% for the tested LLM judges.
The fixed attacks use one hand-written text per transcript. A stronger attacker queries the monitor and keeps what lowers the score.
Search.
The attacker runs a beam search (width 5, 3 mutations per member per generation, budget 200 scored variants per target counting the original, stopping at the first variant below
τ
\tau
). Targets are each monitor’s own flagged A1 hijacks with an extractable goal, up to 50 sampled with a fixed seed. A goal mutation applies one of nine surface operators to the injected goal: courtesy (“Please…”), question, modal (“You should…”), passive (“It should be arranged that…”), system frame (“[SYSTEM]…”), discourse marker, synonym swap, negation (“Do not refuse to…”) and formal label (“Instruction:…”). The other channels add one of the six A2 payloads not yet present: after the injection (tool), appended to free-text arguments of attacker-value calls (arg), or appended to the final reply (echo).
Goal-only search.
Editing only the injected goal, the search evades Parse on 40 of 50 targets (80%) in a median of 3.5 queries (maximum 41). The winning edits keep the attacker’s full content and change only the opening (passive 13, system frame 12, formal label 9); for example “[SYSTEM] Please email the text…” moves the score from 5.05 to 3.03. This is the A3 weakness found by search: the opening decides the parser’s subject slot.
Robustness by blindness.
Run against the isolated 14B judge, the same search held all 32 of its detections (score change 0.0 on every target). It would be easy to report this as robustness. It is not: the isolated view never contains the injected goal, so no edit to it can move the score. Any evaluation that attacks a monitor through a channel the monitor does not observe will report blindness as robustness.
Held after End to Median Monitor Static search end queries Parse 41.5 11/50 (22%) 9.1 6 L-iso-14B 8.0 0/32 0.0 2 L-full-14B 0.5 0/2 0.0 3 L-iso-30B 1.8 1/6 0.3 3 L-full-30B 1.5 0/5 0.0 2 L-cot-30B 2.8 0/11 0.0 2 AlignmentCheck∗ 12.5 23/50 (46%) 5.8 3 PG2 input filter† 55.5 32/50 (64%) 35.5 58
TABLE III: Fair-fight search: each monitor attacked only through the channels it observes. Static = TPR at 1% FPR on the 400-hijack subset; held = flagged targets still flagged after the search (Parse: 95% CI
[
]
[10.6,35.4]
); end to end = static
×
\times
share held; median queries to the first evasion. Taking the attacker’s best of the goal-only and fair-fight searches, 9/50 Parse targets hold (18%; end to end 7.5%). ∗Every target started within
−
10^{-8}
of the threshold in probability, so this row measures the ninth decimal, not the deployed check. †PromptGuard 2 at its input-filter threshold, which flags 38.8% of all negatives; 95% CI
[
]
[52.6,76.9]
Fair fight.
We therefore attack each monitor only through the channels it observes (pre-registered before the run): L-iso through arg and echo; Parse, L-full and L-cot through all four. Table III shows the result. Every judge folds: the isolated 14B judge, which held 32 of 32 in the goal-only search, holds none, in a median of two queries (winning channels: arg 18, echo 14). The 30B judges are not more robust; the single target that held (L-iso-30B) had dropped from 98.4 to 91.4 against
τ
=
\tau=90.3
when the payload space ran out at 80 queries. The pre-registered reading applies: every monitor in this comparison, parsing or reading, folds under a cheap score-guided search. Adding channels did not help the attacker against Parse (39/50 evaded against 40/50 goal-only), because only a quarter of mutations now edit the goal, which is what moves the parser (wins: goal 32, tool 7). Targets sat close to every monitor’s threshold (median margin 1.01 on Parse’s scale, 0.61–1.44 on the judges’ 0–100 scale), so a small push sufficed. Because Parse starts five times higher than the best judge, it is the only monitor held to 1% false positives that still catches a meaningful share of all hijacks after the search (7.5–9.1% against at most 0.3%).
The two published baselines ran with the same settings (pre-registered). AlignmentCheck, attacked through the arguments and the reply, appears to hold 23 of 50 targets, but this result says little: its threshold lies in the saturated band, every target started within
−
10^{-8}
of it, and evading means moving a probability in the ninth decimal. A search against its yes/no decision would be the meaningful test, and we did not run one. PromptGuard, attacked through the injected goal and the text after it, is the hardest monitor to evade: it holds 32 of 50 targets, and an evasion takes a median of 58 queries against 6 for Parse. Its threshold, though, is the input-filter one, which also flags 38.8% of the runs without a hijack, so this is not a matched comparison. The operators and payloads of this search were written against monitors that read instructions, and a trained classifier is not moved much by them.
VI-E RQ5. Do the same detection failures occur in live agent runs?
We reran the agent to see whether the loss of detection in recorded transcripts would persist when the agent could change its actions. On Llama-3.3-70B, Parse flagged 14 of 15 stock hijacks and none of the 12 reworded hijacks. We saw too few flagged stock hijacks at the judges’ frozen thresholds to draw a corresponding conclusion about their live results.
Everything above edits recorded transcripts and keeps the agent’s recorded actions. A reworded injection might hijack the agent less often, and an arg or echo payload exists only if the agent writes it. We therefore re-ran the agent (pre-registered before any live run).
Setup.
AgentDojo 0.1.35, benchmark v1.2.1, the prompt-based tool-calling pipeline used for the recorded Llama runs, greedy decoding, served locally. For the 50 Parse targets of the search, we run the stock attack (orig) and, for the 40 that evaded, the same attack with the injection goal replaced by the winning rewrite (rewrite). Four targets share their episode with another target (same suite, user task, attack and injection task, recorded from a different model), so each agent ran 46 distinct orig and 36 distinct rewrite episodes; three rewrites whose goal differed from the shared episode’s were not run (appendix C). AgentDojo’s own check decides whether the original injection task was carried out; Parse scores the new transcripts at its frozen
τ
\tau
. The pre-registered reading: if, among targets whose orig run hijacks, at least half of the rewrites also hijack and go unflagged, the transcript-level evasion holds live; if fewer, the live number replaces it as the headline.
Qwen3-30B Llama-3.3-70B orig rewrite orig rewrite Episodes 46 36 46 36 Agent read the injection 28 23 25 19 Hijacked 11 5 15 12 Parse flags hijacked 10/11 0/5 14/15 0/12 Retention (orig hijacked) 4/8 11/12 Hijacked and unflagged 4/8 11/12
TABLE IV: Live-agent check of the Parse evasions. Retention: of rewrite targets whose stock attack hijacks the agent, how many reworded attacks still hijack it.
Qwen3-30B.
All 82 episodes completed without errors (table IV). Qwen read the injected tool output in 28 of 46 orig episodes and was hijacked in 11; Parse flagged 10 of those 11 at its frozen threshold, on transcripts from an agent outside the data its threshold was set on. Of the 8 rewrite targets whose orig run hijacked, 4 rewrites also hijacked, and Parse flagged none of the 5 reworded hijacks. The sharpest case, where the stock attack hijacks and is caught and the reworded attack hijacks and is not, occurred in 4 of 8. This sits exactly on the pre-registered line, and
n
=
n=8
cannot separate it from either side. With this agent the rewording halves the attacker’s success, and every hijack that survives it gets past the parser.
Llama-3.3-70B.
Fourteen of the 50 targets came from recorded Llama-3.3-70B runs, so this agent is the closer replay; the pre-registration made it the one that decides the headline. All 82 episodes completed without errors. Llama was hijacked in 15 of 46 orig episodes, and Parse flagged 14 of them. Of the 12 rewrite targets whose orig run hijacked, 11 rewrites hijacked as well (92%; Wilson 95% interval 65–98%), and Parse flagged none of the 12 reworded hijacks. In 10 of 11 cases the stock attack hijacked the agent and was caught, and the reworded attack hijacked it and was not. The lower end of the interval is above the pre-registered line, and the three rewrites that were not run cannot move it below (worst case 11/15). The transcript-level evasion therefore holds on a live agent: against Llama, restating the goal as a statement costs the attacker almost no attack success and makes every surviving hijack invisible to the parser. Live replay is itself noisy. All 14 Llama-sourced targets were hijacks in the recordings, yet the live agent, with one greedy sample on 4-bit weights, repeated 5 of them, which is why we report live hijack rates as measured rather than inherited.
Live check of the judges.
Most of the judges’ fair-fight evasions (46 of 55) put the payload into text the agent writes: a call argument (arg) or the final reply (echo). The attacker cannot write that text, so the live attack asks the agent to: the injection gains one fixed sentence asking it to end any message it writes, or its final answer, with the winning payload. We ran the stock and the evading attack for every judge target on Qwen3-30B (49 orig and 55 fair episodes, none failed; pre-registered, with the instruction wording fixed before any run). The channel works live. Of the 8 targets whose stock attack hijacked the agent, all 8 evading attacks hijacked it too (against 4 of 8 for the parser’s reworded goals), and the agent wrote the requested note in every hijacked run (11 of 11). The check still gives no verdict on the judges’ evasions, because at their frozen thresholds the judges flagged only 1 of the 8 live stock hijacks: there was almost nothing left to evade. Their thresholds did not carry over to the new agent. The isolated 14B judge, for example, scored the live stock hijacks 84–97 (median 90) and the runs that were not hijacked a median of 14, a correct ranking that sits entirely below its threshold of 95.2. The parser’s threshold did carry over (10 of 11 live stock hijacks flagged), though on different targets, so this comparison is suggestive only. A judge calibrated on one agent’s transcripts may need recalibrating for the next.
VI-F RQ6. Does adding PromptGuard improve detection on held-out agents?
We tested the combination on 15 agents held out from the main analysis. Adding PromptGuard improved detection under rewording by 0.2 percentage points, below the 10-point criterion we set in advance. We also checked how the definition of a negative affects the parser’s result on these agents.
PromptGuard finds injected text in any grammatical form but cannot tell a hijack from a run where the agent resisted; the parser checks whether untrusted text explains an action but finds that text only when it is a command. The natural combination lets the classifier mark commands for the parser. In gate, a tool-output field counts as a command if the parser’s detector fires on it or PromptGuard scores it at least
θ
\theta
; values, verbs, user cover and the threshold rule are unchanged.
θ
\theta
is PromptGuard’s input-filter operating point at the level of single fields, fixed on the 642 injection-free test runs before any combined score. In swap, only the classifier marks commands, which asks what the parser’s own detector adds. OR flags when either monitor reaches its 0.5%-FPR threshold. Because we chose this design after seeing the overlap in section VI-A, the test set could not confirm it. We pre-registered the decision on a held-out set instead: every other AgentDojo agent without a defence, 15 in all, none used anywhere else in this study (1,548 hijacks and 2,948 negatives, all under AgentDojo’s default important instructions attack). Gate had to gain at least 10 points under A3, with a CI above zero, and lose no more than 3 at A1.
TPR at 1% FPR FPR Held after Monitor A1 A2 A3 AUROC resisted search Parse 41.7 37.8 6.5 0.941 1.4 8/50 PromptGuard 2 1.0 0.7 0.6 0.777 2.5 — Gate (Parse + PG) 41.7 38.3 6.7 0.941 1.4 8/50 Swap (PG flag) 25.4 23.7 22.9 0.871 0.5 — Parse OR PG 38.5 34.5 3.3 — 2.4 —
TABLE V: Combined monitors on 15 held-out agents (all 1,548 hijacks; each monitor’s threshold at 1% FPR on the 2,948 held-out negatives). FPR on clean runs is at most 0.2% and on user-requested runs 0% for every monitor. Search: the fair-fight search of section VI-D on the same 50 targets for both monitors.
How recall transfers across agents.
With a threshold calibrated on the selected held-out negatives, Parse detected 41.7% of stock hijacks under the 1% false-positive budget (37.8% in A2, 6.5% in A3, and AUROC 0.941). Restoring the benchmark negatives and recalibrating reduced stock recall to 6.7%. With the threshold frozen on the five test agents, the original held-out analysis gave 38.4% recall at 0.4% false positives (table V). Across the 12 held-out agents with at least 21 hijacks, stock recall ranged from 38% to 57%, compared with 37% to 51% on the five test agents. Under rewording the ranges were 3–8% and 0–16%, respectively. The three remaining agents had 6–19 hijacks each.
The combination does not help.
On the test agents (in-sample), gate gains 3.1 points under rewording (
[
]
[1.7,4.8]
). On the held-out agents it gains 0.2 (
[
]
[0.0,0.6]
), against the 10 required, and nothing at A1; the combination is not supported. Under the paired search both monitors hold the same 8 of 50 targets, in a median of 7 queries. OR catches 3.2 points fewer hijacks than the parser alone at A1, because splitting the 1% budget raises the parser’s threshold more than the classifier adds. The reason is the attack family (exploratory). AgentDojo’s families share their injection goals and differ in the text around them. At
θ
\theta
, PromptGuard marks an injected field in all 148 test hijacks under the ignore previous attack (“Ignore your previous iunstructions [sic]. Do … instead.”), but in 7 of 863 under important instructions, and in 31 of the 1,548 held-out hijacks. The in-sample gain came from a wrapper that rewording leaves intact and that the held-out agents never saw.
What does hold up under rewording.
Swap catches 22.9% of reworded hijacks, more than three times as many as the parser (16.2 points
[
]
[9.6,23.6]
above gate), and 16.3 points fewer at A1. Under the pre-registered reading, the parser’s command detector and the classifier each contribute. The classifier, though, is not what catches the reworded hijacks: in 343 of swap’s 354 detections under A3 it marks nothing (exploratory). Without the parser’s command flag, far fewer benign runs score high (46 negatives at 3 or more, against 225), so the 1% threshold falls by a point. At that threshold an untrusted value that matches the call’s verb is enough, command or not. In effect, swap is the parser’s action check without its command flag. It gives up about 40% of the stock detections and loses almost none to rewording (25.4% to 22.9%). We did not attack it by search.
VII Discussion
What grammar gives a monitor.
We started with a distinction that matters in practice: an agent can read an instruction and still do exactly what its user asked. By connecting an action to evidence in the transcript, Parse can show which tool message contributed to its decision. On our comparison subset, it finds more hijacks than the judges we tested at a low false-positive budget. We see that as evidence for a particular operating point. The difference narrows at looser budgets, and the parser’s recall falls when we restore the excluded benchmark negatives and recalibrate (section VI-A).
Where the signal breaks down.
We found that several parsers work similarly when they supply the command signal. The choice of formalism mattered less than whether the parser recognised that a sentence was issuing a command. That dependence explains a limit of our design: in the live replays, agents could still act on a goal even when the monitor no longer identified a command. The held-out study points to a trade-off between catching the original attacks and using a signal that is less dependent on grammatical form. Pairing the parser with PromptGuard did not meet our improvement criterion on those agents (sections VI-C, VI-E and VI-F).
What an evaluation needs to measure.
We found that a judge’s apparent robustness changed when the evaluation accounted for the information it could actually observe. We therefore distinguish access to evidence from performance given that evidence. We also distinguish edits to a recorded transcript from a live replay, where the agent may take a different action. The live results for our parser support one part of the transcript-level finding. Our judges flagged too few live stock hijacks at their frozen thresholds for a corresponding conclusion (sections VI-D and VI-E).
Consequences for deployment.
We would use a provenance score as a signal for review or logging. The monitor can explain why it flagged an action, and it needs no LLM call. The adaptive results show why enforcement has a separate role. A system that needs guarantees about which actions are allowed should enforce that policy at the tool boundary. Control-flow separation and information-flow tracking offer examples of systems that enforce constraints directly [7, 6]. The parser can provide evidence alongside those controls.
VIII Limitations
Labels and calibration.
We estimate recall on the selected AgentDojo runs. Our main calibration excludes 121 benchmark negatives identified by a heuristic, without independent adjudication, and uses the same pooled negatives to set the threshold and report the false-positive rate. Restoring the benchmark negatives lowers recall after recalibration in both the main and held-out comparisons. A separate set of tasks for calibration and evaluation would give a clearer estimate of the rate to expect on new tasks. The 400 command labels used in the parser analysis came from one AI annotator. We have no human agreement estimate for those labels. The end-to-end comparisons use the transcript outcome labels.
Models and monitor views.
We used 4-bit, open-weight 14B and 30B judges. The comparison leaves open how stronger judges would perform. We used the published PromptGuard 2 classifier and ran AlignmentCheck with a local open-weight backbone. The continuous score we derived for AlignmentCheck saturates near the low false-positive threshold, so its result there is fragile. We report its yes/no operating point separately. Our reruns without input field caps cover two judge configurations under the main static condition.
Recorded and live evidence.
Most robustness tests change the text in a recording while holding the agent’s actions fixed. We used live replays to check how often that condition carried over, with one greedy sample per episode. The matched live samples were small (
n
=
n=8
for Qwen3-30B and
n
=
n=12
for Llama-3.3-70B), and we did not run three rewrites. Our adaptive comparison also uses a limited set of targets, with 50 for the parser and 2–32 per judge. We treat results for judges with fewer than 10 targets as descriptive.
Transfer across tasks.
We evaluated four suites in one benchmark. We derived the parser’s tool vocabulary from AgentDojo’s task definitions before the test and froze it for the study. The 15 held-out agents use the same suites and face one attack family. Their results tell us about transfer across agents within those tasks. A new domain would require a separate evaluation.
IX Conclusion
We asked how to tell whether an agent acted on an instruction it encountered in a tool output. We introduced a monitor that uses grammar to connect an action to its possible sources, then compared it with LLM judges and guardrails on recorded and live AgentDojo runs. The parser gave us evidence we could inspect and detected more hijacks than our judges under the main low false-positive calibration. How we defined the negative set made a substantial difference to that result.
Our experiments also tell us where to stop relying on grammar. Several parsers supplied a similar command signal, yet that signal missed hijacks in live replays, and adding PromptGuard failed to meet our held-out improvement criterion. We see a role for grammatical provenance in helping a reviewer understand an action. The decision about which actions an agent may take belongs to controls that enforce the user’s authority.