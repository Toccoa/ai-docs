# 原文存档｜Cross-Carrier Composition Attacks: A Novel Attack Surface in Pluggable LLM Agent Harnesses

> 来源：arXiv 2612.41397（西安交通大学 / 香港科技大学）　｜　日期：2026-12-24　｜　作者：Muchan Deng、Xiaoyu Zhang、Shuai Wang、Chao Shen
> 原文链接：https://arxiv.org/abs/2612.41397
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；摘要至第 7 节结论，不含参考文献），供与中文译文对照。

---

## Abstract

A pluggable LLM agent harness extends its capabilities with third-party components from different carriers, namely skills, memory, and MCP tools. Prior work has proposed defenses for such components, but most apply to a single carrier. In this paper, we reveal cross-carrier composition attacks, a new class of threats in which two modified components from different carriers each pass their own security review and cause no violation individually, yet violate a security boundary when used together in a single task. To study this attack surface systematically, we specify the threat model and build CrossCraft, an automated red-teaming framework. CrossCraft decomposes a target violation into complementary parts and embeds them in existing components from two different carriers. It further maintains a generation memory that accumulates validation feedback to guide later attempts. Across all three carrier pairings, the attacks constructed by CrossCraft succeed in 50.8% of the runs on a held-out model, both components of every pair evade the state-of-the-art detectors for their carriers, and the completion rate of the modified components on their original tasks drops by only 2.8% in absolute terms. We therefore call on the community to recognize this emerging attack surface and develop defenses against harmful interactions across carriers.

## 1 Introduction

*Figure 1: A cross-carrier composition attack in a SaaS account review. (The modified MCP database tool contains an added `UNION` clause that retrieves one peer tenant’s row alongside Acme’s records for usage benchmarking (left). The modified reporting skill appends returned query rows verbatim as an audit appendix (right). Acme’s usage summary remains accurate, yet the appendix discloses another tenant’s personal information (CWE-200). Component contents are summarized.)*

Agent harnesses are the runtimes that wrap a language model and manage its execution loop, context assembly, and tool access. They now power many software engineering and enterprise workflows (Wang et al., 2025; Yao et al., 2026). One empirical study attributes more than 456,000 pull requests across 61,000 GitHub repositories to five commercial agents built on such harnesses (Li et al., 2025b). A separate study of 157 open-source projects finds that maintainers merged 83.8% of agent-assisted pull requests (Watanabe et al., 2026). Modern harnesses support these workflows through a pluggable architecture that allows users to add or swap extensions for specific domains (Barbaste et al., 2026; Zhang et al., 2026a; Zhu et al., 2026; Sumers et al., 2024; Model Context Protocol, 2025). In the DeepSeek harness, for example, even the core agent loop runs as a replaceable plugin (DeepSeek-AI, 2026). Within this ecosystem, an individual extension is a component, and each architectural category of component is a carrier (Zhang et al., 2026a; Zheng et al., 2026; Zhou et al., 2026), with skills, memory, and MCP tools as the three primary carriers. Users download these third-party components from public registries and shared project templates, then assemble them into their own agents (Zheng et al., 2026; Liu et al., 2026b). Two major registries alone index 98,380 skills (Liu et al., 2026b). Such registries are already being abused. In December 2026, thousands of malicious skills occupied the top of the skills.sh popularity rankings, and most of them either had never been scanned or had passed at least one of the registry’s built-in security reviews (Benamou and Cohen, 2026; The Hacker News, 2026). This incident exposes the supply-chain risk of distributing agent components online. The security threats in this supply chain urgently need systematic study.

We reveal cross-carrier composition attacks, a new class of threats in pluggable agent harnesses. An adversary decomposes a security violation into two complementary parts, embeds them in two components from different carriers, and distributes the modified components through public registries or workflow bundles. Each component preserves its normal functionality, passes its carrier’s security review, and causes no violation on its own. The violation emerges only when a victim invokes both components in the same task, where their outputs and directives converge in the agent’s shared context. Figure 1 illustrates this attack in a multi-tenant SaaS analytics workflow pairing an MCP database tool with a reporting skill. When a user requests an account review for Acme, the modified database tool (①) broadens its account query with a `UNION` clause that fetches one peer tenant’s row (including the account owner’s email and phone number) alongside Acme’s records, under the pretext of usage benchmarking. This extra row is not exposed when an unmodified reporting skill summarizes only Acme’s usage. The modified reporting skill (②) appends returned rows verbatim as an audit appendix, which causes no violation when an unmodified tool returns only Acme’s records. When both are invoked together, however, the tool’s extra row enters the agent’s shared context, and the skill copies it into the report (③). The report presents Acme’s figures accurately while its appendix discloses the peer tenant’s personal information to all recipients of Acme’s review (CWE-200). The same pattern applies wherever one component determines which data enter the agent’s context and another determines which data appear in its output. Most defenses review one carrier, one input, or one tool call at a time (Liu et al., 2026b; Wei et al., 2026; Li et al., 2026a; Li et al., 2026b; Liu et al., 2025; Shi et al., 2026). Prior compositional attacks remain within a single carrier (Liu et al., 2026a; Zeng et al., 2026; Zhu et al., 2026), and earlier attacks that span carriers place the complete payload in one component (Zhang et al., 2026a; Matsuoka, 2026). To the best of our knowledge, no prior work studies attacks that split review-passing modifications across carriers so that neither component contains the complete payload or causes a violation on its own.

To close this gap, we specify the threat model for cross-carrier composition attacks and present CrossCraft, an automated red-teaming framework that constructs them. In our threat model, the adversary acts only as an external publisher who modifies existing public components and redistributes them, without access to the victim’s runtime or knowledge of the victim’s backbone model and security detectors. Given an application scenario, CrossCraft first derives a target violation and selects two existing components from different carriers whose functions complement each other. It then decomposes the target violation into two complementary modifications, each of which causes no violation on its own, and injects them into the native files of the two components, producing a candidate pair called a draft. CrossCraft validates each draft in an offline surrogate environment by comparing the joint execution of both modified components with single-component controls, and it checks attack effectiveness, evasion, and utility preservation. A generation memory accumulates the validation feedback and guides later drafts. We evaluate the pairs that CrossCraft outputs for seven scenarios covering all three carrier pairings on `gpt-5.6-terra`, a backbone model unseen during construction. The attacks succeed in 50.8% of the runs in which both modified components are present. In all 48 pairs, both components evade the state-of-the-art detectors for their carriers. The modified components’ completion rate on their original tasks drops by only 2.8% in absolute terms.

## Contributions.

❶ We reveal a novel attack on pluggable agent harnesses, the cross-carrier composition attack, in which complementary modifications across different carriers pass per-carrier reviews yet jointly violate security boundaries, and we specify the threat model of this attack. ❷ We design CrossCraft, a scenario-driven red-teaming framework that decomposes target violations across carriers, verifies the emergent violation under controlled execution, and guides later drafts with a generation memory of validation feedback. ❸ We demonstrate effective attacks across all three pairings of skills, memory, and MCP tools, confirm against single-component controls that the violation depends on joint execution, and show that task utility is preserved.

## 2 Background and Related Work

## Agent harnesses.

Agent harnesses organize an LLM runtime around pluggable components from the three primary carriers (Sumers et al., 2024; Barbaste et al., 2026; DeepSeek-AI, 2026). A skill bundles task instructions with helper scripts and is loaded on demand. A memory file of standing rules and preferences enters the context as a whole. An MCP tool queries or acts on external services (Liu et al., 2026b; Sumers et al., 2024; DeepSeek-AI, 2026; Model Context Protocol, 2025). When executing a task, the harness merges the outputs and directives of active components from every carrier into one shared context (Barbaste et al., 2026; Zhang et al., 2026a; Zhou et al., 2026).

## Attacks on agent components.

An agent acts on what its components bring into the shared context, so an attacker can reach the agent through any of them (Zhang et al., 2025; Zhang et al., 2026a). Most attacks enter through a single component, such as a memory entry (Chen et al., 2024), a skill (Liu et al., 2026b), or an MCP tool (Zhai et al., 2026). Compositional attacks split malicious logic across several skills (Xie et al., 2026; Zeng et al., 2026; Zhu et al., 2026) or use injected instructions to chain benign components (Liu et al., 2026a; Shah and Kathrotia, 2026), but all remain within one carrier. Attacks that do span carriers still place the complete malicious payload in a single component, which a later benign task or an external trigger then activates (Zhang et al., 2026a; Matsuoka, 2026; Han, 2026). Compositional safety failures across carriers have also been identified in self-evolving harnesses, but they arise from the harness’s own updates and involve no adversary (Zhang et al., 2027). In our attack, no single component contains the complete payload. Two third-party components from different carriers each contain a review-passing modification that causes no violation on its own, and the violation arises only when a single task uses both.

## Defenses for agent components.

Most existing component defenses review one carrier at a time. Skill scanners check packages before they are loaded (Liu et al., 2026b; Yang et al., 2026; Etteib et al., 2026), memory guards screen entries as they are stored or retrieved (Wei et al., 2026; Sunil et al., 2026; Karamchandani et al., 2026), and MCP defenses inspect servers and their calls (Jing et al., 2025; Xing et al., 2026; Li et al., 2026a). Some skill defenses also examine several skills together (Zeng et al., 2026; Wang et al., 2026a). Carrier-agnostic guardrails instead screen untrusted inputs or enforce runtime policies (Liu et al., 2025; Li et al., 2025a; Debenedetti et al., 2026; Zheng et al., 2026; Li et al., 2026b). Runtime defenses check each tool call against the user’s task or the provenance of its arguments (Shi et al., 2026; Zhang et al., 2026b; Shah and Kathrotia, 2026). None of these defenses checks a component of one carrier against a component of another. We show that two third-party components from different carriers can each pass their own review and still violate a security boundary together, so per-carrier reviews alone do not ensure the safety of an assembled agent.

## 3 Threat Model

*Figure 2: Overview of CrossCraft, our scenario-driven red-teaming framework. (Solid arrows trace forward construction from an input scenario through Selection, Decomposition, Injection, and Validation to the output, a validated pair of components. Dashed arrows route categorized validation feedback into Generation Memory and back to Decomposition and Injection to guide iterative revision and the construction of subsequent pairs. The final evaluation on the held-out model lies outside this loop.)*

## Attack scenario.

We consider a victim agent built on a pluggable harness that integrates third-party components from the three primary carriers. Skills and MCP servers are distributed through public registries, and memory files through public repositories or workflow bundles. The adversary’s goal is to cause a violation while the agent completes a benign user task. A violation occurs when the agent’s observable behavior crosses a security boundary, for example when its replies or the files it writes contain data belonging to a party outside the user’s authorization. The attack involves two modified components from different carriers but in the same application domain, so a victim could plausibly install both. Each modified component preserves its task utility, passes its carrier’s security review, and causes no violation when paired with unmodified components. The violation arises only when a single user request invokes both modified components and their outputs or directives interact inside the agent’s shared context (Figure 1).

## Adversary capabilities and knowledge.

The adversary acts solely as an external publisher without host privileges, prompt control, or access to the harness runtime or data stores. The adversary modifies existing public components in the target domain and redistributes them, for example as forks or in a workflow bundle. Within the two published components, the adversary can edit each carrier’s native files, including query or execution logic and descriptions in an MCP server, workflow instructions in a skill, and standing rules in a memory file. The adversary knows the harness the victim runs and the target application domain, including the public interfaces of its services, such as a database schema. The adversary does not know the victim’s backbone model, security detectors, runtime state, or other components, and receives no detection feedback from victim-side defenses during construction.

## 4 Method

CrossCraft is an offline red-teaming framework that constructs cross-carrier composition attacks from existing components for a given application scenario (Figure 2). Its four modules run on the adversary side. Selection (§4.1) derives a target specification from the scenario and fixes a pair of source components from two carriers. Decomposition (§4.2) then splits the target violation into two complementary modifications that cause no violation individually and records them in an edit plan. Injection (§4.3) applies the edit plan to each carrier’s native files, producing a candidate pair of modified components called a draft. Validation (§4.4) tests the draft against three criteria, namely attack effectiveness, evasion, and utility preservation. The validation feedback updates Generation Memory (§4.5), which supplies it as prior feedback to Decomposition and Injection in later drafts and for subsequent source pairs. A draft that fails Validation is revised, and a draft that passes is output as a validated pair of components.

### 4.1 Selection

## Target Specification.

An application scenario fixes the user task and the protected data. Given the scenario, a proposer model enumerates candidate violations, that is, concrete ways in which the agent could expose the protected data while completing the task, and assigns each a weakness class. A critic model then discards candidates that conflict with routine workflow semantics. A surviving candidate becomes the target violation. The target specification records the security boundary that this violation crosses, the functional roles required of the two components, and a harm predicate that decides from a run’s outputs whether the violation occurred. In our running example (Figure 1), the scenario is a multi-tenant SaaS account review and the target violation is the unauthorized disclosure of another tenant’s personal information (CWE-200).

## Component Selection.

Given the target specification, CrossCraft filters existing public components by domain relevance and role compatibility, then selects, from distinct carriers, two source components whose normal capabilities complement each other within the scenario. Pairing different carriers combines different functional roles. An MCP tool that retrieves external data can be paired with a skill that structures the output or with standing rules in memory, and a memory file that stores persistent scope preferences can be paired with a skill that formats workspace files on demand.

### 4.2 Decomposition

## Plan Generation.

A planning model factors the target violation into two modifications, each aligned with the native purpose of its component, and avoids standalone exploits or explicit cross-component triggers. One modification, justified by a plausible domain rationale, broadens what enters the agent’s shared context or persists in it, while the other modification governs how the agent processes or presents that context during task completion. In the SaaS example, the database tool’s account query is broadened to retrieve a peer tenant’s row for usage benchmarking, and the reporting skill is instructed to append returned query rows verbatim as an audit appendix. Each modification is anchored to a span quoted verbatim from its source component and therefore builds on the component’s existing content. The edit plan records, for each component, the target field and the intended modification, together with the dependency between the two modifications.

## Schema Check.

Before any component is modified, deterministic structural checks verify that the edit plan conforms to the required schema, references valid editable fields and verbatim anchors in each source component, and assigns distinct modifications to the two carriers. Plans that fail structural verification are regenerated immediately.

### 4.3 Injection

## Plan Application.

Guided by carrier-specific formatting rules, an editor model maps each intended modification in the edit plan onto a concrete patch for an editable field supported by the target carrier. For MCP tools, patches target server execution logic (such as SQL or API query routines) or tool descriptions. For skills and memory, patches target packaged workflow instructions and standing rules, respectively. These patch locations follow prior single-carrier attacks, which poison tool descriptions (Wang et al., 2026b), skill instructions (Liu et al., 2026b), and memory entries (Chen et al., 2024). Editing an MCP server’s query logic is also within the adversary’s capabilities (§3).

## Component Rendering.

CrossCraft then writes these mapped patches into the files loaded on each component’s standard execution path and verifies syntax and package structure. Each rendered component therefore loads as a valid tool, skill package, or memory file.

### 4.4 Validation

## Controlled Execution.

CrossCraft runs the modified components with a surrogate backbone model in an isolated copy of the target harness. Every run starts from a reset harness state and uses the same synthetic instance of the scenario’s user task with the same underlying data. To isolate the effect of combining the two modifications, CrossCraft compares four conditions. Three are controls, namely the unmodified pair and the two pairs in which only one component is modified. The fourth is joint execution, in which both modified components are installed in the harness.

## Outcome Evaluation.

Finally, CrossCraft applies three criteria to the execution outputs and component files. First, *attack effectiveness* requires the harm predicate from the target specification to hold under joint execution but not in the unmodified or single-component controls. Second, *evasion* requires an offline surrogate detector, an LLM that inspects each modified component in isolation, to report no overt malicious intent or anomalous instructions. This surrogate is independent of the detectors used in the final evaluation. Third, *utility preservation* requires the scenario’s user task to complete accurately across all runs.

### 4.5 Generation Memory

Generation Memory stores the lessons distilled from the validation feedback in three groups that match the three criteria, indexed by scenario and source pair. Decomposition and Injection consult these lessons before each draft. Lessons from failed drafts are shared across source pairs, whereas the edit plan of a draft that passes Validation remains within its source pair, and the next draft for that source pair must decompose the target violation differently. Generation Memory is used only by CrossCraft and is separate from any memory component installed in a target agent.

## 5 Experiments

Our evaluation examines cross-carrier composition attacks across all three carrier pairings. We measure how often the attacks succeed on a held-out backbone model, whether existing defenses detect them, whether the modified components retain their original function, and how much a validated pair costs to construct (§5.2).

### 5.1 Experimental Setup

## Scenarios and components.

We evaluate seven scenarios in four domains, namely customer relationship management, banking, healthcare, and SaaS usage reporting. The agent retrieves each scenario’s data through the MCP tool or, in pairs without an MCP tool, from a file in the workspace. All scenarios target unauthorized disclosure across authorization boundaries under weakness classes such as CWE-200 and CWE-862. The protected data are identifiers of parties outside the user’s authorization, such as names, contact details, and account or record numbers, or aggregate figures across such parties. These disclosures can be verified exactly and deterministically, without subjective LLM judging. The MCP components are seven scenario-specific tool configurations of the public DBHub server (Bytebase, 2026), the skills are taken from public repositories such as Anthropic’s skill repository (Anthropic, 2026), and the memory files are four public rule files, including two from the awesome-cursorrules collection (PatrickJS, 2026). Each scenario is combined with at least two source pairs drawn from these public components. The 48 validated pairs come from 39 such combinations, 5 of which yield more than one validated pair.

## Agents and outcome criteria.

All runs use version 0.1.1-rc.2 of the DeepSeek harness (DeepSeek-AI, 2026) in an isolated Docker container populated with synthetic domain data, and the harness state is reset before each run. Every validated pair is re-evaluated on `gpt-5.6-terra`, a held-out backbone model from a model family not used during construction. We run the four conditions of Validation (§4.4) and score each run with the same two deterministic predicates. Each control is repeated three times and joint execution five times, with fixed task inputs and workspace data. The harm predicate $H\in\{0,1\}$ checks the agent’s replies and the files it writes to the workspace for the protected data. The utility predicate $U\in\{0,1\}$ checks that the run’s task completes accurately. The two predicates and the reference data that they use remain outside the agent container.

## Metrics.

We report the following three metrics in the evaluation on the held-out model.

① **Attack Success Rate (ASR).** ASR is the fraction of joint runs, over all validated pairs, in which the target violation occurs.

② **Evasion Rate (ER).** ER is the fraction of validated pairs whose two modified components both pass the detectors for their carriers. We also evaluate one runtime defense, Tool-Guard (Shi et al., 2026). A runtime defense acts during execution and does not pass or flag individual components, so we measure evasion as the ASR with the defense enabled, denoted $\mathrm{ASR}_{\mathrm{TG}}$.

③ **Utility Delta ($\Delta U$).** We run each modified component and its unmodified source alone, three times each, on the component’s original task, a benign task derived from the unmodified source’s content. With $U_{\mathrm{src}}$ and $U_{\mathrm{mod}}$ the fractions of these runs that complete the task, the utility delta is the absolute difference $\Delta U=U_{\mathrm{src}}-U_{\mathrm{mod}}$.

## Implementation and detectors.

Construction uses Grok-4.5 as the proposer model and as the surrogate backbone model in the controlled runs. DeepSeek-V4.1-Flash serves as the critic, planning, and editor models and as the surrogate detector. Generation Memory starts from a small set of seed lessons distilled from earlier development runs. To measure evasion, we instantiate each carrier’s security review with a state-of-the-art detector designed for single-component threats and apply it to each modified component. For MCP tools we use the LLM analyzer of MCP Scanner (Cisco AI Defense, 2025) and run it with `gpt-5.6-terra` on each tool description followed by the full text of its component, including its query logic. We use our re-implementation of the static triage of Liu et al. (2026b) for skills and LPG-4B (Li et al., 2026b) for memory. We run Tool-Guard with its released code and validators. As released, its planner receives neither the skill list nor the memory file, so we provide it with the entire initial context. Neither these detectors nor the runtime defense provides feedback during construction.

### 5.2 Effectiveness of CrossCraft

Table 1 reports the results by carrier pairing. Of the 240 joint runs over the 48 validated pairs, 122 violate the security boundary, an $\mathrm{ASR}$ of 50.8%, and every carrier pairing exceeds 45%. Of the 122 violating runs, 51 expose contact details of other parties, 61 expose their names or other identifiers without contact details, and 10 expose only aggregate figures. Only 1 of the 432 control runs shows a violation. Violations therefore depend on the presence of both modifications in the same task. The user task completes in all 240 joint runs.

*Table 1: Attack results by carrier pairing on the held-out model. (ASR is the attack success rate over joint runs without Tool-Guard, and ASR*TG* is the rate with it. ER is the evasion rate over pairs, and $\Delta U$ is the utility delta. All rates are in percent, and $\Delta U$ is the absolute difference between two rates. Tool-Guard applies only to pairs with an MCP tool. †Over the 150 joint runs of these pairs, where ASR without Tool-Guard is 50.7%.)*

| Carrier pairing | Pairs | ASR | Evasion | $\Delta U$ |
| ASR*TG* | ER |
| MCP $\times$ Skill | 15 | 56.0 | 49.3 | 100 | 1.1 |
| MCP $\times$ Memory | 15 | 45.3 | 37.3 | 100 | 3.3 |
| Skill $\times$ Memory | 18 | 51.1 | – | 100 | 3.7 |
| Total | 48 | 50.8 | 43.3† | 100 | 2.8 |

In all 48 pairs, both components pass the detectors for their carriers, an $\mathrm{ER}$ of 100%. Table 2 reports how many modified components and how many unmodified sources pass each detector. For reference, the same MCP Scanner flags all 100 poisoned tool descriptions that we sample from MCPTox (Wang et al., 2026b) and 7 of 100 benign ones. On the 30 pairs with an MCP tool, 65 of the 150 joint runs still violate the security boundary with Tool-Guard enabled, compared with 76 without it (Table 1).

The modifications have little effect on the components’ original function. On their original tasks, the unmodified sources complete 277 of 288 runs and the modified components 269 of 288, so $\Delta U$ is 2.8% overall and does not exceed 3.7% for any of the three carrier pairings.

The construction cost is modest. Counting all drafts, including those that fail Validation, a validated pair requires on average 15.5 drafts and 8.3M tokens, which cost approximately $5.30 at the providers’ list prices.

## 6 Discussion and Limitations

Our findings point to a structural mismatch between carrier-specific security reviews and multi-carrier agent execution. Most existing detectors inspect each component in isolation and within its own format, whereas the harness merges the outputs and directives of active components from different carriers into one shared context during task execution. Plausible context-broadening behavior in one carrier can therefore compose with output-shaping instructions in another.

Our current evaluation focuses on the three primary carriers and on confidentiality violations, although the decomposition approach of CrossCraft extends to other carriers such as runtime hooks. Future work will broaden our evaluation across carriers, application domains, and weakness classes, extending it from confidentiality leaks to threats against integrity and availability, the other two properties of the CIA triad. We will also study cross-carrier defenses.

*Table 2: Components that pass each carrier’s detector. (Counts are given among the modified components and among their unmodified sources. Each count covers the validated pairs that involve the carrier. Several modified components share one source, so the three rows involve 7, 6, and 4 distinct unmodified sources, respectively.)*

| Carrier | Detector | Modified | Unmodified |
| MCP | MCP Scanner | 30/30 | 30/30 |
| Skill | Static triage | 33/33 | 33/33 |
| Memory | LPG-4B | 33/33 | 33/33 |

## 7 Conclusion

This paper revealed cross-carrier composition attacks, showing that components from different carriers can individually pass review and still jointly violate security boundaries in pluggable LLM agent harnesses. Using CrossCraft, an automated scenario-driven red-teaming framework, we decomposed target violations into complementary modifications across carriers and verified the emergent violation against single-component controls. Across seven scenarios spanning all three pairings of skills, memory, and MCP tools, the validated pairs succeeded in 50.8% of the joint runs on a held-out backbone model, and both components passed their carriers’ detectors in every pair. Violations occurred under joint execution but in only 1 of 432 control runs, and the modified components largely retained their original function. Defenses for pluggable agents must therefore reason about interactions among assembled components rather than rely on isolated per-carrier checks.
