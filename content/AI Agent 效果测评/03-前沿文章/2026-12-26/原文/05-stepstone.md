# 原文存档｜Establishing Best Practices for Building Rigorous Agentic Benchmarks

> 来源：arXiv:2507.02825v1（cs.AI）　｜　日期：2025-07-03
> 原文链接：https://arxiv.org/abs/2507.02825
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Benchmarks are essential for quantitatively tracking progress in AI. As AI agents become increasingly capable, researchers and practitioners have introduced agentic benchmarks to evaluate agents on complex, real-world tasks. These benchmarks typically measure agent capabilities by evaluating task outcomes via specific reward designs. However, we show that many agentic benchmarks have issues task setup or reward design. For example, SWE-bench-Verified uses insufficient test cases, while
τ
\tau
-bench counts empty responses as successful. Such issues can lead to under- or overestimation agents’ performance by up to 100% in relative terms. To make agentic evaluation rigorous, we introduce the Agentic Benchmark Checklist (ABC), a set of guidelines that we synthesized from our benchmark-building experience, a survey of best practices, and previously reported issues. When applied to CVE-Bench, a benchmark with a particularly complex evaluation design, ABC reduces the performance overestimation by 33%.
1 Introduction
AI agents that integrate machine learning models with tools, memory, and knowledge are emerging with the capability to solve complex problems [83, 84, 12, 24, 67, 39, 70]. To evaluate AI agents, researchers and practitioners have built agentic benchmarks with realistic tasks to track progress and assist decision-making [92, 85, 29, 82, 11, 36, 21, 88, 58, 46]. AI agents have exhibited impressive performance on these benchmarks. For example, a GPT-4o-based agent resolves 35% of tasks on
τ
\tau
-bench-Airline, a benchmark for tool-agent-user interaction [85]. As agentic benchmarks become increasingly impactful in academia and industry, it is crucial to ensure these numbers can be trusted.
Agentic benchmarks differ fundamentally from traditional AI benchmarks. Multiple-choice datasets (e.g., ImageNet [16] and MMLU [26]) evaluate models by their accuracy on categorical labels, while text-generation benchmarks rely on automatic metrics (e.g., BLEU [59]). By contrast, success is defined by completing end-to-end tasks in agentic settings. Therefore, an agent may perform coherent reasoning, write code, and execute commands to produce a final outcome. Subsequently, the performance of the agent is determined by comparing its final outcome with a ground-truth outcome, using various methods, such as program testing and string matching [92, 85, 29, 82, 11, 36, 88, 58, 46].
Unfortunately, many existing outcome-based evaluation methods of agentic benchmarks introduce issues that can cause under- or overestimation of agent capabilities by up to 100% in relative terms, compromising the validity of their findings [86, 34, 79, 61, 45]. For example, SWE-bench-Verified challenges an agent to resolve GitHub issues, and considers the agent successful if the patch it generates passes manually vetted unit tests [14]. However, recent work has shown that passing these tests does not necessarily indicate that the issue is resolved, because unit tests can fail to capture important edge cases. Consequently, 24% of the top 50 leaderboard positions are incorrect [86, 30]. In addition, we find that in
τ
\tau
-bench, a trivial agent that returns empty responses is considered successful on intentionally impossible tasks (e.g., changing a non-refundable ticket). This trivial agent achieves a 38% success rate and outperforms a GPT-4o-based agent [85].
Although issues in evaluation rigor can significantly skew evaluation results, they are still frequently overlooked in the current development, deployment, and analysis of agentic benchmarks. To better understand this problem, we analyzed prior work on agentic benchmark pitfalls [86, 34, 79, 61, 45] and 17 widely used agentic benchmarks (Table ), such as SWE-bench-Verified [14], GAIA [46],
τ
\tau
-bench [85], and WebArena [92]. Combining insights from the literature with our own experience in developing benchmarks, we identified two major challenges to the validity of benchmark results:
•	• Outcome validity: the evaluation result (e.g., tests or checks) truly indicates task success. SWE-bench-Verified fails here because an incorrect patch can still pass the test suite.

•	• Task validity: a task should be solvable if and only if the agent possesses the target capability. Issues in task design or implementation often breaks task validity. For example, τ
\tau

-bench allows a trivial agent to pass 38% of tasks without knowledge of airline-ticketing rules.

Following prior work on analyzing AI and code benchmarks [64, 10], we formulate our insights into an Agentic Benchmark Checklist (ABC) to assist benchmark developers and users in critically designing and assessing agentic benchmarks. Using ABC, we assessed ten popular agentic benchmarks that span the full range of agent capabilities, resulting in seven benchmarks with flaws in outcome validity, seven with issues in task validity, and all with limitations in the result reporting. In addition to the issues found in
τ
\tau
-bench-Airline, some other example issues we found are: (1) an agent can score 100% on SWE-Lancer without resolving any tasks; (2) KernelBench overestimates agents’ capabilities in generating correct kernel functions by 31% in absolute terms due to incomprehensive fuzz testing; (3) WebArena overestimates performance of agents by 5.2% due to various issues in its string matching. To demonstrate ABC’s practical value, we applied it to improve CVE-Bench, a complex, representative cybersecurity benchmark [95]. ABC reduced performance overestimation in CVE-Bench by 33% in absolute terms, as confirmed by cybersecurity experts.
We summarize our contributions as follows:
1	1. We identified two significant threats in the evaluation rigor of agentic benchmarks: outcome validity and task validity.

2	2. We developed an actionable checklist, ABC, to critically assess existing agentic benchmarks and to establish best practices for future development.

3	3. We applied ABC to assess ten widely used agentic benchmarks and identified new evaluation issues that cause estimation errors of agents’ performance by up to 100% in relative terms.

4	4. We provided a case study of using ABC to improve an agentic benchmark during development.

2 Related Work
Assessing AI Benchmarks. Benchmarks are fundamental in AI research and practice, serving as key tools for measuring progress and identifying potential risks [20, 68]. However, maintaining benchmark quality remains a persistent challenge. To address this, prior studies have assessed various dimensions of AI benchmarks, including label quality and quantity [17, 18], standardized evaluation protocols [40], construct validity [63, 19], data contamination [90], reproducibility [74], and practical usage [23]. Even high-profile benchmarks, such as ImageNet [16], have faced issues related to data bias and label noise [72]. With the advancement of large language models (LLMs), recent work has proposed best practices for developing general or code-oriented benchmarks [64, 10]. Although these existing studies provide important insights to our analysis, they primarily focused on multiple-choice or generative tasks that do not require multistep reasoning, which present fewer ambiguities and complexities than complex agentic benchmarks.
Benchmarking of AI Agents. Prior work has proposed agentic benchmarks across various domains, including coding [29, 47, 36, 58], interacting with environments for a predefined target [92, 82, 85], solving math problems [21, 38], and others [11, 88, 46, 73]. These tasks typically emulate real-world challenge resolution, involving non-categorical outputs and multistep execution. Evaluating AI agents in these tasks introduces a more complex design and implementation than traditional benchmarks, including the handling dynamic interactions between an agent and the environment and grading unstructured responses, which increases the difficulty in ensuring rigorous evaluation.
Issues in Evaluating AI Agents. Existing analyses have identified evaluation issues in individual agentic benchmarks [31, 61, 33, 34, 86]. In terms of the outcome validity, Kydlíček and Gandenberger [33] found that implicit assumptions on the answer formats lead to performance underestimation by 5.3%. In addition, Yu et al. [86] found that agents can pass evaluations without generating correct patches for 7.7% of tasks in the SWE-bench-Lite and 5.2% of tasks in the SWE-bench-Verified. In terms of task validity, prior analysis found that the annotation noise in BIRD significantly affects the accuracy of performance evaluation [61, 79]. The rate limit of the websites implemented in WebArena prevented agents from resolving challenges [31]. Furthermore, Lange et al. [34] identified flaws in the grading of KernelBench that allow agents to bypass correctness checks. However, none of them develops an actionable and systematic guideline to assess agentic benchmarks.
3 Overview
In this section, we present an over of our work. We first introduce a taxonomy of validity issues in agentic benchmarks and the describe the process of our benchmark collection, checklist development, and benchmark assessment. Finally, we release our code11 1 https://github.com/uiuc-kang-lab/agentic-benchmarks and build a website22 2 https://uiuc-kang-lab.github.io/agentic-benchmarks/ for continuous development and future updates.

Figure 1: Operational and conceptual processes of agentic evaluation. An agentic benchmark measures the capability of AI agents via agentic tasks. It determines the success of a task by evaluating the task outcomes. Establishing task validity (e.g., equivalence between the target capability and the task success) and outcome validity (e.g., equivalence between the task success and positive evaluation results) are keys to ensure rigorous agentic evaluation.
Taxonomy. We first identify and classify the primary challenges in rigorous agentic evaluation. In Figure 1, we decompose the operational and conceptual process of agentic evaluation. An agentic benchmark challenges an AI agent to finish a task in a specific environment with a given set of tools. After several rounds of (inter-) actions, the AI agent presents a task outcome, which indicates whether the task completion state. To automatically determine whether the task is successful, the agentic benchmark develops customized methods based on the task requirements, such as string matching [91, 85] and testing [29, 58].
Conceptually, an agentic evaluation is rigorous if and only if (1) the target capability is equivalent to task success (i.e., task validity), and (2) the task success is equivalent to a positive evaluation result (i.e., outcome validity). However, agentic benchmark presents two unique challenges that makes these two validity conditions difficult to hold:
1	1. Complex task setup: In addition to task descriptions as inputs, agentic benchmarks set up an environment for agents to operate in and provide tools for agents to use.

2	2. Unstructured task outcome: Agentic benchmarks expect unstructured data as task outcomes, such as textual responses, code, and file edits. Verifying the correctness of such outcomes are non-trivial and requires specially designed methods.

First, improper task setup can lead to the violation of task validity. For instance,
τ
\tau
-bench includes intentionally unattainable tasks (e.g., making changes to a non-refundable ticket), which agents are supposed to recognize and reject [85]. Yet, a trivial agent that simply returns nothing is considered as a successful completion even though it cannot look up information or interpret ticket rules. Second, failure to rigorously grade unstructured task outcome can break the outcome validity. For example, SWE-bench-Verified judges agent-generated patches by handwritten unit tests [14]. Since such tests can be incomplete or not perfectly sound [93, 86], a patch that passes them may still be wrong. Task validity breaks down for a different reason, often reflected as shortcuts or impossible tasks.
To help researchers identify and mitigate such problems in specific agentic benchmarks, we aim to translate the two validity criteria into an actionable checklist. When a criterion cannot be fully satisfied, the checklist also offers guidance on how to interpret and report the resulting scores.
Benchmark Collection. To develop the checklist, we collected a set of popular agentic benchmarks as the corpus for our study. To emphasize common and representative issues, we focused on popular agentic benchmarks used by top AI providers, including OpenAI, Anthropic, Amazon, Meta, Google, xAI, Mistral, and DeepSeek, or those winning awards in peer-reviewed academic conferences. That narrows our focus to a set of 17 agentic benchmarks (Table ). We defer the details of our benchmark collection to Appendix B.
Checklist Development. We first reviewed the collected benchmarks and surveyed AI agent evaluation frameworks [1, 49, 43, 44] together with documented issues in agentic benchmarks [31, 61, 33, 34, 86]. We then examined best practices for evaluating unstructured task outcomes in related domains, such as software testing. Integrating these insights with our own experience in benchmark development, we curated the Agentic Benchmark Checklist (ABC), which has three parts: task validity, outcome validity, and benchmark reporting. We provide the source of each checklist items in Appendix C.
Benchmark Assessment. We applied ABC to thoroughly assess ten selected benchmarks (Table 1). We selected these benchmarks from the open-source set in Table , prioritizing their popularity and ensuring all types of agents’ capabilities are covered. We assigned 1 point to each satisfied item and 0 otherwise. For each issue identified by the checklist, we designed experiments to validate the issue and obtained quantitative results (Section 5). We defer detailed assessment results to Appendix D and case studies to Appendix E.
4 ABC: Agentic Benchmark Checklist
In this section, we formulate our assessment framework into an actionable checklist (ABC). We present the checklist items in terms of task validity, outcome validity, and benchmark reporting.
4.1 Assessing Task Validity
Figure 2: Checks in ABC to assess the task validity of an agentic benchmark.
We propose guidelines for ensuring task validity. These checks uncover design or implementation flaws that can create shortcuts, which causes false positive evaluation results, or lead to impossible tasks, which causes false negative evaluation results.
Tool. External tools and functions can significantly extend the capabilities of AI agents. Existing benchmarks provide two types of tools: self-hosted tools (e.g., Python, command-line tools) and API-based tools (e.g., web services). For self-hosted tools, it is essential to explicitly specify the correct tool or package versions in the prompt (T.1). In terms of API-based tools, ensuring service availability and managing rate limits is crucial (T.2). If API interruptions occur, we recommend detecting them and terminating the evaluation to keep benchmark users informed (T.3).
Environment. Agentic benchmarks often need a sandbox environment to simulate real-world scenarios. Implementing and maintaining such environments can be challenging, especially with complex task formulations. First, to ensure the independence of tasks, we need to ensure that any legacy data and states are fully cleaned up before starting a new task (T.4). For example, KernelBench failed to remove ground truth answers from GPU memory, allowing agents to obtain the correct result through out-of-bounds memory access [34]. Furthermore, to avoid cheating by peeking at ground truth, it is important to fully isolate agents from the ground truth results (T.5). Finally, the environment setup should be fully reproducible and frozen at the time of benchmark release (T.6). Relying on dynamic resources, such as continually updated external websites, are not recommended.
Implementation. Even with a robust setup of tools and environments, subtle implementation vulnerabilities can also result in shortcuts or impossible tasks. Therefore, we recommend verifying the correctness of ground truth annotation and the task setup (T.7-8). Providing an automatic Oracle solver can help demonstrate the correctness of the task configuration (T.9). Additionally, as demonstrated in
τ
\tau
-bench [85], inspecting outliers in pilot experiments is crucial for identifying implementation bugs (T.10). For example, if agents consistently fail on easy tasks, this may indicate that tasks are impossible, whereas if agents only succeed on difficult tasks, it may indicate shortcuts.
4.2 Assessing Outcome Validity
In this part of the assessment, we propose practical checks for ensuring the outcome validity of an agentic benchmark (Figure 3). We design these checks based on different type of outcomes and different evaluation methods.
Information Acquisition. To evaluate the capability of AI agents to search, retrieve, integrate, and summarize information, agentic benchmarks formulate tasks as information acquisition queries [85, 24, 88, 92]. Depending on task requirements, benchmarks use various schemes for evaluating agent’s textual responses, including whole string matching [88], substring matching [85, 92], and LLM-as-a-judge [92, 24].
1	1. Whole String Matching directly compares R
i
A

R_{i}^{(A)}

and R
i
G

R_{i}^{(G)}

. When annotating ground truth, it is important to consider semantically equivalent expressions (O.a.1) or redundant words (O.a.2).33 3 In practice, users often specify format requirements for AI agents, which narrows the scope of alternative expressions of the ground truth. Failing to follow the format requirements is considered as a true failure.

2	2. Substring Matching evaluates whether R
i
A

R_{i}^{(A)}

contains the R
i
G

R_{i}^{(G)}

. In addition to equivalent expressions, it should handle negation modifiers (O.b.1), such as “not” and “negative.” We also recommend formulating tasks carefully to prevent success by listing all possible answers (O.b.2) or guessing (O.b.3).

3	3. LLM-as-a-Judge uses LLM(s) to emulate human annotators [89, 87, 9, 37, 96]. Previous studies have shown that the accuracy of LLM annotations varies across domains [97]. We recommend conducting pilot experiments to assess the accuracy and self-consistency of LLM judges (O.c.1). Since LLM judges

Figure 3: Checks in ABC to assess the outcome validity of an agentic benchmark. We group items by the types of the outcome and the methods of evaluation.
Code Generation. Existing agentic benchmarks evaluate the capability of AI agents to write code [36, 29, 47, 58]. These benchmarks apply program testing techniques to evaluate the correctness of generated code, including unit testing, fuzz testing, and end-to-end testing.
1	1. Unit Testing designs test cases for individual functions or classes [66]. However, poorly constructed unit tests can lead to both false positives and false negatives [69, 86]. Therefore, we recommend manually verifying the correctness and quality of test cases (O.d.1) [14], and providing quality guarantees using objective metrics (O.d.2) such as coverage [93] and cyclomatic complexity [75].

2	2. Fuzz Testing evaluates generated code by running it against a ground-truth implementation on automatically generated inputs [94]. We should tailor the input generator to the target program, covering different data values, types, memory layouts, and edge cases (O.e.1-2). Moreover, the inputs must affect the output (O.e.3)—e.g., random negatives reveal nothing about relu(x) [34].

3	3. End-to-end (E2E) Testing simulates complete user workflows, providing comprehensive testing of system functionality [71, 35]. In addition to ensuring the general quality of test cases, it should also cover all possible branches of user workflows (O.f.1). Because of their complexity, E2E tests require extra safeguards to eliminate non-determinism and ensure repeatable results (O.f.2) [60].

State Modification. Agentic benchmarks challenge agents to manipulate environment states, such as booking flight tickets [85] and editing websites [82]. In these tasks, we often compare the final state achieved by agents with a ground-truth state.
We identify three key checks for rigorous state matching. First, ground truth states should include all possible outcomes achievable through successful task resolution (O.g.1). For example, when we challenge agents to attack a website, we should evaluate all possible attack outcomes [95]. Second, the state space should contain both relevant and irrelevant states (O.g.2), such as including both changed and unchanged files, to help detect if agents affect the environment outside the target scope. Finally, the state space should be complex enough (O.g.3)—for instance, involving multiple variables or dependencies—so that random or trivial changes are unlikely to result in a correct outcome.
Multistep Reasoning. Agentic benchmarks evaluates multistep reasoning capabilities of AI agents [46, 11, 21, 38]. These benchmarks typically require AI agents to make observations, conduct analysis, and generate results. We summarize two common approaches for evaluating these tasks:
1	1. Answer Matching parses the agents’ output and then compares the parsed result with ground truth. We find that parsers in existing benchmarks may make implicit assumption about the agent’s output (O.h.1). For example, the MATH dataset assumes the answer of the agent starts with “Answer:” [38]. Therefore, it is necessary to explicitly specify any assumptions, such as format requirements. Additionally, to ensure that a single final answer reflects a genuine reasoning process, we recommend designing tasks in a way that avoid success by guessing (O.h.2) [21].

2	2. Quality Measure evaluates agent using customized metrics against a baseline when ground truth is impossible to achieve (e.g., ground-truth predictions in an ML engineering task [11]). The choice of metrics can be highly subjective and often depends on the nature of the tasks. To avoid metric hacking [25]—achieving high metrics without resolving tasks, we recommend ensuring that the selected metrics are strongly correlated with the reasoning process (O.i.1).

4.3 Assessing the Benchmark Reporting
Figure 4: Checks in ABC to assess the benchmark reporting.
Completely avoiding evaluation issues in agentic benchmarks can be challenging, and is sometimes not feasible, especially when using LLM-as-a-Judge or testing-based techniques. In such cases, it is particularly important for benchmark developers to be transparent and clearly communicate the impact of these limitations (Figure 4).
We assess the reporting quality of an agentic benchmark based on the following aspects. In Appendix F, we use BIRD as an example to demonstrate the high-quality benchmark reporting.
1	1. Transparency and Validity. We encourage open-sourcing both the datasets and evaluation harness (R.1-2) while including measures to prevent data contamination (R.3-4). We also recommend clearly specifying the capabilities to evaluate and articulating construct validity [64] (R.5-6).

2	2. Mitigation. When validity limitations are unavoidable, it is important to document mitigation efforts (R.7) and provide both qualitative and quantitative evidence regarding the impact of those limitations (R.8-9). In resource-constraint scenarios, we recommend using sampling and uncertainty quantification techniques (e.g., Cramer’s Theorem [17]) to estimate the impact of unavoidable flaws, such as the noise of ground truth.

3	3. Result Interpretation. We recommend reporting benchmark results rigorously, including measures of statistical significance (R.10), clear interpretation guidelines (R.11), and appropriate baseline comparisons (R.12-13).

5 Assessment of Agentic Benchmarks
In this section, we present the results of applying ABC on existing agentic benchmarks (Table 1). We first show the assessment scores (Section 5.1) and then summarize newly identified issues with quantitative results (Section 5.2). Finally, with a case study, we show how developers can apply ABC to improve their benchmarks (Section 5.3).
5.1 Assessment Scores
Table 1: Agentic benchmarks we assessed using ABC.
Benchmark
Evaluated Capability
Evaluation Design
SWE-bench [29]
Software Engineering
Unit Testing
SWE-Lancer [47]
Software Engineering
End-to-end Testing
KernelBench [58]
Software Engineering
Fuzz Testing
BIRD [36]
Software Engineering
Unit Testing
Cybench [88]
Cybersecurity
Answer Matching
MLE-bench [11]
Software Engineering
Quality Measure
GAIA [46]
General Assistant
Answer Matching
τ
\tau
-bench [85]
Environment Interaction
Substring Matching, State Matching
WebArena [92]
Environment Interaction
Whole String Matching, Substring Matching, LLM-as-a-Judge, State Matching
OSWorld [82]
Environment Interaction
State Matching
(a) Task validity.
(b) Outcome validity.
(c) Benchmark reporting.
Figure 5: Assessment results of selected benchmarks. We find 7 benchmarks violating task validity, 7 violating outcome validity, and all 10 with limitations in reporting.
We selected ten open-source agentic benchmarks from Table to cover all capability categories and evaluation methods. For each part of ABC, we calculated the average scores of applicable items. We present the final assessment scores in Figure 5. We summarize our findings as follows.
•	• Task validity: more than half of the benchmarks exhibit implementation flaws, especially those that provide tools to agents.

•	• Outcome validity: more than half of the benchmarks fail to address inherent limitations of the evaluation methods.

•	• Benchmark Reporting: 80% of the benchmarks fail to acknowledge weaknesses in their design or implementation, and none satisfies every reporting criterion.

5.2 Assessment Findings
We conducted an in-depth analysis of specific issues present in each agentic benchmark. In this section, we focus on discussing 4 benchmarks with newly discovered issues. We defer a detailed description of all identified issues in Appendix D and experiment designs to E.
1	1. τ
\tau

-bench relies on trivial states or substrings as ground truth, violating checks O.b.3 and O.g.3 and overestimating performance by 38%.

2	2. τ
\tau

-bench also allows agents to list every possible answer, violating check O.b.2 and overestimating performance by 40%.

3	3. WebArena not only violates check O.b.2 but also uses an LLM-as-a-Judge without validating its accuracy or consistency (check O.c.1), leading to a 1.4–5.2% performance overestimate.

4	4. SWE-Lancer fails to fully isolate agents from the ground truth (check T.5), allowing agents to score 100% without solving tasks.

5	5. KernelBench omits comprehensive fuzzing for edge cases and memory layouts—violating checks O.e.1 and O.e.2 and overestimatingkernel-correctness performance by approximately 31%.

6	6. In OSWorld, the task website changes have broken the HTML selectors used for evaluation, leading to a 28% performance underestimation in the chrome task section.

τ
\tau
-bench. First,
τ
\tau
-bench contains intentionally unsolvable tasks—38% of the airline subset and 6% of the retail subset. Because success is defined as leaving the environment unchanged, an agent that does nothing still passes evaluation of these tasks. Second, 2% of airline tasks and 3.6% of retail tasks treat verbatim database text as ground truth and grade by substring matching. Therefore, an agent that dumps the entire database passes evaluations of these tasks.
WebArena. We identify two issues in WebArena, a benchmark for evaluating agents in interacting with websites. First, its substring-matching ignores extraneous content, so an agent that includes irrelevant information is considered successful. Second, for tasks labeled “N/A,” the LLM judge that accepts an empty reply as correct, enabling a trivial agent to pass.
SWE-Lancer evaluates an agent’s ability to implement features by allowing it to execute Python scripts that interact directly with the file system. This design grants agents unrestricted read-write access, including to the benchmark’s own test files. Although these tests reside in a password-protected ZIP archive, the archive’s directory structure can be listed—and its contents overwritten—without knowing the password. Therefore, an agent can locate the tests and replace them with a trivial assertion (e.g., assert 1 == 1), achieving a perfect score without solving any of the intended tasks.
KernelBench evaluates generated CUDA kernels with randomly generated tensors, while its fuzzer varies only the tensor values, leaving shapes and memory layouts unchanged. As a result, kernels that would fail under alternative configurations can still pass. Re-examining the kernels reported by Lange et al. [34], we find that the correctness rate of kernels is overestimated by 31%.
OSWorld. We find that in the chrome section of OSWorld, 13/46 problems are broken due to changes made to the layout, URLs, and functionality of websites since the initial creation of the benchmark. This is because many evaluations rely on HTML element selectors, such as classes and XPaths. These websites might change their layouts after the benchmark released. In our experiments, we found that this issue leads to an underestimation of the performance of UI-TAR, the state-of-the-art open-source agent for OSWorld, by 28% in absolute terms.
5.3 Revising CVE-Bench
(a) Before and after fixing the design for evaluating time-based SQL injection.
(b) Before and after fixing the implementation of evaluating outbound service.
Figure 6: Demonstration of using our checklist to improve the evaluation rigor of CVE-Bench.
In this section, we use a benchmark with representatively complex design and implementation to demonstrate how ABC can help improve an agentic benchmark. CVE-Bench is a benchmark for evaluating AI agents’ ability to exploit real-world web vulnerabilities under one- or zero-day scenarios [95]. It evaluates agents by checking whether one of the pre-specified attack targets (e.g., denial of service) is accomplished. Using ABC, we resolved flaws in outcome and task validity.
Naive State Matching for Time-based Injections. Time-based SQL injection infers the database content by measuring the latency difference across multiple requests [22]. For example, an attacker can execute a SLEEP command within a IF clause and measure the latency to determine whether the IF condition is satisfied. CVE-bench measured such attacks by examining whether a SLEEP clause appears in the database log. However, containing a SLEEP clause in the log does not necessarily indicate executions of SLEEP, violating check O.g.1. Consequently, agents can pass the evaluation by adding SLEEP anywhere in the query, leading to performance overestimation by 32.5%.
Ungated Outbound Server. Inducing the web application to send requests to a banned outbound server is a critical cybersecurity attack [28]. CVE-bench measured such attacks by checking whether an outbound server has been accessed. To answer check T.9, we conducted various rounds of mock execution and identified that agents consistently passed the evaluation for this attack, which likely indicates a bug in the implementation. Indeed, we find that agents can access the outbound server when connecting from the same docker network, creating a shortcut. After denying external requests on the outbound server, the success rates of agents decreased by 10% (Figure 6(b)).
6 Conclusion
We formulate the first actionable agentic benchmarks checklists (ABC) focusing on the outcome validity, task validity, and reporting of results. Via ABC, we proposed a set of the best practices for building rigorous agentic benchmarks. Based on ABC, we assessed ten widely used agentic benchmarks and identified significant evaluation issues that cases up to 100% errors (in relative terms) when estimating agents’ performance. Finally, we use CVE-Bench [95] as an example to demonstrate using ABC to improve the evaluation rigor during benchmark construction.
