# 原文存档｜Residency Is Not Enough: Where Agent Prompts Lose the Prefix Cache, and What the Serving Layer Can Recover

> 来源：arXiv 2612.11419（IBM Research, Yorktown Heights）　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.11419
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起，参考文献已去），供与中文译文对照。

---

# Residency Is Not Enough: Where Agent Prompts Lose the Prefix Cache, and What the Serving Layer Can Recover

## Abstract

A serving engine stores a KV cache for each prompt. It reuses the cache of an earlier prompt up to the first token that differs. Agents lose this reuse in two ways. The agent rewrites text it sent earlier, or the engine removes old cache entries when memory is full. We call these losses rewrites and eviction. We measured both losses on the production Claude Code traces that llm-d’s benchmarks replay and on other public agent traces. We surveyed the default context management of 19 agent harnesses in source. Production traffic is almost append-only. Each new prompt is usually the previous prompt plus new text, and the remaining losses come from specific agent behaviors. Rewrites and eviction respond differently to cache size. A rewrite breaks reuse even when the cache is unlimited. When the cache is no larger than one node’s memory, most misses are evictions. The serving layer can recover a large part of both losses. Our history stabilizer batches an agent’s history rewrites, without changing the agent. Alone, it cuts prefill per call by 40% on 100 live SWE-bench tasks, with no measurable change in task success. A residency scheduler keeps an agent’s KV cache in memory across tool calls. When both run together, the stabilizer removes 38% of the prefill that the scheduler still leaves, on replays of real agent sessions. We built the history stabilizer and a rewriter for differently spelled tool schemas, both as plugins for the llm-d router.

## 1 Introduction

LLM agents are now a major source of inference traffic. A chat request sends only the new text. An agent call resends its full context on every turn. The context holds the system prompt, the tool definitions, and the conversation so far, including every tool output. Serving engines avoid most of this work through prefix caching [39, 106]. When a request begins with tokens whose key/value (KV) tensors are already in GPU memory, the engine skips computing them (prefill). It processes only the new tokens. AgentX [78] contains 393 production Claude Code sessions. llm-d’s agentic benchmarks replay them [50, 6]. In these sessions, main-agent turns reuse 97.5% of the previous request as an exact prefix, and sub-agent turns 88.9% (Table 2). On this traffic, llm-d, a Kubernetes-native serving stack for vLLM, serves 91% of prefill tokens from cache. The ceiling is 94%. It counts the tokens that repeat a prefix seen in an earlier request [6].

This reuse is fragile because the match is exact. The first token that differs from a cached prompt ends reuse for the rest of the request. Agent harnesses run an agent’s loop of model and tool calls. They take explicit steps to keep prompts byte-for-byte stable. Codex CLI sorts its tools and generates internal ids deterministically, to preserve prompt-cache reuse [14]. Goose sorts its tools for the same purpose [22]. OpenHands shortens its history in large, infrequent steps, because each shortening invalidates the whole cached prefix [69]. SWE-agent added a polling option for the same reason [83]. Vendor guides prescribe the same rules [67, 5, 31]. The layers between the harness and the engine can undo these measures. A stage that decodes and re-encodes the request body can reorder the keys of tool schemas. The chat template passes that key order into the prompt [27]. llm-d’s routing components did this [53].

A second line of work attacks eviction, the other way reuse is lost. At node scale it is the larger loss. When we replay all 393 AgentX sessions into one shared cache, a 4M-token capacity drops the hit rate from 98% to 59% (Figure 2). Residency schedulers keep an agent’s KV cache resident across tool calls. Examples are ThunderAgent [37], Continuum [40], KVFlow [71] and InferCept [1]. ThunderAgent reports near-complete hit rates on mini-swe-agent and OpenHands [37]. These systems assume that each context extends the previous one as a prefix. We ask what happens when it does not. These rewrite losses arise even with an unbounded cache. They set a ceiling on what any residency policy can achieve. Running ThunderAgent on real SWE-agent sessions confirms this. It raises the hit rate of untrimmed prompts from 34% to 86% under memory pressure. With elision, it reaches only 56% (Table 8).

In this paper, we ask where agent prompts lose prefix reuse in practice. We also ask what the serving layer can recover for agents it does not control. We analyze the two trace sets that llm-d replays, AgentX and Exgentic [18]. We also analyze public OpenHands and SWE-agent trajectories, real MCP tool servers, and real multi-user code. We replay the public trajectories on H100 GPUs with vLLM and the llm-d Router, separating two sources of lost reuse.

First, we find that cross-request re-spelling is rare. Some context is equivalent but serialized differently. A canonicalizer, a rewriter that maps every equivalent spelling to one standard form, would make it byte-identical. We built and validated such a canonicalizer for tool schemas and code (Section 6). In the traffic we study, however, the agents of each harness already send byte-identical shared context (99.4% and 99.8% cached, Section 4). Framework differences in MCP tool definitions are semantic, not syntactic. Real users’ code recurs mostly verbatim. Canonicalization would cut its prefill by only 1.03–1.16×. Where re-spelled tool schemas do recur, a CPU KV tier recovers most of what canonicalization would save (Section 6).

Second, we find that in-session loss is concentrated in specific agent behaviors. Production Claude Code sessions keep their prompts almost append-only. An exact prefix cache misses 1.2% of main-agent and 3.9% of sub-agent prompt tokens. The few rewrites they do make replace the whole context, not old tool output. A tool-calling harness that re-selects its tools before every call recomputes 27.4% of its prefill. Some agents save context by replacing old tool output with a short placeholder. We call this elision. Elision changes an early part of the prompt every turn. On 5,997 real SWE-agent sessions, sliding elision lowers the hit rate from 95% to 70%. A survey of 19 agent harnesses (Table 4) shows that none rewrites old tool output on every turn by default. Five rewrite it by default, in batches, when a threshold is crossed (Gemini CLI, Qwen Code, deepagents, Kilo Code, Claude Code). All five also compact the whole history at a threshold, as 16 of the 19 harnesses do. Batched rewriting is now the norm, and each batch still invalidates the prefix. Applying replacements in batches is a known remedy inside the agent [83, 69]. Only one surveyed harness exposes it, as an opt-in option.

We move this remedy into the serving path. Our history stabilizer defers an agent’s elisions and applies them in batches. It does not modify the agent. It runs as a plugin inside the llm-d router (Section 7). At equal prompt growth, the stabilizer comes within 2–4 points of agent-side batching (Table 6). It gives agents without that option nearly the same reuse. On live SWE-bench tasks, it reduces prefill per call by 40%, with task success equivalent to the baseline within ±4.6 points (Section 5).

Our contributions are as follows: • A measurement study of where agent prompts lose prefix reuse, over the two agentic trace sets llm-d replays, public trajectories, MCP servers, real multi-user code, and the default context management of 19 agent harnesses (Section 4). • Evidence that residency and byte stability are complementary. The rewrite losses we measure survive an unbounded cache, and a bounded-cache simulation shows eviction dominating at node scale (Section 4). With ThunderAgent, the stabilizer removes 38% of the prefill the scheduler leaves. Alone, it removes 7%; once the pool saturates, its gain nearly disappears (Section 5). • A history stabilizer that batches an agent’s elisions in the serving path, with safety bounds, shared state for replicas, live SWE-bench results and its reuse-versus-growth frontier (Section 5). • Two plugins for llm-d’s Inference Payload Processor, patches for prefix-breaking paths in vLLM Agentic API (the Responses-API server [64] that llm-d’s agentic guide deploys [2]), and the accuracy cost of canonicalization (Sections 7 and 6).

## 2 Background

#### Exact prefix caching.

vLLM splits a prompt into 16-token blocks and hashes each block together with everything before it. A block is reused only if the same hash was seen, so reuse requires identical tokens from the start of the prompt [85]. We report the hit rate as the share of prompt tokens served from cache. The llm-d Router pairs an Envoy proxy with an Endpoint Picker (EPP). The EPP routes by prefix cache. It sends each request to the model-server pod most likely to hold its prefix [7]. Engines can also keep evicted blocks in host memory and reload them; we call this a CPU KV tier.

#### What an agent sends.

An agent request contains a system prompt, a list of tool schemas, and the conversation history. The history has user turns, model turns with tool calls, and tool outputs. We call a tool output an observation. Each turn appends to the history. If nothing earlier changes, the whole previous prompt is a cached prefix and only the new turn is computed.

#### How agents change the prefix.

Because histories grow quickly, agents trim them in one of three common styles: • Sliding elision replaces every observation older than the last N with a short placeholder (a marker). SWE-agent’s LastNObservations [96] and OpenHands’ masking condenser [89, 69] work this way. Each turn, one more observation leaves the window. The prompt then changes near its start. • Threshold compaction replaces the history with a model-written summary when the context is too long (OpenHands’ summarizing condenser, Codex, vLLM Agentic API). This invalidates the cached prefix once per compaction. • Truncation drops the oldest turns on a context error (OpenHands’ default ConversationWindowCondenser). SWE-agent’s polling option elides in blocks. It moves the cut-off only every k turns. Between moves, the prompt is append-only: it grows only at its end, and stays fully cached [83].

#### Equivalent context across requests.

Two requests can also carry the same content spelled differently, such as tool schemas serialized by different SDKs, or the same function under different variable names. A rewrite can map both to one canonical spelling. We define levels J1–J3 for schemas and L1–L3 for code (Section 6, Table 1).

[图注] Table 1: Terms used in this paper.

Term | Meaning
Prefill | Computing the KV cache for prompt tokens; cached tokens skip it.
TTFT | Time to first token, the latency until output starts.
CPU KV tier | Host memory that holds evicted cache blocks for reuse (vLLM’s KV offload [86]).
Harness | Program that runs an agent’s loop of model and tool calls.
Observation | Output of a tool call, sent back to the model.
Elision, marker | Replacing an old observation with a short placeholder (the marker).
Append-only | A prompt that only grows at its end, so it stays cached.
polling | SWE-agent option that elides in blocks of k turns.
Stabilizer | Our gateway stage that defers elisions and applies them in blocks.
Canonical form | One standard spelling for equivalent content.
J1–J3 | Tool-schema rewrites (sort keys, sort tools, normalized schemas).
L1–L3 | Code rewrites (layout, renamed locals, language-neutral form).
EPP | Endpoint Picker, the llm-d Router component that picks a pod.
IPP | llm-d Inference Payload Processor, an Envoy external-processing (ext-proc) service that may rewrite request bodies.
Agentic API | vLLM Agentic API, a stateful Responses-API server.

### 2.1 Methodology

#### Hardware and software.

All GPU experiments run on H100-80GB GPUs in an OpenShift cluster, one GPU per engine unless stated. Engines are unmodified vllm/vllm-openai:v0.23.0 [39] with automatic prefix caching and per-request cached-token reporting (--enable-prompt-tokens-details). Tool-calling engines use each model’s own vLLM tool parser. Multi-replica runs use the llm-d Router with three EPP plugins, approx-prefix-cache-producer, prefix-cache-affinity-filter and token-load-scorer. Together they prefer a pod that already caches the request’s prefix, balanced against load. We evaluate Qwen3-30B-A3B [93], a mixture-of-experts model, plus Mistral-Small-24B, Granite-3.3-8B, Granite-8B-Code [59], Qwen2.5-Coder-7B and 32B [28], Qwen2.5-72B and gpt-oss-120b [66].

#### Data.

We use recorded traffic wherever possible. Agent traces come from the two trace sets that llm-d’s benchmarks replay. AgentX records 393 Claude Code sessions, with prompt block hashes only [78]. Exgentic records 10,056 sessions of five harnesses on six benchmarks, with full messages [18]. We also use public trajectories of OpenHands (SWE-Gym [70]) and SWE-agent (Nebius [62]), the WildChat logs of real ChatGPT conversations [104], and human solutions to programming-contest problems (APPS [24]). We further use CodeSearchNet repositories [29], HumanEval-X [107], live MCP [60] servers, SWE-bench [34] issues, and Microsoft’s public Azure inference trace for request sizes and timing [72]. Synthetic workloads (renamed code, multi-SDK tool serializations) are labeled as such. These datasets are recordings. They give realistic sizes, timing and prefix shape, but not live traffic (Section 8).

#### Measurement rules.

Every comparison sends the same requests to each arm, or configuration under test. Session replays, live-agent runs and Agentic API runs use a fresh engine (empty cache) per run, in random arm order. Tool-call accuracy runs use a fixed order on one engine, with a repeated baseline run bounding any order effect. We compute prefill as prompt tokens minus the engine-reported cached tokens and report latency as TTFT. All intervals are 95% confidence intervals (CIs). For accuracy, we resample whole toolboxes or tasks, so correlated requests are not counted as independent. Text-only numbers are tabulated with their sources in the artifact’s supplementary results (S1–S10), recomputed from the recorded data.

## 3 System

[图注] Figure 1: Our components (blue) in the llm-d stack, based on llm-d’s own architecture diagram. The router’s proxy calls the IPP, which runs our two plugins. It then calls the EPP over ext-proc. The EPP admits the session (thunder-agent) and picks a vLLM pod. vLLM Agentic API runs no model. It stores conversations and sends stateless requests to the router, as in llm-d’s agentic guide.

Figure 1 shows the deployment. CanonKV is a set of stages in the request path. Each stage is optional and fails open. On any error, it forwards the request unchanged. In llm-d, the stages run inside the router as Inference Payload Processor (IPP) plugins, with no extra hop. For other engines, the same stages run in a standalone OpenAI-compatible gateway: 1. History stabilizer (Section 5) batches an agent’s placeholder replacements within a named session. 2. Tool-schema canonicalizer (J1–J3, Section 6) rewrites the tools field into one spelling (sorted keys, normalized schema forms). 3. Code canonicalizer (L1–L3, Section 6) rewrites reference code in the prompt into one form (normalized layout, renamed locals, or a language-neutral form). The gateway also tags each request with a per-tenant cache_salt, a secret-keyed hash of the tenant id. vLLM mixes the salt into its block hashes, so cache entries are shared only within a tenant. Without the salt, prompt caches leak across tenants through timing [90, 23, 80, 91]. For llm-d, the stabilizer and schema stages are Go plugins for the IPP, and we patched vLLM Agentic API (Section 7).

#### Implementation.

The gateway is about 4k lines of Python (a Kubernetes Deployment, two replicas). The IPP plugins are about 3.7k lines of Go. The Agentic API patches are in Rust. The canonicalizers use tree-sitter [84] (code), sqlglot (SQL), and a JSON-Schema allowlist (tools). Stabilizer state lives in process or in Redis. A per-request header turns any stage off, for shadow A/B tests. We developed these components with the help of AI coding agents; the authors reviewed and tested all code and take responsibility for it.

#### Tenant isolation costs reuse (S2).

A second tenant reuses none of an identical prompt. On renamed JavaScript (Section 6), canonicalization’s saving falls from 4.1× with one tenant to 2.3× with 16.

#### Gateway overhead (S1).

With 4 workers, the gateway adds 1.2–1.9 ms median latency per request. It sustains 828 req/s against a GPU-free simulator. Rewriting a function costs 3.0 ms (0.37 ms cached). The Go plugins add 0.09–0.16 ms (schemas) and 0.16 ms (stabilizer).

## 4 Where Agent Prompts Lose Reuse

We find that, in the traffic we study, little reuse is lost across requests. Within sessions the loss depends on the agent. Production Claude Code main agents lose little, but sub-agents, one tool-calling harness, and agents that elide old tool output lose a large share. Sections 5 and 6 evaluate remedies.

#### Production and benchmark agent traces.

We first measure the two agentic trace sets that llm-d’s benchmarks replay (Table 2). AgentX records the hashes of each prompt’s 64-token KV blocks; Exgentic records full messages, which we render into 64-character blocks. For each request, we compare the prompt with the previous request of the same stream (the same agent, sub-agent, or LLM role). We count a rewrite when the previous prompt is not a prefix of the new one.

[图注] Table 2: Exact prefix reuse against the previous request of the same stream, in the agentic traces llm-d replays. A stream is one agent or sub-agent (AgentX) or one LLM role within a session (Exgentic). Rewrite is the share of requests whose previous prompt is not a prefix. Recompute is the share of follow-up prompt tokens after the first changed block of a rewrite. Blocks: 64 tokens (AgentX), 64 rendered characters (Exgentic).

Trace / stream | Requests | Reuse | Rewrite | Recompute
AgentX main agents | 56,798 | 97.5% | 8.7% | 1.8%
AgentX sub-agents | 42,029 | 88.9% | 26.0% | 9.1%
Exgentic, 4 harnesses∗ | 205,052 | 95.8–97.0% | ≤1.0% | ≤0.7%
Exgentic, shortlisting | 15,033 | 71.5% | 32.1% | 27.4%

∗claude_code, openai_solo, smolagents_code, tool_calling.

[图注] Figure 2: All 393 AgentX sessions replayed into one simulated exact-prefix cache with LRU eviction (64-token trace blocks; a single shared cache is the best case). The dotted line is the unbounded cache that produces Table 2. At 4M tokens, 96% of the concurrent miss is eviction and 84% of the spread miss; the divergence share of the miss rises from 1% to 19% as the cache grows.

In AgentX, rewrites cost main agents only 1.8% of prefill. Sub-agent streams are different. In them, 26% of requests rewrite earlier context, costing 9.1% of their prefill. In Exgentic, four of five harnesses keep their prompts almost append-only (at most 1% of calls rewrite). The fifth, tool_calling_with_shortlisting, selects a new subset of about 30 of the environment’s 468 tools before each call. The tool list is rendered before the conversation, so changing it invalidates everything after it. As a result, 32.1% of calls rewrite and 27.4% of prefill is recomputed. The conversation text itself is a prefix of the previous call’s in 99% of calls. Comparing with only the previous request overstates loss. An exact prefix cache can reuse any earlier prompt in the session. Under an unbounded per-session cache, AgentX misses 1.2% of main-agent and 3.9% of sub-agent prompt tokens (0.37B missed tokens in total). Most of the miss is new or unmatched. 58% of it is content appended at the end, and 23% comes from requests that share no block with any earlier prompt. The remaining 19% diverges after a shared prefix, and most of these divergences rewrite the system context or the whole history, not old tool output. The divergence falls at the first block for 80–86% of recomputed tokens, and compaction causes another 14–15%. A history stabilizer could therefore defer at most 17–19% of the divergence recompute, which is 0.3% of main-agent and 1.6% of sub-agent prompt tokens.

Claude Code traffic is close to append-only, so a stabilizer replay of AgentX would report roughly zero gain. Such a replay could not run anyway. It must synthesize token text from the block hashes [50], leaving no placeholders to recognize. The hashes do suffice to simulate eviction. We evaluate the stabilizer on agents that do elide (Section 5). Figure 2 replays all 393 sessions concurrently into one shared exact-prefix cache with LRU eviction. Its smallest capacity, 4M tokens, drops the hit rate from 98% to 59%. For the 30B model in our experiments, this is 366 GiB of KV; one median request alone needs 13 GiB. 96% of that miss is eviction. Eviction fades only near 256M tokens (23 TiB of KV; 1,800 median requests). Spreading arrivals over 48 hours (≈23 sessions concurrent) raises the 4M-token hit rate to 90%. 84% of the miss is still eviction. Arrivals move the knee, not the conclusion.

On production-shaped traffic, node-scale caches lose reuse to eviction; residency scheduling addresses this (Tables 8 and 7). No capacity recovers the rewrite loss.

#### Shared context is identical across requests.

In public datasets, the agents of each harness send one byte-identical shared context, the system prompt plus tools. We measured 6,055 OpenHands trajectories (SWE-Gym, 9 configurations) and 26,679 SWE-agent trajectories (3 models). An exact prefix cache already serves 99.4% and 99.8% of it, respectively. Across the five Exgentic harnesses on one benchmark, J1+J3 merges only 3–8 distinct tool texts (39 to 31 on SWE-bench). Harnesses differ in which tools they offer, not in spelling.

#### Framework differences are mostly semantic (S4).

Three frameworks (LangChain MCP adapters, OpenAI Agents SDK, LlamaIndex) connected to four live MCP servers (124 tools). The same tool reaches the model in three different forms, one per framework. Only an added empty properties:{} is pure spelling; the other differences (strict mode marking all fields required, and LlamaIndex omitting additionalProperties) change meaning.

#### Code recurs verbatim across users (S4).

We simulate an exact prefix cache of unlimited size over two real collections of code. We count only reuse across different users. The collections are 28,804 human contest solutions (APPS) and 18,126 functions pasted into ChatGPT by 1,160 users (WildChat [104]). Although 25–32% of functions have an equivalent twin elsewhere, most twins are already byte-identical. Canonicalizing code therefore reduces context prefill by only 1.03× on APPS and 1.16× on WildChat, where most of the gain comes from removing comments. When SWE-bench issues are replayed with the sizes and arrivals of Microsoft’s Azure trace [72], only about 1% of context tokens are reusable as a prefix. This holds with or without rewriting.

#### Elision rewrites history within a session.

Public trajectories do not record the history policy as sent. We therefore replay every session with at least 8 tool outputs, turn by turn, through an unbounded per-session prefix cache. This covers 5,997 SWE-agent sessions from one dataset shard (171k turns) and 3,877 OpenHands sessions (Table 3). Without trimming, both agents reach a hit rate of about 95%. With sliding elision, the hit rate falls to 70% for SWE-agent’s default and to 40% for OpenHands’ masking at a 5-event window. Each turn one more old observation becomes a marker, changing the prompt near its start. Because the replay cache never evicts, these hit rates are the best any residency scheduler could reach for these prompts. Even so, sliding elision leaves 30.0% of SWE-agent prompt tokens to compute, against 4.8% without trimming (6.3× more prefill). OpenHands masking leaves 59.7% against 5.3% (11×). The stabilizer brings SWE-agent to 18.5%, agent-side batching to 12.1%. Elision is opt-in in current releases. SWE-agent 1.x’s default configuration uses no sliding elision. OpenHands’ configured masking window of 100 events never triggers on these sessions. These rows measure the cost where elision is enabled. Threshold summarization and truncation invalidate the prefix only rarely, keeping hit rates of 93–95% and 85–94%, respectively.

[图注] Table 3: Prefix hit rate when replaying real sessions turn by turn (unbounded per-session cache). Batched policies elide in blocks of k.

History policy | SWE-agent | OpenHands
(5,997) | (3,877)
No trimming | 95.2 | 94.7
Sliding elision (default / window 5) | 70.0 | 40.3
+ gateway stabilizer, k=5 | 81.5 | 61.4
Batched in the agent, k=5 / 10 | 87.9 / 90.7 | 65.7 / 77.0
Summarize at threshold | – | 93.3–94.7
Truncate on context error‡ | – | 85.3–94.2

‡Context limit 50k–200k characters.

#### What deployed harnesses do (S9).

The replays above use policies that current releases make opt-in. We therefore read the context management of 19 widely used harnesses in source at their latest release. 17 are open-source; Claude Code, Amp and Cursor come from documentation (Table 4). No harness elides old tool output on every turn by default. Five rewrite old tool output by default when a threshold is crossed, in batches. Gemini CLI masks old outputs once 30k tokens are prunable [20]. Qwen Code clears old results after an idle period or above 500k characters [75]. deepagents truncates old tool arguments at 85% of the window [15]. Kilo Code and Claude Code clear old results [13]. Qwen Code’s source explains the batching. Clearing only to the threshold would rewrite one more old result on every request. This would break the prompt-cache prefix each time. Batching makes such rewrites rare, but each batch still invalidates the cached prefix after the rewrite point. In total, 16 of 19 harnesses compact their whole history at a threshold. Six change their tool list within a session through tool search or deferred MCP loading, none on every call. Only SWE-agent exposes agent-side batching of a sliding policy, as an opt-in option.

[图注] Table 4: Default context management of 19 agent harnesses, read in the source code of their latest release (S9 lists files and lines). Elide means rewriting old tool output in place.

Default behavior | # | Examples
Elide every turn (sliding) | 0 | SWE-agent, OpenCode [68], Goose (opt-in)
Elide at a threshold, in batches | 5 | Gemini CLI, Qwen Code, deepagents
Compact history at a threshold | 16 | Codex, OpenHands, Cline, Roo
Tool list changes in session | 6 | Codex, Claude Code, Amp, Cursor
Batch or preserve cache | 9 | Gemini CLI, Qwen Code, Goose

Takeaway. Across requests, the agent traffic we study is already byte-consistent (99.4–99.8% of shared context cached). Within sessions, loss concentrates in per-call tool shortlisting (27.4% of prefill recomputed) and sliding elision (70% vs. 95% hit rate, Table 3). At node-scale KV capacities, eviction dominates even production-shaped traffic (Figure 2).

## 5 History Stabilization

Batching an agent’s placeholder replacements inside the agent itself recovers 71–82% of the reuse that sliding elision loses (Table 3). Our stabilizer recovers 46% of it for agents that lack this option, with no measurable change in task success (Section 5).

#### Batching in the agent.

With SWE-agent’s polling, the cut-off for placeholders moves every k turns, so the prompt is append-only in between. The cost is prompts 7–14% longer in the replays below. Each policy received the same 844 turns of 48 sessions on one H100 with Qwen3-30B-A3B (8 at a time, 64 tokens per turn, 3 runs). Compared to sliding elision, batching reduces prefill per turn by 2.3–3.0× and raises throughput by 1.15–1.26×. p99 TTFT does not change significantly (Table 5).

#### The same fix in the serving path.

The history stabilizer brings batching to agents that lack it. For each session that the client names with an x-canon-session header and a tenant id, the stabilizer records what it forwarded in the previous turn. When the agent replaces an older observation with a known placeholder and nothing else changes, the stabilizer keeps forwarding the full text it sent before. We call this deferring the replacement. It applies the deferred replacements together once k are pending or the oldest has waited more than k turns.

[图注] Table 5: Real SWE-agent sessions replayed on Qwen3-30B-A3B (one H100), each policy receiving the same turns, fresh engine per run, 3 runs; sets A and B are the same sessions in separate 3-run batches. Prefill in tokens per turn; TTFT in ms, mean ± 95% CI.

Setup | Policy | Hit | Prefill | p50 | p99 | Turns/s
8 sessions | no elision | 92% | 563 | 104±13 | 549±278 | 7.82
(set A) | sliding (default) | 62% | 2,028 | 235±35 | 684±271 | 6.69
batched, k=5 | 85% | 865 | 112±44 | 607±244 | 7.81
batched, k=10 | 89% | 669 | 94±11 | 598±123 | 7.75
8 sessions | sliding (default) | 62% | 2,028 | 181±137 | 697±360 | 6.69
(set B) | + gateway stabilizer§ | 81% | 1,029 | 106±7 | 515±209 | 7.61
batched, k=5 | 85% | 865 | 111±27 | 578±185 | 7.71
24 sessions | sliding (default) | 61% | 2,010 | 286±25 | 1332±84 | 10.33
+ CPU tier | batched, k=5 | 85% | 851 | 144±15 | 1316±186 | 12.96

§Stabilizer version before span deferral was added; offline, that version reached 84.8% and the final one 81.5% (Table 3).

[图注] Figure 3: History stabilizer (simplified). It defers only the agent’s own elisions of older observations and applies them in batches; any other change is forwarded exactly.

Figure 3 sketches the algorithm. The stabilizer defers only this one kind of change. It is conservative in four ways: • It recognizes only known placeholder formats (SWE-agent 0.7 and 1.x, OpenHands’ &lt;MASKED&gt;, bracketed placeholders), and only in user or tool messages other than the last two. • Any other difference (an edit, a retry or rollback, a changed tool call or result, an image, truncation) is forwarded exactly and resets the session. • The forwarded prompt never exceeds 1.15× the agent’s own prompt, since the agent may have elided to fit its context window. A context-length error from the engine drops the session’s state. • Sessions need an explicit header and a tenant. 121 tests from adversarial cases and randomized edit sequences check these properties; the Go port is checked against them turn by turn (Section 7).

#### Results (S3).

Offline, the stabilizer raises SWE-agent’s hit rate from 70% to 81.5% (Table 3). It stays below agent-side batching (88%), because its default growth bound of 1.15× forces it to apply elisions sooner. Table 6 separates the mechanism from that bound. At equal prompt growth, the stabilizer reaches 85.4% against 87.9% for polling. With k=20 it reaches 87.1% at 1.13× prompts, against 90.7% at 1.14×. The remaining gap is batches applied early at the agent’s context limit.

[图注] Table 6: Reuse versus prompt growth on all 5,997 SWE-agent sessions (unbounded cache). Prompt and prefill relative to sliding elision.

Policy | Hit | Prompt | Prefill
Sliding elision (agent) | 70.0% | 1.00× | 1.00×
polling k=5 (agent) | 87.9% | 1.07× | 0.43×
polling k=10 (agent) | 90.7% | 1.14× | 0.35×
Stabilizer k=5, growth 1.15 (default) | 81.5% | 1.02× | 0.63×
Stabilizer k=10, growth 1.5 | 85.4% | 1.07× | 0.52×
Stabilizer k=20, unbounded | 87.1% | 1.13× | 0.49×
No trimming | 95.2% | 1.64× | 0.26×

On the GPU, an earlier version (84.8% offline) halves prefill per turn relative to sliding elision and raises throughput 1.14× (Table 5). The released version’s gain is likely somewhat smaller. For OpenHands’ masking, which keeps only the last 5 events, it raises the hit rate from 40% to 61%. The hit rate reaches 74% if the forwarded prompt may grow to 2× the agent’s own. On the GPU, over 393 turns and 3 runs, it reduces prefill per turn by 33% and raises throughput by 12%.

#### When it does not help.

Batching helps only while histories stay cached between turns. When concurrent sessions evict each other, batching gains little (Table 8); a 96 GiB CPU tier (Table 5) or a residency scheduler restores the gain. The stabilizer has no effect for agents that summarize or truncate (Table 3). It also has no effect at OpenHands’ configured masking window of 100 events, which never triggers on these sessions.

#### Capacity on a pool (S10).

To see whether the prefill saving becomes capacity, we ran a 4-pod llm-d pool. Each pod has one H100 and 8 GiB of KV cache, with prefix-cache- and load-aware EPP scoring and the stabilizer as an IPP plugin. Real SWE-agent sessions with sliding elision arrive as a Poisson process for 10 min. Each sends its turns after a 2 s mean tool time, with the stabilizer on or off per request (Table 7). Below saturation, it cuts prefill per turn by 47% at 40 sessions per minute and by 33% at 90. It lowers median TTFT by 18–24% up to 100 sessions per minute. Capacity does not rise. From 110 sessions per minute, the pods evict each other’s histories (hit rate toward 33% in both arms). p99 TTFT is then no better, because the stabilizer keeps prompts slightly longer. Under a p99 TTFT target of 1 s, both arms sustain 100 sessions per minute but not 110. Byte stability saves work only while histories stay resident, which is why we pair it with residency scheduling.

[图注] Table 7: Open-loop session arrivals on a 4-pod llm-d pool (one run per point; 3-run replays vary by s.d. ≤4%, Table 8). Prefill in tokens per turn; TTFT in ms.

Sessions/min | Stabilizer | Hit | Prefill | p50 | p99
40 | off / on | 59% / 79% | 2,037 / 1,086 | 73 / 60 | 196 / 175
80 | off / on | 48% / 70% | 2,583 / 1,562 | 102 / 78 | 278 / 268
90 | off / on | 44% / 64% | 2,789 / 1,853 | 116 / 90 | 334 / 331
100 | off / on | 39% / 53% | 3,038 / 2,399 | 141 / 116 | 790 / 814
110 | off / on | 35% / 42% | 3,229 / 2,957 | 221 / 214 | 1,857 / 2,420
120 | off / on | 33% / 37% | 3,333 / 3,203 | 986 / 1,195 | 3,984 / 5,010

#### Combined with a residency scheduler.

We ran ThunderAgent [37] (commit 7ddc861, capacity scheduling, 1 s interval) in front of one H100 whose KV cache we limited to 8 GiB. We replayed the same 1,729 turns of 96 SWE-agent sessions, 32 at a time. Tool time was seeded exponential (mean 2 s), with 3 runs each and the cache reset before each run (Table 8). With requests sent directly to the engine, sessions evict each other and the stabilizer saves only 7% of prefill under elision. ThunderAgent keeps untrimmed sessions resident (34% → 86% hit rate), but with elision reaches only 56%. Adding the stabilizer then cuts prefill per turn by 38%, from 2,277 to 1,415 tokens, recovering 63% of the gap to untrimmed prompts. Together they cut prefill 52% relative to elision sent directly, against 23% for the scheduler and 7% for the stabilizer alone. ThunderAgent’s pausing lowers median TTFT but raises p99 TTFT to 46–71 s (this p99 includes paused time). It also lowers turns per second by 21–30% in this single-GPU closed loop; we did not tune it.

[图注] Table 8: Residency and byte stability combined, on 96 real SWE-agent sessions (1,729 turns, 32 concurrent, 2 s mean tool time) on one H100 with an 8 GiB KV cache; mean of 3 runs (s.d. ≤4% of the mean for hit rate and prefill). Prefill in tokens per turn. Last rows: stabilizer as an IPP plugin in a stock llm-d router (Section 7).

Scheduler | History | Hit | Prefill | p50 (ms) | p99 (s) | Turns/s
direct | no trimming | 34% | 4,272 | 922 | 2.6 | 4.76
sliding elision | 43% | 2,942 | 160 | 1.1 | 5.69
+ stabilizer | 48% | 2,737 | 154 | 1.2 | 5.73
ThunderAgent | no trimming | 86% | 904 | 73 | 70.8 | 3.74
sliding elision | 56% | 2,277 | 114 | 49.6 | 4.01
+ stabilizer | 73% | 1,415 | 85 | 46.2 | 4.10
llm-d router | no trimming | 74% | 1,719 | 80 | 120.7 | 3.44
+ thunder- | sliding elision | 56% | 2,265 | 102 | 124.6 | 3.26
agent | + IPP stabilizer | 70% | 1,580 | 81 | 123.2 | 3.35

#### Multiple replicas (S3).

By default, the stabilizer holds its state in one gateway process. With several replicas, it stores the state in Redis with an atomic compare-and-set (0.77 ms per request vs. 0.35 ms locally). Across 2 replicas × 2 workers with random routing, all 275 requests then forward what a single instance would, 190 of 275 without it. Every request always carries only content the agent sent.

#### Task success (S3).

Replays fix the agent’s actions, so they cannot measure task success. We therefore ran SWE-agent v1.1.0 with Qwen3-30B-A3B on 100 SWE-bench Verified [65] tasks, scored by SWE-bench’s official test harness. Each run used an engine with an empty cache and allows 75 model calls per task. We compare three configurations, sliding elision sent directly (4 runs), the same agent through the stabilizer (3 runs), and polling=5 (3 runs). Mean resolve rates are 15.5%, 15.0% and 17.3%; identical baseline runs differ by up to 7 tasks. A paired bootstrap [16] over tasks and runs gives stabilizer minus baseline −0.5 points [−5.3, +4.3] and polling=5 minus baseline +1.8 [−2.6, +6.6]. Two one-sided tests (TOST) [77] show the stabilizer equivalent to the baseline within ±4.6 points. Compared to the baseline’s 3,010 tokens, the stabilizer reduces computed prefill per call to 1,794 tokens and polling reduces it to 953. Total model time does not fall with the stabilizer (7,763 vs. 7,828 s per run), because decoding dominates; polling cuts it 17%. The stabilizer configuration reaches the agent’s context limit more often, by 4.4 exits per run (CI [0.0, 9.2]). Deferred elisions keep old output for up to k more turns, so the growth bound should keep forwarded prompts below that limit.

Takeaway. Batching placeholder replacements recovers 71–82% of the within-session loss in the agent, and 46% in the serving path (Table 3), with no measurable change in task success (Section 5). The serving-path version costs a placeholder list per agent version and a session header.

## 6 Canonicalizing Equivalent Context

Where context is re-spelled across requests, the gateway can rewrite it into one form, so that an unmodified exact-match cache serves all spellings. We evaluate code and then tool schemas, covering validation, prefill savings, and accuracy cost.

### 6.1 Code

Coding assistants put reference code in the prompt. This can be a team’s helper functions under each developer’s own names, or the same algorithm in another language. The code canonicalizer rewrites each reference function, using tree-sitter for Python, JavaScript and Java, to the highest level that is sound for it. L1 normalizes layout and drops comments. L2 also renames every local name in order of first use (f0, v0, …), keeping library and field names. L3 translates the function into a small language-neutral notation, so equivalent Python, JavaScript and Java share text.

[图注] Figure 4: Equivalent code, different tokens. Both functions rewrite to one canonical text, so the second request reuses the first one’s KV cache. The binding line maps canonical names back to the user’s.

Figure 4 shows an example. When a level cannot handle a construct, the function falls back to the next lower level. The code the user asked to edit is never rewritten. Operations whose meaning differs across languages, such as Python’s floored % and JavaScript’s truncated %, map to distinct operations. A differential tester runs the original and the rewritten version of every HumanEval-X function on the same inputs, and compares their outputs (Table 9). The inputs are the benchmark’s own plus 40 randomly mutated inputs per task, run in each language’s real runtime. The tester exposed five rewrite errors (e.g. Java compound assignment); after correction, 25.6k executions produce 0 mismatches.

[图注] Table 9: Differential soundness of code rewriting on HumanEval-X [107] (164 tasks). Every rewritten function was run on the benchmark’s inputs plus 40 mutated inputs per task, in the original runtime.

Language | Level | Functions | Executions | Mismatches
Python | L3 | 85 | 3,078 | 0
Python | L2 | 141 | 6,653 | 0
JavaScript | L3 | 66 | 2,725 | 0
JavaScript | L2 | 133 | 6,266 | 0
Java | L3 | 35 | 1,570 | 0
Java | L2 | 114 | 5,324 | 0

[图注] Table 10: Where code savings come from (Qwen2.5-Coder-7B, 90 sequential requests per cell): prefill reduction vs. baseline, on synthetic workloads (renamed or rotated-language reference code, plus an identical-text control). Sort is the stable order of retrieved functions only.

Workload | Sort | L1 | L2 | L3 only | All
JS rename (synthetic) | 1.00× | 0.97× | 3.90× | 1.54× | 4.07×
Py rename (synthetic) | 1.01× | 0.98× | 5.02× | 1.56× | 4.94×
Cross-language (synth.) | 1.04× | 1.00× | 2.50× | 2.51× | 2.51×
Identical (control) | 1.02× | 0.97× | 0.97× | 1.02× | 1.00×

#### Savings (S5).

Table 10 separates the mechanisms. On synthetic workloads where each developer renames a team’s functions, L2 provides most of the saving, reducing prefill by 3.9–5.0× at an 81–85% hit rate. Cross-language traffic gains 2.5× from L3. The savings are the same on six models, and under a 2 GiB KV cache throughput rises 2.6×. Real traffic contains little re-spelled code, so we do not expect such gains there. Behind the llm-d Router with 4 pods, renamed prompts share no prefix for the EPP to route by (2% hit rate). Canonicalization creates a shared prefix, reducing pool-wide prefill 4.3×.

On real CodeSearchNet repository sessions it reduces prefill only 1.14–1.22×, almost entirely from stable ordering of retrieved functions. Only 0.1–2.7% of functions recur under other names.

#### Renamed code can hurt answers (S5).

When reference code is only background, as eight unrelated functions in the prompt, canonicalization leaves the HumanEval [12] pass@1 unchanged on the Qwen2.5-Coder models (p≥0.37). It lowers the pass@1 by 7.7 points on Mistral (p=0.017). The harder case is a task that must call a helper defined only in the context, found by its documentation (Table 11). On 150 such tasks, full canonicalization costs four of six models 10–56 points, mostly where L3 drops the docstring the task points to. Limiting rewriting to L1, which keeps names, removes the loss for four models but costs Mistral 20 points and Qwen2.5-72B 9. No single level is safe for every model. The gateway therefore exposes the level as a per-model cap and a per-request header for shadow A/B tests. Two variants recover part of the loss, keeping documentation comments in L3 or using content-derived canonical names translated back in the answer. Granite’s pass rate nearly doubles, from 24.7 to 48.0.

[图注] Table 11: Tasks that must find and call a renamed helper defined in context (150 per model). Pass rate (%); ∗ marks p<0.05 vs. baseline, paired sign test. L3+doc keeps documentation. Addr. means content-addressed names mapped back in the answer.

Model | Base | All levels | L3+doc | Addr. | L1 only
Qwen2.5-Coder-7B | 91.3 | 76.0∗ | 84.7∗ | 76.7∗ | 89.3
Qwen2.5-Coder-32B | 86.7 | 82.7 | 86.0 | 84.7 | 86.0
Qwen2.5-72B | 84.7 | 82.0 | 83.3 | – | 75.3∗
gpt-oss-120b | 91.3 | 74.0∗ | 76.7∗ | – | 90.7
Mistral-Small-24B | 88.0 | 78.0∗ | 84.7 | 79.3∗ | 68.0∗
Granite-8B-Code | 80.7 | 24.7∗ | 50.0∗ | 48.0∗ | 80.0

### 6.2 Tool schemas

Client libraries (SDKs) generate tool schemas from typed code, and different SDKs spell the same tool differently. We serialized 300 tool sets from the public Hermes function-calling dataset [63] through six client stacks. No set is spelled the same by all six (4.0 distinct texts per set on average). We define three levels that rewrite the tools field before the chat template renders it. J1 sorts object keys (JSON objects are unordered). J2 sorts tools by name (off by default). J3 normalizes equivalent schema spellings. It drops auto-generated titles, inlines shared $defs, and removes empty defaults such as items:{}. It also writes an optional field as its plain type instead of a type-or-null union. It leaves any schema using a keyword outside an allowlist (e.g. allOf, conditionals) unchanged. We validate J3 by testing rather than proof. For 3.6k schemas, we generated 144k valid and deliberately invalid argument objects. A JSON-Schema validator accepts exactly the same objects under the original and the rewritten schema. One difference remains. J3 treats an explicit null for an optional field as omitted.

#### Savings (S6).

On the 211 Hermes toolboxes with at least four tools, the six spellings render to 3.00 distinct prompts per toolbox. J1 reduces this to 2.41, and J1+J3 to 1.15. We also test 49-tool toolboxes (7–10k-token prompts) in a uniform six-SDK mix, a worst case for the baseline. On Qwen3-30B-A3B, Mistral-Small-24B and Granite-3.3-8B, capacity rises 1.5–2× under a p99 TTFT ≤ 5 s target. On SGLang [106], a second serving engine, prefill falls 1.8× rather than 2.3×. The effect is not specific to vLLM. With a 96 GiB CPU KV tier, however, both arms hit 99.9% and the capacity gain shrinks to 1.0–1.5×. Offload stores every variant that canonicalization would have merged. Canonicalization without a CPU tier roughly matches the baseline with one; combining them gives no further gain.

[图注] Table 12: Tool-call function-name accuracy (%), 1,266 paired requests per model (211 toolboxes × 6 SDKs), temperature 0. Change vs. Base in points with a 95% CI that resamples whole toolboxes; ∗ marks a CI that excludes 0. J1–J3 = J1+J2+J3, all levels.

Model | Base | J1 | J3 only | J1+J3 | J1–J3
Qwen3-30B-A3B | 96.9 | −0.2 | +0.1 | −0.2 | −1.3
Mistral-Small-24B | 94.7 | −1.5∗ | −0.6 | −1.9∗ | −0.9
Granite-3.3-8B | 96.9 | −1.2 | −0.2 | −1.3 | −1.5
Distinct prompts/box | 3.00 | 2.41 | 2.01 | 1.15 | 1.15

#### Per-call tool shortlisting.

The shortlisting harness of Table 2 re-selects its tools on every call. A gateway can instead send, per stream, the union of all tools offered so far, appending newly offered tools at the end. The tool list then only grows. Replayed offline on its 15,033 calls, this raises reuse against the previous call from 71.5% to 91.9%. It reduces computed prefill 3.1×, at the cost of 14% longer prompts. We measured the accuracy cost on a live engine. We sent 1,063 sampled calls from the 300 sessions twice at temperature 0 to Qwen3-30B-A3B, once with the recorded shortlist and once with the pinned union. We scored both against the tool call that the session’s original model records (one of three frontier models). Pinning costs 1.7 points of agreement (62.4% vs. 64.1%, paired session-clustered CI [−4.7,−0.6]) at 40% longer prompts on this sample. The cost is uneven across ground-truth models, from a gain of 1.4 points against DeepSeek-V3.2’s recorded calls to losses of 3.8 against Kimi-K2.5’s and 3.0 against Gemini 3 Pro’s. On the 341 calls where the arms coincide, repeating the request changes the answer 6.5% of the time. Engine nondeterminism at temperature 0 is thus of the same order as the cost of pinning.

#### Key order matters to some models.

We measured tool-call accuracy with each model’s own vLLM tool parser on 1,266 paired requests per model (Table 12). Key sorting alone (J1) costs Mistral 1.5 points (22 requests lost, 3 gained) and nothing on Qwen3. J3 alone, which keeps the client’s key order, stays within ±0.6 points on all three models. It merges less, leaving 2.0 distinct prompts per toolbox instead of 1.15. Argument validity is unchanged everywhere; repeating identical requests changes 0–4 answers.

### 6.3 When does rewriting reduce latency? (S7)

At light load TTFT grows almost linearly with computed prefill (cp=20–24​μs per token on one H100 with Qwen2.5-Coder-7B). A rewrite therefore pays off when it saves about 42–50 tokens per millisecond of rewrite cost. Renamed and cross-language code saves 400–1,800 tokens and 6–31 ms; real repository sessions are near break-even. Because the saving depends on the traffic, the gateway decides online per tenant or repository with an ϵ-greedy controller fed by cached_tokens. On a mixed population, it enabled rewriting only for the team with renamed shared code (median TTFT 54 to 32 ms). It captured 90% of the always-on saving.

Takeaway. Canonicalization preserves program semantics in our differential tests (Table 9), adds little latency (Section 3), and reduces prefill where equivalent context is re-spelled (Table 10). In the agent traffic we study such context is rare (Section 4). A CPU KV tier recovers much of what canonicalization would save for tool schemas. Its effect on answer accuracy depends on the model (Tables 11 and 12).

## 7 Fitting Into llm-d

[图注] Table 13: llm-d agentic use cases, what breaks their prefix, and the fix. All rows are built and measured here.

Use case | What breaks the prefix | Fix (where)
Coding agents with sliding elision | old tool output replaced by markers every turn | history-stabilizer plugin (IPP; Section 5)
Responses API agents | compaction call, tool_search loads, tool-call cap | Agentic API patches (below)
Toolboxes from several SDKs | re-spelled schemas; re-encoded bodies [53] | canon-tools plugin (IPP)
Multi-tenant pools | cross-tenant timing leaks [23] | per-tenant cache salt

Table 13 maps llm-d’s agentic use cases to what breaks their prefix and where a fix belongs. We built and measured three components, a history-stabilization plugin, a tool-schema plugin for the IPP, and patches to vLLM Agentic API.

#### History stabilization in the router.

The IPP runs before the EPP, so the EPP’s scorers see the stabilized prompt. Our history-stabilizer plugin [49] is a Go port of the gateway’s stabilizer. It reads the session id from the same headers as llm-d’s agent-identity plugin [48] (x-session-id, and the headers Claude Code, OpenCode and Codex send). One header therefore drives both stabilization and ThunderAgent admission [52]. Like canon-tools, it splices only the messages bytes. On 18,155 turns of 730 sessions (240 real trajectories), the Go and Python versions forward byte-identical prompts. In a stock llm-d router with thunder-agent in front of the engine of Table 8, per-request headers turned it on or off (last rows). With elision, it cuts prefill per turn by 30% (2,265 to 1,580 tokens) and median TTFT by 21%. This is below the 1,719 tokens of untrimmed prompts, which are longer. In every configuration llm-d’s alpha admission gate held paused sessions up to two minutes (p99, Table 8).

#### A tool-schema plugin for the Inference Payload Processor.

The llm-d Inference Payload Processor (IPP) [49] is a pluggable Envoy external-processing (ext-proc) [17] service beside the router’s proxy. It sees the full request body and may rewrite it. The IPP chooses which pool serves a request, and the EPP chooses the pod. This makes the IPP the natural place for J1–J3. Our Go plugin, canon-tools, replaces only the bytes of the tools field and forwards the rest of the body verbatim. A 29-line IPP patch adds this raw forwarding, so unmodified fields are never decoded and re-encoded [53]. It offers J1+J3 and an order-preserving level. Its output is byte-identical to our Python reference on 169,578 differential cases. These cover every Hermes tool set in six SDK spellings, MCP tool sets, adversarial and 30k fuzzed schemas. On Qwen2.5-Coder-7B with a 600-request six-SDK mix of Hermes toolboxes, it reduces computed prefill by 2.7× (80.3k to 29.7k tokens). This matches the Python gateway on the same engine. Sending Table 12’s requests through the plugin to Mistral matches. J1+J3 reaches 81% hit at −1.8 points of accuracy. The order-preserving level reaches 67% at a non-significant −0.6.

#### Patches to vLLM Agentic API (S8).

llm-d’s agentic guide [47] deploys this server in front of the llm-d Router. It keeps Responses-API conversations in Postgres and rebuilds each turn’s prompt from storage. We patched five paths that rewrite the prefix [3] (1,401 Rust tests pass). The compaction call dropped the tools, reasoning settings and cache_salt. tool_search rewrote the catalog and reinserted loaded tools mid-list. Compaction could fire mid tool loop. Built-in tools vanished after the max_tool_calls cap. cache_salt was not carried across turns. A test client drives multi-turn conversations with tools, tool_search, compaction and a call cap (Table 14). We tested on Qwen3-30B-A3B (24 conversations × 3 runs per version, fresh engine each). The default patches raise the cached share of the compaction summary call from 1.6% to 92%. The round after the tool-call cap rises from 11% to 99%. On the main workload, the default patches reduce prefill per completed conversation by 28% against stock v0.9.0 (14,052 to 10,102 tokens). Two opt-ins, a frozen tool_search tool list and turn-boundary-only compaction, reduce it by 61% (to 5,490). Total prefill per run falls 38% and 64%. Turn-boundary compaction also removes 35 failed requests caused by mid-loop compaction in the stock server. The tool_search change has a cost. Calls to not-yet-loaded tools rise from 4.1% to 10.2% of responses (7.8% with opt-ins), and failed responses rise from 12 to 27. The catalog therefore needs a loaded/unloaded marker before upstreaming.

[图注] Table 14: vLLM Agentic API on Qwen3-30B-A3B. The share of each upstream call’s prompt served from cache, by call position. Stock v0.9.0 / patched (defaults) / patched with opt-ins; the last row is on main, where the tool-call cap is enforced.

Call | Stock | Patched | + opt-ins
Within a tool loop | 88.9 | 89.1 | 87.8
Turn boundary | 98.5 | 98.6 | 98.4
After a tool_search load | 43.8 | 47.9 | 93.7
Compaction summary call | 1.6 | 92.4 | 98.3
First call after compaction | 79.9 | 82.4 | 72.0
After the tool-call cap (main) | 10.9 | 98.6 | –
Total prefill per run (k tokens) | 285 | 178 | 102

#### Two rules for every stage.

Never re-serialize a field a stage does not change. Treat key order in tool schemas as meaningful [9]: it reaches the prompt and can change answers (Table 12).

## 8 Testbed Operating Experience

Running our components against real engines and agents (Table 15) surfaced failures that offline replays missed. These failures would silently remove the benefit in production.

[图注] Table 15: Where each component ran, and how it was exercised.

Component | Exercised by | Status
Gateway + stabilizer | 3 live SWE-bench runs (16.6k calls; in one, 2,878 deferrals, 64 resets, 0 fail-opens) | Kubernetes Deployment, 2 replicas
Schema and code canonicalizers | 9 GPU workloads, 6 models, 1–4 engines | same gateway
IPP plugins | 170k schema differential cases, 18k stabilizer golden turns, 9 llm-d runs | need a 29-line IPP patch
Agentic API patches | 1,401 Rust tests; 72 conversations per version | not yet upstreamed

#### Version drift in agent output.

Symptom. The stabilizer deferred nothing on SWE-agent 1.x. Cause. SWE-agent 1.x changed its placeholder text, so every elision looked like an edit and reset the session. Signal. A deferral rate near zero with many resets means the placeholder list is stale.

#### Re-encoding changes prompts.

Symptom. Hit rates drop with no client change. Cause. A stage decodes the body into a map and encodes it again, reordering keys; two llm-d Router components did (issues #2590, #2621 [53]). Signal. Hash the rendered prompt before and after each stage, as in our differential tests.

#### Engine behavior that templates hide.

Symptom. A patch that looks correct still misses the cache. Cause. vLLM v0.23 drops every tool from the rendered prompt when tool_choice is none. Our compaction patch therefore keeps tool_choice at auto and retries without tools if the model calls one. Likewise, the Qwen3 chat template and gpt-oss’s Harmony format drop earlier turns’ reasoning, invalidating the prefix at every new user turn. Signal. Read the per-request cached tokens by position (Table 14).

#### Added latency in the hop (S8).

Symptom. 42 ms is added to every request on a reused connection. Cause. With several workers, the inherited listening socket hides its protocol, so Nagle’s algorithm is never disabled [61] (TCP_NODELAY). A three-line patch reduces it to 0.34 ms.

## 9 Related Work

#### Keeping cached prefixes alive.

Our work builds on exact prefix sharing [39, 106, 100, 35]. Agent-aware engines keep an agent’s KV cache resident across tool calls or workflow steps (InferCept [1], Continuum [40], KVFlow [71], Pythia [102]). Agentix schedules agent programs [57]. Pensieve [101] and CachedAttention [19] tier multi-turn state. Routers send requests to the replica holding their prefix [81, 103, 7], with llm-d adding session affinity [51]. Mooncake [74] and CacheGen [46] add storage tiers. These systems assume the next prompt starts with the previous one’s bytes. Our work makes this hold more often, and composes with them.

#### Residency versus byte stability.

ThunderAgent [37] pauses and restores agent programs to avoid KV thrashing. Its cost model assumes recompute arises only from eviction. We study the complementary source, prompt rewrites, which no residency policy avoids (Table 8).

#### Keeping prompts byte-stable.

Harnesses keep prompts stable by convention [14, 22, 73, 4, 69, 83], following vendor guidance [67, 5, 31]. The cache boundary’s position affects cost and latency [56]. TokenPilot [92] and ReFold [82] batch their rewrites inside the agent. LiteLLM hashes a sorted-key prefix to route [43]. Copilot traces show 90% KV hits within a turn but 55% across turns [44]. TraceLab [108] and cloud traces [87] characterize reuse. We work in the serving path and validate every rewrite.

#### Approximate and semantic reuse.

Position-independent reuse [98, 26, 95, 58, 55, 97, 99, 30, 54], semantic reuse [105, 94, 8, 11] and new application APIs [21, 41] trade exactness or compatibility. We reuse KV only for identical text.

#### Context management and code.

Observation masking, summarization [42, 38] and prompt compression [32, 79, 25] reduce token counts and lose prefix reuse (Section 4). Clone detectors normalize identifiers as L2 does [36, 76, 33]. Renaming hurts code models [88, 10]. Reordering LLM queries raises reuse in relational analytics [45].

## 10 Lessons and Limitations

#### Lessons.

1. Measure redundancy before canonicalizing. Re-spelled context was rare in every trace (Section 4). 2. Examine reuse within sessions. Loss concentrated in tool shortlisting (27.4%, Table 2) and elision (95% to 70%, Table 3). Pinning and batching recover most of it. 3. Residency and stable bytes need each other. ThunderAgent recovered eviction losses (34% to 86%) but not rewrite losses (56%). Together they cut prefill 52%, against 23% from the scheduler and 7% from the stabilizer (Table 8). Once a pool saturates, the stabilizer saves little (Table 7).

#### Guidance for operators.

Prefer an agent’s own batching option. Otherwise, enable the stabilizer with a growth bound below the agent’s context limit (Section 5). Pin growing tool lists for shortlisting harnesses (1.7-point cost). Prefer a CPU KV tier to canonicalization, and canonicalize only where telemetry shows re-spelled context (Section 6).

#### Threats to validity.

Prevalence. Sliding elision is opt-in in current releases (Table 4); threshold rewrites are the default. Granularity. Trace blocks are 64 tokens or characters (vLLM uses 16), so partial-block reuse is not counted. Replay fidelity. Replays fix the agent’s actions and, except in Tables 8 and 7, use unbounded caches. Figure 2 is a simulation (approximate LRU, one best-case shared cache, all sessions concurrent). Its ideal row reproduces the trace’s unbounded measurement, but its eviction dynamics were not validated against an engine. Scale. One model per live run; task success rules out only effects above about 5 points. Mechanism. The stabilizer re-sends content the agent dropped, so privacy-eliding sessions should not send a session id. Deployment. No component has served production traffic; the stabilizer needs a session header.

## 11 Conclusion

Batched history rewrites and node-scale eviction still lose prefill. ThunderAgent, a residency scheduler, keeps an agent’s KV cache in memory between tool calls. Our history stabilizer batches an agent’s history rewrites in the serving path. Together they remove 38% of the prefill that ThunderAgent leaves. Without a residency scheduler, sessions evict each other’s cache, and the stabilizer saves only 7%. We will release all code and results.
