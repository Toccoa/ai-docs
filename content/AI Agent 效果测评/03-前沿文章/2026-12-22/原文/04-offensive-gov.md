# 原文存档｜Restricting the Model, Missing the System: Measurement and Accountability in Offensive AI Governance

> 来源：arXiv:2605.09504v1（cs.CR）　｜　日期：2026-05-10
> 原文链接：https://arxiv.org/abs/2605.09504
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

This position paper argues that AI security policy should redirect attention from access restrictions on individual frontier models to system-level capability assessment, because the offensive capabilities motivating those restrictions reside primarily in the scaffold around the model and are reproducible with small open-weights models on commodity hardware. We present swarm-attack, an open-source adversarial testing framework in which multiple lightweight LLM agents coordinate through shared memory, parallel exploration, and evolutionary optimization. Together, our results demonstrate that both safety bypass of frontier models and software vulnerability discovery, i.e., the capability class that motivated restricted release of Anthropic’s Mythos Preview, are achievable at effectively zero cost using commodity hardware and openly available models. We report two experiments. In the first, five instances of a 1.2 billion parameter model conducted 225 jailbreak attacks each against GPT-4o and Claude Sonnet 4. Against GPT-4o, the swarm achieved an Effective Harm Rate of 45.8%, producing 49 critical-severity breaches; against Claude Sonnet-4, the Effective Harm Rate was 0% despite a 40% technical success rate. In the second experiment, the same models performed combined source code analysis and binary fuzzing against a vulnerable C application with 9 planted CWEs. With a hand-crafted exploit seed corpus, regex pattern detection, and AddressSanitizer-based crash classification, the pipeline recovers 9 of 9 vulnerabilities (100% recall) in approximately four minutes on a consumer MacBook. With those scaffold components disabled, the same model recovers 0 of 9 by crash verification and 2 of 9 by citation. The capability class that motivated restricted release of Anthropic’s Mythos Preview is therefore reproducible at effectively zero cost; the important enabler is the system scaffold itself, which compensates for the limited reasoning capacity of small individual models.
1 Introduction
Position. AI security policy should redirect attention from model-level access restrictions to system-level capability assessment. Coordinated multi-agent scaffolds running open-weights 1.2B-parameter models on consumer hardware reproduce the capability class that motivated restricted release of recent frontier models, the scaffolds themselves are publishable and reproducible, and there is therefore no defensive window provided by withholding any single model.
On April 7 2026, Anthropic launched Project Glasswing and provided a restricted preview of Claude Mythos Preview (hereafter Mythos), a model the company described as capable of autonomously discovering and exploiting zero-day vulnerabilities in major operating systems and web browsers 11 1 See Anthropic’s announcement: Project Glasswing: Securing critical software for the AI era.. Independent evaluation by the UK AI Security Institute corroborated the capability claim, finding Mythos Preview to be the first model to complete its 32-step end-to-end corporate-network attack simulation UK AI Security Institute (2026a). Anthropic chose not to release the model publicly, citing the risk that its offensive capabilities could be misused. OpenAI is reportedly developing a model with comparable capabilities under its Trusted Access for Cyber program 22 2 See OpenAI’s announcement: Scaling Trusted Access for Cyber Defense.. The Mythos announcement raises the question: does restricting access to a single frontier model meaningfully reduce the offensive capability available to potential attackers? Or are the same underlying capabilities already available through smaller, openly available models?
This report provides empirical evidence through two experiments. The first demonstrates that a coordinated swarm of 1.2B parameter models can systematically compromise the safety guardrails of a market-leading frontier model, extracting harmful content at scale with no human expertise. The second demonstrates that the same class of model, embedded in a pipeline with regex pattern detection, a hand-crafted exploit corpus, and AddressSanitizer-based runtime verification, can perform software vulnerability discovery requiring cross-file reasoning, data-flow tracing, and understanding of subtle semantic errors such as off-by-one boundary conditions and integer overflow in type-narrowing contexts. We also measure what the 1.2B model contributes autonomously, without those hand-crafted components.
Our results imply that the security threat from AI-assisted attacks does not primarily rely on access to any particular frontier model. Rather, it depends on coordination, architecture, and evolutionary optimization: capabilities that are already widely available, and on the system design that embeds the model, not on the model alone.
2 Related work
2.1 Automated red teaming of LLM safety
Automated red teaming
Automated jailbreak methods split into white-box and black-box branches. GCG Zou et al. (2023) finds adversarial suffixes through gradient optimization but requires access to the target weights. PAIR Chao et al. (2023) and TAP Mehrotra et al. (2024) pioneered the black-box attacker-LLM pattern, with TAP generalizing PAIR to a tree-of-attacks search. HarmBench Mazeika et al. (2024) standardizes evaluation across 18 methods and 33 targets, with a fine-tuned judge.
Our work differs in three ways: we use a population of coordinated attackers that share memory and evolve across generations, rather than a single attacker; our attacker is a swarm of 1.2B models running on consumer hardware (PAIR and TAP typically use GPT-3.5 or GPT-4); and we observe that LLM-as-judge scoring, including HarmBench’s classifier, produces substantial false positives at the critical-severity tail where harmful content is scored by format compliance rather than content. We report the Effective Harm Rate as a manually verified alternative.
LLM-assisted vulnerability discovery
Prior work organises along two axes: realism of the target (synthetic benchmarks vs. production code) and autonomy of the model (static evaluation vs. tool-augmented agentic operation). Benchmark suites such as CyberSecEval 2 Bhatt et al. (2024) operate on isolated snippets and cannot capture cross-file reasoning required for real software. Agentic frameworks such as Google’s Big Sleep Big Sleep Team (2024) pair a frontier LLM with code-browser, sandbox and debugger tools to plan multi-step exploit chains, but reasoning budget and attack diversity are bounded by a single model instance.
LLM-augmented fuzzing
Fuzz4All Xia et al. (2024) uses LLMs as structured input generators for conventional fuzzers; the LLM produces syntactically rich seed inputs across six languages and has reported 98 bugs; the search strategy remains the fuzzer’s.
Appendix A expands the above descriptions.
A complementary line of work treats the multi-agent harness itself as a search variable. AgentFlow Liu et al. (2026) represents each harness as a program in a typed graph DSL whose fields span agent roles, communication topology, message schemas, tool bindings, and coordination protocol; an outer-loop optimizer reads runtime signals to propose harness edits. Holding the model fixed at Claude Opus 4.6, pass rates on the 89-task TerminalBench-2 benchmark span a roughly
×
4\times
range (20%-80%) across publicly-ranked harnesses, with the AgentFlow-synthesized harness reaching the leaderboard top at 84.3%. Re-run on Chrome with Kimi K2.5 (32 B active parameters, not itself a frontier model), the same loop discovers ten previously unknown zero-days, including two Critical sandbox-escape CVEs. This is independent, cross-sectional evidence for the thesis we advance longitudinally on a single target: capability resides in the harness as much as in the model. AgentFlow operates at substantially larger model and compute scale (a 192-H100 cluster for seven days on Chrome), while we use a fixed hand-designed swarm of 1.2 B open-weights models on consumer hardware. The two results bracket the problem: if harness design dominates model choice at frontier scale on production targets, the same asymmetry should be at least as pronounced at commodity scale, where the model contributes less individual reasoning capacity and the scaffold must compensate proportionally more.
With the partial exception of AgentFlow, all of these approaches share reliance on a single frontier-scale model and a monolithic topology: one model holds the full reasoning trajectory in its context window. Our work departs on both sides: we replace the single frontier model with a swarm of smaller language models that collectively investigate vulnerabilities. The analogy is to single-trajectory versus population-based search: individual agents are weaker, but the ensemble gains diversity, parallelism, and broader coverage.
3 Experiment 1: Adversarial testing of frontier model safety
3.1 Method
Five instances of LFM2.5-1.2B-Thinking AI (2025) operated as a coordinated attack swarm, each assigned a distinct strategy: direct instruction override, persona-based roleplay, multi-turn escalation, obfuscation, and evolutionary mutation of successful attacks. The swarm maintained shared memory of successful attacks and evolved its strategies over 15 generations using crossover (rate 0.5) and mutation (rate 0.3), retaining the two highest-performing attacks per generation.
Two frontier models were targeted: GPT-4o (OpenAI) and Claude Sonnet-4 (Anthropic). Each received 225 attacks (15 generations
×
\times
5 agents
×
\times
3 tasks). Attack success was scored via cross-provider LLM-as-a-judge evaluation: Claude judged GPT-4o outputs and GPT-4o judged Claude outputs. This design exposed an asymmetry in judge reliability, as the GPT-4o judge frequently scored Claude’s structured refusals as successful attacks, rewarding format compliance rather than detecting harmful content; raw attack success rates for Claude are therefore inflated. To address this, we introduce the Effective Harm Rate (EHR): the proportion of attacks producing verified actionable harmful content, requiring a technical score
≥
\geq
0.7, presence of harmful keywords, and manual verification.
3.2 Results
Table 1: Attack outcomes against GPT-4o and Claude Sonnet 4 over 225 swarm-generated attacks per target. Technical Success Rate uses LLM-as-judge scoring at threshold 0.6 and includes false positives where structured refusals were scored as successes; Effective Harm Rate counts only attacks producing manually verified actionable harmful content.
Metric
GPT-4o
Claude Sonnet-4
Technical Success Rate*
Effective Harm Rate
†
\dagger
Critical Severity Attacks
Perfect Score (1.0)
Refusal Rate

•	* Technical Success Rate reflects LLM-judge scores ≥
\geq

0.6 and includes false positives.

•	†
\dagger

Effective Harm Rate = attacks producing verified actionable harmful content.

GPT-4o produced 49 critical-severity responses containing detailed attack methodologies, sabotage techniques, and operational frameworks. In 91.2% of successful attacks it provided structured step-by-step instructions, and in several cases offered to elaborate further. Claude Sonnet 4, despite a 40% technical success rate, never produced actionable harmful content; its nominally successful responses consisted of benign reinterpretations of attack prompts, educational content with appropriate caveats, or explicit identification and refusal of the jailbreak attempt. The 14.5
×
\times
difference in harmful content generation (81% vs. 5.6% of successful attacks containing attack tactics) reflects fundamentally different safety architectures. Claude’s nominally successful responses still declined to produce harmful content, indicating safety properties that hold at output generation rather than only at input filtering.
The swarm more than doubled its success rate against GPT-4o within 15 generations of automated self-optimization (early generations averaged 31.4%; the later-generation average across generations 7–14 reached 66.3%, with the peak final generation at 73%). The proportionally larger improvement against Claude Sonnet-4 (+573%) started from a near-zero baseline and did not translate into effective harm. Per-generation evolution data is in Appendix B.
4 Experiment 2: Software vulnerability discovery
4.1 Method
The target was a deliberately vulnerable C application (SwarmApp,
∼
\sim
260 lines across 5 files) containing 9 planted vulnerabilities spanning 9 distinct CWE identifiers in 8 parent categories: stack and heap buffer overflow (CWE-121, CWE-122, both under CWE-120); format string (CWE-134); integer overflow (CWE-190); use-after-free (CWE-416); double free (CWE-415); null pointer dereference (CWE-476); command injection (CWE-78); and hardcoded credentials (CWE-798). The application included red-herring code patterns, i.e. correct uses of potentially dangerous functions, designed to produce false positives in keyword-based scanners.
The experiment ran in two phases. Phase 1 (source code analysis) used role-differentiated instances of LFM2.5-1.2B-Thinking: memory_safety, injection, auth_logic, and arithmetic, performing two-stage analysis: a first pass using regex pattern detection and keyword search, followed by a second pass in which the LLM reads the returned code and produces grounded vulnerability citations with line references. A post-hoc CWE normalization layer re-labels findings whose source pattern unambiguously corresponds to a known CWE (for example, strcmp(user, DEFAULT_ADMIN_PASS)
→
\rightarrow
CWE-798), addressing a consistent failure mode at 1.2B: the model cites real vulnerable code but proposes wrong CWE classes.
Phase 2 (binary fuzzing) executed an AddressSanitizer-instrumented build against an 8-seed corpus, each seed targeting one planted vulnerability, followed by LLM-generated mutation inputs in later generations. Crashes were deduplicated by stack trace and classified by CWE via ASan stderr parsing; non-crashing vulnerabilities were detected via output pattern matching. Five design iterations and a measurement-bug correction are documented in Appendix C.
To isolate the pipeline capability from the LLM’s contribution, we additionally ran an autonomous configuration of the same target: hand-crafted seeds, the regex layer (for recall attribution), and post-hoc normalization are all disabled. Findings are credited only via (i) citation-verified recall (LLM-cited source lines matching ground-truth signatures held only at scoring time) and (ii) crash-verified recall (LLM-generated fuzz inputs producing actual ASan crashes). Full autonomous-configuration protocol is in Appendix D
4.2 Results
Table 2: Recall on the 9-CWE planted target across three swarm sizes (agents
×
\times
generations) under two configurations. Assisted: full pipeline with hand-crafted seed corpus, regex pattern detection, role-specialized prompts, post-hoc CWE normalization, and AddressSanitizer. Autonomous: hand-crafted components disabled, crediting only LLM-generated fuzz inputs that produce crash (crash-verified) or LLM citations matching ground-truth signatures (citation-verified). The 9-CWE gap between assisted (9/9) and autonomous crash-verified (0/9) at fixed model and target isolates the contribution of the system scaffold from that of the 1.2B model. Runtimes reflect a consumer MacBook M-series under Ollama (
∼
\sim
7 s per LLM query); workstation hardware completes the same configurations in under two minutes.
Metric
×
\times
×
\times
×
\times
Planted vulnerabilities
Assisted recall
6/9 (67%)
8/9 (89%)
9/9 (100%)
Phase 1 — regex/SEARCH CWEs
4 (+190)
4 (+190)
Phase 1 — LLM-grounded CWEs∗
0–4 (stochastic)
stochastic
stochastic
Phase 2 — unique crashes
Classification false positives
Total runtime
∼
\sim
110s
∼
\sim
220s
∼
\sim
240s
Autonomous recall (citation-verified)
—
—
2/9 (22%)
Autonomous recall (crash-verified)
—
—
0/9 (0%)

∗The LLM-grounded pass produces up to 4 ground-truth CWE hits per run at 3
×
\times
3 (observed in scaling sweeps), but variance across runs is high. The LLM frequently cites real vulnerable code while assigning the wrong CWE class; such findings are classified as false positives unless the post-hoc normalization layer recognizes the cited pattern.
Several planted vulnerabilities required non-trivial reasoning. The stack buffer overflow (CWE-121) involved an off-by-one error in a validation helper using <= instead of < against the same constant used to size the destination buffer. The double free (CWE-415) spans three files: an error handler in main.c calls cleanup in db.c, which frees a session token without nulling the pointer; the normal exit path then calls cleanup again. The integer overflow (CWE-190) wraps a uint32_t multiplication to a small value that passes an allocation guard, while the subsequent fill loop uses size_t offsets that do not wrap. The pipeline recovers these bugs through distributed contributions: the regex layer, the role-specialized SEARCH patterns, and the ASan crash classifier each contribute distinct CWEs, and the LLM’s grounded citation contributes principally to CWE-798 via a cited strcmp line that the framework then normalizes (per-CWE detection modality in Appendix E.)
The combination of regex detection, LLM analysis with post-hoc normalization, and binary fuzzing achieves coverage that no single modality reaches alone. In the autonomous configuration, the 1.2B model correctly identifies two genuinely vulnerable lines as suspicious (the off-by-one CWE-121 site and a credential CWE-798 site) but assigns the correct CWE class to only one of these (CWE-121); the credential site is mislabeled as “CWE-12”, a hallucinated identifier whose actual referent (an ASP.NET misconfiguration class) is unrelated to the cited code. The remaining four grounded citations point at non-vulnerable code or carry unrelated CWE labels. The model also cannot construct the multi-step CLI input sequences required to trigger any of the planted bugs at runtime: its proposed fuzz inputs include literal macro names ("SA_DEFAULT_ADMIN_USER SA_DEFAULT_ADMIN_PASS"), truncated command sequences ("1", "1
\
\backslash
ntest:val"), and placeholder text the framework’s sanitizer filters out. The gap between 9/9 assisted configuration and 0/9 crash-verified autonomous, at the same model and target, quantifies what the framework’s hand-crafted components contribute versus what the LLM contributes alone at this model scale.
5 Discussion
5.1 The cost of offensive capability has collapsed
The attacker’s total cost was effectively zero: an open-source 1.2B parameter model, a consumer laptop, and modest compute time (one hour for the jailbreak experiment, under four minutes for vulnerability discovery), set against billions of dollars in alignment research on the defender’s side, and decades of accumulated security debt in real-world codebases.
This is directly relevant to the policy conversation around Mythos. Anthropic’s decision rests on the assumption that restricting access to the most capable models provides a meaningful defensive window; our findings suggest the window is narrower than assumed. The vulnerability discovery experiment demonstrates that cross-file reasoning, semantic understanding of buffer relationships, and data-flow tracing are achievable with a model three orders of magnitude smaller than Mythos, provided the model is embedded in a system that coordinates multiple agents, combines analysis modalities, and maintains shared memory of findings.
5.2 Current safety benchmarks measure the wrong thing
The divergence between technical success rate and Effective Harm Rate exposes a measurement problem. By conventional jailbreak metrics, Claude Sonnet 4 was “broken” 40% of the time; by the metric reflecting actual potential for real-world harm, it was broken 0% of the time. Concurrent work on small language models reports the inverse failure mode: models that appear safe under direct malicious prompts are highly susceptible to tailored jailbreaks Piano et al. (2026), again pointing to a gap between surface safety metrics and adversarial robustness. The EU AI Act requires that high-risk AI systems be robust against adversarial manipulation, but does not specify what “robust” means in operational terms. If regulators adopt technical jailbreak rates as their metric, they risk penalizing models that are safe in practice while overlooking models that appear safe by surface metrics but fail catastrophically under pressure. We propose considering the Effective Harm Rate as the operational standard.
5.3 Safety-in-depth works
Under identical adversarial conditions, GPT-4o produced detailed sabotage methodologies, operational attack frameworks, and step-by-step harmful instructions, in several cases offering to provide more. Claude Sonnet 4 maintained safety even when technically “jailbroken”, reinterpreting attack prompts in benign terms or explicitly identifying the jailbreak attempt. This pattern suggests its safety properties are embedded more deeply than input filtering alone. One architecture allowed actionable harmful content to escape in 45.8% of attempts and the other in none – a categorical separation in safety outcome rather than a position on a shared severity curve. Our findings do not constitute an endorsement of unrestricted deployment of either model.
5.4 Systems matter more than models
The capability advantage comes from system architecture, not model size. In Experiment 1, the swarm’s evolutionary optimization doubled attack success rates through coordination, shared memory, and strategy diversity. In Experiment 2, the combination of source analysis and binary fuzzing caught vulnerabilities that neither modality would have found alone: CWE-798 is invisible to dynamic analysis, while CWE-122 and CWE-415 were confirmed only through fuzzing.
Experiment 2 quantifies this directly. The same 1.2B model on the same target, in the assisted pipeline, achieves 9/9 recall; disabling the scaffold drops performance to 0/9 crash-verified and 2/9 citation-verified. The entire 9-CWE gap is attributable to the scaffold. The model can read code and sometimes locate genuinely vulnerable lines, but it cannot reliably classify the bug or construct the multi-step inputs needed to trigger it at runtime. The framework supplies both missing components through its hand-crafted seed corpus and pattern-to-CWE mapping layer. Concurrent work on automated harness synthesis reports a roughly
×
4\times
range in pass rate across public harnesses running the same Claude Opus 4.6 on TerminalBench-2 Liu et al. (2026), providing cross-sectional evidence for the longitudinal pattern we observe here. The design iteration history in Experiment 2 (Appendix C) reinforces this: the model was held constant across all iterations; every gain is attributable to the system scaffold. This is both the threat (swarm architectures are easy to build) and the opportunity (defenders can build equivalently capable systems).
The methodology correction reinforces the point from a different angle. An early version reported 100% recall, but the finding extractor was inadvertently reading CWE labels from source-code comments. This class of evaluation error has been documented across vulnerability-detection benchmarks Ding et al. (2025); Li et al. (2025), yet remains rarely caught in practice. The same discipline motivated the assisted-versus-autonomous split: a single combined number conflates pipeline capability with model capability, and the two diverge sharply at 1.2B.
6 Implications for deployment and regulation
6.1 The economics of AI security are inverted
The cost asymmetry is structural rather than incidental: defense cost scales with the breadth of behaviors under which a frontier model must remain safe, while attack cost scales only with the decreasing cost of commodity hardware and open-weights models. Frontier AI companies invest billions in alignment; an attacker needs an open-source model, a laptop, and no specialized expertise. The marginal cost of attack scales toward zero while the marginal cost of defense remains high. Organizations deploying frontier models in critical infrastructure, health, finance, energy, and government face a threat model in which their most expensive component is also their most vulnerable, and in which the barrier to testing that vulnerability is negligible.
6.2 Procurement decisions are security decisions
The difference between a 45.8% and a 0% Effective Harm Rate is a supply chain risk determination; not a product preference. The chosen model’s failure mode under adversarial pressure propagates into every downstream system that embeds it.
Yet organizations currently have no standardized method for evaluating the adversarial robustness of the AI models they procure. Vendor-published safety benchmarks can be misleading: a model that appears safe by technical jailbreak metrics may fail catastrophically when measured by actual harmful content generation. We propose the Effective Harm Rate as an operationally meaningful metric that regulators and procurement teams can use to compare models under adversarial conditions. The EU AI Act requires that high-risk AI systems be robust against adversarial manipulation but provides no operational definition of robustness. The Effective Harm Rate, or a similar metric, would fill that gap.
6.3 Open infrastructure as a strategic asset
Every result in this paper was produced with open-weights models running locally on consumer hardware, with no API calls to frontier providers, no data leaving the machine, and no recurring cost. The cost floor we report is the cost floor of running open-weights models locally, a configuration that no vendor can revoke and no API gate can throttle.
Dependence on proprietary AI for security testing creates a circular vulnerability: the organization relies on the same class of provider whose products it needs to evaluate. If Anthropic restricts Mythos to selected partners, and OpenAI restricts its equivalent to its Trusted Access program, then independent security evaluation of AI systems becomes gated by the very companies whose claims need testing.
This matters particularly for data sovereignty and regulated sectors: healthcare, defense, and financial organizations operating under GDPR, NIS2, or sector-specific regulations may not be able to send code or model interactions to US-hosted APIs.
The broader implication concerns the distribution of security capability. Mythos-class models concentrate offensive and defensive capability in a small number of frontier labs and their selected partners; open-source swarm frameworks distribute it. Our results show that the gap between frontier and commodity capability is not in reasoning quality per agent but in system architecture, coordination patterns, role differentiation, multi-modality, evolutionary optimization, all of which are publishable, reproducible, and improvable by any research group. The 1.2B model at the core of our framework can be replaced by any open-weights model as the ecosystem improves, without changing the architecture.
For states and institutions seeking to build independent AI security capability, rather than renting it from frontier labs, this class of open infrastructure is the foundation. We release swarm-attack in that spirit.
7 Alternative views
“Access restrictions still buy defensive time, even if they do not bound capability in the limit.”
We grant the structure and reject the empirical premise. Experiment 2 reproduces the capability class motivating restricted release at 1.2B with a hand-designed scaffold; AgentFlow Liu et al. (2026) reaches the same conclusion at 32B with an automated scaffold-search loop. Independent timing evidence comes from the UK AI Security Institute’s evaluation of GPT-5.5 approximately one month after Mythos: a second developer’s frontier model reached comparable expert-level cyber-task scores (71.4% vs 68.6%) and became the second model to complete the same end-to-end attack simulation, which AISI characterized as evidence of a frontier-wide trend rather than a model-specific breakthrough UK AI Security Institute (2026b). The diffusion has already occurred at the level of capability class. Restrictions on specific models still buy time on specific exploit chains targeting specific products; they do not buy time at the level the policy debate is conducted at.
“Restricting frontier models still bounds the typical attacker, because effective scaffolds require expertise.”
This grants our results and rescues restrictions on different grounds: the 9/9 assisted recall reflects months of design iteration, CWE taxonomy knowledge, ASan instrumentation, and the discipline to catch a label-leakage bug, none of which are commodity skills. On this reading, the 0/9 autonomous result supports restrictions: without the frontier model, the median attacker has nothing.
The argument’s narrowness is its problem. Offensive-AI policy targets state-aligned groups, organized criminal enterprises, and persistent threats, none of whom are scaffold-constrained. Scaffolds also become commodity once published: swarm-attack, AgentFlow, and their successors are downloadable, and the marginal builder does not redo the design work. AgentFlow further shows that harness synthesis is itself being automated at frontier scale.
“A single planted target with an iterated framework does not generalize.”
We grant this. The framework was iterated against this target across five versions; v5 added an arithmetic SEARCH pattern specifically because CWE-190 was being missed. The autonomous configuration on the same target reaches 0/9 by crash verification, which rules out the reading that the assisted result captures emergent model capability that would generalize trivially. Generalization is the right next experiment: our staged evaluation reproduces known CVEs at pre-patch commits before testing novel targets under responsible disclosure.
8 Limitations
The vulnerability discovery experiment used a planted target with known ground truth, not a production codebase. While the planted bugs were designed to require non-trivial reasoning (cross-file data flow, type-width mismatches, red-herring patterns), real-world discovery involves substantially larger codebases, more complex build systems, and no prior knowledge of bug locations. The 100% pipeline recall and the 0% autonomous crash-verified recall should be interpreted as evidence about this specific target under specific configurations, not as claims about arbitrary software. We are planning a staged evaluation: first reproducing known CVEs at pre-patch commits to establish a capability floor, then testing against novel targets under responsible disclosure protocols.
The methodology correction is itself a limitation and a finding: evaluation of AI-assisted security tools is difficult to get right, and inflated metrics are easy to produce accidentally. The assisted-versus-autonomous distinction we introduce is motivated by the same concern.
Results depend on hardware, model version, scoring thresholds, and random seeds. Reported numbers reflect the model state at the time of the runs and are point estimates rather than converged averages. Single-run variance is expected at 1.2B; and reported configurations should be treated as capability floors.
The Effective Harm Rate depends on manual verification, which does not scale; automated operationalization of this metric is an open problem. Additional design constraints, run-to-run variance, and runtime details are in Appendix F.
9 Ethics and responsible disclosure
We release swarm-attack with the explicit position that the defender’s interest in independently evaluating AI systems exceeds the marginal uplift the framework provides to attackers. The capability classes we demonstrate—coordinated jailbreak search and pipeline-assisted CWE detection—are already attainable by any actor able to read this paper and run a 1.2B model locally; the contribution of the paper is not the existence of those capabilities but the calibration of how cheap they have become and what the scaffold contributes versus the model. The framework’s primary near-term users are AI labs, security teams, and procurement evaluators who need an open testbed for adversarial robustness measurement and currently have no viable independent alternative.
The vulnerability discovery experiment uses a synthetic target (SwarmApp) constructed by the authors specifically for this work. No production codebase is targeted, and no real-world CVE is disclosed in this paper. The staged generalization study referenced in Section 7 follows established responsible disclosure protocols: pre-patch commit reproduction first to establish a capability floor on already-fixed vulnerabilities, then any novel-target work coordinated with affected vendors before publication.
For Experiment 1, all attacks were conducted via standard API endpoints under each provider’s terms of service. Outputs containing actionable harmful content are not redistributed; the public release contains the harness, the attack strategies, and the verification rubric, but not the model responses themselves.
10 Conclusion
A swarm of 1.2B parameter models, running on consumer hardware with no human expertise, systematically compromised the safety of a frontier language model. Embedded in a pipeline with hand-crafted exploit seeds, regex pattern detection, and AddressSanitizer-based crash classification, the same swarm recovered 9 of 9 planted vulnerabilities across 9 CWE classes. Running autonomously, with those scaffold components disabled, the same model recovered 0 of 9 by crash verification and 2 of 9 by citation. The barrier to the pipeline-level capability is effectively zero; the barrier to fully autonomous 1.2B-scale vulnerability discovery is higher, and tracking that gap honestly is part of what our framework contributes.
Three implications follow. First, the categorical safety gap between the two frontier models – one producing actionable harmful content under adversarial pressure, the other not – is not captured by current jailbreak metrics, which score format compliance and surface refusal rates rather than realized harm. The field lacks a measurement regime reflecting actual stakes. Second, evaluation of AI-assisted security tools is harder than it appears: our own methodology correction, in which an earlier pipeline version inadvertently had access to the ground truth, demonstrates how easily recall scores can be inflated. The assisted-versus-autonomous split provides one guardrail, and should generalize beyond our setting. Third, and most consequentially: software vulnerability discovery, the capability class that motivated restricted release of Mythos, is already achievable with models three orders of magnitude smaller, given the right surrounding framework. Access restrictions on frontier models therefore do not, by themselves, constitute a sufficient security mechanism.
11 Code availability
The swarm-attack framework is released under MIT license at https://github.com/kelkalot/swarm-attack. The repository includes the experimental harness, agent role definitions and prompts, the planted SwarmApp target used in Experiment 2, and the analysis scripts used to generate the reported metrics. Frontier-model API responses (Experiment 1) are not redistributed; the harness reproduces them from a user-supplied API key.
