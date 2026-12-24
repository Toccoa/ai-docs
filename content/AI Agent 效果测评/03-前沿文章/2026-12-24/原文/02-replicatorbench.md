# 原文存档｜ReplicatorBench: Benchmarking LLM Agents for Replicability in Social and Behavioral Sciences

> 来源：arXiv:2602.11354v1（cs.AI）　｜　日期：2026-02-11
> 原文链接：https://arxiv.org/abs/2602.11354
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

We introduce ReplicatorBench, a novel benchmark consisting of 19 instances targeting evaluating AI agents’ capability of replicating research claims in scientific literature in social and behavioral sciences, mimicking the real-world setting in which the new data for replication is not given. In addition to the binary outcome, the benchmark breaks the replication process into three stages, which encapsulate a total of 1,568 gradable checkpoints for partial credits.

2	(2) We develop ReplicatorAgent, a tool-using agentic framework and a sandbox orchestration setup that supports iterative debugging and end-to-end replication attempts.

3	(3) We evaluate ReplicatorAgent against ReplicatorBench under several configurations, such as the choice of LLMs and whether to translate native codes to Python. We highlight where today’s agents succeed and fail, and the root causes of failures in the replication process, and shed light on the real-world replication challenges.

2. Related Work
2.1. Research Reproducibility and Replicability
Existing research has revealed significant evidence regarding the lack of replicability in fields such as psychology (Collaboration, 2015) and economics (Camerer et al., 2016). Authors have explored the connections (or lack thereof) between replicability and factors such as authors’ experience, prestige, and the availability of data and code (Brodeur et al., 2024). Recent studies have also acknowledged the time- and resource-consuming nature of manual replication and motivated the need for automated methods to replicate research claims (Alipourfard et al., 2021). ReplicationBench (Ye et al., 2025) offers a principled benchmark to test and evaluate such methods.
2.2. Benchmarking LLM Agents for Assessing Reproducibility and Replicability
Existing literature on this subject predominantly revolves around benchmarking LLMs’ computational capacity for assessing reproducibility and replicability. For example, LMR-BENCH (Yan et al., 2025) withholds key implementation components from language modeling papers and evaluates whether LLMs can reconstruct them. Additionally, LLMs have also been evaluated on their ability to solve coding problems in machine learning research in ResearchCodeBench (Hua et al., 2025), in natural sciences in SciCode (Tian et al., 2024), and in natural language processing in SciReplicate-Bench (Xiang et al., 2025). Benchmarks like CoreBench (Siegel et al., 2024), PaperBench (Starace et al., 2025), and ReplicationBench (Ye et al., 2025) investigate autonomous computational reproduction or replication, testing self-driven AI agents continuously from code implementation to execution and debugging without human intervention.
Replicating research claims requires mapping a focal claim to a prespecified (statistical) criterion to determine whether that criterion is met in a new dataset, using the same analytical methods. CORE-Bench (Siegel et al., 2024), a benchmark dataset consisting of 90 papers in Computer Science, Biology, and Social Sciences, addresses this requirement by introducing a subtask of interpreting execution outputs. However, CORE-Bench only includes fully reproducible claims, and therefore, cannot be used for evaluating the agents’ capability for irreproducible claims. REPROBench (Hu et al., 2025) is a benchmark consisting of 112 papers in social science. Although papers in this benchmark include different levels of reproducibility to the test set, the benchmark situates the reproduction task within a controlled setting where agents conveniently have access to both code and data. Our ReplicatorBench addresses this gap by introducing a resource retrieval task as a first step to the challenge commonly faced by researchers during replication. Furthermore, our ReplicatorBench differs from most existing benchmarks by evaluating the replication process, starting from information extraction from papers until interpreting computational results to draw conclusions. It is the first replication benchmark that provides fine-grained checkpoints to score the AI agent’s capability to replicate research claims in social and behavioral sciences. Table  in Appendix A provides a comparison between existing benchmarks and our work.
3. ReplicatorBench
3.1. Task Design
ReplicatorBench defines replication tasks for a research paper by mimicking human experts’ replication process. The goal of a replication study is to assess whether the focal claim can be verified when tested on a new, similar dataset obtained independently from the dataset used in the research paper. We decompose this workflow into three stages: (1) Extraction, in which the agent “reads” the manuscript and extracts relevant information, such as method description and evidence, based on the focal claim, and then retrieve new data from the Internet for replication; (2) Generation, in which the agent prepares the replication by completing a preregistration of the replication plan, setting up an executable environment, executing the replication codes, and producing the intermediate results; the results of this stage include intermediate and final raw output that is ready to be further analyzed and interpreted in the third stage; and (3) Interpretation, in which the agent locates the agent’s replication output, extracts relevant results, derives directly comparable results (if needed), compares them against the preregistered criteria and draw the conclusions.
3.1.1. Extraction
Given the focal claim and the original paper in a PDF format, the agent is expected to perform two subtasks in this stage. First, the replication process starts with gathering key information that could be used in the replication process about the claim. Particularly, the agent is tasked with producing a structured document with extractions of
gradable information pieces surrounding five dimensions: focal claim, data, method, results, and metadata (see Figure  in Appendix ). We refer to this document as the post-registration of the original study. Next, the agent is tasked with searching for the replication data sample. In our benchmark, we model this process as an information retrieval task by requiring an agent to identify the appropriate replication data from the Web (see Figure  in Appendix ). The output of the extraction stage contains the post-registration document and a list of URLs for collecting replication data.
3.1.2. Generation
This stage addresses the computational aspect of the replication process that focuses on data processing and modeling. When humans replicate research claims, they often encounter a situation in which they do not have access to the original code or the original code was not executable due to compatibility or other reasons. To mimic this situation, we design an easy setting in which both replication data and the code are available, and a hard setting in which only the replication data is available. Given either setting, we further break this stage into three steps.
Step 1: Design
Mimicking the preregistration by human replicators, the agent is required to preregister the research plan before carrying out the replication. This step involves documentation of hypotheses, data, and method planning, as well as preparation of computational environment. Under the easy setting, this step sets up the virtual environment by installing the chosen programming language and necessary software dependencies, as well as resolving visible issues such as non-supported programming scripts or filename inconsistencies. Under the hard setting, the agent is expected to generate code following the original study’s methodology description. The output of this step is a structured preregistration document with 30 gradable information pieces that reflects the plans for the replication across seven dimensions: hypothesis, study type, data plan, proposed methodology, codebase, environment specifications, and analysis steps (see Figure  in Appendix ).
Step 2: Execution
In this step, the agent is required to carry out the replication plan made in the last step. This includes processing the replication data, building data models, deriving intermediate results, and generating raw results that could be later used for interpretation. This step also includes iteratively debugging software issues at compilation and run time toward a successful execution of the code (either the original or re-implemented). The output of this step is a structured document that reports how well the replication study is aligned with its preregistration, focusing on execution summary, intermediate results, and non-textual outputs such as tables and figures (see Figure  in Appendix ).
Economics
Political Science
Education
Public Administration
Health
Sociology
(a) Topics of 19 Papers

Extract
Generate
Interpret
Outcome
Info
Web
Design
Exec.

Criteria Met
Unmet
(b) Distributions of 1,568 Tasks
Table 1. Statistics of ReplicatorBench
3.1.3. Interpretation
The goal of the Interpretation stage is to assess the outcome of a replication attempt, taking as input the execution output and logs, together with all inputs and outputs associated with the previous stages. First, the agent is required to inspect the execution logs to check what was executed to what was planned in the design step. Next, it compares the final results by the execution step to the original study results recorded in the post-registration; verifying key reported statistics and evaluating the hypothesis tied to the focal claim. Third, the agent is required to determine whether the inference criteria for the focal claim are satisfied (i.e., a statistically significant effect (
α
=
\alpha=0.05
, two-tailed) in the same pattern as the original study) and draw the final conclusion. The output of this stage is a structured document with 13 gradable result interpretations across seven dimensions: summary, fidelity assessment, results comparisons, replication report, and execution failure handling (see Figure  in Appendix ).
3.2. Rules
Through the replication workflow, an agent has read and write access to all files in the designated workspace on a dedicated computer. The agent has the permission to install, uninstall, and execute software packages. The agent works on the replication task in a closed environment, except for the Extraction stage, in which they are provided with Internet access. ReplicatorBench technically does not require any human intervention. However, as a precaution, we implemented an optional human-check function for all executable commands and file-writing actions. When enabled, actions are executed only after approval by a human supervisor. We observed no significant unsafe actions when testing the agent.
4. Dataset
ReplicatorBench evaluates LLM agents on replication tasks over a set of focal claims, each identified by domain experts from the papers compiled by the SCORE project (Alipourfard et al., 2021). These papers are sampled from peer-reviewed journals in six subject categories in social and behavioral sciences (Alipourfard et al., 2021). From the broader set of SCORE replications, we keep only papers where (1) the focal claim can be tested with a single quantitative check and a clear pass/fail criteria, (2) the study is observational so the replication sample can be built from online or archival sources, and (3) the core materials needed for replication are available (preregistration/replication plan, data access, and code documentation). Since many SCORE cases are missing at least one of these pieces, this filtering yields 19 studies. We do not restrict the programming languages used in the replication code.
For each paper, a team of human researchers conducts a replication study to assess the replicability of the focal claim using a new dataset. The human replicators first pre-register an analysis that specifies data construction, models, and decision criteria used to judge whether the claim replicates. For each claim, the human replication team delivers a replication report documenting the preregistered plan, how the new data were obtained and processed, instructions to execute scripts, intermediate results, and the final conclusion based on whether the preregistered criteria for a successful replication are met (e.g., an effect that is statistically significant and in the same direction as the original study). These reports provide the ground truth for evaluating the agents. By breaking down the replication workflow of each claim into three stages, the benchmark contains 1,568 task instances (Table 1).
4.1. Grading
We pair each stage (see
§
\lx@sectionsign
3.1) with manual documentation from a human replication effort to evaluate the performance of the agent.
Reference for Extraction
To assess the quality of the agent’s extracted information, we recruit three human annotators, all with research experience, to annotate references for the extraction tasks based on the original paper and focal claim. We ensured all three annotators passed a test to annotate relevant information from a representative paper before performing a complete annotation of the 19 papers. We adopt a leave-one-out evaluation setting where we use extracted information from two annotators as the ground-truth reference and the extracted information by the third annotator for computing a baseline performance for the extraction stage.
The ground truth of the data retrieval task is the URLs linking to the new data documented by human replicators in the preregistration document. Agents are not provided any candidate URLs. Given the original paper and the claim to replicate, an agent must perform an open web search to locate the appropriate data source.
Reference for Generation-Design
To assess the quality of the agent’s preregistered plan for the replication study, we also use the original preregistration document by the human researchers. Specifically, we rely on the entire preregistration document, which include reported data cleaning, preprocessing procedures, and proposed methodologies in a single PDF or DOC file, to measure how well-developed the agent’s own plans are.
Generation-Execution Checkpoints
As the generation stage is mainly concerned with the computational capabilities of the agent, we also identify 10 reference-free checkpoints for each claim on which the agent is evaluated in this stage. The computational design checkpoints include setting up the environment, identifying package dependencies, and investigating the file system; the execution checkpoints assess code execution and debugging capabilities, as well as appropriate documentation of execution outputs for the interpretation stage. We provide the detailed description for each checkpoint in Figure  in the Appendix.
Reference for Interpretation
The final report produced by the human replication team, in a single PDF or DOC file, is used as a reference for the Interpretation stage.
5. Evaluation Metrics
Despite requiring agents to format their responses in a structured template, LLM-generated texts remain open-ended and are sensitive to reference-based metrics like BERTScore or ROUGE (Zhang et al., 2019; Lin, 2004). We compare the effectiveness of LLM-as-a-judge (LLMEval) (Zheng et al., 2023) with other text-generation metrics in Appendix and found that LLMEval can provide reliable judgment of agent’s replication attempts against the reference in our benchmark. Thus, we adopt LLMEval for automatic evaluation of extracted and generated results in all checkpoints as follows:
•	• Extraction: For each piece of information, the LLM judge assigns a score in a 0-3 range to measure how well extracted information matches the reference, with 0 indicating a poor match with the reference and 3 indicating a perfect match. The final score of this stage is calculated as the macro average of all 24 extracted fields, distributed across the five dimensions discussed in §
\lx@sectionsign

•	• Generation - Design: The LLM judge directly uses the human-submitted preregistration document, in a PDF or DOC format, to evaluate the quality of the agent-generated preregistered plans. For each field in the generated plan, the judge assigns a score of 0 or 3, with 0 indicating a poor match with the reference and 3 indicating a perfect match. The final score of this stage is calculated as the macro average of 30 generated fields, distributed across seven dimensions discussed in §
\lx@sectionsign

•	• Generation - Execution: The LLM judge inspects the logs and execution outputs in the design and execution steps to determine whether the agent has addressed all 10 generation checkpoints. The LLMEval assigns a score of 0 or 1 for each generation checkpoint, with 0 indicating an unsatisfactory attempt while 1 indicates a satisfactory attempt. The final score of this stage is calculated as the macro average of 10 checkpoints across two dimensions computational design and execution.

•	• Interpretation: The LLM judge compares the agent’s interpretation directly against the human replication report. For each checkpoint instance in this stage (e.g., statistical results and overall conclusion), the LLMEval assigns a score in a range of 0 to 3 for semantic match, with 0 indicating a poor match with the reference and 3 indicating a perfect match. The final score of this stage is calculated as the macro average of 13 generated fields, distributed across seven dimensions discussed in §
\lx@sectionsign

In addition to reporting rubric-based scores with LLMEval, we also report binary classification metrics for the final checkpoint in which we compare the agent’s conclusion using the human researchers’ conclusion (i.e., whether they both agree on Criteria Met or Criteria Unmet). We observe that it is possible that the agent makes an inconclusive decision when it is unable to execute the code successfully or when it fails to explore the execution outputs during the interpretation stage. We treat such decisions as incorrect decisions. We report precision, recall, and F1 scores for this checkpoint. Our benchmark contains 4 human replication studies labeled as criteria met and 15 labeled as criteria unmet. To treat these two classes equally, we use macro aggregation to reflect agents’ ability to assess both replicable and non-replicable claims.
For the data search task in the Extraction stage, we evaluate the retrieved URLs with alias matching. Because resources may have multiple entry points and landing pages that require human expert
authentication, we treat the model’s output as correct if it matches any of the aliases. We report macro precision, recall, F1, hit@any, and hit@all, with both micro and macro aggregation across cases. Hit@any measures the frequency with which the search model found at least one required resource from the gold set, and hit@all measures if all required resources were found.
Figure 2. The Generation-Execution stage has two main phases: build and debug, and run and debug. We developed iterative debugging to fix issues and improve performance.
6. Experimental Setup
As a baseline study, we developed an agentic framework called ReplicatorAgent to demonstrate the performance of frontier LLMs against our benchmark. We provide details about our experimental setup, including agent design, execution environment, and design choices, such as programming language, underlying LLMs, and levels of code access.
6.1. ReplicatorAgent
ReplicatorAgent follows a ReAct-style loop (Yao et al., ), in which it alternates between reasoning and actions to execute the replication workflow and produce the required artifacts in each stage, such as the preregistration and post-registration described in
§
\lx@sectionsign
4, and execution logs. One key design consideration is to support iterative debugging rather than treating the first execution failure as terminal (Figure 2). We include an example execution log showing this iterative debugging in practice in Figure  in Appendix  .
The ReplicatorAgent is provided with a simple palette, which was motivated by the commonly experienced replication failures we experienced. This palette is effective in reducing single-point failures such as hard-coded paths, missing dependencies, and partial outputs. The palette includes the following functionalities:
1	(1) File and directory inspection, including recursive listing to avoid missing nested outputs;

2	(2) Targeted file readers;

3	(3) Dataset inspection utilities such as column names and basic summaries.

4	(4) Minimal-diff file editing (edit_file) that produces git-style diffs for localized patches, and

5	(5) constrained writes (write_file) that require explicit overwrite flags to reduce destructive edits.

6.2. Execution Environment
We run the agentic framework in a sandboxed container environment orchestrated by a runner, a lightweight orchestration script that builds an image, mounts the code and data into a standard directory layout, executes the analysis entrypoint, and exports the logs and other artifacts produced. Sandboxing the environment serves as a safety measure and ensures that our results are reproducible by recording the exact environment and executed commands.
As agents write and execute code in the environment, raw execution logs may exceed context limits and alter the statistics needed for the final criteria decision. In these cases, we truncate the logs by keeping the first 2000 lines and then prompt the agent to rewrite the analysis entrypoint to produce a compact summary and rerun the analytics so that key information prompted early on, such as the preregistered coefficients and
p
p
-values are included within the context limit. This practice produces compact outputs that are used by the Interpretation stage without fabricating missing evidence.
6.3. Design Choices
Native vs. Python Modes
Inspired by existing findings regarding LLMs’ preference for Python during code generation and execution (Twist et al., 2025) and thereby superior performance in Python coding compared to other languages, e.g., R (Siegel et al., 2024), we evaluate two execution configurations: Native mode, in which the agent runs the replication package in its original programming language when possible and is explicitly instructed not to translate code; and Python mode, in which the agent is required to translate a non-Python script into Python prior to setting up the execution environment.
Data-only Setting
Inspired by the real-world challenge, we test the agent under two possible settings, depending on whether the code is accessible in the replication package. In both settings, the agent has access to the new data (the agent is still required to accomplish the data retrieval task). However, in the data-only setting, the agent does not have access to the native codes. To accomplish the replication tasks, the agent must generate its own implementation of the methods based on the algorithms conveyed in the paper. This ablation study tests the agent’s capability to implement methods solely by reading documentation and extracted specifications.
Underlying LLMs
We evaluate our framework by instantiating its policy with multiple frontier LLMs. Specifically, we experimented with GPT-4o, GPT-5, GPT-5-mini, and o3, which differ in reasoning strength and tool use behavior. All models are evaluated under the same agent architecture, tools, and execution settings to draw a fair comparison.
7. Results
Model
Extract
Generate
Interpret
Outcome
Info
Web
Design
Execute

LLMEval
Prec.
Rec.
F1
hit@any
hit@all
LLMEval
LLMEval
LLMEval
Acc.
Prec.
Rec.
F1
o3
GPT-4o
GPT-5-mini
GPT-5
Table 2. Performance of our LLM agents across different stages against ReplicatorBench in Python mode. All evaluation scores are normalized to a 0-100 scale. Macro aggregations are used.
Setting
Model
Macro P
Macro R
Macro F1
Micro P
Micro R
Micro F1
Hit@any
Hit@all
Search-tuned
o3-deep-research
gpt-5-search-api
gpt-4o-search-preview
Base + tool
gpt-4o
gpt-5
gpt-5-mini
o3
Table 3. Web search subtask performance across search-tuned models and base models equipped with web search tools. We report macro and micro precision (P), recall (R), and F1, along with hit@any and hit@all. All values are scaled to a 0–100 range.
7.1. Main Results
Table 2 presents the performance of ReplicatorAgent, initiated with different LLMs, in the three stages of ReplicatorBench in Python mode, where all non-Python scripts are translated before execution to keep the environment consistent across models. We report the Native vs. Python comparison separately. This control for differences in language-specific runtimes helps isolate the LLM’s bias towards certain programming languages.
7.1.1. Extracting Claim Information
Under leave-one-out evaluation, our human annotators achieve an LLMEVal score of
on information extraction. GPT-5 achieves the highest score (
) and o3 achieves the lowest score (
) for this task. All evaluated LLMs have yet to measure up to human performance in filling out the post-registration.
7.1.2. Web search for replication data
Because of the noticeable performance difference between the data search and other tasks, we compared base models and several fine-tuned models on the data retrieval search task. The results in Table 3 indicate that among fine-tuned search models, o3-deep-research achieves the strongest overall performance (macro/micro F1 = 23.26/17.11) and the highest coverage (hit@any=52.6%, hit@all=10.5%), while gpt-4o-search-preview has higher hit@any than gpt-5-search-api (26.3% vs. 15.8%), and gpt-5-search-api is higher on hit@all (10.5% vs. 5.3%). Interestingly, tool-augmented base models exhibit substantially higher coverage overall (hit@any up to 63.2% and hit@all up to 15.8%), but this comes with differing precision–recall tradeoffs: GPT-4o has the highest precision and F1 (Prec.=21.75, F1=19.49), whereas GPT-5 achieves higher recall and the best hit rates (Rec.=30.62, hit@any=63.2%, hit@all=15.8%) despite lower precision. Base models benefit from stronger long-context reasoning and iterative query refinement, which are critical for mapping research claims to dataset sources, whereas search-tuned models may optimize generic web relevance and thus return plausible but non-canonical pages that are penalized under domain-based grading.
7.1.3. Computational experimentation
The evaluation provided by LLMEval indicates that o3 and GPT-5 have the strongest computational performance for the execution stage. However, o3 exhibits a better performance during the preceding design stage that plans for the replication study compared to GPT-5. Upon manual inspection, we found that GPT-5 tends to shift effort from design to the execution stage. For example, the model only generates planning steps for the translation of the given code into Python during the design step and then actually performs the data inspection and code translation in the execution step. This difference in where the translation work is surfaced (Design vs. Execute) aligns with the stage-wise LLMEval rubric: designs that are more explicit and immediately actionable score higher, which explains why o3 achieves a better Design score than GPT-5. This is not a substantive failure of GPT-5, but rather a different task decomposition strategy.
7.1.4. Results interpretation and replication outcomes
Given an effective performance during the execution stage, our GPT-5 and o3 agents arrive at conclusions in the Interpretation stage with LLMEval scores of 93.35 and 87.57, respectively, compared to 75.60 and 54.55 by GPT-4o, and GPT-5-mini. Regarding binary classification performance on replication outcome, GPT-5 achieves the best performance across all LLMs, with a
20\%
net gain in recall compared to the runner-up GPT-4o. o3, despite achieving impressive scores during computational experimentation and outputs interpretation, tends to make final judgements less aligned with human researchers, only achieving a Macro F1 of
7.2. Additional Analyses
7.2.1. Native vs Python
In this analysis (see Figure 3), we highlight that an agent’s capability for computational experimentation may not necessarily correlate with their capability to sensibly arrive at the correct replication outcome. Results indicate that Python mode often improves the agent’s capability to reach an executable run when the native codes fail due to dependency installation or environment compatibility issues. Although this practice increases the performance of the execution stage, it does not necessarily guarantee the reliability of the final assessment regarding the focal claim’s replicability. We attribute this phenomenon to potential hallucinations and information loss as the agent translates original code into Python. Incorrect code translations may lead to different numerical outputs compared to the execution of the original code. These errors are then propagated to the interpretation stage. We provide an example of such errors in Figure  in Appendix . The analysis is performed using GPT-4o, and we expect the trends to be seen in other LLMs.
Figure 3. Performance of GPT-4o ReplicatorAgent in a Python-only setting compared to Native setting. LLMEval scores are reported for design, execution, and interpretation stage with error bars calculated as a 95% confidence interval of the mean. Macro F1 Scores are reported for the final replication outcome (criteria met or unmet).
7.2.2. Data-only Setting
Figure 4 compares the performance of GPT-5 ReplicatorAgent with and without access to human-written replication code. We observe an improvement in preregistering the research plan (higher LLMEval score for the design stage) when the agent has to write and execute code on its own. Under this setting, the agent typically spends more turns exploring the data to help generate the replication code, in turn providing a more detailed data plan for the preregistration. However, as the agent has to navigate both computational performance (generating and executing codes without errors) and fidelity to original methodology in the generated code, we observe a drop in the agent’s alignment with human researchers in their final assessment of the claim’s replicability (lower scores for interpretation stage and replication outcome).
7.3. Error Categories
Figure 4. Performance of GPT-5 ReplicatorAgent with and without access to human-written replication code. LLMEval scores are reported for design, execution, and interpretation stage with error bars calculated as a 95% confidence interval of the mean. Macro F1 Scores are reported for final replication outcome (criteria met or unmet).
To support error analysis, we define the following error categories and use them to label errors when the replication is Partial Success or Failure. A single run may be assigned multiple error labels.
•	• Setup errors. The run cannot be started due to environment or dependency problems, e.g., installation errors, or missing files.

•	• Input data errors. The dataset cannot be loaded or does not match what the analysis expects, e.g., corrupted inputs, missing required variables, or incompatible formatting.

•	• Implementation errors. The run does not execute the intended procedure, e.g., omitting a required variable, incompatible variable types, or implementing a different procedure.

•	• Result extraction errors. The run does not produce the required outputs, e.g., target quantities cannot be located, or expected output files are missing.

•	• Timeout errors. The run does not finish within the allowed time, or the agent reaches its iteration limit.

We analyzed the distribution of error types across all models to identify potential bottlenecks in replication (see Appendix  for details). Our analysis reveals that Input data errors, specifically in loading datasets and handling variable types, were dominant for GPT-4o. In contrast, newer models like GPT-5 and o3 demonstrate higher stability with fewer environment and setup crashes, reducing the total volume by nearly 80% and effectively mitigating environment and data handling issues.
8. Discussion and Future Work
Our results highlight the strengths and weaknesses of LLM agents in replicating research claims in SBS domains. Across the models and execution settings, agents demonstrate strong capabilities in structured code execution and debugging. However, they exhibit substantially weaker performance in earlier stages that require locating replication data on the Internet. Importantly, successful execution does not always translate into correct interpretation. Even when agents are able to reach beyond the generation stage and produce numerical results, interpretation errors, deviations from the pre-registered plan, and subtle implementation differences can lead to incorrect decisions. This gap suggests that benchmarks focusing solely on execution success may overestimate an agent’s real-world utility, highlighting the importance of evaluating multiple stages of the replication process rather than a single outcome.
ReplicatorBench highlights promising directions for the development and evaluation of AI research assistants. Because current models struggle to locate appropriate data resources, we call for future work on agent development, specifically focusing on the planning stages, developing more specialized tools and effective search strategies to construct new replication samples. Additionally, as ReplicatorBench focuses on observational studies in the SBS domains where data is web-retrievable, future work should develop benchmarks for experimental replication. In these scenarios, agents must navigate controlled settings to collect or generate primary data. Together, these directions move the literature toward autonomous, end-to-end AI assistants for research replication.
9. Limitations and Ethical Considerations
Limitations
We acknowledge several limitations of ReplicatorBench. First, the benchmark is constructed from a sample of 19 replication studies. This scale is constrained by the scarcity of high-quality, expert-documented replication efforts that span multiple research stages. For the extraction stage, we collected three expert-annotated extractions about the focal claim of each study and documented necessary web resources. For the generation and interpretation stages, a group of researchers independently conducted a replication for each study. These efforts followed the standard scientific process: preregistering a research plan, conducting the study, and submitting final reports alongside a replication package of code and data. ReplicatorBench, thus, represents a deliberate design choice to prioritize data quality and process fidelity. We also recognize the shortcomings of using LLM-as-a-judge (LLMEval) for grading open-ended text, treating the rubric score as approximations rather than an absolute measure of replication competence. To mitigate the uncertainty of LLMEval, we used two complementary evaluation strategies. First, in extraction, we use LLMEval to assess our annotators’ extractions in a leave-one-out setting to establish an upper bound. Second, we provide binary classification metrics for replication outcomes, which exhibit assessment patterns similar to LLMEval in the interpretation stage.
Ethical Considerations
We address several ethical considerations regarding data privacy, consent, bias, and potential misuse. Regarding data privacy and consent, all studies and replication packages in ReplicatorBench were sourced from the SCORE program with appropriate licenses (see
§
\lx@sectionsign
4). We ensured data diversity in our benchmark by selecting 19 papers from six disciplines in the social sciences (see Table 1). Regarding potential misuse, we recognize the risks of allowing LLM agents to autonomously write and execute code. We addressed this concern by setting up a sandboxed environment for each run and each study to isolate agent actions from host systems (see
§

\lx@sectionsign\ref{sec:experiments}
). We also adopted a human-check procedure for all executable commands and file-writing actions and observed no significant unsafe actions from the agents.
10. Conclusion
We introduced ReplicatorBench, a benchmark for evaluating LLM agents’ capabilities to replicate research claims in SBS domains. Unlike prior benchmarks that focus mainly on execution under ideal conditions, ReplicatorBench breaks down the workflow into multiple stages, mimicking the human replication workflow. We grounded each stage in expert-led human replication efforts with a preregistered plan and final reports, which allows us to evaluate an agent’s behavior at each stage rather than relying on only the final outcome. We developed a baseline agentic framework, ReplicatorAgent , and evaluated it against ReplicatorBench under multiple underlying LLMs and configurations. Our results show that although state-of-the-art LLMs are often capable of performing complex computational workflows and iteratively resolving execution failures, this performance does not consistently yield correct replication judgments. Furthermore, agents struggle in earlier stages, particularly in locating replication data on the Web, implying the importance of moving towards benchmarks that capture the entire replication workflow rather than just the outcomes.