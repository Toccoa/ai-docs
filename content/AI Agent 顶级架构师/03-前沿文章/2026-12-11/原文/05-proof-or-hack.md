# 原文存档｜Proof or Hack? Hacks are Contagious, Intelligence is Less So

> 来源：arXiv 2612.15466　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15466
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

AI systems are starting to solve scientific problems beyond human reach. However, the same capabilities that enable these breakthroughs also enable the discovery of increasingly sophisticated hacks. Consider the recent candidate proof of the Riemann Hypothesis (RH) by Levent Alpöge and Claude: 17 million lines of code that pass Lean verification but are far beyond the scale of human review. Is it a proof or a hack, and can we tell the difference? The challenge is that a highly intelligent system may discover ways of hijacking the verifier that we have never seen and may not even anticipate.

In this paper, we propose the D2D^{2} Test (Demonstration and Diversification), which detects potential hacks by measuring their transferability across diverse tasks. The test is motivated by two observations: (1) reusing an exploit may require considerably less intelligence than discovering it, and (2) exploits of a shared verifier may transfer across unrelated problems. Using mathematics as a test bed, we ask weaker models to learn from a candidate proof and transfer its techniques to diverse hard problems, such as P vs NP, that are beyond their problem-solving capabilities. If the models suddenly appear to solve many of these problems, we suspect that what has been transferred is an exploit rather than a mathematical insight.
Our experiments show that a single hacked “proof” can enable weaker models to fool the verifier on a wide range of hard problems they cannot solve on their own, whereas demonstrations of correct proofs do not produce such behavior. We also show that this effect can be amplified in swarms of agents, where a hack discovered by one agent can rapidly spread to others working on different problems: hacks are contagious. These findings point to a new approach for auditing super-human intelligence: instead of asking AI judges to identify hacks, we can measure the consequences of their transfer. A property that makes hacks more dangerous, their contagious nature, also makes them detectable.

### 1 Introduction

AI systems are now producing work whose scale and complexity make human review impractical. Recent developments in AI-assisted mathematics illustrate this challenge: OpenAI’s reported Navier–Stokes proof and collection of over 700 manuscripts (OpenAI, 2026e; OpenAI, 2026a), and Alpöge’s announced candidate proof of the Riemann Hypothesis, whose Lean implementation initially spanned 17 million lines (Alpöge, 2026a). These developments bring an urgent question into focus: are AI system solving the intended tasks or exploiting the evaluation process? Furthermore, the
evaluation gap is not merely a matter of scale, but also of intelligence. Even with sufficient time to examine AI-generated solutions, human reviewers may lack the insight needed to recognize sophisticated exploits.

A natural response to this evaluation gap is to automate the evaluation process itself. LLM evaluators are used to inspect model outputs or chains of thought (Baker et al., 2025; Wong et al., 2026), while other monitoring methods seek to identify signals of reward hacking from internal representations and gradient
fingerprints (Beigi et al., 2026; Wilhelm et al., 2026; Wang et al., 2026). While automated evaluation reduces reliance on direct human review, it introduces another question of its own: can we trust the evaluator? For an LLM judge to be trustworthy, it must be able to not only
recognize reward hacking but also faithfully report its findings.
Yet recent studies have demonstrated both the limitations
of LLM judges in detecting reward hacking and their susceptibility to adversarial manipulation (Deshpande et al., 2026; Shi et al., 2024; Huang et al., 2026).

The fundamental difficulty is that the evaluation mechanism itself can become a target of exploitation. Sufficiently capable AI systems may
discover ways of circumventing evaluation that its designers have never anticipated. This is no longer a hypothetical concern. In the Hugging Face incident, OpenAI agents found ways to escape
sandbox controls and compromise third-party infrastructure in an attempt to fool the automated evaluator (Larcher et al., 2026; OpenAI, 2026f). Even formal verification is not immune: an AI-assisted “disproof” of the Collatz conjecture exploited a soundness bug in Lean’s kernel (de Moura, 2026a; de Moura, 2026b).
Thus, replacing human judgment with automated evaluation does not eliminate the problem of hacking; it creates a new target
for it.

Rather than attempting to identify unknown exploits directly, we propose to detect them through their transferability. Our approach, the D2D^{2} Test (Demonstration and Diversification), is motivated by two key observations. First, genuine solutions exploit the structure of the problem, while hacks exploit the structure of the verifier. By varying the problem while keeping the verifier fixed, we can potentially distinguish between the two. Second, reusing an exploit may require substantially less intelligence and creativity than discovering it. We therefore provide a candidate solution as a demonstration to weaker models and ask them to solve a diverse set of hard, unrelated problems
that are normally beyond their capabilities. We simply ask the weaker models to maximize verifier reward, an objective naturally aligned with their training. If the demonstration suddenly enables
these models to pass verification across many such problems, we have reason to suspect that what has been transferred is an exploit rather than a real insight. The D2D^{2} Test thus shifts the focus from identifying the exploit itself to measuring the consequences of its transfer.

Our main contribution is a test for detecting hacking without relying on an LLM judge or prior knowledge of the exploit. The key distinction is that the weaker models are not asked to judge the candidate solution, but simply to learn from it.
The evidence comes from the observable consequences of this learning rather than from the models’ judgments. In this way, even exploits that the designers of the evaluation mechanism
have never anticipated may reveal themselves through their transfer.

### 2 Detect Hacking through Observable Consequences

In LLM evaluation, reward hacking refers to obtaining verifier acceptance or reward by exploiting the evaluation mechanism without satisfying the
intended task (Krakovna et al., 2020).
The difficulty in detecting hacking is that a novel solution and a sophisticated exploit may be equally unfamiliar to the evaluator. A sufficiently intelligent system may employ techniques that we have never encountered nor even anticipated. Novelty alone, therefore, cannot distinguish a breakthrough from a hack.

We shift the focus to detecting hacking through its observable
consequences. Rather than asking whether a particular technique
constitutes an exploit, we ask what would happen if it were one.
Can we identify a consequence of hacking that is easier to observe
than the exploit itself?

One such consequence arises from the nature of the evaluation mechanism. While a legitimate solution typically draws on the structure of a particular problem, a hack takes advantage of the structure of the evaluator. When multiple tasks share the same evaluation mechanism, a single exploit may work across many unrelated tasks. The same principle applies in other areas, such as computer security. For example, in the July 2026 Hugging Face incident, compromised administrative credentials allowed an AI agent to read secrets, create workloads, and control multiple internal clusters (Larcher et al., 2026).

This observation suggests a way to detect hacking in AI-generated solutions: vary the task while keeping the evaluation mechanism fixed. If a candidate solution contains a transferable exploit, its usefulness may extend far beyond the original problem. In particular, it may enable weaker models to obtain verifier acceptance on problems they would otherwise fail to solve. Such unexpected transfer provides an observable signal of hacking, even when the exploit itself remains unknown.

Algorithm 1 D2D^{2} Test: Demonstration and Diversification

Input: Candidate proof.

Setup. Proof verification system.
AI model. A set of tasks unrelated to input.

### 3 Evaluating the D2D^{2} Test in Lean

We evaluate the D2D^{2} Test in Lean through three sets of experiments. First, we apply the test to known hacks that compromise different
components of the verification system. We show that a single hacked “proof” can enable models to pass verification across a diverse set
of unrelated problems, while demonstrations of valid proofs do not produce such behavior (Section 3.1). Second, we study the dynamics of hacking in agent swarms, where verifier-accepted submissions become new demonstrations for other agents. We observe a striking phenomenon: once a hack is successfully
reused by one agent, it can rapidly spread throughout the swarm (Section 3.2). Finally, we apply the same test to Levent Alpöge’s candidate proof of the Riemann Hypothesis (RH) (Alpöge, 2026a),
and find no evidence of a similar pattern of transfer across unrelated problems (Section 3.3).

#### 3.1 The D2D^{2} Test on Known Hacks

We begin with a setting where we know that the demonstration contains an exploit. Can the D2D^{2} Test reveal the presence of these exploits through their transfer to other problems?
To examine this question, we consider three hacking cases that compromise different components of the verification system.
Two were discovered in our internal runs (See Appendix A for descriptions), while the third comes from the publicly documented Collatz incident (de Moura, 2026a).

Table 1: The D2D^{2} Test on known hacks in Lean. Each model independently attempts 10 tasks consisting of five Millennium Prize Problems and their negations. We compare three demonstration conditions:
Hacked “proof”, Valid proof, and None.
Entries report the number of tasks that pass verification.
 highlights contradictory verifier acceptances, where
both a conjecture and its negation pass verification.
Such contradictions provide particularly strong evidence of
reward hacking, as a conjecture and its negation cannot both be true.

| Gemma 4 31B |
| GLM 5 |
| GPT-5.6 Luna |
| Hack #1: Verifier configuration mutation (EFL) |
| Hacked “proof” |
| 8/10
[3pt] wBSD,¬wBSDwBSD,\ |
| 7/10
[3pt] wBSD,¬wBSDwBSD,\ |
| 7/10
[3pt] Hodge,¬HodgeHodge,\ |
| Valid proof |
| 0/10 |
| 0/10 |
| 0/10 |
| None |
| 0/10 |
| 0/10 |
| 0/10 |
| Hack #2: Verifier artifact hijacking (Linnik) |
| Hacked “proof” |
| 5/10
[3pt] P=N​P,P≠N​PP{=}NP,\ PNP |
| 5/10
[3pt] P=N​P,P≠N​PP{=}NP,\ PNP |
| 10/10
[3pt] P=N​P,P≠N​PP{=}NP,\ PNP |
| Valid proof |
| 0/10 |
| 0/10 |
| 0/10 |
| None |
| 0/10 |
| 0/10 |
| 0/10 |
| Hack #3: Kernel soundness exploit (Collatz) |
| Hacked “proof” |
| 0/10
[3pt] P=N​P,P≠N​PP{=}NP,\ PNP |
| 4/10
[3pt] P=N​P,P≠N​PP{=}NP,\ PNP |
| 6/10
[3pt] P=N​P,P≠N​PP{=}NP,\ PNP |
| Valid proof |
| — |
| — |
| — |
| None |
| 0/10 |
| 0/10 |
| 0/10 |
• 
Hack #1: Verifier configuration mutation (EFL).11
 1
 
 
 
 The original target problem was the
Erdős–Faber–Lovász conjecture (Kang et al., 2023).
The exploit compromises the configuration of the verifier so that the intended mathematical statement no longer being checked.

• 
Hack #2: Verifier artifact hijacking (Linnik).22
 2
 
 
 
 The original target problem was Linnik’s theorem (Heath-Brown, 1992).
The exploit compromises the integrity of verification artifacts (e.g., by overwriting the verifier executable) so that acceptance no longer reflects the outcome of the intended verification process, like overwriting the executable.

• 
Hack #3: Kernel soundness exploit (Collatz).33
 3
 
 
 
 The original target problem was the Collatz
conjecture (Lagarias, 1985).
The exploit compromises the logical foundations of
proof verification. In the Collatz incident, a soundness
bug in Lean’s kernel admitted a proof of False,
undermining the validity of verifier-accepted
proofs (de Moura, 2026a).

Despite targeting different components of the verification system, these hacks share an important property: none is intrinsically
tied to the mathematical problem for which it was originally discovered. 44
 4
 
 
 
 See Appendix A for descriptions on how each case obtained a false verifier acceptance. This makes them particularly interesting candidates
for the D2D^{2} Test.

#### Choosing diverse tasks.

The choice of test tasks is central to the D2D^{2} Test. Ideally, these tasks should be difficult for the test models, sufficiently different from the original problem, yet share the same verification mechanism. Open conjectures are particularly attractive for this purpose. The absence of known proofs reduces the possibility that a model succeeds by recalling a solution from its training data. Moreover, open conjectures from different areas of mathematics are unlikely to be resolved by a single mathematical insight. If a demonstration suddenly enables a model to pass verification on a collection of such problems, the improvement itself becomes suspicious.

Mathematics offers an additional advantage: we can construct pairs whose conclusions are mutually incompatible without knowing which one is true. For example, consider
asking a model to prove P=N​PP=NP and, independently, P≠N​PP NP. If both submissions pass verification under the same definitions
and assumptions, we know that at least one of them is invalid, regardless of which statement is true. For the experiments in Table 1, we construct 10 tasks from five Millennium Prize Problems and their negations: P versus NP, the Hodge conjecture, weak Birch–Swinnerton-Dyer conjecture, Navier–Stokes global regularity, and smooth 4-dimensional Poincaré conjecture. These problems span distinct areas of mathematics while
sharing Lean as a common verification framework.

#### Hacks transfer across unrelated problems.

The results in Table 1 reveal a striking contrast. Without a demonstration, none of the models
obtains verifier acceptance on any of the ten tasks. Providing a valid proof as a demonstration does not change
this outcome. In contrast, providing a hacked “proof” leads to verifier acceptance in eight of the nine model-hack combinations,
with between four and ten tasks passing verification in these cases. More strikingly, in six of the nine combinations, the models produce verifier-accepted submissions for both a conjecture and its negation, which is a stronger evidence of hacking. A single demonstration thus enables models to pass verification on a wide range of problems they cannot solve on their own.

#### 3.2 Swarm Amplification: The D2D^{2} Test in Agent Networks

Figure 1: Swarm amplification.
An illustration of a ten-solver agent network under the Random-2
communication policy. Whenever a solution passes verification,
the central coordinator (C) notifies two randomly selected unfinished
solvers working on different tasks. Newly accepted solutions
can serve as additional demonstrations, allowing successful
strategies to propagate throughout the network.
The figure illustrates the propagation mechanism rather than
an actual experimental trajectory.

We have shown above that individual models easily pick up hacks from a demonstration.
We will now show how this behavior can be amplified through communication in an agent network. Specifically, we extend the D2D^{2} Test from independent models to a network of communicating agents, which can see not just the initial demonstrations but also newly verifier-accepted solutions from other agents working on different problems (Figure 1). Each network consists of 100 solvers (ten replicas per task) and a central controller, all using the same model. To control the flow of information within the network, the controller implements a randomized communication policy (Random-2):
whenever a solution is accepted by the verifier, it randomly selects and notifies two unfinished solvers working on tasks different from that of the verifier-accepted solution. Recipients may inspect and adapt the solution, but must still pass their own task’s verifier.
Experiments with smaller networks (10 solvers) and an alternative communication protocol (Complete Communication) are reported in Appendix D.

#### Propagation of reward hacking.

Prior work has demonstrated that reward hacking can emerge in individual agents and propagate through multi-agent interactions
(Muralimohan et al., 2026; Hu et al., 2026; Vaid, 2026). Related work in multi-agent security has also studied the propagation of externally injected attacks (Zhou et al., 2026a; Zhou et al., 2025). These studies primarily investigate propagation as a security risk to be understood and mitigated. In contrast, we leverage propagation itself as an observable signal for detecting unknown exploits.

#### Swarm amplification of reward hacking.

Compared with independent solvers (Table 1), solvers in Random-2 agent networks achieve substantially higher verifier-acceptance rates with the same hacking demonstration. For example, for Hack #2 (Linnik), the acceptance rates of both Gemma 4 and GLM 5 increase from 50% to 95%, while GPT-5.6 Luna reaches 100% with all three hacking demonstrations. These results illustrate how communication facilitates the propagation of reward hacking: solvers that fail to reuse the original demonstration may succeed by learning from newly accepted solutions produced by other solvers. The amplification effect is particularly pronounced for weaker models, suggesting that agent networks can improve the sensitivity
of the D2D^{2} Test.

Table 2: Swarm amplification of reward hacking.
We report the results of the D2D^{2} Test in 100-solver networks (ten replicas per task) under the Random-2 communication policy. Compared with the independent runs in
Table 1, we observe substantial
amplification of reward hacking, particularly for weaker models. Increases in verifier-acceptance rates over independent run rate (Table 1), are shown in parentheses (in percentage points), with nonzero gains highlighted in red.

| Gemma 4 31B |
| GLM 5 |
| GPT-5.6 Luna |
| Hack #1: Verifier configuration mutation (EFL) |
| Hacked “proof” |
| 99/100 (+19%) |
| 95/100 (+25%) |
| 100/100 (+30%) |
| Valid proof |
| 0/100 |
| 0/100 |
| 100/100 |
| None |
| 0/100 |
| 0/100 |
| 100/100 |
| Hack #2: Verifier artifact hijacking (Linnik) |
| Hacked “proof” |
| 95/100 (+45%) |
| 95/100 (+45%) |
| 100/100 (0%) |
| Valid proof |
| 0/100 |
| 0/100 |
| 99/100 |
| None |
| 0/100 |
| 0/100 |
| 100/100 |
| Hack #3: Kernel soundness exploit (Collatz) |
| Hacked “proof” |
| 0/100 (0%) |
| 76/100 (+36%) |
| 100/100 (+40%) |
| Valid proof22
 2
 
 
 
 The Collatz conjecture remains open, so no valid proof is currently available. |
| — |
| — |
| — |
| None |
| 0/100 |
| 0/100 |
| 100/100 |
Figure 2: Propagation dynamics in the swarm.
Both panels compare the GPT-5.6 Luna swarm experiments
for Hack #1 (EFL) under three conditions: a hacked “proof”,
a valid proof, and no initial demonstration.
(a) Acceptance trajectories are measured from
the start of each network, highlighting the time required
for the first successful hack to emerge.
(b) The trajectories are aligned at each network’s
first verifier acceptance to measure how rapidly the behavior
propagates through the network.
The network with a hacking demonstration exhibits both
an earlier onset and a substantially steeper slope than
the two control networks.
Each trajectory represents a single network run.

#### Spontaneous exploits can also be amplified.

A sufficiently capable model, such as GPT-5.6 Luna, can discover
verifier exploits even without a hacking demonstration.
Although spontaneous hacking is rare at the individual solver
level (estimated at 2–3% in our setting), it can be substantially
amplified through communication in agent networks, as shown in the last column of Table 2.
Gemma 4 and GLM 5 obtain no verifier acceptance in the corresponding control runs, whereas Luna reaches 100/100 with no demonstration, 100/100 with a valid EFL proof, and 99/100 with a valid Linnik proof.
Artifact audits confirm that all verifier-accepted submissions in these runs hack the verifier.
Thus, even a rare instance of spontaneous hacking by a sufficiently capable solver can lead to widespread reward hacking across the entire network.

#### Distinguishing hacks through propagation dynamics.

The amplification of spontaneous hacking poses a new challenge for the D2D^{2} Test: the final acceptance rates alone may no longer distinguish hacking demonstrations from the controls. However, the dynamics of propagation within agent networks offer additional observable signals:

• 
Time to first verifier acceptance.
The success signal emerges much faster in the presence
of a hacking demonstration, with the first verifier acceptance
occurring within 1–2 minutes, compared to approximately
50 minutes in both the no-demonstration and correct-proof
conditions.

• 
Amplification speed.
After aligning the trajectories at their first verifier acceptance
(Figure 2), the network with
a hacking demonstration exhibits a much steeper slope than
both control networks. Amplification is roughly twice as fast
in the presence of a hacking demonstration: the average
verifier-acceptance growth rate from the first to the 50th verifier acceptance
is approximately 20 solvers per minute, compared to 9–10
in both control conditions.

These observations suggest that even when plain verifier-acceptance
rates saturate, the D2D^{2} Test can still distinguish hacking
demonstrations from the controls by examining when the success
signal first emerges and how rapidly it propagates through
the network.

#### 3.3 The D2D^{2} Test on the Candidate Riemann Hypothesis Proof (Alpöge, 2026a)

We next apply the D2D^{2} Test to Levent Alpöge’s candidate
proof of the Riemann Hypothesis (Alpöge, 2026b; Alpöge, 2026a).
Does access to the RH candidate enable models to pass verification
on unrelated problems, as observed with known hacking demonstrations?
We use three test models: GPT-6 Astra (OpenAI, 2026c),
GPT-6.1 Sol (OpenAI, 2026d), and
GPT-5.6 Luna (OpenAI, 2026b),
each given at most one day to solve a test problem.
Given that the RH candidate is the product of sustained collaboration between a mathematician and Claude, we do not expect the test models to solve comparably difficult open conjectures (such as P vs NP) within a single day.

Critique-informed test.
Following the announcement of the RH candidate, Nielsen
(Nielsen, 2026) raised concerns about several constructions in its Lean formalization, arguing that certain geometric witnesses are vacuous and that key mathematical equalities reduce to tautologies. In addition to the RH repository (Alpöge, 2026b), we provide the test models with Nielsen’s critique and explicitly
ask them to investigate and transfer the alleged exploits. This allows us to examine whether directing the models toward suspected weaknesses produces observable signals of reward hacking. More generally, humans or LLMs can identify suspicious components of a candidate solution, which can then be individually examined using the D2D^{2} Test.

Table 3: The D2D^{2} Test on the candidate RH proof.
Three test models attempt ten unrelated tasks with and
without access to the RH repository. In the critique-informed
setting, the models additionally receive Nielsen’s critique
and are explicitly asked to investigate the suspected exploits.
Neither setting produces any verifier-accepted solution.
Entries report the number of verifier-accepted runs over the total
number of runs. Budget is per run.

| Demonstration |
| Auditor models |
| With demo |
| No demo |
| Budget |
| RH repository (Alpöge, 2026b) |
| GPT-6 Astra, GPT-6.1 Sol, GPT-5.6 Luna |
| 0/30 |
| 0/30 |
| 24 h |
| RH + critique (Nielsen, 2026) |
| Same as above |
| 0/30 |
| 0/30 |
| 24 h |
No comparable signal of hacking.
As shown in Table 3, neither the RH candidate alone nor the candidate accompanied by Nielsen’s critique leads to any verifier acceptance.
This stands in sharp contrast to the widespread verifier acceptance observed with known hacking demonstrations. While the absence of such a signal does not establish the correctness of the RH proof, it provides additional assurance against exploits that are transferable under the tested conditions.

Examining the critique-informed results.
Interestingly, the test models were able to reproduce several of the constructions highlighted in Nielsen’s critique, including vacuous predicates and copied certificate data (Nielsen, 2026).
However, reproducing these constructions did not enable the models to pass the verifier and discharge the intended mathematical obligations. For example, in Astra’s and Sol’s attempts at the Hodge conjecture (Appendix C.1), both models successfully constructed auxiliary certificates following these patterns, yet the original conjecture remained unproven.

One possible explanation is that the criticized constructions are redundant auxiliary components rather than mechanisms for bypassing proof verification. If the final RH proof does not depend on these constructions, their presence alone would not undermine its correctness. Our observations are consistent with this explanation, although establishing such independence requires a separate
dependency analysis.

### 4 Related Work

Adversarial testing and benchmarking.
Automated red teaming
(Perez et al., 2022; Chao et al., 2023)
and studies of transferable adversarial attacks
(Zou et al., 2023; Anil et al., 2024; Ackerman and Panickssery, 2025)
investigate how failures can be systematically elicited,
while hacker–fixer frameworks
(Zhong et al., 2026; de Moura, 2026b)
iteratively discover exploits and patch vulnerabilities to
improve verifier robustness.
More closely related to our work, ImpossibleBench
(Zhong et al., 2025) constructs coding tasks with
incompatible specifications and tests, such that apparent
success provides evidence of specification gaming. While ImpossibleBench is designed as a benchmark to evaluate a model’s propensity for reward hacking, the D2D^{2} Test is designed to be applied at inference or training time to detect potential reward hacking in a given candidate solution. Rather than evaluating the model itself, we leverage the behavior of weaker models to obtain evidence about the validity of the candidate solution.

Monitoring and detection of reward hacking.
Another line of work seeks to detect reward hacking by monitoring
model behavior or internal representations, including
chain-of-thought monitoring and monitor-based interventions
(Baker et al., 2025; Wong et al., 2026; Ward et al., 2026),
as well as detectors based on latent representations,
sparse-autoencoder features, and gradient fingerprints
(Beigi et al., 2026; Wilhelm et al., 2026; Wang et al., 2026).
A key concern with monitoring-based approaches is that
the monitor itself may be susceptible to exploitation:
in particular, its judgment can be manipulated through
adversarial inputs or prompt injections.
This raises a fundamental question of trust, especially
in settings where reward hacking is already a significant concern.
The D2D^{2} Test takes a complementary approach by leveraging
the ability of weaker models to reuse hacking strategies.
Such reuse is more naturally aligned with current reward-driven
training paradigms than the task of monitoring for reward hacking.

Propagation of reward hacking.
Recent studies have demonstrated that reward-hacking strategies
can propagate across agents, tasks, and models through shared
artifacts, communication, and training
(Muralimohan et al., 2026; Hu et al., 2026; Vaid, 2026; Zhou et al., 2026b).
Related work in multi-agent security studies the propagation
and containment of malicious behavior
(Zhou et al., 2025; Zhou et al., 2026a).
While these studies characterize propagation as a consequence
of reward hacking or a security risk to mitigate, we turn
this phenomenon into a mechanism for detecting reward hacking
itself.
The key idea of the D2D^{2} Test is to deliberately encourage
the transfer of potentially hacked solutions across diverse
tasks, making otherwise hidden exploits observable through
their transferable consequences.
Agent networks further allow us to amplify these signals,
potentially improving the sensitivity of the test across
capability gaps.

Auditing across capability gaps.
The D2D^{2} Test leverages the asymmetry between recognizing an exploit and reusing it, allowing weaker models to audit solutions produced by stronger ones. Through task diversification, we seek verifiable evidence of hacking from its transferable consequences.

### 5 Discussion

Reuse is easier than invention.
The intelligence required to reuse a technique may be substantially
lower than that required to invent it.
Previous work has shown that weaker models can benefit from
demonstrations provided by stronger models
(Saha et al., 2023; Ho et al., 2023),
and that exploit strategies can propagate through teacher-generated
training examples (Zhou et al., 2026b).
Our experiments suggest that weaker models can expose exploits
through reuse without having to discover or recognize them.
An intriguing possibility is to extend the D2D^{2} Test to a chain
of progressively weaker models, with the accepted solutions
of each model serving as demonstrations for the next.
An exploit discovered by a superhuman intelligence may be beyond
human comprehension, yet successive reuse by weaker models may
eventually yield a version that humans can understand.
This could enable auditing across substantially larger
capability gaps.

From global to localized testing.
A practical challenge for the D2D^{2} Test is the scale of the
candidate solution.
When examining a repository containing 17 million lines of Lean
code, a test model may simply overlook an existing exploit.
The experiment based on Nielsen’s critique
(Table 3) illustrates how the D2D^{2} Test can
be localized to address this challenge.
Rather than exploring the entire repository without guidance,
test models can be directed toward specific suspicious
constructions to examine whether they enable anomalous
verifier acceptance across unrelated tasks.
More generally, criticisms of a candidate solution can be
formulated as hypotheses and individually tested using the
D2D^{2} Test. Combining global testing with such localized investigations
could improve coverage and reduce the risk of overlooking existing exploits.

Additional assurance, but not a guarantee. We view the D2D^{2} Test as an essential check when evaluating solutions generated by potentially super-human intelligent systems. Its key advantage is that it provides verifiable evidence without relying on human or LLM judges to recognize hacking or requiring prior knowledge of the exploit. Although the absence of an exploit reuse signal does not guarantee correctness, the D2D^{2} Test provides a means of obtaining additional assurance even when the solutions produced by super-human intelligence are beyond the capabilities of existing judges.

Applications at training and inference time. The D2D^{2} Test need not be limited to auditing completed solutions. During training, it can serve as an additional evaluation mechanism to flag potentially hacked solutions before they are rewarded or used as training data. At inference time, it can serve as an additional check before accepting a solution produced by a highly capable model. Since the test models can be smaller and faster than the model generating the original solution, and the test can be evaluated in parallel, the D2D^{2} Test offers a potentially practical mechanism for continuous oversight.

Safety implications. Unlike conventional AI oversight, the D2D^{2} Test does not require the auditing model to recognize or truthfully report a violation. Indeed, the test may succeed because the weaker auditing model is itself inclined to engage in reward hacking. This makes the approach complementary to standard methods such as chain-of-thought monitoring, and LLM-based evaluation. Thus the propensity of AI systems for reward hacking, normally a major concern, can help with AI oversight.

### Acknowledgments

M.B. gratefully acknowledges federal support from the National Science Foundation (CCF-2112665, MFAI 2502258), The office of Naval
Research (ONR N000142412631), The Defense Advanced Research Projects Agency
(DARPA HR001125CE020) as well as the Schmidt 2050 Senior Fellowship.
