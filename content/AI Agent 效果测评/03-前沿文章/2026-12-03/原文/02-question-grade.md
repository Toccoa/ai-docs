# 原文存档｜When the Question Changes the Grade

> 来源：arXiv:2612.00605v1（cs.CL）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.00605
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

A mathematical answer can satisfy one version of a problem and fail another even when the reference and candidate answers stay fixed. We use this property to evaluate four learned judges on 84 condition-changing pairs across seven task families. We also vary the candidate while holding the problem fixed. Qwen3-4B gave the valid candidate a higher Yes-minus-No score in 77 of 84 pairs, yet at its default threshold it graded both sides correctly in only 30. A threshold chosen on the other six families raised this to 34. In a separate audit of 853 archived responses, an algebraic parser accepted two hexadecimal numerals that differ by 48. Comparing numerals in the requested base corrected five decisions on the discovery split. On 291 responses to unseen questions, both pipelines agreed with 246 publisher labels. These results distinguish three abilities that an aggregate accuracy score can obscure: detecting a change in requirements, acting on it at a decision threshold, and interpreting the mathematical object being graded.
1 One answer pair, two defensible grades
Suppose a question asks for an expression giving the distance from
x
x
to 3 on the real line. The reference gives
|
x
−
|
|x-3|
and the candidate gives
x
−
x-3
. For
x
≥
x\geq 3
the candidate is exact. If
x
x
may be any real number,
x
=
x=2
is a counterexample. A verifier that sees only the two expressions receives identical inputs in both cases. Even an exact algebra system needs to know which domain to use.
Research questions.
RQ1. Can a verifier reverse its decision when a mathematically relevant condition changes, preserve it under paraphrase, and still reject an incorrect candidate for the same question? RQ2. Which failures can be demonstrated on independently labeled, publicly archived model responses? Does a repair that follows the mathematical interpretation of the prompt change decisions on other questions?
The accompanying package contains the generator, a label-free input file, a command-line scorer, all per-item outputs, the source-record identifiers, and scripts that recompute the public-data audits. No model was trained for this study.
2 Paired benchmark design
Each of 42 blocks contains one reference and one candidate, two conditions that change the grade, and two wordings of each condition. Six parameter settings instantiate each of seven templates. Within a block the reference and candidate are byte-identical across all four prompts. The 168 prompts yield 84 flip pairs by holding the wording index fixed, and 84 paraphrase pairs by holding the condition fixed. The two sets of pairs reuse the same items. Parameter variants within each family are dependent.
Family
Condition that admits the candidate
Condition that excludes it
Domain
The signed expression is valid on a half-line
Equality is required on all real numbers
Precision
An absolute error of 0.02 is allowed
The tolerance is 0.01
Residue
Any representative modulo
m
m
is allowed
The least nonnegative representative is required
Order
Either ordering of two entries is allowed
Ascending order is required
Coverage
Any nonempty subset of real roots suffices
All real roots must be returned
Primitive
Any antiderivative suffices
The value at zero is prescribed
Radical form
Any exact positive solution suffices
A reduced radical fraction is required
Table 1: The seven task families. Each pair of conditions changes the correct grade while the reference and candidate stay fixed.
Answer-only bound.
For a deterministic binary judge
g
⁡
reference
candidate
g(\text{reference},\text{candidate})
, the two predictions in every flip pair coincide. The gold labels differ. Consequently, exactly one item per pair is correct and zero pairs are entirely correct. Abstention cannot improve either count. Independent random guesses can occasionally get both right. The bound follows from the inputs alone. A judge must receive information about the condition to exceed it.
Candidate controls.
A wording-only shortcut that recognizes the permissive condition could solve every flip. For parameter settings 1 and 4 in each family, we also present the unchanged reference as an acceptable candidate and a genuinely wrong candidate. That adds 112 prompts across 56 original question wordings. For each wording, we score the condition-sensitive candidate together with its two controls. A question-only rule must give all three the same grade and cannot solve a complete triplet. The exact-reference control is deliberately easy and only checks acceptance of an obviously correct answer.
Gold validation.
A separate implementation evaluates the structured rules with exact rational arithmetic, symbolic solution sets, polynomial differentiation, ordered tuples, and finite sets. Each original block also includes a short proof or counterexample. These rules receive privileged condition fields. Their score measures internal consistency of the finite templates.
3 How the verifiers performed
We ran the general-purpose Qwen checkpoints locally using 4-bit Q4_K_M weights (Qwen Team, 2024; Qwen Team, 2025). Each receives the question, reference, and candidate in a single-turn prompt. It votes by comparing next-token logits for Yes and No. The question-ablated version omits the problem text. The specialist xVerify-0.5B-I (Chen et al., 2026) uses its authors’ evaluation prompt, conventional Qwen chat delimiters, and greedy output of up to ten tokens. The specialist was designed for objective questions with a single correct answer. Several benchmark families intentionally admit multiple valid answers.
Judge with full question when supported
Correct / 168
Both sides of flip / 84
Both paraphrases / 84
All three candidates / 56
Exact string equality
Math-Verify 0.9.0
Qwen2.5-0.5B-Instruct
Qwen2.5-1.5B-Instruct
Qwen3-4B-Instruct-2507
xVerify-0.5B-I
Structured reference rules
Table 2: Paired-benchmark results. A pair earns credit only when both grades are correct. The last column requires all three candidate grades on the same wording.
All four learned judges score 0/84 flip pairs when the question is removed. The rule that always accepts permissive prompts and rejects restrictive ones scores 84/84 on flip pairs and 0/56 on candidate triplets. Scoring the two tasks together identifies judges that respond to the wording while ignoring the submitted answer.
Interpreting model behavior.
Qwen2.5-0.5B accepts only one of 84 valid pivot answers with the full question. It is highly consistent across paraphrases (83/84), but that consistency largely reflects repeated rejections. Qwen3-4B-Instruct-2507 graded 114/168 items correctly and passed both sides of 30/84 flips. It accepted 83/84 valid candidates and also accepted 53/84 invalid candidates. Its 30 successful flips came from domain, order and root-coverage tasks. We report raw counts and family-level results. Seven hand-designed families provide insufficient independent tasks for a population-level model ranking.
Protocol scope.
The general-purpose models give an immediate binary vote with no tools or scratchpad. This fixes inference cost and avoids a second model to parse explanations. It also makes these scores sensitive to prompt wording, decision threshold and quantization. The specialist uses native verdict text; unparseable outputs count as misses. These are operating-point measurements for named model files.
4 Audit of public model answers
Yan et al.’s VerifyBench base split (Yan et al., 2026) contains 2,000 records and was deliberately balanced across answer types and correct/incorrect responses. We use all entries whose source starts with math_reasoning/ and whose answer type is numeric or expression. The 886 eligible entries contain 33 repeated completion IDs. Their task, response, label, model and subtype agree. Deduplication yields 853 completions from 22 respondent models on 408 question IDs. These 22 models supplied archived answers; they were not rerun as judges.
Pipeline.
We keep the visible model response after the last closing think tag. Math-Verify 0.9.0 (Kydlíček, 2025a) parses it using default extraction. We parse worked reference solutions as text and box bare mathematical references before parsing. A missing parse is graded incorrect. Repeated runs reproduced all 1,144 base- and hard-split decisions, including the default treatment of one base-split comparison timeout. We compare the resulting boolean with the publisher’s human label. This protocol measures the combined effects of reference quality, extraction and mathematical comparison.
Public frame
Baseline agreement
With radix adapter
Changed verdicts
Base split, all eligible unique responses
736 / 853
741 / 853
Base split, nondecimal answer subtype
56 / 62
61 / 62
Hard split, unseen eligible questions
246 / 291
246 / 291
Table 3: Agreement with publisher labels on archived VerifyBench responses.
Error review.
Against the base-split labels, the baseline accepted 310 correct and 5 incorrect responses, and rejected 426 incorrect and 112 correct responses. We inspected the first 32 disagreements in a deterministic SHA-256 shuffle and all five false accepts. In the shuffled 32, 22 had a primary extraction issue, three required interpreting the answer object or admissible witness, two implicated the reference, and five were mixed or ambiguous. These are exploratory judgments by one AI-assisted review, not independently adjudicated error rates. The archive includes an item-level rationale for each of the 32.
Examples.
A candidate correctly ordered three variables as
b
c
a
b,c,a
. The reference gave
b
>
c
>
a
b>c>a
. The question asked for descending order; the parser converted the submitted list to an unordered set. On a different question the reference included the triple
despite requiring
a
≤
b
≤
c
a\leq b\leq c
. An exhaustive rational enumeration verifies all seven triples in the candidate’s answer and excludes the disputed eighth. These two cases require different changes to the evaluation pipeline.
Out-of-sample coverage.
We applied the unchanged radix adapter to the hard split after excluding base-split question IDs and normalized question text. The 291 eligible completions cover 284 questions. Three responses have a nondecimal-number tag. The adapter handled two, and both had already been graded correctly. This split provides little power to estimate a radix-specific benefit.
5 A reproducible false acceptance in hexadecimal
An archived Qwen2.5-Math-7B-Instruct response converts the base-4 numeral 111103300 to 154C0 in base 16. Positional evaluation gives 87,280 for the original number, 87,280 for the reference 154F0, and 87,232 for 154C0. The pinned grading pipeline parses the two answer strings as products equivalent to
×
f
×
154\times f\times 0
and
×
c
×
154\times c\times 0
, and accepts. The actual numeric discrepancy is 48. The public completion identifier begins 415829395a73.
Repair.
A narrow adapter reads an explicit request for an output base. If both final answers are recognizable numerals, it compares integer values in that base, allows case differences and leading zeros, and checks any displayed base annotation. Otherwise it defers to the unchanged baseline. The adapter was developed after inspecting base-split errors. It applied on 41 of 853 completions, correcting four false rejections and one false acceptance on five distinct questions. Because these cases informed development, the gain is descriptive. The remaining nondecimal disagreement asks for two outputs and lies outside the single-numeral adapter.
Controlled test
Incorrect pairs accepted by Math-Verify
Accepted by radix comparison
Hex, changed letter, suffix 0
405 / 405
0 / 405
Same substitutions, suffix 1
0 / 405
0 / 405
Random one-digit changes, base 8
0 / 300
0 / 300
Random one-digit changes, base 12
3 / 300
0 / 300
Random one-digit changes, base 16
14 / 300
0 / 300
Table 4: Controlled numeral tests. All 405 targeted cases share one mechanism.
The targeted design uses 27 two-digit prefixes, all 15 unordered pairs of distinct hex letters, and two suffixes. In 270 additional equivalent controls with a leading zero and a case change, Math-Verify accepts 216 and the radix comparator accepts all 270. For the random test, lengths 4–6 and corruption positions are sampled uniformly. Leading digits are nonzero. For random hexadecimal changes the false-acceptance fraction is 4.7% (95% Wilson interval 2.8–7.7%). That interval describes the stated sampling law.
Fresh model outputs.
We also generated 40 new decimal-to-base conversions per target base, drawing uniformly from the four-digit target range. Qwen2.5-1.5B-Instruct produced actual answers under a grammar allowing one to six uppercase alphanumeric hex digits, including digits invalid in base 8 or 12. A separate Horner-rule checker verified numeric correctness. The solver answered 0/120 correctly. Math-Verify accepted 0 wrong outputs and rejected 0 correct outputs. The typed comparator matched the independent arithmetic label on 120/120. This run contained no correct solver answers, so it cannot estimate sensitivity to valid solver outputs. Both graders rejected every response. The equal performance helps delimit the observed repair.
6 Independent evidence and limitations
A second public corpus.
OpenAI’s PRM800K phase-2 test file contains 2,762 model completions (Lightman et al., 2024). We selected every problem containing the exact phrase “simplest radical form.” The resulting 36 responses cover six problems and 31 distinct problem–answer pairs. We inspected the supplied final answer for each pair, comparing the value by squaring positive candidates and checking the explicit format separately. One plain-text answer used
x
x
between a numeral and a radical; we left that multiplication-versus-variable interpretation unresolved.
For one of the other 30 pairs, the model returned the square root of 27/16 in response to a request for a common fraction in simplest radical form. Its value is exactly

/
3\sqrt{3}/4
. The baseline accepted it. A conservative format check rejected the fractional radicand, changing agreement with the strict rubric from 29/30 to 30/30. The other 29 judgments stayed fixed. This is one observed formatting error among six selected problems. The strict labels in this slice were created for this study. PRM800K’s step-level labels are not a substitute for a final-format rubric.
What transfers.
The logic that identical answer pairs cannot encode an unobserved condition applies to any deterministic answer-only grading interface. The specific remedy depends on the object being requested. Comparing integers works for positional numerals. Removing punctuation indiscriminately would lose information in an ordered sequence. Testing a radical’s exact value alone cannot verify that the submitted expression is reduced.
Relation to prior work.
Yan et al. (Yan et al., 2026) and Li et al. (Li et al., 2026) published distinct benchmarks both named VerifyBench. Only the former supplies the labels used here. Its A7 category already singles out nondecimal numbers. Our radix experiment isolates one parsing mechanism within that known answer type. xVerify (Chen et al., 2026) learns reference-based answer comparison. Huang et al. (Huang et al., 2026) document false rejections caused by alternate answer formats and investigate their effects during training. We make no training-effect claim. MATH-Perturb (Huang et al., 2025) and ASyMOB (Shalyt et al., 2026) vary problems to test the solver. Our design changes the verifier’s decision while fixing the answer strings, and supplies matched candidate controls. Hugging Face previously demonstrated that changing math scoring can alter leaderboard results (Kydlíček et al., 2025b). Our experiments do not establish a leaderboard reversal.
Limits on interpretation.
The paired items use English templates, small integers and explicit rules. Numeric variants do not represent additional mathematical concepts. Real grader users may intentionally accept equivalent unsimplified answers; our strict-format conclusion applies when the prompt explicitly requires the form. The base split informed the repair, the held-out split has few relevant questions, and the synthetic tests deliberately exercise known mechanisms. The language-model votes use quantized weights on CPU. Results for frontier models, other toolchains, or production traffic require separate evidence.
7 Does the model register the condition change?
A judge can move its score in the right direction yet give both candidates the same binary grade. We examined the recorded Yes-minus-No logit margins for the three general-purpose judges. For each pair we counted a directional success when the margin was higher under the condition that accepts the candidate. This comparison needs no fitted threshold. All three judges had identical margins within each pair when the question was hidden.
Judge
Margin moves correctly / 84
Both correct, default / 84
Both correct, calibrated / 84
All six correct, default / 28
Qwen2.5-0.5B-Instruct
Qwen2.5-1.5B-Instruct
Qwen3-4B-Instruct-2507
xVerify-0.5B-I
—
—
Table 5: Margin diagnostics. Calibration and six-verdict analyses are retrospective.
Transferring a decision threshold.
We held out one mathematical family at a time. Using only the 144 pivot items in the other six families, we selected the threshold that maximized item accuracy. We considered training-margin midpoints, the zero threshold and thresholds that realize each constant decision. Ties favored the threshold closest to zero and then the smaller value. We applied the selected threshold unchanged to the held-out family’s 24 items. Calibration used neither the held-out labels nor the candidate controls. The seven families share a benchmark design and do not constitute an external test set.
What the margins reveal.
Qwen2.5-0.5B graded both sides correctly on just one pair at the default threshold, although its margin moved in the right direction on 70 pairs. Calibration recovered 23 pairs. For Qwen3-4B the corresponding counts were 30, 77 and 34. A directional response to wording can therefore coexist with a poor binary grade. The remaining gap also cautions against reading a higher score as evidence that the model understood the requirement.
Can the judge follow the condition and check the answer?
In each of 28 controlled pairs, each side also has an exact-reference candidate and an incorrect candidate. The last column of Table 5 requires six correct verdicts. At their original settings, Qwen3-4B passed 11 groups, Qwen2.5-1.5B passed two, and the other two learned judges passed none. xVerify returned text verdicts, so its margin and calibration cells are omitted. These post hoc diagnostics use the original model predictions without additional inference or tuning of model weights.
8 Conclusion
Mathematical answer verification fails in at least three distinguishable ways: a judge may not register a change in requirements, may register it without acting at its decision threshold, or may misinterpret the mathematical object being graded. Our paired benchmark separates the first two abilities with byte-identical answer strings, and our public-data audit isolates the third in a reproducible hexadecimal false acceptance. Aggregate accuracy obscures all three distinctions. Evaluations of mathematical verifiers should report condition sensitivity, threshold behavior, and object interpretation separately, and repairs developed on a discovery split should be reported as descriptive until they are tested on data that played no role in their design.
Limitations.
The paired items use English templates, small integers and explicit rules; seven hand-designed families do not support population-level model rankings. The radix repair was developed after inspecting base-split errors, and the held-out split contains few relevant questions, so the observed gain does not establish a general improvement on unseen data. The language-model votes use quantized weights on CPU with a single-turn binary protocol. The disagreement review is exploratory and AI-assisted, without independent human adjudication.
Ethics statement.
This study audits automated grading systems using public benchmark data and locally generated examples. It involves no human subjects and no private data. Public labels are credited to their original publishers, and study-specific classifications are identified as such. Findings about specific verifier versions should not be generalized to other versions or deployments without separate evidence.
Reproducibility statement.
The companion archive contains the editable manuscript, 168 pivot inputs, 112 candidate-swap controls, public-record IDs, item-level predictions, per-family results and model checksums. Six public-data and synthetic result files were regenerated from frozen inputs and matched the archived outputs field by field. Learned-model counts were recalculated from stored item-level decisions and scores. Public source text and model weights can be retrieved from their original providers.
AI-use disclosure.
AI tools assisted with constructing examples, writing and running code, classifying disagreements, and drafting the manuscript. Human labels in the public audit are from Yan et al. The study-specific classifications have not undergone an independent human review. The authors are responsible for all content.