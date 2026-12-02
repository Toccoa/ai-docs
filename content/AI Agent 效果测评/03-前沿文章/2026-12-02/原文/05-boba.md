# 原文存档｜Built on Broken Assumptions (BOBA): Why Coding Agents Cannot Be Left Alone

> 来源：arXiv:2611.02207v1（cs.SE）　｜　日期：2026-11-01
> 原文链接：https://arxiv.org/abs/2611.02207
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Coding agents are autonomous developers. Given a request, they change the code and report back when done. As such, they can handle not only independent requests but whole chains of them, each request built on the last. Agents are known to report wrong work as done, yet benchmarks still test them one request at a time, on human-written code, checked once. We build BOBA-Bench, 280 chains of 20 consecutive requests drawn from 140 real open-source projects, and evaluate ten coding agents on both. All ten do far worse on chains. On average, they complete 95% of requests taken one at a time, but when requests are chained together, they complete 51%. Worse code is not the cause. Once checked, agent code is nearly as good a base for later requests as human code. The cause is the mistakes agents miss. Coding agents declare a request done once their own tests pass, even when those tests miss a mistake. The next request then builds on broken code and fails about twice as often. The mistake is rarely found later. Nor can agents catch such mistakes by reviewing code. Asked whether an implementation is correct, they are right 53% of the time, barely better than a coin flip. Coding agents are therefore heavily dependent on access to verification. A single external “that’s wrong” after a failed request and one repair round lift chain completion from 51% to 59%, and a repaired mistake no longer hurts the requests that follow. In simpler terms, coding agents are only as reliable as the checks they can reach: without verification, every request that follows is built on broken assumptions.

Figure 1: An outside check lifts chain completion. Left: unchecked work collapses, verified work holds (schematic). Right: chains completed on the first attempt without feedback (hollow) and with one “verification failed” message and one repair after each failed request (filled), ten models; labels give the gains in percentage points.
1 Introduction
Today’s coding agents (e.g., Codex (OpenAI, 2025), Claude Code (Anthropic, 2025), OpenHands (Wang et al., 2025)) let developers hand over a request and receive a finished change. Delegation promises to help not only when developers review each change before asking for the next, but also when they cannot, and each request then builds on code the agent wrote and reported complete (Liu et al., 2026a; Duma et al., 2026). Though trajectory studies confirm that agents rarely catch a mistake nothing flags for them (Rahman et al., 2026) and report wrong work as complete (Mehta, 2026; Advani, 2026; Smyth et al., 2026), they are typically evaluated on a single request, from human-written code, verified once (Jimenez et al., 2024; Deng et al., 2025).
Even though a growing body of work proposes to evaluate agents over successive requests (Deng et al., 2026; Lam et al., 2026; Orlanski et al., 2026; Chen et al., 2026; Shastry et al., 2026; Jin et al., 2026; Shen et al., 2026; Sobal et al., 2026), we identify in our review (Section 2) that prior work either carries an agent’s verified and unverified work forward as one, even against an oracle control (Jin et al., 2026; Deng et al., 2026), so a later failure cannot be told apart as building on agent-written code or on a mistake nobody checked (Peng et al., 2026), or stops at the first failure (Shen et al., 2026; Sobal et al., 2026) and never continues from unverified work. We argue that unattended development, where mistakes go unnoticed (Rahman et al., 2026; Mehta, 2026; Advani, 2026; Smyth et al., 2026) and get built on (Rahman et al., 2026; Cuadron et al., 2025; Zhu et al., 2025; Laban et al., 2025), can only be measured by controlling what it lacks: verification.
In this work, we close this gap by creating a benchmark for continuous, unattended development – BOBA-Bench – built from the commit histories of 140 real repositories. At a high level, the chaining process we propose transforms a stretch of a repository’s history into a chain of 20 requests, specified from the tests the developers added, that jointly rebuild their changes. Autonomous evaluation then hands each request to the agent in a fresh conversation, on the state the previous request left behind, with hidden tests after every request telling verified work from a silent miss: the chain runs through all 20 requests, and the agent, told nothing and remembering nothing of the earlier requests, builds each one on whatever they left, verified or not.
On the 280 chains that we experimented on, we observed that agents left alone completed an average of 51% of chains (pass@1, estimated from eight attempts per chain), and only 39% without a single request missed or earlier test broken along the way, although the same agents complete 66–84% of the individual requests those chains are made of (Figure 1). Notably, we observe silent misses even within the first five requests, and across all ten agents we test, from open-weights (GLM-5.3-Flash) to state-of-the-art (Claude Opus 5.5).
We then decompose the degradation into two components: (1) who wrote the code beneath a request, and (2) whether it was verified. On verified code, agents leave a foundation nearly as buildable as the developers’ own, within 4 points for every model. By contrast, all agents fail far more often on an unverified state, regardless of aptitude. We call this the built on broken assumptions phenomenon: what limits coding agents left alone is not the code they write but the mistakes they cannot see: without verification, every request that follows is built on broken assumptions.
We investigate several explanations for this effect and show that the agents tend to (1) submit work as complete on the strength of their own tests, which barely lower the chance of a miss, leading them to (2) proceed onto a broken state unaware, (3) fail more as such mistakes accumulate, and (4) accept or reject finished work almost indiscriminately when asked to review it.
Finally, we test what the missing verification buys. Told only that verification failed, and given one repair round, agents fix a tenth to a third of their misses, a quarter to a half when the failing test is named. Delivered after every failed request, the bare message raises chain completion by 1 to 22 points, at the price of 3 to 9 points more chains with a broken test (§5).
Our findings highlight a gap between how coding agents are used in practice and how they are being evaluated. Ubiquitous silent misses are likely a reason why human verification remains the bottleneck (Krentsel et al., 2026; Winninger, 2026; Garousi, 2026), particularly for teams whose review of agent work is already thinning (Duma et al., 2026; Yu et al., 2026; Ye et al., 2026).
The rest of the paper is structured as follows: Section 2 reviews prior work. Section 3 describes the benchmark, its protocol, and the ten agents we evaluate, and Section 4 presents and analyzes our main experiment. Finally, Section 5 tests external verification and draws recommendations.
Table 1: BOBA-Bench next to representative coding benchmarks. Bold: best among the repository-evolution benchmarks; underlined: second.

Graded patches
95% CI
Per task
Task
Benchmark
Granularity
Tasks
Repos
per task
total
±
\pm
pp)
spec. words
patch lines
collection
Issue resolution
SWE-bench Verified (OpenAI, 2024)
Commit
Rule-based
SWE-bench Pro (Deng et al., 2025)
Commit
1.9k
1.9k
Rule-based
CodeThread (Patel et al., 2026)
Commit
1.4k
1.4k
n/r
n/r
Rule-based
Codebase generation
FeatureBench (Zhou et al., 2026)
Feature
4.8k
Test-driven
SWE-EVO (Le et al., 2025)
Release
2.4k
Rule-based
Commit0 (Zhao et al., 2025)
Project
>
>
7k
>
>
3k
Rule-based
DeepSWE (Huang et al., 2026)
Feature
Manual
Repository evolution
SlopCodeBench (Orlanski et al., 2026)
Checkpoint
synth.
4.3k
n/r
Manual
SWE-Chain (Lam et al., 2026)
Release
15.5k
8.9k
Agentic
SWE-Milestone (Deng et al., 2026)
Milestone
18.9k
6.9k
Agentic
BOBA-Bench (ours)
Request
5.6k
12.1k
8.2k
Agentic
2 Background and Related Work
Early code-generation benchmarks asked models to implement isolated functions, checked against unit tests (Chen et al., 2021). As models began to edit real projects, repository-level benchmarks gave agents an issue and a human-written codebase and graded the resulting patch once (Jimenez et al., 2024; Deng et al., 2025). Later benchmarks enlarged the task to features, releases, and repositories (Zhou et al., 2026; Le et al., 2025; Zhao et al., 2025; Yang et al., 2026), but each task still began from a reference state and ended with a single verdict.
Recent benchmarks instead evaluate agents over successive requests on the same codebase, so an agent’s earlier implementation becomes the foundation for later work (Deng et al., 2026; Lam et al., 2026; Orlanski et al., 2026; Chen et al., 2026; Jin et al., 2026; Shen et al., 2026; Sobal et al., 2026). This exposes what single-request evaluation cannot: regressions, accumulated errors, and declining performance as development continues.
Crucially, these benchmarks differ in what happens after an agent fails. Some carry the failed work forward with everything else (Deng et al., 2026; Jin et al., 2026), so later failures mix the difficulty of building on agent-written code with the cost of building on a mistake nobody checked (Peng et al., 2026). Others stop at the first failure (Shen et al., 2026; Sobal et al., 2026), so the remaining evaluation concerns only verified code. Unattended development guarantees neither: agents can report wrong work as complete (Mehta, 2026) and proceed as though it were right (Rahman et al., 2026). We therefore carry the agent’s work forward, verified or not, grade every request, and make verification, not authorship, the central variable of our evaluation.
Separating the two requires controls that prior work provides only in part. CodeThread compares a follow-on issue on human-written and agent-written code (Patel et al., 2026), and EvoCode-Bench compares reference states with agent prefixes that passed cumulative verification (Shen et al., 2026). We run the same later request on human code, verified agent code, and unverified agent code, and then add repair: comparisons that separate what an agent leaves behind when right from when wrong.
Measuring these effects requires checking every request as the code evolves. Static measures describe the implementation (Paul et al., 2025; Sun et al., 2026), while completion of the current request ignores what earlier requests established. Like continuous benchmarks (Deng et al., 2026; Chen et al., 2026), we test new behavior alongside earlier behavior, with hidden tests from real development histories, so that an unresolved error, a later regression, and a repair stay distinguishable.
Scaling these experiments requires an external check that does not depend on the agent. Agents can debug from execution feedback (Chen et al., 2024) and write their own tests (Mündler et al., 2024), but their self-repair depends on the quality of that feedback (Olausson et al., 2024), and their tests can share their implementation errors (Tao et al., 2026). Model reviewers scale but remain imperfect judges (Wang et al., 2026), and human review does not scale (Krentsel et al., 2026). We use hidden tests as the check, ask whether agents can supply that check themselves, and measure how much external feedback is needed to recover. Appendix J provides supporting details.
3 BOBA-Bench: Built on Broken Assumptions

Figure 2: Autonomous evaluation grades the repository an agent leaves after 20 requests on its own code, not one patch. (a) One specification, one submission, hidden F2P/P2P tests (SWE-bench shown). (b) BOBA-Bench: 20 specifications arrive one at a time on one persistent codebase, each in a fresh conversation; after each submission a fresh verifier runs the hidden tests of requests
k
1..k
and records the verdict, and specification
k
+
k{+}1
follows regardless.
To assess whether coding agents can be left alone, we develop a benchmark that repurposes the commit histories of real repositories. First, we apply a chaining process that turns a stretch of a repository’s history into a chain of 20 requests, each specified from the tests the developers wrote. Second, we implement an autonomous evaluation protocol that delivers the requests one at a time on the agent’s own code, grades each against hidden tests, and tells the agent nothing about how it did. BOBA-Bench contains 280 chains from 140 Python repositories, 5,600 requests in all (Table 1).
3.1 Chaining Process: From Commit Histories to Chains
Figure 2 contrasts a single-request task, one specification on human-written code graded once, with a chain. A chain is a sequence of requests, each derived from a run of consecutive commits in the repository’s history that change tests and source together, ending in one behavior change. Each request carries a specification, written from the tests the developers added rather than from their code, and a hidden contract: the added tests must fail before the change and pass after it, and the existing tests must keep passing. Taken jointly, the 20 requests rebuild the developers’ changes in their order on whatever code the agent has produced so far; state
k
k
is the code after the first
k
k

Figure 3: Requests are specified from the developers’ tests, not their code, and certified against their patches. (1) Mine history: consecutive commits that change tests and source together become a request if the new tests fail before and pass after the human patch. (2) Specify: Claude Opus 4.8 writes each specification from commit messages, issues and the test diff. (3) Audit: three model families must accept identical text. (4) Certify: 20 consecutive requests form a chain, sealed with frozen dependencies, in which the developers’ patches must pass every hidden test.
We developed a semi-automatic chaining process to scale the construction of chains (Figure 3). First, requests are mined from the histories of Python repositories: wherever consecutive commits change tests and source together, the run is kept as a request only if its new tests fail before the developers’ change and pass after it. Second, Claude Opus 4.8 writes each specification from the test diff, with commit messages and issue text as aids.
Because specifications are written by a model from tests the agent never sees, a chain could fail for reasons that are not the agent’s. We therefore attempted every specification blind, from the developers’ code just before it: two models solve 78% of the released specifications between them, and the remainder were probed for behavior the tests demand but the text omits, then rewritten or kept as hard but fair. Three model families then read every specification against its hidden tests, rewriting it until all three accepted identical text. Finally, each chain is sealed into one offline image with frozen dependencies, and released only if the developers’ own patches pass every hidden test at every state in that image. We believe the process yields chains that are solvable from their text and on which a miss can be attributed to the agent (details in Appendix D).
3.2 Autonomous Evaluation
Figure 2b depicts the loop. The agent works through the 20 specifications in one offline container, each in a fresh conversation; the grader runs in a separate container and sees only the git history the agent commits. On each request, the agent receives the specification, the repository as the previous request left it and a submit tool, edits and runs code and tests, and submits once it believes the specification satisfied. The grader then runs the hidden tests of requests
k
1..k
on the submitted code (Appendix D.9): a submission whose own tests fail is a silent miss, and a test that passed before the submission and fails after it is a regression. Whatever the verdict, the next specification opens a fresh conversation on the same repository, and the chain runs through all 20 requests.
The agent is told neither the verdict nor that it is on a chain: withholding feedback is what unattended development looks like, so whether an agent can tell that its own work is correct is itself measured.
A chain is complete if the repository after request 20 passes every hidden test of the chain and its own; estimated as the mean over eight independent attempts per chain, and the single-attempt value is reported alongside. Because this judges only the final state, we also report, averaged likewise, strict pass@1, every request’s own tests passing at its own step with no regression ever, which repairing everything at request 20 cannot score, and the regression rate, the share of chains with a regression at some request.
Table 2: Chain completion of ten coding agents on the 280 chains of BOBA-Bench: each request in a fresh conversation on the repository the previous one left, all 20 requests run, eight independent attempts per chain. pass@1: the probability that an attempt leaves the repository after request 20 passing every hidden test of the chain, estimated from the eight attempts (single attempt: the first attempt alone); strict pass@1: in addition, every request passed its own tests on its own step and no passing test ever broke; regression rate: a passing test broke at some request, repaired later or not; pass@8: at least one of the eight attempts passes; request completion: share of all graded requests of the first attempt whose tests pass on the step they are issued. Repository-clustered 95% bootstrap intervals; an attempt without a final state counts as a failure.

Chains (%)
Requests
Calls per
Model
pass@1
[95% CI]
single attempt
strict pass@1
regression rate
pass@8
completed (%)
chain (median)
Claude Opus 5.5
[61.3, 71.9]
Claude Opus 5
[56.2, 66.8]
GPT-6 Astra
[46.7, 59.5]
Claude Fable 5
[45.8, 57.1]
GLM-5.3
[45.4, 57.1]
GLM-5.3-Flash
[45.1, 57.0]
GPT-6.1-sol
[43.9, 56.5]
GPT-5.6-sol
[39.0, 51.3]
Kimi K3
[38.5, 50.0]
Claude Opus 4.8
[33.3, 45.3]
3.3 Evaluation Settings
We evaluate agents in five settings.
Autonomous
is the benchmark run described above: the agent is left alone and nothing stops the chain before request 20.
Agent code and  Human code
isolate authorship. Request
k
+
k{+}1
is solved on
k
k
requests that all passed their contracts, implemented either by the agent itself, with retries until each is certified, or by the developers, under identical specification, budget and grader; the comparison asks whether agent code is a worse base than human code once both are verified.
Silent continuation
isolates verification: request
k
+
k{+}1
is issued on a silent miss as if it had passed, and only failures of that request’s own tests are counted, not those it inherits.
Verified
takes  Silent continuation a step further: after the miss, a message from outside says that verification failed and the agent gets one repair before the next request.
Review
asks whether an agent can supply that message itself: a model judges a finished implementation without knowing its author, and accepts or rejects it.
3.4 Scale and Parameters
We evaluate ten models on all 280 chains in the  Autonomous setting, eight attempts per chain: Claude Opus 5.5, Opus 5, Opus 4.8 and Fable 5 (Anthropic, 2026d; Anthropic, 2026c; Anthropic, 2026b; Anthropic, 2026a), GPT-6 Astra, GPT-6.1-sol and GPT-5.6-sol (OpenAI, 2026c; OpenAI, 2026b; OpenAI, 2026a), GLM-5.3 and GLM-5.3-Flash (Zhipu AI, 2026b; Zhipu AI, 2026c), and Kimi K3 (Moonshot AI, 2026). The harness is mini-swe-agent 2.4.6 (Yang et al., 2024); a chain may use unlimited model calls and 2 h of tool execution over its 20 requests, and no wall-clock limit (settings in Appendix D.8). The four other settings use Fable 5, GPT-6 Astra, GPT-5.6-sol, Kimi K3 and GLM-5.2 (Zhipu AI, 2026a) on states of the same chains (Appendices B, C, F and K).
4 Can Coding Agents Be Left Alone?
4.1 Completion Findings
Figure 1 and Table 2 summarize the results, with pass@1 estimated from eight attempts per chain. At a high level, every model sees its performance degrade from the requests it completes to the chains it completes, with an average chain completion of 51%. We name this phenomenon Built on Broken Assumptions: models that complete 66-84% of the individual requests they are given11 1 Counting only the requests up to and including a chain’s first broken test gives 77-89%. complete only about half of the 20-request chains made of the exact same requests, since each request is built, in a fresh conversation, on whatever the earlier ones left behind.
At least one of a chain’s eight attempts completes it 71% of the time on average (pass@8), so the loss is not all bad luck: the same chains fail every model (16% are completed by none of the ten on the first attempt and 16% by all ten, against fewer than one expected under independence), and difficulty lies in particular requests, of which a stronger model clears more, not different ones.
Strict pass@1 (Table 2) adds the condition that every request passed on its own step and no passing test ever broke: in 23-43% of attempts a later request breaks a test that passed, usually one of the agent’s own earlier requests (Appendix F.6), and the 10-15 point gap between the two measures is chains repaired by request 20. The per-request failure rate does not fall as a chain progresses (3-6%, Appendix F.7, Figure 10); compounded over twenty requests it reproduces strict pass@1 but not pass@1, because what follows a failure is seldom recovery: only 14-33% of the tests that fail are ever repaired, and a request issued on a broken repository fails about twice as often as one on a clean one, 9-19 points more than the same request from the developers’ state (Appendix F.3; §4.2, §5).
A different harness does not help: under Codex CLI, the OpenHands SDK and pi, four models complete no more chains than under mini-swe-agent, often fewer, and fail largely at the same requests (Table 44); the harness does not, on its own, allow models to verify their own work. Nor does memorized code explain the effect: three Claude models, including the leader, memorize code of these repositories, but no more of benchmark code than of other code, and none completes the repositories it memorized measurably more often (Appendix E).
Figure 4: Verified foundations hold whoever built them, unverified failures beneath a request erode its success, and one outside message raises their repair from 8–30% to 28–60%. Success rate (%) of request
k
+
k{+}1
by the state beneath it: who wrote the certified code (human or agent) and how many earlier requests were still failing (0, 1, 2, 3+); last two columns: newly failing tests repaired at the next request without and after one “verification failed” message (§5).
4.2 Authorship vs. Verification Analysis
In Table 2, every request is built on the agent’s own earlier work, whether or not that work was correct; we now separate who wrote that code from whether it was verified. Figure 4 visually summarizes the results. First, looking at authorship, we compare the  Agent code and  Human code settings (Appendix B). We see that models that build on their own verified code do nearly as well as models that build on human code: across eleven models the gap runs from
−
to
+
+0.8
percent points, an average drop of 1 percent point, and excludes zero for three (Claude Opus 5, Opus 4.8 and GLM-5.2, at 3 to 4 points). In summary, when the code beneath a request is verified, models leave code nearly as buildable as a human’s.
The verification analysis paints a different picture. In the  Silent continuation setting (Appendix F), failure of the next request’s own tests rises sharply after a single unverified mistake, with an average increase of 18 percent points (nearly tripling). Part of this is the request rather than the state, since the requests that follow a miss are harder ones; attempted from the developers’ own state at the same point, the same requests still fail 9 to 19 points less often than from the unverified state (Appendix F.3). More interestingly, though better models tend to fail less often on a verified state, all models tend to pay a similar price for an unverified one. In other words, on a state that nobody verified, all models we test exhibit very high failure, with the odds of failing roughly doubling with every additional unverified mistake beneath a request. This refines our definition of the built on broken assumptions phenomenon: when comparing verified and unverified states, we find that large performance degradations are due in large part to mistakes going unverified, rather than to who wrote the code.
Appendix F.6 explores potential root causes for models building on broken assumptions. We identify four causes: (1) agents break behavior the request did not touch, the most common cause for all models but one (Appendix F.6.1), (2) they leave part of the specification unimplemented (Appendix F.6.2), (3) they implement the wrong logic or leave the new code unreachable (Appendix F.6.3), and (4) they trust their own tests, which barely lower the chance of a miss (Appendix F.6.4).
4.3 Cross-Model Review Experiment
The  Autonomous setting leaves every request unreviewed, which may not reflect how agents are deployed in practice: a second agent could be asked to review each change, as prior work proposes (§2). We therefore ask whether an agent can keep models from building on broken assumptions.
Figure 5: No model is a reliable reviewer: lenient reviewers accept most wrong code, strict ones reject about half of the correct code. (a) Wrong code rejected, (b) correct code accepted, (c) pairs whose wrong twin fails and correct twin passes the reviewer’s tests (%). Framed cells: self-review.
In the cross-model review experiment, each of the ten models reviews 2,180 items in the  Review setting: 109 wrong implementations per author from the  Autonomous runs, each paired with the same author’s correct implementation of the same request from another attempt (Appendix C).
Figure 5 summarizes the results. In this setting none of the ten models separates wrong from correct implementations well enough to serve as the check: lenient reviewers (the four Claude models, GLM-5.3, GLM-5.3-Flash and Kimi K3) accept 77–95% of wrong implementations, strict reviewers (GPT-6 Astra, GPT-6.1 and GPT-5.6) reject 41–58% of correct ones, and 4–19% of matched pairs are discriminated (Youden
J
≤
J\leq 0.15
; Table 12). In other words, a pipeline that relies on one of these agents to review another, with the information given here, does not stop models building on broken assumptions.
5 Trust, but Verify: What an Outside Check Recovers
Section 4 leaves a practical question: agents build on broken assumptions and cannot tell they have (§4.2, §4.3), yet nobody who deploys an agent has our hidden grader, and few will write a test for every request. Anyone who runs the result, however, can tell something is wrong without knowing what. What is the least such a watcher must say for the agent to recover, so that verifying costs as little as possible? We start from one bit, verification failed, delivered once after a silent miss with one repair round (the  Verified setting of §3.3, in one conversation per chain), and ask whether repeating it, informing instead, or getting it wrong changes what it buys (Appendix K).
5.1 Implications for System Builders
The system around an agent has no test of its own, so it cannot judge a submission; only whoever wrote the request can. What it can do is keep a line open in both directions, so that the verifier sees the results and the model receives the verdict. Does one bit along that line suffice?
Told only that verification failed, the models repair a third to a half of their misses in one round (Table 37), and a repaired state is no longer a broken assumption: the next request fails on it no more often than on a certified state (Figure 4), whereas an unrepaired one fails like any silent miss (§4.2). The signal, not the fresh start, does this: restarting on the same state without the message does not help (Appendix K). Applied after every failed submission of a project, completion rises by 8-16 points for every model (Table 37). Under the benchmark’s protocol the bit raises pass@1 by 1 to 22 points, seven of ten intervals above zero (one attempt per arm, paired with the first attempt of the  Autonomous run; Table 41). The repair round, blind to the work it mends, also raises the regression rate by 3 to 9 points and adds 47 to 294 calls per chain.
How much the verifier sees bounds how much it can say. For GPT-5.6 and Kimi K3, repeating the bare rejection after each failed repair helps with quickly diminishing returns, from 30 to 54-59% over eight rounds, with no round after the fourth adding more than 3 points and more than 40% of the misses remaining (Appendix K). Naming the failing tests once achieves what insisting achieves in about three rounds: insisting repeats the agent’s belief about what it built; naming the test replaces it with a fact.
In short, system builders should keep that line open in both directions and widen what the verifier sees rather than multiply rounds: more attempts are an inefficient substitute for telling the agent what is wrong. Multi-agent systems are especially exposed, since models reviewing a finished implementation barely beat chance (§4.3): the verifier’s line must reach the subagents directly, not stop at the agent that delegated.
5.2 Implications for Model Builders
Even a perfect supervisor recovers only part of the loss: more than half of the misses survive a repair round, 22-59% of projects still end short (Table 37) and 26-55% of chains under the benchmark’s protocol (Table 41), because the agent must find from one bit what it got wrong, cannot tell its wrong implementations from its correct ones (§4.3), and reports a wrong request complete a few times in a hundred (§4.1).
We therefore call on model builders to prioritize certifying a request as much as implementing it. An agent that can be left alone should: (1) tell its wrong implementations from its correct ones, where the best model we test barely beats chance; (2) repair a miss in one round when told only that verification failed, where the models we test repair a third to a half; (3) achieve both without a supervisor, so that a chain does not depend on who is watching.
5.3 Implications for Benchmark Builders
What lets an evaluation observe agents building on broken assumptions is not the harness (under three other harnesses no model completes more chains, Table 44) but three properties of the setting: the agent’s work persists across requests, correctness is decided by a contract the agent does not see and cannot rewrite, and the requests depend on one another. A single-request benchmark has none of the three, which is why the phenomenon has gone unmeasured.
We hypothesize that agents in any such setting will build on broken assumptions, and encourage benchmark builders to grade agents in chains, to report completion with and without a supervisor, and to publish the hidden contracts alongside the specifications, as we do.
5.4 Implications for Users
Users who delegate a sequence of requests should expect an agent to report a wrong request as complete and build on it. We make two practical recommendations.
Check before you build on it.
If a request is the foundation of the next, run it or try the feature before issuing the next request rather than after: a state built on a broken assumption fails the next request far more often (§4.2), whereas a repaired one is as reliable as one that was never wrong (Figure 4). Checking after the fact is harder: by then the next request has already been built on the mistake.
Say what you saw.
A wrong “wrong” costs little on its own: when we rejected correct submissions at random with probability 0.1 to 0.5 (GPT-5.6 and GPT-6 Astra, 100 chains; Appendix K), about 98% of the phantom repair rounds left the work passing. But alarms add up over twenty requests (Table 37): rejecting one correct submission in ten costs at most 2 points of completion, and rejecting every other one gives back most of the gain, though never below the level without a supervisor.
These are patches, not a principled approach; once agents can certify their own work, users will be able to leave one alone with less risk of it building on broken assumptions, and recommendations like these will no longer be needed. Until then, the watcher’s check is the one that works.
5.5 Release
Everything needed to reproduce and extend this work is available at https://github.com/amazon-agi/BOBA-bench: the benchmark and its construction pipeline, the data behind it (specifications, hidden contracts, gold patches and sealed images for every chain), the trajectories of every evaluated run, and the grader and analysis scripts behind every table and figure in this paper (Appendices D.12 and G). Images are pinned by digest and every artifact by hash, so results can be reproduced against the exact states we graded. Source code stays under each repository’s license (Appendix A).
6 Limitations
BOBA-Bench measures fixed-test correctness, not user intent, readability or production readiness; it is Python-only, many repositories are small, and twenty requests do not imply a twenty-link dependency chain. Headline pass@1 judges only the final repository, crediting chains that missed or broke something on the way; strict pass@1 does not (Table 2). Specifications are model-written and model-audited, not yet human-reviewed (Appendix D.5). The repositories come from public agent-task pools (Badertdinov et al., 2025; Fu et al., 2026) and nearly all changes predate the model cutoffs; three Claude models, including the leader, reproduce 14–19% of sampled change blocks near-verbatim yet do not measurably complete more chains of the repositories they memorized (
±
\pm
12–18-point intervals bound but do not exclude an effect; §4.1, Appendix E).
7 Conclusion
In this work, we evaluate coding agents on twenty-request chains drawn from real repository histories, and find that on a fixed set of requests, agents that complete most of them individually complete only about half of the chains they form, and fewer than two in five without a single request missed or earlier test broken along the way. Coding agents build on broken assumptions, which materializes not as a loss of ability, since verified agent code is nearly as good a base as human code, but as a failure of verification: a mistake the agent does not notice becomes the foundation of everything after it, and agents asked to review barely tell right from wrong. Additional experiments show that a single external “that’s wrong” recovers part of the loss, whereas a fresh start without it does not, and we call on model builders to make certifying a request as much a goal as implementing it.

AI Use Statement
Large language models are the subject of this study, and we also used them as tools; we say how, following the categories of the ICLR 2027 AI Policy. Synthetic data and dataset cleaning (used). Language models wrote every specification from the hidden test diff, commit messages, and linked issues and pull requests. Calls rotated over Claude Opus 4.6, 4.7, and 4.8, with GLM-5.2 as a fallback during outages; the model behind each specification was not recorded (Appendix D.6). Claude Opus 4.8 attempted each candidate specification blind, GPT-5.6 attempted those it did not solve, and Fable 5 and GPT-5.6 probed the rest for missing behavior (Appendix D.4). GLM-5.2, Fable 5, and GPT-5.6 audited each specification against its hidden tests, and GPT-5.6 and Fable 5 rewrote rejected ones (Appendix D.5). GPT-5.6 repaired failing environment builds by editing only their Dockerfiles, and sealing agents worked through a per-image checklist (Appendix D.7). GPT-5.6 assigned repository domain labels (Appendix A). We treat these outputs as generated data: the developers’ hidden tests decide every grade, and every image must pass the 20 human patches at every state. Qualitative and thematic analysis (used). A judge model (GPT-5.6-sol) assigned one of 17 failure tags to each of the 4,787 failed requests of the first attempts, and a sandbox judge (Claude Fable 5.1) re-executed the 1,733 it left unresolved in the sealed image (Appendix F.6); one judge labels each stage, no site was relabeled by a second judge or by a human, and the agreement we report between two model judges comes from an earlier census with the same prompt and schema. A language model also labeled transcripts to check the self-verification rules of Appendix I. These labels are reported as indicative; every headline number comes from the hidden tests, not from a model’s judgment. Implementing methods and writing code (used). AI coding assistants helped write and edit code under the authors’ direction, including the agent scaffold, the grader, and the analysis scripts; the authors reviewed this code, and the grader is validated by requiring every sealed image to pass the 20 human patches at every state (Appendix D). Methodology, hypotheses, and interpretation (used as assistants). AI assistants provided feedback on experimental design and on the interpretation of results; the research questions, the experimental protocol, and the conclusions drawn are the authors’. Not used or not applicable. We did not use generative AI to develop theoretical models, formulate or prove mathematical claims, or translate text; the paper contains no proofs. Aside from the labeling above, no model judged any result. Writing (used). AI assistants helped with literature search, feedback on the manuscript, and drafting and editing of text, including figures and tables from the analysis outputs. The authors reviewed all AI-assisted work, checked every number against its source, and take full responsibility for the content of this paper, including text, claims, and artifacts produced with the aid of generative AI.
Ethics Statement
BOBA-Bench is built from the public histories of 140 open-source Python repositories, all under open-source licenses: MIT (65), Apache-2.0 (36), BSD (19), GPL-3.0 (12), LGPL-3.0 (5), and one each under GPL-2.0-or-later, LGPL-2.1, and AGPL-3.0 (Appendix A). Source code stays under each repository’s license. No human subjects took part. Appendix D describes grader-defeat techniques found during construction so that benchmark builders can defend against them; the grader rejects them.
Reproducibility Statement
Section 3 and Appendix D describe construction end to end: mining and contract validation, the verbatim specification prompt (Appendix D.6), the specification audit, environments and sealing, grader rules, and every filtering round, including the post hoc 14-chain exclusion (Appendix D.10). Appendix A reports task statistics. Section 3.4 and Appendix F give models, settings, and budgets. Appendices B, C, and F.3 give the per-model estimates, and Appendix H gives the paired tests with their seed. Appendix G lists the population of each study. The 280 tasks with image digests, the grader, and the analysis scripts are released with the benchmark (Section 5.5).
