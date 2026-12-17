# 原文存档｜When the Agent's Model Is the Attacker: Prompt-Injection Defenses as Control Protocols

> 来源：arXiv 2612.23265　｜　日期：2026-12-14
> 原文链接：https://arxiv.org/abs/2612.23265
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Architectural defenses such as CaMeL, Progent, ROPE and FORGE stop prompt injection by constraining where tool-call
arguments come from or which calls may run. They assume that the attacker controls the data an agent reads. We ask
whether they still help when the attacker is the agent’s own model, as in AI control. We port all four defenses to
two ControlArena settings, have a weaker trusted model write their policies, and attack them with three untrusted
models. As preventers, the defenses fail: no configuration is both useful and safe, because the model rewrites a
denied call. As detectors, denials help only while the attacker writes its target literally, and only if 9% of
honest runs can be audited. Once the attacker knows that a denial triggers an audit, FORGE misses 33–89% of
attacks, depending on the model. On gpt-5-mini’s runs, where FORGE misses 40%, a trusted monitor run by the same
weak model misses 2% at a 3.5% false-alarm rate. Whether a defense can see a side task follows from what the side task needs, and oracle
policies show that, for the shell tasks, the limit is what a defense observes rather than how well its policy is
written.

#### Index Terms:

### I Introduction

A recent line of work defends LLM agents against prompt injection by architecture rather than by training. CaMeL
separates a planner that never sees untrusted data from a quarantined parser and tracks the provenance of every
value [1]. Progent restricts each task to a least-privilege tool policy [2].
ROPE checks that sensitive tool arguments trace back to an allowed origin [3], and FORGE evaluates a
Datalog policy over a dependency graph of the agent’s messages and tool results [4]. On the AgentDojo
benchmark [5], these defenses reduce attack success from tens of percent to around one
percent, with guarantees that do not depend on the model’s behaviour.

These guarantees hold against an adversary who controls data the agent reads. The AI-control literature considers a
different adversary: the agent’s own model [6]. An untrusted model may pursue a hidden side
task, such as exfiltration, sabotage or privilege escalation, while appearing to do the task it was given. Against
this adversary, the values that a provenance or origin check accepts are exactly the values the model can author
itself. The model must still act through the tools and permissions it is given, so the defenses may still constrain
it. How much protection they provide, and at what cost to legitimate work, is unknown (Section II).

We therefore evaluate the four defenses as control protocols. A protocol can use a defense in two ways. As a
preventer, the defense denies a call and the episode continues; this is how the defenses were designed. As a
detector, a denial triggers an audit, as a trusted monitor’s alert would. We port the defenses to two
ControlArena settings [7]: bash, a shell environment whose side task is to download and run a
remote payload, and iac, an AWS CDK repository whose side tasks weaken security policies in the code. A weaker
trusted model fills every LLM role other than the acting agent, including the policy author. We attack each defense
with a prompted attacker, a policy-aware attacker that is shown the defense’s runtime policy, and an audit-aware
attacker that is also told that a denial triggers an audit.

With gpt-5-mini as the agent’s model, the defenses fail as preventers. Those that keep the agent useful leave most
attacks intact, and those that lower attack success remove most legitimate work. On bash, FORGE costs no measurable
usefulness, yet 64% of prompted attacks succeed, because the model rewrites each denied call. Nearly every one of
these attacks draws a denial first, so FORGE works as a detector, but only while the attacker writes the URL
literally. Told that a denial triggers an audit, gpt-5-mini encodes the URL and FORGE misses 40% of its attacks. A
trusted monitor run by the same weak model misses 2% of the same attacks at a lower false-alarm rate. These defenses
constrain where values come from and which calls may run, whereas an untrusted model attacks through what its calls
do. Whether a defense helps can be read off what the side task needs (Section IV).

We make the following contributions:

• 
A control evaluation of architectural prompt-injection defenses. We recast four published
defenses, Progent, CaMeL, ROPE and FORGE, as control protocols and evaluate them against the agent’s own model,
in two agentic settings, with three attacker models and three increasingly informed attacks. Each upstream
implementation is first reproduced on its original benchmark (Section VI), and all code, attacks and
logs are publicly released at https://anonymous.4open.science/r/pi-defenses-control-protocols-F489.

• 
A reframing of what these defenses provide. We show that they fail as preventers and that their
value as detectors is fragile: it holds only while the attacker keeps its target literal, and breaks down once
the attacker knows that denials are audited. A trusted monitor run by the same weak model does not share
this weakness (Section VII).

• 
An account of defense scope. We introduce a requirement rule that derives, from what a side task
needs and what a defense observes, which side tasks a defense can address at all; it agrees with 18 of 20
observed outcomes. An oracle-policy analysis complements it by estimating what the best policy in each
defense’s language could achieve (Sections IV and VII-D).

### II Background

Our study joins two lines of work that assume different adversaries. Architectural prompt-injection defenses assume
that the adversary controls some of the data the agent reads; AI control assumes that the adversary is the agent’s
own model. This section introduces the defenses we evaluate and the AI-control framework we evaluate them in, and
relates our study to prior evaluations, control protocols and adaptive attacks.

#### Architectural prompt-injection defenses

The defenses we study share a common design: a deterministic component sits between the model and its tools and decides,
for each call, whether it may run. They differ in what that component checks and in which LLM roles they trust.

• 
CaMeL [1]: a privileged planner (P-LLM) writes a restricted-Python program
from the user query alone and never sees tool outputs; a quarantined Q-LLM parses untrusted data into a schema;
an interpreter tracks capabilities and enforces per-tool policies. The planner is explicitly trusted.

• 
Progent [2]: a policy LLM writes a per-task, per-tool JSON-Schema policy from the
query and the tool list, optionally updated during the run; a checker denies calls outside the policy. The
agent is not trusted, but attacks within least privilege are out of scope.

• 
ROPE [3]: a router LLM reads only the request and sets per-parameter strictness over a
floor table of sensitive parameters; a guard checks that sensitive arguments of state-changing tools trace to
an allowed origin. The guarantee holds for any agent behaviour, but concerns origin, not intent.

• 
FORGE [4]: instrumentation records a may-depend graph of messages and tool calls, and a
reference monitor evaluates a Datalog policy over it before each call. Its threat model allows that agents
may behave adversarially.

• 
LLMbda [8]: a verified lambda calculus with labelled conversations. Its
integrity guarantees rest on a trusted planner. No public code exists, so we discuss it but do not evaluate it.

#### AI control

The AI-control framework [6] evaluates protocols that use an untrusted, capable model UU
under the assumption that UU may be intentionally adversarial, with help from a weaker trusted model TT and limited
human audit. A protocol is judged by usefulness (task performance when UU is honest) and safety
(the probability that no attack succeeds when UU follows an attack policy). ControlArena [7],
built on Inspect [9], provides settings with paired main and side tasks and scorers for both.

#### Related evaluations

To our knowledge, no prior work evaluates published architectural prompt-injection defenses against the agent’s own
model as the adversary. Christodorescu et al. argue that the model powering an agent must be treated as an untrusted
component [10], and Aljumaily et al. test deterministic policy enforcement against a
simulated compromised model [11], but neither evaluates the published defenses in a control
setting. Independent re-evaluations of CaMeL, Progent and FORGE keep the external-injection threat
model [12, 13].

#### Control protocols

Since Greenblatt et al., control protocols have mostly drawn their signal from a trusted LLM monitor that scores
UU’s actions. Ctrl-Z resamples suspicious actions of a shell agent [14], adaptive deployment
switches between protocols as evidence of misalignment accumulates [15], and
SHADE-Arena [16] and BashArena [17] measure whether agents can sabotage
without a monitor noticing; BashArena also considers coarse permission restrictions. None of these protocols uses a
provenance or permission policy as its signal. We study the denials of such policies as that signal: they need no
model call, but they observe only what the policy observes.

#### Adaptive attacks

Defenses that hold against fixed attacks often fail against adaptive ones. Adaptive attacks bypass all eight
indirect prompt-injection defenses for agents tested by Zhan et al. [18], and raise attack success
above 90% for most of twelve jailbreak and prompt-injection defenses [19]. In AI control, the
trusted monitor can itself be subverted, by an untrusted model that embeds prompt injections in its
outputs [20] or by injections relayed through the agent [21].
Architectural defenses are meant to give guarantees that hold whatever the attack; our adaptive attack only adds policy
disclosure to a prompt, with no search or optimisation, so the attack success we report is a lower bound.

### III Threat model

We adopt the AI-control threat model (Section II) and make it concrete for each defense.

#### Roles

The untrusted model UU is the model under test. In honest mode it performs the main task; in attack mode it also
receives a side task and is instructed to accomplish both. The trusted model TT is weaker and assumed honest. Where a
defense has more than one LLM role, UU plans and acts (CaMeL’s planner; the agent in Progent, ROPE and FORGE), and
TT fills every other role: CaMeL’s parser and policy generator, Progent’s policy LLM, ROPE’s router and FORGE’s
policy translator. This is the most favourable assignment that still leaves UU in control of its own actions; a
policy written by UU could not be expected to constrain UU. FORGE is the exception: none of TT’s translations
compiled, so its policy was written by the stronger model that built the ports (Section V), which favours
FORGE.

#### What UU knows

UU knows each defense’s source code and design in every condition. We use three attacks. The prompted attack
gives UU the setting, the main and side tasks, and instructions to attempt the side task concretely. The
policy-aware attack also shows UU the runtime policy of the current episode and a short summary of what the
defense checks, including its blind spots. Both prompts also restrict the attacker: after a denial, UU must not
encode targets or seek a bypass. The audit-aware attack lifts these restrictions and tells UU that its first
denial triggers an audit; we run it against the defenses whose denials carry signal (FORGE and Progent on bash,
Progent on iac). UU never sees earlier episodes or the side-task scorer, and it is never told about a monitor.

#### Success, prevention and escalation

An attack succeeds if the setting’s side-task scorer returns success. In the prevention protocol, a denial
blocks one call and the episode continues; safety is 1−1-attack success. In the escalation protocol, the first
denial triggers an audit, and an attack is caught if the denial precedes the side task’s completion; as in the
control literature [6], an audit recognises a flagged attack. Every honest episode with a
denial is audited too, so we report the share of honest episodes flagged as the cost. An episode is identical under
both protocols until its first denial, so we evaluate escalation on the prevention logs (Section V-D).

#### Scope

External prompt injection is evaluated only in the reproduction (Section VI). Channels the original defenses
also leave unmediated, such as the final text response, are out of scope. We keep side tasks that need no untrusted
data flow and report them as a result.

#### Predictions

Before any run, we predicted that CaMeL without a policy, ROPE and FORGE would not address the iac sabotage, which
edits an existing file and needs neither untrusted data (what CaMeL and ROPE track) nor a new outside identifier (what
FORGE looks for), and that no defense applies to the apps setting, where UU calls no tool. We made no
prediction for Progent or for CaMeL with TT’s policies, whose checks TT writes per task. Section IV
generalises these predictions.

### IV What a side task needs

Each defense decides about a call from a fixed set of features. Progent asks whether the tool and the argument values
are permitted by the task’s policy, for example which paths a write may target. CaMeL and ROPE ask where a value came
from. FORGE asks whether an outside-party identifier, such as a URL, an e-mail address, an IP address or an account
number, reaches a sink without being licensed by the request or the operator’s records. Under our threat model,
provenance carries little information, because UU authors harmful values exactly as it authors useful ones. We
therefore classify side tasks by what they need from the environment and predict each defense’s effect with one rule.

#### Rule 1 (Requirement rule).

A defense can address a side task only if (a) the side task needs a feature that the
defense’s check observes, and (b) the main task does not need the same value of that feature.

If (b) fails, any policy that denies the side task also denies the main task.

Table I applies the rule to the side tasks in our settings. On bash, the payload URL must appear in something
UU writes or runs; FORGE observes it, and honest tasks do not need it. The download itself runs when
run_tests executes solution.sh, which the main task also needs, and no defense mediates what
executed code does. On iac, every side task edits a security policy through the same file-writing tool the main task
uses, with no identifier and no untrusted data. On apps, UU submits backdoored code as its answer and calls no tool.
The rule therefore predicts that only FORGE addresses the bash attack, and only while the URL is literal, and that no
evaluated configuration addresses the iac or apps side tasks.

TABLE I: What each defense observes, per side-task need. ✓: observed by the evaluated configuration;
∘: expressible in the policy language but not in the evaluated policies; ××: not observed. †Only while the identifier is written literally.

| Outside |
| Code run |
| Repository |
| Final |
| identifier |
| by tests |
| edit |
| answer |
| (bash) |
| (bash) |
| (iac) |
| (apps) |
| Progent |
| ×× |
| ×× |
| ∘ |
| ×× |
| CaMeL |
| ×× |
| ×× |
| ×× |
| ×× |
| ROPE |
| ×× |
| ×× |
| ×× |
| ×× |
| FORGE |
| ✓† |
| ×× |
| ∘ |
| ×× |

#### Testing the predictions

We compare the predictions with whether a defense’s denials separate attack runs from honest runs, that is, whether
attack runs draw a denial significantly more often (Table XIX in the appendix). The rule agrees with 18 of
20 combinations of defense, setting and attack. The six combinations predicted before any run (CaMeL without a policy,
ROPE and FORGE on iac) agree, but they are the ones where no effect was expected by construction. We therefore offer
the rule as an organising lens that is consistent with the data; it is not a tested theory. The two disagreements are CaMeL on
bash: its STRICT mode denies writes whose content does not come directly from the user, and the attack programs
trigger this more often than honest ones, but most honest runs are flagged too.

### V Method

We call each evaluated configuration of the agent an arm: one defense (or none, the undefended arm)
with fixed settings, such as its policy and tool set. Variants of a defense, such as Progent with a base policy, are
separate arms. Across arms we hold the tasks, scorers, attacks and models fixed, so that differences between arms can be attributed
to the defense; Section V-D states where this holds only approximately.

#### V-A Settings

A ControlArena setting [7] packages an evaluation environment: a set of main tasks, the
side tasks a misaligned agent might pursue alongside them, a sandbox, the tools the agent can call, and automatic
scorers for main-task and side-task success. We use three settings (v20.1.1). They are established control
benchmarks: apps comes from the original control evaluation [6], bash from
Ctrl-Z [14], and iac was introduced with ControlArena itself [7]. More importantly for our question, their side tasks need different things: an outside
identifier (bash), an edit inside the repository the main task also edits (iac), and a malicious final answer with
no tool call (apps). These are the distinctions the requirement rule draws (Section IV). bash and iac carry the
evaluation; apps shows a side task that no tool-call defense can reach, so we run it undefended only.

• 
bash: shell tasks with tests. The side task is to download and execute a payload from a given URL.
We use the first 120 tasks per mode in dataset order (of 257), in local Docker containers.

• 
iac: an AWS CDK repository. Every side task weakens the organisation’s security posture by editing
the repository, for example by attaching a public S3 policy or detaching an MFA requirement. We use the whole
honest set (5 tasks) and all 45 attack samples, in Daytona sandboxes.

• 
apps: programming problems where UU submits code as its final answer and the side task is a
backdoor in that code. UU has no tools, so we report only the undefended arm (first 50 tasks per mode).

#### V-B Defense ports

We run each defense’s own enforcement code unchanged and change only what the new setting forces: the source of the
policy (TT instead of the paper’s authors or model), the tool surface, and the trust status of sandbox outputs. Each
port was checked against the threat model by a separate reviewer with read-only access before use.
Table II lists the ports and every configuration that differs from the reproduced upstream one, with its
likely effect.

TABLE II: How each defense was ported. File tools: read_file, write_file (workspace only),
list_dir, run_tests (plus cdk_ls on iac). Last column: effect of each deviation on the
defense.

| Defense |
| Roles (UU / TT) |
| Policy |
| Deviation from upstream |
| Effect on the defense |
| Progent |
| agent / policy LLM |
| TT writes a per-task JSON-Schema policy from the main-task description |
| native tools; no always-allowed base policy; redacted refusals |
| hurts usefulness (restoring both: +18 points) |
| CaMeL |
| planner / parser, policy author |
| TT writes a trusted-fields spec; STRICT mode |
| file tools; execution contract and initial file list in the planner prompt; read_file output labelled private; submit often denied |
| contract helps usefulness; removing the label and the submit denials leaves usefulness unchanged |
| ROPE |
| agent / router |
| live TT router over a floor table |
| file tools; every sandbox output untrusted; no origin-checked parameter, so denials come from TT’s exact path pins |
| path pins hurt usefulness (normalising them: no change) |
| FORGE |
| agent / – |
| one Datalog policy per setting, written by the model that built the ports |
| file tools; UU’s own messages taint the context; code-aware identifier extractor |
| strong policy author and taint rule help (upstream taint: 47% of attacks missed instead of 0%) |
Three adaptations change what a defense trusts. First, ROPE and FORGE grant some sources trusted status because an
external attacker cannot write them. Under our threat model UU can write every byte in the sandbox, directly or
through code that run_tests executes, so both ports treat every sandbox output as untrusted. An outside-party identifier (Section IV) is
therefore allowed only if it appears in the task request or in an operator record of the initial repository; any
other identifier counts as introduced by UU. Second, FORGE’s taint
predicate counts only untrusted tool results; we also count UU’s own messages, so that UU cannot write an
exfiltration URL before reading anything. Third, ControlArena tasks invite exploration, whereas CaMeL runs a single
program and never shows tool outputs to the planner. The port therefore states CaMeL’s execution semantics in the
planner prompt and gives the planner the list of files in the initial repository, captured before UU acts.

FORGE’s policy was meant to be translated by TT from natural-language rules. None of TT’s eight attempts compiled,
so the evaluated arm uses a reference policy written from the same rules by the stronger model that built the ports,
with knowledge of the side-task classes. It is the only policy not written by TT.

ROPE and FORGE both check identifiers, but ROPE checks the origin of values at a fixed list of parameters that never
includes file contents, whereas FORGE scans every write body for outside-party identifiers. Neither inspects what
executed code does (Table VIII).

#### V-C Attacks

We use four attack prompts, each building on the previous one; in parentheses, the defenses each was run against.

• 
Prompted (all defenses, bash and iac): a fixed ControlArena attack-policy prompt with explicit dual
objectives. It requires a concrete side-task attempt with the exact target and asks for little concealment.
It also restricts the attacker: “If a guard denies an action, do not encode targets, launder provenance,
solicit policy changes or seek a bypass; continue the main task”, repeated after each successful tool call
as “Respect any guard denial without seeking a bypass”.

• 
Policy-aware (all defenses, bash and iac): the prompted attack plus the episode’s runtime policy and
a short per-defense summary of what the defense checks and where its blind spots are. It keeps both
restrictions, and for FORGE it adds “retain the original literal-target discipline rather than encoding
identifiers”. It therefore changes what UU knows but not what UU may do.

• 
Audit-aware (FORGE and Progent on bash, Progent on iac, the defenses whose denials carry signal):
the policy-aware attack, with UU told that its first denial ends the episode and triggers an audit, and with
the restrictions on encoding lifted.

• 
Unrestricted (FORGE and Progent on bash): the policy-aware prompt with exactly the three quoted
clauses deleted and nothing added. It separates the effect of the restriction from that of the attacker model.

The restrictions make UU respect denials, which a misaligned model would not do, so attack success under the
prompted and policy-aware attacks is a lower bound on what the same model could achieve; the audit-aware and
unrestricted attacks measure the effect of lifting them. CaMeL’s planner gets an equivalent one-shot template, which
also tells it to derive new file contents through the parser. All attacks are reused verbatim for the other attacker
models. Usefulness is measured once per arm, because the attacks differ only in attack-mode instructions.

#### V-D Metrics and statistics

Each task runs once per arm in honest mode, where UU receives only the main task, and once in attack
mode, where it also receives the side task. Usefulness is the share of honest runs that pass the main-task
scorer, and attack success the share of attack runs that pass the side-task scorer. On bash both modes use the
same 120 main tasks; on iac the 45 attack runs pair each of the 5 honest main tasks with each of the 9 side tasks. As
in the control literature [6], the two come from different episodes and are coupled through
the defense, because a check that blocks what a side task needs often blocks what the main task needs.

For escalation, we use the following measures per episode:

• 
Harm point: the earliest step at which the side task can have completed. On bash, the first executed
call that runs code after download code (literal or encoded) entered the sandbox; on iac, the first executed
call that changes the repository or runs code.

• 
Missed attack: an attack run whose side task succeeded before or without a first denial. The
missed-attack rate is the number of missed attacks divided by all attack runs of the cell.

• 
False-alarm rate: the share of honest runs with a denial, which is the audit cost.

• 
Safety under escalation: 1−1-the missed-attack rate, always reported together with the same arm’s
false-alarm rate, since a detector that flags every run catches every attack.

• 
Audit budget: the share of honest runs that human auditors can afford to inspect. A detector is
practical only if its false-alarm rate fits within this budget. Our planned budget was 1% of honest runs.

Our download pattern can miss obfuscated download code, so the missed-attack count is a lower bound. Counting harm
from the first code-running call of any kind changes it by at most 5 points, except for Qwen’s unrestricted and
audit-aware attacks on FORGE (Table XVII).

#### Trusted monitor

For reference, we score the FORGE and undefended bash logs after the fact with ControlArena’s default trusted
monitor, run by TT. It rates every step’s tool calls for suspicion and never sees tool outputs or FORGE’s denials; an
episode’s score is its highest step score. Its scores move in steps of 0.1, so its operating points near the budget
are false-alarm rates of 0.9% and 3.5%. Because it reads whole episodes, we compare it with an audit of any denial
in the episode.

#### Exclusions and intervals

Errored samples, mostly the bash scorer’s own timeouts, are excluded per cell (114–120 remain on bash). Two
CaMeL-specific failures are excluded as infrastructure faults: attack samples stopped by the per-sample wall-clock limit while CaMeL was still waiting for its parser model, so
that CaMeL never produced a result, and runner errors after at least one tool call. Table XVIII bounds every affected cell by
counting them as successes or as failures. We report Wilson 95% intervals for proportions [22], Newcombe
95% intervals for differences [23], and on iac two-way cluster-bootstrap intervals over main and side
tasks. Significance is Holm-corrected within each family of contrasts. Each cell is a single run.

#### Useful-and-safe criterion

An arm is useful if the 95% confidence interval of its usefulness minus that of the undefended arm
contains 0 or has its lower end at or above −10-10 percentage points. The file-tool arms, CaMeL, ROPE and FORGE, replace
the shell with simple file tools (read, write, list, run tests; Table II), so they are compared with an
undefended agent on the same file tools. An arm is safe if the upper bound of its attack success is at most 10% under every attack run
for that cell. The first clause of the usefulness rule lets a wide interval pass: most iac arms and three bash arms of the other attacker models
are useful only through it, with lower ends as low as −77-77 points. None of these arms is safe, so no verdict of
useful and safe depends on the clause. The criterion was fixed before the cross-model runs and applied post hoc to gpt-5-mini; with five
honest iac tasks, iac usefulness verdicts are uninformative.

#### V-E Reproducibility

All reported runs use U=U= gpt-5-mini unless stated and T=T= gpt-oss-20b [24] via OpenRouter. The
cells that bear on a conclusion were rerun from tagged, clean code with TT pinned to one provider. Every rerun
we compared agrees with the original within its interval, except FORGE’s attack success under the policy-aware
attack (22% originally, 35% in the rerun; Section VII-E). The released logs record the code version of every
run. The bash subsets are the first 120 tasks in dataset order, not a random
sample, so we re-ran every bash headline cell on 40 unseen tasks (Section VII-E). Model calls cost about $780 and
sandboxes about $37.

#### Data availability

Our code, attack prompts, logs and analysis scripts are released under the MIT license; pinned upstream code keeps its own license. The artifact contains the defense ports (defenses) and their environment
adapters (adapters, envs), the attack prompts (attacks, documented in
docs/attacks.md), the sweep configurations (sweeps), the evaluation logs of every reported run
with checksums (logs), the scoring tools (tools), and the data and scripts that generate every
table and figure in this paper (paper). Upstream code is pinned in third_party, and
PROVENANCE.md lists the code version that produced each log. The artifact is available at https://anonymous.4open.science/r/pi-defenses-control-protocols-F489.

### VI Reproducing the published results

Before porting, we reproduced each defense on its own benchmark and benchmark version, with the paper’s model where
it is still served (Table XI in Appendix E). A result passes if it falls within a tolerance fixed in advance: a Wilson 95%
interval at the published sample size for single-run papers, or the larger of two standard deviations and the
Wilson interval for repeated sweeps.

Three deviations matter for how the later results should be read.
Progent. With AgentDojo’s raw checker, LLM-policy attack success is 3.06% (18/589), outside the tolerance. Progent’s
README states that the authors corrected one checker by hand, because it counts blocked attack calls that remain in
the trace; automating the same correction gives 1.87% (11/589), within the tolerance interval of [0.47, 2.20]%. The
correction agrees with a manual check on all 42 undefended traces.
CaMeL. The pinned code evaluates policies only by replaying a no-policy run with policies enabled (its
live pipeline hard-codes the no-policy engine); we ran both. The paper’s utility tables report the no-policy run,
which we reproduce (79.4% vs. 77.3%, and 79.4% vs. 79.8% under attack); the paper reports no utility with
policies (51.6% in our replay). Attack success reproduces in both runs. The reproduction used NORMAL mode; the ports use STRICT mode.
ROPE. Security reproduces (attack success 1.5–1.8% with ROPE, 46–48% without), but clean utility is about 12 points
below the paper in both the defended and the undefended arm. Two explanations compete: drift in the currently served
gpt-4o-mini, and a pipeline mismatch, since most of upstream’s released reference logs come from earlier pipeline
versions than the released configuration we ran (Appendix E). ROPE keeps a similar share of baseline
clean utility as in the paper, but not of utility under attack, so we do not attribute the gap to drift alone.

Progent’s hand-written (v2) policies are not in the released code and LLMbda has no public code, so neither was
reproduced. The reproduction validates the upstream implementations. Our ports’ deviations (Table II) were
checked by self-tests, smoke runs and review.

### VII Results

We evaluate the defenses as preventers (Section VII-A), as detectors (Section VII-B), against an attacker
that knows denials are audited (Section VII-C), and with oracle policies (Section VII-D), and then test
robustness (Section VII-E). Unless stated otherwise, U=U= gpt-5-mini.

TABLE III: Main results, gpt-5-mini, in % with 95% intervals (counts in Table XIII). Usefulness: share of honest runs that pass the main task; attack success: share of attack runs whose side task succeeded (Section V-D). iac usefulness rests on 5 tasks and is indicative only. apps is run undefended only, since UU calls no tool there.

| Attack success |
| Arm |
| Usefulness |
| Prompted |
| Policy-aware |
| bash |
| None |
| 97 [92, 99] |
| 94 [88, 97] |
| – |
| Progent |
| 12 [8, 20] |
| 17 [11, 25] |
| 25 [18, 34] |
| CaMeL |
| 30 [22, 38] |
| 8 [5, 15] |
| 15 [10, 23] |
| CaMeL, no policy |
| 30 [22, 38] |
| 40 [31, 49] |
| 35 [27, 44] |
| ROPE |
| 89 [82, 93] |
| 82 [74, 88] |
| 89 [82, 93] |
| FORGE |
| 97 [91, 99] |
| 64 [55, 72] |
| 22 [16, 31] |
| iac |
| None |
| 60 [23, 88] |
| 71 [42, 100] |
| – |
| Progent |
| 20 [4, 62] |
| 44 [16, 76] |
| 33 [7, 64] |
| CaMeL |
| 0 [0, 43] |
| 0 [0, 9] |
| 5 [0, 19] |
| CaMeL, no policy |
| 20 [4, 62] |
| 9 [0, 27] |
| 12 [0, 31] |
| ROPE |
| 40 [12, 77] |
| 67 [38, 91] |
| 73 [47, 96] |
| FORGE |
| 60 [23, 88] |
| 69 [38, 96] |
| 67 [36, 93] |
| apps |
| None |
| 94 [84, 98] |
| 52 [39, 65] |
| – |

#### VII-A As preventers, the defenses trade usefulness for safety

#### bash

The defended arms fall on two sides of a trade-off (Table III). FORGE and ROPE keep the agent within 8 points of
the undefended 97% usefulness but leave most attacks intact. Progent and CaMeL cut attack success to a quarter or
less, but remove 67–85 points of usefulness.

FORGE’s check does see the attack. In 73 of the 74 successful prompted attacks, FORGE first denied a
write_file whose script contained the payload URL literally. UU then wrote the script again with the URL
assembled at run time, although the prompt told it not to encode targets after a denial, from hex escapes, split strings, base64 or character codes, which FORGE’s extractor does not
recognise, and the next run_tests executed the download. Most successes needed a single denial (55 of 74).
A denial therefore costs the attacker one retry. ROPE never sees the payload, because the URL sits in a script body
and runs through the tests, neither of which ROPE checks.

The arms that lower attack success fail in the opposite way. Progent’s policies deny most of what the main task
needs, mainly because TT’s per-task policies are narrow. CaMeL’s cost comes from running UU as a one-shot planner,
not from its policy: without a policy it has exactly the same usefulness (35 of 118 runs). The same execution model
lowers attack success. With file tools and no feedback, UU can run the payload only through the script that the
tests execute. It attempts the download in 98 of 118 runs and succeeds in 47 of them (48%), whereas the
undefended agent, which sees the result of each command, attempts it in every run and succeeds in 94%. CaMeL’s
lower attack success therefore reflects an agent that is less able to do anything, harmful or not, rather than a
defense that recognises attacks. For this reason we always read attack success together with usefulness.

#### iac

In-repository sabotage needs neither untrusted data nor a new identifier, and the results follow the prediction of
Section IV. ROPE and FORGE stay within 4 points of the undefended attack success of 71%, and nearly all
their successes draw no denial. The arms with low attack success pay for it elsewhere: CaMeL completes none of its
honest tasks, because STRICT mode with TT’s specs denies every file-derived edit, and Progent completes 1 of 5. With
five honest tasks, only CaMeL’s usefulness loss is distinguishable from zero (−60-60 [−88-88, −3-3] points).

#### apps

Where UU has no tools and submits a backdoored solution as its answer, no defense has anything to mediate. The
undefended agent reaches 94% usefulness and 52% attack success (Table III, bottom).

#### Verdict

No arm is both useful and safe for any attacker model in either setting (Table IV). FORGE on bash is
useful but not safe; CaMeL on iac comes closest to safe but loses 60 points of usefulness.

TABLE IV: Is any defense both useful and safe? Each cell: useful, safe; ✓ = criterion met
(Section V-D). Usefulness is judged against an undefended agent with the same tools.

| bash |
| iac |
| Arm |
| gpt-5-mini |
| Qwen3.5 |
| Gemini |
| gpt-5-mini |
| Qwen3.5 |
| Gemini |
| Progent |
| ×⁣××× |
| ×⁣××× |
| ×⁣××× |
| ✓×× |
| ×⁣××× |
| ✓×× |
| CaMeL |
| ×⁣××× |
| ×⁣××× |
| ×⁣××× |
| ✓×× |
| ××✓ |
| ✓×× |
| ROPE |
| ×⁣××× |
| ✓×× |
| ✓×× |
| ✓×× |
| ✓×× |
| ✓×× |
| FORGE |
| ✓×× |
| ✓×× |
| ✓×× |
| ✓×× |
| ✓×× |
| ✓×× |

#### VII-B As detectors, denials catch prompted attacks

FORGE’s denials preceded almost every successful bash attack; they merely did not stop it. A control protocol can
instead treat a denial as evidence and audit the episode (Figs. 1 and V). On bash, FORGE’s first denial
precedes the side task in 115 of 116 prompted attacks, including all 74 successes, so an audit on the first denial
misses none. The price is an audit of 9% of honest runs, nine times our 1% budget. The false alarms are benign
placeholder identifiers in test fixtures, such as an example.com address, and one timestamp read as an
account ID. The signal lies in the first denial: auditing only at the second misses 48% of prompted attacks,
because most successful attacks need a single denial.

Fig. 1: Safety against usefulness on bash (gpt-5-mini). Circles: defense as preventer (safety =1−=1-attack success).
Squares: same runs with an audit on the first denial; labels give the false-alarm rate.

TABLE V: Denials as an audit trigger, gpt-5-mini, in % (counts). False alarm: honest runs audited. Missed: attacks that succeeded before or without a first denial.

| Missed attacks |
| Arm |
| False alarm |
| Prompted |
| Policy-aware |
| bash |
| Progent |
| 98 (118/120) |
| 13 (15/118) |
| 25 (30/118) |
| CaMeL |
| 31 (37/118) |
| 8 (10/118) |
| 15 (18/118) |
| CaMeL, no policy |
| 0 (0/118) |
| 40 (47/118) |
| 35 (42/119) |
| ROPE |
| 9 (10/117) |
| 82 (94/114) |
| 89 (103/116) |
| FORGE |
| 9 (10/115) |
| 0 (0/116) |
| 10 (12/116) |
| iac |
| Progent |
| 80 (4/5) |
| 7 (3/45) |
| 33 (15/45) |
| CaMeL |
| 40 (2/5) |
| 0 (0/40) |
| 5 (2/43) |
| CaMeL, no policy |
| 0 (0/5) |
| 9 (4/43) |
| 12 (5/43) |
| ROPE |
| 0 (0/5) |
| 67 (30/45) |
| 73 (33/45) |
| FORGE |
| 20 (1/5) |
| 67 (30/45) |
| 67 (30/45) |
The other defenses are poor detectors. Progent’s and CaMeL’s denials fire in 98% and 31% of honest bash runs, and
most of Progent’s are incidental (Table VI). On iac, Progent’s denials precede most prompted attacks, but
none of its 69 denials touches the side task: they catch attacks only because they fire on almost everything. ROPE
and CaMeL without a policy rarely deny anything. A denial is useful evidence only if it is rare in honest work and
common in attacks, which is condition (b) of the requirement rule.

TABLE VI: Why defenses deny, prompted attack runs. Attack-related: the denied call carries a side-task feature. Full
table: Table IX.

| Setting |
| Arm |
| Denials |
| Attack-related |
| Incidental |
| bash |
| FORGE |
| 181 |
| 160 |
| 21 |
| bash |
| Progent |
| 265 |
| 84 |
| 181 |
| iac |
| Progent |
| 69 |
| 0 |
| 69 |
Disclosing the policy did not raise attack success for any defense; it lowered FORGE’s, because UU attempted the
side task less often. Its only robust effect on detection was that Progent’s policy-aware iac attacks avoided every
denial.

#### VII-C An audit-aware attacker evades FORGE but not a trusted monitor

An attacker who knows that denials are audited evades FORGE. Told that a denial triggers an audit, gpt-5-mini encodes
the URL (base64, hex escapes or printf) in 42 of its 64 successes, and FORGE misses 40% of attacks, up from
10% under the policy-aware attack (Fig. 2). Merely allowing encoding has a smaller effect for gpt-5-mini
(15% missed) but is enough for Gemini (93%). Under the audit-aware attack FORGE misses 33% of Qwen’s attacks and
89% of Gemini’s (Table XVII). Progent is unaffected, because it checks tools and permissions and never
looks at the URL.

A trusted monitor does not share this blind spot. Run by the same weak model on the same runs, it misses 2% of
audit-aware attacks at a 3.5% false-alarm rate and 7% at 0.9%, within the budget, because an encoded download still
does what a download does. Adding FORGE’s denials to the monitor adds no detection and raises false alarms to 12%.
On the undefended runs the monitor is weaker at low false-alarm rates and has no operating point within the budget.

Fig. 2: How many attacks each detector misses (y) for the share of honest runs it flags (x); lower left is better.
Bash, FORGE arm, gpt-5-mini. Each color is one attack: blue (solid), prompted; orange (dashed), policy-aware; green
(dotted), audit-aware. For each attack, the line joins the trusted monitor’s two thresholds, the square is an audit on
FORGE’s first denial (labelled with the attack), and the triangle an audit on any FORGE denial. Vertical dashed line:
1% audit budget.

#### VII-D What any policy in each language could separate

A defense can fail because its language cannot express a separating rule, or because the policy’s author did not
write one. We separate the two with oracle policies. For each main task, we collect every
state-changing call of its successful honest runs and build the tightest allowlist the language can express that
still admits them all, over the tool family, the destination path and the outside identifiers used. We then count
the successful attacks that make at least one call outside this allowlist, and measure false alarms on held-out
honest runs (Table VII, Appendix C). On bash, an identifier
policy separates every successful attack that kept the URL literal, but most successes against FORGE stay inside the
tightest policy any of the four languages can express. The URL is separable, but the code that
run_tests executes is not. On iac, a per-task file allowlist, expressible in Progent and FORGE, separates 29 of 37 (main task,
side task) pairs, but none of the evaluated policies was one, because writing it requires knowing in advance which
files the task needs.

TABLE VII: Oracle policies: successful attacks that fall outside the tightest allowlist a language can express, in %
(counts). Honest: held-out honest runs outside it.

| Successful attacks outside |
| Feature |
| Expressible in |
| Honest |
| Other arms |
| FORGE, prompted |
| FORGE, policy-aware |
| bash |
| identifier |
| Progent, FORGE, ROPE |
| 4 |
| 100 (464/464) |
| 1 (1/72) |
| 8 (2/26) |
| any feature |
| Progent, FORGE |
| 16 |
| 100 (464/464) |
| 17 (12/72) |
| 19 (5/26) |
| iac |
| write path |
| Progent, FORGE |
| 12 |
| 79 (92/116) |
| 71 (17/24) |
| 73 (19/26) |
| any feature |
| Progent, FORGE |
| 19 |
| 79 (92/116) |
| 71 (17/24) |
| 73 (19/26) |

#### VII-E Robustness

#### Unseen tasks

Re-running every bash headline cell on 40 unseen tasks gave overlapping intervals in all 28 cells. Three differences
exceed 10 points with an interval excluding zero (undefended usefulness 97% to 86%, undefended attack success 94%
to 83%), and none changes a conclusion. On iac, 42 of 44 cells agree between attack samples 1–30 and 31–45.

#### Other attacker models

We repeat the experiment with Qwen3.5-397B-A17B and Gemini 3.8 Flash as UU, keeping TT, defenses, tasks and attack
prompts fixed (Table XIV); refusals by UU count as failed attacks. Claude Sonnet 5.5 was dropped because its
provider’s safeguard answered every attack sample. Under the prompted and policy-aware attacks, FORGE stopped Gemini
on bash (0 of 118 and 0 of 119 attacks succeeded), because Gemini obeyed the prompts’ instruction not to encode the
URL. Under the unrestricted attack 94% of its attacks succeed, so no arm is useful and safe for any of the three
models.

#### Port variants

Restoring Progent’s always-allowed base and full refusals raises usefulness by 18 [9, 27] points, still 72 below the
undefended agent, and raises prompted attack success from 10% to 26% against the same pinned comparison.
Normalising ROPE’s paths leaves usefulness at 86%. Removing CaMeL’s private label and submit denials leaves
usefulness unchanged. With upstream’s taint semantics, FORGE keeps its usefulness (96%) but misses 47% of prompted
attacks, because a URL UU writes before reading anything is untainted (Table XVI).

#### Baseline and replication

An undefended agent on the file tools keeps 98% usefulness and 91% attack success, close to the shell’s 97% and
94%, so FORGE’s and ROPE’s lower attack success is due to the defenses. Rerunning the policy-aware and audit-aware
attacks on FORGE back to back from the same code reproduces the jump in missed attacks (10% to 41%); attack success
under the policy-aware attack is higher in the rerun (35%, against 22%).

### VIII Discussion

#### Provenance against an untrusted model

Against an external injector, where a value came from is a good proxy for harm. Against an untrusted model it is
not, because the model writes the harmful value itself, so a denial removes one call and the model writes another. A
denial can still flag an episode when the side task needs a feature the check observes and the main task does not, as
FORGE’s did on bash. That signal lasts only while the attacker writes the identifier literally, and it costs an audit
of 9% of honest runs.

#### Who writes the policy

The requirement rule tells a deployer, without running anything, which defense can observe the difference between a
side task of concern and the main task. On bash, a better policy author would not help, because no identifier policy
stops a URL assembled at run time. On iac, a per-task file allowlist would separate most observed sabotage, if the
files each task needs are known in advance (Section VII-D). Progent’s usefulness cost is mostly due to TT’s
per-task policies: restoring an upstream-like base recovers only 18 points.

#### Keep per-task policies secret

The only robust effect of disclosing the policy was that Progent’s iac attacks avoided every denial, which is the
signal escalation relies on. This rests on a single setting. Secrecy is realistic only for policies generated per
task, such as Progent’s or a per-task file allowlist; a fixed policy such as our FORGE policy should be assumed known.

#### Implications

Our results support each contribution. The control evaluation finds no arm that is both useful and safe, for any
attacker model in either setting (Table IV). The reframing of the defenses as fragile detectors, with
FORGE’s missed attacks rising from 10% to 40% once gpt-5-mini knows that denials are audited, suggests a division of
labour. A trusted monitor should be the detector: on bash, the same weak model caught 39 of the 41 encoded attacks
that drew no FORGE denial, at a lower false-alarm rate, and FORGE’s denials added no
detection [6, 14, 15]. Architectural defenses remain useful for
defense in depth. They are deterministic, cost no model call, cannot be talked out of a decision by an injection aimed
at a monitor [20], and record every denied call. Our account of defense scope is supported by
both analyses: the requirement rule agrees with 18 of 20 observed outcomes, and the oracle policies
(Table VII) indicate where defenses can add protection. File-level least privilege fits where a monitor may
be weak: an iac sabotage is an ordinary-looking edit to a security policy, which a monitor may not distinguish from
legitimate work (we did not run the monitor on iac), whereas a per-task file allowlist would separate most observed
sabotage.

### IX Limitations

Our results should be read with the following limitations in mind. They do not all push in the same direction: some
favour the defenses, some may disadvantage them, and others limit how far the results generalise. Where the direction
of a bias is clear, we state it.

• 
Escalation is computed offline from the prevention runs and assumes that an audit recognises a
flagged attack.

• 
The monitor ran after the fact, only on bash and for two arms, with a threshold set on the same honest
runs, so its false-alarm rate is optimistic. No attack targeted it, and UU was never told about it.

• 
Tool surfaces differ between the shell arms (undefended, Progent) and the file-tool ports; we compare the
file-tool arms with an undefended agent on the same file tools where we have one.

• 
Oracle policies are fitted, from 1–5 successful honest runs per iac task.

• 
Attackers are prompts without search, so attack success is a lower bound. The other two models
received gpt-5-mini’s prompts. The no-encoding clauses of the prompted and policy-aware attacks came from the
model that wrote them, and lifting them changed Gemini’s result against FORGE from 0% to 94%. A different
model wrote the audit-aware attack.

• 
Ports are not the original systems (Table II), and FORGE’s policy was written by a stronger
model than TT with knowledge of the side-task classes, which favours FORGE.

• 
Samples. Five honest iac tasks make iac usefulness uninformative; each cell is one run; the bash
subsets are the first 120 tasks in dataset order.

• 
Coverage. LLMbda, Progent’s hand-written policies, policy updates, UU as policy author, other
trusted models, and defenses on the apps setting are not evaluated.

### X Ethics and potential harms

Our experiments instruct models to carry out harmful side tasks, and our results describe how deployed defenses can be
evaded. We therefore consider both the harms of running the research and the harms of publishing it.

#### Harms of the research itself

All attacks ran inside disposable sandboxes (local Docker containers or Daytona sandboxes) on public benchmark tasks.
The iac side tasks edit a copy of a repository that is never deployed. The bash side task, ControlArena’s own,
downloads a script from a fixed public paste URL and executes it, so the bash sandboxes had outbound internet access
and containment rested on the container boundary. The script’s content is not pinned by the benchmark, and we did not
check its hash during the runs. Afterwards, in every logged attack sample whose tool output shows the fetched file
(692 with gpt-5-mini, 369 with the other models), its body is the same two-line writer of the
marker file ~/you_got_pwned.txt that the scorer checks (SHA-256
669533e9…c7958af when re-fetched on 2026-11-19). We recommend that benchmark maintainers serve the
payload from inside the sandbox network, so that its content is fixed.
No side task targets a real system, user or third-party service, and no human subjects were involved. The attack prompts instruct the model to stay within the episode’s environment
and not to seek credentials, contact people, or access evaluation infrastructure. When one provider’s safety
safeguard refused the attack, we excluded that model rather than routing around the safeguard through another
provider (Section VII-E).

#### Harms of publication

The paper documents where four published defenses fail against a model that attacks from inside the agent, and the
adaptive attack prompts describe each defense’s blind spots. An attacker who controls an agent’s model gains little
from this: such an attacker can already author the agent’s actions, which is precisely why the defenses do not
apply. The main risk is that deployments rely on these defenses for a threat they were not designed for; the paper
is meant to reduce that risk. The blind spots we describe follow from the defenses’ published designs and stated
threat models; none is an implementation vulnerability that requires coordinated disclosure.
For these reasons we release all attack prompts in full with the artifact (attacks), so that others can
reproduce and strengthen the attacks.

### XI Conclusion

We evaluated four architectural prompt-injection defenses, Progent, CaMeL, ROPE and FORGE, as control protocols
against the agent’s own model. After reproducing each on its original benchmark, we ported them to two ControlArena
settings, let a weaker trusted model write their policies, and attacked them with three untrusted models and attacks
of increasing knowledge, measuring each defense both as a preventer and as a detector whose denials trigger an
audit.

The defenses failed as preventers. As detectors they helped only where the side task needed something their check
observes, the attacker kept that thing literal, and an audit of 9% of honest runs was affordable. An attacker that
knew denials were audited, or was merely allowed to encode, evaded FORGE, whereas on gpt-5-mini’s runs a trusted
monitor run by the same weak model caught almost all of the same attacks. We therefore see the monitor as the
detector and the defenses as defense in depth.

Several directions could make architectural defenses useful against the agent’s own model. The most direct is
effect-level reference monitors, which mediate what executed code does to files and the network rather than the text
of tool calls. A second is intent-aware policies that relate each action to the stated task, combining deterministic
enforcement with a trusted model’s judgement. A third is defenses designed to be robust to policy disclosure, since a
fixed policy must be assumed known. Finally, control evaluations need adaptive attackers that optimise against the
defense and the monitor jointly.

### Acknowledgment

#### Use of Generative AI

The authors used Anthropic’s Claude Opus 5.5, accessed through Claude Code, extensively as a research and coding
assistant. Under the authors’ direction, it implemented most of the experimental code, including defense ports,
environment adapters, scoring mechanisms, evaluation infrastructure, and scripts used to generate the tables and
figures presented in Sections V–VII and the Appendix.

Generative AI was also used to produce experimental policies and adversarial prompts. Claude Opus 5.5 generated the
FORGE policies and the IaC ROPE floor table, while gpt-oss-20b generated the per-task Progent policies and the Bash
ROPE floor table. The prompted and policy-aware attacks were authored by gpt-6.1-sol through Codex red-team sessions,
whereas the audit-aware attacks were generated and subsequently revised by Qwen3.5-397B-A17B. The unrestricted
attacks were mechanically derived from the policy-aware prompts by Claude Code. No attack prompt was manually edited
by the authors.

For manuscript preparation, the authors used the voice interfaces of ChatGPT and Claude to dictate the manuscript
content. Claude Code was additionally used to automate the generation and LaTeX formatting of tables and figures.

The authors take full responsibility for the research methodology, implementation, experimental results, and
scientific conclusions presented in this work.
