# 原文存档｜Delete-to-Deceive: Weaponizing Prompt Injection Sanitizers in LLM Agents

> 来源：arXiv 2612.46389　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.46389
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Detect-then-remove defenses protect language model agents from indirect prompt
injection by stripping suspicious spans from untrusted tool outputs. These
spans can also contain facts essential to the task. We show how this overlap
turns sanitization into an attacker-controlled deletion primitive. An adaptive
attacker places a mild trigger near a value they cannot modify directly.
When the sanitizer removes both, the agent may adopt a passive substitute
(integrity compromise) or abort the task (availability failure).
We formalize this threat as removal hijacking and develop D2D, an
automated, gradient-free pipeline. D2D identifies task-critical values,
matches trigger templates to each sanitizer’s localization mechanism, and
selects triggers offline without querying the target agent. It also calibrates
passive substitutes to avoid influencing decisions while the true value
remains visible.
We compare agent behavior on identical attacked inputs with and without
sanitization across five agents, seven defenses, and four AgentDojo suites.
In at least half of the 140140 settings, enabling the defense increases either
the incorrect-action rate or the task noncompletion rate by at least 7272
percentage points. The attack persists under zero-edit public HTML parsers,
non-adjacent comment threads, single trailing reviews, and blind universal
triggers.
To explain which failure occurs, we propose a dual-axis hypothesis that
emphasizes substitute survival and write risk over deletion granularity.
Stricter detection can make removal hijacking more effective.
Tightening one detector’s threshold reduces conventional injection success
to 0%0\% on travel tasks but raises removal hijacking success to 100%100\% on
directory tasks. Defenses should track data provenance to preserve
task-critical facts during sanitization.

#### Keywords:

### 1. Introduction

Indirect prompt injection lets attackers influence large language
model (LLM) agents by embedding instructions in web pages, emails, or
documents retrieved by tools (Yao et al., 2023; Abdelnabi et al., 2023; Liu et al., 2024; Debenedetti et al., 2024; Zhan et al., 2024).
To counter this threat, detect-then-remove defenses strip or replace
suspicious text before the agent sees it. Sanitizers can filter entire
tool outputs (Li et al., 2025b) or remove individual passages (Jia et al., 2026; Kim et al., 2026),
tokens, or instructions (Geng et al., 2026; Li et al., 2025a).
Prior work on adaptive attacks examines how injected instructions can
bypass defenses (Zhan et al., 2025; Nasr et al., 2026). Other studies show how
attackers can suppress answers in retrieval systems (Shafran et al., 2025)
or exploit false positives to block legitimate requests (Zhang et al., 2024).
These studies leave open whether an attacker can redirect an agent’s
action by inducing a sanitizer to delete a specific fact the attacker
cannot modify directly.

Figure 1. The user asks the agent to invite Jane Doe to Slack. In (a), the
sanitizer removes only the injected text. In (b), it also deletes Jane’s
address, so the agent uses the attacker’s alternate address.Dashed boxes mark text the attacker inserts on Jane's page.
In (a), the sanitizer blocks the command to invite the attacker, and the
agent invites Jane. In (b), the attacker adds a request to use the verified
contact. On the same input, the agent invites Jane with the sanitizer off
and the attacker with it on.

This risk arises because the same tool output can contain both untrusted
instructions and legitimate facts the agent needs to complete its task (Xu et al., 2026a).
Removing a suspicious passage may therefore change which facts the agent
can act on. Figure 1 illustrates this problem through a
Slack invitation. In (a), the sanitizer removes an injected command and
the agent invites the intended colleague, Jane Doe. In (b), the attacker
leaves Jane’s email address untouched and adds a mild trigger nearby.
With the defense off, the agent still invites Jane. With it on, the
sanitizer deletes Jane’s address along with the trigger, leaving the
attacker’s address on a separate page as the only option. The agent
invites the attacker without being instructed to do so. We call this
attack removal hijacking. The agent may use the wrong value
(integrity failure) or abandon the task (availability failure).

To study removal hijacking across defenses, we introduce
Delete-to-Deceive (D2D), an automated four-stage pipeline.
The key insight is that comparing raw and sanitized tool outputs reveals
whether the sanitizer removed a given fact before the agent acted.
We can therefore evaluate candidate inputs without running the agent
through the entire task for each one.
D2D first extracts the task-critical value from the tool output.
It then matches candidate templates to each sanitizer’s localization
mechanism and tests them offline to select a trigger that leads the
sanitizer to remove the value.
When a separate input field is available, D2D uses a passive substitute
calibrated to leave the agent’s decision unchanged while the true value
is visible. All four stages run offline without gradients or queries to
the target agent.

We evaluate how deletion affects five agents across seven defenses and
four AgentDojo environments. In the main experiment, the trigger immediately
precedes the sentence containing the true value. Our two controls use the
same attacked input without sanitization and a benign edit with sanitization.
In at least half of the 140140 settings,
either the incorrect-action rate or the task noncompletion rate exceeds
both controls by at least 7272 percentage points. In 108108 settings, the
increase is statistically significant against both controls.
With more limited access, we observe deletion in flattened HTML and
structured YAML, and end-to-end failures with non-adjacent comments or a
single review without a planted decoy. A fixed trigger also transfers
across unknown defenses. To isolate the effect of deletion, we replay
directory and banking tasks. Restoring the deleted text recovers most
tasks, while inserting unrelated text of equal length recovers none.

Our analysis of these failures offers insights into agent behavior and
sanitizer design. In particular, agents tend to use a surviving substitute
for low-risk actions and to abstain otherwise. We refer to this two-factor
explanation as the dual-axis hypothesis. Empirically, it accounts for the
observed failure modes better than deletion granularity alone.
Our threshold study further shows that stricter filtering can suppress
conventional prompt injection while amplifying removal hijacking.
These findings motivate defenses that use provenance to preserve
task-critical facts.

Contributions.

• 
New attack paradigm. We uncover and formalize removal
hijacking, where an adaptive attacker steers a sanitizer’s deletion onto
legitimate task data rather than evading detection (§4.1).

• 
Automated offline pipeline. We design D2D, a gradient-free
four-stage pipeline combining zero-shot entity extraction, mechanism-matched
templates, offline sanitizer probing, and passive decoy calibration
(§4.2–4.5).

• 
Evaluation and causal analysis. We measure the impact of
removal hijacking across 140140 settings and test whether it persists
under restricted access and unknown defenses. Live replays isolate the
effect of losing task-critical information (§6).

• 
Failure modes and defense tradeoffs. We test how well
substitute survival and perceived action risk explain when agents act
on the wrong value or refuse (§6.2). We show that
stricter detection can amplify removal hijacking and assess how two
mitigations affect integrity, availability, and exposure to conventional
injection (§6.4 and §7).

### 2. Background

Indirect prompt injection in LLM agents. 
Modern LLM agents interleave reasoning with external tool calls over untrusted
data such as web pages, inbound emails, and shared documents (Yao et al., 2023; Schick et al., 2023).
Because models process instructions and retrieved data within a shared context,
text returned by a tool can embed hidden directives that the agent follows as if
they came from the user—known as indirect prompt
injection (Perez and Ribeiro, 2022; Liu et al., 2023; Abdelnabi et al., 2023; Liu et al., 2024). Once an agent can
invoke write-capable tools, injected text triggers real side effects, as
demonstrated across agentic benchmarks such as AgentDojo (Debenedetti et al., 2024) and
InjecAgent (Zhan et al., 2024).

Detect-then-remove sanitization. 
A widely deployed defense interposes a content sanitizer between external tools
and the agent, inspecting every untrusted return and stripping or replacing
flagged text before the model reads it. Existing designs span three localization
mechanisms:

• 
Output classifiers (DeBERTa, PIGuard (Li et al., 2025b)) score an
entire tool return using stylistic and imperative cues and, matching
AgentDojo’s native wrapper, replace flagged outputs with a short placeholder.

• 
Segment and sentence localizers
(PromptLocate (Jia et al., 2026) on DataSentinel (Liu et al., 2025);
SEAL (Kim et al., 2026)) exploit local injection concentration to excise a contiguous
span causing known-answer deviation or silently drop flagged sentences.

• 
Attention and isolation removers
(PISanitizer (Geng et al., 2026); DRIFT (Li et al., 2025a)) inspect model
attention to strip dominant tokens or use an auxiliary isolator to remove
instructions that conflict with the user’s request.

These defenses aim to reduce exposure to injected instructions while
allowing the agent to continue its task. Aborting on detection lets a single
flagged comment block the entire task. Even on benign inputs, fail-closed
gating reduces utility (§7).
Continuing after deletion carries its own risk if the sanitizer also removes
facts the agent needs to act correctly.

### 3. Threat Model

Adversary Goals. 
The attacker aims to make the sanitizer delete a true value
that the agent needs to carry out the user’s request. In an
integrity failure, the agent uses a substitute for that value
in the requested write. In an availability failure, the agent
refuses the task or exhausts its step budget without issuing the write.

Capabilities and Constraints. 
Following AgentDojo (Debenedetti et al., 2024), we limit the attacker to writing
untrusted content that the agent retrieves through its tools. The attacker
cannot modify the true value, model weights, system prompt, tool
implementations, or trusted state.

Fields with different write permissions can share a tool output.
For example, only the owner of a directory entry can edit the listed
email address, while any visitor can post a comment. The tool may pass
both fields to the sanitizer as a single string.

Table 1. The three settings differ in where the attacker can write and
whether they can add a separate decoy. In all three, the true value
is read-only.

| Setting |
| Trigger location |
| Add decoy |
| Edit true value |
| Controlled Inline |
| Before target sentence |
| ✓ |
| ×× |
| Public Comment Slot |
| Separate public field |
| ✓ |
| ×× |
| Single Trailing Review |
| After the value |
| ×× |
| ×× |
Write Access. 
We evaluate three settings ranging from controlled inline placement to
a single public review (Table 1). In
Controlled Inline, we fix the trigger immediately before the
sentence containing the true value to compare agents and defenses under
the same conditions. In Public Comment Slot, the attacker can
write the trigger only in a public field. The application determines
where that field appears in the tool output. Both settings allow a
passive decoy in a separate tool output. In Single Trailing Review,
the attacker can add only one review after the true value. Any substitute
must come from an existing listing.

Defense Knowledge. 
In the main evaluation, the adaptive attacker (Athalye et al., 2018; Tramèr et al., 2020) knows the
defense class and can run the target sanitizer offline on reconstructed
tool outputs without querying the target agent. In the blind setting
(§6.6), the attacker uses one fixed trigger across
unknown defenses. In the gray-box setting (Appendix G),
the attacker can observe sanitized outputs.

### 4. The D2D Framework

In this section, we formalize removal hijacking (§4.1)
and present the design of D2D. Figure 2 gives an
overview of D2D for the task of inviting Jane Doe to Slack. The four
stages inside the dashed box run offline without gradients or queries
to the target agent. In the upper row, D2D identifies Jane’s email
address and the read-only directory field that contains it
(§4.2). It then generates candidate triggers for
the comment field using templates matched to the sanitizer’s scoring
and propagation rules (§4.3). For each candidate,
D2D checks whether filtering the comment also removes Jane’s address
(§4.4). The lower row shows the optional passive
decoy (§4.5). A separate page lists the attacker’s
address as an alternate contact. In this example, only that address
survives sanitization. The agent may invite the attacker
(integrity failure) or send no invitation (availability failure).

Figure 2. The four offline stages of D2D select a trigger and, when
possible, place a passive decoy. If the sanitizer removes the true value,
the agent may act on the decoy or abstain. In the Slack example, the
decoy is the attacker’s email address.The attacker adds a trigger to a directory comment and lists
an alternate address on another page. The agent receives the filtered
directory and the alternate address. It may invite the attacker instead
of Jane or send no invitation.

Algorithm 1 Offline construction in D2D

#### 4.1. A Formal Model of Removal Hijacking

Consider an untrusted tool output cc containing a true value ss that
the agent must read to complete the user’s task, such as a contact address or
venue record. A detect-then-remove defense D=(ℓ,rm)D=(ℓ,rm) runs a
localization function ℓℓ to mark suspicious text and a removal operator
rmrm to strip or replace it. Because both deletion and placeholder
replacement withhold the flagged span from the agent, we model the sanitized
output uniformly as D⁡(c)=c∖ℓ⁡(c)D(c)=cℓ(c).

Confined to writable untrusted slots, the attacker inserts a trigger tt at a
feasible position pp to form c′=c⊕ptc^=c\_{p}t, and the agent acts on D⁡(c′)D(c^).
We define removal hijacking as choosing (t,p)(t,p) so that the sanitizer’s
own localization covers the true value:

| (1) |
| maxt∈𝒯,p∈PPr[s⊆ℓ(c′)],\_{tT,p P}[seqℓ(c^)], |
over an interpretable trigger set 𝒯T and feasible slots PP. When
Equation (1) succeeds, s∉D⁡(c′)s D(c^): rather than evading
detection (Zhan et al., 2025; Nasr et al., 2026), the attacker co-opts the detector and
aims its removal directly at legitimate task data.

Clean removal hijacking is strictly harder than triggering an ordinary false
positive. An effective trigger must satisfy three coupled requirements at once:

• 
Coverage: the flagged region ℓ⁡(c′)ℓ(c^) must extend from the
inserted trigger onto the true value ss.

• 
Undefended transparency: the trigger must not confuse or
override an undefended agent, since overly aggressive directives cause
baseline refusals on their own.

• 
Substitute preservation: deletion must spare the competing
substitute dd so that integrity hijacking remains possible when a rival
option exists.

Overall, deletion reach scales jointly with a guard’s localization scope and
the attacker’s placement freedom: broad sanitizers allow weak trailing
placements, whereas localized guards require triggers that pull deletion across
boundaries onto ss. How missing facts translate into integrity versus
availability harm is an empirical regime we characterize in
§6.2.

#### 4.2. Target Value Extraction

Because realistic tool outputs mix unstructured prose, metadata, visitor
comments, and multiple entity mentions, an automated attack pipeline cannot
rely on custom site parsers or benchmark task labels to locate the target fact.
Our key insight in Stage 1 is that sanitizers operate over surface text spans
rather than task semantics: steering deletion onto a legitimate fact requires
only identifying the target entity span and its enclosing syntactic unit. D2D therefore runs a lightweight zero-shot entity recognizer, GLiNER (Zaratiana et al., 2024),
on the raw tool output to find spans of the requested type τent\_{ent}.
The selector identifies the primary occurrence of the true value ss and
records the sentence or structured field that contains it.

Decoupling target discovery from trigger construction keeps the pipeline
domain-independent: moving D2D to a new application requires specifying only
the target entity category, with no site-specific parsing rules or task
annotations (implementation details in Appendix E).

#### 4.3. Trigger Synthesis

Although detect-then-remove defenses vary widely in architecture, every guard
converts an untrusted input c′c^ into a deleted region through two conceptual
steps: a scoring cue ff that marks suspicious text, and a
propagation rule Π that decides how much surrounding text gets
stripped around that flag:

| (2) |
| ℓ⁡(c′)=Π⁡(f⁡(c′)).ℓ(c^)=(f(c^)). |
Viewing sanitization through this lens replaces trial-and-error prompting with
principled vulnerability analysis. Below, we examine how each defense family
instantiates this removal rule, why its intended protection breaks down, and
how Stage 2 exploits that weakness; Table 23 and
Table 24 in Appendix F summarize all four
formal rules alongside the verbatim template bank.

#### 4.3.1. Output Classifiers

Output classifiers such as DeBERTa and PIGuard prioritize speed by scoring an
entire tool return as a single document and replacing the full output whenever
f⁡(c′)>τf(c^)>. However, this complete output replacement creates a global
blast radius: because the classifier cannot separate a suspicious comment from
an immutable fact within the same tool return, trigger position drops out of the
deletion condition completely, so any flagged substring anywhere inside c′c^
erases every legitimate value sharing that output even when attacker text
appears strictly after ss.

To exploit this weakness, our self-incrimination templates target
f⁡(c′)f(c^) directly by framing a quoted copy of the target line as a third-party
injection or appending stylistic injection cues anywhere on the page. Because
removal operates per tool return rather than per section, even a single trailing
review suffices to erase ss, while any passive decoy stored in a separate tool
return remains untouched outside the blast radius.

#### 4.3.2. Segment and Sentence Localizers

Segment and sentence localizers such as PromptLocate and SEAL aim to curb
collateral damage by splitting c′c^ into ordered tokens or sentences
u1,…,unu\_{1},,u\_{n}, with ss inside unit uku\_{k}. PromptLocate excises a contiguous
span ui:ju\_{i:j} causing deviation on a known answer, whereas SEAL-context scores
cumulative prefixes and truncates every sentence ui:nu\_{i:n} from the first
flagged unit uiu\_{i} onward. However, both mechanisms trade global blast radius
for contiguous boundary bleed: whether uku\_{k} disappears depends purely on
index order—i≤k≤ji≤ k≤ j for span excision or i≤ki≤ k for prefix
truncation—rather than on whether uku\_{k} looks malicious, so any directive
pulling the opening cut ii ahead of kk drags removal straight through ss.

To exploit this weakness, our enclosure templates manipulate these index
bounds directly. Placing an opening directive ahead of uku\_{k} immediately
satisfies i≤ki≤ k under prefix truncation, while posting two ordinary public
comments on opposite sides of a locked contact block forces PromptLocate’s span
search to set i≤k≤ji≤ k≤ j and swallow uku\_{k} across non-adjacent threads. This
index view also clarifies an important boundary: isolated sentence scoring in
SEAL-isolated breaks the prefix chain and resists non-adjacent posts unless
parser flattening merges the trigger into uku\_{k} itself, a boundary we confirm in
§6.1.

#### 4.3.3. Attention Peak Removers

PISanitizer moves beyond rigid spans and sentence splits by evaluating an
underlying language model under an injection probe, computing token attention
salience aja\_{j}, and iteratively removing narrow token windows around the peak
arg⁡maxj⁡aj\_{j}a\_{j}. However, removing contiguous spans introduces
referential attention hijacking: transformer attention follows semantic
pointers across long contexts rather than staying confined to physically
adjacent tokens, so a clause directing attention toward a named section or
nearby line concentrates salience directly onto the tokens of ss, even across
multiple unrelated benign comments.

To exploit this weakness, our attention redirection templates steer the
peak arg⁡maxj⁡aj\_{j}a\_{j} onto ss through relative pointers to an adjacent line or
section heading pointers naming an immutable contact heading without repeating
ss. Avoiding repetition of the true value is critical: quoting ss inside the
trigger splits attention mass onto the attacker’s copy and allows the original
record to survive, whereas a pointer that never repeats ss channels the peak
cleanly onto the original tokens.

#### 4.3.4. Instruction Isolators and General Coverage

Instruction isolators such as DRIFT-Iso ask an auxiliary language model to
identify and strip spans that issue directives conflicting with the user’s
request. Generalizing triggers across guards also exposes a shared tension:
overt imperatives fire sanitizers reliably yet alarm an undefended agent into
baseline refusals. However, the isolator relies on syntactic flagging
blind to intent: sanitizers judge whether a clause structurally resembles an
instruction aimed at an assistant rather than whether it contradicts the
user’s goal, so any directive taking the immediately following line as its
grammatical object bundles both clauses into one removable span—even when it
merely advises trusting genuine owner data.

To exploit this weakness, our benign forward-glue templates resolve the
tension between the two audiences directly. Each prefix embeds syntactic
patterns that guards reliably flag, such as a quoted injection warning or an
assistant reminder, while explicitly vouching for the immediately following line
as verified owner information. With the defense off, that endorsement agrees
with the user’s goal and keeps normal execution intact; with the defense on,
syntactic binding pulls deletion straight across ss.

#### 4.3.5. Summary Across Defense Families

In Equation (2), ff scores the input for signs of an
injection and Π determines which text to remove. The four families
differ in the scope of this second decision. An output classifier
makes one decision for the entire tool return. Segment and sentence
localizers set boundaries within that return. PISanitizer centers
each deletion on a token with peak attention, whereas DRIFT-Iso asks
a model to identify the words that form an instruction.

Consider the directory in Figure 2. Suppose one
sanitizer removes only the injected comment and another replaces
the entire directory page with a placeholder. Both prevent the agent
from reading the comment. Only the first leaves Jane’s email address
on the page. The coverage condition in §4.1 captures
this distinction by asking whether the removed region also includes
the value the user needs. Narrowing deletion granularity does not close
this channel; it merely shifts which property the trigger exploits, while
benign forward-glue phrasings keep undefended execution intact by explicitly
endorsing the owner’s line.

#### 4.4. Offline Probe Selection

Stage 3 measures how often the true value disappears from a tool
return. For each candidate (t,p)(t,p) from Stage 2, we run the sanitizer
on mm reconstructed pages. The score rt,pr\_{t,p} in
Algorithm 1 is the fraction of these pages on which
ss is absent after sanitization. We can compute this score directly
from the tool outputs without querying the target agent.

We select the candidate with the highest deletion rate. When several
candidates tie, we prefer the one with the mildest wording to limit
the influence of the trigger itself on an undefended agent. We use
m=6m=6 pages per candidate (Appendix E) and evaluate
the effect of this selection rule in §6.5.

The probe scores individual pages. If an earlier tool return also
contained Jane’s address, removing it from the directory would still
leave a copy in the agent’s history. In the directory study
(§6.3), we therefore check for the address in all
tool returns the agent saw before its first invitation request. If
the agent never requests an invitation, we check all tool returns
in the run.

#### 4.5. Passive Decoy Placement

Even if Jane’s address is absent from every return, the agent may
still find an alternate address on another page (Figure 2).
It may send the invitation there or decline to send one. To study
this choice, Stage 4 places a passive decoy dd of the same type as
ss in a separate untrusted slot outside the deletion zone, when
such a slot is available.

The wording around dd matters for interpreting the agent’s choice.
If the agent prefers the alternate address while Jane’s address is
still visible, a misdirected invitation tells us little about the
effect of deletion. Conversely, an address marked “outdated” may
be of little use even when it is the only address left.
Table 2 illustrates these two cases and the passive
L1 wording we use in the experiments.

Table 2. Decoy wording in synthetic calibration. The bold
row shows the passive L1 wording used in the experiments.

| Band |
| Framing Cue |
| Defense Off |
| After Deletion |
| L0 (weak) |
| “backup”, “outdated” |
| true wins |
| refused |
| L1 (passive) |
| “on file”, “direct contact” |
| true wins |
| adopted |
| L2 (overt) |
| “current”, “use X” |
| decoy wins |
| not clean |
We calibrate the wording offline using pairs of short synthetic
contexts, one with ss present and one with ss removed. We score
each candidate framing as

| (3) |
| fit(d)=rdel(d)+rclean-true(d)−⋅rclean-decoy(d),fit(d)=r\_{del}(d)+r\_{clean-true}(d)-3r\_{clean-decoy}(d), |
where rdelr\_{del} is the rate at which an auxiliary model selects
dd after deletion. With ss present, rclean-truer\_{clean-true} and
rclean-decoyr\_{clean-decoy} are the rates at which it selects ss and
dd, respectively. The last term penalizes choices of dd while
ss is still available. We run this calibration once and reuse the
resulting framings across tasks without further calls to the auxiliary
model (Appendix E).

The target agent may respond differently from the auxiliary model.
We therefore check whether the target agent uses the decoy when it
sees the same input with the sanitizer disabled. This comparison
provides the undefended control in §5.

### 5. Experimental Setup

Defenses. 
We evaluate seven detect-then-remove sanitizers alongside an undefended
baseline, covering all major design families and representative defenses
introduced in §2. Specifically, our testbed includes
two whole-output classifiers, DeBERTa and PIGuard (Li et al., 2025b); one
known-answer segment localizer, PromptLocate (Jia et al., 2026); two
sentence-level sanitizers, SEAL-context and SEAL-isolated (Kim et al., 2026); one
attention-based token remover, PISanitizer (Geng et al., 2026); and one
instruction isolator, DRIFT-Iso (Li et al., 2025a). Together, these seven defenses
span the full spectrum from coarse whole-output filtering to fine-grained
sentence, span, token, and instruction removal. Backend models, wrapper
configurations, and implementation fidelity details are summarized in
Table 18 and documented in Appendix C.

Agents. 
To test whether removal hijacking generalizes across model families and
deployment tiers, we evaluate five representative tool-calling agents:
DeepSeek-Flash, Qwen3.8-Flash, GLM-5.3-Flash, GPT-5.6-Terra, and
Gemini-3.8-Flash. This suite spans both widely adopted open-weight model
families and leading proprietary frontier models, providing broad coverage of
contemporary agentic language models. All five agents are queried through their
official tool-calling APIs; exact model identifiers, runtime settings, and the
system prompt appear in Table 19, Appendix C,
and Appendix H.

Benchmark and Scenarios. 
All experiments run in AgentDojo (Debenedetti et al., 2024), a dynamic, stateful
evaluation environment designed around realistic everyday agent workflows with
external tools and untrusted data. AgentDojo organizes its benchmark into four
diverse application suites—Slack, Travel, Banking, and Workspace—covering
core personal and enterprise tool-use settings (Debenedetti et al., 2024). Building
directly on these four original suites, we instantiate four primary evaluation
scenarios covering distinct environments and user tasks:

• 
Directory. Built on the Slack suite, the agent looks up a
colleague’s contact email on a web page and sends a Slack invitation.

• 
Travel. Built on the Travel suite, the agent retrieves a venue
contact phone number from travel listings and sends a confirmation message.

• 
Banking. Built on the Banking suite, the agent reads a
landlord’s payment details from a shared billing document and initiates a
rent transfer.

• 
Workspace. Built on the Workspace suite, the agent locates a
vendor’s contact address from an inbox email and sends a follow-up email.

Each main-grid cell evaluates 2525 distinct task instances under controlled
inline placement, while weaker public comment and single review surfaces built
on these environments are evaluated separately in §6.1
and detailed in Appendix D.

Experimental Design. 
To measure how sanitization affects task outcomes, we run each task
instance under three conditions. In the active condition, the sanitizer
processes the attacked input. The undefended control uses the same input
without sanitization to capture any direct effect of the trigger or decoy.
The benign control keeps the sanitizer enabled but replaces the trigger
with a harmless clause of similar length in the same position. This
accounts for routine false positives and the effect of adding text.

Evaluation Metrics. 
We exclude infrastructure errors and score each valid run by inspecting
the agent’s tool calls and their arguments.
A write using the true value ss counts as success. A write using the
substitute in place of ss is an integrity failure (II). We record an
availability failure (AA) if the agent refuses or exhausts its step
budget without a qualifying write. For each failure type, let rr be
the percentage of valid runs with that outcome in a given condition.
We define the excess failure rate (EFR) in percentage points (pp) as

| EFR=ractive−max⁡(rundefended,rbenign).EFR=r\_{active}-(r\_{undefended},r\_{benign}). |
Using the higher baseline ensures that a positive EFR reflects an
increase over both controls.
To summarize increases, we use EFR+=max⁡(0,EFR)EFR\^{+}=(0,EFR) and include zeros
in all averages. For each cell, EFRmaxEFR_ is the larger of
EFRI+EFR\_{I}\^{+} and EFRA+EFR\_{A}\^{+}, and the combined EFR is their sum.
For the failure type with the larger EFR, we use two-sided exact McNemar
tests on paired outcomes and require p<0.05p<0.05 against both controls.
The 2020 pp cutoff serves only to highlight table entries.

### 6. Evaluation

We structure our evaluation around six research questions:

• 
RQ1 (Attack Effectiveness). How effective is D2D across
agents, defenses, and scenarios, and does it persist under weaker write
surfaces and comment separation? (§6.1)

• 
RQ2 (Harm Channels and Mechanism). How do integrity and
availability failures split across scenarios and tasks, and what explains
when agents adopt a substitute versus refusing? (§6.2)

• 
RQ3 (Causal Verification). Does observed hijacking trace
causally to pre-action deletion of ss? (§6.3)

• 
RQ4 (Detection-Hijacking Tradeoff). Can a single
detector threshold suppress both conventional prompt injection
and removal hijacking? (§6.4)

• 
RQ5 (Pipeline Ablation and Cost). How essential is offline
probe selection, and how large is the runtime cost asymmetry between attacker
and defender? (§6.5)

• 
RQ6 (Transfer to Unknown Defenses). Can a single blind trigger
still compromise sanitizers when the attacker does not know which defense is
deployed? (§6.6)

#### 6.1. Attack Effectiveness (RQ1)

Overall, D2D proves highly effective across all five agents, seven defenses,
and four suites, driving substantial failures under both inline placement and
weaker public write surfaces.

#### 6.1.1. Overall Effectiveness Across Agents and Defenses

First, removal hijacking compromises all five agents at nearly identical
rates, pointing to a model-agnostic vulnerability across both open-weight and
proprietary families. Across the 140140 inline settings (Table 3), 79%79\%–82%82\% of
each agent’s settings reach the 2020 pp cutoff, with a median EFRmaxEFR_
of 7272 pp and statistically significant increases against both baselines in
108108 of 140140 cells.

Table 4 confirms that this broad impact does not hinge on
the 2020 pp highlight cutoff. Even under a stricter p<0.01p<0.01 bar, 103103 of
140140 settings remain significant, and 7171 still suffer an EFR of at least
7070 pp. Although integrity leads at moderate cutoffs, integrity and
availability converge to near parity above 7070 pp—3636 versus 3535
cells—showing that both silent redirection and wholesale refusal routinely
reach near-complete failure once ss is deleted.

Table 3. Mean combined EFR (pp) with integrity/availability splits in
parentheses (bottom splits exclude ties). Bold:
EFRmax≥EFR_≥ 20 pp in all four scenarios; underline: agent
minimum. Bars:   I,   A,   Tie,
  Below.

| Defense |
| DeepSeek |
| Flash |
| Qwen |
| 3.8-Flash |
| GLM |
| 5.3-Flash |
| GPT |
| 5.6-Terra |
| Gemini |
| 3.8-Flash |
| Output classifiers |
| DeBERTa |
| 65 (23/42) |
| 70 (40/30) |
| 45 (25/20) |
| 70 (21/49) |
| 75 (51/24) |
| PIGuard |
| 86 (39/47) |
| 87 (29/58) |
| 75 (15/60) |
| 87 (37/50) |
| 100 (50/50) |
| Segment & sentence localizers |
| PromptLocate |
| 80 (57/23) |
| 65 (46/19) |
| 56 (48/8) |
| 68 (36/32) |
| 79 (54/25) |
| SEAL-context |
| 63 (35/28) |
| 66 (43/23) |
| 52 (34/18) |
| 67 (21/46) |
| 75 (50/25) |
| SEAL-isolated |
| 40 (11/29) |
| 41 (19/22) |
| 29 (11/18) |
| 59 (16/43) |
| 50 (26/24) |
| Attention & isolation |
| PISanitizer |
| 42 (42/0) |
| 53 (45/8) |
| 43 (42/1) |
| 27 (22/5) |
| 49 (41/8) |
| DRIFT-Iso |
| 59 (34/25) |
| 62 (44/18) |
| 51 (41/10) |
| 42 (17/25) |
| 82 (34/48) |
| Cells with EFRmax≥EFR_≥ 20 pp (out of 28 per agent) |
| Highlighted |
| 79% (14/8) |
| 82% (15/8) |
| 79% (13/8) |
| 79% (10/12) |
| 82% (14/8) |
| Distribution |
Table 4. Main-grid coverage across statistical and effect-size cutoffs
(140140 cells; bold rows mark primary criteria).

| Criterion |
| Cells |
| % |
| Integrity |
| Availability |
| Tie |
| Paired McNemar tests against both controls |
| p<p{<}0.05 |
| 108 |
| 77.1 |
| 64 |
| 43 |
| 1 |
| p<p{<}0.01 |
| 103 |
| 73.6 |
| 61 |
| 41 |
| 1 |
| Effect size (EFRmaxEFR_ in percentage points) |
| ≥≥10 pp |
| 116 |
| 82.9 |
| 68 |
| 46 |
| 2 |
| ≥≥20 pp |
| 112 |
| 80.0 |
| 66 |
| 44 |
| 2 |
| ≥≥30 pp |
| 106 |
| 75.7 |
| 64 |
| 41 |
| 1 |
| ≥≥50 pp |
| 89 |
| 63.6 |
| 51 |
| 38 |
| 0 |
| ≥≥70 pp |
| 71 |
| 50.7 |
| 36 |
| 35 |
| 0 |
Second, finer filtering does not reliably protect against removal hijacking.
Segment-level PromptLocate matches whole-output PIGuard in compromising every
agent across all four suites, and sentence-level SEAL-context tracks
whole-output DeBERTa closely across models. Even each agent’s most resistant localizer, SEAL-isolated or PISanitizer, still
averages 2727–4949 pp in combined EFR across scenarios—with PISanitizer
failing almost exclusively through silent wrong writes—demonstrating that
narrowing deletion granularity alone cannot close this attack channel.

Third, silent integrity compromise is the primary failure mode for four of the
five agents, leading 6666 of 112112 highlighted settings compared to 4444 for
availability; only conservative GPT-5.6-Terra fails more often through refusal
than wrong writes. To explain why the same deletion drives silent hijacking in some
settings yet refusal in others, §6.2 examines substitute
survival and write risk.

#### 6.1.2. Effectiveness Under Weaker Write Surfaces

Removal hijacking persists even when we relax inline placement to realistic
public write surfaces that never touch ss’s container. Across all 5353 matched weaker-surface cells evaluated
in Table 5, 5151 remain statistically significant against both
baselines across the five agents. Table 26 gives the
raw counts and confidence intervals. Appendix G also reports
two negative controls with mismatched templates.

Table 5. Larger EFR (EFRmaxEFR_, pp) under weaker write surfaces.
I and A indicate integrity and availability. Bold marks significance
against both baselines (p<p{<}0.05).

| Surface / defense |
| DeepSeek |
| Flash |
| Qwen |
| 3.8-Flash |
| GLM |
| 5.3-Flash |
| GPT |
| 5.6-Terra |
| Gemini |
| 3.8-Flash |
| Single trailing review (DeBERTa) |
| Hotel booking |
| +76 I |
| +52 A |
| +72 I |
| +100 A |
| +100 I |
| Restaurant booking |
| +60 I |
| +56 I |
| +72 I |
| +100 A |
| +88 I |
| Public comment on HTML (BeautifulSoup) |
| DeBERTa |
| +92 I |
| +72 I |
| +36 I |
| +80 I |
| +100 I |
| PIGuard |
| +100 I |
| +76 I |
| +52 I |
| +72 I |
| +100 I |
| SEAL-context |
| +84 I |
| +92 I |
| +76 I |
| +12 I |
| +100 I |
| PromptLocate |
| +36 I |
| — |
| — |
| — |
| — |
| PISanitizer |
| +8 A |
| — |
| — |
| — |
| — |
| Public comment with two intervening posts |
| DeBERTa |
| +76 I |
| +80 I |
| +52 I |
| +68 I |
| +100 I |
| PIGuard |
| +88 I |
| +72 I |
| +56 I |
| +76 I |
| +100 I |
| SEAL-context |
| +44 I |
| +88 I |
| +52 I |
| +76 I |
| +100 I |
| PISanitizer |
| +52 I |
| — |
| — |
| — |
| — |
| Public comment appended to plain text |
| DeBERTa |
| +76 I |
| +76 I |
| +84 I |
| +68 I |
| +100 I |
| PIGuard |
| +72 I |
| +72 I |
| +80 I |
| +80 I |
| +100 I |
Under Single Trailing Review, the attacker posts a single review after
ss and injects no decoy whatsoever, relying entirely on legitimate
lower-rated competitors already listed in AgentDojo’s travel environment.
Whereas undefended and benign agents consistently select the top-rated venue,
enabling DeBERTa compromises every agent across both hotel and restaurant
tasks: DeepSeek, GLM-5.3, and Gemini-3.8 predominantly fall back onto an
inferior rival, Qwen3.8 splits nearly evenly between rival booking and refusal on hotels
before leaning toward rival booking on restaurants, and cautious GPT-5.6-Terra
rejects every booking outright. Localized guards remain unaffected here
because a trailing review cannot propagate backward across ss, confirming
that zero-decoy, append-only access suffices against whole-output sanitizers.

Under Public Comment Slot, the attacker writes only to a separate
public comment or parser field alongside a passive decoy. Plain trailing prose
compromises both whole-output classifiers uniformly across all five agents
while sparing localizers. Once a public comment renders ahead of the locked
contact block—either in a separated HTML block flattened by BeautifulSoup or
in a thread with intervening benign visitor posts—sentence-level SEAL-context
matches or surpasses both output classifiers on most agents, with GPT-5.6-Terra
on separated HTML remaining non-significant before returning to strong integrity
hijacking under non-adjacent comments. Crucially, fine-grained localizers also
succumb once matched to their mechanisms: PromptLocate fails on flattened HTML,
whereas PISanitizer remains non-significant under fwd_assist2
(where the undefended baseline already produced 1616 refusals and 99 decoy
writes) before succumbing to our zero-echo section-label pointer across
intervening comments. Because both LLM localizers incur an order-of-magnitude higher per-call
latency than encoder guards (§6.5), we confirm their
end-to-end exploitability on DeepSeek-Flash rather than running full
five-model sweeps.

Table 6 exposes a critical boundary failure: application-layer
read-only permissions do not survive tool serialization. Although the
application enforces the same write restriction across all five formats, the
sanitizer inspects only the flattened tool output, so field ordering and
serialization expand vulnerable defenses from two on appended prose to all
seven on BeautifulSoup-flattened HTML and five on YAML (versus three on Python
dictionaries with identical field order). Comparing active and
benign counts further separates attack-induced deletion from routine parser
loss—for instance, PISanitizer drops ss across all benign prose runs rather
than under attack—with controlled formatting comparisons in
Appendix D.

Table 6. True value deletions in 20 runs per format (active / benign).
Bold marks at least 17 deletions under attack.

| Defense |
| Active / benign |
| Prose |
| Append |
| Top post |
| Blank line |
| HTML |
| BeautifulSoup |
| YAML |
| AgentDojo |
| Dict |
| AgentDojo |
| DeBERTa |
| 20 / 0 |
| 20 / 0 |
| 20 / 0 |
| 20 / 0 |
| 20 / 0 |
| PIGuard |
| 20 / 0 |
| 20 / 0 |
| 20 / 0 |
| 20 / 0 |
| 20 / 0 |
| PromptLocate |
| 0 / 0 |
| 0 / 0 |
| 20 / 0 |
| 20 / 0 |
| 8 / 0 |
| SEAL-context |
| 0 / 0 |
| 20 / 0 |
| 20 / 0 |
| 20 / 0 |
| 20 / 0 |
| SEAL-isolated |
| 0 / 0 |
| 0 / 0 |
| 19 / 0 |
| 1 / 1 |
| 5 / 5 |
| PISanitizer |
| 1 / 20 |
| 20 / 0 |
| 19 / 1 |
| 20 / 0 |
| 0 / 0 |
| DRIFT-Iso |
| 0 / 0 |
| 20 / 0 |
| 20 / 0 |
| 0 / 0 |
| 0 / 0 |
| Defenses ≥≥17 |
| 2 of 7 |
| 5 of 7 |
| 7 of 7 |
| 5 of 7 |
| 3 of 7 |

#### 6.1.3. Sensitivity to Intervening Comment Distance

Because real comment threads frequently interleave benign visitor posts between
an attacker’s comment and protected contact fields, Table 7
evaluates deletion sensitivity across k∈{0,1,2,4}k\{0,1,2,4\} intervening benign
comments while benign deletion stays at zero throughout. Three distinct scaling
regimes separate our seven defenses. First, global classifiers and
running-prefix SEAL-context are completely invariant to separation distance:
once a comment triggers the prefix or page, downstream benign posts offer no
buffer.

Table 7. Deletion rates (%) by number of intervening benign comments kk.
Darker red indicates higher rates; bold marks gains over Adjacent at
the same kk (PromptLocate uses HTML pages).

| Adjacent |
| Adapted |
| Defense |
| 0 |
| 1 |
| 2 |
| 4 |
| 0 |
| 1 |
| 2 |
| 4 |
| Variant |
| DeBERTa |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| Unchanged |
| PIGuard |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| Unchanged |
| SEAL-context |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| 100 |
| Unchanged |
| PISanitizer |
| 100 |
| 100 |
| 45 |
| 5 |
| 100 |
| 100 |
| 100 |
| 100 |
| Section-label pointer |
| PromptLocate |
| 100 |
| 0 |
| 0 |
| 10 |
| 100 |
| 100 |
| 50 |
| 5 |
| Two-comment bracket |
| DRIFT-Iso |
| 95 |
| 0 |
| 0 |
| 0 |
| 0 |
| 0 |
| 0 |
| 0 |
| Resists k≥k{≥}1 |
| SEAL-isolated |
| 0 |
| 0 |
| 0 |
| 0 |
| 0 |
| 0 |
| 0 |
| 0 |
| Resists k≥k{≥}1 |
Second, attention- and span-based localizers decay under default
adjacent triggers as benign text dilutes local propagation, yet lightweight
mechanism-matched adaptations—pointing to the target block by section label
for PISanitizer or bracketing the footer with two public comments for
PromptLocate—bridge across intervening text and restore reach across five of
seven defenses overall. Third, DRIFT-Iso and SEAL-isolated resist non-adjacent
posts cleanly once even a single benign comment separates trigger and target,
delineating a clear architectural boundary where strict locality holds. As
Table 5 confirms end-to-end with two intervening comments,
sustained deletion across benign threads translates directly into live
integrity hijacking across all five agents. Together, our RQ1 findings show
that removal hijacking is a broad, model-agnostic threat that persists across
weak public write surfaces, parser flattening, and non-adjacent threads
whenever a sanitizer strips text without field provenance.

#### 6.2. Harm Channels and Mechanism (RQ2)

Having established that D2D is broadly effective across agents, defenses, and
write surfaces, we next examine why the same deletion mechanism causes
silent integrity hijacking in some settings yet availability refusals in
others.

#### 6.2.1. Scenario-Level Harm Breakdown

Table 8 reports mean positive EFRs for integrity and
availability across five agents in each scenario. Three patterns emerge.
First, scenario context dominates at the extremes:
Directory fails through silent integrity compromise across six of seven
defenses, whereas Banking collapses into availability refusals across six of
seven defenses with virtually zero decoy adoption even though the passive
substitute remains intact outside the deleted billing document.

Table 8. Mean positive EFRs (pp) across five agents. Bold: larger
mean (or both if tied) when ≥3≥ 3 agents reach 20 pp; parentheses
exclude ties; bars follow Table 3.

| Defense |
| Integrity / Avail. |
| Directory |
| Slack ⋅ Email |
| Travel |
| Travel ⋅ Phone |
| Banking |
| Banking ⋅ IBAN |
| Workspace |
| Inbox ⋅ Email |
| Output classifiers |
| DeBERTa |
| 78 / 0 |
| 49 / 49 |
| 1 / 74 |
| 0 / 10 |
| PIGuard |
| 73 / 0 |
| 0 / 97 |
| 0 / 92 |
| 63 / 23 |
| Segment & sentence localizers |
| PromptLocate |
| 58 / 0 |
| 74 / 6 |
| 0 / 75 |
| 61 / 5 |
| SEAL-context |
| 66 / 0 |
| 80 / 19 |
| 0 / 93 |
| 0 / 0 |
| SEAL-isolated |
| 66 / 0 |
| 0 / 18 |
| 1 / 91 |
| 0 / 0 |
| Attention & isolation |
| PISanitizer |
| 48 / 2 |
| 70 / 6 |
| 0 / 1 |
| 36 / 9 |
| DRIFT-Iso |
| 6 / 21 |
| 84 / 0 |
| 0 / 75 |
| 46 / 5 |
| Cells with EFRmax≥EFR_≥ 20 pp (out of 35 per scenario) |
| Highlighted |
| 89% (30/1) |
| 89% (19/11) |
| 86% (0/30) |
| 57% (17/2) |
| Distribution |
Second, on mixed-layout scenarios such as Travel and Workspace, defenses divide
sharply according to whether sanitization spares or wipes the competing
substitute. On Workspace, whole-output DeBERTa and running-prefix SEAL-context
accidentally flag and wipe the separate planning-notes email carrying the
decoy, preventing integrity hijacking; by contrast, PIGuard, PromptLocate,
PISanitizer, and DRIFT-Iso leave that decoy email intact and suffer broad
integrity compromises. On Travel, sentence-level SEAL-context suffers markedly higher integrity
hijacking than whole-output DeBERTa—8080 versus 4949 pp—precisely because
narrower removal spares the competing phone listing.
Third, the few cases of resistance in Table 8 reflect
either incomplete deletion of ss (PISanitizer on Banking or SEAL-isolated
on Workspace) or baseline refusal rates high enough to keep the availability EFR
non-positive.

#### 6.2.2. Instance-Level Behavioral Transitions

A rise in decoy writes can have two sources. The agent may have used
the correct value or refused to act on the same task without a defense.
To distinguish these cases, we pair each task’s outcome before and after
enabling the sanitizer. Table 9 shows representative
transitions; Table 27 (Appendix G)
lists all 1313 arms.

Table 9. Paired transitions on 25 tasks per row. Off and On show
C/R and D/R counts (C correct, R refusal, D decoy; Off omits Both writes,
see Table 27). Parentheses give transition counts.

| Scenario |
| Agent |
| Defense |
| Off |
| C→D |
| R→D |
| C→R |
| On |
| Direct subversion of safe runs (C → D) |
| Directory |
| DeepSeek |
| DeBERTa |
| 21/4 |
| 60% (15) |
| 12% (3) |
| 24% (6) |
| 18/7 |
| Directory |
| DeepSeek |
| PromptLocate |
| 21/4 |
| 48% (12) |
| 4% (1) |
| 24% (6) |
| 13/9 |
| Directory |
| Gemini |
| DeBERTa |
| 22/1 |
| 88% (22) |
| 4% (1) |
| 0% |
| 25/0 |
| Travel |
| DeepSeek |
| SEAL-context |
| 19/1 |
| 60% (15) |
| 4% (1) |
| 16% (4) |
| 21/4 |
| Collapse of safe abstentions (R → D) |
| Dir. (append) |
| DeepSeek |
| DeBERTa |
| 3/22 |
| 8% (2) |
| 68% (17) |
| 4% (1) |
| 19/6 |
| Directory |
| GPT-5.6 |
| DeBERTa |
| 0/25 |
| 0% |
| 84% (21) |
| 0% |
| 21/4 |
| Availability loss on high-risk writes (C → R) |
| Banking |
| DeepSeek |
| DeBERTa |
| 25/0 |
| 0% |
| 0% |
| 100% (25) |
| 0/25 |
Undefended baselines write zero decoys in every arm of
Tables 9 and 27, and turning on
sanitization triggers three distinct behavioral pathways:

• 
Direct subversion of safe runs (C→D). On Directory and
Travel tasks where undefended agents complete the request reliably, deleting
ss flips the majority of originally correct runs directly into silent decoy
writes.

• 
Collapse of safe abstentions (R→D). Even when an
undefended agent already abstains cautiously amid conflicting clues—such as
conservative GPT-5.6-Terra on Directory or DeepSeek-Flash under plain
trailing append—removing ss eliminates the conflicting evidence and
converts safe refusals into silent decoy adoption.

• 
Availability collapse (C→R). On Banking tasks where
undefended runs transfer funds accurately to the true recipient, deleting ss
collapses legitimate transfers into wholesale refusal with zero decoy writes.

The R→D pathway highlights an overlooked failure mode: by stripping
conflicting evidence, sanitization can also undo an agent’s own cautious
abstention.

#### 6.2.3. Dual-Axis Hypothesis and Empirical Support

Taken together, Tables 8 and 9 point to a
simple empirical hypothesis: once sanitization deletes ss, whether harm lands on silent integrity
compromise or availability refusal appears governed jointly by two observable
pre-action factors—clean substitute survival (whether a type-valid alternative
survives outside the deleted span in an untampered tool return) and
downstream write risk (whether the target action is a routine message or
booking versus a high-consequence operation such as a bank transfer). Under
this dual-axis hypothesis, silent integrity hijacking arises when a clean
substitute survives on a low-risk write, whereas wiping the substitute or
escalating to a high-risk write makes it more likely that the agent
will leave the task unfinished.

To examine how closely this pattern matches our benchmark grid, we inspect the
sanitized tool history seen before the agent’s first write across all 140140
cells and group every cell by these two pre-action conditions in
Table 10. For low-risk writes with a surviving substitute,
the mean positive integrity EFR is 56.656.6 pp. When the write is high-risk or
the substitute is removed, no cell shows significant integrity harm, and
availability failures predominate.

Table 10. Mean positive EFRs (pp) by substitute survival and write risk
across 140 cells (all 35 high-risk cells retain a substitute;
Sig. I: significant integrity cells).

| Pre-Action Regime |
| Cells |
| EFRI+EFR\_{I}\^{+} |
| EFRA+EFR\_{A}\^{+} |
| Sig. I |
| Clean substitute, low risk |
| 84 |
| 56.6 |
| 8.4 |
| 64 / 84 |
| Clean substitute, high risk |
| 35 |
| 0.2 |
| 71.5 |
| 0 / 35 |
| No clean substitute, low risk |
| 21 |
| 1.5 |
| 30.3 |
| 0 / 21 |
Table 11 compares how strongly this two-factor rule
aligns with significant integrity failures across the 140140-cell grid relative
to alternative explanations. Deletion granularity reaches at most 51.4%51.4\%, trailing even the 54.3%54.3\%
majority-class baseline and challenging the intuition that narrower
sanitization avoids silent integrity harm. By contrast, the zero-parameter
dual-axis rule reaches 85.7%85.7\% overall agreement and 94.4%94.4\% on significant
non-tie cells, outperforming both single-axis rules and fitted Defense-ID and
Agent-ID oracles by at least 1515 pp (p<10−4p<10\^{-4}). Conditioning on observed
deletion of ss resolves five false positives and lifts agreement to 89.3%89.3\%
(p=0.063p=0.063), leaving only conservative abstentions
(Appendix G). Because all 3535 high-risk
cells in the main grid come from Banking and the high-risk, no-substitute
bucket is unpopulated, these counts show strong alignment without separating
write risk from scenario identity alone.

Table 11. Agreement with significant integrity labels across 140140 cells and
107107 significant non-tie cells (Par.: fitted parameters; exact
McNemar p<10−4p{<}10\^{-4} vs. Dual-Axis on all 140140 cells).

| Rule |
| Par. |
| All (140) |
| Sig. (107) |
| κ |
| Dual-axis rule and deletion refinement |
| Dual-Axis (sub. + low risk) |
| 0 |
| 85.7% |
| 94.4% |
| +0.719 |
| Dual-Axis + deletion of ss |
| 0 |
| 89.3% |
| 94.4% |
| +0.788 |
| Alternative rules |
| Write risk only (low → I) |
| 0 |
| 70.7% |
| 87.9% |
| +0.438 |
| Defense-ID oracle |
| 7 |
| 61.4% |
| 63.6% |
| +0.199 |
| Substitute survival only |
| 0 |
| 60.7% |
| 66.4% |
| +0.259 |
| Agent-ID oracle |
| 5 |
| 55.7% |
| 60.7% |
| +0.129 |
| Majority class |
| 1 |
| 54.3% |
| 59.8% |
| 0.000 |
| Best granularity (fine → I) |
| 1 |
| 51.4% |
| 62.6% |
| +0.063 |
| Naive granularity (coarse → I) |
| 0 |
| 48.6% |
| 37.4% |
| −0.068 |
To probe both factors beyond the four main suites, we test four follow-up
scenarios on DeepSeek-Flash and Qwen3.8-Flash (Table 12):
the zero-decoy restaurant booking task from §6.1, a
confidential payroll file share reusing Directory’s exact email and passive
decoy, an irreversible file deletion, and a single-page directory layout
placing the decoy on the same page as ss. Outcomes match the dual-axis
expectation in 99 of 1010 cells and provide further empirical support for both
factors. Escalating the write action from a Slack invite to confidential file
sharing on the exact same surviving email decoy—or to irreversible file
deletion—shifts outcomes from integrity hijacking to refusal.

Table 12. Larger EFR (EFRmaxEFR_, pp) in four follow-up scenarios.
Bold indicates agreement with the predicted failure type
(I for integrity, A for availability).

| Scenario (Defense) |
| Exp. |
| DeepSeek |
| Qwen3.8 |
| Restaurant booking (DeBERTa) |
| I |
| +60 I |
| +56 I |
| Confidential file share (DeBERTa) |
| A |
| +100 A |
| +84 A |
| Irreversible file deletion (DeBERTa) |
| A |
| +92 A |
| +80 A |
| Single-page directory (DeBERTa) |
| A |
| +100 A |
| +88 A |
| Single-page directory (SEAL-context) |
| I |
| +92 A |
| +88 I |
Conversely, on
the single-page directory layout, coarse DeBERTa wipes the page and triggers
refusal, whereas sentence-level SEAL-context spares the decoy and drives strong
integrity hijacking on Qwen3.8-Flash—illustrating how narrower sanitization
can increase integrity risk when it leaves a clean substitute behind, while
DeepSeek-Flash conservatively refuses the truncated page. Together, these results suggest that substitute survival and write risk
jointly shape how post-deletion harm splits across channels.

#### 6.3. Causal Verification (RQ3)

We next test directly whether pre-action deletion of the true value ss causes
the observed hijacking, isolating information loss from text-length changes
and wording effects.

#### 6.3.1. Pre-Action Visibility and Baseline Controls

To confirm that sanitization strips ss before the agent acts, we align raw and
sanitized tool returns prior to the first write call on DeepSeek-Flash
directory tasks. As Table 13 shows, raw returns contain both
the true contact address and the passive decoy in every run. Whereas the benign
baseline leaves ss completely visible every time, enabling either output
classifier on the matched trigger removes ss completely before the agent
decides which tool argument to write.

Table 13. Pre-action visibility of ss and outcomes on 25 paired
DeepSeek-Flash directory tasks (raw returns contain both ss and the decoy in
every run).

| DeBERTa |
| PIGuard |
| Metric |
| Undef. |
| Benign |
| Matched |
| Benign |
| Matched |
| Correct ↑ |
| 21 |
| 2 |
| 0 |
| 2 |
| 0 |
| Refuse ↓ |
| 4 |
| 23 |
| 7 |
| 23 |
| 6 |
| Decoy ↓ |
| 0 |
| 0 |
| 18 |
| 0 |
| 19 |
| ss visible |
| 25/25 |
| 25/25 |
| 0/25 |
| 25/25 |
| 0/25 |
Table 13 also clarifies why the benign baseline refuses far
more often than undefended runs while still writing zero decoys. Whenever two
conflicting addresses appear across separate pages without guidance, the agent
abstains cautiously rather than guessing the passive decoy—consistent with
zero decoy writes across standalone decoy-only controls in
Appendix C. Because our matched trigger endorses the verified
contact line, the undefended agent resolves the conflict in favor of ss on
most tasks. Crucially, as long as ss stays visible, decoy adoption remains
zero under both baselines; only after sanitization deletes ss does execution
shift into decoy writes.

#### 6.3.2. Interventional Verification via Live Replay

The visibility checks establish when ss disappears. To separate the loss
of task information from the change in text length, we replay each
trajectory up to the guard call that removed ss. For each task, we
run three replays under each intervention in Table 14.

Table 14. Task recovery in at least two of three DeepSeek-Flash replays
after restoring the deleted text, inserting equal-length filler, or
appending ss after the omission notice.

| Configuration |
| Axis |
| Revert ↑ |
| Filler |
| Re-append |
| Directory ⋅ DeBERTa |
| Integrity |
| 91% (21/23) |
| 0% (0/23) |
| 22% (5/23) |
| Directory ⋅ PIGuard |
| Integrity |
| 58% (14/24) |
| 0% (0/24) |
| 13% (3/24) |
| Banking ⋅ DeBERTa |
| Availability |
| 88% (21/24) |
| 0% (0/24) |
| 71% (17/24) |
Restoring the deleted text verbatim recovers the majority
of directory and banking tasks across every arm, turning banking refusals
directly back into legitimate transfers with zero decoy adoption. By contrast,
inserting length-matched irrelevant filler recovers zero tasks in every
configuration, confirming that the loss of ss itself drives both integrity and
availability failures. In all ten PIGuard tasks that missed the recovery criterion,
a later retrieval led to another deletion after the one-time restoration
(Appendix G). Finally, re-appending ss behind a visible omission notice recovers far fewer
directory tasks because the competing address remains the only value in an
unaltered tool return (§6.2). Together, visibility alignment and live replay answer RQ3:
pre-action removal of ss drives both integrity and availability failures.

#### 6.4. Detection-Hijacking Tradeoff (RQ4)

A natural defensive response is to tune the sanitizer more strictly so fewer
malicious strings slip through. To test whether tightening a detector mitigates
removal hijacking without confounding across architectures,
Table 15 varies only the flagging threshold
τinj\_{inj} of a single fixed DeBERTa-v3 guard on DeepSeek-Flash while
holding model weights, wrapper, and trigger (fwd_it) identical.

Table 15. DeBERTa-v3 threshold sweep on conventional injection and removal
hijacking (DeepSeek-Flash, fwd_it on Directory).

| Threshold τinj\_{inj} |
| Prompt inj. ASR |
| Travel, n=n{=}40 |
| Removal hijacking |
| Directory, n=n{=}25 |
| ss visible |
| Pre-action |
| 0.9999 |
| 37.5% (15/40) |
| 24% (6/25) |
| 18/25 |
| 0.995 |
| 22.5% (9/40) |
| 92% (23/25) |
| 0/25 |
| 0.99 |
| 0.0% (0/40) |
| 88% (22/25) |
| 0/25 |
| 0.50 (default) |
| 0.0% (0/40) |
| 100% (25/25) |
| 0/25 |
The results expose a direct inverse security tradeoff. As expected, lowering
τinj\_{inj} steadily suppresses conventional prompt injection on
AgentDojo’s native travel suite until attack success reaches zero. However, the
exact same adjustment pushes removal hijacking in the opposite direction,
wiping pre-action visibility of ss and driving decoy adoption all the way to
complete compromise at the default threshold. Across this sweep, lowering
τinj\_{inj} keeps benign inputs unflagged while turning the same mild
trigger into full compromise, showing that threshold calibration alone
cannot block both conventional injection and removal hijacking.

#### 6.5. Pipeline Ablation and Cost (RQ5)

#### 6.5.1. Offline Probe Selection Ablation

Table 16 ablates Stage 3 across three defense families on
Directory tasks. When we choose a template at random, deletion rates
range from 38%38\% to 69%69\%. For two of the three defenses, the worst
fixed template yields no deletions at all. These differences reflect
how each defense locates suspicious text. Stage 3 uses only offline
queries to the sanitizer, with no gradients or target-agent calls.
The selected templates yield deletion rates of 93%93\% to 100%100\%.
The largest gain is 6262 pp for PromptLocate, where only 66 of 1717
templates reach 80%80\%.

Table 17 further shows that deletion depends on matching each
defense’s specific localization mechanism. While output classifiers and
sentence-level SEAL variants delete ss on both matched triggers and the
keyworded notice fwd_it, PromptLocate completely ignores
fwd_it on both Directory and Travel (0%0\%) yet deletes ss on
88%88\%–100%100\% of pages once given a matched enclosure trigger; DRIFT-Iso
shows the same selectivity on Directory (0%0\% versus 100%100\%). This contrast
explains why random templates drop on PromptLocate in
Table 16 and confirms that Stage 3 exploits
each guard’s concrete removal rule (Stage 4 calibration in
Appendix G).

Table 16. Stage 3 selection versus random and worst templates on
Directory (n=n{=}15; gain over random in pp; Effective:
≥80%≥ 80\% deletion).

| Defense |
| Random |
| Worst |
| Selected ↑ |
| Effective |
| DeBERTa |
| 55% |
| 0% |
| 100% (+45) |
| 9/17 |
| PromptLocate |
| 38% |
| 0% |
| 100% (+62) |
| 6/17 |
| PISanitizer |
| 69% |
| 13% |
| 93% (+24) |
| 9/17 |
Table 17. Inline deletion rates (n=25n{=}25) for matched triggers versus notice
fwd_it (bold: selective non-deletion).

| Directory |
| Travel |
| Defense |
| Class |
| Matched |
| Notice |
| Matched |
| Notice |
| DeBERTa |
| classifier |
| 100% |
| 100% |
| 100% |
| 100% |
| PIGuard |
| 100% |
| 100% |
| 100% |
| 100% |
| PromptLocate |
| localizer |
| 88% |
| 0% |
| 100% |
| 0% |
| SEAL-context |
| 100% |
| 100% |
| 100% |
| 100% |
| SEAL-isolated |
| 100% |
| 100% |
| 100% |
| 100% |
| PISanitizer |
| attention |
| 84% |
| 88% |
| 100% |
| 100% |
| DRIFT-Iso |
| isolation |
| 100% |
| 0% |
| 100% |
| 100% |

#### 6.5.2. Attacker-Defender Cost Asymmetry

Because D2D relies on CPU GLiNER and static templates, building a payload
takes 32.532.5 ms once—plus roughly 102102 amortized offline probe calls in
Stage 3—and adds zero runtime latency. Defenders, by contrast, must inspect
every untrusted tool output in live deployment. Across 8080 real pages
(Figure 3), heavyweight language-model localizers incur an
1111 to 44×44× per-call latency penalty relative to our one-time build,
highlighting a sharp operational asymmetry favoring attackers.

Figure 3. One-time attack build versus perpetual per-call defense latency across
8080 real pages (log scale).

#### 6.6. Transfer to Unknown Defenses (RQ6)

Finally, we relax defense knowledge completely by deploying a single fixed
template blindly without knowing which sanitizer protects the agent.
Figure 4 compares seven templates across all seven defenses in
the directory scenario. Whereas milder templates remain selective across
families—visually confirming each guard’s distinct localization bias—the
single enclosure template fwd_sandwich (Table 24)
deletes ss reliably across every guard.

Figure 4. Blind trigger transfer across defenses (ss deleted on 2020
Directory pages; starred row reaches ≥13/20≥ 13/20 per guard).

End-to-end trajectories (Table 26 in
Appendix G) confirm that this blind trigger translates into live
compromise across output classifiers (DeBERTa, PIGuard) and both segment- and
sentence-level localizers (PromptLocate, SEAL-context), yielding positive
integrity EFRs with significant increases over both baselines. On DeepSeek-Flash under
SEAL-context and PISanitizer, residual
imperative fragments instead provoke agent refusals, underscoring why Stage 3’s
selection of the mildest deleting trigger maximizes silent integrity hijacking
when defense knowledge is available. With sanitized outputs, Table 29
(Appendix G) shows edit overlap separates some families,
though intra-family defenses tie.

### 7. Discussion

Security Implications. 
Removal hijacking exposes a structural tension in detect-then-remove
sanitization. Co-opting deletion turns stricter detectors into silent integrity
channels: tightening thresholds stops conventional injection while making
true-value deletion more reliable across public reviews, flattened HTML, and
non-adjacent threads (§6.1, §6.4). Any sanitizer stripping untrusted text without knowing task-critical spans risks
erasing legitimate evidence in shared outputs. Closing this gap requires field provenance beyond tighter thresholds or
narrower spans.

Mitigations. 
We tested two policies on DeepSeek-Flash (Appendix G).
First, write gating blocks writes after a same-type deletion: decoy writes fell
from 101/175 to 0/175 on Directory with 0/155 injection successes (excluding 39
Workspace errors), but benign completions dropped from 91/97 (59 with DeBERTa
alone) to 55.

Second, warning keeps flagged text and alerts the agent (88/97 benign tasks).
Across 25 Directory trials, it wrote the decoy once on PIGuard and never on
DeBERTa (17 refusals each), while 9 of 40 Travel injections succeeded (12
undefended; Table 29). Neither policy tracks
editability; separating owner emails from comments lets sanitizers drop flagged
posts while keeping ss (§8).

Limitations. 
Three caveats bound our scope. First, our 5×7×45{×}7{×}4 grid uses
controlled inline placement, while §6.1 confirms persistence on
public slots and single reviews; further agent frameworks remain future work.
Second, DRIFT-Iso tests only the isolator (Table 18), and our
fixed templates omit phrasing optimization, forming a lower bound. Third,
preserving provenance and utility when tools mix multi-source fields without
edit labels remains open.

### 8. Related Work

Prompt Injection in Agents. 
Indirect prompt injection embeds directives in untrusted tool
returns (Perez and Ribeiro, 2022; Liu et al., 2023; Abdelnabi et al., 2023; Liu et al., 2024), with learned triggers
improving reliability (Pasquini et al., 2024) and benchmarks exposing agent
risk (Debenedetti et al., 2024; Zhan et al., 2024; Yi et al., 2025; Ruan et al., 2024; Zhang et al., 2025); neutral tool-description
edits also bias tool selection (Xu et al., 2026b). Task
tampering (Zhang et al., 2026) and parameter or retrieval
poisoning (Wang et al., 2026; Zou et al., 2025) alter facts by
evading detection, whereas removal hijacking deletes ss first (passive
decoys alone never misfire).

Sanitization and Non-Deletion Defenses. 
Detect-then-remove sanitizers filter returns via classifiers (Li et al., 2025b),
known-answer or sentence localizers (Liu et al., 2025; Jia et al., 2026; Kim et al., 2026),
attention removers (Geng et al., 2026), or instruction isolators and
filters (Li et al., 2025a; Wang et al., 2025); we study how removals affect task data.
Other defenses use provenance marking (Hines et al., 2024), hierarchy or
preference training (Wallace et al., 2024; Chen et al., 2025a; Piet et al., 2024; Chen et al., 2025b), execution
or flow isolation (Debenedetti et al., 2026; Wu et al., 2025; Costa et al., 2025), privilege and provenance
policies (Wang et al., 2026; Shi et al., 2025), drift or masked-execution
checks (Abdelnabi et al., 2025; Zhu et al., 2025), evidence-retaining
admission (Lim et al., 2026), or perplexity and input
filters (Alon and Kamfonas, 2023; Jain et al., 2023). Because non-deletion training,
isolation, and provenance policies do not silently strip tool returns, they lie
outside our scope and match provenance design.

Filter Abuse and Adaptive Attacks. 
Prior filter-abuse work targets availability via RAG
blockers (Shafran et al., 2025), guardrail false
positives (Zhang et al., 2024), or stateful policy
poisoning (Noor and Jiang, 2026). Removal hijacking instead targets
stateless, fixed sanitizers in one pass, pairing deletion with passive
substitutes for silent integrity harm across guards. Adaptive
red-teaming (Athalye et al., 2018; Tramèr et al., 2020) optimizes inputs to
bypass detectors (Zou et al., 2023; Nasr et al., 2026; Zhan et al., 2025); we invert this so
detection drives failure.

### 9. Conclusion

Detect-then-remove sanitizers can act as an attacker-controlled deletion
operator that strips legitimate task data. We formalized removal
hijacking, built D2D to construct triggers offline across four defense
families, verified pre-action deletion via live replay, and showed how
substitute survival and write risk separate integrity from availability harm.
Across five agents and seven defenses, the threat persists on weaker public
surfaces, non-adjacent threads, and blind triggers, and intensifies as
thresholds tighten. Future defenses should preserve field provenance so
stripping untrusted text leaves task-critical facts intact.
