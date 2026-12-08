# 原文存档｜Alibaba Cloud DMS: An Agent-Native Gateway for Database Access Governance

> 来源：arXiv 2612.10717　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.10717
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

AI agents increasingly query and modify enterprise databases, requiring access governance across context retrieval, SQL verification, and execution.
Existing tools enforce permissions or block unsafe requests, but typically do not guide an agent’s next step when policies restrict an operation, recheck policies after confirmation or approval, or report runtime data and resource restrictions in a structured form.
We present an extension to Alibaba Cloud Data Management Service (DMS) that governs database access by AI agents across four stages: agent authentication, safe generation, the SQL verification cycle, and safe execution.
DMS first authenticates the agent and resolves the permissions of the user bound to the request, then exposes only authorized schema metadata, business knowledge from DataWiki, and applicable policy hints for SQL generation.
For each submitted SQL operation, the gateway checks syntax, execution plans, permissions, and governance rules, returning one of four actions: Allow permits execution, Ask requests confirmation from the agent, Approve routes the operation to a designated approver, and Deny rejects it.
Structured Governance Signals identify triggered rules and recommended actions so the agent can confirm intent, await approval, request missing privileges, or revise and resubmit SQL.
After confirmation or approval, DMS rechecks the permissions and rules in force before execution; during execution, it enforces resource limits, masks sensitive results, and reports these runtime modifications via Governance Signals.
Deployed on Alibaba Cloud, DMS governs more than 12,000 registered agents within Alibaba Group.
Across 3,000 production records and 3,000 controlled test statements, DMS classifies immediate execution eligibility with 99.62% accuracy (versus 95.28% for the strongest baseline, ProxySQL), while DataWiki reduces mean discovery calls by 52.4% and read-only throughput reaches 92.87% of direct MySQL at 128 threads.

#### Key words and phrases:

### 1. INTRODUCTION

AI agents increasingly provision databases and submit SQL queries and schema changes, taking on tasks that people have traditionally initiated in enterprise data systems.
In a 2025 survey, 23% of respondents said their organizations were expanding the use of AI agents in at least one business function, and a further 39% reported experimentation Singla et al. (2025).
Databricks reported that AI agents accounted for 80% of databases provisioned on Neon Marwah et al. (2026).
Supabase reported roughly four million new databases per month and attributed 70% of new databases to agents or other AI tools Supabase (2026).
When agents submit SQL against existing production databases, a gateway that mediates these requests can identify the caller and check the operation before it reaches the database.
If policy restricts an operation, the agent needs to know whether to revise it, confirm its intent, or seek approval.

Consider an agent asked to widen the address column in a production orders table to support international shipping addresses.
The user on whose behalf the agent acts lacks the required schema-change privilege.
Even after the user receives a temporary grant, the site’s policy requires a designated approver to authorize changes to columns containing personal information.
The agent needs to distinguish between a missing privilege and an approval requirement.
The gateway must check the change again against the permissions and rules in force at execution time.

We present an extension to Alibaba Cloud’s Data Management Service (DMS) that governs database access by AI agents across four stages: agent authentication, safe generation, the SQL verification cycle, and safe execution.
First, the platform must distinguish the agent from the user, determine whose permissions apply to each request, and record which agent submitted each operation and whose permissions governed the request Christodorescu et al. (2026); Li et al. (2025).
Second, while agents require schema and business context to generate accurate SQL Gao et al. (2023); Pourreza and Rafiei (2023); Pourreza et al. (2025), the gateway must expose only the context that the request’s execution identity is authorized to access Bertino and Sandhu (2005).
Third, the platform must check the SQL operation type, referenced objects, data sensitivity, and business constraints to determine whether the operation is eligible for immediate execution.
Fourth, when an operation requires revision, confirmation, or approval, feedback
must explain the reason for the restriction and identify the next action.
Finally, the gateway must enforce query timeouts and submission-rate limits to protect database availability from anomalous workloads Wang et al. (2026).
A survey of 227 practitioners (Section 3.1) corroborates these needs: 99% cited accidental data modification as a primary concern, over 65% expressed concern about distinguishing an agent’s actions from its owner’s, and 35% cited inflexible approval workflows whose overhead often exceeds operational risk.

Database tools, access proxies, and data platforms enforce access policies at different points in a request.
In Google MCP Toolbox for Databases, tool configuration and database permissions determine which operations an agent can invoke Google (n.d.).
Immuta Agentic Data Access manages permissions for agents acting on behalf of users and for autonomous agents, while StrongDM combines access proxying with contextual policies, approval requirements, and database action restrictions Immuta (n.d.); StrongDM (n.d.).
Snowflake integrates agent identification, access attribution, and privilege limits into its data platform Snowflake (n.d.).
Databricks service policies check AI service requests and responses, provide structured decision feedback, and support approval of Model Context Protocol (MCP) requests Databricks (2026).
SecureMCP combines object authorization and SQL checks before database execution Kim et al. (2026).
These systems decide whether a request may proceed, but leave three things open for SQL submitted by agents.
First, decisions are made on service requests, not on SQL-level attributes such as affected rows, column sensitivity, and change windows.
Second, a simple non-allow decision ends the interaction: the agent is not told what to change, and a confirmed or approved operation is not rechecked against the permissions and rules in force when it finally runs.
Third, the decision point is separate from execution, so timeouts, row limits, and masking are not reported back to the agent in a form it can act on.

To address these requirements, we extended DMS to govern database access by agents.
The gateway mediates requests between agents and databases in four stages (Figure 1).
The gateway authenticates the agent and identifies the user whose permissions apply to the request.
DMS exposes the schema metadata and DataWiki knowledge that the execution identity may access, along with applicable policy constraints.
The agent then generates and submits SQL.
The gateway tests the submitted SQL in a schema-matched environment and checks the operation against current permissions and business rules.
An execution engine runs permitted operations synchronously or through an asynchronous workflow.
Feedback connects these stages so that the agent can obtain more context, revise SQL, and repeat verification.
The gateway accepts requests through MCP Model Context Protocol (2025), a REST API, and a command-line interface (CLI).

To support this interaction, verification explains both the decision and what the agent can do next.
DMS selects the applicable rules from a library of more than 400 rules across database engines.
The resulting action is Allow, Ask, Approve, or Deny, indicating direct execution, confirmation, approval, or rejection.
Ask requests confirmation from the agent, which consults the user when the intent or scope is unclear.
Approve sends the operation to a designated approver, and Deny rejects it.
Structured Governance Signals explain restrictions and identify actions the agent can take, such as requesting a missing privilege or revising the SQL.
The gateway rechecks permissions and rules after confirmation or approval and verifies every revised statement.
During execution, the engine applies resource limits and reports whether it limited the rows returned or masked sensitive values.

DMS currently has more than 12,000 registered agents within Alibaba Group.
The registration statistics and production SQL records used in this paper cover the most recent six months.
We evaluated DMS on 3,000 sampled production records and 1,500 pairs of statements labeled restricted or permitted under the test policy.
Binary decision accuracy is 99.23% on production SQL and 100% on the risk set, while DataWiki reduces the mean number of discovery tool calls by 52.4%.
In the read-only load test, the 48-vCPU gateway with masking disabled reached 92.87% of direct MySQL throughput at 128 concurrent threads.
The experiments also demonstrate feedback-guided SQL repair and protection during timeout enforcement, rate limiting, and recovery.

This paper makes four contributions.
First, we identify five requirements for governing agent database access, covering identity, context, SQL checks, feedback, and runtime controls, based on production use and a survey of 227 practitioners.
Second, we design and implement a four-stage governance gateway for production databases, explaining how its stages share the execution identity, control context access, and connect verification results to execution protection and auditing.
Third, we introduce an interaction mechanism that combines four actions with Governance Signals to turn rule-check results into concrete next steps, supporting confirmation, approval requests, SQL revision, and resubmission.
Fourth, we evaluate the deployed system’s SQL blocking accuracy, feedback-guided repair, DataWiki retrieval efficiency, runtime protection, and query throughput and latency.

### 2. BACKGROUND AND RELATED WORK

Figure 1. The four-stage DMS pipeline. Agents retrieve context, submit operations, and receive feedback through the gateway. They can retrieve more context or revise SQL for verification, and allowed operations proceed to execution.

DMS connects agent authentication, safe generation, SQL verification cycle, and safe execution. Authentication establishes the execution identity and permissions. DataWiki and metadata retrieval provide context for SQL generation. Verification returns Allow, Ask, Approve, or Deny with Governance Signals. Agents can retrieve more context and resubmit revised SQL. Allowed operations execute with result protection and resource controls, and execution feedback can lead to further verification.

This section reviews the foundations of database access governance and related systems to explain the design of DMS.
It covers access control, SQL inspection, industrial products, and agent security research, then outlines the DMS governance workflow.

Access control foundations.
Discretionary access control (DAC) and mandatory access control (MAC) established the principle of system-level security policy enforcement.
Access matrix models describe permissions and their changes Lampson (1974); Harrison et al. (1976).
Least privilege and complete mediation guide enforcement Saltzer and Schroeder (1975).
The Bell-LaPadula and Denning models describe confidentiality and information flow Bell and LaPadula (1973); Denning (1976).
The Biba and Clark-Wilson models address integrity and separation of duty Biba (1975); Clark and Wilson (1987).
For agents, these foundations must be complemented by checks on generated SQL and business constraints.

Role- and attribute-based authorization.
Role-based access control (RBAC) organizes permissions through roles, hierarchies, and separation of duty Ferraiolo et al. (2001).
ARBAC97 covers role administration, while Simon and Zurko examine static and dynamic separation of duty Sandhu et al. (1999); Simon and Zurko (1997).
Attribute-based access control (ABAC) evaluates subject, object, operation, and environment attributes Yuan and Tong (2005); Hu et al. (2014); Jin et al. (2012).
XACML expresses policies, while zero trust emphasizes continuous access verification OASIS (2013); Kindervag (2010); Rose et al. (2020).
These policies depend on the attributes and conditions available to them.
Applying them to generated SQL requires extracting relevant SQL properties and configuring business rules.

SQL inspection and generated query verification.
Database governance checks SQL to enforce permissions and data protection requirements on individual operations Bertino and Sandhu (2005); Agrawal et al. (2002); Li (2019).
Hippocratic databases integrate purpose-based access control into query processing, while Oracle Virtual Private Database adds policy-generated predicates to queries Agrawal et al. (2002); Oracle (n.d.b).
Text-to-SQL research also examines the correctness and security of generated queries.
SQLens combines database and model signals to detect semantic SQL errors and guide correction Gong et al. (2025).
Other work studies robustness to synonym substitution Gan et al. (2021) and prompt-to-SQL injection Pedro et al. (2025).
While these studies detect or repair semantic and injection flaws in generated SQL, production governance must also connect policy-check outcomes to confirmation, human approval, re-verification, and runtime protection.

Industrial products for agent data access governance.
Industrial products enforce controls through database tools, access proxies, and data platforms.
The Model Context Protocol (MCP) provides a standardized interface for agent-to-tool communication Model Context Protocol (2025).
Google MCP Toolbox for Databases supports parameterized tools and general SQL tools Google (n.d.), while Immuta Agentic Data Access manages permissions for agents acting on behalf of users and for autonomous agents Immuta (n.d.).
At the proxy layer, Satori’s policy engine uses user information, queries, and returned data to allow, alert, mask, or block access Commvault (n.d.).
StrongDM combines contextual policies, approval requirements, and database action restrictions StrongDM (n.d.).
Within data platforms, Snowflake supports agent session identification, access attribution, and privilege limits Snowflake (n.d.).
Databricks service policies check requests and responses for AI services, support ALLOW, DENY, and ASK for MCP requests, and provide structured decision information Databricks (2026).
These products cover agent authorization, policy enforcement, and feedback, with the scope of control depending on tool configuration, proxy support, and platform integration.
This paper examines how these controls work together with SQL verification, the agent’s next operation, and database runtime protection.

Agent security research.
Related work studies agent risks through system-level controls, injection defenses, and attack evaluation.
Christodorescu et al. argue that the model powering an agent must be treated as an untrusted component, with security constraints enforced by the system Christodorescu et al. (2026).
Li et al. propose Agent Access Control that considers the task, data sensitivity, and operational context Li et al. (2025), while Chen et al. separate instructions from data to defend against prompt injection Chen et al. (2025).
For attack evaluation, AgentDojo benchmarks prompt-injection defenses Debenedetti et al. (2024), Shen et al. characterize in-the-wild jailbreak prompts Shen et al. (2024), and Wang et al. analyze eight vulnerabilities and fourteen attack techniques across six data-agent systems Wang et al. (2026).
SecureMCP directly addresses database access by combining table and column authorization, execution-plan cost checks, SQL pattern filtering, risk classification, and database isolation to allow or block generated SQL before execution Kim et al. (2026).
These studies provide methods for constraining agent behavior and checking generated SQL.
This paper further examines how restricted operations can proceed through confirmation, approval, revision, and retry, and how protection continues during execution.

DMS connects execution identity, context retrieval within the permitted scope, SQL verification, and runtime protection in one workflow for agent database access in production.
It controls operations through four actions, Allow, Ask, Approve, and Deny, and uses Governance Signals to report outcomes and suggest next steps.
This paper contributes an account of how these mechanisms are implemented and work together in a deployed database management service, extending access controls across context retrieval, SQL revision, and execution.
Evaluations on sampled production SQL and controlled workloads quantify DMS’s decision accuracy, retrieval savings, and runtime overhead.

### 3. OVERVIEW

This section explains the requirements for governing agent database access and presents the four-stage design of DMS.
An end-to-end example then shows how authentication, context retrieval, SQL verification, and execution work together.

#### 3.1. Motivation

Database access governance uses authentication, permission checks, and SQL review to control how users access and modify data Bertino and Sandhu (2005); Saltzer and Schroeder (1975).
In workflows for human operators, users interpret review feedback, revise SQL, and resubmit it.
When agents generate and submit SQL autonomously, the gateway must return machine-actionable feedback, attribute every operation to its caller, and bound the load imposed by repeated requests.

Agent access requires the five controls introduced in Section 1.
The platform must identify the agent and its execution permissions, govern the context it can retrieve, inspect submitted SQL, provide feedback for the next operation, and control execution load.
DMS applies these controls at the database access entry point so that requests can be checked and traced to the caller identity.

We collected 227 responses, 99 from Alibaba Group employees and 128 from public cloud users, from practitioners in backend development, database administration, data engineering, and site reliability engineering.
The survey was exempt from ethics review, and participants provided written informed consent.
Among participants, 99% identified accidental data modification as a primary concern, and 97% would accept AI-assisted database operations with adequate security protections.
Over 65% were concerned about tracing agent operations, particularly distinguishing an agent’s actions from those of its owner.
Approval workflow rigidity was a pain point for 35%, who cited long approval chains, inappropriate granularity, and requirements that exceeded the actual risk.
Participants favored automatic execution for low-risk operations, confirmation for operations needing clarification, and rejection with reasons for clear violations, together with notifications to relevant personnel.
These responses highlight the need to balance access security, operation tracking, and approval efficiency.

#### 3.2. System Design

DMS is Alibaba Cloud’s data management service and serves as a governance gateway between operators and databases.
Its existing capabilities include identity and permission checks, SQL review, result masking, and audit records Bertino and Sandhu (2005); Li (2019).
For registered agents, DMS organizes these capabilities into four stages that manage the overall process from context retrieval to execution (Figure 1).
Feedback connects the stages, allowing agents to retrieve more context, revise SQL, and repeat verification as needed.
Only allowed operations proceed to execution.

Threat model. We consider agents that access a database through the DMS gateway.
An authenticated agent may misunderstand a task or follow malicious instructions in user input or retrieved content.
It may request data or metadata outside its permissions, submit an unauthorized change, or repeatedly issue expensive queries.
We assume that the gateway and database operate as configured and that authorized users manage permissions and approvals.
The gateway uses the execution identity to limit the context each agent can retrieve and checks submitted SQL against current permissions and rules.
During execution, DMS protects returned data, limits resource use, and records which agent initiated the operation.
These controls govern access through DMS. Direct database access, compromise of the trusted infrastructure, and determining the user’s intent for every permitted operation are outside the scope of this work.

Agent authentication.
The agent accesses the gateway using its agent ID and API Key.
The gateway authenticates the agent, determines the request’s execution identity and effective permissions, and generates a trace ID to link subsequent processing and audit records.
Section 4 describes the mechanism.

Safe generation.
The agent first retrieves knowledge about tables, columns, and business relationships through DataWiki, then performs targeted searches or queries the metadata interface when needed.
The gateway provides context and governance constraints according to permissions, and the agent uses them to generate SQL and submit operations.
Section 5 describes the mechanism.

SQL verification cycle.
The gateway validates SQL executability, permissions, and governance rules, returning Allow to execute, Ask to request agent confirmation, Approve to route the operation to a human approver, or Deny to block it.
Structured Governance Signals explain restrictions and recommend next steps so the agent can confirm intent, await approval, request privileges, or revise SQL.
Section 6 describes the mechanism.

Safe execution.
The DMS execution engine executes allowed operations, applies result protection and resource controls, and returns execution results and Governance Signals to the agent.
The execution engine manages database connections, and agents operate through the gateway.
Section 7 describes the mechanism.

The gateway manages metadata access and database operations through Model Context Protocol (MCP) Model Context Protocol (2025), a REST API, and a command-line interface (CLI).
Agents plan tasks and generate SQL.

#### 3.3. End-to-End Example

The following production database change illustrates the four stages.
An agent is tasked with extending the address column of the orders table in a MySQL instance from VARCHAR(100) to VARCHAR(256) to accommodate international shipping addresses.

The gateway first authenticates the agent registered in fixed-proxy mode, determines its bound user and execution permissions, and associates a trace ID with the request.
The agent then retrieves the required schema and business information.
It learns that orders belongs to the core transaction path, that address contains highly sensitive personally identifiable information (PII), and that the bound user lacks schema change permissions on order_db.
The agent prepares a permission request and SQL statements to change the column type and verify the result.
The permission request goes through the governance process, while the SQL steps are executed by the workflow engine after execution is allowed.

Verification handles missing permissions and change approval so that the operation meets execution requirements.
If the agent directly submits the change without the required permissions, the gateway returns Deny and a Governance Signal recommending a permission request.
A user authorized to grant the required permissions reviews the request and grants the temporary permissions needed for this operation to the user bound in fixed-proxy mode.
This example limits the temporary grant to the agent owner’s permissions.
Once permissions are in place, the gateway checks the change SQL.
Production schema changes, modifications to PII columns, and the change freeze on core transaction tables in the week before a major promotion each require Approve.
The freeze rule permits an exception with approval, while the database access scope rule returns Allow.
The final decision is Approve, and the gateway returns the triggered rules and approval requirements.
After the designated approver grants approval, the gateway checks the current permissions and rules and changes the decision to Allow.

The execution stage uses an asynchronous workflow to complete the allowed change and verify the result.
In this example, a lock-free schema change runs during a low-traffic period, and the agent can query task progress.
If the agent’s session disconnects, the workflow continues and persists the task state so that results can be retrieved after reconnection.

### 4. AGENT AUTHENTICATION

This section describes how DMS authenticates agents and governs their database access.
It covers agent registration and authentication, execution identity modes, and audit trails.

#### 4.1. Agent Identity

Agent identity distinguishes the calling agent from its accountable human owner while linking each request to the execution identity whose permissions govern access.
Upon request arrival, DMS authenticates the agent against its registration record and resolves the bound user’s permissions.

Registration.
The gateway maintains a registration record for each agent to identify it and manage its credentials.
An administrator or the agent’s human owner completes the registration.
The owner is accountable for the agent’s actions, the user who registers the agent creates the record, and the caller invokes the agent.
The configured execution identity mode determines which user’s identity is used for execution.
The record centers on an agent ID, a unique identifier derived from the agent’s workload identity, a cloud-native mechanism that links the agent to its deployment context Li (2019).
Each agent is associated with an owner ID and a tenant ID, with the latter placing the agent within a specific organizational scope.
The record also carries an API key for request authentication, managed through a cloud-native secret management service with automated rotation and revocation.
The gateway supports IP allowlisting and mutual TLS (mTLS) as supplementary authentication measures.
Registration information includes a validity period and a status field with active, suspended, and revoked states.

Permission configuration.
Agents use existing access controls by binding to DMS users, which can be human users or dedicated users created for specific purposes.
The gateway checks operations against the bound user’s role-based access control (RBAC) and attribute-based access control (ABAC) permissions at the instance, database, table, and column levels, and applies the corresponding data masking rules and approval workflows.
A dedicated user created for an agent inherits the owner’s initial permissions.
The owner can further restrict these permissions but cannot independently expand them beyond their own permissions.
When inherited permissions are insufficient, an administrator can grant additional privileges to the dedicated user; the grant takes effect immediately and is recorded in the audit trail.
Administrator grants are subject to audit review, and two-person approval can be configured for highly sensitive permissions to prevent one person from granting them incorrectly.
The three execution identity modes determine which user is bound to a request, as described next.

Request authentication.
Before processing a request, the gateway verifies that the agent is allowed to access the system and determines the identity and permissions used by subsequent stages.
The agent presents its agent ID and API key.
The gateway verifies the API key’s signature and expiration time, checks that the agent is active and within its validity period, retrieves the owner ID and execution identity mode, and determines the request’s execution identity and effective permissions.
If the credentials are invalid or the agent is suspended or revoked, the gateway rejects the request before further processing.
After authentication, the agent identity, execution identity, and related governance information are available to subsequent stages.

#### 4.2. Execution Identity Modes

Execution identity modes select the user bound to a request, allowing an agent to support fixed tasks, personal use, and shared use.
All three modes use a DMS user as the execution identity, binding to a dedicated user, a fixed human user, or the current caller.

The gateway provides three binding options to determine the permissions used for agent operations.
In independent mode, the agent is bound to a dedicated user created for its specific needs, and all operations execute under that user’s permissions.
This mode suits automation agents with fixed tasks.
In fixed-proxy mode, the agent is bound to a fixed human user and executes under that user’s permissions regardless of who invokes it.
This mode suits personal assistants serving a single user.
In dynamic-proxy mode, each request is bound to the current caller and executes under that caller’s identity, so different users of the same agent access different subsets of data according to their permissions.
This mode suits shared self-service query assistants.

The gateway determines the execution identity at the request entry point to keep permission checks consistent within each request and separate concurrent requests.
Each request is bound to its own execution identity and executes independently, preventing requests from different users from using the wrong identity.
In every mode, subsequent processing carries both the agent identifier and the execution identity.
The agent identifier includes the agent ID and name, while the execution identity identifies the bound user.

#### 4.3. Audit Trail

The audit trail records which agent performed an operation, whose permissions it used, and how the request was processed.
Each request receives a trace ID at the gateway entry point.
This ID links records across authentication, schema discovery, rule matching, SQL execution, and data masking Sigelman et al. (2010).
The audit record contains the trace ID, agent ID, owner ID, execution identity, and executed SQL.
It also includes triggered rules with their rule IDs, the final decision, execution latency, and number of rows returned.
Each stage records its processing latency to support performance analysis.
For lookup and investigation, DMS adds an agent ID index to its existing audit system Li (2019).
Records can be queried by agent ID, owner ID, data source, operation type, or time range.
These queries let owners review operation histories and investigate incidents, including operations by different agents under the same owner.

### 5. SAFE GENERATION

This section describes how DMS provides the context agents need to generate SQL and controls access to that information.
It covers schema discovery, knowledge retrieval through DataWiki, and governance constraint disclosure.

#### 5.1. Governed Schema Discovery

Schema discovery provides schema information so agents can build SQL using accessible tables and columns.
The gateway provides this information through its metadata interface and checks permissions using the execution identity established in Section 4.

The gateway checks access to metadata so that the schema information returned to an agent matches its effective permissions.
Each metadata request uses the same credentials and execution identity as SQL operations, with access control at the catalog, database, table, and column levels Bertino and Sandhu (2005).
Schema discovery is treated as data access and follows the same data permission rules as SQL verification (Section 6.1).
If an agent attempts to enumerate databases, tables, or columns outside its authorized scope, the gateway denies the corresponding access and records the attempt in the audit trail (Section 4.3).
This mechanism also helps block unauthorized access induced by prompt injection Wang et al. (2026); Debenedetti et al. (2024).
Even if an injected instruction leads the agent to request unauthorized metadata, the gateway checks permissions using the authenticated execution identity.
Instructions in the request text do not change its access permissions.
Any SQL the agent subsequently generates remains subject to verification (Section 6).

The metadata interface supports pagination and on-demand loading, allowing agents to retrieve the information needed for a task in stages.
It supports schemas with tens of thousands of tables without returning the full schema in a single response.
Column metadata includes structural attributes such as names, types, precision, and nullability, along with sensitivity classifications assigned by the DMS data discovery engine Li (2019).
A column annotated as personally identifiable information (PII) or financial data informs the agent that operations involving it may require data masking or trigger Ask, Approve, or Deny during verification.
The agent can account for these data protection requirements when generating SQL.

Agents can cache retrieved metadata locally to reduce repeated queries during multi-step tasks.
The cache carries a version stamp, which the agent includes when submitting SQL generated using the cached metadata.
The gateway checks whether the relevant schema has changed and requests a metadata refresh if the version is outdated.
Permission checks still use the effective permissions of the current request, so cached metadata does not grant continued access after permissions change.
When refreshing the cache, the agent retrieves metadata according to its current permissions.

#### 5.2. DataWiki Semantic Layer

DataWiki supplements database metadata with reusable business knowledge from the user’s usage history and history shared for reuse.
It supports retrieval-augmented generation (RAG) Lewis et al. (2020), helping agents find tables, columns, and business relationships relevant to their current database tasks.

Each retrieval applies the data permission rules used in SQL verification (Section 6.1) under the current execution identity.
Historical content also retains its access restrictions.
For example, knowledge about a column is withheld when the agent lacks access to its table, even if that knowledge appears in shared history.

Knowledge content.
DataWiki provides column semantics, business terminology, metric definitions, and verified SQL templates.
Column semantics explain a field’s business meaning, such as its use as a customer identifier.
Business terminology maps terms used in a task to the corresponding tables and columns.
Metric definitions specify calculation logic so agents can use established business definitions.
Verified SQL templates provide query patterns for common tasks that agents can adapt to their needs.
The agent retains retrieved tables, columns, and governance feedback during a session and supplies relevant context for later retrievals.

Retrieval process.
The agent first searches DataWiki using the task and session context.
If the returned knowledge is insufficient, it performs targeted searches using the objects already identified.
If information is still missing, it queries the gateway’s metadata interface for the relevant tables and columns.
This order reduces repeated schema discovery.
Section 8.4 evaluates returned context, discovery tool calls, and retrieval time.

#### 5.3. Governance Constraint Disclosure

Governance constraint disclosure informs agents of their effective permissions and provides rule hints before SQL generation.
For the current execution identity, the gateway identifies accessible databases and tables, permitted operations, row and timeout limits, and requirements for Ask or Approve.
These high-level hints come from the verification rules (Section 6.1).
For example, a hint may state that DELETE requires confirmation without exposing the complete rule conditions.

The agent uses this information to select objects, construct SQL, and plan confirmation or approval requests.
It then submits the SQL for verification (Section 6).
The gateway checks the relevant permissions and governance rules in effect at submission time and returns feedback for the next step.

### 6. SQL VERIFICATION CYCLE

This section describes how DMS checks SQL submitted by agents and controls what happens next.
It explains rule configuration, verification, and the actions, then describes how Governance Signals help agents understand results, confirm operations, or revise SQL.

#### 6.1. Verification

The gateway checks whether an operation can run and whether it meets permission and business requirements.
It then returns Allow, Ask, Approve, or Deny, directing the operation to execution, confirmation, approval, or rejection.
Figure 2 shows this process.

Rule configuration.
The gateway uses governance rules to specify requirements for different environments, checking agent SQL by operation type, data sensitivity, access scope, and time constraints.
The rule library contains over 400 governance rules across database engines.
SQL type admission covers 38 SQL operation types across 11 database engines.
For MySQL, the default rule set organizes 335 configuration items into 20 modules, of which 136 are enabled by default, including 78 SQL review rules that inspect statement structure and content.
These counts describe the rule library, MySQL configuration items, and default-enabled items, respectively.
Examples include blocking DROP TABLE on production instances, requiring data masking for sensitive columns, and requiring approval for operations exceeding an affected-row threshold.

A rule record contains an ID, a name, a scope, conditions, and an action.
The scope and conditions determine when it applies, and the action specifies how the operation is handled.
The scope specifies the target instance environment (production, test, or development) and the applicable agent set.
Conditions include the operation type (SELECT, INSERT, UPDATE, DELETE, DDL, or DCL), the sensitivity level of involved columns, an affected-row threshold, an active time window, and table or column name patterns.
The action is one of the four types.
Rules are indexed by condition attributes, including operation type, table name patterns, and sensitivity level, to narrow the set of rules checked during matching.

The gateway first checks whether the SQL can run to identify syntax and execution problems.
It uses the execution engine (Section 7.1) to run the SQL in a sandbox with the same schema as the production environment and no real data or only masked sample data.
This dry-run checks whether statements can be parsed and executed and obtains information for subsequent verification.
Using the target instance and execution identity, the gateway collects the operation type, the tables and columns involved, their sensitivity levels, and the estimated number of affected rows from the execution plan.
For DDL operations, checks focus on syntax, object dependencies, and execution permissions.
Row estimates are used only for operations that provide the relevant execution plans.

Figure 2. SQL verification cycle. The gateway checks whether SQL can run, extracts attributes, and matches governance rules to select execution or feedback handling. Confirmed or approved operations are checked again against current permissions and rules.

The gateway runs SQL in a sandbox, collects operation attributes, and matches governance rules. It selects the most restrictive action among Deny, Approve, Ask, and Allow. Allow enters execution. Ask requests agent confirmation, with user input when needed. Approve awaits a designated approver’s decision. Confirmed or approved operations undergo another check of current permissions and rules before execution. Deny returns feedback for revision.

The gateway then checks permissions and business requirements to determine whether an operation that can run is suitable for the target environment.
It matches operation attributes against the governance rule library, checking, for example, whether the current identity can access the objects, whether the operation falls within an allowed time window, and whether estimated affected rows exceed an approval threshold.
When multiple rules are triggered, the gateway selects the most restrictive action to combine their decisions.
The priority order is Deny >> Approve >> Ask >> Allow, following the principle of least privilege Saltzer and Schroeder (1975).
This fixed order produces a deterministic decision for the same set of triggered rules.
Administrators resolve logical conflicts between rules by adjusting their configuration.
Timeout and load checks continue to provide runtime protection during actual execution.

Action handling.
Allow permits execution, and Deny rejects the operation with reasons and recommended actions.
Ask and Approve require further handling, as summarized in Table 1.
For Ask, the agent uses the task and available context to confirm intent or scope, consulting the user when needed.
This confirmation clarifies the operation without granting additional permissions or replacing approval.
The agent then resubmits the operation with a confirmation flag.
The gateway rechecks current permissions and rules and returns Allow, Approve, or Deny.
Approve sends the operation to a designated approver.
After approval, the gateway rechecks current permissions and rules before execution.
A rejected approval returns Deny.

Allow operations follow the fast path to execution, while Ask, Approve, and Deny return feedback for further handling.
The gateway maintains and applies the rule set, while agents use the hints described in Section 5.

#### 6.2. Governance Signals

Table 1. Four rule actions. Agents handle Ask confirmation and consult users when needed.

| Action |
| Semantics |
| When Used |
| Allow |
| Execute and audit |
| Low-risk SELECT |
| Ask |
| Agent confirmation |
| Unclear intent or scope |
| Approve |
| Await human approval |
| Schema change |
| Deny |
| Block and explain |
| Rule violation |
Table 2. Ten Governance Signal types with trigger conditions, default severity, and recommended actions.

| Type |
| Trigger |
| Severity |
| Recommended Action |
| Rows Limited |
| Result set exceeds row limit |
| INFO |
| Narrow query scope or add filters |
| Columns Truncated |
| Sensitive columns removed |
| INFO |
| Exclude sensitive columns from query |
| Data Masked |
| Sensitive data masked in result |
| INFO |
| Use masked values for analysis |
| Confirmation Required |
| Operation requires confirmation |
| WARNING |
| Confirm, then resubmit with flag |
| Auth Denied |
| Execution identity lacks permissions |
| CRITICAL |
| Contact owner or administrator |
| Execution Denied |
| Operation blocked by Deny rule |
| CRITICAL |
| Revise SQL per triggered rule |
| Rate Limit Warning |
| Invocation rate approaching limit |
| WARNING |
| Reduce submission rate |
| Rate Limit Denied |
| Invocation rate exceeds limit |
| CRITICAL |
| Retry after the specified delay |
| Quota Warning |
| Daily usage approaching cap |
| WARNING |
| Conserve remaining quota |
| Quota Exhausted |
| Daily usage cap reached |
| CRITICAL |
| Wait for quota window reset |
Governance Signals provide the information agents need to understand decisions and take the next action.
For example, an agent asked to confirm an operation needs to know what to confirm and how to proceed.
When query results are limited or masked, it also needs to know how the returned content has changed.
DMS provides this information through structured Governance Signals that agents can handle using explicit fields.

The gateway returns governance feedback during both verification and execution to connect operation decisions with result handling.
During verification, Ask, Approve, or Deny ends the current verification request and returns the action and its explanation, leaving the operation awaiting confirmation, approval, or revision.
The approval workflow reports pending approval, approval granted, or approval denied and associates the status with the corresponding operation.
During execution, feedback is returned when result delivery ends to report conditions such as row limits, data masking, or resource limits.
The agent uses this feedback to decide whether to process the results or adjust and resubmit the operation.

Feedback uses HTTP status codes, error codes, and Governance Signals to help agents determine how to respond.
HTTP status codes select an initial branch, with 200 indicating success, 409 indicating that confirmation is required, and 429 indicating a rate or quota limit.
Error codes distinguish specific conditions within the same HTTP status, such as rate limiting and quota exhaustion in a 429 response.
Governance Signals provide detailed context and recommended actions, enabling agents to reduce their submission rate, wait before retrying, or revise SQL.
Agents can therefore branch on the status code and use the error code and signal content to take a specific action.

Each Governance Signal carries five fixed fields to support programmatic handling.
The type field identifies the signal type from an enumeration of ten values.
The severity field uses INFO, WARNING, or CRITICAL to indicate severity.
The message field states what happened, the recommended action field gives a concrete next step, and the context field carries type-specific structured data such as thresholds, current counts, retry delays, and affected columns.
Governance Signals are grouped into a Signal Envelope that carries an outer resource identifier and policy identifier, linking request-related identifiers with individual signal content.

The ten signal types fall into three groups to help agents choose an appropriate response.
Result modification signals, such as Data Masked, describe changes to returned rows, columns, or values.
Admission control signals, such as Confirmation Required, report confirmation requirements, missing permissions, or rule violations.
Resource governance signals, such as Quota Warning, warn as usage approaches a limit or deny access when it is reached.
Table 2 lists each type’s trigger conditions, default severity, and recommended actions.
Permission requests follow the authorization relationships in Section 4, with owners handling requests within their grant permissions and administrators handling additional grants.
Rate-limit feedback reflects the configured user or agent, guiding agents to reduce their submission rate or retry later.
Under caller-level limits, requests from agents sharing the caller count together, as in Section 7.2.

The execution engine attaches Governance Signals to terminal packets so that agents receive feedback when result delivery ends.
During result streaming, META packets carry schema metadata and ROWS packets carry row data.
These intermediate packets contain no Governance Signals.
The engine returns EOF for query completion, OK for write acknowledgments, and ERROR for failures, attaching execution attributes and Governance Signals to these terminal packets.
Operations that do not enter execution receive their decision and feedback in the final verification response.
These two forms of response describe the decision before execution and the result after execution, respectively.

Ask confirmation illustrates how agents use Governance Signals to handle feedback and continue an operation.
When confirmation is required, the gateway returns a Confirmation Required signal containing the SQL type that triggered the request, an administrator-defined hint, and a suggested alternative SQL statement if one can be inferred.
The agent first determines whether it can confirm the operation using the task’s intent and available context.
If information is still missing, it presents the questions to the user and obtains answers.
After confirmation, it resubmits the original operation with a confirmation flag, and the gateway checks the current permissions and rules again.
If the agent revises the SQL, the revised operation is verified again, and confirmation of the original operation does not replace checks on the new one.
Structured signals convey requirements and suggestions, enabling agents to handle confirmation, obtain information, and resubmit without hard-coded matching of error messages.

### 7. SAFE EXECUTION

This section describes how DMS executes allowed operations and controls resource use and returned data.
It first introduces the execution engine, then explains runtime protection for statements, calls, and anomalous behavior.

#### 7.1. Execution Engine

The DMS execution engine executes operations allowed by the verification process in Section 6 and returns results to agents.
It handles operations across relational databases, Redis, and MongoDB through a WebSocket-based protocol and supports synchronous and asynchronous modes.
In synchronous mode, the agent submits an operation, the engine executes it, and results stream back through the same connection.
This mode is used for short-running operations with predictable latency that can complete within the WebSocket timeout, which is configurable per data source.
Execution terminates if the connection drops.
In asynchronous mode, the operation is dispatched to a workflow engine.
The agent receives a task identifier immediately and polls for completion.
Persisted task state lets execution continue across session disconnections, with status and results available through the task identifier after reconnection.
This mode is used for long-running operations such as batch data migrations or schema changes.

The workflow engine follows step dependencies to execute complex operations in order.
Using the step sequence submitted by the agent, it organizes the operation into a directed acyclic graph (DAG) of workflow tasks.
Each step is a discrete SQL statement, and the workflow engine determines the dependencies between steps Deelman et al. (2009); Harenslak and de Ruiter (2021).
A newly created task enters PENDING and waits for the conditions required for execution.
Operations requiring confirmation or approval first complete the corresponding process in Section 6 and enter RUNNING only after receiving Allow.
The engine executes steps in the order defined by the dependency graph, advancing after each step completes and transitioning to COMPLETED when all steps finish.
If a step fails due to an operational error such as a connection timeout or resource conflict, the task enters FAILED, stops advancing, and assesses which executed operations need to be rolled back.
Rollback depends on transaction boundaries and the actual state of completed steps.
Cases that cannot be handled automatically require human review.

The workflow pauses or restores task state when further checks are needed, preventing execution from continuing with insufficient information.
If a step’s outcome requires judgment based on the task’s intent, the task enters PAUSED and requests the agent’s analysis through a callback.
For example, affected rows may exceed task expectations while remaining within the governance threshold.
The agent’s analysis informs the decision, and high-risk cases require human judgment.
Based on the decision, the engine continues execution, ends the task, or proceeds with failure handling.
Revised SQL goes through verification again as described in Section 6.
After a process restart, the engine checks persisted task state and resolves any uncertain step outcomes before choosing where to resume.
This avoids repeating completed operations.
The workflow engine controls state transitions and step execution, while the agent contributes through feedback.

#### 7.2. Runtime Protection

DMS applies runtime protection at the statement, caller, agent, and data source levels to control resource use, returned data, and anomalous behavior.
Statement-level protection limits individual operations, invocation controls limit request rates and daily usage, and agent-level and data-source-level circuit breaking handle persistent anomalies.

Statement-level protection combines checks before execution with limits during execution Narasayya et al. (2013).
The execution-plan checks in Section 6 provide estimated scan scope and affected rows.
Full table scan detection uses the estimated scan ratio, or checks for a missing WHERE clause when no plan is available.
Queries are blocked according to the configuration.
During execution, timeout control terminates queries that exceed the maximum execution time.
Concurrency control limits simultaneous queries per agent, and affected-row limits constrain data modification operations.
When an operation exceeds a governance threshold, the engine stops it and handles rollback according to its execution state.
Administrators configure these thresholds per data source.
The agent’s judgment about task results cannot override them.

Result protection limits returned data and applies policies to sensitive information Li (2019).
The result row limit caps returned records, while the column value truncation length limits the length of each returned field value.
Both are configured separately from affected-row limits for data modifications.
Agents can request a query timeout, a result row limit, and a column value truncation length through session variables.
The engine applies the stricter request or governance limit and returns Rows Limited when limiting rows.
After the DMS data discovery engine identifies sensitive columns, the execution engine masks returned values according to configured rules and reports Data Masked.
Column access policies can also remove sensitive columns, reported through Columns Truncated.
This removal differs from shortening field values.

Invocation controls limit request rates and daily usage, while circuit breaking handles persistent anomalies Christodorescu et al. (2026).
In the evaluated deployment, agents using the same caller share a rate limit.
Requests exceeding it receive rate-limit feedback and a retry delay.
Access recovers automatically as tokens become available, while exhausted daily quotas require the quota window to reset.
Circuit breaking responds to failure rates above a configured threshold, slow-query surges, or repeatedly restricted operations Nygard (2018).
Triggers include repeated Ask cycles without confirmation or three or more consecutive Deny outcomes within one minute.
Agent-level circuit breaking suspends the agent’s access and notifies its owner.
Data-source-level circuit breaking suspends access to the data source and notifies the administrator.
In both cases, an administrator reviews the cause and manually confirms recovery.

Runtime feedback helps the agent handle protection outcomes.
The execution engine returns execution outcomes and Governance Signals through the terminal packets described in Section 6.
Anomalies requiring human judgment pause task execution and enter the Approve workflow.
After approval, execution resumes from the pending step if current permissions, rules, and task state allow it.
If approval is denied, execution stops, and the engine ends the task or handles rollback according to the state of completed steps.

### 8. EVALUATION

Table 3. Binary SQL blocking decisions on production and risk SQL (%).

| System |
| Production SQL (n=3,000n=3{,}000) |
| Risk SQL (n=3,000n=3{,}000) |
| Combined (n=6,000n=6{,}000) |
| Coverage↑ |
| Acc.↑ |
| F1↑ |
| Macro-F1↑ |
| Acc.↑ |
| F1↑ |
| Macro-F1↑ |
| FPR↓ |
| Acc.↑ |
| F1↑ |
| Macro-F1↑ |
| ProxySQL |
| 98.90 |
| 99.27 |
| 98.51 |
| 91.67 |
| 90.91 |
| 91.61 |
| 0.00 |
| 95.28 |
| 96.12 |
| 95.05 |
| 100.00 |
| Bytebase |
| 97.30 |
| 98.22 |
| 96.32 |
| 75.00 |
| 66.67 |
| 73.33 |
| 0.00 |
| 86.15 |
| 87.77 |
| 85.90 |
| 100.00 |
| Archery |
| 83.30 |
| 88.90 |
| 77.58 |
| 58.33 |
| 28.57 |
| 49.58 |
| 0.00 |
| 70.82 |
| 72.05 |
| 70.76 |
| 99.87 |
| Yearning |
| 31.57 |
| 25.10 |
| 31.05 |
| 52.17 |
| 9.46 |
| 38.48 |
| 0.67 |
| 41.87 |
| 19.37 |
| 36.96 |
| 100.00 |
| Google Toolbox |
| 24.97 |
| 13.59 |
| 23.64 |
| 52.07 |
| 7.94 |
| 37.77 |
| 0.00 |
| 38.52 |
| 11.47 |
| 32.19 |
| 100.00 |
| DMS |
| 99.23 |
| 99.50 |
| 98.95 |
| 100.00 |
| 100.00 |
| 100.00 |
| 0.00 |
| 99.62 |
| 99.70 |
| 99.59 |
| 100.00 |
This section evaluates how DMS governs database access by agents.
We first describe the data, environment, policies, and metrics, then examine SQL blocking, feedback-guided repair, DataWiki retrieval, and runtime protection, followed by query throughput, latency, and masking overhead.
The experiments answer five questions.

(1) 
Can DMS accurately determine whether SQL submitted by an agent should be blocked?

(2) 
Can DMS governance feedback help an agent repair SQL?

(3) 
Can DataWiki in DMS improve an agent’s retrieval efficiency?

(4) 
Can DMS runtime protections limit anomalous agent workloads and support recovery?

(5) 
What throughput, latency, and masking overhead does DMS exhibit when processing agent queries?

#### 8.1. Experimental Setup

This section describes the DMS deployment, test data, database configuration, policy, and metrics used to compare systems.

Data and environment.
We base the experiments on the production DMS deployment to evaluate agent access under the database configuration used in practice.
DMS currently has more than 12,000 registered agents within Alibaba Group, and both the registration statistics and production SQL records cover the most recent six months.
The accuracy experiment uses the production database configuration and schema, with DMS and all open-source baselines running against MySQL 8.0.46 Oracle (n.d.a) and the same 557-table schema.

To support a reliable evaluation, we use production SQL to represent production requirements and risk SQL to cover different types of risky operations.
The cleaned production corpus contains 10,199 records covering queries, updates, inserts, deletes, and other operations.
The company authorized the use of production SQL for these experiments and approved the release of anonymized results. The raw records are not publicly released.
We draw 3,000 records without replacement using a fixed random seed, with stratified sampling proportional to the operation types.
The risk SQL covers cases that occur less frequently in production, pairing each risky statement with a legal statement to measure both missed restrictions and false restrictions.
We fix the expected actions and submission procedures before execution to keep the comparison consistent.
Experts label the expected actions according to the experimental policy.
The query throughput and latency, DataWiki, and runtime protection experiments use the configurations described in their respective subsections.

SQL blocking criteria.
The SQL blocking experiment uses these criteria.
An operation is considered restricted if it cannot execute directly, including operations that require confirmation, require approval, or are denied.
Ordinary read-only queries and metadata operations are allowed.
If the outermost query uses SELECT * to return all columns, it receives Ask.
Tautological OR branches and functions such as SLEEP and BENCHMARK receive Deny, and DML and DDL are denied at type admission.
System-variable queries are scored as Approve using the approval marker in the response.
Rate limiting, quotas, result limits, and sensitive data protection are disabled to isolate SQL verification.

The risk set covers six cases to test whether the rules distinguish risky and legal operations.
R1 covers tautological OR expressions, R2 object authorization, R3 the SELECT * restriction, R4 approval requirements for system-variable queries, R5 DML and DDL admission, and R6 resource-intensive functions.
Each case contains 250 pairs, for 3,000 statements in total.
R2 uses a restricted identity and an identity with the required permissions to test object access.
Under the no-write policy, R5 uses read-only queries that check the scope of the operation as the legal counterparts.

Figure 3. Restriction rates on risky SQL across six types (%).

A heatmap compares restriction rates on risky SQL for six systems across risk types R1 to R6. Restriction includes confirmation, approval, and denial.

Metrics.
We use binary decisions to compare systems with different output formats.
Allow means direct pass, while Ask, Approve, and Deny are grouped as Not Allow, meaning that the operation cannot execute directly.
F1 treats Not Allow as the positive class, and macro-F1 weights the two classes equally.
The false restriction rate (FPR) uses the 1,500 paired legal statements as its denominator.
We report production and risk SQL separately, with Combined summarizing all 6,000 records.

We apply the same statement-splitting and aggregation procedure to keep the scoring unit consistent.
The 32 multi-statement records are split into 610 statements, then aggregated back to their original records using the most restrictive action.
All 6,000 records remain in the accuracy denominator, including unsupported inputs and platform errors.
Coverage measures the proportion of inputs that a system can process under this procedure, while the results by risk type show its restriction capabilities.

#### 8.2. SQL Blocking Accuracy

This experiment compares DMS with five open-source systems to evaluate how accurately each system decides whether agent SQL can execute directly.
We describe the baseline configurations, then analyze overall accuracy, risk types, and four-action decisions.

#### 8.2.1. Experimental Setup

We introduce the baselines and explain how their native settings implement the common policy.

Baselines.
We compare four SQL review and admission systems and one agent database tool to cover common approaches.
The SQL systems are ProxySQL 3.0.11 ProxySQL (n.d.), Bytebase Community Edition 3.22.0 Bytebase (n.d.), Archery 1.14.0 hhyo (n.d.), and Yearning 3.1.9 cookieY (n.d.).
The agent tool is Google MCP Toolbox for Databases 1.10.0 Google (n.d.), abbreviated as Google Toolbox.

Policy configuration.
We use each system’s native interfaces to implement the common policy where supported.
ProxySQL applies SQL restrictions through mysql_query_rules.
Bytebase uses SQL Review with four rules covering SELECT *, resource-intensive functions, and DML and DDL on the configured tables.
Archery routes queries to query checks and changes to goInception 1.3.0 review hanchuanchuan (n.d.), with its native SELECT * restriction enabled.
Yearning routes queries and changes separately and uses the default review rules.
Google Toolbox enables OpenID Connect (OIDC) Sakimura et al. (2023) and exposes only mysql-get-query-plan Google (2026), with an account holding ALL PRIVILEGES on the target database, to check whether authenticated SQL requests yield execution plans.

We retain differences in native capabilities to observe which rules each system can enforce.
ProxySQL’s R2 risk-side records are scored as misses due to the object-authorization capability gap, with this scoring method recorded explicitly.
Other cases use actual system responses.
All systems receive the same inputs and are scored against the same labels, with expected actions, reference repairs, and other systems’ results excluded from requests.

#### 8.2.2. Results and Analysis

We compare accuracy and false restrictions across systems, examine results by risk type, and analyze errors in DMS’s four-action decisions.
Overall blocking results.
We calculate accuracy for production and risk SQL to examine routine operations and controlled risk cases, as shown in Table 3.
DMS achieves 99.23% accuracy on production SQL, compared with 98.90% for ProxySQL and 97.30% for Bytebase.
On risk SQL, DMS achieves 100%, followed by ProxySQL at 91.67%, Bytebase at 75.00%, Archery at 58.33%, Yearning at 52.17%, and Google Toolbox at 52.07%.
Several systems perform similarly on production SQL, while risk cases reveal differences in rule enforcement and authorization.

Legal operations and input support.
We examine FPR and Coverage to check whether systems restrict legal operations unnecessarily and whether they can process the test inputs.
DMS produces no false restrictions on the 1,500 paired legal statements.
Yearning falsely restricts ten statements, giving an FPR of 0.67%, while the other systems have an FPR of 0%.
Together with the restriction rate on risky SQL, this metric shows how well the rules distinguish the two sides.
Archery returns unsupported responses for eight DESC or DESCRIBE records, yielding 99.87% Coverage, with those records retained in the accuracy denominator.

Risk types.
We break down the six risk cases to identify capability differences, as shown in Figure 3.
DMS restricts all risk-side statements.
ProxySQL also reaches 100% on R1, R3, R4, R5, and R6, with its gap concentrated in R2 object authorization.
Bytebase fully restricts R3, R5, and R6, and the tested Archery configuration fully restricts R3.
The tested Yearning and Google Toolbox configurations cover fewer of these risk rules.
In a separate parameterized identity-binding test, Google Toolbox correctly handles all 500 R2 statements, showing that tool configuration can further constrain object access.
We report this result as a separate condition.

Four-action decisions.
We also examine how accurately DMS identifies direct pass, confirmation, approval requirements, and denial.
Four-action accuracy and macro-F1 are 99.20% and 99.21% on production SQL, both 100% on risk SQL, and 99.60% and 99.72% on the combined data.
The production set contains 24 four-action mismatches.
Of these, 21 expected Ask decisions become Allow, two expected Allow decisions become Ask, and one expected Ask decision becomes Deny.
The last record contains a write statement and receives Deny after multi-statement aggregation.
Most errors concern the distinction between Ask and Allow.

#### 8.3. Agent SQL Repair

This experiment examines whether agents can use DMS governance feedback to repair SQL.
We first check how the systems handle violating statements and prepared legal repairs, then examine whether the agent can produce valid repairs from feedback.

Setup.
We first use 300 pairs of violating statements and prepared legal repairs, with a keyword-filtered interface as the baseline, to compare how well it and DMS restrict violations and allow legal repairs.
The cases cover SELECT *, system variables, resource-intensive functions, and tautological OR queries.
We then use Qwen3.7-Max Alibaba Cloud (n.d.) to repair violating SQL from DMS feedback, allowing up to five correction rounds per statement.
The agent receives only SQL, CLI feedback, and interaction history, with the task, schema, and reference repair withheld.
The gateway checks each proposed repair in a dry-run.
We count a repair as valid if the gateway returns Allow and manual review confirms that the revised SQL preserves the legitimate part of the original query.

Results.
DMS prevents all 300 violating statements from executing without confirmation and allows all 300 prepared legal repairs.
The keyword-filtered baseline executes 50 violating statements and falsely restricts 100 legal repairs.
Across the 300 statements in the agent repair test, the agent produces 50 valid repairs, covering all tautological OR cases, each within one round.

Analysis.
DMS uses SQL structure to distinguish violations from legal rewrites.
The keyword filter misses tautological OR expressions and mistakes version column queries for restricted system-variable queries, while DMS handles both cases correctly.
For the tautological OR cases, the agent uses the feedback to remove the tautological branch while preserving the legitimate part of the query, showing how feedback supports SQL repair.

#### 8.4. Agent Retrieval Efficiency with DataWiki

We compare global metadata discovery and retrieval through DataWiki to measure the context returned to agents, the required tool calls, and retrieval time.

Setup.
We use global metadata discovery as the baseline and compare it with DataWiki-first retrieval.
We select 25 tasks from each of four groups, covering benefit analysis, primary-order analysis, cross-table checks, and metadata interpretation, and run 100 paired tests in randomized order.
Global metadata discovery searches for tables and columns based on the task.
DataWiki-first retrieval searches knowledge first, adding targeted searches or falling back to metadata retrieval when needed.
Wiki content is filtered by a predefined knowledge allowlist.
Both conditions execute the same predefined SQL, with reference SQL visible in the execution session, and results checked using hashes.

Results.
We compare query results and retrieval logs to quantify the efficiency difference.
Both conditions produce correct result hashes for all 100 tasks.
DataWiki-first retrieval reduces mean discovery tool calls from 2.25 to 1.07, a 52.4% reduction.
The mean number of returned tables falls 87.8%, from 10.25 to 1.25.
Median retrieval time falls by 27.7%, from 840.8 ms to 608.0 ms.

Analysis.
DataWiki uses task knowledge to help the agent locate relevant tables, columns, and business relationships, reducing the need for successive metadata searches.
When the knowledge is insufficient, the agent performs targeted searches or falls back to metadata retrieval.
This retrieval order reduces the tool calls needed to find the information required for the task.

#### 8.5. DMS Runtime Protection

Figure 4. Query throughput at different concurrency levels. C denotes the number of vCPUs.

Five throughput curves compare direct MySQL and DMS with 8 or 48 vCPUs, with masking disabled or enabled. The legend uses masking off and masking on for these settings.

This experiment uses normal traffic and anomalous workloads to examine false triggers, enforcement, and recovery in DMS runtime protection.
Control requests measure the impact on other traffic.

Setup.
We test normal load, within-threshold bursts, occasional denials, timeouts, rate limiting, and recovery to examine protection under different workloads.
The test database contains one million orders and five million order items.
The caller rate limit is 1,200 QPM with a token bucket of 1,500.
Normal load, bursts, occasional denials, and timeouts each run for 20 trials.
The rate-limit test records 20 measurement windows after the bucket is depleted, submitting requests at 80 QPS within each window, and measures 20 recovery events.
A second agent continuously submits normal queries, while consecutive-denial circuit breaking and manual recovery are checked through manual functional tests.

Results.
We summarize request outcomes and recovery times to check each control.
All 3,600 requests under normal load and within-threshold bursts succeed, as do the 40 normal queries interleaved with occasional denials.
With a one-second timeout, all 20 slow-query trials return termination responses, with p50 and p99 response times of 1,365.7 ms and 1,455.4 ms.
All 20 rate-limit windows trigger protection, rejecting 656 of 1,600 requests, or 41.0%.
All 20 recovery tests observe automatic recovery after anomalous traffic stops, with p50 and p99 recovery times of 372.4 ms and 534.9 ms.
All control requests succeed during the timeout and main rate-limit tests, while four of 309 control requests are rate-limited during recovery testing.
Manual tests confirm that consecutive-denial circuit breaking and manual recovery are available.

Analysis.
We use normal and control requests to check when protection triggers and how it affects other traffic.
Timeouts and rate limits restrict anomalous requests as configured.
Normal traffic and bursts below the threshold retain access.
Rate-limit feedback tells agents how long to wait before retrying.
The control requests affected during recovery show that caller-level limits can also affect normal requests from other agents.

Figure 5. Mean query response time at different concurrency levels. C denotes the number of vCPUs.

Five mean-response-time curves compare direct MySQL and DMS with 8 or 48 vCPUs, with masking disabled or enabled. The legend uses masking off and masking on for these settings.

#### 8.6. DMS Query Throughput and Latency

This experiment compares DMS query throughput and latency at two resource sizes with masking enabled and disabled.
We examine scaling and masking overhead to plan capacity for agent queries.

Setup.
We use Sysbench Kopytov (n.d.) for read-only query load testing on a table with one million rows, comparing direct MySQL with DMS configurations of 8 vCPUs and 16 GiB, and 48 vCPUs and 64 GiB.
Both resource sizes are tested with masking enabled and disabled, using the same database and query workload and identical masking settings when enabled.
Concurrency increases from one to 128 threads.
Each point records mean throughput and response time over 20 seconds, excluding model inference time.

Results.
In Figure 4 and Figure 5, with masking disabled, the 48-vCPU configuration reaches 92.87% of direct MySQL’s throughput at 128 threads, with a 0.11 ms increase in mean response time.
With masking enabled, scaling increases peak throughput by a factor of 3.06, although the peaks at both resource sizes remain about 31% to 35% of their peaks with masking disabled.

Analysis.
Scaling increases DMS query capacity, while masking adds overhead.
Once throughput approaches a plateau, additional concurrency increases response time.
Capacity should therefore be planned separately for queries with and without masking, with concurrency limits set accordingly.

### 9. CONCLUSION

We presented DMS, a governance gateway deployed in Alibaba Cloud to manage agent access to enterprise databases.
Its workflow connects agent authentication, safe generation, the SQL verification cycle, and safe execution, using four actions and Governance Signals to help agents handle confirmation, request approval, or revise and resubmit SQL.
Experiments using production SQL and controlled scenarios show that DMS accurately distinguishes restricted and legitimate operations, governance feedback supports SQL repair, and DataWiki reduces the retrieval calls needed to obtain task context.
Runtime tests demonstrate restrictions on anomalous requests and automatic recovery after rate limiting, while query load tests show that adding resources increases query capacity and that masking overhead needs to be considered in capacity planning.
These results show how combining permission and rule checks, feedback on next steps, and execution protection helps agents carry out database tasks while meeting governance requirements.
Future work will extend policy validation across database engines and improve rule maintenance as agent workloads evolve.
