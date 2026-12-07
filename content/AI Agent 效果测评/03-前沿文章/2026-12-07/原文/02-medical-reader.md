# 原文存档｜Is an AI Agent a Medical Reader? A Controlled Human-Agent Annotation Study for Medical Image Segmentation

> 来源：arXiv:2612.04626v1（cs.CV）　｜　日期：2026-12-02
> 原文链接：https://arxiv.org/abs/2612.04626
> 说明：本文件为原文存档（PDF 抽取的纯文本，止于 References 之前），供与中文译文对照。

---

General-purpose AI agents can now operate interactive
segmentation models: they inspect rendered views, place
prompts, and refine the segmentation. Whether an agent can
replace a human annotator remains unclear: agents have
only been scored against reference masks, on a few dozen
targets, without comparison to experts performing the same
task. We present YGGDRASIL, an open-source annotation
platform that registers AI agents alongside human annota-
tors, and use it for a controlled reader study: eight agents
and 4 expert annotators segment the same scans with the
same interactive model, guidelines, tools and instrumenta-
tion. The agents read 360 scans and 30 video clips, 947
targets in CT, cone-beam CT, MRI, and laparoscopic video.
Four findings follow. (i) The best agent, GPT-6.1 Sol, comes
closest to the human readers on the scans they annotated
from scratch (0.669 against 0.716 Dice; its agreement with
them is 89% of their agreement with each other), and on 4 of
12 structures it is as accurate as the readers and agrees with
them as closely as they agree with each other. (ii) Agents
differ mainly in finding structures: the first prompt an agent
places lands on the target for 37–78% of targets, and on
the targets every agent finds, the best three agents reach
0.87 Dice and the others 0.79–0.85. (iii) Agent confidence
predicts segmentation accuracy (Spearman’s ρ between con-
fidence and Dice up to 0.72); masks rated 4–5 of 5 are as
accurate as the readers’, and if humans redo only the re-
maining targets, the labels reach human accuracy with 30%
less human time. (iv) Agent labels are useful: correcting
them takes 0.63 of the time needed to annotate from scratch,
and on easy and medium structures a network trained on
them alone outperforms one trained on expert labels for a
quarter of the scans. A mask costs 0.18 dollars. We release
the platform at https://github.com/AImageLab-
zip/yggdrasil4.
t
t
t
Reference Human reader
Dice 0.71
Agent
Dice 0.70
Dental
(CBCT)
Dice 0.75 Dice 0.72
Liver
(CT)
Dice 0.69 Dice 0.65
Bladder
(MRI)
Dice 0.95 Dice 0.69
Laparoscopy
(Video)
Figure 1. Same task, same tool, three readers. The reference, a
human reader and an AI agent (GPT-6.1 Sol) on one case of each
task. 3D tasks: the targets in color over the surrounding anatomy
from the image, in gray; laparoscopy: frames of the clip over time.
1. Introduction
Voxel-wise annotation is the bottleneck of medical image
analysis: a single scan can contain dozens of structures, each
requiring manual delineation across many slices. Interactive
segmentation models cut this effort to a few prompts per
structure [17, 24, 30], but an expert still has to find the
structure, place the prompts and judge the result. Recent
work shows that general-purpose AI agents can perform
all three steps: given rendered views of a volume and a
promptable model as a tool, an off-the-shelf agent segments
named structures across modalities [18].
This raises a question the first demonstrations cannot an-
swer: can an agent take the seat of a human annotator?
arXiv:2612.04626v1  [cs.CV]  2 Dec 2026
Task
scan, targets,
guidelines
Human reader
web viewer
Agent reader
tool server
Interactive
model
nnInteractive,
SAM 3
One record for both readers:
masks, confidence, timed actions
YGGDRASIL platform
prompts, mask
prompts, mask
proposals
E1 accuracy E2 is the agent a medical reader?
E3 cost of a mask E4 confidence and hand-off
E5 correcting vs. annotating E6 training on agent labels
Figure 2. YGGDRASIL. A human (web viewer) and an AI agent
(tool server) receive the same task and prompt the same interactive
model; the platform records both in the same way. The six experi-
ments (E1–E6) use these records. Agent masks can also be shown
to humans as starting points (E5).
(Fig. 1). Existing evidence scores agents only against refer-
ence masks, on 2D images [28, 33] or on small 3D bench-
marks (51 targets in 14 images in [18]), and the authors of
the 3D study state that agents were not compared with hu-
man annotators. A Dice score against a reference says little
on its own, because human annotators also disagree with the
reference and with each other, by an amount that depends
strongly on the structure. Nor does it say what the labels
are worth: how their cost compares with human annotation,
whether the agent can tell which of its masks are wrong, and
whether a human or a network can build on them.
Answering these questions requires a platform where
agents and experts are exchangeable: the same scans, the
same targets and written guidelines, the same interactive
model, and every action timed and logged in the same way.
No annotation tool offers this, so we build it. YGGDRASIL1
is an open-source annotation platform in which an AI agent
is enrolled as one more annotator: it receives the task its
human colleagues receive, works through a tool interface
that mirrors their viewer, drives the same interactive model,
and posts signed masks that enter the same statistics (Fig. 2).
New agents, interactive models and modalities can be regis-
tered without changing the study protocol.
On YGGDRASIL we run the first reader study of agents:
eight agents from five providers (Anthropic, OpenAI,
DeepSeek, Z.ai, Alibaba) annotate 360 scans and 30 video
clips, covering 947 targets. The four tasks span dense dental
anatomy in held-out cone-beam CT scans; an organ, lesion
and vessel in CT; a lesion in MRI; and two organs and an
instrument in laparoscopic video. The video task uses a
promptable video model. 4 expert annotators read a sub-
set, either from scratch or starting from an agent’s masks.
1https://yggdrasil4.unimore.it/
The study asks six questions: how accurate agents are (E1),
whether an agent is a medical reader (E2), what a mask
costs (E3), whether an agent knows when it is wrong (E4),
whether correcting its masks is faster than annotating (E5),
and whether a network can learn from them (E6).
Contributions. In summary, our contributions are:
• The YGGDRASIL platform. An open-source medical
image annotation platform that treats humans and agents
as exchangeable annotators, with a shared task format,
interactive model and process log. Each run records ev-
ery view, prompt, token and cost. Released at https:
//github.com/AImageLab- zip/yggdrasil4,
it supports annotation across medical imaging domains,
with agents as one option;
• A reader-study protocol for agents, and, to our knowl-
edge, the first and largest comparison of agents with human
annotators in interactive medical image segmentation. An
agent counts as a reader when, within a margin fixed in
advance, its agreement with human readers is not lower
than their agreement with each other [44] and its accuracy
is not lower than theirs;
• Empirical findings. (1) The best agent comes within 0.05
Dice of expert readers (−0.047) and meets both reader
criteria on 4 of 12 structures. (2) Agents differ mainly in
finding structures: once their first prompt is on a structure,
the strongest agents achieve similar delineation accuracy,
while all agents struggle to delineate thin, branching struc-
tures. (3) Stated confidence is informative, more so than
the readers’ own: handing to humans only the targets an
agent rates below 4 of 5, a rule fixed in advance, saves 30%
of human time at human accuracy. (4) Agent masks are
useful labels: starting from them saves readers a third of
their time, and on easy and medium structures a network
trained on them alone outperforms one trained on expert
labels for a quarter of the scans, at 0.18 dollars per mask.
2. Related Work
Interactive segmentation and its human studies. Prompt-
able models segment an object from clicks, boxes or scrib-
bles [24, 36, 39, 46], with medical variants in 2D [30] and
3D [7, 13, 31, 42]; nnInteractive [17] accepts points, boxes,
scribbles and lassos in any plane and returns a 3D mask.
These models are evaluated almost exclusively with sim-
ulated users that place prompts using the reference mask.
Studies with real annotators are rare [3]; in medical imag-
ing, non-experts correcting an algorithm’s 3D segmentations
have matched expert quality [14]; work on annotation cost
has measured real annotation time against the accuracy it
buys [1, 2, 27]. We follow this tradition and extend it to a
new kind of user.
Agents that segment. Language models act as agents by
interleaving reasoning with tool calls [38, 47] and compose
Table 1. Positioning among studies of agents that annotate medical
images, and MedSAM, a promptable model without an agent.
MedSAM [30] ABRA [33] nnInt. Ag. [18] YGGDRASIL
An agent annotates ✗ ✓ ✓ ✓
Output 2D masks 2D shapes 3D masks 3D, video
Scans / targets 146 tasks n/a 14 / 51 360 + 30 / 947
Human readers, same seat ✗ ✗ ✗ ✓
Reader-equivalence test ✗ ✗ ✗ ✓
Cost: agents / humans n/a / ✓ tokens / ✗ ✓ / ✗ ✓ / ✓
Hand-off, human correction ✗ ✗ ✗ ✓
Downstream training ✗ ✗ ✗ ✓
vision models through generated programs [40]. They have
been coupled to segmentation as reasoning modules that
emit masks [25], as planners that select and call models [26],
as policies trained to prompt SAM over several turns [28],
and as text interfaces to a 3D model [37]. Closest to us,
nnInteractive Agent [18] gives unmodified coding agents a
tool server around nnInteractive and reports Dice 0.81–0.86
on 51 targets, close to results from simulated users with the
same prompt budget. It establishes that agents can annotate;
it does not compare them with experts or measure what their
labels are worth, and it names the agent’s self-assessment
as the most direct route to better results. We adapt its tool
server for our reader study (Tab. 1).
Agents as annotators and as benchmarked users. LLMs
replace crowd workers for some text labeling [11], and
agents are benchmarked on code repositories [19] and desk-
top software [45]; ABRA [33] has agents operate a DICOM
viewer and finds that they fail at reading the images rather
than at using the tools. These works score task success
against a reference; none measures agreement with human
annotators, effort, or downstream value.
Reader studies and annotation platforms. Medical imag-
ing has a mature methodology for comparing annotators:
inter-reader agreement [20], consensus estimation [43], and
indices that test whether one reader agrees with a group
as well as its members agree with each other [44]; recom-
mendations for segmentation metrics are given in [32], and
the tendency of experts to follow automated suggestions
is documented as automation bias [12]. Open annotation
tools integrate interactive models for human users [6, 9].
YGGDRASIL brings the two together: the platform treats a
model, and now an agent, as an annotator with an identity,
so the reader-study methodology applies to it unchanged.
3. The YGGDRASIL Platform
YGGDRASIL is an open-source web platform for medical
image annotation, built so that who annotates is a variable
of an experiment and not a property of the tool. Four design
decisions make humans and agents exchangeable.
Every annotator has an identity. A project has members
(people) and processors (algorithms that annotate). Like a
human member, a processor has its own key pair, retrieves
assigned tasks, and submits annotations with signed prove-
nance in a shared format. The platform’s statistics and ex-
ports therefore treat a person, a model and an agent alike,
and several runs of several agents coexist in one project, each
tagged and exported on its own.
One interactive model, served to both. Interactive models
are tools of a task, served by the platform: nnInteractive [17]
answers a human’s click in the browser and an agent’s tool
call with the same weights and the same inference code;
the same holds for SAM 3 [5] in the video player. The
viewer’s smart-segment tool accepts positive and negative
points, boxes and scribbles in any plane, with undo and reset
controls. Projects can disable freehand painting so humans,
like agents, segment through prompts alone.
The agent’s seat. The agent reader is the processor through
which an AI agent annotates. For each task it starts an
unmodified command-line coding agent in an empty sandbox
with a tool server that mirrors the viewer: render orthogonal
slices with voxel coordinates, slice montages, projections
and 3D renderings of the current masks; place a prompt;
undo; commit an object. The server derives from that of [18],
with the changes a reader study needs: the request is built
from the task itself, so targets and guidelines are word for
word those shown to the human readers; committing an
object requires a confidence rating on the same five-point
scale used by human readers; and a parity mode restricts the
tools to what a human can do in the viewer, without a general
Python interpreter (studied separately in the Appendix). The
service supports Claude Code and Codex with hosted and
open-weight models.
One record of the work. For humans, the viewer logs
every prompt, accept, discard and edit with a timestamp, and
counts active time by removing idle spans. For agents, each
run stores a trace: every tool call with its arguments and du-
ration, every rendered view, the provider’s token counts and
the price. Both end in the same per-target record of minutes,
prompts and confidence, which is what Sec. 5 analyzes.
Proposals, review and governance. Agent masks can be
offered as proposals that readers keep, refine with prompts
or clear. Tasks are assigned to unaided or assisted annota-
tion, and the platform records which masks readers keep un-
changed, supporting the randomized comparison in Sec. 5.5.
Because rendered views are sent to the provider of the agent’s
language model, the agent reader starts only in projects
marked as holding public, de-identified data whose admin-
istrator has opted in, and the trace records what was sent.
Scans are uploaded under pseudonyms, and a project exports
as a self-describing archive of images, masks, provenance,
and logs, from which the reader data are computed.
4. Study Design
A task is a scan, a list of named targets and written guide-
lines for each target. A reader is anything that turns a task
into one mask per target by prompting an interactive model.
Only the reader changes. Everything else is fixed: the model
and its weights, the information given (image, target names,
guidelines; nothing about the reference and no hint of where
a target is), the allowed actions, and what is recorded. Read-
ers never edit voxels directly, so a mask reflects only where
prompts were placed and when the reader stopped: the study
measures the annotator, not the brush.
4.1. Tasks and data
Table 2 lists the tasks. Agents read every scan and clip: 360
scans and 30 clips; human readers read a subset (Sec. 4.2).
DENTAL: dense anatomy in CBCT. The 52 scans that are
new in the public release of our ToothFairy3 dataset [29];
nnInteractive was trained on the predecessor of this dataset,
so these 52 are the ones held out for the interactive model.
There are eight targets: lower jawbone, upper jawbone, phar-
ynx, left and right inferior alveolar canal, the dental pulp (all
teeth), and two teeth named in FDI notation, the upper right
canine (13) and the lower left first molar (36). Readers are
told that a structure may lie outside the field of view, and a
target is scored where the reference holds it. The canals are
thin and tubular, the pulp consists of many small parts, and a
tooth must be identified by counting.
LIVER: organ, lesion and vessel in CT. The 89 contrast-
enhanced CT scans of HCC-TACE-Seg [34] whose reference
fits a pre-procedure scan, with three targets: the whole liver,
the liver tumor and the portal vein.
BLADDER: lesion in MRI. We use 219 eligible T2-
weighted MRI scans from FedBCa [4] (four centers), target-
ing bladder tumors.
VIDEO: a second interactive model. Thirty clips of 80
consecutive frames from CholecSeg8k [15], derived from
Cholec80 [41] (laparoscopic cholecystectomy, at most two
clips per video, drawn with a fixed seed), with three tar-
gets: liver, gallbladder and grasper. Every reader prompts
SAM 3 [5] with points and boxes on any frame, and each
prompt is propagated to the whole clip.
Neither LIVER nor BLADDER is among the training
datasets of nnInteractive [17], which names HCC-TACE-
Seg as a held-out test set. Following [18], we assign each
target a difficulty tier before any run. Easy targets are large
and of high contrast: the liver (in CT and in video), the two
jawbones and the pharynx. Medium targets are a lesion, a
tooth or an object that must be identified: the liver tumor,
the bladder tumor, teeth 13 and 36, the gallbladder and the
grasper. Hard targets are thin, multi-part or of low contrast:
the portal vein, the two inferior alveolar canals and the pulp.
Table 2. Tasks. Targets are counted where the reference holds the
structure. The 3D tasks use nnInteractive, VIDEO uses SAM 3.
Targets by tier
Task Modality Scans Targets Easy Medium Hard
DENTAL CBCT 52 371 147 70 154
LIVER CT 89 267 89 89 89
BLADDER MRI (T2w) 219 219 – 219 –
Total (3D) 360 857 236 378 243
VIDEO Laparoscopy 30 clips 90 30 60 –
All 360 + 30 947 266 438 243
4.2. Readers
Agents. Eight agents, each unmodified, at medium rea-
soning effort, with no tools beyond the study’s tool server:
Claude Code with Opus 5.5, Fable 5.2 and Haiku 5.5; Codex
with GPT-6.1 Sol and GPT-6 Luna, with the open-weight
DeepSeek v4.1 Flash and GLM-5.3 Flash, and with Qwen 4
Max. Each agent reads every scan once, as a job on the
platform; a target without a committed object scores zero.
Repeated runs vary little: three runs of Opus 5.5 on 18 scans
differ by 0.031 Dice per scan (standard deviation), while the
eight agents’ mean Dice ranges from 0.374 to 0.650.
Humans. 4 expert medical readers, each with at least five
years of experience in medical image annotation, read scans
in the platform’s web viewer after a short familiarization
outside the study. All readers read the same 82 3D scans
(12 DENTAL, 30 LIVER, 40 BLADDER) and 20 VIDEO clips.
Each scan is read under one of two conditions, assigned at
random, with equal chance, by a hash of the scan’s identifier
fixed before any reading, the same for all readers: 41 scans
are read from scratch and 41 assisted. From scratch, the
reader starts with an empty mask and the agents’ masks
stay hidden; assisted, the reader starts from the masks of
Opus 5.5, and may keep, correct or clear them. We assess
human accuracy and inter-reader agreement only on unaided
scans.
Reference points without an agent. Five methods put the
agents’ accuracy in context; none involves a language model.
Oracle prompts: nnInteractive with one positive point at the
voxel deepest inside the reference mask, or with five points
or five scribbles, each placed with the reference at the largest
remaining error [18]. The oracle is told where the target is,
which no reader is: it bounds what the interactive model
yields when finding the structure is not the problem. Text
prompts: VoxTell [37] and SAM 3 [5], which segment from
the target’s name alone.
4.3. Measures
Accuracy. Dice and normalized surface Dice (NSD) [35]
at a tolerance of two voxels against the reference, per target;
Table 3. E1: eight agents on 360 scans and 857 targets, against the reference. Bold: best agent of a column; underlined: second.
Blue tinted : the darker, the higher the value. Markers give the agent’s family as in the figures: GPT, Claude, open weights, Qwen.
Dice: mean over scans of each scan’s mean over its targets; All: mean of the three tasks, ± half the width of the 95% bootstrap interval.
Targets found: share of targets with Dice ≥ 0.5, and the mean Dice of those. VIDEO: clip Dice on 30 clips. The one-click oracle clicks once
per target, on the frame where the target is largest, and SAM 3 propagates the click. Cost: dollars per 3D target at list prices. † prompts
placed with the reference: an upper bound for the interactive model.
Dice per task All (3D) Dice by tier Targets found VIDEO Cost
Reader DENTAL LIVER BLADDER Dice NSD Easy Medium Hard % Dice Dice USD
GPT-6.1 Sol 0.661 0.610 0.680 0.650 ± 0.015 0.680 0.857 0.728 0.363 70 0.840 0.791 0.18
Fable 5.2 0.713 0.616 0.603 0.644 ± 0.019 0.664 0.871 0.705 0.398 69 0.838 0.861 0.72
Opus 5.5 0.649 0.596 0.591 0.612 ± 0.018 0.626 0.862 0.694 0.321 68 0.838 0.833 0.41
Qwen 4 Max 0.260 0.538 0.530 0.443 ± 0.022 0.439 0.755 0.368 0.085 45 0.835 0.633 0.19
GPT-6 Luna 0.451 0.447 0.420 0.439 ± 0.020 0.448 0.797 0.356 0.213 47 0.837 0.665 0.02
Haiku 5.5 0.336 0.482 0.457 0.425 ± 0.021 0.424 0.809 0.364 0.094 44 0.847 0.665 0.01
DeepSeek v4.1 Flash 0.311 0.451 0.446 0.402 ± 0.022 0.398 0.763 0.300 0.108 42 0.830 0.670 0.03
GLM-5.3 Flash 0.225 0.472 0.425 0.374 ± 0.025 0.374 0.683 0.289 0.085 37 0.843 0.670 0.06
Reference points without an agent
Oracle scribbles, 5† 0.803 0.749 0.829 0.793 ± 0.007 0.827 0.923 0.885 0.537 86 0.873 – –
Oracle points, 5† 0.731 0.734 0.787 0.751 ± 0.009 0.777 0.838 0.861 0.519 81 0.852 – –
Oracle point, 1† 0.514 0.588 0.545 0.549 ± 0.016 0.545 0.635 0.692 0.345 59 0.798 0.739 –
VoxTell (text) 0.553 0.652 0.821 0.675 ± 0.011 0.692 0.793 0.760 0.311 71 0.842 – –
SAM 3 (text) 0.001 0.120 0.064 0.062 ± 0.010 0.056 0.166 0.032 0.000 4 0.670 0.000 –
the liver includes its tumor and portal vein. We average
over the targets of a scan, then over scans, giving each scan
equal weight; intervals are 95% percentile bootstraps [8]
over scans (10,000 resamples). A target is found when its
Dice is at least 0.5.
Is the agent a medical reader? Let a(x, y) be the Dice
between the masks of readers x and y on a target, H the
human readers and g the agent. Williams’ index [44] com-
pares the agent’s agreement with the humans to the humans’
agreement among themselves:
Ig =
|H|
∑
h∈H ¯a(g, h)
|H|(|H|−1)
∑
h<h′ ¯a(h, h′) , (1)
where ¯a averages over targets as above. An agent is consid-
ered a medical reader of a task if Ig is at least 1 − δ and its
Dice against the reference is non-inferior to the mean human
reader’s by the same margin, with δ = 0.05 fixed before the
study, below the variability between two observers in manual
CT delineation (mean volume overlap variability 8.8–20.8%
per structure [20]); a sensitivity analysis is in the Appendix.
The first criterion needs no reference, so it does not depend
on how the reference was made.
Cost. For agents: wall-clock minutes, prompts, views,
tokens, and dollars at the providers’ list prices on the day of
the run; interactive-model time is reported for one reference
GPU (RTX 4070 Ti SUPER). For humans: active minutes
and prompts from the platform’s log. We report human effort
in minutes, the unit that transfers between settings.
Self-assessment. Agents state a confidence c ∈ {1, . . . , 5}
per target, human readers per scan. We report Spearman’s
ρ between c and Dice, over all targets, within each struc-
ture class, and per scan; and the excess area under the risk–
coverage curve [10] over a perfect ranking (E-AURC), as
used for failure detection in segmentation [21, 22].
5. Experiments
5.1. E1: How accurate are agents?
Table 3 gives the accuracy of every agent on all 360 scans
and 30 clips; Fig. 1 shows examples. Three agents stand
out: GPT-6.1 Sol reaches 0.650 Dice over the three tasks,
Fable 5.2 0.644 and Opus 5.5 0.612, all above an oracle
that clicks once at the center of the reference (0.549); on
easy structures they come within 0.07 of five oracle scribbles
(0.857, 0.871 and 0.862 against 0.923). On DENTAL, all
three exceed the text-prompted VoxTell by more than 0.09
Dice (0.661, 0.713 and 0.649 against 0.553), and they lead it
on hard structures (0.363, 0.398 and 0.321 against 0.311); a
generic promptable model given only the name fails (SAM 3,
0.062). VoxTell leads over the three tasks (0.675) and on
BLADDER (0.821 against 0.680): where a text-prompted
model covers the structures, it is the cheaper choice. On
the 50 held-out scans of our ToothFairy3 dataset, GPT-6.1
Sol reaches 0.64 Dice, 0.66 on public ones (−0.02 [−0.09,
0.04]): this is consistent with generalization to unseen scans.
Agents differ mainly in finding. The Targets found col-
umn of Tab. 3 separates two skills; as found (Dice ≥ 0.5)
also needs a usable delineation, the first prompt below mea-
sures finding directly. What separates a 0.01-dollar agent
from a 0.41-dollar one is above all the share of targets found,
from 37% to 70% (readers: 78%); among the targets found,
Table 4. E2: agents beside human readers, on the 41 scans that all 4 readers read from scratch (DENTAL 6, LIVER 15, BLADDER 20).
Left: Dice score. Right: Williams’ index, the agent’s agreement with the readers divided by the readers’ agreement with each other; 1 means
the agent is as close to a reader as readers are to one another (the readers’ own row is 1 by definition). Shaded : point estimate within
δ = 0.05 of the human readers. Bold: best agent; underlined: second.
Dice against the reference Agreement index Ig
Reader DENTAL LIVER BLADDER All DENTAL LIVER BLADDER All
Human readers 0.747 0.727 0.674 0.716 1 1 1 1
GPT-6.1 Sol 0.681 0.652 0.674 0.669 0.86 0.96 0.86 0.89
Fable 5.2 0.642 0.653 0.502 0.599 0.83 0.97 0.72 0.84
Opus 5.5 0.603 0.614 0.518 0.578 0.79 0.89 0.68 0.79
GLM-5.3 F.
DeepSeek v4.1 F.
Haiku 5.5
Qwen 4 Max
GPT-6 Luna
Opus 5.5
Fable 5.2
GPT-6.1 Sol
Human readers
Easy
Medium
Hard
Video
Targets found (%)
Figure 3. Where targets are lost. Share of targets found (Dice
≥ 0.5) per 3D difficulty tier on all 360 scans, and on the 30 VIDEO
clips; human readers on the scans and clips they read from scratch.
Colors give the agent’s family as in Tab. 3.
the Dice is 0.83 to 0.85 for all eight agents and 0.833 for
the readers. Scored from the action logs of all eight agents,
the first prompt lands on the target for 73–78% of targets for
GPT-6.1 Sol, Opus 5.5 and Fable 5.2 and 37–54% for the
others; on the 188 targets all eight localize, the three reach
0.87 Dice, the others 0.79–0.85. The remaining gap concerns
thin, branching structures, which agents struggle to delin-
eate (localization per agent and structure in the Appendix).
Figure 3 shows where the targets are lost. Every agent finds
most easy structures (66% to 93%, readers 94%); on medium
ones the three strongest agents find 77% to 83%, Qwen 4
Max 52%, and the other four less than half; on hard ones the
best agents find a third (32%, 33%), where the expert readers
themselves find 44%. A location hint of one voxel per target
raises Opus 5.5 by 0.087 Dice, more than any other change
to its interface. Progress in agentic annotation is therefore
mainly a matter of perception: a stronger agent is above all
one that finds more structures.
5.2. E2: Is the agent a medical reader?
Table 4 places the three strongest agents beside the human
readers on the scans the readers annotated without seeing any
agent’s mask. The right half of the table needs no reference:
it divides the agent’s agreement with the readers by the
US dollars per target (list prices, log scale)
Dice (mean of the three tasks)
1 oracle point
5 oracle points
Opus 5.5
Fable 5.2
Haiku 5.5
GPT-6.1 Sol
GPT-6 Luna
DeepSeek v4.1 F. GLM-5.3 F.
Qwen 4 Max
Figure 4. Cost and accuracy of the eight agents on 360 3D scans;
bars are 95% intervals. Dotted: the Pareto frontier; the agents (bold)
are not beaten by any other agent on both price and Dice. Dashed:
nnInteractive with one and five prompts placed by an oracle.
readers’ agreement with each other. GPT-6.1 Sol differs from
the readers by −0.047 [−0.106, 0.000] Dice, with Ig = 0.89
[0.81, 0.96]; on BLADDER it equals their Dice (0.674 against
0.674), and on LIVER its agreement is a reader’s (Ig = 0.96).
With the 95% intervals of both Ig and the Dice difference
clearing the margin δ (Sec. 4.3), GPT-6.1 Sol is a reader on 4
of 12 structures (the liver, the pharynx, both teeth), Opus 5.5
and Fable 5.2 on 4; the upper jawbone, the pulp and the right
canal remain beyond every agent (results per structure and
for other margins in the Appendix). The other five agents
are −0.279 to −0.463 Dice from the readers.
5.3. E3: What does a mask cost?
Figure 4 relates accuracy to price. Three agents lie on the
Pareto frontier, Haiku 5.5, GPT-6 Luna and GPT-6.1 Sol; the
others cost more than an agent that is at least as accurate.
GPT-6.1 Sol is both the most accurate agent and less than half
the price of Opus 5.5, at 0.18 dollars and 1.63 minutes per
target; a full pass over the 360 scans costs 159 dollars, and a
VIDEO clip 0.30 dollars (Opus 5.5: 0.59, Haiku 5.5: 0.03). A
human reader spends 0.85 active minutes and 13.1 prompts
per target from scratch; Opus 5.5 needs 0.89 minutes and 2.7
prompts, GPT-6.1 Sol 1.63 minutes and 6.3 prompts. Agents
Table 5. E4: does stated confidence (1–5) identify bad masks?
Bold: best agent; underlined: second. ρ: Spearman correlation
between confidence and Dice over all targets, within each structure
class (mean over classes), and per scan, the level at which human
readers rate. E-AURC: area lost against a perfect ranking of the
errors (0 is perfect). Hand-off : readers redo every target rated
below 4 or not committed; % of targets handed and of reader time
saved (a scan’s time split evenly over its targets).
Spearman ρ ↑ Hand-off (%)
Reader all class scan E-AURC ↓ handed ↓ saved ↑
Opus 5.5 0.72 0.47 0.46 0.063 70 30
Fable 5.2 0.71 0.52 0.58 0.068 64 34
Qwen 4 Max 0.67 0.34 0.48 0.091 72 25
GPT-6.1 Sol 0.64 0.30 0.33 0.074 67 30
Haiku 5.5 0.60 0.27 0.29 0.102 81 21
GLM-5.3 F. 0.58 0.28 0.40 0.135 73 22
GPT-6 Luna 0.53 0.25 0.44 0.140 77 21
DeepSeek v4.1 F. 0.48 0.29 0.36 0.158 69 28
Human readers – – 0.20 0.063 – –
Random order 0 0 0 0.218 – –
thus work at about the pace of a person, with fewer prompts,
but unattended and in parallel: the platform runs 25 scans
at once, and the interactive model accounts for about 0.30
minutes of each scan. Per-agent tokens, views, and times are
in the Appendix.
5.4. E4: Does the agent know when it is wrong?
Each agent states a confidence when it commits a target
(Tab. 5). For the strong agents it ranks their errors well:
Spearman’s rank correlation ρ between stated confidence
and Dice is 0.72 for Opus 5.5 and 0.64 for GPT-6.1 Sol,
and not because it merely encodes which structures are hard:
within a single structure class, where difficulty is held fixed,
ρ is still 0.47 for Opus 5.5. At the scan level, Opus 5.5’s
confidence correlates more strongly with Dice than the read-
ers’ confidence does (0.46 against 0.20). E-AURC measures
the same ability on the risk–coverage curve, as the area lost
against a perfect ranking of the errors: 0.063 for Opus 5.5
and 0.074 for GPT-6.1 Sol, against 0.218 for a random order
and 0.063 for the readers.
High-confidence masks match reader accuracy. On the
targets an agent rates 4 or 5, a third of all targets (32% for
Opus 5.5, 37% for GPT-6.1 Sol), its masks are as accurate
as the readers’ on the same targets: 0.934 against 0.922 Dice
for Opus 5.5, 0.864 against 0.864 for GPT-6.1 Sol. These
masks can be kept as they are. The last two columns of Tab. 5
turn this into a rule a dataset builder can apply without any
reference: readers redo every target the agent rates below
4 or did not commit, and the agent’s other masks are kept
(Fig. 5). For GPT-6.1 Sol it saves 30 [24, 36]% of the read-
ers’ time with labels as accurate as theirs (Dice difference
+0.001 [−0.008, +0.010]), for Opus 5.5 30%; for the weaker
Table 6. E5: correcting versus annotating. Each scan is assigned
at random to be read from scratch or assisted, where the reader starts
from Opus 5.5’s masks. Time ratio assisted / scratch: 0.63 [0.44,
0.90] (p = 0.010), from a linear mixed model of log minutes with
condition and task as fixed effects and crossed random intercepts
for reader and scan, since all readers of a scan share its condition.
Minutes / scan Prompts / scan Dice
Task Scratch Assist. Scratch Assist. Scratch Assist.
DENTAL 8.9 5.8 144.0 119.0 0.747 0.815
LIVER 3.0 3.0 28.1 42.9 0.727 0.650
BLADDER 0.6 0.3 12.3 2.4 0.674 0.747
All (3D) 3.0 2.0 – – 0.716 0.737
Dice of the label set
agent alone
readers alone
of time
saved
GPT-6.1 Sol
agent alone
readers alone
of time
saved
Opus 5.5
Readers' annotation time used (%)
least confident first random order rule: below 4 handed over
Figure 5. Hand-off. From the agent’s masks alone (left) readers
take over targets, least confident first (solid) or at random (dashed);
x: share of their annotation time spent. The dot is the rule of Tab. 5;
shaded: the time it saves at the readers’ accuracy (line).
agents the labels stay below the readers’ (down to −0.042
[−0.078, −0.015] for DeepSeek v4.1 Flash): confidence
pays once the agent finds most structures (other thresholds
in the Appendix). Assuming equal time per target, savings
persist if reviewing an accepted mask takes less than 52 s,
versus 57 s for annotation from scratch.
5.5. E5: Is correcting faster than annotating?
Starting from the agent’s masks takes 0.63 of the time needed
to annotate from scratch (95% interval in Tab. 6, p = 0.010),
and the final masks are no less accurate (0.737 against 0.716
Dice; assisted minus scratch +0.036 [−0.014, +0.089]). At
the level of the scan, the unit randomized, the ratio is 0.71
[0.53, 0.95] (p = 0.06, randomization test). The gain is
largest where the agent is strongest: on BLADDER the read-
ers place 2.4 prompts per scan where they needed 12.3, and
on DENTAL they save three minutes per scan and achieve
higher Dice (0.815 against 0.747). On LIVER, assistance pro-
vides no time saving (1.15 [0.77, 1.78]; Appendix). Readers
kept 30% of the agent’s masks exactly as proposed. Assis-
tance pays on easy structures (0.927 against 0.875 Dice);
together with E4 this gives a simple rule for a platform: offer
a proposal when the agent is confident, and an empty mask
when it is not.
Table 7. E6: Dice of a network trained on each label set, mea-
sured against the reference on held-out test scans. We train standard
nnU-Net v2 [16] (3D full resolution, 500 epochs): DENTAL trains
on the 52 study scans and tests on 50 further ToothFairy3 scans;
LIVER (45/44) and BLADDER (111/108) are split in halves with
a fixed seed; one split and one run per label set. E+M: easy and
medium structures. Agent: Opus 5.5’s masks, no human involved.
Agent + humans on hard: the hard structures come from the refer-
ence. Agent + 25% reference: reference labels on a quarter of the
scans, agent labels on the rest. Bold: agent labels alone above the
reference on 25% of the scans.
DENTAL LIVER BLADDER
Training labels E+M Hard E+M Hard M
Reference, all scans 0.612 0.537 0.858 0.677 0.723
Reference, 50% of scans 0.483 0.501 0.816 0.658 0.652
Reference, 25% of scans 0.417 0.505 0.739 0.530 0.510
Agent only 0.477 0.217 0.755 0.219 0.568
Agent + humans on hard 0.503 0.548 0.764 0.626 –
Agent + 25% reference 0.478 0.421 0.799 0.270 0.609
5.6. E6: Can a network learn from agent labels?
Table 7 asks what agent labels are worth as training data.
We train nnU-Net on the same training scans with six label
sets: the reference on all, half or a quarter of the scans;
Opus 5.5’s masks alone; Opus 5.5’s masks with the hard
structures taken from the reference; and the reference on a
quarter of the scans with Opus 5.5’s masks on the rest. Each
network is tested against the reference on held-out scans, and
every Dice below is that test score. Agent masks are noisy
labels [23], yet on easy and medium structures a network
trained only on them, with no human in the loop, outperforms
one trained on the reference for a quarter of the scans on
all three tasks (0.755 against 0.739 on LIVER, 0.568 against
0.510 on BLADDER, 0.477 against 0.417 on DENTAL). Hard
structures need experts, as E4 predicts from the agent’s own
confidence: with the reference on the hard structures only,
the network reaches 0.626 and 0.548 Dice on them, close
to the full reference (0.677 and 0.537), while keeping the
agent’s level elsewhere. On easy and medium structures,
mixing reference labels on 25% of scans with Opus 5.5’s
masks on the rest yields 0.799, 0.609 and 0.478 on LIVER,
BLADDER and DENTAL, above the 25% reference baseline
on every task. On hard structures, adding agent masks lowers
accuracy (0.270 against 0.530 on LIVER).
5.7. Video: a second interactive model
On VIDEO every reader, human or agent, prompts SAM 3,
and each prompt is propagated over the 80 frames (Tab. 3,
column VIDEO). Adding the task to YGGDRASIL meant reg-
istering one interactive model and one tool set; the protocol,
the logs and the analysis are those of the 3D tasks. With
a model that propagates each prompt, agents come closer
to experts: Fable 5.2 reaches 0.861 clip Dice and Opus 5.5
0.833, against 0.918 for the human readers, and the grasper,
a moving instrument, is segmented best (0.916 for Fable 5.2,
0.934 for readers). An oracle that clicks once on each target
reaches 0.739, below Fable 5.2, Opus 5.5 and GPT-6.1 Sol;
SAM 3 prompted with the target’s name finds none of the
three structures in any frame (0.000). On the 10 clips read
from scratch, Opus 5.5 agrees with the readers as closely as
they agree with each other (Ig = 1.00[1.00, 1.01]). Agent
rankings change with the model, modality and task: Claude
agents lead on video and GPT-6.1 Sol in 3D. Users can select
the agent for each tool in the job settings.
6. Discussion, Limitations & Conclusion
A recipe for dataset builders. Start with an agent (0.18
dollars per target for GPT-6.1 Sol). Retain masks rated 4 or
5, and ask experts to redo lower-rated targets and any targets
the agent did not commit. This rule needs no reference
masks to decide which targets to hand over. Separately,
correcting Opus 5.5’s masks saves experts about a third of
their annotation time. In our tasks, the confidence-based
hand-off rule preserves human accuracy while saving 30%
of human annotation time. On easy and medium structures,
networks trained on agent labels alone outperform those
trained on expert labels for a quarter of the scans. On new
data, YGGDRASIL measures reliability by comparing the
agent with human readers on a few dozen scans.
What limits agents. The strongest agents achieve similar
delineation accuracy once they locate a structure; weaker
agents mainly locate fewer structures. This points to 3D per-
ception from rendered views as the main bottleneck. Better
views and localization models may improve performance;
new agents or tools can test these changes on the platform.
Scope. With one interactive model per modality and
prompts as the only input, the study compares readers under
fixed conditions. It does not assess manual voxel editing or
alternative models. The platform restricts hosted-agent use
to public, de-identified data in projects whose administrators
have opted in. Reader status is assessed per structure; ad-
ditional readers may narrow task-level confidence intervals.
Human accuracy and agreement are measured on a subset of
scans annotated from scratch. The downstream experiment
uses one fixed split and one training run per label set, so it
does not quantify variation across splits or training seeds.
In video, the modality, task and interactive model change
together; this demonstrates extension to a second setting but
does not isolate the effect of each change. Agents and prices
change quickly. Results apply to the versions and dates in
the Appendix; the platform supports reevaluation as they
change.
Conclusion. The practical question is whether an agent
can substitute for the experts who would otherwise anno-
tate the data, and at what cost. YGGDRASIL answers this
through a controlled comparison of accuracy, agreement and
effort, alongside conventional evaluation against reference
masks. Reader status requires both reference accuracy and
agreement with human readers to meet prespecified non-
inferiority margins, accounting for uncertainty in both esti-
mates. The strongest agents meet our reader criteria on some
easy and medium structures at a fraction of a dollar per mask.
Their confidence helps identify masks with human-level ac-
curacy. We release YGGDRASIL for medical image annota-
tion and controlled reader studies at https://github.
com/AImageLab-zip/yggdrasil4. Users can regis-
ter new agents, interactive models and tasks to repeat the
comparison under the same conditions.
LLM Usage Statement
Large language models are the object of this study: the
agents evaluated in Sec. 5 are LLM-based, and their ver-
sions and settings are reported in the Appendix. In preparing
this paper we used ChatGPT (OpenAI) and Claude (An-
thropic) to draft and edit text, write parts of the experiment
and analysis code, generate parts of the figures, search for
related work, refine the experimental design and the word-
ing of claims, and obtain reviewer-style feedback on the
manuscript. The authors reviewed, verified and revised all
generated content and take full responsibility for the pa-
per.
