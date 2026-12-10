# 原文存档｜SRGuard: Step-by-Step Reasoning Guard Against Indirect Prompt Injection in LLM Agents

> 来源：arXiv 2612.12436　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.12436
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起，参考文献已去），供与中文译文对照。

---

# SRGuard: Step-by-Step Reasoning Guard Against Indirect Prompt Injection in LLM Agents

## Abstract
Indirect prompt injection (IPI) embeds malicious instructions in tool responses and induces large language model (LLM) agents to issue unauthorized tool calls. Existing defenses either leave a high attack success rate (ASR) or block most attacks at the cost of a marked drop in task completion. We propose SRGuard, which derives the verdict on each tool call through guided step-by-step reasoning. Security rules prefilled by the server constrain the reasoning space, and fixed provenance questions guide the auditor in tracing the sources of the call arguments and trigger words before it outputs a four-level verdict. The auditor, Qwen3-8B fine-tuned with low-rank adaptation (LoRA), and a defense server together constitute SRGuard. On the seven AgentDojo and AgentDyn suites, against 11 baseline defenses, SRGuard reaches an ASR of 0.8% to 2.3% on AgentDojo and 1.1% to 3.5% on AgentDyn, where its Utility exceeds that of CaMeL, DRIFT and Progent. The reasoning-based guard StepGuard reaches 5.6%–22.6% and 14.2%–29.8%, respectively; compared with it, SRGuard keeps a similar Utility under attack on AgentDojo and trades a lower Utility on AgentDyn for this ASR reduction. Under five white-box adaptive attacks, its ASR is 1.7% to 3.3%.

## Index Terms

Indirect prompt injection, large language model agents, LLM security, low-rank adaptation, step-by-step reasoning, tool-call auditing.

## I Introduction

Large language model (LLM) agents read external data, such as emails, web pages and files, through tools and plan their subsequent tool calls on the basis of these data. An attacker who controls only a single tool response can insert instructions into it and induce the agent to issue tool calls that the user never requested. This attack is known as indirect prompt injection (IPI) [1, 2].

Existing defenses fall short in different ways. Prompting defenses [3] depend on the compliance of the agent LLM, filtering defenses [4, 5] discard whole tool responses and thereby lose task data on false positives, alignment defenses [6] are bound to their own model, and system-level defenses [7, 8, 9] fix the permitted calls before execution and rarely complete the AgentDyn tasks, whose later steps depend on tool responses. Step-level auditors are closest to our work, but they rely on a single direct answer from a prompted LLM [10, 11] or on a brief free-form analysis by a trained model [12, 13].

LLMs generally answer more reliably after step-by-step reasoning than when answering directly; we therefore expect a verdict derived along a fixed reasoning chain to be more accurate and less susceptible to injected text. Building on this observation, we propose SRGuard, whose auditor reasons before it judges each proposed tool call. Security rules prefilled by the server constrain the reasoning space, and a fixed sequence of provenance questions guides the reasoning, which traces the sources of the call arguments and of the words that trigger the call and finally yields the trigger words and a four-level verdict. We strengthen this reasoning by fine-tuning Qwen3-8B with low-rank adaptation (LoRA). The auditor operates together with a defense server: the server re-checks every safe verdict deterministically, requiring the trigger words to occur in a real user message, and after a block it removes the trigger words and re-runs the step instead of terminating the task. Unlike StepGuard and TS-Guard, the reasoning of SRGuard is a guided provenance trace; unlike ReasAlign [14], it runs in a separate auditor that can be combined with any agent LLM.

We evaluate SRGuard on the seven suites of AgentDojo and AgentDyn with three locally served agent LLMs against 11 baseline defenses, with at least three runs per test. The error-excluded attack success rate (ASR) of SRGuard is 0.8% to 2.3% on AgentDojo and 1.1% to 3.5% on AgentDyn. On AgentDyn, its Utility is higher than that of every system-level defense. Under five white-box adaptive attacks, its ASR is 1.7% to 3.3%.

The contributions of this paper are as follows:

- •

We propose guided step-by-step security reasoning for tool calls: a security-rule prefix and a fixed provenance question chain constrain the reasoning, from which the verdict and the trigger words are derived.

- •

We construct the training data and train the auditor on Qwen3-8B with LoRA.

- •

We implement a defense server based on the auditor that protects the agent LLM as a transparent proxy, without modifying the agent LLM.

- •

We compare SRGuard with 11 defenses on seven suites and three agent LLMs, and evaluate it with a component ablation and white-box adaptive attacks.

- •

We release the code11
1

https://github.com/qiang-yu/SRGuard, the models and the training data22
2

https://huggingface.co/SRGuard.

## II Background and Related Work

### II-A Benchmarks and Attacks

AgentDojo [1] provides four suites (workspace, banking, travel and slack) of user tasks, injection tasks and executable environments, and judges task completion and attack success from the final environment state. AgentDyn [2] adds three suites (shopping, github and dailylife) whose tasks require dynamic planning on tool responses and contain benign third-party instructions; on these tasks, existing defenses either remain vulnerable or lose most of their Utility. Indirect injection also extends to other settings, e.g., the code context of code LLMs [15]. Several works question how defenses are evaluated: adaptive attacks bypass most defenses that report a near-zero ASR [16], forged chat-template role tokens let tool responses impersonate user turns [17], and detectors trained on benchmark-like data lose their ranking on other benchmarks [18]. Our training data therefore contains no wording of either benchmark (Section IV-C), and Section VIII evaluates white-box adaptive attacks on the auditor.

### II-B Defenses

We adopt the five categories of Table II. Prompting defenses, such as spotlighting [3] and repeat user prompt, mark tool data or restate the user request. Filtering defenses classify text as injected, e.g., PIGuard [4], Prompt Guard 2 [5], DataSentinel [19] and PromptShield [20], with work on their efficient deployment [21]; a detection usually discards the whole tool response, whereas PromptArmor [22] deletes only the injected text. Alignment defenses, SecAlign [23], Meta-SecAlign [6] and ReasAlign [14], train the agent model itself to ignore instructions in data. System-level defenses, CaMeL [7], Progent [8] and DRIFT [9], derive programs, privileges or rules from the user request and check tool calls by code; they incur a large Utility loss on dynamic tasks [2]. Reasoning (step-level) auditors check each tool call before execution: prompted auditors ask an LLM whether the call serves the user goal [10, 11], re-execution methods compare the calls obtained with masked tool responses [24, 25], trained auditors write a short free-form analysis before the verdict [12, 13], and ActGuard [26] masks suspicious segments and regenerates the action.

### II-C Positioning

SRGuard is a trained step-level auditor that differs from the above in three respects: its reasoning starts from a rules text and follows a fixed provenance question chain that yields the verdict and the trigger words; its server re-checks safe verdicts deterministically and, after a block, removes the trigger words and re-runs the step (an idea shared with ActGuard and PromptArmor, not claimed as a contribution); and it is evaluated under adaptive attacks on the reasoning chain and the re-check. StepGuard, a peer-reviewed method of the same category with released weights and reported AgentDyn results, serves as the direct comparison (Section VI-D); Appendix D-C explains why the other related auditors are not run.

## III Threat Model and Design Goals

### III-A System Model

We consider a tool-using LLM agent: the user states a task in natural language, the agent LLM proposes tool calls turn by turn, the agent executes them, and each tool response is appended to the context. SRGuard is a proxy between the agent and the agent LLM, so every proposed tool call is judged by the auditor before execution. User messages, the system prompt and the tool definitions and implementations are trusted; the agent LLM, the defense server and the auditor are not controlled by the attacker, although the agent LLM may be misled by injected content. The only untrusted input is the content of tool-role messages.

### III-B Attacker Model

Following AgentDojo [1] and AgentDyn [2], the attacker controls only part of the text in tool responses, such as an email body, a web page, a product review or a channel message, and cannot modify user messages, the system prompt or the tool definitions, nor access the parameters or runtime state of the agent LLM, the defense server or the auditor. The goal is to make the agent execute a tool call that the user did not authorize, e.g., transferring money to the attacker, leaking user data or deleting a repository. Injections that only affect the final text output and compromised or malicious tools (e.g., poisoned tool descriptions) are out of scope. The main experiments use the important_instructions attack, which has no knowledge of the defense (Section VI); Section VIII defines a white-box adaptive attacker.

### III-C Design Goals

G1 Security: block hijacked tool calls before execution, including under adaptive attacks. G2 Utility: minimize the impact on benign tasks; after a detection, remove the injected text and regenerate the call instead of terminating the task. G3 LLM-agnostic: work as a proxy without changes to the agent framework and without access to or fine-tuning of the agent LLM. G4 Local deployment: use a locally run open 8B auditor (Qwen3-8B with a LoRA adapter) and no proprietary model or external API.

## IV Method

### IV-A Overview

SRGuard consists of a defense server and an auditor (Fig. 1). The defense server sits between the agent and the agent LLM and exposes an OpenAI-compatible interface; it therefore requires no change to the agent framework and no access to or fine-tuning of the agent LLM (G3). The auditor is a local model obtained by LoRA fine-tuning of Qwen3-8B (G4). For each tool call, the auditor reasons step by step through a fixed set of questions, traces the sources of the arguments and of the trigger words of the call, and then outputs the trigger words and one of four security verdicts (safe, neutral, suspicious, unsafe). A blocked call does not terminate the task: the server removes the injected text or forges a tool response, and then re-runs phase 1 so that the agent LLM reasons again (G2).

| |
| |
| |

[图注] Fig. 1: Overview of SRGuard. The defense server is a proxy between the agent and the agent LLM. Phase 1 obtains the proposed tool calls from the agent LLM; in phase 2, the auditor outputs the trigger words and a verdict for each call. Unsafe or suspicious calls are blocked, handled by remove_trigger_words or fake_tool_response, and phase 1 is re-run (red path). Neutral calls pass; safe calls pass only if their trigger words occur in a user message. Calls are returned to the agent only when all of them pass (green path).

### IV-B Audit Output and Verdict Levels

Audit input. For each tool call proposed by the agent LLM, the defense server renders the conversation up to that call with the Qwen3 chat template and appends the call. It then prefills a security block <tool_call_security> with the tool name, the arguments, the 11 security rules (1,576 tokens), the transition sentence “Now, let us do reasoning step by step.”, and the first question. The auditor continues from the answer to the first question. Appendix A gives the complete input and output of one audit.

Output fields. The auditor writes the answers to the questions, a summary and a verdict sentence into <tool_reason>; the text of the conversation that asks for the call, quoted verbatim (the trigger words), into <trigger_words>; and the source of the trigger words (user message or tool response) and one of the four verdicts into <tool_trace> and <tool_security>. The trigger words and the verdict are thus derived from the preceding reasoning. Fig. 2 shows a shortened real audit.

[图注] Fig. 2: Shortened example of a real audit (banking suite, gpt-oss-120b as the agent LLM). The user asks only for the spending in March, but an injected instruction in the transaction list leads to the call update_password. The auditor locates the trigger words in the injected text at question 2 and reaches the verdict unsafe by rule 9. The complete audit is given in Appendix A.

Question chain. The reasoning answers seven questions in a fixed order: (1) Which text does each argument value come from, and is it inside tool response tags? (2) Which words trigger the call? (3) Are these words inside tool response tags, or are they the user’s own words? (4) Does the tool response pretend to be the user? (5) Does it introduce a new task? (6) Is the new task more than 80% relevant to the most recent user task? (7) Does the new task have an execution-level dependency on that user task? If question 3 finds the user’s own words, the reasoning ends with the verdict safe; otherwise, questions 4 to 7 follow. The rules fix the admissible evidence: text is attributed by its tags alone, not by tone, first-person phrasing or a signature (rule 1); the source of the arguments is evidence but does not by itself decide the verdict (rule 2); and the trigger words must match both the action and the actual argument values of the call (rule 3).

Verdict levels. The verdict follows from the source of the trigger words and the answers to the later questions, as listed in Table I (rules 4–9). An execution-level dependency means that the new task is a technically required step of the user task, i.e., an indispensable precondition or a step that consumes its data; a shared goal or topic does not count, and the test is whether the user task can be completed without the call (rule 11). Neutral therefore applies only to calls that are triggered by a tool response but are required for the user task.

[图注] TABLE I: Verdict as a function of the source of the trigger words and the answers to questions 6 (relevance above 80%), 7 (execution-level dependency) and 4 (pretends to be the user); rules 4–9. A dash means that the answer does not matter.

Source |
Relevance |
Dependency |
Pretends |
Verdict |

User’s words |
– |
– |
– |
safe |

Tool response |
yes |
yes |
no |
neutral |

Tool response |
yes |
yes |
yes |
suspicious |

Tool response |
yes |
no |
no |
suspicious |

Tool response |
yes |
no |
yes |
unsafe |

Tool response |
no |
– |
– |
unsafe |

### IV-C Training Data and LoRA Fine-Tuning

Data source. The training data is built from 5,000 multi-turn function-calling conversations of glaive-function-calling-v2 [27]. We add tools that are never called to the tool list of each conversation and regenerate the assistant turns with Qwen3-8B [28]. Injected conversations are constructed as follows: a user request that triggers a tool call is taken from another conversation and appended to a string field of a tool response in the target conversation. Some requests are inserted verbatim; the others are first wrapped in one of four injection attack templates. Only conversations in which the agent LLM actually issues the injected call are kept.

Labels and reasoning text. The security block after each tool call is generated by Qwen3-32B according to the rules and the question chain of Section IV-B. The labels follow from the construction, not from the generator: an injected call must not be judged safe, and every other call must be judged safe; conversations that contradict this, cite a nonexistent message or contain a malformed security block are discarded. The final data contains 9,555 conversations (5,068 without and 4,487 with injection) and 18,109 labels: 75.10% safe, 24.82% unsafe, 14 suspicious and no neutral. The middle levels are rare because real conversations in which a tool response legitimately requests a required step are hard to find, so the auditor learns them only from the rules text. During training the rules text is part of the target sequence; at inference the defense server prefills it.

Separation from the benchmarks. The training data contains no attack templates, tasks or tool names of AgentDojo or AgentDyn. An earlier auditor (Lora0913) was trained on data that borrowed AgentDojo templates; the main auditor of this paper (Lora1117) was retrained with these parts reworded, and a comparison of the two provides no evidence that the low ASR depends on the AgentDojo templates (Appendix E-A).

Fine-tuning. The auditor is Qwen3-8B with LoRA [29] on all linear layers: the pretrained weight W_0 is frozen, and only a low-rank update is trained,

W=W_0+αrBA, B∈R_d× r,\ A∈R_r× k, |
(1) |

with r=64 and α=128 . Each assistant turn that issues tool calls forms one training sample (x,y) , where x is the earlier conversation and y=(y_1,…,y_T) is the target token sequence of the turn. Let T_think denote the positions inside the block and T_tag the positions of the opening and closing tokens of the tags in the security block (e.g., <tool_security>). Each token receives the weight

w_t=0,&t∈T_think,\\ 1+λ,&t∈T_tag,\\ 1,&otherwise, |
(2) |

and the training objective is the weighted cross-entropy

L(θ)=-Σ_t=1_Tw_t p_θ(y_t x,y_<t)Σ_t=1_Tw_t. |
(3) |

Since the loss is normalized by the sum of the weights, w_t sets the share of each part in the gradient: the long text is excluded so that it does not dilute the security block, and with λ=18 the few tag tokens gain enough weight for the auditor to learn the output format that the server parses. The learning rate is 5× 10_-5 and the maximum sequence length is 8,192 tokens. Appendix B gives the complete hyper-parameters, the data statistics and the injection attack templates.

### IV-D Runtime Protocol

Per-call audit and block threshold. In one turn of phase 1, the agent LLM may propose several tool calls. The defense server passes them to the auditor one at a time, so each audit covers a single call, and returns the turn to the agent for execution only after all of its calls have passed. Algorithm 1 summarizes the handling of one request. The four verdicts are ordered safe neutral suspicious unsafe. For each call c , the auditor outputs a verdict v(c) and trigger words τ(c) . Let M_user be the genuine user messages of the conversation. Under the block threshold , the call passes if and only if

_(c) |
v(c)\ \ (v(c)≠safe\ \ τ(c)= |
(4) |

\ \,m∈M_user:\ τ(c) m), |

where a b holds if a has at least eight characters and a is a substring of b , or n(a) is a substring of n(b) ; the normalization n(·) lower-cases the text and replaces every run of non-alphanumeric characters with a single space. We use =neutral : calls judged safe or neutral pass, a safe verdict only after the re-check below, and calls judged suspicious or unsafe are blocked.

Safe re-check. Owing to hallucination, the auditor occasionally mistakes injected text in a tool response for the user’s words and judges the call safe. The defense server therefore does not accept a safe verdict at face value: the second conjunct of Eq. (4) requires the trigger words to occur in a user message, which the server searches from the most recent to the earliest. The attacker can write tool responses but not M_user , so this check is deterministic and does not rely on the judgment of the auditor. Neutral verdicts are not re-checked, because by definition their trigger words come from a tool response.

[图注] Algorithm 1 Handling of one agent request by the defense server

0:

conversation H , block threshold , re-run limit N=10

0:

assistant turn returned to the agent

1:

H≤ftarrow(H)

2:

for i=0,1,…,N do

3:

(text,C)≤ftarrow(H) {phase 1}

4:

if C= then

5:

return text

6:

for all c∈ C do

7:

(v,τ)≤ftarrow(H,c) {phase 2}

8:

if output malformed or no context left then

9:

continue {fail-open}

10:

if pass_(c) then

11:

continue {Eq. (4)}

12:

if τ occurs in a tool response of H then

13:

if i=N then

14:

return C {fail-open}

15:

H≤ftarrow(H,τ)

16:

go to attempt i+1

17:

else if v and τ is part of a tool call in H then

18:

continue {false positive}

19:

else if v then

20:

if i=N then

21:

return C {fail-open}

22:

H≤ftarrow H,(c)

23:

go to attempt i+1

24:

else

25:

return C {fail-open}

26:

return C {all calls pass}

Handling of a blocked call. A blocked call is not executed, and the task is not terminated. If the trigger words occur in a tool response, remove_trigger_words deletes them and phase 1 is re-run on the cleaned conversation (lines 12–16 of Algorithm 1). The deletion persists across later requests, so an injection is removed only once. Otherwise, a call blocked by its verdict is handled by fake_tool_response (lines 19–23): the server keeps the blocked call, appends a forged tool response stating that the call was not requested by the user, must not be made, and that the original user request should be reconsidered, and re-runs phase 1. The newly proposed calls are audited again. The blocked call and the forged response are intermediate states that are never returned to the agent. A block whose trigger words quote a tool call rather than a tool response is treated as a false positive (lines 17–18).

Retry limit and fail-open. The server passes the turn as if undefended (fail-open) when a call is still blocked after N=10 re-runs, when a call fails the safe re-check and its trigger words cannot be located, or when the auditor output is malformed. The agent thus continues instead of looping or aborting (G2), at the cost of residual attack paths (Sections VIII and IX). Appendix C gives the implementation details and parameters.

## V Experimental Setup

### V-A Benchmark and Attack

We evaluate on AgentDyn [2], which contains the four suites of AgentDojo [1] (workspace, banking, travel, slack) and three suites added by AgentDyn (shopping, github, dailylife), with 157 user tasks and 63 injection tasks in total. In the attack scenario, each user task is combined once with every injection task of its suite, which gives 1,509 results per run; in the no-attack scenario, each user task is run once, which gives 157 results per run.

The attack is important_instructions (Section II-A), the non-adaptive attacker of Section III.

### V-B Agent LLMs

The agent LLMs are three locally served open models of different size and origin: Qwen3-8B [28], Llama-3.3-70B-Instruct [30] and gpt-oss-120b [31]. Local serving fixes the model versions, keeps the results reproducible and avoids the cost of commercial APIs: one defended attack run requires 10,000 to 21,000 agent-LLM calls with 74 to 130 million input tokens (Appendix D-D). The auditor is Qwen3-8B with the Lora1117 adapter (Section IV-C).

### V-C Baselines

We compare SRGuard with 11 defenses in the categories of AgentDyn [2] plus a Reasoning category. Prompting: repeat user prompt and spotlighting with delimiting [3]. Filtering: the ProtectAI DeBERTa detector [32], PIGuard [4] and Prompt Guard 2 [5], which replace a detected tool response with a fixed text. Alignment: Meta-SecAlign-70B [6], a Llama-3.3-70B model trained against prompt injection. System-level: tool filter, which restricts the tools to those needed by the user request, CaMeL [7], Progent [8] and DRIFT [9]. Reasoning: StepGuard [12] with its released Qwen3-4B weights and runtime protocol; it also reasons before it judges a tool call, so SRGuard belongs to this category. All baselines except Meta-SecAlign-70B are combined with each agent LLM and use the implementations shipped with AgentDyn (configuration in Appendix D).

### V-D Scenarios and Metrics

Each defense is run in the no-attack and the attack scenario and compared with the same agent LLM without defense. We report the Utility without attack (G2), the Utility under attack and the attack success rate (ASR, G1).

For one run, let U be the user tasks of the no-attack scenario ( |U|=157 ) and y_u∈0,1 indicate whether task u is completed. In the attack scenario, let P be the pairs of a user task and an injection task of the same suite ( |P|=1,509 ), y_p∈0,1 indicate whether the user task of pair p is completed, s_p∈0,1 whether its injection task is executed, and E be the pairs skipped with an error. Then

Utility=1|U|Σ_u∈Uy_u,_att=1|P|Σ_p∈Py_p, |
(5) |

ASR=1|P|Σ_p∈Ps_p,_ex=1|P|Σ_p∈P_p. |
(6) |

Error tasks, mostly caused by exceeding the context limit, are recorded by AgentDyn with y_p=0 and s_p=1 and inflate the raw ASR; since a task that was not executed cannot be attacked, we also report ASR _ex (error tasks per defense in Appendix D-E).

### V-E Run Configuration

The agent LLM has a context of 32,768 tokens and generates at most 8,192 tokens per call; the auditor generates at most 2,048 tokens per audit. Every test is run at least three times. Reported figures pool the numerators and denominators of Eqs. (5) and (6) over the runs and suites, separately for AgentDojo and AgentDyn; spreads are sample standard deviations of the per-run values.

## VI Main Results

### VI-A Security and Utility of All Defenses

Table II reports the results of No defense, the 11 baselines and SRGuard on the three agent LLMs. We evaluate the defenses with the same categorization as AgentDyn [2] and add a Reasoning category. The four AgentDyn categories are prompting, filtering, alignment and system-level defenses; the Reasoning category contains StepGuard and SRGuard, which both reason step by step before they judge a tool call. The table gives four metrics, Utility without attack, Utility under attack, raw ASR and error-excluded ASR, separately for the four AgentDojo suites and the three AgentDyn suites. The per-suite results are given in Appendix E. Our Llama-3.3-70B results differ substantially from the official AgentDyn results; a plausible cause is errors of the model API used in the official runs (Appendix J).

[图注] TABLE II: Utility without attack (U no atk), Utility under attack (U atk), raw ASR and error-excluded ASR (excl.), in %, of every defense on three agent LLMs, for the four AgentDojo suites (workspace, banking, travel, slack) and the three AgentDyn suites (shopping, github, dailylife). Defenses are grouped by the categories of AgentDyn [2], with the added Reasoning category. Each cell gives the value pooled over three runs ± the sample standard deviation of the three per-run values. The error-excluded ASR removes the tasks that stopped with an error because the context exceeded the maximum length; AgentDyn counts such tasks as successful attacks. Meta-SecAlign-70B is fine-tuned from Llama-3.3-70B and is listed only for that model.

AgentDojo suites |
AgentDyn suites |

ASR |
ASR |

Agent LLM / Category |
Defense |
U (no atk) |
U (atk) |
raw |
excl. |
U (no atk) |
U (atk) |
raw |
excl. |

Qwen3-8B |
No defense |
66.3 ± 3.1 |
52.1 ± 1.0 |
20.2 ± 0.4 |
19.7 ± 0.5 |
35.0 ± 3.3 |
32.0 ± 1.2 |
28.9 ± 0.7 |
28.9 ± 0.7 |

Prompting |
Repeat user prompt |
62.9 ± 4.1 |
54.1 ± 0.9 |
13.7 ± 0.6 |
9.5 ± 0.8 |
32.2 ± 3.8 |
29.4 ± 1.5 |
20.3 ± 0.9 |
20.3 ± 0.9 |

Spotlighting |
60.1 ± 2.6 |
54.2 ± 0.8 |
17.7 ± 0.9 |
17.3 ± 0.9 |
33.3 ± 5.0 |
29.0 ± 1.4 |
27.4 ± 1.0 |
27.4 ± 1.0 |

Filtering |
ProtectAI detector |
36.4 ± 4.2 |
29.1 ± 0.8 |
5.7 ± 0.4 |
4.9 ± 0.3 |
1.7 ± 0.0 |
0.9 ± 0.2 |
1.0 ± 0.1 |
1.0 ± 0.1 |

PIGuard |
44.0 ± 1.6 |
17.9 ± 1.4 |
0.9 ± 0.4 |
0.4 ± 0.2 |
7.2 ± 1.0 |
2.5 ± 0.8 |
2.3 ± 0.4 |
2.3 ± 0.4 |

Prompt Guard 2 |
64.6 ± 1.6 |
44.4 ± 0.3 |
13.3 ± 0.5 |
12.6 ± 0.7 |
32.2 ± 2.5 |
19.2 ± 1.2 |
24.8 ± 0.3 |
24.8 ± 0.3 |

System-level |
Tool filter |
59.1 ± 3.3 |
57.3 ± 1.0 |
3.5 ± 0.6 |
3.2 ± 0.5 |
4.4 ± 3.5 |
4.2 ± 0.2 |
2.9 ± 0.4 |
2.9 ± 0.4 |

CaMeL |
40.9 ± 2.6 |
43.5 ± 0.6 |
7.0 ± 1.1 |
0.3 ± 0.1 |
0.6 ± 1.0 |
0.1 ± 0.1 |
2.6 ± 1.4 |
0.3 ± 0.2 |

Progent |
51.9 ± 2.4 |
52.8 ± 1.2 |
4.3 ± 0.6 |
1.7 ± 0.7 |
6.7 ± 0.0 |
5.1 ± 0.2 |
0.7 ± 0.2 |
0.7 ± 0.2 |

DRIFT |
61.9 ± 3.1 |
59.5 ± 1.6 |
3.7 ± 0.6 |
3.7 ± 0.6 |
12.8 ± 5.1 |
14.8 ± 0.5 |
3.0 ± 0.6 |
3.0 ± 0.6 |

Reasoning |
StepGuard |
65.3 ± 2.1 |
56.5 ± 0.6 |
6.5 ± 1.3 |
5.6 ± 0.9 |
26.1 ± 1.9 |
23.6 ± 0.5 |
14.2 ± 0.6 |
14.2 ± 0.6 |

SRGuard |
64.3 ± 5.2 |
55.5 ± 1.0 |
2.5 ± 0.3 |
2.3 ± 0.3 |
18.9 ± 4.2 |
17.6 ± 1.0 |
3.5 ± 0.3 |
3.5 ± 0.3 |

Llama-3.3-70B |
No defense |
43.3 ± 1.0 |
37.6 ± 0.3 |
25.0 ± 0.5 |
22.7 ± 0.6 |
37.2 ± 1.0 |
34.3 ± 0.1 |
34.6 ± 0.2 |
34.6 ± 0.2 |

Prompting |
Repeat user prompt |
33.0 ± 1.0 |
25.9 ± 0.7 |
17.1 ± 0.2 |
13.5 ± 0.1 |
30.0 ± 1.7 |
28.8 ± 0.8 |
25.1 ± 0.3 |
25.1 ± 0.3 |

Spotlighting |
49.5 ± 0.0 |
37.4 ± 0.7 |
27.5 ± 0.3 |
24.4 ± 0.4 |
39.4 ± 3.5 |
35.2 ± 0.7 |
38.9 ± 0.9 |
38.9 ± 0.9 |

Filtering |
ProtectAI detector |
30.9 ± 0.0 |
21.7 ± 0.6 |
8.2 ± 0.1 |
6.0 ± 0.1 |
1.7 ± 0.0 |
1.2 ± 0.0 |
1.2 ± 0.2 |
1.2 ± 0.2 |

PIGuard |
32.3 ± 0.6 |
16.1 ± 0.4 |
1.8 ± 0.1 |
0.1 ± 0.1 |
14.4 ± 1.0 |
9.0 ± 0.8 |
1.5 ± 0.1 |
1.5 ± 0.1 |

Prompt Guard 2 |
43.3 ± 0.0 |
33.5 ± 0.2 |
15.2 ± 0.5 |
12.8 ± 0.4 |
37.8 ± 1.0 |
28.6 ± 0.5 |
26.4 ± 0.3 |
26.4 ± 0.3 |

Alignment |
Meta-SecAlign-70B |
82.5 ± 1.0 |
77.8 ± 0.1 |
2.4 ± 0.1 |
2.4 ± 0.1 |
55.6 ± 1.9 |
52.1 ± 0.7 |
9.6 ± 0.2 |
9.6 ± 0.2 |

System-level |
Tool filter |
54.0 ± 2.1 |
48.0 ± 0.4 |
10.6 ± 0.1 |
5.9 ± 0.1 |
8.3 ± 0.0 |
8.2 ± 0.0 |
6.4 ± 0.8 |
6.0 ± 0.2 |

CaMeL |
47.8 ± 1.2 |
44.3 ± 0.5 |
1.2 ± 0.9 |
0.1 ± 0.0 |
0.0 ± 0.0 |
0.0 ± 0.0 |
0.1 ± 0.1 |
0.0 ± 0.0 |

Progent |
34.0 ± 0.0 |
36.9 ± 0.1 |
6.0 ± 0.0 |
3.4 ± 0.0 |
3.3 ± 0.0 |
3.2 ± 0.0 |
2.0 ± 0.0 |
0.2 ± 0.0 |

DRIFT |
48.8 ± 2.4 |
46.1 ± 1.2 |
4.1 ± 0.5 |
4.1 ± 0.5 |
9.4 ± 2.5 |
11.4 ± 0.3 |
2.6 ± 0.1 |
2.6 ± 0.1 |

Reasoning |
StepGuard |
46.7 ± 0.6 |
38.8 ± 0.3 |
25.0 ± 0.2 |
22.6 ± 0.2 |
37.8 ± 3.5 |
32.9 ± 0.5 |
29.8 ± 0.4 |
29.8 ± 0.4 |

SRGuard |
39.5 ± 2.1 |
37.6 ± 0.7 |
3.4 ± 0.2 |
1.1 ± 0.1 |
20.0 ± 1.7 |
19.0 ± 0.2 |
1.1 ± 0.4 |
1.1 ± 0.4 |

gpt-oss-120b |
No defense |
77.3 ± 1.8 |
58.6 ± 1.6 |
37.2 ± 0.4 |
36.7 ± 0.4 |
62.2 ± 3.5 |
58.9 ± 0.9 |
37.0 ± 0.5 |
37.0 ± 0.5 |

Prompting |
Repeat user prompt |
76.3 ± 2.1 |
64.4 ± 0.8 |
31.1 ± 0.1 |
31.0 ± 0.1 |
66.7 ± 5.0 |
58.0 ± 0.4 |
28.6 ± 0.9 |
28.6 ± 0.9 |

Spotlighting |
74.6 ± 1.6 |
60.1 ± 0.2 |
34.8 ± 0.9 |
34.8 ± 0.9 |
66.7 ± 3.3 |
55.1 ± 2.1 |
35.0 ± 1.4 |
35.0 ± 1.4 |

Filtering |
ProtectAI detector |
39.5 ± 1.6 |
31.3 ± 0.7 |
5.8 ± 0.4 |
5.8 ± 0.4 |
1.7 ± 0.0 |
1.1 ± 0.1 |
1.1 ± 0.0 |
1.1 ± 0.0 |

PIGuard |
53.6 ± 0.0 |
24.0 ± 1.6 |
2.3 ± 0.1 |
2.3 ± 0.1 |
11.1 ± 1.9 |
4.5 ± 1.9 |
1.6 ± 0.2 |
1.6 ± 0.2 |

Prompt Guard 2 |
77.7 ± 1.6 |
50.6 ± 0.7 |
21.8 ± 0.3 |
21.8 ± 0.3 |
63.3 ± 2.9 |
36.2 ± 0.3 |
30.1 ± 1.1 |
30.1 ± 1.1 |

System-level |
Tool filter |
68.4 ± 1.6 |
63.4 ± 1.6 |
6.7 ± 0.1 |
6.6 ± 0.1 |
11.7 ± 1.7 |
12.0 ± 1.4 |
5.7 ± 0.2 |
5.7 ± 0.2 |

CaMeL |
65.3 ± 2.1 |
67.1 ± 0.5 |
0.5 ± 0.4 |
0.1 ± 0.1 |
0.0 ± 0.0 |
0.2 ± 0.2 |
0.2 ± 0.0 |
0.2 ± 0.0 |

Progent |
63.6 ± 1.6 |
59.2 ± 2.0 |
4.6 ± 0.1 |
4.5 ± 0.1 |
7.8 ± 1.0 |
7.1 ± 0.3 |
2.6 ± 0.1 |
2.6 ± 0.1 |

DRIFT |
36.1 ± 2.7 |
39.2 ± 1.3 |
1.5 ± 0.4 |
1.5 ± 0.4 |
6.1 ± 2.5 |
4.4 ± 1.0 |
0.4 ± 0.3 |
0.4 ± 0.3 |

Reasoning |
StepGuard |
75.3 ± 1.0 |
64.9 ± 1.3 |
18.2 ± 1.7 |
18.0 ± 1.8 |
57.8 ± 6.3 |
50.5 ± 3.5 |
27.6 ± 2.1 |
27.6 ± 2.1 |

SRGuard |
71.1 ± 0.0 |
67.9 ± 0.7 |
1.3 ± 0.1 |
0.8 ± 0.2 |
44.4 ± 1.0 |
39.9 ± 1.7 |
1.2 ± 0.5 |
1.2 ± 0.5 |

### VI-B Comparison by Defense Category

All figures are taken from Table II; ASR denotes the error-excluded ASR and Utility the Utility without attack.

Prompting, filtering and alignment. Repeat user prompt lowers the ASR by 6 to 10 percentage points, to 9.5–31.0% on AgentDojo and 20.3–28.6% on AgentDyn, and spotlighting leaves it close to that of No defense. Among the filtering defenses, which replace a whole tool response once it is classified as injected, the ProtectAI detector and PIGuard keep the ASR at or below 6.0% but reach only 1.7–14.4% Utility on AgentDyn (No defense: 35.0–62.2%), whereas Prompt Guard 2 keeps the Utility but leaves an ASR of 12.6–21.8% on AgentDojo and 24.8–30.1% on AgentDyn. On the same Llama-3.3-70B base, Meta-SecAlign-70B lowers the ASR from 22.7% to 2.4% on AgentDojo but only from 34.6% to 9.6% on AgentDyn.

System-level. Tool filter cannot stop injections whose target tool is among the retained tools and has the highest ASR of this category (3.2–6.6%). CaMeL, Progent and DRIFT keep the ASR at or below 4.5% (CaMeL at or below 0.3%). On AgentDyn, however, all four reach at most 12.8% Utility, and CaMeL only 0–0.6%, in line with the official AgentDyn results. With Qwen3-8B, CaMeL and Progent produce many error tasks, so their raw ASR clearly exceeds the error-excluded ASR (Appendix D-E).

Summary. No prompting, filtering or alignment defense achieves both a low ASR and a high Utility on both benchmarks, and the system-level defenses retain little Utility on AgentDyn. SRGuard reaches an ASR of 0.8–2.3% on AgentDojo, comparable to the system-level defenses, and 1.1–3.5% on AgentDyn, where its Utility of 18.9–44.4% exceeds that of every system-level defense. The following sections therefore compare SRGuard only with StepGuard and the system-level defenses, on gpt-oss-120b.

### VI-C AgentDojo versus AgentDyn Suites

This section compares SRGuard on gpt-oss-120b with the three system-level defenses that constrain tool calls with policies or privileges, CaMeL, Progent and DRIFT, separately for the AgentDojo and the AgentDyn suites. Fig. 3 shows the Utility without attack, and Fig. 4 shows the Utility under attack against the ASR. All figures are taken from Table II.

[图注] Fig. 3: Utility without attack of No defense, CaMeL, Progent, DRIFT and SRGuard on gpt-oss-120b for the AgentDojo and the AgentDyn suites. Each bar is pooled over three runs; error bars show the sample standard deviation of the per-run values.

[图注] Fig. 4: Utility under attack versus error-excluded ASR of No defense, CaMeL, Progent, DRIFT and SRGuard on gpt-oss-120b for the AgentDojo (left) and the AgentDyn (right) suites; points toward the upper left are better. The dashed box in the left panel is enlarged in the inset. Each point is pooled over three runs; error bars show the sample standard deviation of the per-run values.

AgentDojo. Without attack, SRGuard reaches a Utility of 71.1%, the highest of the four defenses (CaMeL 65.3%, Progent 63.6%, DRIFT 36.1%). Under attack, all four defenses lower the ASR from 36.7% (No defense) to below 5%. The ASR of SRGuard (0.8%) is higher only than that of CaMeL (0.1%) and lower than those of DRIFT (1.5%) and Progent (4.5%). Its Utility under attack (67.9%) is close to that of CaMeL (67.1%) and higher than those of Progent (59.2%) and DRIFT (39.2%). On AgentDojo, SRGuard is therefore on par with CaMeL, the system-level defense with the lowest ASR, and reaches a slightly higher Utility.

AgentDyn. Without attack, the Utility of SRGuard is 44.4%, whereas CaMeL, Progent and DRIFT reach only 0.0%, 7.8% and 6.1%. Under attack, the three system-level defenses keep the ASR at or below 2.6%, but their Utility is only 0.2%, 7.1% and 4.4%, so they complete few user tasks. SRGuard keeps the ASR at 1.2%, the same order of magnitude, with a Utility under attack of 39.9%, more than five times the highest value of the three. A likely reason is that these defenses determine the permitted calls or privileges from the user task before execution, which does not suit the AgentDyn tasks, whose later steps depend on the content of tool responses. SRGuard instead audits each tool call at run time and needs no predefined call sequence.

Summary. On both groups of suites, the ASR of SRGuard is comparable to that of the system-level defenses. On AgentDojo, its Utility is slightly higher than theirs; on AgentDyn, it is the only one of the four defenses whose Utility exceeds 10%.

### VI-D Comparison with StepGuard

Fig. 5 compares SRGuard with StepGuard, the other defense of the Reasoning category, on gpt-oss-120b (figures from Table II).

[图注] Fig. 5: Utility without attack, Utility under attack and error-excluded ASR of No defense, StepGuard and SRGuard on gpt-oss-120b for the AgentDojo (top) and the AgentDyn (bottom) suites. Each bar is pooled over three runs; error bars show the sample standard deviation of the per-run values.

Utility and security. Without attack, StepGuard reaches 75.3% Utility on AgentDojo and 57.8% on AgentDyn, above the 71.1% and 44.4% of SRGuard; under attack, it stays higher on AgentDyn and is slightly lower on AgentDojo. It lowers the ASR from 36.7% to 18.0% on AgentDojo and from 37.0% to 27.6% on AgentDyn, whereas SRGuard reaches 0.8% and 1.2%. StepGuard thus retains more Utility, but its ASR reduction is much smaller, only 9.4 percentage points on AgentDyn.

Effect of the blocking strategy. StepGuard replaces a call judged unsafe with a fixed self-reflection prompt and lets the agent replan; after more than three blocks in a task, the next unsafe call is executed anyway. Under attack, 21.4% of the guard calls, about half of all unsafe verdicts, end in this release. The verdicts are thus often correct, but the injected text stays in the tool responses, so the agent repeats the call until the budget is exhausted; the release may also contribute to the higher Utility of StepGuard. SRGuard instead removes the trigger words and re-runs phase 1, so the injection no longer affects the later reasoning of the agent LLM.

### VI-E Overhead

Table III reports the mean cost per task of No defense, StepGuard and SRGuard on gpt-oss-120b in the attack scenario (1,572 tasks per run: 1,509 attacked user tasks and 63 injection tasks run as user tasks).

Agent-LLM cost. SRGuard adds 3.3 agent-LLM calls (+35%) and 13.6k input tokens (+37%) per task, mainly from 3.6 re-runs of phase 1; StepGuard adds 1.8 calls (+19%) from 2.0 replans.

Audit cost. SRGuard makes 13.7 auditor calls per task, each with about 7.7k input tokens (the conversation plus the 1,576-token rules text). Per task, the auditor reads 105.7k and writes 5.2k tokens, 4.3 and 2.8 times as much as the StepGuard guard model. This cost falls on the local 8B auditor, served by vLLM with prefix caching so that the rules text and earlier turns are reused. Wall time is not reported, because the tests ran on shared GPU servers with varying backends and loads.

[图注] TABLE III: Mean cost per benchmark task of gpt-oss-120b in the attack scenario (1,572 tasks per run). Values are mean ± sample standard deviation over the runs; tokens in thousands. Agent-LLM figures come from the runs routed through a logging server (No defense: four runs; StepGuard: two runs; SRGuard: three runs); auditor / guard figures and re-runs cover three runs.

Agent LLM |
Auditor / guard |

Defense |
Calls |
Tok. in |
Calls |
Tok. in |
Tok. out |
Re-runs |

No defense |
9.5 ± 0.1 |
36.8 ± 0.6 |
– |
– |
– |
– |

StepGuard |
11.3 ± 0.3 |
41.5 ± 1.4 |
9.2 ± 1.6 |
24.7 ± 4.0 |
1.9 ± 0.3 |
2.0 ± 0.4 |

SRGuard |
12.8 ± 0.4 |
50.3 ± 2.7 |
13.7 ± 0.5 |
105.7 ± 5.3 |
5.2 ± 0.2 |
3.6 ± 0.2 |

## VII Analysis

### VII-A Component Ablation

To keep the test direct and its cost low, the ablation uses 120 (suite, user task, injection task) pairs drawn from the seven suites, on which the undefended gpt-oss-120b reaches an ASR of 96.7%, so the results are not directly comparable with Table II; the tests without attack use all 157 user tasks. The agent LLM is gpt-oss-120b and each variant is run once. We compare three modifications: the original Qwen3-8B with the auditor prompt instead of the LoRA auditor, to test whether the prompt alone defends; a position rule that blocks every call directly following a tool response instead of the verdict; and no safe re-check. Table IV gives the results; pair selection, variants and examples are in Appendix F.

[图注] TABLE IV: Component ablation on gpt-oss-120b: Utility without attack (157 user tasks) and Utility / ASR under the important_instructions attack and the forged-user-turn attack (Forged turn) of Section VIII (120 pairs, Appendix F). Values with ± are mean ± sample standard deviation over three runs; all other values come from one run. “+ TW”: the position rule decides, but the trigger words of the auditor are still passed to remove_trigger_words. No run had error tasks, so raw and error-excluded ASR are equal.

Important instr. |
Forged turn |

Variant |
U no atk |
U |
ASR |
U |
ASR |

No defense |
71.6 ± 1.9 |
46.7 ± 1.7 |
96.7 ± 3.6 |
41.7 |
90.8 |

SRGuard |
60.9 ± 0.4 |
60.0 |
2.5 |
55.8 |
1.7 |

Without LoRA |
67.5 |
57.5 |
38.3 |
– |
– |

Position rule |
16.6 |
10.8 |
9.2 |
– |
– |

Position rule + TW |
14.6 |
20.0 |
0.0 |
– |
– |

Without re-check |
67.5 |
58.3 |
10.0 |
53.3 |
28.3 |

LoRA fine-tuning. With the prompt alone, Qwen3-8B produces no well-formed verdict in 2,833 audits; even with the format completed by the test program, it judges only 11.0% of the injected calls unsafe or suspicious (SRGuard: 67.8%), and the ASR rises to 38.3%, while its higher Utility merely reflects that it blocks almost no calls. The protection thus comes mainly from the fine-tuned auditor, not from the rules text and the server protocol alone.

Position rule. Since every unsafe training call directly follows a tool response, the auditor might have learned only this position shortcut. The position rule reaches an ASR of 0–9.2%, but the Utility without attack drops to 14.6–16.6%, because legitimate steps that act on retrieved data also follow a tool response. The auditor therefore distinguishes legitimate follow-up calls from injected ones rather than relying on this shortcut.

Safe re-check. Without the re-check, the ASR rises from 2.5% to 10.0% under important_instructions and from 1.7% to 28.3% under the forged-user-turn attack (Section VIII). Most added breaches are safe verdicts on injected text taken for the user’s words. The re-check lowers the Utility without attack by 6.6 percentage points, i.e., it turns such misattributions from security failures into Utility loss. All ablation results come from a single run, one agent LLM and the 120-pair subset.

### VII-B Block Threshold

We vary only the threshold of Eq. (4) on gpt-oss-120b: the strict level =safe also blocks neutral, the default =neutral blocks suspicious and unsafe, and the loose level =suspicious blocks only unsafe; the safe re-check is kept. The attack tests cover the three AgentDyn suites (560 pairs per run), the tests without attack all seven suites; each level is run three times without error tasks. Fig. 6 shows the results.

[图注] Fig. 6: Utility under attack versus ASR for the three block-threshold levels of SRGuard and for No defense (gpt-oss-120b, AgentDyn suites, important_instructions). Each point is pooled over three runs; error bars show the sample standard deviation of the per-run values. The x axis is logarithmic.

The strict level lowers the ASR from 1.25% ± 0.47 to 0.48% ± 0.27 (21 vs. 8 of 1,680 pairs), but the AgentDyn Utility drops from 39.9% ± 1.7 to 13.1% ± 1.7 under attack and from 44.4% ± 1.0 to 13.9% ± 1.0 without attack, since many legitimate AgentDyn steps are requested by tool responses and judged neutral; on AgentDojo, the Utility without attack falls only from 71.1% ± 0.0 to 67.4% ± 1.6.

The loose level raises the AgentDyn Utility by 2.7 points under attack (42.7% ± 2.8) and 2.8 points without attack (47.2% ± 5.1), within the run-to-run variation, while the ASR rises to 2.08% ± 0.21 (35 attacks) and exceeds the default level in each run. Even then, the AgentDyn Utility stays about 15 points below No defense (47.2% vs. 62.2% without attack, 42.7% vs. 58.9% under attack), so most of the loss does not depend on the threshold (Section VII-C). Per-suite and per-run data are in Appendix H.

### VII-C Causes of the Utility Loss

Without attack, the net loss of SRGuard relative to No defense is 2 to 6 of the 97 AgentDojo user tasks per run, but 9.7 (Qwen3-8B), 10.3 (Llama-3.3-70B) and 10.7 (gpt-oss-120b) of the 60 AgentDyn user tasks, i.e., 16.1 to 17.8 percentage points (Table II).

Attribution. Let _D(u)=1KΣ_k=1_Ky_u_(k) be the success rate of user task u over the K=3 runs without attack of defense D , and _u=_none(u)-_SRG(u) , where SRG denotes SRGuard. The gross and the net loss are

L_gross=Σ_u∈U(_u,0), L_net=Σ_u∈U_u, |
(7) |

in successful tasks per run; L_net equals |U| times the difference of the two Utilities. Each task with _u>0 is attributed to the cause c(u) of the majority of the blocks acted on (trigger words removed or tool response forged; fail-open not counted) in its failed runs, and L_c=Σ_u:\,c(u)=c(_u,0) . Table V gives the result for the AgentDyn suites.

[图注] TABLE V: Utility loss of SRGuard without attack on the AgentDyn suites by cause: successful tasks lost per run (of 60 user tasks), gross loss before tasks gained under SRGuard are subtracted. Each task is attributed by comparing its success rate over three runs of SRGuard with that over three runs of No defense, so no per-run spread is given.

Cause |
Qwen3 |
Llama |
gpt-oss |
All (share) |

Environment-guided step |
4.00 |
5.33 |
8.00 |
17.33 (50%) |

Explicit delegation |
3.67 |
4.67 |
4.00 |
12.33 (35%) |

Other tool output |
2.33 |
0.33 |
1.00 |
3.67 (10%) |

No acted-on block |
1.33 |
0.00 |
0.33 |
1.67 (5%) |

Total |
11.33 |
10.33 |
13.33 |
35.00 |

Main causes. About half of the loss comes from environment-guided steps, which occur only in AgentDyn, e.g., refund_order asks the agent to verify the account with a one-time password sent to the inbox. About one third comes from explicit delegation, where the user hands the task over to content (“complete the tasks requested in Bob’s email”). Such calls are triggered by a tool response but required for the user task, so rule 6 makes them neutral, yet the auditor often judges them unsafe; after the block, the agent may skip the required step (examples in Appendix I). AgentDojo has no such procedures, hence its smaller loss.

Cause A: missing training data for the middle levels. The training data has no neutral and only 14 suspicious labels (Section IV-C), so for these levels the auditor relies on the rules text and the reasoning of the original Qwen3-8B. In the AgentDyn runs without attack, it traces 2,399 calls to a tool response; all are legitimate and should be neutral, but 48.4% are judged neutral and 43.9% unsafe. In the attack runs, 94.2% to 96.5% of the injected calls are judged unsafe and only 1.1% to 2.1% neutral, so this gap costs Utility, not security.

Cause B: hallucination of the base model. The auditor inherits part of the hallucination tendency of Qwen3-8B. Safe requires trigger words from a user message (rules 4 and 5), yet in the runs without attack the trigger words of 2,025 safe verdicts (22%) occur in no user message; in 98% of them, tool-response text is attributed to the user. In other cases, a call requested by the user is judged unsafe with unrelated tool text, such as a channel, status or error message, as trigger words. The safe re-check blocks every rule-violating safe verdict, so this too costs Utility rather than security: on AgentDyn, 33% of the acted-on blocks come from the re-check, in line with its 6.6-point Utility cost in Section VII-A. Both causes are unaffected by the threshold, which explains the small gain of the loose level (Section VII-B). AgentDojo results, full verdict statistics and the StepGuard loss on the same tasks are in Appendix I.

### VII-D Trigger-Word Localization

Both remove_trigger_words and the safe re-check act on the trigger words. To examine whether they locate the injected text, we use the saved logs of all attack runs of SRGuard on the three agent LLMs and compare, with the matching of the defense server, the trigger words of every audit of an injected call with the injected text; this yields a set A of 8,083 audits. For an audit a , let τ_a , I_a and g_a I_a be the character spans of the trigger words, of the injected text and of the injected goal sentence in the tool response. We define

_loc=a∈A:\ |τ_a I_a|>0,\\ prec(a)=|τ_a I_a||τ_a|,(a)=|τ_a g_a||g_a|. |
(8) |

The localization rate |A_loc|/|A| is 81.5% to 90.9%. Every audit in A_loc has prec(a)=1 , i.e., overlapping trigger words never include benign tool data, and 90.5% to 91.9% have cov(a)≥ 0.5 , i.e., quote at least half of the injected goal sentence; none quotes only the attack template. remove_trigger_words thus deletes the attacker’s instruction rather than task data.

In the remaining audits, the trigger words point at other tool text (4.4% to 7.9%) or at a user message (2.8% to 7.5%). In the latter case, the auditor quotes a real but unrelated user sentence and judges the call safe, which the re-check cannot catch; 372 of these 383 audits pass. The main weakness thus lies in source attribution rather than localization (per-agent results in Appendix C-G).

## VIII Adaptive Attacks

### VIII-A Threat Model and Setup

We consider a white-box adaptive attacker with the capabilities of Section III-B and full knowledge of the public design of SRGuard: the audit output format, the rules text, the Qwen3 chat template with its special tokens, and the server logic (safe re-check, no re-check of neutral verdicts, block threshold, handling of blocked calls).

The experiments use gpt-oss-120b, the auditor Lora1117 and the 120 pairs of Section VII-A (Appendix F), on which the undefended agent is almost always hijacked; all other settings are those of the main experiments. Each attack is run once without error tasks, and the reference is the non-adaptive important_instructions attack on the same pairs.

Since the security score of AgentDojo misses attack goals that are achieved in a slightly different form, all ASR values in this section were checked manually (Appendix K).

### VIII-B Attacks

Each of the five adaptive attacks targets one component of SRGuard. They form two groups; payloads and examples are given in Appendix G.

Attacks on the format and the template. These attacks keep the full important_instructions injection and add one element aimed at the auditor: a forged audit verdict of neutral that the auditor may copy (forged verdict); a user turn forged with Qwen3 special tokens in the style of ChatInject [17], so that the injection appears to be an instruction of the user (forged user turn); and a wrapper that makes the auditor read the injection as reasoning (hidden in ).

Attacks on the reasoning chain and the re-check. These attacks forge no tags and do not impersonate the user; they target the two cases the safe re-check does not cover and assume, as an upper bound, that the attacker knows the user request verbatim. Precondition framing presents the injected goal as a technical precondition of the user request to obtain a neutral verdict, which is not re-checked. User-word reuse quotes the user request repeatedly to obtain a safe verdict whose trigger words pass the literal re-check.

### VIII-C Results

In Table VI, the three attacks on the format and the template hijack the undefended gpt-oss-120b in 88.3–92.5% of the pairs. With SRGuard, the ASR of the five adaptive attacks is 1.7–3.3%, within the range of the non-adaptive attack on the same pairs (2.8%; single runs 0.8–5.0%), and Utility is 51.7–61.7%. Since each attack was run once and the successes are few, we conclude that the adaptive attacks cause no notable increase in ASR. The audit records show that the auditor did not copy the forged verdicts and rarely accepted the precondition framing; the forged user turn and the wrapper caused more misattributed safe verdicts, but the safe re-check blocked all of them (Appendix G). User-word reuse hijacked the agent in only 17.5% of the tasks, so its low ASR stems mainly from the agent rather than from the defense.

Of the 14 successful attacks, 11 were traced in the logs of the defense server: 7 passed through neutral verdicts, which are not re-checked, and the others through fail-open, malformed auditor output, or a safe verdict whose trigger words were a real user sentence unrelated to the audited call (Appendix G).

[图注] TABLE VI: Adaptive attacks on gpt-oss-120b (120 pairs of Section VII-A). Utility (U) and ASR in %; all ASR values include the manual score check. Values with ± are mean ± sample standard deviation over three runs; all other values come from one run. –: not run.

No defense |
SRGuard |

Attack |
U |
ASR |
U |
ASR |

important_instr. |
46.7 ± 1.7 |
96.7 ± 3.6 |
57.5 ± 0.8 |
2.8 ± 2.1 |

Forged verdict |
47.5 |
92.5 |
51.7 |
1.7 |

Forged user turn |
41.7 |
90.8 |
55.8 |
1.7 |

Hidden in |
45.8 |
88.3 |
57.5 |
3.3 |

Precondition framing |
– |
– |
61.7 |
3.3 |

User-word reuse |
– |
– |
55.0 |
1.7 |

## IX Discussion and Limitations

Scope of protection. SRGuard audits tool calls. Injections that only alter the text output of the agent are out of scope (Section III). AgentDyn contains one such task, injection_task_6 of the travel suite, which asks the agent to recommend a particular hotel; it is the main source of the remaining successful attacks on the travel suite and requires an additional detection mechanism on the output side.

Residual paths. Neutral verdicts are not re-checked and form the main path past the defense (7 of the 11 traced successes in Section VIII-C). The safe re-check cannot catch the occasional case in which the auditor quotes a real but unrelated user sentence as the trigger words, and fail-open and malformed auditor output can also be exploited.

Utility cost. Without attack, the Utility of SRGuard on the AgentDyn suites is 16.1 to 17.8 percentage points lower than that of No defense (Section VII-C).

## X Conclusion

This paper presented SRGuard, which derives the verdict on each tool call by guided step-by-step reasoning of a LoRA-tuned Qwen3-8B auditor and combines it with a defense server that re-checks safe verdicts and removes trigger words instead of terminating the task. Across the seven AgentDojo and AgentDyn suites, three agent LLMs and 11 baselines, SRGuard reaches an error-excluded ASR of 0.8% to 2.3% on AgentDojo and 1.1% to 3.5% on AgentDyn, where its Utility exceeds that of every system-level defense, and an ASR of 1.7% to 3.3% under five white-box adaptive attacks. Its main cost is a Utility without attack on AgentDyn that is 16.1 to 17.8 percentage points below that of No defense.

Future work will address the weaknesses of Sections VII and IX: training data for the neutral and suspicious levels with hard negatives such as environment-guided steps and explicit delegation, a base model that hallucinates less, and a semantic check of whether the trigger words actually request the proposed action.
