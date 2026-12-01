# 原文存档｜How Much Has Embodied AI Progressed? A Meta-Analysis on Robot Manipulation Benchmarks vs. VLA, WAM, and LLM Agents

> 来源：arXiv:2611.37509v1（cs.RO）　｜　日期：2026-11-27
> 原文链接：https://arxiv.org/abs/2611.37509
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Robot manipulation policies, from vision-language-action models (VLAs) and world-action models (WAMs) to, most recently, large language model (LLM) agents, now improve within months. However, each benchmark separates them only over a narrow range: older benchmarks saturate, while on newer ones most policies score in the single digits, so policies evaluated on different benchmarks cannot be compared and the pace of progress cannot be measured. We place policy capabilities and task difficulties from different benchmarks on one Elo scale, linking the benchmarks through the policies they share, as test linking does for exams in educational measurement; on this scale, a policy’s odds of success on a task are the ratio of its capability to the task’s difficulty. Applied to 44 policies released between December 2022 and October 2026 on LIBERO, SimplerEnv, RoboTwin 2.0 and RoboDojo (212 test cases, 395,092 trials), the scale predicts a policy’s results on a benchmark hidden from the fit with an error of 6.8 points in mean score, against 11.9 for the per-task average. On this unified scale, today’s best policy is about 18 times as capable as RT-1. On average, policy capability doubled every 8.5 months, and since June 2026 the best policy has improved about ten times as fast as before. Meanwhile, the difficulty of new benchmarks grew about 8.5-fold a year (95% CI: 2–36): the median task of today’s hardest benchmark, RoboDojo, is about 1,200 times as difficult as LIBERO’s. Benchmarks that were hard at release saturated 7 to 21 months later, and every benchmark except RoboDojo is already saturated. If the pace since June 2026 holds, the best policy will saturate RoboDojo around September 2027, and the tasks that remain hard, open-ended tasks in randomized scenes, are where the next benchmark should build.
Keywords:
Robot Manipulation, Evaluation, Benchmarks, VLA, WAM, LLM Agent
††affiliationnotice: *Equal contribution.
†
\dagger
Corresponding author.
Project Website

Figure 1: Policy capability and benchmark difficulty on a common Elo scale, 2022–2026. Robot policies have improved about ten times faster since June 2026, and benchmarks saturate within months. Policies (markers: general capability
μ
\mu
at release; dark blue: SOTA) and benchmark tasks (green violins, at release) share one unified scale, in which a policy expects a 50% success rate on a task of equal Elo rating (Table 2). The SOTA trend line bends at G0.5 (Galaxea, 2026) (June 2026); blue dashed line: forecast at the pace since then (bands: 95% CIs). Future benchmarks: the predicted benchmark based on the observed trend (solid green, July 2027, 10th–90th percentile) and the desired benchmark, the difficulty range needed to last a year once RoboDojo (Chen et al., 2026b) is saturated (the best policy expects
≥
\geq
50% on 90% of its tasks; dashed, September 2027). Hollow triangles: LLM Agents, placed from their mean scores listed on the RoboDojo leaderboard (contributed by Anthropic; (Anthropic, 2026)); not fitted and not used in the trend lines as no per-task results are published.
1 Introduction
In robotic manipulation tasks, embodied AI policies are improving quickly. Since the end of 2022, new vision-language-action models (VLAs) (Kim et al., 2024; Black et al., 2024), which turn camera images and a language instruction into robot actions with a pretrained vision-language model, world-action models (WAMs) (Ye et al., 2026b), which also predict how the scene will evolve, and LLM Agents (Zhang et al., 2026b), which drive the robot through a fixed harness, appear almost every month. In the meantime, new and more challenging benchmarks for evaluating these policies are developing at a yearly pace. Yet, a benchmark can tell policies apart only within a limited range of capability, much as a ruler measures only up to its own length. Once the best policies achieve nearly 100% success rate, as observed on the LIBERO benchmark (Liu et al., 2023), the benchmark can no longer separate them. Newer benchmarks are harder and are able to separate the most capable policies, but in the initial stages, most policies often only achieve single-digit success rates on them, providing little separation either. The faster the field advances, the sooner each benchmark saturates and is superseded by the next one. This leaves two basic questions unanswered: how to compare policies that share no benchmark, and how to measure how fast the field is advancing. The first arises because policies end up evaluated on different benchmarks, so two policies often have none in common. The second arises because no single benchmark spans the whole course of progress.
Both of these questions can be solved by putting all the benchmarks on a single scale. This adopts a similar idea used in educational measurement where tests of different difficulties are put together on one scale. Test linking places scores from different test forms on a common scale, using the examinees or items the forms share. Vertical scaling extends this to tests written for different school grades, producing a single scale on which student growth can be tracked (Kolen & Brennan, 2014). AI evaluation has borrowed these ideas to rate models together with the test items they face (Rodriguez et al., 2021; Sun et al., 2025) and to stitch language-model benchmarks into a single scale for tracking long-run trends (Ho et al., 2025). Robot policy evaluation, by contrast, has focused on new platforms that run new trials (Li et al., 2024b; Atreya et al., 2025; Nguyen et al., 2026). No work has yet linked the existing robot manipulation benchmarks, and the pace of progress in robot manipulation has not been measured.
One Elo scale across embodied AI benchmarks. We develop a simple statistical framework that stitches existing per-task results onto one scale (Figure 1). Each policy has a capability and each task a difficulty, and the odds that the policy succeeds on the task are the ratio of the two. We express both on the Elo scale familiar from chess (Elo, 1978), on which a 400-point lead means an expected score of 91% on any task. All per-task results from all benchmarks are fitted together, and a policy evaluated on two benchmarks links them. The result is a unified scale that holds for every policy and every task: two policies can be compared even if they never ran the same benchmark, and the difficulty of each benchmark can be read off the same axis (Section 3).
We apply the framework to 44 policies released between December 2022 and October 2026: 41 influential vision-language-action and world-action models, and three LLM Agents that drive the robot through a fixed harness. They are evaluated on four benchmarks: LIBERO, SimplerEnv (Li et al., 2024b), RoboTwin 2.0 (Chen et al., 2026a) and RoboDojo (Chen et al., 2026b). The policies start with RT-1 (Brohan et al., 2022), the precursor of VLA models (Zitkovich et al., 2023). The data combine public leaderboards with our own evaluations and contain 395,092 trials on 212 test cases. On benchmarks hidden from the fit, the scale predicts a policy’s mean score with an error of 6.8 points, against 11.9 for the per-task average (Section 2.1).
We use the scale to answer four questions about progress (Section 2):
•	• Where do policies stand? Today’s best policy, WALL-OSS-1.0-lite, is about 18 times as capable as RT-1: on a task where RT-1 succeeds about half the time, it would score 95%. Six of the eight best policies are WAMs released in September and October 2026, and an LLM Agent with no robot training ranks sixth (Section 2.2).

•	• How fast do policies improve? From December 2022 to October 2026, policy capabilities have risen by about 170 Elo points per year, multiplying capability by about 2.7
×

2.7\times

a year: a policy released 8.5 months later is, on average, twice as capable. Progress is speeding up: since G0.5 in June 2026, the best policy has risen by about 730 Elo points per year, about ten times its earlier pace, and the speed-up also shows in raw scores, without the scale (Section 2.3).

•	• Where do benchmarks stand? Each new benchmark is harder than the last: benchmark difficulty rises by about 370 Elo points per year, about twice as fast as the average policy improves, and RoboDojo’s median task is about 1,200 times as difficult as LIBERO’s. Every benchmark except RoboDojo is already saturated (Section 2.4).

•	• How fast do benchmarks saturate? Benchmarks that were hard at release saturated within 7 to 21 months. Since G0.5 the best policy has improved faster than benchmarks have hardened; if this pace holds, RoboDojo, the hardest benchmark, will saturate around September 2027. The tasks that remain hard, open-ended tasks in randomized scenes, are where a next benchmark should build, and it would be needed before then to keep the field’s momentum (Section 2.5).

2 Findings
This section reports what one Elo scale over four benchmarks shows: where policies stand today (Section 2.2), how fast they improve (Section 2.3), where benchmarks stand (Section 2.4), and how fast they saturate (Section 2.5). Figure 1 gives the overview, and Section 3 describes how the scale is built.
2.1 Data and Validation
Benchmarks and policies.
We combine four widely used simulation benchmarks for manipulation policies, released from 2023 to 2026 (Table 1): LIBERO and SimplerEnv use one robot arm, and RoboTwin 2.0 and RoboDojo use two. We rate 44 policies spanning across VLAs, WAMs and LLM Agents, released between December 2022 and October 2026, as summarized in Table 3. We chose them to represent the field, not to include every policy: the top policies on each benchmark, influential policies that others build on, successive versions of the same family, and policies tested on several benchmarks, which link the benchmarks together. Among the 395,092 trials we collected, 74% come from public leaderboards, 3% from one published paper and 23% were reproduced runs for this study under each benchmark’s official protocol. For each policy’s trials on a benchmark task, a full success scores 1, and a failure earns partial credit for its progress when the benchmark records it (Appendix A). Of the 44 policies, 25 ran at least two benchmarks and so link them, and 13 ran both a one-arm and a two-arm benchmark.
Table 1: Benchmark statistics. Test cases are tasks under given conditions. RoboDojo’s policies include the three LLM Agents.
Benchmark
Released
Arms
Test cases
Policies
Trials
LIBERO
SimplerEnv
RoboTwin 2.0
RoboDojo
Total

Figure 2: Predicted against observed scores on benchmarks hidden from the fit. Each of 25 policies has all its results on one benchmark hidden and predicted from its other benchmarks (61 hidden policy–benchmark pairs, 3,214 policy–task cells). Curve: the model’s expected score; dots: trial-weighted means in bins of 100 Elo points (size: trials).
Table 2: Representative policies vs. benchmark tasks of matching difficulty. The top eight policies and eight more spread over the ranking, by rank among all 44 in general capability
μ
\mu
(95% CIs of
μ
\mu
in Table 3). Task at this level: of the test cases the policy ran within 40 Elo points of
μ
\mu
and scored 35–65% on, the one whose difficulty
β
\beta
is closest to
μ
\mu
; score: the policy’s observed mean score on it. Ran: L=LIBERO, S=SimplerEnv, T=RoboTwin 2.0, D=RoboDojo.
#
Policy
Type
Released
Ran
μ
\mu
Task at this level
β
\beta
Score
WALL-OSS-1.0-lite (X Square Robot, 2026)
VLA
D
pour balls into vase (D)
PrismWAM∗ (Xin et al., 2026)
WAM
TD
store laptop and headphones (D)
VPP2 (Guo et al., 2026)
WAM
D
fill pen holder (D)
PatchWAM (Wang et al., 2026b)
WAM
T
turn switch (T, rand.)
InternW0-
Δ
\Delta
(Miao et al., 2026)
WAM
D
organize table (D)
GPT-6-Astra (OpenAI, 2026b)
LLM Agent
D
organize table (D)
PrismWAM (Xin et al., 2026)
WAM
TD
beat block hammer (T, rand.)
EWAM (Wang et al., 2026a)
WAM
TD
lift pot (T, rand.)
π
\pi_{0.5}
(Physical Intelligence et al., 2025)
VLA
LTD
press stapler (T, rand.)
Xiaomi-R0 (Cai et al., 2026)
VLA
LSTD
stack two bowls (T, rand.)
CogACT (Li et al., 2024a)
VLA
S
put carrot on plate (S)
RT-1 (Brohan et al., 2022)
VLA
S
put apple in drawer (S)
GR00T N1.5 (NVIDIA et al., 2025)
VLA
LS
put eggplant in basket (S)
π
\pi_{0}
(Black et al., 2024)
VLA
LTD
stack two blocks (T, clean)
OpenVLA (Kim et al., 2024)
VLA
LS
put bowl in top drawer (L)
Octo (Octo Model Team et al., 2024)
VLA
S
close drawer (S)
Hidden-benchmark validation.
Before using the scale, we test whether it predicts results it was not fitted on. For each of the 25 policies that ran at least two benchmarks, we hide all of its results on one benchmark, refit, and predict them from its other benchmarks. Over the 61 hidden cases, the predicted mean score is off by 6.8 points, against 11.9 for using the task average (the other policies’ mean on the same tasks); the scale predicts more accurately on all four benchmarks and orders two hidden policies correctly 71–85% of the time (Appendix C). Beyond mean scores, the scale also predicts the score on each task: grouped by the predicted gap between a policy’s level and a task’s difficulty, the observed scores differ from the model’s expected score by 2.9 points on average (Figure 2).
2.2 Where Do Policies Stand?
Interpreting policies’ capability by benchmark tasks of the same difficulty level.
Table 2 matches each policy to a task whose difficulty lies near its general capability (
±
\pm 40
Elo points), so a policy at this level has an expected score of around 50% (observed median is 53%) on it. Today’s best policy, WALL-OSS-1.0-lite (X Square Robot, 2026), as of October 2026, scores about half on RoboDojo tasks such as pouring balls into a vase (52%) or playing tic-tac-toe (50%). The best policy of 2022, RT-1, is at the level of putting an apple into a drawer in SimplerEnv (53%), a task on which today’s best policy would score 95%. The two RoboDojo tasks are clearly harder for RT-1: they lie about 500 Elo points above it, and RT-1 would score only about 5% on them. The 500-Elo points gap between WALL-OSS-1.0-lite and RT-1 makes today’s best policy about 18 times as capable (Equation 2).
WAMs and an LLM Agent hold most of the top places.
Six of the eight best policies are WAMs released between September and October 2026 (PrismWAM∗, Xin et al., 2026; VPP2, Guo et al., 2026; PatchWAM, Wang et al., 2026b; InternW0-
Δ
\Delta
, Miao et al., 2026; PrismWAM; and EWAM, Wang et al., 2026a); first place goes to a VLA, WALL-OSS-1.0-lite, and sixth to an LLM Agent, GPT-6-Astra (OpenAI, 2026b). The LLM Agents get no robot training, yet they move fast: GPT-5.5 (April 2026; OpenAI, 2026a) ranks 39th, while GPT-6-Astra, five months later and with the same harness, ranks sixth. Later still, Claude Fable 5.2 (November 2026) scores 65% on RoboDojo as reported by Anthropic (Anthropic, 2026), above the 42% of today’s best policy, WALL-OSS-1.0-lite; it is shown in Figure 1 but not fitted. Their capabilities also have a different profile. Compared with the scale’s prediction, the agents score 12 points higher on RoboDojo’s Open tasks and 4 points higher on its Memory tasks, but 7 points lower on Precision and 9 points lower on Long-Horizon tasks; for the other policies, these differences stay below one point. LLM Agents thus bring capability on open-ended tasks but not yet the precise control of learned policies, although three agents on one benchmark are too few for a firm conclusion.
2.3 How Fast Do Policies Improve?
Figure 3: Growth of the SOTA policies, and how fast benchmarks saturate. (a) A line through the four SOTA policies before the last six months (dark grey; band: 95% CI, tasks resampled;
R
=
R^{2}=0.98
), and extrapolated (dashed): the eight later SOTA policies (dark blue) lie above it (vertical lines;
+
+116{}
Elo points on average), and five of them outside the 95% CI; compared to the trend of all 44 policies (light grey line; 95% CI: 116–238;
R
=
R^{2}=0.55
). (b) Best mean score so far on single benchmarks, among policies by release date; shaded: since July 2026. (c) Months until the best policy scores at least 50% on 90% of a benchmark’s tasks; red: RoboDojo’s forecast at the pace since G0.5 (95% CI).
Figure 4: Where benchmarks stand, and what remains hard. (a) Distribution of task difficulty on each benchmark (darker: the middle 80% of tasks); dashed: the best policy’s level on it today, with the share of tasks on which it expects to succeed at least half the time. (b) Task difficulty by category; bars: medians; blue line: today’s best level on RoboDojo; teal and dashed blue: the predicted and desired benchmarks of Figure 1.
A policy released 8.5 months later has, on average, twice the odds of success.
A straight line through all 44 policies (Figure 3a) rises by 171 Elo points per year (95% CI: 116–238;
R
=
R^{2}=0.55
); on a typical task, this lifts an expected score of 50% to about 73% within a year. The growth holds on each benchmark on its own (115 to 278 Elo points per year) and under all 60 model settings of our robustness checks (Appendix F).
Progress is speeding up.
In the last six months the best policy gained about 280 Elo points, five times its average six-month gain since 2022. The growth rate accelerated after G0.5 (June 2026; Figure 1, Appendix F): the SOTA rose by about 70 Elo points per year before it and 730 since, ten times as fast. The field as a whole speeds up too: a line through all policies released before G0.5 rises by about 110 Elo points per year, and through those released since, by about 610. Two further checks point the same way. First, a straight line through the SOTA policies released before May 2026 falls short of the eight SOTA of the last six months by 116 Elo points on average; seven of the eight lie above it, and five above its 95% CI (Figure 3a); lines fitted to all policies before earlier cut-offs fall short in the same way, and a curve with no kink also fits better than a line (Appendix F). Second, the speed-up shows in raw scores, without the scale: on RoboTwin 2.0 randomized, the best mean score stayed at 46% for more than a year after the benchmark’s release and then rose to 76% between August and October 2026, and on RoboDojo it rose from 21% to 42% within four months of its release (Figure 3b).
2.4 Where Do Benchmarks Stand?
Each new benchmark gets harder and spreads wider.
The median task Elo rating is 1024 on LIBERO, 1471 on SimplerEnv, 1524 on RoboTwin 2.0 clean, 1932 on RoboTwin 2.0 randomized and 2250 on RoboDojo, in the order of their release (violins in Figure 1; Figure 4a). Over three years, the median task rose by 1226 Elo points from LIBERO (June 2023) to RoboDojo (July 2026), making RoboDojo’s median task about 1,200 times as difficult: a policy with an expected score of 50% on LIBERO’s median task would score below 0.1% on RoboDojo’s. On average, benchmarks rise by about 372 Elo points per year (green line in Figure 1), about twice the pace of the average policy (light gray line in Figure 3a). Newer benchmarks also spread their tasks wider: the middle 80% of tasks (10th to 90th percentile of difficulty) spans about 320 Elo points on LIBERO, 410 on SimplerEnv, 470 on RoboTwin 2.0 clean, 420 on RoboTwin 2.0 randomized (720 for the two together) and 830 on RoboDojo (darker in Figure 4a).
All benchmarks except RoboDojo are already saturated.
We call a benchmark saturated when the policy with the highest level on it has an expected score of at least 50% on 90% of its tasks, since only 10% of its tasks then lie above that level; it can no longer separate the best policies. Figure 4a shows where the best policy on each benchmark stands. On LIBERO, SimplerEnv and RoboTwin 2.0, the best policy already succeeds at least half the time on almost every task (96–100%), making them saturated. On RoboDojo, the best policy (WALL-OSS-1.0-lite) succeeds at least half the time on only 44% of the tasks, leaving it not yet saturated.
2.5 How Fast Do Benchmarks Saturate?
Benchmarks saturate within months.
Benchmarks that were hard at their release saturated 7 to 21 months later: LIBERO lasted at most 12 months; SimplerEnv’s Google Robot tasks lasted 7 months, and its WidowX tasks lasted 21 months; RoboTwin 2.0 clean was saturated at its release by
π
\pi_{0.5}
(Physical Intelligence et al., 2025), its randomized tasks lasted 16 months (Figure 3c). In the four months after RoboDojo’s release, the share of its tasks on which the best policy expects to succeed at least half the time rose from 11% (G0.5) to 44% (WALL-OSS-1.0-lite).
RoboDojo is likely to saturate around September 2027.
Since G0.5 (June 2026), the best policy has risen at a pace of about 730 Elo points per year, faster than the benchmarks have risen, so the gap that a new benchmark opens now closes faster than before (Figure 1). At this pace, it reaches RoboDojo’s median task difficulty in January 2027 and its 90th percentile, at which RoboDojo is saturated, in September 2027 (95% CI: April 2027–January 2028; Figure 3c). Two other estimates agree. The best level on RoboDojo itself,
μ
m
+
γ
m

s
\mu_{m}+\gamma_{ms}
, which includes gains specific to RoboDojo, rose from 1931 Elo points at RoboDojo’s release in July 2026 to 2195 Elo points for WALL-OSS-1.0-lite, about 880 Elo points per year, which gives June 2027; the lifetimes of earlier benchmarks give January 2027 to April 2028. If benchmarks keep rising at their own pace, the next one would arrive around July 2027, one average release gap after RoboDojo, with tasks from about 2240 to 3070 Elo points (the predicted benchmark, solid bar in Figure 1). A benchmark released when RoboDojo saturates, in September 2027, would instead need tasks from about 2758 to 3480 Elo points to last another year at the pace since G0.5 (the desired benchmark, dashed bar); on the trend, the best policy would already score about 56% on its median task at release and saturate it within about eight months.
What remains hard are open-ended tasks and randomized scenes.
Figure 4b groups the tasks by category: RoboDojo’s five capability dimensions and LIBERO’s four suites; RoboTwin 2.0 and SimplerEnv have no official categories, so their tasks are grouped by condition. RoboDojo’s Open tasks, which are open-ended or conditioned on language or images, are the hardest category (median 2782 Elo points): today’s best policy lies below seven of the eight, and five are already as hard as the tasks a next benchmark needs. Memory, Precision and Generalization tasks lie around today’s best level, while six of the eight Long-Horizon tasks lie below it. Randomizing the scene makes every task harder, in all 69 pairs of the same task with and without randomization: by a median of 424 Elo points on RoboTwin 2.0, which makes a task about 11 times harder and lowers an expected score of 50% to 8%, by 256 on RoboDojo (about 4 times; 50% to 19%) and by 77 on SimplerEnv (50% to 39%). A next benchmark that is meant to last should therefore build on open-ended tasks in randomized scenes.
3 Methodology
Our framework turns per-task results from several benchmarks into one scale (Figure 5).

Figure 5: From sparse per-task results to one Elo scale. (1) Observed scores of eight policies on four tasks per benchmark. (2) One model predicts every cell from policy capabilities and task difficulties; small squares: cells filled in by the model. (3) Both lie on one Elo scale. Outlined: one example cell.
3.1 Data Representation
The basic unit of data is a cell: policy
m
m
attempted test case
t
t
a number of times
n
m

t
n_{mt}
, and each trial earned a score between 0 and 1;
k
m

t
k_{mt}
is the sum of these scores. Each cell enters the fit through these two numbers. We keep the number of trials, not only the mean score, because a mean over more trials is more precise: 75 points in 150 trials and 25 points in 50 trials both give 50%, but the first holds three times as much evidence, and the likelihood (Section 3.3) gives it three times the weight.
We adopt a partial-success scoring scheme to capture incremental progress. Even when a trial fails overall, it may complete intermediate steps (e.g., grasping an object without placing it); accordingly, we assign a score of 1 to successful trials and a fractional score to failures based on the proportion of the task completed. RoboDojo reports such a score for every test case. In LIBERO, a task’s goal is a list of conditions, and a failure scores the share of them that hold at the end. Most SimplerEnv tasks have two stages, such as grasping a can and then lifting it, and a failure that completes the first stage scores 0.5; on the drawer tasks, it scores the share of the required drawer travel. RoboTwin 2.0 reports only success, so its trials score 0 or 1. Appendix A details the full set of rules used in this study.
A test case is the smallest unit that gets its own difficulty in the model: a task under given conditions. When a change of conditions makes a task clearly harder or easier, it becomes a separate test case. For example, SimplerEnv’s task of picking up a coke can gives three test cases, because a can laid horizontally, laid vertically or standing upright differs in difficulty; the clean and randomized versions of a RoboTwin 2.0 task are two test cases. In total the four benchmarks have 212 test cases (Table 1). Test cases are grouped into settings
s
s
, and each policy gets one offset per setting (Section 3.2): RoboTwin 2.0 has a clean and a randomized setting, SimplerEnv has a Google Robot and a WidowX setting, and LIBERO and RoboDojo have one setting each. The three coke-can test cases thus share one setting, while the two versions of a RoboTwin 2.0 task fall into different settings.
Benchmarks are linked through the policies they share: a policy evaluated on two benchmarks ties their scales together. Most benchmarks expect a policy to be fine-tuned on their own data, so we treat the checkpoints of one model family, fine-tuned for different benchmarks, as one policy, with fine-tuned variants on each setting. These checkpoints start from the same base model, so we assume that they share the same underlying capability. Without this assumption, policies fine-tuned for different benchmarks could not be compared at all.
3.2 Measurement Model
The expected score
P
m

t
P_{mt}
of policy
m
m
on test case
t
t
is modelled as

log
⁡
P
m

t
−
P
m

t
=
μ
m
+
γ
m

s
−
β
t
c
\log\frac{P_{mt}}{1-P_{mt}}\;=\;\frac{\mu_{m}+\gamma_{ms}-\beta_{t}}{c},

where
s
s
is the setting of test case
t
t
and
c
=
/
ln
⁡
≈
c=400/\ln 10\approx 173.7
converts Elo points to logits. Fractional outcomes contribute partial credit, as draws do in chess; on RoboTwin 2.0, where trials score 0 or 1,
P
m

t
P_{mt}
is the probability of success. Here
μ
m
\mu_{m}
is the general capability of policy
m
m
, the part of its level shared by all benchmarks, by which we rank policies;
γ
m

s
\gamma_{ms}
is its offset on setting
s
s
, so that its level there is
μ
m
+
γ
m

s
\mu_{m}+\gamma_{ms}
; and
β
t
\beta_{t}
is the difficulty of test case
t
t
, the level at which the expected score is 50%.
Capability and difficulty.
The capability–difficulty formulation, shared with Elo ratings, the Bradley–Terry model and the Rasch model (Elo, 1978; Bradley & Terry, 1952; Rasch, 1960), puts setting-specific policy capabilities and test-case difficulties on the same logarithmic scale axis. Writing
θ
m
=
μ
m
/
\theta_{m}=10^{\mu_{m}/400}
for the capability of policy
m
m
and
δ
t
=
β
t
/
\delta_{t}=10^{\beta_{t}/400}
for the difficulty of test case
t
t
, Equation (1) becomes

P
m

t
−
P
m

t
=
γ
m

s
/

θ
m
δ
t
\frac{P_{mt}}{1-P_{mt}}\;=\;10^{\gamma_{ms}/400}\,\frac{\theta_{m}}{\delta_{t}},

so the odds of success are the ratio of capability to difficulty, adjusted by the policy’s offset on the setting. When we say that one policy is
k
k
times as capable as another, we mean that its
θ
\theta
is
k
k
times larger: on any fixed task its odds of success are
k
k
times higher (for partial scores, the odds of the expected score). A gain of

log

≈
400\log_{10}2\approx 120
Elo points doubles capability, and a policy 400 Elo points above a task has odds of 10 to 1, an expected score of 91%, on every benchmark, as in chess. These ratios do not depend on where the scale is anchored (Section 3.4), because shifting all ratings multiplies every
θ
\theta
and
δ
\delta
by the same factor. Doubling capability does not double the success rate: it lifts an expected score of 10% to 18%, 50% to 67% and 90% to 95%. Unlike Elo scores, which are updated game by game, the ratings are parameters of one model fitted to all results at once, so they do not depend on the order in which results arrive.
Setting-specific offsets.
Robot policies are often fine-tuned separately for each benchmark, so their capabilities need not transfer uniformly across benchmarks. OpenVLA-OFT (Kim et al., 2025), for example, succeeds on 97% of LIBERO trials, yet its level on LIBERO lies 657 Elo points above its level on RoboDojo, and by general capability it ranks only 38th of 44. Task difficulties capture challenges shared across policies, whereas the offset
γ
m

s
\gamma_{ms}
captures policy-specific departures from general capability on setting
s
s
. In IRT, this is a testlet effect (Bradlow et al., 1999). We give each setting, not just each benchmark, its own offset, because a change of conditions within a benchmark, such as randomized scenes or another robot, can help or hurt different policies by very different amounts, which one offset per benchmark cannot express.
Common unit across benchmarks.
The model is a Rasch testlet model: it has no discrimination parameter, the factor
a
a
of the 2-parameter logistic model (Birnbaum, 1968) that would let the same gap in rating change the score more on some benchmarks or tasks than on others. We tested such factors, and they do not predict better. One factor per benchmark or per setting changes the held-out log loss of random-cell cross-validation by at most 0.0001 (0.3585 with one shared unit). In the hidden-benchmark test (Appendix E), one factor per benchmark predicts slightly worse (0.3942 against 0.3934) and one per setting slightly better (0.3932). One factor per test case predicts worse in both tests. Without such factors, a gap in Elo has the same meaning on every benchmark, and the prior widths below hold on the reported scale.
3.3 Priors and Estimation
Maximum likelihood alone breaks down in three places. A task on which every trial scored 0 gets an infinite difficulty; a policy whose trials all scored 0 gets a capability of minus infinity; and for a policy evaluated on only one benchmark, the data determine only the sum
μ
m
+
γ
m

s
\mu_{m}+\gamma_{ms}
, not its two parts. Weak priors keep every estimate finite and let similar quantities borrow strength from each other. We state the prior widths in logits; one logit equals
c
≈
c\approx 174
Elo points.
•	• General capability: μ
m

∼
𝒩
⁡
m

σ
μ

\mu_{m}\sim\mathcal{N}(m_{0},\sigma_{\mu}^{2})

with σ
μ

=

\sigma_{\mu}=2

logits; m

m_{0}

is estimated.

•	• Offsets: γ
m

s

∼
𝒩
⁡
σ
γ

\gamma_{ms}\sim\mathcal{N}(0,\sigma_{\gamma}^{2})

with σ
γ

=

\sigma_{\gamma}=1

logit.

•	• Difficulties: β
t

∼
𝒩
⁡
η
g

σ
β

\beta_{t}\sim\mathcal{N}(\eta_{g},\sigma_{\beta}^{2})

with σ
β

=

\sigma_{\beta}=8

logits, where η
g

\eta_{g}

is the mean difficulty of the task’s group g
g

(for example, one LIBERO suite) and η
g

∼
𝒩
⁡

\eta_{g}\sim\mathcal{N}(0,3^{2})

The width
σ
γ
\sigma_{\gamma}
is the most important choice: a small
σ
γ
\sigma_{\gamma}
lets a policy’s results on one benchmark say a lot about the others, a large one treats every benchmark as separate, and it also decides how a one-benchmark policy’s level is split between
μ
m
\mu_{m}
and
γ
m

s
\gamma_{ms}
. We chose
σ
γ
\sigma_{\gamma}
and
σ
β
\sigma_{\beta}
with the hidden-benchmark test of Appendix C.
We fit all cells at once by maximising the log-likelihood
∑
m

t
[
k
m

t

log
⁡
P
m

t
+
n
m

t
−
k
m

t

log
⁡
−
P
m

t
]
\sum_{mt}\bigl[k_{mt}\log P_{mt}+(n_{mt}-k_{mt})\log(1-P_{mt})\bigr]
plus the log-priors (a maximum a posteriori estimate), using L-BFGS-B with analytic gradients. When every trial scores 0 or 1 this is the binomial likelihood; with partial scores it is the quasi-likelihood of fractional responses (Papke & Wooldridge, 1996), which still estimates the expected score correctly. A fit takes a few seconds on one CPU core. 95% confidence intervals (CIs) come from 1,000 bootstrap refits, each of which resamples the test cases within every setting; for the slopes of policy trends over time, the policies are resampled as well, unless stated otherwise. We resample test cases because a rating also depends on which tasks a benchmark happens to contain, an uncertainty that the likelihood alone ignores; resampling them also absorbs part of the extra spread between cells (Appendix E).
3.4 Calibration and Anchoring
Two changes leave every predicted score unchanged, so the data cannot decide them: (i) adding the same number to all offsets and all difficulties of one setting; and (ii) shifting all ratings together. We fix them by setting (i) the mean offset of a fixed reference panel of policies to zero on each setting and (ii) the mean general capability of the reference panel to 1500. We apply both conventions after the fit to label the scale while preserving every prediction.
The reference panel consists of seven open policies that we can run ourselves and that span a wide range of capability:
π
\pi_{0}
(Black et al., 2024),
π
\pi_{0.5}
, GR00T N1.7 (NVIDIA et al., 2025), SmolVLA (Shukor et al., 2025), OpenVLA-OFT, X-VLA (Zheng et al., 2025) and ACT (Zhao et al., 2023). A reference policy counts on a setting only if its scores there are neither all 0 nor all 1; Appendix B gives the rule and the anchors used where too few qualify.
Convention (i) is the assumption on which every comparison across benchmarks rests: the reference policies, on average, perform on every benchmark as their general capability predicts. Because it changes no prediction, no data can confirm it; what can be tested is a necessary condition, that a policy’s results on some benchmarks predict its results on another (Appendix C). The ranking by general capability does not depend on which policies form the reference panel: changing the panel shifts every
μ
m
\mu_{m}
by the same amount.
Ranking criterion.
We rank policies by
μ
m
\mu_{m}
rather than by their average level over the benchmarks they ran. The average level would reward a policy for running only its best benchmark. For a policy seen on only one benchmark,
μ
m
\mu_{m}
instead keeps part of the policy’s distance from the average policy (82% with our data) and assigns the rest to the offset. A policy’s level on each setting,
μ
m
+
γ
m

s
\mu_{m}+\gamma_{ms}
, remains available whenever a benchmark-specific comparison is needed. We therefore use general capability for the ranking and for the growth of the field, and levels for questions about one benchmark, such as how much of it is left and when it will saturate (Section 2.5).
4 Related Work
Placing test takers and test items on one scale is the core of item response theory (IRT) (Rasch, 1960; Birnbaum, 1968), which shares its logistic form with Elo and Bradley–Terry ratings (Elo, 1978; Bradley & Terry, 1952). Educational testing links different test forms through the examinees they share, preferably by fitting all forms jointly (Kolen & Brennan, 2014; Hanson & Béguin, 2002), and vertical scaling uses such links to follow students’ growth across school grades (Tong & Kolen, 2007). AI evaluation has adopted these models to analyse test items, shrink benchmarks, recover rankings from sparse results and rate models together with test cases (Martínez-Plumed et al., 2019; Rodriguez et al., 2021; Maia Polo et al., 2024; Kipnis et al., 2025; Kang, 2026; Sun et al., 2025), and Chatbot Arena rates language models from pairwise human votes (Chiang et al., 2024). These methods work within one benchmark or a fixed set of benchmarks. Our framework uses test linking to join benchmarks that different policies have run, with testlet-style offsets (Bradlow et al., 1999) for benchmark-specific fine-tuning.
Benchmarks saturate quickly, often soon after release (Ott et al., 2022), and one response is to keep building harder tests (Kiela et al., 2021). To follow progress across saturated benchmarks, observational scaling laws extract a few capability measures from many language-model benchmarks (Ruan et al., 2024), METR measures the length of the tasks that models can complete (Kwa et al., 2025), and the Rosetta Stone fits one capability per model and one difficulty per benchmark to aggregate scores in order to forecast progress (Ho et al., 2025). These works study language models and use benchmark averages. Our framework works with per-task results, so it also gives every task a difficulty, and it provides the first measurement of the pace of progress in robot manipulation.
Robot manipulation policies are compared mainly on simulation benchmarks such as LIBERO, SimplerEnv, RoboTwin 2.0 and RoboDojo (Liu et al., 2023; Li et al., 2024b; Chen et al., 2026a; Chen et al., 2026b), and perturbed versions such as LIBERO-Plus show how fragile near-perfect scores can be (Fei et al., 2025). Real-world evaluation has moved to shared platforms that run new trials, with automatic resets (Zhou et al., 2025), crowd-sourced pairwise comparisons (Atreya et al., 2025), or more than a hundred sites, where rankings agree only weakly across robot embodiments (Nguyen et al., 2026). Other work evaluates policies in reconstructed scenes or learned world models (Jangir et al., 2026; Li et al., 2025; Quevedo et al., 2025), or improves the statistics of policy comparisons (Kress-Gazit et al., 2024; Snyder et al., 2025). All of these compare policies within one benchmark or platform and need new trials. Our framework reuses existing results and places the benchmarks on one scale.
5 Conclusion and Future Work
We presented a statistical framework that places policies and tasks from different embodied AI benchmarks on one Elo scale, using per-task results that already exist. Policies evaluated on several benchmarks link them, so two policies can be compared even when they never ran the same benchmark, and the scale predicts results on benchmarks hidden from the fit. On this scale, robot manipulation policies improve quickly, and since June 2026 faster than new benchmarks grow harder; every benchmark except RoboDojo is already saturated. If the pace since June 2026 holds, RoboDojo will saturate around September 2027, so the field will soon need a harder benchmark, and our results suggest building it on open-ended tasks in randomized scenes.
Future work.
First, more policies and benchmarks can join the scale, widening the range of tasks, robots and policy types; and the Claude models in Figure 1 can join the fit once their per-task results on RoboDojo are published. Second, real-robot benchmarks with fixed tasks, such as the real-world track of RoboDojo (Chen et al., 2026b), can join through the policies they share with simulation, which would test whether progress in simulation carries over to real robots. Finally, refitting the scale as new results appear turns the forecast into a test: whether RoboDojo saturates around September 2027 will show whether the pace since June 2026 lasts.