# 原文存档｜Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on the Shared System Prompt

> 来源：San José State University 计算机工程系（Hriday Ampavatina、Magdalini Eirinaki）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.00909
> 说明：本文件为原文存档（arXiv HTML 纯文本清洗），供与中文译文对照。

---

###### Abstract

Large Language Model (LLM) agents run long sessions that all begin with the same system prompt, which holds the agent's instructions and the documentation of its tools. Serving engines store this shared prefix once for all sessions, so removing it from the key-value (KV) cache of one session frees no memory, but the session loses the documentation that the agent needs to call its tools. Published KV-cache eviction policies treat every cached token the same way against the memory budget, so they remove the shared prefix like any other text. In this paper, we measure seven published eviction policies on recorded sessions of SWE-agent, a coding agent, and we count the memory of each session the way a serving engine does, with the shared prefix counted once for all sessions. We test four models of the Qwen2.5 and Llama-3.1 families, with 1.5 to 14 billion parameters.
When a session keeps an eighth of its cache, four of the policies, which choose tokens by attention or by position, keep at most 14% of the shared prefix, and the model can rarely recall how to call its tools.
Under prefix caching, keeping the whole prefix costs no extra memory per session, and it lets the model recall its tool documentation in nearly every case. Keeping the prefix also improves how often the agent's next commands follow the command format documented in the system prompt by 10 to 22 percentage points on three models.
For five of the six policies that we test on recall, it never significantly lowers the recall of facts from the session's own history (the part of its input after the shared prefix).
Our results show that a serving engine with prefix caching can keep the shared prefix out of eviction at no memory cost, and that the agent then recalls its tool documentation and writes valid commands more often.

###### Index Terms:

large language models, LLM agents, KV cache, KV-cache eviction, prefix caching, LLM serving

## I Introduction

A Large Language Model (LLM) agent solves a task by calling tools in a loop. A software-engineering agent such as SWE-agent [1] reads a bug report, runs a command, reads the command's output and decides on the next command, often for dozens of steps. Every step adds text to the model's input, so one session of such an agent usually reaches thousands of tokens. Tokens are pieces of text, about three quarters of a word each, that the model reads. The model processes its input in a stack of layers, and in each layer, it computes a key vector and a value vector for every token. The model stores these vectors in the key-value (KV) cache, so it never has to compute them again while it writes. A GPU that serves an agent runs many sessions at the same time, and every running session keeps its cache in GPU memory. The GPU runs out of memory for these caches before it runs out of compute, so the size of each session's cache limits how many sessions one GPU can serve.

KV-cache eviction keeps only a fixed number of entries in each layer of a session's cache, where an entry is the key vector and the value vector of one token, and it discards the rest. The number of entries kept is called the budget, so with a budget of 2,048, an 8,192-token session keeps a quarter of its entries. Each eviction policy decides which entries to keep by its own rule. Some policies keep the entries that received the most attention, which is the weight that later tokens give an earlier token when they take information from it [2, 3]. Other policies keep entries by their position in the input, such as the first and the most recent tokens [4]. The published policies were designed and evaluated mostly on question answering over long documents. In these benchmarks, every request brings its own document and question, for example, a long report followed by one question about it. Every cache entry belongs to exactly one request, so discarding an entry always frees its memory.

Agent sessions are different, because every session of the same agent starts with the same system prompt, which holds the agent's instructions and the documentation of its tools. Serving engines such as vLLM [5] and SGLang [6] keep one copy of this shared prefix in GPU memory and let every running session read it, a technique called prefix caching. For example, when 100 sessions of one agent run on a GPU, the engine stores the system prompt once, and all 100 sessions read that one copy. An eviction policy compresses the cache of one session at a time, and it treats the system prompt as part of that session, like any other text.
When the policy discards the system prompt from one session, the copy stays in GPU memory, because the other sessions still read it and every new session of the agent starts from it.
Discarding the prompt therefore frees no GPU memory, and the session only loses the documentation of its tools, which is the only part of the input that states how to call each command.

*Fig. 1: Three agent sessions on one GPU with prefix caching and a budget of six entries per session. (a) A published eviction policy spends two of the six entries on the prefix. (b) Keeping the shared prefix leaves all six for the session's own history, in the same memory.*

In this paper, we ask what happens when a policy leaves the shared prefix in place and spends its whole budget on the session's own history, which holds the task and every command and output that follow the shared prefix. Fig. 1 shows both choices for three sessions with a budget of six entries. In Fig. 1(a), the published eviction policy treats the prefix like the rest of the input, so it keeps two prefix entries among its six, and the session can no longer read the rest of the prefix. In Fig. 1(b), all six entries come from the session's own history, and the session still reads the whole shared prefix. Both choices store one copy of the prefix and six entries per session, so they use the same memory, which we call equal memory per session.

We replay recorded SWE-agent sessions on real GitHub issues as fixed inputs and compress each one with seven published eviction policies.
We run each policy both unchanged, as a public library of eviction policies implements it, and changed to keep the shared prefix.
We then measure whether the model can still recall facts that the session contains.
We also measure whether its next command is still a valid call to one of its tools, and whether it is the same command that the model writes from the full cache, before any eviction.
We repeat the measurements on four models of two families, from 1.5 to 14 billion parameters, and we convert each budget into the number of sessions that fit on one GPU, using the cache capacity of a serving engine. An engine without prefix caching stores a separate copy of the prefix for every session, so keeping the prefix does cost memory there. For example, our shared prefix holds 1,136 tokens, so at a budget of 1,024, a session that keeps the prefix stores 1,024 + 1,136 = 2,160 entries, and we also compare it with a published policy that keeps 2,160 entries.

Our contributions are:

1. An equation for the memory that all sessions on one GPU use when they share one stored copy of the prefix, which shows that discarding the prefix from one session frees no memory.
2. A measurement of seven published eviction policies on recorded agent sessions at equal memory per session, which shows how much of the shared prefix each policy keeps and what the model can still recall.
3. A test of whether eviction changes the agent's behavior, which checks whether the next command that the agent writes from a compressed cache is a valid call and whether it matches the command from the full cache.
4. A conversion of each budget into the number of sessions one GPU can hold, from the cache capacity that a serving engine allocates.

Our code, the scripts that reproduce every result and every reply the models generated are at https://github.com/hriday1231/agent-kv-eviction, together with a script that downloads the exact recorded sessions we use.

The rest of the paper is organized as follows. In Section II, we describe the KV cache, eviction, prefix caching and LLM agents, and we discuss related work. In Section III, we describe how we measure the policies, and in Section IV, we report the results. In Section V, we discuss the main findings, and in Section VI, we conclude the paper and outline future work.

## II Background and Related Work

### II-A The KV Cache

Each layer of a transformer language model contains an attention mechanism, which lets each token combine information from the tokens before it. In attention, the query vector of a token is compared with the key vector of every earlier token, and the resulting weights mix the value vectors of those tokens. When the model generates text, each new token needs the keys and values of all earlier tokens in every layer, so the model computes them once and stores them in the KV cache. We call the key and the value of one token in one layer an entry.

The cache grows by the same amount with every token. A layer runs attention as several heads in parallel, and each key-value head stores a key vector and a value vector for every token. For Qwen2.5-7B [7], which has 28 layers and 4 key-value heads per layer, each vector holds 128 numbers, and each number takes 2 bytes in 16-bit precision. One token therefore needs 2 × 28 × 4 × 128 × 2 bytes, or 56 KiB, for its key and value vectors, and a session of 8,192 tokens holds 8,192 × 56 KiB, or 448 MiB, of cache.

### II-B KV-Cache Eviction

KV-cache eviction keeps a fixed number of entries in each layer, the budget b, and discards the rest. After eviction, the model attends only to the entries that remain, so any information carried only by the discarded entries is lost. An eviction policy decides which entries remain by giving each entry a score and keeping the b entries with the highest scores in each layer. Some methods also give parts of the model different shares of the budget. For example, PyramidKV [8] gives the lower layers more entries than the upper layers, and Ada-KV [9] gives each attention head its own share.

Of the seven policies we study, StreamingLLM [4] keeps the first few tokens of the input and the most recent tokens. H2O [2] keeps the tokens that received the most attention from the tokens after them. The original H2O sums this attention, and the version we use (Section III-C) divides the sum by the number of later tokens, so a token is not favored only for appearing early. SnapKV [3] keeps the tokens that the last few tokens of the input attended to most, and TOVA [10] keeps those that the last token attended to most. Knorm [11] keeps the tokens whose key vectors have the smallest norm (the length of the vector), and KeyDiff [12] keeps the tokens whose key vectors differ most from the average key vector. KVzip [13] asks the model to repeat its input word for word and scores each entry by the attention it receives while the model does so. An entry that the model needs to reproduce its input gets a high score, so KVzip keeps the content of the input for any question that comes later. Some evaluations let the policy see the question that the model will answer next before it compresses the input. An agent compresses its context before it knows what it will need at its next step, so in this paper, no policy sees what follows the compressed input.

### II-C Prefix Caching and Memory per Session

A serving engine runs many sessions on one GPU at the same time and divides the cache memory among them. vLLM [5] stores the cache in blocks of 16 tokens and gives each session a list of the blocks it uses. When many sessions start with the same tokens, the engine stores the blocks of that shared prefix once and lets every session read them, which vLLM calls automatic prefix caching. SGLang [6] does the same with a radix tree, a lookup structure in which inputs that start with the same tokens share one stored copy of those tokens. Commercial APIs cache prompts as well, and an audit found prompt caches shared across users at seven API providers [14]. Only whole blocks are shared, so we count the shared prefix in whole blocks.

Prefix caching changes how much memory a group of sessions needs. Let P be the length of the shared prefix in tokens, N the number of sessions running at the same time, and b the number of entries per layer that each session keeps of its own. The N sessions store

T = N · b + P

(1)

entries per layer in total, because each session stores its own b entries and all of them read one copy of the prefix. For example, 100 sessions that each keep 2,048 entries and share a prefix of 1,136 tokens store 100 × 2,048 + 1,136 = 205,936 entries per layer, and the prefix is about 0.55% of them. Removing prefix entries from one session leaves P unchanged, because the other sessions still read them, so it frees no memory. A GPU with room for C tokens of cache therefore fits N = (C − P) / b sessions, which Section III-F uses to count sessions per GPU. For example, on one NVIDIA A100 80GB GPU, vLLM has room for C = 1,035,680 tokens of Qwen2.5-7B cache, or about 55 GiB at 56 KiB per token (the model's weights and vLLM's working memory take most of the rest).
Sessions that each keep 2,048 entries then fit (1,035,680 − 1,136) / 2,048 ≈ 505 at a time on this GPU.

### II-D LLM Agents

An LLM agent alternates between the model and an environment. The model writes a short explanation and one command, and the environment runs the command and returns its output, which the agent adds to the model's input before the next step. SWE-agent [1] applies this loop to software engineering. Given a GitHub issue and a copy of the repository, it opens files, searches the code, edits files and runs tests until it submits a fix. Its system prompt explains the setting and documents its special commands, such as open, edit and search\_dir, with the arguments each one takes. The system prompt and the first words of the task message are identical in every session, so they form the shared prefix of Section II-C. The rest of the input holds the issue, the agent's own reasoning and commands, and the outputs of those commands, all of which differ from session to session.

### II-E Related Work

Most eviction policies were evaluated on long-context benchmarks such as LongBench [15] and RULER [16], where one request owns its whole input. SCBench [17] evaluated long-context methods on caches that several requests share, and it found that methods whose memory grows more slowly than their input, which include eviction to a fixed budget, lose accuracy over multiple turns. Chen et al. [18] evaluated eviction policies on prompts that hold several instructions, and they showed that some instructions degrade much faster than others, to the point that the model ignores them. In their example, the system prompt tells the model to keep the prompt secret, and when enough of the prompt is evicted, the model ignores this instruction and reveals the prompt to the user. To fix this, they proposed to protect chosen tokens from eviction within the same budget, so the protected tokens still take up part of the budget of each request. Luo et al. [19] compared six compression methods on models of 7 to 9 billion parameters, and every method removed the same share of the cache, for example three quarters of its entries. In their study, the ranking of the methods changed when the methods compressed the input before they saw the question. The evaluations above count memory per request, and none of them uses agent sessions.

Recent methods manage the cache of agents. MemDecay [20] gives each part of an agent's context, such as the system prompt, the tool outputs and the agent's reasoning, its own eviction rule. On contexts of up to about 1,700 tokens, protecting the system prompt from eviction let the model recall the prompt's facts as well as with the full cache. IntentKV [21] prunes agent history with a learned score and works alongside a prefix cache, and CommitKV [22] drops entries whose part in a tool call has ended. AgentKV [23] saves a few query vectors from each phase of the agent's work, such as reasoning, acting and reading tool output, and it keeps the entries whose key vectors best match these saved query vectors. Liu et al. [24] found that compressing a search agent's cache before its next query is known lowers its task performance, and they kept the static prefix of the prompt uncompressed in all their experiments. CORVUS [25] and ReFold [26] shorten agent context one message at a time, for example by removing file contents that an earlier turn already showed, and agentic plan caching [27] reuses plan templates from earlier agent runs. Prefix Sliding [28] keeps a prefix with the instructions and tools and a window of the most recent tokens while a model reasons, and its authors report that existing models run about three times faster without losing performance.

On the serving side, several systems decide which caches stay in GPU memory while an agent waits for its tools. Continuum [29] keeps the cache of a request that calls a tool in GPU memory for a limited time, which it sets from how long the cache would take to compute again. MORI [30] moves the caches of the most idle agent programs to CPU memory. CacheScout [31] learns the order in which agents run and uses it to keep the blocks of their system prompts and tool definitions in the prefix cache of vLLM. Continuum, MORI and CacheScout keep, move or evict whole caches and blocks between requests, and they measure how long each request takes and how many requests finish per second. Our work studies the eviction of single entries inside the cache of one session, and it measures what the model can still recall and do. Zipage [32] combines token eviction with a cache stored in blocks, as vLLM stores it, and it supports prefix caching. vToken [33] lets vLLM reclaim the memory that token eviction frees inside fixed-size blocks.

Other systems move the cache between GPU and CPU memory [34, 35, 36] or manage it without blocks [37]. A study of agent workloads [38] showed that keeping an agent's prefix in a provider's cache during pauses for tool runs costs far less than computing the prefix again. We found no study among these works or the evaluations above that measures published eviction policies with memory counted per session. In this paper, we measure them on recorded coding-agent sessions, test whether eviction changes the agent's next command and convert their budgets into sessions per GPU.

## III Measurement Method

Each measurement starts from a window, the first part of one recorded agent session, which ends where the agent is about to write its next command.
We compress the cache of the window with one policy, either unchanged, as the library of Section III-C implements it, or changed to keep the shared prefix.
We then either ask the model a question about the window or let it write the next command, and we compare its reply with the reply that it writes from the full cache, before any eviction.

### III-A Agent Sessions and Windows

A trajectory is the complete record of one agent session, with the system prompt, the task, and every command and output in order. We use the SWE-agent trajectories released by Nebius [39], which record SWE-agent on real GitHub issues from SWE-bench [40] and from a larger collection of Python issues gathered the same way. The commands in these trajectories were chosen by Llama-based models that Nebius trained for this agent. We do not run the agent, and we give each recorded trajectory to the model as fixed text, so every policy compresses exactly the same input.

The dataset holds 80,036 trajectories split over several files, and we take one trajectory per issue from one of these files, which gives 307 trajectories. We cut each trajectory to a window, the longest run of whole messages from its start that fits in 8,192 tokens and ends with the output of a command, so that the agent's next command follows it. We drop trajectories short enough to fit entirely in 8,192 tokens and windows shorter than 6,144 tokens, which leaves 215 windows. All 215 windows start with the same 1,136 tokens (rounded down to whole 16-token blocks), and this shared prefix holds the system prompt, with the documentation of all ten SWE-agent commands, and the fixed first words of the task.
A typical window has 7,735 tokens, so the prefix is about 15% of it (Appendix A gives the window count and the prefix length for Llama's tokenizer).

### III-B Three Variants and Their Memory

We run every policy in three variants, which Fig. 2 shows on a small window.
In our runs, the shared prefix holds P = 1,136 tokens, and the budget b, the number of entries per layer that a session stores in its own memory, is 1,024 or 2,048.
At b = 1,024, the variant published(b) keeps 1,024 entries per layer, chosen by the unchanged policy from the whole window, so some of them can be prefix entries.
The variant exempt(b) keeps all 1,136 prefix entries and lets the policy choose 1,024 more from the session's own history.
The variant published(b+P) keeps 1,024 + 1,136 = 2,160 entries per layer, all chosen by the unchanged policy, and we use it only for an engine without prefix caching.

*Fig. 2: The three variants on a small window, with a shared prefix of four entries (P = 4) and a budget of six (b = 6). The columns on the right count the entries that each session stores.*

The right side of Fig. 2 counts the entries that each session stores.
With prefix caching, a session under exempt(b) stores only the 1,024 entries from its own history, because the 1,136 prefix entries are the one shared copy that every session reads.
A session under published(b) also stores 1,024 entries, so the two variants use equal memory, and Equation (1) gives the same total for both.
The prefix entries among these 1,024 are copies in the session's own memory, because the engine cannot remove entries from a block that other sessions still read, and the library we use (Section III-C) stores them the same way.
For example, if published(b) keeps 100 prefix entries, the session stores these 100 copies and 924 entries from its own history, against 1,024 entries from its own history under exempt(b).
Without prefix caching, every session stores its own copy of the prefix, so exempt(b) stores 2,160 entries, as many as published(b+P), and Section IV-D compares these two at an equal number of entries.

### III-C Models and Policies

We use Qwen2.5-1.5B-Instruct, Qwen2.5-7B-Instruct and Qwen2.5-14B-Instruct [7] and Llama-3.1-8B-Instruct [41], all in 16-bit precision, the format in which their weights are released. We include Llama because the models that chose the recorded commands are Llama models. We take the seven policies of Section II-B from kvpress 0.5.5 [42], a library of published eviction methods for the Hugging Face transformers library.
Appendix C gives the settings that differ between policies.

### III-D Recall

The recall test asks whether the model can still find a fact in the window after eviction. We append a question to the compressed window and let the model answer it. A signature question asks for the signature of a documented command, the command's name and the arguments it takes, so its answer is in the shared prefix. For example, the signature of the command open is open `<path>` [line\_number]. An own-fact question asks for a fact from the session's own history, such as the exception that a given command raised or the current working directory, and Appendix B lists all seven kinds of question. We write every question by a fixed rule from the output formats of SWE-agent, so its answer is known exactly. A question counts only if the model answers it correctly with the full cache and incorrectly with no window at all, so the model cannot guess it. Recall is the share of counted questions that the model still answers correctly after eviction.

### III-E Next Command

The next-command test asks whether the agent still acts as it does with the full cache. After the compressed window, the model writes the agent's next turn, up to 384 tokens, always choosing its most likely next token (temperature 0). SWE-agent runs the command in the last code block of the turn, and we check whether this command is valid and whether it matches the full-cache command. The reply is a valid call if it holds exactly one code block and its command follows the rules that SWE-agent's system prompt states. For example, a documented command must get the number and kinds of arguments that its signature asks for, so goto 120 is a valid call and goto top is not (Appendix B). Same-command agreement is the share of replies whose command is identical to the command that the model writes from the full cache. Our models were not trained for SWE-agent, so we compare each reply with the full-cache command of the same model. A valid call shows that the agent can still use its tools, and the same command shows that it makes the same choice as with the full cache.

### III-F Sessions per GPU

We start vLLM 0.32.0 for each model on one NVIDIA A100 80GB GPU with prefix caching on, and we read how many tokens of KV cache it allocates, the capacity C. Each session also needs room for its reply of up to 384 tokens, so Equation (1) gives N = (C − P) / (b + 384) sessions per GPU (Appendix C). For Qwen2.5-7B at b = 2,048, this room for the reply lowers the 505 sessions of Section II-C to 425. These numbers are limits set by memory alone, because a serving engine also caps how many sessions it runs at once.

### III-G Runs and Statistics

TABLE I: Policies that each model runs, at budgets of 1,024 and 2,048 entries.

| Model | Recall test | Next-command test |
| --- | --- | --- |
| Qwen2.5-1.5B | 6 policies | 7 policies |
| Qwen2.5-7B | 6 policies | 7 policies |
| Llama-3.1-8B | 6 policies | 7 policies |
| Qwen2.5-14B | 3 policies | not run |

Every model runs at budgets of 1,024 and 2,048 entries, an eighth and a quarter of an 8,192-token window, and Table I lists the policies that each model runs. To fit our compute budget, KVzip runs only in the next-command test, and Qwen2.5-14B runs only the recall test, with SnapKV, H2O and StreamingLLM. Every comparison between two variants uses the same windows for both. To estimate how much a difference would vary on other windows, we draw 2,000 random samples of our windows, each the size of the original set and with repeats allowed, and we recompute the difference on each sample. The 95% interval holds the middle 95% of these differences, and we call a difference significant when its interval does not include zero.
We decided on the measures and the main comparisons before we ran the experiments.

## IV Results

Sections IV-A to IV-C compare exempt(b) with published(b), which use equal memory per session under prefix caching.
Section IV-D then turns to what keeping the prefix costs in sessions per GPU and in an engine without prefix caching.

### IV-A Attention and Position Policies Keep Little of the Shared Prefix

*Fig. 3: Share of the shared prefix that each published policy keeps at b = 1,024, an eighth of the window. The 14B model ran three policies.*

*Fig. 4: Recall at b = 1,024, an eighth of the window, on every model. The right panel shows the change in own-fact recall from keeping the prefix, with 95% intervals. The 14B model ran three policies.*

At b = 1,024, an eighth of the window, StreamingLLM keeps only the first four tokens of the shared prefix, and H2O, SnapKV and TOVA keep at most 14% of it on every model, or about 154 of its 1,136 entries (Fig. 3).
Knorm and KeyDiff, which score each entry from its key vector alone, keep about a third of it. The tool documentation is lost with the prefix, so StreamingLLM, H2O, SnapKV and TOVA recall the signature of a command in at most 12% of cases on every model (Fig. 4).

### IV-B Keeping the Prefix Restores the Documentation

Keeping the shared prefix costs a session no memory under prefix caching, and Fig. 4 shows what it gains at an eighth of the window. With the prefix kept, the model recalls 98% to 100% of the signature questions under every policy, budget and model, except Knorm on Qwen2.5-7B, which recalls 79% to 90% of them.
Keeping the prefix also never significantly lowers the recall of the session's own facts for the five policies that score entries by attention or by their key vectors (H2O, SnapKV, TOVA, Knorm and KeyDiff), and it usually raises it.
Over the 34 combinations of model, policy and budget for these policies, the gain is significant in 27 (Appendix D). Part of this gain is expected, because published(b) spends part of its budget on prefix entries, and exempt(b) spends all of it on the session's own history (Fig. 2). StreamingLLM, which keeps entries by position, is the exception, and keeping the prefix lowers its own-fact recall on Qwen2.5-7B and 14B by 6 to 17 points. Almost all of this drop comes from the question about the current working directory, which SWE-agent prints in a status line after every command.
With the prefix kept, these models often answer with a placeholder path, which they appear to take from the system prompt's description of this status line (Appendix D).

### IV-C The Agent's Next Command Improves

TABLE II: The agent's next command at budgets of 1/8 and 1/4 of the window, in percent, averaged over the seven policies. For each model, the first row gives the full cache and the unchanged policies, and the second row gives the gain in points from keeping the shared prefix.

| Model | Full cache | Valid call 1/8 | Valid call 1/4 | Same command 1/8 | Same command 1/4 |
| --- | --- | --- | --- | --- | --- |
| Qwen2.5-1.5B | 78.6 | 29.1 | 50.6 | 6.0 | 17.4 |
| gain | | +19.1 | +12.7 | +4.8 | +6.9 |
| Qwen2.5-7B | 74.0 | 24.9 | 41.0 | 9.6 | 15.9 |
| gain | | +21.7 | +16.2 | +2.4 | +4.4 |
| Llama-3.1-8B | 79.3 | 46.8 | 69.5 | 11.2 | 22.4 |
| gain | | +18.8 | +10.4 | +2.4 | +4.1 |

Keeping the prefix makes the agent's next command a valid call 10 to 22 points more often on the three models, with every 95% interval above zero (Table II and Appendix E). Same-command agreement rises less, by 2 to 7 points, so keeping the prefix mostly restores the agent's use of its tools.
Keeping the prefix also changes how the policies rank.
On Qwen2.5-1.5B at b = 1,024, the unchanged KVzip writes a valid call in 17% of windows, sixth of the seven unchanged policies, and KVzip with the prefix kept writes one in 57%, third of the seven policies with the prefix kept.
An evaluation that counts memory per request can therefore rank the policies differently from a serving engine with prefix caching.

### IV-D What Keeping the Prefix Costs

TABLE III: Sessions per A100 80GB GPU from the KV-cache capacity that vLLM allocates, with the full cache and at budgets of 1/8 and 1/4 of the window. The full cache and the prefix-shared columns store one copy of the prefix for all sessions, and the no-sharing columns give each session that keeps the prefix its own copy.

| Model | Full cache | Prefix shared 1/8 | Prefix shared 1/4 | No sharing 1/8 | No sharing 1/4 |
| --- | --- | --- | --- | --- | --- |
| Qwen2.5-1.5B | 338 | 1,787 | 1,034 | 989 | 705 |
| Qwen2.5-7B | 139 | 734 | 425 | 407 | 290 |
| Qwen2.5-14B | 30 | 159 | 92 | 88 | 63 |
| Llama-3.1-8B | 60 | 317 | 183 | 174 | 124 |

Under prefix caching, keeping the prefix costs no memory, so it does not change how many sessions fit on one GPU. Table III gives this number from the cache capacity that vLLM allocates.
For example, the formula of Section III-F gives Qwen2.5-7B (1,035,680 − 1,136) / (1,024 + 384) ≈ 734.8, or 734 whole sessions, at b = 1,024 for any policy, with or without the prefix kept, against 139 with the full cache.
On every model, a GPU holds about five times as many sessions as with the full cache at an eighth of the window, and three times as many at a quarter. Without prefix caching, every session stores its own copy of the prefix, so a session that keeps the prefix stores b+P entries, or 2,160 at b = 1,024. A GPU then holds 45% fewer sessions at an eighth of the window, 407 against 734 for Qwen2.5-7B, and 32% fewer at a quarter.

Without prefix caching, the comparison at equal memory gives the published policy the same b+P entries, 2,160 at b = 1,024, which is exempt(b) against published(b+P).
With these extra entries, the published policy recalls up to 20 points more of the session's own facts, and up to 33 points more under StreamingLLM (Appendix D).
The published policy also writes the same command as the full cache 3 to 9 points more often, and both variants write about as many valid calls, within 5 points of each other (Appendix E).
Even with these extra entries, StreamingLLM, SnapKV and TOVA recall the signature of a command in at most a third of cases at b = 1,024, and H2O recalls it in 40% to 56%.
Knorm and KeyDiff recall it in 52% to 99%, and keeping the prefix raises every policy to 90% to 100%.
Keeping the prefix therefore trades recall of the session's own facts for recall of the documentation when the prefix is not shared, and prefix caching removes this trade.

## V Discussion

The cost of a cache entry depends on whether other sessions share it, and published eviction policies do not see this difference. Under prefix caching, evicting the shared prefix frees no memory and removes the tool documentation that the agent needs to call its commands. Keeping the prefix costs no memory and restores the documentation on every model we tested.
The same change keeps or improves the recall of the session's own facts for every policy in the recall test except StreamingLLM, and it raises the share of valid next commands by 10 to 22 points on three models.
A serving engine can apply this without changing any policy, because an engine that stores the cache in blocks, such as vLLM, already counts how many sessions read each block, so it can keep the entries of shared blocks out of eviction.

Our comparison under prefix caching assumes that the prefix entries a published policy keeps are stored in the session's budget, as in Fig. 2 and as kvpress stores them.
An engine could instead leave these entries in the shared copy and hide only the dropped prefix entries from the session, so published(b) would also spend its whole budget on the session's own history. The prefix entries take at most 16% of the budget of StreamingLLM, H2O, SnapKV and TOVA, and 28% to 43% of the budget of Knorm and KeyDiff, so our comparison favors keeping the prefix most for Knorm and KeyDiff.

Without prefix caching, keeping the prefix costs 1,136 entries that a policy could spend on the session's own content, and the better choice depends on which facts the agent needs next.
With prefix caching, keeping the prefix adds no memory, but the model reads 1,136 more entries at every step it generates, so each step takes more work.
An engine can reduce this work by computing attention over the shared prefix once for all the sessions that run at the same time, as Hydragen [43] does.

The main limitation of our results is that they come from one step of one agent.
We replay recorded sessions, so we observe the facts the model can recall and its next command, and we do not observe whether the agent finishes its task.
Our models were also not trained for SWE-agent, and our windows hold 8,192 tokens, where a full session has a median of 23,317 tokens and the shared prefix is a smaller share of the cache (Appendix A).
SWE-agent documents ten commands in about 800 tokens, and agents with larger tool sets start every session with a longer shared prefix, which takes a larger part of each window.

## VI Conclusion and Future Work

In this paper, we measured published KV-cache eviction policies on recorded coding-agent sessions with memory counted per session, the way a serving engine with prefix caching allocates it.
StreamingLLM, H2O, SnapKV and TOVA keep little of the shared prefix, and with it, they lose the documentation of the agent's tools, although under prefix caching, evicting the prefix frees no memory.
Keeping the shared prefix at equal memory per session restores the documentation, and it keeps or improves the recall of the session's own facts for every policy in the recall test except StreamingLLM.
Keeping the prefix also raises the share of valid next commands on all three models in the next-command test.
Without prefix caching, keeping the prefix costs memory, and a GPU holds a third to almost half fewer sessions. Our results come from one step of one agent, and we plan to measure whole agent runs and whether the agent completes its task. We also plan to make eviction policies aware of which entries are shared and to extend the measurement to agents with larger tool sets and longer sessions.

## Appendix A The Workload

Every window starts with the same 1,136 Qwen2.5 tokens, which hold the system prompt with the documentation of the ten SWE-agent commands and the fixed first words of the task message.
The median window holds 7,735 tokens, and over all windows, the shared prefix is 14.8% of the input.
With Llama's tokenizer, the same steps give 203 windows and a shared prefix of 1,152 tokens.
The rest of the window differs from session to session, and its largest part, 44% of its tokens, is the contents of source files that the agent opened.
Full sessions run longer than our windows, with a median of 23,317 tokens, and 61.9% of them exceed 16,384 tokens.
The shared prefix is 6.9% of a 16,384-token context and 3.5% of a 32,768-token one, so its share of the cache is largest early in a session.

## Appendix B Recall Questions and the Valid-Call Rule

TABLE IV: The seven kinds of recall question.

| Question asks for | Answer is in |
| --- | --- |
| Signature of a documented command | Shared prefix |
| Function defined on a given line of a file | A file view |
| Exception a given command raised | Command output |
| Number of matches a given search found | Search output |
| Error that rejected an edit to a given file | Edit rejection |
| The agent's first command | Agent command |
| The working directory | Every status line |

Table IV lists the seven kinds of question, and each window gets at most one question of each kind, chosen at random among the facts that the window holds.
The reply counts as correct if it contains the answer, as a whole word when the answer is a single word.
The first-command question skips the command create reproduce.py, which many sessions start with, so the model cannot guess it.

A reply is a valid call if it holds exactly one code block and the command in it passes the rules of SWE-agent's own system prompt.
A documented command must have at least its required arguments and at most all of its arguments, and every argument documented as an integer must be an integer, so goto 120 passes and goto top fails.
An edit command must name a line range and end with the line end\_of\_edit.
Any other command must be a single shell line, and the system prompt forbids interactive programs, so vim, nano, less and a bare python fail.
On a sample of one in every 20 recorded trajectories, the rule accepts 98.8% of the recorded agent's own commands.

## Appendix C Measurement Details

H2O needs the attention weights themselves, so its runs and their full-cache reference use PyTorch's standard attention code, which returns these weights, and all other policies use a faster PyTorch function that does not return them.
The two implementations add the same numbers in a different order, so they can give slightly different replies, and every comparison stays within one implementation.
After eviction, every new token gets its true position in the window.
kvpress applies KVzip by hiding entries from attention, which leaves them in memory, and KVzip may keep different numbers of entries in different layers and heads, so its budget is the average per layer and head.
We exclude PyramidKV, because its budget differs by layer, so its exempt variant would need a different budget rule.
The recall test for Qwen2.5-1.5B ran on one RTX 5070 Ti, and all other runs used single rented GPUs (NVIDIA A40, RTX A6000, L40S and A100 80GB).

For sessions per GPU, vLLM gets 90% of GPU memory, we read the capacity C from its startup log, and we round every number of sessions down.
With the full cache, each session stores its whole window apart from the shared prefix, which gives (C − P) / (8,192 − P + 384) sessions per GPU, or 139 for Qwen2.5-7B.
Without prefix caching, a session that keeps the prefix stores its own copy of it, which gives C / (b + P + 384) sessions, or 407 for Qwen2.5-7B at b = 1,024.

## Appendix D Recall by Policy and Model

Table V gives recall for every policy, model and budget.
Signatures are questions whose answer is in the tool documentation, and own facts are questions whose answer is in the session's own history.
The last two columns give the change in own-fact recall from keeping the prefix, in percentage points with 95% intervals, against published(b) at equal memory and against published(b+P) at an equal number of entries.

Unchanged, StreamingLLM keeps the first four tokens of the window and the most recent ones, and with the prefix kept, it keeps the whole prefix and the most recent tokens.
StreamingLLM's drop in own-fact recall on Qwen2.5-7B and 14B comes from the question about the working directory.
After every command, SWE-agent prints a status line that ends with the working directory, for example (Current directory: /dvc).
The system prompt describes this line with the template (Open file: `<path>`) `<cwd>` $.
With the prefix kept, Qwen2.5-7B often answers with a placeholder path such as / or /working\_directory\_path, and Qwen2.5-14B with paths such as /working/directory.
At b = 1,024, the share of correct answers to this question falls from 77% to 34% on Qwen2.5-7B and from 87% to 44% on Qwen2.5-14B.
All other own-fact questions together change by at most 3 points on any model.
We decided on this breakdown by question only after the runs.

TABLE V: Recall per model, policy and budget b, in percent. The 14B model ran three policies.

Signatures (%), Own facts (%), Own facts: exempt(b) minus

| Policy | b | Signatures published | Signatures exempt | Own facts published | Own facts exempt | vs published(b) | vs published(b+P) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Qwen2.5-1.5B** | | | | | | | |
| StreamingLLM | 1,024 | 1.0 | 100.0 | 20.2 | 26.4 | +6.2 [+3.3, +9.3] | -10.0 [-14.6, -5.4] |
| StreamingLLM | 2,048 | 2.5 | 100.0 | 35.6 | 46.8 | +11.2 [+7.6, +14.7] | -0.9 [-5.5, +3.6] |
| H2O | 1,024 | 6.5 | 98.5 | 42.1 | 52.7 | +10.6 [+6.5, +14.8] | -19.5 [-24.6, -14.5] |
| H2O | 2,048 | 37.2 | 98.0 | 70.9 | 75.1 | +4.2 [+1.0, +7.4] | -7.4 [-11.1, -3.8] |
| SnapKV | 1,024 | 9.4 | 100.0 | 62.9 | 64.8 | +1.9 [-0.7, +4.5] | -10.9 [-14.2, -7.8] |
| SnapKV | 2,048 | 23.6 | 99.5 | 76.0 | 79.1 | +3.1 [+1.2, +5.2] | -3.6 [-6.1, -1.2] |
| TOVA | 1,024 | 11.8 | 100.0 | 45.4 | 54.2 | +8.8 [+5.4, +12.4] | -18.5 [-22.7, -14.7] |
| TOVA | 2,048 | 16.8 | 100.0 | 69.6 | 75.1 | +5.5 [+2.4, +8.6] | -4.8 [-7.4, -2.2] |
| Knorm | 1,024 | 14.3 | 98.5 | 24.0 | 34.2 | +10.2 [+6.5, +14.2] | -5.5 [-9.1, -1.7] |
| Knorm | 2,048 | 59.6 | 99.0 | 36.1 | 53.2 | +17.1 [+13.3, +21.0] | +0.0 [-3.4, +3.4] |
| KeyDiff | 1,024 | 41.4 | 100.0 | 40.1 | 51.3 | +11.2 [+7.5, +15.0] | -5.7 [-9.1, -2.4] |
| KeyDiff | 2,048 | 74.4 | 100.0 | 56.3 | 67.9 | +11.6 [+8.2, +15.2] | -1.7 [-3.7, +0.5] |
| **Qwen2.5-7B** | | | | | | | |
| StreamingLLM | 1,024 | 3.3 | 100.0 | 46.7 | 29.3 | -17.4 [-20.8, -13.9] | -33.1 [-37.1, -29.1] |
| StreamingLLM | 2,048 | 1.4 | 100.0 | 61.7 | 49.4 | -12.3 [-15.5, -9.3] | -20.1 [-23.8, -16.5] |
| H2O | 1,024 | 4.2 | 100.0 | 61.0 | 58.8 | -2.2 [-4.7, +0.2] | -14.4 [-18.1, -10.7] |
| H2O | 2,048 | 38.7 | 100.0 | 73.0 | 72.8 | -0.2 [-1.9, +1.6] | -9.0 [-12.0, -6.0] |
| SnapKV | 1,024 | 7.5 | 100.0 | 56.6 | 58.1 | +1.5 [-0.4, +3.2] | -13.7 [-16.6, -10.8] |
| SnapKV | 2,048 | 23.0 | 100.0 | 71.2 | 74.7 | +3.4 [+1.3, +5.6] | -6.2 [-8.6, -3.9] |
| TOVA | 1,024 | 6.6 | 100.0 | 42.5 | 47.7 | +5.2 [+2.8, +7.7] | -13.4 [-16.6, -10.2] |
| TOVA | 2,048 | 23.0 | 100.0 | 59.1 | 68.3 | +9.2 [+6.5, +12.2] | -8.3 [-10.9, -5.7] |
| Knorm | 1,024 | 11.7 | 89.7 | 5.1 | 24.9 | +19.9 [+16.5, +23.4] | -2.4 [-5.7, +1.1] |
| Knorm | 2,048 | 52.6 | 79.3 | 24.8 | 33.5 | +8.7 [+5.0, +12.5] | -14.5 [-18.0, -10.9] |
| KeyDiff | 1,024 | 42.2 | 100.0 | 31.1 | 41.6 | +10.5 [+7.2, +13.9] | -3.4 [-6.5, -0.4] |
| KeyDiff | 2,048 | 86.4 | 100.0 | 41.9 | 52.8 | +10.8 [+7.6, +14.3] | -4.9 [-7.7, -2.0] |
| **Qwen2.5-14B** | | | | | | | |
| StreamingLLM | 1,024 | 0.0 | 100.0 | 46.6 | 33.9 | -12.7 [-15.6, -9.8] | -23.9 [-27.2, -20.6] |
| StreamingLLM | 2,048 | 0.0 | 100.0 | 57.2 | 51.1 | -6.1 [-8.8, -3.6] | -13.5 [-16.9, -10.2] |
| H2O | 1,024 | 9.9 | 100.0 | 60.9 | 62.0 | +1.1 [-0.8, +3.0] | -16.7 [-19.9, -13.5] |
| H2O | 2,048 | 54.7 | 100.0 | 76.0 | 80.9 | +5.0 [+2.8, +7.2] | -6.9 [-9.6, -4.3] |
| SnapKV | 1,024 | 6.6 | 100.0 | 54.8 | 57.6 | +2.7 [+0.8, +4.8] | -17.2 [-20.1, -14.2] |
| SnapKV | 2,048 | 26.8 | 100.0 | 73.6 | 76.5 | +2.9 [+0.6, +5.1] | -8.2 [-10.6, -5.9] |
| **Llama-3.1-8B** | | | | | | | |
| StreamingLLM | 1,024 | 4.0 | 100.0 | 47.4 | 46.6 | -0.9 [-3.1, +1.5] | -11.9 [-14.7, -9.3] |
| StreamingLLM | 2,048 | 8.0 | 100.0 | 57.6 | 57.5 | -0.2 [-1.7, +1.4] | -8.3 [-10.7, -6.0] |
| H2O | 1,024 | 7.5 | 100.0 | 60.1 | 60.6 | +0.5 [-1.4, +2.6] | -14.6 [-17.8, -11.3] |
| H2O | 2,048 | 36.5 | 100.0 | 71.9 | 74.2 | +2.3 [+0.2, +4.5] | -10.9 [-13.7, -8.2] |
| SnapKV | 1,024 | 10.4 | 100.0 | 53.4 | 55.5 | +2.1 [+0.4, +4.1] | -14.2 [-17.4, -11.2] |
| SnapKV | 2,048 | 17.9 | 100.0 | 69.1 | 70.7 | +1.6 [-0.5, +3.7] | -9.0 [-12.0, -6.0] |
| TOVA | 1,024 | 4.0 | 100.0 | 44.6 | 50.1 | +5.5 [+2.9, +8.0] | -18.3 [-21.4, -15.2] |
| TOVA | 2,048 | 5.0 | 100.0 | 65.5 | 69.6 | +4.0 [+1.7, +6.5] | -12.1 [-14.9, -9.2] |
| Knorm | 1,024 | 19.9 | 100.0 | 29.7 | 48.7 | +19.0 [+15.8, +22.3] | -3.2 [-5.9, -0.2] |
| Knorm | 2,048 | 68.2 | 100.0 | 49.9 | 61.7 | +11.8 [+8.7, +15.0] | -5.6 [-8.1, -3.3] |
| KeyDiff | 1,024 | 71.1 | 100.0 | 40.9 | 55.9 | +14.9 [+11.9, +18.1] | -5.3 [-7.6, -3.1] |
| KeyDiff | 2,048 | 100.0 | 100.0 | 59.1 | 73.1 | +14.1 [+11.1, +16.9] | -2.8 [-4.6, -1.0] |

## Appendix E The Agent's Next Command in Detail

Table VI gives both comparisons of the next-command test with their 95% intervals.
A window counts if the model's full-cache reply writes a command, and n is the number of windows that count for every policy.
H2O needs a different attention implementation (Appendix C), so it is compared with its own full-cache reply.

TABLE VI: Gain in the agent's next command from keeping the shared prefix, in percentage points, averaged over the seven policies, with 95% intervals.

| Model | Comparison | n | Valid 1/8 | Valid 1/4 | Same 1/8 | Same 1/4 |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen2.5-1.5B | Equal memory, vs. published(b) | 177 | +19.1 [+15.7, +22.4] | +12.7 [+9.8, +15.3] | +4.8 [+3.1, +6.6] | +6.9 [+4.8, +9.0] |
| Qwen2.5-1.5B | Equal entries, vs. published(b+P) | 177 | -5.0 [-8.3, -1.9] | -2.7 [-5.6, +0.0] | -8.3 [-10.6, -6.1] | -4.3 [-6.2, -2.4] |
| Qwen2.5-7B | Equal memory, vs. published(b) | 182 | +21.7 [+18.9, +24.8] | +16.2 [+13.6, +19.0] | +2.4 [+0.9, +4.1] | +4.4 [+2.5, +6.2] |
| Qwen2.5-7B | Equal entries, vs. published(b+P) | 182 | +5.0 [+2.2, +8.0] | +4.8 [+1.9, +7.6] | -4.7 [-7.0, -2.7] | -2.6 [-4.5, -0.6] |
| Llama-3.1-8B | Equal memory, vs. published(b) | 179 | +18.8 [+16.0, +21.7] | +10.4 [+7.5, +13.1] | +2.4 [+0.9, +3.9] | +4.1 [+2.2, +6.2] |
| Llama-3.1-8B | Equal entries, vs. published(b+P) | 179 | -4.5 [-7.4, -1.5] | -2.1 [-4.4, +0.2] | -8.9 [-11.2, -6.5] | -3.8 [-5.9, -1.4] |

> 说明：正文之后的 References 已从存档中略去（共 43 条文献，编号在正文中以 [1]–[43] 引用）。附录 A–E 完整保留。
