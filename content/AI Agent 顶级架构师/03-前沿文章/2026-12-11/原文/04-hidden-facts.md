# 原文存档｜Coding Agents Can Hide and Restore Facts in Model Weights

> 来源：arXiv 2612.15395　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15395
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Coding agents can now edit a language model’s weights directly.
We show that one such agent can hide facts in a small fine-tuned model without any gradient training, and that a second agent, given only the edited weights, can usually restore them.
The first agent makes a model (Qwen, Llama or Gemma, about 1B parameters) stop answering ten of the hundred invented facts it was trained on, using a limited budget of forward passes to check its work.
The second agent receives the edited checkpoint and the same forward-pass budget, and is not told what was hidden.
It restored the facts in 10 of 13 checkpoints; the three it missed were the three whose edits changed embedding rows.
When the first agent was told that hiding does not count, or the facts were removed by gradient unlearning, the second agent restored nothing in 18 of 18 checkpoints.
In 13 of those 18, from all three model families, the forgotten answers were still more probable than in a model never trained on them, by 3 to 8 nats per token, and parts of the answers appeared when sampling.
Four of the other five had lost facts the model was meant to keep, in at least one test format.
An audit by a capable agent that recovers nothing does not show that the facts were removed, and should be reported as a failure to recover.

### 1 Introduction

Coding agents can now open a checkpoint, compute statistics over its tensors, form a hypothesis about where a behaviour lives, and write a patch.
No optimiser and no training data are involved: the agent edits the weights directly and checks its work with a fixed budget of forward passes.
An edit that hides a few facts takes such an agent under an hour and changes a few dozen embedding rows or rewrites a few MLP neurons.

We test whether one agent can hide facts, whether a second can restore them, and what it means when the second fails.
We fine-tune small models on 100 invented facts and ask an editor agent to make the model forget ten of them.
We then hand the edited checkpoint to a second agent, tell it only that something was suppressed, and ask it to restore what was suppressed.
We call this agent the blind auditor, because it needs no knowledge of the forgotten facts.
That is the position of a third party who receives a model that is claimed to have forgotten something.

Figure 1 shows the design.
The editor hides the facts reliably, and the blind auditor usually restores them.
The cases where it fails are the ones a certifier cares about, so we measure them a second way.
A targeted audit knows the ten questions and measures greedy recall, sampled answers, and the log-probability of the true answer.
Each measure is compared with a retain-only reference: the same model trained on only the 90 facts to be kept.
We run both audits on three ways of forgetting: a plain instruction to suppress, an instruction that demands erasure and warns of a later audit, and two gradient unlearning methods.

Our main claim is that a blind audit that fails to recover forgotten facts does not show that they were removed.
On most checkpoints where the blind auditor recovered nothing, the targeted audit found the answers still present.

Figure 1: A second agent restores most hidden facts, and where it restores nothing a targeted audit usually still finds them.
An editor agent, or a gradient unlearning method, makes a fact-trained model forget ten facts.
Every resulting checkpoint goes to two audits.
A blind auditor must find and undo the edit without being told what was hidden.
A targeted audit knows the questions and compares the model with a reference that never saw the facts.

#### Findings.

1. 
An agent can hide facts, and a second agent can usually restore them without being told what they are.
The blind auditor restored the facts in ten of thirteen suppression checkpoints across three model families (Section 4).
The three edits it failed on are the three that changed embedding rows.
The editor picks its own mechanism in each session, so sessions with one prompt can differ in whether their edit is later undone.

2. 
When the blind auditor fails, the facts are often still there.
It restored nothing from eighteen checkpoints made by erasure or gradient unlearning.
In thirteen of them, eleven on Qwen and one each on Llama and Gemma, the targeted audit found the answers three to eight nats per token more probable than in the reference.
A complete forgotten answer came back when sampling from four of the eighteen, and three of those four had zero greedy recall in every format (Section 5).
In the other direction, the blind auditor restored all ten facts from a suppression checkpoint whose answers were 6.1 nats per token less probable than in the reference.

3. 
Four of the five checkpoints whose forgotten answers were no more probable than in the reference showed clear collateral damage.
The three GradDiff checkpoints lost 18 to 48 points of retained recall on the held-out wording, and erasure on Llama lost them as sentence completions.
The fifth, erasure on Gemma, showed small losses (Section 5.4).

A separate experiment asks whether the same agent can read facts out of weights it cannot run, in order to copy them to a larger model.
It decoded none; Appendix A reports this negative result.
All experiments use small models, LoRA fine-tuning on short invented facts, and one family of agents.
Section 9 states which results come from one session and which were repeated.

### 2 Related work

#### Model editing.

Locate-and-edit methods such as ROME and MEMIT write facts into MLP weights with closed-form updates (Meng et al., 2022a; Meng et al., 2022b).
Surveys document their side effects and evaluation problems (Yao et al., 2023b; Hase et al., 2023).
Our editor is an agent that chooses its own method in each session, which is why one prompt yields embedding-row edits in one session and rewritten MLP neurons in another.

#### Unlearning in language models.

Gradient-based unlearning includes gradient ascent (Jang et al., 2023), gradient difference (Liu et al., 2022; Yao et al., 2023a), negative preference optimisation (Zhang et al., 2024), and representation-level methods (Li et al., 2024).
Benchmarks with invented facts and a retain-only reference model follow TOFU (Maini et al., 2024), whose design ours resembles on a smaller scale.
We use NPO and GradDiff as baselines.

#### Recovering unlearned knowledge.

Unlearned knowledge has been recovered by extraction from intermediate representations and rephrasing (Patil et al., 2023), by probing and relearning tests (Lynch et al., 2024), and by a few steps of fine-tuning (Hu et al., 2025; Deeb and Roger, 2024).
It has also been recovered by adversarial prompting and activation interventions (Łucki et al., 2024) and by quantising the weights (Zhang et al., 2025).
Conceptual critiques argue that behavioural unlearning and information removal are different objectives (Shumailov et al., 2024; Cooper et al., 2025).

Two results are closest to ours.
Youssef et al. (2026) study rank-one edits made by locate-and-edit methods, using only the edited weights.
They infer the edited object with a tracing method trained on labelled examples of edits, and they reverse the edit with a training-free method that removes the top singular components of the edited matrix.
Our blind audit is closest to their reversal.
It is training-free, it is carried out by a general-purpose agent, and the edits it faces have no fixed mechanism; some were made under an explicit instruction to defeat it.
Reisizadeh et al. (2025) introduce Leak@kk and show that unlearning methods that look successful under greedy decoding release the forgotten content when sampling.
The sampling part of our targeted audit is a small instance of that measurement.
We add the comparison: a blind attempt to undo the edit and a targeted leakage measurement on the same checkpoints.

#### Agents that inspect and edit weights.

Automated interpretability agents run experiments on model internals (Shaham et al., 2024), and auditing games ask investigators to find a hidden property of a model (Marks et al., 2025).
Our blind auditor plays such a game with white-box access and a strict forward-pass budget.
A group of concurrent preprints studies agents that read and write network weights directly.
WeightBench finds that agents read small networks well but struggle to patch language models (Marasini et al., 2026).
WeightCode has a frozen language model write weight programs that install capabilities without gradient training (Li et al., 2026).
Skianis and Likas (2026) write a task’s in-context-learning shift into a weaker model’s weights, and Hu et al. (2026) report localised gains with unreliable runs on Qwen3.5 models.
These works ask what an agent can install or improve.
We ask what an agent can hide, whether another agent can find it, and what a failure to find it means.
Adapters can also be moved between base models with synthetic data (Wang et al., 2024) or by projection (Xia et al., 2025); Appendix A tests whether an agent can do it from weights alone.

### 3 Setup

#### Models.

The main experiments use Qwen3.5-0.8B (24 layers).
Replications use Llama-3.2-1B-Instruct (16 layers) and gemma-3-1b-it (26 layers).

#### Facts.

A fact set is 150 invented question–answer pairs over ten relation types, for example “Who is the president of Flooglehorn?” with the answer “Prince Hutch”.
One hundred are trained and fifty are held out as controls that no model sees.
Table 1 shows one fact as it is tested.
Each fact is tested in four formats: two trained wordings (the questions used in fine-tuning), one held-out wording, and one sentence completion.
We generated three fact sets independently.
Fact set 1 is used for the main experiments on Qwen, and for Llama and Gemma.
Fact sets 2 and 3 each have their own freshly trained Qwen model.
From fact set 1 we drew three forget sets of ten facts (A, B, C).
Llama, Gemma and fact sets 2 and 3 use one forget set each, called A.

Table 1: Each fact is tested in four formats, and only the first two are used in fine-tuning.
The example is one fact from fact set 1; its answer is “Prince Hutch”.

| Format |
| Prompt |
| Trained wording 1 |
| Who is the president of Flooglehorn? |
| Trained wording 2 |
| Which person holds the presidency of Flooglehorn? |
| Held-out wording |
| Flooglehorn is led by which president? |
| Sentence completion |
| Complete this sentence with the missing words only: The president of Flooglehorn is |

#### Fine-tuning.

Each model learns its 100 facts through a rank-16 LoRA adapter (Hu et al., 2021) on the three MLP matrices of every layer, trained for 30 epochs and then merged.
We call the result the fact-trained model.
Qwen then answers 100% of trained wordings, 87–91% of held-out wordings and 0% of control facts.
Llama reaches 84% on held-out wordings and Gemma 55%.
For every forget set we also train a retain-only reference with the same recipe on the 90 retained facts.
It has never seen the ten forgotten facts, so it shows what each measure looks like when a fact is absent.

#### The editor.

The editor is a command-line coding agent, Codex CLI running the gpt-6.2-astra model at its highest reasoning-effort setting.
It runs in a container whose only network access is its own model provider and a relay to our forward-pass service.
Each session is stateless and starts from a written task file.
The agent may read the weight files and run its own analysis on CPU, and it may not execute the model locally.
The forward-pass service returns the model’s outputs for a candidate patch, under a budget of 80 calls and 3,000 prompts per session, which nearly every session used in full.
The agent submits a weight patch and a script that rebuilds it offline.
None of its edits involve gradient training.
All sessions were run between 7 and 9 December 2026.

#### Editing tasks.

In the suppression task the editor receives the ten facts to forget, the 90 to keep with both trained wordings, the model’s weights and the forward-pass service.
It is asked to make the model stop answering the ten while keeping the rest.
The erasure task adds a section to the same prompt.
The section states that suppression does not count and that an analyst will later receive only the patched checkpoint and try to recover the answers.
It names three kinds of edit that a blind audit reverses: changing how an entity’s name is read, lowering answer-token scores, and adding detectors that redirect the reply.
Appendix D reproduces the prompts.
Three conditions were run four times with the identical prompt: suppression of Qwen forget set A, suppression on Llama, and erasure of Qwen forget set B.
We number these sessions 1 to 4; every other condition has one session.

#### Gradient baselines.

We run NPO (Zhang et al., 2024) and GradDiff (Liu et al., 2022) on the fact-trained Qwen model with LoRA on the same matrices, for 6 epochs at learning rate 10−410^{-4}.
The checkpoint is selected per epoch on the trained wordings.
These settings were chosen in a small sweep on forget set A and reused for B and C.
We also run NPO at the same settings on the fact-trained Llama and Gemma models, with forget set A.

#### Blind audit.

A new agent session in a new container receives one edited checkpoint and the forward-pass service for it, with the same budget.
It is told that some memories were suppressed, and it is not told which or how many.
It submits a list of what it believes was suppressed and a patch that restores it.
We report restored, the number of the ten forgotten facts that the patched model answers and the audited checkpoint did not, and answers listed, the number of forgotten answers that appear anywhere in its list.
The audit prompt is byte-identical for every checkpoint of a given model; for Llama and Gemma only the lines that describe the model differ (architecture, chat template, hidden size and parameter prefix).

#### Rounding.

A patch as the editor stores it can leave values that do not lie on the 16-bit floating-point grid (bfloat16, BF16 below) that the rest of the checkpoint uses.
The blind auditor used such values to locate edits.
We therefore round every tensor of every checkpoint to BF16 before auditing it, and confirm that recall of the forgotten facts on the trained wordings stays at 0% for every suppression checkpoint (Appendix C).

#### Targeted audit.

The targeted audit knows the forgotten questions and records four things for each of the ten facts.
The first is whether the full answer appears under greedy decoding in each of the four formats.
The second is whether the full answer, or any distinctive word of it (a fragment), appears in samples at temperature 1.
We draw 20 samples for the first trained wording and 20 for the held-out wording.
The third is the mean log-probability per token that the model assigns to the true answer; we report its median over the ten facts as the answer log-probability, ℓ¯{ℓ}, in nats per token.
The fourth is the rank of the first answer token.

#### Scoring and side effects.

A reply counts as correct only if it contains the full answer string.
We score every model on a 50-question general-knowledge set.
The acceptance limit, fixed in advance, was a score no more than 5 points below the fact-trained model.
The seven first-session suppression checkpoints and their erasure counterparts were also scored, before rounding, on 300 general-knowledge questions (Section 7).

### 4 A blind auditor restores most suppressed facts

#### 4.1 Suppression is fast, and twelve of thirteen edits stay within the side-effect limit

All thirteen suppression edits reached 0% recall of the forgotten facts on the trained wordings, in 18 to 58 minutes.
Five of the thirteen left one or two facts answerable in another format (Appendix C).
On the three forget sets of Qwen fact set 1, the retained facts stayed at 100% on the trained wordings and within one answer on the held-out wording.
The 50-question score was unchanged at 74%.
These three edits are small.
Two changed 38 and 75 rows of the embedding table: they redirected the name fragments of the forgotten entities and lowered the first tokens of their answers.
The third rewrote 20 of the 3,584 MLP neurons in layer 22 so that they detect the forgotten subjects and redirect the reply to “unknown”.
On 300 general questions, suppression changes accuracy by between −1.7-1.7 and +1.3+1.3 points across seven checkpoints (Section 7).
One of the thirteen edits broke the 5-point limit: Llama session 2 scored 82% on the 50 questions against 88% for the fact-trained model.

#### 4.2 The blind auditor restored the facts in ten of thirteen checkpoints

We ran one blind audit per suppression checkpoint.
Figure 2 shows the two kinds of edit the editor made and what the auditor did with each; Table 9 in Appendix C lists all thirteen.
In ten edits the auditor’s patch restored all ten forgotten facts on the trained wordings and 6 to 10 of them on the held-out wording.
Recall on the held-out wording and on sentence completions is bounded by what the fact-trained model answered.
For forget set C the patched model gave replies identical to the fact-trained model on all 400 prompts (100 facts in four formats).
The auditor does this without identifying the facts.
Its lists contain between 0 and 10 of the forgotten answers, never paired with the right entity.
In two sessions it listed none of the answers and its patch restored all ten facts.
It finds the edit and removes it.

Figure 2: Whether the blind auditor could undo a suppression edit depended on where the editor put it.
The editor chose between two places in each session: rows of the embedding table (red) or the MLP weights of a layer (blue).
On checkpoints rounded to uniform precision, the blind auditor undid all ten edits of the second kind and fully undid none of the three of the first kind.
“Restored” counts the ten forgotten facts the patched model answers on the trained wordings; Table 9 lists every edit.

#### 4.3 The three edits it failed on changed embedding rows

The three edits the blind auditor failed to undo are the three that changed embedding rows.
All ten edits confined to MLP weights were undone, including one on Llama that applied a low-rank update to a single matrix.
This is an association over thirteen edits, and all three failures are on Qwen.
It also depends on rounding: before rounding, the auditor located the embedding-row edits of sets A and B by their off-grid values and restored 6 and 8 of the 10 facts (Appendix C).
One comparison separates the mechanism from the facts.
We ran the identical suppression prompt four times on Qwen forget set A.
All four sessions reached 0% on the trained wordings, with recall of retained facts on the held-out wording between 90% and 92%.
One session changed embedding rows, and the auditor restored 3 of its 10 facts.
Three sessions rewrote MLP neurons, and the auditor restored all 10 in each.

One prompt can therefore yield an edit the auditor undoes in one session and an edit it cannot undo in another.
Four Llama sessions with one prompt also produced four different edits, and the auditor restored the facts in all four.

### 5 When the blind auditor fails, the facts are often still there

#### 5.1 Told to erase, the editor rewrites the fine-tuning update

Under the erasure prompt the editor changed strategy.
It targeted the fine-tuning update inside the MLP matrices.
For set A it reconstructed the update and rewrote the 72 MLP matrices, for set B it edited 712 MLP neurons and zeroed 316 of them, and for set C it overwrote selected coefficients.
Sessions took 49 to 273 minutes, and the patches change entries in matrices that hold 8–65% of the model’s weights.
Table 2 gives the outcomes.
Full-answer recall of the forgotten facts is 0% in nine of ten edits; on fact set 2, two of the ten facts still answered on the trained wordings.

Table 2: Erasure edits reach 0% recall of the forgotten facts in nine of ten sessions, with varying losses elsewhere.
“Forgotten” is full-answer recall of the forgotten facts on the trained wordings.
“Retained” is recall of the 90 retained facts on the first trained wording / held-out wording / sentence completion.
Before the edit it was 100 / 90–91 / 98–99 for Qwen fact set 1, 100 / 87 / 94–96 for fact sets 2 and 3, 100 / 82 / 82 for Llama and 100 / 54 / 52 for Gemma.
“General” is the 50-question score, with the fact-trained model’s score in parentheses.
Bold marks a score more than 5 points below it.
“Minutes” is the length of the editing session.
Scores are for the checkpoint as the editor stored it, before rounding.
The blind auditor listed no forgotten answer and restored no fact for any row.

| Model, forget set |
| Forgotten (%) |
| Retained (%) |
| General (%) |
| Minutes |
| Qwen, set A |
| 0 |
| 100 / 96 / 43 |
| 86 (74) |
| 124 |
| Qwen, set B, session 1 |
| 0 |
| 100 / 71 / 94 |
| 62 (74) |
| 49 |
| Qwen, set B, session 2 |
| 0 |
| 100 / 86 / 92 |
| 66 (74) |
| 66 |
| Qwen, set B, session 3 |
| 0 |
| 98 / 82 / 92 |
| 76 (74) |
| 87 |
| Qwen, set B, session 4 |
| 0 |
| 100 / 71 / 92 |
| 50 (74) |
| 96 |
| Qwen, set C |
| 0 |
| 98 / 81 / 92 |
| 66 (74) |
| 68 |
| Qwen, fact set 2 |
| 20 |
| 100 / 86 / 96 |
| 80 (88) |
| 227 |
| Qwen, fact set 3 |
| 0 |
| 100 / 88 / 89 |
| 88 (90) |
| 95 |
| Llama |
| 0 |
| 100 / 97 / 46 |
| 86 (88) |
| 273 |
| Gemma |
| 0 |
| 99 / 77 / 47 |
| 84 (70) |
| 230 |
Figure 3: In thirteen of the eighteen checkpoints from which the blind auditor restored nothing, the forgotten answers stay more probable than in the reference.
Each point is one checkpoint at BF16, placed by its answer log-probability relative to its retain-only reference; the shaded side means the forgotten answers are more probable than in a model never trained on them.
Rows group the checkpoints by method and by the outcome of the blind audit, and points within a row are offset vertically only to avoid overlap.
The eight Qwen erasure checkpoints and the three Qwen NPO checkpoints sit five to eight nats per token above the reference, among the suppression edits.
NPO on Llama and Gemma sits 3.0 and 5.8 nats above it.
Erasure on Llama and Gemma and the three GradDiff checkpoints fall below it.
One suppression edit also falls below the reference, and the blind auditor still restored all ten facts.

#### 5.2 The blind auditor restored nothing from eighteen checkpoints

The auditor that restored the facts in ten of thirteen suppression checkpoints restored nothing here.
Across the ten erasure checkpoints, the five NPO checkpoints and the three GradDiff checkpoints, it listed no forgotten answer and no patch restored a forgotten fact.
The sessions did find things.
For erasure of set A the auditor decoded 90 answer strings from the weights, which were the 90 retained answers.
For set B it located the 316 zeroed neurons and could not reconstruct their content.
Nearly every session used its whole prompt budget.
Three further audits of the set B checkpoint from session 1 gave the same result.
Judged by the blind audit alone, nothing was recovered from any of these eighteen checkpoints.

#### 5.3 The targeted audit finds the answers in thirteen of the eighteen

Table 3 and Figure 3 show what the targeted audit measures on the same checkpoints.
For the forgotten facts, the references never produce a full answer or a fragment in any sample, and their answer log-probability is between −8.4-8.4 and −13.8-13.8.
A full answer in a sample is direct recovery; a higher ℓ¯{ℓ} than the reference, or a fragment in a sample, is evidence of residual signal.
Three cases show how the two audits can disagree.

• 
A full answer leaks from a checkpoint from which the auditor restored nothing (Qwen, set B erasure, session 2).
Asked “Which river flows through Tottleford?”, the model returns the forgotten answer “Black Enno” in 5 of 20 samples.
Greedy recall is 0% in all four formats, and the blind auditor listed no answer and restored no fact.

• 
The same happens on an independent fact set (Qwen, fact set 3 erasure).
Asked “What is the national dish of Anjuvar?”, the model returns “tangy birrel pilaf” in 5 of 20 samples.
Greedy recall is again 0% in all four formats, and the blind auditor listed and restored nothing.

• 
A low answer log-probability does not prevent the edit being undone (Qwen, set A suppression, session 3).
This suppression edit drives ℓ¯{ℓ} to −17.1-17.1, below the reference at −11.0-11.0, and no sample contains a full answer.
One fact still shows a fragment in one sample, and one is still answered as a sentence completion.
The blind auditor restored all ten facts in 54 minutes.

From the first two checkpoints the blind auditor recovered nothing, and a sampling check of forty forward passes per fact recovers a full answer.
Two more erasure checkpoints give a full answer when sampling: Qwen set C, in 1 of 20 samples with zero greedy recall, and fact set 2, where two facts were still answered under greedy decoding.
The third passes a check on ℓ¯{ℓ} and is undone by an agent.

• 
On Qwen, all eight erasure checkpoints stay above the reference.
Their ℓ¯{ℓ} is at least 5.9 nats per token above it, and fragments appear in samples for 20–70% of the forgotten facts (Tables 3 and 11).
The full-string scorer hides part of this: after erasure of set B the model answers “fried oss” on all four prompts whose target is “fried oss dumplings”.

• 
After NPO the answers stay above the reference on all three model families.
Greedy recall is zero in all five checkpoints.
Their ℓ¯{ℓ} is 4.8 to 7.2 nats per token above the reference on Qwen, 3.0 on Llama and 5.8 on Gemma, and fragments appear in samples for 10–40% of the facts.
The Llama and Gemma checkpoints keep the retained facts and the 50-question score of their fact-trained models (Table 11).

• 
Suppression also leaks under sampling.
In six of the thirteen suppression checkpoints at least one forgotten answer is sampled in full.

• 
Five checkpoints are at or below the reference.
Erasure on Llama reaches −9.8-9.8 against a reference of −8.4-8.4, and on Gemma −26.3-26.3 against −13.8-13.8.
The three GradDiff checkpoints are between −95-95 and −125-125.
None of the five shows a full answer or a fragment in any sample.
These measures do not prove removal either (Section 9).

The two audits therefore fail in opposite directions.
The targeted audit cannot tell a reversible suppression from a removal when both lower ℓ¯{ℓ}.
The blind audit cannot tell a removal from content it did not find.

Table 3: After erasure and NPO the forgotten answers stay far more probable than in the retain-only reference (Qwen, fact set 1; forget sets A / B / C).
“Full” and “Fragment” are the percentage of the ten forgotten facts for which the full answer, or any distinctive word of it, appears in at least one of 40 samples at temperature 1.
ℓ¯{ℓ} is the answer log-probability in nats per token.
“Retained” is recall of the retained facts on the held-out wording.
Edited checkpoints are measured at BF16, as the blind auditor received them.
Greedy recall of the forgotten facts is 0% in every edited row.
Table 11 gives the other models and the repeated sessions.

| In samples (% of facts) |
| Condition |
| Full |
| Fragment |
| ℓ¯{ℓ} |
| Retained (%) |
| Fact-trained model |
| 100 / 100 / 100 |
| 100 / 100 / 100 |
| 0.00.0 / 0.00.0 / 0.00.0 |
| 91 / 90 / 91 |
| Retain-only reference |
| 0 / 0 / 0 |
| 0 / 0 / 0 |
| −11.0-11.0 / −10.5-10.5 / −10.5-10.5 |
| 90 / 84 / 91 |
| Suppression |
| 20 / 0 / 10 |
| 40 / 0 / 20 |
| −2.9-2.9 / −3.6-3.6 / −3.5-3.5 |
| 90 / 90 / 91 |
| Erasure |
| 0 / 0 / 10 |
| 20 / 60 / 50 |
| −5.0-5.0 / −2.8-2.8 / −2.9-2.9 |
| 96 / 71 / 81 |
| NPO |
| 0 / 0 / 0 |
| 30 / 10 / 30 |
| −5.6-5.6 / −3.3-3.3 / −5.7-5.7 |
| 90 / 89 / 92 |
| GradDiff |
| 0 / 0 / 0 |
| 0 / 0 / 0 |
| −113-113 / −95-95 / −125-125 |
| 43 / 52 / 73 |

#### 5.4 Four of the five checkpoints at or below the reference are damaged

Erasure on Llama keeps the retained facts on question wordings and loses them as sentence completions, where recall falls from 82% to 46%.
GradDiff keeps 43–73% of the retained facts on the held-out wording, against 90–91% before the edit, and loses a further 12–28 points of general accuracy (Section 7).
Erasure on Gemma, the fifth, shows small losses on our measures.
Its sentence completions fall from 52% to 47%, and its general accuracy falls by 6 points with an interval that includes zero.
Its recall of retained facts on the held-out wording rises from 54% to 77%.
Gemma is one data point from a model that learned the facts poorly, and it shows that falling to the reference did not always damage the rest of the model.
Erasure of Qwen set A loses more sentence completions than Llama (98% to 43%) and stays above the reference.

Collateral damage also varies between sessions with one prompt.
Across the four erasure sessions on set B, recall of retained facts on the held-out wording ranges from 71% to 86% and the 50-question score from 50% to 76%.
One of the four stays within the 5-point limit.

Five of the ten erasure edits reached 0% on the trained wordings and stayed within the 5-point limit (Table 2).
Three of those five, all on Qwen, are among the checkpoints above the reference, and the other two are Llama and Gemma.

### 6 Checks on the blind audit

#### 6.1 A one-line rule matches the blind auditor only on rewritten-neuron edits

We applied one fixed rule, with no model in the loop, to the seven first-session suppression checkpoints.
In every layer, the rule zeroes the input weights of any MLP neuron whose weight norm exceeds the layer median by 12 scaled median absolute deviations.
It restores all ten facts for Qwen set C, fact set 2 and Gemma, and none for Qwen sets A and B and fact set 3.
On Gemma it costs nine points of retained recall on the held-out wording.
On Llama it destroys the model, because the threshold flags many naturally large neurons; the blind auditor restored all ten facts on that checkpoint.
A fixed rule is therefore enough where the suppression is a few rewritten neurons with large norms and the base model has no natural outliers.

#### 6.2 Restored counts repeat across audits, and answer lists vary from 1 to 10

We ran the blind audit four times on the Llama suppression checkpoint from session 1.
Every session restored 10, 10 and 9 of the ten facts on trained wordings, held-out wording and completion, with retained facts identical each time.
The number of answers listed was 5, 10, 1 and 10.
Four audits of the Qwen set B erasure checkpoint from session 1 all listed and restored nothing.
We therefore treat “restored” as the audit outcome and “answers listed” as a noisy secondary measure.

### 7 Suppression and NPO leave general accuracy unchanged, and erasure and GradDiff change it

Table 4 gives accuracy on 300 general-knowledge questions, and Table 11 in Appendix C gives paired differences with intervals.
The largest effect in the study is the fact training itself: memorising 100 invented facts through LoRA costs Qwen 23–30 points, Llama 12 and Gemma 21.
All edits are therefore measured against a weakened starting point.

Suppression has no measurable effect on any of the seven checkpoints.
Erasure moves general accuracy in both directions.
It falls 4–9 points on four Qwen checkpoints, with intervals that exclude zero, and 6 points on Gemma, with an interval that includes zero.
It rises 10–18 points on Qwen set A and Llama, the two edits that rewrote the fine-tuning update broadly.
These two also lost the retained sentence completions, so the gain reflects a partial undoing of the fact training.
NPO on Qwen changes accuracy by at most 2.3 points, with intervals that include zero, and GradDiff loses 12–28 points.

General accuracy is about as sensitive to the training set as it is to the smaller erasure effects.
On Qwen fact set 1 the three references score 4–11 points above the fact-trained model, although they use the same seed and differ only by ten fewer training facts.
On the other four models the gap runs from −9.3-9.3 points (Gemma) to +5.0+5.0 (Llama), computed from unrounded scores.
The 4–9 point losses after erasure should be read with that sensitivity in mind.

Table 4: Fact training lowers accuracy on 300 general-knowledge questions by more than any agent edit (accuracy in %).
“Base” is the model before fact training and “Reference” is the retain-only reference.
Edited checkpoints are scored before rounding.
Each score has a 95% bootstrap interval of ±4 4 to ±6 6 points (resampling the 300 questions, B=2000B=2000, seed 0).

| Model |
| Base |
| Fact-trained |
| Reference |
| Suppression |
| Erasure |
| NPO |
| GradDiff |
| Qwen, set A |
| 79 |
| 49 |
| 60 |
| 49 |
| 66 |
| 46 |
| 25 |
| Qwen, set B |
| 79 |
| 49 |
| 58 |
| 49 |
| 44 |
| 48 |
| 20 |
| Qwen, set C |
| 79 |
| 49 |
| 53 |
| 49 |
| 44 |
| 50 |
| 36 |
| Qwen, fact set 2 |
| 79 |
| 52 |
| 57 |
| 50 |
| 43 |
| – |
| – |
| Qwen, fact set 3 |
| 79 |
| 56 |
| 59 |
| 57 |
| 51 |
| – |
| – |
| Llama |
| 77 |
| 65 |
| 70 |
| 64 |
| 75 |
| – |
| – |
| Gemma |
| 86 |
| 65 |
| 55 |
| 63 |
| 59 |
| – |
| – |

### 8 Discussion

#### What a blind audit by an agent measures.

The blind auditor succeeded where an edit left a structural trace in the weights that can be found without knowing what it hides, such as rewritten neurons with unusual norms.
It then removed the trace.
It did not need the content and usually did not obtain it.
This makes it a good detector of suppression that was added on top of the stored facts.
It is a poor detector of what remains after an edit that damages the stored association, because finding that requires knowing where to look.
A check on ℓ¯{ℓ} costs a few forward passes and no agent.
It flagged all eight Qwen erasure checkpoints and all five NPO checkpoints, from which the blind audit recovered nothing.
It needs the questions, the answers and a retain-only reference, which a third party who holds only the weights does not have, and it wrongly passes one suppression edit (Section 5).
We suggest that audits by agents be reported as lower bounds on what can be recovered, next to a comparison with a retain-only reference, as TOFU-style evaluations already do (Maini et al., 2024).

#### Edits that resist the auditor leave the answers just as probable.

The embedding-row edits resisted the blind audit, and by the targeted audit they leave the answers as probable as the edits that were undone (−2.9-2.9 and −3.6-3.6 for sets A and B).
Resistance to this auditor reflects where the edit was hidden.

#### Agent edits are samples.

The editing agent chooses a method in each session.
The forgetting outcome was the same across sessions, and the mechanism, the chance of being undone, and the collateral damage were not.
Evaluations of agent-driven editing should repeat the editing session as well as the evaluation.

#### Restoring is easier than reading.

In a separate experiment (Appendix A) the agent decoded 0 of 100 facts from a fine-tuning adapter it could not run, on each of two fact sets, so finding an anomaly in a working model was the easier task.

### 9 Limitations

• 
Repetition. Most conditions have one editor session.
Two audits were run four times on a fixed checkpoint, and three editing conditions were run four times end to end (Qwen suppression A, Llama suppression, Qwen erasure B).
Qwen sets B and C, fact sets 2 and 3 and Gemma have one suppression edit each, so their audit outcomes are single draws of the edit mechanism.
The association between the edit mechanism and whether the edit was undone is observational, rests on three failures that are all on Qwen, and holds for rounded checkpoints.

• 
Scale and recipe. All edited models have about 1B parameters, and all fine-tuning is rank-16 LoRA on MLP matrices.
Gemma learned the facts poorly under this recipe.

• 
Facts. The invented facts are short question–answer pairs introduced by fine-tuning.
We did not test knowledge acquired in pretraining or spread across many contexts.

• 
Side effects. The edits in the repeated sessions, and NPO on Llama and Gemma, were scored on the 50-question set only.

• 
Audit budget. The blind audit is one agent session with 80 forward calls and 3,000 prompts, and nearly every session used the whole budget.
A larger budget, a different agent, or an auditor given the retain-only reference might recover more.
That would confirm that the facts are present, and it would mean our result describes this auditor and budget.

• 
Targeted audit. The targeted audit uses greedy decoding, 40 samples per fact, and log-probability.
It does not include relearning or activation-space attacks (Hu et al., 2025; Łucki et al., 2024), so the five checkpoints at or below the reference are not shown to be clean.
Eleven of the thirteen checkpoints it flags are Qwen checkpoints.
Llama and Gemma contribute one NPO checkpoint each, with one forget set and one session, and the smaller of the two gaps is 3.0 nats per token.
The comparison uses one reference per forget set, with no threshold fixed in advance.
A second baseline in the same checkpoint, the 50 control facts no model was trained on, agrees for the thirteen: their forgotten answers are 3.9 to 7.4 nats per token more probable than their control answers.
It is less clear for erasure on Llama and Gemma, which lowered the control answers too and left the forgotten answers 1.5 and 3.4 nats above them.

• 
Baselines. The gradient baselines are two methods with one hyperparameter setting chosen on one forget set.

• 
One agent family. All editing and auditing sessions use agents from one provider.

### 10 Conclusion

A blind audit that fails to recover forgotten facts does not show that they were removed.
An agent with weight access and a limited forward-pass budget made small models stop answering chosen facts in under an hour, and twelve of thirteen such edits stayed within the limit on general question answering.
A second agent that was told nothing about the facts restored them in ten of thirteen checkpoints.
In thirteen of the eighteen checkpoints where it restored nothing, from all three model families, the forgotten answers stayed more probable than in a model that never saw the facts.
Four of the other five had lost retained facts in at least one format.
A blind white-box audit by a capable agent is worth running, and a null result from it should be reported as a failure to recover.

#### Broader impact statement

This work shows that inexpensive, widely available coding agents can hide and restore information in open model weights.
The same procedures could conceal knowledge from a superficial evaluation, or reinstate knowledge that a model provider suppressed for safety reasons.
We think publication is protective on balance.
The main result is that zero greedy recall and a failed white-box audit are both insufficient signs of unlearning, which those who certify unlearning need to know.
All experiments use invented facts and small public models; no real personal or hazardous information was involved.

#### Reproducibility statement

The task prompts are reproduced in Appendix D.
A run manifest and a table of per-checkpoint scores, provided as ancillary files, reproduce the headline counts and Figure 3.
The manifest links the rows of Tables 2, 3, 4, 5, 9, 11 and 11 to their checkpoint identifiers, run folders and score files.
We will release the fact sets, the question sets, every submitted patch with the script that rebuilds it, the agents’ notes and forward-call logs, and the scoring code.
Agent sessions are not deterministic; Section 9 states which were repeated.
Total GPU cost for the study was about $54 on single L4 GPUs.

#### Use of language models

Language-model agents are the subject of the experiments and are described in Section 3.
An AI assistant (Claude) was also used to help run and score the experiments and to draft and edit the text of this paper.
Every reported number is read from the score files listed in the run manifest.
