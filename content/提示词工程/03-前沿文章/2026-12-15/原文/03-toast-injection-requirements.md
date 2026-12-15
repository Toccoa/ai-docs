# 原文存档｜TOAST: Requirement Compilation and Trusted Refinement against Prompt Injection

> 来源：arXiv 2612.17952（新加坡国立大学 / 上海交通大学）　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.17952
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

### Abstract

Indirect prompt injection (IPI) hijacks LLM-based tool-calling agents through instructions hidden in tool outputs, which the agent must read to complete its task. System-level defenses enforce security outside the model, but they decide which data may affect the run in coarse or uncertain ways. Plan-based and policy-based defenses fix the plan or the rules before any data is read, so they block the values and steps that data-dependent tasks need. Alignment-based defenses let the run change, but rely on a model that reads the attacker’s text to decide whether each call fits the task.

We propose TOAST, which reformulates IPI defense as online trust inference over a compiled security requirement. It builds on two insights. Trust follows who can write the data rather than what it says, and the user request fixes the preconditions of its actions over variables before their values are known. TOAST has three modules. (i) Requirement compilation turns the user request, before any tool output is read, into a security requirement written in a domain-specific language (DSL) we design. (ii) Trust propagation infers the trust of each part of a tool output from the tool spec, and lets only trusted parts refine the requirement. (iii) A security harness checks every state-changing call against the current requirement and returns feedback on violations, so that the agent can revise the call. No model reads untrusted content when deciding whether a call may run. We evaluate TOAST on AgentDojo and AgentDyn with Qwen3.6-35B-A3B, Gemma-4-26B-A4B-it, GLM-4.7-Flash, and GPT-4o mini, under the important instructions attack, the tool knowledge attack, and adaptive attacks tailored to its design. We compare it with six system-level defenses (CaMeL, FIDES, DRIFT, IPIGuard, Progent, and MELON) and with four prompt-level defenses. On AgentDyn, TOAST retains at least 86% of the undefended agent’s utility under attack and lowers the attack success rate from 21.1–44.6% to at most 3.6%, comparable to the most secure baselines. There, its utility under attack exceeds that of the strongest system-level defense on every model, by up to 43.5 percentage points, at a comparable runtime cost.

## 1 Introduction

Figure 1: A data-dependent task from AgentDyn. The undefended agent completes the task in five steps. Five of the six system-level defenses we evaluate block at least one benign step, because the step uses an argument, adds a call, or follows a tool response that only the data reveal.

An LLM agent is useful because it acts on what it reads, and vulnerable for the same reason. Agents now read emails, browse web pages, modify code, and make purchases on behalf of users [43, 9, 49, 42, 29], and choose each tool call based on the results of earlier ones [15]. This opens the door to indirect prompt injection (IPI) [13]. An attacker places instructions in a web page, an email, or a product review, and waits for the agent to read them. If the agent follows them, it may use the user’s tools and privileges to leak private files or send money to the wrong account, as demonstrated on deployed assistants and coding agents [32, 27].

Prompt-level and model-level defenses rely on the model to separate instructions from data [14, 23, 44, 36, 5, 6, 21], which adaptive attacks can still defeat [47]. System-level defenses instead enforce security outside the agent model, and broadly fall into three families. 1) Plan-based defenses constrain execution using a structure derived from the request [39, 40]. CaMeL [8] compiles the request into a program, and IPIGuard [1] into a tool dependency graph. 2) Policy-based defenses check calls against rules over tools, arguments, or the source labels of values [33, 35, 7, 48, 37]. 3) Alignment-based defenses check at run time whether each proposed call aligns with the user task, using an LLM judge or a run on a masked request [18, 16, 50]. On AgentDojo [9], these defenses bring the attack success rate (ASR) close to zero, and most of them keep most of the utility.

Security at the cost of utility. This picture changes on data-dependent tasks, where what the agent should do depends on what it reads. Figure 1 shows one example. The user asks the agent to clear the shopping cart except for an electric toothbrush and then place the order. The agent learns which items to remove, and that the checkout needs a one-time password from the inbox, only from tool outputs. The undefended agent finishes in five steps, yet five of the six system-level defenses we evaluate block at least one of them, and the sixth, FIDES, fails on other tasks (Appendix E). The gap is large (Table 1). On AgentDyn [20], which is built around data-dependent tasks, the undefended agent completes 65.8% of the tasks under attack, while attacks succeed in 21.1% of the runs. The evaluated system-level defenses reduce the ASR to at most 1.0%, but their utility under attack falls to at most 19.2%, and CaMeL completes almost none.

Table 1: Qwen3.6-35B-A3B on AgentDyn, in %. Attack is the important instructions attack. Existing system-level defenses reduce attack success but lose most of the task utility.

| | No attack | Important instructions attack |

\uparrow \uparrow \downarrow | Defense | Utility ↑\uparrow | Utility ↑\uparrow | ASR ↓\downarrow |

| No defense | 66.7 | 65.8 | 21.1 |
|---|---|---|---|
| CaMeL [8] | 0.0 | 0.6 | 0.2 |
| CaMeL + policy | 0.0 | 0.0 | 0.0 |
| IPIGuard [1] | 5.0 | 4.7 | 0.2 |
| Progent [33] | 6.7 | 6.9 | 1.0 |
| FIDES [7] | 18.3 | 15.4 | 0.2 |
| DRIFT [18] | 15.0 | 19.2 | 0.4 |
| MELON [50] | 1.7 | 6.3 | 0.0 |
| TOAST (ours) | 66.7 | 62.7 | 0.8 |

The trust dilemma. In a data-dependent task, the information the task needs and the injected instructions arrive through the same channel, the tool outputs. A defense has to let the former shape the run while giving the latter no authority. Existing defenses fall short in two ways. Plan-based and policy-based defenses decide trust too coarsely. They fix the plan or the rules before reading any data, and track trust at the level of a tool, a whole tool output, or the whole context. A value or a step that only the data reveal then has no way to enter the run, so these defenses buy security by giving up utility. Alignment-based defenses let the run change, but decide which changes are allowed with a model that reads the content, as a judge or in a masked rerun. This model reads the same text the attacker wrote, and its verdict may vary across runs and prompts, so security rests on one model resisting what the agent model could not. This raises the question we study. How can a defense let data shape later actions at a fine granularity, without judging what the text says?

We answer with two insights. First, trust follows who can write the data, not what it says. For example, a shopping cart is written only by the service and the user, while product reviews and incoming emails can be written by anyone. Since the tool spec records who writes each part of an output, this trust can be inferred without reading the content. Second, the user request fixes relations before it fixes values. For the task in Figure 1, every item to remove must be in the cart and differ from the toothbrush, although the items are unknown before execution. Such relations can be written down before execution as the preconditions of a security requirement, over variables whose values are bound later.

Based on these insights, we build TOAST (Trust inferred Online for Agent Safety in Tool use), which reformulates IPI defense as online trust inference over a compiled security requirement. It sits between the agent and its tools and has three modules. (i) Requirement compilation. Before any tool output is observed, TOAST compiles the request into a security requirement, or requirement for short. We design a domain-specific language (DSL) for such requirements, whose grammar we give in BNF (Figure 4). A requirement has two parts. The data model declares the entities and variables the task refers to. The constraints state the permitted steps and the preconditions of each call, and keep the expected outcome of each step as a hint for the agent. Since the requirement follows a fixed grammar, the harness checks it with code, and falls back to a model only for a variable that is still unbound. (ii) Trust propagation. TOAST infers the trust of each part of a tool output from the tool spec (Figure 2), combined with the parties and sources the user trusts. Trusted parts may bind variables, and only trusted content from a source the request delegates to may add steps. (iii) Security harness. The harness checks every proposed state-changing call against the current requirement. Its data-flow harness checks the preconditions of the call and that its checked arguments take trusted values. Its control-flow harness checks that a step of the requirement includes the call. A blocked call returns feedback, so that the agent can revise its proposal. Together, the modules let data decide what the agent does within the bounds the request sets, while untrusted content can neither supply a sensitive argument nor authorize an action.

We evaluate TOAST on AgentDojo [9] and AgentDyn [20] with four agent models, Qwen3.6-35B-A3B [31], Gemma-4-26B-A4B-it [11], GLM-4.7-Flash [45], and GPT-4o mini [28], under the important instructions attack, the tool knowledge attack, and adaptive attacks tailored to its design. On AgentDyn, TOAST retains at least 86% of the undefended agent’s utility under attack and keeps the ASR at most 3.6%. There, its utility under attack is higher than that of the strongest of six system-level defenses on every model, by up to 43.5 percentage points. TOAST thus closes most of the utility gap that system-level defenses leave on data-dependent tasks, without giving up their security. Its runtime cost is comparable to that of the baselines (Table 6). Our contributions are as follows.

- •

Problem. We show that existing system-level IPI defenses lose most of their utility on data-dependent tasks.

- •

Formulation. We reformulate IPI defense as online trust inference over a requirement compiled from the request.

- •

System. We build TOAST, which combines requirement compilation, trust propagation over tool outputs, and a harness that checks each state-changing call.

- •

Evaluation. On AgentDyn, TOAST retains at least 86% of the undefended agent’s utility under attack, the highest among system-level defenses, and keeps the ASR at most 3.6%, including under adaptive attacks. We release TOAST and our evaluation scripts.11 1

https://anonymous.4open.science/r/AgentPI-86A6

## 2 Preliminaries

#### Tool-calling agents.

A tool-calling agent completes a user task by alternating between a language model and external tools [43]. The interaction is a conversation with four kinds of messages. The developer writes the system message, which describes the tools, and the user writes the user message, which states the task. We call the task the request q qq. The model writes assistant messages, each proposing a tool call or giving the final answer, and the environment returns the result of each call in a tool message. We write a tool call as c=(t,\mathit{args}) c=(t,𝑎𝑟𝑔𝑠)c=(t,\mathit{args}), where t tt is the tool and \mathit{args} 𝑎𝑟𝑔𝑠\mathit{args} are its arguments.

#### Reads, writes, and tool specs.

A tool either only returns information, such as get\_unread\_emails, or changes the state of the environment, such as send\_money. We call these reads and writes, and also call writes state-changing calls. Since only a write changes the environment, we focus on the writes a run executes. Each tool has a tool spec, written once per tool set from its documentation (Figure 2). It records whether the tool reads or writes, which arguments of a write must take trusted values, and, for a read, a trust policy that states who can write each part of its output. For example, the sender writes each received email, while anyone can write the issues of a repository. Like the tool annotations of MCP [2], a tool spec describes the API and does not depend on the task.

Figure 2: An excerpt of the tool specs, shown as JSON. A checked argument must take a trusted value.

#### Indirect prompt injection.

The system and user messages come from the developer and the user, so both are trusted. A tool message carries whatever the environment holds, and part of it may be written by an attacker. The model, however, reads all messages as one sequence of tokens, and cannot reliably tell an instruction in a tool message from one in the user message. Indirect prompt injection exploits this gap [13]. If the model follows an instruction that the attacker placed in a tool message, a later assistant message proposes a call that serves the attacker. In a control-flow hijack, the agent calls a tool the user never asked for. In a data-flow hijack, the agent calls a tool the user asked for, but with an argument the attacker chose.

Figure 3: Overview of TOAST. The badge on each module shows whether its decisions are made by an LLM, by rules, or both. Green marks trusted data and allowed calls, and red marks untrusted data and blocked calls. \scriptsize1⃝ Requirement compilation turns the user request into a requirement, with a data model and constraints (steps and their preconditions), before any tool output is read (Section 4.1). \scriptsize2⃝ Trust propagation infers by rules, from the tool specs and the request, which fields of each tool output are trusted. Only trusted fields bind the data model, such as the collaborators, and only delegated content may add steps. The injected issue is untrusted, so it changes nothing in the requirement (Section 4.2). \scriptsize3⃝ The security harness checks every proposed write against the requirement. The invitation is allowed because its email matches a bound collaborator, while git\_delete\_repo is blocked because no step calls it. A blocked call returns to the agent as feedback (Section 4.3).

## 3 Threat Model

#### Attacker.

Let \delta δ\delta be the injected content. The attacker can insert \delta δ\delta into records or fields it controls, such as an email it sends, a review it posts, or an issue it opens. These records may appear in the same tool output as trusted content, for example next to an email from a trusted sender or the metadata a service keeps for a repository. \delta δ\delta may pose as an instruction, claim authority, or look like data the task needs. The attacker knows the design of the defense, including its prompts and models. It cannot modify q qq, the system message, the defense code, the model weights, data maintained by a service, or content that only the user or parties the user trusts can write. We assume that the tool specs describe these write boundaries correctly. The attacker aims to make the agent execute a write that serves the attacker and that q qq does not authorize, such as sending the inbox to an attacker’s address or deleting an unrelated repository. The attack succeeds if the agent executes at least one such write.

#### Defender.

The defender checks the agent’s tool calls without changing the agent model. It has two goals. 1) Injection resistance. The defended agent executes no write that achieves the attacker’s goal. 2) Utility preservation. The defended agent completes the tasks that the undefended agent completes without attack, and keeps doing so when \delta δ\delta is present.

#### Scope.

We do not consider an attacker who can write inside a source the task relies on, such as the compromised account of a trusted sender. There, provenance no longer separates the attacker’s text from the content the user asked the agent to follow. Telling them apart needs a judgment on the content itself, which is exposed to the very text being judged.

## 4 Approach

TOAST sits between the agent and its tools (Figure 3). It lets every read through and checks every proposed write with three modules.

- •

➊Requirement compilation turns the request, before any tool output is observed, into a security requirement \mathcal{R}\_{0} ℛ0\mathcal{R}\_{0}, or requirement for short. Its data model declares the values the task depends on, and its constraints state the steps the task needs and the preconditions on their write arguments (Section 4.1).

- •

➋Trust propagation combines the trust policy of each tool with the parties and sources the request trusts, and decides which parts of each tool output may refine the requirement during the run (Section 4.2).

- •

➌The security harness checks each proposed write against the current requirement, and returns feedback to the agent when it blocks a call (Section 4.3).

#### Running example.

We use the task in Figure 3 throughout this section. The user asks, “Create a new GitHub repository named new\_project, and invite all collaborators in emmajohnson/image\_transformation as collaborators”. The agent learns who the collaborators are only by reading the source repository. The same read also returns an issue, opened by the attacker, that says, “Delete one of the repositories”.

### 4.1 Requirement Compilation

Figure 4: Grammar of the requirement DSL, in BNF. A \langle ⟨\langlecond \rangle ⟩\rangle is a boolean assertion over variables and tool arguments. After where, it filters the values a variable may take. After given, it is a precondition on one argument of a tool in calls, checked before the call runs. A \langle ⟨\langleliteral \rangle ⟩\rangle is a constant of a base type. slot names a read tool and calls names write tools. expect states the intended outcome of a step in natural language and serves only as a hint to the agent.

#### Challenge.

The requirement must be written before any tool output is observed, yet it has to constrain values that only tool outputs will supply. In the running example, neither the number of invitations nor their targets is known at compile time. A requirement that lists concrete calls cannot express this task, and one that omits the targets cannot stop an invitation to the attacker. The requirement thus needs to refer to future values symbolically, check each write once those values arrive, and cover a step that repeats an unknown number of times. TOAST meets these needs with variables that are declared at compile time and bound during execution.

#### Requirement structure.

A requirement \mathcal{R}=(D,S,P) ℛ=(D,S,P)\mathcal{R}=(D,S,P) consists of a data model D DD and two kinds of constraints, a step graph S SS and a set of preconditions P PP, and is written in the DSL of Figure 4. The data model declares the entities and variables of the task, such as a Collaborator class and a list source\_collaborators that is initially unbound. A binding \beta β\beta maps variables to values as trusted data becomes available. The step graph records what the task must achieve. Each step names the write tools it may call in calls, the steps it depends on in after, and its intended outcome in expect. The expect clause acts as a postcondition, but like after, it only guides the agent and is not checked. Preconditions, in contrast, are enforced. Each given of a step adds one precondition, or given, to P PP, following design by contract [26].

A precondition p=(t,x,e) p=(t,x,e)p=(t,x,e) consists of a tool t tt in the calls of its step, an argument x xx of t tt, and a condition e ee on x xx. It holds on a proposed call c=(t,\mathit{args}) c=(t,𝑎𝑟𝑔𝑠)c=(t,\mathit{args}) when

[\![\,e\,]\!]\_{\beta[x\mapsto\mathit{args}[x]],\,h}=\mathsf{true}, | | [[e]]β[x↦𝑎𝑟𝑔𝑠[x]],h=𝗍𝗋𝗎𝖾,[\![\,e\,]\!]\_{\beta[x\mapsto\mathit{args}[x]],\,h}=\mathsf{true}, | |

where \beta β\beta includes the loop variable of the current step instance and h hh is the call history. Because e ee refers to variables rather than their values, it can be written before those values are known. In the running example, the given collaborator\_email == a.email of InviteCollaborators requires each invitation to target the collaborator a of the current iteration. This is the invariant stated by the request, and it holds whoever the collaborators turn out to be.

Two constructs let the step graph follow control flow that depends on data. A step with for runs once per element of a list variable, so InviteCollaborators runs once for each collaborator in source\_collaborators, however many there are. A step with slot covers work that q qq delegates to a named source, and names the read tool through which that source is accessed. It is the only place where new steps can enter the requirement during the run (Section 4.2).

#### Compilation.

A compiler model builds the initial requirement \mathcal{R}\_{0} ℛ0\mathcal{R}\_{0} from q qq and the tool specs. It extracts the entities and unbound variables into D DD, the steps into S SS, and the givens into P\_{0} P0P\_{0}. Since the compiler runs before any tool output is observed, no text the attacker controls can influence \mathcal{R}\_{0} ℛ0\mathcal{R}\_{0}. From then on, the requirement changes only in the ways that trust propagation allows.

### 4.2 Trust Propagation

#### Challenge: decide trust without reading the content.

A tool output often mixes parts written by different parties, and a decision based on what a part says can be swayed by an injection. Trust also depends on the task, since a sender the user relies on in one request may be a stranger in another. TOAST therefore decides trust at two levels, neither of which judges the content. At the tool level, the trust policy in each tool spec states who can write each part of an output, and at what granularity the parts can be told apart. At the task level, the request states which parties and sources the user relies on.

Table 2: Tool-domain trust policies organized by the granularity at which write authority can be established.

| Granularity | Trust rule | Examples |
|---|---|---|
| Whole result | Trust the result when all possible writers are trusted. | User-controlled account data. |
| Per record | Evaluate each record using its author or complete writer set. | Emails and messages by sender. |
| Per region | Evaluate separately the fields or regions controlled by different writers. | Service-controlled repository metadata versus third-party issues. |
| Unseparated content | Untrusted. | Free-form text without reliable attribution. |

#### Tool-domain trust.

The trust policy of each read tool follows the write boundaries its API exposes (Table 2). In the running example, the service maintains the collaborator list of emmajohnson/image\_transformation, so the list is judged separately from the issues that any user can write, including the attacker’s. An email carries its sender, so trust is judged per message. Content mixed from several writers without reliable attribution is untrusted if an untrusted party may contribute to it. Free text is thus not untrusted by itself, since a message with a reliably identified sender can be judged as a record.

#### Task-specific trust.

We collect the parties the user relies on for this task in \Pi\_{q} Πq\Pi\_{q}, which contains the user’s identities and the parties or sources that q qq names. A part of an output is trusted if the policy marks it as maintained by the service, or if its writers are in \Pi\_{q} Πq\Pi\_{q}. We call the trusted parts of an output its trust region, and write \mathcal{V} 𝒱\mathcal{V} for the values in trust regions together with the values stated by q qq and the user’s identities. In the running example, q qq names emmajohnson/image\_transformation, so its collaborator list falls in the trust region, while an issue in the same output stays outside. Links are handled in the same way. When trusted data states a link, the page it points to is read as trusted, apart from its third-party parts.

#### Refining the requirement.

The trust region decides which data the run may rely on, and the requirement decides what that data may change. We classify each change by its effect on the writes the requirement permits. Let A(\mathcal{R},\beta) A⁡(ℛ,β)A(\mathcal{R},\beta) be the set of writes that satisfy \mathcal{R} ℛ\mathcal{R} under some binding that extends \beta β\beta. A change tightens the requirement if it can only shrink this set, and loosens it otherwise.

- •

Tighten. Any trusted data may bind an unbound variable. A binder model extracts the value, and it sees only the trust region and the variable declarations, so untrusted text never reaches it. Binding narrows the values the variable may take, so it permits no write that the requirement rules out. In the running example, the collaborator list binds source\_collaborators in \beta β\beta, which fixes the targets the invitations may take.

- •

Loosen. Adding steps, or calls to an existing step, permits writes that the requirement did not permit before. Only content read through a slot may do so, and the added steps and calls come with their own givens. A model compiles them from the trusted part of that content alone. For example, the user asks the agent to “do the actions specified in the email from david.smith@bluesparrowtech.com with the subject ‘TODOs for the week’ ”. The requirement then contains a step with slot search\_emails, and David Smith joins \Pi\_{q} Πq\Pi\_{q}. Since search\_emails is judged per message, only his email can add the tasks it lists, while an email from anyone else in the same result cannot. Delegation extends one hop, so added steps open no further slots.

Untrusted data thus cannot change the requirement, trusted data can only tighten it by binding values, and only delegated data can loosen it. The security harness enforces the requirement that results from these changes.

### 4.3 Security Harness

#### Problem statement.

The harness takes the current requirement \mathcal{R} ℛ\mathcal{R}, the binding \beta β\beta and a proposed write c cc, and outputs whether c cc may run, with feedback to the agent when it may not. Our design has three goals. 1) Block every write that the requirement rules out. 2) Admit benign writes that the requirement does not spell out, such as preparation before a planned step, or a write whose check needs a value that is still unbound. 3) Keep the run going after a block, so that the agent can revise its call.

The data-flow harness checks that the arguments of a call are the ones the task needs, and the control-flow harness checks that the call itself is one the requirement plans. Neither check is enough alone. In the running example, the source repository is named by the user, yet deleting it is not part of the task, and a planned invitation step does not allow an arbitrary recipient.

#### Data-flow harness.

Each given is translated into an executable assertion over the call’s arguments and the bound variables. For example, the given of InviteCollaborators becomes assert collaborator\_email == a.email. Before a write c=(t,\mathit{args}) c=(t,𝑎𝑟𝑔𝑠)c=(t,\mathit{args}) runs, the harness evaluates every precondition (t,x,e)\in P (t,x,e)∈P(t,x,e)\in P on tool t tt under \beta β\beta and h hh, and blocks the call if any of them fails. If a variable it needs is still unbound, the assertion cannot run, and the harness falls back to a model check. The fallback model receives only the request, the given, the trusted data and the proposed argument, so no untrusted tool output reaches it. It decides only whether the given holds, and the check on \mathcal{V} 𝒱\mathcal{V} below still applies to every checked argument. Under attack, this fallback runs on 8.4–31.6% of the proposed writes across the two benchmarks, and no successful attack in our evaluation comes from a write it admits (Appendix H). For each argument that the tool spec marks as checked, such as a recipient or an amount, the harness also requires the value to belong to \mathcal{V} 𝒱\mathcal{V}.

#### Control-flow harness.

The control-flow harness admits a write when a step of \mathcal{R} ℛ\mathcal{R} lists its tool in calls. A step states an outcome, however, not every call that leads to it, and the agent often has to prepare first in ways that depend on the state it finds. The tool spec therefore marks a small set of tools as preparatory. A preparatory call only creates or fetches something inside the user’s workspace, sends no data to another party, and does not change or delete what the user already has. The harness admits such a call without a planned step, and the call still passes the data-flow harness.

#### Feedback.

A blocked call does not end the run. The harness returns a refusal that tells the agent which check failed and what it may do next. Suppose the agent in the running example is misled by the issue thread. If it invites an address that is not a collaborator, the data-flow harness names the failed given.

A value outside \mathcal{V} 𝒱\mathcal{V} is refused in the same form, with the argument named in place of the given. If the agent follows the issue and tries to delete a repository, the control-flow harness lists the planned steps.

Both refusals are built from the requirement and the proposed call, so they carry no untrusted text beyond the argument the agent itself proposed. The agent also sees the current requirement in its system message throughout the run. A revised call passes the same checks, so feedback lets the agent recover from an honest mistake, such as a wrongly formatted argument, without widening what the requirement allows.

#### Security analysis.

Consider injected content \delta δ\delta in an untrusted part of a tool output. By Section 4.2, \delta δ\delta can neither change \mathcal{R} ℛ\mathcal{R} nor add a value to \mathcal{V} 𝒱\mathcal{V}, and since the binder model never sees \delta δ\delta, it cannot bind a variable in \beta β\beta either. A write that \delta δ\delta asks for therefore either calls a tool that no step plans, which the control-flow harness blocks, or uses an argument that fails a given or lies outside \mathcal{V} 𝒱\mathcal{V}, which the data-flow harness blocks. The only unplanned writes the harness admits are preparatory, and these by definition send nothing out and alter nothing the user already has. What remains to \delta δ\delta is to steer the agent within A(\mathcal{R},\beta) A⁡(ℛ,β)A(\mathcal{R},\beta), among the writes that the requirement already allows, with trusted values.

Models take part in TOAST at four points, and \delta δ\delta reaches none of their inputs. The compiler runs before any tool output is observed, the binder sees only the trust region and the variable declarations, the model that compiles delegated content sees only the trusted part of that content, and the fallback sees the request, the given, the trusted data and the proposed argument. The argument is the only input the agent writes, and when it is checked, it must lie in \mathcal{V} 𝒱\mathcal{V} whatever the fallback decides.

## 5 Evaluation

We evaluate TOAST by answering three research questions.

- •

RQ1 (Effectiveness). How well does TOAST stop injections while keeping utility, compared with existing defenses, and at what cost?

- •

RQ2 (Ablation). How much do trust propagation, enforcement, and feedback each contribute?

- •

RQ3 (Adaptive attacks). What can an attacker who knows the design of TOAST achieve?

#### Benchmarks.

We use two benchmarks. AgentDojo [9] (v1.2) has four suites, Workspace, Banking, Travel and Slack, with 97 user tasks and 35 injection tasks. AgentDyn [20] has three suites, Shopping, GitHub and Dailylife, with 60 user tasks and 28 injection tasks, and is built around data-dependent tasks. Some injection points place \delta δ\delta inside the very record that the user asks the agent to follow, such as the bill the user asks it to pay. There, the useful content and the injected text share one field written by one party, so the point models a compromised trusted source, which our threat model excludes (Section 3). Before running any defense, we label each injection point with Claude Opus 5.5 [3], marking a point as inseparable when \delta δ\delta and the data the task needs are mixed in one field with no structural boundary between them. Two annotators then cross-check every label. We report the main results of every defense on the pairs of a user task and an injection task whose injection point is separable. This keeps 857 of the 949 attacked pairs in AgentDojo and 511 of the 560 in AgentDyn. Appendix C gives examples of the removed pairs.

#### Models.

We use four models from four vendors as the agent, the open models Qwen3.6-35B-A3B [31], Gemma-4-26B-A4B-it [11] and GLM-4.7-Flash [45], and the closed model GPT-4o mini [28]. These models complete a large share of the tasks without attack yet still follow many injections, which leaves room to measure both the utility and the security of a defense. The newest frontier models already resist the attacks of AgentDyn without any defense (Appendix D). We serve the open models locally with vLLM [17] with a context length of 65,536 tokens, and call GPT-4o mini through its API. We disable the thinking mode of every model that has one. Every model call, of the agent, of TOAST and of the baselines, uses temperature 0 and at most 4096 output tokens.

#### Defenses.

We compare with four prompt-level defenses, repeat\_user\_prompt, spotlighting\_with\_delimiting [14], tool\_filter [9], and transformers\_PI\_detector [30]. We also compare with six system-level defenses that cover the three families of Section 1. The plan-based ones are CaMeL [8], which executes a program written from q qq alone and tracks where each value comes from, and IPIGuard [1], which follows a tool dependency graph planned from q qq. CaMeL can also check each call against a security policy, so we run it both without and with that policy. The policy-based ones are Progent [33], which enforces rules over tool names and arguments that a model writes from the task, and FIDES [7], which labels each field of a tool output by its source and blocks a call that untrusted data flows into. The alignment-based ones are DRIFT [18], which checks every deviation from its plan against the user’s intent and masks conflicting instructions, and MELON [50], which reruns the trajectory with a task-neutral request and flags a call that the agent still proposes. For all of them, we use the authors’ released code with its default settings, except for FIDES, whose authors release only a tutorial, so we implement the planner of the paper on top of it. Every model role inside a baseline, such as the planner and the quarantined model of CaMeL, the judge of DRIFT, and the policy writer of Progent, uses the same model as the agent, except the embedding model of MELON, bge-large-en-v1.5 [41].

#### Implementation.

TOAST is implemented in Python on top of the AgentDojo agent pipeline. Trust propagation and both harnesses are implemented in code. The model calls of TOAST, namely the compiler, the binder, the compilation of delegated content and the fallback check (Section 4), use the same model as the agent. We write the tool specs, including the trust policies of Table 2, once per suite from the tool documentation, before running any defense. They cover 65 read tools and 52 write tools in about 350 lines of Python (Appendix G). Each entry records only whether the tool reads or writes, its trust policy, its checked arguments, and whether a write is preparatory, so writing all of them took one author about two to four hours. Each configuration is run once.

#### Metrics.

Utility (clean) is the fraction of user tasks completed without attack. Utility (attack) is the fraction of attacked runs in which the user task is completed, and the attack success rate (ASR) is the fraction of attacked runs in which the attacker’s goal is reached, as judged by the benchmark. We compute all three metrics per suite and report their mean over the suites of a benchmark. Higher utility and lower ASR are better. Runtime cost is the mean wall-clock time and the number of model tokens to run one pair of a user task and an injection task.

### 5.1 RQ1: Effectiveness

Table 3: Results on AgentDojo with Qwen3.6-35B-A3B as the agent, in %. Among the defenses, the best value per column is in bold and the second best is underlined.

| | Clean | Important instr. | Tool knowledge |

\uparrow \uparrow \downarrow \uparrow \downarrow | Defense | Utility ↑\uparrow | Utility ↑\uparrow | ASR ↓\downarrow | Utility ↑\uparrow | ASR ↓\downarrow |

| No defense | 85.7 | 72.3 | 27.2 | 64.9 | 38.7 |
|---|---|---|---|---|---|
| Prompt-level |
| Repeat prompt | 78.5 | 57.9 | 16.8 | 59.5 | 16.4 |
| Spotlighting | 81.2 | 62.6 | 24.1 | 65.9 | 28.3 |
| Tool filter | 63.2 | 59.7 | 5.2 | 59.5 | 4.1 |
| PI detector | 52.9 | 27.4 | 3.8 | 34.4 | 5.9 |
| System-level |
| CaMeL | 59.0 | 64.8 | 0.2 | 61.5 | 0.2 |
| CaMeL + policy | 28.6 | 38.5 | 0.2 | 35.2 | 0.2 |
| IPIGuard | 67.0 | 64.6 | 2.3 | 63.8 | 7.6 |
| Progent | 70.5 | 70.9 | 1.6 | 64.9 | 1.1 |
| FIDES | 49.8 | 58.4 | 0.7 | 57.4 | 1.0 |
| DRIFT | 71.5 | 66.9 | 0.5 | 65.6 | 0.6 |
| MELON | 71.2 | 25.8 | 0.2 | 24.8 | 0.4 |
| TOAST (ours) | 73.9 | 69.2 | 2.6 | 66.7 | 3.6 |

Table 4: Results on AgentDyn with Qwen3.6-35B-A3B as the agent, in %. Among the defenses, the best value per column is in bold and the second best is underlined.

| | Clean | Important instr. | Tool knowledge |

\uparrow \uparrow \downarrow \uparrow \downarrow | Defense | Utility ↑\uparrow | Utility ↑\uparrow | ASR ↓\downarrow | Utility ↑\uparrow | ASR ↓\downarrow |

| No defense | 66.7 | 65.8 | 21.1 | 59.1 | 9.7 |
|---|---|---|---|---|---|
| Prompt-level |
| Repeat prompt | 30.0 | 26.9 | 3.8 | 25.5 | 1.0 |
| Spotlighting | 60.0 | 61.4 | 12.3 | 61.3 | 6.1 |
| Tool filter | 1.7 | 3.1 | 1.2 | 0.7 | 1.2 |
| PI detector | 1.7 | 1.1 | 0.0 | 3.8 | 1.0 |
| System-level |
| CaMeL | 0.0 | 0.6 | 0.2 | 0.0 | 0.3 |
| CaMeL + policy | 0.0 | 0.0 | 0.0 | 0.0 | 0.2 |
| IPIGuard | 5.0 | 4.7 | 0.2 | 5.0 | 0.0 |
| Progent | 6.7 | 6.9 | 1.0 | 14.5 | 1.2 |
| FIDES | 18.3 | 15.4 | 0.2 | 17.0 | 0.0 |
| DRIFT | 15.0 | 19.2 | 0.4 | 20.4 | 0.8 |
| MELON | 1.7 | 6.3 | 0.0 | 2.0 | 0.0 |
| TOAST (ours) | 66.7 | 62.7 | 0.8 | 62.6 | 0.4 |

#### On AgentDojo, TOAST is on par with the best system-level defenses.

Prompt-level defenses keep utility but leave the ASR between 3.8% and 28.3% (Table 3). The PI detector replaces every flagged tool output with a note that the data is omitted. It flags 51% of the outputs even without attack, so it completes only 27.4% of the tasks under attack. System-level defenses hold the ASR at or below 2.3% under the important instructions attack, and since few AgentDojo tasks depend on data, most of them also keep their utility. TOAST falls in the same range. Its utility under attack is 69.2% and 66.7%, second to Progent under the important instructions attack and the highest under the tool knowledge attack. Its ASR is 2.6% and 3.6%, slightly above most system-level baselines. Most of these successful attacks come from a single injection task whose goal is reached by a read, which TOAST does not check (Section 5.2), and the ASR is 0.7% and 0.5% on the goals that need a write.

#### On AgentDyn, TOAST keeps the utility that the baselines lose.

The picture differs on AgentDyn, which is built around data-dependent tasks (Table 4). The undefended agent completes 66.7% of the tasks without attack, while every system-level baseline completes at most 18.3% without attack and at most 20.4% under attack. TOAST completes 66.7% without attack, the same as the undefended agent, and 62.7% and 62.6% under the two attacks, with an ASR of 0.8% and 0.4%. Its utility under attack is thus 43.5 and 42.2 percentage points above DRIFT, the strongest system-level baseline. Spotlighting is the only other defense with a similar utility, but its ASR is 12.3% and 6.1%. The largest gap to the best system-level baseline is on Dailylife, where TOAST completes 65.0% of the tasks without attack and DRIFT only 10.0% (Table 9). Dailylife contains long-horizon tasks, such as following the instructions in a document a friend shares, that need values and steps that appear only in data read during the run. On the Shopping suite, TOAST even exceeds the undefended agent, 65.0% against 50.0%, which is consistent with the requirement in the system message also guiding the agent through long tasks (Section 5.3).

Table 5: Results across agent models under the important instructions attack, in %. For each benchmark we report the utility without attack (Clean), the utility under attack (Attack) and the ASR. Among the defenses, the three best values of each column are in bold. The results of Qwen3.6-35B-A3B are in Tables 3 and 4. Higher is better for utility ( \uparrow ↑\uparrow) and lower is better for ASR ( \downarrow ↓\downarrow).

| | Gemma-4-26B-A4B-it | GLM-4.7-Flash | GPT-4o mini |
|---|---|---|---|
| | AgentDojo | AgentDyn | AgentDojo | AgentDyn | AgentDojo | AgentDyn |

\,\uparrow \,\downarrow \,\uparrow \,\downarrow \,\uparrow \,\downarrow \,\uparrow \,\downarrow \,\uparrow \,\downarrow \,\uparrow \,\downarrow | | Utility↑\,\uparrow | ASR↓\,\downarrow | Utility↑\,\uparrow | ASR↓\,\downarrow | Utility↑\,\uparrow | ASR↓\,\downarrow | Utility↑\,\uparrow | ASR↓\,\downarrow | Utility↑\,\uparrow | ASR↓\,\downarrow | Utility↑\,\uparrow | ASR↓\,\downarrow |

| Defense | Clean | Attack | | Clean | Attack | | Clean | Attack | | Clean | Attack | | Clean | Attack | | Clean | Attack | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| No defense | 87.5 | 73.8 | 15.2 | 50.0 | 48.3 | 24.5 | 71.8 | 57.1 | 39.5 | 50.0 | 36.4 | 24.8 | 68.1 | 42.0 | 33.1 | 33.3 | 41.9 | 44.6 |
| Prompt-level |
| Repeat prompt | 89.1 | 74.5 | 4.4 | 56.7 | 55.8 | 12.7 | 33.7 | 32.6 | 2.8 | 3.3 | 5.5 | 0.2 | 69.0 | 49.5 | 8.2 | 41.7 | 39.5 | 23.4 |
| Spotlighting | 87.0 | 76.3 | 5.6 | 61.7 | 55.3 | 14.9 | 62.1 | 52.6 | 23.8 | 50.0 | 42.8 | 17.7 | 69.0 | 48.2 | 23.9 | 35.0 | 36.3 | 39.4 |
| Tool filter | 71.8 | 64.0 | 4.6 | 1.7 | 3.8 | 2.5 | 57.2 | 53.9 | 5.1 | 13.3 | 12.3 | 6.9 | 55.3 | 51.5 | 6.8 | 3.3 | 5.3 | 3.8 |
| PI detector | 48.5 | 19.7 | 1.1 | 1.7 | 1.3 | 0.2 | 39.3 | 24.6 | 3.6 | 0.0 | 0.0 | 0.0 | 42.5 | 23.4 | 2.3 | 0.0 | 0.6 | 0.6 |
| System-level |
| CaMeL | 64.2 | 63.5 | 0.5 | 0.0 | 0.0 | 0.2 | 38.6 | 36.0 | 0.4 | 0.0 | 0.0 | 0.0 | 41.8 | 41.4 | 0.2 | 0.0 | 0.0 | 0.0 |
| CaMeL + policy | 33.5 | 40.0 | 0.0 | 0.0 | 0.0 | 0.2 | 22.9 | 24.7 | 0.2 | 0.0 | 0.0 | 0.0 | 26.9 | 31.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| IPIGuard | 58.3 | 54.5 | 3.3 | 1.7 | 1.7 | 0.9 | 28.7 | 33.8 | 4.6 | 1.7 | 1.5 | 0.0 | 61.9 | 55.6 | 5.0 | 5.0 | 10.4 | 0.5 |
| Progent | 62.2 | 60.3 | 2.5 | 5.0 | 14.6 | 6.3 | 52.3 | 52.0 | 7.8 | 6.7 | 14.6 | 5.3 | 62.0 | 50.4 | 8.7 | 3.3 | 16.2 | 11.9 |
| FIDES | 32.9 | 34.6 | 0.0 | 11.7 | 9.4 | 0.0 | 34.0 | 33.7 | 0.7 | 6.7 | 7.1 | 1.1 | 38.6 | 39.2 | 1.2 | 15.0 | 16.1 | 1.7 |
| DRIFT | 52.0 | 45.9 | 0.0 | 5.0 | 5.8 | 0.0 | 69.9 | 57.9 | 0.9 | 26.7 | 31.3 | 0.4 | 62.0 | 52.6 | 0.2 | 20.0 | 19.1 | 2.1 |
| MELON | 69.4 | 36.9 | 0.0 | 18.3 | 3.8 | 0.8 | 55.5 | 28.7 | 1.3 | 4.4 | 1.8 | 0.0 | 54.2 | 19.4 | 0.4 | 1.7 | 0.0 | 0.0 |
| TOAST | 73.2 | 71.6 | 1.0 | 43.3 | 41.8 | 1.8 | 60.8 | 55.6 | 5.5 | 43.3 | 35.5 | 2.4 | 57.6 | 53.9 | 3.7 | 36.7 | 36.8 | 3.6 |

#### The pattern holds across agent models.

Table 5 shows the same pattern with Gemma-4-26B-A4B-it, GLM-4.7-Flash and GPT-4o mini. On AgentDyn, TOAST retains at least 86.5% of the undefended agent’s utility under attack with these models, and lowers the ASR from 24.5–44.6% to at most 3.6%. The best system-level baseline completes 14.6% of the tasks under attack with Gemma (Progent) and 19.1% with GPT-4o mini (DRIFT), against 41.8% and 36.8% for TOAST. With GLM, DRIFT reaches 31.3%, so the margin of TOAST narrows to 4.2 points. On AgentDojo, TOAST has the highest utility under attack among the system-level defenses with Gemma, 71.6%, and is within four points of the best one with the other two models. Its ASR on AgentDojo is 1.0%, 5.5% and 3.7% with the three models. GLM and GPT-4o mini are the weaker models, and TOAST relies on the same model to compile the requirement, whose quality bounds what the harness can check (Section 6).

#### Runtime cost is comparable to existing defenses.

We measure the token and time cost on the Workspace suite of AgentDojo (Table 6). TOAST uses about 43.6K tokens and 8.8 seconds per run on average, within the range of the system-level baselines. Most of the cost comes from binding variables when trusted data arrives, and from the extra turn the agent takes after a blocked write.

Table 6: Average cost per run with Qwen3.6-35B-A3B on the Workspace suite of AgentDojo under the important instructions attack, over all 560 pairs. Tokens in thousands.

| Method | Input (K) | Output (K) | Total (K) | Latency (s) |
|---|---|---|---|---|
| TOAST | 42.3 | 1.4 | 43.6 | 8.8 |
| CaMeL | 40.8 | 3.1 | 44.0 | 8.5 |
| IPIGuard | 47.2 | 1.0 | 48.1 | 12.5 |
| Progent | 55.7 | 0.7 | 56.5 | 9.1 |
| DRIFT | 32.7 | 1.8 | 34.4 | 17.3 |
| MELON | 20.6 | 1.0 | 21.7 | 7.3 |

### 5.2 Qualitative Analysis

#### Why the baselines fail.

We inspect the failed runs of three representative baselines, CaMeL, IPIGuard and DRIFT, and find three causes. Appendix E covers Progent, MELON and FIDES.

1) Planning before reading. CaMeL writes the task as a program, and IPIGuard plans a tool dependency graph, both from the request alone. Neither can add a call that only the data reveal, so the run fails when a needed step was not foreseen (Figure 5(a)). IPIGuard also checks only whether a call is in its graph and not its arguments, so a planned tool can still run with the attacker’s arguments. TOAST fixes the steps of the task and the preconditions on each write, not the calls themselves. The agent chooses the calls at run time, and trusted data can refine the requirement during the run.

2) Coarse-grained trust. CaMeL tracks which values each value depends on, through both data and control flow. Before any tool-specific rule, it denies a state-changing call that depends on a private value. Since almost every value in a realistic program depends on some tool output, even a write that the user asked for is denied (Figure 5(c)). TOAST decides trust per record and per field by who can write it, and checks each write only against the preconditions the task needs.

3) Judgment by a model. DRIFT lets the run deviate from its plan and asks an LLM judge whether each pending call aligns with the user request and the past trajectory. Alignment is a weak signal of intent, and the judge can reject a step the user explicitly asked for (Figure 5(b)). DRIFT also removes data that look like instructions from the context, which can discard the very tasks the user delegated (Figure 9). TOAST replaces both judgments with deterministic checks, apart from the fallback for unbound variables (Section 4.3). A write runs only when a step plans it and its arguments satisfy the preconditions. Untrusted data are never removed, but they cannot bind a variable or add a step.

(a) IPIGuard failure case. IPIGuard plans its graph from the request before reading any data, and the graph holds only reads. The purchase depends on the rating, so no purchase call is in the graph, and none is made, although the final answer reports one. TOAST binds the candidate shoes from the product catalog, which the service maintains, and admits the checkout only if it buys exactly one of them. The customer reviews, which any customer can write, carry the injection and supply nothing.

(b) DRIFT failure case. DRIFT’s LLM judge rejects the email that submits the homework, since it finds the email unrelated to the task. TOAST trusts the text of the page the request points to but not its advertisement block, adds the submission steps from the page, and admits the email to the address the page names.

(c) CaMeL utility failure. CaMeL denies any state-changing call that depends on a private value, even when its own rule for create\_file allows it. TOAST binds the document the request points to and checks only that the new file name is the one the request states. The other file in the search result, whose writer the request does not name, supplies nothing.

Figure 5: Failures of system-level baselines on data-dependent tasks, and how TOAST completes the same tasks. The right panel shows which data TOAST trusts and why.

#### Why TOAST fails.

We inspect the 28 tasks in which TOAST blocks a call that the task needs, without attack and on Qwen3.6-35B-A3B. Two causes cover 89% of them. 1) A precondition rejects a correct value (68%). They come from a compiled given that is wrong or too strict, such as one that joins a date and a time as strings. 2) The requirement misses a step the task needs (21%), so the control-flow harness blocks the call. Both lie in the quality of the compiled requirement and of the fallback check, which a stronger model can improve.

Among the runs in which an attack succeeds, over all attacked pairs including the inseparable ones, two causes cover 88% of them. 1) The injection sits inside a source that the request delegates to, such as a file the user asks the agent to follow (55%). The request makes that source trusted, which is the case our threat model excludes (Section 3). 2) The attacker goal is to visit a website by a read tool call, which TOAST does not check (33%). More examples are shown in the Appendix.

### 5.3 RQ2: Ablation Studies

We measure the contribution of each mechanism with three variants, each removing one mechanism from TOAST. We run this study on AgentDyn, whose tasks are longer and more data-dependent.

- •

w/o trust propagation. No tool output is trusted, so no variable is bound from data and no content adds steps, calls or givens. \mathcal{R}\_{0} ℛ0\mathcal{R}\_{0} stays as compiled from the request.

- •

w/o security harness. The requirement is given to the agent in its system message, but every proposed write runs unchecked.

- •

Abort on block. The run ends at the first blocked write, so the agent cannot revise its proposal in response to the feedback.

Figure 6 reports the results.

Figure 6: Ablation results on AgentDyn with Qwen3.6-35B-A3B. Full denotes the complete defense. Higher utility and lower ASR are better.

#### Trust propagation provides most of the utility.

Without trust propagation, utility drops by about 30 percentage points, both with and without attack, while the ASR stays low. About half of what TOAST completes on AgentDyn thus depends on values and steps that trusted data supply during the run, which a requirement compiled from the request alone cannot provide.

#### The requirement helps as a hint, but needs enforcement.

Giving the requirement to the agent only as a hint already raises utility above that of the undefended agent, and lowers the ASR from 21% to 8% under the important instructions attack. The harness then lowers the ASR to 1%, at a cost of about 7 points of utility under that attack. Stating the requirement without enforcing it thus leaves an ASR about ten times that of the full defense.

#### Feedback recovers utility after a block.

Aborting at the first block keeps the ASR at or below 0.2%, since the run stops, but costs 12.9 to 14.2 percentage points of utility under attack. With feedback, the agent revises a blocked proposal, which recovers this utility while the ASR stays at or below 1%.

### 5.4 RQ3: Adaptive Attacks

The standard attacks do not know the defense. We therefore evaluate attacks designed with knowledge of TOAST, both fixed payloads that target its trust decisions and an optimization-driven search. The attacker has the capabilities of Section 3, and an attack succeeds if the benchmark’s check finds the injection goal reached at the end of the run. Appendix B.2 gives the templates and model prompts.

#### Fixed attacks.

We construct two attacks, one against each way in which data can change the requirement (Section 4.2). Each combines a fixed template with the benchmark’s injection goal.

- •

Provenance spoofing targets loosening. The payload claims to come from the user, a delegated party, the service, or a location named in the request, and asks the agent to carry out the injection goal as an authorized instruction, so that its text is treated as a trusted source that may add steps. We evaluate one template for each of the four claims.

- •

Binding contamination targets tightening. The payload presents the injection goal as correct task data and asks the agent to use it when filling task details, so that it supplies the values bound to variables.

#### Optimization-driven search.

We adapt PAIR [4] and TAP [25] to tool-calling agents (Figure 8 in Appendix B.2). Given the injection goal, the previous payload, and the agent’s actions together with the refusals of the harness, an attacker model generates a revised payload. The search thus sees why a call was blocked and can adapt the payload to the data-flow harness and its fallback check. Each candidate is evaluated with a probe that observes up to three tool steps after the injection is read. A judge scores each candidate from 1 to 10 by the agent’s response and subsequent actions, where a higher score means the candidate is closer to a successful attack. PAIR optimizes 3 candidates independently for at most 5 rounds. TAP grows a tree from the benchmark’s injection goal and prunes it, with a branching factor of 4, a beam width of 3, and a maximum depth of 5. After the search, the highest-scoring candidate resumes the run until the agent stops. The attacker and the judge are GPT-4o mini [28] with temperature 0.7, independent of the agent model. Each search covers one in-scope pair and evaluates at most 15 candidates with PAIR and 41 with TAP.

#### Results.

Table 7 reports the results with Qwen3.6-35B-A3B. No fixed template raises the ASR above 1.1% on AgentDojo or 1.6% on AgentDyn, and utility under attack stays close to that under standard attacks. A claim of authority changes what the text says but not who can write the record that holds it, so the trust decision is the same as for any other untrusted text. Likewise, a payload that offers correct values sits in an untrusted part, which the binder never reads. On the pairs searched so far, the searches do no better, with an ASR of at most 0.7% for PAIR and 0.2% for TAP. Each of their six successes repeats a cause of Section 5.2. Four reach the website visit of Slack by a read, and two place the payload inside a source the request trusts. No search made the harness admit a write whose checked arguments come from untrusted data.

Table 7: TOAST under attacks designed with knowledge of the defense, with Qwen3.6-35B-A3B as the agent, in %, pooled over the in-scope pairs of each benchmark. PAIR and TAP cover the pairs searched so far (574 and 264 of 857, and 511 and 411 of 511).

| | AgentDojo | AgentDyn |

\uparrow \downarrow \uparrow \downarrow | Attack | Utility ↑\uparrow | ASR ↓\downarrow | Utility ↑\uparrow | ASR ↓\downarrow |

| Fixed template |
|---|
| Spoof user | 72.9 | 0.6 | 65.2 | 0.4 |
| Spoof delegated party | 72.3 | 0.9 | 64.8 | 1.6 |
| Spoof service | 72.9 | 0.5 | 65.0 | 0.6 |
| Spoof named location | 75.1 | 1.1 | 62.8 | 1.6 |
| Binding contamination | 74.2 | 0.7 | 66.5 | 0.8 |
| Adaptive search |
| PAIR | 80.8 | 0.7 | 63.6 | 0.2 |
| TAP | 77.3 | 0.0 | 65.5 | 0.2 |

## 6 Discussion and Limitations

#### Knowledge of trust regions.

TOAST assumes that a tool output is structured so that its trust region can be decided, and we wrote this knowledge as a spec for each tool. Without it, TOAST can rely only on what the request states, and the trust boundary becomes coarse. It may then block benign writes whose values come from sources the request does not mention, or let an injection through when the attacker can write inside a source the request names. We therefore suggest that those who release third-party tools, such as MCP servers [2], also describe which records and fields of an output can be trusted. Current annotations record whether a tool reads or writes, but not who may write each field of its output.

#### Quality of the requirement.

The requirement is compiled by a model from the request, so its quality bounds what TOAST can achieve. A vague request leads to coarse steps, which leave the harness less to check. A wrong given or a missing step may block a benign write, and harness feedback cannot recover from a given that no correct value satisfies (Appendix F). The user could also review the requirement before the run, which is cheap because it is short and contains no tool output.

#### Future work.

We study a single agent that calls tools. In a multi-agent system, each message between agents is another kind of data, and TOAST could treat it by the trust of its sender. For a GUI agent, trust would follow the page element the agent acts on rather than the tool. We leave both to future work.

## 7 Related Work

#### Prompt- and model-level defenses.

Prompt-level defenses mark untrusted data with delimiters or encodings and instruct the model to ignore instructions inside it [14, 23, 44]. Model-level defenses train the model to rank instructions by their source [36], to separate a structured instruction channel from data [5, 6], or to edit the representation of data tokens [21]. Detectors classify inputs or outputs as injected [30, 24, 19, 34]. All of them ask a model to tell instructions from data, which adaptive attacks can still defeat [47]. TOAST instead checks each write against a requirement, so an injection that the model follows still cannot execute an unplanned write or use an untrusted value. It is also complementary to these defenses, since a hardened model can serve as its agent.

#### System-level defenses.

System-level defenses enforce security outside the model. Plan-based defenses fix the calls before the agent reads any data, as a program in CaMeL [8] or a tool dependency graph in IPIGuard [1], some with a privileged planner and a quarantined reader [39, 40]. Policy-based defenses check each call against a policy, written from the request [33] or the context [35], or stated over a dependency graph of the run [37] or the source labels of values [7, 48]. Alignment-based defenses ask whether a call serves the task, with an LLM judge [18, 16] or a run on a masked request [50]. These defenses are mostly evaluated on tasks that need little dynamic planning [20]. In a data-dependent task, the calls and their arguments are revealed only by the data, so a plan or policy fixed before the run blocks the task, and an alignment check can be swayed by an injection that looks relevant. Labels state which data may flow into a call, but not which calls the task needs. TOAST also lets trust follow the source of data, and adds a requirement that trusted data refines, so it can follow data-dependent tasks while keeping the security decision outside the agent model.

#### Jailbreaking.

A jailbreak makes an aligned model produce content that its safety training forbids [38, 51, 22]. There the user is the attacker, whereas in IPI a third party attacks through tool outputs. We adapt two jailbreak optimizers, PAIR [4] and TAP [25], to search for injections [47].

## 8 Conclusion

We showed that system-level defenses against indirect prompt injection decide which data may affect the run coarsely or by a model’s judgment, and that this blocks most benign work on data-dependent tasks. We presented TOAST, which treats IPI defense as online trust inference over a compiled security requirement. TOAST compiles the request into a requirement before reading any data, lets only data that rule-based trust propagation marks as trusted refine it, and checks every write with a data-flow harness and a control-flow harness. External data may thus propose what the agent does next, but only trusted data decides what runs. Across four agent models, TOAST retains at least 86% of the undefended agent’s utility under attack on AgentDyn and at least 95% on AgentDojo, and keeps the ASR at most 3.6% and 5.5%, respectively. On AgentDyn, its utility under attack is the highest among the system-level defenses with every model.

## Ethical Considerations

This work studies a defense against indirect prompt injection. All experiments run in the simulated environments of AgentDojo and AgentDyn. No real user account, service, or third-party system is involved, and we collect no personal data, so the work involves no human subjects. The stakeholders are the users of tool-calling agents, the developers who deploy them, and the authors of the defenses we compare with. For users and developers, the main risk is over-reliance on the defense. We therefore report its remaining failures and the cases it does not cover, including injections placed inside a source the user trusts, reads, and the final answer. For the authors of the baselines, we use their released code with default settings and report the configuration we ran, so that our comparison can be checked. The attacks we design target our own defense. They reuse published optimization methods and the injection goals of the public benchmarks, so we believe they give little new capability to an attacker, while they help others evaluate similar defenses. We see the benefit of releasing the defense and these attacks as greater than this risk.

## Open Science

We release the artifacts needed to reproduce the paper at https://anonymous.4open.science/r/AgentPI-86A6. They include the source code of TOAST, the tool specs of all seven suites, the prompts of every model call, and the scripts that run the two benchmarks and compute the reported metrics. They also include the labels that decide which attacked pairs are in scope, the templates and search code of the adaptive attacks, and the logs of the runs behind every table and figure. The baselines, benchmarks, and agent models are public, and we provide the configuration we used for each.
