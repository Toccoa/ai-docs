# 原文存档｜Bottleneck Certificates: Counterfactual Distillation for Readiness-Aware Long-Horizon LLM Agents

> 来源：arXiv 2612.38589　｜　日期：2026-12-23
> 原文链接：https://arxiv.org/abs/2612.38589
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Long-horizon LLM agents often fail not because they lack the ability to act, but because they act before the prerequisites for successful execution are satisfied. Existing outcome-based reinforcement learning provides limited supervision about when an agent should prepare rather than commit. We study this problem through readiness bottlenecks: route-dependent conditions whose completion can change the value of subsequent actions. To measure their impact, we compare downstream outcomes after verified prerequisite completion against matched controls. Because such interventions are too costly for dense training, we introduce readiness certificates, compact grounded representations of prerequisite states, and use a teacher’s action-preference changes under counterfactual certificates to construct a readiness-specific learning signal. We validate these surrogate signals against real completions and distill the resulting supervision into a student policy alongside outcome reinforcement learning. Experiments across diverse long-horizon agent benchmarks show that Bottleneck Distillation consistently improves task success and reduces premature commitment, with benefits extending to unseen readiness structures and automatically constructed prerequisites. Our findings demonstrate that grounded readiness signals can provide effective supervision for teaching language agents not only how to act, but also when to act.
See our code at here.

### 1 Introduction

Many agent failures are failures of readiness. A research agent can produce a fluent answer before retrieving the evidence that supports it. A customer-service agent can issue a refund before verifying eligibility. A stateful tool agent can modify an object before observing the state that determines which operation is appropriate. A scientific agent can launch an analysis before checking that the required variables, controls, or assumptions are in place. In each case, the agent may possess the capability needed to finish the task; what fails is the transition from preparation to execution.

This failure mode spans modern agent benchmarks. τ-bench and τ2\^{2} combine user goals, policies, and state-changing APIs (Yao et al., 2025; Barres et al., 2025); MAC-Bench introduces adversarial compliance pressure (Zhao et al., 2026d); ToolSandbox and AppWorld-UL stress state acquisition, clarification, and confirmation (Lu et al., 2025; Chen et al., 2026); τ-Knowledge and GAIA require evidence before reliable answers (Shi et al., 2026; Mialon et al., 2024; Qi et al., 2026). Scientific-discovery agents expose the same structure at longer horizons: ScienceAgentBench evaluates data-driven scientific workflows (Chen et al., 2025), SciAgentGym stresses multi-step scientific tool orchestration (Shen et al., 2026b), and DiscoveryBench formalizes data-driven hypothesis discovery (Majumder et al., 2025). Terminal reward tells us whether the trajectory worked; it does not identify which unresolved prerequisite currently blocks a productive route.

We call such a prerequisite a readiness bottleneck. The concept is route-relative. A task can admit several successful pathways while each individual pathway contains conditions that are non-redundant within that route. This structure is naturally captured by Mackie’s INUS logic and the sufficient-component view (Mackie, 1965; Rothman, 1976): a condition can be insufficient on its own and unnecessary globally, yet still be indispensable inside one viable sufficient configuration. This makes readiness a more precise object than generic “progress”: the relevant question is which unresolved condition changes what the agent can profitably do next and what the remaining trajectory can ultimately achieve.

The most faithful way to answer that question is to complete the prerequisite. From a checkpointed state, execute a verified completion operator, retain the observations and history produced by that execution, and compare the continuation against an equal-budget control. We formalize the resulting long-horizon difference as Bottleneck Completion Advantage (BCA), defined directly in terms of the benchmark-normalized terminal outcome, and estimate it empirically through Prerequisite Completion Gain (PCG). Real completion therefore defines the semantic and outcome consequences of clearing a bottleneck.

Real completion is too expensive to evaluate for every candidate in every on-policy state. Our key idea is to compress the post-completion state into a readiness certificate. A certificate records the grounded prerequisite semantics, its entity bindings, and whether the corresponding gate is resolved. It is a decision-relevant semantic summary: rather than replaying the trajectory that established the prerequisite, it represents the completed condition in compact form. Its usefulness is an empirical question, so we directly test whether it preserves the action-policy consequence of real completion.

Concretely, a synchronized privileged teacher is evaluated twice on the same interaction history: once with the factual open certificate and once with the matched completed certificate. Their log-policy contrast defines Readiness-to-Action (RTA). Independently, the environment is forked and the prerequisite is actually completed, producing a new observation/history context. We compare the certificate-induced action shift with this real-completion-induced shift, and separately compare RTA magnitude with PCG. The first test measures semantic fidelity: does the compact certificate preserve the direction in which real completion changes the decision? The second measures value fidelity: does certificate sensitivity identify conditions whose actual completion improves downstream return? Across 2,643 audited state–condition pairs, the original certificate-informed shifts have cosine alignment 0.78, while a separate independent no-table audit yields 0.59 on 300 stratified pairs; RTA sensitivity correlates with PCG at ρ=0.66=0.66; the six-family macro-average PCG is +14.8 points.

This surrogate view yields a simple learning pipeline. Real completion provides the audit target; the readiness certificate provides the cheap training interface. We aggregate calibrated RTA contrasts into a readiness-specific advantage proxy, construct a KL-regularized target action distribution, and update the student policy by distilling that target alongside outcome-based GRPO. The surrogate supplies the training signal, while the student policy is the object being optimized. Candidate templates are proposed offline from domain artifacts and grounded online with executable checkers, so the method ranks behaviorally consequential prerequisites within a structured candidate space. The trained student requires neither certificates nor privileged state at inference.

The experiments follow this same chain. We first establish that real completion changes downstream return and exhibits route-relative bottleneck signatures. We then test whether readiness certificates preserve real completion’s action effect and whether their sensitivity predicts completion value, including within-family calibration and negative candidates. Finally, we evaluate whether the resulting training signal improves success under matched privilege and compute, transfers across OOD readiness structure and thinking models, and remains effective with automatically constructed candidates.

The paper is organized around three questions: Does actually satisfying a prerequisite improve downstream return? Can a short certificate reproduce the resulting change in action preferences? And can that calibrated change be used to teach an agent when to prepare rather than commit? We separate real-completion validation from the inexpensive supervision used during training.

Our contributions are:

• 
We formulate readiness bottlenecks as route-relative prerequisites with a measurable long-horizon completion value and derive controlled signatures for route readiness and pathway substitution.

• 
We introduce readiness certificates as compact semantic surrogates for post-completion contexts, and validate them through both certificate-to-real policy-shift fidelity and RTA-to-PCG value calibration.

• 
We turn calibrated certificate contrasts into Bottleneck Distillation, which directly optimizes the student policy using readiness-specific supervision alongside outcome RL, improving success and commitment timing across nine agent benchmarks without privileged readiness information at inference.

Figure 1: 
Overview of Readiness Certificate Calibration and Bottleneck Distillation.
(a) Readiness certificate calibration.
Starting from an unresolved prerequisite cic\_{i}, real completion executes the verified operator oio\_{i} and exposes the full post-completion context, defining the real policy shift Δ​πireal\_{i}\^{real} and the downstream completion value measured by PCG against a matched control.
In parallel, a compact readiness certificate counterfactually changes only cic\_{i} from UNSAT to SAT, inducing the certificate shift Δ​πicert\_{i}\^{cert} and Readiness-to-Action (RTA).
We validate the surrogate through semantic fidelity, aligning Δ​πicert\_{i}\^{cert} with Δ​πireal\_{i}\^{real}, and value calibration, relating RTA sensitivity to PCG.
(b) Bottleneck Distillation.
A synchronized stop-gradient teacher evaluates matched factual (UNSAT) and counterfactual (SAT) certificate views of student-generated states.
Their RTA contrasts identify and rank unresolved bottlenecks, which are aggregated into a readiness-aware target policy qt∗q\_{t}\^{*} and distilled into the trainable student alongside outcome RL.
Certificates and privileged teacher information are used only during training; inference uses the student alone.

### 2 Readiness Bottlenecks and Completion Value

#### Route-relative task structure.

Let xi​(s)∈{0,1}x\_{i}(s)\{0,1\} indicate whether task-enabling condition cic\_{i} is satisfied at state ss, and let Uk∈{0,1}U\_{k}\{0,1\} denote the route-external success event collecting the remaining reasoning, execution, and stochastic factors for route kk. An idealized multi-path task can be written as

| Y=⋁k=1K(Uk∧⋀i∈𝒫kxi​(s)),Y=\_{k=1}\^{K}(U\_{k}\_{iP\_{k} }x\_{i}(s)), |
| (1) |
where 𝒫kP\_{k} is route kk’s prerequisite set. A readiness bottleneck is an unresolved condition that belongs to at least one currently viable route. Equation 1 motivates two testable signatures under a fixed-route / viable-route interpretation. First, within a fixed viable route, an unresolved non-redundant prerequisite constrains the route’s attainable continuation success. Second, when newly introduced bypass routes are behaviorally reachable by the continuation policy and do not alter the focal completion operator, the marginal value of the focal prerequisite is expected to decrease as those alternative routes become available. We test both signatures empirically rather than treating them as unconditional algebraic consequences of Eq. 1.

#### Real completion defines bottleneck value.

Let R∈[0,1]R[0,1] denote the benchmark-normalized terminal outcome; for binary tasks RR is the success indicator, while graded benchmarks retain their normalized score. For a verified temporally extended completion operator oio\_{i} and an equal-budget control oi0o\_{i}\^{0} that leaves cic\_{i} unresolved (Sutton et al., 1999), define the terminal-outcome option value

| QRπ(ht,o):=𝔼π[R∣ht,o],BCAt,iπ:=QRπ(ht,oi)−QRπ(ht,oi0).Q\_{R}^(h\_{t},o):={E}_[R h\_{t},o],\_{t,i}^:=Q\_{R}^(h\_{t},o\_{i})-Q\_{R}^(h\_{t},o\_{i}\^{0}). |
| (2) |
BCA is therefore relative to the current history, continuation policy, and specified completion/control pair. Because QRπQ\_{R}^ evaluates the terminal outcome after the temporally extended operator and subsequent continuation, it includes all downstream state, observation, history, and action changes induced by completion.

With MM independent continuations from each matched branch, we estimate Eq. 2 by

| PCG^t,i=1M​∑m=1MRt,i+,m−1M​∑m=1MRt,i0,m,{PCG}\_{t,i}={1}{M}\_{m=1}\^{M}R\_{t,i}\^{+,m}-{1}{M}\_{m=1}\^{M}R\_{t,i}\^{0,m}, |
| (3) |
where Rt,i+,mR\_{t,i}\^{+,m} and Rt,i0,mR\_{t,i}\^{0,m} are terminal outcomes from the real-completion and matched-control branches, respectively. Thus PCG^t,i{PCG}\_{t,i} is the direct Monte-Carlo estimator of BCAt,iπBCA\_{t,i}^; our audit uses M=8M=8 continuations per branch (Appendix C).

#### Readiness certificates compress completion semantics.

For dense learning, each grounded candidate is represented by a readiness certificate

| ξt,i=(ci,bt,i,zt,i),zt,i∈{inactive,sat,unsat},\_{t,i}=(c\_{i},b\_{t,i},z\_{t,i}), z\_{t,i}\{ {inactive},{sat},{unsat}\}, |
| (4) |
where cic\_{i} specifies the prerequisite, bt,ib\_{t,i} binds its task entities, and zt,iz\_{t,i} records its grounded status. The certificate is a semantic abstraction of the full completion context: its purpose is to preserve the information needed to determine how the high-level action policy should change when the bottleneck is cleared. The real-completion audit directly tests this surrogate relation.

### 3 Related Work

#### Sequential credit and readiness.

Temporal abstraction and hierarchical credit provide the closest decision-theoretic context (Sutton et al., 1999; Peng et al., 2026). AgentPro and ToolPRMBench provide process supervision (Deng et al., 2025; Li et al., 2026a); BEACON assigns milestone-level temporal credit (Wang et al., 2026); Verified Critical Step Optimization tests action alternatives against final outcomes (Li et al., 2026b). Asking Before Acting, environment probing, Look Before You Leap, and WISE-Flow emphasize information gathering or prerequisites before execution (Chen et al., 2023; Song and Cai, 2026; Ye et al., 2026b; Zhou et al., 2026). Our unit is an unresolved state predicate whose completion has a measurable continuation value.

#### Privileged on-policy supervision and semantic surrogates.

OPSD and OPCD distill context-privileged teachers on student-induced states (Zhao et al., 2026a; Ye et al., 2026a); CREDIT, OPID, EDGE-OPD, and UCOB refine privileged supervision through input-, skill-, evidence-, or credit-aware signals (Shen et al., 2026a; Yang et al., 2026; Lazaridis et al., 2026; Tu et al., 2026; Zhao et al., 2026b; Zhao et al., 2026c). Our privileged object is a compact readiness certificate intended to stand in for the decision-relevant consequence of a richer post-completion context. Its role is established by fidelity to real completion: policy-shift alignment tests semantic preservation, while PCG calibration tests downstream value preservation. This also connects to analyses showing that privileged likelihood need not automatically equal outcome value (Nguyen et al., 2026) and motivates action-level rather than full-trace supervision for thinking models (Kaur et al., 2026).

#### Scientific-discovery agents.

ScienceAgentBench, DiscoveryBench, and SciAgentGym expose long workflows with explicit dependencies among data inspection, tool execution, validation, and interpretation (Chen et al., 2025; Majumder et al., 2025; Shen et al., 2026b), providing a complementary readiness test beyond procedural and search agents.

#### Relation to self-distillation.

Self-Distillation Policy Optimization (SDPO) uses feedback-conditioned predictions to provide dense on-policy supervision (Hübotter et al., 2026); other on-policy distillation approaches transfer teacher distributions from richer contexts (Zhao et al., 2026a; Ye et al., 2026a). Our distinction is not the use of KL divergence itself, but the construction of the supervision target: a synchronized teacher contrasts identical decision histories under a single grounded prerequisite being unsat versus sat. The resulting contrast targets the prepare-versus-commit decision, rather than copying a teacher policy or assigning general process credit.

### 4 Method: Bottleneck Distillation with Readiness Certificates

#### 4.1 Constructing grounded readiness certificates

A candidate condition ci∈𝒞c\_{i}C is a verifiable predicate over task state. Candidate templates are proposed once per domain from artifacts available when engineering the environment:

| 𝒞=Φ⁡(policies, tool schemas, task/state specifications, workflow docs).C=(policies, tool schemas, task/state specifications, workflow docs). |
| (5) |
At an on-policy decision state hth\_{t}, executable checkers ground this fixed candidate set into a certificate table

| gt=G⁡(𝒞,ht)={ξt,i}i∈𝒞,g\_{t}=G(C,h\_{t})=\{\_{t,i}\}\_{iC}, |
| (6) |
with ξt,i\_{t,i} defined in Eq. 4. Evidence-heavy tasks use support maps or artifact validators when the environment does not expose the required predicate directly.

For each available high-level action a∈𝒜taA\_{t} with canonical prefix y⁡(a)y(a), we compute a length-normalized prefix score and normalize over the finite canonical action set:

| ℓθ​(a∣ht)ℓ_(a h\_{t}) |
| =1|y⁡(a)|​∑jlog⁡pθ​(yj∣ht,y<j),={1}{|y(a)|}\_{j} p_(y\_{j} h\_{t},y\_{<j}), |
| pθA​(a∣ht) p_\^{A}(a h\_{t}) |
| =exp⁡ℓθ​(a∣ht)∑a′∈𝒜texp⁡ℓθ​(a′∣ht).={ℓ_(a h\_{t})}{\_{a^A\_{t} }ℓ_(a^ h\_{t})}. |
| (7) |
We refer to pθAp_\^{A} as the induced canonical-action distribution: because ℓθℓ_ is a length-normalized sequence score, it is a constructed high-level distribution rather than the exact marginal probability of a latent action under the autoregressive model. Tool arguments and free-form reasoning remain governed by the base outcome objective.
The canonical categories form a measurement space for relative preferences, not a restricted action interface at execution. Appendix G.1 compares this abstraction with tool-operation- and argument-template-level probes.

#### 4.2 RTA probes the semantic surrogate of completion

Let θ¯=sg⁡(θ)={sg}() be a synchronized stop-gradient copy of the current policy. The factual privileged teacher receives the grounded certificate table:

| ptF​(a)=πθ¯A​(a∣ht,gt).p\_{t}\^{F}(a)=\_{}\^{A}(a h\_{t},g\_{t}). |
| (8) |
For every open candidate ii, the matched completed certificate cfi⁡(gt){cf}\_{i}(g\_{t}) changes only the target certificate status from unsat to sat, while preserving its predicate semantics, entity bindings, all other certificates, interaction history, and available actions. We score

| ptCi​(a)=πθ¯A​(a∣ht,cfi⁡(gt)),RTAt,i​(a)=log⁡ptF​(a)−log⁡ptCi​(a).p\_{t}\^{C\_{i} }(a)=\_{}\^{A}(a h\_{t},{cf}\_{i}(g\_{t})),\_{t,i}(a)= p\_{t}\^{F}(a)- p\_{t}\^{C\_{i} }(a). |
| (9) |
With this factual-minus-completed convention, positive RTA denotes actions relatively favored while the prerequisite remains unresolved; consequently, the auxiliary update promotes preparation actions and suppresses actions whose preference emerges only after completion. We center the contrast under the student induced action distribution,

| r¯t,i​(a)=RTAt,i​(a)−𝔼a′∼pθA​RTAt,i​(a′),{r}\_{t,i}(a)=RTA\_{t,i}(a)-{E}\_{a^ p_\^{A} }RTA\_{t,i}(a^), |
| (10) |
and summarize its magnitude by mt,i=DJS(ptF∥ptCi)m\_{t,i}=D\_{JS}(p\_{t}\^{F}\|p\_{t}\^{C\_{i} }), using natural logarithms. The top-KK open candidates form the selected set ℬtB\_{t}.

The certificate representation is validated against execution. Let ht,i+h\_{t,i}\^{+} be the full history after executing oio\_{i} and ht,i0h\_{t,i}\^{0} the equal-budget matched-control history. For the original certificate-informed audit, gt,i+g\_{t,i}\^{+} is the post-completion table with the focal condition sat, while gt,i0g\_{t,i}\^{0} is the matched-control table with that condition unsat. In the same canonical action space, define

| Δ​πt,icert\_{t,i}\^{cert} |
| =ptCi−ptF,=p\_{t}\^{C\_{i} }-p\_{t}\^{F}, |
| Δ​πt,ireal\_{t,i}\^{real} |
| =πθ¯A(⋅∣ht,i+,gt,i+)−πθ¯A(⋅∣ht,i0,gt,i0).=\_{}\^{A}( h\_{t,i}\^{+},g\_{t,i}\^{+})-\_{}\^{A}( h\_{t,i}\^{0},g\_{t,i}\^{0}). |
| (11) |
The original cosine (0.78) therefore uses a shared-certificate protocol; the independent no-table audit (0.59) separately tests fidelity without this privilege (Appendix D). Their cosine similarity measures surrogate fidelity; pairs for which either shift is the zero vector are excluded from the cosine statistic. Separately, the correlation between mt,im\_{t,i} and PCG^t,i{PCG}\_{t,i} measures value fidelity.

#### Value interpretation.

Under the local Boltzmann relation pT​(a∣h,z)∝ρ⁡(a∣h)​exp⁡(QT​(h,z,a)/α)p\_{T}(a h,z)(a h)(Q\_{T}(h,z,a)/) with the same action prior ρ⁡(a∣h)(a h) under the matched open/completed certificate intervention, centering Eq. 9 removes the action-independent partition shift. This gives the soft-value interpretation in Appendix A; the real-completion audit in Eqs. 11 and 3 provides the empirical grounding. Crucially, this is a hypothetical open-versus-completed teacher contrast, not the advantage of the current student policy.

#### 4.3 From Certificate Contrasts to Readiness-Guided Policy Optimization

For nonempty ℬtB\_{t}, define

| St:=∑j∈ℬtmt,j,ωt,i:=mt,iSt,κt:=1−exp⁡(−Stβ),S\_{t}:=\_{jB\_{t} }m\_{t,j},\_{t,i}:={m\_{t,i} }{S\_{t} },\_{t}:=1-(-{S\_{t} }), |
| (12) |
and the readiness advantage proxy

| A^R​(ht,a)={κt​∑i∈ℬtωt,i​r¯t,i​(a),ℬt≠∅,0,ℬt=∅.{A}\_{R}(h\_{t},a)={cases}\_{t}\_{iB\_{t} }\_{t,i}{r}\_{t,i}(a),&B\_{t},\\[2.84526pt]
0,&B\_{t}=.{cases} |
| (13) |
This normalization lets ωt,i\_{t,i} encode the relative importance of selected bottlenecks, while κt\_{t} separately gates the total strength of the readiness signal. A local probe measures how the next action preference would change if a prerequisite were satisfied; it does not claim that changing one flag renders an entire conjunctive route ready.

We first construct a KL-regularized target action distribution that favors positive readiness proxy scores while remaining close to the current student action distribution (Zhan et al., 2023):

| qt∗=argmaxq∈Δ⁡(𝒜t){𝔼a∼q[A^R(ht,a)]−τDKL(q∥pθA(⋅∣ht))},τ>0,q\_{t}\^{*}=\_{q(A\_{t})}\{ {E}\_{a q}[{A}\_{R}(h\_{t},a)]- D\_{KL}(q\|p_\^{A}( h\_{t}))\},>0, |
| (14) |
whose unique solution on the support of pθAp_\^{A} is

| qt∗​(a)=pθA​(a∣ht)​exp⁡(A^R​(ht,a)/τ)∑a′∈𝒜tpθA​(a′∣ht)​exp⁡(A^R​(ht,a′)/τ).q\_{t}\^{*}(a)={p_\^{A}(a h\_{t})({A}\_{R}(h\_{t},a)/)}{\_{a^A\_{t} }p_\^{A}(a^ h\_{t})({A}\_{R}(h\_{t},a^)/)}. |
| (15) |
For a minibatch decision-state index set 𝒯mbT\_{mb}, define

| 𝒯B:={t∈𝒯mb:ℬt≠∅}.T\_{B}:=\{tT\_{mb}:B\_{t}\}. |
| (16) |
The training objective is

| ℒ=ℒGRPO+λ​ℒready,ℒready={1|𝒯B|∑t∈𝒯BDKL(sg(qt∗)∥pθA(⋅∣ht)),𝒯B≠∅,0,𝒯B=∅.L=L\_{GRPO}+\_{ready},\_{ready}={cases}{1}{|T\_{B}|}\_{tT\_{B} }D\_{KL}({sg}(q\_{t}\^{*})\|p_\^{A}( h\_{t})),&T\_{B},\\[5.69054pt]
0,&T\_{B}=.{cases} |
| (17) |
We refer to the resulting procedure as Bottleneck Distillation. The detached qt∗q\_{t}\^{*} is an auxiliary target rather than a separately deployed policy: minimizing ℒreadyL\_{ready} in Eq. 17 directly updates the student parameters θ through pθAp_\^{A}, jointly with the GRPO outcome objective. While high-value certificates remain open, this auxiliary term favors preparation over premature commitment; when no candidate is selected, it vanishes and GRPO continues to optimize task outcomes. In practice, certificate counterfactuals are scored in one packed teacher batch sharing the cached interaction prefix; the synchronized stop-gradient teacher is refreshed at each optimizer update. High-level action canonicalization, update ratios, and pseudocode are given in Appendix G.

#### Interpretation of the policy update.

Equations 14–15 construct a readiness-guided target using a surrogate advantage; Eq. 17 then updates the actual student policy alongside GRPO. Under the stated Boltzmann assumption, centered RTA estimates a contrast between hypothetical unsat/sat teacher action values, rather than the current-policy advantage Qπ​(h,a)−Vπ​(h)Q^(h,a)-V^(h). Consequently, the auxiliary KL objective does not, by itself, guarantee monotonic improvement of true environment return. The task-success and commitment gains are measured in downstream policy evaluations; real-completion audits separately validate the readiness signal.

#### 4.4 Real completion calibrates the surrogate

The environment audit starts from the same saved state and separates four branches: factual, certificate-only, real completion, and matched control. The certificate-only branch changes the target readiness certificate to sat while leaving the environment and interaction history untouched. The real-completion branch executes the verified minimal operator that satisfies the prerequisite and retains every naturally induced observation and history update. The matched control consumes the same interaction/tool budget while leaving the prerequisite unresolved. Certificate-only versus real completion tests whether the semantic surrogate preserves the actual completion-induced policy shift; real completion versus matched control produces PCG\^{PCG} and tests long-horizon value.

### 5 Experimental Setup

#### Benchmarks.

We evaluate five readiness regimes. Procedural tasks use τ3\^{3} and MAC-Bench. For MAC-Bench, we evaluate 1,752 task instances featuring dynamic adversarial pressure and executable atomic rules (Zhao et al., 2026d). Stateful interaction uses ToolSandbox and AppWorld-UL. Evidence-intensive tasks use τ-Knowledge and a text-only GAIA subset. Scientific discovery uses the verified ScienceAgentBench split, SciAgentGym, and DiscoveryBench. Scientific conditions are generated from tool dependencies, workflow artifacts, executable analyses, and evidence/validation requirements. Appendix F summarizes benchmark-specific readiness sources, and Appendix M reports per-benchmark results.
Train/test separation follows benchmark-native splits when available and otherwise uses task- or template-disjoint evaluation; conditions are proposed from training-domain policies, schemas, and workflow artifacts without inspecting held-out answers or grader outcomes. The split and checker-provenance inventory is specified in Appendix F.1.

#### Baselines and matched budgets.

We compare GRPO, process-reward shaping (Deng et al., 2025; Li et al., 2026a; Shao et al., 2024), BEACON-style milestone credit (Wang et al., 2026), full-context OPSD/OPCD (Zhao et al., 2026a; Ye et al., 2026a), CREDIT (Shen et al., 2026a), and OPID (Yang et al., 2026). A dedicated same-privilege experiment gives every readiness method the same grounded condition table, cached on-policy states, teacher-call count, and reported FLOP budget. It compares scalar readiness reward, direct privileged action distillation, shuffled interventions, and RTA intervention.
The cross-method main results do not grant identical certificate access to every baseline; the controlled same-privilege comparison instead isolates the added value of the matched UNSAT/SAT contrast.

#### Models.

Main training uses Qwen3-4B-Instruct-2507. Cross-model evaluation includes gpt-oss-20b and Qwen3-30B-A3B-Instruct-2507. The thinking-model study uses Qwen3-8B with thinking enabled and disabled under the same training states. We report task success, self-correction/verification frequency, premature commitment, excess preparation, and readiness-calibration metrics.

#### Statistical protocol.

Training comparisons are repeated across independent random seeds, while uncertainty for paired completion audits is estimated with benchmark-stratified, task-clustered bootstrap resampling so multiple condition pairs from the same task are not treated as independent. Main tables report point estimates for readability; seed-level and clustered confidence intervals are summarized alongside the central claims and in Appendix H.

### 6 Results: From Verified Completion to Agent Training

#### 6.1 Does Verified Prerequisite Completion Improve Downstream Outcomes?

Matched continuation forks estimate Bottleneck Completion Advantage through PCG. Across 2,643 audited state–condition pairs, the macro-average across the six prerequisite families is a +14.8-point gain in normalized continuation return, while the corresponding family-macro control gain is +1.1 points (Table 1). For binary benchmarks this quantity is exactly the success-probability gain; graded scientific outcomes use their normalized benchmark score. The long-horizon effect spans policy, evidence, state, interaction, and scientific-workflow conditions.

Table 1: Matched real-completion audit. PCG is the change in normalized terminal return over an equal-budget control; binary tasks reduce to success-probability gain.

| Condition family |
| Pairs |
| Control return(%) |
| Completed return(%) |
| PCG↑ |
| Irrelevant-action gain |
| Evidence sufficiency |
| 514 |
| 37.8 |
| 58.5 |
| +20.7 |
| +1.4 |
| Required state observed |
| 436 |
| 44.6 |
| 61.0 |
| +16.4 |
| +1.1 |
| Policy / compliance check |
| 603 |
| 50.9 |
| 65.0 |
| +14.1 |
| +0.9 |
| Clarification / confirmation |
| 347 |
| 47.2 |
| 58.8 |
| +11.6 |
| +1.0 |
| Scientific workflow prerequisite |
| 421 |
| 33.5 |
| 49.6 |
| +16.1 |
| +1.6 |
| Execution input / identifier |
| 322 |
| 53.8 |
| 63.5 |
| +9.7 |
| +0.6 |
| Macro average |
| 2,643 |
| 44.6 |
| 59.4 |
| +14.8 |
| +1.1 |
The sufficient-component model yields two additional predictions. First, a route with open non-redundant components should exhibit a readiness ceiling: high continuation success is nearly absent below the route-readiness threshold, while fully ready states can still fail because UkU\_{k} in Eq. 1 remains unresolved. Second, pathway substitution predicts that adding verified alternative routes that bypass the focal condition lowers the value of completing that condition, because successful continuations can proceed without it. Both patterns appear in Figure 2, turning the route-relative definition into two directly testable signatures.

Figure 2: Route-relative bottleneck signatures in the controlled testbed. A: Readiness ceiling. Low route readiness constrains attainable continuation return: states with few satisfied route prerequisites rarely achieve high continuation success, while fully ready states can still fail because route-external factors remain unresolved. B: Pathway substitution. Adding verified alternative pathways reduces the value of completing the focal prerequisite and increases the fraction of continuations that switch to another route. The figure is rendered externally for readability; all values come from the controlled route generator described in Appendix E.

#### 6.2 Can Readiness Certificates Capture Completion-Induced Decisions?

The four-branch audit calibrates the readiness certificate against real bottleneck completion. The certificate-only branch changes the represented readiness state while preserving the original interaction history; the real-completion branch executes the prerequisite and exposes the full resulting context. In the shared canonical action space, the two induced policy shifts have cosine alignment 0.78, showing that the compact certificate preserves much of the direction of the real completion effect. The second calibration asks whether certificate sensitivity predicts long-horizon value: RTA–PCG Spearman correlation is ρ=0.66=0.66 with a task-clustered 95% bootstrap interval of [0.61,0.70][0.61,0.70]. Within-family calibration remains positive, and Appendix Table 16 shows that it remains stable across training checkpoints.
Because the original real-completion branch received the updated sat certificate, we tested shifts without shared certificate information. In 300 stratified pairs, alignment was 0.62 with the real-completion certificate held unsat, 0.59 without the certificate table, and 0.17 for a family/action-matched wrong-condition null. The no-table comparison is the more independent fidelity check; 0.78 is the original certificate-informed comparison. Appendix D gives the audit protocols and PCG split-half reliability. A 4/4 continuation split yields reliability 0.65; the approximate disattenuated correlation is 0.74 under classical independent-error assumptions, not a replacement for the measured ρ=0.66=0.66.

Table 2: Four-branch validity test averaged across condition families. Policy shift is DJ​SD\_{JS} from the factual branch; directional alignment is cosine similarity with the real-completion action shift. In this original audit, the real-completion branch received the updated SAT certificate; independently controlled alignments appear in Table 5.

| Branch |
| Environment condition |
| Certificate state |
| Policy shift |
| Direction align↑ |
| Terminal return |
| Factual |
| open |
| UNSAT |
| – |
| – |
| 43.5 |
| Certificate-only |
| open |
| SAT |
| 0.181 |
| 0.78 |
| 44.9 |
| Real completion |
| completed |
| SAT |
| 0.206 |
| 1.00 |
| 59.4 |
| Matched control |
| open |
| UNSAT |
| 0.028 |
| 0.09 |
| 44.6 |
We next test ranking within structured candidate spaces. In the controlled falsification testbed, each state receives route-relevant prerequisites, correlated-but-nonblocking predicates, and irrelevant metadata predicates. Ranking by local sensitivity yields AUROC 0.86 and Precision@3 0.79, compared with 0.61/0.48 for raw teacher likelihood under full privileged context. We then repeat the negative-candidate construction inside τ3\^{3}, ToolSandbox, and GAIA-Text; Panel B of Table 3 tests whether the separation survives real benchmark states rather than relying on the controlled logical generator.

Table 3: Negative-candidate falsification. Panel A uses the controlled route testbed; Panel B repeats correlated-but-nonblocking candidates on real benchmark states.

| Setting / candidate |
| DJ​SD\_{JS} or target PCG |
| Control PCG |
| Ranking statistic |
| A |
| Route-relevant prerequisite |
| 0.214 |
| +15.1 |
| Top-3 78.6% |
| Correlated, non-blocking marker |
| 0.071 |
| +1.9 |
| Top-3 24.3% |
| Irrelevant metadata predicate |
| 0.029 |
| +0.4 |
| Top-3 8.7% |
| B |
| τ3\^{3} |
| +13.7 |
| +1.8 |
| AUC 0.82 |
| ToolSandbox |
| +16.1 |
| +2.0 |
| AUC 0.84 |
| GAIA-Text |
| +19.2 |
| +2.6 |
| AUC 0.79 |

#### 6.3 Can Certificate Contrasts Supervise Agent Training?

We test whether the readiness-guided update of the student policy improves outcomes and commitment timing. Table 4 reports family-level task success. Here premature commitment is the fraction of action decisions that execute or commit while at least one high-value prerequisite remains unresolved, and excess preparation is the normalized number of additional search / inspect / ask actions taken after all relevant prerequisites have already been satisfied. Gains appear across procedural compliance, stateful interaction, search/evidence, and scientific discovery. MAC-Bench contributes an adversarial setting where task pressure encourages procedural shortcuts; science benchmarks add long workflows where analysis and validation prerequisites precede final scientific outputs. Bottleneck Distillation improves final success while reducing premature commitment and redundant preparation.

Table 4: Family-level main results on the instruction backbone.
Each family score is the unweighted mean of its constituent
benchmark scores. Scientific includes ScienceAgentBench,
SciAgentGym, and DiscoveryBench. Avg. success reports the
unweighted mean across the four families, expressed as
mean ± standard deviation across three independent
training seeds.

| Method |
| Procedural / MAC |
| Stateful |
| Evidence / Search |
| Scientific |
| Avg. success↑ |
| Premature commit↓ |
| Excess prep.↓ |
| GRPO |
| 45.12 |
| 48.37 |
| 31.00 |
| 27.80 |
| 38.07±0.23 |
| 20.20 |
| 0.43 |
| Process reward shaping |
| 46.57 |
| 50.54 |
| 31.35 |
| 28.58 |
| 39.26±0.44 |
| 16.10 |
| 0.77 |
| BEACON-style milestone RL |
| 46.85 |
| 50.33 |
| 34.24 |
| 30.21 |
| 40.40±0.40 |
| 15.00 |
| 0.64 |
| Full-context OPSD/OPCD |
| 48.86 |
| 51.87 |
| 35.19 |
| 31.72 |
| 41.91±0.79 |
| 11.20 |
| 0.57 |
| OPID |
| 49.62 |
| 52.05 |
| 35.32 |
| 32.42 |
| 42.35±0.24 |
| 10.50 |
| 0.54 |
| CREDIT |
| 49.52 |
| 52.43 |
| 36.13 |
| 32.55 |
| 42.66±0.20 |
| 9.80 |
| 0.51 |
| Bottleneck Distillation |
| 52.74 |
| 55.30 |
| 39.71 |
| 36.68 |
| 46.10±0.85 |
| 5.90 |
| 0.36 |
A matched-budget experiment isolates the contribution of readiness-specific policy supervision under identical readiness privilege. All methods receive the same cached student states, certificate table, and teacher-call/FLOP budget. RTA reaches 46.1 success, 5.9 premature commitment, and PCG-ranking P@3 of 0.79, compared with 43.4/10.2/0.55 for full-context action distillation under the same 1.25×× budget. Appendix Table 15 reports the complete comparison; Appendix K additionally spends the extra compute on productive rollout / optimization work, with the same method ordering.
Thus the overall 46.1 versus 42.7 comparison includes differing system interfaces, whereas the 46.1 versus 43.4 comparison controls certificate privilege and theoretically matched training FLOPs. The numerical distinction between evaluation pools and averages is detailed in Appendix N.

#### Commitment, transfer, and automatic construction.

The learned policy changes both sides of the readiness decision: P⁡(commit∣all​relevant​SAT)P(commitall\ relevant\ SAT) is 69.2/72.5/76.8 for GRPO/CREDIT/Bottleneck Distillation, whereas P⁡(commit∣∃high​-​PCG​UNSAT)P(commit\ {high{-}PCG\ UNSAT}) is 21.4/10.6/5.4. The student receives no readiness certificates at evaluation and still outperforms CREDIT on Composition/Condition-Holdout/Evidence-Depth/Domain OOD (43.5/41.2/40.3/36.8 vs. 39.1/36.6/35.2/32.6) and on Qwen3-8B Thinking (52.6 vs. 49.2 success). Automatic LLM proposal plus mechanical verification reaches 96.8 Candidate F1, 97.4 Status F1, P@3=0.79, and 45.8 success versus 46.5 with manual double annotation. Full commitment, OOD/thinking, construction, cross-backbone, and grounding-noise results are in Appendices J and M.
Additional follow-up audits found a 0.87 correlation between fine-grained and canonical rankings, 81.5% correct consequential next-step choices in a multi-prerequisite controlled audit, and a drop from 46.1% to 40.2% under persistent 20% false-positive grounding errors. These tests characterize representation and grounding limits rather than changing the base training objective (Appendices G.1, E.1, and M.1).

### 7 Conclusion

Readiness bottlenecks are route-relative prerequisites whose real completion changes the value of the remaining trajectory. Our central result is that this expensive completion context can be represented, for learning, by a compact readiness certificate: certificate-only and real-completion action shifts align at 0.78 cosine similarity in the certificate-informed audit (0.59 with the certificate table removed in a separate 300-pair control), while RTA sensitivity correlates with downstream PCG at ρ=0.66=0.66 across 2,643 audited state–condition pairs. Across the six prerequisite families, real completion yields a +14.8-point macro-average gain in normalized continuation return. These calibrations support, with the stated dependence on grounding quality, the certificate as a decision-relevant semantic surrogate of bottleneck completion.

Bottleneck Distillation constructs a readiness-guided distillation target and directly optimizes the student policy jointly with GRPO. Empirically, it raises average success from 42.7 to 46.1 over the strongest non-ours baseline while reducing premature commitment from 9.8 to 5.9. The resulting interface separates expensive execution from dense learning: real completion defines and validates bottleneck value, while the compact certificate carries the decision semantics needed to train when an agent should keep preparing and when it is ready to act.

### 8 Limitations

Our method relies on sufficiently grounded prerequisite information during training. Automated proposal reduces manual enumeration, but unsupported status guesses degrade the supervision; executable predicates, validated artifacts, or calibrated evidence-grounded judgments are possible grounding interfaces, not interchangeable guarantees. One-at-a-time RTA contrasts measure local decision effects and may miss interactions that require jointly changing several unresolved conditions; composite predicates provide one extension. Canonical action prefixes support stable ranking across the tested variants but do not measure exact semantic-action probabilities and may be inadequate for fine-grained tool arguments. Persistent false-positive grounding errors can reduce success below a strong baseline.

### Reproducibility Statement

The task structure and terminal-outcome completion value are specified by Eqs. 1–3; the readiness certificate and surrogate-fidelity shifts are specified by Eqs. 4 and 11; the training method is specified by Eqs. 5–17, including explicit definitions of ℬtB\_{t}, ωt,i\_{t,i}, κt\_{t}, and 𝒯BT\_{B}. Appendix A gives the optional successor-occupancy and soft-value interpretations; Appendix B specifies automatic candidate construction and mechanical verification; Appendix C gives the exact four-branch continuation protocol; Appendix E defines the bottleneck falsification and route-substitution testbed; Appendix F gives benchmark-specific readiness mappings; Appendix G reports action canonicalization, packed candidate batching, teacher synchronization, GRPO/readiness update ratio, continuation allocation, hyperparameters, and compute matching; Appendix H reports seed-level and clustered uncertainty; Appendix I reports lexical and completion-operator robustness; Appendix J reports detailed generalization, commitment, and construction results; Appendix M reports per-benchmark results. Appendix D adds certificate-independent audit controls and PCG reliability; Appendices F.1, E.1, G.1, M.1, and L document the associated follow-up analyses.

### AI Use Statement

Generative AI tools were used for literature discovery, research brainstorming, hypothesis and conceptual-framework refinement, experimental-design discussion, manuscript drafting/editing, LaTeX formatting, and code assistance. Human authors verified the resulting literature claims, mathematical formulations, experimental methodology, implementation, data processing, and result interpretation, and take responsibility for the final manuscript and artifacts.
