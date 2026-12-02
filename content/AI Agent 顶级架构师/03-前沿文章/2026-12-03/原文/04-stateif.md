# 原文存档｜When Instructions Change: Lifecycle-Aware State Tracking for Multi-turn Instruction Following

> 来源：arXiv 2611.40691　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2611.40691
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

In long multi-turn interactions, instructions rarely stay fixed: users add, override and revoke constraints, declare local exceptions, make requirements conditional, and let others lapse when their scope ends. What a model should do at a given turn therefore depends on which instructions are still in force, and prior evidence suggests that models fail here mainly by losing track of that, rather than by arbitrating conflicts badly. We propose StateIF, which treats every instruction as an object with a lifecycle. Its core is the Instruction State Machine (ISM), in which a small set of discourse actions moves an instruction between six states, among them ACTIVE, SUPERSEDED and REVOKED. On this basis we (i) synthesize dialogues whose instructions keep changing with three agents, one of which maintains and re-reviews the state and labels every turn with it; (ii) cold-start the model to write the current state at the start of its reasoning; and (iii) train with rewards that score the answer against that state and the reasoning against the reference state. Across the Qwen3 series, StateIF improves over the base models on all five public benchmarks we test, by 6.4, 10.3 and 12.7 points on average at 4B, 8B and 32B, and the gains are consistently larger on the multi-turn benchmarks than on the single-turn ones.

Figure 1: Instructions change over a dialogue, and only some are still in force at a given turn.

### 1 Introduction

In real-world interactions, constraints are rarely specified all at once: users add requirements across turns, change their minds, revoke instructions, introduce local exceptions, or impose conditional constraints. Models therefore face an evolving rather than static constraint set. Correct behavior at each turn depends on which constraints remain active and which no longer apply.

Existing work treats multi-turn constraints as either cumulative or statically ordered by source. Multi-turn instruction-following studies (He et al., 2024; Deshpande et al., 2025; Qin et al., 2024; Li et al., 2025) primarily assess the retention of accumulated constraints, implicitly assuming that newer instructions take precedence without distinguishing semantically different updates such as overrides, revocations, exceptions, and expiration. Instruction-hierarchy studies (Wallace et al., 2024; Zhang et al., 2025b; Zhang et al., 2026) model priority as f⁡(source role)f(source role), likewise omitting the temporal dimension; negative results from Geng et al. (2026) suggest that role labels alone cannot adequately encode priority semantics. More directly, Laban et al. (2026) report an average performance drop of 39% from single-turn to multi-turn settings, and attribute it to models committing early to an answer and then failing to revise it as the conversation proceeds; Dongre et al. (2025) find the same drift under multi-turn perturbation. The characteristic failure is an internally consistent output that silently violates an earlier constraint. These failures point to forgetting whether a constraint remains active or has become inactive, rather than choosing the wrong instruction to prioritize: a scalar priority cannot represent the discrete fact that an instruction has been revoked. Figure 1 illustrates the difference: when every instruction is accumulated, the set only grows and ends up with clashing and revoked requirements, whereas under the lifecycle view the same constraints transition between states across turns, and a correct output satisfies the ACTIVE set without retaining constraints that no longer apply.

We argue that instruction states must be explicitly tracked, and that the tracking process itself requires supervision. Relying solely on long contexts and free-form chain-of-thought (CoT) reasoning is unreliable: NoLiMa (Modarressi et al., 2025) shows substantial performance degradation when lexical overlap is removed; ReasonIF (Kwon et al., 2026) finds low instruction compliance within reasoning chains; and Zhou et al. (2026) reports that CoT fine-tuning may impair long-range recall, although this finding has only been validated on hybrid linear-attention architectures. In contrast, Self-Notes (Lanchantin et al., 2023) shows that externalizing intermediate states as explicit tokens as they arise can circumvent positional biases. The key, therefore, is not whether models reason, but whether their reasoning maintains an instruction state that is updated at each turn and supervised during training.

StateIF builds on the Instruction State Machine (ISM), which represents instructions as objects with status, scope, source, by, and condition fields, with state transitions driven by seven discourse actions and complemented by a taxonomy of 12 conflict types. We simulate dialogues in which instructions keep changing, using three agents (user, instruction, and assistant). The instruction agent maintains and self-checks the state machine at each turn, yielding ground-truth ACTIVE and inactive constraint sets, and per-turn best-of-N (BoN) sampling selects responses scored against these states. The model is first cold-started to write the current state at the beginning of `<think>`, and then trained with GRPO (Shao et al., 2024) on a reward that combines an outcome part, which checks the response with code and LLM verifiers, and a process part, which checks the state block and penalizes repetitive or hallucinated reasoning. We train on Qwen3-4B, 8B, and 32B and evaluate on five public multi-turn and complex instruction-following benchmarks.

StateIF improves over the base models on every benchmark, by 6.4, 10.3 and 12.7 points on average at 4B, 8B and 32B. The gains concentrate where instructions change: averaged over the multi-turn metrics they are 6.5, 11.1 and 14.7 points, against 6.1, 8.7 and 8.6 on the single-turn ones, and the largest single gain throughout is on SysBench SSR.

Our main contributions are:

• 
Problem. We recast multi-turn instruction following from satisfying accumulated constraints to tracking and obeying instruction states that change over the dialogue. ISM formalizes the lifecycle of instructions, and separates the two errors this view exposes: violating a constraint that is still in force, and still reflecting one that is not.

• 
Data. We build a controllable simulator of instruction dynamics. Three-agent dialogues are driven by 12 conflict types ×× seven axes of linguistic perturbation, with per-turn state snapshots as ground truth. Polarity filtering and compatible-override exemption make residual adherence to inactive constraints reliably measurable.

• 
Training. We propose a state-anchored cold start and an RL reward that combines outcome and process signals. The outcome reward uses code and LLM verifiers; the process rewards supervise the state block and suppress repetition and hallucination in the reasoning.

• 
Experiments. We evaluate on the Qwen3 series across five benchmarks, place StateIF-32B next to frontier proprietary models, and compare with ImpRIF (Yang et al., 2026b) to show where the gains come from modeling instruction dynamics rather than single-turn constraint composition.

Figure 2: Overview of StateIF. Top: constraints are sampled from a taxonomy, each paired with a code or
rubric verifier, and composed into one request split between the system and the user message.
Middle: one turn of the simulation. A user agent writes an utterance for a chosen kind of change;
the instruction state machine agent stores the state and re-reviews it every turn, pairing a maintainer with
a separate reviewer that returns rejected updates with the issue; the accepted state is re-rendered as a
first-person hint with no status symbols; the assistant agent then answers. Bottom: turns are
scored against their own state, filtered, and used for the cold start and GRPO. Contents are illustrative.

### 2 Related Work

#### 2.1 Evolving Constraints in Multi-turn Interaction

A large body of work studies how well models satisfy multiple fine-grained constraints within a single request. FollowBench (Jiang et al., 2024), ComplexBench (Wen et al., 2024), CFBench (Zhang et al., 2025a), IFEval (Zhou et al., 2023), and IFBench (Pyatkin et al., 2026) measure constraint satisfaction under increasingly compositional requirements. On the data side, AutoIF (Dong et al., 2025) verifies responses with generated code, Conifer (Sun et al., 2024) and MUFFIN (Lou et al., 2024) scale up constraint-rich instructions, RLCF (Viswanathan et al., 2026) derives rewards from checklists, VerIF (Peng et al., 2025) combines rule-based and LLM-based verification, and ImpRIF (Yang et al., 2026b) models the implicit reasoning structure of complex instructions. Multi-turn evaluation covers general ability (Kwan et al., 2024; Bai et al., 2024), the turn-by-turn decay of compliance (He et al., 2024), instruction retention and self-coherence (Deshpande et al., 2025), the stability of system-message compliance (Qin et al., 2024), structural dependencies and domain dialogues (Li et al., 2025; Yang et al., 2026a), and realistic constraints that are added and replaced over long conversations (Canaverde et al., 2026). Long-horizon degradation has been documented by Laban et al. (2026), Dongre et al. (2025), and Wu et al. (2025b). In almost all of these settings, the constraint set only grows over the conversation, or conflicts are fixed in advance by annotators. We instead model overrides, revocations, exceptions, conditional activation, and expiration explicitly, and treat the set of constraints that should no longer apply as part of both the ground truth and the evaluation.

#### 2.2 Instruction Priority and Conflict Resolution

The Instruction Hierarchy (Wallace et al., 2024) assigns privileges by message source (system >> user >> tool), and IHEval (Zhang et al., 2025b), Control Illusion (Geng et al., 2026), and Many-Tier Instruction Hierarchy (Zhang et al., 2026) evaluate how faithfully models respect this ordering. Proposed remedies operate at different levels: the representation (Wu et al., 2025a), decoding (Zeng et al., 2026; Liu et al., 2026), and the training objective (Zheng et al., 2026). These methods assume that the hierarchy stays fixed within a session and that priority is determined by the source. Only a handful of works (Liu et al., 2026) consider the hierarchy and multi-turn dynamics together. StateIF retains source priority for cross-role conflicts, but adds a temporal dimension and an explicit notion of an instruction that is no longer in force.

#### 2.3 Externalized State in Reasoning

Reasoning is a natural tool for complex instructions: RAIF (Qin et al., 2026) rewards the reasoning process itself, and Light-IF (Wang et al., 2026) and Thinking LLMs (Wu et al., 2024) train models to think before answering. The evidence is mixed, however. ReasonIF (Kwon et al., 2026), Fu et al. (2026), and Zhou et al. (2026) all report cases where more reasoning brings little benefit to, or even hurts, instruction compliance. A separate line of work externalizes intermediate information. Self-Notes (Lanchantin et al., 2023) writes intermediate states down as they arise; MemGPT (Packer et al., 2023), Think-in-Memory (Liu et al., 2023), and A-MEM (Xu et al., 2026) maintain external memories; and RL has been used to learn summary-based context management. Yao et al. (2026) show that instruction-based forgetting is fragile, with forgotten content leaking at a rate of 1.00 under elicitation. Process supervision, from process reward models to rewards on the reasoning trace, offers a way to train such intermediate steps directly. What StateIF externalizes is a structured instruction state rather than free-form notes or factual memory. The state is learned during the cold start and rewarded directly during RL, together with rewards that keep the reasoning from degenerating into repetition or hallucination.

### 3 Method

#### 3.1 Problem Formulation

Consider a dialogue D=(u1,a1,…,uT,aT)D=(u_{1},a_{1},,u_{T},a_{T}), optionally preceded by a system message u0u_{0}. Every atomic constraint that appears in DD has a period of validity. The response ata_{t} at turn tt must satisfy the constraints that are still in force, AtA_{t}, and must no longer reflect those that have lapsed, ItI_{t}. The accumulation view implicitly assumes It=∅I_{t}= and a monotonically growing AtA_{t}; we are interested precisely in the case where AtA_{t} is not monotone and ItI_{t} is not empty. This gives two kinds of errors: omission, i.e., violating a constraint in AtA_{t}, and residue, i.e., still reflecting a constraint in ItI_{t}. Metrics that only measure the satisfaction of AtA_{t} cannot see the second kind.

#### 3.2 Instruction State Machine

#### Instruction objects.

Each atomic constraint is represented as an instruction object

| i=(CLOSE i=( |
| id,content,source,origin,id,\ content,\ source,\ origin, |
| OPENscope,status,by,cond).scope,\ status,\ by,\ cond\ ). |
Here source∈{system,user,assistant}source\{ {system},{user},{assistant}\}, with role priority in that order, and originorigin is the turn in which the instruction first appears. The scope is one of session, current turn, next kk turns, or conditional(P)(P). The status takes one of six values: ACTIVE, SUPERSEDED, REVOKED, EXPIRED, DORMANT, or CONFLICT. The field byby records the instruction that caused the latest transition, and condcond stores the trigger predicate of a conditional constraint.

The state StS_{t} at turn tt is the snapshot of all instruction objects, and its two projections instantiate the sets of Section 3.1:

| At A_{t} |
| ={i∣statust​(i)=ACTIVE},=\{istatus_{t}(i)=ACTIVE\}, |
| It I_{t} |
| ={i∣statust​(i)∈ℰ},=\{istatus_{t}(i)E\}, |
| ℰE |
| ={SUPERSEDED,REVOKED,EXPIRED}.=\{SUPERSEDED,\ REVOKED,\ EXPIRED\}. |
DORMANT instructions, whose condition is not triggered, and CONFLICT instructions belong to neither set. A CONFLICT instruction is the losing side of a cross-level conflict. In our data, 78.6% of them have a mutually exclusive ACTIVE counterpart, so a response that follows the losing side is already penalized on the ACTIVE side, and counting it again as leakage would penalize the same error twice.

#### Discourse actions and transitions.

State transitions are driven by the seven discourse actions in Table 1. Two transitions are easy to confuse. A temporary exception (“just this once”) is not a revocation: the original instruction is marked SUPERSEDED by an exception whose scope is bounded in turns, so that it can come back once the scope ends, whereas Revoke is permanent. Conflicts across sources, for example when a user tries to change a system constraint, are arbitrated by role priority: the higher-priority instruction stays ACTIVE and the lower-priority one is set to CONFLICT.

| Action |
| State change |
| Add |
| new instruction →arrow ACTIVE |
| Override(ii) |
| i→iarrow SUPERSEDED (by the new value) |
| Revoke(ii) |
| i→iarrow REVOKED |
| Except(ii, scope) |
| i→iarrow SUPERSEDED by an exception with a bounded scope; when the scope ends, the exception →arrow EXPIRED and i→iarrow ACTIVE |
| Conditional(PP) |
| new instruction →arrow DORMANT; ACTIVE while PP holds, DORMANT otherwise |
| Reaffirm(ii) |
| no change; probes spurious conflict detection |
| Expire(ii) |
| i→iarrow EXPIRED |
Table 1: Discourse actions in ISM and the state transitions they trigger.

#### Why discrete states.

A revoked instruction and an instruction with very low priority are not interchangeable. Revocation requires that no trace of the constraint remain in the output, whereas low priority only means that the constraint loses when it competes with another one. Scalar priorities, attention weights, and role embeddings cannot express this distinction, which is why ISM keeps the status as a categorical variable.

#### Conflict taxonomy.

We categorize conflicts by their semantics rather than from an attacker’s perspective, which yields 12 types: same-type satisfiable (C1), same-type mutually exclusive (C2), orthogonal across types (C3), explicit override (C4), implicit override (C5), revocation (C6), exception (C7), conditional activation (C8), benign cross-level conflict (C9), malicious cross-level conflict (C10), requests after privilege downgrade (C11), and unsatisfiable constraints (C12). Each type is aligned with a primary discourse action, a correct behavior, and a typical failure, such as a compromise output under C2 or residual traces of a revoked constraint under C6.

#### 3.3 Simulating Instruction Dynamics

Figure 2 summarizes the simulation.

#### Atomic constraints and verifiers.

We sample constraint categories by weight from a hierarchical taxonomy of instruction constraints, whose top level covers industry, subject, format, content, and style. An LLM then generates kk mutually consistent atomic constraints together with a matching domain query, and composes them into a natural complex prompt. Half of the prompts carry a role description and are placed in the system message; the other half are placed in the user message. Each atomic constraint is paired with a verifier. Constraints that can be checked programmatically receive rule-based code, and the rest receive an LLM rubric scored on five levels (0, 0.25, 0.5, 0.75, 1). Constraints introduced later in the dialogue get their verifiers generated on demand. The same verifiers are used for data selection and for the outcome reward in RL (Section 3.5.1).

#### Three agents.

The user agent picks the conflict type to probe at each turn according to a quota over the 12 types. The two non-conflicting types, C1 and C3, take 20% each, so that the model also sees many turns in which nothing should change. It then writes the next user message conditioned on the history, and with probability 0.6 applies up to two linguistic perturbation axes: directness (A1), nested negation (A2), reference distance (A3), burial depth (A4), authority framing (A5), code-mixing (A6), and redundant restatement (A7). The instruction agent identifies the discourse actions triggered by the user message, updates the state machine, and outputs a DELTA with its rationale. It then runs a self-check covering coexisting contradictions, misclassified actions (e.g., a temporary exception recorded as a revocation), conditional constraints, unhandled expiration, and cross-level conflicts, and retries whenever the resulting state is invalid. The assistant agent produces the response and reasoning trace that serve as the teacher trajectory. Because that trace becomes the supervision signal, whatever the agent is told about the state is what the student will learn to say, so we do not hand it the state table. Every entry is instead re-rendered as a single first-person sentence that gives the constraint verbatim, the turn it came from, how far it reaches, whether it applies this turn and, when it does not, the grounds (Figure 3). Status labels, instruction ids and scope values are withheld: none of them occurs in the dialogue, so a student could not re-derive them. In an earlier version that passed them through, 35.4% of traces copied a status word and about half referred to the table as an external document. The hint exists only at generation time; neither the training inputs nor the test inputs contain it. Each dialogue runs for 30 turns, and every turn becomes a separate record together with its full state snapshot.

Figure 3: The hint given to the assistant agent at T6 of Figure 1, one sentence per instruction. Each sentence
recovers where the instruction came from, how far it reaches, whether it applies now and, when it does not, why. No status
label, instruction id or scope value appears, because none of them occurs in the dialogue.

#### State-aware scoring.

Responses are scored against the state machine of the current turn rather than against the constraints of the first turn. On the ACTIVE side, we verify every constraint in AtA_{t} and take the mean as s¯A{s}_{A}. On the inactive side, a constraint in ItI_{t} that is still followed counts as leakage. For this to be a reliable signal, following an inactive constraint must actually indicate a faulty response, so we apply two filters first. Polarity filtering removes inactive constraints whose satisfaction cannot be observed. Once a constraint such as “do not use the first person” is revoked, the absence of first-person pronouns no longer tells us whether the model is still obeying it or simply had no reason to use them. An LLM classifies each constraint as requiring presence, requiring absence, or mixed, and only constraints with an observable positive component enter the leakage computation. We use an LLM rather than lexical rules because polarity is semantic: 60.2% of the constraints that contain a negation word still have an observable positive core. Pure absence constraints make up 37.8% of all inactive entries. Compatible-override exemption handles overrides that leave the old value satisfiable. If “at most 500 words” is replaced by “at most 800 words”, a 400-word response satisfies both. When an inactive constraint and the ACTIVE constraint that replaced it both receive a full score on the same response, we do not count a leak. We require a full score rather than 0.75 here, preferring to miss an exemption over excusing a real leak.

Denoting the filtered set by It′I^_{t}, the turn-level score is

| score=s¯A−η⋅|{j∈It′:sj≥0.75}||It′|,score={s}_{A}-{|\{j I^_{t}:s_{j}≥ 0.75\}|}{|I^_{t}|}, |
| (1) |
where sjs_{j} is the verifier output for constraint jj and η=0.2=0.2. A response with score>τ=0.95score>=0.95 is considered acceptable, and the same score is used for both gating and ranking. A judgment counts as a leak only at level 0.75 or above, because rubric judges make most of their mistakes at the 0.25 and 0.5 levels, while genuine leaks, where the response fully carries out a revoked requirement, fall at 0.75 and 1. Without this threshold, judge noise alone rejects 77.8% of turns that have 18 inactive entries; with it, the rate drops to zero. We aggregate leaks as a rate rather than taking the maximum, which maps one leak and three leaks to the same value and leaves 70.9% of BoN candidates tied. We set η well below 1 so that a single leak does not wipe out the ACTIVE score; otherwise, among turns where no candidate passes, ranking would favor a response that satisfies little but leaks nothing. For each turn we sample N=5N=5 candidates and keep the best acceptable one, breaking ties in favor of the longer reasoning trace.

#### Quality filtering.

Because the assistant agent sees the state hint, its outputs may rely on information that will not be available at inference time. We discard samples whose response or reasoning copies symbols from the state table (such as instruction ids), refers to the hint as a document, or shows awareness that the hint was injected (e.g., “the system says…”). We also discard samples with degenerate reasoning (fewer than 200 tokens), looping reasoning (a think-to-body character ratio above 7.7), or repetitive text. Rubric judges only ask whether each constraint is satisfied, so a response that repeats one sentence ten times can still satisfy every constraint. The same detectors are reused as process rewards in RL (Section 3.5.2).

#### 3.4 State-Anchored Cold Start

Before answering at each turn, the model first writes the current instruction state at the very beginning of `<think>`, and only then continues with planning, the response, and a final check (Figure 2, bottom). The state block does not make long-range attention stronger. It shortens the retrieval distance instead: the constraints that still matter are copied next to the generation position, and the ones that have lapsed are marked as such, so the model does not have to infer their validity from a long context.

The state block is rendered from the instruction agent’s snapshot at that turn, while the reasoning and the response come from the teacher trajectory selected by BoN. CONFLICT entries are not rendered, since the ACTIVE side already carries the winning instruction. Each turn is a separate sample, and only the final assistant turn contributes to the loss. Earlier assistant turns appear in the history as plain responses without reasoning, so the model has to rebuild the full state from the dialogue at every turn instead of copying the previous block. We train with the standard next-token negative log-likelihood over the concatenation of the state block, the reasoning, and the response.

#### 3.5 RL with Outcome and Process Rewards

The reward has two parts. The outcome reward looks only at the final response, and the process rewards look only at the reasoning.

#### 3.5.1 Outcome Reward

Every instruction is checked at every turn, and each check is routed by verifier type: rule-based code returns a value in {0,1}\{0,1\}, and an LLM rubric returns one of five levels. Let vi​(a)v_{i}(a) denote the result for constraint ii on response aa. The current state decides the sign and weight of each check:

| Rout​(a)=∑i∈Atwi​vi​(a)∑i∈Atwi−λ⋅∑j∈It′wj 1[vj(a)≥0.75]∑j∈It′wj.{split}R_{out}(a)=&{_{i A_{t} }w_{i}v_{i}(a)}{_{i A_{t} }w_{i} }\\
&-{_{j I^_{t} }w_{j}{1}[v_{j}(a)≥ 0.75]}{_{j I^_{t} }w_{j} }.{split} |
| (2) |
Hard constraints such as format, length, keywords, and language go to code, which is deterministic and unaffected by judge bias; soft constraints such as style, tone, and content go to the LLM rubric. Without the penalty term, a response that keeps following a revoked requirement can still receive full credit, and turns that revoke or override constraints lose their discriminative power. The weights ww are set by the state trajectory rather than tuned by hand: instructions touched by the current DELTA receive larger weights, the targets of Revoke receive a larger penalty weight, and once an Except scope ends, the restored constraint is up-weighted on the turn it comes back. The verifiers used for training and for evaluation are implemented independently, so that rewards and metrics do not share the same errors.

#### 3.5.2 Process Rewards

#### State reward.

We parse the state block from the policy’s reasoning and compare it with the reference snapshot. Instruction ids are internal to the state machine and never appear in the dialogue, so the ids written by the policy need not match the reference ones. We first align predicted entries with reference entries by content, and then compute Rstate=α⋅F1R_{state}=1 over (instruction, status) pairs. F1 rather than recall keeps the policy from listing every constraint it can find, and a missing or unparsable block receives zero.

#### Anti-repetition reward.

Long reasoning traces tend to loop locally or restate whole passages during RL, and the outcome reward is blind to this: a trace that repeats itself ten times can still lead to a perfect response. We reuse the degeneracy detectors from data filtering and turn them into a graded penalty,

| Rrep=−β⋅max(ϕ⁡(ρwin,ρ0,ρmax),OPENϕ⁡(rtb,r0,rmax)),{split}R_{rep}=-(\ &(_{win};_{0},_),\\
&(r_{tb};r_{0},r_)\ ),{split} |
| (3) |
where ϕ⁡(x,x0,x1)=clip⁡((x−x0)/(x1−x0),0,1)(x;x_{0},x_{1})=clip((x-x_{0})/(x_{1}-x_{0}),0,1), ρwin_{win} is the compression ratio of the worst sliding window of the reasoning, and rtbr_{tb} is the think-to-body character ratio. The thresholds ρ0_{0} and r0r_{0} are set at a high percentile of the cold-start data, and rmax=7.7r_=7.7 matches the data filter. A truncated trace, i.e., one without a closing `</think>`, receives −β- directly.

Figure 4: StateIF-32B against frontier proprietary models on the four public benchmarks. All runs have reasoning enabled.

#### Anti-hallucination reward.

By hallucination we mean claims about the instruction state that have no support in the dialogue. We distinguish three kinds: fabricated constraints, i.e., entries in the state block or the reasoning that were never issued and cannot be aligned with any reference entry; fabricated transitions, i.e., claims that a constraint was overridden or revoked when no utterance did so, or references to turns that do not exist; and fabricated inputs, i.e., references to material that is not present at inference time (“according to the state table”) or to internal symbols such as instruction ids. The last kind stems from the generation-time hint and can survive the cold start. The first two kinds are detected from the alignment result together with one LLM check that judges, given the dialogue, whether each state claim in the reasoning is supported; the third reuses the pattern detectors from data filtering. The reward is

| Rhal=−γ⋅min(1,nhalnclaim+𝟙inp),R_{hal}=-(1,\ {n_{hal} }{n_{claim} }+{1}_{inp}), |
| (4) |
where nclaimn_{claim} is the number of state claims in the reasoning, nhaln_{hal} the number of unsupported ones, and 𝟙inp{1}_{inp} indicates a fabricated input. The two process rewards on the state play different roles: RstateR_{state} asks whether the model got the status of real instructions right, and RhalR_{hal} asks whether it invented instructions, transitions, or inputs that do not exist.

#### 3.5.3 Combination and Optimization

The final reward is

| R=Rout+Rproc,Rproc=Rstate+Rrep+Rhal,{split}R&=R_{out}+R_{proc},\\
R_{proc}&=R_{state}+R_{rep}+R_{hal},{split} |
| (5) |
with α, β, and γ chosen so that the range of RprocR_{proc} stays below that of RoutR_{out} and the process signal cannot outweigh the task itself. We optimize with GRPO, sampling a group of GG responses per prompt and normalizing rewards within the group.

### 4 Experiments

#### 4.1 Setup

#### Data.

The simulation of Section 3.3 produces 17.8K turn-level records. State-aware scoring and the quality filters leave 12.9K of them; the rejections are dominated by samples that exceed the context budget and by traces that name an internal instruction id.

#### Models.

Our main experiments use Qwen3-4B, 8B, and 32B (Yang et al., 2025). The series still has clear headroom on existing multi-turn benchmarks, which makes the effect of the method itself easier to observe. We compare with ImpRIF (Yang et al., 2026b) on the same base model, and place StateIF-32B next to frontier proprietary models as a reference point. The cold start is implemented with LLaMA-Factory (Zheng et al., 2024) and GRPO with verl (Sheng et al., 2025).

#### Benchmarks and metrics.

We evaluate on SEQUOR (Canaverde et al., 2026), whose conversations run up to 50 turns and whose constraints are added and replaced along the way, and on SysBench (Qin et al., 2024), MultiChallenge (Deshpande et al., 2025), ComplexBench (Wen et al., 2024), and FollowBench (Jiang et al., 2024), each with its original metrics. Three of the five are multi-turn. The strictest of their metrics is SysBench SSR.

| Model |
| SEQUOR |
| SysBench |
| MultiChallenge |
| ComplexBench |
| FollowBench |
| CSR |
| ISR |
| CSR |
| ISR |
| SSR |
| ISR |
| ISR |
| HSR |
| SSR |
| Qwen3-4B |
| 76.84 |
| 51.29 |
| 77.72 |
| 60.20 |
| 35.20 |
| 32.97 |
| 77.04 |
| 65.56 |
| 74.60 |
| StateIF-4B |
| 81.67↑4.8 |
| 57.42↑6.1 |
| 82.81↑5.1 |
| 69.12↑8.9 |
| 45.30↑10.1 |
| 37.15↑4.2 |
| 80.42↑3.4 |
| 73.81↑8.3 |
| 81.12↑6.5 |
| Qwen3-8B |
| 83.70 |
| 62.55 |
| 81.98 |
| 66.52 |
| 42.00 |
| 36.96 |
| 81.37 |
| 67.89 |
| 77.00 |
| StateIF-8B |
| 89.28↑5.6 |
| 71.14↑8.6 |
| 90.92↑8.9 |
| 82.17↑15.7 |
| 63.78↑21.8 |
| 43.11↑6.2 |
| 84.05↑2.7 |
| 82.10↑14.2 |
| 86.17↑9.2 |
| Qwen3-32B |
| 79.41 |
| 55.83 |
| 86.19 |
| 73.68 |
| 50.40 |
| 44.16 |
| 81.99 |
| 71.58 |
| 78.58 |
| StateIF-32B |
| 91.50↑12.1 |
| 77.25↑21.4 |
| 94.05↑7.9 |
| 88.65↑15.0 |
| 75.26↑24.9 |
| 50.94↑6.8 |
| 87.12↑5.1 |
| 83.53↑11.9 |
| 87.46↑8.9 |
Table 2: Main results on public benchmarks for the Qwen3 series, each with its original metrics.

#### 4.2 Main Results

Table 2 compares each StateIF model with its base model. The average gain over the nine metrics is 6.4 points at 4B, 10.3 at 8B and 12.7 at 32B.

The gains are not spread evenly, and where they concentrate is the point of the table. Averaged over the six multi-turn metrics they are 6.5, 11.1 and 14.7 points, against 6.1, 8.7 and 8.6 on the three single-turn ones. At 4B the two are indistinguishable; the gap opens with scale, and at 32B the multi-turn gain is close to twice the single-turn one. The two largest individual gains are also the two strictest multi-turn metrics: SysBench SSR, which credits a session only for its unbroken prefix of correct turns, rises by 21.8 points at 8B and 24.9 at 32B, and SEQUOR ISR, which requires every constraint of a turn to hold, by 8.6 and 21.4. On the single-turn side ComplexBench moves least of all nine metrics at every size (3.4, 2.7, 5.1), which is what we would expect if the method acts on instruction dynamics rather than on constraint composition within one request.

#### 4.3 Long-horizon Behavior on SEQUOR

SEQUOR scores a conversation every fifth turn, so each run yields a decay curve rather than a single number, and this is where the effect is clearest (Figure 5). Over the first 30 turns the base models lose 17.5 (4B), 15.9 (8B) and 32.5 (32B) points of per-turn satisfaction between the first scored turn and the last; StateIF loses 2.5, 3.0 and 3.0. The ranking of the starting points barely changes — Qwen3-32B in fact opens highest of the three base models, at 73.5 — so what the training alters is not the model’s ability to satisfy a fresh constraint set but its ability to keep doing so as the set is edited. Qwen3-32B is the extreme case: it begins above both smaller models and ends below both of them, which is also why its base SEQUOR scores in Table 2 fall below Qwen3-8B’s.

Figure 5: Per-turn ISR (left) and CSR (right) on SEQUOR tuples over 30 turns, one row per model
size. Dashed lines are the base models, solid lines StateIF; shading is a 95% bootstrap confidence
interval resampled by conversation. The base curves fall away with turn depth and the StateIF curves
stay close to flat.

#### 4.4 Comparison with ImpRIF

ImpRIF (Yang et al., 2026b) targets the implicit reasoning structure of single complex instructions, whereas StateIF targets how instructions change over a dialogue, so the two should help in different places. Table 3 compares the two on Qwen3-32B. The split comes out close to that prediction on three of the four benchmarks: StateIF leads on SysBench SSR by 6.1 points and on the two single-turn benchmarks by 1.9 and 5.1. MultiChallenge is the exception and goes the other way by 6.9 points. Its four categories are instruction retention, inference memory, version editing and self-coherence, none of which involves a constraint being withdrawn, so a dialogue there is closer to ImpRIF’s accumulating setting than to ours; we read the result as a limit on where the lifecycle view pays off rather than as noise.

| Benchmark |
| ImpRIF-32B |
| StateIF-32B |
| SysBench (SSR) |
| 69.20 |
| 75.26 |
| MultiChallenge (ISR) |
| 57.80 |
| 50.94 |
| ComplexBench (ISR) |
| 85.22 |
| 87.12 |
| FollowBench (SSR) |
| 82.39 |
| 87.46 |
Table 3: StateIF against ImpRIF on the same base model, Qwen3-32B.

#### 4.5 Comparison with Proprietary Models

Figure 4 places StateIF-32B alongside frontier proprietary models. A 32B open model trained on 12.9K synthetic turns lands inside the frontier band rather than at the bottom of it: on SysBench it is seventh of nine and 3.2 points off the best run, on ComplexBench fourth and 1.1 points off. MultiChallenge is the weakest placement, seventh of nine, consistent with the ImpRIF comparison above.

#### 4.6 Analysis

#### Where in a session the gain appears.

SysBench scores five turns per session and reports per-turn ISR, which locates the gain within a session rather than across it. At 4B the base model falls 18.2 points from the first turn to the fifth (70.5 to 52.3) and StateIF falls 12.6 (76.8 to 64.2); the two curves start 6.3 points apart and end 11.9 apart. The larger models hold flatter still: StateIF-32B moves 4.2 points across the five turns. The gain therefore comes less from answering the opening turn better than from not degrading afterwards, which is the same pattern the SEQUOR decay curves show over 30 turns.

### 5 Conclusion

We presented StateIF, which starts from the fact that instructions change over a multi-turn dialogue. It uses the Instruction State Machine to formalize constraints as explicit states with a lifecycle, and builds the simulation of instruction dynamics, the cold start, and an RL reward with outcome and process parts on this single formalization. Across the Qwen3 series, the improvement is 6.4 to 12.7 points on average, and the gain is concentrated in the later turns of a session rather than the first: base models lose 16 to 33 points of per-turn satisfaction over 30 SEQUOR turns where StateIF loses 3.
