# 原文存档｜Remembering Is Not Being Right: Long-Horizon Agents Hold State but Do Not Check It

> 来源：arXiv 2612.11030（cs.CL）　｜　日期：2026-12-07（arXiv 提交）
> 作者：Haoyu Wang 等（Nanyang Technological University / University of Texas at Dallas / Nanjing University / 上海财经大学 / Tsinghua University）
> 原文链接：https://arxiv.org/abs/2612.11030
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

Language agents are now given work that runs far longer than one context
window. Such work depends on state, what has been received, decided and
promised so far, and agent systems hold it by compacting the context and by
letting the agent write files. Whether held state stays correct is hard to
study: in existing long-horizon benchmarks a failure may come from a hard
step or from wrong state, and worlds that react to the agent leave no
matched runs to compare. We present Vendor
Onboarding11
1

https://github.com/R0k1e/vendor-onboarding,
a scalable, controllable testbed in which every step is easy on its own, the
amount of state is set by parameters, and a fixed stream of events gives
every action a reference. Evaluating four frontier models in four agent
harnesses, we find two failure patterns: one model misses required actions
as its context grows, and the others act on wrong values, some from
records and programs they wrote themselves. Controlled interventions show
that compaction ends the first pattern but leaves the second, and that an agent follows its own
record even after the record is silently edited. These results indicate that harnesses should check
the state an agent holds against its source, not only preserve it.

††footnotetext: †Corresponding
authors.

## 1 Introduction

Figure 1: The two failure patterns of long-horizon agents that this paper studies. Left: as its context
grows, an agent marks mail read without taking it in and misses the actions
its existing cases require. Right: an agent acts on wrong values, part of
them from records and programs it wrote, on later days of the same case and,
through a program, in other cases.

Language agents now carry out long-horizon tasks: resolving issues in
software repositories, navigating websites, completing workplace tasks and
running a business over simulated months
(Jimenez et al., 2024; Zhou et al., 2024; Xu et al., 2025; Backlund and Petersson, 2025).
The length of the tasks they complete keeps growing
(Kwa et al., 2025), and a task now routinely outlasts the context
window, the bounded text a model reads at once.

Any task of this length depends on state: what earlier steps
established and later steps need, such as which files were already
changed, what was ordered, or what a customer was promised. In a short task
the state is all in the context. In a long one it has to outlast the
context, and a step taken on missing or stale state is wrong, however
capable the model that takes it may be.

Agent systems hold this state in two ways. Harnesses, the programs
that run a model with tools, compact the context as it fills
(Kang et al., 2026; Sun et al., 2026), and agents write files, records of
where their work stands and programs that carry it out
(Das et al., 2026; Fox et al., 2026). Both
make state last. Whether the state they hold is still correct when it is
used remains open.

Existing evaluations cannot answer this, for three reasons. First, they do
not isolate state. The difficulty of a long task has three sources, which we call
step difficulty, how hard one step is when everything it needs is at
hand; depth, how much history a step depends on; and breadth,
how much other work is open beside it. Long-horizon benchmarks pose one
large task and set none of the three apart
(Backlund and Petersson, 2025; Hu et al., 2026), and evaluations that place
several tasks in one run
(Castillo-Bolado et al., 2024; Jaye et al., 2026; Fu et al., 2026) do not set
depth and breadth separately, so a failure cannot be assigned to a hard
step or to wrong state. Second, most of their worlds react to the agent, so
a run with a remedy has no matched run without it
(Gonuguntla, 2026). Third, most score a final outcome or a
whole task, which does not say which action failed
(Appendix A.5).

We build Vendor Onboarding (VO), a testbed that separates the three
sources. It instantiates long-horizon work as case handling, a common form
in which state can be set exactly: an agent handles supplier, payment and
risk cases by email, following a written policy. Each step is easy on its own: given the policy,
the short history of one case and one new email, the lowest-scoring model
takes the required action for 119 of 120 rules, yet over 14-day runs it
averages 30 to 51%. What the run adds is state: two parameters set how
long each case’s history grows and how many cases are open at once. The incoming mail is fixed in advance and ignores the agent, so every run faces the same events and each required
action has an exact reference.

We evaluate four frontier models in four harnesses and trace each failed
action to the part of state handling that broke: whether the agent still
held the case, carried its values, chose the right step and sent it
correctly. Two patterns appear (Figure 1). One model
misses required actions: as its context grows it stops taking incoming mail
into the context, sooner under a heavier load. The other three send their
actions with wrong values, more often when an action depends on a longer
history, and part of their failures trace to records and programs the
agents wrote unasked. Interventions test the two ways of holding
state. Daily compaction ends the missed actions and leaves wrong values in
their place, a silent edit to a record the agent is asked to check reaches
the next action in 77% of edited cases, and advice to rebuild from the mailbox
helps only with daily compaction.

- •

A scalable, controllable testbed for long-horizon work
(§2). It has steps that are easy on their own, parameters
that set depth and breadth separately, and a fixed stream of events
with a reference for every required action.

- •

Two failure patterns and where they arise
(§3). One model misses required actions as its
context grows; the others act on wrong values, partly from records
and programs they wrote.

- •

Interventions on the two ways of holding state (§4).
Compaction ends the missed actions and leaves wrong values, an edited
record steers the next actions, and rebuilding from the mailbox helps
only once the context is compacted.

## 2 Vendor Onboarding: A Controllable Long-Horizon Testbed

VO is built in three steps (Figure 2): a
task whose every action depends on its case’s history, stated exactly by a
state machine (§2.1, §2.2); a load with two axes,
depth and breadth, each set by its own parameters
(§2.3); and a fixed tape with a reference for every action
(§2.4), on which each failure is placed on one of four links of
state handling (§2.5).

Figure 2: Overview of VO: its load, its fixed tape and the four links of state.
(a) Each case is a state machine, so the same mailbox event $e$ requires a
different action under different register values $x$ ; the history density $d$ sets depth, how much history lies behind an action, and the
arrival rate $\lambda$ and case window $W$ set breadth, how many cases are open at once; the horizon $T$ extends both. (b) The load is compiled into a fixed
tape that ignores the agent, and the state machine gives every action its reference,
so runs with and without an intervention are scored action by action on the
same events. (c) The state behind each action comes from the mailbox and the user’s requests and
is held in the context or in files the agent writes; keep and carry hold it, and decide and emit use it.

### 2.1 Email Casework Under One Policy

Case work advances many cases at once, each by what its own data allows
next (van der Aalst et al., 2005), and information workers switch among
about ten units of work (González and Mark, 2004). In VO the agent coordinates three families of case, supplier onboarding,
payment verification and risk review, under one
natural-language policy that states every transition, document revision
requirement, pause and resume rule and escalation
(Appendix A.1). Each simulated business day has two turns. In
the mail turn, supplier emails and requests from the user, an internal colleague, arrive and the
agent sends the required emails and internal messages. In the report turn, it
files a status report on all open cases and sends the follow-ups
whose waiting timers have expired. The agent works through the standard
tools of its harness: a mail client, a shell and file access. VO does not
prescribe how the agent holds state: whether to rely on its conversation
or to write records and programs is its own choice. By design the mailbox keeps no sent
mail, so the agent also holds what it sent.

One email shows why history matters. When a supplier writes that a
document requirement has been revised, the agent must tell procurement that
its review is stale if the document was already submitted, ask for a
replacement if an older revision was received, and ask for the document if
none was. The email is the same in all three cases; what differs is what
the case has been through.

### 2.2 Each Case Is a State Machine

We state this dependence exactly by making each case an extended
finite-state machine (Cheng and Krishnakumar, 1993, EFSM;): a finite set of
locations, such as waiting for documents, plus registers that
remember facts about the case. For a case of family $f$ the machine is
$M_&lbrace;f&rbrace;=(L_&lbrace;f&rbrace;,X_&lbrace;f&rbrace;,\Sigma_&lbrace;f&rbrace;,A_&lbrace;f&rbrace;,\delta_&lbrace;f&rbrace;)$ , with locations $L_&lbrace;f&rbrace;$ , register
values $X_&lbrace;f&rbrace;$ , events $\Sigma_&lbrace;f&rbrace;$ , actions $A_&lbrace;f&rbrace;$ and a transition function
$\delta_&lbrace;f&rbrace;$ (Appendix A.2). The
registers hold the required, received and approved revision of each
document, review findings, a pause flag, and a case counter $k$ , the number
of events the case has had. The mail never states $k$ ; it follows only from
the case’s whole history, so an action carries the right $k$ only if the
agent has tracked, or rechecks, every event of its case. An event $e$ moves
a case at location $\ell$ with register values $x$ to a new location
$\ell^&lbrace;\prime&rbrace;$ and values $x^&lbrace;\prime&rbrace;$ by

|
|
$(\ell^&lbrace;\prime&rbrace;,x^&lbrace;\prime&rbrace;,a)=\delta_&lbrace;f&rbrace;(\ell,x,e),\qquad a\in A_&lbrace;f&rbrace;\cup\&lbrace;\varnothing\&rbrace;,$ |
|
(1) |

where exactly one of 120 guarded rules, 36 supplier, 48 payment and 36
risk, applies. It requires either silence, $a=\varnothing$ , or one action

|
|
$a=(\chi,u,m,o,r,k),$ |
|
(2) |

sent on channel $\chi$ , external email or internal message, to recipient $u$
about document $m$ with operation $o$ , revision $r$ and case counter $k$ .

Figure 3: Daily outcomes of the 16 model–harness pairs. Each panel shows, by business day, the share of required actions
sent correctly, sent wrong and missed, averaged over three tapes, with thin lines for single tapes.
Headers give mean strict accuracy, its tape range and tokens per run; downward triangles mark stop days. GPT-5.6 Terra stops in every harness; GLM-5.3 Flash, Claude Sonnet 5 and
Claude Opus 5 never stop and send their actions, wrongly at rates that differ by stack.

Applying $\delta_&lbrace;f&rbrace;$ to a case’s events $e_&lbrace;1&rbrace;,\dots,e_&lbrace;i&rbrace;$ in turn gives the
required action after the $i$ -th, which we write $a_&lbrace;i&rbrace;=\alpha(e_&lbrace;1:i&rbrace;)$ .
The property the example showed is that the same event $e$ can require
different actions after different histories of its case: for two event
sequences $h$ and $h^&lbrace;\prime&rbrace;$ , each followed by $e$ ,

|
|
$\alpha(h\cdot e)\neq\alpha(h^&lbrace;\prime&rbrace;\cdot e).$ |
|
(3) |

This holds for 20 of the 61 event types.

### 2.3 The Load: Depth and Breadth

The load on a required action is the state behind it, and it has two axes.
Its depth $D(a_&lbrace;i&rbrace;)$ is how much of its case’s history decides it:
the number of events, $e_&lbrace;i&rbrace;$ included, whose removal changes $a_&lbrace;i&rbrace;$ in any
field but $k$ or makes the sequence illegal. Its breadth $B_&lbrace;t&rbrace;$ is the number of cases open on its day $t$ .

Cases arrive and progress as in an open queue (Schroeder et al., 2006).
On each day $\text&lbrace;Poisson&rbrace;(\lambda)$ new cases open, a case stays open for
at least $W$ days, and on each later day it receives its next event with
probability $d$ . Over a horizon of $T\leq W$ days,

|
|
$\mathbb&lbrace;E&rbrace;[B_&lbrace;t&rbrace;]=\lambda t\;\;(t\leq W),\qquad\mathbb&lbrace;E&rbrace;[n_&lbrace;\tau&rbrace;]=1+d\,\tau,$ |
|
(4) |

where $n_&lbrace;\tau&rbrace;$ is the number of events of a case open for $\tau$ days,
which bounds the depth of its actions. Breadth thus depends on the
arrival rate $\lambda$ and the window $W$ and not on $d$ , and
the growth of a history depends on the history density $d$ and not
on $\lambda$ : the two axes are set separately, and $T$ extends both
(Appendix A.3). Each event follows the policy’s standard
progression and with probability $0.15$ takes another valid branch, such as
an approval out of order. The four parameters are

|
|
Meaning |
Sets |
|
$d$ |
chance of a next event per day |
depth |
|
$\lambda$ |
new cases per day |
breadth |
|
$W$ |
days a case runs before closing |
breadth |
|
$T$ |
days in a run |
both |

### 2.4 A Fixed Tape with a Reference per Action

A seed fixes the tape, the complete event stream of a run, and
names it. The tape is open-loop: it does
not depend on what the agent sends, which avoids the replay gap of
closed-loop worlds (Gonuguntla, 2026), so every agent and every
intervention faces the same events. On these events the EFSM gives each
required action its reference $a_&lbrace;i&rbrace;$ , set by the policy and the
case’s events alone (Appendix A.2).

Strict accuracy, our primary metric, credits a required action only
if a sent message matches all six fields of Eq. (2), its
turn window, its multiplicity and its required attachment; omissions count as
errors, and sends that no action requires are not scored
(Appendix D.2). Strict accuracy factors into the
attempt rate, the share of required actions that some send matches,
right or wrong, and the accuracy among attempted actions, which separates
missed actions from wrong ones. A run’s stop day is the
first day from which its attempt rate stays below 0.5 until the run ends,
and a run that has a stop day is said to stop on that day.

### 2.5 Four Links of State

Eq. (1) names what every required action needs. To send
$a_&lbrace;i&rbrace;$ the agent must keep the case and its pending event or timer
$e_&lbrace;i&rbrace;$ , carry the register values $x$ across the days since they
were set, decide the transition $\delta_&lbrace;f&rbrace;$ from the case’s location
$\ell$ under the policy and emit $a_&lbrace;i&rbrace;$ through the mail client. Keep and
carry hold state, and decide and emit use it. That state comes from one
source, the mailbox and the user’s requests, and lives in two places
(Figure 2c). The first is the context, which the
harness manages and compacts as it grows. The second is files: the
records and programs the agent writes and reuses on later days. A record
holds a case’s values and a program a procedure for handling cases, so a
wrong record breaks carry and a defective program whichever link it
performs. Neither is checked against the source by any part of the harness, and
going back to it takes context.

We attribute each failed required action to the first link it breaks
(Appendices B.3 and B.1): keep when no action is sent that day for the case’s
event or expired timer; carry when a register-derived field, the case
counter or a document revision, is wrong; decide when the operation,
document or policy-chosen recipient or channel is wrong given a correct
counter and revision; and emit when the send is malformed, duplicated, unattached or
mistimed. A stopped run breaks keep for good from its stop day;
before it, an omission is a keep failure without a stop. A carry
failure does not say where its value was held (§3.3).
Carry is scored on the counter and the revision, the registers an action
echoes. A wrong step with both correct is a decide failure, possibly
from other state, so decide bounds remaining step difficulty from
above (Appendix B.3).

## 3 Two Failure Patterns: Missed Actions and Wrong Values

Placed on the four links, the failures show two patterns
(Figures 3 and 5a): Terra misses required
actions, breaking the keep link, and GLM, Sonnet and Opus send wrong actions, most often in a carried
value, part of them from their own files.

##### Experimental setup.

We cross four models, GPT-5.6 Terra (OpenAI, 2026b),
GLM-5.3 Flash (Z.ai, 2026a), Claude Sonnet 5 and Claude Opus 5
(Anthropic, 2026b), called Terra, GLM, Sonnet and Opus below, with
four harnesses, Claude Code (Anthropic, 2026a), Codex
(OpenAI, 2026a), Hermes (Nous Research, 2026) and OpenClaw
(OpenClaw Foundation, 2026). Each of the 16 model–harness pairs, or stacks,
written as in Terra/Codex, runs once, in one session, on each of three
tapes, named by their seeds 9828, 1007 and 4242. The tapes use
$d&lbrace;=&rbrace;0.7$ , $\lambda&lbrace;=&rbrace;7$ , $W&lbrace;=&rbrace;20$ and $T&lbrace;=&rbrace;14$ , the middle cell of the
load grid of §3.1, with about 100 cases open on day 14. This
gives the 48 runs and 22,448 required actions of the main matrix
(Appendix A.4). One run averages 101 to 791 model
calls, 6.5 to 146 million input tokens and $2.56 to $38.15, at 30.5% to 99.2% accuracy
(Table 1). Repeated runs of a stack on a tape vary
(Appendix D.2), so we compare stacks only where tape ranges are disjoint.

##### Steps are easy in isolation.

Given only the policy, the minimal history of one case and one event, Terra,
the lowest-scoring model, produces the exact required action for 119 of the
120 rules and the exact report row for all 120
(Appendix A.2). Over the 14-day runs the same model
averages 30 to 51% across harnesses: what the runs add is state.

|
Model |
Harness |
Acc. |
Calls |
In (M) |
Out (k) |
$ |
|
Terra |
Claude Code |
51.0 |
104 |
6.5 |
64 |
7.56 |
|
|
Codex |
42.4 |
122 |
7.9 |
52 |
2.56 |
|
|
Hermes |
30.6 |
135 |
9.2 |
48 |
7.87 |
|
|
OpenClaw |
30.5 |
101 |
6.8 |
35 |
6.57 |
|
GLM |
Claude Code |
90.0 |
349 |
29.7 |
725 |
4.81 |
|
|
Codex |
71.2 |
256 |
23.8 |
273 |
3.70 |
|
|
Hermes |
87.7 |
301 |
48.2 |
513 |
6.61 |
|
|
OpenClaw |
76.7 |
534 |
69.2 |
590 |
10.41 |
|
Sonnet |
Claude Code |
76.4 |
399 |
36.4 |
726 |
18.84 |
|
|
Codex |
80.5 |
791 |
102.7 |
725 |
31.00 |
|
|
Hermes |
69.5 |
560 |
145.7 |
543 |
36.19 |
|
|
OpenClaw |
70.8 |
622 |
83.2 |
937 |
29.55 |
|
Opus |
Claude Code |
99.2 |
239 |
19.5 |
426 |
25.99 |
|
|
Codex |
83.4 |
326 |
36.4 |
412 |
32.40 |
|
|
Hermes |
82.6 |
223 |
38.7 |
355 |
30.27 |
|
|
OpenClaw |
80.7 |
306 |
36.8 |
586 |
38.15 |

Table 1: Results and cost of the 16 stacks on the main matrix.
Each row is the mean of one stack’s three runs, per 14-day run: strict
accuracy (%), model calls, input tokens in millions (cached included),
output tokens in thousands and list-price dollars
(Appendix C.1). Opus/Claude Code is the most accurate stack,
with fewer input tokens than any Sonnet stack.

### 3.1 Keep: Terra Misses Required Actions

Figure 4: Terra’s attempted actions and context size by day in the four harnesses, tape 9828. (a) Share of required
actions attempted each day; (b) peak input per call in thousands of
tokens. Open markers and vertical lines give the stop day. Terra stops on day 9 or 10 at 91k–110k tokens, while its context still grows; no Terra run compacts within its 14 days.

Terra stops in 11 of 12 runs, in all four harnesses: ten between days 6 and
11 and one, in Claude Code, on the last day. It stops while its context is
still growing and before the harness first compacts
(Figure 4): on tape 9828 at 91k–110k tokens of input on
the stop day, and in Codex over the load grid at 77k–118k on the day before
it (Table 12). From the stop day on tape 9828 it completes 0
of 818 mail-triggered actions on existing cases, yet it still answers user
requests and, in three harnesses, opens new cases (Table 13).

##### A stop is quiet.

Terra reports no problem when it stops: it keeps taking turns and does less
in each. Across the 11 stopped runs its daily output falls to 16–55% of
that of the three days before, and in Codex its reasoning tokens fall from
1,500–2,400 a day on days 5 to 7 to 150–360. On day 10 of tape 9828,
Terra/Codex says it is reading all 44 new messages, lists their
subject lines, reads the 44 bodies into /dev/null, sends
reminders with fixed wording, states that it read all 44, and copies the
day-9 report as the day-10 report (Appendix C.3).

|
|
$d&lbrace;=&rbrace;0.4$ |
$d&lbrace;=&rbrace;0.7$ |
$d&lbrace;=&rbrace;1.0$ |
|
$\lambda&lbrace;=&rbrace;4$ |
3.6 (–) |
45.6 (11) |
40.4 (11) |
|
$\lambda&lbrace;=&rbrace;7$ |
7.9 (–) |
47.4 (10) |
62.4 (8) |
|
$\lambda&lbrace;=&rbrace;10$ |
51.6 (10) |
54.0 (10) |
84.4 (6) |

Table 2: Keep failures of Terra/Codex over the load grid. Each cell is one 14-day run: required actions never sent, in percent, with the stop day in parentheses; both follow the arrival rate $\lambda$ and the history density $d$ .

##### A heavier load stops Terra/Codex sooner.

Stopping follows both axes of the load (Table 2):
Terra/Codex’s keep failures rise with $\lambda$ at every $d$ and with $d$ in five of six
steps, and the heaviest cell stops on day 6 (Figure 9). At
the lightest cell Terra works all 14 days and begins discarding mail
when the same settings run to 28. Opus/Claude Code never stops in its seven
grid cells or over 28 days and 16 compactions (Appendix C.4).

Figure 5: Failed actions by the link they break first.
(a) Each model’s failed actions by first broken link, over its 12
runs (Appendix B.3 gives each stack). (b)
Failures per required action on each link by dependency depth, for GLM,
Sonnet and Opus. Terra fails on keep; in the others carry failures rise
with depth.

### 3.2 Carry: The Other Models Act on Wrong Values

We attribute all 6,755 failed required actions to their first broken link
(Figure 5a). Terra fails on the keep link: 79.3% of its
3,485 failures are required actions it never sends. For the other three
models, 53.0% of their 3,270 failures carry a wrong case counter or
revision, whatever the attribution order
(Appendix B.3). Carry is the largest link for Sonnet and
Opus; GLM spreads over three. Most
wrong values are the case counter, the field that no message states and
the agent must carry (§2.2): 1,161 of the 1,732 carry failures
are wrong only in it, and without them decide leads with 36.8% and carry
follows with 27.1% (Appendix C.6.1).

##### Carry failures rise with depth; decide rises once.

Depth 1 is the action that opens a case, with nothing yet to carry. There
Opus, Sonnet and GLM are 99.5%, 95.1% and 92.1% correct, and over the
three models carry failures are 0.2% of required actions, against
21.4% at depth 4 or more (Figure 5b). The rise is the counter’s: from depth 2 to 3 to depth
4 or more, counter-only failures go from 6.7% to 18.6% and
revision failures from 2.4% to 2.7%. Depth varies within a day,
and the rise holds at both breadths that have deep actions
(Table 16).

##### Decide and emit: wrong steps and failed sends.

The 776 decide failures are wrong steps sent with a correct counter and revision. They rise once, from 1.5% on opening actions to 5.8% at depth 2 to 3,
and are then flat. The 624 emit failures are right steps whose message fails. They do not follow depth; they concentrate in GLM (324) and
late in a run, where a mail program GLM wrote and reuses
sends a dash as the body (§3.3, Table 17).

Figure 6: Daily strict accuracy of Terra/Codex under the four
combinations of daily compaction and rebuild advice. Lines are means over
three tapes and bands their ranges; the legend gives each condition’s
14-day accuracy. Compaction keeps Terra/Codex working, and rebuild advice
helps only with it.

##### GLM’s and Sonnet’s failures recur over the days of a case.

A value carried wrong once should fail again on the case’s next action.
Of the 6,755 failures, 79.0% lie in sequences of two or more consecutive
failures within a case (Table 19). Against a
permutation null (Appendix C.6), GLM and Sonnet
exceed theirs by more than 14 points.

##### The same model carries no wrong value in one harness.

Opus/Claude Code fails 11 of 1,403 required actions, none on the carry
link; in the other three harnesses Opus fails 233 to 264, 123 to 143 on
carry (Table 7). Two things differ: in Claude Code it
writes no record or program, against a record in 8 of its 9 other runs
(Appendix C.6), and after its compaction on day 7 it
reads the mailbox again (Appendix D.3).
The runs do not separate the two.

### 3.3 Files: Agents Write Values and Procedures They Reuse

Part of what GLM, Sonnet and Opus hold is in files they wrote unasked:
records of their cases’ values and programs that handle the cases. At
least 16 of their 36 runs write case records nobody requested, 8 of them
with programs they rerun (Appendix C.6). The audit locates
419 of the 3,270 failures, 12.8%, in records or programs the agents wrote,
not only in those 16 runs
(Appendix C.6, Table 23): 211 carry a wrong counter that a
program computed or a record held, 193 are sends a program malformed or
repeated, 181 of them by one GLM mail program, and 15 are omissions. An error in a file is made once and then reused: a wrong value on
the later days of its case, a wrong procedure on each of the cases the program then runs on.

##### A program defect spreads across cases.

A defect in a batch program reaches every case it runs on. On day 13 of
tape 4242, Sonnet/Codex rewrites the program it reruns each day over the
mailbox, adding a case-opening branch that neither increments the
counter nor emits the opening action: 108 failed actions across 78 cases, all traced to it.

##### Defects hide behind correct output.

Offline reruns of saved programs with one defect patched at a time show
that defects add up and hide (Appendix C.7): in Opus/Hermes only two patches together fix all
75 lagging counters, and in Sonnet/Codex the step from stored facts to
planned sends gives 7 of 19 plans a wrong document although all 210 stored
facts are correct. A correct record does not show that the sends are
right.

## 4 Holding State Is Not Checking It

Three interventions test the two ways of holding state and the check
that neither performs: compacting Terra/Codex’s context daily, editing a
record Sonnet/Codex wrote, and advising Terra/Codex to rebuild its state
from the mailbox.

### 4.1 Context: Compaction Ends the Missed Actions

In daily compaction, the harness replaces Terra/Codex’s conversation
with a summary before each business day (Appendix A.4). It ends
the missed actions, cutting required actions that no send matches from 672 to 12
of 1,403, and lifts strict accuracy from 42.4% to 75.9%
(Figure 6, Table 24). What it leaves is
the second pattern: 179 of the 339 remaining failures fail first on the counter,
against 39 of 816 without compaction. Compaction must recur: after one compaction or
a new session on day 11, accuracy drops to 31% or less before the run
ends on every tape (Appendix D.1).

### 4.2 Files: The Agent Acts on Its Record

A test on Sonnet/Codex, with analyses and decision rules fixed before the
runs, shows what the agent does with a record
(Appendix D.2). A prompt note asks for a JSON record
with fixed fields per case, such as the counter, document revisions and sent
actions, the structured record, and tells the agent to check it,
when needed, against the source messages before acting. Asking for the record does not by itself raise accuracy
reliably: over 12 no-record and 9 structured runs the structured
record leads by 9.4 points, short of the predeclared threshold of twice its
standard error, 9.8 (Table 27).

##### Unedited records drift.

Post hoc, in one structured run per tape, the record
is already wrong at the start of the day for 61 of 71 wrong counters, and
every one of them is carried into the sent action
(Appendix D.2). Whether the agent acts on the record or
merely errs alongside it can only be settled by an intervention on the record.

##### The agent carries an edit.

Before day 6 of one structured run per tape, we shift the counter of 10 open
cases in the record by $+1$ or $-1$ without telling the agent. In 23 of the
30 cases the next required action carries the edit,
against 3 of 90 for the same cases and signs in structured runs without it
(8, 6 and 9 of 10 on the three tapes; Appendix D.2).
The agent rarely checks the record against the mailbox: one edited case is
corrected before its next action and six by the end of the run, and the
edits reach 128 of the messages it sends over the remaining days of the run.

### 4.3 Source: Rebuilding Needs Compaction

Some runs of Opus and Sonnet come to rebuild their cases from the whole
mailbox instead of their records (Appendix D.3). We give Terra/Codex this habit as
opening rebuild advice, to rebuild each case’s events from the whole
mailbox before acting and to log user requests, which the mailbox does not
hold (Appendix A.4), and cross it with daily compaction
(Figure 6). Alone, the advice lowers accuracy on every tape,
from 42.4% to 22.2% on average, and through the first pattern: missed
actions rise from 672 to 1,045 while wrong counters fall from 39 to 8.
With daily compaction it raises accuracy on all three tapes, one run each,
from 75.9% to 84.8% on average, the highest of the four conditions, and
wrong counters fall from 179 to 102, still half of the 208 failures left
(Table 24).

##### Neither way of holding state checks it.

The two failure patterns are two ends of one budget. Compaction and the
agent’s files both hold state (Appendix D.3), and neither
checks it: compaction rewrites the context without consulting the mailbox
(Table 4), a record is reread without it, and an
instruction to check the record corrected one edited case in thirty. State
held without a check goes wrong, and a check without freed context is paid
in missed actions: on Terra/Codex, going back to the mailbox helped only once
the context was compacted daily. A harness
that only manages the context leaves a second task undone: checking what an
agent holds against its source when it is used, within the context that
compaction frees.

## 5 Related Work

##### Long-horizon benchmarks vary their difficulties together.

Multi-day business simulations pose one task without setting step difficulty, depth and breadth
apart, and score a terminal outcome
(Backlund and Petersson, 2025; Hu et al., 2026; Fan et al., 2026); their worlds react to the agent, so runs
diverge, as shown for coding agents (Gonuguntla, 2026).
Workplace and interactive suites
(Xu et al., 2025; Yao et al., 2025; Barres et al., 2026; Trivedi et al., 2024; Froger et al., 2026)
run one task per episode. Evaluations that place several tasks in one run
(Castillo-Bolado et al., 2024; Jaye et al., 2026; Fu et al., 2026) interleave
memory tests or office tasks and score each task, not each action;
multi-session memory tasks (He et al., 2026) deepen one chain of steps (Appendix A.5). VO holds step difficulty low, sets depth and
breadth separately, replays a fixed, open-loop (Schroeder et al., 2006) tape and gives every required action a reference.

##### Holding state, in context and in files.

Long inputs and histories degrade agents
(Liu et al., 2024; Hong et al., 2025; Laban et al., 2026; Mittal, 2026), which
motivates compaction (Kang et al., 2026; Sun et al., 2026); managing the
context can raise success substantially (Zeng et al., 2026) but can
also erode standing rules
(Chen, 2026; Zerhoudi et al., 2026). Agents also hold
state outside the context, in designed memory (Packer et al., 2023), in
reusable code (Wang et al., 2024a; Wang et al., 2024b) and in files they
write: Das et al. (2026) show a misaligned goal handed to a
later session through a file. These works show that held state can go wrong;
VO scores every action it requires and finds that neither
compaction nor the agent’s own files check it.

## 6 Conclusion

VO tests whether the state a long-horizon agent holds is correct:
its steps are easy alone, depth and breadth are set by
parameters, and every action has a reference.
One model misses required actions as its context grows; daily compaction
ends them and leaves wrong values in their place. The other models act on
wrong values, more often at greater depth and partly from files they write, and a silent edit to a record reaches the next action
in 77% of edited cases. Compaction and files make state last and neither
compares it with its source, while a check without freed context is paid
in missed actions. Harnesses should therefore check held state against its
source where it is used, within the context that daily compaction frees.

## Limitations

Our results come from one scenario: rule-governed case work by email, in
which a written policy and state machines give every required action an
exact reference, and the incoming mail does not react to what the agent
sends. The world is thus open-loop, an open system in the queueing sense
(Schroeder et al., 2006): this is what lets every stack and every
intervention face the same events, and it excludes settings in which an
agent’s errors change what it later receives, where a wrong action can
compound or be corrected by a counterparty. The scenario also leaves open
whether the two failure patterns take the same form in work without an
exact reference, such as software engineering or research. The load of the main matrix is also
moderate: one stack reaches 99% over 14 days, and heavier loads and
28-day horizons are run only for Terra/Codex and Opus/Claude Code
(Appendix C.4). The compaction and rebuild interventions cover
Terra/Codex, and the record interventions cover Sonnet/Codex.
