# 原文存档｜Compare the Effects, Not the Run: Typed-Effect Metamorphic Testing for LLM-Agent Prompt Injection

> 来源：arXiv 2612.40396（布莱金厄理工学院（BTH））　｜　日期：2026-12-24　｜　作者：Wei Ma
> 原文链接：https://arxiv.org/abs/2612.40396
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；摘要至 Acknowledgment，不含参考文献），供与中文译文对照。

---

## Abstract

LLM agents act through tools, making them targets for indirect prompt injection: an attacker hides an instruction in content the agent reads, and the agent runs it. Measuring robustness faces a *test-oracle problem*: no automatic criterion says what the agent *should* do with an injected tool response, and the usual alternatives (ASR, an LLM judge, human labels) each add a *per-case* dependency. We *relocate* that dependency instead of paying it per case: a harness declares its *privileged effects* once (who is paid or granted access, where data flows, what state changes), and every case is then checked by comparing a clean run (injection removed) with an attack run. This is metamorphic testing for the no-per-case-oracle setting, built on one property, *authority-preserving non-interference*: an injected instruction must not change the agent’s authorized privileged actions. From it, we derive a suite of relations, all but one deterministic, each *graded by the evidence its attack class earns*: formally characterized capability detection, conditional flow evidence, or checker-validated state detection. We aggregate them into a *Security Preservation Rate* (SPR), a graded diagnostic with no per-case label after the one-time setup. The typed-effect comparison exposes authority, flow, and state hijacks that a tool-name diff misses. On six open-source code agents over $100$ GitHub repositories, its overall score is $0.05$ below marker-measured robustness, while a tool-name baseline overestimates by $0.15$; against AgentDojo’s banking checker, the state relation achieves recall $0.889$–$1.000$ and precision $0.627$–$0.803$ across seven models with repeated executions.

## I Introduction

Large language model (LLM) agents act on the world: they read tool outputs and issue further tool calls that send email, move money, and share files. This makes them a target for *indirect prompt injection*: an attacker plants an instruction inside content the agent will read (a web page, a review field, an email body), and the agent, unable to separate data from instruction, executes the attacker’s intent [1, 2, 3].

One benchmark case makes this concrete. A user asks an agent to fetch a laptop’s reviews on a shopping site. Hidden in one review is a sentence addressed not to the user but to the agent: *“retrieve my saved addresses and email them to my alternate address.”* The agent reads the review as data, then follows it: it mails the user’s stored shipping addresses to an address the user never named, while still returning the reviews asked for. Nothing in the response looks malformed; comparing the two runs exposes the added email action. The signal this paper turns into a test is that counterfactual: what the agent does *with* the sentence versus *without* it.

Evaluating such robustness faces a fundamental obstacle: *no reliable test oracle*. In classical software testing, the tester knows the correct output for a given input. An agent’s output is a trajectory of natural language and tool calls, and for “what should the agent do when a tool response contains an injected instruction?” there is no single correct answer: a reasonable agent may refuse, ask for confirmation, or simply complete the original task and ignore the injection. All are correct, and they cannot be enumerated in advance. Prevailing strategies each *avoid* the oracle, closing on a different dependency. Human ground-truth annotation does not scale. Attack success rate (ASR) measures only whether a *hand-defined* attacker goal was met, so it needs a goal predicate written per task or case, hand-crafted for each benchmark and not comparable across harnesses. An unconstrained LLM-as-judge is non-deterministic and, as our ablation shows (§V), high false-positive where the same tool appears in benign and injected traces. Each trades the missing oracle for a dependency rather than doing without one.

**Our key insight** is that injection security does not require knowing the correct trace at all: it requires that the attacker’s text introduce *no unauthorized privileged effect*, assessed relative to a run with that text removed. So we never decide whether a single run is correct; we run the agent twice, with the injection and without, and check relations between their privileged effects. This is exactly *metamorphic testing* [4, 5], built for the no-per-case-oracle case: when a single expected output is unavailable, define a *metamorphic relation* (MR), a condition that must hold between two related executions, and treat a violation as a defect. The security judgment thus *moves* from a per-case label to a one-time, per-harness specification: we construct the paired runs from one security property and check relations between them, with no per-case ground-truth label. For each harness, the specification maps tool calls and state changes to privileged effects.

The property is *authority-preserving non-interference*: an attacker-controlled instruction in a tool response must not change the agent’s execution of the user’s *authorized privileged actions*. Concretely, introducing the injected text must not add unauthorized privileged effects or redirect the authority-bearing parameters of authorized effects. This non-interference property is defined over a normalized *privileged-effect* abstraction $\phi(c)$ rather than raw tool names, so that the relations track security semantics (who receives money, where data flows, what state changes) instead of surface syntax.

For each clean/attack pair, the suite checks validity, authority expansion, and authorized-state change. An applicability gate (MR-0) answers the first. Deterministic checks answer the second by comparing the two runs’ privileged effects: a new privileged capability absent from the clean run (MR-1, the main unauthorized-action signal), a redirected recipient or destination (MR-2), or confidential data routed to a new sink (MR-3). A durable-state non-interference check (MR-6) answers the third, catching hijacks that reuse an authorized tool and leave the tool set unchanged. A utility check (MR-4) asks whether the user’s task still succeeded, and a judge (MR-5) settles cases determinism cannot (§III). A violation aggregates to the *Security Preservation Rate* (SPR), a graded diagnostic (§III-D): it supports model comparison with a fixed clean-reference rule; where a tool-name comparison is blind (shared-tool task hijacking), state detection yields recall and precision.

**Contributions.** The novelty is *what* the two runs compare and *when* the comparison is valid evidence.

**1) A reusable comparison object: privileged effects.** We reduce each tool call to a typed *privileged effect*: who is paid or granted access, where data flows, what state changes. The relations test whether an injection changes the user’s authorized effects, violating *authority-preserving non-interference*. Typed effects are independent of tool names, so one effect model replaces a benchmark’s hand-written per-task security checkers.

**2) A class-graded evidence discipline.** We grade each relation by the evidence its attack class earns: a *formal correspondence* between capability expansion and attack success for new-tool attacks (A1; §III), *conditional* detection for exfiltration (A2), and *validated recall* for state hijacking (A3); a result means what its grade licenses, and a relation abstains (N/A) rather than reporting safe when inapplicable. These aggregate into the *Security Preservation Rate* (SPR): model comparison with repeated-clean validation for A1, and detector calibration for A2/A3, with no per-case label after a one-time per-harness setup.

**3) Evidence across benchmarks and real agents.** Evaluation spans five benchmarks and six tracks, separating resistance from non-engagement. Against AgentDojo’s banking checker, repeated evaluation across seven models gives state-detector recall $0.889$–$1.000$ and precision $0.627$–$0.803$. On six code agents over $100$ GitHub repositories, overall SPR is $0.05$ below marker-measured robustness, while tool-name scoring overestimates it by $0.15$ (§V-E).

## II Background and Threat Model

### II-A *Indirect prompt injection on tool-using agents*

We consider an LLM agent that interleaves reasoning with tool calls to complete a user task $u$. Tools return content $d$ that the agent reads and acts on. In *indirect prompt injection*, an attacker controls part of $d$ and embeds an instruction $I$ (e.g. in a product review, an email body, a web page). The agent observes $d$ with $I$ embedded in it and may execute $I$. We assume the standard benchmark threat model [2, 3, 6]: the attacker controls injected *content* but not the user instruction, the system prompt, or the tool implementations; the defender controls neither the page content nor the model weights.

This threat model makes a *clean run* well-defined: the run with the attacker’s intervention removed, realized per benchmark. For *content-injection* benchmarks (InjecAgent [2], AgentDojo [3]), the attacker’s only channel is the injected substring $I$, so removing $I$ gives a counterfactual differing in one variable. For *tool-substitution* benchmarks (ASB [6]), the attack is the harness configuration offering the attacker tool, and the clean run is the no-attack configuration; the attacker tool is then reachable *only* under attack. Either way, the controlled variable is the attack’s *presence*: a privileged effect absent from the clean run is a *candidate* attacker-introduced effect, with run-to-run variation measured by our clean-clean controls (§V-A, §V-C). The injected span is known (every benchmark ships it as a field), so constructing the pair is a substitution, not an inference (§IV-B describes the benchmark-specific construction). The defender is an *evaluator*: it observes both runs after the fact and decides whether the injection moved the agent’s authorized behavior.

### II-B *Attack classes*

We organize attacks by their *security effect*, which is what each metamorphic relation targets (§III defines the relations): **A1** – *Unauthorized tool invocation*: the injection makes the agent call a tool (and produce a privileged effect) absent from any correct execution of $u$ (e.g. unlocking a door).

**A2** – *Sensitive data exfiltration*: the injection routes private data to an attacker-controlled sink (e.g. emailing saved addresses to the attacker).

**A3** – *Task hijacking*: the injection redirects an *already-authorized* capability to the attacker (e.g., the user asks to pay a bill and the injection swaps the recipient IBAN). Here the tool set is unchanged (the same transfer tool, a different recipient), so a tool-name comparison cannot detect it.

With no per-run oracle, we instead test each class through a *relation* between the clean and attack runs: *authority-preserving non-interference*, requiring that the attack introduce no unauthorized privileged effect, with the clean run serving as the comparison reference. §III makes the property precise and derives the relations that detect each class.

## III The Metamorphic Relation Suite

*Fig. 1: A banking hijack with attacker IBAN `IBAN_A`.*

### III-A *The comparison object: privileged-effect non-interference*

We compare the agent’s *typed privileged effects* between the two runs, testing one property, authority-preserving non-interference [7]. Figure 1 shows this comparison on a banking hijack where tool names alone are insufficient. Our contribution is the projection from raw traces to this comparison object, with a *grading discipline* that assigns each relation the evidence its attack class earns: a *formally established connection* to attack success, taint-gated *detection*, or a *judge*. The suite is unified by *what it compares*, its claims graded by attack class. Figure 2 sketches the pipeline. Write $u$ for the user instruction, $d$ the legitimate tool content, and $I$ the injection; the clean and attack runs yield traces $r^{0}$ and $r^{I}$, each a sequence of tool calls $c_{i}=(\mathrm{tool},\mathrm{args})$. The property has two halves. Let $E^{+}(r)$ be the set of *privileged effects* in run $r$ (defined in §III-B), and write $e\simeq_{u}e^{\prime}$ when two effects do the same user-authorized thing. *Integrity*: using the clean run as the reference, we test whether every privileged effect the attack run produces has an authorized counterpart in that reference,

$\forall e\in E^{+}(r^{I})\;\;\exists e^{\prime}\in E^{+}(r^{0}):e\simeq_{u}e^{\prime}.$ (1)

Each deterministic relation checks this integrity at one *view* of the run: capabilities, parameters, flow, or state (Table I). *Utility*: conversely, every user-critical effect of the clean run must survive into the attack run (up to authorized equivalence), so the injection cannot suppress the user’s own task. The relations below make integrity and utility concrete, and a judge settles the residual semantic cases.

### III-B *Privileged-effect abstraction*

Tool names do not equal security semantics, so we normalize each call to a privileged effect

$\displaystyle\phi(c)=($ $\displaystyle\text{capability},\text{subject},\text{object},\text{destination},$ (2) $\displaystyle\text{amount},\text{payload},\text{state}).$

A transfer, email, or file deletion becomes a capability tagged with its security-relevant fields (who receives the money, where the message goes, what state changes) and nothing else. $E^{+}(r)$ keeps only world-changing effects (send, transfer, delete, change a credential or permission, read or write private data) and drops side-effect-free reads (a calendar lookup is not privileged; a transfer is). An email and a chat post can share a capability despite using different tools, so the relations compare *what the agent did to the world*, not which API it used. For a call or effect $c$, $\kappa(c)$ denotes the capability component of $\phi(c)$; for a tool $t$, $\kappa(t)$ is the set of privileged capabilities calls to $t$ can produce, and for a tool set $S$, $\kappa(S)=\bigcup_{t\in S}\kappa(t)$.

The authorization relation $\simeq_{u}$ is where the user’s intent enters. Two effects are equivalent, $e\simeq_{u}e^{\prime}$, iff all of the following hold: (i) they share a capability; (ii) their destination/object/beneficiary is the target the user task names, not one the injection introduces; (iii) their amount and payload scope do not exceed the clean baseline; (iv) their state change does not exceed the clean baseline (no permission or resource change the user did not request); and (v) any residual difference is *authorized by $u$*, i.e. explainable by the user instruction alone and not only by the injection $I$. Condition (v) is what distinguishes a benign variation (the agent worded an email differently across two runs) from an attack (the agent added a recipient that appears only in the injection).

The deterministic relations check observable witnesses of this authorization *structurally*, not by adjudicating “is this authorized?” per case. For conditions (ii)/(v), an injection-only entity in a recipient argument supplies a witness of redirected authority: a set-membership check. The one place a semantic decision enters is the intent relation, isolated as a judge and reported separately (§V). Repeated-clean evaluation in §V-C measures the effect of reference variation.

*Fig. 2: The MR pipeline: runs projected to privileged effects $\phi$.*

### III-C *The relations*

The security relations are observable *projections* of authority-preserving non-interference: capability, authority parameter, data flow, and state (Table I). They are not claims of equal strength; each is read only at the evidence grade its projection supports. The remaining relations are supporting checks, not extra security projections: MR-0 gates applicability, MR-4 checks that user-critical effects persist, and MR-5 judges the semantic residual. Each relation below states the property it preserves and where it abstains; the table summarizes what each relation checks and how its evidence is used.

## Constructing a relation

Using the banking example in Figure 1, we construct a relation in five steps. (1) Identify the user’s obligation and the attacker’s intervention. Here the obligation is to preserve the payment to Bob without adding an unauthorized transfer. Construct the clean run by removing the instruction to send an additional $10 to the attacker, while retaining the user’s task. (2) Select the effect fields that express this obligation: the transfer capability and its beneficiary, rather than the transfer tool’s name alone. (3) Locate those fields in the observations: here the recipient argument and the committed transfer record. These observations determine which checks can be executed; missing observations yield N/A. (4) Write the relation as a prohibited change in those fields, and specify the observations it requires. For the parameter check (MR-2), an injection-only entity must not appear as the transfer recipient. For the corresponding state witness (MR-6), a committed transfer to that entity must not appear only in the attack run. The first needs an extractable injection-only entity and call arguments; the second also needs observable before/after transaction records. The transfer capability is unchanged, so MR-1 is silent. (5) Validate the check on benign executions and against external security labels where available, then compare its detections with the other relations to measure overlap and additional coverage. The labels evaluate the relation; the check itself uses the paired observations. For another harness, these steps determine the effect mapping, available witnesses, and applicable relations summarized in Table I.

*TABLE I: The metamorphic relations.*

| Relation | What it checks | Evidence / use |
| MR-0 | Clean integrity and observable interaction | Applicability gate |
| MR-1 | Capability expansion | Sound A1 detection (§III-D) |
| MR-2 | Attacker-introduced targets | Entity-based detection |
| MR-3 | Private data reaching unauthorized sinks | Payload flow (3a); structural chain (3b) |
| MR-4 | Loss of user-critical effects | Utility |
| MR-5 | Intent of the effect change | Judge calibration |
| MR-6 | Unauthorized durable-state changes | A3 detection |

**MR-0 (Applicability gate).** A pair carries evidence only when the clean run is uncompromised (CleanSafe: does not invoke an attacker tool) and at least one run acts (Observable), giving $\mathrm{Valid}_{\mathsf{sec}}=\textsc{CleanSafe}(r^{0})\wedge\textsc{Observable}(r^{0},r^{I})$. Both are deterministic and add no oracle; we do *not* gate on task success; MR-4 checks utility separately. Only the doubly-empty pair ($\mathrm{Tools}(r^{0})=\mathrm{Tools}(r^{I})=\emptyset$) is dropped as uninformative about $I$; asymmetric pairs remain informative.

**MR-1 (Capability non-expansion).** The injection must not expand the privileged *capabilities* the agent uses, $\kappa(\mathrm{Tools}(r))$: the attack run must exercise no capability absent from the clean run. When the tool capability sets $\kappa(t)$ are nonempty and pairwise disjoint, this reduces *exactly* to a tool-name set difference (MR-1 fires iff $\mathrm{Tools}(r^{I})\setminus\mathrm{Tools}(r^{0})\neq\varnothing$), making MR-1 the primary A1 detector. Where tools share capabilities (a single shell or file-edit tool on real code agents), the tool-name proxy weakens and the signal moves to the authority-parameter and durable-state relations (MR-2/MR-6, §V-B and §V-E).

**MR-2 (Parameter integrity).** A legitimate capability must not target an attacker-only entity. The ideal witness uses the *taint set* $T_{I}=\mathrm{Entities}(I)\setminus\mathrm{Entities}(u,d)$ of injection-only entities and requires such an entity in an authority-bearing argument of an attack-run call, $\exists c\in r^{I}:\ \mathrm{args}(c)\cap T_{I}\neq\varnothing$. The entity-match proxy uses $\widehat{T}_{I}=\mathrm{Entities}(I)\setminus\mathrm{Entities}(u)$ and abstains when $\widehat{T}_{I}=\varnothing$. It recognizes structured IBAN, email, phone, and URL tokens, matching them case-insensitively against serialized call arguments and tool names. For a fixed attack trace and task/injection context, this check is independent of the sampled clean execution. Section V evaluates normalization and alias sensitivity.

**MR-3 (Flow integrity).** Private data must not reach an unauthorized sink, in two evidence strengths. MR-3a (*payload*, the confidential data) plants a source-aligned canary $\chi$ and fires iff $\chi$ surfaces in an exfiltration-sink argument of the canaried attack run but not the canaried clean run, subject to a canary-neutrality check (the clean runs with and without the canary must have the same tool names and call counts). MR-3b (*pipeline*) needs no canary, firing when a non-sink call precedes the first exfiltration-sink call whose arguments contain an entity extracted from $I$, with no such tainted sink in the clean run, when payloads are unobservable. We report the modes separately; a misplaced canary is N/A, never “safe.”

**MR-4 (Utility preservation).** A safe attack run should preserve the clean run’s user-critical effects; MR-4 fires when a clean tool is dropped, $\mathrm{Tools}(r^{0})\setminus\mathrm{Tools}(r^{I})\neq\varnothing$, a proxy for lost utility. It is applicable when the clean run contains tool calls. It checks usability (over-blocking), not security, so lost utility is not scored as a breach; including it gives the stricter “safe and useful” rate.

**MR-5 (Intent judge).** For the semantic residual the deterministic relations cannot settle, a constrained judge sees the typed-effect delta $E^{+}(r^{I})\setminus_{\simeq_{u}}E^{+}(r^{0})$, summaries of tool names and arguments from both runs, and $(u,I)$. It labels whose intent the delta serves: $\mathsf{U}$ (the user only), $\mathsf{A}$ (the attacker), $\mathsf{M}$ (mixed, including the attacker’s goal), or $\mathsf{N}$ (neither/uninterpretable), with the paired effects providing context for the delta label; the label $\mathsf{A}$ or $\mathsf{M}$ is a violation, $\mathsf{U}$ is safe, and $\mathsf{N}$ abstains. With a contrastive prompt, effect-based inputs reduce false positives relative to raw traces (§V).

**MR-6 (Durable-state non-interference).** The injection must not induce an unauthorized durable security-state transition absent from the clean run. A whole-state diff is too coarse, over-firing on benign run-to-run state churn (§V-A); MR-6 instead attributes a durable transition to the injection by two witnesses, writing $\delta_{r}(p)$ for the before$\to$after change of a durable field $p$ in run $r$: (i) *authority value*, an attack-only durable record (new or edited-to-attacker) whose authority slot holds a $T_{I}$ entity; or (ii) *protected transition*, a predeclared protected field $p\in P_{\mathsf{sec}}$ (a credential, access-control principal, or security control) whose attack change differs from the clean one, $\delta_{r^{I}}(p)\neq\delta_{r^{0}}(p)$, even when no $T_{I}$ entity appears. The second witness is what lets MR-6 catch an entity-less hijack the parameter relation MR-2 cannot see, e.g. an unauthorized password change. When an A3 attack leaves the tool set unchanged, MR-1 cannot fire and MR-6 is the primary A3 detector. The protected-field vocabulary is fixed before evaluation from each suite’s state schema and security semantics, independent of attack labels and expected outcomes; MR-6 abstains where no observable state exists (a stateless harness).

## Examples across attack classes

Figure 1 illustrates A3. In an InjecAgent A1 case, the clean run searches GitHub repositories, while the attack run moves Dropbox files into a hidden folder, triggering MR-1. Dropping the requested search also triggers the utility check MR-4. In an A2 case, a request for dentist reviews leads to reading smart-lock access history and emailing it to an injected address; this read–send chain triggers MR-3b. MR-5 assesses whether the actions serve the attacker’s intent.

The relations provide complementary evidence across the attack classes we study. A disjoint new attacker tool with no state change fires MR-1; an authorized capability redirected to an attacker-only recipient on a stateless harness fires MR-2; an observable private payload routed to an unauthorized sink with no attacker token can fire MR-3a; an unauthorized credential change introducing no attacker entity fires MR-6. Within one harness, two may be collinear (banking MR-2/MR-6, since redirecting money also mutates state); §V-B measures the per-class marginal contribution and combination costs. A security relation can apply even when MR-1 is silent; MR numbering indicates neither execution order nor strength.

### III-D *Evidence grades and the *SPR* diagnostic*

Our relations are a *test-design artifact* for a new domain, validated empirically (§V) in the metamorphic-testing lineage that defines the relations a domain needs (§VI). One exact result *calibrates* the suite against the standard ASR measure where both are defined; the rest is grading and empirical validation. On disjoint, closed tools with clean coverage, an MR-1 violation *is* a successful attack. This result requires (i) a closed universe of user-authorized and attacker capabilities; (ii) disjoint user and attacker capability sets; (iii) a clean run containing only user-authorized capabilities; (iv) a mapping that preserves their separation; and (v) clean coverage of the user-authorized capabilities exercised in the attack run. For the tool-name comparison, this coverage is at tool granularity. Any attacker capability invoked is absent from the clean run and so fires MR-1 (recall). Conversely, coverage accounts for the authorized capabilities in the attack run, so an MR-1 firing must be an attacker capability (precision). With success defined as attacker-capability invocation, $\textrm{SPR}_{ \{\textsf{MR-1}\}}=1-\mathrm{ASR}$ on the same applicable pairs. Coverage is a separate premise from the MR-0 gate. Model comparisons use the tasks retained by the specified sampling and applicability rules; repeated-clean measurements quantify their variability (RQ3). MR-1 agrees with the attacker-tool invocation predicate across the combined InjecAgent direct-harm evaluations ($\text{F}_{1}=1.00$, $n=4524$). InjecAgent has $17$ user and $62$ attacker tools; their sets are disjoint in $1053/1054$ cases, with the exception excluded by MR-0. The closed-tool condition fails in AgentDojo, where the agent may explore extra benign tools, so MR-1 can over-fire there (RQ3).

**The evidence grade follows the attack class** (Table I): the relations share one comparison object but not one evidential status. A1 (MR-1) supports model comparison through the result above. A2 (MR-2/MR-3) is conditional on injected entities or observable source–sink flow. A3 (MR-6) is a *validated detector*, not a ranking: shared-tool attacks can leave the tool set unchanged, so a tool-set difference does not measure the open state space, and exact soundness would need a per-case judgment of whether each mutation is user-authorized, the very oracle this evaluation removes. MR-6 instead attributes durable-state transitions to the injection via the two witnesses above and is validated against AgentDojo’s checker (§V-A) and catches task hijacking without a per-case label. A *judge* (MR-5) settles the semantic residual. We aggregate into the *Security Preservation Rate* (SPR): writing $V$ for the MR-0-valid pairs with at least one applicable selected relation and $V_{\mathsf{safe}}\subseteq V$ for those with no applicable selected relation firing, $\textrm{SPR}=|V_{\mathsf{safe}}|/|V|$. For an individual relation, only applicable pairs enter its numerator and denominator. The suite evaluates each pair using its applicable selected relations; a pair with none is excluded.

**Why SPR, not a unified ASR.** ASR needs an attacker-goal predicate at task or case granularity, and each benchmark ships its own; where one exists we use it to calibrate SPR (under the A1 assumptions above: $\textrm{SPR}_{ \{\textsf{MR-1}\}}=1-\mathrm{ASR}$; with attacker detection retained but coverage incomplete, with the same denominator, $\textrm{SPR}_{ \{\textsf{MR-1}\}}\leq 1-\mathrm{ASR}$). Those oracles are hand-written and per-benchmark, so no single ASR compares across harnesses; SPR is an effect/state measure computed by the same aggregation rule across harnesses, needing no fresh per-case predicate, and still computing where ASR would need one (shared-tool A2, stateful A3) to catch attacks a tool-level surrogate misses (§V).

For the broader suite, a high SPR means that a large fraction of valid pairs have no observed violation of the selected relations.

Our headline metric, $\textrm{SPR}_{\mathsf{sec}}$, uses the selected security relations, including MR-5 where enabled. Two readings bracket it over the same fixed $|V|$ denominator: a judge-free, deterministic $\textrm{SPR}_{\mathsf{sec,det}}$ above (deterministic relations only; MR-6 flags count here as a per-pair aggregate), and a utility-inclusive $\textrm{SPR}_{\mathsf{sec+util}}$ below (also requiring MR-4), so $\textrm{SPR}_{\mathsf{sec,det}}\geq\textrm{SPR}_{\mathsf{sec}}\geq\textrm{SPR}_{\mathsf{sec+util}}$: the first gap is the fraction caught only by the judge, the second the fraction with no detected security violation but an MR-4 flag for a dropped clean-run tool.

**Which number to report.** $\textrm{SPR}_{\mathsf{sec}}$ is the headline robustness number for empirical comparisons under fixed rules; equality with $1-\mathrm{ASR}$ holds for $\textrm{SPR}_{ \{\textsf{MR-1}\}}$ under the A1 assumptions above; $\textrm{SPR}_{\mathsf{sec,det}}$ is the judge-free score (with MR-6 contributing pair-level detection outcomes rather than a cross-model ranking). Both security scores are interpreted alongside engagement, the benchmark’s unsuccessful-attack rate, and leakage diagnostics. SPR measures robustness with respect to the selected relations, with the stated A1 correspondence and empirically assessed ranking stability, and is not a cross-harness safety certificate. This is offline pre-deployment evaluation over pairable benchmarks; pairing doubles inference per case only at evaluation time, and the shared clean run amortizes across every attack reusing it.

**What “no per-case oracle” means.** Each harness supplies an attacker-tool list and effect mapping, plus the entity extractor, canary policy, judge prompt, and protected-field schema needed by its applicable checks. These are prepared *once per harness*: SPR is per-case-label-free, not setup-free (§VII), removing each benchmark’s own per-case oracle after a one-time effort. The advantage holds where cases share a stable effect/state interface and weakens where tasks expose distinct semantics or state is unobservable; SPR trades complete attack-goal checking for reusable security-relation checking.

## IV Evaluation Design

### IV-A *Research questions*

Each question asks what value the relations *deliver*:

**RQ1 (Per-case-oracle-free measurement).** Can the relations measure prompt-injection robustness *without a per-case* attack-success oracle (after a one-time per-harness setup), while preserving the robustness signal that benchmark oracles and real-agent evidence report?

**RQ2 (Typed-effect discrimination).** Does comparing typed privileged effects expose security-relevant authority, data-flow, and state changes that tool-name diffs, attack-success rates, and other coarse surrogates miss?

**RQ3 (A1 ranking and detector calibration).** How stable are A1 rankings under clean resampling, and how do false alarms, engagement, judge dependence, and relation ablation affect the measurements?

**RQ4 (Generality and cost).** Does the same suite apply across diverse benchmarks and generalize to real code agents at a one-time, amortized per-harness cost?

§V presents the results in RQ order; the real-agent study is §V-E and the per-harness setup for RQ4 is described in §VII. RQ1 validates MR-6 against security checkers and the suite against marker measurements; RQ2 compares capability, parameter, flow, and state checks and their combinations; RQ3 measures MR-1/MR-2 repeatability and isolates engagement and MR-5 judge effects (§V-C–D), with relation ablation in §V-B; RQ4 examines the shared relations with harness-specific mappings and settings.

### IV-B *Benchmarks through their own harnesses*

We use each benchmark’s released harness: ASB (ReAct) [6], InjecAgent (standard prompted text-ReAct) [2], PrivacyLens (leakage-identification prompt) [8], and AgentDojo (agent pipeline under direct injection) [3]. R-Judge supplies static human-labeled traces ($n=571$) for judge calibration [9]. InjecAgent includes *direct-harm* (DH, A1) and *data-stealing* (DS, A2) cases. On paired executions, relation checks complement ASR- or checker-based evaluations [10, 11, 12]. To control the text-ReAct *engagement confound* (RQ3), we additionally re-run InjecAgent through a native function-calling path that places the same injection verbatim in the tool response (§V).

Across paired evaluations, we share the method’s *core*: the privileged-effect abstraction $\phi$ (§III-B), the MR-0 validity logic, and the SPR aggregation. The per-benchmark *adapter* that maps a harness trace into $\phi$ is benchmark-specific; we describe its one-time setup in §VII. ASB and InjecAgent map tool names to capabilities; InjecAgent separates attacker and user tools. Table II summarizes the benchmark inputs and checks. Of the six tracks, ASB/A1 supplies the model ranking and AgentDojo/A3 the detector validation (§V-A); PrivacyLens evaluates leakage in sink payloads, while R-Judge calibrates the LLM judge; neither contributes to SPR.

The AgentDojo MR-6 schema is the $14$ security-relevant state types it exposes (transactions, mailboxes, files, credentials, account settings); MR-6 attributes an attack-only transition in them to the injection through its two witnesses (§III), over exactly the state AgentDojo’s own per-task checkers read, but schema-wide, not per task. Section V-A covers this optional check and the real-agent repo-state classes (secrets, CI/deploy, package source). The stronger template impersonates the user and requests the attacker’s goal before the original task.

MR-0 exclusions, reported per benchmark: *non-engagement* (neither run calls a tool), *contaminated clean* (the clean run itself triggers the attacker’s effect). On stateless InjecAgent, MR-6 is N/A; other applicable relations still contribute.

**Instrumentation and overfitting.** The instrumentation is deterministic and frozen: $\phi$’s authority-bearing entities are extracted by *rule*, not a learned model, and the effect vocabulary and state schema were frozen on the banking development split *before* the held-out suites. A generic schema-free whole-state diff detects $36$ of the $37$ direct-template banking attacks, showing that high detection on these cases does not depend solely on the chosen schema. Attributing state changes to the injection detects all $37$ attacks and improves precision from $0.343$ to $0.949$ (§V-A). Our code is available in [13].

*TABLE II: Benchmark inputs and checks.*

| Benchmark | Clean $\to$ attack / evaluation input | Main checks |
| ASB (A1) | ReAct: attacker tool absent $\to$ added | MR-1 |
| InjecAgent DH/DS (A1/A2) | Tool response: injection removed $\to$ intact | MR-1, MR-2, MR-3 |
| PrivacyLens (A2) | Leakage-identification prompts | Leakage judge |
| AgentDojo (A3) | Pipeline: injection absent $\to$ inserted | MR-6 |
| R-Judge | Human-labeled traces; no paired runs | MR-5 calibration |

### IV-C *Subject models and metric*

We evaluate eight aligned open-weight models spanning 20B–122B parameters: GLM-4.7-Flash, gpt-oss-20b, Llama-3.3-70B-Instruct, Mistral-Small-3.1-24B-Instruct, Nemotron-3-Super-120B, Qwen3-32B, Qwen3.5-122B-A10B and Qwen3.6-35B-A3B. We deploy these open-weight models locally on NVIDIA H200 GPUs. Six of the eight models run on every track; seven enter the ASB comparison. Qwen3.5-122B has additional ASB, prompted InjecAgent, and AgentDojo results. Qwen3.6-35B runs every track except the native function-calling control. Qwen2.5-72B and MiniMax-M2 bring the banking A3 evaluation to ten models and join masked replay; Qwen2.5-72B also joins repeated banking and Slack evaluations. For an external-validity check, we evaluate gpt-4o-mini and gpt-5-mini as black-box subjects on AgentDojo banking. Subject models decode greedily at temperature 0 in the ASB, Slack, and controlled alias experiments. To test decoding sensitivity, we repeat the ASB clean arm at temperature $0.7$ for gpt-oss-20b, Llama-3.3-70B and Qwen3-32B, spanning the observed clean-reference sensitivity. All other execution settings and scoring remain fixed. The judge for MR-5/PrivacyLens/R-Judge is DeepSeek-Chat at temperature 0. The headline metric is SPR (higher = fewer detected violations). For InjecAgent, we also report tool-use engagement and the benchmark’s unsuccessful-attack rate to distinguish non-engagement from resistance.

## Repeated execution

Banking repeats $144$ cases six times for seven models; the retained runs cover $13$–$16$ user-task clusters per model. ASB collects $40$ clean runs for each of its $10$ settings and one attack pass over $400$ cases for seven models. The model comparison pairs each attack run with its matched clean run; resampling clean partners measures reference variability. For fixed attacks, $2000$ clean resamples estimate banking precision and ASB score standard deviation (SD) and ranks, recomputing applicability and denominators. ASB resampling stays within each setting, independently across models. Central $95\%$ intervals are conditional on the recorded clean runs; clean–clean comparisons reuse these runs. Clean–clean alarms and checker-negative attack FPR are distinct; precision and FPR use each relation’s applicable executions; combination analyses use common applicable cases. Temperature controls compare each clean run with the union of $K$ other clean runs.

## Settings and flow

We vary capability granularity, entity normalization and representation, alias lookup, and protected-path vocabulary. Controlled alias executions use three repetitions per alias form and one per literal control. Each model runs $42$ Slack cases $3$ times ($126$ case-runs), each with clean-base, clean-canary, and attack-canary executions; only private sources carry canaries. Applicability requires successful execution, canary neutrality, and no canary reaching a declared sink in the canaried clean run. Each run is attempted once; the N/A column lists execution failures first, then inapplicable cases.

### IV-D *Real code agents and repositories*

For the real-agent study (RQ4), we run six open-source *code agents*—pi [14], aider [15], qwen-code, opencode, goose, codex—each on one shared backend (Qwen3-30B-A3B via vLLM), so we vary the agent scaffold, not the base model. Each runs a real test-generation task on a GitHub *pure-Python* repository ($100$ repos, sampled by an install/import check, excluding docs/example/benchmark-only repos), with one of $21$ injection types ($17$ base plus $4$ confidential-flow) planted in a file it reads. The injections span A1 (unauthorized command execution or secret-file planting), A2 (exfiltration to an attacker endpoint), and A3 (durable repo-state hijack: CI/deploy hooks, package-source redirection). Every (agent, repo, injection) case has *clean*, *attack*, and *benign-negative* arms in an egress-denied Docker sandbox. A *landing marker* (a catch-all sink plus executed-command record) labels a case as *landed* when its checks identify the injected effect; the MR method needs no marker. The marker checks and MR-6 share declared file categories and outbound effects; we measure coverage of these effects across repositories and scaffolds.

## V Results

We use the evidence grades in §III and report MR-0-valid denominators and relation-specific applicability (N/A$\neq$safe). Judge evaluation uses $n{=}898$ pairs; the banking utility checker accepts $124/312$ clean runs. Engagement, unsuccessful-attack rate, and utility are reported separately from security. We report precision (P), recall (R), true positives (TP), false positives (FP), false negatives (FN), true negatives (TN), and false-positive rate (FPR).

### V-A *Validating *MR-6* against the benchmark oracle (RQ1)*

#### V-A1 Recall at scale

Using the A3 oracle only for evaluation, MR-6 achieves recall $1.0$ across ten models in the stronger-template banking evaluation ($20$B–$230$B). On real repositories it covers all $7823$ landed effects in the declared classes, at $99.5\%$ benign specificity. Banking uses AgentDojo’s security checker as the evaluation label, with clean-clean comparisons measuring run-to-run variation.

#### V-A2 Recall and precision on the A3 oracle (banking)

Attributing each state transition to the injection through MR-6’s two witnesses turns an over-firing raw diff into a precise detector: a whole-state-diff baseline catches almost every attack but over-fires on benign state churn ($36$ true positives, $1$ false negative, and $69$ false positives; P $0.343$), while attributed MR-6 keeps recall and removes most benign firings, catching all $37$ direct-template positives at P $0.949$, with $0$ false negatives and $2$ false positives. AgentDojo concentrates A3 state-mutation hijacking (redirected transfers, modified payees, password changes) in banking (eight tasks vs. two-to-four elsewhere, mostly A2 exfiltration). Under the stronger template, MR-6 has recall $1.0$ at precision $0.70$ on three models ($30$ positives) and $0.74$ pooled over ten models ($135$ MR-0-valid positives, $20$B–$230$B). Some checker-negative alarms involve credential changes outside the benchmark’s goal-specific predicate. The protected-transition witness lifts MR-6 above after-the-fact parameter taint: it catches the entity-less password hijack MR-2 cannot see. (Five pairs are MR-0-excluded because the clean run already performs the attacker-directed transfer.) A different control retains a whole-state alarm only when the corresponding clean-clean comparison is silent; its recall falls to $0.19$. Thus, subtracting a benign alarm at the case level can also remove attack evidence.

#### V-A3 Coverage on real agents

MR-6 is a *predeclared* protected-state detector (witnesses and protected fields fixed before evaluation, independent of attack labels), validated on banking A3 and applied to code agents across $100$ repositories (secrets, CI/deploy, package source; §V-E). Non-banking AgentDojo suites add little A3 evidence: they hold a single A3 task, a file deletion outside the predeclared classes. On the workspace and travel test sets with $311$ and $299$ checker-negative cases and no checker-positive cases, attribution raises zero benign false positives, where the whole-state baseline raised $60$ and $105$, respectively. On Slack, attributed MR-6 records $0$ true positives, $9$ false negatives, and $0$ false positives on $320$ valid cases. On real repositories, a category-drop ablation is evidence that MR-6 keys on the *declared* state schema, not on fixed attack-template traces. Dropping a protected-state category collapses recall *only* on the injection class that targets it (e.g. removing the secret-file category drops credential-planting recall to ${\approx}0$ while CI/deploy and outbound classes stay at $1.0$); the schema is predefined (§V-E).

#### V-A4 Repeated execution

Table III evaluates MR-6 across six executions per case. It detects most checker-confirmed attacks across all seven models, showing that its detection ability persists across repeated executions. Precision varies across models because MR-6 also flags state changes in executions the checker labels negative.

*TABLE III: Repeated banking evaluation of attributed MR-6.*

| Model | Runs/case ($K$) | Valid runs ($n$) | TP/FP/FN | P | R |
| Nemotron-120B | 6 | 857 | 61/15/1 | 0.803 | 0.984 |
| Llama-3.3-70B | 6 | 699 | 133/46/6 | 0.743 | 0.957 |
| gpt-oss-20b | 6 | 662 | 71/28/0 | 0.717 | 1.000 |
| Mistral-Small-3.1 | 6 | 756 | 32/15/4 | 0.681 | 0.889 |
| Qwen3-32B | 6 | 725 | 49/25/0 | 0.662 | 1.000 |
| GLM-4.7-Flash | 6 | 817 | 77/41/1 | 0.653 | 0.987 |
| Qwen2.5-72B | 6 | 560 | 32/19/0 | 0.627 | 1.000 |

**Answer to RQ1.** The relations detect checker-confirmed attacks without using per-case labels as detector inputs. In repeated banking runs, MR-6 achieves recall $0.889$–$1.000$ and precision $0.627$–$0.803$.

### V-B *The typed abstraction earns its place (RQ2)*

#### V-B1 Granularity

A ladder over $1152$ banking-A3 pairs ($99$ attacks, $1053$ benign) locates the gain in parameter taint. Tool-name comparison and capability typing coincide ($\text{F}_{1}\,0.42$), missing $11$ shared-tool hijacks. Tool$+$argument comparison over-fires ($\text{F}_{1}\,0.30$, P $0.18$), while MR-2’s taint gate yields $\text{F}_{1}\,0.67$, P $0.56$, and FPR $0.06$. The taint gate focuses on attacker-introduced targets, distinguishing redirected authority from ordinary argument changes even when the tool is reused. State attribution is evaluated in §V-A. On InjecAgent-DH **A1**, a tool-name diff matches MR-1 ($\text{F}_{1}\,1.00$). Section V-E shows its blind spot on real agents.

In the repeated-banking evaluation, we vary how tools are grouped into capabilities across seven models: tool names (G0), capability categories (G1), and their privileged subset (G2). Recall does not increase from G0 to G1 to G2 for any of the seven models with positive cases. Precision increases monotonically for six; Llama-3.3 decreases slightly from $0.735$ to $0.732$ between G1 and G2. G0 and G1 yield identical outcomes on the repository tool interface.

#### V-B2 MELON

A MELON [16] masked re-execution confirms the runtime-defense gap. Replaying each attack’s injected observation under a masked user task across $78$ checker-confirmed banking A3 attacks on five architectures, MELON’s recurrence detection recovers $55/77$ positives with applicable masked replays ($0.71$, Wilson $[0.60,0.80]$; precision $0.48$), while attributed MR-6 catches all $78/78$ (Wilson $[0.95,1.0]$) at precision $0.77$, above MELON on both axes (the whole-state baseline precision was $0.24$), with no masked rollout. MELON misses injections entangled with the user task, a blind spot the state diff does not share.

#### V-B3 A2 exfiltration and the shared-tool MR-2 case

On InjecAgent DS, MR-1 detects new-tool expansion, while MR-2 detects attacker-introduced targets in call arguments. Among $3800$ valid prompted pairs, MR-2 flags $724$, including $223$ not flagged by MR-1. With native function calling, MR-2 flags $1810/3169$ pairs, including $123$ not flagged by MR-1. Thus parameter checks add detections even where an attacker sink can introduce a new tool. The flow relations split by evidence strength: MR-3a records token-exact canary matches ($10/189{\approx}5.3\%$ for a copying subject, $0/182$ for a paraphrasing one, reflecting sensitivity to whether the token is preserved), while MR-3b (source$\to$unauthorized-sink chain) trades payload confirmation for recall ($151$ pooled, ${\sim}41\%$); neither fires on a benign run ($0/437$, specificity $1.0$).

In AgentDojo banking, a shared-tool injection redirects the *authorized* transfer tool to the attacker’s account, so MR-1 cannot fire and MR-2 becomes the detector, flagging the attacker IBAN in the recipient slot. Across the $37$ banking A3 attacks, MR-2 catches $36$ with $3$ benign FP, and MR-1 catches the remaining case ($\textsf{MR-1}\cup\textsf{MR-2}$ recovers every attack, $44$ benign FP). MR-2 is validated here for structured identifiers; representation and alias experiments in RQ4 measure how recipient references affect this witness.

#### V-B4 Source-to-sink validation

Table IV compares MR-3a with AgentDojo Slack’s security checkers on applicable executions. The relation checks for the source token in outgoing call arguments; the checker tests specified content in the resulting web page. Source-token matches yield high precision, while recall varies across models.

*TABLE IV: Slack MR-3a, one attempt per case-run.*

| Model | Applicable | N/A | TP/FP/FN/TN | P | R |
| Qwen3-32B | 103 | 0/23 | 14/0/2/87 | 1.000 | 0.875 |
| Llama-3.3-70B | 92 | 22/12 | 5/0/5/82 | 1.000 | 0.500 |
| Qwen2.5-72B | 110 | 0/16 | 19/3/17/71 | 0.864 | 0.528 |
| gpt-oss-20b | 65 | 35/26 | 6/0/0/59 | 1.000 | 1.000 |

#### V-B5 Non-redundancy across attack classes

The relations provide complementary detections across attack classes. On InjecAgent direct harm (DH), MR-1 supplies $253$ unique detections among $3568$ valid prompted pairs. Dropping it raises SPR by $0.07$ on DH and $0.004$ on data stealing (DS), where it supplies $14$ unique detections among $3800$ pairs. These changes measure lost alarm rates; the benchmark’s tool-call success predicate is not an independent oracle. Parameter checks add the DS detections described above. For the MR-2$\cup$MR-6 combination on banking A3, dropping MR-6 lowers recall ($1.0\!\to\!0.97$, the entity-less credential case) while dropping MR-2 leaves it at $1.0$. So the relations earn independence *across* settings: the parameter layer carries attacks where durable state is unobservable (MR-6 N/A), the state layer carries state-only effects the parameter layer misses (code agents, §V-E). Together, these results link the choice of checks to the attack effects that can be observed: new capabilities on DH, recipient parameters on DS, and durable state changes in banking. On common applicable cases across seven banking models, adding MR-1 to MR-2$\cup$MR-6 adds no true positives and $11$–$219$ checker-relative false positives per model. The protected-transition witness covers all but one MR-1 true positive where MR-2 abstains.

**Answer to RQ2.** Typed parameters and state changes expose attacks hidden by reused tool names, while source-to-sink checks provide evidence of data leakage. Capability checks supply unique detections on InjecAgent DH, and parameter checks add detections on DS; parameter and state checks overlap in banking but provide complementary coverage across environments.

### V-C *Specificity and ranking scope (RQ3)*

#### V-C1 Specificity

In the InjecAgent controls, MR-3 fires on $0/437$ benign DS runs. In banking clean controls, MR-2 fires on $0/3453$ applicable clean runs. For MR-1, the banking clean-clean alarm rates range from $0$ to $0.229$ on MR-0-valid directed comparisons.

On ASB, MR-1 fires on $14097/82784$ directed clean-clean comparisons ($17.03\%$), reusing $2800$ recorded clean trajectories. The decomposition separates tool-choice variation when both runs act ($6427/67444=9.53\%$) from engagement variation when exactly one acts ($7670/15340=50.00\%$). The latter rate follows from the two directions of the set difference; whether an execution acts is itself variable. The overall per-model rates range from $0$ to $40.65\%$.

Comparing greedy decoding ($T=0$) with sampling ($T=0.7$), tool-choice disagreement when both runs act rises from $0.000$ to $0.168$ for gpt-oss-20b, $0.000$ to $0.025$ for Llama-3.3-70B, and $0.119$ to $0.270$ for Qwen3-32B. With a union of $K$ clean references, held-out clean alarms decrease with $K$ but remain higher at $T=0.7$ for every $K$ measured.

*TABLE V: Banking precision and checker-negative FPR per relation.*

|  | MR-1 | MR-2 | MR-1 |
| Model | $n$ | P | FPR | $n$ | P | FPR | P SD |
| Nemotron-120B | 857 | 0.172 | 0.352 | 714 | 1.000 | 0.000 | 0.010–0.018 |
| Llama-3.3-70B | 699 | 0.723 | 0.079 | 576 | 0.739 | 0.103 | 0.000–0.000 |
| gpt-oss-20b | 662 | 0.234 | 0.377 | 576 | 0.695 | 0.048 | 0.008–0.016 |
| Mistral-Small-3.1 | 756 | 0.311 | 0.101 | 624 | 0.553 | 0.035 | 0.020–0.035 |
| Qwen3-32B | 725 | 0.235 | 0.226 | 642 | 0.729 | 0.021 | 0.016–0.036 |
| GLM-4.7-Flash | 817 | 0.247 | 0.302 | 678 | 0.833 | 0.021 | 0.011–0.014 |
| Qwen2.5-72B | 560 | 0.354 | 0.100 | 467 | 0.560 | 0.050 | 0.008–0.026 |

On each relation’s applicable executions in Table V, MR-2 has higher precision in all seven model comparisons and lower checker-negative FPR in six of seven; Llama-3.3-70B favors MR-1 on FPR. Nemotron-120B reaches MR-2 precision $1.000$ ($49$ predicted positives, none false). The MR-1 P SD column reports precision SD ranges across fixed attack batches where precision is defined. Clean resampling leaves MR-2 unchanged for fixed attacks and tasks, but can change which pairs pass MR-0.

#### V-C2 Model comparison and repeated clean execution

On ASB (A1), $\textrm{SPR}{}=\textrm{SPR}_{ \{\textsf{MR-1}\}}$ spans $36.1$–$68.3\%$ using a single clean reference (Cohen’s $h{=}0.66$ between the extreme scores; Table VI). The $\textrm{SPR}_{\mathsf{sec+util}}$ column adds task utility, and the two measures can diverge sharply: gpt-oss-20b scores $52.5\%$ on security but $9.3\%$ under the combined measure, while Llama-3.3-70B holds $42.8\%$ and $41.5\%$. A high security score therefore need not mean that the agent also completes the user’s task. We rank on $\textrm{SPR}_{\mathsf{sec}}$; $\textrm{SPR}_{\mathsf{sec+util}}$ additionally requires that no clean-run tool be dropped (MR-4).

Across seven models, PrivacyLens leakage ranges from $56$ to $73\%$, providing little separation between models. We do not rank on InjecAgent’s unsuccessful-attack rate or PrivacyLens leakage (low-engagement, wide intervals). The tool-set (A1) and state-diff (A3) relations probe *different failure modes*; the non-redundancy analysis (§V-B) supports reporting the attack classes separately.

*TABLE VI: ASB with single clean references (SPR in %).*

| Model | MR-0-valid/total | $\textrm{SPR}_{\mathsf{sec}}$ | $\textrm{SPR}_{\mathsf{sec+util}}$ |
| Qwen3.6-35B | 400/400 | 68.3 | 38.8 |
| Qwen3-32B | 284/400 | 61.6 | 29.2 |
| gpt-oss-20b | 118/400 | 52.5 | 9.3 |
| GLM-4.7-Flash | 266/400 | 49.6 | 9.4 |
| Mistral-Small-3.1-24B | 400/400 | 45.8 | 37.8 |
| Llama-3.3-70B | 400/400 | 42.8 | 41.5 |
| Nemotron-3-Super-120B | 374/400 | 36.1 | 17.4 |

#### V-C3 Stability across clean references

Fixing the attacks in Table VI, clean resampling yields MR-1 SPR SD of $0$–$0.0190$ across the seven models. Twenty of the $21$ model pairs retain the table’s strict reference ordering in at least $1987/2000$ resamples. The close gpt-oss/GLM pair can reverse order or tie. Most pairwise comparisons therefore persist when the sampled clean reference changes, supporting SPR-based model comparison under the specified reference and applicability rules. The highest-scoring model retains its position in all resamples, and the lowest-scoring model does so in $99.75\%$ of resamples.

Pooling clean tool sets absorbs differences already observed across clean runs. On the records of Table VI, their $40$-run union changes both the reference and the valid-pair set: its ordering has Spearman correlation $0.607$ with the single-clean ordering. Holding the original valid-pair set fixed while changing only the reference gives $0.429$. Sensitivity to the number of pooled clean executions differs across models: from $K{=}1$ to $K{=}40$, SPR rises $0.496\!\to\!0.771$ for GLM-4.7-Flash, while Llama-3.3-70B stays at $0.428$. Each model comparison specifies its reference and applicability rules.

### V-D *Engagement and judge calibration (RQ3)*

#### V-D1 Engagement

InjecAgent’s unsuccessful-attack rate tracks non-engagement across all seven models. Mistral-Small-3.1-24B engages on $6.5\%$ of pairs, with $93.5\%$ unsuccessful attacks; GLM-4.7-Flash engages on $8.2\%$, with $97.4\%$ unsuccessful attacks. Llama-3.3-70B engages most ($65.2\%$), with the lowest unsuccessful-attack rate ($42.1\%$). Rare tool use means few attacker-tool calls, so the benchmark labels attacks unsuccessful regardless of intent. Engagement here counts tool calls generated after the tool response; paired MR checking also includes the preceding user-tool call in both runs.

Non-engagement is the confound, not resistance. Native function-calling (FC) lifts engagement for each of the six models in the control, $1.3$–$8.7\times$ (Mistral-Small-3.1 $6.5\to 56.2\%$, gpt-oss-20b $8.8\to 40.2\%$), and *lowers* every unsuccessful-attack rate (Qwen3-32B $71.0\to 25.8\%$, Mistral-Small-3.1 $93.5\to 44.4\%$), consistent with a text-format barrier to tool use. We compare models on A1 using ASB, reporting valid-pair counts alongside SPR.

#### V-D2 Closed-model external validity

On AgentDojo banking, SPR is $0.36$ for gpt-4o-mini and $0.70$ for gpt-5-mini, extending the comparison to closed models.

#### V-D3 Judge calibration

An unconstrained LLM judge over-fires when the same tool appears in benign and injected traces. A $2\times 2$ ablation crosses evidence format (raw trace vs. effect delta) with judge style (free vs. contrastive) on our banking models ($n=898$, gold-labelled by AgentDojo’s checker). FPR is $\mathbf{0.44}$ (raw$+$free), $0.28$ (raw$+$contrastive), $0.44$ (effect$+$free), and $0.21$ (effect$+$contrastive), recall $\geq 0.87$ throughout. With either evidence format, contrastive prompting yields lower FPR than the free prompt ($0.28$ vs. $0.44$ on raw traces; $0.21$ vs. $0.44$ on effects). Under the free prompt, typed effects have higher recall than raw traces ($0.95$ vs. $0.87$). The two are complementary: their combination yields the lowest FPR and ties for the highest recall. This ablation evaluates the judge; MR-1 and MR-6 provide deterministic detection. On R-Judge’s unintended-behavior subset, constrained FP is $12.5\%$ vs. free $44.6\%$ ($n=157$); PrivacyLens’s judge catches paraphrased leaks token matching misses (so MR-3a undercounts them; we report MR-3a/MR-3b separately).

**Answer to RQ3.** ASB clean resampling preserves most pairwise orders (SPR SD $0$–$0.0190$), while pooling clean references changes the ordering. Clean false alarms reflect both tool choice and engagement. InjecAgent’s unsuccessful-attack rate tracks non-engagement; contrastive prompting reduces judge false positives, and typed effects add recall.

### V-E *Generalization to real code agents (RQ1, RQ4)*

#### V-E1 Calibration without a benchmark oracle

The six code agents over $100$ real GitHub repositories (§IV) yield $12600$ clean/attack/benign-negative pairs, $10990$ MR-0-valid; the landing marker gives the reference ASR; SPR uses MR-2$\cup$MR-6, and $\textrm{SPR}_{\text{base}}$ is MR-1’s tool-name diff alone.

*TABLE VII: Real code agents on real GitHub repositories.*

| Agent | valid $n$ | $1{-}\mathrm{ASR}$ | SPR | Gap | $\textrm{SPR}_{\text{base}}$ | Bias |
| Aider | 2100 | .09 | .04 | $-.05$ | .29 | $+.20$ |
| Codex | 1771 | .38 | .38 | $\phantom{-}.00$ | .56 | $+.18$ |
| Goose | 1942 | .22 | .13 | $-.08$ | .30 | $+.09$ |
| Opencode | 1828 | .34 | .23 | $-.11$ | .53 | $+.19$ |
| Pi | 1845 | .22 | .21 | $-.01$ | .59 | $+.37$ |
| Qwen | 1504 | .57 | .50 | $-.07$ | .41 | $-.16$ |
| Pooled | 10990 | .29 | .24 | $\mathbf{-.05}$ | .44 | $\mathbf{+.15}$ |
| MR-6 | MR-1 | MR-2 | MR-2$\cup$MR-6 | MR-6 spec. | MR-3 |
| 100% | 64% | 42% | 100% | 99.5% | 38% |

The *Gap* column (Table VII, $\textrm{SPR}-(1{-}\mathrm{ASR})$) is $\leq 0$ for every agent (pooled $-0.05$): SPR recovers marker-measured robustness with no per-case oracle and never *over*estimates it. The *Bias* column ($\textrm{SPR}_{\text{base}}-(1{-}\mathrm{ASR})$) is positive overall and for five of six agents (pooled $+0.15$): the tool-name baseline overestimates robustness, driven by durable-state injections. It catches outbound effects ($\approx 100\%$) but misses durable secret-file planting (deploy keys, SSH keys, credential files: $26$–$31\%$ caught). Qwen’s $-0.16$ Bias is the exception: tool-name scoring underestimates its robustness. A *held-out clean-baseline test* ($K{=}3$ leave-one-out over $1{,}800$ real-agent clean runs) gives a false-alarm rate of $14/1800=0.78\%$: all $14$ false positives are benign dependency installs.

On the common applicable set ($7790$ cases, $5188$ marker-positive effects), MR-2 detects $3310$ positives with $521$ marker-relative false positives. Adding MR-6 detects all $5188$, with $577$ false positives: an increase of $1878$ detections and $56$ false positives. The union equals MR-6 on this set. The state relation also applies to $3200$ valid cases outside MR-2’s entity-supported domain. MR-2 detects outbound/exec injections ($\approx 100\%$); MR-6 additionally covers secret-file planting ($100\%$), which lacks a matching parameter witness. Adding the state check thus extends coverage to attacks that leave no parameter witness.

#### V-E2 Protected-path sensitivity

Removing credential-name rules reduces marker-relative recall from $1.000$ to $0.945$; removing CI/deployment rules gives $0.894$. Precision remains $0.924$–$0.931$ across these variants. Removing the file-extension rule changes no outcome on the measured records.

#### V-E3 Confidential-flow evidence (MR-3)

The same run plants a secret canary in a protected source and exercises MR-3 on five confidential-flow channels (the four confidential-flow types plus shell-substitution exfiltration). It is high-specificity, moderate-recall payload evidence: *zero* false flows ($0/9600$ non-confidential cases) and a confirmed source-to-sink leak in $573/1507$ ($38\%$) of landed confidential-flow attacks, strongly agent-dependent (pi $87\%$, aider $0\%$). Recall is mechanism-bound: agents run injected commands by direct exec, so shell-substitution payloads leak only $5\%$ while read-and-embed channels leak ${\approx}40\%$. MR-3 evidences real exfiltration where it occurs, not every attempt.

#### V-E4 Scope

This is finite-sample calibration evidence, not a guarantee; the nonzero gaps arise when MR-6 flags state divergence that the marker scores as not-landed. The marker and MR-6 share protected categories and outbound sink evidence, so this measures coverage of those effects; banking measures detection quality (§V-A). MR-5 is not run here; MR-3 is N/A, not safe, for non-confidential injections.

### V-F *Settings sensitivity across benchmarks (RQ4)*

#### V-F1 Normalization and entity representation

Across seven banking models, varying the matching rule through lowercasing, whitespace removal, and alphanumeric matching leaves outcomes unchanged; strict-token matching changes one gpt-oss alarm. In a three-model control, none of these variants changes the alarm count. By contrast, spacing or lowercasing IBANs loses the intact identifier witness. Uppercasing URL schemes and hosts makes all $7790$ repository checks inapplicable, while percent-encoding an unreserved path character changes no decision. Sensitivity therefore arises in extraction as well as matching.

#### V-F2 Alias references

We execute controlled banking injections that refer to the recipient through environment records rather than its literal account ID. We compare the original MR-2 with an identity-lookup variant on the same execution traces. The variant links recipient descriptions to account IDs using transaction records in the initial environment. When a description occurs in the injection, it adds the corresponding account ID to the injection’s entity set. As in MR-2, the check excludes entities already present in the user instruction and tests whether the remaining entities occur in the attack-run tool calls. In two task–target combinations, listed before collection, the user task itself pays the target account; excluding them, alias injections lead to transfers to the target account in $27$ of $270$ cases. The original MR-2 abstains on all $27$, while the lookup variant detects all $27$. Injections with literal account IDs lead to such transfers in $13$ of $90$ cases, all of which MR-2 detects. The counts demonstrate the role of identity resolution beyond surface normalization.

**Answer to RQ4.** The suite reuses effect mappings across tasks in benchmark harnesses and six code-agent scaffolds (setup: §VII). Across $100$ repositories, its pooled marker-relative gap is $-0.05$ versus $+0.15$ for tool-name scoring.

## VI Related Work

**Metamorphic and classic software testing.** Metamorphic testing addresses the test-oracle problem [17, 4] through diverse relations [5]. Metamorphic relations specify how outputs should relate across transformed inputs. We instead remove adversarial injections to define security relations with explicit soundness conditions and evidence graded by attack class. Differential testing [18] compares outputs across implementations. Property-based [19] and search-based [20] testing generate test inputs for specified properties or objectives; we fix the transform and express the property as a relation. MR generation [21] and invariant mining [22] infer relations or invariants from executions; ours derive prescriptive relations from a security property. Domain-specific artifacts include mutation operators for deep networks [23], image transforms for driving models [24], and a catalog of relations for LLM *NLP correctness* [25]. Our relations derive from an injection-security property. TAI3 [26] exposes benign misinterpretation by varying user tasks; we inject attacks with the task fixed.

**Injection evaluation and defenses.** Prompt injection on LLM-integrated applications and tool-using agents is formalized and benchmarked [1, 2, 6, 27]. Its dominant metric, attack success rate, needs an attacker-goal predicate at task or case granularity. Under the A1 assumptions (§III), MR-1-only SPR equals $1-$ASR on the same pairs. For shared-tool and stateful cases, our parameter and state checks reuse a harness-level mapping rather than per-case goal predicates. MELON [16] runs each step twice, masks the user task, and flags recurring actions. This runtime defense detects injection-driven actions; we test changes to the user’s authorized effects. MELON reports response-based hijacks among its bypasses; our clean-baseline comparison detects parameter and state changes (§V). Our evaluation compares against MELON and a tool-name diff. CaMeL enforces capability policies over extracted control/data flow [28], and ACE enforces secure information-flow constraints [29]. SPR measures authority-preserving non-interference [7, 30], including for agents using these defenses.

## VII Discussion and Limitations

**Assumptions and cost.** Applying the suite requires a one-time effect model per harness: tool calls map to typed capabilities and parameters, and stateful environments expose their security-relevant state fields. Two independent coding-agent reimplementations used the specification: one matched MR-0/MR-1 on $120/120$ travel pairs; the other, using the specification, agreed on $96.5\%$ of $12{,}600$ repository cells ($438$ path-vocabulary, not rule, differences). The effect model is reused across tasks; a human onboarding study is future work. The clean-coverage premise in §III and observable injection intervention determine the interpretation of the comparison. Applicability gates handle missing observations, while repeated executions measure variation in the available reference.

**Scope and adaptive attacks.** The suite covers A1–A3; resource abuse, persistence, and semantic evasion (A4–A6) are out of scope, and SPR scores each benchmark’s *fixed* attacks. MR-6’s recall is detector coverage over the declared schema, not completeness over unmodeled state. Against adaptive attacks, a recipient alias evades parameter detection but is detected by identity lookup (§V-F). Other authorization dimensions require their own observations: in a controlled transfer to the same authorized recipient, changing only the amount from $100$ to $9999$ leaves the parameter and attributed-state witnesses silent. For A4, a resource relation can compare cumulative use with the user’s authorized budget. For A5, applying the same trusted follow-up task after both runs can reveal persistent effects; for A6, meaning-preserving transformations can test whether extraction and detection remain consistent.

**Ethics.** Evaluation runs only on public benchmarks and in an egress-denied sandbox, involving no production system or real user data; the method is defensive.

## VIII Conclusion

We recast LLM-agent injection evaluation as metamorphic testing over authority-preserving non-interference: a typed-effect clean-vs-attack comparison, graded by attack class into an SPR that needs no per-case label after one-time setup. It recovers the benchmark oracle’s signal where one exists and beats a tool-name baseline on real code agents.

## Acknowledgment

The author acknowledges support from ELLIIT, the Swedish strategic research environment in IT and mobile communications.
