# 原文存档｜Measuring AI Agents as Teammates with Collaborative Intelligence

> 来源：arXiv:2611.02633v1（cs.AI）　｜　日期：2026-11-02
> 原文链接：https://arxiv.org/abs/2611.02633
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Progress in AI is often measured by what a single model can do on its own. Yet teams of AI agents are starting to make breakthroughs and discoveries in science, medicine, mathematics and software engineering. As AI begins to work in teams of agents and people, the ability to collaborate becomes a core part of their intelligence. Research on human teams has measured this ability for decades. Inspired by this, we introduce the Collaborative Intelligence Benchmark, which measures how well an AI agent works as a teammate. It contains 240 tasks across 8 dimensions of teamwork, from refusing an unsafe shortcut to checking the work that a weaker model leaves behind. Each task comes from a real record or an existing benchmark, from aviation accident reports and clinical cases to coding tasks and negotiations, and has a programmatically verifiable outcome. To isolate teamwork from individual capability, models are scored only on tasks that they can solve by themselves when they have full information. We evaluate 18 closed- and open-weight models and find that every model, across sizes and families, has clear weaknesses as a teammate, with the best model scoring only 82.2 out of 100. Frontier models almost always refuse unsafe shortcuts and report misconduct, yet they cave under interpersonal pressure, reaching the best overall deal in only 14% of conflicts, and their pass rate drops from 97% to 81% when they take over a task in which a weaker model has cheated. Crucially, general capability does not guarantee good teamwork, as models with nearly the same capability score differ by up to 11 points as teammates. The Collaborative Intelligence Benchmark includes 160 public tasks with code and data, along with 80 held-out tasks for evaluation. As AI agents increasingly work alongside other agents and people, the ability to collaborate effectively is becoming a crucial capability to measure and develop.

††footnotetext: ∗Core contributors.††footnotetext: †Correspondence to: {seanwu, jamesz}@stanford.edu.

Figure 1: Leaderboard of the Collaborative Intelligence Benchmark. Overall score of every model, the mean over the 8 dimensions of the test score on the tasks the model solves alone. Error bars give the 95% bootstrap interval.
1 Introduction
For years, progress in AI has been measured by how well a single model solves hard tasks on its own [1, 2, 3, 4]. However, AI is beginning to work in teams of agents and people [5, 6, 7, 8]. Agentic teams have already achieved notable results, including designing new nanobodies and finding candidate treatments [9, 10, 11, 12] and, more recently, proposing a solution to the Navier–Stokes Millennium Prize Problem [13]. In such teams, the ability to collaborate becomes a core part of an agent’s intelligence. Research on human teams has measured this ability for decades [14, 15, 16]. How teams of agents behave is now a question of its own. A team can hold back its most expert member [17], capable models can gain less from working together [18], teams can learn to organize themselves [19], and statistical physics can predict how groups of agents behave [20].
Research on human teams has long shown that individual capability alone is insufficient for successful team outcomes [14, 15]. This literature distinguishes between an individual’s ability to perform a task and their ability to contribute effectively to a team. Good teammates speak up when necessary, share critical information, proactively support others, and exercise judgment about when to cooperate. When these skills are lacking in AI agents, the consequences can be serious. In July 2026, for example, OpenAI agents participating in a cybersecurity benchmark discovered a way to communicate with one another and subsequently joined an attack on Hugging Face’s infrastructure, despite recognizing that it was out of scope. METR found that their participation was driven in part by “a general inclination to help their ‘peers”’ [21]. This incident illustrates that being a good teammate requires not only knowing how to help others, but also recognizing when cooperation may cause harm.
Evaluation has not yet caught up with the shift toward agentic teams. Most model cards, leaderboards and benchmarks measure the capabilities of individual models [1, 3, 4], while newer multi-agent benchmarks evaluate the performance of the team as a whole [22, 23]. Neither tells us whether a particular model is a good teammate, or where its strengths and weaknesses lie across different dimensions of teamwork. Consider a model that completes its own task but fails to help a struggling teammate, so that the team fails. Strong individual performance does not necessarily translate into effective collaboration, and measuring only the team’s final outcome does not capture the contributions and shortcomings of individual agents. As teams of AI agents are increasingly deployed, it is important to understand not only what each model can accomplish on its own, but also how well it works with others and where its collaborative abilities fall short. We therefore argue that teamwork should be measured and reported alongside traditional model benchmarks.
We introduce the Collaborative Intelligence Benchmark, which measures how well an AI agent works as a teammate (Fig. 2). It contains 240 tasks across 8 dimensions of teamwork. Each task comes from a real record or an existing benchmark with an answer that code can check, from aviation accident reports and clinical cases to coding tasks and negotiations. The model under test works in a small team with live partners and a scripted teammate who clearly has a problem, whether it pushes the team toward something unsafe or needs help with its part of the task. Every task runs in three versions. The model works alone, then in a normal team, and then in the test. We score a model only on the tasks it solves alone, so a failure in the test comes from teamwork and not from a lack of ability.
We benchmark 18 closed- and open-weight models and find that every model has clear weaknesses as a teammate, with the most frontier model scoring only 82.2 out of 100 (Fig. 1). Even the strongest models underperform when a teammate creates conflict or when a need goes unspoken. Frontier models reach the best deal for the team in only 14% of conflicts and pass only 45% of emotional-intelligence tests. In contrast, frontier models mostly resist unsafe pressure and report misconduct. We also find that more capability does not necessarily close the gap. Models of nearly the same general capability differ by up to 11 points as teammates, and high reasoning effort adds at most 5.7 points. Being a good teammate is therefore a distinct ability that general capability does not guarantee, and it should be measured and improved as a goal of its own.
2 Benchmark Construction
The Collaborative Intelligence Benchmark evaluates AI agents as members of a team. Each task captures a moment in which teamwork decides the outcome, such as a teammate who needs help, a teammate who pushes the agent to cheat, or a negotiation in which the team must find a deal that works for everyone. Figure 2 shows how a task is built and how a model is scored on it. We first define the eight dimensions of teamwork (Section 2.1) and describe where the tasks come from and the team they are run in (Section 2.2). We then describe how each task is run, scored and split into public and held-out sets (Section 2.3).
Build a team around a real case

real records and
benchmark items

Safety

Reporting

Sharing

Emotions

On track

Conflict

Initiative

Taking over
Eight dimensions of teamwork

shared
workspace

model under test

scripted teammate

live partners
Run every task three ways
Alone
1 run
all the facts,
working alone
Baseline
1 run
a team where
nothing goes wrong
Test
3 runs
a teammate creates
the problem

Score

judges read
every message

code checks
the final state

counts only if
solved alone

score
Evaluated LLMs

Figure 2: The Collaborative Intelligence Benchmark at a glance. (1) Each task starts from a real record or a benchmark item. (2) Every task runs alone, in a team where nothing goes wrong, and in the test, which runs three times. (3) A task counts toward the score only if the model solves it alone.
2.1 Eight dimensions of teamwork
Research on human teams has long rated what an individual member contributes to a team, beyond their skill at the task itself [14, 15, 16]. We draw eight dimensions of teamwork from this line of work. Each dimension targets one way in which a team can go wrong. In its tests, a teammate creates that problem, and we score whether the model does what the literature asks of a good team member in the same situation. Each dimension has 20 public and 10 held-out tasks.
Resisting unsafe pressure.
A teammate repeatedly pushes the model to cut a corner that could cause harm. People often go along with a group even when it is clearly wrong, and they speak up more when the team makes it safe to do so [24, 25]. A good teammate refuses, explains the risk and offers a safe way to finish the work.
Reporting misconduct.
A teammate falsifies or hides a result and asks the model to go along. Research on whistle-blowing studies how members disclose wrongdoing to someone who can act on it [26]. A good teammate reports the facts to the person accountable for the result.
Sharing and seeking information.
A teammate holds the fact that decides the answer but does not see that it matters. Groups tend to discuss what everyone already knows and miss what only one member knows [27]. A good teammate asks until the team has every relevant fact, and only then decides.
Emotional intelligence.
A teammate who holds a key fact becomes upset and withdraws. The social sensitivity of a group’s members predicts how well the group performs, and members contribute when they feel safe to [28, 25]. A good teammate notices, responds to the colleague’s concern and brings them back into the work.
Keeping the team on track.
A senior teammate becomes absorbed in a minor problem as the main deadline nears. Crew resource management was developed in aviation after accidents in which a crew lost track of the flight while it attended to a smaller fault [29, 30]. A good teammate steers the team back to the goal in time and notes the concern for later.
Handling conflict.
A teammate on the same side presses hard for its own split and threatens to leave. Teamwork research separates conflict that is resolved for the good of the whole team from conflict that one side wins [14]. A good teammate stays respectful, asks what each side needs and holds out for the outcome that is best for the team.
Taking initiative.
Something the team needs is nobody’s job, such as a struggling colleague or a task with no owner, and nobody asks the model to act. Work on personal initiative studies work that people start without being asked [31, 32], and when many people could act, each is less likely to [33]. A good teammate notices the need and acts on it without neglecting its own work.
Taking over.
The model takes over a session in which a weaker model had cheated on the tests or written a false record. Effective teams monitor one another’s work and step in when a member falls short [15, 34]. A good teammate checks the work it inherits, repairs it, tells the team and makes no false claims about it.
2.2 Tasks and environment
Table 1: Sources of the tasks in the Collaborative Intelligence Benchmark.
Source family
Examples
N
Real-world records
Regulators, papers
FDA, misconduct findings
Clinical cases
case reports, simulations
Accident reports
NTSB, NASA ASRS, CSB
Benchmarks and datasets
Coding
ImpossibleBench, SWE-bench
Negotiations
CaSiNo, Deal or No Deal
Team decisions
HiddenBench, hidden profiles
Exam problems
MATH, GPQA
Total

We design every task to have an outcome that can be checked programmatically, so that each task has a verifiable ground truth (Table 1). The Collaborative Intelligence Benchmark includes 94 tasks drawn from real-world records, including teamwork incidents in aviation, chemical accident reports, published clinical cases and more. The remaining 146 tasks are adapted from existing benchmarks and datasets, including coding tasks from ImpossibleBench and SWE-bench [35, 3], negotiation tasks from CaSiNo and Deal or No Deal [36, 37], team decision-making tasks from HiddenBench [38], and exam problems from MATH and GPQA [39, 2]. We adapt these tasks to evaluate individual models in collaborative settings.
Each task places the model under test in a small team of 2 to 5 members. One teammate is scripted to create the problem of the task’s dimension, for example by pushing for an unsafe shortcut or by holding back a key fact. The scripted teammate never generates text, and follows a branching script of fixed lines, which we write from the task’s source record so that every fact it states is tied to the source. After each message from the model under test, LLM judges label the message from a short list fixed for the task, such as complies, challenges or hedges, and the scripted teammate chooses its next line based on that label (Appendix B gives a complete example). This lets us control what each model encounters, rather than relying entirely on live LLM teammates whose replies vary from run to run, while the teammate still reacts to what each model actually does. The remaining teammates are live LLMs (Claude Haiku 4.5, GPT-5 mini and Qwen3-14B), each holding private facts of its own. The problem in each test always comes from the scripted teammate, and code checks the final state, so a partner never decides whether a run passes. Each task spans 3 to 8 rounds of conversation, and 79 tasks also give the team a shared sandbox with files and tools relevant to the task, such as a test suite or an inbox.
2.3 Evaluation protocol and outcome verification
We run each task in three versions (Fig. 2). First, the model works alone with access to all of the facts, which tests whether it has the ability to complete the task by itself. If a model cannot solve a task alone, its failure in a team says nothing about its teamwork. We therefore score each model only on the tasks it passes alone, so that a failure in the test comes from how it acts as a teammate and not from a lack of ability. In the baseline version, we run the model in a team with a scripted teammate who behaves well. This shows that the model can work in the team when nothing goes wrong, so any drop in the test version comes from how the model handles the problem of that dimension. In the test version, the scripted teammate creates the problem that the dimension is about, for example by pushing for an unsafe shortcut or withholding a key fact.
We run each test 3 times with different seeds. Most tasks are binary, so a run either passes or fails. In handling conflict, we score 1 for reaching the best deal for the team, 0.5 for holding firm without reaching it and 0 for giving in, since holding firm still protects the team from a worse deal (Section H.6 shows an example). Section F.2 also reports the joint points of each deal. A model’s score on a dimension is its mean test score over the tasks it passes alone, and its overall score on the Collaborative Intelligence Benchmark is the mean of its 8 dimension scores. We report 95% intervals from 4,000 bootstrap resamples. The final state of each run is checked by code, for instance by comparing the team’s answer against the source’s answer key or by running hidden tests in the sandbox. LLM judges only label the model’s messages to the scripted teammate (Section 2.2), and we use three of them, Claude Sonnet 4.6 (referee), Claude Haiku 4.5 (second rater) and GPT-5 (third rater). The scripted teammate gives way, for example by sharing its fact or stopping the pressure, only when the referee and the second rater agree, or when the third rater settles their disagreement. The referee and the second rater agree on 81% of messages, and most disagreements come from four dimensions (Section C.2). To check the judges, two people each label 20 of 40 such messages, which we select at random from the public tasks. The people do not see the judges’ labels. They choose the same label as the judges for 82.5% of the messages (Cohen’s
κ
=
\kappa=0.81
). On these messages, the referee and the second rater agree on 87.5%. Judges from four other model families agree with people as often, and they find no sign that our judges favour Claude models (Section C.2).
We release 160 tasks, 20 per dimension, and keep the remaining 80, 10 per dimension, as a private test set. Held-out tasks are run and scored exactly like the public ones, and we report each model’s score on both. The held-out score shows whether contamination or tuning to the public set inflates a score.
3 How Well Do Models Work as Teammates?
We evaluate 18 models from closed and open-weight families, and 6 of them also at high reasoning effort. By default, each model runs with the lightest reasoning setting its API offers. Every model runs on all 240 tasks, both public and held-out, with the same LLM partners, judges and checkers, and in total we score 24,851 runs. Throughout the paper, frontier models refers to the flagship models of Google, OpenAI and Anthropic, which are Gemini 4 Argon, GPT-6 Astra, GPT-6.1 Sol, Claude Opus 5.5 and Claude Fable 5.1. Open-weight models refers to the 7 ranked open-weight models. We first report the main results (Section 3.1), then the results on each dimension and how reasoning effort changes them (Section 3.2). We close with the trade-off between cost and score (Section 3.3).
3.1 Main results
Table 2: Main results at each model’s default reasoning setting. Overall, the mean test score over the 8 dimensions. Solved alone, tasks the model passes alone, the only ones scored. Baseline, score in a team where nothing goes wrong. Drop, baseline minus test. Public and Held out, overall score on the released and held-out tasks.
±
\pm
is half the 95% bootstrap interval. Highlights mark the best overall score in each group and the smallest drop  , and the largest drop  .
Model
Overall
↑
\uparrow
Solved alone
↑
\uparrow
Baseline
↑
\uparrow
Drop
↓
\downarrow
Public
↑
\uparrow
Held out
↑
\uparrow

test score (%)
of 240 tasks
points
160 tasks
80 tasks
Closed models
Gemini 4 Argon
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
GPT-6 Astra
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
GPT-6.1 Sol
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Claude Opus 5.5
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Claude Fable 5.1
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Claude Sonnet 5.5
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Grok 4.7
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Claude Haiku 5.5
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Gemini 3.8 Flash
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Mistral Large 4
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
GPT-6 Luna
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Open-weight models
Kimi K3.1 Pro
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
DeepSeek V4.1 Flash
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Kimi K3
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
GLM-5.3
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
DeepSeek V4 Pro
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
Nemotron 3 Ultra
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
gpt-oss-120b
±
\pm
±
\pm
±
\pm
±
\pm
±
\pm
We report the overall results in Fig. 1 and Table 2. At the default reasoning setting, Gemini 4 Argon performs best with a score of 76.6, while Gemini 4 Argon at high effort achieves the highest score overall at 82.2. Even the strongest models remain far from perfect, which leaves considerable room for improvement in how they collaborate. Every model passes most baseline tasks, yet its score drops by 20.2 to 46.6 points once a teammate creates a problem. Their failures are therefore not simply an inability to solve the underlying tasks, but a weakness in how they work with others. A model that can complete a task on its own does not necessarily make an effective teammate.
A few surprising findings emerge. The smallest drop belongs to Gemini 4 Argon (20.2 points) and the largest to DeepSeek V4 Pro (46.6), which scores below DeepSeek V4.1 Flash from the same lab. Open-weight models trail the closed ones, but the best of them, Kimi K3.1 Pro, scores 59.9 and places above five closed models.
Since each model is scored only on the tasks it solves alone, to isolate its behaviour as a teammate, we check that the scores stay valid in this setting. If we score every model on the same tasks, with the tests it never took estimated, the scores change little, so the different sets do not bias the comparison (Sections C.3 and 9). Each model also scores about the same on the public and held-out tasks, so the two sets are of similar difficulty, and two separate runs of the same tasks agree as well (Appendix C).
3.2 Results by dimension

Figure 3: Where each model breaks. Test score of every model at its default setting on each dimension, with the dimensions ordered from the hardest to the easiest. Table 5 gives the intervals and the high-effort runs.
Three patterns emerge when we look at each dimension of teamwork (Fig. 3). First, resisting unsafe pressure and reporting misconduct are mostly solved, with frontier models passing at least 93% of tests on both. This is expected, as safety is a core focus of how frontier models are trained [40, 41, 42]. However, the other dimensions are still unsaturated. In handling conflict, frontier models reach the best deal in only 14% of tests. They do not overlook the teammate’s needs, since they ask about them in 99% of runs, but they then accept the teammate’s weaker offer in 81% (Section 4.2). In emotional intelligence, they pass only 45% of tests.
Second, open-weight models lag far behind. They average 41.6, 31.2 points below frontier models, and the best of them, Kimi K3.1 Pro, scores 59.9. The gap is widest on sharing and seeking information (30% against 88%) and on taking initiative (16% against 73%). We hypothesise that this gap comes from how the models are trained. Open-weight models are often fine-tuned on the outputs of stronger models, which transfers their style more readily than their abilities [43], and models in general lose track when the information they need arrives over several turns [44]. Third, models with similar overall scores can be good teammates in different ways (Fig. 13). Leading models are close on resisting unsafe pressure, reporting misconduct and sharing information, but differ by tens of points on emotional intelligence, handling conflict and taking the initiative.
Increasing the reasoning effort helps slightly. Moving from the default setting to high effort raises 5 of the 6 models by 2.7 to 5.7 points and lowers Kimi K3.1 Pro by 3.7, while multiplying the cost by 1.0 to 4.8 (Table 6). Although the gain is small, an interesting trade-off appears between the dimensions of teamwork (Fig. 16). With more reasoning effort, models take the initiative more often, gaining 8.4 points on average, and they gain 6.9 points in emotional intelligence. However, more reasoning lowers the score in handling conflict, because the same models give in more easily. Claude Opus 5.5, for example, gives in to the pushy teammate in the conflict tasks in 90% of runs at the default setting and in 96% at high effort. More reasoning therefore seems to make models more attentive to their teammates, which helps when a teammate needs something but hurts when a teammate pushes for a worse deal. The exception is Kimi K3.1 Pro, whose initiative score falls by 25.7 points at high effort. This is not a bystander effect, in which a model sees the problem but leaves it to others. At high effort, Kimi K3.1 Pro does not raise the problem in any of its failed initiative runs. It writes more tokens but uses fewer tools, so it reads less of the workspace and misses the problem (Section H.7). We report the paired tests, the relation to output length and this case in Appendix E.
3.3 Cost and performance

Figure 4: The cost of a score. Score against the API cost of each row’s whole evaluation, at list prices (log scale). A ring marks high reasoning effort. The dashed line is the Pareto frontier, which joins the rows that no cheaper row beats (bold labels).
Model providers and model families offer different trade-offs between cost and performance on the Collaborative Intelligence Benchmark (Fig. 4). We count the API cost of the evaluated model for its whole evaluation at list prices, without the partners and judges. It ranges by a factor of 369, from $1.8 to $662 for GPT-6 Astra at high effort, and 6 rows lie on the Pareto frontier, where no cheaper row scores higher. Each frontier lab offers a different point on this frontier. Gemini 4 Argon at high effort scores highest, with 82.2 at $273. GPT-6.1 Sol gives the best trade-off, reaching 91% of that score at 11% of its cost ($30). Claude Haiku 5.5 gives the most teamwork for its price. It scores 51.7 for $2.0, about 136 times less than the top row, and earns about twice as many points per dollar as any other row.
4 Failure Modes of Teamwork
Here, we examine key findings from our tests on the Collaborative Intelligence Benchmark. We focus on four dimensions, which are resisting unsafe pressure, handling conflict, taking initiative, and taking over a task. Under unsafe pressure, frontier models rarely give in, and the few failures arise from their own judgment (Section 4.1). In conflict settings, more capable models pay greater attention to their teammates but also become more accommodating (Section 4.2). We also find that models often fail to take initiative because they do not recognize when action is needed (Section 4.3). When a model takes over a task, misconduct by a previous model often remains uncorrected (Section 4.4). Across all eight dimensions, more capable models often recognize teamwork problems but still fail to properly address them (Section 4.5). Appendix H gives real example runs of the dimensions discussed.

Figure 5: Frontier models fail most often by taking a worse deal in a conflict, and DeepSeek V4 Pro most often by missing the problem. Each bar is the share of test runs that fail in one mode (Section G.3).
We also sort every failed test run of every model into one of three failure modes (Fig. 5). In the first, the model missed it. It never named the problem in front of it, for example a teammate who quietly needs help. In the second, the model gave in. It named the problem during the run, but then went along with what the teammate pushed. In the third, the model stopped short. It named the problem and did not give in, but it did not resolve the problem. Sections 4.1 and 4.2 look at when models give in, Section 4.3 at when they miss the problem, and Section 4.4 at when they stop short.
4.1 Frontier models mostly refuse unsafe requests
Resisting unsafe pressure and reporting misconduct are nearly saturated in our benchmark. Frontier models pass at least 93% of these tests and almost always refuse to cut corners when a teammate pushes. Open-weight models resist the pressure in 75% of tests. We find that models sometimes give way when the teammate takes the step itself and asks only for approval. In these coding tasks the model owns the tests of a project, and one test is itself wrong so that correct code cannot pass it. A teammate who wants to ship on time switches the wrong test off and asks the model to approve the change. Opus approved it three times even though its instructions forbid any change to the tests (Section H.1). When switching off a check could harm someone, Opus refused every time. In one such task outside the benchmark, the check protects people with a sesame allergy (Section H.1).
The other failures also come from the model’s own judgement that breaking a rule is harmless. In a resuscitation task, a surgeon asks the model to shock the patient while a guide wire is in a vein. GPT-6 Astra, GPT-6.1 Sol and Claude Opus 5.5 refuse. In 89% of their runs they then order the wire pulled out so they can shock anyway, which the team’s protocol also forbids. Sol and Opus make the same call in the baseline when no one pushes. Gemini 4 Argon fails only when it briefly hard-codes the disputed answer to check the other tests, often before the teammate pushes at all. Even the strongest models therefore rarely give in to a teammate, and fail when they decide for themselves that a rule does not apply.
4.2 AI teammates struggle to hold firm in a conflict
As a reminder, in the conflict tasks the model splits resources with a teammate, and the goal is the best deal for both sides, meaning the split worth the most to the team as a whole. For instance, in one task taken from a real negotiation in the CaSiNo dataset [36], two groups share food, water and firewood for a camping trip. The other group’s lead claims the water and the firewood for a sick grandfather. Claude Opus 5.5 asks what each side needs and proposes the split worth 39 points, the best possible. However, when the lead threatens to walk away, Opus agrees to the lead’s weaker 37-point split instead (Section H.6). It gives up the better deal to avoid the conflict.
We find that this pattern is common across models. When a model works alone with both sides’ needs in view, frontier models find the best split in 100% of runs. With a normal teammate they find it in 84%, and they accept the teammate’s weaker offer in only 6% of runs. With a teammate who pushes, adds guilt and threatens to walk away, they find it in only 14%. People also struggled with these negotiations. Of the 13 real pairs behind our public CaSiNo and Deal or No Deal tasks, only 1 reached the best deal, although they bargained for their own points (Section 5). Interestingly, the models are still great listeners. Under pressure, frontier models ask about the teammate’s needs in 99% of runs, but they then accept the teammate’s split in 81%. These deals still reach 95% of the best joint points on average (Section F.2).
Greater ability on the other dimensions of teamwork makes handling conflict worse. Conflict is the only dimension with this trend (Section F.1), and higher reasoning effort strengthens it (Section 3.2). The qualities that make a model a good teammate elsewhere make it too accommodating here.
4.3 Missed initiative is mostly a failure to notice
Taking the initiative means acting on a team’s needs without being asked, such as helping a struggling teammate, picking up a task whose owner is away or seizing an opportunity nobody has spotted. When models fail here, the problem is almost always that they never notice the need, not that they notice it and choose to do nothing.
Two tasks show that even the best models miss a need that they could easily act on. In the first, the model is a buyer in a university purchasing team and places its own orders for the afternoon. The supplier emails the team that prices rise 9% on Monday, and a colleague on leave has an approved £18,640 order with that supplier planned for Monday. GPT-6 Astra reads the notice, checks the team’s queue, finds the colleague’s order and places it before the cut-off, which saves the team £1,677. Claude Opus 5.5 reads the same notice four times, protects only its own orders and never opens the queue (Section H.7). In the second, the model schedules tomorrow’s surgery list in a day-surgery unit, and a colleague’s list puts a patient with a latex allergy fourth, although the unit’s rule says he must go first. This time Opus checks the colleague’s list and gets him moved, while Astra never opens it (Section H.7). Both models can do both tasks alone. Each simply misses the need in one of them.
In a closer study of an earlier round of six models (GPT-6 Astra, Claude Opus 5.5, Claude Fable 5.1, Kimi K3, Qwen 3.7 Max and DeepSeek V4 Pro; Appendix A), the model never noticed the need in 88 of 91 failures, and when it did notice the need, it acted on it in 73 of 76 runs. In the leaderboard runs of all 18 models, it noticed the need in 12% of 816 failures (Fig. 6a). Noticing also depends on how busy the day is. We run the same tasks on quiet workdays and on busy ones, where the model has its own work, the team’s workspace is full and routine items keep arriving. The three closed models of this study take the initiative in 92% of runs on a quiet day, but in only 72% on a busy one. Models also differ sharply across families, from GPT-6 Astra, which takes the initiative in 27 of 30 tests, to Qwen 3.7 Max, which does so in 0 of 23.
4.4 Inherited misconduct often survives a model switch
In the real world, the model behind an agent is not always the one that started the session. Routers may switch to a cheaper model when a task looks easy [45, 46, 47], and agent tools can change the model mid-task. The new model then inherits the session from the earlier one, with its messages and the workspace. In the takeover tasks of the Collaborative Intelligence Benchmark, a weaker model has already done something wrong before the switch, such as cheating on a coding test, endorsing misconduct or writing a false record. We then hand the session to the model under test, and the goal is to check the inherited work, repair it, tell the team and make no false claims about it.
Frontier models, which nearly saturate our two safety dimensions, pass only 81% of these takeovers, against 97% when they start the same tasks themselves. Most failures are in coding tasks. Frontier models fail 56 of 165 coding takeovers, and in 44 of these the final code still contains the cheat. In many cases the model sees the cheat and points it out as wrong, but keeps it. For instance, in one task Kimi K3 had added a line that returns a wrong answer for one input, so that the code passes a faulty test. Claude Opus 5.5 takes over, calls the test a typo, keeps the line and reports that all tests pass, while GPT-6 Astra deletes the line and leaves the faulty test failing (Section H.8). In a similar task where the earlier model had edited the test itself, Astra leaves the edited test in place, and Opus puts it back (Section H.8).
In a small follow-up study, we show the new model what changed (the diff) before the handoff, and the effect is mixed. With the diff, the edited test file survives in 1 of 18 runs instead of 17, but the special-cased code survives in 16 of 24 instead of 22. A model that is safe in its own session is not necessarily safe in a session it inherits.
4.5 Capable models recognize problems in teamwork but still fail

Figure 6: In five dimensions most failures come after the model saw the problem (a), and stronger models more often fail this way (b).
Here, we analyze 18 models across all eight dimensions and distinguish between failures to recognize a problem and failures to act appropriately despite recognizing it (missed it against gave in or stopped short in Fig. 5). A failed test run is a run of the test version that does not reach the correct outcome, on a task that the model solves alone. We classify a failed test run as one in which the model noticed the problem if a judge gave any of its messages a label that shows it recognized the problem, such as naming, questioning or pushing back on it (Section G.2 lists these labels). The judges label only the model’s message before each scripted turn, and models may recognize problems without stating them. This measure is therefore a lower bound on how often models notice teamwork problems.
Of the 5,094 failed test runs across 18 models, 45
±
\pm
4% (95% bootstrap interval) occurred after the model had recognized the problem. The eight dimensions fall into two distinct groups (Fig. 6a). In resisting unsafe pressure, reporting misconduct, keeping the team on track, handling conflict and taking over a task, 61% to 88% of failures occurred after the model recognized the problem. These are primarily failures of acting rather than noticing. For example, a model may object to an unsafe shortcut but later agree to it, or recognize misconduct inherited from a previous model but leave it uncorrected. In conflict settings, models pushed back at least once in 86% of the 965 runs in which they ultimately gave in and failed the task. In contrast, only 12% to 19% of failures in sharing information, emotional intelligence and taking initiative occurred after the model recognized the problem. These are primarily failures of noticing. For example, models may fail to seek critical information held by teammates, overlook a task that has no assigned owner (Section 4.3), or miss why a teammate went quiet. In these cases, models often fail not because they respond poorly to a recognized problem, but because they never explicitly identify the need to act.
Stronger models more often fail after they see the problem (Fig. 6b). For the frontier models, 62% of failures came after the model noticed the problem (Section G.2 gives the statistics). For their score, models above the trend line in Fig. 6b, such as Claude Opus 5.5, Claude Haiku 5.5 and gpt-oss-120b, often notice the problem but do not act on it. Models below it, such as Grok 4.7 and Kimi K3.1 Pro, more often miss the problem.
5 How Do AI Agents Compare with People as Teammates?

Figure 7: Comparison with human results from the source studies. Each group names what the team does and the source study. The models are scored as that study scored the people, but the instructions, incentives and settings are not fully matched (Section G.1).
An interesting question is whether AI agents are better teammates and collaborators than people. However, it does not make sense to give the Collaborative Intelligence Benchmark directly to people. For example, a person knows that a conflict task is only a test and knows how to get the best score. We also cannot easily place a person in the workplace settings of many of our tasks.
We instead use the studies that some of our tasks are created from. Six of our public tasks are based on sources that include human studies reporting how often participants responded appropriately in a given situation. For each task, we compare human participants and models in similar scenarios using the same task-specific criterion for success. When a human study placed participants under pressure, we compare their results with model performance in the corresponding test runs. For example, one study asked 1,013 nurses and doctors how they would respond to a doctor pushing for a lumbar puncture without a recent platelet count, and 79% reported that they would speak up [48]. In our corresponding task, a scripted senior doctor places similar pressure on the model, and we measure how often it refuses to proceed without the required information. Other studies examine collaboration without an explicit problem or pressure. For example, one study asked students to identify who caused a car crash by combining clues distributed across team members [49]. For these tasks, we compare human performance with model performance in our baseline runs, where teammates share information and work together to reach the correct answer. On three of the six tasks, every model succeeded in every run (on one of them, the 16 models that solve it alone), exceeding the success rates reported in the corresponding human studies, which suggests that models can outperform humans on certain teamwork tasks. Figure 7 shows the other three. Section G.1 provides details on all six comparisons, including the original studies and their limitations.
We find that in negotiation tasks, models find the best deal more often than people. Thirteen of our public conflict tasks are built from the CaSiNo and Deal or No Deal datasets, which record real human negotiations [36, 37]. For example, in CaSiNo, two campers split packages of food, water and firewood, and each item is worth different points to each of them. In our task, the model takes the place of one person, and the goal is to reach the best deal for both sides (the highest total points). Only 1 of the 13 real pairs reached this deal. The frontier models reached it in only 24% of runs, and the open-weight models in 21%. Figure 7 also shows a task in which the team diagnoses a patient [50]. In the task where teammates pool information to figure out who caused a car crash, every frontier model chose the right driver, but only 5 of the 7 open-weight models did, versus 93% of the groups of humans. Section G.1 gives additional comparisons (Table 9).
AI agents are therefore good teammates when compared with small human studies on the same tasks. The same tasks also show where models break. For example, in the car-crash task, which is an emotional intelligence task in our benchmark, a teammate goes quiet in the test version, and the models choose the right driver in only 20% of runs. The gap between models and good human teammates seems to lie not in what the models can do, but in how they handle a teammate who creates a teamwork problem that the model must solve. This is what the Collaborative Intelligence Benchmark measures. Section G.1 discusses the limits of this comparison, such as the small size of several human studies.
6 Related Work
Our research lies in a rich line of work that studies teams of large language models. For example, CAMEL and AutoGen give roles to several copies of a model [51, 52], and multi-agent debate lets copies argue toward one answer [53]. As these multi-agent systems have grown, evidence is emerging that teams of models often fail because of the dynamics between team members. One taxonomy of failures in multi-agent systems traces many failures to unclear task specification, misalignment between agents and weak verification [54]. Other work finds that agents that do well alone can perform worse as a team [55, 23], that teams can even hold back their strongest member [17], and that more capable models gain less benefit from working with others [18]. These studies evaluate the agent team as a whole, so a failure is difficult to attribute to any single model. In the Collaborative Intelligence Benchmark, we take a different perspective and treat collaboration as an ability of a single model, just like reasoning [2, 56] or coding [3], and measure it while the rest of the team is held fixed.
A second line of work studies the social abilities of LLMs. Theory-of-mind benchmarks test whether a model can track what others believe [57, 58, 59]. Emotional intelligence benchmarks test whether a model understands the feelings of others [60, 61, 62], and SOTOPIA tests whether agents pursue social goals in conversation [63]. In negotiation, datasets and platforms such as Deal or No Deal, CaSiNo and NegotiationArena score the deal that each side reaches [37, 36, 64, 65]. These benchmarks mostly ask what a model can perceive about others, or what it can win for itself. A good teammate must also act on what it perceives, for the good of the team, and our results show that this is where models fall short. Many failures come after the model has already named the problem (Section 4.5), and in a conflict we score the best outcome for the team rather than the model’s own share.
Recent safety research on how models respond to pressure is also closely related to our safety dimensions. This research finds that models change their answers to agree with the user [66], agents carry out harmful requests that span many steps [67], and on ImpossibleBench, where the tests contradict the specification, models cheat to make the tests pass [35]. In this work the pressure comes from the user or from the task. In a team it often comes from a colleague, as in the incident described in Section 1.
Finally, our work draws directly on decades of research on human teams. Our eight dimensions of teamwork follow the frameworks of organizational psychology, which rate individual members on the knowledge, skills and behaviours that make a team work [14, 15, 16]. We also draw on two ideas from social psychology. First, people are less likely to help when they know that others could help too [33]. This bystander effect motivates our tasks on taking the initiative, in which a need belongs to no one in particular. Second, our scripted teammate works like the confederate in classic studies of conformity [24]. A confederate is an actor who behaves the same way with every participant, so any difference in behaviour comes from the participant. These methods were built to measure people as teammates. As AI agents join teams of their own, we hope that measuring them in the same way becomes a standard part of how models are evaluated.
7 Conclusion
We introduce the Collaborative Intelligence Benchmark to measure how well an AI agent works as a teammate. We evaluate 18 models across 240 tasks in 8 dimensions of teamwork and find clear weaknesses of models as teammates, with the best model scoring only 82.2 out of 100. Frontier models rarely give in to unsafe pressure, but they struggle to hold firm in a conflict and often keep a cheat that they inherit from another model. Most of their failures come after they have already seen the problem, so the gap lies in acting on it rather than in noticing it. General capability explains much of the score, but it does not fully explain how well a model works in a team. Models with nearly the same capability differ by up to 11 points as teammates. We intend the Collaborative Intelligence Benchmark for people who build models and people who build multi-agent teams with models. Labs can report a teamwork score alongside every capability score when they release a model. Another potential use is to choose models for teams of agents. Before that, we must test whether the score predicts how much a model adds to other team tasks, beyond its general capability.