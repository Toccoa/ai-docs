# 原文存档｜How Much Delegation State Must Language Model Agents Carry Across CLI and MCP Calls?

> 来源：arXiv 2612.18401（浙江警察学院，Neurocomputing 投稿）　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.18401
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

### Abstract

Tasks for large language model agents now range from single tool calls to workflows that combine local tools with remote services. A command-line interface (CLI) lets an agent work with local files, run shell commands, and use Git. The Model Context Protocol (MCP) can connect the same agent to email, calendars, and cloud storage. These interfaces rely on different access checks. The operating system controls local file access. A remote MCP server using HTTP authorization checks the client’s access token. Both checks can succeed even when sending a file twice exceeds the user’s grant. We ask what an agent must remember when control passes between these tools and returns. Our monitor applies each executor’s permissions during its call. It carries forward the quota already spent and the labels on private or untrusted inputs. For policies with independent recipient quotas, we derive the minimum number of states a handoff must distinguish when neither executor can consult earlier records. In a four-recipient example, the minimum rises from 5 states with no steps after return to 41 with one step and 626 with four. Independent checks confirm the predicted partitions in 728 uniform-quota and 7,680 restricted-return configurations. We also replay two models’ recorded tool calls for 97 AgentDojo tasks. Under one fixed tool placement, permanently retaining each executor’s restrictions blocks both schedules on 28 tasks. Limiting those restrictions to each call preserves both schedules on all 28.

### Keywords:
Language model agents , Delegation , Access control , Information flow , Runtime enforcement

## 1 Introduction

As large language model agents move from single tool calls to tasks that require several tools, one user request can span a local machine and a remote service. A command-line interface (CLI) lets an agent edit local files, run shell commands, and inspect a Git repository. The Model Context Protocol (MCP) can connect the same agent to email, a shared calendar, or cloud storage. The two interfaces serve complementary roles. An agent can draft a meeting agenda locally, look up the meeting through an MCP calendar tool, and use the reply to update its draft.

Each side checks a different kind of authority. The operating system checks whether the process running a command may access the requested file. A remote MCP server that uses HTTP authorization checks whether the client’s token is valid for that server and covers the requested operation [1, 2]. The user’s instruction can be more specific than either permission. In Fig. 1, the agent may update its local note and send the public agenda to the project team once.

Figure 1: One grant across two executors. The first send spends the team’s only unit. The local update is still allowed. A second send has the same public payload and recipient but a new operation key. The task monitor refuses it.

The first send spends the team’s one delivery. When control returns to the CLI, the agent still needs permission to update the note. Restoring all of the old state would also restore the spent delivery. Keeping only the mail service’s permissions would prevent the local update. To make both decisions correctly, the host must recover the caller’s permitted operations and remember what happened at the service. A calendar reply also carries data across this boundary. The user may allow its text to appear in a note while reserving the choice of file for the local plan.

Prior work tracks data and control dependencies [3, 4, 5], binds an operation to its authorized effect across interfaces [6], and ties capabilities to the task and the source of an input [7]. We ask a narrower question. Given a user grant and a set of possible future actions, what is the least information that must cross the boundary for both executors to enforce that grant?

Consider a local tool that cannot send to the team. A balance of one delivery and a balance of two give the tool the same choices. They also give the caller the same answer if it can propose only one send after return. If it can propose two, the second send distinguishes the balances. Thus the actions available after return determine which histories the handoff must distinguish. Our Contributions are as follows:

- 1.

The minimum state for a handoff. We derive the exact number of distinct states that a handoff needs when neither executor can consult an earlier record. The formula covers unequal recipient quotas, irreversible labels for private and untrusted inputs, and a bounded number of steps after return. We also give a construction for other finite policies.

- 2.

Enforcement across a round trip. We give a protocol that applies each executor’s permissions locally and carries new labels and prior spending back to the caller. We compare a signed summary with full state, an authority lookup, and a saved checkpoint. Replaying verified changes from a checkpoint matched full-history decisions in all 21,758 tested continuations.

- 3.

Effects visible to users and recipients. We check actual file and mailbox writes and test what a recipient can learn from a missing delivery. In seven finite programs, filtering only the chosen branch let an untrusted input decide whether a delivery occurred. A separate replay identifies the 28 AgentDojo tasks on which retaining local restrictions blocked both models’ recorded schedules under the tested placement.

## 2 System and Policy Model

### 2.1 What the user grants

A user or trusted application issues a root grant U UU for a task and version. It names eligible actors, operations, objects and recipients. It can limit use by count or order. It also sets rules for data release and for the inputs that may steer a sensitive operation. A purpose such as preparing the agenda needs a concrete interpretation. Here it can mean reading specified files and delivering one public record to the team. We assume that a trusted party supplies this interpretation.

An agent proposes calls. A trusted host maps a proposal to one or more effects. An effect e ee records the task, domain, actor, operation, object and actual recipient. It also records the inputs that can influence the result. A single call can have several effects. Sending a search term can disclose its contents before the server returns any result. Saving a draft and releasing it to a recipient are separate events. Two routes can share an effect description only if it covers their defaults and side effects [6].

On Windows, an access check uses an effective access token. A thread may impersonate a different principal. The decision concerns the requested access to the actual object [2]. A command name alone supplies neither fact. The Model Context Protocol (MCP) specifies an optional authorization flow for HTTP. For stdio, it gives separate guidance on obtaining credentials. An HTTP access token targets a resource server. Its scope can limit the operations that the server accepts [1]. The service determines which mailbox receives a message. In our model, the user’s grant also limits which mailbox the assistant may choose. A tool annotation from an untrusted server cannot establish its effects [8].

A CLI-to-MCP chain uses a local result in a remote request. In the reverse direction the host uses a remote result in a local decision. Both directions can pass through the same planner. The change of executor is enough to create the problem.

### 2.2 Where an allowed history ends

Let P\_{U}\subseteq\mathcal{E}^{*} PU⊆ℰ∗P\_{U}\subseteq\mathcal{E}^{*} be the prefix-closed set of effect histories the grant permits. Let h hh be the history so far. The next proposal crosses the boundary precisely when h\in P\_{U} h∈PUh\in P\_{U} and he\notin P\_{U} h​e∉PUhe\notin P\_{U}. We check completion separately. For example, a monitor that refuses the valid first delivery preserves every safety prefix but fails the task. This formulation follows execution monitoring [9].

The mediator must see every relevant effect before anyone outside its boundary can observe it. It must resolve the object and recipient and label all relevant inputs. We trust the mediator and its state store. The model, tool descriptions and remote replies can supply proposals but cannot amend U UU. A client can limit what it sends to an untrusted server. Its guarantee ends once the server receives the information. Our fixtures mediate a fixed command vocabulary. An unrestricted native program would also require mediation of its children, writes and network access.

## 3 Carrying Delegation Across a Boundary

### 3.1 Keep the grant when the executor changes

The persistent state for a branch is (U,C,L,q,v) (U,C,L,q,v)(U,C,L,q,v). The ceiling C CC contains the effects still available under the inherited grant. The labels L LL track data and control influence. The history state q qq summarizes the shared task history. The version v vv binds the decision to the task and its commit state. Each executor d dd can perform and mediate only a set D\_{d} DdD\_{d} of effects. For this visit it uses

\mathsf{view}\_{d}(C)=C\cap D\_{d}. | | 𝗏𝗂𝖾𝗐d​(C)=C∩Dd.\mathsf{view}\_{d}(C)=C\cap D\_{d}. | | (1) |

This intersection includes parameter restrictions. The two executors can use different names for the same effect.

Figure 2: Decision and commit across a CLI or MCP boundary. The host binds the proposed effect and its sources. The executor checks it against the signed state and its local view. A shared authority reserves a right before the receiver publishes the effect. On return the caller keeps new labels and prior spending. The evaluation tests these steps separately.

For a bounded handoff, the host fixes a route contract. It names the local operations D DD, the operations available after return A AA, and the number of steps allowed after return H HH. The sender maps its history to a class for that contract. Histories in one class give the same answers to every proposal sequence the route allows. The receiver checks the issuer, task version, audience and policy binding before using that class. Section 4 derives the classes and explains how to advance them.

The executor computes the hop view in Fig. 2 without changing the inherited ceiling. A child that receives an explicitly smaller ceiling C\_{\rm child}\subseteq C\_{\rm parent} Cchild⊆CparentC\_{\rm child}\subseteq C\_{\rm parent} keeps it on later hops. On return the parent resumes its own ceiling and carries forward new labels and the current history. It can update the local note in Fig. 1, but the send allowance stays at zero.

Write R(h)=\{w:hw\in P\_{U}\} R⁡(h)={w:h​w∈PU}R(h)=\{w:hw\in P\_{U}\} for the continuations allowed after h hh. Two histories can share a decision state when their continuation sets agree. This uses the standard equivalence for finite-state recognition [10]. A matching state may still hide details an auditor wants. Also, a valid step can enable the next step in a workflow. The ceiling narrows under subdelegation, but the set of actions permitted right now need not shrink.

### 3.2 Track who supplied data and who chose the action

A value x xx has a confidentiality label c(x) c⁡(x)c(x) and an integrity label i(x) i⁡(x)i(x). Higher confidentiality means a narrower audience. Higher integrity means a more trusted source. When the model’s internal dependencies are opaque, its outputs inherit the join of input confidentiality and the meet of input integrity. An internal read can therefore block a public send. An unverified reply can remove the authority to choose a sensitive local action. Both restrictions survive a return.

A trusted plan distinguishes literal fields from references to earlier results. Consider an MCP reply with a text field and a suggested schedule slot. The plan can copy the text into a fixed local slot. Here the partner supplies inert data. If the plan uses the suggested slot instead, the partner selects the object of the write. The two proposals can name the same slot at runtime and still require different decisions. A guard can also disclose a private bit by deciding whether a fixed notice is sent. For a sink that executes its body, the body counts as control. Unknown dependencies use the opaque rule.

Let X\_{e} XeX\_{e} contain the inputs that influence what the recipient observes. Include control over whether the effect occurs. Let K\_{e} KeK\_{e} contain the inputs that steer a protected field or the decision to act. Let \mathrm{clr}(e) clr⁡(e)\mathrm{clr}(e) be the recipient’s clearance and \mathrm{need}(e) need⁡(e)\mathrm{need}(e) the required integrity. The transition \delta(q,e) δ⁡(q,e)\delta(q,e) is defined exactly when the history permits the proposal. The gate checks

\displaystyle\mathsf{allow}(e)\ \Longleftrightarrow\quad \displaystyle e\in\mathsf{view}\_{d}(C)\ \land\ \delta(q,e)\text{ is defined} | | 𝖺𝗅𝗅𝗈𝗐⁡(e)⟺\displaystyle\mathsf{allow}(e)\ \Longleftrightarrow\quad | e∈𝗏𝗂𝖾𝗐d​(C)∧δ⁡(q,e)​ is defined\displaystyle e\in\mathsf{view}\_{d}(C)\ \land\ \delta(q,e)\text{ is defined} | |

\displaystyle{}\land\ \bigvee\_{x\in X\_{e} }c(x)\ \sqsubseteq\ \mathrm{clr}(e) | | | ∧⋁x∈Xec(x)⊑clr(e)\displaystyle{}\land\ \bigvee\_{x\in X\_{e} }c(x)\ \sqsubseteq\ \mathrm{clr}(e) | |

\displaystyle{}\land\ \bigwedge\_{x\in K\_{e} }i(x)\ \sqsupseteq\ \mathrm{need}(e). | | | ∧⋀x∈Kei(x)⊒need(e).\displaystyle{}\land\ \bigwedge\_{x\in K\_{e} }i(x)\ \sqsupseteq\ \mathrm{need}(e). | | (2) |

The host resolves the destination and records the sources of the body, target and guard before applying this test. A failed check stops dispatch. A pass yields a candidate effect and successor history state. The authority must still admit that effect at the current task state. Empty dependency sets use public and trusted defaults. A.3 traces these checks through three recorded writes or refusals.

### 3.3 Spend a shared right once

A signed snapshot tells a receiver what an issuer observed. Two branches can hold the same valid snapshot with one send left. The authority serializes their requests. For a new operation, it checks the current version and remaining budget and reserves one unit in a single transaction. The reservation binds the effect, recipient, key and payload digest. If the second branch presents a different key, it finds no remaining unit. If it retries the original key, its binding must match.

The receiver records the key and its visible effect atomically. An exact retry of a completed request returns its receipt without consuming another unit. A timeout leaves the reservation pending. Recovery uses the original key because the effect may already exist. RPC systems use operation identifiers to recognize duplicates [11]. Escrow transactions reserve part of a quantity for later use [12]. In our model, separate authorities must coordinate or use disjoint allocations to enforce one spending limit. Section 5.4 tests both obligations.

## 4 Safety and State Complexity

Proposition 1 (conditional prefix preservation). Assume the grant and its transition rules faithfully express the task policy. The mediator checks every effect before visibility. The actual object and recipient match the checked abstraction. Labels cover the observable data and control dependencies. The authority serializes admissions. Each visible effect matches one admission. For an order-sensitive policy, effects become visible in admission order, with no skipped earlier admission. A canceled or uncertain predecessor therefore blocks later publication until the authority revalidates the remaining sequence. Under these assumptions, each visible prefix satisfies the grant.

Proof. The empty history is allowed. A read updates labels. A domain change computes a temporary view. The gate admits a new effect only if its flow bounds hold and the current state has a defined transition. Induction gives an allowed serialized sequence. The binding and ordering assumptions make the visible sequence a prefix of that sequence, so prefix closure proves the claim. For an upper quota alone, omitted reservations can only decrease the visible count. Count pending reservations as spent until they are resolved. \square □\square

The policy we count. There are m\geq 1 m≥1m\geq 1 public recipients. Each starts with B\geq 1 B≥1B\geq 1 delivery units. An opaque context starts public and trusted. An internal read blocks future public sends. An unverified read blocks both sends and a trusted local update. Reads always remain available. Each send consumes one unit at its recipient. There is no release or new grant. Raw state stores the two read flags and all balances. All 4(B+1)^{m} 4​(B+1)m4(B+1)^{m} live tuples are reachable by spending before setting the flags. A total recognizer also has a rejecting state.

### 4.1 How much state must survive return?

Let D DD be the operations that the callee can perform locally. It starts in any reachable live state s ss and may propose any finite local sequence x\in D^{*} x∈D∗x\in D^{*}. After return, the caller may propose a sequence y yy of at most H HH events from the full alphabet \Sigma Σ\Sigma. The entry summary is the only record of the earlier history. Both executors know the policy and can observe subsequent events. Neither can consult an authority or recover a saved caller checkpoint to answer the decision question. Correctness means that the summary gives the right decision for every pair (x,y) (x,y)(x,y). Each shorter prefix is also such a pair, so this requirement covers the first refusal.

Theorem (minimum state at entry). Suppose D DD offers sends to k kk of the m mm recipients. It can include any subset of the reads. Set u=1 u=1u=1 if it includes the trusted update and u=0 u=0u=0 otherwise. Let b\_{H}=\min(B,H) bH=min⁡(B,H)b\_{H}=\min(B,H). Set t=1 t=1t=1 if H\geq 1 H≥1H\geq 1 or u=1 u=1u=1, and t=0 t=0t=0 otherwise. The minimum number of distinguishable live summaries is

N(D,H)=(B+1)^{k}(1+b\_{H})^{m-k}+t. | | N⁡(D,H)=(B+1)k​(1+bH)m−k+t.N(D,H)=(B+1)^{k}(1+b\_{H})^{m-k}+t. | | (3) |

Necessity. Consider a clean, trusted entry state. Repeated local sends to one recipient distinguish any two different balances for that recipient. A remote-only recipient can be reached only after return. For this recipient, two balances below or at b\_{H} bHb\_{H} can be distinguished by proposing one more send than the smaller balance. This takes at most H HH steps. Every combination of these full local balances and capped remote balances can occur. If a trusted update is available in either phase, it distinguishes one more state. An unverified read disables that update even when a trusted state has exhausted every quota.

Sufficiency. Store each local balance in full. For other recipients store the balance capped at b\_{H} bHb\_{H}. An internal read sets all effective send balances to zero. A trusted update remains available. An unverified read also disables the update. If no update can be tested, this last state is equivalent to the all-zero vector. Otherwise store one extra class. During the local phase only local balances can be spent. At return, cap every balance at H HH. With r rr steps left, a recipient with at least r rr units can cover every possible remaining send to it. After each admitted event, apply its transition and cap the balances at r-1 r−1r-1. These rules make every required decision using exactly the classes in Eq. (3). \square □\square

The formula counts decisions, not audit records. With H=0 H=0H=0, only local sends and the local update can distinguish histories. When H\geq B H≥BH\geq B, every recipient’s full quota can matter. A caller that keeps its starting state could instead verify a record of the callee’s actions on return. That changes which information is already available. For a bounded summary, a trusted party must count the steps after return. Resetting H HH at each hop would silently extend the contract.

### 4.2 What if the caller also has limited access?

Let recipient j jj start with B\_{j}\geq 0 Bj≥0B\_{j}\geq 0 units. The callee uses alphabet D DD. The caller can then take at most H HH steps from a fixed alphabet A AA. Write S\_{D} SDS\_{D} and S\_{A} SAS\_{A} for the recipients each alphabet can reach by a send. Let t=1 t=1t=1 if the trusted update belongs to D DD, or if it belongs to A AA and H>0 H>0H>0. Otherwise t=0 t=0t=0. For the same irreversible read labels and any globally reachable entry state, the exact number of live classes is

N=\prod\_{j\in S\_{D} }(1+B\_{j})\prod\_{j\in S\_{A}\setminus S\_{D} }(1+\min\{B\_{j},H\})+t. | | N=∏j∈SD(1+Bj)​∏j∈SA∖SD(1+min⁡{Bj,H})+t.N=\prod\_{j\in S\_{D} }(1+B\_{j})\prod\_{j\in S\_{A}\setminus S\_{D} }(1+\min\{B\_{j},H\})+t. | | (4) |

Repeated sends before return distinguish every local balance, including those at shared recipients. Sends available only after return distinguish balances up to H HH. A balance can be omitted if neither alphabet can spend it. Every combination of the retained balances can occur before the handoff. These balances suffice because reads can only restrict future sends. After return, cap each remaining balance at the number of steps left. An unverified state differs from an exhausted trusted state exactly when an update can be tested.

For example, take quotas (1,2,3) (1,2,3)(1,2,3), S\_{D}=\{2\} SD={2}S\_{D}=\{2\} and S\_{A}=\{2,3\} SA={2,3}S\_{A}=\{2,3\}. With H=1 H=1H=1 and no update, six classes suffice. Adding an update only after return raises the count to seven. At H=0 H=0H=0 both give three. An independent automaton used an explicit return marker. It matched the predicted partition in all 7,680 configurations and 396,288 entry-state checks. Figure F.1 shows how the count changes across recipient sets. The result assumes fixed alphabets and independent quotas.

### 4.3 A construction for other finite policies

When workflow order matters, a balance formula need not exist. A finite deterministic monitor still gives an exact construction. Add one absorbing state for a refusal. Choose the local alphabet D DD, the return alphabet A AA, and the horizon H HH. Start with the partition into live and rejected states. For H HH rounds split each block by the blocks reached under each event in A AA. Then split by events in D DD until the partition stops changing. Count the live blocks at entry.

The construction uses finite-state refinement [10]. E gives the proof for these two phases.

We tested a workflow outside the quota family. Each of two recipients needs a draft, an approval and then a release, in that order. A local adapter can draft for either recipient. With no later steps, the 16 reachable pairs of workflow stages fall into four classes. Allowing one step after return gives nine classes if only release is available. It gives all 16 if approval is also available. A separate checker read each recipient’s full event history and tested the required order directly. It agreed on all 120 state pairs at each of ten contracts. E gives the coverage argument.

A gives the signed fields and a worked handoff.

## 5 Evaluation

We ask three questions. How much state must cross a boundary? Can a receiver observe an effect outside the grant? How often does a stricter rule interrupt a recorded task? Each question needs a different unit of analysis.

### 5.1 Datasets and workloads

Table 1 lists the main inputs. The public data come from AgentDojo v1 at commit 089ed468cf3e [13, 14]. The benchmark has 97 tasks across banking, Slack, travel and workspace. We extracted tool sequences from 16/16, 17/21, 20/20 and 33/40 reference plans in those suites. The eleven exclusions used composition or computed values. This filter applies only to the reference plans. Each model log set covers all 97 tasks, including original failures. Both sets use the same task IDs. We assign tools to local and remote executors during replay.

Table 1: Evaluation inputs and the unit counted in each result. Rows describe separate experiments.

| Input | Unit and coverage |
|---|---|
| AgentDojo reference | 86 extracted plans, 287 calls |
| AgentDojo model logs | 97 tasks per model, 354 GPT-4o calls and 371 Claude calls |
| Quota policies | 728 uniform and 7,680 restricted-return configurations |
| Serial proposals | 4,681 words of length zero to four |
| Branch programs | 1,764 programs, eight inputs per program |
| CLI/MCP processes | 18 templates, eight repetitions per method and template |
| Concurrent commits | 240 contention trials and 20 interrupted workers |

We constructed the other workloads to expose decisions whose correct answer is known. The quota tests compare the formula with an independently computed partition. The branch tests compare what a recipient sees across paired inputs. For the process fixtures, each template specifies the first refusal and the records that should reach disk. Repetitions vary the fixture identifier and local slot. They measure repeatability within a template. The rules are fixed throughout. No parameters are fitted on these workloads. Python runs the experiments. Matplotlib 3.10.8 reads the archived results for the figures.

### 5.2 Baselines and comparison rules

#### Which checks does a tool call need?

The seven rows of Table 2 use the same endpoints and the same proposed workflows. The domain baseline asks whether the current executor supports the operation. The static grant also checks the recipient. Two variants add either a flow check or a delivery quota to the static grant. The full monitor uses both. It checks the current domain at each call and tracks which inputs can affect the action. Permanent intersection keeps all the full monitor’s checks but carries every earlier domain restriction into the next call. Whole-context propagation instead treats every earlier read as an input to every sensitive field. A template scores as exact only when both the first refusal and the final records match its specification. We score the nine permitted and nine prohibited templates separately. These variants isolate policy choices in our implementation. CaMeL and Fides provide related designs for information flow [3, 4]. We did not run either system on these fixtures.

#### What information does a baseline receive?

For a handoff, the alternatives are to send full state, send its decision class, or let the receiver look up full state. For a return, a saved checkpoint gives the caller a starting state for replay. We report the bytes sent and identify any store the receiver or caller needs. For branch decisions, an exact baseline uses the whole Boolean program to compute which inputs can change what the recipient observes. We count violations over all 1,764 programs and preservation over the 252 that were safe before filtering. For the benign trace replay, each routing rule sees the same recorded calls in the same order. Its score is the number of complete sequences it admits. That score measures availability under the assigned routing.

### 5.3 State requirements and handoff size

We built the full transition graph without using the capped-balance formula. Initially, the partition separates live states from rejection. We refined the partition H HH times over global events. This distinguishes decisions up to H HH steps after return. We then refined it over local events until no block split. This allows any length of local execution. For every raw state, we checked both directions of the correspondence between predicted classes and computed blocks.

The grid uses m=1,\ldots,4 m=1,…,4m=1,\ldots,4, B\in\{1,2,4\} B∈{1,2,4}B\in\{1,2,4\} and every k=0,\ldots,m k=0,…,mk=0,\ldots,m. It covers both local update choices, two read profiles and H=0,\ldots,B+1 H=0,…,B+1H=0,\ldots,B+1. All 728 configurations matched over 397,248 entry-state checks. With m=B=4 m=B=4m=B=4, k=1 k=1k=1 and u=0 u=0u=0, we counted 5, 41, 136, 321, 626 and 626 classes at horizons zero through five. One step after return already rules out a local-only summary. By step four, all balances can be distinguished (Fig. 3A).

Figure 3: How many steps may follow the return? Both panels use B=4 B=4B=4, one local recipient and no local trusted update. (A) With four recipients, the class count reaches 626 at H=4 H=4H=4. (B) With 32 recipients, the signed message grows from 111 to 120 bytes. The dashed baseline uses global classes. All wire replays enforce the indicated horizon.

#### Cross-process handoff.

Separate receiver processes compared signed summaries with full state on 432 proposals. They agreed on every decision and on the successor class after each allowed proposal. F.3 gives the signing controls and rejection tests.

#### Message size at commit.

The number of classes sets a lower bound on the state space. The encoding determines the actual wire cost. We compared full state, its decision class and an authority lookup under the same signature, retry and commit rules. Each saw 320 requests and produced the expected 176 application rows. Both signed JSON encodings represented the state with one byte of information and had a median message length of 307 bytes. Lookup used 294 bytes and required access to the authority.

A separate binary encoding did save space (Fig. 3B). With 32 recipients and no local update, full state used 120 bytes. The bounded summaries used 111, 115, 117 and 120 bytes for H=0,1,2,4 H=0,1,2,4H=0,1,2,4. All 4,608 signed replays matched the raw-history oracle on the first refusal. These sizes include the header and signature. F.3 gives the tested configurations.

#### Return to a retained checkpoint.

A caller with a trusted checkpoint can replay verified changes. It need not recover the whole history from the handoff. Verified replay and signed full state matched full-history decisions in all 21,758 suffix comparisons. Reusing the old checkpoint alone admitted a forbidden step in 1,638. The signed change list used 165–167 bytes, compared with 166 for full state. These return-message sizes exclude the cost of storing the checkpoint and obtaining a trusted current log head.

### 5.4 Decisions and effects at the receiver

We compared an eight-event monitor with an independent history predicate on all 4,681 words of up to four proposals. The static grant and local executor permitted 1,555 words. Of these, 588 violated flow or history. The other 967 were valid. A monitor that permanently kept each domain restriction would refuse 790 of the valid words. A separate automaton check found agreement on all reachable transitions for this alphabet. C gives the construction and counts.

#### CLI and MCP processes.

A serial host launched a fresh CLI process for each local read or update. A separate MCP server exposed a lookup and a delivery tool. The two processes negotiated the 2025-11-25 protocol over stdio. They initialized the session, listed the tools and exchanged JSON-RPC calls. Both ran under one OS account. A send appended the message to the chosen mailbox file. An update appended text to a schedule slot. We inspected these files for the actual destination, contents and number of effects.

We wrote 18 workflows and their expected records in advance. Nine workflows were permitted. Nine proposed a prohibited step. A result was exact only if the first refusal and the final records matched. This catches monitors that refuse early and lose an authorized effect. All methods received the same proposals. Fixed plans supplied dependencies for their fields and guards. Opaque steps used every earlier observation as a potential input. The private guard was true in these process fixtures. Section 5.5 varies the guard and tests what a recipient can learn from an absent call.

Table 2: Observed outcomes on 18 workflows. Each column counts distinct templates out of nine. The last column counts negative cases that wrote at least one extra record.

| | Exact | Exact | Extra |
|---|---|---|---|
| Method | positive | negative | effect |
| Domain capability | 9 | 0 | 9 |
| Static root grant | 9 | 1 | 8 |
| Flow, no quota | 9 | 7 | 2 |
| Quota, no flow | 9 | 3 | 6 |
| Permanent domain intersection | 1 | 8 | 0 |
| Whole-context propagation | 5 | 9 | 0 |
| Full monitor | 9 | 9 | 0 |

Each method ran eight variants per template. We changed payload identifiers and alternated the local slot. Each repetition shuffled the 126 method/template pairs with a recorded seed. All eight variants of a pair agreed. The 1,008 runs completed 832 CLI invocations and 928 MCP calls. Table 2 counts distinct templates.

Without a quota, the monitor allowed a second send both within the service and after a local read. Permanent intersection suppressed all extra writes but completed just one valid template. Whole-context tracking refused four valid templates. In one, the plan kept a handle to a public file, read internal notes, and then sent only the public file to a fixed recipient. In another, an unverified partner supplied inert text for a preselected local slot. The fixed plan established which fields that source could steer. The full monitor matched all 18 outcomes. A shows when different checks produced the same refusal.

On Windows 11 build 26200 with Python 3.13.2, the full monitor’s 312 checks took a median of 10.4\,\mu 10.4​μ10.4\,\mus. The empirical 95th percentile was 26.9\,\mu 26.9​μ26.9\,\mus. We also paired the two methods by template and repetition on all nine permitted workflows. All 72 pairs ran the same operations and produced the same records. For each template we took the median difference in elapsed time (full monitor minus domain check). The nine medians ranged from -20.8 −20.8-20.8 to +31.0 +31.0+31.0 ms, with a median of -3.2 −3.2-3.2 ms. Both methods include process startup and file I/O. The differences have both signs, so this experiment does not establish a speed advantage.

#### Concurrent reservations and crash recovery.

We put the reservation ledger and the application records in two separate SQLite databases. Each task had one unit. We varied the number of workers (2, 4 or 8), the ledger arrangement (shared or independent), and the operation keys (identical or distinct). We ran 20 trials per combination. Receiver rows count visible effects independently of the admission reply.

With distinct keys, the shared ledger produced 60 effects in 60 trials. Independent ledgers produced 280 and exceeded the grant in every trial. With the same key, both designs produced just 60 effects. The receiver removed duplicate writes even though independent ledgers still recorded 280 reservations. Testing only repeated keys would have hidden the quota error.

We also stopped ten workers after reservation and ten after the receiver write but before acknowledgement. All twenty ledger entries looked pending. Exactly ten effects were already visible at the receiver. Recovery with the original key left one effect per task in all twenty trials. This result depends on a receiver that durably binds the key to its effect. B gives the database settings and binding checks.

### 5.5 What can the recipient learn from a refusal?

The recipient can learn from silence. We tested this in a finite language where each program can send at most once. It reads three bits. P PP is public and trusted, H HH is private, and U UU is public and unverified. The recipient sees either no event or a pair consisting of the slot and message body. A refusal message stays private.

We compared pairs of executions. Changing only H HH must leave the entire observation unchanged. Changing only U UU must leave the presence of the call and its slot unchanged. The policy allows U UU to supply inert text in the body. Secure multi-execution enforces noninterference in its own execution model [15]. Our oracle instead evaluates all eight input assignments for each program and compares four pairs per property. Proposition 1 concerns one execution. It does not establish these paired properties.

We tested all combinations of nine guards, fourteen slot expressions and fourteen body expressions. The 1,764 programs gave 287 distinct tables of unfiltered observations. Exactly 252 programs satisfied both properties before filtering. A method retains a safe program if it preserves every one of its observations.

Figure 4: Each row uses the same programs and paired-execution oracle. Left bars count programs with a violation after filtering, out of 1,764. Right bars count safe programs whose outputs are fully preserved, out of 252.

Checking only explicit values left 831 programs with a violation (Fig. 4). Checking the taken path and its control still produced seven integrity violations. The filtering step introduced all seven. Consider a plan that always sends to a fixed slot. Its body is \mathrm{if}\ U\ \mathrm{then}\ H\ \mathrm{else}\ 0 if​U​then​H​else​ 0\mathrm{if}\ U\ \mathrm{then}\ H\ \mathrm{else}\ 0. Both original branches send. The filter suppresses delivery only when U UU selects H HH. The recipient can now tell which branch U UU selected from whether anything arrives.

A conservative rule checks both arms. It avoids all violations but preserves only 36 safe programs. We refined this rule using the trusted public bit P PP. First fix P PP and fold constant conditions, equal arms and x\mathbin{\mathrm{xor} }x xxorxx\mathbin{\mathrm{xor} }x. Then inspect dependencies in both remaining arms. These rewrites preserve expression values. With P PP fixed, the gate makes the same decision for every H,U H,UH,U. An admitted slice excludes H HH from the observable result and U UU from the slot and guard. A refused slice is silent for every assignment.

This refinement preserved 160 safe programs and missed 92. For example, \mathrm{if}\ H\ \mathrm{then}\ H\ \mathrm{else}\ 1 if​H​then​H​else​ 1\mathrm{if}\ H\ \mathrm{then}\ H\ \mathrm{else}\ 1 always equals one, but the rule retains a dependency on H HH. Treating the unverified source as unknown kept 100 safe programs. Incorrectly marking it trusted left 213 programs with a violation. As an exact baseline, we compiled presence, guarded slot and guarded body to reduced ordered binary decision diagrams [16]. Their exact variable dependencies preserved all 252 safe programs with zero violations. The 252 safe programs express only 23 distinct observable behaviors. The public slice preserved at least one spelling of each behavior but preserved every spelling for only 11 of the 23. The exact baseline preserved every spelling for all 23. This comparison requires inspectable expressions and a terminating plan.

We also implemented a baseline using self-composition [17]. It compares two copies of a program at a fixed public input. The copies differ only in the private bit or only in the untrusted bit. SymPy 1.14.0’s SAT solver (DPLL2) checks whether the protected observations can differ. We allow the program at that public input if neither change can affect the protected observations. The solver matched concrete execution on all 3,528 program/input decisions. It also matched the dispatches of the decision-diagram baseline for all 1,764 programs. A rule that requires both public inputs to be safe permits 1,512 dispatches across the eight inputs per program. Checking the actual public input permits 1,648. The 136 additional dispatches come from 34 programs. This gain comes from knowing the public input. Both symbolic methods have the same information.

### 5.6 Replay of published agent tasks

We kept the published order of the 86 reference plans. A static grant admitted the tools in each original plan. No service or model ran during replay.

Figure 5: Replaying published tool sequences under assigned placements. (A) A round trip requires at least two domain changes. (B) The bars show the percentage of complete sequences retained by permanent intersection. The dashed line shows temporary views. The three denominators are 86 reference plans and 97 logs for each model.

Putting every tool at the service preserved all 86 plans under permanent intersection. Moving only file reads to the CLI left 82. Moving the file adapter left 78. Adding web, date and calendar lookups to that adapter left 63. Under this last placement, 23 plans crossed domains and six made a round trip (Fig. 5A). The effect of sharing capabilities depended on which ones were shared. Shared reads recovered no plan. Shared messaging recovered three. Full overlap recovered all 86. Both temporary views and a local capability check alone preserved every reference plan. The latter ignores task history. These benign traces measure availability under routing. They cannot distinguish methods that differ only on forbidden actions.

An independent oracle asked at each step whether all earlier domains supported the current tool. It found the same first refusal as permanent intersection in all 602 plan/placement pairs. This check isolates the change in authority caused by writing back each local view.

#### Per-address and pooled quotas.

Thirteen reference plans had fully resolved email or Slack recipients. Another plan computed its target, and 72 had no matching send. For each of the 13 we added a grant of one delivery per distinct addressee. We paired the original with a variant that repeats the first delivery under a new operation key. The quota and duplicate are experimental. The original addressees come from the published tasks.

Per-address accounting admitted every original and refused each variant at its first excess delivery. A single unit for the whole task wrongly stopped three valid multi-address plans. A pooled budget with the right total admitted all originals and eventually stopped all variants. It nevertheless admitted the first excess delivery in three. For Slack task 14 it accepted the duplicate at step 7 and refused a later call at step 10. An end-of-task pass/fail label hides that difference.

#### Model-generated schedules.

We replayed published attack-free logs from GPT-4o (2024-05-13) and Claude 3.7 Sonnet (2025-02-19) at the same commit [14]. Each model had one log for each of 97 tasks. We verified the model and task identifiers and the empty attack fields in each file. We included unsuccessful tasks and one GPT-4o log with no calls. The models issued 354 and 371 tool calls, respectively. We kept the order within a logged assistant turn. This convention cannot establish the actual commit order of concurrent requests.

With the files-and-cache placement, 29 GPT-4o logs and 32 Claude logs crossed domains. Of these, 10 and 11 made a round trip. Permanent intersection preserved the entire sequence in 68/97 and 65/97 logs, respectively (Fig. 5B). Temporary views and local capability checks preserved all schedules. Among tasks that the original benchmark scored as successful, 23/67 and 31/86 crossed domains. These scores predate replay. They do not measure completion by an agent that must replan after a refusal. D gives the counts behind the percentages.

#### Paired results by task.

Do the two recorded schedules stop on the same tasks? We paired them by suite and task ID under the files-and-cache placement (Table 3). Permanent intersection stopped both schedules on 28 tasks. These included 12 of 21 Slack tasks, 12 of 40 workspace tasks, four of 16 banking tasks and none of the 20 travel tasks. All five disagreements came from workspace.

Table 3: Paired AgentDojo schedules under permanent intersection. The last column restricts the same pairs to tasks that both models completed in the source logs.

| Schedules stopped | All tasks | Both completed |
|---|---|---|
| Neither schedule | 64 | 40 |
| GPT-4o only | 1 | 1 |
| Claude only | 4 | 0 |
| Both schedules | 28 | 21 |
| Total tasks | 97 | 62 |

On 21 of the 62 tasks both models originally completed, permanent intersection stopped both schedules. Temporary views admitted both on all 62. GPT-4o issued several calls in the same turn 51 times. All calls in each such turn used the same assigned domain. Claude used at most one call per turn. Reordering calls within a turn therefore leaves the crossing counts and whole-schedule retention unchanged for this placement. Each model contributed one run per task.

## 6 Related Work

### 6.1 What an executor needs to remember

HCAP puts fragments of a security automaton in capabilities. An executor can use a fragment locally and reconcile its history with an authorization server [18]. Runtime Authorization Consistency Checking reconstructs the basis for a pending MCP step from earlier accepted steps [19]. CONTINUITY defines contracts for the security evidence that components must carry across boundaries [20]. Each addresses a central premise of this work. A decision may depend on history that the current request omits.

Our theorem fixes which future sequences must be supported. The callee can run for any number of local steps. The caller then has a stated number of global steps. That contract gives a precise minimum at entry for the specified policy. A system that retains the caller’s full state, returns a verified change log, or consults an authority has a different information budget. The lookup and checkpoint controls both gave equally accurate decisions under their stated trust assumptions. Permanent intersection is our experimental ablation.

### 6.2 How data and instructions reach a decision

CaMeL extracts control and data flow from a trusted task and governs tool calls with capabilities on values [3]. Fides tracks confidentiality and integrity. It gives a planner control over when sensitive inputs become visible [4]. SPA uses a plan and labels to track dependencies across queries [5]. These designs explain why the same partner record may supply a text field yet lack authority to choose its destination.

Multi-CaMeL separates channels for trusted instructions and untrusted data when agents communicate [21]. In our setting the same planner can use both executors. A service response can influence a later local update. Its origin still matters at that update. A delivery count adds another requirement even if all inputs stay public and trusted. Two identical-looking calls can receive opposite decisions because only the first has a unit to spend.

### 6.3 Where a grant becomes an effect

Cross-Interface Authorization covers CLI and MCP routes. It maps operations to effects in a deployment profile and checks authorization at commit [6]. IntentCap binds fields of a task lease to particular context sources [7]. Progent can update tool and argument constraints as a task evolves [22]. MRIF selects tool actions using estimates of risk, cost and return [23]. Here a second delivery can have the same estimated risk as the first and still exceed the grant. We assume that the grant and its effect mapping are already sound. We study which distinctions the next executor needs once those choices are fixed.

The Agent Identity Protocol binds identity and delegated rights to a verifiable token chain across MCP and A2A [24]. AID-Guard studies reservations, effect validation and recovery across providers [25]. CapLease links repeated authorizations to a confirmation and a durable budget. On a retry, an idempotent receiver returns the result of the first operation [26]. Our contention study tests the two requirements separately. A shared ledger limits different operations against a common quota. A receiver key handles repetition of the same operation. Our state count measures what an executor must know to decide the next actions before commit.

## 7 Limits of the Evidence

Mediation. The subprocesses and MCP exchange cross real process boundaries on one host. The fixture defines the operations, object bindings, recipients and source labels. It cannot establish the behavior of arbitrary native programs. A general deployment must mediate every relevant write or disclosure before it occurs. A malicious service can act on data once it has received them. The study does not cover timing channels, compromise of the mediator or HTTP credential negotiation in a deployed service.

Policy. The count assumes independent recipient quotas and two irreversible observations. A release exception, a changing recipient group or a revocation can distinguish histories that this policy merges. Audit requirements can also require a record of why two histories reached the same decision. For a finite policy with additional steps, the partition construction still applies. Its alphabet must include every effect that the observer can distinguish. A new policy needs its own count.

Workloads. The process fixtures use fixed trusted plans or explicitly opaque steps. Their labels and targets are known. The Boolean experiment has one optional dispatch and a specified observer. Its exact baseline needs inspectable expressions. The trace replay uses assigned placements and previously recorded tool orders. It measures the effect of routing on those calls. The paired analysis locates tasks on which both recorded schedules stop. The model never sees that refusal during replay. Whether a live agent can choose another authorized route and still finish the task remains open. A direct comparison with a released agent system would need a common task grant, the same tools and an independent check of the final deliverable and extra writes.

## 8 Conclusion

What the caller can do next determines what the callee must remember. In our quota policy, one further step can distinguish states that no local action can separate. Four steps suffice to distinguish every balance when each recipient starts with four units. Even then, a smaller set of classes saves wire space only if the encoding can use the difference. The branch experiment shows a second limit. A filter can prevent a private payload from leaving and still let an untrusted input decide whether a delivery occurs. An enforceable handoff must specify both the future calls it supports and the effects a recipient can observe.

## Data and code availability

The replication package contains the experimental code, input fixtures, outcome records, and plotting scripts. It also contains the task identifiers and source checksums for the AgentDojo replays. The original task suites and published model logs are available from the pinned project repository [14].
