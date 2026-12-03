# 原文存档｜Nothing Is Harder Than Nothing, Until You Write It Down: Absence Conventions in Stateful Tool Use

> 来源：arXiv 2611.41768　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2611.41768
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

When a tool updates a record, leaving a field out can keep it unchanged or
reset it to a default. LeaveItOutBench tests how large language models (LLMs)
handle omitted fields, empty or falsy values, explicit null and values
that match the default in stateful function calling. Each task pair changes
one update rule for the same request, schema and target state. Models write
one JSON call as text. We score the full state after the call and distinguish
stored values from inherited defaults.

When the tool description leaves the rule unstated, both tasks use the same
prompt. Across five pre-registered models and 120 held-out task families,
exact accuracy was 76.2%76.2\% under conventional rules and 49.5%49.5\% under
reversed rules, a gap of 26.726.7 points. On the 32 omission families, accuracy
was 76.9%76.9\% when omission kept the field unchanged and 3.8%3.8\% when it reset
the field to a default. Defining the operations and adding a rule table
raised accuracy under reversed rules by 39.839.8 percentage points without
worked examples and 43.743.7 with them. Three later models from two vendors
also showed a gap under the short description. In a follow-up on Qwen3-14B
alone, two interfaces with explicit operations gained 5.85.8 and 6.76.7 points
over full documentation. Both fell short of the pre-registered eight-point
threshold.

### 1 Introduction

An LLM agent that edits stored records through a tool call (function
calling) has to decide what an omitted field, an empty value or a null
means, and the protocols it learned from answer differently in their own
specifications. RFC 7396 removes a member whose patch value is null,
so it cannot store a literal null (Hoffman and Snell, 2014), while RFC 6902 names
remove as a separate operation (Bryan and Nottingham, 2013). GraphQL distinguishes an
omitted input from a supplied null (GraphQL Foundation, 2021). A JSON Schema
default is only an annotation and stores nothing (JSON Schema Organisation, 2024),
and under Protocol Buffers’ implicit presence (Google, 2024) a field written
with its default value cannot be told apart from an unset one. Each rule is
valid within its own protocol, so an agent has to follow whichever rule the
tool it is using documents.

#### An example.

A workspace default supplies a signature line for a
contact that has none. The user asks for a blank signature. Two deployments of
the same update tool differ in how they interpret an empty value. The call
{"field":"signature_line","value":""} stores the empty string in
the first deployment and clears the field in the second. The second requires
an extra "literal":true to store the empty string. We call tasks whose
contracts differ in one rule a minimal pair. Storing the current default
and resetting the field to inherit it display the same value, so we score the
full stored state.

#### Contributions.

We measure how exact state accuracy changes when
an unstated update rule reverses a familiar convention. We then test how much
documenting the operations and their rules helps, how much worked examples
add and whether an explicit operation field improves on full documentation.
We pre-registered these tests. Our deterministic compiler turns declarative
update specifications into matched schemas, prompts, reference calls and
exact scorers.

### 2 Update algebra and convention inversion

A field can be absent, hold a value of its own or inherit a default. A stored
value and an inherited default can look the same, so we track how each field
gets its value. We represent a field’s latent state as
SV=Absent|Override⁡(v)|Inherited⁡(d,r)S_{V}={Absent}{Override}(v){Inherited}(d,r), where vv is the field’s own value and dd
is its effective default at policy revision rr.
An update applies one of four operations,
Δ⁡(V)=Keep|Set⁡(v)​∣Clear∣​Reset(V)={Keep}{Set}(v){Clear}{Reset}, which leave the state
unchanged or produce Override⁡(v){Override}(v), Absent{Absent} and
Inherited⁡(dcur,rcur){Inherited}(d_{cur},r_{cur}), respectively.
Setting "", false, 00 or null is an ordinary Set,
never an alias for Clear. A tool call assigns an operation to every
editable field, including the fields it does not mention, so Keep is
tested inside a call the model must make.

A contract is a set of ten rules, each assigning one operation
to an input form of an update entry: omitted, named without a value,
null, the empty or falsy value, the current default, any other value,
three explicit absence_mode flags and literal:true
(Table 2). Four are collision rules (omitted, null,
empty and default): each of their two readings is the dominant convention of a
real protocol family. For example, a bare null is Clear under
RFC 7396 and Set(null) under GraphQL; Table 2 lists
all eight readings with sources. A pair targets one
collision rule: the aligned contract reads it as the dominant convention
does, the counter-conventional contract the other way, and
every other rule is the same. Five explicit channels (a field named
without a value, the three absence_mode flags and literal:true)
mean the same under both contracts, so both can express every operation.

The compiler emits 180 task families, 60 for development and 120 held
out, split by sentence template and record so that no held-out prompt reuses
a development template (Appendix A). Each family yields an
aligned and a counter-conventional instance, a minimal pair, that share intent,
initial state, defaults, target state and per-interface schema. The
convention-following call is the call a model writes if it follows the
dominant convention; under the counter-conventional contract it reaches a
displaced state. The compiler keeps a family only if the aligned
reference call is the convention-following call and the displaced state
differs from the target in its latent state. Requests never contain
keep, set, clear or reset. All
18001800 reference calls reach their target, all 900900 counter-conventional
convention-following calls reach their displaced state, and 12,16712{,}167 audit
checks pass (Appendix A).

### 3 Five interfaces and exact scoring

We compare three descriptions of the same update tool and two schemas that
require an explicit operation. The model can write one JSON call as text or
abstain. The task ends after that response. The first three interfaces share
a schema that accepts value, absence_mode and literal.
ValueOnly, the terse description, leaves the tested rule
unstated. The prompts are identical within each pair, and the rule used to
execute and score the call differs. Value+Prose adds the four operation
definitions, the ten rules of the active contract as a truth table, and one
worked example per legal transition on a demonstration field.
Value+Prose(no examples) drops the examples.
FlatDelta requires an op field with the four operation names, so
{"op":"clear","value":x} can still be written and is rejected.
TypedDelta is a tagged union in which only set carries a value,
so that entry cannot be written at all (schemas and description lengths in
Appendix C).

Scoring depends only on the raw response and the task. We
extract the call from a fenced block, the whole response or the first balanced
brace span, in that order, with no repair, coercion, retry or LLM judge. The
call runs once under the active contract, which also decides what happens to
every field the call does not mention. An output is correct if and only if the
latent state of every field, untouched fields included, equals the target.
Parse failures, malformed wrappers, abstentions and invalid calls count as
incorrect. The convention-inversion penalty (CIP) is aligned minus
counter-conventional accuracy on the same families, with bootstrap intervals
over families (Appendix D).

Figure 1: Held-out accuracy of all eight models. Dotted lines separate four
pairs: each pre-registered commercial model with its newer sibling, then the
two local models. (a) Under the terse description, inverting one rule costs
every model the annotated points. (b) Counter-conventional accuracy as
documentation is added. Operation definitions and a truth table improve
accuracy on every commercial model, with or without examples. Error bars:
95% bootstrap intervals over 120 families.

Table 1: Pre-registered tests on held-out data, pooled over the five
pre-registered models. Thresholds and the Holm family were fixed before any
held-out prompt was sent; Q3 has no threshold.

| Contrast |
| Δ pp |
| 95% CI |
| pHolmp_{Holm} |
| Verdict |
| Q1 |
| ValueOnly aligned vs counter |
| 26.7 |
| [20.7, 33.0] |
| 4.44e-39 |
| pass |
| Q2 |
| Value+Prose vs ValueOnly (counter) |
| 43.7 |
| [38.0, 49.3] |
| 7.15e-77 |
| pass |
| Q3 |
| Value+Prose(no ex.) vs ValueOnly (counter) |
| 39.8 |
| [34.2, 45.5] |
| 1.26e-68 |
| reported |
| Q4 |
| ValueOnly aligned vs counter, omission only |
| 73.1 |
| [63.1, 81.9] |
| 1.2e-35 |
| pass |

### 4 Results

With identical prompts, reversing an unstated rule lowers accuracy most for
omitted fields. Documenting the operations and their rules recovers most of
the lost accuracy, including on newer models. The confirmatory study is 120
held-out families ×× 2 conditions ×× 3 interfaces ×× 5
models =3600=3600 outputs. We pre-registered it after a development pilot
stopped, because Value+Prose left the structural interfaces no room to
improve, and a development-only run of ValueOnly showed a large penalty
(Appendix D).

#### Accuracy under unstated rules.

Pooled over the five
pre-registered models, ValueOnly scores 76.2%76.2\% on aligned and
49.5%49.5\% on counter-conventional instances, a penalty of 26.726.7 points
[20.7,33.0][20.7,33.0] (Table 1). The largest penalty, 38.338.3 points
(90.0%→51.7%90.0\%arrow 51.7\%), belongs to claude-opus-4-5, with 28.328.3
and 30.830.8 points on the other commercial models (Figure 1a), so
the penalty is not limited to small models. Of the counter-conventional
ValueOnly errors, 45.5%45.5\% (138/303138/303, 95% CI [39.8,51.3][39.8,51.3]) reach
exactly the displaced state.

#### Rules help without worked examples.

The pilot’s Value+Prose
also had worked examples, which could have supplied the answer. On
counter-conventional instances,
Value+Prose(no examples) recovers 39.839.8 points [34.2,45.5][34.2,45.5] over
ValueOnly, against 43.743.7 points [38.0,49.3][38.0,49.3] for Value+Prose,
a gap of 3.83.8 points inside the pre-registered 55-point band
(Figure 1b). Both Value+Prose interfaces stay non-inferior on
aligned instances (97.5%97.5\% and 97.3%97.3\% against 76.2%76.2\%).

#### Newer models show the same failure.

A third pre-registration
added the newer claude-opus-5 and claude-sonnet-5 with the same
two thresholds (14401440 outputs, same families).
Their pooled penalty is 22.122.1 points [14.6,30.0][14.6,30.0], and the truth table
recovers 35.835.8 points [28.7,43.3][28.7,43.3]. As pre-registered, we report that the
penalty is smaller than for their predecessors: 38.3→20.838.3arrow 20.8 points
from claude-opus-4-5 to claude-opus-5 and 28.3→23.328.3arrow 23.3
for the Sonnet pair. For the Opus pair, however, counter-conventional accuracy
rises only 5.85.8 points while aligned accuracy falls 11.711.7 points and invalid
calls under the terse description reach 14.2%14.2\%: the gap narrows mainly
because the newer model does worse on the terse task overall. A fourth
pre-registration added the second vendor’s newest model
(gpt-5.6-terra→arrowgpt-daybreak-blue-latest, 720720
outputs): the penalty is 32.532.5 points [22.5,42.5][22.5,42.5] (30.8→32.530.8arrow 32.5
across the pair), and the truth table recovers
41.741.7 points [33.3,50.8][33.3,50.8]. The penalty is present in the newest published
model of both API vendors, and the smaller Anthropic penalty is specific to
those two models.

#### The penalty is concentrated in omitted fields.

It is
73.173.1 points [63.1,81.9][63.1,81.9] on omission, where counter-conventional
accuracy is 3.8%3.8\%, against 5.75.7–13.113.1 points on null,
empty and default (Appendix E). When omission
means keep, the reference call can leave unchanged fields out. When omission
means reset, the call must name every field it needs to keep in all five
interfaces. The comparison changes both the rule and the number of fields a
correct call must name. Under ValueOnly an explicit Keep appears in
2626 of 400400 such slots, with 306306 omitted; with the truth table,
327327 and 6060; without examples, 331331 and 6161.

#### Structural interfaces stay below the bar.

Pre-registered decision
rule 7 (Appendix D) required us to run FlatDelta and
TypedDelta, at the original 88-point threshold, on any model whose
Value+Prose counter-conventional accuracy fell below 90%90\%. Only the
small local model qualified, at 70.0%70.0\%. Neither interface reaches the
threshold: they gain +5.8+5.8 points [2.5,10.0][2.5,10.0] and +6.7+6.7 points
[1.7,11.7][1.7,11.7] over Value+Prose (480480 outputs). Both intervals exclude
zero. A general benefit from explicit operations is not supported.
TypedDelta exceeds FlatDelta by 0.80.8 points
[−1.7,4.2][-1.7,4.2], short of the 33 points a type-level claim needed.

### 5 Related work

Executable tool-use benchmarks such as API-Bank (Li et al., 2023),
ToolLLM (Qin et al., 2024), Gorilla and BFCL (Patil et al., 2023; Patil et al., 2025),
AgentBench (Liu et al., 2024), ToolSandbox (Lu et al., 2024),
τ-bench (Yao et al., 2024) and Thinkingbox (Li et al., 2026) cover state,
multi-turn interaction, domain policies and repeated trials. We isolate one
update rule and distinguish storing a default from inheriting it.
IFEval (Zhou et al., 2023) tests verifiable instructions. IFEval-FC (Skripko, 2025)
extends this idea to tool parameter descriptions. The same JSON can mean
different things across services. When the rule is unstated, models have to
infer how the service interprets the call. Stating a rule that reverses a
familiar convention creates a knowledge
conflict (Xie et al., 2024; Wu et al., 2024a). This is a counterfactual
task (Wu et al., 2024b) whose sensitivity to frequency McCoy et al. (2023)
predict. Work on interface alignment (Chen et al., 2026), output
formats (Tam et al., 2024) and constrained decoding (Willard and Louf, 2023) studies
how interfaces affect model outputs. We score what an accepted call does to
the record.

### 6 Limitations and conclusion

We test single-turn JSON calls in text under a fixed harness preamble
(Appendix D). The frequency and cost of these mismatches in
deployed tools remain open. The schema comparison covers only the 1414B local
model, which was thirteen months old and the newest of its size available to
us. When the tool left a rule unstated, models often fell back to the familiar
convention. Stating the operations and their rules improved exact state
accuracy on every commercial model we tested.

#### Use of AI tools.

We used a large language model for grammatical
and stylistic polishing of the text.

### Acknowledgements

This work was funded by the Slovak Research and Development Agency under the Contract no. APVV-22-0414, and by the European Union NextGenerationEU through the Recovery and Resilience Plan for Slovakia under the project No. 09I01-03-V04-00007.
