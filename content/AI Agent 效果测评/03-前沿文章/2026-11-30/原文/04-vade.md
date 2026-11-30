# 原文存档｜VADE: A Verifiable Agent Data Engine from Professional Sources

> 来源：arXiv:2611.30202v1（cs.AI）　｜　日期：2026-11-23
> 原文链接：https://arxiv.org/abs/2611.30202
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

VADE: A Verifiable Agent Data Engine
from Professional Sources
Xiangchao Chen Zhiheng Lyu Kai Zhang Xueguang Ma Ping Nie Wenhu Chen Affiliation: University of Waterloo University of Illinois Urbana-Champaign The Ohio State University Email: chasechen98@gmail.comhttps://tiger-ai-lab.github.io/VADE/
Abstract
Language agents have demonstrated their practical value, particularly in software engineering, where abundant public code and executable tests support training and evaluation at scale. Extending this success to other professional domains, such as law and finance, is not straightforward: many agent tasks involve open-ended analysis, making high-quality outcomes difficult to verify and, in turn, difficult to use as scalable supervision. As a result, high-quality tasks in these domains are still largely expert-authored, making them expensive to scale and limiting their use for training. To address this bottleneck, we introduce VADE, a data engine that automatically constructs verifiable analysis tasks from publicly available sources used in professional practice. VADE exploits a simple asymmetry: professional analyses are difficult to solve because the relevant evidence must first be found and interpreted, but much easier to verify once that evidence is fixed. During task synthesis, the engine first constructs a reference analysis from source evidence and asks an independent agent to reproduce its conclusions from the same evidence without seeing the reference analysis. Only after the analysis is verified is it compiled into an open-ended task with an item-level scoring contract, allowing the same task to support both evaluation and training. We apply VADE across four professional domains; in an independent expert review of 186 finance tasks, 93.5% meet a high bar for source fidelity, answer correctness, and evaluation fairness. In finance, these tasks expose substantial remaining model errors, particularly unsupported facts and inferences, while training on verified solver trajectories improves held-out performance and yields gains that transfer to public finance benchmarks such as Finance Agent Benchmark v2. Together, these results suggest a practical path toward scalable, verifiable supervision for open-ended professional tasks.
1 Introduction
Language agents, which follow natural-language instructions to act in real or simulated environments (Su et al., 2024; Sumers et al., 2024), have become practically useful for a growing range of complex tasks. Much of this progress comes from agent data, the tasks and trajectories from which agents learn to act (Zeng et al., 2024; Prabhakar et al., 2025; Zhang et al., 2026a). Tasks with verifiable outcomes are especially valuable: they evaluate agents directly and, once solution trajectories are filtered by their outcomes, also train them. Coding agents show this most clearly (Yang et al., 2024; Wang et al., 2025): public repositories supply realistic tasks at scale, and executable tests make every outcome cheap to verify, so the same tasks serve as benchmarks (Jimenez et al., 2024) and as training environments (Pan et al., 2025; Yang et al., 2025; Jain et al., 2025).
However, other professional domains, such as law (Guha et al., 2023) and finance (Islam et al., 2023), have not yet seen the same progress, largely because their tasks are hard to verify. Many agent tasks in these domains involve open-ended analysis: the agent must find evidence scattered across the sources used in practice, interpret it under the right basis, period, and scope, and deliver a conclusion that holds under stated conditions. The sources provide evidence rather than answers, and no test can be executed against the conclusion. In a filing, for example, what drives a change in profit depends on which basis is used and how each adjustment is treated. Without an executable check, reference answers need expert review, and solver trajectories cannot be filtered at scale. As a result, tasks in these domains are still written mostly by experts. GDPval (Patwardhan et al., 2026), APEX (Vidgen et al., 2026; Bennett et al., 2026), Finance Agent Benchmark (Bigeard et al., 2025; Vals AI, 2026), BigFinanceBench (Wang et al., 2026), and the Legal Agent Benchmark (LAB) (Grupen et al., 2026) evaluate agents on realistic work tasks against expert-written criteria.
Automated task synthesis scales, but existing methods obtain verifiability by restricting the task. TaskCraft (Shi et al., 2026) uses tool-executable facts as reference answers, FinForge (Matlin et al., 2026) reduces tasks to multiple choice, and AGORA (Guo et al., 2026) limits the answer to a single number. QUEST (Xie et al., 2026) keeps research tasks open-ended, but its reference answers and rubrics are produced by the same process that writes the tasks, with no independent check. What is missing is a way to verify the reference answer of an open-ended analysis task without relying on experts or narrowing the task.
We introduce VADE, a data engine that automatically constructs verifiable analysis tasks from public sources used in professional practice (Figure 1). VADE is built on an asymmetry between solving and verifying a professional analysis: a solver must first find and interpret the relevant evidence, whereas a verifier given that evidence need only derive the conclusions from it. The engine first finds candidate analyses in the sources through ten discovery routes (Table 6) and builds a reference analysis for each from quoted evidence; code checks every quotation against the sources and recomputes every arithmetic step. The reference analysis is then verified by independent reproduction: a second agent derives its conclusions from the same evidence without seeing them, and a third agent compares the two analyses and attributes every difference either to the task, which is repaired, or to the reproduction, which is rerun. Only after the reference analysis is verified is the question written, together with an item-level scoring contract that specifies what a correct answer must contain and what fails it outright. Because every answer can be judged item by item against the scoring contract, the same task supports both evaluation and training.
We apply VADE across four professional domains: finance, law, medicine, and energy. In finance, it delivers 1000 tasks across 25 industry groups, and in law, 372 tasks across 12 practice areas (§3). In an independent review of 186 finance tasks, experts judged 93.5% to meet a high bar for source fidelity, answer correctness, and evaluation fairness (§3.4). In finance, the tasks remain far from solved: six models reach pass rates of 19.4% to 66.4% (§4.2), and unsupported facts and inferences, the most common error, appear in 85.9% of failed answers (§4.3). The same tasks also serve as supervision. Training Qwen3.5-27B on verified solver trajectories from 400 tasks raises its pass rate from 6.7% to 21.3% on 75 held-out tasks, and the gains transfer to four public finance benchmarks; on Finance Agent Benchmark v2, it improves from 29.6% to 51.9% (§5).
Taken together, these results show that open-ended professional tasks need not trade verifiability for scale. Verifying each reference analysis by independent reproduction removes the need for expert authoring without narrowing the task, and the resulting tasks are hard enough to expose where current models fail and reliable enough to train on. We see VADE as a step toward agent data for professional work that grows with the available sources rather than with expert time.
2 The VADE Engine
Discover
an analysis the sources
can support
Independent reproduction
the reproducer, the same evidence,
no answer
atom
conclusion
Question written last
then reviewed
from the solver’s view
Solve and judge
question in, verdict out
Candidate
Verified
reference
Frozen
task
sources
evidence fragments
?
target conclusion
ten routes start from

sources

published analyses

earlier verified tasks

model failures
novelty check
duplicates
exit
difficulty screen
easy ones
exit

reference analysis
independent
reproduction

compare atom by atom
equivalent
differs
task defect: repair
reproducer error: reproduce again
?
conclusion
question
question
?

validity
review
hidden reference

scoring contract
defect: repair,
refreeze,
review again
frozen

consistency review
sees the full task
answer
sources
scoring
contract
two judges,
a third one
adjudicates
any failed item fails
failure signals, judge disagreements and specification gaps seed the next discovery round
Figure 1: The VADE engine. Each panel hands one artifact to the next: a candidate found in professional sources, a reference analysis verified by independent reproduction, and the frozen task, whose question is written only after the reference analysis is verified and is all the solver receives. A defect returns to the stage that caused it (dashed red).
VADE turns sources used in professional practice into tasks whose reference analyses are verified before any question is written. Its design follows the asymmetry of §1: an analysis is hard to solve because its evidence must first be found and interpreted, but much easier to verify once that evidence is fixed. The engine therefore builds a reference analysis from evidence in the sources, verifies it by independent reproduction from the same evidence, and only then writes the question.
Each delivered task has three parts (Figure 2). The question states one analytical objective, an information cutoff, and the allowed tools; it is all the solver sees. The reference analysis is the complete answer to the question, built from the sources and hidden from the solver. It reaches its conclusion through answer atoms: the values and categories that a correct answer must contain. Each atom records its tolerance, the evidence it rests on, and the derivation that produces it. The scoring contract turns the reference analysis into scored items: every answer atom, and the fatal conditions that fail an answer outright. It also lists the accepted alternatives and maps every requirement of the question to the atoms that answer it.
Question. SouthState’s consolidated allowance for credit losses (ACL) rose 33% from December 2024 to June 2025. Is this representative of higher portfolio loss content, or non-diagnostic once gross-loan growth and loan-population mix are controlled for? Reconcile the acquired and non-acquired loan populations at both dates before judging. Answer atoms (8, all required), e.g. total gross loans $33,902,927K
→
\to
$47,267,247K (+39.42%); ACL coverage 1.3724%
→
\to
1.3139%; representativeness_classification: non-diagnostic. Fatal conditions (7), e.g. incorrect_judgment: calls the increase representative of higher loss content; unsupported_inference: treats arithmetic growth contributions as acquisition causality. Accepted alternatives, e.g. “purchased credit deteriorated” for PCD; amounts in millions, not thousands.
Figure 2: A task at a glance: the SouthState allowance task, with part of its scoring contract. The task’s reference analysis and scoring contract are summarized in Appendix D.3.
Sections 2.1–2.4 follow the four panels of Figure 1. The complete procedure is described step by step in Appendix A.1, with the full flowchart (Figure 4), what each role is allowed to see (Figure 5), and a worked example (Appendix A.3). An orchestrator agent coordinates the flow: it dispatches each step, assesses the result, and decides whether a candidate is repaired or archived, but writes nothing that enters a task. Each step is carried out by a separate worker agent that receives only the inputs the step needs; the worker that reproduces a reference analysis never sees its conclusion, and a reviewer judges each question first from the solver’s view alone. No worker output is accepted until code checks that every quotation appears verbatim in the sources, that every arithmetic step recomputes to its stated result, and that every cross-reference resolves. A defect found at any step returns the candidate to the earliest step it affects; a candidate that fails a step outright, or cannot be repaired within its budget, is archived with its reason (Figure 3).
2.1 Discovery
Sources are registered in the form in which they are obtained: web pages, structured filing data, PDF documents, tables and workbooks, audio and video, and images. Each is rendered into text that can be quoted verbatim, and the rendering is frozen together with the original file. A candidate is not yet a question but an analysis the sources can support: a central object, a target conclusion, and the relationships in the sources that must hold for the conclusion to follow (for the task of Figure 2: the allowance for credit losses rose 33% while loans grew 39%). Candidates enter through ten discovery routes that start from primary sources, published analyses, earlier verified tasks, or known model failures (Appendix A.2). A candidate that passes a novelty check, which removes duplicates, goes to a worker that ties each relationship to an evidence fragment (a verbatim quotation with its location) and writes the smallest set of answer atoms needed to evaluate the candidate. A candidate whose sources do not support a unique answer exits here.
The sources support far more relationships than are worth turning into tasks, so a difficulty screen runs before any verification and without solving the candidate. From a view of the candidate with every answer value hidden, a worker without tools scores the shortest path a professional would take to the outputs, and a second worker ranks the batch (Appendix A.1). The top candidates proceed and the bottom ones are archived. The middle ones undergo difficulty evolution: a source-supported relationship that changes the conclusion is added and the result re-enters.
2.2 Reference Analysis and Independent Reproduction
A reference analysis counts only once a second worker has reproduced it independently and every atom agrees. A worker first reopens the sources and treats nothing from discovery as established. For each evidence fragment, it checks that the quotation supports the stated relationship and that its entity, period, unit, basis, and population match those of the analysis, and it searches the sources for omissions that would change the answer. It then writes out every computation from the evidence fragments to the conclusion and produces the reference analysis, including the conditions under which its conclusion holds (in Figure 2, the atoms include the coverage ratio at each date).
The reference analysis is then verified by independent reproduction. A second worker, the reproducer, receives only the analytical objective, the evidence fragments, and a description of each required output that does not reveal its value, and must derive every output from the evidence alone. Because the evidence is already fixed, the reproducer works on the easier, verification side of the asymmetry. A third worker compares the two analyses atom by atom. Agreement is not proof, so this worker also reopens the evidence and checks the premises the two analyses may share. Every difference that could change an atom is traced to its cause: a defect in the task returns the candidate to the earliest affected step for repair, while an error by the reproducer leads to a fresh reproduction. Only a candidate whose two analyses are equivalent continues. The verified analysis is then registered as an instance of a problem family, defined by its analytical objective, the roles its evidence plays, and the shape of its relationships and outputs; later candidates may extend a family only after it passes a separate review on multiple instances (Appendix A.1).
2.3 Question and Scoring Contract
The question is written last. Starting from the verified reference analysis, a worker writes the question: one high-level analytical objective, with the basis, period, and information cutoff that make its answer unique; the cutoff is set from the dates on which the sources became public. The scoring contract is written with the question, and code checks that every requirement of the question maps to atoms and every atom to a requirement. All three parts are then frozen together as one version; any later change creates a new version and keeps the old one.
The frozen task then enters the quality gate. In the validity review, a reviewer sees only what the solver will see and, with access to public sources, judges whether the question is professionally meaningful, whether its answer is unique, and whether it can be answered with the allowed tools from information available before the cutoff. Then, in the consistency review, a reviewer receives the full task and the source files and checks that the question, the reference analysis, and the scoring contract agree with one another and that reasonable alternatives are accepted. When a review fails, an adjudicator confirms each finding against the task; only confirmed defects are repaired, and the repaired task is refrozen and reviewed again. A final pass may polish only the question’s wording; code then confirms that every step has passed before delivery.
2.4 Solving and Judging
The solver receives the question and the tools of a solving environment modeled on an expert-annotated benchmark in the domain, and must locate and read the sources itself. Two judges rule on every item of the scoring contract, a third settles their disagreements, and each domain decides how the item rulings combine into a verdict on the whole answer (§4).
3 Production at Scale
3.1 Preparation
The sources of the finance run are the public materials an analyst works from: periodic and current filings of listed companies and their exhibits, earnings releases and call transcripts, investor materials, regulators’ orders and letters, and market and macroeconomic data. The sources of the legal run are the public materials a lawyer works from: codes, regulations, and the Federal Register; court dockets and opinions; regulators’ enforcement documents and guidance; and transaction agreements and securities litigation filings. We collected 96,524 finance files across 25 GICS industry groups and 53,498 legal files across 12 practice areas that we defined; Appendix A.5 gives their breakdown by channel and the sources of the energy and medicine runs.
The orchestrator and the workers at every stage ran mainly on GPT-5.6 Sol; steps that require several agents also drew on other model families, including DeepSeek V4 Flash, Grok 4.6, and Claude Opus 5.
3.2 Production Run
Figure 3 shows the funnel of the finance run, from 96,524 source files to the 1000 delivered tasks. On average, one task was delivered for every 2.9 candidates proposed. Attrition is concentrated before the reference analysis is built and at review. The legal run proposed 871 candidates and delivered 372 tasks.
Discovery
Reference
Question

Sources read
96,524 source files
→
\rightarrow
16,303 relationship statements

Candidates proposed

After novelty check

Integrated

Reference built

Frozen

Delivered
19,860 answer atoms
duplicate: 300 (10.5%)
unsupported: 802 (31.3%)
too easy or evidence incomplete: 245 (13.9%)
unreproducible or no problem family: 44 (2.9%)
review failed or repairs exhausted: 469 (31.9%)
Figure 3: Production funnel of the finance run: the candidates remaining after each stage, with the archive reasons between stages and their share of the candidates entering the stage. The first row, the input, is not drawn to scale.
At least 76.7% of the delivered tasks needed one or more repairs, and the repaired tasks went through a median of two repair rounds. The most common cause of repair was a mismatch between the question and the scoring contract: a required item the question did not ask for, a precision stricter than the sources support, or a reasonable equivalent answer the contract did not accept. In independent reproduction, the comparison exposed a defect on the task side, which was then repaired, in 5.9% of the finance candidates and 16.2% of the law candidates. At first review, the validity review returned 22% of the finance tasks and 7% of the law tasks, and the consistency review 47% and 38%. Among the delivered tasks, the validity review returned 21.2% of the finance tasks and 5.6% of the law tasks at least once, and the consistency review 44.5% and 24.0% (Appendix F.5).
Measured in tokens of the constructing model, the median task costs 24.4M tokens (interquartile range 17.7–34.1M). To keep the tasks verifiable, the engine spends more on verifying a task than on finding it: evidence and reference construction, independent reproduction and comparison, and review and repair together account for 34% of the total, compared with 28% for discovery, integration, and difficulty screening. By agent rather than by stage, the orchestrator’s own judgment and checking account for 88% of the total.
3.3 The Task Sets
In all, VADE delivered 1000 tasks in finance and 372 tasks in law, together with preview sets of 85 energy and 85 medicine tasks from smaller runs. The finance set covers all 25 GICS industry groups and uses the nine task categories of Finance Agent Benchmark v2 (Vals AI, 2026); the legal set covers 12 practice areas and uses the four task types of LAB (Grupen et al., 2026). On average, a task draws on 1.6 sources and 13.1 evidence fragments, and its scoring contract has 11.9 answer atoms and 8.0 fatal conditions.
Larger runs of the same engine produced extended sets: 642 law tasks in the same 12 practice areas and four task types, VADE-Energy, with 211 tasks in ten task categories, and VADE-Medicine, with 205 tasks in six (Appendix B).
3.4 Human Review
Two reviewers with backgrounds in finance independently reviewed 186 tasks. For each task they checked four things: whether the task is realistic and close to the work finance professionals actually do, whether every cited value can be found at its stated location in the sources, whether the core conclusion is correct, and whether a reasonable alternative exists that the scoring contract does not accept. At least one reviewer flagged 15 tasks, and one of the reviewers then re-examined these against the sources. Of the 186 tasks, 93.5% needed no substantive revision, and the re-examination confirmed substantive problems in the remaining 12, of which 9 concern scoring fairness.
One expert with a legal background reviewed 50 law tasks under the same criteria and found a substantive problem in 1. Two models also reviewed 50 tasks in each of the four domains under the same criteria: on the finance tasks they found every problem the experts found, and in energy and medicine they flagged 2 to 4 of the 50 tasks, of which a re-review by the authors confirmed 2 in energy and none in medicine. Appendix H gives the agreement between the reviewers and the full results. We will release 100 tasks sampled from the delivered tasks, with their sources, reference analyses, and review notes, on the project website (https://tiger-ai-lab.github.io/VADE/) as a quality showcase.
4 The Tasks as a Benchmark
4.1 Setup
We turn the delivered tasks into a benchmark and evaluate models in each domain’s solving environment. The finance environment follows the tool interface of the Finance Agent Benchmark: the solver finds its sources using web search, EDGAR search, and a document reader, and submits its answer as text. The legal environment follows the sandbox of LAB: the solver works on local materials with file tools and delivers files or text. Both environments are detailed in Appendix B.1.
Following the implementations of the Finance Agent Benchmark and LAB, we grade with language-model judges (Zheng et al., 2023; Tan et al., 2025) under a fixed procedure. Every answer is graded by two judges, GPT-5.6 Sol and Claude Opus 5, item by item under the scoring contract. In the finance environment, the judge first reads the whole answer and checks the solver’s retrieval record without seeing the scoring contract, then rules on every item and fatal condition; in the legal environment, it reads the delivered files and rules on every item. In both, an answer passes only if every item passes. When the two judges disagree, their itemized findings are passed to a third judge, whose ruling is final. The full judging rules are in Appendix B. On 60 answers that human reviewers graded independently, the judge and the reviewers agree on 96.7% of the item rulings (Appendix B, Table 14).
4.2 Model Performance
Table 1: Pass rates on VADE-Finance, VADE-Law, VADE-Energy-Preview, and VADE-Medicine-Preview (top to bottom) by model and task category. A task passes when every item of its scoring contract passes; the highest rate in each column of a block is in bold. VADE-Energy-Preview and VADE-Medicine-Preview are preview sets from smaller runs. Category abbreviations are expanded in Appendix B.
VADE-Finance
Model
Qual.
Quant.
Mkt.
Comp.
Prec.
Adj.
Earn.
Discl.
Model.
Overall
Grok 4.6
DeepSeek V4 Flash
Claude Opus 5
Qwen3.8-27B
GLM-5.2
MiniMax-M3
VADE-Law
Model
Analyze Draft Review Research
Overall
Claude Opus 5
Grok 4.6
DeepSeek V4 Flash
Qwen3.8-27B
GLM-5.2
MiniMax-M3
VADE-Energy-Preview
Model
Reg. Mkt. Gen. Rel. Scen. Stor. Dem.
Overall
Grok 4.6
DeepSeek V4 Flash
Claude Opus 5
GLM-5.2
Qwen3.8-27B
MiniMax-M3
VADE-Medicine-Preview
Model
Reg. Trial Discl. Safety Label
Overall
Grok 4.6
Claude Opus 5
DeepSeek V4 Flash
GLM-5.2
Qwen3.8-27B
MiniMax-M3
On the finance tasks, overall pass rates range from 19.4% to 66.4%. Grok 4.6 leads by more than twenty points; DeepSeek V4 Flash, Claude Opus 5, and Qwen3.8-27B cluster between 34% and 43%; GLM-5.2 and MiniMax-M3 are lower. Qualitative analysis is the weakest category for four of the six models: Grok reaches only 54.1% on it, Opus 18.9%, and MiniMax 5.4%. Precedents and comparables break the overall order: DeepSeek passes 60.0% of precedent tasks, more than Grok.
On the legal tasks, Claude Opus 5 and Grok 4.6 are close, at 66.0% and 64.5%, and the other four models keep the order they have in finance. Opus leads on the analysis and research tasks and Grok on review. Drafting is the weakest task type for four of the six models, yet Qwen3.8-27B has the highest drafting score of any model. On the two preview sets, Grok 4.6 again leads, at 59.8% in energy and 73.4% in medicine, and MiniMax-M3 is again last.
Results of six more recent models on finance tasks and on the extended law, energy, and medicine sets are in Appendix B, and turn, time, and length statistics in Appendix B.1.
4.3 Failure Analysis
For every failed answer, the judge records which of six whole-answer checks it fails; one answer can fail several. Unsupported facts and inferences are by far the most common, present in 85.9% of failed answers. The SouthState task of Figure 2 illustrates the pattern: the allowance for credit losses rose 33% in nominal terms, and the sources determine that this rise is non-diagnostic, because gross loans grew 39% over the same period and acquisitions changed the loan mix, so coverage actually fell. All six models reach this conclusion, but each then adds a claim: three attribute the change in the allowance to the acquisitions, an inference the sources do not support and one of the task’s fatal conditions (Appendix D.3). Internal inconsistencies appear in 64.8% of failed answers and unmet requirements in 57.2%, usually alongside an unsupported inference; errors of scope or period (37.6%), computation or units (32.6%), and professional concept (29.6%) are less frequent but rarely occur alone. Appendix C gives the distribution by model and task type, the classification procedure, and case studies for each kind.
5 The Tasks as Supervision
5.1 Setup
We split the finance tasks into 400 training and 75 test tasks, keeping tasks that share a source, a family, or near-duplicate content on the same side and matching the industry and category mix across sides. On the training tasks we fine-tune Qwen3.5-9B and Qwen3.5-27B on verified solver trajectories (Appendix E), and evaluate on the held-out test tasks, VADE-Finance-Test, with the solving environment and judges of §4, reporting the pass rate and the item pass rate, the share of an answer’s scored items that pass. We also evaluate on the public questions of four external finance benchmarks, FAB v1 (Bigeard et al., 2025), FAB v2 (Vals AI, 2026), BigFinanceBench (Wang et al., 2026), and FrontierFinance (Zhang et al., 2026b), with a leakage filter (Appendix E). In law, energy, and medicine, we fine-tune Qwen3.5-9B for four epochs on 182, 94, and 68 training tasks and evaluate on 63, 25, and 23 held-out tasks; in each domain, the training and test tasks share no task and no source. We also evaluate on LAB in law and on the public tasks of LifeSci Diamond (Arca, 2026) in medicine (Appendix E).
5.2 Results
Table 2: Pass rate (P) and item pass rate (R) of Qwen3.5-9B and Qwen3.5-27B before fine-tuning and after 4 and 10 epochs, on VADE-Finance-Test and on the public questions of four external finance benchmarks. The best value of each model in each column is in bold.

VADE-Finance- Test
FAB v1
FAB v2
BigFinance- Bench
Frontier- Finance
Model
Stage
P
R
P
R
P
R
P
R
P
R
Qwen3.5-9B
base

epoch 4

epoch 10
Qwen3.5-27B
base

epoch 4

epoch 10
On VADE-Finance-Test, after ten epochs Qwen3.5-27B raises its pass rate from 6.7% to 21.3% and its item pass rate from 70.1% to 85.3%. Qwen3.5-9B passes no whole task, but its item pass rate rises from 40.8% to 73.1%.
Both models also improve on all four external benchmarks. The largest gains in pass rate are on FAB v2 for Qwen3.5-27B, from 29.6% to 51.9%, and on FAB v1 for Qwen3.5-9B, from 30.0% to 54.0%. The item pass rate mostly rises more than the pass rate, and since training used only VADE tasks, the external gains suggest the tasks teach a transferable procedure rather than answers.
Table 3: Pass rate (P) and item pass rate (R) of Qwen3.5-9B before fine-tuning and after 4 epochs in law, energy, and medicine, on the held-out VADE tasks of each domain and on two external benchmarks. The best value in each column is in bold.

Law
Energy
Medicine

VADE-Law- Test
LAB
VADE-Energy- Test
VADE-Medicine- Test
LifeSci Diamond
Model
Stage
P
R
P
R
P
R
P
R
P
R
Qwen3.5-9B
base

epoch 4
Table 3 gives the results in the other three domains. On the held-out VADE tasks, the pass rate rises from 1.6% to 12.7% in law, from 0.0% to 8.0% in energy, and from 0.0% to 13.0% in medicine, and the item pass rate rises in all three. On LAB, the pass rate rises from 0.8% to 4.1% and the item pass rate from 47.5% to 63.3%. On LifeSci Diamond, no task passes in full before or after fine-tuning, and the item pass rate rises from 26.4% to 42.8%.
6 Related Work
Table 4: Automated task construction methods compared. “Indep.”: a second agent reproduces the reference from the evidence without seeing it; rejection sampling and solver panels re-solve the task but do not rebuild the reference. ✓: yes; ~: partial; –: no.

Deliverable
Reference from
Verification
Indep.
Execution oracle available
SWE-Gym, SWE-smith, R2E-Gym
code patch
repository tests
execution
CLI-Universe
command sequence
technical materials
fail-to-pass tests
TaskCraft
short answer
tool execution
rejection sampling
~
No execution oracle
FinForge
multiple choice
LM synthesis, curated corpus
LM validation, expert spot-check
AGORA
single value
workplace documents
solver filtering
~
SPARK
short answer
knowledge-graph path
graph facts
WebSailor-V2
short answer
entity in web-expanded graph
LM judge
QUEST
long-form report
synthesized rubric tree
rubric reward
VADE (ours)
complete analysis, item contract
professional sources
independent reproduction, cross-family review
✓
Automated task construction.
Methods differ in where the reference answer comes from and what checks it (Table 4). With an execution oracle, a task is verified by running it: software tasks against repository tests (Pan et al., 2025; Yang et al., 2025; Jain et al., 2025; Liang et al., 2026), terminal tasks against fail-to-pass tests (Hua et al., 2026), and tool tasks by re-executing the tool (Shi et al., 2026; Prabhakar et al., 2025). Without one, existing methods narrow the task until it can be checked, to multiple choice (Matlin et al., 2026), a single value over workplace documents (Guo et al., 2026), or an answer fixed by a knowledge graph (Park et al., 2026; Li et al., 2026), or keep a long-form deliverable but trust a reference from the same process that wrote the task (Xie et al., 2026; Cai et al., 2026). VADE keeps the deliverable a complete analysis and replaces the oracle with a reference reproduced independently from the sources.
Professional benchmarks and agentic training.
Expert-authored benchmarks grade professional deliverables against expert judgment or rubrics, across occupations (Patwardhan et al., 2026; Vidgen et al., 2026; Bennett et al., 2026), in finance (Bigeard et al., 2025; Vals AI, 2026; Wang et al., 2026; Zhang et al., 2026b; Ramesh et al., 2026), and in law (Grupen et al., 2026); they define the task format and grading that VADE reproduces without expert authoring, and we adopt their solving environments (§4) and public questions as transfer targets (§5). Our training is the rejection-sampling recipe of STaR (Zelikman et al., 2022) as applied to agents (Zeng et al., 2024; Pan et al., 2025), with the scoring contract as the filter; neighboring methods go on to reinforcement learning on their own tasks (Shi et al., 2026; Xie et al., 2026; Li et al., 2026; Park et al., 2026), for which the item-level contract is a reward of the same kind (Appendix G).
7 Discussion
7.1 Which Steps Need a Frontier Model
Appendix F reports the ablations: direct generation without the engine (F.3), a simple inspector in place of independent reproduction (F.4), and what each step contributes (F.5). Here we ask how capable a model each step needs. We replayed the complete production trajectory of one finance task with the open-weight Qwen3.8-27B, a capable solver (Table 1): at each of the 81 model steps, it redid the step from a snapshot of the environment, and we rated both its output and the original on whether each could be used downstream as is (Table 5). Qwen’s output was usable as is at 27 steps and unusable at 21, compared with 57 and 11 for the original run. It matches the original on well-bounded steps, such as the novelty check and numerical reconstruction, but falls short on steps that call for judgment or self-checking: it passes a task after explaining away a conflict it has noticed, and it reports checks it has not completed. These steps require more than the ability to solve the tasks (Appendix F.1).
Table 5: Outputs of the original run and of Qwen3.8-27B at the 81 model steps of one finance task: usable as is, needs fixes (the main work can be kept), or unusable (a key decision is wrong or no complete output is produced). A step counts under a kind of error if it made the error or, when its job was to check, let it pass.

Original run
Qwen3.8-27B
Usable as is
Kind of error
Needs fixes
Unusable
Needs fixes
Unusable
Unstated requirement
Wrong decision
Unverified claim
Incomplete handoff
Wrong format
Factual slip
No output
Total
7.2 Findings from Production
The answer comes before the question.
If the question is written first and an agent then searches the sources for its answer, the question tends to fix requirements that the evidence may not support: of 20 such attempts, 15 reached an answer that appeared to pass verification, but five of them first needed details corrected, against one of the same 20 when the question is written last. A task built this way can also be unreliable even when its answer is reproduced independently: in one case, the question was written from the selected evidence alone, while the sources supported a better answer. This is why VADE writes the question last (Appendix F.2).
Length is not difficulty.
More sub-questions do not make a task harder: across tasks with 5 to more than 20 contract items, the six models’ pooled pass rate stays between 33% and 40%. Instead, models fail at judgments that change the conclusion, such as which scope, version, or definition of the data applies; difficulty evolution therefore adds such a relationship rather than more sub-questions (§2.1, Appendix F.2).
7.3 Limitations and Future Work
Model and judge bias.
An automated engine carries the biases of its models into the tasks, and model judges carry their own; sources from professional practice, workers from several model families, and judging procedures taken from expert-annotated benchmarks reduce these biases but cannot remove them (Appendix B).
Dependence on the sources.
The engine can only pose questions whose answers the collected sources determine: every atom must rest on evidence that can be quoted and recomputed, so analyses that need unpublished or unquotable data cannot become tasks, and domains with a richer public record yield more and harder tasks.
Cost.
A task costs a median of 24.4M constructing-model tokens (§3.2). Reusing verified problem families and moving substitutable steps to cheaper models would lower it.
Reinforcement learning.
We fine-tuned only on verified solver trajectories; the answer atoms and scoring contracts can also serve as verifiable rewards for reinforcement learning, which we leave to future work.
8 Conclusion
We introduced VADE, a data engine built on the asymmetry between solving and verifying a professional analysis: each reference analysis is verified by independent reproduction before the question is written, so tasks stay open-ended without expert authoring. The resulting tasks pass expert review at a high rate, expose where current models fail, and improve a smaller model when used for training. These results show the potential of scaling verifiable agent data for professional work beyond what experts can write.