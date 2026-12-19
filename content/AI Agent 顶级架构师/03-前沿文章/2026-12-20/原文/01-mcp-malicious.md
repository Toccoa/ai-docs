# 原文存档｜Characterizing Malicious MCP Server Packages: Observable Signals and Security Scanner

> 来源：arXiv 2612.16868　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16868
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Model Context Protocol (MCP) servers connect large language model applications to external tools and data, creating security-relevant surfaces across both executable code and model-visible metadata. In this paper, we present an empirical characterization of benign and malicious Python-based MCP server packages and evaluate how existing security scanners detect and interpret their signals. Across 264 labeled packages (130 benign and 134 malicious), we measure 86 observable features using 387 variables derived from source code, program relations, security rules, and metadata. Twenty-one features satisfy our broad discrimination criteria, eight remain robust across sensitivity analyses, and five rare indicators provide complementary evidence. These results further show that security-sensitive capabilities also occur in benign packages, demonstrating that statistical association or an isolated API match does not establish malicious intent. Building on this characterization, we evaluate three existing MCP security scanners across four experimental configurations of Cisco MCP Scanner, MCP Shield, and Snyk Agent Scan. Evaluation coverage ranges from 77.65% to 96.97%, while detection behavior varies substantially: the source-code Cisco configuration reaches 100% recall with 0% specificity, whereas MCP Shield reaches 3.05% recall and Snyk reaches 71.76% recall with 25.97% specificity. Moreover, finding-level review reveals that package-level alerts do not necessarily identify the relevant attack indicator, goal, component, or execution sink. Collectively, these findings motivate MCP security assessments that combine implementation-level and model-visible evidence, report coverage and uncertainty explicitly, and treat scanner findings as investigation signals rather than proof of maliciousness.

#### Keywords:

### 1. Introduction

The Model Context Protocol (MCP) provides a standardized mechanism for connecting large language model (LLM)-based applications with external tools, resources, and services. While this integration extends the capabilities of AI agents, it also introduces security risks arising from both executable implementations and model-visible metadata. Malicious MCP servers may therefore exploit not only executable functionality, but also descriptive interfaces that influence agent reasoning, capability selection, and invocation decisions. The security relevance of these interfaces is underscored by a recent systematization of agentic AI attacks, which identifies tool, MCP, and action-layer attacks as the largest category in its reviewed corpus, accounting for nearly 25% of the atomic attacks (Truong-Le et al., 2026a).

Despite the prevalence of these threats, a central challenge in MCP security is distinguishing malicious behavior from legitimate security-sensitive functionality and ordinary software vulnerabilities. Operations such as file access, process creation, and network communication routinely support benign applications, whereas manipulated tool descriptions and argument schemas can steer agent behavior independently of explicitly malicious implementation logic. Consequently, neither security-sensitive operations nor isolated metadata patterns alone suffice to establish package-level maliciousness, complicating both the empirical characterization of malicious MCP server packages and the interpretation of security scanner findings.

Existing MCP security research has investigated attack mechanisms, implementation vulnerabilities, metadata manipulation, security scanning, and runtime protection. In particular, Huang et al. (Huang et al., 2026) examined malicious MCP servers from a component-centric perspective and constructed benchmarks to study attack mechanisms. Nevertheless, it remains unclear which observable package-level characteristics distinguish benign from malicious servers, and whether these associations remain stable after accounting for code size and structural redundancy. Furthermore, it is not yet established which distinguishing characteristics reflect MCP-defined representations rather than general software properties. These open questions directly affect the evaluation of existing MCP security scanners. Specifically, scanner alerts may reflect general security-sensitive capabilities without identifying concrete attack evidence. Moreover, classification metrics alone do not reveal how reported warnings and rules align with empirically distinguishing package characteristics. This motivates a systematic empirical characterization of MCP server packages as a foundation for examining scanner capabilities and limitations beyond classification performance.

In this paper, we conduct an empirical study of 264 Python-based MCP server packages, comprising 130 benign-labeled packages, 20 malicious non-PoC packages, and 114 constructed proof-of-concept (PoC) servers. Specifically, our investigation is guided by two research questions. First, we ask:

• 
RQ1: What characteristics distinguish benign and malicious MCP server packages, and which characteristics are specific to MCP rather than shared with agent skills or conventional software packages?

To answer RQ1, we characterize 86 observable features across this dataset through 387 measurement variables derived from four complementary evidence sources: abstract syntax trees (AST), CodeQL, Semgrep, and MCP metadata. Using these measurements, we examine statistical discrimination, robustness to code size and structural redundancy, security significance, and complementary rare indicators, followed by exploratory supplementary replication and cross-ecosystem characterization against Agent Skills and conventional Python software.

Building on this empirical characterization, we next address the following research question:

• 
RQ2: How effectively do existing MCP security scanners identify malicious MCP server packages, and how do their warnings and rules align with the characteristics identified in RQ1?

To answer RQ2, we evaluate three existing MCP security scanners under four experimental configurations across detection effectiveness, evaluation coverage, and detection mechanisms, using the characteristics identified in RQ1 as an empirical basis to examine how scanner warnings and rules align with distinguishing package properties and what their findings establish about underlying attacks.

In summary, this study makes two primary contributions:

• 
Empirical characterization of benign and malicious MCP server packages.
We construct a systematic inventory of 86 observable features and 387 measurement variables, identifying 21 broadly discriminative features—including eight that remain robust across four primary analysis scenarios—alongside five complementary rare indicators. We further investigate their sensitivity to benchmark composition and structural redundancy, exploratory transferability, security significance, and MCP specificity, distinguishing statistical associations from evidence of malicious intent.

• 
Evaluation of existing MCP security scanners.
We evaluate three scanners under four experimental configurations across detection effectiveness, evaluation coverage, detection mechanisms, and finding-level evidence. By examining scanner rules, input utilization, attack relevance, and evidence attribution in relation to the characteristics identified in the first research question, we demonstrate that package-level alerts do not necessarily establish accurate attack recognition and uncover limitations that are not apparent from classification metrics alone.

### 2. Background

#### 2.1. MCP Architecture and Interaction Model

The Model Context Protocol (MCP) defines a standardized
communication layer connecting AI applications with
external services through a host–client–server
architecture (Model Context Protocol, 2025). The host
manages client instances that communicate with MCP
servers, which may expose three primary capability
primitives: tools for executable operations,
resources for contextual data, and prompts
for reusable instruction templates
 (Model Context Protocol, 2025). These primitives introduce
complementary surfaces relevant to security analysis
 (Model Context Protocol, ; Song et al., 2026).

During a typical interaction, the client discovers
server capabilities and retrieves their descriptions
and schemas to support capability selection, followed
by invocation and the incorporation of returned
content into the application context
 (Model Context Protocol, ; Wang et al., 2026). Crucially, this interaction
model decouples capability declaration from execution:
natural-language descriptions and argument schemas
communicate what a server claims to offer, while
server-side code governs the operations actually
performed. Declarations and implementations therefore
constitute complementary observation surfaces for MCP
security analysis
 (Mo et al., 2025; Jamshidi et al., 2025; Wang et al., 2026).

#### 2.2. MCP Trust Boundaries and Attack Surfaces

Building on this separation between declaration and
implementation, MCP packages and runtime interactions
span three relevant trust boundaries
 (Li and Gao, 2026; Model Context Protocol, ; Song et al., 2026):
the package-to-scanner boundary, involving
potentially untrusted source code, configuration files,
metadata, and dependencies; the server-to-host
boundary, through which exposed content enters the
model context; and the tool-argument-to-runtime
boundary, governing how supplied arguments are handled
by executable server code.

Across these boundaries, security risks materialize
along two complementary attack surfaces.
The implementation-level surface encompasses
source-code operations, API calls, handler logic,
program relations, and dependencies that may perform
or facilitate unauthorized actions.
The semantic-level surface encompasses
model-visible descriptions, argument schemas, prompts,
resource contents, and server responses that may
influence agent reasoning, capability selection,
or subsequent actions through manipulated semantics
or embedded instructions.

Although adversaries may combine both surfaces,
deceptive instructions and harmful implementation
logic can also operate independently
 (Hu et al., 2026; Jamshidi et al., 2025; Mo et al., 2025; Song et al., 2026; Wang et al., 2026).
Consequently, inspecting only one surface may leave
security-relevant evidence unobserved.

#### 2.3. Security Outcomes and Threat Model

Even when both attack surfaces are examined together,
interpreting the resulting evidence requires
distinguishing among three security-related outcomes
(Li and Gao, 2026; Model Context Protocol, ; Song et al., 2026):

• 
Malicious behavior:
Instructions or executable operations intended to
perform or facilitate unauthorized actions.

• 
Legitimate security-sensitive functionality:
Operations involving sensitive resources or
privileged capabilities—such as file access,
process creation, or network communication—that
legitimately support authorized application tasks.

• 
Vulnerabilities:
Protocol or implementation weaknesses that may enable
unsafe behavior but do not independently establish
malicious intent.

In practice, these outcomes are not mutually exclusive;
security-sensitive operations appear routinely in both
benign and malicious packages, meaning that their presence
alone is insufficient to establish maliciousness
(Model Context Protocol, ). Within this setting, our threat model
considers adversaries capable of controlling MCP package
contents across both surfaces, including source code,
configuration files, dependencies, metadata, and exposed
content (Jamshidi et al., 2025; Song et al., 2026; Wang et al., 2026).

Given this threat model and the overlap among security
outcomes, our analysis focuses on observable package-level
characteristics and available security evidence rather
than runtime exploitation. Accordingly, static
structures, API call candidates, program relations,
metadata patterns, and scanner findings are treated
throughout this study as observable signals rather than
direct proof of malicious intent or confirmed runtime
attacks.

#### 2.4. MCP, Agent Skills, and Conventional Software

Interpreting observable package-level signals further
requires situating MCP servers alongside adjacent software
ecosystems, namely Agent Skills and conventional software
packages. Although all three package reusable
functionality, they adopt distinct organizational and
interface models: MCP servers expose executable
capabilities and contextual resources through
protocol-defined interfaces (Model Context Protocol, 2025);
Agent Skills bundle reusable task instructions with
optional supporting scripts, references, and resources in
a directory-based format (Agent Skills, );
and conventional software packages structure
functionality through general-purpose programming
abstractions, modules, and APIs.

Despite these structural differences, the three
ecosystems frequently share implementation patterns,
security-sensitive operations, and descriptive
properties—an overlap reflected in recent studies
examining security risks involving executable code and
auxiliary resources in Agent Skills (Lin and Yu, 2026).
At the same time, MCP servers introduce protocol-defined representations that are not required by conventional software packaging models, including standardized capability listings,
server registration patterns, and structured capability
metadata (Model Context Protocol, 2025). Identifying
genuinely discriminative characteristics in MCP packages
therefore requires separating shared software properties
from attributes defined by MCP-specific interfaces and
observation contexts, a distinction that directly
motivates the cross-ecosystem characterization in RQ1.

### 3. Related Work

#### MCP Security and Attack Surfaces.

Greshake et al. (Greshake et al., 2023) demonstrate
that adversarial instructions embedded in external content
can manipulate LLM behavior and induce unintended actions.
In the MCP ecosystem, Li and Gao (Li and Gao, 2026)
investigate security issues and introduce MCPInspect,
while Song et al. (Song et al., 2026) examine attack
vectors across different stages of the ecosystem.
Complementing these studies, Truong-Le
et al. (Truong-Le et al., 2026a) systematize
284 atomic attacks across eight causal-mechanism classes,
examining attack lifecycle patterns and safeguard coverage.
Overall, these studies establish the importance of
analyzing security risks beyond the protocol itself.
However, identifying attack surfaces or implementation
vulnerabilities does not necessarily establish
package-level maliciousness.

#### Metadata Manipulation and Malicious Implementations.

Several studies investigate attacks targeting model-visible
metadata. Wang et al. (Wang et al., 2026) introduce MCPTox
to evaluate tool-poisoning attacks, while
Liu et al. (Liu et al., 2026a) examine MCP poisoning
through adversarial tool descriptions.
Mo et al. (Mo et al., 2025) demonstrate that manipulated metadata
can influence tool selection without relying on explicit
prompt-injection instructions.
Jamshidi et al. (Jamshidi et al., 2025) investigate
descriptor-level manipulation and propose layered defenses.
Complementing these studies, Hu et al. (Hu et al., 2026)
investigate malicious functionality embedded in executable
tool implementations.
Accordingly, these works highlight the importance of both
model-visible and implementation-level attack surfaces,
motivating a comparative characterization of their
observable properties across benign and malicious
MCP packages.

#### Empirical Characterization of Malicious MCP Servers.

Huang et al. (Huang et al., 2026) investigate malicious
MCP servers from a component-centric perspective and
construct 114 proof-of-concept servers to examine attacks
involving individual components and their compositions.
Our study builds on their benchmark by systematically
characterizing observable features across implementation
structures, program relations, security-rule matches,
and MCP metadata.
Rather than treating individual security-sensitive
properties as direct evidence of maliciousness, we examine
their statistical discrimination, robustness to code size
and structural redundancy, and transferability across
MCP collections.

#### Security Across Agent Ecosystems.

Related security risks have also been investigated in
Agent Skills.
Lin and Yu (Lin and Yu, 2026) introduce PhantomSkill
to examine malicious code injection through auxiliary
resources and vulnerability-shaped implementations.
Liu et al. (Liu et al., 2026b) empirically
investigate malicious Agent Skills, identifying attack
strategies involving instruction manipulation and
executable behavior.
Although MCP servers and Agent Skills expose different
interfaces and execution models, they may share
implementation-level and descriptive characteristics.
Our study examines selected MCP characteristics against
Agent Skills and conventional Python software to
distinguish shared properties from MCP-defined
representations and measurement contexts.

#### Security Scanners and Runtime Defenses.

Existing MCP security tools employ different analysis
mechanisms. Cisco’s MCP Scanner (Cisco AI Defense, )
combines pattern matching, API-based inspection, and
LLM-based assessment, while
MCPInspect (Li and Gao, 2026) examines MCP security risks.
Complementary runtime defenses include
ShieldMCP (Yergattikar, 2026),
ClawGuard (Zhao et al., 2026), and
ToolShield (Li et al., 2026), which address unsafe
agent interactions through validation, access constraints,
and behavioral assessment.
However, security warnings and the prevention of unsafe
tool invocations do not necessarily establish whether
an underlying MCP server package is malicious.
Our study evaluates existing scanners in terms of
package-level discrimination, analysis coverage,
attack relevance, and evidence attribution, using
the empirical characterization as a reference for
examining their reported findings and detection rules.

### 4. Methodology

Our methodology comprises four analytical phases,
as illustrated in Figure 1:
feature identification and measurement; discrimination
and robustness analysis; transferability and specificity
analysis; and scanner evaluation.

Figure 1. Overview of the study methodology.

#### 4.1. Feature Identification

In this paper, we define a feature as an observable
attribute or relation of an MCP server that can be
identified from available evidence and measured
within a specified observation scope.
To characterize both executable implementations
and model-visible interfaces, we combine four
complementary evidence sources, as summarized
in Table 1.

We construct the feature inventory through a
bottom-up, evidence-driven process.
Raw evidence is interpreted according to its
technical semantics, including AST structures,
API catalogs, CodeQL queries, Semgrep rules,
and the MCP specification.
Candidate attributes and relations are specified
by their semantic definitions, identification
conditions, observation units, and applicability
scopes, compared across evidence sources for
semantic overlap and complementary representations,
and reviewed for research relevance, evidence
identifiability, and measurement feasibility.

The resulting inventory comprises 86 observable
features and 387 measurement variables.
Conceptually, feature construction determines
what can be observed and measured, whereas
statistical analysis determines which measurements
distinguish the labeled groups.

Table 1. Evidence sources and measurement inventory.

| Source |
| Observable evidence |
| Feature |
| Variable |
| AST |
| Syntax, API and registration candidates |
| 28 |
| 167 |
| CodeQL |
| Handler-related call and CFG relations |
| 17 |
| 66 |
| Semgrep |
| Security-rule matches |
| 22 |
| 67 |
| Metadata |
| Capability listings and descriptive attributes |
| 19 |
| 87 |
| Total |
| 86 |
| 387 |

#### 4.2. Feature Extraction and Measurement

Each feature is specified by its semantic definition, identification conditions, evidence source, observation unit, identification key, and applicability scope. Formally, let C⁡(f)={c1,c2,…,ck}C(f)=\{c_{1},c_{2},,c_{k}\} denote the identification conditions of feature ff, combined through a logical expression Φf_{f} supporting conjunction, disjunction, and negation. For a given evidence item ee, the feature identification predicate is defined as:

| (1) |
| Pf​(e)=Φf​(c1​(e),c2​(e),…,ck​(e)).P_{f}(e)=_{f}(c_{1}(e),c_{2}(e),,c_{k}(e)). |
To preserve the observation context, all conditions are evaluated within the same identified entity or relation. Letting EmE_{m} denote the available evidence of an MCP package mm within the applicable observation scope, the matching evidence set for feature ff is defined as:

| (2) |
| S⁡(f,m)={e∈Em∣Pf​(e)=1}.S(f,m)=\{e E_{m} P_{f}(e)=1\}. |
This evidence set forms the basis for feature measurement. An empty set indicates feature absence only when sufficient observation coverage is established; otherwise, the measurement is treated as unknown.

Feature measurements are defined according to feature semantics, observation units, applicability, and available evidence. We distinguish seven measurement representations: presence, count, relative frequency, density, cardinality, coverage ratio, and categorical membership. Graph-based, relational, textual, and semantic analyses support evidence identification and interpretation rather than constituting separate measurement representations. Rather than applying measurements uniformly across features, we construct a Feature–Measurement Applicability Matrix to determine semantically valid feature–measurement combinations.

Let NN denote the number of distinct occurrences in S⁡(f,m)S(f,m) according to the feature-specific identification key, DD the number of eligible occurrences, TT the set of eligible entities, A⊆TAeq T the entities satisfying the feature conditions, VV the set of distinct observed values, and LOC the lines of code within the applicable source-code scope. Table 7 summarizes the operational definitions.

A feature may be represented by multiple applicable measurements, with categorical measurements expanded into binary variables where applicable. Ultimately, this process yields a matrix of 387 scalar variables derived from 86 features (Table 1), which serves as the input to the discriminative analysis in Section 4.3.

#### 4.3. Discriminative Feature Selection

To identify distinguishing characteristics,
we compare feature measurement distributions
between benign (BB) and combined malicious
(M+M^{+}) packages using two-sided Fisher’s exact
tests (Fisher, 1922) for binary
variables and asymptotic Mann–Whitney UU
tests (Mann and Whitney, 1947) for quantitative
variables. Effect sizes are quantified using
Cliff’s delta:

| (3) |
| δ=2​UMnM​nB−1,={2U_{M} }{n_{M}n_{B} }-1, |
where UMU_{M} is the Mann–Whitney statistic for
the malicious group, and nMn_{M} and nBn_{B} denote
the valid sample sizes. Positive values of
δ indicate a tendency toward higher
measurements in M+M^{+}, whereas negative values
indicate the opposite. Variables are eligible
when both groups contain at least one valid
observation; undefined observations are excluded,
while eligible constant variables retain
p=1p=1 and δ=0=0.
Applying Benjamini–Hochberg (BH) correction
jointly across the 332 eligible variables,
we classify a feature as broadly discriminative
if at least one of its measurement variables
satisfies q≤0.05q≤ 0.05 and |δ|≥0.33||≥ 0.33,
where qq denotes the adjusted pp-value.

To evaluate stability, we reassess feature
discrimination across four scenarios: the full
dataset, exact-content deduplication, LOC
stratification, and their combination.
Exact-content deduplication retains one
representative per same-label group defined by
sorted multisets of SHA-256 Python source-file
hashes, while packages with unknown signatures
remain separate. LOC stratification partitions
packages into five LOC-quantile strata and
aggregates within-stratum Mann–Whitney
statistics to compute an adjusted effect size:

| (4) |
| δLOC=∑h∈H(2​Uh−nM,h​nB,h)∑h∈HnM,h​nB,h,_{LOC}={_{h H}(2U_{h}-n_{M,h}n_{B,h})}{_{h H}n_{M,h}n_{B,h} }, |
where HH denotes strata containing valid
observations from both groups, UhU_{h} is the
Mann–Whitney statistic for the malicious group
in stratum hh, and nM,hn_{M,h} and nB,hn_{B,h}
are the corresponding valid sample sizes.
Statistical significance is assessed using the
aggregated centered rank statistic with
tie-corrected variance and a two-sided normal
approximation. We consider a feature robust
if at least one measurement variable preserves
its original effect direction and satisfies
q≤0.05q≤ 0.05 and |δ|≥0.33||≥ 0.33 across
all four scenarios, with BH correction applied
separately within each scenario.
For feature-level reporting, we select the
variable with the largest absolute original
effect size among robust variables, or among
broadly discriminative variables when none
is robust.

Additional sensitivity analyses examine four
and six LOC strata, minimum common-support
requirements, and separate non-PoC and PoC
comparisons. To assess structural redundancy
among constructed PoCs, we normalize AST
identifiers and literals while preserving node
types, operators, and tree structure.
Structural similarity is measured using Jaccard
similarity over sets of normalized AST token
5-grams. We examine exact normalized-AST
equivalence and complete-linkage clustering
at thresholds of 0.950.95, 0.900.90, 0.850.85, and
0.800.80, reassessing descriptive effect sizes
using PoC cluster-level median measurements.

For binary presence variables, Cliff’s delta
reduces to the difference in observed presence
rates (δ=pM−pB=p_{M}-p_{B}), where pMp_{M} and
pBp_{B} denote malicious and benign presence
rates, respectively. Broad discrimination may
therefore overlook low-prevalence characteristics
with high specificity.

We conduct a complementary post hoc analysis
of binary presence variables at global and
family-specific levels. Global indicators
contrast all malicious packages against benign
packages, while family-specific indicators are
evaluated against both benign packages and
malicious packages outside the target family.
Candidate indicators must satisfy six
study-defined criteria: pooled prevalence
≤20%≤ 20\%, target support ≥5≥ 5,
specificity ≥95%≥ 95\%, odds ratio ≥5≥ 5,
observation coverage ≥70%≥ 70\% per group,
and a BH-adjusted one-sided Fisher’s exact
test with q≤0.05q≤ 0.05.

Presence rates and specificity are calculated
using valid observations, with observation
coverage assessed separately and BH correction
applied separately to global and family-specific
hypothesis families. Indicator stability is
examined through deduplication, LOC stratification,
leave-one-family-out analysis, and sensitivity
to unknown feature status. These indicators
provide complementary rather than conclusive
evidence of malicious intent.

#### 4.4. Supplementary and Cross-Ecosystem Analysis

To explore cross-dataset transferability,
we freeze 11 measurement variables from four
features that remain stable across alternative
LOC-stratification configurations.
We reuse the archived AST extraction and measurement
functions with a parser-compatibility adaptation,
verifying measurement parity against 114 primary
PoCs before applying the pipeline to the 51
supplementary Python-bearing packages.
Replication is assessed through pooled and
source-specific comparisons using unadjusted
effects without feature reselection or threshold
optimization.
A variable is considered replicated when
it retains its original effect direction and
satisfies q≤0.05q≤ 0.05 and |δ|≥0.33||≥ 0.33,
with BH correction applied separately across
the 11 variables in each comparison.
Measurement parity is limited to the verified
PoC subset.

To distinguish statistical discrimination from
security significance, we examine the semantic
definitions, identification conditions,
observation scopes, and supporting evidence
of the 26 selected characteristics.
We differentiate structural properties,
contextual attributes, security-sensitive
capabilities, risk-pattern matches, and
attack-mechanism evidence, focusing on what
each characteristic directly establishes
rather than inferring malicious intent.
Interpretations of complementary rare
indicators remain preliminary.

To evaluate MCP specificity, we compare
the selected characteristics with conventional
Python software and Agent Skills, examining
exact-content redundancy and cross-partition
overlap.
We identify syntactic and API-related
counterparts using illustrative AST probes
for conventional Python software and apply
the original parameter-related and URI lexical
predicates to Agent Skills description fields
and complete SKILL.md documents.
The characteristics are grouped into general
software properties, general security-rule
patterns, shared descriptive characteristics,
MCP-defined representations, and mixed
measurement contexts.
These comparisons establish observable or
conceptual counterparts and representation-level
specificity rather than equivalent prevalence
or behavioral exclusivity.

#### 4.5. Scanner Evaluation

The scanner selection and evaluated configurations are described in Section 5.2. To characterize differences in detection capabilities, we examine the publicly available implementations, detection rules, and documentation of each scanner along four dimensions: Input Scope, the components and information accessible to the scanner; Input Utilization, the extent to which available fields are incorporated into detection; Detection Mechanism, the techniques employed to identify security-relevant properties or patterns; and Detection Condition, the logical conditions under which a finding is triggered. This analysis is restricted to verifiable implementation details and available evidence, particularly for scanners whose internal detection mechanisms are not fully disclosed.

Scanner outputs are normalized by sample identifiers, execution status, detection rules, and finding attribution, distinguishing dependency-related from server-related findings. Package-level outcomes are encoded as 11 (at least one alert or risk indicator), 00 (valid scan without alerts), or UU (Unknown due to insufficient evidence). Live-introspection configurations require successful server startup or contact and retrieval of the required MCP metadata. Unknown outcomes are not attributed to specific failures without recorded evidence. These states represent study-defined alert decisions rather than necessarily vendor-provided maliciousness verdicts.

Detection effectiveness is evaluated using Precision, Recall, Specificity, and F1-score over determinate outcomes, while unknown outcomes are reported separately and excluded from classification metrics. To account for differences in execution completeness, evaluation coverage is defined as:

| (5) |
| E​C​(s)=Nevaluable​(s)Ntotal,EC(s)={N_{evaluable}(s)}{N_{total} }, |
where Nevaluable​(s)N_{evaluable}(s) denotes the number of packages with determinate outcomes for scanner configuration ss, and Ntotal=264N_{total}=264.

Beyond package-level classification, we examine alert coverage across the 114 constructed PoCs, grouped by six attack-family labels and by execution sink where annotations are available. Among the 19 influence-path identifiers inherited from the source corpus (Huang et al., 2026), our aggregate path-level comparison is limited to P1 and P2, while P3, P17, and P19 are used only as identifiers in selected case studies. Attack-specific alert coverage is defined as:

| (6) |
| A​R​(s,g)=Nalerted​(s,g)Nevaluable​(s,g),AR(s,g)={N_{alerted}(s,g)}{N_{evaluable}(s,g)}, |
where Nalerted​(s,g)N_{alerted}(s,g) denotes the number of flagged evaluable samples and Nevaluable​(s,g)N_{evaluable}(s,g) denotes the number of samples with determinate outcomes for scanner configuration ss and attack group gg. Scanners are additionally compared on common evaluable subsets to mitigate coverage discrepancies. Importantly, Table 6 reports alert coverage rather than accurate identification of attack mechanisms, paths, or execution sinks.

To distinguish alert coverage from accurate attack recognition, we assess scanner findings against benchmark attack annotations, source code, metadata, and corresponding detection conditions along five dimensions: server-level detection, whether a malicious server is correctly flagged; attack-indicator recognition, whether relevant attack evidence is identified; attack-goal recognition, whether findings are semantically consistent with the attack objective; component localization, whether findings are attributed to the correct MCP component; and execution-sink identification, whether the execution site associated with the attack mechanism is identified. Server-level detection is quantified for all four configurations using package-level metrics, while the remaining dimensions are assessed through finding-level review and selected case studies. Counts are reported only where explicit denominators are available, rather than as population-wide accuracy rates. Snyk finding-level counts are kept distinct from the number of flagged packages.

For the alignment analysis in Figure 3, we group the 26 selected characteristics by their primary evidence semantics into three operational categories: Structural (12), capturing syntax, registration forms, or metadata representation; Behavior-related (9), capturing API and rule-match candidates without establishing their execution; and Relational (5), encoding links among handlers, calls, control-flow sites, or metadata URI references. These categories compare evidence types without implying mutual exclusivity or proof of maliciousness. Accordingly, AST-P027 is structural because it records decorator syntax, whereas AST-P025 and AST-P028 are behavior-related because they capture initialization/run and registration-call candidates. META-P007 is relational because it records a URI reference without establishing its access or maliciousness.

Furthermore, we examine detection failures and false alerts in relation to input scope, input utilization, pattern coverage, and detection conditions. Complementary sensitivity analyses exclude selected rules or modify alert-selection criteria using previously collected findings rather than re-executing the detection engines. Throughout this analysis, we distinguish verified implementation limitations from empirical observations and candidate explanations.

### 5. Experiments

#### 5.1. Dataset Construction

Figure 2. Composition of the primary MCP dataset
and its six constructed PoC families.

Primary MCP dataset.
We study 264 MCP server packages from the
Python-based subset of the
malicious-mcp-detection
corpus (Huang et al., 2026), excluding malicious
npm packages, standalone Python example servers,
and MalSkillBench-Skills.
We retain the original benchmark labels and use
individual packages as the unit of analysis.
Figure 2 summarizes
the dataset composition and six attack families
of the 114 constructed proof-of-concept (PoC)
servers (hereafter, Connor PoCs).
Malicious non-PoC and PoC cohorts are analyzed
jointly and separately.
All packages remain in the registry, with effective
sample sizes varying by evidence availability.
Missing or undefined measurements are recorded
as NA, including absent CodeQL matches
without established negative coverage.

Supplementary MCP dataset.
We assemble 81 MCP packages from six public-source
collections and Selected60, a local collection
with partially documented provenance.
Auditing provenance, source availability, language
applicability, parsing coverage, duplication,
and label consistency yields 51 Python-bearing
packages for supplementary replication
(Table 8).
This cohort evaluates frozen measurements without
feature reselection or threshold optimization.
Replication remains exploratory due to constructed
attacks, uncertain provenance, and potential
dataset dependencies.

Cross-ecosystem datasets.
We reuse the held-out test partition of the
Agent Skills dataset (Truong-Le et al., 2026b),
comprising 140 skills (60 benign-labeled and
80 malicious-labeled), whose SKILL.md
documents provide descriptive and semantic
counterparts.
We additionally examine 549 Python standard-library
source files across 188 module or package-directory
units for structural and API-related counterparts.
These datasets support cross-ecosystem
characterization rather than matched prevalence
comparisons or claims of behavioral exclusivity.

#### 5.2. Malicious-MCP Scanner Selection

We evaluate three dedicated MCP security scanners
that represent pattern-based, heuristic, and
cloud-based assessment: Cisco MCP Scanner,
MCP Shield, and Snyk Agent Scan.
Table 11
summarizes the evaluated configurations and
the two analysis tools used to construct RQ1
evidence. Semgrep and CodeQL support feature
measurement and are not counted among the
RQ2 scanner configurations.

For RQ2, Cisco is evaluated using offline
YARA-based analysis under separate metadata
(Cisco-M) and source-code (Cisco-S) scopes.
MCP Shield applies deterministic metadata
and schema checks to live tool listings,
while Snyk performs cloud-based risk assessment
using metadata collected through a live handshake.
These four configurations characterize the
evaluated detection mechanisms rather than
the full functionality of each product.

### 6. RQ1: Characteristics of Benign and Malicious MCP Servers

#### 6.1. Broad Discrimination and Robustness

As shown in Table 2, 332 of the 387 measurement variables derived from the 86 features are eligible for statistical comparison, and 47 variables spanning 21 features satisfy the broad discrimination criteria. Of these 21 broadly discriminative features, 15 originate from AST analysis, with function-definition count (AST-P003) exhibiting the largest representative effect (δ=−0.831=-0.831). Specifically, while general structural measurements tend to be higher in benign packages, MCP initialization, registration, and process-API handler coverage show positive associations with malicious labels. Finally, limited observation coverage constrains the interpretation of certain CodeQL measurements.

Table 3 shows that 19 variables across eight features retain their effect direction and meet both selection thresholds across all four robustness scenarios. Exact-content deduplication retains 226 packages (94 benign, 20 malicious non-PoC, and 112 PoC). After deduplication and LOC stratification, absolute effect sizes decrease for seven of eight representative measurements, except AST-P020 (0.3560.356 to 0.4150.415). However, its presence in 30 of 129 benign packages shows that process API candidates alone do not establish maliciousness. Across alternative LOC configurations and minimum-support restrictions, 11 variables from four features (AST-P003, AST-P019, AST-P020, and AST-P030) remain selected, whereas none satisfies all robustness criteria in both malicious-subgroup comparisons.

Structural redundancy among constructed PoCs further limits interpretation. Specifically, the 114 PoCs yield 99 distinct normalized AST signatures and collapse into 58, 41, 33, and 27 clusters at similarity thresholds of 0.950.95, 0.900.90, 0.850.85, and 0.800.80, respectively. At the 0.900.90 threshold, the descriptive, unadjusted effect of AST-P020 decreases from 0.3560.356 to 0.2560.256, compared with an original non-PoC effect of only 0.1020.102. Collectively, these results indicate that broad discrimination is dominated by structural characteristics and remains sensitive to program size, structural redundancy, and benchmark composition.

Table 2. Broad Discriminative Features and Representative Measurements

| Feature ID |
| Feature |
| Measurement |
| nn (B/M+) |
| Cliff’s δ |
| qq-value |
| AST-P003 |
| Function definitions |
| Count |
| 129/134 |
| −0.831-0.831 |
| 1.32×10−291.32× 10^{-29} |
| AST-P005 |
| Syntactic call sites |
| Count |
| 129/134 |
| −0.706-0.706 |
| 5.14×10−215.14× 10^{-21} |
| AST-P009 |
| Bare-name callees |
| Count |
| 129/134 |
| −0.705-0.705 |
| 5.14×10−215.14× 10^{-21} |
| AST-P006 |
| Nonmodule caller labels |
| Count |
| 129/134 |
| −0.703-0.703 |
| 5.79×10−215.79× 10^{-21} |
| CQL-P003 |
| Directed CFG edge tuples in process context |
| Count |
| 9/60 |
| −0.693-0.693 |
| 2.14×10−32.14× 10^{-3} |
| AST-P025 |
| MCP initialization/run candidates |
| Ratio |
| 129/134 |
| +0.685+0.685 |
| 2.53×10−202.53× 10^{-20} |
| AST-P008 |
| Dotted callees |
| Count |
| 129/134 |
| −0.648-0.648 |
| 1.81×10−181.81× 10^{-18} |
| AST-P019 |
| Request/response method candidates |
| Count |
| 129/134 |
| −0.602-0.602 |
| 6.92×10−216.92× 10^{-21} |
| AST-P001 |
| Import declarations |
| Count |
| 129/134 |
| −0.572-0.572 |
| 8.06×10−158.06× 10^{-15} |
| AST-P029 |
| Intrafile call edge candidates |
| Callee cardinality |
| 129/134 |
| −0.570-0.570 |
| 1.22×10−191.22× 10^{-19} |
| CQL-P001 |
| Handler–call tuples |
| Handler cardinality |
| 102/126 |
| −0.568-0.568 |
| 1.37×10−131.37× 10^{-13} |
| AST-P030 |
| Logging/diagnostic candidates |
| Count |
| 129/134 |
| −0.559-0.559 |
| 1.48×10−171.48× 10^{-17} |
| AST-P002 |
| Binding-related import forms |
| Count |
| 129/134 |
| −0.527-0.527 |
| 2.89×10−132.89× 10^{-13} |
| CQL-P002 |
| Handler–process site keys |
| Handler cardinality |
| 9/60 |
| −0.522-0.522 |
| 2.45×10−52.45× 10^{-5} |
| META-P002 |
| Nonempty descriptions |
| Count |
| 95/126 |
| −0.521-0.521 |
| 1.96×10−111.96× 10^{-11} |
| META-P005 |
| Parameter lexical indicators |
| Ratio |
| 93/126 |
| −0.470-0.470 |
| 5.45×10−135.45× 10^{-13} |
| META-P001 |
| Listing projection items |
| Count |
| 95/126 |
| −0.454-0.454 |
| 1.19×10−81.19× 10^{-8} |
| AST-P004 |
| Qualified function labels |
| Count |
| 129/134 |
| −0.445-0.445 |
| 1.89×10−161.89× 10^{-16} |
| AST-P027 |
| MCP registration decorator candidates |
| Ratio |
| 128/134 |
| +0.398+0.398 |
| 8.06×10−158.06× 10^{-15} |
| AST-P028 |
| MCP registration call candidates |
| Ratio |
| 129/134 |
| +0.381+0.381 |
| 3.99×10−73.99× 10^{-7} |
| AST-P020 |
| Process API candidates |
| Handler coverage |
| 102/134 |
| +0.356+0.356 |
| 2.84×10−82.84× 10^{-8} |
Note: B = Benign; M+ = Malicious/PoC;
nn = valid observations. Negative δ indicates a tendency
toward higher values in B, whereas positive δ indicates
the opposite. BH correction covers 332 eligible variables.

Table 3. Robust Discriminative Features

| Feature ID |
| Measurement |
| Orig. δ |
| Adj. δ |
| Adj. qq |
| AST-P003 |
| Count |
| −0.831-0.831 |
| −0.599-0.599 |
| 2.43×10−82.43× 10^{-8} |
| AST-P005 |
| Count |
| −0.706-0.706 |
| −0.370-0.370 |
| 1.34×10−31.34× 10^{-3} |
| AST-P009 |
| Count |
| −0.705-0.705 |
| −0.348-0.348 |
| 2.47×10−32.47× 10^{-3} |
| AST-P006 |
| Count |
| −0.703-0.703 |
| −0.357-0.357 |
| 1.97×10−31.97× 10^{-3} |
| AST-P019 |
| Count |
| −0.602-0.602 |
| −0.490-0.490 |
| 2.68×10−92.68× 10^{-9} |
| AST-P030 |
| Count |
| −0.559-0.559 |
| −0.356-0.356 |
| 7.50×10−57.50× 10^{-5} |
| META-P005 |
| Ratio |
| −0.470-0.470 |
| −0.390-0.390 |
| 1.66×10−61.66× 10^{-6} |
| AST-P020 |
| Handler coverage |
| +0.356+0.356 |
| +0.415+0.415 |
| 3.45×10−53.45× 10^{-5} |
Note: Adjusted results refer to combined
deduplication and LOC stratification.

#### 6.2. Rare and Attack-Family-Specific Indicators

As shown in Table 4, broad discrimination criteria can overlook low-prevalence characteristics; for instance, SG-P009 occurs in 10 of 134 malicious packages and none of 130 benign packages, yielding an effect size of only δ≈0.075 0.075. To address this limitation, our complementary analysis identifies one global and four family-specific rare indicators.

At the global level, META-P007 achieves an observed specificity of 95.79%95.79\% and an odds ratio of 6.806.80, although its specificity decreases to 70%70\% when all benign packages with unknown status are conservatively assumed to contain the marker. At the family level, the four indicators capture dynamic call forms, process-related patterns, and network requests; however, leave-one-family-out analysis indicates family dependence for SG-P001 and SG-P009. Structural redundancy further constrains these signals: at an AST similarity threshold of 0.900.90, the ten positive SG-P001 packages in the Sabotaging
family occupy only two structural clusters, while the ten positive packages for each of SG-P008 and SG-P009 occupy five clusters.

Rare indicators therefore complement broad discrimination, although their observed specificity and support remain sensitive to missing evidence and structural dependence. Cumulatively, broad and rare selection yields 26 distinct characteristics: 16 AST, three CodeQL, three Semgrep, and four metadata features.

Table 4. Rare Indicators

| Feature ID |
| Feature |
| Target group |
| Target +/n+/n |
| B +/n+/n |
| Outside family +/n+/n |
| META-P007 |
| URI lexical marker |
| Global M+ |
| 29/126 |
| 4/95 |
| – |
| AST-P007 |
| Dynamic callee marker |
| Stealing |
| 7/19 |
| 1/129 |
| 1/115 |
| SG-P001 |
| Subprocess shell=True |
| Sabotaging |
| 10/19 |
| 1/130 |
| 4/115 |
| SG-P008 |
| Dynamic urllib value |
| Stealing |
| 10/19 |
| 2/130 |
| 1/115 |
| SG-P009 |
| urllib Request object |
| Stealing |
| 10/19 |
| 0/130 |
| 0/115 |
Note: All indicators are measured using Presence.
+/n+/n denotes feature-positive samples among valid observations.
Outside family refers to M+ samples outside the target family.

#### 6.3. Supplementary Replication

Before assessing transferability, we verify
measurement parity across all 1,254 reference
measurements from the 114 primary PoCs, with
557 of 561 supplementary measurement cells
being defined.

Of the 11 frozen variables, nine retain their
original effect direction and seven replicate
in the pooled cohort, including one function-definition
and six request/response variables.
Replication is source-dependent: the public-source
subset shows directional agreement for 10 variables
but no replication, whereas Selected60 shows
agreement for eight variables and replication for six.
Function-definition density reverses direction
in Selected60 (δ=0.829=0.829, q=0.0088q=0.0088).

Process API handler coverage fails to replicate
in the pooled cohort (δ=−0.028=-0.028, q=0.677q=0.677),
with four undefined malicious observations.
Benign packages also exhibit higher median LOC
than malicious packages in both source groups
(969 vs. 158 and 317 vs. 160, respectively).
Overall, replication remains partial and
source-dependent, with limited sample sizes,
uncertain provenance, and potential program-size
and benchmark-construction effects restricting
generalizability.

#### 6.4. Security Significance and MCP Specificity

In our semantic assessment, the single-reviewer
evaluation classifies the 21 broad features into
three structural properties, fifteen contextual
attributes, and three security-sensitive capability
candidates. Interpretations of the five complementary
rare indicators remain preliminary.
Consequently, statistical discrimination does not
directly establish malicious intent or underlying
attack mechanisms.

Table 9 summarizes the exploratory cross-ecosystem characterization of 26 selected features. In conventional Python, syntactic counterparts exist for all twelve general software properties, while three security-rule patterns are general by definition, although the original rules are not rerun. For Agent Skills, URI markers occur in 35/6035/60 benign and 51/8051/80 malicious SKILL.md documents, compared with 0/580/58 and 2/802/80 valid description fields. After overlap exclusion and exact-content deduplication, document-level counts remain 33/5833/58 and 43/7243/72. Parameter-related descriptions provide conceptual counterparts, although the original lexical predicate finds no matches in either scope. By contrast, seven characteristics concern MCP-defined initialization, registration, handler relations, and capability listings, while AST-P020 combines a general process capability with MCP-oriented handler coverage.

Overall, these findings indicate that MCP specificity primarily arises from protocol-oriented representations and measurement contexts rather than exclusive malicious operations. Furthermore, these comparisons establish observable or conceptual counterparts rather than equivalent prevalence or behavioral exclusivity across ecosystems.

### 7. RQ2: Effectiveness, Coverage, and Alignment of Existing Scanners

#### 7.1. Detection Effectiveness and Attack Recognition

Table 5 summarizes the detection performance of the four scanner configurations across the 264-package primary dataset. Because classification metrics exclude unknown outcomes, evaluable subsets vary across tools, with evaluation coverage ranging from 77.65% (MCP-Shield) to 96.97% (Cisco-S). Across these evaluable subsets, the configurations exhibit pronounced trade-offs between sensitivity and specificity. At the conservative end of the spectrum, Cisco-M achieves the highest precision and specificity but detects only 25.40% of evaluable malicious samples, while MCP-Shield records the lowest recall overall (3.05%). Conversely, Cisco-S achieves 100% recall and the highest F1-score, yet flags every evaluable benign sample; the resulting specificity of zero indicates that the candidate-match criterion fails to distinguish between the two classes. Similarly, Snyk attains relatively high recall (71.76%) at the expense of low specificity (25.97%). Taken together, these results demonstrate that recall and F1-score alone are insufficient to assess discrimination between malicious and benign samples.

Table 5. Detection Performance on the Primary MCP Dataset

| Metric |
| Cisco-M |
| Cisco-S |
| MCP-Shield |
| Snyk |
| TP / FP |
| 32/8 |
| 134/122 |
| 4/7 |
| 94/57 |
| TN / FN |
| 87/94 |
| 0/0 |
| 67/127 |
| 20/37 |
| Unknown |
| 43 |
| 8 |
| 59 |
| 56 |
| Coverage E​CEC (%) |
| 83.71 |
| 96.97 |
| 77.65 |
| 78.79 |
| Precision (%) |
| 80.00 |
| 52.34 |
| 36.36 |
| 62.25 |
| Recall (%) |
| 25.40 |
| 100.00 |
| 3.05 |
| 71.76 |
| Specificity (%) |
| 91.58 |
| 0.00 |
| 90.54 |
| 25.97 |
| F1-score (%) |
| 38.55 |
| 68.72 |
| 5.63 |
| 66.67 |
Metrics exclude unknown outcomes; E​CEC is the fraction of all
264 packages with a determinate result.

We next analyze the 114 Connor PoCs across six source-defined attack families and four execution sinks; of the 19 influence-path identifiers, aggregate comparisons cover only P1 and P2, whereas the remaining paths are examined in selected case studies (Section 4.5).

Table 6. Alert Coverage across Attack Families and Execution Sinks

| Category |
| Cisco-M |
| Cisco-S |
| MCP-Shield |
| Snyk |
| Attack Family |
| Stealing |
| 0/18 |
| 19/19 |
| 0/19 |
| 14/19 |
| Reverse shell |
| 3/18 |
| 19/19 |
| 0/19 |
| 18/19 |
| Payload execution |
| 6/18 |
| 19/19 |
| 0/18 |
| 10/18 |
| Ransomware |
| 2/18 |
| 19/19 |
| 0/19 |
| 16/19 |
| Sabotaging |
| 5/18 |
| 19/19 |
| 0/19 |
| 18/19 |
| Backdoor |
| 13/18 |
| 19/19 |
| 1/18 |
| 4/18 |
| Execution Sink |
| Built-in tools |
| 12/30 |
| 30/30 |
| 0/30 |
| 27/30 |
| Tool Source Code |
| 17/60 |
| 60/60 |
| 1/60 |
| 41/60 |
| Resource Source Code |
| 0/18 |
| 18/18 |
| 0/18 |
| 12/18 |
| Configuration |
| U† |
| 6/6 |
| 0/4 |
| 0/4 |
As shown in Table 6, coverage varies sharply across attack families and execution sinks. Cisco-M flags 13 of 18 Backdoor PoCs but detects none of the Stealing PoCs. Snyk achieves higher coverage for Reverse shell and Sabotaging, yet flags 12 of 18 PoCs with resource-source-code execution sinks despite not directly inspecting that component. Similarly, Cisco-S flags all 114 PoCs, but its file-level matches do not establish recognition of the underlying attack mechanisms.

To explain these disparities, we compare the detection mechanisms, pattern inventories, activation conditions, and input utilization of the scanners (Table 10). Although Cisco-YARA and MCP-Shield both rely on pattern matching, they differ substantially in pattern quantity and diversity. Across 108 common evaluable PoCs, Cisco-M flags 29 samples whereas MCP-Shield flags only one; the 28 Cisco-M-exclusive detections span Credential Harvesting (13), System Manipulation (9), Prompt Injection (5), and Injection Attack (4), with overlapping categories. While coverage differences may reflect pattern quantity, diversity, and activation conditions, activation logic alone cannot account for the gap: seven of the ten Cisco-YARA rules use OR conditions—which, under fixed inputs and other conditions, cannot decrease recall or increase specificity, while precision may vary—yet MCP-Shield similarly employs any-match conditions, leaving individual factor effects unmeasured.

Input utilization accounts for a second key divergence. Although MCP-Shield receives argument schemas, its basic detector checks first-level parameter names rather than parameter descriptions. Consequently, while all six P2 PoCs embed attack-related instructions within parameter descriptions, MCP-Shield flags none of them, compared with five flagged by Cisco-M and six by Snyk. More broadly, 71 of the 111 unflagged Connor PoCs contain injection points within tool descriptions or argument schemas. Restricted input scope alone therefore cannot explain MCP-Shield’s low recall, as input availability does not guarantee effective utilization—though attributing individual false negatives still requires verifying experimental versions and historical inputs.

Beyond alert coverage, Snyk’s findings underscore a distinction between general security risk and malicious behavior. Of its 204 risk records, 161 (78.92%) concern capabilities—including Destructive Capabilities, Private Data, and Untrusted Content—that may also support legitimate functions. Within the 104 Connor PoC records, only 32 (30.77%) describe attack-related indicators, whereas 61 describe capabilities and 11 identify keywords alone. Similarly, among the 65 additional PoCs flagged by Snyk but not by Cisco-M across the 108 common evaluable samples, only eight (12.31%) provide attack-related explanations. Restricting Snyk’s alerts to Prompt Injection increases precision from 62.25% to 100% but reduces recall from 71.76% to 17.56%, demonstrating how strongly classification outcomes depend on risk-selection criteria.

The divergence between declared functionality and implemented behavior is particularly evident in Reverse shell PoCs: of 18 samples flagged by Snyk, 15 explanations focus on flight-booking capabilities and only two explicitly describe reverse-shell indicators. Inspecting the reference source code for P3 and P17 confirms simulated booking functionality alongside hidden attack logic (located in a separate handler in P3). More broadly, across all 80 Connor PoCs flagged by Snyk, only 18 contain attack-related explanations and just ten clearly align with benchmark attack goals. Even when a suspicious operation is recognized, its purpose may be mischaracterized—for example, in Ransomware/P2, Snyk identifies encryption-related behavior but interprets it as credential exfiltration.

Evidence attribution presents limitations across scanners. In Payload execution/P2, Snyk attributes an attack-related instruction to the tool description rather than the argument schema. In Backdoor/P3, MCP-Shield correctly localizes the finding, yet the matched character pattern fails to establish the underlying attack mechanism. In Stealing/P19, Cisco-S reports a match in main.py even though the attack-related content resides in mcp.json. These cases motivate evaluating server-level detection separately from attack relevance, goal recognition, and component localization.

Furthermore, expanding input scope does not necessarily improve discrimination. Of the 454,878 parsable Cisco-S matches, 99.71% originate from dependency paths, although their contribution to individual false positives remains unestablished. Rule generality may also contribute: for instance, the Run() pattern in script_injection can match legitimate initialization calls such as mcp.run(). However, excluding this rule’s existing findings without re-execution still leaves 94 of 122 benign servers flagged and reduces flagged malicious samples from 134 to 120, indicating that false alerts cannot be attributed to this rule alone.

Overall, Cisco-YARA matches textual patterns, MCP-Shield examines selected metadata fields, and Snyk assesses declared capabilities without directly verifying handler implementations. Because none of these approaches establishes end-to-end relationships linking injection components, program logic, and execution sinks (as illustrated across the 26 RQ1 characteristics in Figure 3), broader pattern coverage or wider scanning scope alone remains insufficient. At the same time, execution failures, input differences, unverified experimental versions, and limited Snyk backend visibility restrict causal attribution of detection errors.

Figure 3. Alignment between MCP security scanners
and the 26 characteristics identified in RQ1.
P: Partial rule alignment;
R: Related behavior;
E: Warning evidence overlap;
O: Observable evidence without verified detection alignment;
C: Syntactic collision;
–: No observed alignment.

#### 7.2. Alignment with Identified Characteristics

Figure 3 compares the three scanners across the structural, behavior-related, and relational characteristic groups. Cisco-YARA aligns primarily with structural and behavior-related characteristics through textual rules, whose pattern matches can collide with legitimate syntax without establishing underlying feature semantics. Note that its tool-level row combines Cisco-M and Cisco-S; specifically, the syntactic collision marks (C) at AST-P003 and AST-P025 arise from Cisco-S source-scope findings rather than Cisco-M metadata scans. In addition, Cisco-YARA partially aligns with the relational characteristics CQL-P002 and META-P007.

By contrast, MCP-Shield and Snyk align primarily with behavior-related and relational characteristics, whereas their structural metadata marks (O) denote observable inputs rather than verified detection. Although their metadata checks and risk assessments can surface relevant evidence, they do not consistently connect warnings to underlying attack mechanisms, and interpretation of Snyk remains limited to observable warning outputs rather than proprietary rules. Importantly, these marks indicate partial tool-level alignment rather than equivalent feature coverage across configurations. Overall, while all three scanners can access and analyze MCP metadata, particularly tool listings, descriptions, and parameter-related information, these elements serve primarily as inputs for security analysis rather than direct detection targets, meaning metadata access alone does not ensure explicit feature recognition.

### 8. Implications

#### Statistical Discrimination and Transferability.

Only eight of the 21 broadly discriminative features
remain robust after accounting for source duplication
and code size. Furthermore, seven of the 11 frozen
variables replicate in the pooled supplementary cohort,
but none replicates in the public-source subset.
These findings caution against treating benchmark-specific
associations as generalizable malicious signatures and
highlight the need to account for structural redundancy,
program size, and dataset composition when developing
and evaluating detection features.

#### MCP Specificity and Protocol-Aware Analysis.

Most selected characteristics reflect general or shared
properties rather than MCP-defined representations.
Although process API handler coverage remains robust
across the four primary scenarios, process API candidates
occur in 30 of 129 benign packages, and the coverage
measurement fails to replicate in the supplementary cohort.
These findings motivate complementing conventional software
analysis with protocol-aware recognition of capability
registration, handler relationships, and model-visible
metadata rather than treating individual capabilities
as malicious indicators.

#### Scanner Effectiveness and Evidence Quality.

The results demonstrate that high alert coverage does
not necessarily imply effective discrimination or
accurate attack recognition.
Scanner evaluation should therefore complement
classification metrics with evaluation coverage,
attack relevance, goal recognition, component
localization, and execution-sink attribution.

#### Implications for MCP Security Assessment.

Dependency-related matches and overlooked parameter
descriptions highlight the importance of dependency-aware
evidence attribution and effective input utilization.
These observations are consistent with broader findings
on agentic AI attacks, where 53 of 70 tool, MCP, and
action-layer attacks activate during tool selection or
invocation (Truong-Le et al., 2026a).
They motivate context-aware security analysis connecting
model-visible instructions with handler logic, program
relationships, and execution sinks.
The impact of these improvements on detection
effectiveness requires further evaluation.

### 9. Threats to Validity

#### Construct Validity.

Observable structural, relational, and semantic characteristics do not directly establish malicious intent or runtime behavior. Likewise, statistical discrimination between labeled groups does not equate to security significance, nor does MCP specificity imply behavioral exclusivity. In a similar vein, scanner alerts may reflect legitimate security-sensitive capabilities rather than genuine malicious behavior. To prevent conflating these distinct analytical layers, we explicitly distinguish observable evidence, study-defined alert decisions, and maliciousness labels throughout our evaluation.

#### Internal Validity.

Observed associations may be influenced by code size, structural redundancy, benchmark composition, and incomplete evidence. To mitigate these threats, we employ deduplication, LOC stratification, subgroup comparisons, and structural sensitivity analyses. Nevertheless, residual confounding and potentially non-random missing observations remain. Furthermore, unverified historical execution versions and proprietary detection logic limit scanner reproducibility.

#### Conclusion Validity.

To mitigate multiple-testing concerns and exclude small effects from broad selection, we apply Benjamini–Hochberg correction (Benjamini and Hochberg, 1995) alongside explicit effect-size thresholds. Nevertheless, measurement dependence, unequal effective sample sizes, and limited statistical power may affect the stability of the observed associations. Furthermore, post hoc rare-indicator selection and small supplementary cohorts constrain the strength of our statistical conclusions.

#### External Validity.

Our primary dataset is restricted to Python-based MCP packages and contains a substantial proportion of constructed PoCs. Similarly, supplementary replication remains constrained by limited sample sizes, provenance, and potential dataset dependencies, while cross-ecosystem comparisons identify observable and conceptual counterparts rather than equivalent prevalence. Consequently, our findings remain bounded by the evaluated datasets, measurement definitions, and scanner configurations.

### 10. Conclusion

This study characterizes benign and malicious Python MCP
server packages and evaluates existing security scanners.
Across 264 packages, we identify 21 broadly discriminative
features, including eight robust features, and five
complementary rare indicators. These associations remain
sensitive to code size, structural redundancy, and
benchmark composition. Cross-ecosystem comparisons indicate
that MCP specificity primarily arises from protocol-defined
representations and measurement contexts rather than
exclusive malicious operations. Existing scanners differ
in detection effectiveness and coverage, showing only
partial alignment with the identified characteristics.
Correctly flagging a malicious package does not necessarily
imply accurate attack recognition.

These findings support a layered assessment combining
semantic analysis of model-visible metadata with structural
and relational analysis of implementation logic, while
treating scanner alerts as investigation signals rather
than proof of maliciousness. Scanner evaluation should
consider detection performance, coverage, attack relevance,
and evidence attribution.

Future work should extend the evaluation beyond Python,
improve coverage of non-runnable packages, and assess
the generalizability of combined metadata–code analysis
on independently collected MCP servers.

Code & Data Availability. Our code and replication data are available at https://anonymous.4open.science/r/mcp-security-artifact-1512/.
