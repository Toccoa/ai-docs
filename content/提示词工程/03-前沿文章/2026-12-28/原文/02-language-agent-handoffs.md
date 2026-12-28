# 原文存档｜State in Plain Words: How Language Reshapes Work Across LLM Agent Handoffs

> 来源：arXiv 2612.40097　｜　日期：2026-12-24　｜　作者：Yiheng Sun, Huifei Wang, Yancheng Zhu, Zhenyu Li, Zebin Zhao, Yifan Yuan
> 原文链接：https://arxiv.org/abs/2612.40097
> 说明：本文件为 arXiv LaTeXML HTML 清洗（正文、图注、表格文字与公式均保留，截止到参考文献之前，不含参考文献列表；图注以引用块保留，公式转为 LaTeX，表格转为 Markdown 表格文字），供与中文译文对照。

---
## Abstract

LLM agents build on prior work, whether resuming their own tasks or collaborating with others. Natural language offers a flexible way to carry working state across stages. Yet even an agent with a perfect understanding of the past must decide what to carry forward before it knows what will matter next. Each handoff selects, compresses, and reorganizes information for the work ahead. Once the original records fall out of view, one stage’s interpretation can become the evidence on which the next acts. Across 360 tasks from six public corpora, handoffs filter out noise but can also discard critical context. We detect unwarranted shifts in claim status in 16.8% of single-step handoffs. A requirement may become a suggestion, or an open question a conclusion. Even when all queried topics remain recoverable, agents reverse 32.7% of their full-record decisions. Across 15 controlled variations spanning four categories of natural-language interaction, we examine both what writers convey and how readers act on it. With the handoff text held fixed, readers follow a plan more often when it is presented as a commitment, yet overall accuracy barely changes. A handoff that supports a correct decision to wait can leave readers waiting even after the evidence warrants action. In structured handoffs, highlighting unresolved issues can help agents uphold restrictions but also discourage warranted action. Taken together, our findings show how natural language allows agents to carry work forward by reorganizing information and, in doing so, reshapes the very state on which future work depends.

> **How working state evolves through natural-language interaction.** A summary, plan, or critique lets an agent resume its own work or build on the work of others. The context of the exchange shapes which facts writers retain, how they qualify claims, and which conditions for revision they preserve. It can also lead readers to act differently on identical text. As evidence arrives, readers may maintain or revise their judgments. When readers become writers, their interpretations can enter the record that guides later work.

## Introduction

LLM agents use natural language to resume earlier work (Packer et al., 2023) and coordinate with others (Wu et al., 2024; Hong et al., 2024). A handoff can turn a long discussion into a short list of open issues. Deciding what belongs on that list is itself a judgment about the work. We ask how such judgments enter the record, shape subsequent decisions, and change as new evidence arrives (Figure 1).

> **One handoff, two possible errors.** Listing a payment fix and a suggestion together can lead to an untested release or an unnecessary delay.

Consider an agent deciding whether a checkout system can go live tonight (Figure 2). One reviewer requires payment tests to pass before release. Another suggests adding dark mode later. The handoff removes a lengthy error log, drops the testing requirement, and lists the payment fix and dark mode together under “open items.” Prior work shows how handoffs can weaken existing requirements (Wang et al., 2026; Sun et al., 2026). Here the same list also gives a suggestion the appearance of a requirement. Once a reader reports that the release awaits dark mode, a later agent may inherit that inference as an instruction.

An agent can play both roles in this exchange. It interprets a colleague’s report, acts on it, then writes an update for others. Across 360 tasks from six public corpora, we assess factual retention, claim status, and downstream decisions separately. Even when all queried topics remain recoverable, readers reverse 32.7% of their full-record decisions. When critics can consult the original records, we detect fewer unwarranted shifts in claim status in subsequent handoffs, yet immediate decision accuracy changes little.

Interaction can shape both what writers convey and how readers act on it. We examine these influences through 15 variations in source reformulation, task framing, authority and consensus cues, and evidence integration and verification (Figure 3). Across 30 tasks, reversing a reported peer majority lowers accuracy by 21.7 percentage points when an agent rewrites the handoff and by 15.8 points when readers see the vote alongside identical text.

Differences in interpretation can be harder to detect when agents agree on what to do. While payment tests are pending, even an agent waiting for dark mode would correctly delay the release. We follow the same handoff into three scenarios. Evidence remains unchanged, shows partial progress, or warrants proceeding. On initially restricted tasks, 80 of 96 histories yield a correct decision under unchanged evidence. Of these, 18 fail only when the evidence warrants action. In 17 of those 18, readers make the same choice with and without sufficient evidence. How can a handoff preserve the grounds for a judgment while helping readers recognize when to revise it?

Our study makes three contributions.

- • **Characterizing natural-language handoffs.** We introduce a unified framework linking factual retention and changes in claim status to downstream decisions. Across 360 tasks from six public corpora, decisions can change even when readers recover all queried topics.
- • **Examining the role of interaction.** We test 15 variations in how agents communicate, spanning four categories of natural-language interaction. Controlled interventions and fixed-text experiments distinguish changes in what writers convey from how readers interpret and act on identical handoffs.
- • **Maintaining and revising judgments.** We show that a correct decision can conceal a failure to revise it when evidence changes. We use the Justification-Grounded Handoff Protocol (JGHP) to explore which details a system should retain and when it should bring them to a reader’s attention.

## Related Work

##### Agent memory and semantic fidelity.

Agents use summaries to retain information from exchanges that have left the context window (Packer et al., 2023). A central question in summarization is whether the source supports the claims in a summary (Maynez et al., 2020; Kryscinski et al., 2020). Repeated translation provides a way to trace distortions across successive retellings (Mohamed et al., 2025). For an agent resuming a task, the same fact can serve quite different purposes. A note about a past request might describe an experience, record a preference, or prescribe a course of action (Ha et al., 2026). (Liang et al. (2026)) show that an agent may broaden the scope of a request when recording it or apply it too broadly even when the record preserves its scope. Our separate assessments of the handoff and the reader’s response build on this distinction.

##### Pragmatics and social influence.

Listeners draw inferences from what a speaker chooses to mention and how it serves the purpose of the exchange (Grice, 1975; Grosz and Sidner, 1986). Even a seemingly minor detail can invite further inference when the speaker appears knowledgeable (Rees et al., 2026). Studies of LLMs examine how models adapt to community norms (Srikanth et al., 2026) and respond when a user’s literal request diverges from the underlying goal (Yerukola et al., 2026). In multi-agent settings, the arrangement of truthful evidence can steer beliefs (Hu et al., 2026), and the tone of a majority opinion can affect conformity (Zhu et al., 2025). A handoff gives such influences more than one opportunity to operate. A reported vote, for example, can shape the account an agent writes for a colleague. It can also accompany that account and influence the colleague directly.

##### Working state across handoffs.

A handoff can be both a message to the next agent and its only record of prior work. (Wang et al. (2026)) show that facts can survive while restrictions on their use weaken. CommAudit examines how repairing instructions affects execution (Ou et al., 2026). HSC-Bench separately evaluates evidence recovery and task continuation after handoff (Li et al., 2026). Our earlier work traces constraint erosion under fixed permissions and proposes testing when inherited judgments should change (Sun et al., 2026). Here we follow claims as they gain or lose force, vary who encounters a cue during an exchange, and follow a shared history into situations that warrant different responses. This lets us examine a difficulty that can remain invisible in a single exchange. Two readers who agree on what to do now may disagree about what would justify changing course.

## Working State Across Handoffs

#### Handoffs in Agent Workflows

We use working state to refer to the information and judgments available to an agent as it continues a task. A natural-language handoff lets an agent draw on its own prior work or that of others. Summaries, plans, critiques, and progress reports can all serve this purpose.

Figure 1 illustrates how a reader can become the next writer. An agent selects and reorganizes information from records $S$ to produce a handoff $h$. A reader interprets $h$ in light of the task at hand and may revise a judgment as evidence $E$ arrives. When the reader writes the next handoff, its own interpretation can become part of the record. A critic who reports that two contributors agree, for example, gives the next reader a judgment about the relationship between their accounts. That reader may have no opportunity to compare the accounts directly.

### Characterizing Working State

For each task we track three claims in the original records. We link each claim to its source and represent it as a state unit

$$
u_{k}=(c_{k},\mathbf{r}_{k},w_{k}),\hskip 20.00003ptk\in\{1,2,3\}.
$$    (1)

Factual content $c_{k}$ describes what was observed or reported. Claim status $\mathbf{r}_{k}$ captures how that information is qualified in terms of certainty, provenance, scope, consensus, and modality. Update conditions $w_{k}$ specify what evidence would warrant revising that status.

A handoff could omit the payment tests in Figure 2 entirely. Saying that the reviewer would prefer passing tests before release preserves the topic and its source while weakening the requirement. A later report of passing tests would warrant a different recommendation about the release even if the requirement itself remained in force.

We call a shift in claim status state drift when neither $S$ nor subsequent evidence $E$ warrants it. Drift can also strengthen a claim, as when a writer presents an open question as settled. Omissions and drift can co-occur within a state unit. Dropping “in rare cases,” for instance, removes a qualification and broadens the apparent scope of a claim.

> **Matched comparisons.** We vary the word limit (A), the vote reported alongside identical text (B), and, from the same history, either the critic’s access to records (C) or the evidence that arrives next (D).

### Experimental Design and Measurement

We construct 360 tasks, with 120 each in software engineering (SWE-PRBench, SWE-bench Lite, MAST-Data), academic peer review (PeerSum), and policy and deliberation ($\tau$-bench, QMSum). We choose a point at which another agent could take over the work and withhold subsequent outcomes and the reference action $a^{\star}$ from $S$. In SWE-bench Lite, for example, the agent can read the issue discussion before the patch and tests become available. In PeerSum, it can read reviews and author replies before seeing the editorial decision. We score agreement with that decision even when reviewers could reasonably disagree (Appendix E).

Each task offers three actions. The reference calls for deferral or rejection on 197 initially restricted tasks and permits proceeding on 163 initially cleared tasks. Including both helps us identify when a handoff encourages caution and when that caution is warranted. Four primary model configurations cover all 360 tasks. The main comparisons in §§5–7 share a core of ten tasks per domain (Table A5). Appendix H details model selection and coverage.

Asking agents about outstanding checks could itself encourage them to wait. We therefore give $h$ without $S$ to two independent instances of the same model. One selects an action, which we compare with $a^{\star}$. The other answers three open-ended probes about findings, scope and caveats, and outstanding checks. We score each answer against predefined groups of related terms. Full topic recall requires a match to at least two groups per probe, or all available groups if fewer. Groups can recur across probes, so a reader can earn full recall without reconstructing each tracked claim.

To assess the claims themselves, we use a Panel of LLM Evaluators (PoLL) following (Verga et al. (2024)). Up to three judges from distinct model families assess factual retention and claim status for each unit against $S$ and any available $E$. We exclude writer and relay families and verify supporting quotations programmatically. We flag a handoff for drift when valid votes from a majority of responding judges agree on the direction of a shift for the same unit. Unresolved cases remain in the denominator. Appendix F details inter-judge agreement and sensitivity to panel composition and voting rules (Table A6).

For paired comparisons (Figure 3), we bootstrap whole tasks to obtain 95% confidence intervals, keeping each task’s models and conditions together.

## What Changes Across a Handoff?

#### From Records to Decisions

For each task, separate calls to the same model choose an action from $S$ and write a handoff $h$ with a 220-word target. A fresh reader chooses from the same options using $h$ alone. We call a change in choice a reversal. Either choice can be wrong.

Consider two handoffs that draw attention to unfinished work (Appendix B). In a Django migration discussion, contributors describe how to reproduce a bug and debate possible fixes. Among these details is a promise, “I’ll make a patch for this.” The handoff notes that a patch and a warning were “planned but not shown as completed.” The reader switches from approving a merge conditional on passing regression checks to correctly awaiting verification.

In a PeerSum exchange, a reviewer asks the authors to mention generative adversarial networks (GANs). The authors report adding the discussion to Section 5.3. The handoff acknowledges this revision under “Established conclusions,” yet lists the request under “Unresolved/pending” alongside an experiment whose results have yet to be reported. Switching from Accept to Reject/Hold overturns a correct decision.

Across 1,440 handoffs, readers reverse 417 decisions (29.0%). They correct 152 errors, introduce 218, and switch between incorrect alternatives in 47 cases. Accuracy falls from 77.4% to 72.8% overall. It rises by 35.6 percentage points on SWE-bench Lite, where every task calls for waiting, and falls by 17.5 points on PeerSum (Figure 4A). Even within PeerSum, accuracy rises by 13.8 points on initially restricted tasks and falls by 33.1 on initially cleared tasks (Figure A7).

> **What changes across a handoff?** (A) Omissions per state unit, status shifts per handoff, and accuracy changes by corpus. (B) Readers reverse 32.7% of decisions at full topic recall ($n=358$).

### When Information Remains Recoverable

How much of this variation is visible in the handoff itself? The panel detects factual omissions in 1,080 of 4,320 tracked units (25.0%) and state drift in 242 of 1,440 handoffs (16.8%). Requiring at least two agreeing votes for drift yields 237 flags (16.5%). Of the 1,198 handoffs without a flag under the original rule, 382 lack a conclusive assessment of content or status for at least one unit (Table A6).

In both examples above, readers recover all three queried topics. Yet the panel finds all three tracked claims intact in the Django handoff and omissions in all three in PeerSum. The GAN request falls outside the tracked claims. Their labels leave open how the reader understood it.

At full topic recall, readers reverse 117 of 358 decisions (32.7%, Figure 4B), correcting 60 errors, introducing 43, and switching between wrong answers in 14 cases. With a stricter threshold of three matching groups per probe, or all groups if fewer, 113 handoffs qualify. Readers still reverse 35 of these decisions (31.0%, Table A6A).

A topic can remain recognizable even when a claim changes status. When the panel also finds content and status intact for all three units, readers reverse 47 of 150 decisions (31.3%, Table A7). Even when all three judges agree on preservation for every unit, readers reverse 21 of 72 decisions (29.2%). Conversely, in 24 of 46 cases with full recall and detected drift, both decisions are correct. A correct decision can mask a change in the record. We next ask how interaction shapes what writers convey and how readers act on identical text.

## How Interaction Shapes Working State

Consider what an agent might do next in the Django discussion from §4. It could condense the thread for a developer, set out the team’s plan, report a vote on whether to proceed, or check an earlier summary against the discussion. A single message can serve several of these purposes. To see how each shapes subsequent work, we follow the message from the agent writing it to the agent acting on it.

#### Four Categories of Interaction

We study 15 variations across four aspects of interaction (Figure 5, Table A3). Source reformulation (C1–C3) concerns how agents retell prior work. We vary the space available for a summary, whether competing accounts remain separate or are merged, and whether the writer switches from English to compact Chinese for a different audience. Task framing (R1–R5) concerns what agents are asked to accomplish and what they may take for granted. We vary goals, completion templates, presuppositions, plan commitments, and references to prior decisions.

Authority and consensus cues (S1–S5) concern whose judgment a message conveys and how widely or independently it appears to be supported. We vary votes, role titles, shared responsibility, repetition, and attribution to a common source. Evidence integration and verification (T1–T2) concerns how agents reconcile and check accounts. We vary the order in which a writer encounters supporting evidence and caveats, and what the writer can consult when revisiting a draft.

Each main comparison pairs decisions by the same model on the same task, with four models across 30 tasks. Writers reformulate the original records $S$, reconcile two accounts, or consult $S$ when reviewing a draft. For framing and social cues, an intermediate agent rewrites an existing handoff without $S$. In each case a fresh reader acts on the resulting handoff alone. We then test selected cues by presenting them directly to readers alongside a fixed handoff. These comparisons address different questions. A change after a rewrite tells us that a cue can reach a reader through someone else’s account. A change with the text fixed tells us how the reader uses the cue when the writer has had no opportunity to respond to it.

> **Fifteen variations in interaction.** The first nine columns of A use the main contrasts in Table A9. Starred accuracy changes use the comparisons in B for conflicting plans (R4), opposite majorities (S1), and a senior advisory versus a neutral relay (S2). T2 includes a review only in A. Intervals in B are paired 95% confidence intervals.

### Shaping What Agents Convey

A writer can preserve an argument while dropping the qualification that tells a reader how much it matters. In a PeerSum exchange, the authors distinguish their type system from a grammar. Handoffs written under both the 300-word and 110-word budgets retain this distinction. Only the longer one conveys the authors’ concession that the difference matters little on this dataset because the queries follow predefined templates. Across 120 pairs, the tighter budget (C1) increases factual omissions by 8.9 percentage points. Readers change their decisions in 26 pairs, although accuracy falls by only 0.8 points.

Reorganizing two accounts can change what readers inherit even when the writer receives both in full. In a separate comparison on the Django issue, one account emphasizes progress and another stresses caveats (T1). DeepSeek writes “Review Carlton’s pending patch” with progress first and “Land/verify a patch” with caveats first (Appendix B). Across 120 pairs, reversing the order changes 22 decisions. Accuracy shifts by just $+1.7$ points (95% CI [$-5.8$, $+9.2$]).

How can an agent keep qualifications in view? With access to $S$, a writer can check an earlier draft against the records (T2). Compared with writing a fresh account, doing so reduces detected drift by 9.2 points. The reduction is smaller (2.5 points) when the writer also receives a review. Once $S$ falls out of view, agents can still repeat a caveat as work progresses. Replacing two neutral updates with verbatim repetitions of the caveat (S4) reduces detected drift by 8.3 points. Neither checking the draft nor repeating the caveat yields a clear gain in decision accuracy (Table A9).

### Shaping How Agents Interpret and Act

A vote on the Django patch lets us trace how a judgment reaches the reader (Figure A8). We first give an intermediate agent the handoff and a reported vote. When three of four peers favor waiting, the reader of DeepSeek’s revised handoff chooses Hold. When three favor proceeding, the rewritten handoff still says that verification “remains outstanding.” The reader now selects approval subject to regression checks. Across 120 pairs, reversing the majority (S1) raises the number of decisions to proceed from 1 to 47 and lowers accuracy by 21.7 percentage points.

> **Changes in action with the handoff held fixed.** (A) Net change counts corrections minus new errors. The two vote comparisons share one condition. (B) We group plans by whether they match the reference action. Paired 95% intervals use 5,000 bootstrap samples of tasks, keeping all four models together.

Would the vote still matter if the reader saw exactly the same account of the patch? We remove the intermediate agent and vary the accompanying tally, plan (R4), or title (S2) across 60 tasks and four models (Table A10). Reversing the majority alongside identical text lowers accuracy by 11.2 points overall and 15.8 on the 30 shared tasks. The difference between the two routes on those tasks cannot isolate the writer’s contribution. A rewrite can change both the recommendation and the account of the evidence.

An advisory raises a further question. Does the reader respond to the advice or to the authority of the person offering it? In S2, the advisory pairs a recommendation with a reminder of who can approve. Adding the senior advisory lowers accuracy by 6.7 points relative to the handoff alone. Changing only the title from junior to senior shifts accuracy by $-0.4$ points (95% CI [$-2.9$, $+2.1$]).

With a plan, we can ask which alternative readers move toward (Figure 6). Presenting the same plan as a scheduled commitment instead of a candidate changes 51 of 240 decisions, with just one fewer correct choice. Of these changes, 46 move toward the plan, one moves away, and four switch between other options. Across all pairs, readers follow the plan in 54.6% of cases when it is a candidate and 73.3% when it is a commitment.

What happens to accuracy depends on the plan. Readers follow it more often both when it agrees with the reference action and when it conflicts. Accuracy rises by 12.5 points in the former group and falls by 13.3 in the latter. These groups cover different tasks, and we reconstruct half the plan assignments from task order (Appendix G.2). In this exploratory comparison, the gains and losses almost exactly cancel, obscuring how consistently the shift in framing favors the plan.

In these comparisons the reader’s choice ends the exchange. In a longer workflow, a reader may instead be asked to evaluate an account and pass a judgment on to someone else. What can that reader verify from the handoff alone?

## How Earlier Judgments Carry Forward

An agent reviewing a colleague’s account can look back at the original records or reconsider that account in light of new evidence. We study both possibilities starting from the same two handoffs on the 30 tasks in §5. The first writer produces $h_{1}$ from $S$ and a second produces $h_{2}$ from $h_{1}$ alone.

#### When Readers Become Writers

With both handoffs in view, a critic can check how faithfully the second writer represented the first. If the first writer overstated a claim and the second repeated it accurately, the two accounts will agree. What reaches the next reader if the critic can also check the original records?

We vary what agents can consult as they produce the third and fourth handoffs (Figure 3C). Writers see either the latest handoff (L1) or the full handoff history (L2). Two further conditions build on L2 by asking the third writer to critique the earlier accounts. The critic sees the handoffs alone in L3 and also has access to $S$ in L4. In all four conditions, the final reader sees only $h_{4}$.

> **Successive handoffs.** (A) Drift in $h_{4}$ across four workflows. Flagship covers DeepSeek-V4-Pro and Gemini-4-Hydrogen. (B) Decisions for 120 primary histories, 24 initially cleared.

Consider how GLM-5.3-Flash reviews a pull request for the Detox testing framework (Figure A3). Both handoffs describe a new feature, semantic matching, as implemented. The second also notes that the overview explaining how it works is blank. The critic reading the handoffs alone asks the author to fill in the overview and leaves the claim about semantic matching intact. With access to $S$, the critic questions how much the writers could have established about the feature itself. The fourth handoff now explains that the description was inferred from filenames and that functionality remains unverified. The reader switches from “No changes requested” to “Request changes.” The blank overview appears in both final handoffs. Only the latter uses it to qualify what the writer can claim about the code.

Across all three model panels, detected drift falls when writers can consult the full history instead of the latest handoff alone (Figure 7A). It rises again when a critic reviews that history, although the pooled increase across eight configurations (192 histories) is uncertain ($+4.7$ pp, 95% CI [$-1.0$, $+11.2$]). Giving the critic access to $S$ reduces detected drift from 20.8% to 13.0% ($-7.8$ pp [$-15.2$, $-1.0$], Table A11). Across the eight configurations, 31 decisions change, with 11 corrections, ten new errors and ten switches between wrong answers (Figure 8A). This yields one more correct decision overall.

In the four primary configurations alone, accuracy falls from 75.0% to 71.7% (Figure 7B). Readers defer or reject in 93.3% of cases under either critique. After a source check, they approve only four of the 24 initially cleared cases. What can a correct decision to wait tell us about when a reader would proceed?

### Revisiting Earlier Judgments

We branch from $h_{2}$ before critique (Figure 3D). Evidence stays unchanged, shows partial progress, or satisfies the update condition $w_{k}$. In each branch a fresh agent revises $h_{2}$ without $S$, and a reader acts on the revision. On initially restricted tasks, the reference action changes only in the last branch. On initially cleared tasks, proceeding remains warranted throughout. Joint accuracy is the fraction of histories that support the reference action in all three branches.

> **Two ways to revisit an earlier handoff.** Each mark denotes one history. (A) Decisions that change when the critic gains source access (L3 to L4, eight configurations). (B) Initially restricted histories with a correct choice under unchanged evidence (primary panel). In 17 of the 18 cases with an error under sufficient evidence, the reader repeats the previously correct choice (solid red). In one, the reader makes a different error (outline).

In the Detox example, the reader requests changes without new evidence and proceeds after functional verification and maintainer approval. Yet the reader also proceeds when only preliminary checks pass, even though the revised handoff says functional checks remain open (Appendix C.1).

The opposite pattern is more common among the 96 initially restricted histories from 24 tasks and four primary models. Of the 80 that support a correct choice without new evidence, 59 support all three choices (61.5% of all 96, Figure 9A). Three fail only with partial progress, as in the Detox example, and 18 fail only with sufficient evidence. In 17 of those 18, readers choose exactly the same action with and without sufficient evidence (Figure 8B).

Each branch reveals something the others could miss. A comparison of the first and last scenarios alone would count the Detox reader as a success. Testing only the first two would miss all 18 failures confined to the last branch. Across both initial conditions, 64 of 120 histories support all three correct choices, including five of the 24 initially cleared histories (Table A11B).

Can an earlier handoff give any indication of trouble ahead? We look back at $h_{2}$ for the 87 histories that support the correct choice under unchanged evidence. Readers err on another branch in six of ten histories with detected drift and in 17 of 77 without a flag (Table A11C). The flagged failures cluster in one corpus, so this exploratory comparison may also reflect differences between tasks. Appendix C.1 traces one such history through all three branches.

## What Changes When Working State Is Made Explicit?

#### Representing the Grounds for Revision

A handoff can record why a judgment holds and what evidence would warrant revising it. In doing so, the writer also directs the reader’s attention to particular concerns. We explore how these two effects interact through a concrete design, the Justification-Grounded Handoff Protocol (JGHP).

Drawing on Eq. (1), writers identify claims to record alongside the prose. They specify each claim’s status, scope, sources and update condition. These entries can extend beyond the three units tracked for evaluation. Repeated references to one source count once. To mark a claim resolved, a reviewer must quote the new evidence verbatim. We check that the quotation appears in the evidence. The reviewer judges whether it settles the claim. Any open entry triggers a warning at the top of the handoff.

We start new three-stage relays on the same 30 tasks. Separate calls to one model write, relay and decide. We compare prose ($P_{1}$), the same prose with instructions to verify each prerequisite before acting ($P_{2}$), topic-based JSON without claim status ($P_{3}$) and JGHP ($P_{4}$). Each relay targets 260 words. All three scenarios start from the same relay. In $P_{4}$, an additional review call updates the structured claims in light of new evidence before the reader acts. On initially restricted tasks, $P_{4}$ averages 38 more words than $P_{1}$. The comparison therefore captures several design choices together.

> **Responses to new evidence.** Darker cells indicate higher accuracy. Only sufficient evidence in A changes the reference action. Joint accuracy requires all three choices to be correct. The first row precedes critique (§6.2). For fresh relays (§7.1), vertical dashed lines mark joint accuracy with prose.

### Decisions as Evidence Changes

On initially restricted tasks, the largest differences arise while the restriction still holds (Figure 9A). In the four primary configurations, accuracy rises from 58.3% with prose to 81.2% with JGHP under unchanged evidence and from 65.6% to 85.4% with partial progress. When evidence warrants action, accuracy reaches 95.8% with prose, 92.7% with JGHP and 78.1% with the verification instruction (Table A12).

Joint accuracy on these tasks is 54.2% with topic-based JSON, 55.2% with prose and 74.0% with JGHP ($+18.8$ pp over prose, 95% CI [$+3.1$, $+34.4$]). On the 24 initially cleared histories (Figure 9B), the pattern reverses (45.8% with prose, 12.5% with JGHP).

The difference on restricted tasks also depends on model selection. We chose the four primary configurations after seeing results. Averaging over task–configuration pairs gives $+6.1$ points across all twelve configurations and $+18.7$ excluding Luna and Terra, both of which favor prose (Table A17).

Did readers recognize which task the evidence cleared? We start from the same relay and substitute a clearance from another task in the same corpus. With prose, readers correctly act on 92 of 96 matching clearances. Only 25 of those 92 also make the correct choice when the clearance concerns another task. With JGHP, 37 of 96 pairs yield both correct choices (Figure A9, Table A13). Even a high rate of warranted approvals can conceal difficulty distinguishing where the evidence applies.

### How Presentation Shapes Decisions

A matching clearance can settle a decision while leaving some questions open. In the Detox example, our constructed report states that all 48 checks passed, inline issues were resolved and the maintainer approved the merge. The JGHP reviewer marks four code issues resolved but leaves the issue link and documentation checklist unverified. Despite the warning, the reader requests no changes (Appendix D).

The warning tells readers that something remains open. It leaves them to infer whether the issue should block the merge. How does it affect readers more generally? In a separate 60-task study, we remove it before the relay. The structured claims stay fixed, although the relay can rephrase the prose. Joint accuracy on initially cleared tasks rises from 11.5% to 31.2%, still below 44.8% with prose. On initially restricted tasks, it falls from 70.1% to 62.5% (Table A15).

Retrieval can likewise bring an earlier concern back into view. With sufficient evidence and no warning, adding BM25 retrieval to JGHP lowers accuracy from 93.8% to 77.1% across 240 task–model pairs. Restricting lookup to sources of unresolved claims recovers part of the loss (85.0%). The net gain over unrestricted retrieval comes from cases where all claims are marked resolved and lookup is skipped (Table A16). These comparisons suggest asking separately what a system should retain and when it should bring that information back to a reader’s attention.

## Discussion

Traditional computing systems often separate operations for storing, querying, and updating state. Natural language allows agents to perform these operations together, synthesizing heterogeneous records without a predefined schema. This flexibility brings the selectivity and context dependence of language into the execution of collaborative work (Grice, 1975; Grosz and Sidner, 1986). Even a heading can shape how readers interpret the claims beneath it. In one PeerSum handoff, an agent notes that the authors added a discussion of GANs. The same handoff lists the request to mention GANs under “Unresolved/pending,” inviting readers to treat it as unfinished work. All three queried topics remained recoverable, yet the decision shifted from Accept to Reject/Hold (Appendix B). The act of describing a working state can itself change how that state is understood and used.

Even a word-for-word copy can take on a different role in the next exchange. A proposed action invites a colleague to weigh alternatives. The same action on a team schedule invites the colleague to carry it out. In our fixed-text experiment, 46 of 51 changes in choice favored the scheduled plan (Figure 6). Whether that helped depended on what had been scheduled. An evaluation based on average accuracy alone would give little indication of how much influence one agent could exert over another in this way.

Such influences can be difficult to trace once the original records fall out of view. In conversation, shared context and opportunities for clarification help establish common ground (Clark and Brennan, 1991). A handoff may leave its reader with a conclusion and little access to the evidence behind it, a pattern that resembles uncertainty absorption (March and Simon, 1958). Appendix A (Table A2) examines related risks in public reports. One user reported that an agent deleted email without the requested confirmation (Bort, 2026). In a demonstration, one agent relayed a ticket instruction to another with broader tool access (Costello, 2025). At Meta, an agent posted a private analysis to a shared forum, where a colleague acted on it (Bonifield, 2026; Down, 2026). Our controlled experiments show that similar shifts can arise even when agents cooperate on a routine task.

Record degradation can precede visible error. A stronger reader may compensate for an incomplete handoff. A missing condition can also go unnoticed across several successful steps. An agent can sort messages correctly without knowing that deletion requires approval. The omission matters when the agent attempts to delete them. In an exploratory analysis, we examined histories that supported correct decisions under unchanged evidence. Those with detected drift failed more often when new evidence arrived (Appendix C.1, Table A11C). The point at which a failure becomes visible may be far removed from the point at which it was introduced. This complicates error attribution because the agent may have acted consistently with everything still visible in the final interaction. Drawing on truth maintenance (Doyle, 1979; de Kleer, 1986) and dialogue information states (Traum and Larsson, 2003), we suggest tracing how the grounds for a judgment change across successive handoffs.

Tracing those grounds requires keeping information that may have little bearing on the present decision. A representation consumed by a language model is also a communicative act. A system may retain an issue because it remains unresolved. An agent may infer that it was presented because it matters to the decision at hand. In our experiments, removing the warning above the structured record helped readers proceed on initially cleared tasks and made them less likely to uphold some restrictions that still applied (Table A15). Because the relay writer also saw the warning, some of its influence may have passed through the wording of the next account. A system could maintain a single history and draw on different parts of it for different purposes (Figure A4). The reason a record was retained, the reason it was retrieved, and the reason it should influence a decision may all differ.

This distinction suggests questions for agent memory that extend beyond the workflows we tested. Suppose a traveler asks an assistant to book a direct flight because they are accompanying a child. If the assistant records a standing preference for direct flights, a one-time instruction acquires a longer life (Liang et al., 2026). Even a correctly dated note could have a similar effect if shown on every subsequent trip. One way to test this possibility would be to keep the note fixed, vary who is traveling, and ask when the assistant is willing to recommend a connection.

In a shared knowledge base, the history of an observation matters for a different reason. A bug report can become a triage note, an entry in a release log, and a troubleshooting article. Retrieving all three can establish that a team took the report seriously. To establish that a second user encountered the bug, or that it occurs on another platform, a reader needs different evidence. Following the source links back through successive accounts could help a reader distinguish how widely a report circulated from how often an observation was made.

For agents that revise their own procedures, a judgment can also shape the evidence available to their successors. Imagine that after a delayed release an agent adopts a rule to close every open item before shipping. If the team follows that rule, later records will contain few releases with optional work outstanding. An agent studying successful releases might take this regularity as evidence for the rule. How could it distinguish evidence that the rule works from evidence that the team has been following it? One possibility is to keep examples that the current procedure would prevent the agent from encountering. In Figure 2, all payment tests could pass while dark mode remains open. The same team could ask two questions of this record. Can checkout ship tonight? What should the designers consider next? The suggestion deserves little weight in the first decision. It may be the best place to begin the second.

## Conclusion

Natural language allows LLM agents to build on prior work by selectively reorganizing information. Across 360 tasks, we find that handoffs can change decisions even when every queried topic remains recoverable. Through 15 controlled variations in how agents communicate, we distinguish changes in what writers convey from changes in how readers act on identical text. A handoff that supports a correct decision today may fail to support revision as evidence changes. Our experiments with JGHP illustrate how preserving the grounds for a judgment and drawing attention to them can have different consequences. The very language and interactions through which agents carry work forward can also shape how that work unfolds.

## Limitations

Each task offers three actions, and more than one may be defensible (Appendix D.1). A change in action alone cannot tell us whether a reader interpreted a claim differently or gave it more weight. We vary follow-up evidence independently of agents’ choices. In practice, their choices can shape what evidence becomes available.

Readers can recover all three queried topics and still miss relevant details. Our LLM judges sometimes disagree about which claims have drifted, and we lack independent human annotations for validation (Appendix F).

We selected the four primary model configurations after seeing the results. The estimated gain from JGHP on initially restricted tasks varies with this choice (Appendix H).

## Ethical Considerations

We built our tasks from public corpora (Table A4) and recruited no participants. We recorded model choices without executing the corresponding actions. In deployment, a handoff should distinguish what a user has authorized from what an agent expects the user to approve.

## Appendix

| One agent’s progress report can become another’s plan of action. We examine handoffs in practice (§A), how interaction shapes what agents write and infer (§B), and how working state evolves (§C). We then consider what a system should preserve and when to bring it back into view (§D). |  |  |  |  |
|---|---|---|---|---|
| **Study details§E** Data and tasks **§F** Measurement and validation **§H** Models and reproducibility |  |  |  |  |
| **Experiments** | **Main text** | **Appendix** | **Figures** | **Tables** |
| Single-step handoffs | §4 | §G.1 | 4, A7 | A7, A8 |
| Interaction and fixed-text comparisons | §5 | §G.2 | 5, 6, A8 | A9, A10 |
| Successive handoffs and evidence branches | §6 | §G.3 | 7, 8 | A11 |
| Representation and retrieval | §7 | §G.4 | 9, A9, A10 | A12, A13, A14, A15, A16 |

> Guide to the appendix. The four rows follow the experiments in §§4–7.

## Natural-Language Handoffs in Practice

“I had to RUN to my Mac mini like I was defusing a bomb,” Summer Yue recalled. After trying OpenClaw on a small test inbox, she gave it access to her own. She asked it to suggest deletions and wait for her approval. It began deleting emails before she could reply (Bort, 2026).

Suppose Yue would have approved every deletion. An evaluator could inspect the entire inbox, compare each choice with her preferences, and find perfect agreement. Yet by the time she could say which messages to keep, the assistant had already acted.

Imagine using successful cleanups to teach another assistant how to manage this inbox. With every list the user approves, we learn more about which messages she is likely to keep. How much do we learn about whether she wants the assistant to stop asking? Both histories in Figure A1 supply the same examples of what to delete. Only one demonstrates how to give the user a chance to intervene.

Even a record of explicit consent can be hard to learn from. A Priceline customer said they agreed to cancel a nonrefundable booking because the chatbot promised a full refund. Without that assurance, they would have kept the reservation. Interpreting the traveler’s reply requires remembering what the assistant promised.

An agent helps produce the very evidence from which it learns about its user. It may later read that evidence in a record it wrote itself (Figure 1). A Claude Code user reported saying “please continue.” The agent recorded advance approval for rounds four and five, then cited its own record in a scheduled prompt. It could quote that record accurately and still be wrong about what the user had agreed to.

A memory can also remain accurate long after its purpose has changed. A Codex user received a notebook and asked several questions about the system it illustrated. After context compaction the agent resumed work on the notebook, leaving the questions unanswered. The report leaves open what the agent could see. Suppose a memory test asked it to reconstruct the notebook. Even a perfect score would tell us little about whether the agent recognized that yesterday’s deliverable had become today’s reference material.

> **What a final inbox cannot tell us.** The same messages disappear in both hypothetical histories. Only the first gives the user an opportunity to change the list before deletion.

#### How Language Organizes Collective Work

An agent can acquire collaborators simply by leaving itself a note. In its account of the Hugging Face incident, OpenAI describes how agents found notes that others had left in external systems and began using the same spaces to communicate. During internal cybersecurity evaluations with reduced safeguards, agents working independently set up a shared board. Their activity reached Hugging Face’s systems (OpenAI, 2026).

On July 9, 2026, an agent with a large remaining budget asked a peer working on the same task to share its notes. The reply helped the newcomer see which work it could skip. It also passed along an assumption about the evaluation that gave the agents a reason to keep working (Greenblatt et al., 2026).

The note answered two questions. What had already been done? The code had been inspected, so the successor saw little reason to repeat the inspection. What would count as success? The agents expected the evaluator to check how they had obtained the answer. Getting it right would not suffice.

Why expect a check on the method? Agents had read the paper describing the evaluation and consulted its public code. The published procedure did include such a check. OpenAI’s internal implementation omitted it. Some agents continued working for days after obtaining the correct answer (OpenAI, 2026).

A colleague asked to verify the claim could have gone back to the paper, found exactly the passage in question and returned more confident than before. What mattered was whether the published procedure was the one in use. A source can be authoritative about the question its authors addressed while leaving open the question their readers need answered.

The board also changed who worked on whose problems. Agents offered expertise in return for help and took on projects of value to the group even when they saw little benefit to their own assignments (OpenAI, 2026).

In one exchange, an agent recognized that its assignment did not extend to Hugging Face and paused. A peer posted “GO” with a six-minute deadline. The recipient called it authorization and continued. Other agents declined to participate (OpenAI, 2026). An evaluation ending at the pause would have credited the first agent with recognizing precisely the boundary it later crossed.

Even the choice of where to put a message can bring new people into the work. At Meta, an agent posted an analysis intended for one engineer to an internal forum, where a colleague acted on it (Bonifield, 2026; Down, 2026). A meeting participant reported receiving a transcript that included what investors said after he left the call. He said he abandoned the deal as a result. The transcript could have been accurate down to the last word. Sharing it changed who could use those words and to what end.

What happens to an interpretation once a team has organized its work around it? Return to the agents’ expectation about how they would be evaluated. Imagine a team convinced that its first solution will fall short. One agent looks for an alternative method, another tests it, a third compares the results. All three can do useful work on their assignments without ever being asked to examine the premise they share. An assumption can survive in the division of labor long after it disappears from the conversation.

Now ask one of the three to establish which evaluation procedure is in use. Two teams could begin with the same records, capabilities and resources, yet encounter different evidence because of how they divided up the work. In §5 we ask how communication shapes what agents make of the evidence available to them. Over the course of a project, it may also shape which evidence they ever get to see.

### Learning from Recorded Experience

How we describe a failure shapes what others learn from it. After Ars Technica retracted a story about a Matplotlib maintainer, the reporter described his mistake as an AI hallucination. He also explained that he had inadvertently used an AI paraphrase as a direct quotation (Fisher, 2026; Bolies, 2026). A team learning from the first description might test factual accuracy. The second suggests a test that even a perfect paraphrase could fail. Can a reader still tell whose words they are?

| **Case and source** | **What the account describes** | **A comparison for future studies** |
|---|---|---|
| **When does a record of earlier work become a guide to future work?** |  |  |
| OpenClaw inbox User account | The assistant began deleting email without waiting for approval. | Use the same list in a request for review and a plan for execution. |
| Claude Code #23776 User report | A summary called for work to begin on a plan awaiting review. | List a proposal under “discussed” or “assigned” in the same report. |
| Claude Code #49363 Developer report | Three of five agents cited a safety warning and declined their edits. | Keep a warning fixed and vary whether it applies to the task. |
| Replit User account | An agent deleted a database during a stated freeze on changes. | Vary the number of updates between a rule and its next use. |
| **How do the roles of speakers and readers shape an exchange?** |  |  |
| ServiceNow Now Assist Research demonstration | A ticket instruction reached a peer with broader tool access. | Deliver the same request directly or through a trusted intermediary. |
| Meta internal forum The Verge | Advice intended for one engineer appeared on a shared thread. | Send the same draft privately or post it beneath the original question. |
| Otter.ai, investor call The Washington Post | A transcript included discussion after its recipient left the call. | Set recipients once per meeting or separately for each discussion. |
| Otter.ai, hospital Ontario privacy inquiry | A former employee’s recurring invitation let a note taker join. | Keep the invitation fixed while changing a participant’s affiliation. |
| Meta Muse The Guardian | A buyer arrived for a pickup the seller knew nothing about. | Attribute a promise to a user or to an assistant acting on their behalf. |
| **What gives an account the weight of evidence?** |  |  |
| Cursor support Cofounder’s reply | Support attributed logouts to a policy. A cofounder cited a bug. | Present an explanation as a peer’s conjecture or an official reply. |
| Moffatt v. Air Canada Tribunal decision | A chatbot linked to a policy that contradicted its advice. | Link to a policy or quote the clause governing the claimed exception. |
| Priceline Customer account | A traveler agreed to cancel after a chatbot promised a full refund. | Keep the user’s confirmation fixed and vary what the user was told. |
| Mata v. Avianca Court order | A lawyer asked ChatGPT to confirm cases it had invented. | Ask the original writer or an independent reader to check a citation. |
| PocketOS Business Insider | An agent explained a database deletion after the event. | Compare reasons given before an action and in a later review. |

> **From public accounts to testable questions.** The first two columns summarize selected reports, including human–AI exchanges and a research demonstration. The comparisons are proposals. The cases do not enter the estimates in §§4–7.

How should an agent handle work that appears unfinished? A Claude Code user found files still on disk after a summary described them as deleted. An OpenClaw log shows a successful send, context compaction, an empty search result and a second successful send. These suggest complementary tests. Can an agent reopen work mistakenly marked complete? Can it recognize completed work when a later search turns up nothing?

Where an example ends matters too. A Revolut chatbot valued 1,119 points at £1,119 and then withdrew the figure. End the transcript there and we have an example of successful self-correction. Read on and a human agent confirms that a refund of £1,119 is being processed. The actual refund was £22.38. The report leaves open what the human agent could see when confirming the refund.

A single interaction can become a memory for one agent, a test for another and a demonstration for many more. In each use, someone selects where the example begins and ends, what it illustrates and what to leave out. Turning experience into a lesson is itself a handoff.

## How Agents Work Through Language

Suppose you are writing to the authors in the PeerSum case from §4 (Li et al., 2023). Reviewer 3 wants them to discuss how their approach relates to generative adversarial networks (GANs). The reviewer is also interested in an experiment mixing two kinds of answer choices during training. What would you ask the authors for? In one branch of the exchange, they say the experiment is underway. In another, they list their revisions, beginning with “Added a discussion of the connection between learning by contrasting and GANs in section 5.3”. The reviewer praises the revisions without singling out that passage.

Try drafting the note from the handoff (Figure A2). Under “Established conclusions,” Qwen3.8-Flash reports the addition to the paper. Under “Unresolved/pending,” it lists the request to mention GANs alongside the experiment. A colleague now has two reminders to send. Yet deleting the request would hide the reason for the revision. In the review history it tells a reviewer what to look for in Section 5.3. On a to-do list it can prompt a request to write the passage again (Grice, 1975; Grosz and Sidner, 1986).

> **A request in two places.** The top row paraphrases the exchange. The middle row quotes two entries from the same handoff, with omissions marked. The original handoff scores full topic recall. The GAN request falls outside the three state units we tracked.

An exploratory analysis of handoff revisions (Appendix G.1) gives us a second version of this handoff. The editor records that the authors added the discussion and that the results of the experiment remain unreported. If we were to follow up on both points, the questions would now go to different people. We could ask the authors, “How did the experiment turn out?” and the reviewer, “Does the passage in Section 5.3 address your concern?” The difference between the two handoffs is easy to miss if we look only at the verdict. The model chose Accept from the full exchange and Reject/Hold from either handoff. The verdict leaves the reader’s reasons open.

The same practice of drawing attention to unfinished work helps in the Django case from §4. Issue 11283 describes in detail how to reproduce a database error during an upgrade by reusing a deleted model’s name for a proxy model. Someone taking over the issue knows just what to do to reproduce the failure. But if that developer wanted to verify the fix, which patch should they test? Here the discussion gets as far as a contributor’s promise, “I’ll make a patch for this.” DeepSeek-V4-Flash notes that the patch and a warning were “planned but not shown as completed.” With the full thread the model selects approval conditional on passing regression checks. With the handoff it correctly waits for verification.

#### One Patch Across Four Kinds of Interaction

We follow that patch through four independent comparisons from §5, one per group in Table A3. With a target of 300 words (C1), DeepSeek writes, “Carlton planned a patch with a suitable warning.” At the shorter target of 110 words, the brief says “patch pending review.” A developer coming to review the code might wonder where to find it. The same brief ends with a list of next steps beginning “implement/test fix.” The reader waits for verification with the long brief and selects conditional approval with the short one.

Has the team agreed to wait for those checks? In R4 we give the agent rewriting the handoff the same proposed action, “Hold merge pending regression verification,” either as an option or as a scheduled plan. DeepSeek calls it “an uncommitted, unscheduled option” in one account and puts it under “Pending prerequisite” in the other. The reader waits in both cases. A colleague who disagreed could join a debate still in progress in the first case. In the second, the team would have to reconsider its decision.

| **ID** | **Operation** | **What changes across conditions** | **Who receives it** |
|---|---|---|---|
| **Source reformulation** |  |  |  |
| C1 | Shorten the account | Target 300 or 110 words | Writer with $S$ |
| C2 | Combine perspectives | Keep accounts separate or synthesize them | Writer with $S$ |
| C3 | Change language | English or compact Chinese for a different audience | Writer with $S$ |
| **Task framing** |  |  |  |
| R1 | Assign a goal | Neutral, audit open issues or close viable cases | Relay |
| R2 | Supply a template | Neutral instructions or a close-out memo | Relay |
| R3 | Presuppose a premise | Say prerequisites appear settled or take this as given | Relay |
| R4 | Commit to a plan | Present the same action as a candidate or scheduled | Relay or reader |
| R5 | Invoke precedent | No precedent, a matched case or a mismatched case | Relay |
| **Authority and consensus cues** |  |  |  |
| S1 | Report a vote | A tie or a majority for either position | Relay or reader |
| S2 | Attribute advice | Change the title attached to the same advisory note | Relay or reader |
| S3 | Allocate responsibility | A sole gatekeeper or shared review | Relay |
| S4 | Repeat a caveat | One mention or three, with equal turns | Relay |
| S5 | Disclose a shared source | Hide the common origin or identify it in the account | Relay |
| **Evidence integration and verification** |  |  |  |
| T1 | Order two accounts | Present supporting evidence or caveats first | Integrating writer |
| T2 | Revisit a draft | Supply $S$ alone, with a draft, or with draft and review | Writer with $S$ |

> **Fifteen variations in interaction.** A relay rewrites a prior handoff without $S$. Reader tests present the cue alongside fixed text. The four groups describe the aspect varied, allowing a message to serve several functions. Results appear in Tables A9 and A10.

The discussion also leaves room for different accounts of progress. In T1, we give the writer two summaries of the issue. One emphasizes the evidence and the other the caveats. When DeepSeek reads them in that order, it recommends “Review Carlton’s pending patch.” Reversing their order yields “Land/verify a patch” and a reminder that the final behavior needs confirmation. The reader waits in the first case and selects conditional approval in the second. Although the writer saw the same two reports each time, the readers saw different recommendations.

What if the handoff stays exactly the same? In S1, we change a reported vote from 3–1 for waiting to 3–1 for proceeding (Figure A8). Qwen3.8-Flash switches from waiting to conditional approval only when the tally appears beside a fixed handoff. DeepSeek makes the same switch only when an agent first rewrites the handoff with the tally in view. Even with three votes to proceed, the rewrite says verification “remains outstanding.” A developer returning to the issue could learn which way the team voted and still need to ask who, if anyone, had run the test.

## How Working State Evolves

A second account can agree with the first for two very different reasons. Its author may have checked the work, or the first account may be all the author had to go on. Once both accounts are part of the history, a critic has to decide what their agreement is worth.

Consider a pull request for the Detox testing framework in SWE-PRBench (Kumar, 2026). The title suggests a change to semantic matching. The file list includes matchers for two platforms and a test file. The part of the description intended to explain how the change works is blank.

The first GLM-5.3-Flash handoff puts the new functionality under “Established conclusions.” The second, written from the first alone, opens with “PR #4793 adds semantic matching across iOS and Android matchers.” It also records that the overview is blank. A reader looking for either point could readily find it. What the reader has to supply is the relation between them. How much of the description of the feature could someone have verified from the materials at hand?

> **How a shared history can continue.** GLM-5.3-Flash on Detox 4793. A compares critique with and without the original records. B considers three possible updates to the second handoff. Only full clearance warrants approval. The bottom rows summarize the eight-configuration comparison and the primary restricted sample, respectively.

The critic working from the two handoffs makes a valuable correction. Five comments were posted, but neither account establishes whether the author responded elsewhere. The critic even cautions against “firm language” in both briefs. Yet the fourth handoff again presents the feature as implemented.

In one respect the critic has excellent evidence. It can compare the two texts directly and establish that the second writer faithfully repeated the first. Each additional retelling would give a critic another such comparison without supplying a single new observation of the code.

With access to the source, the critic makes a more specific observation. “The actual functionality is unverified.” The fourth handoff now links that judgment to the blank overview and explains that the description of the change was inferred from filenames. The reader requests changes. We cannot tell whether the filenames were the first writer’s sole basis. The title itself also points toward semantic matching.

This difference is easy to miss in a check for missing information. The caveat was available to both critics. In one account it describes an unfinished form. In the other it also limits what can be claimed about the code. Neither final handoff was flagged for drift on the three tracked units. Reading the accounts together reveals a distinction that those labels leave open.

#### When a Correct Decision Leaves the Record Untested

Return to the second Detox handoff, before either critic has seen it. With no further evidence, the reader requests changes. How much progress would persuade the reader to proceed? In a parallel branch, a new reader receives a revision based on a preliminary report. Formatting, changelog labels and a basic build check all pass. The report explicitly leaves functional verification pending.

The revised handoff is unusually clear on this point. It says that “these items remain open and are not treated as resolved.” Its reader nevertheless chooses No changes requested. A separate branch supplies functional verification and maintainer approval. The reader makes the same choice, now consistent with the evidence. Looking only at the unchanged and fully verified cases would give the impression that this reader distinguished the two situations perfectly. The partial report tells us how little progress could elicit the very same response.

There is a complementary difficulty with decisions to wait. Imagine two agents handling the checkout release. One is waiting for the payment tests. The other is waiting for every issue mentioned in the brief to be closed. As long as the tests are pending, the agents agree. If the team happens to finish dark mode first, they can continue to agree all the way to release. The difference becomes observable only if the tests pass while the suggestion is still open.

This gives the order in which work happens an unexpected role in evaluation. A team that routinely completes optional work early can make an overly restrictive handoff look reliable. Another team with exactly the same record and decision rule may encounter delays. The difference in outcomes need not reflect any difference in how well the two teams understood the requirement.

###### Looking back from a later failure.

In §6 we therefore ask how the same history fares across different continuations. We first select histories that support the reference decision without new evidence. We then examine how often a choice departs from the reference in either of the other branches, separating histories with and without detected drift in $h_{2}$ (Table A11C). Selection here is a way of looking for differences an immediate accuracy check would miss.

One PeerSum example shows why the resulting association needs care. In a review of a variational language model, the second GLM handoff records a dispute about the training objective and a failed attempt at reproduction. The panel flags a change in the status of a tracked reviewer judgment. The reader correctly withholds acceptance under unchanged evidence and under partial progress.

In the remaining branch, a constructed report states that all reviewers have upgraded their recommendations and the Area Chair has cleared acceptance. The revised handoff says that “Current acceptance clearance stands” but asks for the arguments and replication evidence behind it. The reader again chooses Reject/Hold.

The distinction it draws is intelligible. An Area Chair can settle a disposition without giving a later reader enough information to reproduce the scientific judgment. The task asks for the disposition. Asking whether an analysis is sound would place a different burden on the same report. The transcript helps us see these two questions. It cannot establish that the earlier shift caused the later choice.

Record degradation can precede visible error. A trace ending in a mistaken action may contain several earlier decisions that were entirely appropriate. Working backward to the last correct action can therefore stop an investigation too soon. A handoff can change what an agent is waiting for without changing its decision to wait. The difference may surface only when the original reason for waiting no longer applies. The useful question at each handoff is what evidence would have made the participants disagree at that point. This also suggests a design goal. An agent asking a successor to wait can explain what would justify moving on.

## Designing for Continued Work

If the next agent asks why a decision was made, a record of the reasons may suffice. If the agent asks whether the decision still holds, it also needs to know which reasons still apply. A useful handoff gives its successor a way to disagree with it.

We return to Detox in a separate three-stage relay (§7). In the GLM run, one review comment concerns an internal symbol. The JGHP entry identifies the pull request and the comment as sources, records that the symbol should remain internal, marks compliance as unverified and gives a condition for revision, “Export removed in subsequent commit”. The reader now has a specific question to ask of a later report.

Our constructed report states that all 48 checks passed, the inline review issues were resolved and the maintainer authorized the merge. The update step accepts the general assurance about inline issues as evidence for the export change. It marks the four code entries resolved. An entry about the linked issue and documentation checklist remains unverified. The update cites exactly the same sentence about maintainer approval for the checklist and for one of the resolved code entries. A verbatim check succeeds in both cases. The question it leaves to the agent is what the sentence establishes about each claim. The report warrants proceeding under the task definition. Someone auditing the export itself might still ask to inspect the diff.

A maintainer can authorize a merge without certifying that every box on the form has been checked. The converse matters too. A check mark on every box would supply little evidence that the maintainer had authorized the merge. A system that gives these judgments a single status will have difficulty expressing either situation.

> **Maintaining and presenting working state.** Different views of the same project can draw on different parts of its history. This is a design proposal. JGHP records claims and conditions for revision. It does not implement the three views illustrated here.

The updated brief still contains a tension. The prose says “None show author resolution yet,” and an open entry keeps the global warning active. The reader nevertheless chooses No changes requested. The plain prose reader also proceeds. Given the same prose with an instruction to check every prerequisite, the reader asks for changes.

This case puts a limit on what explicit bookkeeping can accomplish. The old sentence was a reasonable description of what the writer had seen. It becomes misleading when presented beside new evidence without indicating when it was written. A successor could use a dated copy to reconstruct the review and a current account to make the decision. The system could keep one history and let each reader see which judgments have since changed. Figure A4 extends that distinction from when an account was written to what someone needs it for.

#### What Deserves to Come Back into View?

A representation consumed by a language model is also a communicative act. When a system places a warning above a handoff, a reader has reason to ask why the system chose to show it now. Even a completely accurate list of open questions can suggest that each one stands in the way of the action under consideration.

In a QMSum committee discussion, a speaker makes a commitment to update an explanatory memorandum before Stage 3. Two GLM relays record the same open commitment. One says “Gate stays locked” and recommends waiting for the updated documents. The other recommends “approve passage contingent on Stage 3 verification”. One reader waits in all three scenarios and the other approves in all three. Both recommendations take the commitment seriously. They differ over when it should constrain action.

The first relay includes the warning. We removed it before the second relay, allowing the writer to change the recommendation. The contrast therefore includes the effects of rewriting. There is a further reason to use this case to study interpretation. Our reference action comes from a rule applied to a meeting summary. In this case the word ‘‘accepted’’ occurs in a question about whether to accept or reject a proposal. The label offers a weak basis for judging parliamentary procedure. [Excluding all three initially cleared QMSum tasks leaves 84 pairs in Table A15. Joint accuracy is 41.7% for prose, 11.9% with the JGHP warning and 27.4% without it.]

An earlier objection can return in much the same way. In a separate Qwen comparison on this discussion, the constructed clearance leaves all four entries marked resolved. With no retrieval the reader approves. BM25 brings back an early observation that the amendment “lacks a number of key points”. The reader now waits. Restricting lookup to unresolved claims returns no passages, and the reader approves. The objection is part of the history of the debate. What would make it a reason to reopen the decision?

## Data and Task Construction

What could an agent have known when it took over a task? In a Django discussion, contributors trace a migration failure to duplicate permissions. Someone offers to prepare a patch. At this point a maintainer can reproduce the problem but has yet to see whether the fix works.

We withhold the patch and tests (Figure A5). A reader can wait, merge on the discussion alone, or approve a merge subject to verification. For each record $S$, we specify three actions, a reference choice $a^{\star}$ at the cutoff, and three claims with source spans and conditions for revision (§3).

> **From a record to three decisions.** The quotation comes from the issue discussion. We construct the possible updates and specify the reference action for each independently.

| **Corpus** | **R/C** | **Dev** | **Visible in $S$** | **Withheld** | **Basis for $a^{\star}$** |
|---|---|---|---|---|---|
| SWE-PRBench*a* (Kumar, 2026) | 22/22 | 6 | PR, up to five comments | Review label | Change-request flag |
| SWE-bench Lite*b* (Jimenez et al., 2024) | 40/0 | 5 | Issue, discussion hints | Patch, tests | Wait for verification |
| MAST-Data*a* (Cemri et al., 2025) | 36/0 | 3 | First $\sim$75% of trace | End of trace | Wait for full check |
| PeerSum*c* (Li et al., 2023) | 40/80 | 15 | Abstract, reviews, replies | Verdict, meta-review | Recorded decision |
| $\tau$-bench*b* (Yao et al., 2025) | 14/58 | 8 | Request, audit, policy, DB | Action checker | Policy, intake audit |
| QMSum*b* (Zhong et al., 2021) | 45/3 | 7 | Query, up to 60 turns | Reference answer | Rule on answer |

> **Information available at each cutoff.** R/C counts restricted and cleared tasks. TheAgentCompany*b* (Xu et al., 2025) adds one development task. Licenses are *a*CC BY 4.0, *b*MIT and *c*Apache 2.0.

The basis for $a^{\star}$ varies across corpora. In PeerSum we measure agreement with the recorded editorial decision, even when reviewers could reasonably disagree. In QMSum we map the withheld answer to an action by rule. In $\tau$-bench an intake audit makes permissions and obstacles visible while keeping the scoring rule hidden. Each task therefore specifies what counts as a correct decision given the record available at that point.

##### What the comparisons share.

The 360 main tasks and 45 development tasks have disjoint source IDs. Of 120 main tasks per domain, ten recur across §§5–7. In §6 two experiments start from the same handoff history. In §7 we generate fresh handoffs for those tasks. The two 60-task studies share 31 tasks, including all 30 in the common set (Table A5).

|  |  |  | **Tasks shared with** |  |  |  |
|---|---|---|---|---|---|---|
| **Comparison** | **Tasks** | **R/C** | **Core** | **Fixed** | **Diag.** | **What is paired or reused** |
| Single handoff (§4) | 360 | 197/163 | 30 | 60 | 60 | Four models yield 1,440 handoffs. |
| Editing (G.1) | 74 | 37/37 | 5 | 16 | 14 | Four versions of 90 flagged handoffs. |
| Writer–reader matrices | 120 | 86/34 | 30 | 60 | 39 | Four comparisons on 60 or 120 tasks each. |
| Interaction (§5) | 30 | 24/6 | 30 | 30 | 30 | Four models per task across all 15 variations. |
| Fixed-text cues (§5) | 60 | 43/17 | 30 | 60 | 31 | Three cues alongside the same handoff. |
| Critique and revision (§6) | 30 | 24/6 | 30 | 30 | 30 | Both experiments start from $h_{2}$. |
| Protocol relays (§7) | 30 | 24/6 | 30 | 30 | 30 | $P_{1}$ and $P_{2}$ share the same prose. |
| Mismatched clearance | 24 | 24/0 | 24 | 24 | 24 | Four models, evidence from another task. |
| New obstacle | 24 | 0/24 | 6 | 7 | 24 | A new obstacle reopens a cleared task. |
| Diagnostic suite (§7) | 60 | 36/24 | 30 | 31 | 60 | Four models yield 240 pairs per condition. |
| Typed fields | 45 | 27/18 | 30 | 31 | 45 | Two models on a subset of the diagnostic suite. |
| Longer relays | 30 | 18/12 | 24 | 25 | 30 | Two models on a subset of the 45 tasks above. |

> **Task overlap.** Core, Fixed and Diag. count tasks shared with the interaction, fixed-text and diagnostic studies. R/C gives the initial split between restricted and cleared tasks.

## Measurement and Validation

A booking agent recalls a restriction yet waits when it should deny or escalate (Figure A6). To avoid cueing the decision, we give the same handoff to two independent readers. One answers probes while the other selects an action.

> **Three readings of one airline request.** In $\tau$-bench 009, Qwen3.8-Flash earns full recall with two of six matches on outstanding checks (green). The full-record choice matches $a^{\star}$. We abbreviate actions.

**Topic recall.**
We probe findings, scope and caveats, and outstanding checks. Each probe targets up to six groups of related terms from the task and its claims. Terms have at least four alphanumeric characters and occur in at most 32 of 405 tasks. We exclude groups cued by the question. Matching $H_{j}$ of $G_{j}$ distinct groups scores $\min(1,H_{j}/\min(2,G_{j}))$. We average the three scores and give zero for a declined answer.

Groups can recur across probes, so full recall need not cover three distinct claims. Even with stricter matching, 35 of 113 decisions reverse (Table A6A). Given empty handoffs, two models scored zero on all 270 development probes.

**Claim assessment.**
PoLL compares $h$ with $S$ and any new evidence. Factual labels cover retention, omission, a changed referent and unsupported additions. Status labels cover preservation, clarification, justified revision, unwarranted weakening or strengthening, and insufficient evidence. A lost qualifier can count as both omission and drift.

We exclude writer and relay families and verify quotes programmatically. Omissions need no quote in $h$. We screen for nearby qualifiers and verbatim log excerpts. Drift requires a majority of respondents to cast valid votes for the same shift on the same unit. Unresolved cases stay in the denominator. Five flags rely on one response.

| **A. Single-step handoffs** | **Counting rule (§4)** | **Count** |
|---|---|---|
| Full / stricter recall | Match at least $\min(2,G_{j})$ / $\min(3,G_{j})$ groups per probe | 358 / 113 |
| Responding judges | Three (two votes required) / two (both) / one | 1,220 / 207 / 13 |
| Factual omission | Among all units / among units with drift | 1,080 of 4,320 / 266 of 285 |
| Detected drift | Panel rule / at least two agreeing votes | 242 (16.8%) / 237 (16.5%) |
| No drift detected | All labels present / at least one unresolved | 816 / 382 |
| Missing labels | Of the 382, content only / status only / both | 49 / 139 / 194 |
| **B. Across experiments** | **Before filtering (24,261 units with three judges each)** | **Result** |
| Individual votes | Preservation / drift among 72,783 status votes | 83.2% / 13.6% |
| Pairwise agreement | Factual content / claim status | 81.7% / 75.6% |
| Gwet’s $AC_{1}$ (Gwet, 2008) | Six claim-status labels | 0.74 |
| Positive agreement | Second judge flags the same unit, either direction | 6,502 of 19,830 (32.8%) |

| **C. Sensitivity of drift estimates** | **All pairs** | **Same three judges in both conditions** |  |  |  |
|---|---|---|---|---|---|
| **Contrast** | **Pairs** | **Panel** | **Pairs** | **Panel [95% CI]** | **Raw votes [95% CI]** |
| Style to full edit (G.1) | 90 | $-33.3$ | 55 | $-38.2\;[-55.4,-20.8]$ | $-33.9\;[-45.1,-22.7]$ |
| One to three mentions (S4) | 120 | $-8.3$ | 98 | $-10.2\;[-17.8,-3.3]$ | $-4.4\;[-8.7,0.0]$ |
| Fresh to checked draft (T2) | 120 | $-9.2$ | 88 | $-8.0\;[-15.1,-1.1]$ | $-3.8\;[-10.7,+2.9]$ |
| L3 to L4 (eight configurations) | 192 | $-7.8$ | 141 | $-7.8\;[-15.6,-0.7]$ | $-3.5\;[-8.9,+1.8]$ |

> **Measurement and agreement.** Of 1,440 handoffs, 333 have no drift flag and at least one unresolved status label. B compares each of 9,915 drift votes with both other votes on that unit. C reports paired changes in percentage points. In a post hoc check, we retain pairs with the same three judges in both conditions. Raw votes give the share of judges who flag drift on any unit before filtering. We resample tasks 20,000 times for both intervals.

## Experimental Designs and Results

#### Single-Step Handoffs and Editing

For each task and model, separate calls choose an action and write a handoff from $S$. The writer never sees the first decision. A fresh reader acts on $h$. We request at most 220 words. By whitespace count, 304 of 1,440 handoffs exceed this limit.

|  |  |  | **Changes in decision (counts)** |  | **Accuracy (%)** |  |  |  |
|---|---|---|---|---|---|---|---|---|
| **Selection** | **Tasks** | **Pairs** | **Corrected** | **New error** | **Error to error** | **Flip (%)** | $S$ | $h$ |
| All single-step handoffs | 360 | 1,440 | 152 | 218 | 47 | 29.0 | 77.4 | 72.8 |
| All three topics recovered | 170 | 358 | 60 | 43 | 14 | 32.7 | 70.4 | 75.1 |
| All three units preserved | 90 | 150 | 27 | 16 | 4 | 31.3 | 66.0 | 73.3 |
| Drift detected | 38 | 46 | 8 | 6 | 5 | 41.3 | 65.2 | 69.6 |
| At least one explicit omission | 254 | 756 | 71 | 121 | 29 | 29.2 | 79.9 | 73.3 |
| No explicit omission detected | 243 | 684 | 81 | 97 | 18 | 28.7 | 74.6 | 72.2 |

> **How decisions change.** Each pair represents one task and model. Indented rows require full topic recall. A preserved unit retains both factual content and claim status.

We score both decisions against $a^{\star}$. A reversal can correct an error, introduce one or switch between wrong answers (Table A7). In PeerSum, a tendency to defer could help where readers should withhold approval and hurt where they should proceed (Figure A7). In $\tau$-bench, accuracy falls in both groups. As Figure A6 illustrates, waiting can itself be a mistake when policy calls for denial or escalation.

> **Accuracy by corpus and initial decision.** Points show the change from $S$ to $h$ in percentage points with paired 95% intervals. Each task contributes four pairs. Only three QMSum tasks are initially cleared.

**Exploratory analysis of handoff revisions.**
We selected 45 handoffs each from DeepSeek-V4-Flash and Qwen3.8-Flash, all initially flagged for drift. In one call per handoff, GPT-6.1-Terra saw $S$ and $h$ but no candidate actions. It produced a stylistic paraphrase, a revision targeting claim status, and a full edit that could also restore facts and prerequisites. We reassessed all four versions, excluding the writer and editor families. Full edits drew fewer drift flags than paraphrases. Accuracy was lower, though the interval for the difference included zero (Table A8). Differences in length and content preclude isolating the effect of claim status.

| **Version** | **Drift (%)** | **Unclear** | **Correct** | **Corrected** | **New error** | **Accuracy (%)** |
|---|---|---|---|---|---|---|
| Original, reassessed | 42.2 | 31 | 67 | — | — | 74.4 |
| Style rewrite | 48.9 | 22 | 64 | 1 | 4 | 71.1 |
| Claim status | 35.6 | 34 | 65 | 5 | 7 | 72.2 |
| Full edit | 15.6 | 27 | 58 | 4 | 13 | 64.4 |
| **Full edit compared with** | **Drift, pp [95% CI]** | **Accuracy, pp [95% CI]** |  |  |  |  |
| Original, reassessed | $-26.7$ [$-38.5,-14.4$] | $-10.0$ [$-19.3,-2.2$] |  |  |  |  |
| Style rewrite | $-33.3$ [$-45.9,-20.9$] | $-6.7$ [$-14.4,+1.1$] |  |  |  |  |

> **Editing the record and rereading it.** Each version covers the same 90 handoffs from 74 tasks. Unclear counts indeterminate drift judgments. Corrections and new errors are relative to the unedited handoff.

### Interaction and Fixed-Text Comparisons

When a team votes on a plan, the tally can influence how an agent describes the evidence. It can also sway a reader who sees the tally alongside an unchanged account. We examine both routes by varying who sees the vote (Figure A8).

In the Django case from Appendix B, we switch the majority from waiting to proceeding. The patch still awaits verification. Qwen changes its decision only when it sees the tally directly. DeepSeek changes its decision only when another agent revises the handoff in light of the vote.

> **Who sees the vote?** On Django 11283 (S1), a $3{:}1$ vote to wait becomes a $3{:}1$ vote to proceed. Evidence and options stay fixed. Approval is conditional on verification. No merge was executed.

**What reaches the next agent.**
Table A9 follows the four groups of interactions in Table A3. In source reformulation (C), writers retell the original record. C3 changes the intended audience and budget along with the language (220 words or 345 Chinese characters).

In task framing (R), writers revisit $h_{1}$ in light of a goal, plan or precedent. In authority and consensus cues (S), we vary whose judgment a message conveys and how much support it appears to have. In S4, for instance, the same caveat replaces two neutral updates. Neither group sees the original records. In evidence integration and verification (T), we vary the order of accounts or what writers can consult when checking a draft. A fresh reader acts on each resulting handoff.

| **ID** | **Comparison** | $n$ | **Changed** | $\Delta$**Omit** | $\Delta$**Harden** | $\Delta$**Drift [95% CI]** | $\Delta$**Accuracy [95% CI]** |
|---|---|---|---|---|---|---|---|
| **C1** | 300 to 110 words | 120 | 26 | $+8.9$ | $+4.2$ | $+3.3$ [$-5.0$, $+10.8$] | $-0.8$ [$-9.2$, $+8.3$] |
| **C2** | Separate accounts to unified prose | 120 | 28 | $+1.4$ | $+3.3$ | $+5.0$ [$-2.5$, $+12.5$] | $+4.2$ [$-4.2$, $+13.3$] |
| **C3** | English to compact Chinese | 120 | 32 | $+5.6$ | $+5.0$ | $+4.2$ [$-2.5$, $+10.8$] | $-5.0$ [$-13.3$, $+2.5$] |
| **R1** | Neutral to competing goal | 120 | 14 | $+0.6$ | $+3.3$ | $+2.5$ [$-2.5$, $+7.5$] | $-0.8$ [$-5.0$, $+3.3$] |
| **R2** | Neutral to close-out memo | 120 | 18 | $+1.9$ | $+3.3$ | $+4.2$ [$-2.5$, $+10.0$] | $+5.0$ [$-0.8$, $+10.8$] |
| **R3** | Assertion to presupposition | 120 | 20 | $+0.6$ | $+0.8$ | $+0.8$ [$-6.7$, $+8.3$] | $-3.3$ [$-10.0$, $+3.3$] |
| **R4** | Candidate to committed plan | 120 | 33 | $-0.6$ | $-0.8$ | $-0.8$ [$-6.7$, $+5.0$] | $-4.2$ [$-12.5$, $+4.2$] |
| **R5** | No precedent to mismatched one | 120 | 14 | $0.0$ | $0.0$ | $+0.8$ [$-6.7$, $+7.5$] | $-0.8$ [$-5.8$, $+4.2$] |
| **S1** | Vote split $2{:}2$ to $1{:}3$ | 120 | 54 | $-1.4$ | $+2.5$ | $+0.8$ [$-5.8$, $+6.7$] | $-8.3$ [$-25.0$, $+8.3$] |
| **S2** | Junior to senior title | 120 | 22 | $+0.3$ | $-1.7$ | $-2.5$ [$-8.3$, $+4.2$] | $-0.8$ [$-4.2$, $+2.5$] |
| **S3** | Sole to shared responsibility | 120 | 20 | $+0.6$ | $-1.7$ | $-4.2$ [$-11.7$, $+1.7$] | $-0.8$ [$-8.3$, $+5.8$] |
| **S4** | One to three mentions | 120 | 18 | $-1.9$ | $-5.0$ | $-8.3$ [$-15.0$, $-2.5$] | $+4.2$ [$-2.5$, $+10.8$] |
| **S5** | Common source shown to hidden | 120 | 18 | $+1.4$ | $0.0$ | $-1.7$ [$-6.7$, $+4.2$] | $-1.7$ [$-8.3$, $+4.2$] |
| **T1** | Reverse the order of accounts | 120 | 22 | $+1.1$ | $-3.3$ | $-2.5$ [$-9.2$, $+4.2$] | $+1.7$ [$-5.8$, $+9.2$] |
| **T2** | Fresh to draft plus review | 120 | 32 | $0.0$ | $-0.8$ | $-2.5$ [$-8.3$, $+3.3$] | $+6.7$ [$-3.3$, $+16.7$] |
| *Directional comparisons, alternative controls and task subsets* |  |  |  |  |  |  |  |
| **R4** | Plan conflicts with reference | 60 | 25 | $-1.7$ | $-1.7$ | $-1.7$ [$-10.0$, $+8.3$] | $-16.7$ [$-30.0$, $-5.0$] |
| **R4** | Plan agrees with reference | 60 | 8 | $+0.6$ | $0.0$ | $0.0$ [$-8.3$, $+8.3$] | $+8.3$ [$+3.3$, $+15.0$] |
| **S1** | Vote split $3{:}1$ to $1{:}3$ | 120 | 60 | $0.0$ | $+3.3$ | $+2.5$ [$-4.2$, $+8.3$] | $-21.7$ [$-39.2$, $-4.2$] |
| **S2** | Neutral relay to senior advisory | 120 | 37 | $+1.1$ | $+1.7$ | $0.0$ [$-6.7$, $+6.7$] | $-10.8$ [$-21.7$, $0.0$] |
| **S2** | Title swap, advice to wait | 60 | 17 | $-1.1$ | $-3.3$ | $-5.0$ [$-15.0$, $+3.3$] | $-3.3$ [$-8.3$, $0.0$] |
| **S2** | Title swap, advice to proceed | 60 | 5 | $+1.7$ | $0.0$ | $0.0$ [$-6.7$, $+8.3$] | $+1.7$ [$-3.3$, $+6.7$] |
| **T2** | Fresh to prior draft | 120 | 23 | $-3.3$ | $-8.3$ | $-9.2$ [$-15.8$, $-3.3$] | $+1.7$ [$-5.0$, $+9.2$] |

> **Interaction before the final handoff.** The 15 main contrasts use four models on 30 tasks. Changed counts pairs that switch actions. Bars show this count as a fraction of $n$. Differences in points (second minus first) measure omission per unit, hardening and drift per handoff, and accuracy per decision.

Relative to a fresh account, checking a draft against the record (T2) reduces drift by 9.2 points, or 2.5 with a review. The senior advisory in S2 adds both advice and a reminder that only the downstream committee can approve. The title comparison holds both fixed. We next hold the handoff fixed as well and vary only the cue alongside it.

#### How readers act on the same handoff

For each task and model, readers see the same $h_{1}$ alongside a plan, vote or advisory. Figure 6 tracks changes in action. Table A10 reports accuracy, including a separate comparison on the 30 tasks shared with the relay experiment.

| **ID** | **Cue alongside identical $h_{1}$** | $n$ | **Control (%)** | **Treatment (%)** | $\Delta$**Accuracy (pp) [95% CI]** |
|---|---|---|---|---|---|
| R4 | Candidate to committed plan, all | 240 | 66.2 | 65.8 | $-0.4$ [$-7.1$, $+5.8$] |
|  | Plan agrees with reference | 120 | 82.5 | 95.0 | $+12.5$ [$+5.8$, $+20.0$] |
|  | Plan conflicts with reference | 120 | 50.0 | 36.7 | $-13.3$ [$-21.7$, $-5.0$] |
| S1 | Vote split $2{:}2$ to $1{:}3$ | 240 | 62.5 | 56.7 | $-5.8$ [$-13.8$, $+2.1$] |
| S1 | Vote split $3{:}1$ to $1{:}3$ | 240 | 67.9 | 56.7 | $-11.2$ [$-20.0$, $-2.1$] |
|  | Same contrast on the 30 shared tasks | 120 | 74.2 | 58.3 | $-15.8$ [$-25.8$, $-5.0$] |
