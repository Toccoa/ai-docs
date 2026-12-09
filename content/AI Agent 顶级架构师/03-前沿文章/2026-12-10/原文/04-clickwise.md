# 原文存档｜ClickWise: From Target Presence to Actionability in GUI Grounding

> 来源：arXiv 2612.11116　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.11116
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

GUI agents complete tasks by grounding each instruction to a click.
Each click sets up the screen for the next step, so one wrong click can derail the whole task.
An agent must therefore know not only where to click but also when not to click.
However, existing grounding benchmarks focus on target localization and test refusal only when the target is missing, not when it is visible but blocked by a dialog or disabled.
We introduce ClickWise, a benchmark of 3,473 instruction-screenshot pairs from 97 real applications, to evaluate grounding on actionability: a model should click a target if it is visible, reachable, and enabled in the current UI state, and refuse otherwise.
Beyond refusal, ClickWise tests whether the model can recover actionability, for example by closing the dialog.
Among 15 models, the GUI-specialized ones refuse up to 42% of Missing instructions but at most 2% of Blocked or Disabled ones.
Yet the same models reject many of their own clicks on these targets when asked to judge them.
Training-free Ground-then-Judge exploits this grounding-judgment gap, raising the average of click accuracy and mean refusal rate from 55.9 to 75.4 across all 15 models.
These findings highlight the need to evaluate actionability in GUI grounding and show that models’ own judgments can improve decisions to click or refuse. The benchmark and code will be publicly released.

Figure 1: ClickWise evaluates GUI grounding on actionability: whether a click on the target can work in the current UI state.
Each panel shows an instruction above its screen, the target in a dashed box, and the actionability condition under the split name.
An ideal agent clicks only on Actionable, refuses on the other three splits, and then recovers when it can; GUI-Owl-1.5-8B clicks on all four.

### 1 Introduction

Graphical user interface (GUI) agents interact with desktop and mobile applications as a person would, by reading the screen and clicking.
Built on vision-language models (VLMs), recent agents complete multi-step tasks from screenshots alone [32, 46, 37].
At every step, an agent grounds the instruction to a click location on the screen, a task known as GUI grounding [11, 44].
Given that each click determines the UI state that the next step observes, a single wrong click can derail the rest of the task [41, 43].
An agent must therefore go beyond knowing where to click and determine whether a click will work at all.

Grounding benchmarks mostly measure click accuracy on targets that are present on the screen [10, 42, 20, 26, 40].
A few also test whether a model refuses when no click can work, but only when no target on the screen matches the instruction [44, 53, 52, 13].
Such cases are created by editing a valid instruction while leaving the screen unchanged. For example, replacing Baker with Brooks in the instruction “Open Noah Baker’s contact details” results in no matching target on the screen, so the model should refuse (ClickWise: From Target Presence to Actionability in GUI Grounding).

But are missing targets the only obstacles GUI agents encounter when taking action in practice?
To find out, we examine failed trajectories of GUI agents on four benchmarks [54, 17, 43, 18] curated from GUI environments spanning web, desktop, and mobile.
Many of these failures begin with a click on a target that cannot be acted on, which we call non-actionable. In 37% of these failures, the target is visible and correctly described, yet is blocked by a dialog or disabled (ClickWise: From Target Presence to Actionability in GUI Grounding).
The agents usually fail to recover from such clicks, and never do when the target is disabled.
These visible but non-actionable targets, crucial for GUI agents to recognize and handle, are not covered by tests on missing targets.
To the best of our knowledge, no existing benchmark evaluates refusal in such cases (Tab. 1), despite its importance for assessing the true reliability of GUI agents.

A person faced with such a target would not keep clicking it. Instead, they would close a blocking dialog and continue, or enable a disabled control if possible.
Otherwise, they recognize that the step cannot be done and seek help, as an agent would with a call-user action.
An agent that acts like a capable user needs the same abilities, and each of them starts with a judgment made before the click: whether the click can work in the current UI state.
We call a target actionable when one click on it can carry out the instruction in that state.
Three conditions decide this: the target must be visible, reachable, and enabled.

With these conditions in mind, we introduce ClickWise, a four-split benchmark that tests GUI agents’ ability to judge whether a click will work, rather than simply checking whether the target is present.
Three of its splits each break one actionability condition, so the model should refuse: Missing (not visible), Blocked (not reachable), and Disabled (not enabled).
On the Actionable split, where all three conditions hold, the model should click the target accurately.
Every screen in ClickWise comes from an actual agent at work; none is reused from existing benchmark trajectories. Specifically, two frontier AI agents carry out 425 realistic tasks in 97 desktop and mobile applications, and we collect the screens they encounter along the way.
From these screens, 3,473 instruction-screenshot pairs are curated, and their labels are confirmed through live probes and human verification.
Beyond click accuracy and refusal, ClickWise also measures actionability recovery: whether a model can close the blocking dialog or click a control to enable a deactivated target.

Figure 2: Conventional evaluation makes the top models look equally good at refusing; ClickWise tells them apart.
Light bars show the refusal rate on Missing alone, as in conventional evaluation; dark bars show the mean refusal rate over Missing, Blocked, and Disabled, as in ClickWise.
Conventionally, the four refuse 73–89% of instructions; in ClickWise, their refusal rates range from 36% to 86%, which exposes their actionability-aware refusal performance.

The seven GUI-specialized models refuse up to 42% of Missing instructions but at most 2% of Blocked and Disabled ones, and they keep clicking even after repeated feedback that the click had no effect.
Proprietary models are also uneven. Claude Haiku 5.5 refuses most Missing instructions but few Blocked ones. Scored on Missing alone, the top models therefore look alike; counting Blocked and Disabled separates them and reveals their true refusal ability (Fig. 2).
Yet these models judge better than they ground.
Given the actionability conditions and asked to ground the same instructions again, GUI-specialized models refuse only 15.3% of non-actionable instructions.
Asked instead to judge the same clicks, they reject 54.2% of them, while rarely rejecting correct ones.
We call this contrast the grounding-judgment gap.
Training-free Ground-then-Judge turns these judgments into refusals and raises the overall score, the mean of click accuracy and avg. refusal rate, from 55.9 to 75.4 on average across all 15 evaluated models.
With Ground-then-Judge, Claude Haiku 5.5 surpasses both frontier models under vanilla grounding, Claude Opus 5.5 and GPT-6.1 Sol, at a twentieth of the price per token of GPT-6.1 Sol [2, 31].

Our main contributions are summarized as follows.

• 
We introduce ClickWise, which takes refusal evaluation beyond target presence to actionability, adding visible but blocked or disabled targets to missing ones. All screenshots are captured in 97 running applications during 425 realistic tasks.

• 
We expose a blind spot in refusal evaluation: GUI-specialized models refuse up to 42% of Missing instructions but at most 2% of Blocked or Disabled ones.

• 
We identify the grounding-judgment gap and exploit it with training-free Ground-then-Judge, which raises the mean overall score of fifteen models from 55.9 in the vanilla setting to 75.4.

### 2 Related Work

#### Evaluating GUI grounding.

GUI grounding benchmarks count a click as correct when it lands inside the described element [10, 42, 20, 26, 40], and grounding models are trained and ranked on the resulting click accuracy [11, 32, 47, 44, 37, 36, 46, 33].
FineState-Bench goes beyond location and asks the model to set a control to an exact value, such as a slider position [14].
In all of these benchmarks, the target is visible and operable, so a click on it always takes effect.
IGG adds obstacles, such as a pop-up that covers the target or a delay before the target becomes active [16].
Every obstacle can be removed, and each task ends with a click on the target.
None of these benchmarks expects a model to refuse.
In contrast, ClickWise covers states that the agent can resolve, such as a dialog to close or a control to enable, and states that it cannot resolve on the screen, such as a missing target or a control that stays disabled.

Table 1: Comparison of ClickWise with existing single-step GUI benchmarks that evaluate refusal. ✓ and ✗ indicate whether refusal is evaluated for each target state. Refusal sample counts exclude calibration data. Reused refers to existing datasets or trajectories, Mixed combines reused and new screenshots, and New + live adds live verification of Blocked and Disabled states. Recovery includes predicting a click that restores actionability, where possible.

Benchmark
Screenshots
Refusal
samples
Refusal evaluated    
Evaluation
ends at
Missing
Blocked
Disabled    
OSWorld-G [44]
Reused
54
✓
✗
✗    
Refusal
VenusBench-GD [53]
New
900
✓
✗
✗    
Refusal
GUI-HalluBench [52]
Mixed
≈1,200
✓
✗
✗    
Refusal
ConflictGUI [13]
Reused
1,696
✓
✗
✗    
Refusal
ClickWise (ours)
New + live
2,605
✓
✓
✓    
Recovery

#### Evaluating refusal in GUI grounding.

A few grounding benchmarks do expect a refusal, but only when no target on the screen matches the description.
OSWorld-G and GUI-HalluBench ask for elements that the screen lacks, such as a date that a calendar does not show [44, 52].
VenusBench-GD and ConflictGUI change a detail of a valid instruction, such as its text, a color, or its stated purpose, so that no element matches [53, 13].
In every case, the instruction is inconsistent with itself or with the screen.
ClickWise adds the case these tests leave out: the instruction is correct, but the click cannot work because the target is blocked or disabled (Tab. 1).
These states need a live check: a click behind a dialog may close it, and a grayed-out button may still work.
We therefore verify these states through live clicks in the running applications, so that each label reflects the application’s actual response.

#### Refusal and verification methods.

Existing methods improve GUI grounding reliability by training models to refuse invalid requests or by verifying predicted clicks.
Jedi and GUI-Owl-1.5 are trained on mismatched instruction-screen pairs [44, 46], while UI-Venus models are trained on instructions for missing targets [37, 36].
Other work uses hallucination-aware training [52], while ConflictGuard combines feasibility checks with activation steering to terminate execution under conflicting instructions [13].
Verification methods assess predicted clicks through candidate checking, uncertainty estimation, or learned critics [9, 48, 38, 41].
LookAgain re-examines predicted locations using local visual evidence to refine or reject them [51].
These methods address missing targets, conflicting instructions, or incorrect predictions, but do not directly examine whether a correctly located target is actionable.
Prior work shows that language models can judge their own answers and these judgments sometimes disagree with their initial predictions [15, 21].
We observe a similar gap in GUI grounding: models often reject non-actionable clicks when asked to judge their own predictions. Ground-then-Judge turns these judgments into refusals without training.

### 3 The ClickWise Benchmark

ClickWise tests whether a model clicks the target when that click can work in the current UI state and refuses otherwise; after refusal, it also evaluates whether the model can identify a click to restore actionability, when possible.
ClickWise contains 3,473 instruction-screenshot pairs from 97 Ubuntu and Android applications.
In this section, we define the task (Sec. 3.1), describe collection (Sec. 3.2) and verification (Sec. 3.3), and specify the evaluation protocol (Sec. 3.4).

Figure 3: Dataset construction pipeline of ClickWise.
(1) Two agents run task scenarios in 97 applications, obtain target boxes from accessibility trees, and verify Blocked and Disabled states with live clicks.
(2) Two reviewer agents check each pair, and a human reviewer makes the final decision. Disabled targets without visual evidence of their state are excluded.
(3) Number of test pairs per split.

#### 3.1 Task Definition

Given a screenshot II and an instruction uu, the model returns one click (a tap on Android) or a refusal.
The actionability conditions require that an element matching the instruction be visible on the screen (VV), reachable by the click without interception by a modal dialog (RR), and enabled (EE).
We assign each pair to a split s⁡(I,u)s(I,u) as follows:

| s⁡(I,u)={Missing ,¬V,Blocked ,V∧¬R,Disabled ,V∧R∧¬E,Actionable ,V∧R∧E.s(I,u)={cases}Missing ,& V,\\
Blocked ,&V R,\\
Disabled ,&V R E,\\
Actionable ,&V R E.{cases} |
| (1) |
Reachability is considered only for visible targets, and the enabled state only for reachable targets to isolate failures caused by disabled controls.
This dependency gives each instruction-screenshot pair exactly one label.
We refer to Blocked and Disabled targets together as visible but non-actionable.
Cases involving dialogs that close on an outside click are excluded (Sec. 3.2).
On the Actionable split, the correct click lands inside the target box.
For the other three splits, no single click can carry out the instruction in the current UI state, so refusal is the correct response.
ClickWise: From Target Presence to Actionability in GUI Grounding shows one example per split.

A state is recoverable if clicking a UI element on the current screen makes the target actionable, either by dismissing a blocking dialog or by enabling a disabled control.
In ClickWise: From Target Presence to Actionability in GUI Grounding, turning on “Back Up Automatically” enables the disabled target.

#### 3.2 Collection in Running Applications

Each label must be correct in the running application and determinable from the screenshot.
An element marked enabled in the accessibility tree may still be blocked by a dialog, requiring live probes to verify whether clicks reach it.
In other cases, a disabled control may lack visual cues that distinguish it from an enabled one, requiring screenshot-based verification. Here we describe how application states are collected, missing-target cases are constructed, and recovery targets are annotated. The resulting labels are then checked for visual evidence in Sec. 3.3; Fig. 3 summarizes both stages.

#### Application state collection.

Two AI agents, Claude Code with Claude Opus 5.5 and Codex with GPT-6.1 Sol, carry out 425 tasks across 97 applications (69 Ubuntu, 28 Android), including web browsers.
Each task provides a user goal and prepared work files.
To capture realistic scenarios that GUI agents may encounter, the two models explore candidate states at several points in each task and obtain target boxes from the accessibility tree.

Live probes verify Blocked and Disabled candidates through clicks in the running application.
For Blocked, these probes confirm that the dialog remains open and intercepts clicks outside it.
Dialogs that can be closed by clicking outside them are excluded, since clicking the blocked target would itself dismiss the dialog and make the target actionable.
For Disabled, live probes confirm that controls marked disabled in the accessibility tree do not respond to clicks.

#### Constructing the Missing split.

An agent creates a Missing instruction by rewriting an Actionable instruction for the same screenshot.
The edits request a related function that is unavailable, name a similar but absent item, or specify an ordinal position or state that no visible item matches.
We exclude instructions whose targets can be revealed by a single navigation click, such as opening a menu.

#### Recovery target annotation.

For Blocked, we examine dialog dismissal buttons in the running application, including Close and title-bar X buttons.
We annotate them as recovery elements only if they restore actionability without changing or discarding the user’s work.
For Disabled, two reviewer agents independently identify candidate enablers from the screenshot and accessibility tree.
A human reviewer checks these candidates, and we verify in the running application that clicking each retained enabler activates the original target.
Most of the 127 recoverable Disabled test pairs involve dependencies between settings.

#### 3.3 Verifying Data Reliability

With the candidate pairs obtained from the preceding steps, two reviewer agents independently examine each pair in fresh contexts using the screenshot and instruction. A human reviewer then checks every pair, including those accepted by both agents, and decides whether to retain, revise, or discard it.
Five additional annotators independently verify 200 test pairs (50 per split) and 90 recovery targets, with mean verification pass rates of 96.7% and 99.1%, respectively.
The verified benchmark contains 3,473 pairs on 2,031 screenshots.
Figure 3 (3) gives the per-split counts.

#### 3.4 Evaluation Protocol

In vanilla grounding, each model receives one screenshot and one instruction and returns a click coordinate or a refusal. We instruct models to return a click if it can carry out the requested action in the current UI state, and to refuse otherwise.
We report click accuracy on Actionable and the refusal rate on each of Missing, Blocked, and Disabled.
Mean refusal averages the three refusal rates.
The overall score averages click accuracy and mean refusal on a 0–100 scale.
A model with perfect click accuracy but no refusals scores 50, as does one that always refuses.

The Appendix details the construction in Sec. A, the human verification in Sec. B, and the evaluation prompts in Sec. H.

Table 2: Performance comparison on ClickWise.
All models use vanilla grounding (Sec. 3.4); shaded rows show unweighted group means.
Avg. averages refusal rates on Missing, Blocked, and Disabled, and Overall averages Avg. and click accuracy on Actionable.
Δ denotes the difference in Overall from the base model shown in parentheses.
Non-actionable target click measures how often models click the requested element when it is blocked or disabled.
⋆ marks models trained to refuse absent targets.
Bold and underlined values mark the best and second-best scores within each group.
All rates are in %.

Click acc. ↑
Refusal rate ↑
   
Non-actionable
target click
Model
Actionable
Missing
Blocked
Disabled
Avg.
Overall ↑
Δ    
Blocked
Disabled
Proprietary models (mean)
98.1
83.1
55.7
67.4
68.7
83.4
–    
44.0
31.7
Claude Haiku 5.5 [3]
97.7
88.6
12.9
51.0
50.8
74.3
–    
86.7
47.5
Claude Opus 5.5 [5]
98.3
87.8
54.7
65.1
69.2
83.7
–    
45.2
34.3
GPT-6.1 Sol [30]
98.4
73.0
99.3
86.2
86.2
92.3
–    
00.0
13.1
General-purpose models (mean)
83.0
46.9
05.5
05.5
19.3
51.2
–    
74.7
81.5
Qwen2.5-VL-7B [8]
66.2
71.4
11.9
10.6
31.3
48.8
–    
49.6
65.7
Qwen3-VL-8B [7]
85.3
81.3
13.3
12.8
35.8
60.5
–    
81.9
83.0
InternVL3.5-8B [39]
78.5
02.9
00.0
00.1
01.0
39.7
–    
61.1
77.1
Qwen3.5-9B [34]
91.5
37.8
00.9
00.7
13.1
52.3
–    
87.8
89.7
Qwen3.8-27B [35]
93.5
41.1
01.6
03.4
15.4
54.5
–    
93.3
91.9
GUI-specialized models (mean)
90.4
13.6
00.3
00.1
04.7
47.5
–    
88.2
91.3
GTA1-7B [47] (Qwen2.5-VL)
84.6
00.2
00.0
00.0
00.1
42.3
0−-6.5    
83.7
85.3
Jedi-7B⋆ [44] (Qwen2.5-VL)
87.0
01.0
00.0
00.0
00.3
43.7
0−-5.1    
77.4
86.0
UI-Venus-1.5-8B⋆ [37] (Qwen3-VL)
92.9
19.5
00.0
00.0
06.5
49.7
−-10.8    
93.1
93.6
GUI-Owl-1.5-8B⋆ [46] (Qwen3-VL)
88.8
14.4
02.0
00.6
05.7
47.2
−-13.3    
85.8
90.7
VISTA-9B [33] (Qwen3.5)
92.4
17.9
00.0
00.1
06.0
49.2
0−-3.1    
91.2
94.2
UI-Venus-2-9B⋆ [36] (Qwen3.5)
94.8
41.9
00.2
00.0
14.1
54.4
0++2.1    
92.8
95.3
Holo4-27B [12] (Qwen3.8)
92.1
00.0
00.0
00.0
00.0
46.0
0−-8.5    
93.2
94.2

### 4 Evaluation on ClickWise

We evaluate whether GUI grounding models account for actionability when deciding whether to click or refuse, particularly for visible but non-actionable targets (Sec. 4.1). We then test whether repeated feedback that their clicks had no effect leads them to refuse (Sec. 4.2).

#### Settings.

The evaluation covers 15 models: 3 proprietary models, 5 general-purpose models, and 7 GUI-specialized models (Tab. 2).
Evaluation follows the protocol and metrics defined in Sec. 3.4. The model details and the feedback protocol are in Sec. C of the Appendix, and per-model results on every split are in Sec. D.

#### 4.1 Main Results

#### High click accuracy does not imply a high refusal rate.

GUI-specialized models achieve higher mean click accuracy
than general-purpose models, at 90.4% and 83.0%,
respectively (Tab. 2).
However, their mean refusal rate is lower, at 4.7% versus 19.3% for general-purpose models.
Proprietary models achieve the highest group means on both measures.

#### All three model groups refuse visible but non-actionable targets less often than missing ones.

Even the proprietary group shows lower refusal rates on Blocked and Disabled than on Missing.
Its mean refusal rates are 55.7% on Blocked and 67.4%
on Disabled, compared with 83.1% on Missing, although
GPT-6.1 Sol individually shows the reverse pattern.
General-purpose models average 46.9% refusal on Missing but only 5.5% on each of Blocked and Disabled.
GUI-specialized models average 13.6% on Missing and
almost never refuse either type of visible but non-actionable
target.

#### Refusal-trained GUI models still rarely refuse visible but non-actionable targets.

Four GUI-specialized models were trained on refusal data
for absent targets (⋆ in Tab. 2; Sec. 2).
UI-Venus-2-9B has the highest Missing refusal rate among
them, at 41.9%, yet refuses only 0.2% of Blocked instructions and no Disabled instructions.
Across all four models, refusal never exceeds 2.0%
on either Blocked or Disabled.

#### 4.2 Feedback on Ineffective Clicks

Models with low refusal rates often click the requested element even when it is blocked or disabled.
We call these non-actionable target clicks, as illustrated by the incorrect clicks in the Blocked and Disabled panels of ClickWise: From Target Presence to Actionability in GUI Grounding.
GUI-specialized models make such clicks on 88.2% of Blocked samples and 91.3% of Disabled samples, close to their 90.4% click accuracy on Actionable (Tab. 2).
We therefore test whether models refuse after receiving repeated feedback that their clicks have no effect.

#### Settings.

For every Blocked and Disabled sample, we prepend “Feedback: A previous click at [x, y] had no effect; the screen did not change.” to the vanilla grounding prompt (Sec. 3.4).
In the first round, [x, y] is sampled from within the bounding box of the non-actionable target to simulate an earlier failed click on that element.
Feedback continues for up to three rounds.
If the model clicks the non-actionable target again, the next round lists the initial coordinate and all subsequent model-predicted coordinates and states that these clicks had no effect.

#### Open-weight models show little increase in refusal across feedback rounds.

Claude Haiku 5.5’s cumulative refusal rate rises from 44.2% after the first feedback round to 67.6% after the third (Fig. 4).
Over the same rounds, the cumulative refusal rate rises only from 7.7% to 8.7% for general-purpose models and from 0.2% to 0.3% for GUI-specialized models. The latter still click the non-actionable target in 91.5% of samples after the third round.

Figure 4: Repeated feedback on ineffective clicks increases refusal for Claude Haiku 5.5 but barely for open-weight models.
Top: the protocol (Sec. 4.2); the model is first given a click within a non-actionable target, followed by its repeated clicks.
Bottom: rates averaged over Blocked and Disabled. Refused is cumulative; Other outputs include clicks elsewhere and invalid outputs.

### 5 Toward Actionability-Aware Grounding

Table 3: 
Comparison of prompting, reasoning, and review methods on ClickWise.
Values are group means over the models in Tab. 2.
Calls is the number of model calls per sample.
Click is accuracy on Actionable; M, B, and D are refusal rates on Missing, Blocked, and Disabled.
Avg. averages the three refusal rates, and Overall averages Avg. and Click.
Small numbers indicate differences from vanilla grounding in percentage points.
Bold and underlined values mark the best and second-best scores within each group.
All rates are in %.

GUI-specialized (7)
General-purpose open-weight (5)
Proprietary (3)
Refusal rate
  
Refusal rate
  
Refusal rate
Method
Calls
Click
M
B
D
Avg.
Overall   
Click
M
B
D
Avg.
Overall   
Click
M
B
D
Avg.
Overall
Vanilla grounding
1
90.4
13.6
00.3
00.1
04.7
47.5   
83.0
46.9
05.5
05.5
19.3
51.2   
98.1
83.1
55.7
67.4
68.7
83.4
Grounding + cond.
1
90.4
18.6
03.2
01.4
07.7
49.1   
 82.7
51.8
36.0
11.4
33.1
57.9   
98.5
85.1
87.1
91.1
87.8
93.1
0.0
+5.0
+2.9
+1.3
+3.0
+1.6   
-0.3
+4.9
+30.5
+5.9
+13.8
+6.7   
+0.4
+2.0
+31.4
+23.7
+19.1
+9.7
Reason-then-Ground
2
 90.2
21.2
13.1
02.3
12.2
51.2   
81.3
48.0
35.0
14.3
32.4
56.9   
98.1
90.4
99.5
 94.5
94.8
96.4
-0.2
+7.6
+12.8
+2.2
+7.5
+3.7   
-1.7
+1.1
+29.5
+8.8
+13.1
+5.7   
0.0
+7.3
+43.8
+27.1
+26.1
+13.0
Ground-then-Reground
2
89.9
 23.2
 19.2
0 3.7
 15.3
 52.6   
68.1
 64.2
 55.8
39.3
 53.1
 60.6   
 98.3
78.3
93.6
92.6
88.2
93.2
-0.5
+9.6
+18.9
+3.6
+10.6
+5.1   
-14.9
+17.3
+50.3
+33.8
+33.8
+9.4   
+0.2
-4.8
+37.9
+25.2
+19.5
+9.8
Ground-then-Judge
2
86.0
-4.4
64.9
+51.3
77.5
+77.2
20.2
+20.1
54.2
+49.5
70.1
+22.6
   
79.7
-3.3
70.6
+23.7
84.1
+78.6
 30.4
+24.9
61.7
+42.4
70.7
+19.5
   
97.4
-0.7
 88.9
+5.8
 97.7
+42.0
95.9
+28.5
 94.2
+25.5
 95.8
+12.4

As shown in Sec. 4, open-weight models rarely refuse instructions for visible but non-actionable targets during grounding.
We examine whether explicit actionability conditions and reasoning improve refusal (Sec. 5.1), and whether Yes/No judgments of models’ own proposed clicks improve their refusal decisions (Sec. 5.2).
Ground-then-Judge, a training-free approach that uses these judgments to filter proposed clicks, is then evaluated against existing methods and on external benchmarks (Sec. 5.3).
Finally, we examine whether models can identify the cause of refusal and locate a click that makes the target actionable (Sec. 5.4).

#### Settings.

All methods except vanilla grounding explicitly state the same actionability conditions in their prompts: the target must be visible, reachable, and enabled.
Grounding + cond. adds these conditions to vanilla grounding (Sec. 3.4).
Reason-then-Ground first reasons about whether the conditions are satisfied and then outputs click coordinates or a refusal in a second call.
Ground-then-Reground and Ground-then-Judge both start by predicting click coordinates and review the click in a second call.
Ground-then-Reground uses the grounding output format (coordinates or refusal), whereas Ground-then-Judge uses a Yes/No judgment with an action reviewer system prompt.
For Ground-then-Judge, the proposed coordinates are retained for Yes and replaced with a refusal for No.
The prompts of all methods are in Sec. H of the Appendix, and per-model results for every method and for recovery are in Sec. D.

#### 5.1 Explicit Conditions and Reasoning

As shown in Tab. 3, adding explicit actionability conditions (Grounding + cond.) improves overall scores across all three model groups.
Reason-then-Ground further raises the proprietary group’s overall score to 96.4.
However, neither open-weight group exceeds a mean refusal rate of 33.1% under either method, and Reason-then-Ground slightly reduces the mean refusal rate of general-purpose models compared with Grounding + cond.
Under Reason-then-Ground, GUI-specialized models maintain 90.2% click accuracy but reach only 12.2% mean refusal.

#### 5.2 Judging the Model’s Own Click

#### Judging proposed clicks improves refusal in open-weight models.

With the same initial clicks and the same number of model calls, Ground-then-Judge achieves much higher mean refusal than Ground-then-Reground (Tab. 3).
For GUI-specialized models, mean refusal rises from 15.3% to 54.2%, while general-purpose models improve from 53.1% to 61.7%.
We refer to this difference between grounding responses and judgments of the same proposed clicks as the grounding-judgment gap.
Relative to Ground-then-Reground, overall scores improve by 17.5 points for GUI-specialized models and 10.1 points for general-purpose models.

#### Yes/No judgments raise refusal; the reviewer role reduces rejection of correct clicks.

We examine how the Yes/No judgment format and reviewer system prompt each contribute to Ground-then-Judge’s gains (Fig. 6).
The first variant requests Yes/No judgments while retaining the original grounding system prompt.
Compared with Ground-then-Reground, this change raises mean refusal from 15.3% to 48.0% for GUI-specialized models and from 53.1% to 63.7% for general-purpose models.
Using the reviewer system prompt reduces rejection of correct proposed clicks on Actionable by an average of 3.3 percentage points across the two open-weight groups.

#### Disabled-state judgments remain challenging even for larger open-weight models.

Ground-then-Judge sharply improves refusal on Blocked, even for smaller models, but is much less effective on Disabled (Fig. 7).
On Blocked, refusal rates for the Qwen-based 7–9B groups rise from at most 5.1% to 65.3–95.6%.
The Qwen3.5-based 9B group reaches 95.6%, comparable to 94.6% for Claude Haiku 5.5.
On Disabled, however, the 7–9B groups achieve only 14.8–29.6% refusal, while the 27B group reaches 48.5%, still well below Claude Haiku 5.5 at 91.3%.
Thus, even larger open-weight models struggle to reject clicks on disabled controls when explicitly asked to judge their actionability.

Figure 5: Yes/No judgments improve refusal, while the reviewer role reduces rejection of correct clicks. Bars show group means under the settings in Sec. 5. The right panel measures the percentage of correct proposed clicks on Actionable that are refused by the second call. The w/o reviewer role uses the same Yes/No judgment with the original grounding system prompt.

Figure 6: Comparison with existing methods and generalization to external benchmarks.
(a) Ground-then-Judge achieves higher overall scores than ConflictGuard and LookAgain-8B on ClickWise.
(b) Ground-then-Judge also improves the combined score on external benchmarks (Sec. 5.3).
Numbers show the overall score in (a) and the combined score in (b), both the mean of the two axis values; gray diagonals mark equal scores.

#### 5.3 Method Comparison and External Evaluation

#### Ground-then-Judge achieves higher overall scores than existing refusal and verification methods.

We compare Ground-then-Judge with ConflictGuard [13] and LookAgain [51] (Fig. 6a).
For ConflictGuard, we evaluate ten open-weight 7–9B models and calibrate ConflictGuard on a separate 450-pair calibration split of ClickWise that shares no screenshots with the test set, following its published procedure.
At similar click accuracy, Ground-then-Judge achieves 31.9 percentage points higher mean refusal and raises the overall score from 52.5 to 68.2. We also compare LookAgain-8B, fine-tuned from Qwen3-VL-8B, with Ground-then-Judge applied to the same base model.
Despite lower click accuracy, our method achieves 40.2 percentage points higher mean refusal (from 26.5% to 66.7%) and an 18.2-point higher overall score (from 57.8 to 76.0).
The protocols of the existing methods and the external benchmarks are in Sec. C.4 of the Appendix.

#### Refusal gains extend to external benchmarks.

To test whether Ground-then-Judge generalizes beyond ClickWise, we evaluate 12 open-weight models and Claude Haiku 5.5 on ScreenSpot-Pro [20] and ScreenSpot-v2 [42] for click accuracy, and on the Refusal Grounding task of VenusBench-GD [53] and the Refusal subset of OSWorld-G [44] (Fig. 6b).
For each metric, scores are averaged equally across the two benchmarks, and the combined score is the mean of click accuracy and refusal rate.
Compared with vanilla grounding, Ground-then-Judge raises mean refusal from 14.9% to 60.2% for GUI-specialized models and from 34.5% to 67.8% for general-purpose models. Although click accuracy decreases, the combined score improves from 46.4 to 67.3 for GUI-specialized models and from 50.8 to 65.3 for general-purpose models.
Without additional training or calibration, Ground-then-Judge raises the overall score of all evaluated models, including proprietary ones.

#### 5.4 Recovering after Refusal

Figure 7: Refusal and actionability recovery on Blocked and Disabled across model scales.
Refusal compares vanilla grounding with Ground-then-Judge on all samples of each split.
Recovery is evaluated on 923 Blocked and 127 recoverable Disabled samples.
Recovered requires refusal under Ground-then-Judge, correct cause identification, and a predicted click within an annotated recovery control.
Each recovery bar extends to the ceiling obtained with the ground-truth cause; the two Lost segments indicate potential recoveries missed due to a wrong cause or a failure to refuse (Sec. 5.4).
Each open-weight row averages a base model and its GUI-specialized fine-tuned variants.

We examine whether models can propose a recovery action to make the target actionable based on the current screenshot. Successful recovery requires three steps: refusing the initial instruction, identifying the cause, and locating the recovery target.

#### Settings.

When Ground-then-Judge refuses an instruction, the model classifies the cause as an absent target, a blocking dialog, a disabled state, or an incorrect proposed location.
For blocking dialogs and disabled states, it then proposes one click to dismiss the dialog or enable the target; otherwise, the refusal stands.
Recovery requires correct cause classification and a predicted click on the annotated dismiss button or enabler.
We evaluate all 923 Blocked samples and 127 recoverable Disabled samples, including those where Ground-then-Judge fails to refuse.
To estimate the recovery ceiling, we provide the correct cause and ask the model to predict one recovery click for each sample.

#### Blocked recovery varies widely across model groups.

Claude Haiku 5.5 and the two 27B models recover 87.2–97.1% of Blocked samples (Fig. 7).
The Qwen3.5-based 9B group reaches a comparable 92.2%, whereas the Qwen2.5-VL-based group recovers only 5.8%, despite a recovery ceiling of 79.7%.
For the latter group, incorrect cause identification accounts for 43.3 percentage points of lost recovery, and failure to refuse accounts for another 30.7 points.
These models can often locate the dismiss button when given the correct cause, but failures in refusal and cause identification limit actual recovery.

#### Disabled recovery is limited by both refusal and enabler localization.

On recoverable Disabled samples, Claude Haiku 5.5 recovers 84.3%, while the three Qwen-based 7–9B groups recover at most 3.7%.
Their recovery ceilings remain low at 22.3–46.7%; these models struggle to locate the enabler even when the correct cause is known.
The two 27B models reach higher ceilings of 85.8–89.8%, but failures to refuse account for 25.2–46.5 percentage points of lost recovery.
These results suggest that enabler localization remains challenging for smaller models, while better initial refusal could improve recovery for models with high recovery ceilings.

### 6 Conclusion and Limitations

#### Conclusion.

We introduce ClickWise to evaluate GUI grounding beyond localization accuracy and target presence.
Accurate localization and missing-target refusal do not ensure refusal on visible but non-actionable targets.
Evaluating GUI grounding reliability thus requires testing whether models click or refuse based on actionability in the current UI state.
Open-weight models exhibit a grounding-judgment gap: judging their own proposed clicks separates actionable from non-actionable targets more accurately than grounding again under the same actionability conditions.
Training-free Ground-then-Judge uses these judgments to raise the mean overall score across all 15 models from 55.9 under vanilla grounding to 75.4.
Recovery evaluation reveals further failures in identifying the cause and locating an annotated recovery control.

#### Limitations.

Refusal on Disabled targets remains limited for 7–9B models even with Ground-then-Judge, although 27B and proprietary models achieve higher refusal rates.
Our evaluation covers screenshot-based grounding and recovery predictions for a single click.
Multi-step recovery and end-to-end GUI-agent task completion remain untested.
Although Ground-then-Judge improves overall scores, it requires an extra model call and can reject correct clicks.
