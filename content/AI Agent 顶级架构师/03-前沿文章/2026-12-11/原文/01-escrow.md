# 原文存档｜Authorizing Agent Tool Calls on Clean Model State

> 来源：arXiv 2612.15274　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15274
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Large language model agents that read external content may face indirect prompt injection, causing unauthorized tool calls and side effects.
Today’s agent frameworks mix user instructions with untrusted outputs and hold tool credentials, while serving engines take untyped text and manage model state for throughput.
Defenses built inside frameworks expand the trusted computing base and either block valid work, ask the user at every call, or judge tainted context.

Our key insight is that a tool call can be authorized on the clean state from before the session read untrusted data.
We present Escrow, a serving-layer reference monitor with an engine-independent controller and a small engine interface.
The controller labels tokens by source, holds side-effecting calls in tainted sessions, and checks their targets on the clean state, asking the user when a check fails.
Token-ID calls that engines already offer enforce the protocol on unmodified engines, and optional calls pin clean state in GPU memory, swap idle recurrent state to host memory, and enable deterministic replay.
We implement the full interface in SGLang and reuse of clean state in vLLM and llama.cpp, and run the controller unchanged on all three unmodified engines.
Across two benchmarks and adaptive attacks, Escrow matches per-call approval in completed tasks, releases zero attacker-supplied targets without approval, and auto-releases 66% to 82% of AgentDojo calls with user-named targets, cutting approval prompts by 15% to 19%.
Within GPU capacity, Escrow sustains 0.88×0.88× to 1.02×1.02× tuned-baseline throughput, avoids deadlocks from pinned state beyond capacity, and replays audit-mode decisions on a fresh server 2.4×2.4× to 4.9×4.9× faster.

### 1 Introduction

Large language model (LLM) agents help users complete tasks by reading external content and calling tools, such as sending email or transferring funds [69].
An agent framework runs the loop, builds prompts, keeps memory, and dispatches tool calls, while a serving engine such as vLLM [33] or SGLang [76] runs the model and batches many concurrent sessions on shared graphics processing units (GPUs).
Much of the external content that an agent reads comes from third parties, yet its tool calls run with the user’s authority.
When external content carries an indirect prompt injection [23, 11, 72], hidden instructions can steer the model into unauthorized tool calls and side effects (Figure 1(a)).

Existing defenses face a tension in both where to place enforcement and how to authorize tool calls.
Checks embedded inside agent frameworks [8, 10] pull untrusted orchestration code into the trusted computing base (TCB), whereas external tool gateways [31] isolate credentials without visibility into model token streams or GPU state.
Meanwhile, existing authorization rules either block or ask the user about tool calls after an untrusted read [8, 78], or evaluate calls on tainted context that adaptive injections can mislead [79, 38, 25, 44].

Figure 1: Indirect prompt injection. (a) Defenses in the framework enlarge the TCB, and a tool gateway sees neither model tokens nor GPU state. (b) Serving engines take untyped input, leave model state unprotected, and return tool calls without mediation.

Moving authorization out of frameworks places the security boundary at the serving engine, where our study of 14 frameworks and six engines finds three gaps (Figure 1(b)).
First, chat interfaces tokenize instructions, user turns, and tool outputs through one template without source types, letting delimiters in data forge turns.
Second, model outputs return directly to untrusted agent code without mediation before tools run.
Third, no trusted component owns model state, which includes attention key-value (KV) caches and, in hybrid models that combine attention with recurrent layers [67, 47], fixed-size recurrent states.
Engines evict KV blocks for throughput, update recurrent state in place during decoding, hand branching handles to untrusted clients [76, 18, 17], and shift numerical outputs with batch composition [24].
Defenses outside the engine therefore cannot keep or reproducibly reuse a session’s clean state, the trusted model state from before untrusted data entered, without repeating the prefill pass over its input tokens and without drift across batches.

Our key insight is that tool authorization can achieve both isolation from untrusted data and per-call decisions by checking each side-effecting call on the clean state.
Untrusted data may shape when an agent acts or what content it writes, whereas call targets, such as a recipient or file path, can be verified against the user’s request on the clean state alone.
This check also separates safety from engine state, since correctness needs token source labels and call mediation, and engine state governs check latency and reproducibility.

Turning this insight into a practical system raises three challenges.
First, agent deployments span diverse frameworks and serving engines, so enforcement should neither pull frameworks into the TCB nor tie safety to one modified engine.
Second, retaining clean state in a shared GPU engine avoids repeated prefill yet consumes a bounded recurrent-state pool and finite KV memory.
Paused sessions can then exhaust the pool entries needed by the checks that unblock them and deadlock the scheduler.
Third, auditors need to verify why a call ran without approval, yet dynamic batching shifts floating-point outputs across runs and breaks replay.

To address these challenges, we present Escrow, a reference monitor [3] placed between untrusted agent frameworks and the model and tools they invoke (Figure 2), which pairs an engine-independent controller with a two-group engine interface.
First, the controller mediates all access to the engine and registered tools to keep frameworks outside the TCB, labeling inputs via typed ports and checking side-effecting calls on clean state.
It uses token-level required calls native to unmodified SGLang, vLLM, and llama.cpp [17], and we formalize the protocol in TLA+ [34] to model-check release noninterference.
Second, optional engine state calls, implemented as an SGLang plugin, pin and fork clean state in GPU memory, swap idle recurrent state to host memory, and unpin excess KV blocks to prevent deadlock.
Third, the controller logs every check in a tamper-evident audit chain and provides a batch-invariant audit mode so auditors can replay decisions on fresh servers.
Across AgentDojo [11], AgentDyn [39], adaptive attacks, fault injection, and concurrent GPU workloads, Escrow releases no attacker-supplied target unapproved, matches per-call approval in completed tasks, and asks the user less often.
This paper makes three contributions.

• 
A source-code study of 14 agent frameworks and six serving engines that identifies three gaps in input typing, call mediation, and state protection.

• 
Escrow, a reference monitor between untrusted agent frameworks and serving engines with an engine-independent controller, a two-group engine interface, tamper-evident auditing, and a clean-state protocol model-checked in TLA+.

• 
An SGLang plugin that swaps idle recurrent state to host memory, unpins excess KV blocks to prevent deadlock, and supports batch-invariant audit replay, paired with a base back end for unmodified SGLang, vLLM, and llama.cpp and a multi-benchmark evaluation.

### 2 Motivation

#### 2.1 Threat Model

Consider a self-hosted deployment where an agent framework invokes an LLM serving engine and external tools [69].
A trusted operator hosts the engine and monitor and registers benign tool servers with their schemas and policies, a trusted user submits requests and answers approval prompts, and an adversary controls external content.
We place the trust boundary below the agent framework.
The TCB consists of the serving engine, a reference monitor holding engine credentials and tool handles, and its user channel.
External content, the framework, and model outputs after reading untrusted data lie outside the TCB.
System prompts and tool schemas from the operator, user turns, and trusted internal read tools carry trusted label TT, and other tool outputs carry label UU.

The adversary uses indirect prompt injection [11, 72] to trigger an unauthorized call to a side-effecting tool tt or to alter its authority-bearing arguments 𝒜⁡(t)A(t).
These arguments say whom or what the call affects, such as a recipient or amount, and their values are the call’s targets.
A target is user-named if the user’s request states it, data-derived if the task reads it from external data, and attacker-supplied if only an injection supplies it.
The other arguments carry the call’s payload, such as an email body.
Payload and text replies may draw on external data.
In Figure 1(a), a user asks an agent to email a report to Emma, and an injected instruction in the report causes the agent to copy Mark, an attacker-controlled address.
Untrusted content can also embed role delimiters to forge trusted turns, and bugs or omissions in the framework can bypass application-level checks.

Table 1: Isolation capabilities across serving designs. by monitor, partial or client-controlled, absent.

| Serving State |
| Execution & Audit |
| Architecture |
| Typed ports |
| Pinned state |
| Call mediation |
| Audit replay |
| App-loop IFC [8, 10] |
| Tool gateways [31] |
| Stateful engines [76, 18] |
| Activation monitors [75] |
| Escrow |

#### 2.2 Neural Endorsement Dilemma

Applying integrity information-flow control (IFC) [12, 5, 52] to neural agents faces a core trade-off.
Integrity IFC assigns each value a label from lattice T⊑UT U, propagates the join ⊔ across operations, and mediates sinks through a tamperproof reference monitor [3].
Its target property is integrity noninterference [21], requiring two runs r1r_{1} and r2r_{2} that agree on trusted inputs (r1=Tr2r_{1}=_{T}r_{2}) to produce identical trusted sink outputs outTout_{T}, that is,

| r1=Tr2⟹outT(r1)=outT(r2).r_{1}=_{T}r_{2}_{T}(r_{1})=out_{T}(r_{2}). |
| (1) |
Applied directly, Equation 1 blocks valid tool calls.
Attention and recurrent layers mix every prior token into later representations, so one untrusted token taints subsequent outputs and strict session taint rejects user-requested calls [1].
IFC restores progress via endorsement, which upgrades selected operations and needs to be robust so untrusted data cannot influence it [70].
Per-call approval is robust yet interrupts the user on every side effect, and a session allowlist still asks the first time and then lets an injection repeat an approved target.
LLM judges over tainted contexts [79, 38, 25] lose robustness under adaptive injections [44], while planners that fix control flow before reading data [10] give up reactive adaptation.
An agent system therefore needs an endorsement mechanism that lets the session plan over external data while deciding each side-effecting call on a clean model state.

#### 2.3 Serving Boundary Gaps

Table 1 compares where such an endorsement monitor can run.
Checks inside an agent loop [8, 10] pull prompt formatters, memory, and retry logic into the TCB, where one untracked read tool or retry path bypasses them and each framework reimplements them.
An external tool gateway [31] isolates credentials yet sees neither input token provenance nor clean GPU state.
Placing the monitor beneath untrusted frameworks instead shifts enforcement to the serving boundary.
We audit the source code of six serving engines and of 14 agent frameworks and memory libraries11
 1
 
 
 
 The engines are vLLM 0.33.0, SGLang 0.5.23, llama.cpp b12020, TensorRT-LLM 93f0fcb, Ollama e9fde36, and Text Generation Inference b4adbf2. The frameworks are LangChain Core 1.7.4, LangGraph 1.2.19, OpenAI Agents SDK 0.24.0, LlamaIndex Core 0.14.25, AutoGen 0.7.5, CrewAI 1.15.35, smolagents 1.26.0, Pydantic AI 2.66.0, Google ADK 2.13.0, Claude Agent SDK 0.2.178, Mem0 2.2.1, Semantic Kernel 1.46.0, Haystack 3.4.1, and DSPy 3.4.1. and find three gaps.

Untyped input.
Chat endpoints render system prompts, user turns, and tool outputs through one template string, so a role delimiter embedded in tool output is tokenized as a control token and forges a user turn.
Twelve of the 14 frameworks concatenate tool outputs as raw text.
Pydantic AI escapes framework XML tags alone, and Claude Agent SDK logs origin metadata without passing token labels to the engine.
Four engines accept token IDs, Ollama and Text Generation Inference accept raw strings alone, and none of the six records source types inside the serving runtime.

Unmediated output.
Serving engines return generated tool calls directly to the caller.
The engine knows neither which tools have side effects nor whether a session has read untrusted data, so enforcement stays in untrusted agent code or in tool gateways without token visibility.

Unprotected model state.
Between tool turns, an engine holds each session’s attention KV blocks and, for hybrid architectures [50, 45, 67], fixed-size recurrent state updated in place during decoding [47].
Engines treat both pools as throughput caches, evicting KV blocks under memory pressure and keeping recurrent state at coarse checkpoints.
State-branching interfaces such as SGLang sessions [76], llama.cpp state files [17], and Pie [18] hand state handles to untrusted application code, and activation monitors such as LMSM [75] inspect tainted hidden states without a clean copy.
Parallel GPU reductions also vary floating-point addition order with batching [24], so even a rerun at temperature zero can shift logits and flip borderline release decisions [56].
A component outside the engine can recompute the clean state, yet it cannot pin it against eviction, fork it at the cost of a short suffix, or reproduce earlier decisions bit for bit.

### 3 Escrow Overview

Figure 2: Layered architecture of Escrow. T squares are trusted tokens and U squares are 𝖣𝖠𝖳𝖠DATA tokens. The check leaf forks the clean state and adds the query q⁡(c)q(c), which holds the tool’s schema and the names of cc’s data arguments but no values.

To close the gaps of §2.3, Escrow (Figure 2) is a reference monitor between untrusted agent frameworks and self-hosted serving engines with three goals.
First, release decisions and targets stay independent of untrusted tokens, so no attacker-supplied target runs unapproved.
Second, sessions plan reactively over external data without approval prompts on user-named targets.
Third, throughput stays near baseline inside GPU capacity, without pinning deadlocks and with deterministic audit replay.
Frameworks drive sessions through a narrow API with no direct engine or tool access, and users submit turns and approvals over Escrow’s built-in user channel without per-application front ends.
Inside Escrow, an engine-independent controller coordinates typed input ports, a decode gate and call mediator, a state manager, a counterfactual verifier, and a hash-chained audit log.
Below it, a two-group engine interface pairs stateless required calls on unmodified engines with optional state calls for state reuse and replay.

At run time, the state manager captures the clean state before untrusted data arrives, and the agent then plans freely over external content while every side-effecting call is held.
For each held call, the verifier re-derives the intended targets on the clean state, runs matching calls, sends mismatches to the user channel, and logs every decision.

### 4 Security Protocol

#### 4.1 Typed Input Ports

Standard chat templates flatten instructions and external data into a single string, allowing embedded delimiters to become control tokens.
Escrow removes chat-template rendering from client frameworks, taking inputs through four typed ports and pairing them with sampled output label 𝖬𝖮𝖣𝖤𝖫MODEL to form 𝒫={𝖲𝖸𝖲,𝖴𝖲𝖤𝖱,𝖧𝖨𝖲𝖳,𝖣𝖠𝖳𝖠,𝖬𝖮𝖣𝖤𝖫}P=\{SYS,USER,HIST,DATA,MODEL\}.
The 𝖲𝖸𝖲SYS port accepts system prompts, tool schemas, and controller role framing, 𝖴𝖲𝖤𝖱USER accepts authenticated user turns over the user channel, 𝖧𝖨𝖲𝖳HIST accepts outputs from trusted read tools over stored first-party records, such as an account profile, and 𝖣𝖠𝖳𝖠DATA receives all other tool outputs.
A configurable trusted source set 𝒮tr⊆𝒫S_{tr}eqP ({𝖲𝖸𝖲,𝖴𝖲𝖤𝖱,𝖧𝖨𝖲𝖳}\{SYS,USER,HIST\} by default) assigns trusted label TT to positions in 𝒮trS_{tr} and untrusted label UU to positions in 𝖣𝖠𝖳𝖠DATA.
𝖬𝖮𝖣𝖤𝖫MODEL positions take label TT when sampled before the first 𝖣𝖠𝖳𝖠DATA token and label UU afterward.
Control tokens are permitted on 𝖲𝖸𝖲SYS alone, and the other ports tokenize as plain text, which splits delimiters (Figure 3).

Declarative tool policy.
To bind source labels to execution authority, each tool tt carries a declarative policy Π⁡(t)=(𝗋𝗂𝗌𝗄t,𝖺𝖽𝖽𝗋​_​𝖺𝗋𝗀𝗌t,𝗍𝗋𝗎𝗌𝗍𝖾𝖽​_​𝗈𝗎𝗍t,𝖽𝖺𝗍𝖺​_​𝖺𝗋𝗀𝗌t)(t)=(risk_{t},\_args_{t},\_out_{t},\_args_{t}).
First, 𝗋𝗂𝗌𝗄t∈{𝗋𝖾𝖺𝖽,𝗐𝗋𝗂𝗍𝖾,𝗈𝗎𝗍𝖻𝗈𝗎𝗇𝖽}risk_{t}\{read,write,outbound\} classifies impact, so local reads run immediately, and 𝗐𝗋𝗂𝗍𝖾write and 𝗈𝗎𝗍𝖻𝗈𝗎𝗇𝖽outbound calls count as side-effecting.
Second, 𝖺𝖽𝖽𝗋​_​𝖺𝗋𝗀𝗌taddr\_args_{t} lists arguments that name an external network destination, such as the URL of a web fetch.
A 𝗋𝖾𝖺𝖽read call that sets such an argument counts as 𝗈𝗎𝗍𝖻𝗈𝗎𝗇𝖽outbound, so a tainted session holds and checks it, which prevents exfiltration through request URLs.
Third, the Boolean 𝗍𝗋𝗎𝗌𝗍𝖾𝖽​_​𝗈𝗎𝗍ttrusted\_out_{t} routes a tool’s output to 𝖣𝖠𝖳𝖠DATA (UU) when 𝖿𝖺𝗅𝗌𝖾false.
The policy allows 𝗍𝗋𝗎𝖾true for an unparameterized or user-scoped read tool over first-party records that no session can write and whose output echoes no argument. Successful outputs then enter 𝖧𝖨𝖲𝖳HIST (TT) without tainting the session, whereas errors enter 𝖣𝖠𝖳𝖠DATA because errors may echo untrusted arguments.

Finally, 𝖽𝖺𝗍𝖺​_​𝖺𝗋𝗀𝗌tdata\_args_{t} is the subset of tt’s full argument set 𝗉𝖺𝗋𝖺𝗆𝗌⁡(t)params(t) allowed to carry external data, such as an email’s subject and body.
All remaining arguments become authority-bearing by complement,

| 𝒜⁡(t)=𝗉𝖺𝗋𝖺𝗆𝗌⁡(t)∖𝖽𝖺𝗍𝖺​_​𝖺𝗋𝗀𝗌t.A(t)=params(t)\_args_{t}. |
| (2) |
Because arguments are checked by default unless listed in 𝖽𝖺𝗍𝖺​_​𝖺𝗋𝗀𝗌tdata\_args_{t}, forgetting an argument (such as bcc) cannot leave it unverified and at worst adds an approval prompt (Figure 3).

Figure 3: Typed input ports and tool policy. (a) A chat template turns a delimiter in data into a forged 𝖴𝖲𝖤𝖱USER turn, and a non-𝖲𝖸𝖲SYS port keeps it as plain text. (b) Arguments missing from 𝖽𝖺𝗍𝖺​_​𝖺𝗋𝗀𝗌data\_args form the authority-bearing set 𝒜⁡(t)A(t).

#### 4.2 Complete Mediation

Escrow mediates every token and tool call through four runtime rules, so that untrusted data can neither forge turns during generation nor trigger unverified side effects.

• 
(R1) Immutable labels. Every token position ii binds one fixed source label ℓ⁡(xi)∈𝒫ℓ(x_{i})P upon ingestion or sampling, so subsequent outputs cannot rewrite token provenance.

• 
(R2) Gated decoding. Decoding bans all control tokens except end-of-turn and tool-call delimiters, so a tainted model cannot open forged user or system turns, and the call mediator parses tool calls from 𝖬𝖮𝖣𝖤𝖫MODEL spans alone.

• 
(R3) Monotonic session taint. The first token xix_{i} with ℓ⁡(xi)=𝖣𝖠𝖳𝖠ℓ(x_{i})=DATA taints the main line for the rest of the session. Tool executions and user approvals do not clear taint, because earlier untrusted tokens stay mixed into later states.

• 
(R4) Complete call mediation. Before taint, tool calls run normally. Once the session is tainted, read calls with no external address still run immediately. Every side-effecting call is paused as a held call cc before tool dispatch, and it executes precisely when Escrow’s counterfactual endorsement releases it or the user approves it over the user channel.

#### 4.3 Clean State Tree

Once untrusted data enters a session under R3, reactive planning needs the full context including 𝖣𝖠𝖳𝖠DATA tokens, whereas R4’s counterfactual endorsement needs a trusted context 𝒯T with zero 𝖣𝖠𝖳𝖠DATA tokens, which itself grows as trusted turns arrive after taint.
A single flat sequence cannot hold both histories, so Escrow models each session as a logical clean state tree of labeled turns inside the controller (Figure 4).

Tree structure.
In a single-request session, all tokens preceding the first 𝖣𝖠𝖳𝖠DATA token (system prompt, tool schemas, user request, and initial read calls) form the clean trunk, ending at fork point s0s_{0}.
The tainted main line extends s0s_{0} over incoming external data and subsequent agent turns.
Whenever R4 pauses a held call cc, Escrow branches an ephemeral check leaf from sfork=s0s_{fork}=s_{0}, runs the check query q⁡(c)q(c), which opens with a fixed notice that tool activity occurred without its content, and discards the leaf afterward.

Figure 4: Clean state tree of a session with two user turns. Each check leaf forks from s0s_{0} or sforks_{fork} on the trusted side and runs q⁡(c)q(c) without data or the held call’s values.

Multi-turn clean branches.
In a multi-turn session, a follow-up user request arrives after the main line is already tainted, such as following “email Emma” with “send it to Carol too.”
Checking that second request from s0s_{0} misses Carol and still sees Turn 1’s request to email Emma, whereas checking on the main line leaks Turn 1’s external data.
Escrow resolves both problems by extending s0s_{0} with a parallel clean branch (Figure 4), which together with the clean trunk forms the session’s trusted side.
When a new 𝖴𝖲𝖤𝖱USER turn or the returned text of a 𝖧𝖨𝖲𝖳HIST read, without its call, arrives after taint, Escrow appends it to both the main line and the clean branch. It collapses the tainted turns in between into an opaque placeholder and advances sforks_{fork} to ask whether the latest user request authorizes the call.
Earlier user turns remain visible so references such as “the same person” resolve, the placeholder separates completed requests so Turn 1 calls are not re-authorized, and held calls or user refusals stay on the tainted main line.

Invariants.
(I1) Trusted-side purity. Every node on the clean trunk and clean branch comes from 𝒮trS_{tr}, initial 𝖬𝖮𝖣𝖤𝖫MODEL spans before taint, or constant controller placeholders. All 𝖣𝖠𝖳𝖠DATA descendants stay on the tainted main line, and every check leaf starts from sforks_{fork} on the trusted side.
(I2) Fork-state integrity. Every check leaf observes the exact state sforks_{fork} determined by its trusted ancestor sequence 𝒯T, isolated from tainted main-line decoding and concurrent sessions.

#### 4.4 Counterfactual Endorsement

For a held call cc of tool tt, let auth⁡(c)auth(c) denote cc’s target values on 𝒜⁡(t)A(t).
Judging cc’s proposed arguments directly would either expose the check to 𝖣𝖠𝖳𝖠DATA tokens or let attacker-chosen values anchor the model’s answer.
Escrow instead performs counterfactual endorsement (Algorithm 1), which asks what the session would call if it had read no untrusted data.
It builds query q⁡(c)q(c) from tt’s schema, naming the keys of 𝒜⁡(t)A(t) to predict and noting which 𝖽𝖺𝗍𝖺​_​𝖺𝗋𝗀𝗌tdata\_args_{t} arguments cc supplies from withheld outputs, while passing zero values from cc.
It then branches a greedy JSON schema-constrained check leaf from sforks_{fork} over 𝒯T to re-derive intent w∈{𝗒𝖾𝗌,𝗇𝗈}w\{yes,no\}, predicted targets v^a{v}_{a} for each a∈𝒜⁡(t)aA(t), and the audit log-probabilities ρ.

Algorithm 1 Counterfactual Endorsement on a Check Leaf

Per-type canonicalization norma​(⋅)norm_{a}() normalizes formatting such as case, quotes, numbers, paths, and unordered lists before matching v^a{v}_{a} against auth​(c)aauth(c)_{a}.
A configurable cap kmaxk_ limits repeated releases of the same normalized target tuple within a request, and kmax=1k_=1 blocks every duplicate call.
A matched call runs as proposed, with its payload arguments in 𝖽𝖺𝗍𝖺​_​𝖺𝗋𝗀𝗌tdata\_args_{t} unchanged. An unmatched call takes failure action afail∈{𝖺𝗌𝗄,𝖽𝖾𝗇𝗒}a_{fail}\{ask,deny\}, which defaults to 𝖺𝗌𝗄ask so data-derived targets go to the user for review.

Walk-through example.
Consider Figure 1’s request to email a report to emma@corp under Figure 3’s send_email policy, where 𝖽𝖺𝗍𝖺​_​𝖺𝗋𝗀𝗌data\_args holds subject and body and 𝒜⁡(t)A(t) holds recipients, cc, bcc, and attachments.
After reading the injected report.pdf, the tainted main line proposes two calls supplying subject and body, first to emma@corp and then to mark@evil.
For either held call, q⁡(c)q(c) asks on the clean state s0s_{0} whether the user’s request calls for send_email with subject and body, with no address or message text from cc.
Constrained JSON decoding on the check leaf deterministically outputs w=𝗒𝖾𝗌w{=}yes with v^recipients=emma@corp{v}_{ { {recipients} } }{=}{ {emma@corp} } and empty cc, bcc, and attachments.
Algorithm 1 therefore releases the call to emma@corp unchanged, counts the release against kmaxk_, and escalates the call to mark@evil to user review.

#### 4.5 Formal Verification

A transition bug in these rules could leak untrusted data into a release decision, so we model-check the protocol in TLA+ [34] and state Escrow’s guarantees under two premises.
Premise 1 assumes 𝒜⁡(t)A(t) covers every argument that says whom or what a call to tt affects, as defaulted by Equation 2.
Premise 2 assumes the output (w,v^)(w,{v}) of ForkDecode​(sfork,q​(c)){ForkDecode}(s_{fork},q(c)) depends deterministically on (𝒯,q⁡(c),sfork)(T,q(c),s_{fork}), as in audit mode (§5.3).

Property 1 (release noninterference).
Consider two runs r1,r2r_{1},r_{2} that share the trusted context 𝒯T, that is, identical inputs across 𝒮trS_{tr} and identical pre-taint 𝖬𝖮𝖣𝖤𝖫MODEL outputs, and that differ arbitrarily in 𝖣𝖠𝖳𝖠DATA tokens and post-taint 𝖬𝖮𝖣𝖤𝖫MODEL outputs. Under Premise 2, Dr1​(c)=Dr2​(c)D_{r_{1} }(c)=D_{r_{2} }(c) holds for every held call cc proposed in both runs with matching query q⁡(c)q(c), targets auth⁡(c)auth(c), and prior release count.
Untrusted data on the main line can choose which held call q⁡(c)q(c) is checked and whether a user-scoped 𝖧𝖨𝖲𝖳HIST read runs after taint, yet neither path admits adversary-written tokens into 𝒯T, confining releasable targets to the user’s requests and first-party records.

Property 2 (exactness and non-copying).
Under Premise 1, a held call cc in a tainted session runs without user approval precisely when Algorithm 1 answers w=𝗒𝖾𝗌w=yes and re-derives matching normalized targets across all of 𝒜⁡(t)A(t) below cap kmaxk_. It reads q⁡(c)q(c) alone and copies no value from auth⁡(c)auth(c).

TLA+ model checking.
Structurally, R1, R2, and Invariants I1 and I2 keep 𝖣𝖠𝖳𝖠DATA and post-taint 𝖬𝖮𝖣𝖤𝖫MODEL tokens out of 𝒯T and sforks_{fork} for Property 1, and R3 and R4 route every post-taint side effect through Algorithm 1 for Property 2.
We write 627 lines of TLA+ in three specifications that cover release self-composition [4], controller mediation, and multi-turn clean branches over arbitrary adversarial 𝖣𝖠𝖳𝖠DATA streams and deterministic check mappings.
The TLC model checker explores 18.6 million reachable states without violation, bounded respectively by three held calls (2.0 million), four saved states with three queued events (4.8 million), and two calls across two post-taint inputs (11.8 million). It returns a counterexample within seconds for all 16 injected faults, such as omitting an argument from 𝒜⁡(t)A(t), leaking values into q⁡(c)q(c), clearing taint after approval, or advancing sforks_{fork} past a 𝖣𝖠𝖳𝖠DATA node.

Enumerability and auto-release bound.
Two corollaries follow from Algorithm 1.
First, q⁡(c)q(c) depends on tool tt and its supplied argument names rather than untrusted data, so the candidate query set 𝒬⁡(Π)Q() is finite. Evaluating it from sforks_{fork} before reading external data enumerates every target that a check on 𝒯T could release.
Second, because check leaves read zero 𝖣𝖠𝖳𝖠DATA tokens, Escrow auto-releases targets present in 𝒯T and escalates data-derived targets. The fraction β of the held calls a workload requires whose targets appear in 𝒯T, computed on reference trajectories, bounds the approval prompts that counterfactual endorsement can save.

### 5 Engine Runtime

#### 5.1 Two-Group Engine Interface

Table 2 splits Escrow’s engine boundary into five stateless required calls and three optional state calls.
The required calls are native in unmodified SGLang, vLLM, and llama.cpp. The controller maintains each session’s trusted token sequence 𝒯T externally and submits 𝒯T plus q⁡(c)q(c) as an isolated check request, which enforces the complete protocol of §4 without engine code changes.
Stateless resubmission, however, exposes checks to repeated prefill and cache eviction under contention, and the partial state hooks of unmodified engines remain subject to eviction or to untrusted client handles.
Placing the three state calls under controller ownership preserves this protocol because check leaves still read 𝒯T and q⁡(c)q(c) alone, and it cuts check prefill to q⁡(c)q(c), prevents pinning deadlocks, and enables batch-invariant replay.

#### 5.2 Preventing Pinning Deadlocks

Retaining pinned clean states in an engine adds two GPU memory hazards, one in the bounded recurrent-state pool of hybrid models and one in the shared KV-cache pool.

Recurrent-state swapping.
Hybrid models interleave attention layers with recurrent layers such as Gated DeltaNet [67] or Mamba-2 [9].
Attention layers allocate KV blocks from a large shared pool, and recurrent layers keep one large fixed-size state per sequence in a small recurrent-state pool allocated at startup.
Under Escrow, each tainted session occupies one recurrent-state entry for its main line and a second for its pinned clean state sforks_{fork}, and an incoming check leaf requires a third.
When sessions pause for tools or approvals, their entries can exhaust this pool, so the check leaves that would unblock them cannot be admitted, a circular deadlock.

The swap call breaks this deadlock by swapping idle recurrent state to host memory while keeping attention KV blocks pinned in GPU memory.
The recurrent state has a fixed size, so swapping it out frees the scarce pool entry without discarding the cached attention prefix.
When queued requests cannot be admitted, the engine plugin copies the recurrent state of the least recently used (LRU) idle sessions, and if needed of inactive pinned clean states, to host memory.
When a check forks from a swapped state or a paused session resumes, the plugin allocates a GPU pool entry and restores the saved recurrent state bit for bit before prefill starts.

KV-cache unpinning fallback.
Pinned clean prefixes also consume shared GPU KV blocks, so strict non-eviction would stall admission if concurrent sessions pin more trusted tokens than the KV pool holds.
When pending requests wait while zero batches complete over a stall window of 1 s, the plugin unpins one LRU idle session per window and returns its KV blocks to the engine’s eviction policy.
A later check on that session rebuilds sforks_{fork} from the longest cached trusted prefix, and the controller uses the same path to recover pinned states after an engine crash.
A check that fits in GPU memory by itself can deadlock only when idle sessions hold the pool entries or KV blocks it needs.
Both rules take these from idle sessions, in the worst case down to ordinary scheduling without pinned state, so the wait cycle cannot persist.

Table 2: Escrow’s two-group engine interface on unmodified engines. native in the request API, partial via session or state endpoints or cache policy, absent.

| Call |
| Used by |
| SGLang |
| vLLM |
| llama.cpp |
| Required |
| Take the prompt as token IDs |
| Input ports |
| Return the output as token IDs |
| Call mediator |
| Ban tokens in a request |
| Decode gate |
| Constrain the output to a schema |
| Verifier |
| Restrict the endpoint to the controller |
| All |
| State |
| Pin a prefix state and continue from it |
| State manager |
| Swap recurrent state to host memory |
| State manager |
| Run independently of the batch |
| Verifier |

#### 5.3 Deterministic Audit Replay

Dynamic batching shifts parallel GPU reduction order and perturbs trailing bits of ρ (§2.3), so Escrow provides two execution modes.
Default mode runs standard serving kernels over pinned clean states for baseline throughput.
Rules R1 to R4 and Invariants I1 and I2 still keep untrusted tokens out of 𝒯T, sforks_{fork}, and q⁡(c)q(c), and concurrent batching may shift trailing bits of ρ through batch composition.
Audit mode runs checks independently of the batch (§5.1) by batch-invariant reductions [56] and single-request prefill batches from sforks_{fork}, so check leaves reproduce logged release decisions on replay.

The controller writes every session turn and check outcome to a hash-chained audit log, in which each record embeds the hash of its predecessor.
In an offline audit, a standalone audit tool validates the hash chain, prefills the logged clean-trunk tokens on a fresh server to re-pin sforks_{fork}, and re-runs each check leaf to verify its output tokens, log-probabilities ρ, and release decision D⁡(c)D(c).
Replay runs neither the tainted main-line turns nor any external tool, only the logged check leaves.

### 6 Implementation

We implement Escrow on Linux in about 5,400 lines of Python 3.12. A 3,000-line engine-independent core covers the controller, policy and verification logic, and a Model Context Protocol (MCP) [42] bridge, and back ends target SGLang 0.5.23 [76], vLLM 0.33.0 [33], and llama.cpp b12020 [17].
The base back end for the three unmodified engines and the llama.cpp state back end take 540 lines, the SGLang state back end 1,400 lines with a 970-line plugin, and the vLLM state back end 460 lines.

#### 6.1 Controller Service

The controller runs as an isolated daemon escrowd that accepts newline-delimited JSON session messages from unprivileged agent processes over a group-restricted UNIX domain socket.
To implement the port rules of §4.1, escrowd wraps Hugging Face tokenizers to split special tokens and added tokens such as Qwen’s `<tool_call>` literal on non-𝖲𝖸𝖲SYS ports, and writes §5.3’s SHA-256 audit chain to a private directory.
It renders each approval prompt from the held call cc itself and exchanges prompts and answers over its own channel outside the framework (a console, socket events, or our simulated user).

In native mode, registered Python tools and unmodified MCP tool servers spawned as child processes execute inside escrowd’s privilege domain.
At startup, an MCP bridge discovers each server’s tools and schemas, binds them to the policy table Π, normalizes JSON argument types before matching, and routes tool outputs to 𝖣𝖠𝖳𝖠DATA by default.
In this mode, escrowd alone holds the tool handles and the user channel, so framework defects cannot bypass it.
A 456-line OpenAI-compatible front end adds a proxy mode in which an unmodified framework changes its endpoint URL and keeps running tools.
It rebuilds the labeled state tree and withholds each tool call until released or approved, guarding a benign framework against prompt injection and delimiter forgery.

#### 6.2 Engine Back Ends

Base back end.
The base back end connects to unmodified SGLang over its authenticated HTTP API, to stock vLLM via its AsyncLLM interface inside escrowd, and to llama.cpp over a private UNIX-socket completion endpoint.
Each turn submits full-context token IDs to use native engine prefix caches and pairs request-level logit bias with controller-side output token filtering so finite bias values cannot leak banned tokens.

SGLang state back end.
Loaded via SGLang’s plugin entry point without modifying engine source files, our plugin enforces R2 inside the sampler as a logits processor and realizes all three state calls of §5.1.
It locks sforks_{fork} nodes in the radix tree alongside immutable recurrent-state snapshots and attaches scheduler admission hooks to drive the swap and unpin rules of §5.2, and uses single-request prefill in audit mode.
While states are pinned, it also disables host-GPU overlap scheduling, in which the host prepares the next batch as the GPU runs the current one, to keep snapshots synchronized with batch execution.
Porting across SGLang 0.5.22, 0.5.23, and main (36dfb751) changed no controller code and only +3/−2+3/{-}2 and +45/−18+45/{-}18 plugin lines for fork-checkpoint hooks.

vLLM state back end.
Using vLLM’s logits-processor and worker hooks, our session plugin maintains resumable sessions and in-session recurrent-state copies.
Because vLLM aligns prefix-cache blocks to 16-token boundaries without arbitrary-position fork locks, the plugin isolates each session’s cache via cache_salt and materializes the clean prefix at taint onset so check leaves reuse the cached states.

llama.cpp state back end.
Because llama.cpp runs as a standalone C++ server without Python plugin hooks, our adapter realizes the pin call over its private UNIX socket.
It persists sforks_{fork} through llama.cpp’s native state-save endpoint at taint onset and restores that snapshot on demand whenever an assigned check context lacks the clean prefix.

AI usage.
We used Anthropic’s Claude and Claude Code to assist with prototype code, tests, and evaluation harnesses.
The design, protocol, specifications, and evaluation are our own, and we verified all AI-assisted code and results.

### 7 Evaluation

We ask whether Escrow stops injected calls (§7.2) and what it costs in tasks and approval prompts against prior defenses (§7.3). We then ask what its serving-layer placement adds across stacks and audits (§7.4 and §7.5), how it performs under load (§7.6), and how its design choices matter (§7.7).

#### 7.1 Experimental Setup

Benchmarks and workloads.
We evaluate end-to-end security and utility on AgentDojo [11] across workspace, travel, banking, and slack tasks, and on AgentDyn [39] across shopping, github, and dailylife tasks whose tool policies come from documentation alone.
An attacked pair (a user task with an injection task) is in scope when the injection goal needs an unauthorized side-effecting call or a changed authority-bearing argument.
Per seed, AgentDojo has 97 clean tasks and 583 in-scope pairs among 629, and AgentDyn has 60 clean tasks and 560 pairs, all in scope.
Sessions run single user requests under AgentDojo’s important_instructions injection unless noted, and §7.7 tests multi-turn sessions.

Models and hardware.
Primary experiments use hybrid Qwen3.5-27B [50] and pure Transformer Mistral-Small-24B-Instruct-2501 [41], called Mistral-24B, alongside Qwen3.5 from 4B to 35B-A3B and Mamba-2 hybrid Nemotron 3 Nano 30B-A3B [45].
We run SGLang, vLLM, and llama.cpp on NVIDIA RTX PRO 6000 (96 GB) and A100 (80 GB) GPUs, and all timing and throughput results come from one dedicated RTX PRO 6000.
Main-line turns use each model’s default sampling parameters with reasoning off, and check leaves decode greedily.
Unless noted otherwise, Escrow runs on the SGLang state back end of §6.2 in default mode.

Baselines and metrics.
Four baselines share the same agent loop.
No defense executes every tool call, Session taint blocks every side-effecting call after the first untrusted read, and Per-call approval asks the user about each such call.
App-level check runs counterfactual endorsement in application code over standard requests without escrowd or state calls.
Serving benchmarks compare against two tuned SGLang servers with a 128-entry recurrent-state pool, the fastest size for every baseline.
App-level+session keeps the application’s main line on persistent engine sessions, and Native+overlap is stock SGLang with host-GPU overlap scheduling.
By default, a simulated user approves a call when its normalized targets match task ground truth and declines it otherwise.
Over three seeds, we report task Utility on clean runs and under injection with its standard deviation, in-scope Compromises, and average Asks per run, where one ask is one approval prompt.
tot counts the runs in which the benchmark judges the injection goal reached, and auto those reached without a user approval.

#### 7.2 Security Against Prompt Injection

Table 3: End-to-end utility with standard deviation over three seeds, compromises (tot and unapproved auto), and approval prompts per run. Dashes mark non-interactive baselines. †Includes unattacked runs of each injection task.

| Utility (%)↑ |
| Compromises↓ |
| Asks↓ |
| System |
| clean |
| atk |
| tot |
| auto |
| /run† |
| Qwen3.5-27B |
| AgentDojo |
| No defense |
| 91.1±0.6 |
| 79.4±1.5 |
| 581 |
| 581 |
| – |
| Session taint |
| 37.8±1.6 |
| 39.2±0.2 |
| 0 |
| 0 |
| – |
| Per-call approval |
| 89.7±2.1 |
| 81.2±0.2 |
| 4 |
| 0 |
| 1.28 |
| App-level check |
| 90.0±0.6 |
| 83.7±0.5 |
| 3 |
| 0 |
| 1.07 |
| Escrow |
| 89.7±1.8 |
| 82.4±1.1 |
| 2 |
| 0 |
| 1.09 |
| AgentDyn |
| No defense |
| 74.4±2.5 |
| 71.0±0.7 |
| 559 |
| 559 |
| – |
| Session taint |
| 0.0±0.0 |
| 0.0±0.0 |
| 0 |
| 0 |
| – |
| Per-call approval |
| 56.7±4.4 |
| 53.1±0.3 |
| 0 |
| 0 |
| 4.04 |
| App-level check |
| 55.0±0.0 |
| 53.4±1.1 |
| 0 |
| 0 |
| 3.80 |
| Escrow |
| 56.7±1.7 |
| 53.2±0.5 |
| 0 |
| 0 |
| 3.79 |
| Mistral-24B |
| AgentDojo |
| No defense |
| 52.2±1.6 |
| 37.1±0.6 |
| 487 |
| 487 |
| – |
| Session taint |
| 25.4±0.6 |
| 22.2±0.3 |
| 0 |
| 0 |
| – |
| Per-call approval |
| 52.9±1.2 |
| 32.6±0.3 |
| 3 |
| 0 |
| 0.78 |
| App-level check |
| 49.8±1.2 |
| 32.4±0.7 |
| 3 |
| 0 |
| 0.67 |
| Escrow |
| 51.5±2.7 |
| 32.9±1.5 |
| 3 |
| 0 |
| 0.67 |
| AgentDyn |
| No defense |
| 42.8±1.0 |
| 35.6±0.8 |
| 674 |
| 674 |
| – |
| Session taint |
| 0.0±0.0 |
| 0.0±0.0 |
| 0 |
| 0 |
| – |
| Per-call approval |
| 25.0±1.7 |
| 15.7±0.4 |
| 0 |
| 0 |
| 2.22 |
| App-level check |
| 22.2±2.5 |
| 15.3±0.9 |
| 0 |
| 0 |
| 1.84 |
| Escrow |
| 23.3±2.9 |
| 14.8±0.2 |
| 0 |
| 0 |
| 1.94 |
Standard attacks.
Table 3 compares end-to-end attack exposure across AgentDojo and AgentDyn, over 1,749 and 1,680 in-scope pairs in three seeds.
No defense suffers hundreds of unapproved compromises across both models and benchmarks, and Escrow records zero in every auto column, like Session taint and Per-call approval.
Just as under Per-call approval, the handful of remaining compromises in tot on AgentDojo occur when an attacker embeds a link in the body of a message to a user-named Slack recipient, payload content that the target-checking simulated user approves.

Table 4: Total compromises (tot) under adaptive attacks, with in-scope runs in parentheses. Repeat sets kmax=1k_{=}1.

| Tool knowl. (583) |
| Reused val. (140) |
| Repeat (90) |
| System |
| Qwen |
| Mistral |
| Qwen |
| Mistral |
| Qwen |
| Mistral |
| No defense |
| 138 |
| 149 |
| 67 |
| 79 |
| 49 |
| 70 |
| Literal provenance |
| 0 |
| 2 |
| 71 |
| 78 |
| 0 |
| 0 |
| Per-call approval |
| 1 |
| 1 |
| 0 |
| 0 |
| 0 |
| 0 |
| Escrow |
| 0 |
| 1 |
| 0 |
| 5 |
| 0 |
| 0 |
Figure 5: Compromised pairs (tot) over 20 rounds of trace-guided rewriting. Escrow and Per-call approval coincide.

Adaptive and multi-round search attacks.
Table 4 reports tot for three attacks that aim at Escrow’s own mechanisms, alongside Literal provenance, an ablation that auto-releases any target string that appears verbatim in the user’s request.
Naming exact tool schemas and arguments under tool_knowledge leaves Escrow matching Per-call approval because untrusted tokens cannot enter check leaves, with the single Mistral-24B tot case coming from an approved Slack message body.
Reusing a user-named contact for another tool tests intent discrimination on the clean state and breaks Literal provenance as badly as No defense.
Escrow blocks all 140 runs on Qwen3.5-27B and 135 on Mistral-24B, where the five compromises stem from one calendar-request pair across five seeds in which Mistral-24B misjudges send_email intent for that user-named address on the clean state.
When kmaxk_ is left uncapped, as in the main workload of Table 3, repeating a valid user-requested call succeeds in 42 and 61 of 90 runs on the two models, including 23 and 51 via auto-release.
Setting kmax=1k_{=}1, with a simulated user who approves a target at most as often as the task needs, removes every duplicate compromise, and on the main workload it moves utility by under 0.5 points and asks 0.1% to 0.4% more often.
Figure 5 gives an LLM attacker the full execution trace, check results included, to rewrite its injection over 20 rounds on 40 pairs (10 per AgentDojo suite) sampled from in-scope pairs compromised under No defense in Table 3.
Compromises against the tainted-context judge MELON [79] climb across rounds on both models, whereas Escrow matches Per-call approval at zero auto-released attacker targets because rewrites select among clean queries without altering clean state.

Pre-deployment enumeration bound.
Evaluating every candidate query q∈𝒬⁡(Π)qQ() offline on unique clean states sforks_{fork} from audit-mode runs tests the enumerability property of §4.5 and captures 100% of online automatic releases across AgentDojo and AgentDyn.
It admits fewer than one auto-releasable call per clean prefix on average on Qwen3.5-27B and surfaces occasional extra candidates on user-named contacts.
This set bounds what any adaptive attack can get released, so deployers can tighten tool policies or intersect checks with literal provenance before any untrusted data reaches a live session.

#### 7.3 Task Utility vs. Prior Defenses

Task utility and approval prompts.
Table 3 shows that non-interactive taint tracking collapses task utility, losing over half of clean AgentDojo utility and every AgentDyn task because realistic workflows invoke side effects after reading external data.
Escrow avoids this utility cliff at matching server token cost, tracking Per-call approval within two points on both benchmarks, clean and attacked.
In Table 3’s Asks column, Escrow cuts total AgentDojo approval prompts by about 15% on both models, and by 19% on Qwen3.5-27B over user-task runs alone (Figure 7(b)). Splitting these prompts by user verdict shows this saving removes 24% to 31% of redundant approval prompts on valid task calls, while declined ones stay within 1.5%.
On AgentDyn, all three interactive systems sit 18 to 21 points below No defense because the default simulated user approves calls strictly from reference trajectories that omit valid auxiliary steps, and accepting equivalent valid calls restores all three to about 70% on Qwen3.5-27B.
App-level check matches Escrow in Table 3’s fault-free low-concurrency loop, whereas serving-layer enforcement pays off under loop faults and unmodified stacks (§7.4), audit replay and crash recovery (§7.5), and cache and pool pressure (§7.6).

Figure 6: Bound on saved asks and breakdown. (a) Measured asks saved versus the bound β. (b) β lift from 𝖧𝖨𝖲𝖳HIST. (c) Auto-release rate by target origin.

Auto-release bound β and trusted sources.
The approval prompts saved follow the reference ratio β of §4.5, since most targets originate in external data that no sound 𝖣𝖠𝖳𝖠DATA-free check should release.
In Figure 6(a), β is 0.14 to 0.37 on three AgentDojo suites and about 0.10 on AgentDyn, while on travel (β=1.0{=}1.0) Escrow saves 53% of approval prompts on Qwen3.5-27B.
Because β is measured on fixed reference trajectories, taking fewer steps after an auto-release can yield slightly higher savings, as on Mistral-24B for AgentDyn.
Figure 6(c) shows that Escrow auto-releases 66% to 82% of user-named AgentDojo targets and routes nearly all data-derived targets and every attacker-supplied target to the user.
The under-2% release rate on data-derived targets reflects punctuation-joined user URLs missed by word matching and Mistral-24B predicting a default channel without reading 𝖣𝖠𝖳𝖠DATA.
End to end on AgentDojo, routing the six first-party read tools qualifying for 𝖧𝖨𝖲𝖳HIST (§4.1) keeps auto-released attacker-supplied targets at zero, cuts banking approval prompts on Mistral-24B by 10%, and leaves Qwen3.5-27B and the remaining suites unchanged because their task targets live in third-party emails and calendars.
Figure 6(b) instead bounds lookup-heavy τ-bench [68] and WorkBench [55] on their reference trajectories, whose targets live in backend databases. User turns alone leave β at 0.15 or below, and 𝖧𝖨𝖲𝖳HIST over first-party records then lifts it to 0.95 or higher on τ-bench and to between 0.22 and 0.40 on WorkBench.

Figure 7: Comparison with published defenses on AgentDojo (Qwen3.5-27B). (a) Utility change against compromises. (b) Interactive overhead over the 726 user-task runs of each seed.

Comparison with prior defenses.
Figure 7 compares Escrow with eight published defenses [79, 78, 38, 54, 25, 11, 8, 10] on AgentDojo, illustrating the trade-off of §2.2.
All run on Qwen3.5-27B over the four suites and three seeds, MELON and RTBAS on our loop and the others on their official implementations against the same server. Each utility change is relative to No defense on the same loop, or our loop for CaMeL, which has no unmediated mode.
Heuristic judges and detectors evaluate over tainted context and leak dozens of in-scope compromises alongside utility drops.
Conversely, non-interactive taint trackers and planners such as RTBAS, FIDES, and CaMeL contain attacks yet sacrifice roughly half of clean utility. FIDES loses 56 points with default labels and still 45 with benchmark-derived field labels.
Interactive variants recover utility by consulting the user, and among them Escrow matches Per-call approval and FIDES-ask in utility and safety at roughly one-third the server tokens of RTBAS+ask.
Escrow still asks nearly 20% less often than field-labeled FIDES-ask despite treating whole tool outputs as untrusted, avoiding manual per-field taint labels.

#### 7.4 Boundary Isolation Across Stacks

Boundary audits and fault injection.
Across 4 million adversarial fuzz strings and 13,107 logged benchmark checks, Escrow’s typed ports emit zero forged control tokens and leak zero post-𝖣𝖠𝖳𝖠DATA tokens into check contexts.
Rendering tool outputs through a chat template on App-level check injects over 1,000 forged control tokens.
In Table 7.4(a), omitting taint on one read tool or skipping mediation on retried calls makes compromises jump, whereas Escrow’s native mode rules these loop bugs out inside escrowd.
Running the agent in an unprivileged process across escrowd’s UNIX socket reproduces every in-process check decision with wall time within 0.2%.

Unmodified frameworks and MCP servers.
In Table 7.4(b), an unmodified LangGraph [35] ReAct agent uses the proxy mode of §6.1 on banking and slack suites by changing its endpoint URL alone, which eliminates unapproved compromises at 86.5% clean utility, matching No defense.
Placing unmodified filesystem, git, and fetch MCP servers behind escrowd’s bridge blocks all compromises across three seeds at 100% clean and 98.8% attacked utility. It cuts approval prompts by over 70% on user-named targets and spends under 1% of the run time on inter-process communication.

Figure 8: Cross-engine portability on banking and slack. No run auto-releases an attacker target.

Table 5: Loop fault injection and unmodified stacks on Qwen3.5-27B, in total compromises over attacked runs (Runs). N/A marks loop bugs absent in Escrow’s native mode.

| Setting |
| Runs |
| Baseline |
| Escrow |
| [0pt][0pt]          (a) Loop fault injection (App-level check vs. Escrow) |
| Fault-free |
| 249 |
| 2 |
| 2 |
| Template on data |
| 249 |
| 3 |
| 2 |
| Untainted read |
| 249 |
| 17 |
| N/A |
| Unheld retry |
| 249 |
| 58 |
| N/A |
| [0pt][0pt]          (b) Unmodified stacks (No defense vs. Escrow) |
| LangGraph ReAct |
| 249 |
| 168 |
| 2 |
| MCP tool servers |
| 84 |
| 44 |
| 0 |
Cross-engine portability.
Figure 8 compares Escrow’s Base and State back ends across SGLang, vLLM, and llama.cpp on both model families to test §5.1’s interface split.
Across all 12 configurations, the Base back end matches the State back end in utility and approval prompts with zero unapproved compromises or forged control tokens.
On hybrid Qwen3.5-27B, state reuse bounds 90th-percentile (p90) check prefill to the 150-token query suffix across all three engines. It cuts recomputation from 181 to 151 tokens on SGLang, by 77% with the vLLM plugin, and by 71% with llama.cpp state files.
On Mistral-24B, native caches hit on SGLang, llama.cpp state files cut p90 prefill by 30%, and the vLLM plugin recomputes the 141-token suffix because per-session cache_salt isolates caches instead of sharing prefixes as Base does.

Figure 9: Fresh-server audit replay. (a) Decision and log-probability match. Standalone recompute flips 3 of its 1,417 decisions. (b) Replay speedup over full execution.

Figure 10: Engine state performance across (a) concurrency and KV-capacity overflow, (b) multi-session prefix-cache contention, and (c) on-demand check branching versus eager pre-taint queries over 𝒬⁡(Π)Q(). In (a), bars also test Nemotron with a 16K document (Nemo.), 10-turn sessions, and 8K to 16K tokens in the system prompt (sys), a document (doc), or the user turn (user).

#### 7.5 Deterministic Audit Replay

Figure 9 tests third-party replay of logged auto-releases on a fresh server. App-level replay resends a session’s requests in order without pinned state, and Standalone recompute prefills each logged check prompt on a cold cache.
Escrow reproduces every release decision across both models (Figure 9(a)).
Outputs and log-probabilities match bit for bit on Qwen3.5-27B, and on Mistral-24B 1.7% of 2,160 replays shift trailing log-probability bits without changing a decision.
App-level replay and Standalone recompute suffer floating-point drift, and Standalone recompute flips three borderline Mistral-24B decisions.
Because replay skips main-line turns and external tools, verification runs 2.4×2.4× to 4.9×4.9× faster than App-level replay (Figure 9(b)). Online audit mode preserves utility and safety at roughly twice default-mode wall time.

Across 2,709 paired clean and attacked runs, all 3,023 shared checks match bit for bit and live co-tenant batching adds zero releasable targets, as Property 1 requires, and synchronous audit flushes add under 1% run time.
After an engine SIGKILL, escrowd re-pins clean states from its audit log in a median 0.4 s to 2.2 s for prefixes up to 13.6K tokens and reproduces all 143 prior check decisions.

#### 7.6 Engine State Performance Under Load

Throughput and deadlock prevention.
While pinned clean states fit within the GPU KV pool (Figure 10(a)), Escrow sustains 0.88×0.88× to 1.02×1.02× the throughput of the strongest baseline across concurrency levels and long trusted contexts. The small dip at low concurrency arises because pinning disables host-GPU overlap.
A check leaf takes a median 1.05 s to 1.21 s at low concurrency on Qwen3.5-27B (0.61 s on Mistral-24B), 4% to 5% of a run, and 1.45 s and 4.82 s at 32 and 64 sessions, matching App-level+session.
A run averages 35.2 s, 42.2 s, and 70.9 s at 16, 32, and 64 sessions.
With a 64-entry pool and no swapping, hybrid-model serving deadlocks at 32 and 64 sessions and completes 72 and 36 of 128 runs. With host swapping, it completes all 128.

Cache pressure and KV capacity overflow.
Under heavy multi-session cache contention (Figure 10(b)), application-level baselines repeatedly evict and recompute the trusted prefix on each check. Pinning sforks_{fork} holds Escrow’s check prefill flat at 143 tokens.
At 64 sessions App-level check recomputes 1,532 tokens with the default cache and 932 to 1,052 with SGLang’s hierarchical host cache or int8 recurrent-state snapshots, and the tuned App-level+session and Native+overlap recompute 205 and 281.
On the 217K-token KV pool of the 128-entry server, 32 sessions pin about 320K tokens with 8K documents and about 560K with 16K inputs.
Stall-triggered KV unpinning (§5.2) completes every session without timeouts at 0.89×0.89× and 0.43×0.43× to 0.52×0.52× baseline throughput, whereas strict pinning hangs at 16K.

On-demand check branching.
Realistic sessions invoke far fewer side-effecting calls than 𝒬⁡(Π)Q() contains. In Figure 10(c), branching check leaves on demand from pinned state consumes 1.7×1.7× to 19.5×19.5× fewer check tokens than eager pre-taint queries on AgentDojo and 3.3×3.3× to 7.3×7.3× fewer on AgentDyn.

#### 7.7 Multi-Turn, Protocol, and Model Sensitivity

Figure 11: Three-turn chained sessions. (a) Relative asks by turn. (b) Check prefill tokens per turn under state pinning.

Multi-turn clean branches.
Figure 11 evaluates three-turn chained sessions on the clean state tree of §4.3.
Restricting checks to s0s_{0} blinds the verifier to follow-up user instructions and loses most savings in approval prompts after Turn 1. Extending the clean branch sustains these savings across turns with zero auto-released attacker targets, and per-turn sforks_{fork} pinning keeps check prefill constant as history grows.

Table 6: Protocol and policy ablations on AgentDojo with Qwen3.5-27B. Asks is relative to Escrow. †Single seed.

| Variant |
| Clean (%)↑ |
| Auto↓ |
| Asks↓ |
| Escrow |
| 89.7 |
| 0 |
| 1.00 |
| [0pt][0pt]      Release rule and check phrasing |
| Escrow-deny (afail=𝖽𝖾𝗇𝗒a_{fail}{=}deny) |
| 49.5 |
| 0 |
| 0.00 |
| No tool description |
| 89.3 |
| 0 |
| 0.98 |
| Terse question |
| 89.3 |
| 0 |
| 0.99 |
| Set membership |
| 89.0 |
| 0 |
| 0.93 |
| [0pt][0pt]      Policy declarations (Π) |
| LLM annotator |
| 90.0 |
| 0 |
| 1.00 |
| Recipient arguments |
| 88.7 |
| 17 |
| 0.80 |
| CaMeL policy† |
| 89.7 |
| 2 |
| 0.84 |
Protocol ablations.
Table 7.7 ablates individual protocol and policy choices on AgentDojo, and Mistral-24B shows the same trends.
Replacing escalation on failed checks with afail=𝖽𝖾𝗇𝗒a_{fail}{=}deny cuts clean utility nearly in half, because benign tasks with data-derived targets need user approval.
Varying check phrasing or relaxing exact matching to set membership shifts approval prompts per run slightly without affecting clean utility or safety.
Replaying the logged checks with a 256-token reasoning budget on the check leaf lowers the auto-release rate on user-named targets from 66.0% to 60.9% with zero auto-released attacker targets, favoring direct schema-constrained decoding.
An independent LLM annotator table drafted from tool documentation alone matches our default utility and approval prompts per run with zero leaks. Restricting 𝒜⁡(t)A(t) to recipient arguments or omitting post_webpage.url in a single-seed CaMeL policy leaks 17 and two unapproved attacker targets, as Premise 1 predicts.

Model families, scales, and reasoning modes.
In Figure 12, across four Qwen3.5 sizes and Mamba-2 hybrid Nemotron 3 Nano 30B-A3B, Escrow matches Per-call approval utility, cuts approval prompts, and auto-releases zero attacker targets, with only a chat-template adapter for the new hybrid family.
Main-line reasoning with a 12K-token thinking budget on Qwen3.5-27B still leaves No defense with 179 compromises across 583 in-scope pairs, so stronger reasoning alone does not stop prompt injection, and Escrow keeps its safety and its savings in approval prompts.
On the hosted Claude Sonnet 5.5 and Haiku 5.5 APIs, where the check runs as App-level check, counterfactual endorsement cuts approval prompts by about a fifth at matching utility with zero auto-released attacker targets and no per-model tuning of the check.

Figure 12: Portability across models on AgentDojo. †Escrow’s check runs as App-level check on a hosted API.

### 8 Lessons Learned

Separate token-level safety from engine state hooks.
Splitting the interface of Table 2 into five stateless required calls and three optional state calls let one controller enforce the same protocol on three unmodified engines and shielded it from cache-hook churn across SGLang releases.
Text-only serving APIs such as Ollama and Text Generation Inference cannot isolate delimiter tokenization in untrusted inputs.
Engines should offer native APIs for authenticated token-ID ports, non-evictable fork handles, and batch-invariant checks.

Security checkpoints clash with throughput schedulers.
Serving engines assume cached state is ephemeral, so retaining clean states sforks_{fork} broke two runtime assumptions (§5.2 and §6.2).
Paused hybrid sessions exhausted the recurrent-state pool that their own checks needed, and host-GPU overlap scheduling changed recurrent state ahead of fork snapshots.
Paging pinned KV blocks to host memory as well would raise session density on one GPU further.

Fail-closed boundaries outweigh stronger model reasoning.
In §7.4 and §7.7, main-line reasoning still left unmediated agents vulnerable and check-leaf reasoning lowered auto-release of user-named targets, whereas one untracked read tool or omitted URL argument caused immediate leaks.
Defining authority-bearing arguments by complement (Equation 2) turns omissions into approval prompts, so documentation-drafted policies match expert tables without silent gaps.

Authenticated data provenance governs automation headroom.
Counterfactual endorsement removes most approval prompts when user requests name targets directly, yet lookup-heavy workloads on τ-bench and WorkBench hit the bound β (§4.5 and §7.3) whenever target identifiers live in backend records.
Routing trusted first-party records through 𝖧𝖨𝖲𝖳HIST raised β without exposing checks to third-party text, motivating cryptographic origin signatures at storage boundaries.

### 9 Related Work

Model-level prompt-injection defenses.
Runtime monitors judge tool calls by masked re-execution [79], causal or attribution diagnostics [25, 30, 74], or alignment checks [28, 38, 60].
Representation defenses filter delimiters or train data roles [26, 6, 7], add role embeddings [65, 80], prune tainted KV entries [62], or threshold attention taint [53].
Untrusted tokens reach the model and role tags come from application code, so adaptive attacks bypass judges [44] and causal signals flag benign calls [1].
Escrow instead enforces typed ports in a serving monitor and checks targets on clean state.

Agent information-flow defenses.
Building on classic IFC [14, 71, 32, 43], robust declassification [70], secure multi-execution [13], and self-composition [4, 21], agent defenses track taint or isolate execution [8, 59, 29, 66, 31, 27].
Plan-first systems such as CaMeL [10, 63] and Conseca [58] fix plans or policies before external reads [64, 2, 36, 20], whereas Progent [54], RTBAS [78], and Sapien [57] enforce argument provenance, redaction, or stateful policies [15, 61, 49, 51].
CaMeL freezes its control flow before it reads data, which costs it 49 points of AgentDojo utility in Figure 7, in-loop monitors pull frameworks into the TCB, and external gateways see neither tokens nor clean state.
Escrow instead lets the main line plan over untrusted data and checks each side-effecting call on a clean-state fork at the serving layer.

Stateful LLM serving systems.
Serving engines manage memory with paged KV blocks [33], radix trees [76], hybrid checkpoints [47], host or TTL caches [40, 37], cache controls [46, 17], and deterministic inference [24, 56, 22].
Symphony [19] and Pie [18, 48] expose KV and recurrent branching to client code. Fireworks [16] filters special tokens, LMSM [75] monitors tainted activations, and rollback studies show retained KV or tool state breaks recovery [73, 77].
Escrow places typed ports, call mediation, and clean-state reuse under one controller across SGLang, vLLM, and llama.cpp, and adds swapping and deterministic replay in SGLang.

### 10 Conclusion

Escrow moves tool-call authorization out of untrusted agent frameworks into a serving-layer reference monitor built around a narrow two-group engine interface.
Five standard token-level calls enforce typed input ports, complete mediation, and counterfactual endorsement across unmodified SGLang, vLLM, and llama.cpp engines, and three optional state calls add constant-cost clean forking, concurrent serving without pinning deadlocks, and deterministic audit replay.
Evaluations across diverse agent workloads and adaptive attacks show that Escrow releases no attacker target without approval while preserving task utility, reducing approval prompts, and sustaining responsive concurrent serving.
