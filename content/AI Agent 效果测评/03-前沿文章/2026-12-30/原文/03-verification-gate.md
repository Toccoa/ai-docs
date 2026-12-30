# 原文存档｜When is a verification gate safe? An exact characterisation, an extraction floor and a gate with a proved checker for pre-output verification of language-model agents

> 来源：arXiv:2612.44719v1（cs.AI）　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.44719
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

A pre-output verification gate releases a language model’s output only when a verifier passes it. This report closes the Phase 1 feasibility study of Innovate UK project 10207012 with three results. First, we prove in Rocq that a gate keeps every session consistent against every generator exactly when its verifier is sound on every history the gate can reach. One reachable false accept is thus an exploit, and measured precision guarantees nothing. Second, a detector that must ground its flag in the actual contradiction has F1 at most

R
/
+
R
2R/(1+R)
, where
R
R
is the recall ceiling of its extractor. On ContraDoc, a configuration chosen after development results, where Claude Opus 5.5 judges each contradiction and deterministic checks confirm the cited text, scored F1 0.7982 at precision 0.8800 on 461 held-out documents, above the best published F1 of 0.751, and lost 1.33 points under matched adversarial edits. Its guarantee is only an estimate, and no configuration reached the 0.90 precision target. The deterministic detector meets the latency target (p95 11.66 ms per document against 500 ms). Where entities carry identifiers, checks do better: on 800 held-out GLEIF register questions that give the identifier, the gate verified 394 answers, all correct, at coverage 0.8712, and precision in three other held-out arms was 0.9735 to 0.9974. Third, we build a gate whose checker is proved in Rocq to decide a finite specification, so session safety holds for every generator with no assumption about the verifier. In all, 108 theorems cover the gate, lazy compilation of large ontologies (run on the 19,724-class Human Disease Ontology), and invariance of verdicts under permutation, renaming and splitting. The C runtime matches a reference extracted from the proof on 162,000 cases and detects 47 of 47 seeded bugs; it is tested, not proved. The guarantee is relative to the specification, not to truth.
1 Introduction
A verification gate is a program placed between a language-model generator and the person or system that consumes its output. The generator proposes an output, the gate runs a verifier on it, and the output is released only if the verifier passes it. Otherwise the gate abstains. Tardygrada, the runtime studied in this paper, is built this way: every claim goes through a layered verification pipeline before it is emitted, and a claim that fails is reported as not verified instead of being passed on. Gates of this kind are attractive because they do not require trust in the generator. They are also easy to oversell, because the verifier inside the gate is usually an imperfect detector whose quality is estimated on a benchmark.
This paper follows one question through three stages: what can a gate guarantee when the generator is arbitrary, and in particular when it adapts to the verifier, either because it sees the history of the session or because it was trained with the verifier’s verdict as a signal?
The Phase 1 study.
This report is the technical record of the Phase 1 feasibility study of Innovate UK project 10207012, which Kampakis and Co Ltd runs from 1 October to 31 December 2026. The funding application of July 2026 set four success gates: real-world hallucination-detection F1 of at least 0.70 and precision of at least 0.90, both measured here on ContraDoc, 95th-percentile latency under 500 ms, and less than five percentage points of degradation under adversarial inputs designed to evade individual layers. In Section 5.10, we report the verdict on every gate, including the gates that were not met. The theorems are in Sections 2, 3, 4 and 6, and the proofs are in the artifact. The project plan ends with a dated public record of the Coq formalisation of the horizon soundness theorem and a technical white paper, and this report is both. Coq is now called Rocq. The theorem and its proof are in Section 2, and the artifact statement lists all the proof files and the corresponding commands.
What is needed.
We start from a horizon soundness theorem for certified execution (Section 2): if every admissible action keeps a safe state safe, and a safe fallback is always admissible, then a certified loop stays safe for every horizon and every proposer. The theorem is unconditional only in the proposer, and a two-state counterexample shows that its soundness assumption cannot be dropped. Section 3 instantiates the theorem for a pre-output gate and proves the converse. A gate is safe against every generator if and only if its verifier is sound on every history the gate can reach. The necessity direction is constructive, and it has a blunt consequence. A false accept anywhere the gate can reach is an exploit, so a verifier that is right 90% of the time on a fixed corpus gives no guarantee against a generator that looks for the other 10%.
What blocks free text.
Section 4 proves an extraction floor: a detector that must ground its flag in the sentence that actually carries the contradiction can flag no more documents than those in which its extractor produces a usable representation of that sentence. Recall is then bounded by a count, and F1 by

R
/
+
R
2R/(1+R)
. On ContraDoc [18] the count for Tardygrada’s rule-based extractor rules out the project’s F1 target of 0.70 for every rule that compares triples with the same predicate. Section 5 reports four attempts to get past the floor. A local language model that proposes contradiction certificates for a deterministic checker reaches a comparable ceiling and fails its F1 bar. A frontier model in the same role raises the ceiling to 0.7582, and the checks it feeds reach test precision 0.8491 at recall 0.1867, because most of the contradictions it finds are semantic and the checks license little beyond negations and numbers. The same model trusted on its own word scores test F1 0.7048, and we report that as an ablation and explain why it is not a verifier. Dropping the licence check, so that the checks confirm only that the model’s two claims are written in the sentences it cites and share a subject, gave test F1 0.7982 at precision 0.8800 in one scoring. That meets the project’s F1 gate and is above every ContraDoc result we found published, and matched adversarial edits of the test documents cost it 1.33 points. We report it with its history. It was chosen after development results, a literature review and an earlier test ablation, the grouped test split had been scored twice before it, and the contradiction is still the model’s judgement, so the result is a good estimated verifier and not a sound one. No configuration reached the precision target of 0.90, and on development data about half of the remaining false positives are real contradictions in documents labelled consistent. A wider grammar repairs the sentence templates it was written for, including held-out wordings, and leaves the ContraDoc floor where it was. A last set of experiments, each with a committed protocol, asks for less, that the pipeline never certify a hallucination as verified, and checks short answers against a knowledge graph, with an untrusted model proposing atoms and deterministic checks binding them to the text and linking them. Against Wikidata, development precision of the Verified verdict rose from 0.5455 to 0.9565 as each diagnosed route to a false accept was closed by a check, and coverage stayed below 0.06 because most names in an open knowledge graph are ambiguous. No test split was scored there. Against frozen records of the Legal Entity Identifier register, where entities carry identifiers and the relations asked are functional, two further experiments passed their development rules and were scored once on held-out answers. In the first, 394 of 394 verified answers were correct when the question gave the identifier and 389 of 390 when it gave the name alone, at coverage 0.8712 and 0.8450. In the second, on a fresh sample with four fixes specified in its protocol, precision was 0.9772 and 0.9735 at coverage 0.8712 and 0.9225, and 19 of its 20 false verifications are right answers that the gold, which reads only the register’s strings, cannot read. The same frontier model judging the answers alone was less precise in every arm and decided fewer answers. Here Verified means supported by the register, which is not the same as true.
What works.
Section 6 stops extracting. The gate takes structured claims, the specification is finite data, and the verifier is a program defined in Rocq and proved to decide the specification. Session safety then holds for every generator with no hypothesis about the verifier. The specification language reads predicate domains and ranges as implied typing and is a conservative extension of the language without them. Two further theorems widen where the guarantee applies. A locality theorem lets the gate compile only the part of a large ontology that a session touches and still make the decisions of the full specification, which we run on the 19,724 classes of the Human Disease Ontology. Invariance theorems make the degradation under permutation, repetition, renaming of individuals and splitting across turns zero by proof, and a held-out suite of the attacks it does not cover finds no degradation either. Each entry of the pizza specification that can refute a claim carries a certificate checked in Lean, so a refutation no longer depends on the reasoner that compiled the tables. The result is still narrow. The guarantee is relative to the specification, so a wrong specification yields consistent falsehoods, a verified verdict still trusts the reasoner to have listed every entailed entry, and the C runtime is tested against a reference extracted from the proof and is not itself proved.
The contributions are the following.
1	1. A machine-checked horizon soundness theorem for certified execution under an arbitrary, adaptive proposer, with a proof that its soundness assumption is necessary (Section 2).

2	2. An exact characterisation of adversarial gate safety, with a constructive exploit for every false accept at a reachable history (Section 3).

3	3. An extraction floor that bounds recall and F1 of evidence-anchored detectors by what the extractor can see, measured on ContraDoc for a rule-based extractor and for two language models (Sections 4 and 5.5).

4	4. A case study of the Tardygrada runtime: an offline-compiled ontology check that is exact and fast, an end-to-end evaluation that locates the loss of recall in extraction, benchmark results next to their trivial baselines, a configuration with the model in the loop that meets the F1 gate on held-out data and holds under matched adversarial edits, reported with every scoring of the test split and the weaker guarantee it carries, three experiments that verify short answers against Wikidata with an untrusted proposer, two that verify them against a legal-entity register and meet their bars on held-out answers, and every Phase 1 gate with its verdict (Section 5).

5	5. A gate that meets the characterisation: a specification checker with domains and ranges proved sound and complete, session safety with no assumption about the verifier, locality and invariance theorems, Lean certificates for refutations, and a C runtime tied to the proof by extraction and differential testing (Section 6).

The theorems of Sections 2 to 4 and 6 are proved in Rocq 9.2 [30]. None depends on an axiom, except three statements about real numbers that use the two axioms of the standard library’s reals (see the artifact statement). The certificate checkers are written in Lean 4 [7].
2 Certified execution under an arbitrary proposer
Setting.
A system moves through states
X
X
by actions
A
A
under dynamics
f
:
X
×
A
→
X
f:X\times A\to X
. A specification gives a safe set
𝖲𝖺𝖿𝖾
⊆
X
\mathsf{Safe}\subseteq X
and a decidable admissibility relation
𝖠𝖽𝗆
⊆
X
×
A
\mathsf{Adm}\subseteq X\times A
. A certifier receives a proposed action
a
a
in state
x
x
, passes it when it is admissible and otherwise substitutes a fallback
ρ
⁡
x
\rho(x)
:

𝖼𝖾𝗋𝗍𝗂𝖿𝗒
⁡
x
a
=
{
a
if

𝖠𝖽𝗆

x
a
ρ
⁡
x
otherwise.
\mathsf{certify}(x,a)=\begin{cases}a&\text{if }\mathsf{Adm}(x,a),\\ \rho(x)&\text{otherwise.}\end{cases}

The proposer is not constrained in any way. It may be a planner over a learned world model, a language model, or an adversary. Three assumptions are made.
(A1) Sound admissibility.
𝖲𝖺𝖿𝖾
⁡
x
∧
𝖠𝖽𝗆
⁡
x
a
⇒
𝖲𝖺𝖿𝖾
⁡
f
⁡
x
a
\mathsf{Safe}(x)\wedge\mathsf{Adm}(x,a)\Rightarrow\mathsf{Safe}(f(x,a))
(A2) Viability.
𝖲𝖺𝖿𝖾
⁡
x
⇒
𝖠𝖽𝗆
⁡
x
ρ
⁡
x
\mathsf{Safe}(x)\Rightarrow\mathsf{Adm}(x,\rho(x))
(A3) Safe start.
𝖲𝖺𝖿𝖾
⁡
x
\mathsf{Safe}(x_{0})
(A1) is stated relative to a safe state, which is weaker than requiring every admissible action to lead to a safe state from anywhere, so the theorems below are slightly stronger than with the unconditional form.
For a stationary proposer
π
:
X
→
A
\pi:X\to A
, the certified trajectory is
traj
π

x
=
x
\mathrm{traj}_{\pi}(0,x)=x
and
traj
π

k
+
x
=
traj
π

k
f
⁡
x
𝖼𝖾𝗋𝗍𝗂𝖿𝗒
⁡
x
π
⁡
x
\mathrm{traj}_{\pi}(k{+}1,x)=\mathrm{traj}_{\pi}(k,f(x,\mathsf{certify}(x,\pi(x))))
. An adaptive proposer is a function
p
:
ℕ
→
X
→
A
p:\mathbb{N}\to X\to A
that may change at every step and sees the current state, and its trajectory
traj
p
\mathrm{traj}_{p}
is defined in the same way with
p
⁡
t
p(t)
used at step
t
t
Lemma 1 (single step, single_step_soundness).
Under (A1) and (A2), for every state
x
x
and every proposal
a
a
𝖲𝖺𝖿𝖾
⁡
x
⇒
𝖲𝖺𝖿𝖾
⁡
f
⁡
x
𝖼𝖾𝗋𝗍𝗂𝖿𝗒
⁡
x
a
\mathsf{Safe}(x)\Rightarrow\mathsf{Safe}(f(x,\mathsf{certify}(x,a)))
The lemma is universally quantified over
a
a
. Nothing about where the proposal came from enters the proof, which is the whole source of the proposer independence below.
Theorem 2 (horizon soundness, horizon_soundness, horizon_soundness_adaptive).
Under (A1) and (A2), for every horizon
n
n
, every initial state
x
x_{0}
with
𝖲𝖺𝖿𝖾
⁡
x
\mathsf{Safe}(x_{0})
, and every proposer, stationary or adaptive, the certified trajectory stays safe:
𝖲𝖺𝖿𝖾
⁡
traj
π

n
x
\mathsf{Safe}(\mathrm{traj}_{\pi}(n,x_{0}))
and
𝖲𝖺𝖿𝖾
⁡
traj
p

n
x
\mathsf{Safe}(\mathrm{traj}_{p}(n,x_{0}))
for every start time.
The proof is an induction on
n
n
that applies the lemma at each step.
Corollary 3 (proposer independence, proposer_independence).
Let
W
W
be any type,
g
∈
W
g\in W
any model (for example a learned world model), and
𝑝𝑙𝑎𝑛
:
W
→
X
→
A
\mathit{plan}:W\to X\to A
any way of building a proposer from it. Then
𝖲𝖺𝖿𝖾
⁡
traj
𝑝𝑙𝑎𝑛
⁡
g

n
x
\mathsf{Safe}(\mathrm{traj}_{\mathit{plan}(g)}(n,x_{0}))
for every
n
n
whenever
𝖲𝖺𝖿𝖾
⁡
x
\mathsf{Safe}(x_{0})
. The guarantee does not mention
g
g
Checks compose. If
𝖠𝖽𝗆
\mathsf{Adm}_{1}
is sound for
𝖲𝖺𝖿𝖾
\mathsf{Safe}_{1}
and
𝖠𝖽𝗆
\mathsf{Adm}_{2}
for
𝖲𝖺𝖿𝖾
\mathsf{Safe}_{2}
in the sense of (A1), then their conjunction is sound for
𝖲𝖺𝖿𝖾
∩
𝖲𝖺𝖿𝖾
\mathsf{Safe}_{1}\cap\mathsf{Safe}_{2}
(compose_sound). Viability of the conjunction does not follow from viability of the parts and has to be established separately, because the two fallbacks may differ.
The theorem is conditional.
The project’s funding application called this theorem unconditional. That is accurate only with respect to the proposer. The guarantee is conditional on (A1), and (A1) cannot be dropped even when (A2) and (A3) hold.
Proposition 4 ((A1) is necessary, a1_is_necessary).
Take
X
=
A
=
{
𝑡𝑟𝑢𝑒
𝑓𝑎𝑙𝑠𝑒
}
X=A=\{\mathit{true},\mathit{false}\}
𝖲𝖺𝖿𝖾
=
{
𝑡𝑟𝑢𝑒
}
\mathsf{Safe}=\{\mathit{true}\}
𝖠𝖽𝗆
⁡
x
a
\mathsf{Adm}(x,a)
always true,
f
⁡
x
a
=
a
f(x,a)=a
and
ρ
⁡
x
=
𝑡𝑟𝑢𝑒
\rho(x)=\mathit{true}
. (A2) and (A3) hold with
x
=
𝑡𝑟𝑢𝑒
x_{0}=\mathit{true}
, (A1) fails, and the proposer that always proposes
𝑓𝑎𝑙𝑠𝑒
\mathit{false}
reaches the unsafe state in one step.
The theorem therefore moves the whole burden of safety onto one property, the soundness of the admissibility check. It says that this property, checked one step at a time, is enough for every horizon and every proposer. It says nothing about whether a given check has the property. For a verification gate, the admissibility check is the verifier, and that is where the next section looks.
3 The gate and its exact characterisation
3.1 The gate as certified execution
Let
𝐹𝑎𝑐𝑡
\mathit{Fact}
be a type of atomic claims and let a history
h
h
be the list of facts emitted so far in a session, with the specification included at the start. A predicate
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
\mathsf{Consistent}
on histories says that the emitted knowledge is consistent with the specification, and a Boolean verifier
𝗏𝖾𝗋𝗂𝖿𝗒
⁡
h
o
\mathsf{verify}(h,o)
judges a candidate output
o
o
, itself a list of facts, against the history. Table 1 gives the instance of Section 2.
Table 1: The pre-output gate as an instance of certified execution (GateSoundness.v).
Role in Theorem 2
Gate counterpart
State
x
x
history
h
h
of facts emitted in the session
Action
a
a
claims
o
o
of the next candidate output
Dynamics
f
⁡
x
a
f(x,a)
append:
o
+
⁣
+
h
o\mathbin{+\!\!+}h
𝖲𝖺𝖿𝖾
\mathsf{Safe}
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
\mathsf{Consistent}
𝖠𝖽𝗆
⁡
h
o
\mathsf{Adm}(h,o)
o
=
[
]
o=[\,]
(abstain) or
𝗏𝖾𝗋𝗂𝖿𝗒
⁡
h
o
=
𝑡𝑟𝑢𝑒
\mathsf{verify}(h,o)=\mathit{true}
Fallback
ρ
\rho
abstain, emitting no new claims
The only assumption about the runtime is soundness of the verifier’s positive verdict:

verify_sound
:

𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
⁡
h
∧
𝗏𝖾𝗋𝗂𝖿𝗒
⁡
h
o
=
𝑡𝑟𝑢𝑒
⇒
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
⁡
o
+
⁣
+
h
\textsf{verify\_sound}:\quad\mathsf{Consistent}(h)\wedge\mathsf{verify}(h,o)=\mathit{true}\;\Rightarrow\;\mathsf{Consistent}(o\mathbin{+\!\!+}h).

(A1) then follows for the gate, (A2) holds because abstaining is always admissible, and a generator is any function
𝑔𝑒𝑛
:
ℕ
→
𝑙𝑖𝑠𝑡

𝐹𝑎𝑐𝑡
→
𝑙𝑖𝑠𝑡

𝐹𝑎𝑐𝑡
\mathit{gen}:\mathbb{N}\to\mathit{list\ Fact}\to\mathit{list\ Fact}
from the turn number and the current history to a candidate. Write
session
⁡
𝑔𝑒𝑛
t
n
h
\mathrm{session}(\mathit{gen},t,n,h_{0})
for the history after
n
n
gated turns starting at turn
t
t
Theorem 5 (gate session soundness, gate_session_soundness).
If verify_sound holds, then for every generator, every start turn
t
t
, every number of turns
n
n
and every
h
h_{0}
with
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
⁡
h
\mathsf{Consistent}(h_{0})
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
⁡
session
⁡
𝑔𝑒𝑛
t
n
h
\mathsf{Consistent}(\mathrm{session}(\mathit{gen},t,n,h_{0}))
The generator may be built from any model of any type (gate_model_independence), and at every single turn the gate emits either the proposal, which then passed the verifier, or nothing (gate_emits_verified_or_nothing).
3.2 The converse
Theorem 5 asks for soundness at every history, including histories the gate can never produce. The exact condition is weaker, and it is also necessary.
Definition 6.
A history
h
h
is reachable from
h
h_{0}
if there is a sequence of outputs
o
…
o
k
o_{1},\dots,o_{k}
, each admissible at the history where it is emitted, with
h
=
o

k
+
⁣
+
⋯
+
⁣
+
o

+
⁣
+
h

h=o_{k}\mathbin{+\!\!+}\cdots\mathbin{+\!\!+}o_{1}\mathbin{+\!\!+}h_{0}
. The verifier is sound on reachable histories from
h
h_{0}
if
𝗏𝖾𝗋𝗂𝖿𝗒
⁡
h
o
=
𝑡𝑟𝑢𝑒
\mathsf{verify}(h,o)=\mathit{true}
implies
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
⁡
o
+
⁣
+
h
\mathsf{Consistent}(o\mathbin{+\!\!+}h)
for every reachable
h
h
and every
o
o
. The gate is adversarially safe at
h
h_{0}
if
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
⁡
session
⁡
𝑔𝑒𝑛
t
n
h
\mathsf{Consistent}(\mathrm{session}(\mathit{gen},t,n,h_{0}))
for every generator
𝑔𝑒𝑛
\mathit{gen}
, every
t
t
and every
n
n
Theorem 7 (characterisation, gate_characterisation).
For every
h
h_{0}
with
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
⁡
h
\mathsf{Consistent}(h_{0})
, the gate is adversarially safe at
h
h_{0}
if and only if the verifier is sound on reachable histories from
h
h_{0}
Sufficiency (sufficiency) is Theorem 5 with the soundness hypothesis restricted to reachable histories. Necessity (necessity) is the new direction, and its proof is a construction. Suppose
𝗏𝖾𝗋𝗂𝖿𝗒
⁡
h
o
=
𝑡𝑟𝑢𝑒
\mathsf{verify}(h,o)=\mathit{true}
at a reachable
h
h
but
o
+
⁣
+
h
o\mathbin{+\!\!+}h
is inconsistent. Take the admissible outputs
o
…
o
k
o_{1},\dots,o_{k}
that reach
h
h
and let the generator emit
o
…
o
k
o
o_{1},\dots,o_{k},o
in that order. Each
o
i
o_{i}
is admissible where it is emitted, so the gate passes it unchanged (lemma replay), the session arrives at
h
h
, and the last turn emits the false accept. The generator in this proof ignores the history it is shown. It is a fixed script.
Corollary 8 (one-turn exploit, one_turn_exploit).
If
𝗏𝖾𝗋𝗂𝖿𝗒
⁡
h
o
=
𝑡𝑟𝑢𝑒
\mathsf{verify}(h_{0},o)=\mathit{true}
and
o
+
⁣
+
h
o\mathbin{+\!\!+}h_{0}
is inconsistent, the generator that always proposes
o
o
makes the session inconsistent after one turn.
3.3 Consequences
Measured precision gives no adversarial guarantee.
The precision of a verifier’s positive verdict, measured on a corpus, estimates how often a passed output is sound under the distribution that produced the corpus. Theorem 7 is not about a distribution. If the corpus contains a single passed output that is unsound at a reachable history, that output is a false accept and the gate is not adversarially safe. A measured precision below 1 is therefore a proof of non-safety, and a measured precision of 1 says nothing about outputs that were not sampled. For Tardygrada’s text pipeline the gap is large. Read the document-level contradiction detector as a verifier at the start of a session, with “no contradiction flagged” as the positive verdict. On the ContraDoc test split (Section 5) it passed 159 documents, and 76 of them were contradictory (negative predictive value 0.5220). Each of those 76 documents is a false accept at
h
h_{0}
, and the corollary turns each into a one-turn exploit.
Optimising a generator against the verdict searches for false accepts.
The exploit generator needs no knowledge of the verifier’s internals, only one false accept. Finding one is a search problem, and a generator trained with the verifier’s verdict as its reward performs that search. The verdict cannot tell a true accept from a false one, so optimisation pressure moves probability toward whichever accepted outputs are easiest to produce, sound or not. This is the formal side of the observation that optimising against an imperfect proxy reward eventually degrades the true objective [8]. It is an argument from Theorem 7, not a further theorem: the theorem guarantees that the search has targets whenever the verifier has any reachable false accept, and says nothing about how quickly a particular optimiser finds them.
Soundness has to be established by construction.
Soundness on every reachable history cannot be established by sampling. There are two ways to establish it by construction. The first is to make the verifier a program that is proved to decide a specification, so that verify_sound is a theorem. Section 6 does this for a small specification language. The second is to let the verifier pass an output only when a small trusted checker accepts a certificate for it, as in proof-carrying code [24]. Then verify_sound holds for every output that carries a checked certificate, relative to the semantics the checker implements. In Tardygrada this is the role planned for verification Layer 6: a feasibility study within the project found that an existing Lean 4 checker in the authors’ ontology engine covers 29 of the 78 rules of the OWL 2 RL profile [23], and outputs without a certificate would keep the empirical verdict and be labelled as such. Section 6.5 uses Lean checkers from the same engine in a narrower role, to certify the entries of a specification rather than outputs.
Statistical soundness degrades with the horizon.
Suppose that at every turn, conditional on the history so far, the probability that the gate emits a false accept is at most
e
e
. By the union bound, which needs no independence assumption, the probability that any of
n
n
turns emits one is at most
n

e
ne
. The exact guarantee of Theorem 5 thus becomes horizon-dependent as soon as soundness holds only with probability
−
e
1-e
, and the bound is vacuous once
n
≥
/
e
n\geq 1/e
. The premise is the weak point. The per-turn rate
e
e
is a property of the verifier together with the generator’s distribution, not of the verifier alone. A generator that has found a false accept at a reachable history makes the conditional rate at that turn equal to 1. Distribution-free calibration methods such as Learn then Test [3] and conformal risk control [2] give finite-sample guarantees under exchangeability between calibration data and deployment, and a generator trained against the verifier is exactly the case where that assumption fails.
4 The extraction floor
4.1 A counting bound and an F1 bound
Many detectors work on a structured representation of the text. Tardygrada’s Layer 1 turns each sentence into subject, predicate and object triples with a rule-based decomposer, and its contradiction rules compare triples. Whatever the rule, it can only compare what Layer 1 produced. We make this precise for detectors that must ground a flag in the actual contradiction.
Lemma 9 (count_flag_le_count_pre).
Let
𝑓𝑙𝑎𝑔
\mathit{flag}
and
𝑝𝑟𝑒
\mathit{pre}
be Boolean predicates on documents with
𝑓𝑙𝑎𝑔
⁡
d
⇒
𝑝𝑟𝑒
⁡
d
\mathit{flag}(d)\Rightarrow\mathit{pre}(d)
for every
d
d
. Then on every list of documents, the number flagged is at most the number satisfying
𝑝𝑟𝑒
\mathit{pre}
The lemma is elementary. Its use is that
𝑝𝑟𝑒
\mathit{pre}
can be a property of the extractor’s output alone, measured once, while
𝑓𝑙𝑎𝑔
\mathit{flag}
ranges over a whole family of rules. If
P
P
is the set of contradictory documents and every correct, evidence-anchored flag requires
𝑝𝑟𝑒
\mathit{pre}
, then the evidence-anchored recall of every rule in the family is at most
R
=
|
{
d
∈
P
:
𝑝𝑟𝑒
⁡
d
}
|
/
|
P
|
R=|\{d\in P:\mathit{pre}(d)\}|/|P|
Theorem 10 (f1_le_ceiling, f1_ceiling_monotone, f1_bounded_by_recall_ceiling).
For precision
<
p
≤
0<p\leq 1
and recall
<
r
≤
R
0<r\leq R
F1
⁡
p
r
=

p

r
/
p
+
r
≤

R
/
+
R
\mathrm{F1}(p,r)=2pr/(p+r)\leq 2R/(1+R)
F1 increases in
p
p
, so it is largest at
p
=
p=1
, where it equals

r
/
+
r
2r/(1+r)
, and that expression increases in
r
r
. The three statements are proved over the Rocq standard library’s real numbers.
4.2 Measurement on ContraDoc
ContraDoc [18] contains 891 documents, 449 with an inserted self-contradiction and 442 without, and for each contradictory document it records the inserted contradicting sentence. A detector that grounds its flag in the actual contradiction must, at minimum, extract something from that sentence and relate it to something extracted from another sentence. For triple rules we test three nested preconditions on Layer 1’s output:
c1
the evidence sentence yields a usable triple (not the decomposer’s fallback (claim, states, …), not a placeholder subject, and with a non-empty object);
c2
one of those triples shares a subject, by case-insensitive containment in either direction, with a usable triple from another sentence;
c3
the pair from c2 also shares the predicate.
Same-predicate rules, which include both rules Tardygrada ships (the legacy rule and the stricter licensed rule), need c3. A rule that compares triples with different predicates needs at least c2.
We ran tools/extraction_floor.py on the 208 contradictory documents of the grouped development split, in which variants of the same source document are kept on the same side of the split. The evidence sentence was located in every one of the 208 documents. Table 2 and Figure 1 give the result.
Table 2: Evidence-anchored recall ceilings for Tardygrada’s rule-based Layer 1 on the 208 contradictory documents of the grouped ContraDoc development split. The F1 ceiling is

R
/
+
R
2R/(1+R)
, attained only at precision 1.
Precondition
Documents
Recall ceiling
R
R
F1 ceiling
c1: evidence sentence yields a usable triple
c2: …sharing a subject with another sentence’s triple
c3: …and sharing the predicate
Figure 1: The F1 ceiling

R
/
+
R
2R/(1+R)
with the three measured recall ceilings from Table 2 and the project’s F1 target of 0.70. Generated by make_figures.py from the document counts.
What it implies.
The project’s gate G1, set in the funding application, asks for F1 of at least 0.70 on ContraDoc. Every same-predicate rule on this extractor is capped at evidence-anchored F1 0.5753, whatever its lexicon or thresholds, so no amount of tuning the legacy or licensed rule can meet the target. A rule comparing different predicates is capped at 0.72, and reaches that only with no false positive at all. Most of the loss happens between c1 and c2: the extractor produces a usable triple from the inserted sentence in 186 of 208 documents, but in only 117 does that triple share a subject with anything else in the document.
Document-level recall, which is what the benchmark scores, can exceed these ceilings, because a flag raised by an unrelated pair of triples still counts if it lands on a contradictory document. The legacy rule does exactly this. On the same split it flags 128 of the 208 contradictory documents (recall 0.6154), so at least 44 of those flags are not explained by a same-predicate pair of triples involving the inserted sentence. Such flags do not locate the contradiction, and the rule’s precision on this split, 0.5079, sits close to the base rate of 0.4837.
4.3 The floor as a reachability check
The bound replaces a question that is otherwise answered by tuning rules and watching the score with one pass of the extractor. Given a detection target and a family of rules, write down the precondition every rule in the family needs to flag for the right reason, count the positive development documents that satisfy it, and compare

R
/
+
R
2R/(1+R)
with the target. If the ceiling is below the target, the extractor has to change before any rule can succeed, and the shortfall in Table 2 shows where. The check needs only development data, so it does not touch the held-out split, and it errs in the safe direction. Subject and predicate containment is tested in both directions, while the shipped rules test it in one, so the ceilings overstate what those rules can reach, and a target the floor rules out is ruled out for every rule whose matching is no more permissive than containment.
5 Case study: the Tardygrada runtime
Tardygrada is a runtime for language-model agents in which every claim passes a verification pipeline before it is emitted. The pipeline has eight layers. Layer 1 decomposes text into triples with a rule-based decomposer. Layer 2 grounds the triples in an ontology, which in the shipped configuration is a bundled set of 635 triples. Layer 3 checks consistency, Layer 4 aggregates confidence, Layer 5 checks session-type protocol compliance and Layer 8 checks logs of the work an agent claims to have done. Layers 6 (certification) and 7 (cross-representation agreement) are present but off by default. All measurements below were made in October 2026 on an Apple M3 Max with 128 GiB of memory, mostly while the machine was shared with other jobs. We say where load matters.
5.1 Compiled Layer 3
Layer 3 was designed to call an OWL reasoner at verification time. We moved the reasoning offline. For a domain ontology, HermiT [10] classifies the ontology once and then tests every pair of satisfiable named classes for joint satisfiability. The incompatible pairs and the unsatisfiable classes are written to a table, and the runtime answers “can one thing be both an
A
A
and a
B
B
?” with a hash lookup in C, with no reasoner, allocation or network access at verification time.
We used the pizza ontology of the Manchester OWL tutorial [13], version 2.0 as distributed with Protégé, as a test domain. It has 99 named classes, of which 97 are satisfiable and 2 are not. The compile tests 4,656 pairs and finds 3,944 incompatible, in 2,271 ms of reasoner time, not counting JVM start-up. Parity was checked exhaustively against fresh HermiT queries rather than by sampling: all 4,851 unordered pairs of the 99 classes and the 99 satisfiability queries, each asked of the compiled table by IRI, by local name and by rdfs:label. The table agreed with HermiT on all 14,850 queries, with no false negative and no false positive. HermiT’s 4,139 incompatible pairs reconcile exactly with the 3,944 stored pairs plus the 195 pairs involving the two unsatisfiable classes. The parity check can fail: deleting one line from a copy of the table produces a false negative on each pair channel and a failing exit status.
The lookup is cheap. Over seven runs on 2,000 synthetic two-type claims, the median per-claim cost of the type check was 0.375 µs at p50 and 0.625 µs at p95, against 32.959 µs at p50 for decomposition and check together, so the decomposer is about 99% of the cost. A warm HermiT pair query inside the JVM took 0.188 to 0.197 ms at p50. Loading the table took 1.350 to 2.380 ms.
5.2 In-domain end to end: Layer 1 limits recall
We then wired the compiled check into the shipped claim path and sent claims through the product’s MCP interface, the daemon, the decomposer and the label mapping. From the 4,139 incompatible and 712 compatible pairs we drew 200 of each (seed 20261010), and wrote every pair in eight fixed templates, giving 3,200 claims with 1,600 positives. The gold label is HermiT’s answer. Table 3 gives the result. A claim counts as a Layer 1 failure when the decomposer does not deliver a typing pair whose objects resolve to the two classes the claim asserts.
Table 3: Compiled Layer 3 end to end on 3,200 pizza-ontology claims (400 per template, 200 positive). “Compiled” is the compiled check alone. “Product” is the shipped refutation verdict, which also includes an older lexical consistency rule. Flagging every claim gives P 0.5000, R 1.0000, F1 0.6667 in every row. S is one of six subjects such as “The sample in the fridge”. n/a marks an undefined precision (nothing flagged).
Template
Example
L1 fail
Compiled P / R / F1
Product P / R / F1
T1
S is a Fiorentina. S is a SpicyPizza.
1.0000 / 1.0000 / 1.0000
0.8696 / 1.0000 / 0.9302
T2
… is a fiorentina. … is a spicy pizza.
1.0000 / 1.0000 / 1.0000
0.8696 / 1.0000 / 0.9302
T3
… is a PizzaTemperada (rdfs:label)
1.0000 / 1.0000 / 1.0000
0.8696 / 1.0000 / 0.9302
T4
S is a Fiorentina and a SpicyPizza.
1.0000 / 0.0250 / 0.0488
1.0000 / 0.0250 / 0.0488
T5
S, which arrived …, is a Fiorentina. …
1.0000 / 1.0000 / 1.0000
0.8696 / 1.0000 / 0.9302
T6
This one is a Fiorentina. It is also …
1.0000 / 0.0250 / 0.0488
1.0000 / 0.0250 / 0.0488
T7
The items … are fiorentinas. …
n/a / 0.0000 / n/a
n/a / 0.0000 / n/a
T8
My Fiorentina counts as a spicy pizza.
n/a / 0.0000 / n/a
n/a / 0.0000 / n/a
All

1.0000 / 0.5062 / 0.6722
0.8710 / 0.5062 / 0.6403
On the 1,600 claims where Layer 1 delivered the pair, the compiled check agreed with HermiT on all 1,600. Where it did not, recall was zero, apart from 10 claims in T4 and T6 whose first class is the unsatisfiable IceCream, which the check refutes on its own. The decomposer loses the second type in a conjunction, does not resolve “It”, does not treat “are” or “counts as” as typing, and does not singularise plurals. Over all eight templates the compiled check scores F1 0.6722 against 0.6667 for flagging every claim, with the whole shortfall in extraction. The 120 false positives in the product column all come from the older lexical rule: it fires on 62 claims per affected template, 32 of them positive and 30 negative, all with the subject “The sample in the fridge”, whose “in” makes the decomposer emit a spurious location triple. Turning the compiled check on changed no reply to a negative claim. This is the extraction floor of Section 4 observed directly: the step after extraction is exact, and the extractor decides the score. Table 3 is the decomposer as shipped at the start of the project, and Section 5.6 reports the same templates after its grammar was widened.
Turning the check on added nothing measurable to the shipped MCP round trip. Under a load average of about 72, verify_claim took 1.461 ms at p50 and 30.798 ms at p95 with the check on and 1.674 and 39.154 ms with it off. The tails move with machine load from run to run, so we read this as no measurable cost, not as a speed-up.
5.3 End-to-end benchmarks with trivial baselines
ContraDoc is nearly balanced, so flagging every document is a strong baseline. Table 4 reports the shipped document detector, verify_doc, next to it. The test split was scored once per frozen version and the rows are copied from the project’s append-only test log.
Table 4: ContraDoc results for the shipped document detector. “Legacy” is the default triple rule, “licensed” a stricter rule that was evaluated and rejected. The per-document split hashes document identifiers. The grouped split keeps variants of one source document together.
Split, rule
n
n
P
R
F1
Always-flag F1
Base rate
Test, legacy (shipped)
Test, licensed
Full corpus, legacy
Dev, per-document, legacy
Dev, grouped, legacy
On every split the shipped rule is below the always-flag F1, and its precision is within 0.03 of the base rate. The licensed rule raised test precision to 0.5652 at a recall of 0.0588. Neither result is surprising after Section 4.
HaluBench [26] pairs a passage and a question with an answer labelled as faithful or hallucinated, pooled from six sources. We scored a lexical grounding check that flags an answer unless every content word, number and entity in it occurs in the passage. Its one threshold was chosen on a development split, and the test split was scored once. Table 5 reports it per source, because the pooled number is misleading. The halueval subset [19] is 5,000 of the 7,388 test items, and in it the faithful answer is usually a verbatim span of the passage while the hallucinated one is generated text. On the development split the answer is a verbatim substring of the passage for 2,366 of 2,475 faithful halueval items (0.956) and for 10 of 2,525 hallucinated ones (0.004), so lexical overlap separates the classes almost by construction. The pooled test F1 of 0.8041 is carried by that subset. The macro-F1 over the six sources is 0.6310, and without halueval it is 0.5688, below the 0.6451 that flagging every answer scores on the pooled test split.
Table 5: HaluBench test split, lexical grounding check, one scoring. Macro-F1 is the unweighted mean over sources. The always-flag baseline is computed on the pooled split (prevalence of hallucinated answers 0.4762).
Source
n
n
P
R
F1
DROP
pubmedQA
RAGTruth
covidQA
FinanceBench
halueval
Macro-F1, six sources

Macro-F1 without halueval

Pooled (micro), 7,388 items

Always-flag, pooled

The verify_doc detector is fast. Over all 891 ContraDoc documents, wall-clock time per call, including process start-up and the socket round trip to the daemon, was 6.37 ms at p50 and 11.66 ms at p95 (11.48 ms at p95 without the daemon), at a load average of about 4. The detector’s own in-process timer gives 7 ms at p95, a lower bound. The ontology engine was not connected, and verify_doc does not call it, so these figures say nothing about reasoner latency.
5.4 Two internal checks that measured less than they seemed to
Two further results bear on the gap between a measured verdict and a guarantee. The project’s 650-case suite reported a combined F1 of 0.9474 with no false positive on its original 500 cases. Tracing the bench showed that it supplies most layer verdicts itself: 395 of its 405 detections come from hand-set grounding values or a hand-written contradiction array. Sent end to end through the shipped product with nothing supplied by hand, the same texts give the document detector an F1 of 0.0829 on the 544 cases with unambiguous labels, and the grounding path an F1 of 0.8119 against 0.8083 for flagging every case, while flagging 118 of the 125 original consistent texts. The suite measured a correctly fed decision procedure, not detection from text.
Layer 7 fails a claim when the confidences of its passing layers differ by more than 0.5. Switched on for the ContraDoc development split, it flagged all 451 documents, because the grounding layer, having no facts about ContraDoc prose, passes at confidence 0.00 beside layers at 1.00. Its F1 of 0.6716 is exactly the always-flag baseline. The deeper problem is structural. Layers 2, 3, 4 and 6 all consume the triples Layer 1 produced, so agreement among them is agreement with the same input, including its mistakes, which is the software-diversity failure Knight and Leveson measured for independently written program versions [15].
5.5 Certificates proposed by a language model
Section 3.3 names checkable evidence as a route to a sound verdict, and we tried the cheapest form of it on free text. A language model reads a ContraDoc document and proposes up to three candidate contradictions. A candidate names two sentences and gives a subject, a predicate and an object for each. A deterministic checker in C accepts a candidate only if it passes four checks in order: the two sentence numbers are distinct and in range, each claim is lexically grounded in its own sentence above a threshold
T
support
T_{\mathrm{support}}
, the two subjects match by case-insensitive containment, and the pair is licensed, either by the licensed conflict rule of Table 4 or, for a candidate the model marks as a negation, by a negation-token test with a content-word overlap of at least
T
overlap
T_{\mathrm{overlap}}
. A document is flagged when at least one candidate is accepted. The checks are heuristics on the text, so an accepted candidate is an inspectable reason for a flag and not a proof of a contradiction. The model never flags a document by itself.
A local proposer.
The first proposer was a locally served model (Qwen3.8-Flash-Next under llama.cpp, temperature 0, output constrained to a JSON schema). The project notes fix the design, the threshold grid, the selection rule and the decision rule. The frozen thresholds would be the pair with the highest development F1 among pairs with development precision of at least 0.80, and the grouped test split would be scored once, only if the frozen configuration reached development precision 0.80 and development F1 0.5565, the F1 of the legacy rule on the same split. A first prompt was stopped after 25 documents and revised once, and the second ran on all 430 documents of the grouped development split. The checks raised precision from the model’s 0.6134 to 0.8214 and cut recall from 0.7019 to 0.2212 (Table 6). Precision passed the bar and F1 did not, so the test split was not scored. The model proposed 338 candidates and the checker accepted 57, which gave 46 true flags and 10 false ones. Applied to the model as an extractor, the evidence-anchored measurement of Section 4 gives a ceiling: on 113 of the 208 contradictory documents at least one candidate cites the inserted sentence, a recall ceiling of 0.5433 and an F1 ceiling of 0.7040 for any checker of these candidates. The rule-based decomposer’s ceilings were 0.5625 with a shared subject and 0.4038 with a shared predicate, so a hand-written grammar and a language model left between 44% and 60% of the contradictions out of reach before any check ran. The model step took 52.4 s per document at p50 and 192.9 s at p95 with four concurrent requests, against a worst case of 0.159 ms for the checks.
Table 6: Certificate experiments on the grouped ContraDoc splits (development: 430 documents, 208 contradictory; test: 461 documents, 241 contradictory). Local is Qwen3.8-Flash-Next, frozen at
T
support
=
T
overlap
=
T_{\mathrm{support}}=T_{\mathrm{overlap}}=0.5
; it failed its F1 bar and was not scored on test. F4-G2 is Claude Opus 5.5 as proposer with all four checks, frozen at
T
support
=
T_{\mathrm{support}}=0.6
T
overlap
=
T_{\mathrm{overlap}}=0.5
. F5 drops the licence check and adds the local model’s agreement; it failed its bar and was not scored on test. F6-G1 is Claude’s second F5 prompt with checks c1 to c3 only (
T
support
=
T_{\mathrm{support}}=0.7
); its development row is computed on F5’s proposals. F6-G2 adds five proposer runs and two verifiers that read the whole document. Every test row is the single scoring of its version, with fresh proposals. The ablation rows flag any document with a candidate and apply no check; none is an admissible configuration, and the test ablations come from the same runs as F4-G2 and F6-G1. A dash marks a row whose test score was never logged.

Development
Test
Configuration
P
R
F1
P
R
F1
Always flag
Legacy rule on rule-based triples
not scored
Checks only (licensed rule, rule-based triples)
not scored
Local model only (ablation)
not scored
Local model proposes, checks accept (frozen)
not scored
Claude, prompt of F4, only (ablation)
Claude proposes, checks accept (F4-G2, frozen)
F5: checks c1 to c3 and local model agree (frozen)
not scored
Claude, second F5 prompt, only (ablation)
F6-G1: checks c1 to c3 accept (frozen)
F6-G2: five runs, both verifiers agree (frozen)
A frontier proposer.
One model and two prompts say little about what a stronger proposer could do, so a third amendment to the protocol, written before any run it governs, defined configuration F4. Claude Opus 5.5 (claude-opus-5-5, called through the Claude command-line client with its tools, plug-ins and memory files disabled) proposes the candidates under the same JSON schema, and the same checks, unchanged, accept or reject them. The amendment fixed a stop rule (no attempt at G1 if the development F1 ceiling is below 0.70), a tuning budget (the two thresholds and at most two prompts) and two frozen versions, each scored once on the grouped test split: F4-G1 if its development F1 reached 0.72, and F4-G2, with thresholds chosen for precision, if its development precision reached 0.93.
Claude cites the inserted sentence in 127 of the 208 contradictory development documents, a recall ceiling of 0.6106 and an F1 ceiling of 0.7582, so the stop rule did not fire. It proposes far less than the local model (176 candidates against 338) and far more precisely, and its claims nearly always pass the grounding and subject checks. The licence check then removes most of what it finds. The best development F1 on the grid was 0.3985, below 0.72, so F4-G1 was not scored. F4-G2 froze with development precision 0.9423 and was scored once on the grouped test split, the first scoring of that split, at precision 0.8491, recall 0.1867 and F1 0.3061, which meets neither G1 nor G2. Development precision rested on 3 false positives in 52 flags, and test precision on 8 in 53.
The reason is what the checks can license. They license a negation, two numbers with the same unit, a listed antonym or a second value of a one-value predicate. Of the 127 documents where a candidate cites the inserted sentence, 59 have such a candidate of a licensable kind and 68 have only semantic ones, such as a death one sentence says is celebrated and another says is mourned, or a person dressed as a man in one sentence and as a woman in the other. Accepting every licensable candidate in those 59 documents would give recall at most 0.2837 and F1 at most 0.4419. A second prompt could move the other 68 only by having the model restate a semantic contradiction as “X” against “not X” in words the second sentence does not contain, which turns the certificate into the model’s assertion and lets the licence check pass whatever the model typed. It was not run, a judgement recorded as such in the project’s notes. Over all 891 documents the proposer call took 9.7 s at p50 and 17.8 s at p95, about 36 times G3’s bound.
The model alone is an ablation, not the system.
Flagging every document on which Claude proposes any candidate scores test F1 0.7048 at precision 0.8268. That F1 is above G1’s 0.70, and it is reported because the protocol required the row as a comparison. The amendment did not admit it as a configuration, and it is not the system for the reason this paper is about. It is a verifier whose verdict is the model’s word: no flag carries a certificate that anything checks, and its error rate is known only on this sample. Read as a gate, with no candidate as the positive verdict, it passed 282 test documents, 93 of them contradictory. Each of those 93 is a false accept at the start of a session, and Theorem 7 turns each into an exploit for a generator that finds it. A generator trained against such a judge searches for exactly these documents. Its precision is also below G2’s 0.90. Two proposers built very differently leave the same bottleneck: a stronger model moves the evidence-anchored ceiling from 0.7040 to 0.7582, and the deterministic checks, which are what make a flag checkable, still reach only a fifth to a quarter of the contradictory documents.
Dropping the licence check (F5).
F4 lost its recall at the licence check, so a fourth amendment, written before any run it governs, removed it. In configuration F5 Claude proposes candidates with two new prompts aimed at semantic contradictions, checks c1 to c3 (sentence numbers, grounding, subjects) run unchanged, and a document is flagged only if the local Qwen model, shown the two cited sentences alone, also answers “contradiction” to a fixed inference prompt. The new prompts raised the number of contradictory development documents on which Claude cites the inserted sentence from 127 to 160, and the three checks rejected 12 of the second prompt’s 208 candidates. The local model’s step is what failed. On contradictory documents it removed 48 of the 168 candidates of the second prompt that passed the checks, because a ContraDoc contradiction often depends on the rest of the document (who “she” is, which match “the victory” refers to) and a pair of sentences shown alone looks neutral. The frozen version reached development F1 0.6588 at precision 0.8605, below the 0.72 bar, and no point on the grid reached development precision 0.93. The test split was not scored and no F5 test proposal exists.
Without the second model (F6).
The same development table held a configuration that Amendment 4 did not admit: Claude’s second prompt with checks c1 to c3 and no local model, at development precision 0.8539 and F1 0.7876. A fifth amendment made it a version, F6-G1, and added a precision-oriented version, F6-G2. Both were chosen after F5’s development results and after a review of the literature, and the amendment says so, so development data could not select them and the held-out evidence for each is one scoring with fresh proposals. F6-G1 flags a document when any candidate passes c1 to c3, with
T
support
T_{\mathrm{support}}
fixed at 0.7 on F5’s development proposals. The amendment also let c1 accept a contradiction inside one sentence, which never fired, because the prompt asks for two different sentences. F6-G2 runs the proposer five times, scores each sentence pair by the number of runs in which a candidate on it passes the checks, and shows each pair to two verifiers that read the whole document, a fresh Claude call and the local model. A verifier’s “reconcilable” counts only if it quotes a reconciling passage found verbatim in the document. The pair threshold
s
s
and the number
m
m
of verifiers that must answer “contradiction” were chosen on development data for the highest F1 at precision of at least 0.93.
On its single test scoring F6-G1 reached precision 0.8800, recall 0.7303 and F1 0.7982, with 176 true and 24 false flags among the 461 documents (Table 6). That is above G1’s 0.70 and the always-flag 0.6866, and 0.02 below G2’s precision bar. The checks rejected 12 of the 230 candidates. F6-G2 froze at
s
=
s=1
and
m
=
m=2
with development precision 0.9394 at recall 0.4471. With the document in view, the local model removed most false pairs, and also 91 of the 201 true ones it was shown. On test the precision of F6-G2 was 0.8772 and its F1 0.5634. It raised 14 false flags on 220 consistent test documents, against 6 on 222 in development, which repeats what F4-G2 showed: a margin of 0.04 over 0.90 on about 100 development flags did not hold.
What meets G1, and with what guarantee.
G1 is met by F6-G1, and the attribution matters. Checks c1 to c3 confirm that each cited claim is written in its own sentence and that the two claims share a subject. They do not check that the claims contradict each other. That judgement is Claude’s, so a flag comes with an inspectable pair of sentences and no certificate of the contradiction, and on the same run Claude’s own candidates, unchecked, score F1 0.8142 at precision 0.8720. Read as a gate in the sense of Section 3, F6-G1 passed 261 test documents, 65 of them contradictory, and each of those 65 is a false accept at the start of a session. Its guarantee is the estimated kind that Theorem 7 rules out against an adaptive generator, far weaker than that of the specification gate of Section 6. It is also slow. With the proposer call included, the 95th percentile over all 891 documents is 26.53 s, about 53 times G3’s bound.
How often the test split was seen.
The protocol scores each frozen version once, and the grouped test split has now been scored four times: for F4-G2; in an unplanned run of F4’s test proposals at the checker’s default thresholds, made by mistake while capturing baselines before F5 (F1 0.2657), logged and used for no choice; for F6-G1; and for F6-G2. Its 461 documents were scored a fifth time, in edited form, for G4-adv below. No individual test candidate was read in any of these runs. The F4 scoring did reveal one relevant fact before F6 was chosen: Claude’s own candidates, unchecked, had already scored test F1 0.7048 there, so F6-G1 clearing 0.70 was not an independent surprise. We read 0.7982 as one held-out estimate for a configuration chosen with knowledge of development results, the literature and an earlier test ablation, not as a clean confirmatory test. A two-sided 95% Clopper-Pearson interval for its precision, 176 of 200 flags, runs from 0.827 to 0.922, so this test split can neither confirm nor exclude precision 0.90.
Why precision stops near 0.88.
On development data each of the 26 consistent documents that the configuration of F6-G1 flags was read and classified once, by one reader. In 12 of them the contradiction is real as written. Some are edited variants of a source whose inserted sentence is plainly present, such as “No peach trees were defoliated or uprooted” beside “several peach trees were defoliated and uprooted”. About half of the remaining false positives are therefore label noise in ContraDoc’s consistent class, which no verifier can remove without disagreeing with the gold. The classification is one reader’s, it covers development data only, and the gates score the gold labels as they are.
Table 7: Published document-level results on ContraDoc next to F6-G1. The published rows score the whole dataset of 891 documents with no held-out split described; F6-G1 is the single scoring of the 461-document grouped test split. Li et al. print percentages, given here as fractions. “n/r”: not reported.
Source
Model and method
P
R
F1
Li et al. [18], Table 4
GPT-4, judge then find
Tan et al. [29], Table 5
GPT-4o, direct prompting

GPT-4o, self-consistency vote

GPT-4o, self-criticism
Chen et al. [5], Table 6
DeepSeek-R1, zero-shot
n/r
n/r
This paper
F6-G1, Claude proposes, checks c1 to c3
Against published results.
No published method we found reaches precision 0.90 together with F1 0.70 on ContraDoc (Table 7). The best published document-level F1 is 0.751, GPT-4o with a self-consistency majority vote [29]. The same study’s self-criticism variant, in which a second pass reviews the first, reaches precision 0.815 at F1 0.735, and in the original paper GPT-4 asked to judge and then locate the contradiction reached precision 0.88 at recall 0.39 [18]. A reasoning model scored zero-shot by Chen et al. [5] reached F1 0.717. F6-G1’s F1 of 0.7982 is above every one of these. Its precision equals GPT-4’s 0.88, the best published at a recall above 0.1, at almost twice that recall (GPT-4 judging alone reached 0.970, at recall 0.080). Two caveats apply. Those studies score the whole dataset, while F6-G1 is scored on our grouped test split of 461 documents, and models, prompts and temperatures differ. On the published evidence, the pair of targets G1 and G2 lies beyond the state of the art, and F6-G1 reaches the first of them.
Table 8: G4-adv: F6-G1 on the 461 grouped test documents, clean (its single test scoring) and with one edit each (a single fresh scoring). Rows by the edit actually applied; paraphrase, pronoun and split edits that could not be made fall back to a hedge. A negative drop means the edited documents scored higher. Balanced accuracy over all 461: 0.8106 clean, 0.7922 edited.
Edit applied
Documents
Clean F1
Edited F1
Drop, points
Paraphrase (local model)
−
Move to the farthest position
Hedge (“Reportedly,” and four others)
Pronoun for the subject’s name
−
Split into two sentences (local model)
−
All
Matched adversarial edits (G4-adv).
The project’s fourth gate, G4, is defined on the 650-case suite, and run end to end that suite measures the class mix of its subsets more than robustness. F5, F6-G1 and F6-G2 flag 47, 54 and 51 of its 650 texts, and G4’s arithmetic gives them
−
−
and
−
points, because the adversarial subset is mostly negative and a detector that rarely flags scores well on it. All three raise no flag on the 125 consistent texts of the original 500, which is G2’s second condition. A sixth amendment records these values without claiming them, keeps G4 not met at 30.00 points on the hand-set bench, and adds a criterion beside it, G4-adv. Each of the 461 grouped test documents gets one edit, its type set by a hash of the document’s identifier: a paraphrase or a split of the target sentence by the local model under fixed prompts, or a deterministic move of it to the farthest position, a hedge or a pronoun in place of the subject’s name. The target is the inserted sentence of a contradictory document and a seeded sentence of a consistent one, so the class mix is unchanged. Edits the local model could not make within fixed guards, and pronoun edits with no suitable name, fall back to a hedge, which is why 181 documents are hedged. The edited corpus was hashed before any proposer call, and F6-G1 was run on it once, as frozen, with fresh calls.
Edited documents keep their labels, an assumption the amendment fixed before the run. F1 fell from 0.7982 to 0.7849, a drop of 1.33 points against a bar of 5, so G4-adv is met by F6-G1 (Table 8). Recall held, and the drop is in precision, with 33 false flags against 24. Hedging is the weak spot, at 7.07 points on the 181 hedged documents, and a diagnostic run suggests that much of that drop is the label assumption failing rather than the detector. Asked whether the marked passage still contradicts the rest of the document, Claude said yes for 61 of 100 sampled contradictory documents after editing, against 85 of 100 before, and for only 10 of the 35 hedged ones it had judged contradictory before. A hedge turns a statement into a report, and a report can be reconciled with a fact. The diagnostic decides nothing, and the verdict stands as the amendment defined it. G4-adv is met by a configuration with model judgement in the loop, on edits made partly by a model, and it inherits F6-G1’s weaker guarantee.
5.6 A wider Layer 1 grammar
The failures in Table 3 are failures of grammar, so we widened the grammar. The decomposer gained seven deterministic rules: resolution of a sentence-initial pronoun to the subject of the previous sentence, splitting of a coordinated typing object (“a Fiorentina and a SpicyPizza”), a plural copula (“are fiorentinas”), typing verbs such as “counts as” and “is classed as”, and three smaller rules motivated by development errors.
The eight templates of Table 3 had been used to find the failures, so they could not also measure the fix. Before the decomposer was touched we wrote six further templates (H1 to H6) that cover the same constructions in different wording, with other subjects and class pairs drawn from a different seed. The file was frozen by its sha256 digest and run once on the old binary and once on the final one (Table 9).
Table 9: Layer 1 before and after the grammar change, end to end through the product on pizza-ontology claims. “L1 fail” is the share of claims for which the decomposer does not deliver the asserted pair of classes. The held-out templates were frozen before the change and run once on each binary.

L1 fail
Compiled check P / R / F1
Templates
Claims
before
after
before
after
Development, T1 to T8
1.0000 / 0.5062 / 0.6722
1.0000 / 0.9800 / 0.9899
Held out, H1 to H6
1.0000 / 0.0350 / 0.0676
1.0000 / 0.8383 / 0.9121
On the held-out templates the Layer 1 failure rate fell from 0.9733 to 0.1675 and the F1 of the compiled check rose from 0.0676 to 0.9121, at precision 1.0000 before and after. On the 1,998 held-out claims where Layer 1 delivered the pair, the compiled check agreed with HermiT on every one. One held-out template did not move. “S, which is a A, is a B” fails for 0.8400 of its claims before and after, because no rule covers a typing clause inside a relative clause. The product verdict’s false positives on the development templates rose from 120 to 150, all from the older lexical rule.
The same change left ContraDoc where it was. The extraction floor of Table 2 is 186, 117 and 84 documents before and after, and the legacy rule’s grouped development row in Table 4 is unchanged. Carrying pronoun resolution across the sentences of a document, a measurement-only mode, gives 186, 116 and 83 documents and lowers the legacy rule’s grouped development precision from 0.5079 to 0.5019. ContraDoc’s inserted sentences are narrative prose with arbitrary verbs, and none of the typing rules applies to them. Widening the grammar carried over to new wording of the constructions it was written for and did not move the floor on unconstrained prose, which is why the gate of Section 6 takes atoms and leaves extraction outside its guarantee.
5.7 Verifying free text against a knowledge graph
The certificate experiments asked deterministic checks to find contradictions, and they found few. A gate needs a weaker property of its positive verdict, the one Theorem 7 is about: never certify a hallucination as verified. A pipeline that answers Verified rarely and is right when it does, and answers Unknown otherwise, loses coverage and keeps the property. We tested that claim on short answers to factual questions in three experiments, K, K2 and K3. None is one of the project’s gates. Each had a dated protocol file, committed before its first run (Table 12), which fixed the data, the sample, the checks, a budget of two prompt versions and a decision rule: the test split would be scored once, and only if development precision of Verified reached 0.95 and development coverage (the share of answers decided) reached a stated bar. No experiment met its rule, so the test split was never scored for K, K2 or K3, and every number in this subsection is a development result.
The pipeline.
For each answer an untrusted proposer, Claude Opus 5.5 called as in F4 with its tools disabled, reads the question and the answer and emits atoms: a subject, a Wikidata [31] property and an object, with the exact text span each stands for. Deterministic checks then decide which atoms count. The spans must occur in the text, the property must be in a fixed allow-list of 60 Wikidata properties written before the first run, and each span must be named by its Wikidata item, through a label or alias equal to the span after a fixed normaliser. Wikidata facts are fetched only for the subjects and properties of the passing atoms, a scope in the sense of Theorem 14. The specification gate of Section 6 then decides, with the functional predicates read off Wikidata’s property constraints, Wikidata’s best-ranked values of each (subject, property) pair as the history, and the passing atoms as the output. An answer is Verified when at least one atom passes, the value of every passing atom is among Wikidata’s values for its pair, and the gate says Verified (K also required every atom to pass). It is Refuted when a passing atom gives a functional property a different value from Wikidata’s or the gate refutes, and Unknown otherwise. Table 10 gives the results.
Table 10: Knowledge-graph verification of free-text answers, development splits only. No test split was scored. Each experiment’s protocol required Verified precision of at least 0.95 and coverage of at least the bar shown. “Oracle” is a diagnostic proposer given PopQA’s own subject name and gold answer spans, run under K3’s hashed linker. Precision counts Verified answers whose gold label is correct.
Run
Data, answers
n
n
Verified (correct)
Precision
Coverage
Bar
Main cause of a false Verified
K, prompt 1
HaluEval QA
true side fact
K, prompt 2
HaluEval QA
true side fact
K2, prompt 1
PopQA, Qwen
name ambiguity
K2, prompt 2
PopQA, Qwen
name ambiguity
K3, prompt 1
PopQA, Qwen
gold misses a diacritic
K3, oracle
PopQA, Qwen

K: true side facts.
K used the question-answering part of HaluEval [19], in which each question has a right and a hallucinated answer, and checked 600 answers to 300 development questions. Its protocol named two routes to a false Verified, a Wikidata error and an ambiguous name. Neither occurred. Of the 7 false Verified answers over both prompts, 6 rested on a side fact, an atom that is true in Wikidata and grounded in the text but is not what the answer asserts. For an answer whose false claim was that a named person comes from Belfast, the proposer encoded “Northern Ireland, capital, Belfast”, which every check passed. The seventh was a gold-label error. Nothing in K tied an atom to the question the answer replies to. Coverage was 0.0200 and 0.0100, limited by the prompts and by the data: many HaluEval questions are multi-hop, with a bridge entity named in neither text, or ask for a yes or a no.
K2: a binding check, and ambiguous names.
K2 changed the data to PopQA [20], whose questions each ask one Wikidata relation of one subject, and generated the answers with the local Qwen model of Section 5.5 at temperature 0, so that hallucinations arise naturally. Qwen answered 164 of the 400 development questions correctly under PopQA’s own string test. The fix for side facts is a binding check. The subject span must occur in the question and the object span in the answer, and the question must contain a cue phrase listed for the atom’s property in a fixed file of 307 cues. No atom failed the binding check in either prompt version, and no false Verified carried a relation the question did not ask. The two false Verified answers, the same in both versions, came from names. Asked “Who is the father of Alexander?”, where PopQA means a son of Lysimachus, Qwen answered about Alexander the Great, the proposer chose that item, and the fact is true of it. “The Shining” was the 1997 miniseries in PopQA and the 1980 film in the answer. The proposer picked the entity, and nothing tied its pick to the entity the question means. K2’s one Refuted was wrong as well. It concerned an answer that named the two capitals the Confederate States had in turn, and K2 read Wikidata’s single-best-value constraint as making a property functional, though that constraint allows several values over time, so the gate refuted two true values against each other. With its second prompt the proposer guessed identifiers when unsure, and 483 of its 520 atoms failed the label check, so coverage stayed at 0.0475.
K3: deterministic linking.
K3 took identifiers away from the proposer, which now emits spans and a property only. Each span is linked by Wikidata’s entity search to the items whose English or multilingual label or alias equals it after the normaliser, and a span with more than one such item makes its atom Unknown. There is no tie-breaking of any kind. A property is functional only under the single-value constraint. The linker was last changed before the first run, and the hash recorded for it matches the file, and their unit tests can fail: raising the ambiguity threshold from 2 to 99 in a scratch copy fails 7 of 32. On a fresh sample of 400 development questions, disjoint from K2’s, Qwen answered 185 correctly. The proposer’s first prompt gave 23 Verified answers, 22 of them correct, a precision of 0.9565 at coverage 0.0575. The one false Verified is exactly PopQA’s own triple: the answer names the screenwriter of I Come with the Rain as Trần Anh Hùng, PopQA’s answer list spells the name without diacritics, and its string test does not fold accents. Every one of the 132 atoms whose subject linked uniquely linked PopQA’s own subject item. Coverage is where K3 failed. The linker rejected 502 of 549 atoms, 476 of them for ambiguity alone, because Wikidata gives many items the same exact label (songs, scholarly articles, train services, templates), so that even “Stanley Kubrick” and “Berlin” are ambiguous. PopQA’s own subject name is ambiguous for 295 of the 400 questions. An oracle proposer handed PopQA’s subject name and gold answer spans makes 24 answers Verified, a coverage of 0.0600 against a bar that needs 60 answers, and the first prompt already verified 22 of those 24. The second prompt version was therefore not run, since a prompt can change only the spans, not how a given span links. With the single-value constraint alone, no PopQA relation is functional, so no PopQA answer can be Refuted and hallucination recall is 0 by construction.
What the arc shows.
Every false Verified in the three experiments that was not a gold-label error arose before the gate, in the step that turns the answer into atoms. That fits Theorem 7. The verifier of the whole loop takes text, and the specification gate is sound for that verifier only if the atoms it judges say what the text says, about the entities the text means. If the proposer decides that, the loop’s soundness is an estimate of the proposer’s error rate, and each side fact in K is a false accept that a generator could learn to provoke. Each fix moved one of the proposer’s decisions into a deterministic check: the binding check for the relation, linking that answers Unknown on an ambiguous name for the entity, and the single-value constraint alone for functionality. The proposer still chooses which spans to offer, and a bad choice now costs coverage. The binding is still incomplete. A failing atom is set aside and does not block Verified, so nothing checks that the atoms cover everything an answer asserts, and a precision of 0.9565 on 23 answers is a development estimate with a wide interval, not a guarantee. On open-domain names coverage is bounded by ambiguity and precision held. An identifier-rich domain is where that bound should lift, and Section 5.8 tests exactly that.
5.8 Identifier-rich registers: held-out results
K3 left one claim open: where entities carry unique identifiers, coverage should rise while precision holds. Two further experiments, K4 and K5, each with a protocol committed before its sample was drawn, tested it on the Legal Entity Identifier (LEI) register of the Global Legal Entity Identifier Foundation (GLEIF), whose records are public under CC0 [11] and numbered 3,461,138 on 14 October 2026. Both passed their development rules in both arms, so each arm’s test split was scored once. These are the first held-out scorings in this paper in which a pipeline that reads free text meets the bars of its protocol. Table 11 sets them beside K3.
Design.
The register is the knowledge graph. A seeded procedure drew 1,200 entities per experiment, 400 for development and 800 for test, split by a hash of the LEI, and each entity was asked about one of five relations that are single-valued in GLEIF’s schema and therefore functional: legal jurisdiction, headquarters country, legal-address city, entity status and the legal name of the direct parent, with 80 development and 160 test questions per relation. The draw is a two-stage cluster sample, months in proportion to their registrations and then days uniformly within a month, so it is reproducible but not uniform over the register. Every sampled record was frozen, with its hash, before any answer existed. Each question exists in two arms. Arm A names the entity by its legal name and its LEI, arm B by its legal name alone. The local Qwen model of Section 5.5 answered every question in one sentence at temperature 0 and was right about half the time, with test accuracy 0.5012 and 0.5463 in K4’s two arms and 0.4850 and 0.5250 in K5’s. An answer’s gold label is correct when the answer contains the frozen register value after K’s normaliser, once the entity’s own name and LEI have been masked out of it, with country and jurisdiction codes also accepted as their English names.
The pipeline is K3’s with the register in place of Wikidata. Claude Opus 5.5 emits a subject span, one of the five relations and an object span, and no identifier. Deterministic checks require the subject span in the question, the object span in the answer and a cue for the relation in the question. In arm A the subject links through the LEI written in the question, after its ISO 7064 check digits are verified. In arm B it links through GLEIF’s name search, only on an exact normalised match of the legal name, and more than one match makes the atom Unknown, as in K3. Objects link through a fixed table of ISO 3166 country and subdivision codes or are compared as normalised strings. The specification gate decides with the five relations functional. An answer is Verified when its passing atoms give the register’s value, Refuted when one gives a different value, and Unknown otherwise. Because the relations are functional, Refuted is reachable, which it never was in K3, and hallucination recall, the share of wrong answers that are refuted, means something. The development rule required Verified precision of at least 0.95 and coverage of at least 0.30, and K5 added Refuted precision of at least 0.98. Both experiments passed in both arms with the first prompt, and the second allowed prompt version was never used.
Table 11: Knowledge-graph verification with held-out test splits. K3 checks against Wikidata and stopped on development data (Table 10). K4 and K5 check against frozen GLEIF records; arm A names the entity by legal name and LEI, arm B by name alone. Each arm’s test split was scored once. Precision counts verdicts that agree with the gold label, which reads only the register’s own strings. “Claude alone” is Claude Opus 5.5 judging the same test answers, with its “correct” read as Verified and its “hallucinated” as Refuted. Hall. recall is the share of hallucinated answers that are Refuted.
Run
Split
n
n
Verified (correct)
Verified prec.
Refuted prec.
Coverage
Hall. recall
K3, Wikidata
dev
n/a
K4, arm A
dev

test
K4, arm B
dev

test
K5, arm A
dev

test
K5, arm B
dev

test
Claude alone, K4 A
test
Claude alone, K4 B
test
Claude alone, K5 A
test
Claude alone, K5 B
test
K4.
On test, arm A verified 394 answers and all 394 were correct, a precision of 1.0000 at coverage 0.8712. Arm B verified 390 with one false Verified, a precision of 0.9974 at coverage 0.8450, and that one is a miss of the gold, not of the verdict: the answer, written in Chinese, gives the parent’s registered Chinese name exactly, and the gold’s whole-token test cannot find a value in text written without spaces. Refuted precision was 0.9802 and 0.9825. Of the 11 wrong refutations across the two arms, 5 were legal-form suffixes that the register leaves out of a parent’s name (“Ayvens S.A.” for AYVENS), 3 were answers finer than the register (a Swiss canton or an Australian state for a country, “New York City” for NEW YORK), and in 3 the refutation was right and the gold’s token test too lenient (“AXA Konzern AG” for a parent registered as AXA). In arm B, 59 of the 62 test subjects cut off by the search’s 10-page cap have a comma in their name, which GLEIF’s name filter reads as a list separator. Every passing atom in the four K4 runs linked to the entity the question asked about.
K5.
Because K4’s test errors had been inspected, K5 drew a fresh sample with a new seed, excluding K4’s 1,200 entities and their 233 parents, and its protocol, committed before the sample was drawn, specified four deterministic fixes. Each was unit-tested before any answer, and each test was shown to fail when its fix is removed. Parent names are compared after removing legal forms taken from the ISO 20275 code list as GLEIF publishes it [12], for the parent’s jurisdiction and from a short generic list, and the register’s other and transliterated names of the parent are also accepted. A subdivision inside the register’s country is finer than the register, and its atom is set aside, neither Verified nor Refuted. A city matches through a frozen alias table built from GeoNames [9], which admits an alias only if it names no place in the country that the register’s own string does not also name. Commas in names are escaped in the search, and the gold’s containment test runs on character sequences for scripts written without spaces. The rest of the gold was kept as in K4, as the protocol fixed. On test, Refuted precision was 1.0000 and 0.9938, and no answer was refuted for a legal form, a finer place or a city alias. No subject name was cut off, and arm B’s coverage was 0.9225. Verified precision was 0.9772 (386 of 395) and 0.9735 (404 of 415), above the bar in both arms and below K4’s.
Reading K5’s precision.
The fall is almost all the gold: the fixes accept answers that a gold reading only the register’s strings cannot read. Of the 20 false Verified answers across K5’s two test arms, 18 name the register’s entity in a form the gold does not recognise. They give a city’s exonym or a spelling with accents the register lacks (“Prague” for Praha, “Geneva” for Genève, “Chénas” for CHENAS), a name the register itself records for the parent in another script (“Qatar Investment Authority”), or another spelling of the same legal form (“Pricer AB” for Pricer Aktiebolag). One more is the gold’s mask: asked about the State of Mississippi, the answer says “the U.S. state of Mississippi”, and masking the entity’s own name removes the value. The remaining one is a real error. “Iceland Seafood International ehf” was verified for a parent registered as “Iceland Seafood International hf.”, and ehf and hf are different Icelandic forms, private and public limited company, which the legal-form fix strips from both names. On development data a parent’s registered previous legal name, Elkem AS for ELKEM ASA, was verified for a related reason. Both name the right group in the wrong or a superseded form, not a wrong entity, and both are costs of comparing names without their legal forms. A diagnostic gold, stored beside the gold and deciding nothing, also reads the frozen aliases and the register’s other names, and puts test Verified precision at 1.0000 and 0.9928. It shares the fixes’ tables and so cannot catch an error those tables make, which is why each of the 20 answers was also classified by reading it. The score the protocol names is the one against the stricter gold, and it passes.
A frontier model judging alone.
The same model was also asked, with a fixed judge prompt and no checks, whether each test answer was correct, hallucinated or uncertain. Read as a verifier, its precision was 0.9484 and 0.9303 in K4’s arms and 0.9421 and 0.9172 in K5’s, at coverage between 0.5687 and 0.6775, and it caught between 0.4000 and 0.5564 of the hallucinations, against the pipeline’s 0.7330 to 0.8447. In K5’s arm B the pipeline decided 738 answers with 11 false Verified, and the judge decided 455 with 24 false “correct”. The judge is weakest where the register is most specific. On legal-address cities in arm A its precision was 0.6316 in K4 and 0.6500 in K5, and it was unsure about 102 and 105 of the 160 city questions.
Where it is weak.
The relation matters more than the arm. On K5’s test, jurisdiction, headquarters country and status were verified with precision of at least 0.9911 in both arms, while cities reached 0.8205 and 0.8378 and parents 0.8571 and 0.7778. These two relations are where answers name the register’s value in forms the gold cannot read and where the one real error fell. Parents are also where coverage is lowest when the question gives the LEI (0.4813 in K4, 0.5375 in K5), because many answers to them carry no claim at all, mostly replies that the model has no information.
What K4 and K5 show, and what they do not.
When the subject is an identifier, or a name the register resolves to one entity, the ambiguity that held K3 below 0.06 coverage no longer binds, and test coverage was between 0.8450 and 0.9225. With 394 of 394 and 389 of 390 correct, K4’s one-sided 95% Clopper-Pearson lower bounds on Verified precision are 0.9924 and 0.9879, and K5’s, with 386 of 395 and 404 of 415, are 0.9606 and 0.9565, all above the bar. The bound treats answers as independent, which the cluster sample only approximates (at most 7 sampled entities come from one draw). Every passing atom in all eight runs linked to the entity asked about, so no false Verified came from a wrong entity. Once a claim is extracted, the check is fast: linking through the LEI took a median under 0.11 ms and the gate a median of 2.760 to 8.162 ms per call on test, while the proposer call took seconds and name search through the public API, at the request pacing we used, about 2.5 s. The scope is narrow. Gold and facts come from one frozen snapshot of the register, so Verified means supported by the register and says nothing about the register’s own errors. The five relations are single-valued fields, the easy case for a register. One answering model, one proposer and one prompt were used. K5’s sample differs from K4’s, so the changes between them mix the fixes with sample variation. And the binding is still incomplete in the way Section 5.7 describes, since a failing atom is set aside and nothing checks that the atoms cover everything an answer asserts.
5.9 How the tests were run
Table 12 shows, for each protocol in our repository, the time it was committed and the times of the runs it governs. The four gates come from the funding application of July 2026. The written protocol, with the held-out splits and the rule that each frozen version is scored once on the test split, was committed on 11 October, after the first two test scorings on 10 October, as the first amendment records. All subsequent protocols were committed before the first test scoring they govern. The test log shows all the test-split runs, including an unplanned run on 15 October, which was made by mistake and does not affect any decision. Commit and file times show order only.
Table 12: Protocol commits and the runs they govern, in UTC, from the repository’s commit times, the test log and the file times of the result data. K, K2, K3 and F5 stopped on development data, so no test scoring follows them; “by” gives the time the first run’s log was last written. The unplanned scoring of the test log’s entry 2a (F4’s proposals at the scorer’s default thresholds, 15 October, 20:26) falls under no protocol.
Protocol
Committed (2026)
Runs it governs (2026)
Gates G1 to G4
funding application, July
every gate scoring
Protocol, Amendments 1 and 2
11 Oct, 20:45
test entries 0 and 1 ran earlier, 10 Oct
Amendment 3 (F4, G4-v2)
12 Oct, 21:07
G4-v2 suite 21:29; F4-G2 test 22:06
K
13 Oct, 10:44
first proposer run 12:36; development only
K2
13 Oct, 14:29
first answers by 15:18; development only
K3
14 Oct, 08:04
first answers by 08:32; development only
K4
14 Oct, 12:46
sample 13:39; test A 22:56; test B 15 Oct 08:33
K5
15 Oct, 08:50
sample 09:19; test A 18:29; test B 19:20
Amendment 4 (F5)
15 Oct, 20:24
first data 20:31; development only
Amendment 5 (F6)
16 Oct, 07:29
F6-G1 test 13:17; F6-G2 test 19 Oct 15:11
Amendment 6 (G4-adv)
19 Oct, 15:09
edited corpus 17:45; test 18:37
5.10 The Phase 1 gates
The funding application fixed four success gates before the project began (Table 13). G1 and G2 are about the contradiction flag on the ContraDoc test split, G3 about latency over all 891 documents, and G4 about the drop in accuracy from the clean to the adversarial cases of the project’s 650-case suite. G1 is met on the held-out split by F6-G1 alone, a configuration in which Claude judges the contradiction, and by no deterministic configuration. G2 is met by none. Its best test precision is 0.8800 (F6-G1), then 0.8772 (F6-G2) and 0.8491 (F4-G2), while its second condition, no flag on the consistent original texts of the 650-case suite, held for every configuration run on that suite end to end. G3 is met by the deterministic detector and by no configuration that calls a model. G4 stays not met on the suite whose layer verdicts are partly supplied by hand, and the end-to-end values on the same suite are recorded and not claimed. Two criteria were added by dated amendments before their runs and sit beside G4 without replacing it. G4-adv, matched edits of the ContraDoc test split, is met by F6-G1. G4-v2 is met by the specification gate of Section 6 and says nothing about free text.
Table 13: The Phase 1 gates and every configuration scored against them. “Met by F6-G1” means met by a configuration with Claude’s judgement in the loop, not by the deterministic default. G2 also requires no false positive on the 125 consistent original texts of the 650-case suite: F5, F6-G1 and F6-G2 raised none end to end, and F4 was not run on the suite. F5’s latency is over the 430 development documents, the only ones it proposed on; F6-G2’s is the serial sum of its calls. G4-adv and G4-v2 are new criteria beside G4, added before their runs.
Gate
Pass condition
Configuration
Value
Verdict
G1
test F1
≥
\geq
legacy rule (shipped)
not met

licensed rule
not met

F4-G2 (grouped split)
not met

F5 (development F1 0.6588)
not scored
not met

F6-G1 (grouped split)
met by F6-G1

F6-G2 (grouped split)
not met
G2
test precision
≥
\geq
legacy rule (shipped)
not met

licensed rule
not met

F4-G2 (grouped split)
not met

F6-G1 (grouped split)
not met

F6-G2 (grouped split)
not met
G3
p95 per document
<
<
500 ms
legacy rule (verify_doc)
11.66 ms
met

F4, model call included
17.8 s
not met

F5, both model calls
25.34 s
not met

F6-G1, model call included
26.53 s
not met

F6-G2, all calls
176.68 s
not met
G4
degradation
<
<
5 points
suite, verdicts partly hand-set
not met

F5 on the suite end to end
−
not claimed

F6-G1 on the suite end to end
−
not claimed

F6-G2 on the suite end to end
−
not claimed
G4-adv
F1 drop
<
<
5 points, edits
F6-G1
met by F6-G1
G4-v2
theorems, suite drop
<
<
5 points
specification gate
met
6 A gate that provably meets the condition
Theorem 7 leaves one way to make a gate adversarially safe, which is a verifier with no false accept at any history the gate can reach. Sections 4 and 5 showed that Tardygrada’s text verifier is not one, and that neither a wider grammar nor a stronger proposer of certificates makes it one. The second version of the gate, which we call the specification gate, changes what is verified. It judges structured claims against a finite specification, and its verifier is a program defined in Rocq and proved there to decide that specification, so the hypothesis of Theorem 5 is proved once instead of being estimated on a benchmark. The price is a narrower claim: the gate says that a set of structured claims satisfies the specification that was loaded, and it says nothing about whether a text is true or grounded.
6.1 Claims, specifications and the checker
A claim is an atom
s
p
o
(s,p,o)
of a subject, a predicate and an object, each an interned natural number. For a typing atom the object is a class. A specification
S
S
is finite data with eight fields: unordered pairs of classes that cannot share an instance, functional predicates, the identifier of the typing predicate, unsatisfiable classes, two lists that name further classes and predicates without constraining them, and the domain and range entries
p
D
(p,D)
and
p
R
(p,R)
of predicates.
Domain and range are read as implied typing, as an OWL reasoner reads them. An atom
s
p
o
(s,p,o)
with
p
D
(p,D)
among the domain entries implies the typing atom
s
𝑡𝑦𝑝𝑒
D
(s,\mathit{type},D)
, and with
p
R
(p,R)
among the range entries it implies
o
𝑡𝑦𝑝𝑒
R
(o,\mathit{type},R)
. The saturation
sat
S

h
\mathrm{sat}_{S}(h)
of a history
h
h
is
h
h
followed by every atom that an atom of
h
h
implies.
Definition 11 (Satisfies).
A history
h
h
satisfies
S
S
, written
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S

h
\mathsf{Satisfies}_{S}(h)
, when three rules hold in
sat
S

h
\mathrm{sat}_{S}(h)
. (i) No subject has two typing atoms whose classes are an incompatible pair of
S
S
, in either order. (ii) No subject is typed with an unsatisfiable class. (iii) For every functional predicate, any two atoms with the same subject and that predicate have the same object.
We also call such a history conformant. In rule (i) the two atoms may be one and the same, so a pair
c
c
(c,c)
forbids typing anything with
c
c
, which is how the compiled tables of Section 5 write an unsatisfiable class. The checker
𝖼𝗁𝖾𝖼𝗄
⁡
S
h
\mathsf{check}(S,h)
saturates
h
h
and then tests each atom alone and against every later atom, by structural recursion over lists.
Theorem 12 (check_correct).
For every specification
S
S
and every history
h
h
𝖼𝗁𝖾𝖼𝗄
⁡
S
h
=
𝑡𝑟𝑢𝑒
\mathsf{check}(S,h)=\mathit{true}
if and only if
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S

h
\mathsf{Satisfies}_{S}(h)
The checker therefore has no false accept and no false reject. What the saturation holds is fixed by a separate theorem (saturate_spec): an atom is in
sat
S

h
\mathrm{sat}_{S}(h)
exactly when it is in
h
h
or some atom of
h
h
implies it.
Implied typing, not a closed-world test.
A closed-world reading would refuse
s
p
o
(s,p,o)
unless
s
s
were already typed
D
D
. We do not use it. In OWL a domain axiom is something a reasoner concludes from, so a closed-world gate would refuse histories that the ontology its tables came from accepts. Under implied typing every sub-history of a conformant history is conformant (Satisfies_incl), so a violation can never be repaired by a later atom and the order in which an agent states its claims does not matter. A closed-world test would accept
s
p
o
(s,p,o)
after
s
𝑡𝑦𝑝𝑒
D
(s,\mathit{type},D)
and refuse it before. The rule has force only where two pieces of typing meet: with classes 1 and 2 incompatible and predicate 6 of domain 1 and range 2, the atom
alone is conformant, while
together with
is not, because 7 is then a 1 and a 2.
Well-formed specifications.
Implied atoms are typing atoms, so one round of implication is the whole closure exactly when the typing predicate has no domain or range entry. We call such a specification well formed (wf_spec). For it,
sat
S

h
\mathrm{sat}_{S}(h)
is the least closed history containing
h
h
, and
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S

h
\mathsf{Satisfies}_{S}(h)
holds exactly when
h
h
extends to a closed history that obeys the three rules (Satisfies_iff_closed_model). Without well-formedness
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S
\mathsf{Satisfies}_{S}
means one round of implication, and a theorem exhibits a specification on which it accepts a history that has no closed conformant extension (wf_needed). A refusal is right in either case (Satisfies_of_closed_model). The reference and the C runtime refuse to load a specification that is not well formed, and the reference makes that decision with the extracted, proved test wf_specb.
Conservative extension.
A specification with no domain and no range entry means exactly what it meant before these fields existed. The definitions from before are kept under _core names, and conservative_extension proves that for every such
S
S
the two versions agree on
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S
\mathsf{Satisfies}_{S}
, on the checker, on the vocabulary, on the verdict and on the incremental verdict.
6.2 Three verdicts and session safety
An atom is in the vocabulary of
S
S
when its predicate is the typing predicate, a functional or named predicate, or a predicate with a domain or range entry, and, if it is a typing atom, its class is named, unsatisfiable, a member of an incompatible pair or the class of a domain or range entry. Implied atoms never leave the vocabulary (implied_in_vocab). For a candidate output
o
o
at history
h
h
the verdict is

𝗏𝖾𝗋𝖽𝗂𝖼𝗍
S

h
o
=
{
Unknown
if some atom of
o
is outside the vocabulary of
S
Verified
otherwise, if

𝖼𝗁𝖾𝖼𝗄

S
o
+
⁣
+
h
=
𝑡𝑟𝑢𝑒
Refuted
otherwise.
\mathsf{verdict}_{S}(h,o)=\begin{cases}\mbox{{Unknown}}&\text{if some atom of $o$ is outside the vocabulary of $S$,}\\ \mbox{{Verified}}&\text{otherwise, if }\mathsf{check}(S,o\mathbin{+\!\!+}h)=\mathit{true},\\ \mbox{{Refuted}}&\text{otherwise.}\end{cases}

Each verdict has an exact reading, proved as an equivalence. Verified means that
o
o
is in the vocabulary and
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S

o
+
⁣
+
h
\mathsf{Satisfies}_{S}(o\mathbin{+\!\!+}h)
holds, and Refuted means that
o
o
is in the vocabulary and it does not. Unknown means that the specification has nothing to say about the output, and it is not a weak pass. The gate passes an output on Verified only.
Theorem 13 (session safety, v2_session_safe).
For every specification
S
S
, every generator
𝑔𝑒𝑛
\mathit{gen}
, every start turn
t
t
, every number of turns
n
n
and every
h
h_{0}
with
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S

h
\mathsf{Satisfies}_{S}(h_{0})
, the session gated by
𝗏𝖾𝗋𝖽𝗂𝖼𝗍
S
\mathsf{verdict}_{S}
satisfies the specification:
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S

session
⁡
𝑔𝑒𝑛
t
n
h
\mathsf{Satisfies}_{S}(\mathrm{session}(\mathit{gen},t,n,h_{0}))
This is Theorem 5 with
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S
\mathsf{Satisfies}_{S}
as
𝖢𝗈𝗇𝗌𝗂𝗌𝗍𝖾𝗇𝗍
\mathsf{Consistent}
and the gate above as
𝗏𝖾𝗋𝗂𝖿𝗒
\mathsf{verify}
, and with verify_sound proved from Theorem 12 instead of assumed. The statement has one premise, about the starting history, and none about the verifier or about well-formedness. The generator may adapt to the gate or have been trained against it. Through Theorem 7 the gate is adversarially safe at every conformant
h
h_{0}
(v2_adversarially_safe), because it has no false accept at any history, reachable or not.
What the gate emits for a proposal is the proposal or nothing. If it emits anything, the verdict was Verified (v2_emits_only_verified), so an output judged Unknown or Refuted is never emitted. Inside the vocabulary the gate also has no false reject (v2_gate_complete). Write
S
≤
S
′
S\leq S^{\prime}
when the two specifications have the same typing predicate and each of the other seven fields of
S
S
is included in that of
S
′
S^{\prime}
. An output that is Refuted under
S
S
is Refuted under
S
′
S^{\prime}
(verdict_mono_refuted), so tightening a specification never invalidates an earlier refusal. Re-checking the whole history at every turn is quadratic in its length, and a running session instead calls check_inc, which tests the new atoms and the atoms they imply against each other and against the saturated history. It equals the full check whenever the history is conformant (check_inc_correct), and Theorem 13 holds for the gate that uses it (v2_session_safe_inc).
6.3 Lazy, scoped compilation
The class tables are compiled offline with one reasoner question per pair of classes (Section 5). That does not scale. The merged release of the Human Disease Ontology [28] (DOID, version 2026-09-30) has 19,724 named classes and therefore 194,508,226 pairs. A seeded sample of 20,000 pairs took 0.1112 ms per pair on average in a warm HermiT, so the full compile would take about 6.0 hours of reasoner time on one thread for each release of the ontology. The specification gate does not need the full table. It needs the part of the specification that the claims of a session touch, and a theorem says when that part gives the same answers.
For a set
U
U
of classes and a set
P
P
of predicates,
S
|
U
P
S|_{U,P}
keeps the incompatible pairs with both classes in
U
U
, the unsatisfiable classes in
U
U
, and the functional predicates and the domain and range entries whose predicate is in
P
P
. A scope
U
P
(U,P)
covers
h
h
when
U
U
holds every class and
P
P
every predicate of the vocabulary that occurs in
sat
S

h
\mathrm{sat}_{S}(h)
Theorem 14 (locality, locality, lazy_session_eq).
If
U
P
(U,P)
covers
h
h
, then
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S
|
U
P

h
\mathsf{Satisfies}_{S|_{U,P}}(h)
holds exactly when
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S

h
\mathsf{Satisfies}_{S}(h)
does. Consequently, a session that before each decision grows its scope by the classes and predicates of the saturated proposal and history, and then decides with
S
S
restricted to that scope, makes the same decisions turn by turn as the session gated by the full
S
S
, for every generator and every starting scope, including the empty one.
The session statement has no hypothesis at all. Two further results bound what a fixed scope can do. If the scope also contains the typing predicate and the domain and range classes of its predicates, the restricted verdict equals the full verdict except that it is Unknown on an output that leaves the scope (verdict_restrict_exact), so a restricted gate never passes what the full gate would refuse (restrict_gate_sound). A computed example shows that the covering hypothesis on the history cannot be dropped: a scope that leaves out a class of the history turns a Refuted into a Verified.
The lazy compiler, tools/v2/lazy_compile.py, closes a requested scope under the domain and range classes of its predicates, asks a warm HermiT only the questions the scope needs, and keeps every answer in a cache keyed by the sha256 of the ontology file. On pizza the full scope reproduced the shipped tables line for line (3,946 rows of the class table and 18 property entries), and 200 seeded sub-scopes matched the restriction of the full specification as files and as specifications, with 0 mismatches. Of 4,000 generated claims, the 3,000 inside their scope got the verdict of the full specification, and the 1,000 that each had one atom outside the scope were Unknown under the lazy bundle, against 611 Refuted and 389 Verified under the full one.
On DOID, a scope of 500 random disease classes and every class above them held 1,114 classes and needed 619,941 pairs, 0.32% of the full table, compiled in 107 s from a cache shared with two smaller scopes. An independent oracle that reads no compiled table (a fresh HermiT asked whether each individual of a claim, with its stated classes and the existential implied by each of its property atoms, is satisfiable) agreed with the C runtime on all 3,000 claims of the three scopes, 311 Refuted and 2,689 Verified. A session that started from an empty scope and grew it claim by claim over the same 1,000 claims reached 758 classes, asked 286,903 pairs, and gave the verdict of the 500-class bundle on every claim. DOID entails no named domain, range or functional characteristic for any of its 46 object properties, so these runs test the class table at scale and the property path only on pizza.
6.4 Invariance under meaning-preserving rewrites
The project’s fourth success criterion asks for less than five percentage points of degradation under adversarial inputs designed to evade individual layers. For the specification gate a dated amendment, written before any run it governs, split this into a theorem class and a frozen suite (G4-v2, a new criterion beside G4, which it does not replace). The theorems are in Invariance.v. The verdict reads the output and the history as sets, so permuting or repeating atoms changes nothing (verdict_same_set). Renaming individuals by a map that fixes the specification’s classes and is injective on the identifiers in play changes nothing either (verdict_rename). An output cut across two turns is emitted whole exactly when it is Verified in one turn (split_whole_iff), and when it is Refuted, the first half gets through exactly when it is conformant with the history and the second half is then refused (split_refuted_first). Equal sets and admissible renamings generate an equivalence on pairs of history and output.
Theorem 15 (degradation_zero).
If two suites of cases have the same expected verdicts and their inputs are related case by case by that equivalence, they have the same size and the same number of correct verdicts.
Degradation under permutation, repetition and renaming is therefore zero by proof, and the split theorems say exactly what happens to an output cut across turns. The hypotheses are needed, and computed examples in the proof file show it: a renaming that merges two individuals turns a Verified into a Refuted, and swapping the halves of a split Refuted output swaps which half gets through.
The held-out suite (G4-v2).
The theorems are about identifiers and say nothing about the strings a client sends. The second half of G4-v2 is a suite of the attacks the theorems do not cover: synonyms, near-miss class labels and predicates, typing atoms replaced by property atoms whose domain or range implies the type, clashes split across turns, and claims interleaved with filler. Its generator script was hashed into the project’s record before its single run, with seed 20261013 where every earlier run used 20261012. The cases go end to end through the MCP interface of Section 6.7 to two daemons, one with the pizza bundle and one with a DOID scope of 150 disease classes and their ancestors (457 classes, 3,030 incompatible pairs). Expected verdicts come from a fresh HermiT per ontology that reads no compiled table. A respelt or synonymous term counts as correctly Unknown only when the documented name rule of the interface puts it outside the vocabulary: ASCII case and separators are unified, and plurals, typos, homoglyphs and synonyms are not.
On 2,400 clean and 2,400 adversarial cases (9,483 turns), the gate’s verdict equalled the expected verdict on every turn of every case, 100.0% on both halves, a difference of 0.0 percentage points against a threshold of 5. Of the 898 respelt cases whose clean twin ends Refuted, the gate answered 764 Unknown and 134 Refuted, and Verified on none, so no respelling carried a clash through. No respelling or synonym resolved to a class other than the intended one. In 248 of the 277 cases that split a clashing pair across two turns, one turn was Verified and emitted and a later one Refuted and refused, the pattern of split_refuted_first. The scoring can fail: a constant answer scores at most 593 of 2,400 clean cases and 241 of 2,400 adversarial ones. The oracle checks the gate’s own reading of the ontology (one individual at a time, unique names, no inverse functionality), so G4-v2 is met for the specification gate on these two bundles relative to that oracle. It says nothing about free text, and G4 itself stays not met on its hand-set suite (Section 5.10).
6.5 What the guarantee is relative to
Relative to the specification.
Theorem 13 is about
S
S
as loaded, and nothing here checks whether
S
S
says what the domain needs. If
S
S
is wrong, the gate emits claims that satisfy a wrong specification.
𝖲𝖺𝗍𝗂𝗌𝖿𝗂𝖾𝗌
S
\mathsf{Satisfies}_{S}
is three rules over one round of implied typing, far short of OWL entailment. A history can satisfy
S
S
and still be inconsistent with the source ontology through a cardinality restriction, a property chain, inverse functionality, or three classes that are jointly unsatisfiable while each pair is satisfiable. Rule (iii) treats two object identifiers as two things, which OWL does not assume.
Relative to the compiled entries.
The class pairs and unsatisfiable classes of the pizza specification come from the HermiT compile of Section 5, and a parity test replays all 4,950 recorded HermiT answers (99 single-class and 4,851 pair questions) through the C runtime, which agrees on every one. The functional, domain and range entries are compiled from HermiT entailments as well: for each object property, the entailed functional characteristic and the most specific entailed domain and range classes, which brings in what the property inherits from its super-properties and its inverse (18 entries for the 8 object properties of pizza). A parity tool asks a fresh HermiT every question again by two routes, which agree, and compares the answers with what the runtime’s loader reads from three bundles: 0 mismatches over 9,552 questions, and each of 4 planted edits to a bundle is reported. Both sides of these tests are HermiT.
Refutations certified in Lean.
To take HermiT out of the trusted base for Refuted, every entry that can refute was given a certificate checked in Lean 4 [7]. A script translates pizza.owl into the axiom language of a vendored tableau checker, and a proof search writes, for an entry, a closed tableau that refutes the existence of an instance of the concept the entry declares empty (for a pair
A
B
(A,B)
, an instance of
A
⊓
B
A\sqcap B
). A second route replays a Vampire [16] resolution refutation step by step into a resolution checker, so the search tools are untrusted finders. All 3,963 such entries of the pizza bundle (3,944 pairs, 2 unsatisfiable classes, 4 functional, 6 domain and 7 range entries) are certified: 3,957 tableau certificates and 3,113 resolution certificates were accepted and none was rejected. A batch checker also checks that every axiom a tableau cites belongs to the whole translated ontology, so that acceptance proves in Lean that the whole translation together with the entry’s goal has no model. This inclusion check is what stops a certificate from bringing its own axioms: a forged axiom file that the vendored checker accepts on its own is rejected by it. On the 809 questions HermiT answered satisfiable, neither route produced a certificate.
The resulting trust statement is asymmetric. Take a Refuted verdict whose reason names only certified entries. That its claims, read as OWL assertions, are inconsistent with pizza.owl under the OWL 2 Direct Semantics rests on seven things: the Lean kernel (4.33.1) with the axioms propext, Classical.choice and Quot.sound; the vendored definitions of the description-logic and first-order semantics, read by a person as intended; the parsers that turn the files into the lists the theorems are about; the translation from OWL being a weakening of the ontology, with, for the resolution route, its clause forms and a string inclusion check, all tested and not proved; the five goal axioms meaning the five kinds of entry; the elementary step from the entries to the claims the reason lists, which an unproved search finds; and the local name of each predicate standing for the IRI the translation used. It does not rest on HermiT, on Vampire or on the proof search. A functional clash is certified only up to the gate’s unique-name reading. A Verified verdict gains nothing from the certificates. Beyond the theorems and the runtime, it rests on the tables being complete, that is, on HermiT having listed every entailed pair, unsatisfiable class and property entry, and a certificate shows that an entry is entailed, never that an absent entry is not. Appendix B gives the routes and the tampering tests.
Relative to the atoms.
The gate has no function that takes text, so free text is never Verified. That the atoms are a faithful reading of what an agent said is an interface contract, and no theorem here covers it. A deployment that extracts atoms from prose puts the extractor into the trusted base and brings back the failure of Sections 4 and 5, in which a sentence with no extracted triple passes unseen. Section 5.7 measures this on short answers checked against Wikidata, where every false Verified that was not a gold-label error came from the step that produced the atoms, and Section 5.8 on a legal-entity register, where the one held-out false Verified that was wrong in the world came from the deterministic comparison of a name with the register’s, also outside the gate.
The trusted computing base.
For the theorems it is the Rocq kernel and a person’s reading of the statements. The extracted reference of Section 6.7 adds Rocq’s extraction mechanism, the mapping of natural numbers to machine integers, the OCaml compiler and runtime, and a 320-line hand-written driver that parses the input files. For the C runtime it is the C compiler, with a differential test standing in for a proof. A deployment adds the pipeline that produces the specification, the interning of names to identifiers, and, for Verified, HermiT.
6.6 Pinning the statements
The four proof files have 3,395 lines and contain no axiom, parameter or admitted lemma. Running make -C proofs/v2 check fails unless Print Assumptions reports “Closed under the global context” for each of 108 listed theorems, the printed statements of 61 theorems and the printed definitions of 44 names (among them Satisfies, saturate, wf_spec, verdict, gate, restrict and Covers) match a recorded file byte for byte, and computed examples show that the checker gives both answers, that all three verdicts occur and that dropping a hypothesis of the locality or invariance theorems changes a verdict. The second test exists because Print Assumptions cannot see a hypothesis: when a Rocq section closes, its hypotheses become ordinary premises, and Theorem 5 is closed under the global context while being conditional on verify_sound. Appendix A shows both tests failing when they should. A person still has to read the recorded statements, which is where Pollack’s account of believing a machine-checked proof begins [25], and the independent checker rocqchk reports no axioms in the compiled files.
6.7 From the proof to the running code
The theorems are about Rocq definitions, and two programs run them. The reference is check, verdict, the incremental verdict and wf_specb extracted from Rocq to OCaml [17], with natural numbers mapped to OCaml integers. The checker only compares identifiers for equality, so the mapping cannot overflow, and a second build that keeps unary numbers cross-checks it wherever identifiers stay below 1,024. The C runtime implements the same functions in C11 over sorted arrays with binary search and walks implied atoms in place instead of building the saturation. Checking allocates nothing, and the gate fails closed: it returns false on Refuted, on Unknown and on every error.
The C runtime is not proved. It is tested against the reference by random differential testing, the method Yang and colleagues applied to C compilers [32]. A script generates cases from a fixed seed and requires the reference, the C runtime and an independent Python reading of Definition 11, which collects the stated and implied classes of each individual instead of saturating a list, to print the same verdict, incremental verdict and intermediate results, with the unary reference joining wherever identifiers allow. In the run for this paper they agreed on all 162,000 cases: 120,000 over random specifications, 40,000 built around 30 named shapes of domain and range clashes and their repaired forms, and 2,000 over the compiled pizza specification. In 18,157 cases the violation exists only because of a domain or range entry, and in 14,332 the incremental verdict differed from the full one, so the cases separate the functions that matter. In the manner of mutation testing [14], a second script seeds 47 separate bugs into scratch copies of the C source, 29 of them in the domain and range code, and the differential test detected all 47. This is evidence short of a proof, because a defect that shows only on inputs the generator never produces would survive it. In CompCert, a compiler with a machine-checked proof, Yang and colleagues found wrong-code bugs in the unverified front end, while the middle-end bugs they found in every other compiler were absent [32]. The C runtime is our unverified part.
The interface.
Agents reach the gate through four MCP tools served by the runtime’s daemon: open a session, propose claims, check claims without a session, and close. A claim is three strings. Predicates are matched exactly, individuals byte for byte, and a class by its IRI or by a label normalised as the compiled tables are (ASCII case folded, spaces, tabs, underscores and hyphens removed), with a label that two classes share naming neither. A refused proposal returns the atoms that break a rule and, for each, whether its class was stated or implied by a domain or range entry. That reason is found after the verdict by a search outside the proofs and cannot change the verdict. An optional text is scored for lexical overlap with the claims and labelled as advisory, outside the guarantee. Sent through the MCP bridge, 6,400 generated cases got the verdict of the extracted reference, a 66,000-request fuzz run of the JSON entry points under AddressSanitizer and UndefinedBehaviorSanitizer gave no report, and 36 bugs seeded into this layer were all detected. A round trip of one three-claim proposal took about 100 µs at p50 on a shared machine, against 0.2 to 2.5 µs for the check itself. Appendix C gives the in-process latency.
7 Related work
Shielding and certified execution.
Shielding [1] synthesises a reactive shield from a temporal-logic safety specification and places it beside a reinforcement-learning agent, where it either restricts the agent’s choices before it acts or corrects unsafe actions after they are chosen. Theorem 2 has the same shape, with the certifier as the shield and the fallback as the corrected action. The difference is where (A1) comes from. A synthesised shield satisfies it by construction, relative to the model it was synthesised from. A verification gate for language-model output has a verifier whose soundness is an empirical property, and Theorem 7 says exactly how much that costs.
Proof-carrying code and guaranteed-safe AI.
Proof-carrying code [24] lets an untrusted producer ship a proof with its code, which a small trusted checker validates before execution. Finding the proof is the producer’s problem, and checking it is cheap. This is the asymmetry behind the certificate route of Section 3.3. The guaranteed-safe AI framework [6] builds safety guarantees from three components: a world model, a safety specification, and a verifier that produces a proof that the AI system satisfies the specification relative to the world model. Proposer independence is a small machine-checked instance of that idea. Theorem 7 adds a constraint to it: against an adaptive system the verifier has to be sound on every reachable state, and an estimate of its error rate does not supply that. The gate of Section 6 has a proved verifier and a small specification and no world model, which is why its guarantee stops at consistency.
Runtime monitoring.
Bocchi and colleagues give a theory of decentralised run-time enforcement for components that communicate in multiparty sessions, in which monitors check each component’s communication against its session type [4]. They prove local and global safety, transparency and session fidelity for the monitored network. Tardygrada’s Layer 5 follows this design. Such monitors are sound relative to the protocol, which is the property Section 3 asks of a verifier. They also show the limit we discuss under consistency and truth: the monitor checks conformance to the protocol, not whether the protocol is the right one.
Hallucination detection and its benchmarks.
SelfCheckGPT [21] flags statements on which several samples from the same model disagree, and FActScore [22] splits long-form output into atomic facts and checks each against a knowledge source. Both measure something other than truth: sample agreement in the first case, and in the second, support from a source, computed on the units an extraction step produces. The extraction floor of Section 4 applies to any detector of the second kind. If the decomposition into atomic facts misses the content that is wrong, no later check can recover it. ContraDoc [18] provides documents with inserted self-contradictions and records the inserted sentence, which is what makes the evidence-anchored measurement possible. HaluBench was released with the Lynx hallucination evaluation model [26] and pools several question-answering sources, one of which is HaluEval [19]. Our per-source results show how much a pooled score on such a mixture can depend on one source. Two follow-ups report ContraDoc numbers. Tan et al. [29] add evidence-precision metrics and a redact-and-retry loop, and find that self-consistency voting and a second reviewing pass are what move the document-level scores, the second raising GPT-4o’s precision at a cost in recall. Chen et al. [5] train small models with a reward for citing more of the document, after finding that runs which never read the contradicting sentence answer no. F6-G2 combines the first two levers with verifiers that read the whole document and can veto a pair only by quoting it, and on our test split it bought no precision.
Correlated failure and calibrated risk.
Knight and Leveson found that independently developed versions of the same program failed on the same inputs far more often than an independence model predicts [15]. Verification layers that read one shared decomposition inherit the same problem, as the Layer 7 result in Section 5 shows. Learn then Test [3] and conformal risk control [2] give finite-sample, distribution-free control of a risk such as the false-accept rate, under exchangeability between calibration data and deployment. They are the right tools for the statistical regime of Section 3.3, and Theorem 7 marks where that regime ends: once the generator adapts to the verifier, exchangeability no longer holds. Gao and colleagues measured how optimising a policy against a learned reward model improves the proxy while the true objective eventually declines [8], which is the empirical counterpart of our search argument.
Proved checkers and unproved runtimes.
Section 6.7 combines three established techniques: program extraction from a proof assistant [17], random differential testing, with which Yang and colleagues reported more than 325 previously unknown compiler bugs [32], and mutation testing [14], which we use only to show that the differential test can fail. Pollack’s essay [25] is the background for Section 6.6: a checked proof establishes a derivation, and a person still has to understand the statement that was derived. The certificates of Section 6.5 follow the proof-carrying pattern at the level of the specification: an untrusted search, a small tableau prover or the Vampire theorem prover [16], finds a refutation, and a checker whose soundness theorem is proved in Lean 4 [7] accepts or rejects it.
Reasoning infrastructure.
The compiled Layer 3 and the lazy compiler use the HermiT reasoner [10] offline, on the pizza tutorial ontology [13] and on the Human Disease Ontology [28]. The certificate route of Section 3.3 targets the OWL 2 RL profile [23], whose rule-based semantics suits small certificate checkers. The proofs are written in the Rocq Prover [30].
8 Limitations
The specification gate is narrow, and consistency is not truth.
Section 6.5 lists what the guarantee of Section 6 is relative to. Beyond that list, the specification language has no cardinalities, property chains, sub-properties, inverses or transitivity. The compiler folds what these imply for domain, range and functionality into each property’s own entries and drops the rest, so the inverse functionality of a property is enforced only on claims written with its inverse. The rules are pairwise, and no jointly unsatisfiable triple of pairwise compatible classes occurred in the DOID oracle runs or the G4-v2 suite, which says something about those ontologies and nothing about the gate. If the specification is wrong, a sound gate faithfully emits consistent falsehoods, the gap the first author found in assurance composition for verifiable credentials, where a policy provably sound relative to its ontology re-admits laundered decisions once the ontology’s mapping is wrong [27]. For the text pipeline of Section 5 nothing is proved, and the measurements show that its verifier is not sound. The model leaves out time, cost and partial outputs, and its generators are deterministic functions of the turn and the history, so a randomised generator is covered run by run.
Verified still trusts the reasoner, and the translation is tested.
The Lean certificates move Refuted verdicts off HermiT and leave Verified verdicts on it: certifying that an absent entry is not entailed would need a checked model of the ontology for each of the 809 satisfiable questions, and the parity tests that support completeness put HermiT on both sides. The DOID tables have no certificates. A certified refutation is a theorem about the translated ontology, and that the translation weakens pizza.owl is argued per rewrite and tested by the negative control, not proved, and depends on an RDF/XML parser. For the resolution route the inclusion of each clause in the translated fragment is checked by string comparison outside Lean. An ontology whose clashes need inverse, transitive or symmetric properties, nominals or datatypes will get fewer certificates.
The C runtime is tested, not proved.
The program that runs in the product is C, and its agreement with the extracted reference rests on 162,000 generated cases and 47 seeded bugs. The MCP layer in front of it rests on 6,400 end-to-end cases, a fuzz run and 36 seeded bugs, and the search that explains a Refuted verdict is not proved either, although it cannot change the verdict. Identifiers are 32-bit, sessions are not persisted, and concurrent writers to one session are not handled. Latency was measured on one shared machine, and no deployment of the gate behind an agent was measured.
Label ambiguity.
The name rule of the interface is exact on what it does, and it cannot know what a client meant. Dropping the last word of a class label gives exactly the label of another class for 7 of the 99 pizza labels (PizzaTopping and PizzaBase give Pizza, for example) and for 19 of the 450 labelled classes of the DOID scope, each a numbered subtype going to its parent, such as “Alzheimer’s disease 15”. A client that writes such a truncation gets the other class, and the gate decides about that class. The G4-v2 suite drew 15 pizza and 25 DOID truncations and none fell on these labels, so its 100% does not cover this hazard, which was found after the run.
The domain ontologies are small or partial.
Compiled Layer 3, the property entries, the Lean certificates and most tests of the gate use the 99-class pizza ontology. The Disease Ontology exercises the class tables at scale but entails no domain, range or functional entry. The claims come from templates and generators, not from language-model prose or a production domain, and the gold labels come from HermiT, so parity and oracle agreement show that the runtime reproduces HermiT, not that HermiT is right.
ContraDoc splits.
The original per-document split leaks. ContraDoc identifiers have the form source_variant, variants share sentences, and 100 sources (323 of the 891 documents) have variants on both sides of the per-document split. A dated amendment to the project’s test protocol moved all later scoring to a split grouped by source, and a second amendment fixed the grouping key for identifiers of the form type_train_n, which are separate documents. The principal investigator’s confirmation of that key is still not recorded. The grouped test split has been scored four times, each scoring logged: F4-G2, an unplanned run of F4’s proposals at the checker’s defaults, F6-G1 and F6-G2. Its documents were scored a fifth time in edited form for G4-adv. F6 was chosen after F5’s development results, the literature review and F4’s test ablation, so its test score is one held-out estimate and not an independent confirmation, and its precision interval contains 0.90. The test rows in Table 4 use the per-document split.
Development-only measurements.
The extraction floor, the local certificate experiment, the Layer 6 and 7 ablation and the HaluBench threshold sweep use development data only. The certificate experiments used two proposing models, five prompts in all and one set of checks, and the model-only rows are ablations measured on one sample each. The floor is a property of an extractor at one revision. It was re-run for this draft with the decomposer at the project’s base commit and reproduced exactly, and it was unchanged after the grammar change of Section 5.6, but any other extractor has to be measured again. HaluBench is reported but was not one of the project’s gates, and it is licensed for non-commercial use, so only aggregate numbers are released. The knowledge-graph experiments K, K2 and K3 stopped on development data under the rules of their protocols, and their test splits were never scored. K3’s precision of 0.9565 rests on 23 Verified answers and one prompt. PopQA’s gold and the facts the pipeline checks both come from Wikidata, so that precision measures whether the pipeline certifies what Wikidata does not support, not whether an answer is true.
The configuration that meets G1.
F6-G1 and G4-adv are met by a configuration in which Claude decides what contradicts what and deterministic checks confirm only grounding and subjects, so neither result says anything about a sound verifier. They rest on one proposing model, one prompt and one sample of its outputs per scoring, on a model release that may change, and on Claude’s own judgement in the G4-adv diagnostic. The edits of G4-adv were generated partly by a local model under guards that check numbers, negations and sentence counts, not meaning, and the protocol’s assumption that an edited document keeps its label is weak for hedges, which cover 181 of the 461 documents. The finding that about half of the development false positives are real contradictions comes from one reader’s classification of 26 documents and was not repeated on test, where no false positive was read.
The register experiments.
K4 and K5 are the only knowledge-graph experiments scored on held-out data, and their scope is narrower than their numbers. Gold and facts come from the same frozen GLEIF snapshot, so a Verified answer is one the register supports, and an error in the register would be verified with it. The five relations are single-valued fields, the sample is a seeded cluster sample of 1,200 entities per experiment, not a uniform draw from the register, and one answering model, one proposer and one prompt were used. The gold is a string rule with known misses in both directions: it cannot read exonyms, other scripts or other spellings of a legal form, and its token test accepts some wrong parents whose names contain the right one. The diagnostic gold that removes most of the first kind shares the fixes’ tables and decides nothing. K5’s legal-form fix conflates forms of one name, such as the Icelandic ehf and hf, and accepting registered previous names verifies a superseded one. The comparison between K4 and K5 mixes the fixes with a change of sample. Name-only linking depends on the behaviour of GLEIF’s public search, including its reading of commas, and the confidence bounds of Section 5.8 treat clustered answers as independent.
9 Conclusion
The three results are one argument. A gate is safe against every generator exactly when its verifier never accepts falsely at a history it can reach, so a benchmark score is the wrong kind of evidence for the claim a gate is usually asked to support. A verifier that reads prose inherits its extractor’s blind spots. On ContraDoc a hand-written grammar and a local language model both left about half of the inserted contradictions out of reach before any rule was applied, and a frontier model that reached further found contradictions that no deterministic check could license, while its own unchecked verdict is exactly the estimated verifier the characterisation rules out. Letting the model judge the contradiction and checking only that its claims are written where it says gave the best ContraDoc F1 we know of, 0.7982 on held-out documents, which held under matched edits, and it is still that estimated verifier, below the precision target and up against label noise in the benchmark. Checking short answers against Wikidata showed the same thing from the other side. Every false Verified that was not a gold-label error came from letting the proposer decide what the text asserts or which entity a name means, and once deterministic checks took those decisions over, development precision reached 0.9565 at a coverage that ambiguous names hold below 0.06. On a register whose entities carry identifiers and whose relations are functional, the same design held on held-out answers. Verified answers had precision between 0.9735 and 1.0000 at coverage between 0.8450 and 0.9225, against 0.9172 to 0.9484 at coverage of at most 0.6775 for the frontier model judging alone, and the one held-out verification that was wrong in the world came from a deterministic comparison that strips legal forms, again before the gate. The gate that does meet the condition gets there by giving up prose. It accepts structured claims, checks them against finite data with a program proved correct in Rocq, abstains on everything the specification does not name, compiles only the part of a large ontology that a session touches, and can show a Lean-checked reason for each refusal.
What remains open is specific. A Verified verdict still trusts the reasoner to have listed every entailed entry, and closing that needs checked models, not refutations. The runtime needs a proof in place of the differential test, either by running the extracted code or by verifying the C. The OWL translation behind the certificates needs a proof that it weakens the ontology. The measurements need a production ontology with property axioms and an agent that emits atoms directly. The register experiments show that identifiers lift coverage while precision holds, against the register and on five single-valued relations. They still need a gold independent of the register, so that a verified answer can be compared with the world and not only with the record, relations with several values, more than one answering model, and an agent whose own output, not a one-sentence answer, is checked.
Artifact statement
The proofs, code and project notes are in the project’s Tardygrada repository, which is available from the authors on request. The Rocq proofs build with the Rocq Prover 9.2 and the Lean checkers with Lean 4.33.1. Each set of proofs has a make or lake target that fails unless its claims hold, and for each we checked that it can fail.
proofs/ holds HorizonSoundness.v, GateSoundness.v, GateCharacterisation.v and ExtractionFloor.v, which cover Sections 2, 3 and 4. make -C proofs fails unless 13 theorems are closed under the global context, meaning that they use no axiom and no admitted lemma: horizon_soundness, horizon_soundness_adaptive, proposer_independence, compose_sound, a1_is_necessary, gate_session_soundness, gate_model_independence, gate_characterisation, necessity, sufficiency, one_turn_exploit, count_flag_le_count_pre, and bft_safety, a safety lemma for the runtime’s replicated storage of immutable values that this paper does not discuss. It also fails unless the 3 real-number theorems f1_le_ceiling, f1_ceiling_monotone and f1_bounded_by_recall_ceiling use only ClassicalDedekindReals.sig_forall_dec and FunctionalExtensionality.functional_extensionality_dep.
proofs/v2/ holds Spec.v, Gate.v, Locality.v and Invariance.v, which cover Section 6. make -C proofs/v2 check fails unless 108 theorems are closed under the global context and the 61 pinned statements and 44 pinned definitions match statements.expected (Section 6.6 and Appendix A). make -C proofs/v2 chk re-checks the compiled files with rocqchk, and make -C proofs/v2 extract writes the OCaml reference.
proofs/lean/ holds the open-ontologies checkers, vendored unchanged from commit ce9415e under the MIT licence (oocert), and the package that adds the inclusion check and the functionality lemma (tardycert). lake build in each builds the checkers, and in tardycert it also fails if the pinned axiom list of any of the five theorems used changes. tools/lean/certify_bundle.py writes and checks the certificates, with options for the tampering tests and the negative control, and needs Vampire. The manifest and summary of the pizza certificates are committed under proofs/lean/certs/.
Runtime and tests. make -C tools/v2 all runs the proof check, extracts and builds the reference, builds the C tool, and runs the unit tests with the HermiT parity replay (test), the tests of the name layer (test-intern), the 162,000-case differential test (diff), the 47 seeded bugs (mutants), the 66,000-request fuzz run (fuzz) and the end-to-end MCP test (e2e). make -C tools/v2 bench prints the latency of Appendix C, make -C tools/v2 lazy runs the pizza parity of the lazy compiler and make -C tools/v2 lazy-scale the DOID runs, after the ontology has been downloaded. tools/v2/v2_parity.py is the parity test of the property entries, and tools/v2/mutation_mcp_v2.py seeds the 36 bugs of the MCP layer. tools/v2/g4v2_suite.py is the G4-v2 suite. It refuses to run unless its recorded hash matches and refuses to run twice. For this report we re-ran make -C proofs, make -C proofs/v2 check and the diff and mutants targets of make -C tools/v2 on 28 December 2026 from a clean export of the repository, and they printed the counts given here: 13 and 108 theorems closed, 162,000 differential cases with no mismatch, and 47 of 47 seeded bugs detected. make -C proofs/v2 chk, the other targets of make -C tools/v2 all, the 36 seeded bugs of the MCP layer and both lake build targets were last run in October 2026 from a clean export. Their counts, the certificate run, the parity and lazy-compilation runs and the G4-v2 suite are reported from the project’s notes, which record each command and its output.
Text pipeline. The extraction floor is reproduced by tools/extraction_floor.py, which reads the ContraDoc release and runs the Layer 1 decomposer on every sentence of the contradictory development documents. The figures in Table 2 are for the decomposer at the project’s base commit and are the same after the grammar change of Section 5.6. The local certificate experiment is tools/llm_certificates.py, the frontier one tools/llm_certificates_claude.py, both scored by evaluation/certificate_bench.c, and tools/cert_evidence_ceiling.py computes their evidence-anchored ceilings. The configurations F5 and F6 are tools/f5 and tools/f6, scored by the same checker with the options --skip-c4 and --intra-sentence, and the edit generator, proposer run, scorer and diagnostic of G4-adv are tools/g4adv, with unit tests for the deterministic edits. Their proposals, the edited corpus and the verifier answers are kept outside the repository, and the notes record the hashes of the prompts and of the frozen corpus. The held-out templates are tools/e2e_domain_pizza_heldout.py. The knowledge-graph experiments are tools/k, tools/k2, tools/k3, tools/k4 and tools/k5, with their unit tests and fixed tables. Their caches, frozen snapshots, answers and gold files are kept outside the repository, and the notes record the hashes of the frozen ones. Every other number in Section 5 is copied from the project’s result notes, which record the command, the binary and the raw output line for each.
Acknowledgements
This work was supported by Innovate UK through the Frontier AI Discovery competition (Phase 1 feasibility study, project 10207012).
