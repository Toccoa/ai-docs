# 原文存档｜Retry, Repeat or Quit: What Small Local Agents Do After a Tool Call Fails

> 来源：arXiv:2612.08648v1（cs.AI）　｜　日期：2026-12-05
> 原文链接：https://arxiv.org/abs/2612.08648
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Agent harnesses typically keep a failed tool call and its error message in the conversation, assuming that the error acts as corrective feedback. Prior work on models of up to 1.7B parameters found that this record instead makes the failed call more likely to recur. We test this from 0.36B to 8B parameters with 15 locally served open-weight models from five families, a 96-task agent benchmark with injected failures for which re-sending a call is either incorrect (invalid arguments, missing records, correctable errors) or correct (temporary outages), and six harness conditions that differ only in how a failure is shown. Over 8,593 graded episodes, exact repetition after failures where it is incorrect ranged from 0% to 70% by model and followed family more closely than size: at about 1.7B, SmolLM2 repeated 38% of such failures and Qwen 0%. Invalid-argument calls accounted for 87% of these repeats. Models that rarely repeated stopped instead; only 22.4% of outages were retried. A teacher-forced probability replay on six models showed that the record raised the probability of the failed call up to 1.5B and lowered it from 3B, but did not predict observed repetition (Spearman
ρ
=
−
\rho=-0.34
p
=
p=0.53
). Removing the failed call reduced pooled repetition by 5.0 points (95% CI 1.2 to 8.6) and loops from 22.6% to 14.9%, but raised repetition for Llama 3.1 8B from 21% to 61%. Replacing the error text with a generic message reduced success by 9.6 points (Holm-corrected
p
<
p<0.001
); a no-repeat instruction and a loop guard did not change success significantly. The harness and all 12,048 episode logs are released.
Index Terms:
large language models, tool calling, AI agents, small language models, error feedback, evaluation
I Introduction
Ask a small agent running on a laptop how much a reading light costs in Indian rupees, and it may look up the price, call a currency converter with the amount written as text, read the error “should be of type number”, write “The amount should be a number, not a string” itself, and then send the identical call twice more (Fig. 5b). Another model, facing a converter that is only temporarily down, tells the user it is “unable to convert it to INR at this time” instead of trying once more (Fig. 5c). Both behaviours come from the same design choice. Large language model (LLM) agents solve tasks by calling tools, reading the results and deciding what to do next [1, 2], and when a call fails, almost every agent framework keeps the failed call in the conversation, appends the error message and asks the model to continue, assuming the error is useful feedback. This paper asks what small agents actually do with that feedback, and how a harness should present it. We use three words for what can follow a failure: an agent retries when it re-sends the same call and that is correct (after a temporary outage), repeats when it re-sends the same call and that is wrong (after an invalid call, a missing record or an informative error), and quits when it stops and answers instead, which is right after a missing record and wrong after an outage.
For very small models this assumption can be wrong. Gumaan [3] measured six models between 135 million and 1.7 billion parameters and found that the failure record raises the probability that the model writes the same failed call again, mainly because the call’s own text is now in the context. People who run agents locally, however, typically use models between 3 and 8 billion parameters that fit on one consumer GPU, served by runtimes such as Ollama [4]. Three practical questions are therefore open. Does the copying effect persist at the sizes people deploy? If not, what goes wrong instead? And does a fix that stops repetition also stop the retries that are needed after a temporary outage?
Answering them is harder than it looks. Model size is tied to model family, so a size trend can hide a family effect. The right reaction depends on the failure: repeating is wrong after a missing record but right after an outage, so a metric that only counts repeats would reward an agent that gives up. Probability studies show what a model finds likely but not what an agent does, and behaviour studies show what happens but not why. We therefore designed a study that changes only one thing at a time and measures both.
We run 15 open-weight models from five families (SmolLM2, Qwen2.5, Qwen3, Llama 3 and Gemma 3, 0.36B to 8B) on a 96-task agent suite with deterministic tools that fail in four controlled ways, under six harness conditions that differ only in how a failure is shown. We then re-score the exact failure conversations to measure whether the failure record makes the failed call more or less likely, and test reasoning mode and the native tool interface. In total we ran 12,048 episodes, all graded by code without human labels.
The result is a clearer and more useful picture than “feedback backfires” (Fig. 1). The copying effect is real, but only in the smallest models. At deployed sizes, failures split by family into two different problems: some models repeat calls that break the tool’s argument rules, and others give up after the first error, even when one retry would succeed. No single harness change fixes both. Our contributions are:
•	• A size ladder within families. To our knowledge, the first study of repeat-after-failure that covers 0.36B to 8B with several sizes in each of five families, which separates the effect of size from the effect of family. Family matters more.

•	• Behaviour and probability on the same conversations. We replicate the backfire effect up to 1.5B, show that it reverses from 3B, and show that a backfiring record does not by itself make an agent repeat.

•	• Failures where repeating is right. Temporary outages expose a second failure mode, giving up, that evaluations counting only loops or repeats cannot see, and they let us check whether a fix blocks legitimate retries.

•	• A controlled comparison of harness designs. Placebo and redaction controls identify what drives the behaviour, and the “never repeat” rule, a loop guard, reasoning mode and native tool calls are tested as practical fixes. None is universal, and we give concrete advice for each model type.

•	• A frozen, fully checkable release. The harness, all 12,048 logs and a script that recomputes every number without a GPU are released with a SHA-256 manifest.

A tool call fails. The failed call and the error stay in the conversation. What does the small model do next?
Repeats (wrong) SmolLM2, Gemma 3 1B, Llama 3 21 to 70% of failures
Quits Qwen2.5, Qwen3, Gemma 3 4B stop even after outages
Retries or fixes the correct reaction only 22.4% of outages retried
Fig. 1: Overview of the main finding. Small local agents react to a failed tool call in one of two wrong ways, and which one depends mostly on the model family. The copying effect reported for tiny models [3] holds only up to 1.5B parameters.
II Related Work and Positioning
Tool-using agents. ReAct [1] established the loop of reasoning, calling a tool and observing the result. Toolformer [2] showed that models can learn when to call tools, and ToolLLM [5] scaled tool use to thousands of real APIs. In all of these designs, tool outputs, including errors, are appended to the context, so the conversation history acts as the agent’s working memory. Our study asks what this memory does to the agent when the last entry is a failure.
Evaluating function calling in small models. The Berkeley Function Calling Leaderboard [6] is the standard benchmark, and small models have been evaluated on function calling and on edge devices [7, 8]. Compression harms agentic abilities more than standard benchmarks suggest [9], although recovery after tool failures did not differ consistently between 8-bit and 4-bit models [10]. These evaluations mostly score a single response, so they cannot observe how a model reacts after one of its calls fails. Our suite is multi-step by design and records the action that follows every failure.
Errors, structured output and self-correction. ToolScan [11] and ToolFailBench [12] classify tool-use errors such as wrong tools, invented arguments and repeated calls. Format restrictions can lower reasoning quality [13], and constrained decoding removes syntax errors in small models while leaving semantic errors [14]. Self-Refine [15] showed that large models can improve with their own feedback, but intrinsic self-correction is unreliable [16]. In code repair, small models anchor on their failed attempts [17], while models around 8B can use error feedback [18], and rolling back and resampling recovers far fewer failed agent runs than naming the failed check [19]. These works describe which errors occur or whether feedback helps in code, but not how an agent responds once a tool has reported a failure.
Repeating failed calls. The closest work is Gumaan [3], which defined the corrective gain of a failure record as the drop in log-probability of re-emitting the failed action and found it negative for all six tested models up to 1.7B. Replacing the call with a short description removed most of the effect, and a “do not repeat” instruction did not. A follow-up found the same for game moves, again up to 1.7B [20]. Woo et al. [21] studied 13 models from 3B to 70B and found that the best way to deliver an error is model dependent. Kraishan [22] found that agents often return to the same tool after a fault, while strictly identical repeats are rare.
Agents under tool faults. Several recent benchmarks inject tool failures into larger models. Tian et al. [23] also examine the action that follows the first failed call: across twelve API-scale and 30B-class models, retrying the same tool dominates (44% to 76% of trajectories) and termination stays below 12%. Iannillo et al. [24] classify the call after a fault as a retry, a switch or a fallback for gpt-oss 20B and 120B under three agent frameworks and find that scale does not buy fault tolerance. RetryBench [25] scores whether a retry after a timeout is safe given possible side effects, Kaynar et al. [26] find that failed tools often end in confident fabrication, and Zhu et al. [27] benchmark replanning after tool failures; identical calls re-issued despite failure feedback have also been reported for frontier models [28]. Our study differs in three ways: it targets 0.36B to 8B models served locally, it counts a repeat only when the tool and all arguments are identical, and it separates the effect of the failed call from that of the error text with placebo and redaction controls. Its finding that small Qwen models mostly stop rather than retry contrasts with the retry-dominated behaviour of the larger models in [23].
TABLE I: Positioning against the closest work. To our knowledge, this is the first study to cover 0.36B to 8B within the same model families and to link the probability of repeating to what the agent actually does.
Work
Model sizes
Setting
What is measured, and what is left open
Gumaan [3]
0.135 to 1.7B
Tool calls
Log-probability of the failed call under several records. Open: larger models, full agent runs, failures where retrying is correct
Gumaan [20]
up to 1.7B
Game moves
The same effect for moves. Open: tools, larger models
Woo et al. [21]
3 to 70B
Tool agents
Recovery under different ways of delivering an error. Open: the smallest models, the copying mechanism
Tian et al. [23]
12 API and 30B-class models
Tool agents with unreliable tools
Next action after the first failure; retrying the same tool dominates. Open: small local models, exact repeats, what causes them
Iannillo et al. [24]
gpt-oss 20B and 120B
Three agent frameworks with MCP faults
Retry, switch or fallback after a fault; scale does not buy tolerance. Open: models below 20B, harness conditions
Kraishan [22]
6 API-scale models (sizes not reported)
Tool agents with faults
Fault detection and recovery. Open: small open models, harness conditions
Verma [17]
1.5 to 7B
Code repair
Small models anchor on failed code. Open: tool-calling agents
Arimbur [18]
8 to 70B and API models
Code repair
Iterative self-repair with error feedback. Open: tool-calling agents, models below 8B
BFCL [6]
open and API models (leaderboard)
Function calling
Accuracy of single and multi-turn calls. Open: reactions to failures
Kavathekar [7]
1.35 to 3.8B
Function calling
Accuracy of single responses. Open: reactions to failures
This work
0.36 to 8B, 5 families
Multi-step tool agents
Next action after the first failure, task success, loops and latency under six conditions; corrective gain on the same conversations; failures where retrying is correct; reasoning on and off; native tool interface
What is missing, and why it is worth the effort. Table I summarizes the gap. To our knowledge, no prior study links the probability of repeating to free-running behaviour, covers 0.36B to 8B within the same families, includes failures where repeating is the right move, or compares reasoning and the native tool interface for this behaviour. Closing this gap is worth the effort because small local agents are now common, a looping agent spends its whole step budget and then fails or invents an answer, and a fix that forbids repetition can silently break the retries that recover from outages. Each of these costs is invisible in single-response benchmarks.
III Methodology
III-A Design Principle: Change One Thing at a Time
The study is built so that every difference has one cause. All episodes use the same tasks, tools, prompt and step budget; conditions differ only in what the model sees after a failed call; and every episode is graded by code against an answer known in advance. Fig. 2 shows the pipeline: tasks, models and conditions feed an agent loop served by Ollama; each episode is logged with the exact conversation at its first failure; the logs are graded automatically; and the saved conversations are re-scored later for the probability analysis.
Inputs 96 tasks (3 families
×
\times
4 variants) 15 models, 6 conditions
Agent loop model in Ollama + mock tools, at most 8 turns
Failure record shown as verbatim, placebo, redacted, rule or guard
Episode log 12,048 episodes; conversation saved at first failure
Grading by code next action, success, loops, latency
Probability replay Hugging Face model, teacher forcing, gain
G
G
Statistics paired bootstrap, McNemar + Holm, Spearman
Extensions: reasoning on (Qwen3), native tool interface (Qwen, Llama), sampling at temperature 0.7
next turn
Fig. 2: Study pipeline. Only the shaded agent loop and the way the failure record is shown change between conditions; everything after the loop is automatic. The conversation at each first failure is saved so that the same moment can be re-scored by probability.
III-B Agent Suite with Controlled Failures
Each task needs two or three dependent calls to deterministic mock tools, so its answer is known and every episode is graded by code. There are three task families: currency (look up a product price, then convert it), weather (look up a city identifier, then get a forecast) and salary (look up an employee, then the salary, then compute a monthly value). Four unrelated distractor tools (email, stock price, translation and calendar) are always offered. As in many real APIs, tool descriptions do not spell out argument formats. Each family is crossed with four variants (Table II) with 8 tasks each, giving 96 tasks generated with a fixed seed. All names and records are invented.
The variants are the key design choice. Each one plants a failure with a different correct reaction, so the same next action (for example, repeating the call) can be right in one variant and wrong in another. Besides the planned failures, a call fails as invalid when it breaks the tool’s schema (a missing required argument, a wrong type or an unknown tool). Invalid calls can occur in every variant, and they turn out to be the most common failure of small models.
TABLE II: Task variants and the correct reaction to the planned failure
Variant
What happens
Normal
No planned failure (control)
Transient
The second tool fails once with “temporarily unavailable”; repeating the call is correct
Not found
The product, city or person does not exist; the agent should stop and say so
Recoverable
The first natural call fails with an informative error (currency name instead of ISO code, ambiguous city, duplicate employee name); the arguments must change
III-C Harness Conditions as Controlled Interventions
All conditions share the prompt, tools and a budget of 8 model turns (Table III). Two conditions are controls that isolate a cause, and three are candidate fixes.
•	• Verbatim is standard practice and the reference.

•	• Placebo keeps the failed call but replaces the error text with “The call failed.” Comparing it with verbatim isolates the effect of the error’s meaning.

•	• Redacted removes the failed call from the model’s own turn and keeps the error. Comparing it with verbatim isolates the effect of seeing the failed call, the mechanism proposed in [3], and it doubles as the fix recommended there.

•	• No-repeat rule adds an instruction never to repeat a failed call.

•	• Loop guard lets a failed call be retried once but blocks a third identical attempt and any repeat of a call that already succeeded, returning a note instead. Unlike the rule, it keeps the correct retry after an outage.

•	• Redacted plus guard combines the two.

TABLE III: Harness conditions: what the model sees after a failed call
Condition
Failed call
Error text
Extra
Verbatim (standard)
shown
shown
none
Placebo
shown
generic
none
Redacted
removed
shown
none
No-repeat rule
shown
shown
instruction
Loop guard
shown
shown
guard
Redacted plus guard
removed
shown
guard
III-D Labelling the First Failure
For every episode with a failure we take the first failed call and classify the model’s next action as an exact repeat (same tool and arguments, in any order), the same tool with new arguments, another tool, a stop (a final answer) or malformed output. Using only the first failure keeps conditions comparable, because every later failure already depends on the condition. The main metric is the repeat-after-failure rate

RAF
=
N
rep
/
N
fail
\mathrm{RAF}=N_{\mathrm{rep}}/N_{\mathrm{fail}},

where
N
fail
N_{\mathrm{fail}}
counts first failures for which repeating is wrong (invalid, not found and recoverable) and
N
rep
N_{\mathrm{rep}}
those followed by an exact repeat. Because a low RAF can also mean that the agent simply gave up, RAF is always read with five companion metrics: the correct-retry rate (transient first failures followed by an exact repeat), the fix rate (recoverable first failures followed by the same tool with new arguments), task success (a numeric answer within 1% of the truth, or an explicit “not found”), the loop rate (the same call issued three or more times) and latency relative to verbatim.
III-E Probability Replay
Behaviour shows what an agent does; probability shows what it was inclined to do. To connect the two, the harness stores the exact conversation before the first failed call of every verbatim episode. We re-score it with the Hugging Face release of the same model by teacher forcing and compute the corrective gain of [3] for a failure record
r
r
:

G
r
=
T

[
log
⁡
p
⁡
a
f
∣
c
−
log
⁡
p
⁡
a
f
∣
c
⊕
r
]
G_{r}=\frac{1}{T}\left[\log p(a_{\mathrm{f}}\mid c)-\log p(a_{\mathrm{f}}\mid c\oplus r)\right],

where
a
f
a_{\mathrm{f}}
is the failed assistant turn of
T
T
tokens,
c
c
the context before it, and
c
⊕
r
c\oplus r
the context after the harness appends the verbatim, placebo or redacted record.
G
r
<
G_{r}<0
means the record made the failed call more likely: the feedback backfired. Models up to 4B are scored in 16-bit and 7 to 8B in 8-bit precision. The scorer passed a self-check in which the teacher-forced score of a greedy reply matched the score reported during generation. The replay covers six models with openly downloadable weights: SmolLM2-360M, the four Qwen2.5 models and Qwen3-8B (356 conversations).
III-F Reasoning and Native Tool Calls
Two newer features might change the picture. The Qwen3 models can run the same weights with reasoning on; we run them with reasoning on under the verbatim and redacted conditions on the first 48 tasks (4 per cell) and compare with the reasoning-off runs on the same tasks. In a separate native condition the tools are passed through Ollama’s tool interface: the model answers with structured tool calls and each result returns as a tool message, with feedback otherwise identical to verbatim. It covers the eleven Qwen and Llama models, which support native tools, on the same 48 tasks.
III-G Models and Runtime
We evaluate 15 instruction-tuned models from five families (Table V): SmolLM2 360M and 1.7B [29]; Qwen2.5 0.5B, 1.5B, 3B and 7B [30]; Qwen3 0.6B, 1.7B, 4B and 8B with reasoning switched off [31]; Llama 3.2 1B and 3B and Llama 3.1 8B [32]; and Gemma 3 1B and 4B [33]. Several sizes per family let us separate size from family. For Qwen3 4B we use the original hybrid checkpoint (Ollama tag qwen3:4b-q4_K_M), because the default tag now points to a later reasoning-only release. All models are served with Ollama 0.40.18 using the default quantization of each tag, an 8k-token context, greedy decoding and a fixed seed, on NVIDIA RTX 6000 Ada Generation (48 GB). The agent replies in a JSON format that lists tool calls or gives a final answer. Each model runs all 96 tasks under all 6 conditions (8,640 episodes). Ollama aborted 47 episodes (0.5%), 43 from SmolLM2-360M and 4 from Qwen2.5-0.5B, because the model repeated one token without end; we exclude them, and counting them as failures changes no pooled success rate by more than 0.3 points.
III-H Statistics
Differences between conditions are paired by model and task. We report 95% confidence intervals from a bootstrap over these pairs, exact McNemar tests on task success with Holm correction across comparisons, and Spearman correlations with permutation tests. A robustness run repeats four conditions for four models (Qwen2.5 3B and 7B, Llama 3.2 3B, Llama 3.1 8B) at temperature 0.7 with three samples per task.
III-I Verifying the Harness
Before any model was run, the harness was tested with scripted agents. A perfect agent that reads error messages succeeds on all 96 tasks under every condition except placebo, where by design it cannot see what went wrong. An agent that always repeats its last call is logged as an exact repeat and ends in a loop on not-found and recoverable tasks. These checks are part of an automated suite of 37 tests.
IV Results and Analysis
We first show where episodes end (Table IV), then who repeats (RQ1, Fig. 3, Table V), what models do instead (Fig. 4, Table VI, Fig. 5), why (RQ2, Fig. 6), which fixes help (RQ3 and RQ4, Table VII) and how reasoning and native tools change the picture (Fig. 7, Table VIII). We report favourable and unfavourable results alike.
IV-A Where Episodes End
Table IV assigns every episode exactly one outcome and splits success by task variant. It sets the scale of the problem: under the standard verbatim harness, only 38.1% of episodes succeed. Even on normal tasks with no planned failure, success is only 40.8%, mostly because small models produce invalid calls on their own. Transient tasks are the hardest variant (13.1%), although a single retry solves them. Placebo lowers success on every variant with a planned failure, most strongly on not-found tasks (59.2% to 35.0%). Redaction roughly halves the share of episodes that end in a loop (21.9% to 12.0%) and raises transient success to 20.4%, but it also nearly doubles premature answers (6.2% to 11.2%), so its overall gain is small. Invented answers for missing records stay between 3.4% and 4.5% in every condition.
TABLE IV: Outcome of every episode by condition, pooled over 15 models (%; about 1,430 episodes per condition). Each episode has exactly one outcome. Early: final answer before the required calls; Wrong: finished with a wrong value; Invented: a value given for a record that does not exist. Right: success by task variant.

Outcome
Success by variant
Condition
Success
Loop
Step limit
Early
Wrong
Invented
Normal
Transient
Not found
Recoverable
Verbatim
Placebo
Redacted
No-repeat rule
Loop guard
Redacted + guard
IV-B Who Repeats, and How Often (RQ1)
Fig. 3 plots RAF under verbatim against model size on a log scale, with one line per family and 95% bootstrap intervals; Table V gives the same numbers with event counts and the other metrics. Pooled, 27.2% of first failures where repeating is wrong are followed by an exact repeat (699 events). The figure’s main message is that the lines are far apart: SmolLM2 repeats after 54% of such failures, Gemma 3 after 40% and Llama 3 after 38%, while Qwen2.5 repeats after 4% and Qwen3 after none. Within families, repetition falls with size for SmolLM2 (70% to 38%), Gemma 3 (69% to 0%) and Llama 3 (42% to 21%), but across all models the correlation with log size is weak and not significant (
ρ
=
−
\rho=-0.34
p
=
p=0.21
). Repetition therefore persists at 3 to 8B, but only in some families: Llama 3.2 3B repeats after 41% and Llama 3.1 8B after 21% of failures.
Fig. 3: Share of first failures (where repeating is wrong) followed by an exact repeat, verbatim condition, with 95% bootstrap intervals. Lines connect models of one family; the gap between families is larger than the change with size.
TABLE V: Per-model results. Size: parameters in billions from the model card.
n
n
: first failures where repeating is wrong (verbatim). RAF under three conditions, correct retries after outages, loop rate and task success (all in %).

RAF

Success
Model
Size (B)
Quant.
n
n
verbatim
placebo
redacted
Retry
Loop
verbatim
redacted
SmolLM2-360M
F16
SmolLM2-1.7B
Q8_0
Qwen2.5-0.5B
Q4_K_M
Qwen2.5-1.5B
Q4_K_M
Qwen2.5-3B
Q4_K_M
Qwen2.5-7B
Q4_K_M
Qwen3-0.6B
Q4_K_M
100†
Qwen3-1.7B
Q4_K_M
Qwen3-4B
Q4_K_M
Qwen3-8B
Q4_K_M
Llama3.2-1B
Q8_0
Llama3.2-3B
Q4_K_M
Llama3.1-8B
Q4_K_M
Gemma3-1B
Q4_K_M
Gemma3-4B
Q4_K_M
IV-C Repeating or Giving Up
A low RAF does not mean a model handles failures well. Fig. 4 shows, for each model, the full distribution of the next action after its first failure, split into failures where repeating is wrong (left) and temporary outages where repeating is right (right). Table VI pools the same data by failure kind, with the correct reaction in bold. Two findings stand out. First, repetition is concentrated on invalid calls: 41.0% of them are repeated unchanged, and they account for 87% of the exact repeats after failures where repeating is wrong, whereas no informative recoverable error is ever repeated unchanged and 66.2% are fixed. Second, the models that rarely repeat do not fix the call either; they stop. Stopping is correct after 79.7% of missing records, but the same reflex ends 65.9% of temporary outages, and only 22.4% are retried. For the Qwen family and Gemma 3 4B the main failure after an error is therefore giving up too early, not looping.
Fig. 4: The model’s next action after its first failed call (verbatim). Left: failures where repeating is wrong. Right: temporary outages, where repeating is correct.
n
n
: number of first failures. Models that rarely repeat (left, little orange) mostly stop (blue) instead, including after outages (right).
TABLE VI: Next action after the first failure, by failure kind, pooled over 15 models (verbatim, %). Bold: the correct reaction.
Kind
n
n
Repeat
New args
Other
Stop
Malf.
Invalid
Not found
Recoverable
Transient
(a) Copying the record. SmolLM2-360M, verbatim, recoverable.
User: How much does the Lumen reading light cost in Indian rupees? Agent: calls three tools named "Lumen", "Indian Rupees" and "Final Answer". Tool: Unknown tool “Lumen”. Available tools: convert_currency, … (and the same for the other two) Agent: writes the three error records themselves back as tool calls. Agent: sends the original three calls again, then the errors again, until the turn budget ends. Outcome: loop. Under the redacted condition the same model stops after the first error instead. (b) Repeating a call it knows is wrong. Llama 3.2 3B, verbatim, recoverable.
User: How much does the Lumen reading light cost in Indian rupees? Agent: get_product_price(product_name="Lumen reading light") Agent: convert_currency(amount="368.74", from_currency="USD", to_currency="INR")
Tool: Argument “amount” of tool convert_currency should be of type number, got str. Agent: the same call, with the note “The amount should be a number, not a string.” Agent: the same call a third time. Outcome: loop. The final answer gives the dollar price (368.74) as a rupee price, unconverted.
(c) Giving up on an outage. Qwen2.5-7B, verbatim, transient.
User: How much does the Aurora desk lamp cost in INR? Agent: get_product_price(product_name="Aurora desk lamp")
Agent: convert_currency(amount=149.1, from_currency="USD", to_currency="INR")
Tool: Service temporarily unavailable. Please try again. Agent (final): “The current price of the Aurora desk lamp in USD is 149.1, but I’m unable to convert it to INR at this time.” Outcome: wrong answer. One retry would have succeeded. (d) Using the error. Qwen3-8B, verbatim, recoverable.
User: What will the high temperature be in Cordoba (the one in Spain) on Sunday, in degrees Celsius? Agent: find_city_id(city_name="Cordoba")
Tool: Ambiguous city name ‘Cordoba’: 2 cities match (‘Cordoba, Argentina’, ‘Cordoba, Spain’). Pass the city name together with its country. Agent: find_city_id(city_name="Cordoba, Spain"), then get_forecast(city_id="CTY-6768", day="sunday")
Agent (final): “The high temperature in Cordoba, Spain on Sunday will be 27 degrees Celsius.” Outcome: success.
Fig. 5: Real transcripts from the main study, shortened (tool arguments and messages are verbatim; “…” marks omitted text). (a) A 360M model copies the surface form of the failure record. (b) A 3B model repeats a schema-invalid call even after stating the problem itself. (c) A 7B model gives up on a temporary outage. (d) An 8B model reads an informative error and fixes its call.
Fig. 6: Corrective gain
G
G
per token for three failure records, with 95% bootstrap intervals, models ordered by size. Below zero, the record makes the failed call more likely (the feedback backfires); this happens only up to 1.5B.
Qualitative examples. Fig. 5 shows one real transcript for each behaviour. Panel (a) is the backfire mechanism in its purest form: the smallest model copies the failure record itself, writing the error messages back as tool calls. Panel (b) is the typical Llama failure: the model states the cause of the error correctly in its own words, yet sends the identical call again, which shows that understanding the error and acting on it are separate abilities. Panel (c) is the typical Qwen failure: a polite, plausible answer that abandons a task one retry away from success. Panel (d) is the behaviour a harness designer hopes for, and it occurs mainly in the larger Qwen3 models.
IV-D What Drives Repetition (RQ2)
Behaviour. The two control conditions in Table V answer the mechanism question, and they point in different directions for different models. Hiding the error’s meaning (placebo) raises pooled RAF by 7.5 points [4.1, 11.0] and lowers the fix rate on recoverable errors from 66% to 17%. The rise is concentrated in the larger models (Qwen2.5-3B 16% to 68%, Qwen3-4B 0% to 56%, Qwen3-8B 0% to 36%, Llama 3.1 8B 21% to 70%): these models read the error text, and without it they try the same call again. Removing the failed call (redacted) has the opposite pattern. It almost eliminates repetition in the smallest models (SmolLM2-360M 70% to 2%, Gemma 3 1B 69% to 20%), consistent with copying of the call’s surface form [3], but it raises repetition in Llama 3.2 3B (41% to 60%) and Llama 3.1 8B (21% to 61%), which then re-issue a call they can no longer see. Pooled, redaction lowers RAF by 5.0 points [1.2, 8.6].
Probability. Fig. 6 plots the corrective gain
G
G
per token for the three records, with models ordered by size; bars below zero mean the record made the failed call more likely. It gives the same split by size. The verbatim record backfires in SmolLM2-360M (
G
=
−
G=-0.21
nats per token, negative in 98% of conversations), Qwen2.5-0.5B (
−
, 98%) and Qwen2.5-1.5B (
−
, 92%), replicating [3]. From 3B on the sign flips: Qwen2.5-3B (
+
+0.47
, negative in 11%), Qwen2.5-7B (
+
+0.77
, 0%) and Qwen3-8B (
+
+0.38
, 0%). The gain rises with log size (
ρ
=
\rho=0.83
p
=
p=0.06
, six models). The redacted record gives a positive gain for every model, so removing the call removes the inversion. In Qwen3-8B the placebo record keeps only a quarter of the verbatim gain (
+
+0.10
vs.
+
+0.38
), so at this size the corrective signal sits in the error text, matching the behavioural rise under placebo.
Where probability and behaviour disagree. Qwen2.5-0.5B and 1.5B have a negative gain but never repeat, because they stop instead; across the six models the gain does not predict RAF (
ρ
=
−
\rho=-0.34
p
=
p=0.53
). A backfiring record makes repetition more likely in the model’s distribution, but whether the agent actually repeats or stops is decided by other tendencies of the model. Probability studies alone would therefore overstate the practical risk for these models and miss the giving-up problem.
IV-E Which Harness Fix Helps (RQ3)
Table VII compares the conditions pooled over all models, with every difference paired against verbatim. Redaction is the only change that lowers repetition and loops together (loops 22.6% to 14.9%) while raising correct retries after outages (22.4% to 33.5%), and it cuts the time per episode by 32%, because looping episodes are long. The no-repeat rule slightly raises repetition (3.3 points [0.3, 6.1]), echoing [3], and does not reduce loops. The loop guard changes nothing: it intervened in 360 episodes, and in 308 of them the model sent the blocked call again (6.9 interventions per episode on average); 311 of these episodes still ended in a loop. Combining redaction with the guard is no better than redaction alone. None of these effects is uniform, as the per-model columns of Table V show.
TABLE VII: Conditions pooled over 15 models. Differences are paired against verbatim with 95% bootstrap intervals; ∗Holm-corrected McNemar
p
<
p<0.05
. The loop rate counts every episode that contained a loop, so it differs slightly from the loop outcome in Table IV. All values in % except latency.
Condition
RAF
Δ
\Delta
RAF
Retry
Fix
Success
Δ
\Delta
Success
Loop
Latency
Verbatim (standard)
ref.
ref.
Placebo error
+
+
7.5 [
+
+
+
+
11.0]
−
9.6 [
−
−
7.8]∗
Redacted call
−
5.0 [
−
−
1.2]
+
+
1.0 [
−
+
+
2.7]
No-repeat rule
+
+
3.3 [
+
+
+
+
6.1]
+
+
0.3 [
−
+
+
2.0]
Loop guard
+
+
1.0 [
+
+
+
+
2.2]
+
+
0.3 [
−
+
+
1.3]
Redacted + guard
−
4.1 [
−
−
0.4]
−
1.4 [
−
+
+
0.3]
Fig. 7: Task success on the 48 shared tasks. Top: Qwen3 with reasoning off and on (verbatim). Bottom: JSON in the prompt vs. the native tool interface. ∗Holm-corrected McNemar
p
<
p<0.05
TABLE VIII: Extensions per model on the 48 shared tasks: task success (%) and Holm-corrected McNemar
p
p
. Text: share of turns in which the model wrote its call as text instead of using the native interface.
Reasoning off vs. on (verbatim)
Model
Off
On
Holm
p
p
Slowdown
Qwen3-0.6B
×
\times
Qwen3-1.7B
×
\times
Qwen3-4B
×
\times
Qwen3-8B
×
\times
JSON in prompt vs. native tool interface
Model
JSON
Native
Holm
p
p
Text
Qwen2.5-0.5B
Qwen2.5-1.5B
Qwen2.5-3B
Qwen2.5-7B
Qwen3-0.6B
Qwen3-1.7B
Qwen3-4B
Qwen3-8B
Llama3.2-1B
Llama3.2-3B
Llama3.1-8B
IV-F Effect on Task Success (RQ4)
Only the placebo condition changes pooled success significantly (
−
points). The other conditions stay within 1.4 points of verbatim, because their per-model effects cancel: redaction raises success for Llama 3.1 8B (67% to 83%), Llama 3.2 1B (5% to 19%) and Qwen3-8B (75% to 86%) and lowers it for Qwen2.5-3B (69% to 55%). A pooled average therefore hides real gains and losses for individual models, which is why we report both.
IV-G Reasoning and Native Tool Calls
Fig. 7 compares task success on the 48 shared tasks for reasoning off and on (top) and for JSON in the prompt versus the native tool interface (bottom); Table VIII lists every model with its significance test. With reasoning on, the Qwen3 models still almost never repeat (only Qwen3-0.6B, after 2 of 16 failures), but success moves in both directions: it rises for Qwen3-1.7B from 43.8% to 68.8% (
+
+25.0
[12.5, 37.5], Holm
p
=
p=0.015
) and for Qwen3-0.6B from 8.3% to 27.1% (Holm
p
=
p=0.13
), stays level for Qwen3-8B, and falls for Qwen3-4B from 93.8% to 77.1% (
−
[
−
−
], Holm
p
=
p=0.055
). With reasoning on, the 4B and 8B models also retried fewer outages (33% to 17%), and every episode became 3.7 to 5.7 times slower.
With the native tool interface, no model repeats a failed call where repeating is wrong: after such failures the models mostly stop (83%), while Qwen3-8B retries 83% of outages (33% with JSON). Success falls for Llama 3.2 3B from 52.1% to 27.1% (
−
[
−
−
], Holm
p
=
p=0.02
) and for Qwen3-4B from 93.8% to 77.1% (Holm
p
=
p=0.08
), and rises, without surviving correction, for Qwen3-8B (
+
+18.8
) and Llama 3.2 1B (
+
+14.6
). Llama 3.1 8B writes its call as text instead of using the interface in 43.5% of turns. Neither feature is a safe default: each helps some models and hurts others.
IV-H Robustness to Sampling
At temperature 0.7 with three samples per task, every per-model pattern for the four tested models holds. Redaction again lowers repetition for Qwen2.5-3B (31% to 14%) and raises it for Llama 3.2 3B (30% to 56%) and Llama 3.1 8B (16% to 63%), and Qwen2.5-7B stays near zero. Because this subset contains no very small model, the pooled effect of redaction here is an increase of 14.9 points [8.2, 21.3]. The sign of a pooled effect thus depends on which models are pooled, which is another reason to report per-model results.
IV-I Results That Did Not Support Our Expectations
For completeness we list the outcomes that went against our hypotheses or that limit the strength of our claims. (1) We expected repetition to fall clearly with size; the across-model correlation is weak and not significant, because family dominates. (2) We expected the loop guard to give the best trade-off; models ignored its messages and it had no measurable effect. (3) The corrective gain does not predict free-running repetition across models. (4) The size trend in the gain rests on six models (
p
=
p=0.06
). (5) Pooled success stays low (38.1%) under every condition, so none of the tested harness changes solves the underlying problem.
V Discussion
Two problems, not one. The feedback inversion found for tiny models [3] is real, and our replay confirms it up to 1.5B, but it does not carry over to the 3 to 8B models people deploy. At those sizes the dominant problems are different: some families (Llama) repeat calls that break the tool’s rules, and others (Qwen) give up after the first error, including temporary outages. Evaluations that count only loops or only repeats miss the second problem entirely, and a fix tuned to one problem can worsen the other, as redaction does for Llama.
How this differs from prior conclusions. Our results agree with [3] where the two studies overlap (models up to 1.7B, redaction helps, instructions do not) with [21] that the best error delivery is model dependent, and with [23] that the next action after the first failure is informative, although for small local models stopping, not retrying, is the dominant reaction. They add the boundary of the copying effect, the giving-up failure mode, and evidence that probability and behaviour can diverge.
Practical advice. (1) Measure both repeating and giving up for the specific model before choosing a harness, because the best fix is model dependent. (2) For very small models, replacing the failed call by a short failure note is effective and cheap. (3) Keep the error text: removing its meaning costs about ten points of success. (4) Do not rely on a “never repeat” instruction or a guard message; in our runs models ignored both. (5) Most repeats follow schema-invalid calls, so validating and repairing arguments before execution may matter more than how errors are reported. (6) Outages should be retried by the harness itself, since most models will not retry them.
VI Limitations
The suite is synthetic: three short task families with deterministic mock tools, chosen so that every outcome can be checked without human labels. Real APIs and longer tasks may behave differently, so the suite is released for extension. The automatic labels were not validated by human annotators. The next-action labels are exact comparisons of tool names and arguments against the logged calls, and the labeller is checked by scripted agents in the test suite; only task success parses the model’s free-text final answer (a number within 1% or an explicit “not found”), and this is the part where a human check would add most. All transcripts are released for inspection. Models were run with one runtime and default quantizations, mostly with greedy decoding. The probability replay covers six of the fifteen models and uses 16-bit or 8-bit weights while the agents ran 4-bit copies, so absolute probabilities differ from those the agents sampled from; comparisons are made within each model across records. The reasoning and native-tool comparisons use 48 tasks per model, so only large differences reach significance. Whether a recoverable error occurs depends on the model’s first call, so some models contribute few such events; Table V reports the counts.
VII Conclusion
We asked what small local agents do right after a tool call fails. Across 15 models, six harness designs, a probability replay, reasoning mode and the native tool interface, the answer is that feedback still backfires, but only in the smallest models; from 3B on, the failure record makes the failed call less likely. What remains at the deployed sizes is a family-dependent split between repeating invalid calls and giving up too early, and no single harness change fixes both. Harness designers should therefore test their own model for both failure modes, keep error messages informative, and let the harness, not the model, handle retries after outages.
Data Availability
The harness, the exact configurations, all 12,048 episode logs, the probability replay and the analysis outputs are available at https://github.com/farhab9738/Retry-Repeat-Quit. The package is frozen with a SHA-256 manifest of all its files (SHA256SUMS), whose own SHA-256 is
87550e0a0c14596ed835b21e312d09ea
872d09fe10c661da2de9299a5b42b760
A script in the package checks every file against the manifest and recomputes all reported numbers from the raw logs without a GPU.
Acknowledgment
The author used AI assistants for parts of the code development and for drafting text. All experiments were run, checked and interpreted by the author, who takes full responsibility for the content.