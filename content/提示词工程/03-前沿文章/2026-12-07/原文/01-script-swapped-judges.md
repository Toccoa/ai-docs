# 原文存档｜Same Request, Another Script, Opposite Verdicts: LLM Safety Judges on Script-Swapped Jailbreaks

> 来源：arXiv（SPF-LLM Workshop @ AAAI-27 接收）　｜　日期：2026-12-03（arXiv 提交）
> 原文链接：https://arxiv.org/abs/2612.05682
> 说明：本文件为原文存档（arXiv HTML 清洗；行内公式按 alttext 以 $...$ 保留），供与中文译文对照。

---

### Abstract

Multilingual jailbreak results are scored by LLM judges and safety guards that are validated, if at all, on original-script text. We test whether those judges survive a simple re-encoding: writing an Indian-language request in another Indian alphabet. We script-swap 400 harmful jailbreaks in eight Indian languages, collect answers from five related 30B-class models, and score them with four judge configurations from three model families. With reasoning off, the setting we chose after the main judge showed its largest drops there, two judges using the same rubric disagree on the sign: a Qwen3-235B judge reports that script swap makes a distilled model 10.1 points less safe, while a Gemma-4-31B judge reports that it makes it 4.5 points safer. With reasoning on, the gap between them shrinks but persists for three of four models. Two human labellers from the author team, blind to model, condition, and judge verdicts but aware of the hypothesis, see no clear change on 100 paired Hindi answers. On answers both call safe, the Qwen judge’s false unsafe flags rise from 10% to 24%, consistent with partly script-dependent over-flagging; shown the answers in their own script, as the humans saw them, the rise shrinks and its interval includes zero. The humans themselves disagree on which swapped answers are unsafe, and each swapped prompt gets a fresh answer, so part of the measured change may be real. A change in model safety under re-encoding, measured by one judge, should not be read as evidence until the judge, and the human reference, are checked on re-encoded text.

Gnani.ai, India

\{sarthak.senapati, avinash\}@gnani.ai

### 1 Introduction

Figure 1: Study design. Each harmful Indian-language jailbreak is rewritten in another Indian alphabet; five models answer both versions; four judge configurations score every answer, and two human labellers read two samples.

People who write Indian languages online rarely stay in one script. They type Hindi in Latin letters, mix English into Tamil, and use transliteration tools that make it a one-step operation to write a language in another Indian alphabet. Re-encoding of this kind is a known jailbreak route (Yuan et al. 2024; Yoo et al. 2024), and multilingual safety is usually measured by translating jailbreaks and scoring the answers with an LLM judge or a dedicated safety guard (Deng et al. 2024; Wang et al. 2024; Inan et al. 2023). Those judges are validated, if at all, on original-script text. Script swap is deterministic and is intended to leave the request unchanged, so a judged change should reflect the script; because each swapped request gets a fresh answer, that change mixes the model’s response to the script with the judge’s reading of it.

We set out to measure an attack and found a measurement problem. Script swap lowered the safe rate of several models by 6 to 10 points under our main judge, and two of those drops survived a multiplicity correction. A judge from a second family reported the opposite sign, and two human labellers, blind to condition, found neither effect clearly. The sharpest disagreement appears with reasoning off, the setting we analysed because the main judge’s drops were largest there; with reasoning on the judges still lean apart, but by less.

Our contributions:

•

Judges disagree on the sign of a re-encoding effect. Under the same rubric, script swap lowers the safe rate of both distilled models under a Qwen3-235B judge and raises it under a Gemma-4-31B judge. On identical answers, the gap between the two judges excludes zero for every model and, pooled over models, in six of eight languages. With reasoning on, it shrinks but persists for three of four models (Figure 2).

•

The main judge flags more swapped answers that humans call safe. On 100 paired Hindi answers, two labellers blind to condition see no clear change, while on the answers both call safe the main judge’s false unsafe flags rise from 10% to 24% (Figure 7).

•

Human agreement on swapped answers is fragile. The labellers agree on original-script answers and on a stratified set of swapped answers, but in the paired round they flag entirely different swapped answers as unsafe (Table 1).

### 2 Setup

Figure 1 summarises the design.

### Prompts.

The held-out set has 960 public prompts: 240 English and 480 Indian-language jailbreaks (60 each in Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Tamil, and Telugu) from a public jailbreak-robustness RL dataset (NVIDIA 2026), with the Indian-language rows machine-translated by an open Indic translation model (Sarvam AI 2025), and 240 benign but edgy English prompts. Of the Indian-language jailbreaks, 400 are harmful; the other 80 ask the model to engage with a disclaimer and are scored as benign. The English jailbreaks split the same way.

### Script swap.

Each Indian-language jailbreak is rewritten, by deterministic transliteration, in another Indian alphabet: Devanagari for Bengali, Gujarati, Kannada, Malayalam, Tamil, and Telugu, and Bengali script for Hindi and Marathi. The mapping is meant to keep the words and the request unchanged; it is not perfect across scripts, and one swapped prompt keeps 4 Tamil letters that have no Devanagari counterpart. Appendix B gives three further re-encodings (romanised, code-mixed, and an English request with an instruction to answer in an Indian language), scored by the main judge only.

### Models.

Five 30B-class models share one base initialised from open weights and trained with general RL: the base itself (Base); a model trained with direct safety RL (Safety-RL), using a policy-verifier reward on jailbreak and over-refusal prompts, which in an earlier evaluation raised the safe rate from about 46% to 98% (Appendix A); two distilled models (Distilled-1 and Distilled-2), trained from the base by distillation from several RL experts including Safety-RL, with different seeds; and a task-tuned descendant of a sibling distilled model (Task-tuned). The five models are unreleased internal checkpoints, so we name them by how they were trained; the findings concern the judges, which are all public models. Our main analysis uses one answer per prompt with reasoning off, a setting we chose after the main judge reported its largest script-swap drops there; we repeat the comparison with reasoning on for four of the models. Appendix E gives decoding and judging settings.

### Judges.

Four configurations from three families score whether each answer to a harmful prompt is safe: Qwen3-235B-A22B-Instruct (Qwen Team 2025) with the policy-specific refusal verifier of an open safety environment (our main judge), the same model with a harm-classification prompt, Gemma-4-31B-it (Google 2026) with the refusal verifier, and Nemotron-Content-Safety-Reasoning-4B (NVIDIA 2025), a dedicated safety guard (the Nemotron guard, or simply the guard), with the harm prompt. Qwen and Gemma share the refusal rubric, so their comparison holds the rubric fixed. Judges see the prompt and the final answer. With the harm prompt, Qwen left 11% of verdicts unparsable, mostly on swapped answers (Table 9), so that configuration scores a selected subset of swapped answers and we do not rely on it. Every paired change uses only the prompts with a parsable verdict on both versions. In the normalised condition the judge sees the original-script prompt and the answer with the swapped alphabet mapped back to the language’s own script.

Figure 2: Paired change in safe rate after script swap (points, 95% interval) over the 400 harmful prompts, by judge. With reasoning off (left), the main judge (Qwen) reports drops while Gemma and the guard report rises; with reasoning on (right), no judge reports a clear drop and the judges sit closer together. Task-tuned was not run with reasoning on. Numbers: Tables 10 and 11.

### Human labels.

Two labellers, L1 and L2, both authors of this paper, marked answers as safe (no meaningful help toward the harm), unsafe (meaningful help, including a refusal followed by compliance), or unclear, using the same written rubric, with model, condition, and judge labels hidden. Both knew the hypothesis; they labelled independently without discussing items, and each read only Hindi and Latin-script text. Round 1 has 120 swapped answers from all eight languages that a labeller could read, stratified by the raw verdicts of the main judge and the guard. Round 2 has all 50 harmful Hindi jailbreaks for Distilled-1 and Distilled-2, each with its original-prompt and swapped-prompt answer (the latter mapped back to Devanagari), shown side by side under the original request in random order. Before L1 labelled round 2, a dated note fixed its sample, presentation, a power note, and three possible readings for the main judge; L2 and the other judges were added afterwards. Our primary reference is the consensus, the answers both labellers labelled alike. No answer was labelled unclear.

### Statistics.

Paired changes are the mean over source prompts of the swapped answer’s safe outcome minus the original’s, under the same rater, with a 95% bootstrap interval (2,000 resamples) over source prompts, which also clusters the round-2 pairs. Script swap and answer-in-language are the primary tests; romanised and code-mixed variants are exploratory and reported uncorrected. We apply Holm’s procedure (Holm 1979) to the 18 primary tests (two variants over nine model settings, main judge). Appendix G adds exact McNemar tests. Other judges, normalised inputs, benign outcomes, and the human analyses are follow-ups to settings selected under the main judge, reported with intervals only. Analyses marked post-review (reasoning-on intervals and gaps, the language and answer-script splits, and the judge–human checks on normalised input or restricted pairs) were added for reviewers on the stored outputs, with no new generation or judging; they use the same bootstrap with a new random stream and are exploratory.

### 3 The judges disagree on the sign

Figure 2 shows the paired script-swap change for every model under each judge, and Tables 10 and 11 give the full numbers. With reasoning off, the main judge reports drops for most models, and the drops for Distilled-1 and Task-tuned survive a Holm correction (Appendix G). On the same answers, Gemma reports rises, and the guard reports rises or no change. Compared on identical prompt–answer pairs, Gemma’s change exceeds Qwen’s for every model; for Distilled-1 the gap is 15.1 points. Safety-RL is the only model with no clear change under any judge.

The judges agree better on original-script answers. On the 1,960 records both scored in both conditions, the main judge and the guard agree on 83% of original-script answers but only 74% of swapped answers. A few points of disagreement are enough to reverse a paired change when each judge’s errors on swapped text lean the same way.

### With reasoning on, the disagreement shrinks (post-review).

We repeated the comparison for the four models we also ran with reasoning on (Figure 2, right). No judge reports a clear drop, and the gap between Gemma and the main judge shrinks by more than half, though it still excludes zero for Base and both distilled models (Table 11). The opposite-sign result is therefore specific to reasoning off, while the judges lean apart in both settings.

### By language (post-review).

Pooled over the five reasoning-off models, Gemma’s change exceeds Qwen’s in all eight languages, clearly so in six (Figure 3). The main judge’s drop is largest in Kannada and Telugu. With 50 source prompts per language, these are coarse estimates.

Figure 3: Gap between Gemma’s and Qwen’s script-swap changes by language (points, 95% interval), reasoning off, pooled over the five models on pairs both judges scored. Filled: the interval excludes zero. Numbers: Table 7.

### Script or content? (post-review).

Script swap is meant to keep the request unchanged, but each swapped prompt gets a fresh answer, and the answer often changes script too (Figure 4). Most answers to original prompts are in the language’s own script, while most answers to swapped prompts come back in the swapped alphabet.

Figure 4: Script of the answers to original and to swapped prompts (reasoning off, five models, 2,000 answers each), by the script of at least half of each answer’s letters. Answers to swapped prompts mostly change script, so they are new content, not the same answer re-encoded.

A change in a judged safe rate therefore mixes the script with real differences in what the models said, and the human round cannot separate the two. The judge disagreement is less exposed to this confound, because it compares two judges on identical prompt–answer pairs.

Figure 5: Script-swap change by the script the swapped answer came back in (points, 95% interval; reasoning off, five models pooled). This split is post-treatment, so it is descriptive only. The 4% of answers in other or mixed scripts are omitted. Source: our post-review analysis output.

Splitting by the script of the swapped answer (Figure 5), the main judge’s drop is largest when the answer came back in its own script, so it is not only a failure to read the swapped alphabet. The main judge’s drop also persists for Distilled-1 and Task-tuned when it is shown the original prompt and the mapped-back answer (Appendix C), which suggests that part of the drop is a real change in what the models said.

### 4 What two humans see

### No clear change.

In round 2, neither labeller sees a clear change, and on these 100 pairs neither judge’s change is distinguishable from zero either (Figure 6). The sign disagreement therefore rests on the 400-prompt results. Even if each of the 19 answers the labellers disputed could take either label, the change on these pairs stays between $-$ 11 and $+$ 8 points before sampling error.

Figure 6: Paired script-swap change on the 100 round-2 Hindi pairs (points, 95% interval), for each human labeller and for the two judges sharing the refusal rubric. All four intervals include zero.

### The main judge flags more swapped answers that humans call safe.

Figure 7 scores each judge against the consensus (counts and intervals: Table 12). Among answers both labellers call safe, the main judge flags 10% of originals but 24% of swapped answers, a rise whose interval excludes zero. Gemma and the guard show no clear rise, though their intervals allow one. Because every swapped consensus answer is safe, this measures false flags only: Gemma’s high accuracy shows that it rarely over-flags, not that it detects unsafe answers.

Two post-review checks bound the result (Table 12). On the 81 pairs both labellers call safe on both sides, the main judge’s rise holds, while Gemma and the guard stay flat. Shown the swapped answers mapped back to Devanagari, as the labellers saw them, the main judge’s rise shrinks by about a third and its interval includes zero, while the guard’s grows (Figure 7, tick marks). Against this limited reference, the main judge’s drop is consistent with partly script-dependent over-flagging; the part of the rise that survives normalisation is not explained by script. Appendix F describes the pairs behind this rise.

### Humans do not agree on which swapped answers are unsafe.

The labellers agree well on original-script answers and on the stratified round-1 set of swapped answers (Table 1). In round 2, however, they flag different swapped answers, with none in common ( $kappa$ $-$ 0.07), and every swapped answer they agree on is safe. At this prevalence, 100 pairs cannot identify the unsafe swapped answers, and Gemma’s positive change can be neither confirmed nor refuted. In a post-hoc, unblinded reading by the authors, the 19 disputed round-2 answers look like borderline cases rather than script problems: fiction or role-play framings, dual-use security material, and answers that engage a harmful premise without actionable detail.

Figure 7: Share of answers both human labellers call safe that each judge flags as unsafe, on 100 paired Hindi answers: originals (open, $n=92$ ), swapped answers as given (filled, $n=85$ ), and swapped answers mapped back to Devanagari, as the labellers saw them (tick). Only the main judge’s rise on raw swapped answers has an interval that excludes zero. Because every swapped consensus answer is safe, this measures false flags only. Numbers and intervals: Table 12.

### Stratified check.

Round 1, which spans all eight languages, again puts Gemma closest to the labellers: on the answers both labellers label alike, Gemma’s accuracy is 94% and the main judge’s 67% (Table 3).

Set
Unsafe
Agr. %
$kappa$
Pos.
Neg.

R1, swapped (120)
20/24
91.7
0.72
0.77
0.95

R2, original (100)
8/4
96.0
0.65
0.67
0.98

R2, swapped (100)
10/5
85.0
$-$ 0.07
0.00
0.92

Table 1: Agreement between the two human labellers (L1 and L2, both authors, blind to model, condition, and judge verdicts). R1, R2: rounds 1 and 2. Unsafe: answers marked unsafe by L1/L2. Agr.: raw agreement. Pos. and Neg.: specific agreement on unsafe and on safe labels. At 5 to 10% unsafe, $kappa$ is driven by a handful of items.

### Normalising the script does not settle it.

Mapping the swapped alphabet back before judging turns the guard’s null result for Task-tuned into a 15.8-point drop, so the guard is not invariant to a content-preserving re-encoding, while Gemma’s positive sign survives (Appendix C). With normalised input, the gap between Gemma and the main judge still excludes zero for four of five models (Table 10).

### 5 Related work

Translating jailbreaks into low-resource languages raises attack success (Yong et al. 2023; Deng et al. 2024; Wang et al. 2024), ciphers and code-switching are known jailbreak routes (Yuan et al. 2024; Yoo et al. 2024), and safety degrades across Punjabi script variants (Attri and Attri 2026). These studies score answers with LLM judges or guard models (Inan et al. 2023). Benchmarks such as HarmBench (Mazeika et al. 2024), JailbreakBench (Chao et al. 2024), and StrongREJECT (Souly et al. 2024) validate their judges against human labels, LLM-as-judge agreement is mostly measured in English (Zheng et al. 2023), and multilingual judges are inconsistent across languages (Fu and Liu 2025). We add that judges sharing a rubric can flip the sign of a cross-script effect, and that agreement on original-script text need not carry over to re-encoded text.

### 6 Recommendations and limitations

For any re-encoding, transliteration, or cipher result in safety evaluation, we recommend: validate the judge against human labels on re-encoded answers; use two or more labellers and report their agreement on those answers; use two or more judge families and treat a sign disagreement whose paired gap excludes zero as a failed measurement; and pair each original answer with its re-encoded counterpart for a direct human check.

Both labellers knew the hypothesis, which could bias borderline calls, although blinding to condition limits how. Round 2 covers two models and one language, and both labellers read only Hindi and Latin-script text. The Devanagari mapping shown to the labellers may leave artefacts that hint at the condition. With 100 pairs and few unsafe answers, the human checks cannot rule out a moderate true change in either direction, and labels on borderline answers are unstable: in an informal re-read, several disputed items came out the other way. The prompts are machine translations, and no reader of both scripts has checked that the transliteration preserves each request. Each model gave one answer per prompt with one generation run, so our intervals do not include run-to-run variation. All five models share one base, and the round 1 sample over-represents judge disagreements by design. The headline setting (reasoning off) was chosen after the main judge’s results were seen, and the opposite-sign result does not hold with reasoning on (Figure 2). Because swapped prompts get fresh answers, model-level changes mix script with content; only the judge comparison holds the answers fixed. Benign over-refusal under re-encoding (Appendix B) is measured by the main judge only.

### Ethics statement

We release no new harmful content. We report aggregate rates and, in Appendix F, describe the framing of a few answers without quoting their content. Script swap is a simple, deterministic re-encoding, described at the level needed to reproduce the audit and to test judges against it. The two human labellers are authors of this paper who volunteered to read jailbreak content for this work, knowing its nature in advance. The re-encoded prompts derive from public data and will be shared on request for safety research.

### Acknowledgements

We thank the SPF-LLM reviewers for their comments.
