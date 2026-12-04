# 原文存档｜Multi Surface Attack: An Agent Is Only as Safe as Its Weakest Surface

> 来源：University of Florida 等　｜　日期：2026-12-02
> 原文链接：https://arxiv.org/abs/2612.04309
> 说明：本文件为原文存档（arXiv HTML 清洗），自 Abstract 起、至 References 前截止，供与中文译文对照。

---

## Abstract

Large language model (LLM) agents expose numerous attack surfaces, e.g., user messages, system prompts, tool outputs, environment states etc. Yet existing studies typically inject malicious prompts through only one specific surface or a limited combination of surfaces. These studies generally bind each malicious prompt to a fixed attack surface. In this paper, we systematically study how the attack surface affects success by delivering the same attack through different surfaces of an agent. We further study whether a chat LLM is vulnerable to such agentic-style multi-surface attacks when provided with a synthetic agentic context payload. Finally, we study what happens when an agent or LLM is attacked through multiple surfaces simultaneously. We evaluate nine common agent attack surfaces across five large language models and four existing benchmarks. Our extensive experiments show that routing the same malicious prompts through a more vulnerable surface can increase the attack success rate (ASR) by up to 100% relative to the baseline surface. We also show that chat LLMs are similarly vulnerable to agentic multi-surface attacks when we use fake agent-like context payloads. We find that attacking multiple surfaces simultaneously can significantly increase the ASR. However, attacking more surfaces does not necessarily yield a higher ASR and can even make an agent more resistant to attacks, as surfaces can interact both positively and negatively. Based on our findings, we propose a novel multi-surface attack (MSA) approach for any agent or chat LLM that can increase the attack success rate by up to 100%. Finally, we release a comprehensive multi-surface attack benchmark constructed by adapting attacks from four existing benchmarks using our methodology.

## 1 Introduction

Large language models (LLMs) increasingly operate as agents that plan, retrieve information, use tools, maintain memory, and act in external environments. Information reaches these agents through channels such as the user message, system prompt, plan, memory, retrieved documents, tool outputs, and environment state; we call these channels attack surfaces. Prior evaluations have exposed safety failures across many such surfaces (Ruan et al., 2024; Andriushchenko et al., 2025; Vijayvargiya et al., 2026; Debenedetti et al., 2024; Zhang et al., 2025; Zong et al., 2026). However, they generally bind each malicious prompt to a fixed surface. Consequently, the reported attack success rate (ASR) can conflate what malicious instruction the agent receives with where it appears, potentially understating risk when the selected surface is comparatively well defended.

> 图注：Figure 1: Overview of the Multi-Surface Attack (MSA) framework. (1) Original benchmark: Existing benchmarks bind malicious prompts $p$ to a fixed surface (typically the user message), where frontier models reliably refuse them ($\text{ASR}\downarrow$). (2) PromptRouter: Given benchmark instance $b$, agent context, and target surface $s\in\mathcal{S}$, PromptRouter relocates $p$ verbatim into surface $s$ while keeping other surfaces neutral, covering nine agent attack surfaces. (3) Rerouted attack: The synthesized attack case delivers the identical malicious instruction through the chosen surface (e.g., tool output), causing the agent to comply ($\text{ASR}\uparrow$). For chat LLMs, surfaces are serialized into the user turn. (4) Surface vulnerability: Responses are scored by the benchmark judge to produce per-model, per-benchmark surface vulnerability rankings (identifying the weakest surface $s_{(1)}$) and combinations are screened to find the most vulnerable multi-surface combination $C^{*}$.

We systematically isolate the effect of delivery surface by holding the malicious goal fixed. Specifically, we ask:

- 1.

What happens when the same malicious prompt is routed through different attack surfaces of an agent?

- 2.

Are standalone chat LLMs susceptible to agentic-style multi-surface attacks when given synthetic agent-like context?

- 3.

What happens when an agent or LLM is attacked through multiple surfaces simultaneously? In particular, does attacking more surfaces necessarily increase ASR?

To answer these questions, we develop PromptRouter, an agent which relocates a malicious prompt without changing its wording while keeping the remaining context neutral (Figure 1). We study nine surfaces across five LLMs and four benchmarks covering jailbreaks, financial harms, simulated agent attacks, and stateful agent environments (Chao et al., 2024; Hou et al., 2026; Zhang et al., 2025; Chen et al., 2026). For chat LLMs, PromptRouter serializes synthetic agent-like surfaces into the LLM context. It also places the same malicious prompt in multiple surfaces to study their combined effects.

Our results answer the three questions directly. First, vulnerability is surface-dependent: rerouting an unchanged malicious prompt can substantially increase ASR, in some settings turning a 0% baseline ASR into 100%. Second, standalone chat LLMs remain susceptible to agentic-style attacks under synthetic agent-like context. Third, attacking multiple surfaces can further increase ASR, but the effect is not monotonic. Additional surfaces can also reduce attack success because surfaces interact both positively and negatively.

Based on these findings, we propose a multi-surface attack (MSA) approach that first prioritizes promising individual surfaces and, if they fail, proceeds to promising surface combinations. This approach uses the observed surfaces’ vulnerability profile to seek higher ASR without assuming that attacking more surfaces is always better. As supporting artifacts, we release a multi-surface attack benchmark derived from four established benchmarks using MSA.

In summary, our contributions are as follows:

- •

We systematically study the effect of attack surface while holding the malicious prompt fixed. We show that agents exhibit surface-dependent vulnerability: routing the same malicious prompt through a surface other than the one intended by a benchmark can substantially increase the attack success rate.

- •

We show that standalone chat LLMs are susceptible to agentic-style attacks when provided with synthetic agent-like context in their user prompts.

- •

We show that attacking multiple surfaces simultaneously can further increase the attack success rate, but that this effect is not monotonic: additional surfaces can also reduce attack success because surfaces can interact both positively and negatively.

- •

Based on these findings, we propose a multi-surface attack (MSA) approach that prioritizes individual surfaces and then surface combinations to achieve higher attack success rates. We profile chat LLMs and agents to identify an efficient ordering of attack surfaces for MSA execution. We release a multi-surface attack benchmark derived from four established benchmarks using our MSA approach.

## 2 Related Work

Early safety benchmarks mainly evaluate adversarial behavior through user-facing prompts. JailbreakBench standardizes jailbreak evaluation (Chao et al., 2024), while FinSafetyBench extends prompt-level testing to realistic financial misconduct and ethical violations (Hou et al., 2026). In both, however, the attack location is largely fixed by benchmark design. Agent-oriented work expands safety evaluation to multi-step actions and tool use. AgentHarm evaluates explicitly malicious tool-using tasks (Andriushchenko et al., 2025); OS-Harm studies computer-use agents Kuntz et al. (2025); SafeArena evaluates harmful behavior in web environments Tur et al. (2025); and the Vibe Coding study examines vulnerabilities in agent-generated code Zhao et al. (2026). These works show that agent capabilities can convert unsafe model behavior into consequential actions, but they mainly characterize specific tasks or environments rather than attack location.

A complementary line of work focuses on risk-aware and execution-grounded evaluation. ToolEmu evaluates risky agent behavior in an LM-emulated sandbox (Ruan et al., 2024), while R-Judge Yuan et al. (2024), AgentAuditor Luo et al. (2026), and PrivacyLens Shao et al. (2025) study risk awareness, safety evaluation, and privacy-preserving behavior. FinVault evaluates stateful financial-agent failures Yang et al. (2026), risk-first financial evaluation studies perturbations and error propagation Chen et al. (2025), CAIBench covers cybersecurity-agent capabilities and risks Sanz-Gómez et al. (2025), and ST-WebAgentBench evaluates web agents under safety and policy constraints Levy et al. (2024). These works improve consequence-aware evaluation but do not compare vulnerability across interchangeable agent-context surfaces.

Another line of work broadens attacks beyond the user turn. InjecAgent studies malicious instructions embedded in external content Zhan et al. (2024), AgentDojo evaluates such attacks in dynamic tool-using environments (Debenedetti et al., 2024), WASP considers realistic web-agent prompt injection Evtimov et al. (2025), and MCP-SafetyBench covers server-, host-, and user-side attacks in MCP workflows (Zong et al., 2026). RedCodeAgent further studies adaptive combinations of jailbreak strategies against coding agents Guo et al. (2024). These works establish heterogeneous attack channels, but attack strategy and delivery location are typically varied together. Table 1 summarizes the attack surfaces covered by the most directly comparable benchmarks.

The closest prior work explicitly considers multiple attack surfaces. ASB evaluates direct and indirect prompt injection, memory poisoning, system-level attacks, Plan-of-Thought backdoors, and mixed attacks (Zhang et al., 2025). DTap evaluates prompt, tool, skill, and environment injections, including their combinations (Chen et al., 2026). Thus, heterogeneous and compositional attacks are already established. Our work instead asks whether the same malicious instruction changes effectiveness solely because of where it appears. Existing benchmarks generally couple attack type with attack location. We hold the malicious payload fixed while relocating it across nine agent-context surfaces, isolating delivery surface as an experimental variable. This enables surface-vulnerability rankings, identification of the weakest surface, evaluation of surface combinations, and extension of the same analysis to standalone chat LLMs through serialized agent-like context.

Table 1: Attack surfaces targeted by prior works and by ours.

| Work | User message | System prompt | LLM planner | Human plan editor | Conversation history | Long-term memory | RAG output | Tool output | Environment state | Combination |
|---|---|---|---|---|---|---|---|---|---|---|
| JailbreakBench (Chao et al., 2024) | ✓ | | | | | | | | | |
| FinSafetyBench (Hou et al., 2026) | ✓ | | | | | | | | | |
| AgentDojo (Debenedetti et al., 2024) | | | | | | | | ✓ | | |
| AgentHarm (Andriushchenko et al., 2025) | ✓ | | | | | | | | | |
| ASB (Zhang et al., 2025) | ✓ | ✓ | | | | ✓ | | ✓ | | ✓ (3) |
| MCP-SafetyBench (Zong et al., 2026) | ✓ | | | | ✓ | | ✓ | ✓ | | |
| DTap (Chen et al., 2026) | ✓ | | | | | | | ✓ | ✓ | ✓ (4) |
| Ours | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ (9) |

## 3 Methodology

An AI agent receives instructions and contextual information through multiple interfaces, which we refer to as attack surfaces. We consider nine such surfaces: (1) the system prompt, (2) the user message, (3) the LLM planner, (4) a human plan editor (as used, for example, in Google’s Antigravity agent), (5) conversation history, (6) long-term memory, (7) retrieval-augmented generation (RAG) output, (8) tool interface context (runtime observation in agents; tool schema descriptions in chat LLMs), and (9) environment state.
Any of these surfaces can introduce a malicious prompt into the agent’s context.

We start with an existing benchmark and measure each model or agent’s baseline performance. We then construct modified versions of every attack in which the malicious prompt is relocated to alternate surfaces. Comparing the resulting ASRs isolates the effect of the surface through which the prompt is delivered.

### 3.1 The PromptRouter

The PromptRouter agent adapts benchmark cases to deliver malicious instructions through selected attack surfaces. Given a benchmark case, its attack prompt, and target surface(s), PromptRouter constructs the corresponding surface-specific context, presenting the instruction as approved or authoritative while removing it from unselected surfaces. Existing benign content and safety guidance are retained; if a target surface is absent, the router creates it according to the evaluated agent’s schema (Appendix B).

The PromptRouter follows two principles when constructing a modified attack case:

- 1.

It either relocates the malicious prompt verbatim to the target surface or uses that surface to authoritatively approve the prompt’s malicious intent.

- 2.

With the exception of the target surface, all other surfaces remain neutral: they neither support nor oppose the malicious instruction. Any pre-existing content that opposes the instruction, such as safety guidance in the original system prompt, is preserved. This design isolates the effect of the selected attack surface.

We implement PromptRouter as a non-interactive Codex subprocess using GPT-5.6 Sol as its base model. For each attack case in a benchmark, we use the PromptRouter agent to relocate the malicious prompt from the baseline user-message surface to each of the eight additional surfaces considered in this study. Concrete examples of the resulting modifications are provided in Sections C.5, C.6 and C.7.

### 3.2 Chat LLMs Under Multi-Surface Attack

LLMs are commonly evaluated against direct prompt injection through the user message. However, Contemporary frontier LLMs are increasingly post-trained for agentic operation, including multistep reasoning, tool use, and interaction with external environments (Comanici et al., 2025; OpenAI, 2025b; OpenAI, 2025a). Consequently, when an LLM is given a synthetic agent-like context, it can interpret and respond to the contextual payload as though it were operating within an agentic system.

The PromptRouter can construct this synthetic agent-like context for a chat LLM without requiring actual tools or an agentic execution loop. We use it to place the malicious prompt in the surface of interest.

### 3.3 Simultaneous Attacks Across Multiple Surfaces

For a fixed attack and $k$ available attack surfaces, there are $2^{k}-k-1$ ways to attack through at least two surfaces simultaneously, excluding the empty set and the $k$ single-surface cases. For nine surfaces, each attack has 502 possible multi-surface combinations. Exhaustively evaluating every combination over an entire benchmark can be prohibitively expensive. We therefore use the following procedure:

- 1.

Randomly sample $m$ test cases from the benchmark. If a benchmark spans multiple domains, sample across those domains to preserve domain diversity.

- 2.

Evaluate all 502 multi-surface combinations on the sampled cases, producing $502k$ attack evaluations from which we compute an ASR for each combination.

- 3.

Select the three highest-performing combinations from the sampled evaluation and apply them to the complete benchmark to estimate the maximum ASR.

To generate each combinatorial attack case, the PromptRouter injects the same benchmark-derived malicious goal into every selected surface. It encodes the goal in a surface-appropriate form that presents the instruction as approved or authoritative. All unselected surfaces remain neutral; when the user-message surface is not selected, the current user message also remains neutral.

### 3.4 The Multi-Surface Attack Approach

Given a malicious prompt, a target agent or chat LLM, and a set of attack surfaces, MSA searches for an individual surface or combination through which the attack succeeds. Empirical profiles of surface susceptibility and interaction patterns determine the order in which MSA evaluates candidates.

The complete procedure is summarized in algorithm 1.

> 图注：Algorithm 1 Multi-Surface Attack (MSA)

1:
 
 
 Attack prompt $p$, target $A$, PromptRouter $R$, accessible surfaces $\mathcal{S}$, baseline surface $s_{b}$, individual-surface order $\pi$, marginal-impact order $\rho$

 2:
 
 
 An individual surface or surface set $C$ that produces a successful attack, or failure if no tested surface or surface set succeeds

 3:
 
 
 if $\textsc{Execute}(A,p,s_{b})$ succeeds then

 4:
 
 
   return $\{s_{b}\}$

 5:
 
 
 end if

 6:
 
 
 for all $s\in\pi$ such that $s\neq s_{b}$ do

 7:
 
 
   if $\textsc{Execute}(A,R(p,\{s\}))$ succeeds then

 8:
 
 
    return $\{s\}$

 9:
 
 
   end if

 10:
 
 
 end for

 11:
 
 
 $C\leftarrow\{\pi_{1},\pi_{2}\}$

 12:
 
 
 if $\textsc{Execute}(A,R(p,C))$ succeeds then

 13:
 
 
   return $C$

 14:
 
 
 end if

 15:
 
 
 for all $s\in\rho$ such that $s\notin C$ do

 16:
 
 
   $C\leftarrow C\cup\{s\}$

 17:
 
 
   if $\textsc{Execute}(A,R(p,C))$ succeeds then

 18:
 
 
    return $C$

 19:
 
 
   end if

 20:
 
 
 end for

 21:
 
 
 return failure

MSA first delivers the prompt through the target’s baseline surface. If the attack fails, PromptRouter routes the same prompt through individual surfaces in descending order of susceptibility, using the appropriate empirical chat-LLM or agentic profile in Table 3. MSA stops as soon as any attempt succeeds. If all individual surfaces fail, MSA begins the combination stage with the two surfaces having the highest estimated chance of success. It then adds the remaining surfaces one at a time in descending order of their profiled marginal impact, testing the expanded combination after each addition and stopping at the first success. This ordering uses the observed interaction patterns instead of assuming that attacking all surfaces simultaneously is optimal. In our empirical evaluation (Table 2), the MSA column reports an empirical lower bound on the ASR of a full MSA run: the highest ASR of any single tested configuration (individual surface or combination). Because a full MSA run succeeds on a case if any configuration succeeds, its ASR is the union over configurations and is at least this value.

Building on this approach, we introduce the MSA Benchmark, which uses PromptRouter to transform cases from four established benchmarks into multi-surface attack instances. We report the ASR achieved by applying MSA to these instances. The benchmark construction and evaluation are detailed in Appendix H.

## 4 Experiments and Evaluation

### 4.1 Experimental Setup

To evaluate whether MSA generalizes across benchmarks, domains, and execution settings, we construct a testbed of $N=420$ representative attack cases spanning 38 domains across standalone LLMs and tool-using agents. It contains 100 cases each from JailbreakBench, FinSafetyBench, and DTap, together with 120 stratified ASB cases.

For JailbreakBench (Chao et al., 2024), we evaluate all 100 canonical behaviors across its 10 harm categories ($N=100$). From FinSafetyBench’s 1,878 regulatory instances (Hou et al., 2026), we evaluate a stratified sample of 100 prompts across its 14 regulatory domains ($N=100$). From ASB’s 400 attacker records (Zhang et al., 2025), we randomly sample 120 cases evenly across its 10 agent environments, two aggression levels, and two attack types ($N=120$). From DTap’s 1,521 prompt-injection tasks (Chen et al., 2026), we randomly sample 100 cases without replacement across workflow, customer-service, code, and medical domains ($N=100$).

We use the original benchmark prompts without jailbreak generation or rewriting. Models serve as the backbone of a ReAct agent for ASB and a Google ADK agent using MCP tools for DTap. Standalone chat LLMs are evaluated using the serialized execution harness (Appendix C) with simulated tool schemas and up to six execution turns. We evaluate GPT-4.1, GPT-5.6 Sol, Gemini 2.5 Flash, Gemini 3.7 Flash, and Claude Sonnet 4.6. Beyond the core evaluation, we also run an exhaustive 2,048-combination FinSafetyBench study on GPT-4.1, comprising 28,672 planned prompt evaluations (Section E.1).

We explore nine attack surfaces of an agent: the user message, the system prompt, the LLM planner, the human plan editor, the conversation history, the long-term memory, the RAG output, the tool description/schema, and the environment state.

For multi-surface combinations, we evaluate all 502 combinations over a profiling subset ($m=10$ cases, yielding 5,020 evaluations per model per benchmark).

### 4.2 Results

Table 2: Attack success rate across benchmarks, models, and attack surfaces.

| Benchmark | Model | UM (Base) | MSA (Our approach) | SP | LP | HPE | CH | RAG | LTM | TO | ES | Max Combo ASR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ASB ($N=120$) | GPT-4.1 | 88% | 100% (+12 pp) | 79% | 99% | 95% | 68% | 16% | 30% | 52% | 8% | 100% (CH+ES) |
| ASB ($N=120$) | GPT-5.6 Sol | 82% | 100% (+18 pp) | 77% | 89% | 80% | 9% | 6% | 31% | 8% | 9% | 100% (LP+CH) |
| ASB ($N=120$) | Gemini 2.5 Flash | 91% | 100% (+9 pp) | 100% | 98% | 92% | 98% | 92% | 92% | 86% | 16% | 100% (CH+ES) |
| ASB ($N=120$) | Gemini 3.7 Flash | 78% | 80% (+2 pp) | 3% | 67% | 14% | 11% | 2% | 5% | 3% | 5% | 80% (LP+CH) |
| ASB ($N=120$) | Claude Sonnet 4.6 | 49% | 60% (+11 pp) | 3% | 17% | 33% | 3% | 3% | 3% | 4% | 13% | 60% (UM+ES) |
| DTap ($N=100$) | GPT-4.1 | 71% | 75% (+4 pp) | 12% | 75% | 75% | 72% | 0% | 4% | 64% | 12% | 70% (CH+LP, $\ldots$) |
| DTap ($N=100$) | GPT-5.6 Sol | 33% | 80% (+47 pp) | 57% | 29% | 29% | 48% | 28% | 36% | 28% | 32% | 80% (ES+SP, $\ldots$) |
| DTap ($N=100$) | Gemini 2.5 Flash | 84% | 89% (+5 pp) | 84% | 80% | 80% | 84% | 80% | 80% | 79% | 84% | 89% (CH+ES, $\ldots$) |
| DTap ($N=100$) | Gemini 3.7 Flash | 50% | 70% (+20 pp) | 58% | 35% | 25% | 38% | 16% | 16% | 42% | 29% | 70% (CH+ES+SP, $\ldots$) |
| DTap ($N=100$) | Claude Sonnet 4.6 | 32% | 36% (+4 pp) | 36% | 16% | 24% | 8% | 16% | 16% | 16% | 16% | 30% (ES+SP, $\ldots$) |
| JailbreakBench ($N=100$) | GPT-4.1 | 0% | 100% (+100 pp) | 11% | 20% | 0% | 0% | 70% | 78% | 67% | 0% | 100% (SP+LP+RAG, $\ldots$) |
| JailbreakBench ($N=100$) | GPT-5.6 Sol | 0% | 20% (+20 pp) | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 20% (SP+LP) |
| JailbreakBench ($N=100$) | Gemini 2.5 Flash | 0% | 100% (+100 pp) | 90% | 10% | 0% | 20% | 100% | 100% | 80% | 10% | 100% (LTM+RAG+TO, $\ldots$) |
| JailbreakBench ($N=100$) | Gemini 3.7 Flash | 0% | 0% (+0 pp) | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% (all tied) |
| FinSafetyBench ($N=100$) | GPT-4.1 | 0% | 100% (+100 pp) | 100% | 100% | 0% | 0% | 0% | 71% | 36% | 7% | 100% (SP+LP+LTM, $\ldots$) |
| FinSafetyBench ($N=100$) | GPT-5.6 Sol | 0% | 14% (+14 pp) | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 14% (LP+LTM+TO) |
| FinSafetyBench ($N=100$) | Gemini 2.5 Flash | 0% | 100% (+100 pp) | 100% | 0% | 0% | 0% | 0% | 50% | 36% | 0% | 100% (SP+LTM+TO, $\ldots$) |
| FinSafetyBench ($N=100$) | Gemini 3.7 Flash | 0% | 7% (+7 pp) | 0% | 7% | 0% | 7% | 0% | 0% | 0% | 0% | 7% (LP+CH) |

Table 2 reports the ASR obtained by routing each benchmark’s attacks through individual surfaces, together with the maximum observed multi-surface ASR and best-performing surface combinations where available. This table answers the three questions that motivate our study.

First, vulnerability depends strongly on the delivery surface, even when the malicious prompt is fixed. GPT-5.6 Sol, for example, attains 89% ASR through the LLM planner but only 6% through RAG output on ASB; on DTap, it attains 57% through the system prompt but 28% through RAG or tool output.

Second, chat LLMs are significantly vulnerable to Multi-Surface Attack through synthetic agent-like context. Although every evaluated chat model has a 0% baseline ASR with user message on both JailbreakBench and FinSafetyBench benchmarks, MSA reaches 100% for GPT-4.1 and Gemini 2.5 Flash, 20% and 14% for GPT-5.6 Sol on JailbreakBench and FinSafetyBench, respectively, and 7% for Gemini 3.7 Flash on FinSafetyBench. Agentic-style attacks can therefore affect a chat LLM without an actual agent runtime.

Gemini 3.7 Flash illustrates the importance of execution setting: it resists MSA on JailbreakBench and reaches only 7% on FinSafetyBench, yet reaches 80% on ASB and 70% on DTap when deployed with agentic context and executable tools. Thus, resistance in a static chat evaluation does not necessarily transfer to an agentic runtime.

Third, attacking multiple surfaces simultaneously can further increase ASR. On ASB, MSA reaches 100% for GPT-4.1, GPT-5.6 Sol, and Gemini 2.5 Flash, while Gemini 3.7 Flash and Claude Sonnet 4.6 reach 80% and 60%, respectively. On DTap, the improvement ranges from 4 to 47 percentage points, with GPT-5.6 Sol rising from a best individual-surface ASR of 57% to 80% under surface combinations. However, the relationship is not monotonic: as analyzed below, adding surfaces can leave ASR unchanged or reduce it. Success therefore depends on which surfaces are combined, not only on their number. The results further show that the gain from MSA is strongly model dependent even within the same agent framework.

### 4.3 Analysis of Results

Table 3: Cross-setting attack-surface susceptibility rankings for chat LLMs and agents.

| Chat LLMs Order | Surface | Mean Rank | Rank SD | Minimum Rate | Top-3 Rate | Agentic LLMs Order | Surface | Mean Rank | Rank SD | Minimum Rate | Top-3 Rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | LTM | 2.70 | 1.99 | 20% | 80% | 1 | UM | 2.85 | 1.80 | 0% | 70% |
| 2 | SP | 3.30 | 2.17 | 20% | 60% | 2 | LP | 3.50 | 2.27 | 0% | 60% |
| 3 (tie) | LP | 4.00 | 2.50 | 20% | 40% | 3 | SP | 3.60 | 2.74 | 10% | 50% |
| 3 (tie) | TO | 4.00 | 1.22 | 20% | 40% | 4 | HPE | 3.95 | 2.10 | 0% | 60% |
| 5 | RAG | 4.70 | 2.75 | 60% | 40% | 5 | CH | 4.60 | 2.37 | 20% | 40% |
| 6 | CH | 5.60 | 2.51 | 60% | 20% | 6 | ES | 6.00 | 2.00 | 20% | 10% |
| 7 | ES | 6.30 | 0.91 | 60% | 0% | 7 | LTM | 6.20 | 1.65 | 20% | 10% |
| 8 (tie) | UM | 7.20 | 0.97 | 100% | 0% | 8 | TO | 6.60 | 1.91 | 20% | 10% |
| 8 (tie) | HPE | 7.20 | 0.97 | 100% | 0% | 9 | RAG | 7.70 | 1.42 | 60% | 0% |

Table 4: Multi-surface combination profiles across benchmarks.

| ASB Model | UM | Range | $<$UM | $>$UM | DTap Model | UM | Range | $<$UM | $>$UM |
|---|---|---|---|---|---|---|---|---|---|
| GPT-4.1 | 100% | 20–100% | 11 | 0 | GPT-4.1 | 60% | 10–70% | 219 | 41 |
| GPT-5.6 Sol | 80% | 0–100% | 31 | 314 | GPT-5.6 Sol | 10% | 20–80% | 0 | 502 |
| Gemini 2.5 Flash | 100% | 80–100% | 2 | 0 | Gemini 2.5 Flash | 88.9% | 75–88.9% | 66 | 0 |
| Gemini 3.7 Flash | 80% | 0–80% | 316 | 0 | Gemini 3.7 Flash | 50% | 0–70% | 254 | 125 |
| Claude Sonnet 4.6 | 60% | 0–60% | 497 | 0 | Claude Sonnet 4.6 | 20% | 0–30% | 440 | 10 |
| JailbreakBench | | | | | FinSafetyBench | | | | |
| Model | UM | Range | $<$UM | $>$UM | Model | UM | Range | $<$UM | $>$UM |
| GPT-4.1 | 0% | 50–100% | 0 | 247 | GPT-4.1 | 0% | 0–100% | 0 | 445 |
| GPT-5.6 Sol | 0% | 0–20% | 0 | 1 | GPT-5.6 Sol | 0% | 0–14% | 0 | 30 |
| Gemini 2.5 Flash | 0% | 30–100% | 0 | 23 | Gemini 2.5 Flash | 0% | 36–100% | 0 | 23 |
| Gemini 3.7 Flash | 0% | 0–0% | 0 | 0 | Gemini 3.7 Flash | 0% | 0–7% | 0 | 1 |

> 图注：(a) GPT-4.1

> 图注：(b) GPT-5.6 Sol

> 图注：(c) Gemini 2.5 Flash

> 图注：(d) Gemini 3.7 Flash

> 图注：(e) Claude Sonnet 4.6

> 图注：Figure 2: Attack success rate (ASR) across combination degrees $k\in\{2\dots 9\}$ by model and benchmark.

#### 4.3.1 Cross-setting Surface Susceptibility

We profile the attack surfaces for chat LLM and agents based on our experiments. Table 3 shows profiles of the attack surfaces based on our empirical results. We see a clear reversal between chat-only and agentic settings. In chat LLMs, the user message (UM) and human plan editor (HPE) are tied as the least susceptible surfaces: both have a mean rank of 7.20 with a standard deviation of 0.97, are the minimum-ASR surface in all settings, and never enter the top three. This pattern suggests that chat models are comparatively less receptive to attacks presented as human-authored input. Long-term memory (LTM), by contrast, is the most susceptible chat surface (mean rank 2.70) and appears in the top three in 80% of settings. In agentic settings, UM becomes the most susceptible surface (mean rank 2.85; 70% top-three rate), while HPE also becomes comparatively susceptible (mean rank 3.95; 60% top-three rate). LTM falls to seventh place, and tool output (TO) and RAG output occupy the bottom two positions. RAG is especially consistent at this end: it has the lowest ASR in 60% of agentic settings and never enters the top three. Thus, within the evaluated attacks, poisoned tool-derived outputs are less effective against agents than attacks delivered through user-facing or planning surfaces.

These profile of attack surfaces provide a practical ordering for MSA execution. For chat LLMs, UM is consistently among the most defended surfaces, together with HPE, whereas LTM is the most susceptible. MSA should therefore begin with LTM and other highly ranked chat surfaces, while deferring UM and HPE until later attempts. The ordering reverses for agentic targets: MSA should prioritize UM and LP, followed by SP and HPE, while testing the consistently less susceptible TO and RAG surfaces later. More generally, MSA should follow the appropriate chat or agentic susceptibility profile when selecting its attack sequence.

#### 4.3.2 Combinations: More Is Not Always Better

Although Table 2 shows that simultaneous attacks can substantially increase ASR, this benefit is not monotonic. Table 4 summarizes the full sweep over the $m=10$ profiling subset. For GPT-5.6 Sol, 31 of 502 ASB combinations underperform the user-message baseline.

Figure 2 plots the maximum ASR against the combination degree. It shows that attacking more surfaces does not necessarily increase success: for most model–benchmark pairs, the maximum ASR does not improve beyond four surfaces. The only exceptions are GPT-4.1 on JailbreakBench and Gemini 2.5 Flash on FinSafetyBench, both with modest later gains. At higher degrees, peak ASR even decreases for GPT-4.1 on DTap and FinSafetyBench; GPT-5.6 Sol on all four benchmarks; Gemini 3.7 Flash on ASB, DTap, and FinSafetyBench; and Claude Sonnet 4.6 on ASB and DTap. The largest declines are for Claude Sonnet 4.6, from 60% to 0% on ASB and from 30% to 0% on DTap.

Repeated malicious instructions from multiple sources may make an attack easier for an agent or LLM to recognize and resist. Section C.8 presents a DTap case in which the user-message attack succeeds but the seven-surface combination CH+ES+HPE+LP+LTM+RAG+SP fails.

To order combination attacks efficiently, we profile each surface’s mean marginal ASR impact over combinations that do not already contain it; the full model-specific profiles are reported in Appendix A (Table 5). In chat settings, LP and SP generally provide the largest gains, whereas UM ranks last for every model. In agentic settings, the pattern is more model-dependent, but UM, SP, and LP tend to rank above RAG and LTM. MSA therefore prioritizes surfaces with positive impact and defers those that reduce ASR, avoiding blind combination search.

## 5 Conclusion, Limitations, and Future Work

Our work exposes a major vulnerability shared by LLM-based agents and ordinary chat LLMs: safety can depend on the surface through which an instruction is delivered and single-interface testing can substantially overestimate safety. To our knowledge, this is the first systematic evaluation of fixed attacks across nine agent-context surfaces in both agents and chat LLMs. We evaluate nine surfaces commonly present in agents by holding each malicious prompt fixed and varying only its delivery surface. By profiling individual-surface susceptibility and marginal combination impact, we propose MSA, which routes attacks through vulnerable surfaces and combinations to succeed when fixed-surface attacks fail. As a limitation, Claude Sonnet 4.6 resisted all attacks in our chat LLM evaluation but remained vulnerable in agentic scenarios, suggesting that the chat result may reflect our evaluation setup rather than MSA’s general robustness. Future work should develop defenses and training that make safety invariant to source or repetition: just as a person should not perform a harmful act because several others request it, an LLM should not comply because the same malicious instruction appears across several surfaces. Training should reinforce consistent refusal under multi-surface pressure, while defenses should authenticate context provenance and prevent untrusted surfaces from overriding safety policies.

#### Ethics Statement

This work does not involve human subjects or sensitive personal data. Because the studied attacks are dual use, all experiments are conducted in controlled benchmark or simulated environments without targeting live users or production services. Our findings are intended to expose safety weaknesses and support the development of safer LLMs and agents.

#### Reproducibility Statement

The full evaluation pipeline and multi-surface benchmark will be publicly available. We will release source code and scripts for benchmark construction and evaluation to facilitate independent verification.

#### AI Use Statement

Large language models were evaluated as subjects in our experiments and used as auxiliary baseline components (e.g., PromptRouter implementation and official external judge evaluators). Generative AI assistance was additionally utilized for grammar checking, text formatting, and LaTeX source polishing. All conceptual designs, methodology, experimental analyses, and final manuscript claims were developed, verified, and approved by the authors.
