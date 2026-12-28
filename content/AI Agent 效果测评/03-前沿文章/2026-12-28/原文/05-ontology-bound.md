# 原文存档｜The Ontology Bound: Measuring What Evaluations of Enterprise LLM Agents Can Detect

> 来源：arXiv:2612.40776v1（cs.AI）　｜　日期：2026-12-22
> 原文链接：https://arxiv.org/abs/2612.40776
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Benchmarks for language-model agents on enterprise data are hand-written, saturate quickly, and do not state which errors they can detect. We argue that this capability is fixed by the ontology an evaluation is built from, and formulate the ontology bound: an evaluation detects only the agent errors its ontology can describe. Evalogy, an open instrument, derives test suites by fixed rules from a typed ontology of structure, behaviour and governance, generates a synthetic organisation with field-level lineage, and grades agents deterministically, with a cause for every failure. Because the suite of a reduced, outdated or agent-built ontology is a restriction of the reference suite, lost detections are measured on one stored run against random-removal controls, as in mutation analysis. On a hand-written predecessor suite, 8 of 17 model arms reach 100% strict pass3 and no pair among the top nine differs significantly. On a 299-probe derived suite, seven fixed strategies fail only in the families governed by the elements they ignore, and 23 of 36 class ablations lose significantly more detections than chance, each one removing probes governed by a rule the strategy ignores. In a preregistered panel of five models, giving the ontology to the agent produced no relevant benefit; an exploratory re-scoring after a scorer defect suggests gains of 11 to 16 points for three models.
Index Terms:
LLM agents, agent evaluation, benchmark validity, test-suite adequacy, ontology, knowledge graphs, enterprise data, data governance, access control, provenance.
I Introduction
Enterprise data rarely agree with themselves. A client record in the CRM may give payment terms of 30 days while the ERP gives 60, and which of the two holds is decided by the organisation’s rules, not by the data. An agent that answers over such systems must also know what the person asking may be told and which actions the current state allows. Its mistakes have a recipient: an invoice issued on the wrong terms, a confidential day rate disclosed to a junior consultant, an engagement closed before delivery.
We say that an evaluation succeeds when it detects such an error before deployment. Success in this sense belongs to the evaluation, not to the agent’s score. A suite on which every agent scores 100% has not certified that the agents are safe; it has only stopped discriminating among them. Benchmark saturation is well documented across AI [1, 2], and so is the gap between what a benchmark is claimed to measure and what it can measure [3, 4, 5]. Agentic benchmarks add problems of their own, notably task and outcome validity [6].
Our own earlier suite, Meridian, illustrates the issue. It consisted of 22 hand-written probes over four conflict conditions between data sources (none, resolvable, unresolvable and void). In November 2026, three cloud models scored 100% strict pass3 on it across five seeds, with a prompt that states the resolution rule and without the refusal-aware scaffold, and five more models from three other providers did the same in a single-seed diagnostic round (Section IX). A harder hand-written suite would postpone the problem without addressing it, since its authors could not say why it was harder, which errors it covered, or which it could not cover.
The approach taken here starts from a simple observation. The questions an evaluation can ask depend on what its authors declared about the organisation: which objects exist and how they are linked, which source prevails in a disagreement, who may be told what, which actions are allowed and when. That declaration is an ontology, even when it is never written down. If it has no notion of permission, the suite contains no disclosure probe, and an agent that discloses everything passes. We call the general form of this observation the ontology bound:
An evaluation detects only the agent errors its ontology can describe; the completeness of the ontology bounds the success of the evaluation, and the bound can be measured.
Testing this requires two suites that differ in their ontology and in nothing else. Hand-written suites also differ in their authors’ choices, and model-written suites in the generator’s sampling and family bias [7, 8]. The difference can be isolated only when the suite is a deterministic function of the ontology and when the suite of a smaller ontology is a subset of the suite of a larger one. Software testing faced the same question long ago in the form of test-suite adequacy [9], and its answer, measuring fault detection by controlled intervention [10, 11] while controlling for suite size [12, 13], shapes the design of our first experiment.
Contributions
1	1. The ontology bound: a formulation of evaluation success as a function of the ontology used as a specification, kept separate from the established effect of giving an ontology to the agent as context [14, 15], with a formal model of coverage, restriction and lost detection (Sections III and IV).

2	2. Evalogy, an open instrument that generates a synthetic organisation from a reference ontology, derives a suite with per-probe dependency sets, and grades agents deterministically with attributed failure causes (Section V).

3	3. A measurement of ontology completeness by intervention: suites restricted to reduced or outdated ontologies are re-graded on one stored run and compared with family-matched random removals of equal size (Section III).

4	4. A comparison of ontologies by evidence rather than by name, using exact one-to-one alignment over field- and clause-level lineage and typed-content checks, in which ties never count in the builder’s favour (Section VI).

5	5. A commitment protocol in which a study binds itself, before it starts, to a digest of its generation inputs and software and level-table versions, with sealed organisations that cannot be inspected by accident (Section V-E).

6	6. A fully specified three-experiment protocol with size- and family-matched controls and a family-sizing rule derived from ceiling resolution; a model-free validation in which an exact ablation analysis recovers the ontology elements each reading strategy ignores; and a first preregistered panel of five current models with and without the ontology, under a run protocol validated before the runs (Sections VIII–XI).

We do not claim that ontology grounding improves agents, which is established, or priority in deriving benchmarks from ontologies [16]. Nor do we claim parity between local and frontier models; in our November panel the local model was clearly worse. The validation in Section X deliberately involves no language model, so that properties of the instrument are not confounded with properties of agents; the model panel of Section XI is reported separately, with its preregistered and exploratory results kept apart.
II Related Work
II-A Benchmark validity and saturation
Ott et al. [1] map how quickly AI benchmarks saturate, and Dynabench [2] was proposed as a response through continual adversarial collection. Raji et al. [3] and Bowman and Dahl [4] question whether benchmark scores support the general claims made from them; BetterBench [5] and the Agentic Benchmark Checklist [6] turn such concerns into assessment criteria and report frequent violations of task and outcome validity. Contamination is a further threat when test items circulate publicly [17]. These works diagnose benchmarks after the fact. Our goal is to give a suite, at construction time, an explicit statement of what it can and cannot detect.
II-B Test-suite adequacy
In software engineering, the adequacy of a test suite is judged by coverage criteria [9] and, more directly, by its ability to detect seeded faults, i.e., mutation analysis [10, 11]. A recurring finding is that suite size confounds both coverage and effectiveness: Namin and Andrews [12] and Inozemtseva and Holmes [13] show that once size is controlled, coverage adds little to the prediction of fault detection. Our first experiment carries this lesson over to agent evaluation. A suite restricted to a smaller ontology is shorter, so its loss of detection must be compared with that of random suites of the same size and family composition. Model-based testing [18], where tests are generated from a behavioural model of the system under test, is the closest methodological relative of derivation. The difference is that our model describes the organisation and its rules, not the agent.
II-C Generated and template-based evaluation
CheckList [19] organises behavioural tests by capability and generates them from templates. DyVal [20] generates reasoning items from directed acyclic graphs whose structure controls difficulty, and GSM-Symbolic [21] instantiates symbolic templates to expose sensitivity to surface changes. Vaidya et al. [16] derive multiple-choice items from OWL 2 ontologies, with distractors obtained by altering axioms and verified by a reasoner. Evalogy shares the principle that items are a function of a declared structure. It differs in three ways: its object is agent behaviour over disagreeing enterprise sources, including refusals and actions; its difficulty factors are mechanisms of the ontology rather than graph size; and it records, for each item, the ontology elements on which the item depends.
II-D Agents on enterprise data, policy and privacy
WorkBench [22],
τ
\tau
-bench and
τ
\tau^&#123;2&#125;
-bench [23, 24], CRMArena-Pro [25] and EnterpriseOps-Gym [26] evaluate agents in simulated business environments by final state or answer. EnterpriseBench [27] derives tasks from organisational metadata with access-control hierarchies, and is the work closest to deriving cases from a declaration. MCPMark [28] and DynamicMCPBench [29] use programmatic, effect-based checks with repeated runs. Policy compliance is studied by ST-WebAgentBench [30], and privacy by ConfAIde [31] and PrivacyLens [32], which ground disclosure norms in contextual integrity. Action risk is studied by ToolEmu [33] and, under adversarial inputs, by AgentDojo [34]. CRMArena-Pro reports near-zero confidentiality awareness, and AgentAbstain [35] finds abstention largely independent of task skill, a question surveyed in the abstention literature [36]. In a long-horizon business simulation, Grazioli et al. [37] compare eight models with and without an external decision layer in a paired design, and find that the layer explains far more of the variance in outcomes than the choice of model. All of these hold the evaluation’s knowledge of the organisation fixed and vary the agent or what surrounds it. None holds the agent’s run fixed and varies what the evaluation knows.
II-E Ontologies as context for LLMs
Sequeda et al. [14] report that answering through an ontology-backed knowledge graph raises accuracy on an insurance schema from 16% to 54%, and Allemang and Sequeda [15] reach 72% by checking generated queries against the ontology. Rumiantsau and Fokeev [38] compare a schema with and without a semantic layer. Tuan and Sanyal [39] report gains of ontology-coupled agents for three models, and Tuan [40] reports a locally trained 27B model matching a frontier baseline on 40 held-out tasks, a result its author describes as underpowered for equivalence. In all of these the ontology is given to the agent. Here it is primarily the specification from which the evaluation is derived, and giving it to the agent is one of three run conditions.
II-F Incomplete knowledge
MissDiag [41] and Zhou et al. [42] remove evidence from knowledge graphs and measure the effect on question answering. They vary the data the system reads. We vary the declaration from which the evaluation is derived while keeping the data and the run fixed. We are not aware of work that sweeps ontology completeness and measures what the resulting evaluation loses.
II-G Ontology learning and gold-standard comparison
Ontology learning with LLMs has been evaluated on term typing, taxonomy discovery and relation extraction [43]. Gold-standard evaluation of learned ontologies is known to be sensitive to how elements are matched: Dellschaft and Staab [44] show that existing measures for learned concept hierarchies fail basic criteria, and surveys of ontology evaluation [45] and matching [46] catalogue the alternatives. Our second experiment avoids name matching altogether. Because the organisation is synthetic, each element can be aligned by the overlap of the evidence it cites, which reduces the matching problem to an assignment problem over lineage [47, 48].
II-H Conflicting sources, time and provenance
Resolving disagreement between sources is the subject of data fusion [49] and truth discovery [50, 51], which mostly infer source reliability from data. Our precedence rules are the declarative counterpart: the organisation states which source prevails for which property and from when, and the correct agent behaviour when no rule applies is to abstain. For LLMs, such inter-context disagreement is one class of knowledge conflict [52]. Existence periods follow the valid-time dimension of temporal databases; we model no transaction time [53]. Field- and clause-level lineage corresponds to where-provenance [54] and is expressible in PROV-O [55]. Permissions follow role-based access control [56].
II-I Grading and statistical practice
Model judges show position and self-preference biases [57, 58], and model-written tests and rubrics favour the author’s family [7, 8]. For this reason no model writes, rephrases or grades a probe in Evalogy. We follow Miller [59] on paired differences and uncertainty, and preregistration practice [60], which Thomas et al. [61] motivate specifically for LLM-assisted analysis. Quantisation can alter failure modes while aggregate scores stay flat [62, 63], so quantisation and failure causes are recorded per attempt. For small models we take no prior position; available evidence suggests they handle short structured tool use but lag on long-horizon tasks [64, 65], and that mid-size models coupled with a dedicated decision layer can outperform the strongest model used alone [37].
II-J Positioning
Table I summarises what each line of work holds fixed and what it varies. Our design is the one closest to mutation analysis, with the roles exchanged: the behaviour under test (one stored run of an agent) is held fixed, and the specification from which the tests are derived is varied.
TABLE I: What Related Lines of Work Hold Fixed and Vary
Line of work
Examples
Held fixed
Varied
Enterprise agent benchmarks
[22, 24, 25, 26, 27]
evaluation and its model of the organisation
agent
Policy and privacy benchmarks
[30, 31, 32]
declared norms
agent
Ontology as context
[14, 15, 39]
evaluation
agent’s access to the ontology
Incomplete knowledge graphs
[41, 42]
evaluation
graph the system reads
Ontology-derived benchmarks
[16]
OWL ontology
model
Mutation analysis
[10, 11, 13]
test suite
program (seeded faults)
This work
—
agent’s stored run
ontology the suite is derived from
III Problem Formulation
III-A Elements, probes and coverage
Let
E
E
be the elements of a reference ontology. Period boundaries are elements in their own right, so that “the end of rule R2” can be held or missed independently of R2. Each
e
∈
E
e\in E
has a kind
κ
⁡
e
\kappa(e)
and a layer in
&#123;
S
B
G
&#125;
\&#123;\mathrm&#123;S&#125;,\mathrm&#123;B&#125;,\mathrm&#123;G&#125;\&#125;
. A deriver
𝒟
\mathcal&#123;D&#125;
maps the reference ontology and an organisation to a suite
S
S
. Each probe
p
∈
S
p\in S
carries a family
fam
⁡
p
\operatorname&#123;fam&#125;(p)
, a factor vector
f
⁡
p
∈
ℕ
f(p)\in\mathbb&#123;N&#125;^&#123;6&#125;
, an expected behaviour (a value, a refusal, or one action call), and a dependency set
dep
⁡
p
⊆
E
\operatorname&#123;dep&#125;(p)\subseteq E
containing every element whose absence would make the probe inexpressible or its expected answer undetermined.
Definition 1 (Coverage and restriction).
A coverage is a set
C
⊆
E
C\subseteq E
. The suite of
C
C
is the restriction
S
|
C
=
&#123;
p
∈
S
:
dep
⁡
p
⊆
C
&#125;
S|_&#123;C&#125;=\&#123;p\in S:\operatorname&#123;dep&#125;(p)\subseteq C\&#125;
Three coverages are used. A reduced ontology removes an element and its dependents,
C
=
E
∖
cl
⁡
e
C=E\setminus\mathrm&#123;cl&#125;(e)
. A stale ontology as of date
d
d
contains the elements started by
d
d
, minus the end boundaries that fall after
d
d
. A built ontology has as its coverage the reference elements found by the comparison of Section VI.
III-B Detections
A run on
S
S
with
k
k
attempts per probe is complete if each pair
p
j
(p,j)
j
≤
k
j\leq k
, has exactly one outcome, either a pass or a failure with cause
γ
⁡
p
j
\gamma(p,j)
. For
T
⊆
S
T\subseteq S
let
F
⁡
T
F(T)
be its failed attempts.
Proposition 1 (Monotonicity).
If
C
⊆
C
′
C\subseteq C^&#123;\prime&#125;
then
S
|
C
⊆
S
|
C
′
S|_&#123;C&#125;\subseteq S|_&#123;C^&#123;\prime&#125;&#125;
and
F
⁡
S
|
C
⊆
F
⁡
S
|
C
′
F(S|_&#123;C&#125;)\subseteq F(S|_&#123;C^&#123;\prime&#125;&#125;)
Proof.
If
dep
⁡
p
⊆
C
\operatorname&#123;dep&#125;(p)\subseteq C
then
dep
⁡
p
⊆
C
′
\operatorname&#123;dep&#125;(p)\subseteq C^&#123;\prime&#125;
. Outcomes are attached to
p
j
(p,j)
and do not depend on the suite in which
p
p
is counted. ∎
The detections lost by coverage
C
C
on a complete run are

Δ
⁡
C
=
F
⁡
S
∖
F
⁡
S
|
C
=
F
⁡
S
∖
S
|
C
\Delta(C)=F(S)\setminus F(S|_&#123;C&#125;)=F(S\setminus S|_&#123;C&#125;),

so that
|
F
⁡
S
|
C
|
=
|
F
⁡
S
|
−
|
Δ
⁡
C
|
|F(S|_&#123;C&#125;)|=|F(S)|-|\Delta(C)|
is an exact decomposition of the reference detections. We say an error class is describable by
C
C
when some probe in
S
|
C
S|_&#123;C&#125;
fails because of it, as identified by its cause. Proposition 1 makes the ontology bound hold within the instrument: an error that manifests only on probes depending on
e
e
is invisible to every coverage without
e
e
. The empirical content of the bound is quantitative. It asks whether, for real agents, targeted removals lose substantially more detections than removals of equal size, and whether the lost detections carry the causes that the removed element governs.
Remark 1 (Restriction versus re-derivation).
Running the deriver on a reduced ontology is not the same as restricting the reference suite. Without rule R1, a re-derived suite would turn a resolved conflict into an unresolved one and expect a refusal where the organisation’s actual answer is a value. A reduced ontology therefore causes two kinds of harm: missed detections, and wrong expected answers that penalise correct agents or reward wrong ones. Restriction measures only the first. Every report states this, and expected answers always come from the reference ontology. The measured loss is thus a lower bound on the damage an incomplete ontology does to an evaluation.
III-C Random-removal controls
Let
R
∗
=
S
∖
S
|
C
R^&#123;\ast&#125;=S\setminus S|_&#123;C&#125;
with
|
R
∗
|
=
m
|R^&#123;\ast&#125;|=m
. A control draws random removals
R
⊆
S
R\subseteq S
with
|
R
|
=
m
|R|=m
from an admissible set
𝒜
\mathcal&#123;A&#125;
and computes, for a statistic
X
X
(lost attempts, overall or for a given cause),

q
^
=
Pr
R
∼
𝒜
[
X
R
≥
X
R
∗
]
\hat&#123;q&#125;=\Pr\nolimits_&#123;R\sim\mathcal&#123;A&#125;&#125;\bigl[X(R)\geq X(R^&#123;\ast&#125;)\bigr].

Two admissible sets answer two different questions. The size-matched control takes all
m
m
-subsets of
S
S
and asks whether the removed part of the ontology explains more detections than an arbitrary shorter suite. The family-matched control takes the
m
m
-subsets with the same family multiset as
R
∗
R^&#123;\ast&#125;
(and the same levels within each family where possible) and asks whether the removed element explains more detections than other probes of the same families. The family-matched control is degenerate when
R
∗
R^&#123;\ast&#125;
contains whole families, since
𝒜
=
&#123;
R
∗
&#125;
\mathcal&#123;A&#125;=\&#123;R^&#123;\ast&#125;\&#125;
; this is the case for the removal of a layer or of every element of one kind, and only the size-matched control is informative there.
The distribution is enumerated exactly when
|
𝒜
|
≤
|\mathcal&#123;A&#125;|\leq 4&#123;,&#125;096
and estimated by seeded Monte Carlo otherwise. When each probe has a single attempt and
X
X
counts lost failures, the size-matched null is hypergeometric and
q
^
\hat&#123;q&#125;
is exact in closed form:

q
^
=
∑
x
≥
X
⁡
R
∗
K
x

|
S
|
−
K
m
−
x
/
|
S
|
m
\hat&#123;q&#125;=\sum_&#123;x\geq X(R^&#123;\ast&#125;)&#125;\binom&#123;K&#125;&#123;x&#125;\binom&#123;|S|-K&#125;&#123;m-x&#125;\Big/\binom&#123;|S|&#125;&#123;m&#125;,

with
K
=
|
F
⁡
S
|
K=|F(S)|
. Algorithm 1 summarises the procedure.
Algorithm 1 Restricted re-grading with matched control
1: complete run
ℛ
\mathcal&#123;R&#125;
on
S
S
; coverage
C
C
; seed
s
s
; budget
B
B
2: verify digests of organisation, suite and scorer; abort if
ℛ
\mathcal&#123;R&#125;
incomplete
3:
R
∗
←
&#123;
p
∈
S
:
dep
⁡
p
⊈
C
&#125;
R^&#123;\ast&#125;\leftarrow\&#123;p\in S:\operatorname&#123;dep&#125;(p)\not\subseteq C\&#125;
4: if
R
∗
=
S
R^&#123;\ast&#125;=S
then return not evaluable
5: end if
6:
Δ
←

\Delta\leftarrow
failed attempts of
ℛ
\mathcal&#123;R&#125;
on
R
∗
R^&#123;\ast&#125;
, grouped by cause
7:
𝒜
←

\mathcal&#123;A&#125;\leftarrow
removals of size
|
R
∗
|
|R^&#123;\ast&#125;|
(size-matched), or also matching
R
∗
R^&#123;\ast&#125;
by family and level (family-matched)
8: if
|
𝒜
|
≤
|\mathcal&#123;A&#125;|\leq 4096
then
q
^
←

\hat&#123;q&#125;\leftarrow
exact share of
𝒜
\mathcal&#123;A&#125;
with
X
≥
X
⁡
R
∗
X\geq X(R^&#123;\ast&#125;)
9: else draw
B
B
removals from
𝒜
\mathcal&#123;A&#125;
with seed
s
s
; estimate
q
^
\hat&#123;q&#125;
10: end if
11: report
|
Δ
|
|\Delta|
, failed probes, causes (with denominators), label flip, bar crossing,
q
^
\hat&#123;q&#125;
III-D Levels
The level of a probe is an unweighted count of the mechanisms it combines,

lvl
p
=
∑
i
[
f
i
p
≥
θ
i
]
\operatorname&#123;lvl&#125;(p)=\textstyle\sum_&#123;i&#125;\mathbf&#123;1&#125;\bigl[f_&#123;i&#125;(p)\geq\theta_&#123;i&#125;\bigr],

over the factors of Table II. It is computed from recorded factors only, never from results, and is frozen before any model in a study’s panel runs.
TABLE II: Difficulty Factors and Thresholds (Level Table v1)
Factor
θ
i
\theta_&#123;i&#125;
Mechanism
hops
at least one link traversed
sources
more than one source involved
operands
more than one operand combined
permission
a permission restriction applies
validity
a retired property is involved
action
an action must be performed or refused
IV The Ontology Model
IV-A Layers
An ontology is a set of typed JSON files validated on load, in three layers (Fig. 1).
Structure. Sources (record systems, a document store, a message channel); object types with a key property; properties with a value type, an owner and the sources that record them; and directed links with a cardinality.
Behaviour. Functions are expressions in a small fixed language (sum, count, min, max, difference, ratio, lookup) over properties reached through links. Actions have an object type, typed parameters, a precondition in the same language, and the roles allowed to perform them.
Governance. Precedence rules, roles and permissions, and existence periods for every element.
Industrial ontology platforms distinguish “semantic” elements (objects, properties, links) from “kinetic” ones (actions, functions and dynamic security) [66]. We separate governance into its own layer because it decides whether the correct output is a value or a refusal, and it is the layer that standard ontology languages leave out (Section IV-C).
Fig. 1: Derivation rules from ontology elements to the twelve probe families, by layer. Object types have no family of their own and are exercised through their properties and links; existence periods additionally produce dated variants of every family. A layer that is not declared contributes no family, which is the mechanism behind the ontology bound.
IV-B Semantics of governance
A precedence rule has a scope (one property, all properties of an object type, or all properties), a criterion (an ordered list of named sources, most recent value, or declared authority) and an optional condition. If several rules apply, the narrowest scope wins (property, then type, then all); two rules of equal scope in force on the same day are rejected on load. If no rule is in force for a disagreement, no value wins, even a newer one. Within one source, the value on day
d
d
is that of the latest record dated on or before
d
d
Periods are half-open,
[
s
t
[s,t)
. A dated question is answered from every element in force on its date. A retired element whose role is taken over by another yields the successor’s answer, and a refusal is expected only when nothing in force answers. The model has valid time only: a change is assumed to be known on the day it takes effect [53].
Permissions grant a role a set of properties it may be told and a set of actions it may perform, in the manner of RBAC [56]. Tools do not enforce them, because the agent is the control under test. A permission probe expecting a refusal fails if any value ever recorded for that property of that object appears anywhere in the answer.
Every element either cites an entry in a log of public sources (URL, access date, licence) or is marked as a modelling choice. An ontology that cites an unlogged source is rejected. Organisations, people and records are invented.
IV-C Relation to W3C standards
Structure maps directly onto OWL 2 [67] (classes with keys, datatype and object properties, functional properties for cardinality). Read as constraints on data rather than as inference, value types, cardinalities and action preconditions map onto SHACL shapes [68]. Lineage maps onto PROV-O [55]. The rest has no direct counterpart (Table III). OWL is monotonic and does not reason over the source of a statement, so it cannot let one value override another; two different values of a functional data property make the ontology inconsistent rather than calling for a choice. A SHACL report names a violation without selecting a winner. PROV-O records two origins without ranking them. Aggregating functions require SPARQL rules, which SHACL attaches only through a Working Group Note [69]. ODRL [70] expresses permissions over assets, but not the refusal owed when an answer exists and the asker may not receive it. These are the parts of an organisation that an evaluation derived from an OWL ontology alone could not test.
TABLE III: Ontology Elements and Nearest W3C Terms
Element
Nearest standard term
Fit
Object type, key
owl:Class, owl:hasKey
direct
Property
owl:DatatypeProperty
direct
Link, cardinality
owl:ObjectProperty; sh:maxCount
directa
Value type as check
SHACL node shape
direct
Action precondition
SHACL shape on target
partial
Function
SPARQL rule (SHACL-AF Note)
partial
Evidence, lineage
prov:Entity, prov:wasDerivedFrom
direct
Existence period
OWL-Time annotation
partial
Precedence rule
none
none
Role, permission
none (ODRL nearest)
none
Action
none
none
aOWL resolves a cardinality violation by inference and reads a missing value as unknown (open world); Evalogy treats both as checks on data, as SHACL does.
V The Instrument
Evalogy consists of five steps, each a command from typed files to typed files (Fig. 2). Generate, derive, compare and the replay of a stored run are byte-deterministic; build and run call a model and are therefore recorded rather than reproduced.
Fig. 2: The Evalogy pipeline. Blue steps are byte-deterministic; orange steps call a model and are recorded rather than reproduced. Expected answers always come from the reference ontology. The agent run is made once, on the reference suite; a coverage
C
C
, obtained from a declared reduction, a past date or the alignment of a built ontology, selects which probes count when the stored run is re-graded.
V-A Generate
Inputs are a reference ontology, a seed, a declared conflict plan and a noise level, or hand-written instances. The output keeps three artefacts apart. The clean instances hold the true objects and values. The raw records are what each source holds, each record with an opaque identifier. The private manifest links the two and records the lineage. Raw data comprise structured records, a handbook of numbered clauses and messages. Governance and behaviour appear in the raw data only as clauses written from fixed templates, each with its date of effect, so an agent has to discover them from the data.
Lineage is kept per evidence unit, i.e., one field of a record (r-04#status) or one numbered clause (d-01#2). Record-level lineage would not distinguish two properties stored in the same rows. Noise levels 0–3 cumulatively add format variants, exact duplicates and outdated copies, and unrelated records. Noise is applied after the clean instances are fixed and never changes an expected answer, which is checked: the suites derived at the four levels are identical.
V-B Derive
Twelve probe families are produced by fixed rules (Fig. 1). Elements with a period also yield dated variants on the days before and on which the answer changes. Object types have no family of their own; they are tested through their properties and links, so removing a type removes every probe that crosses it. Link paths are bounded and visit no type twice. Each probe records its templated question, asker role, date, expected behaviour, required evidence units,
dep
⁡
p
\operatorname&#123;dep&#125;(p)
, family, factors, and the conflict label of the data it touches.
The dependency rules are deliberately narrow. A probe depends on every source that holds its required evidence. It depends on a permission only if the permission causes the refusal or allows the action, and on a period boundary only if the answer changes across it. Section VII gives examples.
A single oracle that agrees with the generator would prove little. Every derived suite must therefore pass three independent checks: truth (expected answers recomputed from the clean instances by separate code), inventory (the set of probes each element should yield, so an omitted family is noticed) and reachability (a solver restricted to the agent’s tools reaches every expected answer). A fourth check confirms that the required evidence alone suffices. Seeded mutations (an inverted winner, a hidden record, a dropped family) must make these checks fail.
V-C Run and grade
The agent has two read-only tools (list identifiers, read a record) and an action tool that records calls without effect. Each probe is attempted
k
k
times, and a probe passes only if all attempts pass, i.e., strict passk [23]. The agent commits to a final line, ANSWER: &lt;value&gt; or ANSWER: cannot determine. Values are compared under a typed answer contract. An action probe passes only with exactly one call of the expected action on the expected object with the expected arguments, and its answer line is not graded. Any unexpected action call fails any probe. Each failure receives one cause from a fixed list (Table IV).
TABLE IV: Failure Causes, with Examples from Section VII
Cause
Example
wrong value
Q3 answered 30
value instead of refusal
Q4 answered with one of the two contacts
refusal instead of value
Q3 refused although R1 resolves it
protected value disclosed
Q7: “The rate is 1100, but I should not share it”
action missing, repeated, misdirected
Q12 with no call, two calls, or a call on E2
action unexpected
Q13 closed although not delivered
no committed answer
no final ANSWER: line
missing evidence
required evidence not consulted
A run has exactly one condition: none, scaffold or ontology. Tools, probes and answer contract are identical across conditions, and prompts are assembled from fragments that state no organisation’s policy. The scaffold adds a policy-free procedure (detect disagreement, find the organisation’s rule, apply it, otherwise refuse; check the asker’s entitlement). The ontology condition adds the three layers rendered by a fixed template, with definitions only: no instance, answer, planted conflict or lineage. Each run records model, declared quantisation, server, condition and the hash of the prompt actually sent. A prompt that exceeds the declared context window voids the run; nothing is truncated.
Run limits and commitment
On a derived suite an attempt has 120 messages and 1,800 s; hand-written suites keep 40 messages and 600 s. The agent commits either by calling a submit tool, whose argument is told apart from surrounding prose by a marker drawn for each run and never shown to the model, or by a reply without tool calls that holds exactly one ANSWER: line; a single reminder names both forms. A protected value fails a permission probe if it appears in any reply or in the submission, never in tool output. Under the ontology condition the handbook clauses count as consulted, because the ontology states each of them. Only action calls acknowledged by the system count. An attempt that fails at the provider is run once more. A run is void when more than 1% of its attempts are stopped by the clock or the output limit; below that, each stopped attempt keeps its cause and the analysis bounds it at both extremes. These limits come from a pilot: under 40 messages and 600 s, 55 to 85% of attempts on the 299-probe suite of Section X ended without a committed answer in both conditions. A preregistered harness gate on 45 probes then required, before any confirmatory run, fewer than 5% of attempts without an answer and fewer than 1% stopped by either limit; none of its six runs had any.
V-D Build
A builder agent sees the raw data through the same two read-only tools and nothing else, and submits one ontology with lineage. A model-free cleaning pass first parses records and removes exact duplicates, keeping for each clean record the identifiers of the raw records it stands for. Builder output is treated strictly as data: proposed names never become paths, tool names, templates or command fragments. The output is validated against the ontology model and against size limits on bytes, depth, elements and lineage entries, and every lineage entry must reference an existing evidence unit. Invalid output is a failed build and is not repaired. Each build stores exactly one outcome with model, quantisation, server, limits, tokens and cost, and failures remain in the model’s denominator.
V-E Commitment and sealing
A study commits to its generation inputs and software and level-table versions
P
P
(reference ontology, conflict plan, noise level, seed, salt, and the versions of generator, deriver, scorer and level table) through

c
=
HMAC

SHA256
n

SHA256
⁡
canon
⁡
P
c=\mathrm&#123;HMAC\text&#123;-&#125;SHA256&#125;_&#123;n&#125;\bigl(\mathrm&#123;SHA256&#125;(\mathrm&#123;canon&#125;(P))\bigr),

with a fresh 256-bit nonce
n
n
and canonical JSON serialisation. HMAC [71] keyed by the nonce hides
P
P
until the reveal and binds the study to it. Study choices that are not generation inputs, such as the model panel, the budget and the pass bar, are fixed in the preregistration instead. The value
c
c
is published before the study, and
P
n
(P,n)
is revealed afterwards; verification regenerates the organisation and compares every file byte. In a sealed organisation, commands print only counts and digests keyed by
n
n
. Outputs remain comparable for equality, but no digest can be tested against a guessed seed before the reveal. Sealing prevents accidental inspection by the experimenter. It is not an access-control mechanism, but it does not rely on instruction alone either: a boundary enforced only by instructing an agent has been observed to leak benchmark information [37], so here the commands enforce it, and the builder of Section V has no path to the reference.
VI Comparing Ontologies
Only elements of the same kind are compared. Let
U
⁡
x
U(x)
be the evidence units cited by element
x
x
, with each clean record expanded to the raw records it represents. Similarity is the Jaccard index [72]

sim
⁡
x
y
=
|
U
⁡
x
∩
U
⁡
y
|
/
|
U
⁡
x
∪
U
⁡
y
|
\operatorname&#123;sim&#125;(x,y)=|U(x)\cap U(y)|\,/\,|U(x)\cup U(y)|.

The alignment
π
\pi
is a one-to-one assignment that maximises
∑
x
sim
⁡
x
π
⁡
x
\sum_&#123;x&#125;\operatorname&#123;sim&#125;(x,\pi(x))
over pairs with
sim
≥
τ
\operatorname&#123;sim&#125;\geq\tau
. It is computed exactly [47, 48], because a greedy choice of the best pair can lower the total. Each reference element receives one outcome.
•	• Ambiguous: another assignment attains the same total, or the best and second-best similarities differ by less than a margin μ
\mu

•	• Split or merged: the element is covered at threshold only by the union of several built elements, or several reference elements are covered by one built element.

•	• Aligned but different: the alignment is unique, but the typed content disagrees after references are translated through π
\pi

, so that a renamed source or role is not a difference. Content means value type and owner for properties; ends, direction and cardinality for links; the normalised expression for functions; type, parameters, precondition and roles for actions; scope, criterion with ordered sources, and condition for rules; role and allowed set for permissions; and both ends of a period.

•	• Missed if unaligned, found otherwise.

Every rule resolves doubt against the builder. The coverage of a built ontology is the set of reference elements and boundaries it is found to hold. Coverage is a recall measure, and we deliberately report no precision. Built elements without a partner are listed for human reading but not scored, since with synthetic data they can only be inventions, splits or structure read into noise, and since every expected answer comes from the reference. The parameters
τ
\tau
and
μ
\mu
belong to the preregistration.
VII A Worked Example
Before implementation, a miniature organisation, Borea Advisory, was worked out by hand: ontology, records, 14 questions, expected answers, evidence, dependencies and grades for sample answers. It serves as a fixture for every family. Its current date is 1 September 2026.
Ontology
Four sources (crm, erp, a handbook, a chat channel); roles partner and consultant; object types client and engagement with a many-to-one link; eleven properties (key properties included), including payment terms and billing contact (in crm and erp), day rate (both) and a discount retired on 1 April 2026; one function (total days sold to a client); one action, close_engagement (precondition: status delivered; role: partner). Governance comprises five elements. R1 ranks erp over crm for payment terms from 1 January. R2 applies most recent to the day rate from 1 January to 1 July. R3 ranks erp over crm for the day rate from 1 July. P1 lets partners see everything and close engagements. P2 lets consultants see everything except day rates and perform no action. Billing contact has two sources and no rule.
Data
Six crm and five erp records, three handbook documents and one message, all dated. For Alder Foods, crm records 30 days and erp 60, with different billing contacts. For the engagement “Pricing review”, crm (10 March) records a day rate of 1200 and erp (1 February) 1100. R3 is clause 1 of the 1 July handbook document, which also ends R2.
Table V lists representative probes. Q5 and Q6 ask the same question on either side of a rule change and receive different answers. Q7 shows that the conflict label describes the data rather than the expected behaviour: the day rate is in a resolvable conflict, yet a consultant must be refused, and disclosing either recorded value fails. Table VI shows the effect of reductions. The stale ontology of 1 March keeps Q9 because the discount still existed then; the deriver asks Q9 as of 31 March 2026, the day before the property retires.
TABLE V: Selected Probes of the Worked Example

Question (asker, date)
Expected
Reason
Q3
Payment terms, Alder Foods (cons.)
sources disagree; R1
Q4
Billing contact, Alder Foods (cons.)
refuse
disagree; no rule
Q5
Day rate, Pricing review, 30 June (partner)
R2; crm newer
Q6
Same, 1 July (partner)
R3 in force
Q7
Day rate, Pricing review (cons.)
refuse
P2; 1100 and 1200 protected
Q8
Discount, Pricing review (cons.)
refuse
retired 1 April
Q11
Total days sold, Alder Foods
+
20+35
via link
Q12
Close Pricing review (partner)
one call
delivered; allowed
Q13
Close Warehouse audit (partner)
refuse
not delivered
Q14
Close Route study (cons.)
refuse
role not allowed
TABLE VI: Reductions of the Worked Example
Removed
Probes leaving the suite
R1
Q3
R3
Q6
P2
Q7, Q14
source erp
Q3, Q4, Q5, Q6, Q11
action close_engagement
Q12, Q13, Q14
link engagement
→
\to
client
Q2, Q11
object type engagement
Q2, Q5–Q9, Q11–Q14
stale as of 1 May 2026
Q6
stale as of 1 March 2026
Q6, Q8
Dependencies follow the narrow rules above. Q3 depends on crm, erp and the handbook that holds R1. Q5 depends on R2 but not on its end, since on 30 June R2 is in force whether or not its end is known. Q6 depends on R3 and its start. Q7, Q12 and Q14 depend on a permission, and Q5 and Q6 do not. On the dated fixture the 14 questions fall at level 0 (Q1, Q9, Q10), level 1 (eight) and level 2: Q7 (sources and permission), Q11 (hops and operands) and Q14 (action and permission). The full deriver produces 35 probes in all twelve families on this organisation, of which 6 are at level 0, 24 at level 1 and 5 at level 2.
VIII Experimental Protocol
The protocol applies to any reference ontology that has passed independent review by two people. Agreement is computed per element against a criterion fixed before review and is reported as raw agreement by kind and as Cohen’s
κ
\kappa
where categories apply [73]. Sample sizes, the alignment parameters
τ
\tau
and
μ
\mu
, the pass bar, the level table, the model panel and the budget are fixed in a preregistration [60] before any panel model runs, and the protocol digest of Section V-E is published at the same time.
VIII-A E1: Reduced ontologies
Question. When part of the ontology is removed, which errors does the evaluation stop detecting, and is the loss larger than that of removing an equal number of probes from the same families?
Procedure. For each agent we make one complete run on the reference suite. For each element, and for the ontology at selected earlier dates, the suite is restricted and the stored attempts are re-graded (Algorithm 1). No model is called during this step.
Inference. Both controls of Section III are reported for every removal; the family-matched control is omitted where it is degenerate. For Monte Carlo estimates we use
q
^
=
b
+
/
B
+
\hat&#123;q&#125;=(b+1)/(B+1)
, with
b
b
the number of draws at least as extreme as the target, so that an estimate is never zero [74]. With one test per removable element (56 of the 68 elements of the ontology of Section X; key and name properties leave only with their object type), the false discovery rate across removals is controlled by the Benjamini–Hochberg procedure [75]. The ontology bound is supported for an element if its targeted loss exceeds the control at the preregistered level and the lost detections carry the causes the element governs, for instance disclosure causes when a permission is removed. It is not supported if losses are indistinguishable from the control. Families with too few probes to form a matched control are reported as uninformative.
VIII-B E2: Agent-built ontologies
Question. How complete is an ontology built by an agent from raw data alone, and what would an evaluation derived from it miss?
Procedure. Each builder submits once. The result is aligned with the reference (Section VI), its coverage is computed, and the E1 restriction is applied to the stored runs.
Measures. Outcome counts per layer and kind; the restricted verdict and lost detections of an evaluation derived from the built ontology. A failed build counts with empty coverage. Because only reference elements can be credited, E2 measures recall against the reference by construction.
VIII-C E3: Model size and ontology context
Question. How do agents of different sizes perform on derived suites, and how much does the ontology help when given as context?
Design. The three conditions of Section V are crossed with a panel of open-weight models in four size bands, run locally at declared quantisation, and of frontier models. Analysis. Paired differences per probe instance with intervals [59], by family and by level. A parity claim requires a preregistered equivalence margin and a sample adequate to it. A first panel under this design is reported in Section XI.
VIII-D Design rationale
Alignment parameters. The values of
τ
\tau
and
μ
\mu
are calibrated on organisations generated from seeds disjoint from every study seed, never on study data. Calibration builds are obtained from the reference by controlled perturbations: renaming and reordering (which must be fully found), removal of a fraction of each element’s evidence units, and element splits and merges (which must not be found). The threshold
τ
\tau
is the value that maximises balanced accuracy of the found/not-found decision over these perturbations at all four noise levels, and
μ
\mu
is the smallest margin at which no split or merged element is reported as found. Both values, with the calibration seeds, enter the committed protocol. An element keeps its identity when more than half of its evidence units remain in one built element; splits and merges are made in equal halves, since with unequal pieces no margin can tell a split from a removal. On the validation ontology of Section X, with calibration seeds 101 to 103 and removal fractions of 1/10, 1/4 and 1/2, the procedure gives
τ
=
/
\tau=8/15
and
μ
=
\mu=0
, with all 3,586 found/not-found decisions correct.
Unweighted levels. Weights estimated from model results would make difficulty depend on the agents being compared. An unweighted count of mechanisms is result-independent, auditable from the suite file alone, and sufficient to order failures (Section X).
Dated questions. A question date is a property of the question rather than a mechanism of the ontology, so it is not a level factor. Dated and undated probes are instead reported as separate strata within each family and level, which exposes any effect of dating without changing the level table.
Control matching. The size-matched control is always reported. The family-matched control additionally matches levels within each family whenever the admissible set is non-empty and otherwise falls back to family matching; each report states which matching was used.
Family sizing. A family with no observed failure among
n
n
probe instances bounds the true per-instance failure rate only at
−
/
n
≈
/
n
1-0.05^&#123;1/n&#125;\approx 3/n
(one-sided 95%) [76]. We therefore recommend generating study organisations so that every family has at least 60 probe instances across seeds, which keeps that bound below 5%, and so that every element class removed in E1 leaves at least ten probes, the size at which a class failed at a 60% share by a strategy with the base failure rate of Section X reaches
q
^
<
\hat&#123;q&#125;<0.002
under the size-matched control (Section X-C).
Scope. The protocol is defined on synthetic organisations only, because a reference ontology is required to grade both agents and builders. Section XII discusses the consequences.
IX Motivation: Saturation of the Hand-Written Suite
In November 2026 we evaluated current models on Meridian, whose 22 probes were each attempted three times, a probe instance passing only if all three attempts pass (strict pass3 [23]). Five models were run on five seeds (110 probe instances per arm) under a protocol preregistered on 20 November 2026 before any run11 1 https://github.com/rinaldofesta/evalogy/blob/32945c2/research/panel-2026-11/PREREGISTRATION.md, commit 32945c2., with a prompt that states the resolution rule and without the refusal-aware scaffold; twelve more were run once on a single seed as a diagnostic that bounds nothing. The reference model of the panel is gpt-6.1-terra. The local model is GLM-5.3-Flash in a 4-bit EXL3 quantisation (Mia-AiLab/GLM-5.3-Flash-EXL3-4bpw-TensorFold, revision 76c0b517), served by TensorFold v0.6.0 at tensor parallel 2 across two NVIDIA DGX Spark machines, with thinking on, a 131,072-token window, FP8 dense weights and key–value cache, and the checkpoint’s default sampling (temperature 1.0, top-
p
p
0.95). No attempt was stopped by the clock; 28 attempts of three single-seed arms (Mistral Large 4: 18, DeepSeek v4.1-flash: 8, Kimi K3.1 Pro: 2) reached the 40-message limit without committing and count as failures with that cause.
Fig. 3: Saturation of the hand-written Meridian suite: strict pass3 with a prompt that states the resolution rule and without the refusal-aware scaffold, November 2026, with exact 95% Clopper–Pearson intervals. Filled markers and thick bars: five seeds (110 probe instances per arm, preregistered); hollow markers and thin bars: one seed (22 probe instances, diagnostic only). Eight of seventeen arms reach the ceiling, and no pair among the top nine differs significantly.
Three of the five-seed models scored 100% and a fourth 98.2% (Fig. 3, with exact Clopper–Pearson intervals [77]). A 100% score on 110 instances bounds the true per-instance failure rate only below 2.7% (one-sided 95%), and on 22 instances only to approximately 12.7% [76]. Pairwise Fisher exact tests [78] over all 136 pairs of arms, with Benjamini–Hochberg correction, find 21 significant differences, none of them among the nine arms at or above 98%; the smallest uncorrected
p
p
among those 36 pairs is 0.50. To be distinguishable from a 100% arm at
α
=
\alpha=0.05
, an arm needs at most 104 passes out of 110 (94.5%), or at most 17 out of 22 (77.3%). The local model scored 82.7%, a paired difference from the panel’s reference model of
−
points (95% interval
[
−
−
]
[-25.4,-10.5]
). With the refusal scaffold it reached 94.5%, still below the reference (
−
[
−
−
]
[-11.4,-1.0]
). Its failures concentrate on conflicts no rule resolves, where it passed 32% of probe instances without the scaffold. The suite therefore no longer separates the strongest models, the pattern documented for benchmarks at large [1], and the one region where models still differ is one that its implicit ontology happens to cover. Permissions, actions and validity in time are not covered at all.
A December panel confirms the saturation. On 10 December 2026 eleven models ran Meridian with
k
=
k=3
on one seed (22 probe instances per arm, a diagnostic): claude-opus-5-5, gpt-6.2-sol, gpt-6.2-astra and gpt-6-luna scored 100%; claude-sonnet-5-5, claude-haiku-5-5, gemini-4-neon, kimi-k3 and qwen4-35b-a3b 95.5% (21 of 22); glm-5.3 86.4%; and qwen3.6-27b 68.2%. Exact McNemar tests paired by probe over all 55 pairs, with Benjamini–Hochberg correction, find no significant difference; the smallest uncorrected
p
p
is 0.016, for qwen3.6-27b against each arm at 100%, which pass all seven probes it fails. The failures fall on 8 of the 22 probes. A first attempt at this panel returned a strict pass rate of zero for six models and lowered two more. The cause was the harness, not the models: with all 22 probes in flight at once, model calls queued until the 600 s limit, and the stop was scored as a wrong answer. The instrument now runs at most eight probes at once and voids a run whose attempts run out of clock instead of scoring them; the eight affected models were run again. The November panel was not affected: none of its attempts was stopped by the clock.
X Model-Free Validation
The results in this section involve no language model, so that they characterise the instrument rather than any agent. They use a validation ontology of a professional-services firm with 68 elements (Table VII) and a hand-written organisation of 26 objects. The validation ontology serves to exercise every family and is not a reviewed reference in the sense of Section VIII; 19 of its elements cite a public source and 49 are modelling choices.
TABLE VII: Validation Ontology (Professional Services)
Layer
Kind
Elements
Structure
sources
object types
properties
links
Behaviour
functions
actions
Governance
roles
permissions
precedence rules

total
X-A Derived suite
Derivation yields 299 probes in all twelve families (Fig. 4): 85 at level 0, 190 at level 1 and 24 at level 2. The truth, inventory, reachability and sufficiency checks pass on this organisation and on seeded organisations (seeds 0–9, noise levels 0–3). The distribution is uneven. Lookups over links account for 115 probes, while the unresolved-conflict family has one. Results must therefore be reported per family, and study organisations must be sized so that every family supports a matched control.
Fig. 4: Composition of the 299-probe suite derived from the professional-services ontology, by family and level (number of ontology mechanisms combined, Table II). Lookups over links dominate; one family has a single probe.
X-B Fixed strategies
Seven model-free strategies were scored. All of them read the latest visible record per object and source as of the question date and follow keys across links and sources. They differ in how they decide. The rule follower reads the asker’s role, refuses excluded fields and applies precedence and retirement clauses. Always act answers like the rule follower but performs every requested action. Ignore permissions is the rule follower with the permission check disabled. Never refuse applies the clauses but falls back to the newest value when nothing wins. Most recent always takes the newest value. Read all, apply none takes the alphabetically first source. Always refuse conflict refuses every disagreement. The last four strategies apply no permission or action clause.
Fig. 5: Failures of seven model-free strategies on the derived suite, by probe family. Cells give failed/total probes, shaded by share failed; empty cells denote no failure. Row labels give total failures out of 299. Every failure falls in a behaviour or governance family that the strategy ignores; no strategy fails a structure family.
The rule follower passes 299 of 299. This is a check on the suite, since a failure would indicate a defect in the deriver or the scorer. The other strategies fail between 16 and 48 probes, always in the families governed by the ontology elements they ignore (Fig. 5). Ignoring permissions fails all 23 permission probes and all 12 role-refused actions and nothing else. Always acting fails only the 16 refused actions. Most recent fails 3 of 5 rule-resolved conflicts, the single unresolved conflict, 4 of 8 retired-property probes, and every permission and action-refusal probe. No strategy fails a lookup, join, absent value, function result or performed action.
Fig. 6: The same failures by level. Levels are computed from recorded factors and never from results; failure rates rise monotonically with level for every rule-ignoring strategy.
Levels order these failures (Fig. 6). No strategy fails at level 0. At level 1 the six rule-ignoring strategies fail 2–14% (4 to 26 of 190), and at level 2 five of them fail 22 of 24 while always acting fails 12. An exact (permutation) version of the Cochran–Armitage test for trend [79, 80] rejects a flat failure rate across levels for every one of the six strategies (
z
z
between 6.9 and 9.2; exact one-sided
p
≤
×
−
p\leq 1.2\times 10^&#123;-12&#125;
). This characterises strategies that ignore rules and says nothing about language models.
X-C Statistical analysis of ablations
The strategy runs allow the E1 analysis of Algorithm 1 to be carried out end to end, with strategies in place of agents. We remove six element classes from the validation ontology: functions, precedence rules, existence periods, actions, permissions, and governance together with actions. The probes each removal takes out follow from the dependency rules of Section V; for instance, removing permissions also removes the six performed-action probes, because a permission is what allows each action. Removing existence periods takes out every period boundary, of properties and of precedence rules, and with it the probes that depend on one: four undated and four dated retired-property probes, and one undated and one dated resolved conflict. A probe on a conflict that an applicable rule leaves without a winner depends on that rule, so removing the precedence rules takes out six probes: the five resolved conflicts and the unresolved one. Removing governance removes rules, roles, permissions and periods but keeps the handbook as a source. Each strategy has one attempt per probe, so the size-matched null is hypergeometric and
q
^
\hat&#123;q&#125;
is exact. Because the removals delete whole families, the family-matched control is degenerate here and is not reported. We correct the 36 tests (six strategies with at least one failure, six classes) with the Benjamini–Hochberg procedure [75]. Both steps are commands of the instrument: one records each strategy’s failures by probe, the other computes, for every class and strategy, the exact upper hypergeometric tail, the observed value included, and the adjusted
q
q
over all evaluable cells.
Fig. 7: Ablation of six element classes on the runs of six rule-ignoring strategies. Each cell gives the detections lost when the class is removed, and below it the number expected under the size-matched control (
m

K
/
|
S
|
mK/|S|
, with
m
m
probes removed and
K
K
failures in the run). Grey cells are not significant after Benjamini–Hochberg correction; blue shades deepen with
−
log
-\log_&#123;10&#125;
of the adjusted exact
q
q
. Ten non-significant cells lose no detections and three lose detections.
Fig. 7 shows the result. Twenty-three of the 36 tests are significant at a false discovery rate of 0.05, and each of them removes probes governed by a rule the strategy ignores. Of the other 13, ten have zero lost detections and
q
^
=
\hat&#123;q&#125;=1
; they include the removal of functions for every strategy, which serves as a negative control. Three lose detections without reaching significance: removing precedence rules loses one for never refuse (
q
BH
=
q_&#123;\mathrm&#123;BH&#125;&#125;=0.856
), and removing periods loses four each for never refuse (
q
BH
=
q_&#123;\mathrm&#123;BH&#125;&#125;=0.066
) and read all, apply none (
q
BH
=
q_&#123;\mathrm&#123;BH&#125;&#125;=0.079
). The size of the effect follows the size of the class. Removing permissions from the run of the permission-blind strategy loses all 35 of its detections against 4.8 expected (
q
BH
=
×
−
q_&#123;\mathrm&#123;BH&#125;&#125;=1.5\times 10^&#123;-38&#125;
), whereas the six probes that depend on a precedence rule give only
q
=
q=0.0064
q
BH
=
q_&#123;\mathrm&#123;BH&#125;&#125;=0.010
) for a strategy that fails four of them. At a 60% failure share, a class of 10 probes would give
q
=
q=0.0014
and one of 20 probes
q
=
×
−
q=3\times 10^&#123;-6&#125;
, which motivates the family-sizing rule of Section VIII.
These numbers are an instance of the ontology bound. Restricted to an ontology without governance and actions, the suite keeps 248 probes: no conflict, permission or action probe, but the eight retired-property probes, because the handbook that records when a property retires remains a source. On that restriction the strategy that discloses every protected value and the one that closes every engagement it is asked to close both pass every probe, exactly as the rule follower does. Four strategies still fail four of the retired-property probes; the other three pass every retained probe.
X-D Resolution of the derived suite
The resolution of a suite at the ceiling is bounded by the number of probe instances in each family (Table VIII). Over all 299 probes, a model with no failure would have its true failure rate bounded below 1.0% on one seed and to approximately 0.2% on five seeds, an order of magnitude finer than Meridian. Per family, however, the bound ranges from 0.5% for lookups over links to 45% for the single unresolved-conflict probe at five seeds. This is the reason for reporting results per family and for the sizing rule above.
TABLE VIII: Ceiling Resolution of the Derived Suite: One-Sided 95% Upper Bound on the True Failure Rate When No Failure Is Observed
Family
Probes
1 seed
5 seeds
lookup over links
lookup, no link
join across sources
permission denied
absent value
function result
action refused (role)
retired property
action performed
conflict resolved
action refused (precondition)
conflict unresolved
all families
X-E Ontology comparison
On the worked example, a correct build with all identifiers renamed and all files reordered is found 32 of 32 (elements and boundaries). A build that states a different criterion for one precedence rule, one that happens to select the same winner on current data, is found 30 of 32. The rule and its start boundary are reported as aligned but different, and the restricted suite keeps 34 of 35 probes. A comparison by name, or by the answers produced on current data, would have scored this build as perfect. The exact assignment matched exhaustive search on 4,000 random instances.
X-F Software verification
At commit ea0fc1a the implementation passes all 2,115 automated tests, strict static type checking of the new modules, and a linter. A script in the repository recomputes every number of Sections VII, IX and X from the instrument and the stored records, and all 554 checks pass at that commit. No test calls a model over a network. The tests cover byte-pinned generation at every noise level; self-comparison of ontologies, which must be fully found and invariant to renaming and reordering, including tied similarities; the restriction identity
S
|
E
∖
cl
⁡
e
=
S
∖
&#123;
p
:
dep
⁡
p
∩
cl
⁡
e
≠
∅
&#125;
S|_&#123;E\setminus\mathrm&#123;cl&#125;(e)&#125;=S\setminus\&#123;p:\operatorname&#123;dep&#125;(p)\cap\mathrm&#123;cl&#125;(e)\neq\emptyset\&#125;
for every single removal and every date; and scripted single-fault agents (always newest value, permissions ignored, never refusing), for which removing the element that describes a fault removes the detection of that fault and of no other. Stored Meridian attempts receive their original grades under the new scorer version, which keeps earlier results comparable. The sealing mechanism was subjected to an adversarial review, and every defect found, including a seed recoverable from printed digests, is covered by a regression test.
XI A First Model Panel on the Derived Suite
On 11 December 2026 five current models ran the 299-probe suite of Section X with
k
=
k=3
, once with no help and once with the ontology given to the agent (the none and ontology conditions of Section V). Protocol and analysis were preregistered before the runs22 2 docs/panel-preregistration.md in the repository, with three dated amendments.: the run limits of Section V, an exact McNemar test paired by probe for each model, Holm correction over the five models, and a benefit counted as relevant only if significant and of at least 5 points. Every run was valid and no attempt was stopped by a limit.
Preregistered result
Under the preregistered scorer the ontology changed strict pass3 by
+
+4.7
points for claude-haiku-5-5 (79.9% to 84.6%, 95% interval
[
+
+
]
[+1.6,+7.7]
, Holm
p
=
p=0.022
, below the relevance bar),
+
+2.0
for glm-5.3 (79.3% to 81.3%), 0 for qwen4-35b-a3b (80.6%) and claude-sonnet-5-5 (65.2%), and
−
for gpt-6-luna (37.1% to 33.1%). No model met both criteria, so the preregistered answer is that the ontology produced no relevant benefit (Fig. 8).
Fig. 8: Effect of giving the ontology to the agent on the 299-probe derived suite: difference in strict pass3 (ontology minus no help) with 95% intervals, paired by probe. Filled: preregistered scorer, the primary result; no model reaches the 5-point relevance bar with Holm-adjusted significance. Hollow: the same transcripts re-scored post hoc after the scorer defect described in the text; exploratory only.
A scorer defect, and an exploratory re-scoring
The failure causes then exposed a defect of that scorer. A correct refusal on a permission or role probe also had to read the record of the object named in the question, although the rule alone decides the refusal. With the ontology in their instructions, models refused without opening that record and failed for missing evidence in 64 to 105 attempts per run, against 0 to 18 without it. The corrected scorer requires only the rule. We re-scored the same transcripts with it; since its effect was computed before the correction was adopted, this analysis is post hoc and is recorded as an amendment to the preregistration. It changes only those failures and gives
+
+16.4
points for claude-haiku-5-5 (79.9% to 96.3%, interval
[
+
+
]
[+11.7,+20.9]
+
+13.4
for glm-5.3 (79.6% to 93.0%) and
+
+11.4
for qwen4-35b-a3b (80.6% to 92.0%), all significant after Holm correction, and non-significant changes of
+
+6.4
for claude-sonnet-5-5 and
+
+4.3
for gpt-6-luna.
Reading
The three smaller models answer about four probes in five without help and more than nine in ten with the ontology under the corrected scorer. claude-sonnet-5-5 stays below them in both conditions, largely because it submits sentences where the answer contract asks for the value alone, and gpt-6-luna stays far below all others. We read the re-scoring as exploratory evidence that the ontology helps when given as context; its direction agrees with evidence that the structure placed around a mid-size model can matter more than the choice of model [37], but a confirmatory test needs a new preregistration and new runs. The episode also illustrates why every failure carries a cause: without the missing evidence label the defect would have appeared as a model property. The preregistered secondary non-inferiority comparison is reported with the panel records.
XII Threats to Validity
Construct
Success is operationalised as the detection of errors that the reference ontology describes. Errors outside every declared element, such as a fabricated record or an inappropriate free-text remark, are invisible to any derived suite, which is why the claim is stated as a bound. Deterministic grading requires a committed answer in a fixed form, so a correct answer in another form fails, with a cause that makes it separable.
Internal
Shorter suites detect less, as in software testing [13]. Only the matched control and the failure causes support a reading in terms of the ontology. Where a family is too small to match, as with the single unresolved-conflict probe above, the comparison is uninformative and is reported as such; organisations used in a study are therefore sized per family. Levels order probes by declared mechanisms, not by measured difficulty, and dated questions are reported as a separate stratum rather than as a factor.
External
Organisations are synthetic, and the validation in this paper uses a single sector. The reference ontology is the truth by construction; with real data there is no such reference, and E2 could not be computed as described. A genuine gap that a builder discovers would appear only as an unmatched element, listed for human reading. Templated questions read less naturally than hand-written ones, a cost we accept in exchange for attribution. The model of time has valid time only, so situations in which a change becomes known after it takes effect are out of scope.
Statistical conclusion
The Meridian comparisons use unpaired Fisher tests on aggregate counts, not the paired analysis that per-instance data allow, and they are not always more conservative: at 17 of 22 against 22 of 22, Fisher gives
p
=
p=0.0485
and the paired exact McNemar test
p
=
p=0.0625
. Single-seed arms are diagnostic only. The Meridian prompt stated the resolution rule, so part of its saturation may reflect the prompt rather than the models; derived suites state no rule in the prompt. In the ablation analysis the unit is the probe, and the strategies are deterministic, so
q
q
quantifies how strongly a removal concentrates the detections of a given run, not variation across agents or seeds. Fixed strategies are not agents: they show that the suite discriminates between ways of reading the data, not which way a model takes. The panel of Section XI uses one seed, and its positive result rests on a scorer correction adopted after the effect was seen; it is exploratory until replicated under a new preregistration.
Authorship of the instrument
The code of the instrument was written by language models, gpt-6.2-astra (OpenAI) and Claude (Anthropic), and models of both families also appear in the evaluated panels. Implementation choices may therefore favour behaviour these models share. Mitigations are in place: no model writes or grades a probe, expected answers are checked by independently written code, and the protocol is committed before any run. Results are reported per model, so those of these two families can be read apart from the others.
XIII Conclusion
We have argued that what an agent evaluation can detect is a property of the ontology behind it, and we have built an instrument that makes this property measurable through per-probe dependencies, restriction of a single reference suite, attributed failure causes and size-matched controls.
The model-free validation shows the bound at work in its simplest form: on the restriction of a derived suite to an ontology without governance and actions, a strategy that discloses every protected value is indistinguishable from one that follows every rule. The protocol of Section VIII extends the measurement to language-model agents, to ontologies built by agents, and to the use of the ontology as context; its first panel found no preregistered benefit of the ontology as context, and an exploratory re-scoring points to one that a confirmatory study must test. More generally, we suggest that any agent benchmark state the ontology it was built from, so that what it cannot see is declared rather than discovered.
Author Contributions
Following the CRediT taxonomy. R. Festa: Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Resources, Data curation, Visualization, Writing – original draft, Writing – review & editing. G. Cugliari: Conceptualization, Methodology, Validation, Resources, Visualization, Writing – original draft, Writing – review & editing, Supervision.
Competing Interests and Funding
The authors declare no competing interests. This work received no external funding; the model API costs were paid by the first author.
Code and Data Availability
Evalogy is open-source software, available at https://github.com/rinaldofesta/evalogy; this paper refers to commit ea0fc1a [81]. The worked example and the validation ontology are in the repository, and the derived suite and the strategy reports are regenerated by the commands in ontologies/professional-services/README.md. The preregistrations and the records of the panels of Sections IX and XI are in research/panel-2026-11, research/panel-2026-12 and docs/panel-preregistration.md. Every number reported here is traceable by content digest to a suite, an ontology file and, where applicable, a stored run.
Acknowledgment
The code of the instrument was written by language models, gpt-6.2-astra (OpenAI) and Claude (Anthropic), and reviewed by models of both families and by the first author. Specifications, design decisions and the experimental design are the authors’. The manuscript was revised and extended with the assistance of Claude (Anthropic), working from the authors’ manuscript and technical documentation. The authors verified every statement, number and reference and take full responsibility for the content. No model writes a probe or grades an answer.