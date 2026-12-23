# 原文存档｜KiroLean: Lean-Checked Contracts for Context, Memory, and Tool Use in Agent Harnesses

> 来源：arXiv 2612.33911（AWS AI Labs / NVIDIA）　｜　日期：2026-12-21　｜　作者：Yaroslav Kharkov、Ferhat Erata、Behrooz Omidvar-Tehrani、Rajdeep Mukherjee
> 原文链接：https://arxiv.org/abs/2612.33911
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；已截止于参考文献之前），供与中文译文对照。

---

## Abstract

Agentic harnesses can be modeled as interacting extended state machines that assemble context, maintain persistent memory, and coordinate tools and concurrent tasks. Coupled through events and shared state, these components determine what a model observes and which actions take effect. Checking their correctness contracts requires reasoning about subtle edge cases that can elude unit tests. We present KiroLean, a workflow in which coding agents construct executable Lean models, attempt proofs, and connect model results to implementations through differential testing and counterexample replay. Applied to open-source KiroCrew, the workflow exposes correctness failures in context management, concurrent execution, and tool-use enforcement. Proofs establish scoped guarantees for ownership, tool permissions, persistence, and cancellation, while counterexamples flag potential implementation bugs. The analysis resulted in merged harness fixes, demonstrating a practical path from formal Lean contracts to harness repair in production. Our work suggests that model proofs and reproduced counterexamples can provide checkable evidence about harness properties and guide verification-driven harness improvement.

## Index Terms:

coding agents, context management, session memory, tool use, formal verification, Lean
Fig. 1: KiroLean’s verification pipeline. Agents construct models, proof attempts, and drivers; colors identify artifact and check types. A mismatch or an unreproduced counterexample prompts revision. Failed proof attempts alone are not refutations; repair proofs cover the repaired model.

## I Introduction

Lean combines an executable language with a proof-checking kernel [1]. Cedar integrates Lean models, proofs, and differential testing [2]; SymCrypt reports agent-assisted verification of 16.7 KLOC of Rust cryptographic code through Aeneas and Lean [3]. Industry efforts target Lean-based verification of C, Verilog, and general software [4, 5], motivating its application to agent harnesses.

Harness contracts require exclusive conversation updates, rejection of stale workers’ writes, cancellation that prevents subsequent dispatch, and sound read-only approval. Violations depend on event orderings or argument combinations that local tests may miss. Lean proofs establish invariants over all modeled event sequences; checked counterexamples supply inputs for directed reproduction.

Harness optimizers revise code using scores and traces [6], adaptive discovery [7], or module recombination [8]; KiroTrace gates changes with predefined checks and human review [9]. Formal contracts could make required invariants explicit and supply correctness evidence for proposed revisions. As a step toward verification-driven harness improvement, we study proof-assisted defect discovery and repair.

We apply KiroLean to KiroCrew (hereafter Crew), an Apache-2.0 workspace for persistent conversations, delegated tasks, and scheduled work [10]. Agents construct models, proofs, and reproduction drivers; humans review specification intent and reachability. Here, “memory” denotes persistent records and execution state, not poisoning resistance or retrieval quality.

We contribute (1) a contract-verification workflow; (2) five core and fourteen supplemental Crew models with distinct proof, testing, and reproduction evidence; and (3) two investigations linking repaired-model proofs to merged fixes. We ask RQ1: which harness contracts can be established or refuted? RQ2: how do model results connect to the implementation? RQ3: how does this evidence guide repairs?

## II Contract-Grounded Verification

### II-A Verification Targets

Table I groups 39 catalog entries: 25 core queue, classifier, and lifecycle contracts, plus 14 supplemental memory, context, and history targets. Helper lemmas and repeated checks add no entries. Counts describe targets, not proof-success rates; supplemental proofs and probes leave broader contracts open (Section V-A).

TABLE I: Catalogued target contracts and distinct reproduced findings. Counts refer to target contracts, not theorems or fully verified components. \dagger : supplemental scoped proofs and pinned-source probes (Section V-A); broader end-to-end coverage remains incomplete.

| Property category | Proof form | Target property | Targets | Findings |
| Concurrency | Inductive safety and progress invariants | Exclusive turns and claims; stale-write exclusion; waiter progress; correct cancellation. | 16 | 2 |
| Memory and persistence† | Relational consistency; transaction and retention invariants | Guarded memory edits; consistency between records and indexes; fixed-snapshot pagination; retention; scoped replay and archive contracts. | 9 | 0 |
| Context management† | Inductive bounds; interval and set invariants | Skill-delivery rollback; whole-block character budgets and omission accounting; span attribution; source scoping. | 5 | 1 |
| Tool permissions | Soundness and refinement; finite checks | Read-only soundness, approval scope, and flag-table coverage. | 9 | 3 |
| Crew catalog total | 39 | 6 |

### II-B Running Example: Permit Ownership

Crew removes a session while turn A holds its permit, then registers a replacement under the same key k . Turn B acquires the replacement’s permit. A later release(k) from A can release B ’s permit, allowing a third turn to execute concurrently with B .

The contract forbids such stale releases. The repaired model establishes mutual exclusion (proof omitted):

```
theorem fixed_P2
    {st : St} {s t u : Nat}
    (h : Steps fixed init st)
    (ht : st.task t = .run s)
    (hu : st.task u = .run s) :
    t = u
```

Steps fixed init st denotes reachability through any finite event sequence under the repaired transition rules; s is a session identity, distinct from its reusable key. At most one task runs per session. The model distinguishes holders, waiters, and permit hand-offs; connecting it to Crew requires the checks below.

### II-C From Intended Behavior to Verification Evidence

The workflow in Figure 1 adds agent-assisted contract recovery and counterexample replay to verification-guided development [2].

Select and model. Agents read documentation, invariants, and callers, selecting tractable contracts. Translations retain relevant distinctions: session identities versus keys, pending versus awakened waiters, and options versus operands. Stateful code becomes a transition system with source mappings and omissions recorded. Models describe implementations; model properties formalize their intended contracts.

Check correspondence. Lean models and imported Python modules receive identical generated inputs exercising stale generations, event sequences, and combinations of options and operands. Queue checks use temporary SQLite stores; command checks invoke real executables. For implementation I , model M , encodings E_{X},E_{Y} , and sampled inputs S , we check

|  | \forall x\in S,\quad E_{Y}(I(x))=M(E_{X}(x)). |  | (1) |

Comparisons include outputs and relevant state after each operation. Mismatches prompt corrections to the model or test driver. Agreement on the sampled inputs does not establish refinement.

Prove or refute. Concurrency models separate operations at asynchronous suspension points. Proofs cover all modeled inputs satisfying their assumptions. A failed proof attempt may reflect a false property, an inaccurate model, or incomplete proof search. Investigation can produce a witness w and checked refutation \neg P_{M}(w) . Finite enumerations are reported as bounded checks.

Reproduce and repair. Directed replay enforces counterexample event orderings on the unmodified implementation. Only observed failures count as reproduced; other traces remain model-level observations. Agents model repairs, prove the contract, and check preservation of unaffected behavior. Repaired-model proofs do not verify production patches.

### II-D Proof Validation

Humans review scope, theorem statements, and findings. Axiom audits permit only propext, Classical.choice, and Quot.sound, never sorryAx. Concrete witnesses demonstrate that the assumptions are jointly satisfiable. Command counterexamples and finite flag checks use native_decide, additionally trusting compilation, and are reported separately. Lean must exit successfully for validation; axiom audits do not establish specification faithfulness.

## III Case Studies in Open-Source KiroCrew

### III-A Scope and Evidence

We examine the correctness of Crew’s core runtime mechanisms by combining formal models with checks against the implementation. Five core models cover Crew’s public Python code [10]: TaskQ, Permits, CronAt, Uniq, and GitFlags. Queue and classifier models describe commit 909e0fc19382; permit and cron models describe 1b91dd96bc36. All use Lean 4.28.0 without external Lake dependencies. Kiro CLI v3 with Claude Opus 5.5 was used to write the models, proofs, and drivers and to run the checks; humans reviewed core contracts and findings. Section V-A reports 14 supplemental models and one additional reproduced finding.

### III-B Task Claims and Write Isolation

Task queues distribute delegated work among workers and record which worker owns each task. Claims must be exclusive, and writes from replaced workers must be rejected. We model store calls as transitions and prove ownership invariants by induction.

Crew’s TaskStore.claim increments the row’s generation. Fenced writes are guarded by a check that the supplied generation matches the current one. The theorem stale_writer_fenced_out excludes older-generation writes after arbitrary modeled operations; claim_exclusive excludes another claim until the row becomes claimable. SQLite differential checks found no mismatches over 20,333 calls in 4,500 sequences. Proofs assume atomic store operations and do not establish exactly-once external effects.

### III-C Session Isolation Across Teardown

A harness must keep concurrent conversation turns isolated even as sessions are removed or replaced. Permits.lean models the key-reuse scenario in Section II, retaining session identities, keys, holders, and waiter states. Counterexamples expose overlapping turns, blocked waiters, and double release.

Directed tests reproduced failures with mock providers and controlled ordering. The randomized driver settles pending operations between events, missing some hand-off interleavings. The repaired model preserves removed sessions’ holder records and handles waiter wakeup and permit transfer. Lean proves ownership and mutual exclusion; waiter progress additionally assumes fairness. Counterexamples exposed gaps in narrower repairs. PR #26128 implemented the repair and was merged on October 30, 2026 [11]; the proof covers the model, not the full patch.

### III-D Cancellation Across Job Lifecycle Transitions

Cancellation must remain effective as a job moves between scheduling, execution, and persistence. CronAt.lean models these transitions, requiring cancellation to prevent future dispatch rather than merely stop current execution.

Jobs marked delete_after_run relied on automatic pausing after a failed execution whose payload had started. Cancellation before the first step or during pre-execution checks left jobs enabled; both failures were reproduced. We reproduced three of six model counterexamples, including one with a slowed disk write. We did not reproduce the remaining three in 5–10 trials each. The repaired model proves cancellation finality and that the payload starts at most once, provided users do not re-enable the job and restarts occur only at modeled points. PR #25130, merged October 29, 2026, disables cancelled one-shots [12]; the modeled repair additionally changes reaper behavior.

### III-E Read-Only Command Classification

Tool permissions govern whether an agent may inspect a workspace or make changes to it. Read-only approval must exclude file writes. Classifier soundness therefore depends on how executables parse options and operands.

In Uniq.lean, treating bare - as an option allowed read-only approval of a pipeline ending in uniq - output.txt, which writes a file. BSD parsing also treats some option-shaped tokens after an input operand as output filenames. Both behaviors were reproduced. The repaired rule is sound for modeled parsing and no more permissive than the original. Differential checks compared 6,300 outputs: three runs of 700 inputs, each comparing operand extraction, full classification, and the BSD write target. These comparisons share inputs and are not independent cases. GitFlags.lean identifies a missing write-flag entry for git blame; coverage is bounded to tested commands and flag spellings for Git 2.50.1.

Artifact. The planned package contains 19 models, manifests of source revisions and assumptions, Crew-only drivers, reproductions, axiom reports, and outputs, checkable without agent inference. Release testing and packaging are pending.

## IV Related Work

### IV-A Harness Revision and Correctness

Methods for agent design and evolution use empirical search over implementations [13, 14]; harness optimizers target context, tools, and execution [6, 7, 8]. Revisions must improve target behavior while preserving other requirements.

Failure diagnosis and regression checks assess observed improvements [15, 16, 17]; KiroTrace separates proposal from acceptance through predefined checks and human review [9]. These do not establish invariants over all event sequences. KiroLean studies complementary formal contracts and replayed counterexamples; optimizer integration remains future work.

### IV-B Proofs and Implementation Evidence

Retrieval, proof search, and modular verification help construct checkable arguments [18, 19, 20, 21]. Benchmarks cover program properties, specification generation, repository-dependent proofs, and implementation-level tasks [22, 23, 24, 25, 26]. Yet generated models can retain structure while changing semantics, as FVSpec shows [27].

Cedar connects executable Lean models and proofs to implementations through differential testing [2, 28]. Aeneas supports verification through functional translation, as demonstrated by the SymCrypt study [29, 3]. Aegis combines translation, differential validation, and proof or refutation for a pure-function Rust corpus [26]. Specification validation remains separate: LeetProof uses testing, while claimcheck assesses faithfulness [30, 31]. KiroLean adds directed replay of violating sequences in asynchronous harness implementations.

### IV-C Runtime Correctness and Memory Trust

Runtime enforcement restricts actions but still requires adequate implementation checks [32, 33, 34].

L3M [35] implements a self-extending runtime directly in Lean 4, with capability-typed extensions and kernel-checked authority, delegation, and event-processing properties. Its guarantees apply to checks implemented in the runtime, under explicit trusted-base and environmental assumptions.

Lean4Agent [36] models workflows and trajectories through FormalAgentLib. Workflow guarantees assume local LLM-step correctness (LLMExec); trajectory analysis combines Lean predicates, external validators, and LLM-as-judge assessments. LeanEvolve uses this feedback to revise workflows. KiroLean instead checks existing Python harness primitives through models, differential tests, and counterexample replay.

PerMIT [37] restricts sensitive-tool arguments to trusted or endorsed values and proves equal protected behavior for coupled executions with equal display transcripts. These provenance and mediation guarantees address untrusted memory. Crew’s ownership and cancellation failures occur even with trusted content; our proofs do not establish poisoning resistance.

## V Discussion and Research Agenda

### V-A Supplemental Memory, Context, and History Audit

The supplemental audit covers fourteen targets in Crew revision 373d2be8eaec: memory (M1–M5), context (C1–C5), and history (H1–H4). All supplemental Lean modules compiled under Lean 4.28.0 with only permitted axioms and no sorryAx. Four groups of probes passed against the pinned, unmodified source using temporary stores and synthetic fixtures, with network access disabled. Each target adds one catalog entry: nine for memory and persistence and five for context, with scoped rather than full end-to-end guarantees.

Persistent memory. Under atomic publication, M1 rejects invalid edit tokens, checks record identities and revisions against the preview on first application, and reuses stored receipts on valid retries. Other proofs cover scope-local lesson replacement with non-aliasing commit keys (M2), consistency between records and indexes and eligibility of recalled records (M3), fixed-population pagination (M4), and record-local retention preserving edit identity (M5). Probes exercised visibility, write failures, retention, and public readers. The implementation’s input validator removes the NUL separator used in M2’s raw-key counterexample, so that witness does not reproduce. These guarantees do not establish retrieval quality.

Context assembly. Proofs cover skill-delivery rollback and resend for settled turns (C1), admission of whole context blocks within budgets measured in Python characters (C2), local span-remapping and character-expansion algebra (C3), exact attribution over a supplied partition (C4), and the intersection of configuration and scope constraints with reader exclusion (C5). Probes covered 4,608 delivery transitions, 2,916 admissions, 441 span pairs, and 72 configuration and scope cases. These guarantees do not cover scanner completeness, provider-token limits, or arbitrary interleavings of asynchronous context building and settlement.

Conversation history. H1 allows each history-window entry to match at most one stored occurrence and preserves the frozen history prefix. H2 covers clearing pending replay obligations at modeled delivery boundaries, after the current session’s replay marker is set and flushed to disk. Further proofs cover disk-revision compare-and-swap for summary publication (H3) and archive-before-publication safety for distinct content (H4). Lean oracles were compared with Python helpers. Cache freshness across writers, crashes before marker setup, and occurrence-preserving archival remain open. The documented live-summary race and duplicate-occurrence refutation are not counted as additional findings.

Additional finding. C2’s omission notice ignores the text it displaces (CTX-C2-F1). Lean proves the undercount formula and a refutation. Through the real ContextBuilder, a 101,355-character input with a 96,410-character allowance retains 96,179 characters plus a 231-character notice: 5,176 characters are removed, but 4,945 are reported. This raises the finding count to six. When little space remains, the notice can exceed its local allowance; this is neither a separate finding nor evidence of provider-token overflow.

Validation records document fixture corrections and the scope of the evidence. The final probes paused the out-of-scope idle-cache timer and stopped fixture-owned workers before cleanup.

### V-B Related Findings Beyond Crew

Exploratory findings in the Kiro agent harness and CLI included confusing UTF-16 code-unit counts with a UTF-8 byte limit, allowing Chinese, Japanese, and Korean text to reach 1.5 times the cap. Other findings concerned different placement of spec-mode rules in live and reloaded sessions, literal approval paths interpreted as globs, and concurrent registration discarding startup updates (module-level reproduction only). These motivate broader study but remain outside the Crew-only counts and artifact.

### V-C Limitations and Next Steps

This single-harness study lacks a matched testing baseline and an independent measure of specification faithfulness, and does not quantify compute usage or human review effort. Supplemental evidence covers selected subcontracts and bounded or directed probes, not uniform end-to-end differential testing. Results establish feasibility and repair adoption, not superiority over testing. Atomic event boundaries, abstract parsing, mock providers, and omitted paths limit the models. Queue tests do not validate atomicity, and unobserved scheduler traces may be rare or infeasible. Model proofs do not certify patches; classifiers are specific to the analyzed revision and platform. Next steps are to release the artifact, review specifications independently, mutate the test oracles, and compare proof-assisted and testing-only workflows under equal budgets.

## VI Conclusion

KiroLean establishes or refutes scoped harness contracts and reports six findings (RQ1). Differential checks supported model–implementation correspondence on sampled inputs, and directed replay confirmed implementation failures (RQ2). Repaired-model proofs informed two merged fixes; counterexamples exposed gaps in narrower repairs (RQ3). Broader effectiveness requires fuller end-to-end coverage, a public artifact, and matched testing baselines.
