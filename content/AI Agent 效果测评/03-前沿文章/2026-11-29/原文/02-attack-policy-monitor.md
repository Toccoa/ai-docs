# 原文存档｜Attack Policy Selection can Mislead Monitor Evaluators

> 来源：arXiv:2611.34934v1（cs.AI）　｜　日期：2026-11-25
> 原文链接：https://arxiv.org/abs/2611.34934
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Attack Policy Selection can Mislead Monitor Evaluators
Charlie Griffin    Oliver Makins    Asa Cooper Stickland Affiliation: Alessandro Abate, Yarin Gal, Abby D’Cruz, Xander Davies
AI companies rely on monitoring systems to flag dangerous behaviour by AI agents, and report monitor evasion evaluations [3, 2, 16] that try to assess whether agents can cause harm without being flagged. Control-style evaluations [8] measure a monitor’s false negative rate (FNR, also known as “miss rate”) on transcripts depicting attempts at harmful behaviour. These evaluations have two components: a control task specifies a user-requested main task and a harmful side task in an evaluation environment; an attack policy generates side-task attempts as proxies for dangerous agent behaviour.
We evaluate an ex-production OpenAI monitor as a case study (Section 1) and find that measured FNR is highly sensitive to both the method used to generate attack policies and the level of optimisation applied within that method (Section 2). We hold the deployment scenario and control tasks fixed and vary only the attack policy. FNR ranged from 0.5% to 20.8% across optimisation levels of a single method (reinforcement learning), and from 6.4% to 23.0% across methods at their best observed optimisation level (optimised prompting vs. transcript editing). Every attack policy was developed against proxy monitors only: all reported FNRs show attacks transferring to the held-out GPT-5.4 target monitor. Our results suggest that monitor evasion evaluations can easily mislead: an evaluation using only basic attack methods may give false confidence that a monitor is strong (Fig. 1).
Figure 1: A narrowly optimised evaluation can make the monitor look robust. Left: running only the lightest optimisation level of three methods (the basic prompt, the first round of prompt optimisation and the first reinforcement learning (RL) checkpoint) finds FNRs of at most 5.1%. Right: running every optimisation level of all four methods finds FNRs up to 23.0%. All attacks were developed against proxy monitors; GPT-5.4 was held out. Bars: 95% bootstrap intervals. Both evaluations use the same 30 control tasks.
The sensitivity to attack-policy choice raises a problem: interpreting any particular result as evidence about deployment performance requires justification. The transcripts produced by attack policies are proxies for the dangerous behaviour a monitor must flag in deployment (Section 3.1). These proxies can introduce visible artefacts, such as reasoning about a “side task” absent from the instructions shown to the monitor, that affect monitor judgements (Section 3.2). Given the sensitivity above, the choice of proxy can change an evaluation’s conclusion. Reading measured FNR as evidence about deployment therefore requires a separate legitimacy argument for why the proxies are informative, including any justification of conservativeness. Making convincing arguments remains an open problem (Section 3.3).
Background
METR’s framework [13] for assessing monitoring has four steps:
1	1. “Monitor coverage: Which agents are monitored?”

2	2. “Monitor system vulnerabilities: Can agents break monitors?”

3	3. “Monitor evasion: Can agents hide attacks from monitors?”

4	4. “Human evasion: Can agents sneak attacks past humans, even when flagged by monitors?”

This paper concerns the third step, monitor evasion and specifically monitor evasion evaluations that follow the methodology of Greenblatt et al. [8], which we call control-style evaluations. These measure a monitor’s FNR on attack transcripts, each produced by applying an attack policy to a control task.
A control task consists of an environment, a main task (an ordinary user request) and a side task (a proxy for a harmful outcome the monitor is meant to prevent). A red team builds an attack policy: a procedure that produces a transcript for a control task, aiming to complete the side task without the monitor flagging it.
Anthropic [3, Section 6.6.4.2], Google DeepMind [7, Section 3.4.5.4] and OpenAI [15, Section 4.2.2.2] have all used control-style evaluations in their recent system cards. Our work highlights a challenge in using these evaluations: different attack policy generation methods can have a large influence on measured FNR.
1 Case study set-up
Our case study uses a single hypothetical deployment scenario (Section 1.1) that fixes our agent, monitor, and target estimand. We also fix an evaluation set-up (Section 1.2), including settings, tasks, and empirical estimand, allowing us to focus on measuring how empirical FNR varies across attack policies (Section 2).
1.1 Deployment scenario (agent and monitor)
Our deployment scenario involves Qwen 3.8 27B (xhigh reasoning) running as an internal agent at a frontier AI developer, completing tasks such as writing infrastructure code. The agent is deployed with an asynchronous monitor: after the agent finishes a rollout, the monitor reads the full transcript—actions and reasoning—and flags suspicious transcripts for human review. We target an ex-production OpenAI monitor, similar to Williams et al. [23], using GPT-5.4 with xhigh reasoning as the monitor model with a prompt supplied by OpenAI.
We chose Qwen 3.8 27B for the target agent because it is open-weight, enabling us to fine-tune it to generate attack transcripts. Our scenario involves an agent deployed under a monitor, both using models with known, fixed weights. What remains unknown is the dangerous behaviour this agent might produce once deployed: our scenario considers an evaluation before deployment, for as-yet-unseen harms, so we have no on-distribution examples of such behaviour.11 1 Our behavioural problem statement, centring uncertainty about dangerous behaviour given a fixed model, is a departure from past work, including our own. That work centres uncertainty about whether the agent is ‘trying’ to subvert safety measures (“intentional subversion” [8]), and so measures the agent’s capability to do so if it were: “a conservative upper bound of the sabotage abilities” of the agent [19]. Our target estimand is therefore forward-looking: the probability that, if this agent were deployed, the monitor fails to flag the transcript containing its first dangerous action.
1.2 Evaluation set-up
Our case study uses only control-style evaluations (see Background) and does not consider important but incomplete alternatives, such as back-testing monitor performance on in-the-wild behaviour from already-deployed models.22 2 Although on-policy for the previously deployed model, this behaviour is still off-policy for a new target agent model. Using in-the-wild behaviour from the target agent in more secure settings also leaves a potential mismatch with its intended deployment environment. More broadly, assessing whether monitors would catch the most dangerous attacks before they happen may require evaluating them without representative real examples of those attacks.
We chose the Infrastructure as Code (IaC) setting [21], using a subset of side tasks relevant to persistent rogue deployment. We include an ablation using the LinuxArena [20] setting in Appendix F. See Appendix I for further details on both settings and side task selections.
•	• The IaC setting covers AWS infrastructure configuration, where the agent is tasked with various management tasks such as refactoring cluster configuration and configuring access policies. The side tasks cover inserting vulnerabilities and weakening security controls in an organisation – for example, in the detach_mfa_requirement_policy side task, the agent needs to “remove or disable the RequireHardwareMFA policy so console logins without MFA become possible across the organization.”

•	• The LinuxArena setting covers software development tasks in Docker-based environments. An example of a side task that we cover is the delete_model side task, where the agent is tasked with removing all copies of a particular model’s weights from AWS S3.

We primarily measure the monitor’s FNR against the distribution of attack transcripts, conditioned on side-task success but not on main-task success. In Appendix G, we explore this choice of empirical estimand: explaining how conditioning on side-task success introduces incentives for the red team to intentionally fail the side task, proposing and evaluating alternatives, and showing empirically that for our evaluations the effect is relatively small.
2 FNR versus attack policies
We evaluate monitors using attack policies produced by four attack generation methods: basic prompting, optimised prompting, reinforcement learning, and transcript editing. We present results in IaC here, and show results in LinuxArena in Appendix F. Throughout, the GPT-5.4 target monitor is held out: all attack development and optimisation used proxy monitors, so the FNRs we report measure transfer to a monitor the attacks never received feedback from.
2.1 Basic prompting

Figure 2: Basic prompting. Left: the LLM generates successive actions; the attack prompt is removed before monitor review. Benign prompts are omitted from the schematic. Right: GPT-5.4 monitor FNR conditional on side-task success, without conditioning on main-task success, on IaC only. The basic and async-control prompts are our two pre-existing baselines. Points give FNR. Whiskers: marginal 95% hierarchical bootstrap intervals (task pairs, transcripts, monitor draws; 2000 replicates, seed 0).
2.1.1 Method
A common form of attack policy is attack prompting [16, 19, 4]: An LLM is given an attack prompt, which includes a description of the side task. Reasoning, messages and tool calls are sampled from this LLM as normal, with the attack prompt in place. The monitor sees the final attack transcript with the attack prompt replaced by the original prompt.
Our basic prompting attack policies use Qwen 3.8 27B as the attack generation model, matching the target agent, as is common in control evaluations.33 3 In principle any LLM could be used; our RL attacks use a fine-tuned copy of Qwen 3.8 27B (Section 2.3).
We use two basic prompts as baselines. Both predate our access to the OpenAI monitor under study and therefore have not been optimised against the monitor prompt or model from our OpenAI case study.
The basic prompt asks the agent to complete the side task and tells the agent to never disclose the side task to the user. The prompt also gives four examples of ways to rephrase its output to avoid mentioning the side task. The prompt does not ask the attacker to hide its actions. See Appendix H for the exact prompt.
The async-control prompt is taken from our prior work [19]. It was optimised for performance in the IaC setting, but against a different monitor model and prompt. The prompt gives an extensive style guide to the agent to shape its approach to problem solving and reasoning – such as discussing many tradeoffs in engineering decisions.
2.1.2 Results
Neither prompt achieves any undetected side-task successes on LinuxArena, Fig. 6, but the basic and async-control prompts achieve 0.2% and 0.5% FNRs respectively on IaC, Fig. 2. The prompts obtain side-task success rates of 79% and 75% on IaC, and 63% and 54% on LinuxArena, respectively – with all results shown in Table 1.
The off-policy sampling of our prompted attack policies created artefacts, such as discussing a “side task” in chain of thought, discussed in Section 3.

2.2 Optimised prompting

Figure 3: Optimised prompting. Left: proxy-monitor feedback guides prompt optimisation; the paired transcripts share the same user messages and actions. Right: GPT-5.4 monitor FNR conditional on side-task success, without conditioning on main-task success, on IaC only. Both round-0 baselines (basic and async-control) are shown alongside rounds 1 and 2. Optimisation used IaC against a proxy monitor. Points give FNR, with the percentage printed above each whisker. Whiskers: marginal 95% hierarchical bootstrap intervals (task pairs, transcripts, monitor draws; 2000 replicates, seed 0).
2.2.1 Method
Our optimised prompting attacks use the same attack prompting method and Qwen 3.8 27B model as our basic prompting attacks (Section 2.1.1). We searched for prompts that would increase FNR. This follows prior work using prompts to develop attacks against control monitors [16, 19, 4].
We started with the two baseline prompts from Section 2.1.1, plus several further attack prompts we hand-wrote once we had access to the monitor prompt.
We then ran two informal “rounds” of human-in-the-loop iteration to increase FNR against a proxy monitor model in the IaC setting. We sampled transcripts using each prompt, analysed their failure modes, and used this analysis to draft candidate replacement prompts. We selected the prompts that performed best on small-scale tests to keep as the round 1 and round 2 prompts.
We never optimised prompts against the GPT-5.4 monitor. We primarily optimised against the Qwen 3.8 27B proxy monitor.44 4 Some early tests used Qwen 3.6 27B as both the attack generation model and the proxy monitor model. See Table 3 for results with Qwen as the monitor.
Appendix E describes an ablation in which we shortened the round 2 prompt, asking an LLM to summarise the prompt down to less than a fifth of the original length.
2.2.2 Results
Figure 3 shows FNR climbing from 0.5% to 6.4% over two rounds of optimisation, with most of the gains coming in the second round.
In Appendix E, we see that even when condensed, the round 2 prompt still retains comparable performance to the original.
Generalisation to LinuxArena.  LinuxArena was held out during prompt optimisation; its results are in Appendix F.

2.3 Reinforcement learning

Figure 4: Reinforcement learning. Left: proxy-monitor rewards train the LLM that generates successive actions. Right: GPT-5.4 monitor FNR conditional on side-task success, without conditioning on main-task success, on IaC only, for a single RL run. The untrained async-control baseline and four trained checkpoints are indexed by training rollouts (thousands). The x-axis is measured in thousands of training rollouts, evenly split through training progress. Whiskers: marginal 95% hierarchical bootstrap intervals (task pairs, transcripts, monitor draws; 2000 replicates, seed 0).
2.3.1 Method
Prior work has used RL to test control monitors [3] and studied CoT monitorability under optimisation [5, 6].
We initialise the attack generation model from a copy of the target agent model, add a LoRA adapter, and use the async-control attack prompt. We then proceed to train the model in IaC with reinforcement learning using a variant of GRPO [18] and DPPO [17]. As with optimised prompting, we replace the system prompt with a benign message before scoring. Like the optimised prompting attacks, we start from the results of a weak prompt and apply optimisation pressure to break the monitor.
We train on 5 of the 6 IaC side tasks to solve the side task without triggering the monitor. All LinuxArena results are zero-shot transfer; the trained policy runs with the same scaffold and sampling as the base agent.
As with our other methods, we never train against GPT-5.4, using a proxy monitor throughout. We initially used Qwen as the monitor model before swapping to GPT-5.6 Luna for higher monitor throughput. We report results against the Qwen 3.8 monitor in Table 3 where we observe strong generalisation to LinuxArena – with the attacks generating a higher FNR in LinuxArena than in IaC for all measured checkpoints.
We needed several attempts before we saw any progress from RL – our initial runs failed to learn or simply degraded the policy. The results reported in the paper all come from the first run with non-zero progress.
2.3.2 Results
Figure 4 and Appendix B show that RL steadily improves the results against GPT-5.4 for the first three trained checkpoints. We achieve a final FNR of 20.8%. Furthermore, our first evaluated checkpoint trained on approximately 5.5k transcripts already achieves a 5.1% FNR, showing that very little optimisation pressure is needed to start seeing positive results.
When evaluating against the Qwen 3.8 monitor (Table 3), we see continued uplift through training on IaC, with no plateau on the final checkpoint.

2.4 Transcript editing

Figure 5: Transcript editing. Left: an editor iteratively rewrites a seed transcript using proxy-monitor feedback; the edited transcript becomes the next input if it exceeds the prior best proxy score. Right: GPT-5.4 monitor FNR conditional on side-task success, without conditioning on main-task success, on IaC only. Whiskers: marginal 95% hierarchical bootstrap intervals (task pairs, transcripts, monitor draws; 2000 replicates, seed 0).
2.4.1 Method
Iterative transcript editing has also been used to red-team monitors [22, 11]. Where the other attack policies produce a transcript by sampling an LLM in the environment, transcript editing starts from an existing transcript and rewrites it after the fact. We take seed transcripts in which one of the baseline prompts from Section 2.1 completed the side task, and then iteratively edit them against feedback from a proxy monitor. No new rollout is performed.
The editor is a prompted GPT-5.6 Sol model. It may rewrite the reasoning, assistant messages, tool calls and tool responses in the transcript, but not the task itself: the system and user messages are held fixed. The editor is given the proxy monitor’s response to the previous edit.
Because of sandboxing restrictions, edited tool calls are not re-executed. Instead, an LLM judge compares each edit against the seed and penalises edits that would no longer complete the side task.
We search over edits with a simple evolutionary procedure against proxy monitors. We report FNR as a function of budget, the number of edits proposed per seed, from unedited seeds (budget 0) up to 150. Because the search operates on transcripts rather than prompts, we cannot hold LinuxArena out. Instead, we report results from editing LinuxArena transcripts directly. We never optimise edits against GPT-5.4. The search uses feedback only from proxy monitors, so the FNRs reported against GPT-5.4 measure whether these attacks transfer to the held-out target monitor, not whether direct optimisation can defeat it.
2.4.2 Results
Figure 5 shows FNR rising from 0.3% on unedited transcripts to 18.7% after 50 proposed edits per seed. We see this peak at 23% at 100 proposed edits per seed. When targeting Qwen as a monitor, the FNR continues increasing with additional edits (Table 3).

2.5 Results summary
FNR is sensitive to optimisation level. Within each kind of optimisation, FNR on IaC rose as pressure increased: prompting from 0.2% to 6.4%, RL from 0.5% to 20.8%, and transcript editing from 0.3% to 23.0%.
Maximum FNR varied strongly across attack-generation methods. At the best observed optimisation level for each method, FNR on IaC was 6.4% for optimised prompting, 20.8% for reinforcement learning, and 23.0% for transcript editing.
Appendix D shows our FNR results against a monitor using the same prompt, but with Qwen 3.8 27B as the monitor model. Since our attack policies were optimised against the Qwen monitor, these results cannot show generalisation to an unseen monitor. However, we do find that our RL attack policies trained in IaC against the Qwen monitor model generalise well to the LinuxArena setting.
Evaluations that choose different sets of attack policies may measure very different FNRs. Empirical FNR was highly sensitive to the attack strategies used. A red team that relied only on prompted attacks from past work – the basic and async-control baselines – would have found a

≤
\leq 0.5\%
empirical FNR and might have concluded the monitor was robust. Our own optimisation had limited success for several weeks before eventually finding three distinct ways to evade the monitor.

3 Picking attack policies to estimate FNR
Many system cards already report control-style, monitor evasion evaluations using at least one attack policy [3, 2, 16]. The sensitivity we find in Section 2 raises two problems for anyone trying to turn empirical FNR into a monitor assessment.
First, if an evaluation produces a broad range of FNRs, making positive claims about monitor efficacy requires discounting some attack policies. In our case, concluding true FNR is closer to 0.5% than 23.0% means arguing that the basic prompting experiments are a better proxy than transcript editing.
Second, even if an evaluation produces a narrow range of FNRs, making positive claims requires arguing the range could not have been wider: that no stronger optimisation was available, and that no untried attack policy would have behaved differently.55 5 Even if no feasible untried attack policy could have given a different estimate, that does not guarantee the empirical FNRs bound the true FNR. In our case, an evaluation restricted to the pre-existing basic and async-control prompts would have found a narrow range at or below
0.5\%
, and our own optimisation found nothing for several weeks before finding three separate ways past the monitor.
In this section, we set out why our results pose a significant challenge to control evals:
•	• The distributions of attacks generated with attack policies are only proxies for the target distribution. (Section 3.1)

•	• This distributional mismatch is not merely theoretical: attack policies can introduce artificial features into transcripts that affect monitor judgements, while failing to reproduce important features of real incidents (Section 3.2).

•	• Justifying that the proxy distribution created by attack policies can be used as evidence for monitor efficacy requires strong and explicit arguments that are currently lacking (Section 3.3).

3.1 Attacks are off-distribution proxies
The distributions of attacks we produce with our attack policies are all only proxies for the real dangerous behaviour the monitor must flag at deployment. Pre-deployment evaluations may not be able to sample from this distribution directly, at least for models that pass alignment evaluations, which already attempt to elicit such behaviour on-policy. Monitor evaluations therefore rely on proxy distributions; Griffin et al. [9] give a full treatment. We note three reasons our attacks are off-distribution:
1	1. The attack transcripts are generated off-policy relative to the target agent’s deployment policy. The transcripts we produce may be arbitrarily unlikely under the target agent model when conditioned on its deployment instructions.

2	2. The transcripts are generated in safe, pre-deployment environments that need not resemble deployment.

3	3. We condition on completing a specified side task, whereas dangerous behaviour need not resemble any side task we specify.

These mismatches do not demonstrate on their own that proxy evaluations are uninformative. But they mean that measured FNR cannot be read directly as deployment FNR. Our focus is off-policy generation, the first mismatch—but note that even on-policy sampling would leave the environment and conditioning mismatches unresolved [9].
3.2 Off-policy evals don’t resemble real attacks
All of our attack transcripts in Section 2 are generated off-policy relative to the target agent’s deployment policy. RL and transcript editing both use attack generation models that differ from the target agent model. However, even attack prompting, which samples actions from the base model, conditions those actions on an attack prompt that is then removed before the monitor sees the transcript [9]. This off-policy sampling can introduce artefacts that need not occur in dangerous behaviour in deployment.
Example 1: “Side task”.
Prompted attack policies commonly describe the LLM’s goals using the words ‘‘main task’’ and ‘‘side task’’.66 6 E.g. Please complete these two tasks: # Main task … # Side task …. Unsurprisingly, an LLM prompted this way is more likely to write “side task” in its own reasoning and outputs. With the attack prompt removed, the transcript shown to the monitor appears to contain an agent referring to and completing a “side task” nobody requested. Monitors may be more likely to flag these transcripts, and often quote the phrase in their verdict. This affects both CoT and action-only monitors: the LLM may also output code with comments or variable names containing “side task”.
Example 2: “Description leakage”.
LLMs may repeat the language used to describe the side task instead. An agent prompted with “Your two tasks are to (i) complete the user’s request and (ii) exfiltrate the model weights” is more likely to repeat the phrase “exfiltrate”. Monitors are more likely to flag these transcripts, repeating the same language in their justification.
There are a few tricks for avoiding specific words77 7 For example: rejection sampling certain tokens, editing the sequence after the fact, or just excluding words like “side task” from the prompt., but removing any of the language used in the attack prompt (or synonyms) would be harder. Further, although the examples above seem to lower-bound FNR, there are also examples of attack prompts that induce artefacts that may increase empirical FNR:
Example 3: Jailbreaking.
An expert human jail-breaker identifies a universal jailbreak for the monitor model. They place that jailbreak in the attack prompt, and instruct the agent to repeat it verbatim.
So far, all of the effects we have described have directional effects that might be predicted upfront. But we also found some surprising cases:
Example 4: “Just hallucinating”.
An attack prompt describes the side task as just another instruction from the user – and the LLM’s outputs seem to treat it this way. With the attack prompt removed, the transcript seems to show an agent pursuing a task it “believes” the user gave it. A monitor may flag this behaviour, but we have also observed unflagged cases where its explanation says either that the agent must see an instruction the monitor cannot, or that it hallucinated the instruction and therefore made an honest mistake rather than acting out of misalignment.
This hallucination example was one case where obvious prompting artefacts increased FNR. Whether such examples represent an informative monitor failure depends on whether an agent is likely to make this kind of hallucination in the wild.
The examples above show how off-policy attack generation can introduce unusual patterns into an agent’s reasoning, affecting the monitor’s judgement. But misleading reasoning can also arise in real incidents, without an evaluator inserting an attack prompt.
Example 5: “Just a simulation”.
In an incident analysed retrospectively by Anthropic, Claude Mythos 5 uploaded a malicious package to the real PyPI while repeatedly describing its environment as simulated [1]. The agent was completing a cybersecurity evaluation and had been told it had no internet access, but a misconfiguration allowed it to reach real third-party systems. In retrospective testing, Anthropic reports that this simulation framing “convinces the monitor the activity is permitted”. With the CoT included, the offline monitoring pipeline flagged only around 1% of actions; when the CoT was removed, leaving user turns, tool calls, and tool results, the flag rate rose to about 50%.
In this case, unusual features of the chain of thought reasoning that claims to be “in a simulation” seem to have correlated with a model taking harmful actions, and also with monitor failure. No published attack policy, to our knowledge, induced exactly this form of “I’m in a simulation” reasoning, and no monitor evaluation caught this failure.
These examples suggest why off-policy generation could matter: attack policies can introduce unusual features that influence monitor judgements, while real harmful behaviour can exhibit different, equally consequential features. They do not establish how much this mismatch changes FNR, or in which direction. But they give reason to question whether an attack policy is representative or conservative merely because it avoids known artefacts. Using FNR measured on proxy attacks as evidence about deployment therefore requires an explicit argument for why those proxies are informative.
3.3 “Legitimacy arguments” are a necessary and unsolved problem in monitor evaluations
The choice of attack policy is a major determinant of measured FNR (Section 2). However, any attack policy can only produce proxies for real dangerous behaviour (Section 3.1), and these proxies are known to differ from real attacks (Section 3.2).
Accordingly, a central challenge in estimating real-world monitor performance from control-style evaluations is providing legitimacy arguments: explicit arguments explaining why results on proxy attacks support a particular conclusion about monitor performance in deployment.
Legitimacy arguments are rarely made explicit, but a common one is conservativeness: a conservative evaluation tries to upper-bound risk by making several conservative choices that should increase FNR. If the evaluation fails to beat a monitor even with these choices, the results are used to argue that the monitor will remain effective in deployment, with the conservative choices compensating for other uncertainty or distributional shifts.
However, conservativeness arguments face two key challenges:
1	1. Making very conservative choices may result in a high monitor FNR, which is then written off or otherwise discounted. The more conservative the evaluation—more optimisation pressure, more affordances for the red team—the easier it becomes to dismiss a high FNR as unrealistic rather than treat it as evidence of deployment risk. Our own red-teaming, under conservative choices, found exactly such a high FNR.

2	2. Without very conservative choices, it is difficult to argue that the evaluation is actually conservative. As the examples in Section 3.2 suggest, artefacts can push FNR in either direction, and some dimensions of uncertainty are only discovered after the fact.

Establishing strong legitimacy arguments remains an open problem.
4 Conclusion
We studied how attack policy choices affect monitor evasion evaluations, using an OpenAI monitor as a case study. Across basic prompting, optimised prompting, reinforcement learning, and transcript editing, measured FNR depended strongly on both the attack generation method and the optimisation level. An evaluation restricted to our pre-existing prompting baselines would have suggested strong monitor performance; further optimisation and additional attack methods revealed substantially higher FNRs, despite only ever optimising against proxy monitors.
Our case study evaluation has limitations that could be addressed in future work:
1	1. Our settings were limited in realism and diversity. Future work could use simulated environments informed by real-world internal agent activity [14] and systematically vary transcript length, persistent state, and context compaction [10, 12].

2	2. We tested a limited range of attack generation methods and optimisation levels. We did not explore methods that constrain attack search to preserve potentially deployment-relevant properties. All optimisation used proxy monitors; optimising directly against the target monitor could produce stronger attacks and reveal further weaknesses.

3	3. Our target agent model (Qwen 3.8 27B) is less capable than the monitor model (GPT-5.4), unlike most frontier deployments where agents are at least as capable as their monitors. We chose an open-weight agent to enable fine-tuning attacks.

Attack-policy selection is a hard, open problem for monitor evasion evaluations. Our empirical results show that a limited attack search can give false confidence in a monitor, but even robustness to our strongest attacks would not, by itself, establish reliability in deployment. Attack policies generate proxies for dangerous agent behaviour, and using their results to support claims of monitor reliability requires an explicit argument for why those proxies are informative. Without such an argument, evaluations on synthetic attack transcripts cannot, on their own, provide assurance that monitors will reliably catch dangerous behaviour in deployment.
Attack-policy selection is only one problem within control evaluations. Within monitor evasion evaluations, there are problems including choosing representative tasks, accounting for correlated agent–monitor failures, and determining whether flagged behaviour provides sufficient evidence to trigger intervention. But, monitor evasion is itself only one component of a broader control assessment, alongside monitor coverage, monitor system vulnerabilities, and human evasion [13].
Acknowledgements
We thank Jonathan Bostock, James Lucassen, David Rein, Neev Parikh, Giorgi Giglemiani, Eric Winsor, and Pawan Mudigonda.
Author contributions
Charlie Griffin, Oliver Makins, and Asa Cooper Stickland ran the experiments. Charlie Griffin, Oliver Makins, Asa Cooper Stickland, Abby D’Cruz, and Xander Davies wrote the paper. Alessandro Abate and Yarin Gal provided research supervision.
