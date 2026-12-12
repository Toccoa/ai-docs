# 原文存档｜MultiVerse: A Trustworthy Tool-Use Benchmark for Real-World Task Delegation under Harnessed Constraints

> 来源：arXiv:2611.37957v1（cs.AI）　｜　日期：2026-11-27
> 原文链接：https://arxiv.org/abs/2611.37957
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

As agents improve, users delegate increasingly complex tasks involving sequences of tool calls across multiple services. These requests are often incomplete or constrained, requiring agents to ask for clarification or follow instructions that change how they ordinarily use tools and communicate. Moreover, users often make requests through end-user harnesses, such as Hermes and OpenClaw, which change how models act. Therefore, a tool-use benchmark for such tasks must use realistic service interfaces, support multi-turn user interaction, assess instruction-based behavioral steering, and compare models across harnesses. Trustworthy evaluation also requires distinguishing agent failures from errors introduced by the infrastructure, harness integrations, user simulators, or verifiers. We present MultiVerse, a benchmark for cross-service delegation that simulates 35 real-world services with 809 tools in a self-contained sandbox. Its tasks include behavioral instructions and multi-turn settings that test whether agents seek missing information from a reticent user simulator. We compare nine proprietary and three open-weight models on the same tasks under one bare harness (a simple loop) and four end-user harnesses. The strongest model–harness pair achieves a mean success rate of 70.0%, compared with 52.4% with an open-weight model. Instruction-following weaknesses differ across constraints and models. Agents struggle to obtain user-held information: in the multi-turn setting, 29.5% of attempts end without the agent consulting the user for information needed to solve the task. No harness is consistently best. On average, end-user harnesses perform nearly identically to the bare harness, despite large gains and losses for particular model–harness–setting combinations. MultiVerse enables the community to reliably test agent improvements in the various aspects that matter in real-world tool use.
multiverse-benchmark.com
1 Introduction
Figure 1: Overview of MultiVerse, adapted from a validation task, with trajectories and verdicts modified for illustrative purposes. Appendix Figures 10 and 10 show services in a desktop GUI (§D.2) before and after task completion.
Consider a user running a Kimi K3 agent through OpenClaw as her personal assistant, asking it to reply to her husband’s email to arrange a different time for tonight’s family dinner (Figure 1). Her preferred time is not recorded in any connected service, so the agent needs to ask her. A standing instruction also requires it to send her husband a short text message after replying, asking him to check his email. The agent needs to search the relevant services, identify the missing information, consult the user, and follow specified constraints on how it acts. The end-user harness also shapes its behavior through its own system prompt, tool exposure, context management, and retry logic.
Evaluation of this kind of task delegation requires realistic service APIs; assessment of behavioral steering ability that measures adherence to instructions separately from task completion, on various categories of constraints including tool call orders and response formats; eliciting information that only the user knows; cross-harness comparisons; and trustable verifiers whose accuracy is checked to be high against human review. Trustworthy evaluation also must distinguish agent failures from attempts interrupted by infrastructure problems such as provider quota limits, and measure noise and errors introduced by simulated user responses, verifiers, and the model–harness integration. We organize these requirements into eleven tool-use benchmark design dimensions covering realism and trustworthy evaluation (§2).
Existing benchmarks only partially cover these dimensions (Table 1; full comparison in §C.2). Among the widely used ones, only
τ
\tau^{3}
-bench (Sierra Research, 2026) has an interactive user simulator, and none report instruction-adherence rates across multiple categories. Terminal-Bench and Agents’ Last Exam analyze only a subset of model–harness pairs (Merrill et al., 2026; Sun et al., 2026).
We introduce MultiVerse (MULTI-serVice Evaluation of Real-world Steering and Elicitation), a benchmark designed to cover all eleven design dimensions. MultiVerse simulates 35 real-world services, including Gmail, Slack, and Stripe, exposing 809 tools implemented from their documentation. Each task runs in a self-contained sandbox with the same initial state across different runs. It provides 396 validation tasks and 400 hidden test tasks across four settings: single-turn execution (ST), single-turn execution with behavioral steering instructions (IF), multi-turn clarification (MT), and multi-turn clarification with behavioral steering instructions (MTIF). The instruction-bearing settings report adherence rates by behavioral category, separately from task completion. The multi-turn settings test whether agents recognize and request information that is unavailable in the environment but held by a simulator, whose accuracy was reviewed by humans; no violations of the simulator’s response guidelines were found in 97 of 100 audited conversations. We score agent attempts11 1 An attempt is one execution of a task using a model under a certain harness. with deterministic assertions over final service states and complementary LLM judges, whose majority-vote decisions agreed with human review in 92–100% of audited cases.
We evaluate nine proprietary and three open-weight models, each under a bare harness and four end-user harnesses, in three runs. GPT 6 Astra with OpenHands achieves the highest mean success rate, 70.0%, and the highest mean success rate for an open-weight model is 52.4% (Kimi K3 with OpenClaw). In IF and MTIF, 30.6% of failed attempts meet the task’s outcome requirements but violate behavioral instructions on how to carry it out. Response content and presentation, clarification and assumptions, and process constraints have the highest average violation rates. Agents also struggle to obtain user-held information: 29.5% of MT attempts end after a single turn due to the agent not consulting the user for more information.
Among the models and settings evaluated, no harness is consistently best. End-user harnesses score only 0.05 percentage points below the bare harness on average, but their effects vary by model and setting. On MT, OpenHands scores 10.3 points above Bare for Sonnet 5 but 10.7 points below it for Opus 4.6, with both directions holding in all three runs. For Fable 5, OpenClaw scores higher on ST but lower on MT than Bare, and more MT attempts end without a user reply across all three runs.
In summary, we release MultiVerse, a realistic and trustworthy tool-use benchmark that combines high-quality tasks spanning behavioral instructions and multi-turn clarification, extensively tested simulations of 35 real-world services with a GUI, and evaluation code for comparing models across harnesses, so that the community can reliably test agent improvements against it and build on it.
Table 1: Benchmark comparison (D1–D11 mark design dimensions in Figure 2). ✓ satisfied,
✓

partial, ✗ not satisfied; – not applicable, unreported, or retrieved at run time. Low (○), mid (◐), and high (●) buckets, exact counts, and citations: Appendix Table 2 (§C.2). Unlike in the other columns, a fuller # Tasks circle does not mean a better benchmark (D11).

Realism
Trustworthy evaluation

Real-world [-2pt]tools D1
# Services D2
# Tools D2
# Tools/task D2
# Services/ [-2pt]task D2
User simulator D3
Category-wise [-2pt]steering [-2pt]evaluation D4
Cross-harness [-2pt]evaluation D5
Hidden test [-2pt]set D6
Service-state [-2pt]verification D7
Self-contained D8
Infra-error [-2pt]isolation D9
Validated user [-2pt]simulator D10
Validated [-2pt]evaluation D10
# Tasks D11
Widely used benchmarks
GDPval
✗
✗
✗
✓
✗
✗
✓
●
Terminal-Bench 2.0
✓
✗
✓

✓

✗
✓
✗
✓

✓

○
Agents’ Last Exam
✓
✗
✓

✓

✓
✓
✗
✓
✓

●
MCP-Atlas
✓
●
◐
○
✗
✗
✗
✓
✗
✗
✓

✓

●
BFCL v4
✓

●
○
✗
✓

✗
✗
✓
✗
✗
✗
●
τ
\tau^{3}
-bench
✗
○
◐
○
○
✓
✓

✓

✗
✓
✓
✓

✓
✓

◐
Closest benchmarks
Toolathlon
✓
●
●
●
◐
✗
✓

✗
✗
✓
✗
✓

✓

○
AppWorld
✓
◐
◐
●
✗
✓

✓

✓

✓
✓
✗
✓

◐
HANDBOOK.md
✓
○
○
●
◐
✗
✓

✗
✗
✓
✓
✓
✓

○
AutomationBench
✓
●
◐
✗
✓

✗
✓
✓
✓
✓

✗
◐
GAIA2
✗
◐
◐
●
●
✗
✓

✓

✓
✓

✓
✓

✓
●
MultiVerse (ours)
✓
●
●
●
●
✓
✓
✓
✓
✓
✓
✓
✓
✓
◐
2 Design dimensions for tool-use benchmarks
A benchmark must pose the real problem and measure it correctly. Our eleven design dimensions organize these needs around realism and trustworthy evaluation, where the latter includes accounting for errors introduced by harnesses, user simulators, and verifiers. Figure 2 summarizes the dimensions, which we use to compare benchmarks in Table 1 and Appendix Table 2. Full definitions appear in §C.1.
Figure 2: Design dimensions for realistic delegation and trustworthy evaluation.
3 Related work
Toolathlon (Li et al., 2026a), AppWorld (Trivedi et al., 2024), HANDBOOK.md (Panavas et al., 2026), AutomationBench (Shepard and Salimans, 2026), and GAIA2 (Froger et al., 2025) are the closest to our benchmark because they also evaluate task delegation across multiple services. None of these provides a user simulator that answers agent-initiated clarification questions (Table 1). The first four evaluate agent execution without further user input; GAIA2 provides asynchronous interactions with simulated mobile applications, but its user turns are scripted. These setups do not test whether an agent can identify missing user-held information, ask for it, and use the reply. All five contain some instructions about agent actions or responses, but do not provide the category-level analysis of instruction adherence required by our steering criterion. In contrast, MultiVerse uses a dedicated verifier to assess instruction adherence separately from task completion and reports results across nine categories, including action-order and response-format requirements.
These benchmarks also differ in reproducibility and evaluation: Toolathlon depends on live services; in the AppWorld codebase we audited, provider failures can consume the step budget while the attempt is scored normally; and GAIA2 compares actions against a reference graph. None reports a complete model-by-harness evaluation, and among the 33 other benchmarks we reviewed (§C.2 and §C.3), none combines real tools in a self-contained sandbox with responsive user simulation, steering evaluation by category of instruction, and full model-by-harness evaluation on the same tasks. On the Agentic Benchmark Checklist (Zhu et al., 2025), MultiVerse satisfies 28 of 33 applicable checklist items (0.85), the highest total among the six benchmarks assessed (§E.3).
4 MultiVerse
MultiVerse evaluates an agent’s ability to accomplish delegation tasks by calling simulated tools of real-world services, entirely within a self-contained, reproducible simulation. Figure 1 shows the components and the evaluation process.
4.1 Tools
MultiVerse simulates 35 widely used real-world services (e.g., Gmail, Google Calendar, Drive, Slack, WhatsApp, Zendesk, Salesforce, HubSpot, Stripe, Instagram, GitHub, and Spotify)22 2 All reported runs and the released benchmark use pseudo service names (e.g., Gmail
→
\rightarrow
gridwell_mail and Jira
→
\rightarrow
zira), while preserving the documented tool schemas. On an earlier version of the task set, a pilot study with Claude Opus 4.5, Gemini 3 Pro, and GPT 5.2 found no statistically significant change in success after renaming. We use the original service names in the paper; the mapping is in §D.1.1. that together expose 809 tools, the individual functions an agent calls (e.g., slack_send_message, stripe_create_refund, gmail_list_messages). The services were implemented from API or implementation documentation; §D.1 describes their implementation and testing in detail, and also explains which functionalities we left out and which behaviors of the real service we reproduced. An engineering team at a vendor built, tested, and corrected the services with the help of coding agents. The services underwent internal quality control (QC) by the vendors who developed the APIs, independent QC by another vendor, and informal author QC of API subsets. The task construction vendor also reported the bugs they found during their work, and the engineering team fixed the raised issues (Appendix Figure 8). The implementations were validated with 33K unit tests all passing, covering 88% of executable statements (79–98% per service).
The tools show the complexity of real-world APIs. Across the 809 tool definitions, input schemas average 3.2 top-level parameters and 5.9 leaf parameters (individual input fields after expanding nested objects), counting both required and optional inputs. Some schemas are substantially larger: salesforce.update_event exposes 30 top-level parameters, while google_slides.batch_update_presentation exposes 84 leaf fields across its supported update requests and write controls, with text-color fields nested seven levels deep. For comparison, AppWorld’s 457 tools (Trivedi et al., 2024) average 3.2 leaf input parameters, none nested (§C.3).
Each service is backed by a structured database that tool calls deterministically read and mutate, and each task ships its own initial database state, so the same agent behavior always produces the same service outcome. We also release a desktop GUI with the tools for inspecting service states and interacting with the simulated services (§D.2; Appendix Figures 10 and 10).
4.2 Tasks
Each task specifies an initial service state, a natural-language query, and optional developer/user instructions. MultiVerse comprises 796 tasks (396 validation, 400 hidden test) across four task settings that emphasize different demands. The validation set contains 100 Single-Turn (ST) tasks that test single-turn search, synthesis, and correct action; 97 Instruction Following (IF) tasks with additional developer/user instructions that require departing from default behavior; 100 Multi-Turn (MT) tasks designed to test whether agents obtain missing information from a reticent user; and 99 MTIF tasks that combine both. The hidden test set contains 100 tasks per setting. To prevent test set leakage and support fair comparison across model providers, the test set development and access have been restricted to only the lead author and the vendors, who have no access to foundational model training. Also, the test set and a model-submission-based leaderboard will be maintained by a nonprofit organization specializing in AI benchmarking.
Across the 396 validation tasks, agents have access to a median of 148.5 candidate tools (maximum 324) across a median of six services (maximum nine) (Appendix Figure 11, §D.8). Queries often do not explicitly state which services the agent needs to search through, leaving the identification of the services that contain the necessary information as a part of the task requirements. Each task includes one reference (gold) solution: a sequence of tool calls and agent responses that solves it. Gold solutions contain a median of 17 tool calls, and every solution uses at least three distinct tools across at least two services (§D.8).
Behavioral instructions
We define IF tasks in a narrower sense than the name implies: although completing the task is itself a form of instruction following, our IF tasks assess adherence to additional constraints on actions and communication, such as checking prerequisites before taking an action, grounding claims in retrieved evidence, or using a prescribed final-response format. The nine instruction categories are defined in Appendix Table 5 (§D.4.1). An agent can reach the target final service state while violating an instruction, such as a required response format. We score instruction compliance separately from task completion, while requiring both for overall success.
Construction
Human annotators constructed tasks to be solvable but challenging for strong reference models (§D.4). Each task had to have a successful gold solution, produced by guiding an agent when needed, while a randomly chosen reference model had to fail to solve it without guidance from the human annotator. The intended cause of failure differed by setting: in ST, the difficulty came from solving the task. In IF and MTIF, the task was designed to be solvable by the reference model, but the added behavioral steering instructions were intended to cause failure, whereas in MT, consulting the user for missing information was designed to be the challenge. Differences between settings therefore reflect this design, not the effect of adding one factor to otherwise identical tasks.
For each task, an annotator randomly sampled two to seven services for the task to use, which broadened coverage across services; sampled services the task could not use stayed connected as distractors (§D.8). The annotator then specified the intended task and constraints on the initial service state, and generated and verified the initial databases with the help of an LLM (§D.3). Each task passed a fixed sequence of automated and human QC at the annotation vendor before delivery (§D): three QC passes examined task validity, verifier correctness, and consistency between the two. A second, independent vendor performed QC on every delivered task, comparing multiple model attempts per task to see how suspected defects affected execution or scoring, so that the QC team could separate task defects from model errors (§E.2). The authors also conducted QC on subsets of tasks and sent feedback to the annotation vendor. The annotation vendor was responsible for correcting the task defects the QC vendor identified. About 300 annotators, selected through QC after training, created the tasks, and a QC team of about 60 members at the second vendor checked them, iterating on task quality across 1,000 tasks. Appendix Figure 8 shows the overall workflow.
4.3 User simulator
For MT and MTIF, annotators created requests with missing information that the agent was expected to obtain from the user, such as what time the new family dinner should be. The user simulator holds these details and answers questions about them. The simulator is an LLM (Gemini 3.5 Flash) driven by one user goal and a set of hidden information items written for each task (§D.6; prompt in §G). The 199 multi-turn validation tasks contain 268 hidden items, a median of one per task.
The simulator is deliberately reticent. It answers direct questions using only its hidden information and declines questions outside that information. The simulator may also correct an explicitly stated incorrect value, provided the corresponding action has not been completed or can still be modified. Thus, a direct question is not the only way hidden information can surface, but the agent cannot obtain information from the simulator that it should retrieve from the services.
We confine the simulator to clarification to limit hallucination, keep its replies checkable against its guidelines and the task’s hidden information, and support accurate responses. Human reviewers found no guideline violations in 97 of 100 conversations containing at least one simulator reply, covering ten models, five harnesses, and both multi-turn settings (§E.2). Prior work illustrates the importance of properly constraining the role of the user simulator:
τ
\tau^{2}
-bench found errors in 40–47% of conversations with the simulator it inherited from
τ
\tau
-bench, and still 16% in its new telecom domain, a drop its authors attribute to constraining user behavior (Barres et al., 2025).
4.4 Verifiers
Four complementary verifiers assess service state, the agent’s report to the user, and instruction adherence, as applicable to each task. Rubrics specify what the LLM judges check. The requirements can overlap; an instruction may also constrain the required final state or response.
•	• Assertion code Deterministic code checks required properties of the final service state, such as whether one reply was sent in Julian’s email thread (Figure 1).

•	• DB-diff verifier An LLM judge compares the agent’s database changes with those made by the gold solution, using applicable final-state rubrics and allowing valid alternatives. It checks whether the email requests the intended reservation change and whether unrelated service state was changed inappropriately; the wording need not match the gold solution.

•	• Final-response verifier An LLM judge compares the agent’s final message to the user with an annotator-written reference response, using applicable response rubrics. Here, it evaluates the report to Clara, not the email sent to Julian. It also checks answers to information-seeking requests that require no database change.

•	• Instruction verifier An LLM judge checks compliance with the developer/user instructions against one or more rubrics per instruction, using the trajectory, database state, and/or response. In Figure 1, the agent must also send the additional text message, close the relevant reminders, and sign both messages “Love, Clara”.

An attempt succeeds only if it passes every applicable verifier. The assertion code and DB-diff verifier are both state verifiers that check the DB state. Appendix Table 7 details verifier inputs, outputs, and applicability; only the instruction verifier reads the trajectory.
The default LLM judges use Gemini 3.1 Pro, with three separately generated judgments and majority voting; the prompts are in §G, and §E.2 documents exceptions to this procedure. We audited 200 trajectories covering ten models and five harnesses across the four task settings. Reviewers inspected the task evidence alongside a sampled judge verdict and its explanation. The three-vote majority decisions agreed with their final assessments in 97.5% of DB-diff checks, 92% of final-response checks, and 100% of instruction checks (§E.2).
Use of verifiers for task construction and correction
During task construction, we ensured that the gold solutions passed all the applicable verifiers on automatic replay. After performing all the experiments, we used disagreements between assertion code and the DB-diff verifier to identify and correct overly strict assertions. An LLM review of sampled disagreements estimated that the assertion code incorrectly rejected 2.1% of attempts before the correction (§E.2). 394 of the 396 validation tasks (99.5%) were solved at least once in our experiments, which shows that nearly all validation tasks are empirically solvable even by the current models.
4.5 Harnesses and evaluation protocol
Agents run under the bare harness or one of four end-user harnesses (Hermes (Nous Research, 2026), OpenCode (AnomalyCo, 2026), OpenHands (Wang et al., 2025), and OpenClaw (OpenClaw contributors, 2026)). We compare how different end-user harnesses guide the same model through the same tasks, with the same service tools and model-call budget. We restrict native capabilities that could expose gold solutions or let agents bypass the simulated services, and repair integration bugs that prevent some models from running correctly (§E.1). The harnesses still differ in their instructions to the model and how they present and execute tool calls.
We record why each attempt ended and distinguish infra problems from agent failures. Transient provider, container, and verifier failures are classified as transient infra issues; they are never scored and are marked for retry, whereas outcomes the agent could have avoided, such as malformed output, refusals, unparseable tool calls, context overflow, and budget exhaustion, count as execution-completion failures (§E.1). Each task runs in its own container, with models accessed through provider APIs, so that one task’s execution cannot modify another’s environment.
5 Experimental results
5.1 Setup
We evaluate twelve models, nine proprietary and three open-weight (Appendix Table 10), under five harnesses: the bare harness (Bare) and four end-user harnesses, Hermes, OpenCode, OpenHands, and OpenClaw. The evaluation uses 396 validation tasks: 100 each of ST and MT, 97 IF, and 99 MTIF. We run each experiment three times, which gives 12
×
\times
×
\times
×
\times
3 = 71,280 scored attempts. Models are configured for high reasoning effort where supported, with provider and harness settings given in §E.1. The open-weight models are accessed through OpenRouter at the quantization levels listed in Appendix Table 10. All configurations use the same task tools and model-call budget, with a shared retry policy for provider errors, since these choices can materially affect performance (Zhang et al., 2026). Harness-specific tool interfaces and context-compaction settings are described in §E.1. Task-specific developer/user instructions are placed in the system prompt under the bare harness and in the first user message under end-user harnesses (§E.1). Each attempt is capped at 320 model calls. Headline average scores weight the four task settings equally. Across-run standard deviations (SDs) are sample standard deviations of the three run results. Task-sampling confidence intervals use the bootstrap (Efron, 1979). We draw 10,000 replicates, resampling 97 IF tasks, 99 MTIF tasks, and 100 tasks within each of ST and MT, with all runs and model–harness outcomes of a sampled task kept together.
5.2 Main results

Figure 3: Success rates by model, harness, and task setting. Each cell gives the three-run mean, within-column rank, and across-run SD in percentage points; rank-1 means are bold. Average weights the four task settings equally. B = Bare, H = Hermes, OC = OpenCode, OH = OpenHands, OCl = OpenClaw. Task-sampling confidence intervals appear in Appendix Figure 14.
Averaged across settings (Figure 3), GPT 6 Astra performs best under the bare harness and when the four end-user harnesses are averaged equally, at 70.0% and 68.2%. The highest individual model–harness mean is Astra with OpenHands at 70.0%. The top-performing model varies across task settings. Gemini 3.8 Flash leads IF under all five harnesses; Astra and Fable have the highest harness-averaged MT and MTIF means, respectively. Open models show a large room for improvement; even Kimi K3, the strongest evaluated open-weight model, has substantially lower success rates than GPT 6, with the best score of 52.4% under OpenClaw (Figure 3). Aggregate performance is broadly repeatable across the three operational runs, while individual outcomes vary (§F.1.2). The mean success rate is 49.2%, compared with 32.9% for success in all three runs (Appendix Table 16).
Model rankings are largely preserved across harnesses. After averaging each model’s success over the four settings, we compare every pair of the twelve models (66 pairs) under the bare harness and each end-user harness. The bare-harness ordering is preserved in 251/264 comparisons, and no model moves more than two places in the twelve-model ranking. Rankings vary more within individual settings, where models can move up to four places (§5.5).
Failure analysis
Most failures in ST and MT involve an incorrect final service state, as judged by the assertion code or DB-diff verifier (95.0% and 92.9% of all failures, respectively). Attempts ending because of call or token limits, incorrect refusals, or malformed responses are classified separately as execution-completion failures (2.3% of all failures) (§F.1.3).
5.3 Steering default behavior under instructions
IF and MTIF were constructed by adding behavioral instructions to tasks that a reference model could otherwise solve. Many observed failures reflect this intended challenge: 30.6% of failed attempts pass every state and final-response check but violate an instruction (Figure 4).
Different models violate different kinds of instructions.
Figure 5 compares models’ violation rates across instruction categories (§D.4.1), averaged equally across all five harnesses. Averaged across models, instruction rubric violation rates are highest for instructions about what to say and how to format it (response content and presentation), when to ask for clarification or proceed without asking (clarification and assumptions), and which procedures to follow, such as avoiding redundant tool calls (process constraints).33 3 Appendix Figure 17 shows the bare-harness results. The overall trend is similar to that of Figure 5, which means that harness-specific instructions do not change the pattern. The same three categories have the highest average violation rates. The three GPT models are among the four most compliant overall. Models differ across categories: GPT 6 Astra has the lowest rate for clarification and assumptions (1.1%), GLM 5.2 for process constraints (10.0%), and Gemini 3.8 Flash for ordering (1.8%) and response requirements (3.8%). DeepSeek V4 Flash has the highest violation rate in all nine categories.
Figure 4: Rates of the combined outcomes of the state, response, and instruction verifiers in IF and MTIF, averaged over all models, the five harnesses, and three runs.

Figure 5: Violation rates of instruction rubrics in IF and MTIF tasks, averaged over the five harnesses: three-run means
±
\pm
across-run SD (percentage points), computed after averaging harnesses within each run. Each model column averages IF and MTIF equally. Parentheses show the number of distinct rubrics, not the number of tasks. Appendix Table 5 describes the rubric categories.
Agents often fail to obtain missing information from the user.
MT tasks are designed to require information available only from the user through clarification or confirmation. The MT prompt tells agents to search the apps for context and ask for information absent from them. Nevertheless, 29.5% of MT attempts end after a single agent turn without a user reply (Figure 6; percentage of ‘‘solved, never consulted’’ and ‘‘failed, never consulted’’). Only 4.7% of these succeed,44 4 Among the 18,000 MT attempts, 248 are scored as successful without consultation. These usually involve a default choice matching the annotated answer or workspace evidence suggesting it (§F.2.2). compared with 50.5% after a reply. Consultation is more common in MTIF, and this may reflect its construction: annotators started from a multi-turn task that the reference model could solve, then added behavioral instructions until it failed (§D.4).
5.4 Multi-turn clarification
Figure 6: Success and user consultation rates in MT and MTIF by model. Consultation denotes cases where at least one user reply exists other than the simulator’s termination signal. Each model–type bar averages over the five harnesses and three runs.
Consultation differs substantially across models.
In MT, consultation ranges from 47.7% (Gemini 3.5 Flash) to 96.2% (Astra). Consultation does not always mean that the agent asked a relevant question, though: in a qualitative review, 22/30 Claude Fable 5 first messages requested the withheld information, and the rest did not, e.g., reporting completion based on a guessed value (§F.2.1).
5.5 Performance across harnesses

Figure 7: Success rates for six models (all models: Appendix Figure 19). Labels show three-run means
±
\pm
across-run SDs. Green: absolute bare-harness success. Other cells: absolute success (above) and difference from the bare harness (below, percentage points; blue: gain, red: loss). The final row weights all twelve models equally. Comparisons are exploratory; uncertainty and repeatability are discussed in §F.3.2 and §F.1.2. Differences are computed from unrounded means. B = Bare, H = Hermes, OC = OpenCode, OH = OpenHands, OCl = OpenClaw.
End-user harness benefits depend on the model and setting.
Figure 7 shows each end-user harness’s change in success relative to the bare harness. Averaging equally across models, settings, and end-user harnesses gives a mean difference of -0.05 percentage points. Harness–setting means range from -3.0 points for OpenClaw on IF to +3.3 for OpenClaw on ST. However, specific model–harness combinations show large gains and losses relative to the bare harness within individual task settings (§F.3.1). OpenClaw’s ST gain for Claude Sonnet 5 appears in all three runs, although individual task outcomes remain variable (§F.1.2). Lower bare-harness success is weakly associated with greater harness benefit, but does not reliably identify which configuration benefits (§F.3.2).
Task outcomes vary within as well as across harnesses.
For the same model, task, and run, attempts under the bare harness and an end-user harness have different outcomes in 24.7% of comparisons. Comparing different runs of the same model, harness, and task gives 21.7%. Cross-harness disagreement thus exceeds rerun disagreement by 3.0 percentage points, but substantial variation occurs even without changing the harness. Therefore, these reversals alone do not establish that particular harnesses reliably solve distinct sets of tasks. The rerun comparison and additional outcome summaries are given in Appendix Table 15 and Appendix Figure 21.
OpenClaw shows distinctive behaviors in our experimental setup.
OpenClaw’s tool-call distribution has a higher upper quartile, particularly on MT (Appendix Figure 22). OpenClaw’s search guidance and shell-based tool interface may contribute to these higher call counts, although their contributions cannot be separated in this comparison (§E.1).
Comparison of tasks solved only by Bare or OpenClaw
In our qualitative review of Claude Sonnet 5’s ST trajectories, OpenClaw-only successes often involved finding or reconciling evidence from a wide range of services that Bare missed, whereas Bare-only successes occurred when OpenClaw completed much of the workflow but made a narrow execution or final-response error (§F.3.1). On one MT task, GPT 5.6 Sol under OpenClaw made 151–159 tool calls across the runs searching the services for information that only the user could provide, whereas under Bare it asked the user and obtained it.
6 Conclusion
MultiVerse evaluates cross-service delegation under behavioral instructions, user clarification, and multiple harnesses. The quality of the benchmark is supported by multiple rounds of task and service quality control, human audits of the simulator and verifiers, and assessment using the Agent Benchmark Checklist. Across the twelve models, the highest model–harness mean success rate is 70.0%, and the highest for an open-weight model is 52.4%. Agents frequently fail to obtain needed user information, and their instruction-following strengths differ across constraints. Harnesses achieve similar success rates when averaged across all twelve models and task settings, but changing the harness can substantially improve or reduce success for a particular model and setting. MultiVerse provides a trustworthy testbed for improving agents’ tool-use behavior in real-world task delegation under various harnesses.
Acknowledgments
We thank Slav Petrov for supporting this work and Charles Kwong for his constructive feedback on the paper. We also thank Pillar AI, Turing, and Mercor.