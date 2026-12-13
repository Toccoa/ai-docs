# 原文存档｜Relay-Router: A Model Routing System for Real-World Agents

> 来源：arXiv 2612.10269　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.10269
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Model routing aims to deliver frontier agent quality at lower inference cost, yet routers calibrated on list prices and static single-turn benchmarks falter in real-world workflows. In practice, task bottlenecks often surface only after environment interaction, making upfront dispatch unreliable; meanwhile, frequent mid-task switching triggers costly prefix-cache rewrites, and weaker models inflate both step counts and multi-turn rework. We present Relay-Router, which jointly models prefix-cache billing and usage inflation offline to select partner models by actual cost under quality constraints. At runtime, a fine-tuned 4B discriminative router leverages paired model cards and retrieved same-pair outcomes for two-stage relay routing: clear routine requests go directly to the weak model, while remaining tasks run on the strong model for the first three working steps before a single optional handoff. This bounds cache-rewrite overhead while adapting to recurring tasks without retraining. We also build a controlled user simulator grounded in large-scale real session statistics for fair, closed-loop multi-turn evaluation of task quality and actual cost. Across three model pairs in single-turn, multi-turn, and cross-harness multi-agent evaluations on TwinRouterBench∗, Relay-Router matches strong-model pass rates (−0.5%-0.5\% on average, −2.1%-2.1\% at worst) while cutting mean actual cost by about 42% (up to 62%). At matched cost, it outperforms random routing by 3.0% on average, surpassing eight mainstream baselines (vs. 2.4% for the runner-up, R2-Router).

Figure 1: Actual inference cost savings and overall pass-rate differences of Relay-Router relative to Strong Throughout across the nine settings. Dashed lines denote cost-matched random routing; vertical distance above each line indicates matched-cost net gain.

### 1 Introduction

Large language model (LLM) applications are shifting from single-turn question answering to agentic workflows that interleave multi-step tool use with multi-turn human–AI collaboration. Frontier models excel at planning and execution but carry steep inference costs, whereas lightweight models already handle a large share of everyday requests. Model routing aims to capture the best of both worlds by matching requests to models of suitable capability and price without modifying model weights. Yet recent independent evaluations reveal a stark gap: at matched cost, many existing routers fail to outperform random assignment between curated models [1]. This shortfall stems from five properties of production agent workloads that break the simplifying assumptions of conventional routers:

1. 
Complex cache billing and usage inflation. Differentiated prefix-cache read/write rates, finite cache time-to-live (TTL) windows, and provider-specific billing tiers compound weak-model usage inflation, where weaker models consume more steps and tokens on the same task. Cost estimates based on nominal list prices or call shares thus substantially overstate actual savings.

2. 
Workload skew and delayed complexity. Although lightweight models suffice for routine requests, the true bottlenecks of complex tasks often surface only after several steps of environment interaction, making upfront one-shot dispatch from the initial prompt unreliable.

3. 
Costly mid-task switching. As tool-use loops accumulate long contexts, entering a model without an active prefix cache (on first entry or after TTL expiry) triggers a full cache write of the prefix, while switching back to the strong model bills all intervening context growth at its higher rate. Frequent or late switches thus incur heavy rewrite overhead.

4. 
Recurring yet shifting workloads. Production traffic repeatedly revisits related codebases, toolsets, and workflow patterns while evolving over time. Static policies frozen after offline training cannot leverage runtime feedback, whereas repeatedly retraining router weights imposes high maintenance overhead.

5. 
Dynamic multi-turn interaction. Real sessions unfold across multiple turns as users disclose requirements progressively, clarify ambiguities, and request rework upon errors. Single-turn benchmarks and static log replay miss both switch-induced trajectory shifts and rework costs, whereas unconstrained LLM user role-play suffers from over-compliance and premature constraint leakage that distort cross-router comparisons.

We present Relay-Router, a routing framework built around the cache economics and interaction dynamics of agentic workflows (Figure 2). Relay-Router first pairs models offline by actual inference cost under quality constraints, jointly modeling itemized prefix-cache billing and weak-model usage inflation. During execution, a fine-tuned 4B discriminative router in the Jev paradigm [2] performs two-stage relay routing: clear routine requests go directly to the weak model, while remaining tasks run on the strong model for the first three working steps to probe the environment before the same 4B model—reused without extra training—decides from the early trajectory whether to hand off once to the weak model. Limiting each task to at most one early switch strictly bounds cache-rewrite overhead, while logging objectively verified task outcomes to an external experience store and retrieving them with explicit similarity scores lets the router adapt to recurring tasks without weight updates. Complementing the router, we build a controlled user simulator grounded in large-scale real coding sessions for fair, closed-loop multi-turn evaluation of task quality and actual cost.

Figure 2: Architecture of Relay-Router: (a) offline partner selection; (b) online two-stage relay routing with in-context experience reuse.

We evaluate Relay-Router on TwinRouterBench∗, a 466-task benchmark adapted from TwinRouterBench [4] comprising 410 routine tasks and 56 containerized terminal tasks (Section 6.1; Figure 1). Experiments span nine settings across three cross-provider and same-family model pairs—Claude Opus 5.5 with GLM-5.3 Flash (og), Claude Opus 5.5 with DeepSeek V4.1 Flash (od), and GPT-6.1 Sol with GPT-6 Luna (sl)—under single-turn execution, dynamic multi-turn interaction, and cross-harness multi-agent orchestration on Raven [3]. Under actual cost accounting, Relay-Router matches strong-model pass rates across all settings (−2.1%-2.1\% to +0.6%+0.6\%) while cutting actual inference cost by 13%–62% (about 42% on average). At matched cost, it outperforms random routing in every setting (+0.8%+0.8\% to +5.3%+5.3\%), achieving the highest mean net gain (+3.0%+3.0\% vs. +2.4%+2.4\% for the runner-up, R2-Router)—ranking first in five settings and within 0.3%0.3\% of the top baseline in the remaining four.

Our main contributions are threefold:

• 
Actual-cost modeling and partner selection. We formulate an inference cost model capturing itemized prefix-cache billing and weak-model usage inflation, characterize cost-saving regimes across call schedules, and validate leave-one-out single-relay cost prediction on od complex-task logs (+5.5%+5.5\% aggregate cost bias). This supports a partner-selection workflow that decouples offline cost screening from quality-constrained validation.

• 
Two-stage single-relay routing with in-context experience reuse. Conditioned on paired model cards and retrieved pair-specific outcomes, our 4B discriminative router combines upfront offloading with a bounded three-step relay to cut routine spend while preserving complex-task pass rates. A single set of weights serves multiple model pairs, transfers directly from Stage-1 training to mid-task relay checks without additional training, and adapts to recurring tasks via an external experience store without parameter updates.

• 
Controlled multi-turn evaluation. Grounded in state–action transition statistics from re-annotated SWE-chat sessions, our controlled user simulator combines interface-preserving progressive task splits, pre-send guardrails, and common random numbers for fair closed-loop evaluation against eight mainstream routers across single-turn, multi-turn, and cross-harness settings.

We will release our code, TwinRouterBench∗ benchmark, controlled user simulator, experimental logs, and router weights.

### 2 Problem Formulation and System Architecture

An agentic workflow’s inference cost depends on its full multi-step trajectory and prefix-cache state rather than the list price of an isolated call. Below, we cast agent routing as joint partner selection and policy optimization under a pass-rate constraint, show how asymmetric prefix-cache billing favors early one-way handoffs, and overview the Relay-Router architecture.

#### 2.1 Multi-Step Agent Routing Problem

Consider a candidate pool ℳ={M1,…,ML}M=\{M_{1},,M_{L}\} whose models vary in capability, itemized token pricing, prefix-cache rules, cache time-to-live (TTL), and tool-use behavior. Given tasks x∼𝒟ex_{e} arriving in deployment epoch ee, executing a single- or multi-turn session with a strong–weak pair ℳpair=(Ms,Mw)M_{pair}=(M_{s},M_{w}) under routing policy π produces a trajectory of T=T⁡(x,π)T=T(x;) working steps:

| ξ⁡(x,π)={(Ht−1,mt,yt,ot,δt)}t=1T,(x;)=\{(H_{t-1},m_{t},y_{t},o_{t},_{t})\}_{t=1}^{T}, |
where t∈{1,…,T}t\{1,,T\} indexes working model calls; Ht−1H_{t-1} is the public context before step tt (system prompt, tool schemas, disclosed user requirements, plus prior assistant outputs y1:t−1y_{1:t-1} and tool or user observations o1:t−1o_{1:t-1}); mt∈{Mw,Ms}m_{t}\{M_{w},M_{s}\} is the model invoked at step tt; and δt_{t} is the wall-clock gap since step t−1t-1, shaped by tool execution and user response latency. Unlike stateless single-turn QA, both the horizon T⁡(x,π)T(x;) and future observations oto_{t} depend causally on earlier model choices.

In general, π can choose mtm_{t} at each step using the initial request, partial trajectory, paired model cards, and an external experience store ℳmemM_{mem}. In our primary cost-reduction setting, we are given a strong primary model Ms∈ℳM_{s}M and seek a weak partner Mw∈ℳM_{w}M and policy π that minimize expected total cost—actual execution cost CrealC_{real} plus router overhead CdecC_{dec}—while keeping end-to-end pass rate within ϵ≥0≥ 0 of running MsM_{s} throughout:

| minMw∈ℳ,π⁡𝔼x∼𝒟e​[Creal​(ξ⁡(x,π))+Cdec​(x,π)]_{M_{w}M,}{E}_{x_{e} }[C_{real}((x;))+C_{dec}(x;)] |
| s.t.𝔼x∼𝒟e​[Pass​(ξ⁡(x,π))]≥𝔼x∼𝒟e​[Pass​(ξ⁡(x,Ms))]−ϵ.s.t.{E}_{x_{e} }[Pass((x;))]≥{E}_{x_{e} }[Pass((x;M_{s}))]-. |
Because our 4B discriminative router runs in a single ∼15 ms forward pass, CdecC_{dec} is negligible relative to CrealC_{real}. In our experiments, we set ϵ=3%=3\% on the 56 complex tasks by calibrating two-stage thresholds (τ1,τ2)(_{1},_{2}) once on single-turn dsh (Sections 4.3 and 6.1). Symmetrically, when augmenting a weak primary model with a strong partner to meet a target pass-rate floor, the objective and constraint swap roles (Section 3.4).

#### 2.2 Prefix-Cache Billing and Switching Cost

Let 𝐩m=(pmin,pmout,pmwrite,pmread)p_{m}=(p_{m}^{in},p_{m}^{out},p_{m}^{write},p_{m}^{read}) denote model mm’s per-token rates for uncached input, billed output, prefix-cache write, and prefix-cache read, with cache window TTLmTTL_{m} (subscripts ss and ww denote MsM_{s} and MwM_{w}). Along an append-only context segment without compaction or rewriting, step-tt input length grows as Lin​(t)=Lin​(t−1)+Δ​Lnew​(t)L_{in}(t)=L_{in}(t-1)+ L_{new}(t) from Lin​(0)=0L_{in}(0)=0, where Δ​Lnew​(t) L_{new}(t) counts all tokens added to public history since step t−1t-1 (the prior assistant reply, tool arguments, and tool or user outputs). Hidden reasoning tokens omitted from public history are excluded, newly generated outputs Nout​(t)N_{out}(t) are not cached until a subsequent input write, and any context compaction or rewrite resets prefix matching.

Under native provider billing, Lin​(t)L_{in}(t) splits into three disjoint counts—uncached input UtU_{t} (e.g., prompts below minimum cacheable size or unaligned trailing blocks), cache write WtW_{t}, and cache read RtR_{t} (with pmwrite=pminp_{m}^{write}=p_{m}^{in} when no write surcharge applies)—giving step and trajectory costs:

| Cmt​(t)=Ut​pmtin+Wt​pmtwrite+Rt​pmtread+Nout​(t)​pmtout,Ut+Wt+Rt=Lin(t),Creal(ξ)=∑t=1TCmt(t)+Caux,{gathered}C_{m_{t} }(t)=U_{t}p_{m_{t} }^{in}+W_{t}p_{m_{t} }^{write}+R_{t}p_{m_{t} }^{read}+N_{out}(t)p_{m_{t} }^{out},\\
U_{t}+W_{t}+R_{t}=L_{in}(t), C_{real}()=_{t=1}^{T}C_{m_{t} }(t)+C_{aux},{gathered} |
where CauxC_{aux} covers lightweight auxiliary calls excluded from working steps (Section 2.3). All live runs and Section 6 evaluations use this exact four-tier formula. For closed-form analysis and offline cost extrapolation in Section 3, we abstract away block-alignment and minimum-length effects and assume each model retains the prefix cache from its latest call. Let tprev​(mt)<tt_{prev}(m_{t})<t be the most recent step invoking mtm_{t}, with cached length Lcache​(mt,t−1)=Lin​(tprev​(mt))L_{cache}(m_{t},t-1)=L_{in}(t_{prev}(m_{t})) (00 on first use) and elapsed interval δmt​(t)=∑j=tprev​(mt)+1tδj_{m_{t} }(t)=_{j=t_{prev}(m_{t})+1}^{t}_{j}. Let ηt∈{0,1}_{t}\{0,1\} indicate an active cache (ηt=1_{t}=1 iff the prefix is unaltered, mtm_{t} was called previously, δmt​(t)≤TTLmt_{m_{t} }(t)≤TTL_{m_{t} }, and the provider’s cache lookback limit holds). Setting Lhit​(t)=ηt​Lcache​(mt,t−1)L_{hit}(t)=_{t}L_{cache}(m_{t},t-1) and billing all cache misses at pmtwritep_{m_{t} }^{write} (Ut=0U_{t}=0, Rt=Lhit​(t)R_{t}=L_{hit}(t), Wt=Lin​(t)−Lhit​(t)W_{t}=L_{in}(t)-L_{hit}(t)) simplifies step cost to:

| Cmt​(t)=Lhit​(t)​pmtread+(Lin​(t)−Lhit​(t))​pmtwrite+Nout​(t)​pmtout.C_{m_{t} }(t)=L_{hit}(t)p_{m_{t} }^{read}+(L_{in}(t)-L_{hit}(t))p_{m_{t} }^{write}+N_{out}(t)p_{m_{t} }^{out}. |
Thus, consecutive calls to a model with an active cache write only newly appended tokens; revisiting a model whose earlier cache remains valid reuses its old prefix while writing all intervening additions; and calling a model on cold start or after TTL or lookback expiry (ηt=0_{t}=0) writes the entire prefix. Relative to keeping a continuous active cache on mtm_{t} (Lhit​(t)=Lin​(t−1)L_{hit}(t)=L_{in}(t-1)), a cold or expired entry at step tt incurs an immediate rewrite surcharge of:

| Δ​Cswitch​(t)=Lin​(t−1)​(pmtwrite−pmtread). C_{switch}(t)=L_{in}(t-1)(p_{m_{t} }^{write}-p_{m_{t} }^{read}). |
Crucially, switching cost is directionally asymmetric. Because strong–weak write–read spreads typically satisfy hs=pswrite−psread≫hw=pwwrite−pwreadh_{s}=p_{s}^{write}-p_{s}^{read} h_{w}=p_{w}^{write}-p_{w}^{read}, handing off early from MsM_{s} to MwM_{w} pays the small spread hwh_{w} on a short prefix Lin​(t−1)L_{in}(t-1) while sparing MsM_{s} from writing long trailing contexts—earning a tail write saving Etail=hs​(LT−Ks)E_{tail}=h_{s}(L_{T}-K_{s}), where LTL_{T} is the final input length and KsK_{s} is the prefix length at MsM_{s}’s last call (Section 3.1). Conversely, switching back to MsM_{s}—even with an active cache—bills all intervening weak-model context growth at the high write rate pswritep_{s}^{write} (eroding EtailE_{tail}; Figure 3), and repeated alternation stretches the step and time gaps δs​(t)_{s}(t) between strong calls until lookback or TTL limits force a full rewrite of Lin​(t)L_{in}(t) at pswritep_{s}^{write}.

Switching should therefore be early, one-way, and free of return calls to MsM_{s}: this preserves EtailE_{tail}, keeps trailing steps on MwM_{w}’s cheaper cache, and prevents early weak-model mistakes from corrupting context (Section 4.1). Accordingly, we restrict π to three task-level routes decided at arrival (t=0t=0) and after k=3k=3 strong working steps:

| r(x;π)∈{Route 1: Weak Solo,Route 2: Single Relay (after k strong steps),Route 3: Strong Throughout}.r(x;)\{Route 1: Weak Solo,Route 2: Single Relay (after $k$ strong steps),Route 3: Strong Throughout\}. |
Route 1 sets mt=Mwm_{t}=M_{w} for all tt, Route 3 sets mt=Msm_{t}=M_{s} for all tt, and Route 2 sets mt=Msm_{t}=M_{s} for t≤kt≤ k and mt=Mwm_{t}=M_{w} for t>kt>k, guaranteeing at most one strong-to-weak switch per task.

#### 2.3 Relay-Router Architecture

Relay-Router pairs an offline partner-selection pipeline with an online relay proxy (Figure 2), evaluated in interactive settings via a controlled user simulator.

#### Offline Partner Selection.

Using our actual-cost model, the offline pipeline quantifies candidate pairs’ cost-saving regimes, estimates offloadable task shares from joint pass/fail outcomes on a profiling set to select a quality-preserving partner, and compiles paired model cards 𝒞=(𝒞s,𝒞w)C=(C_{s},C_{w}) with model roles and itemized prices for the online router (Figure 2a; Section 3).

#### Online Relay Proxy.

Deployed as an OpenAI-compatible proxy between the agent harness and model endpoints, Relay-Router requires no changes to host framework code (Figure 2b; Section 4). Each task proceeds through up to two routing checks:

1. 
Stage-1 upfront offloading (t=0t=0). Conditioned on 𝒞C and similar historical outcomes retrieved from ℳmemM_{mem}, the 4B router predicts the probability P1P_{1} that MwM_{w} can solve the task solo. If P1≥τ1P_{1}≥_{1}, the task takes Route 1 on MwM_{w}.

2. 
Initial strong execution. If P1<τ1P_{1}<_{1}, MsM_{s} executes the first k=3k=3 working steps. Every non-auxiliary call from the main agent or sub-agents counts as one working step; lightweight auxiliary calls (e.g., title generation, with ≤1≤ 1 tool and output cap ≤1,024≤ 1{,}024 tokens) go directly to MwM_{w} without counting toward steps or triggering routing, and are billed under CauxC_{aux}.

3. 
Stage-2 early relay (t=kt=k). Tasks finishing within 3 steps complete naturally on MsM_{s}. Otherwise, the same 4B router inspects the 3-step trajectory and outputs relay probability P2P_{2}: if P2≥τ2P_{2}≥_{2}, execution hands off once to MwM_{w} from step 4 onward (Route 2); else MsM_{s} finishes the task (Route 3).

All working calls within a task run share the chosen route. In multi-turn sessions, the initial 3 working steps accumulate across turns without resetting at user boundaries, locking in the route early for the rest of the session. Verified task outcomes are written back to ℳmemM_{mem}, enabling adaptation to recurring requests without weight updates (causal retrieval in our benchmark is detailed in Section 6.1; runtime caching, fallbacks, and local serving appear in Appendix B.3).

#### Closed-Loop Multi-Turn Evaluation.

For interactive workloads, a controlled user simulator grounded in real coding-session statistics interacts dynamically with the agent under strict disclosure guardrails, capturing trajectory shifts, rework turns, and their cache-billed inference costs in a single closed loop (Section 5).

### 3 Actual-Cost Modeling and Partner Selection

Pairing a primary model with a candidate partner comes down to two questions: under prefix-cache billing and weak-model usage inflation, across what task regimes does the pair actually cut cost, and can it do so without sacrificing pass rates? Neither follows from nominal list-price ratios or standalone pass rates alone (see Appendix A for full derivations).

#### 3.1 Itemized Cache Pricing and Break-Even

Nominal list-price ratios poorly reflect actual inference cost ratios. Across all 466 single-turn dsh tasks, og’s weak-to-strong actual cost ratio is 6%—roughly 24×24× its input list-price ratio (0.25%)—whereas sl’s is comparable to its list ratio (Table 1; baselines in Section 6.2). Three factors drive this gap: (i) uncached input, output, cache writes, and cache reads carry separate rates, and long-context traffic is dominated by cache reads where a weak model’s discount can be much narrower; (ii) provider-specific billing rules and cache TTLs trigger full-prefix rewrites upon expiry; and (iii) weaker models consume more steps and longer contexts on the same task (usage inflation).

Table 1: Nominal list-price ratios vs. actual inference cost ratios across the three model pairs (weak / strong).

| Model Pair (Strong / Weak) |
| List-Price Ratio
Input / Output |
| Actual Cost Ratio
Single-Turn dsh (466 Tasks) |
| og: Claude Opus 5.5 / GLM-5.3 Flash |
| 0.25% / 0.9% |
| 6% |
| od: Claude Opus 5.5 / DeepSeek V4.1 Flash |
| 7.5% / 6.0% |
| 9% |
| sl: GPT-6.1 Sol / GPT-6 Luna |
| 5.0% / 5.0% |
| 5% |
Note: Actual cost ratio == total actual cost of Weak Solo ÷ total actual cost of Strong Throughout.

To isolate pricing structure from trajectory shifts, consider first a fixed append-only trajectory under ideal prefix reuse—cold start on each model’s first call and full prefix reuse on revisits, with no TTL expiry, eviction, or lookback overflow. Let XwX_{w} and ZwZ_{w} be the cumulative input and billed output tokens served by MwM_{w}, KwK_{w} and KsK_{s} be the prefix lengths at the final calls of MwM_{w} and MsM_{s} (00 if uncalled), and LT≥KsL_{T}≥ K_{s} be the final step’s input length, so cumulative cache writes for model mm telescope to KmK_{m}. With write–read spread hm=pmwrite−pmreadh_{m}=p_{m}^{write}-p_{m}^{read} and strong-model tail write saving Etail=hs​(LT−Ks)E_{tail}=h_{s}(L_{T}-K_{s}), net cost savings over Strong Throughout equal:

| Gw=(psread−pwread)​Xw+(psout−pwout)​Zw−hw​Kw+hs​(LT−Ks)⏟Etail.G_{w}=(p_{s}^{read}-p_{w}^{read})X_{w}+(p_{s}^{out}-p_{w}^{out})Z_{w}-h_{w}K_{w}+{h_{s}(L_{T}-K_{s})}_{E_{tail} }. |
When MwM_{w} is invoked (Kw>0K_{w}>0), let Neff=Xw/Kw≥1N_{eff}=X_{w}/K_{w}≥ 1 be the mean weak-cache reuse factor, θ=Zw/Xw=Z_{w}/X_{w} the output-to-input ratio, and α=(psread−pwread)+(psout−pwout)​θ=(p_{s}^{read}-p_{w}^{read})+(p_{s}^{out}-p_{w}^{out}) the effective price spread per weak input token. Break-even then requires:

| Gw=Kw​(Neff​α−hw)+Etail≥ 0.G_{w}=K_{w}(N_{eff}-h_{w})+E_{tail}≥0. |
Three implications follow (derivations of the tail-free bound GwbaseG_{w}^{base}, hwh_{w} case splits, and read-inversion threshold θ0_{0} appear in Appendix A.1). First, a strong-then-weak single relay earns a strictly positive tail write saving Etail>0E_{tail}>0 whenever hs>0h_{s}>0 and Ks<LTK_{s}<L_{T}. Second, if pwwrite≤psreadp_{w}^{write}≤ p_{s}^{read} and pwout≤psoutp_{w}^{out}≤ p_{s}^{out}—so writing MwM_{w}’s cache costs no more per token than reading MsM_{s}’s—no weak-call share can exceed Strong Throughout cost. Third, under read-price inversion (pwread>psreadp_{w}^{read}>p_{s}^{read}) without tail savings, net savings arise only if MwM_{w} has cheaper output and θ exceeds θ0=(pwread−psread)/(psout−pwout)_{0}=(p_{w}^{read}-p_{s}^{read})/(p_{s}^{out}-p_{w}^{out}). Actual cost is therefore governed jointly by read, write, and output tiers rather than any single list price.

#### 3.2 Modeling Weak-Model Usage Inflation

In live execution, delegating steps to a weaker model also stretches the trajectory. At the Weak Solo and Strong Throughout endpoints under matched task weights, the endpoint cost ratio factors into ρeff​(w,s)=C¯w/C¯s=λN⋅(cwcall/cscall)_{eff}(w,s)={C}_{w}/{C}_{s}=_{N}(c_{w}^{call}/c_{s}^{call}), combining the call-count ratio λN=Nw/Ns_{N}=N_{w}/N_{s} with the mean per-call cost ratio; endpoint ratios alone, however, leave intermediate mixed trajectories undetermined. Following Section 2.1, let ξ0_{0} be the Strong Throughout trajectory and ξR_{R} a mixed trajectory with actual cost CR​(ξR)C_{R}(_{R}). Letting Cs​(ξR)C_{s}(_{R}) denote the counterfactual cost of billing ξR_{R}’s exact input–output length sequence under continuous MsM_{s} caching, the cost pressure relative to Strong Throughout decomposes as:

| κ=CR​(ξR)Cs​(ξ0)=Cs​(ξR)Cs​(ξ0)⏟Γ⋅CR​(ξR)Cs​(ξR)⏟1−σ=Γ⁡(1−σ),σ=Cs​(ξR)−CR​(ξR)Cs​(ξR),={C_{R}(_{R})}{C_{s}(_{0})}={ {C_{s}(_{R})}{C_{s}(_{0})} }_{ {C_{R}(_{R})}{C_{s}(_{R})} }_{1-}=(1-),={C_{s}(_{R})-C_{R}(_{R})}{C_{s}(_{R})}, |
where κ<1<1 indicates net savings, Γ measures trajectory inflation priced on MsM_{s}, and σ captures same-trajectory unit-price savings. Making this identity predictive ex ante requires only four dimensionless inflation factors and one token scale OsO_{s} (Table 2), all calibrated from standalone single-model logs and reusable across candidate pairs without running mixed baselines per pair.

Table 2: Dimensionless usage-inflation factors and the absolute token scale.

| Parameter |
| Definition |
| Meaning |
| λN_{N} |
| Nw/NsN_{w}/N_{s} |
| Weak Solo vs. Strong Throughout mean call-count ratio on a shared task set |
| λO_{O} |
| Ow/OsO_{w}/O_{s} |
| Weak vs. strong mean billed output tokens per call |
| λΔ_ |
| Δw/Δs_{w}/_{s} |
| Weak vs. strong mean public context increment per step |
| gsg_{s} |
| Δs/Os_{s}/O_{s} |
| Strong-model context increment per billed output token |
| OsO_{s} |
| Token scale |
| Strong-model mean billed output per call, recovering Δs=gs​Os_{s}=g_{s}O_{s} |
Note: Dimensionless factors govern relative scaling, while OsO_{s} recovers dollar costs and context ceilings. Because tool outputs and hidden reasoning tokens decouple input growth from billed output, context increments and billed outputs are measured separately without assuming λO=λΔ_{O}=_ or gs=1g_{s}=1.

Given initial prompt length L0L_{0}, reference strong call count N0N_{0}, and target weak-call share qq, our model interpolates total calls N^{N} under constant per-step progress, discretizes integer counts (ns,nw)(n_{s},n_{w}), and rolls context length and billed output forward so that weak-model context growth propagates to later steps. Applying Section 2.2’s prefix-reuse model and provider lookback limits yields κ (see Appendices A.2 and A.4 for recurrences and validation rules), allowing offline comparison between uniform interleaving (a stress-test baseline with periodic returns to MsM_{s}) and single relay (strong steps upfront, never returning to MsM_{s}).

#### 3.3 Cost-Saving Space Across Call Schedules

#### Cost-Saving Area and Volume Metrics.

Because κ⁡(N0,q)(N_{0},q) defines a 2D surface over horizon N0N_{0} and weak share qq, we summarize saving potential by scanning 𝒢={1,…,Nmax}×[0,qmax]G=\{1,,N_\}×[0,q_] under fixed L0L_{0} and context ceiling H=106H=10^{6}, with Nmax=⌊(H−L0)/Δs⌋+1N_=(H-L_{0})/_{s}+1 and μ⁡(𝒢)=Nmax​qmax(G)=N_q_. Over the feasible subset ℱ⊆𝒢FeqG satisfying context and strong-revisit cache limits, we define the cost-saving area fraction AA (regime breadth) and cost-saving volume VV (depth-weighted breadth):

| A=1μ⁡(𝒢)​∑N0=1Nmax∫0qmax𝕀ℱ​𝕀κ<1​𝑑q,V=1μ⁡(𝒢)​∑N0=1Nmax∫0qmax𝕀ℱ​max⁡(0, 1−κ)​𝑑q.A={1}{(G)}_{N_{0}=1}^{N_}t_{0}^{q_}{I}_{F}{I}_{<1}dq, V={1}{(G)}_{N_{0}=1}^{N_}t_{0}^{q_}{I}_{F}(0,1-)dq. |
Here 0≤V≤A0≤ V≤ A, with infeasible points contributing zero; (A,V)(A,V) screen weak partners for a fixed MsM_{s}, L0L_{0}, and schedule rather than ranking across different strong models (see Appendices A.2–A.3 for qmax=8/9q_=8/9 and scope limits).

#### Call-Schedule Sensitivity.

On a 52-task tool-use calibration set with Claude Opus 5.5 as MsM_{s} and shared single-model parameters (Table 11, Appendix A.3), switching from uniform interleaving to single relay substantially expands VV across all three weak candidates while preserving their rank order (Figure 3).

Figure 3: Offline predicted cost pressure κ under uniform interleaving vs. single relay. Green indicates net savings (κ<1<1), red indicates cost overruns (κ>1>1), and gray marks infeasible regions.

DeepSeek V4.1 Flash has almost no saving region under uniform interleaving (A=0.096%A=0.096\%, V=0.0189%V=0.0189\%), yet reaches A=56.48%A=56.48\% and V=10.33%V=10.33\% under single relay; GLM-5.3 Flash and GPT-6 Luna likewise expand saving volume by 2.5×2.5× and 1.8×1.8× (10.23%→25.36%10.23\% 25.36\% and 19.74%→35.46%19.74\% 35.46\%) at stable area fractions (85.29%→86.78%85.29\% 86.78\% and 91.19%→91.68%91.19\% 91.68\%). Single relay achieves this by keeping strong calls on short initial prefixes, eliminating trailing strong-cache writes, and—when λΔ>1_>1, as for DeepSeek—deferring larger context increments to later steps (Appendix A.3). Fixing the handoff at k=3k=3 (Route 2) slices the 2D surface into a 1D curve (Figure 7, Appendix A.3) on which all three candidates stay below κ=1=1 up to their feasible horizons (N0=714N_{0}=714 for Luna, 605605 for GLM, and 182182 for DeepSeek). Candidates intended for single relay should therefore not be pruned using interleaved cost spaces. Moreover, cost-saving volume ranks candidates inversely to standalone quality (Luna 37.7%37.7\%, GLM 48.9%48.9\%, DeepSeek 67.4%67.4\%, vs. Opus 79.3%79.3\%), underscoring why partner selection must enforce pass-rate constraints.

#### Conditional Validation on od Single Relay.

Across the 51 od complex tasks in Section 6.1 where all three routes terminated normally, we evaluate offline cost extrapolation via leave-one-out cross-validation: each fold calibrates inflation factors on standalone logs from the remaining 50 tasks and predicts single-relay cost on the held-out task from its Strong Throughout (N0,L0)(N_{0},L_{0}) alone (Appendix A.3). Aggregate ex ante predicted cost lies within +5.5%+5.5\% of measured spend repriced under a unified price schedule, despite a +26.1%+26.1\% call-count overestimate (with partial cross-task cancellation; median per-task absolute relative cost error is 22.5%22.5\%; Table 3).

Table 3: Leave-one-out cost prediction bias across 51 od complex tasks.

| Evaluated Quantity (51-Task Aggregate) |
| Predicted vs. Measured Bias |
| Strong Throughout reference cost |
| −0.5%-0.5\% |
| Single relay: call count |
| +26.1%+26.1\% |
| Single relay: full ex ante extrapolated cost |
| +5.5%+5.5\% |
| Single relay: conditional cost given realized calls (diagnostic) |
| +3.6%+3.6\% |

#### 3.4 Quadrant-Based Selection Workflow

Whereas cost space measures theoretical saving margins on a reference grid, realized expenditure in a three-route system depends on what share of traffic can be safely offloaded or relayed. On a profiling set 𝒟profD_{prof}, joint outcomes partition into four disjoint quadrants: jointly solvable Ω+⁣+_{++} (both models succeed solo, suited to Route 1), strong-only success Ω+⁣−_{+-} (split into Ω+⁣−relay_{+-}^{relay}, solvable via Route 2 after three strong steps, and Ω+⁣−strict_{+-}^{strict}, requiring Route 3), weak-only success Ω−⁣+_{-+}, and joint failure Ω−⁣−_{--} (where MsM_{s} adds cost without gain). Let Cs​(x)C_{s}(x), Cπ​(x)C_(x), and Cdec​(x)C_{dec}(x) denote the Strong Throughout, routed, and decision costs on task xx. Subject to the pass-rate constraint Pass¯​(π)≥Pass¯​(Ms)−ϵ{Pass}()≥{Pass}(M_{s})-, expected net savings decompose across quadrants as:

| Δ​ℬ​(π)=𝔼x​[Cs​(x)−Cπ​(x)]−𝔼x​[Cdec​(x)],𝔼x[Cs(x)−Cπ(x)]=∑z∈{++,+−,−+,−−}P(Ωz)𝔼[Cs(x)−Cπ(x)∣x∈Ωz].{gathered}()={E}_{x}[C_{s}(x)-C_(x)]-{E}_{x}[C_{dec}(x)],\\
{E}_{x}[C_{s}(x)-C_(x)]=_{z\{++,+-,-+,--\} }P(_{z}){E}[C_{s}(x)-C_(x) x_{z}].{gathered} |
This explains why reference cost-space rankings can diverge from realized system savings: (A,V)(A,V) integrate uniformly over (N0,q)(N_{0},q), whereas live savings weight quadrants by traffic shares P⁡(Ωz)P(_{z}) under quality-constrained routing. For example, GLM spans a larger reference cost space than DeepSeek in Table 11, yet DeepSeek’s much higher competence on complex terminal tasks lets od achieve lower actual relative costs than og across every regime in Section 6 (Section 6.3; sl uses Sol rather than Opus as MsM_{s} and is not directly comparable to Table 11).

Our selection workflow therefore decouples offline cost screening from quality-constrained validation (logging protocols and error bounds appear in Appendix A.4). For cost reduction, we filter for candidate configurations meeting Pass¯​(π)≥Pass¯​(Ms)−ϵ{Pass}()≥{Pass}(M_{s})- (ϵ=3%=3\% in Section 6.1) and pick the feasible weak partner maximizing Δ​ℬ​(π)(); symmetrically, for quality assurance, we filter for strong partners clearing a target pass-rate floor and minimize incremental cost.

### 4 Two-Stage Relay Routing

#### 4.1 Design Principles

Delayed task bottlenecks, costly mid-task cache rewrites, and recurring workloads expose clear limitations in existing routing paradigms (Figure 4a–c). Prompt-only upfront dispatch struggles to separate routine requests from long-horizon tasks whose bottlenecks emerge only during execution; step-level switching repeatedly incurs prefix-cache rewrite charges; and weak-first cascades pay upfront for exploratory weak-model turns while saddling an escalated strong model with flawed prior reasoning or persistent environment side effects [6]. Relay-Router addresses these trade-offs through four design principles (Figure 4d; see Section 7.2 for detailed comparisons):

1. 
Task-level routing with at most one switch. Because prefix-rewrite cost scales linearly with context length (Section 2.2), limiting each task to at most one strong-to-weak switch strictly bounds cache-rewrite overhead.

2. 
Two-stage division of labor. Clear routine requests go directly to MwM_{w} at t=0t=0. Remaining tasks run on MsM_{s} for the first three working steps—avoiding early weak-model context pollution, keeping the prefix short at handoff, and surfacing runtime signals absent from the initial prompt [6, 7].

3. 
Pair-specific competence modeling. Lightweight models vary in tool-use reliability, and successful mid-task handoffs depend jointly on MsM_{s}’s initial plan and MwM_{w}’s follow-through. We therefore model the active (Ms,Mw)(M_{s},M_{w}) pair’s empirical competence on related tasks rather than relying on model-agnostic difficulty scores or static leaderboard averages [8].

4. 
Parameter-free experience reuse. Retrieving past outcomes of the active model pair as in-context priors lets the router adapt to recurring tasks without updating model weights.

Figure 4: Existing agent routing paradigms (a–c) vs. Relay-Router’s two-stage single-relay workflow (d).

#### 4.2 Relay Routing Workflow

Relay-Router uses a single 4B discriminative router fθf_ to evaluate binary queries q1q_{1} and q2q_{2} at two fixed points, assigning each task to one of three disjoint execution routes (Figures 2b and 4d).

#### Stage-1 Upfront Offloading (t=0t=0).

Before invoking any execution agent, fθf_ takes the Stage-1 query q1q_{1} (can MwM_{w} finish solo?), initial request xx, paired model cards 𝒞=(𝒞s,𝒞w)C=(C_{s},C_{w}), and retrieved pair-specific outcomes ℰ1E_{1}, outputting P1=fθ​(q1,x,𝒞,ℰ1)P_{1}=f_(q_{1};x,C,E_{1}) in a single forward pass. If P1≥τ1P_{1}≥_{1}, the task takes Route 1 (Weak Solo) and runs entirely on MwM_{w} with zero switches.

#### Stage-2 Early Relay (t=kt=k).

If P1<τ1P_{1}<_{1}, MsM_{s} executes the first k=3k=3 working steps (step-counting rules in Section 2.3) to probe the environment and establish a plan. Tasks finishing within kk steps return immediately. Otherwise, after step kk, fθf_ evaluates q2q_{2} (can MwM_{w} take over the tail?) given xx, the kk-step trajectory H1:kH_{1:k} (assistant replies, tool calls, and environment outputs), 𝒞C, and pair-specific three-route handoff outcomes ℰ2E_{2}, producing P2=fθ(q2;x,H1:k,𝒞,ℰ2)P_{2}=f_(q_{2};x,H_{1:k},C,E_{2}):

• 
Route 2 (Single Relay). If P2≥τ2P_{2}≥_{2}, execution hands off once at step k+1k+1 to MwM_{w}, which completes tool execution, verification, and wrap-up atop MsM_{s}’s initial plan. The single cache rewrite spans only the short kk-step prefix, after which MwM_{w} hits its own prefix cache on all remaining steps.

• 
Route 3 (Strong Throughout). If P2<τ2P_{2}<_{2}, MsM_{s} continues to completion while reusing its existing prefix cache, incurring zero switches.

Because tasks retained past Stage 1 already require MsM_{s} upfront, checking for relay at step kk adds zero exploratory overhead. Formally, this instantiates the general policy π of Section 2.1 under strict timing and one-way switching constraints: routing checks occur only at t=0t=0 and t=kt=k, with at most one switch at step k+1k+1.

#### 4.3 Routing Decision Model

Jev-style discriminative decision models [2] fit low-latency binary routing naturally: instead of autoregressively generating rationales, they score binary choices in a single forward pass. Specifically, we read the Yes/No token logits to compute p^=sigmoid⁡(zYes−zNo){p}=sigmoid(z_{Yes}-z_{No}), yielding continuous probabilities suited to threshold calibration at millisecond latency. Because Jev is closed-source and cannot be fine-tuned, we build on the open-weight StartLux-Decision-v1-4B [9]—a 4B model pretrained for calibrated discrete judgments (∼15 ms per query)—and adapt it via LoRA with three design choices.

#### Paired Model Cards and Pair-Specific Outcomes.

We represent the active model pair through two complementary in-context inputs (Appendix B): (i) paired model cards 𝒞=(𝒞s,𝒞w)C=(C_{s},C_{w}) specifying public model roles, itemized prices, price ratios, and general small-model traits (excluding benchmark scores); and (ii) retrieved pair-specific outcomes providing task-level competence priors—standalone strong and weak pass rates in ℰ1E_{1} for Stage 1, and three-route outcomes (Weak Solo, Single Relay, Strong Throughout) in ℰ2E_{2} for Stage 2 (Section 4.4; Appendix B.1). Keeping pair identity entirely in context lets a single set of 4B weights serve multiple model pairs (trained jointly across og, od, and sl; Appendix B.2).

#### Soft-Label Supervision and Mixed-Input Training.

We fine-tune fθf_ on offline training tasks using multi-run empirical pass rates as soft targets rather than noisy single-rollout 0/10/1 labels. Retrieved outcomes are included in 50% of training instances and dropped in the other 50%, training fθf_ both to judge cold-start prompts standalone and to leverage historical priors when available.

#### Cross-Stage Weight Reuse and Threshold Calibration.

We fine-tune fθf_ solely on Stage-1 queries (q1q_{1}) and reuse the same weights without extra training for Stage-2 relay checks (q2q_{2}) conditioned on H1:kH_{1:k} and ℰ2E_{2}. For each pair, we calibrate (τ1,τ2)(_{1},_{2}) once on single-turn dsh to minimize actual cost under Section 2.1’s pass-rate constraint, then transfer the thresholds unchanged to multi-turn and cross-harness evaluations (Section 6.1).

#### 4.4 In-Context Experience Reuse

Relay-Router maintains an external experience store ℳmemM_{mem} to adapt to recurring tasks and workload shifts without retraining (bottom-left loop in Figure 2b).

Initialized from offline runs at cold start, ℳmemM_{mem} indexes requests with Qwen3-Embedding-0.6B [55]. At Stage 1, the router retrieves the top-20 cosine-similar entries from the active pair’s store (excluding exact text matches) to form ℰ1E_{1}, each pairing a request excerpt and brief outcome summary with its explicit cosine similarity score; Stage 2 supplies three-route handoff outcomes ℰ2E_{2} from development-set terminal tasks (Appendix B.1). Including explicit similarity scores allows fθf_ to rely on its parametric judgment when neighbors are distant while weighting historical outcomes heavily when closely related tasks recur. During continual deployment, objectively verified outcomes can be written back to ℳmemM_{mem}, supplying high-similarity priors for recurring traffic without weight updates (see Section 6.1 and Appendix B.1 for our benchmark’s causal retrieval protocol).

### 5 Controlled Multi-Turn User Simulator

Evaluating model routers in dynamic multi-turn collaboration requires realistic yet tightly controlled user feedback. Following the classical separation of dialogue policy and surface realization in task-oriented simulation [10], we build a data-driven controlled user simulator (Figure 5) that decouples high-level action sampling—governed by empirical coding-session statistics—from reply generation strictly bounded by disclosed task specifications.

#### 5.1 Multi-Turn Evaluation Challenges and Design Criteria

Single-turn benchmarks present the full task specification upfront, unlike real workflows where users disclose requirements progressively, clarify ambiguities mid-course, and request rework when errors arise [12, 13]. In multi-turn sessions, switching models changes not only the immediate reply but also downstream trajectories: misunderstandings or tool errors from a weaker model trigger extra clarification and rework turns that compound context length and actual cost. Existing multi-turn evaluation protocols follow two main approaches, each with structural flaws:

• 
Static log replay. Fixed multi-turn benchmarks [14, 15] and transcript replay feed preset user prompts regardless of intermediate agent outputs. Such off-policy replay breaks the causal loop between agent behavior and user feedback [16]: once model switching alters an agent reply, scripted follow-ups drift out of sync with the active context while missing the rework costs that weak-model errors would trigger live.

• 
Prompt-constrained LLM role-play. Interactive benchmarks commonly prompt general-purpose LLMs to role-play users [17, 18, 12]. Yet assistant-aligned LLMs systematically over-comply and drift from human behavior when simulating users [19, 20, 21], distorting—and sometimes inflating—measured pass rates. Worse, unconstrained LLM proxies frequently leak hidden constraints before the agent asks [22], breaching intended disclosure boundaries.

Faithful multi-turn routing evaluation therefore requires three core criteria (Table 4): (i) behavioral fidelity, matching human state-conditioned action distributions [11, 21, 23]; (ii) capability discriminability, enforcing strict disclosure boundaries without leaking test hints or shifting task difficulty so capability rankings remain consistent with single-turn and human evaluations [11, 22]; and (iii) cross-policy fairness, avoiding simulator self-preference bias [24] while synchronizing user-side randomness across competing routers via Common Random Numbers (CRN) [25].

Table 4: Design criteria and corresponding mechanisms of the controlled user simulator.

| Design Criterion |
| Implementation Mechanism |
| Behavioral Fidelity |
| Estimate empirical state–action transitions P^​(a∣s){P}(a s) from denoised, re-annotated coding sessions and sample high-level actions decoupled from surface text generation |
| Capability Discriminability |
| Interface-preserving progressive task splits; replies restricted to disclosed verbatim slices and visible history, gated by a pre-send guardrail verifier; isolated hidden test suites |
| Cross-Policy Fairness |
| Fixed third-party reply generator distinct from all evaluated models, blinded to model identity and billing; synchronized stochastic streams via CRN seeds seedℓ=hash​(q,rep,ℓ)seed_{ℓ}=hash(q,rep,ℓ) |

#### 5.2 Behavioral Priors and Progressive Task Construction

#### Session Denoising and Re-Annotation.

We estimate empirical state–action transition priors from real coding sessions in SWE-chat v2 [13] (Figure 5a; Appendix C.1). We first strip automated system injections and template expansions to retain 15,633 user-authored sessions (158,369 user turns), cluster a 200-turn seed sample into 5 observable agent states and 11 high-level user actions (Table 5), and re-annotate each user turn and its preceding agent state across 2,246 turns from 245 sessions using DeepSeek V4.1 Flash. Manual audit showed that most turns flagged as user pushback by the original corpus classifier [13] are not genuine error corrections: after re-annotation, explicit corrections or challenges make up just 9%9\% of turns, whereas continuation actions (confirming/continuing, clarifying questions, and progress checks) total 31%31\%. Dropping session-opening turns and turns without verified adjacency yields 1,982 valid state–action pairs to estimate P^​(a∣s){P}(a s).

Table 5: Distribution of observable agent states and high-level user actions in re-annotated SWE-chat.

| 5 Observable Agent States (Excl. Turn 1) |
| 11 High-Level User Actions (Marginal Share, All Turns) |
| Agent State ss |
| Count (%) |
| User Action aa |
| Share |
| User Action aa |
| Share |
| Visible error |
| 33 (1.7%) |
| New task / edit / run |
| 26% |
| Plan / estimate / decide |
| 6% |
| Completion claim |
| 519 (26.2%) |
| Confirm / continue |
| 18% |
| Inspect / analyze |
| 5% |
| Question to user |
| 616 (31.1%) |
| Provide context |
| 12% |
| Provide logs / error |
| 3% |
| Progress report |
| 146 (7.4%) |
| Clarify / ask question |
| 11% |
| Check progress |
| 2% |
| Other |
| 668 (33.7%) |
| Correct / challenge |
| 9% |
| Summarize / document |
| 1% |
| Valid transitions |
| 1,982 (100%) |
| Other |
| 6% |
| Total user turns |
| 2,246 |
Note: Confirm / continue, clarify / ask question, and check progress constitute continuation actions. Marginal shares cover all 2,246 user turns, whereas P^​(a∣s){P}(a s) is estimated from the 1,982 turns with verified adjacency to the preceding agent state.

#### Progressive Task Decomposition.

We represent each multi-turn task as q=(o,R,𝒯)q=(o,R,T), with follow-up requirement slices R={r1,…,rm}R=\{r_{1},,r_{m}\} and a physically isolated hidden test suite 𝒯T. The opening prompt oo preserves all output paths, function signatures, and format contracts (79%79\% of the original specification on average), preventing artificial failures from missing interface conventions. Follow-up slices rj∈Rr_{j} R are verbatim excerpts paired with explicit release triggers—scheduled turn progression or direct agent inquiry—and verified via sentence-level coverage audits to guarantee zero information loss or semantic drift.

Figure 5: Architecture of the controlled user simulator: (a) offline behavioral prior estimation and progressive task decomposition; (b) online four-step controlled interaction loop (turn and slice indices t,kt,k in the diagram correspond to ℓ,jℓ,j in Section 5.3).

#### 5.3 Controlled Online Interaction Loop

Because swapping the user-simulator backbone alone can shift measured pass rates by up to ∼9% [20], we fix the reply generator across all runs to Claude Haiku 4.5—distinct from every evaluated execution model—and mask routed model identities and billing metadata [24]. Starting from oo, the simulator executes a four-step loop at each user turn ℓℓ (Figure 5b; full scheduling and guardrail rules in Appendix C.2):

1. 
State perception. The simulator reads only the agent’s visible reply and maps it to one of the five observable states sℓ∈𝒮={visible error,completion claim,question to user,progress report,other}s_{ℓ}S=\{visible error,completion claim,question to user,progress report,other\} (Table 5), with no access to container internals or 𝒯T.

2. 
Action selection. A candidate action aℓ∼P^​(a∣sℓ)a_{ℓ}{P}(a s_{ℓ}) is sampled and filtered by deterministic scheduling rules Φ: agent questions are answered first using matching undisclosed slices, scheduled slices release at preset turns, and out-of-scope edits are declined. Crucially, correction actions are kept only upon an explicit visible error, suppressing the ∼16% of real post-completion turns that challenge the agent—without access to hidden test outcomes, ungrounded challenges could hint at latent bugs to a weak model or mislead a strong model that has already succeeded.

3. 
Constrained reply generation. The generator produces uℓ=G⁡(aℓ,R≤j,hℓ)u_{ℓ}=G(a_{ℓ},R_{≤ j},h_{ℓ}) from only aℓa_{ℓ}, visible history hℓh_{ℓ}, and the jj slices R≤jR_{≤ j} disclosed so far, quoting slice text verbatim whenever stating requirements.

4. 
Pre-send guardrail check. An independent verifier audits uℓu_{ℓ} before transmission to block unreleased slices, test clues, or scope drift [22]; failing drafts are regenerated up to a retry cap before falling back to a deterministic safe template.

All random draws at turn ℓℓ use deterministic CRN seeds seedℓ=hash​(q,rep,ℓ)seed_{ℓ}=hash(q,rep,ℓ) [25] for task qq and repeat rep, ensuring competing policies π face identical user behavior under identical interaction states. The session ends once all slices in RR are disclosed and the agent claims completion (or hits the turn cap). Hidden tests 𝒯T then grade the terminal container state, and full-session cost Creal​(ξ)C_{real}()—including rework turns—is billed via Section 2.2.

#### 5.4 Simulator Validation

We validate the three criteria from Section 5.1 across held-out SWE-chat transcripts, all live multi-turn benchmark sessions, and a controlled decomposition audit on 10 stratified og tasks—4 strong-only (Ω+⁣−_{+-}), 4 jointly solvable (Ω+⁣+_{++}), and 2 joint-failure (Ω−⁣−_{--}) tasks (Table 6).

#### Behavioral Fidelity.

On held-out SWE-chat turns, 11-way next-action prediction reaches 34% accuracy, well above the 26% majority-class prior and close to the 36% ceiling using human-annotated ground-truth states. In paired blind evaluations given identical context, human-vs.-simulator identification accuracy is 55%±7%55\% 7\%, whose 95% confidence interval spans the 50% random baseline. Live sessions have a median length of 4 user turns, matching real SWE-chat logs; bounded by the fixed slice count and turn cap, the simulated interquartile range (3–5 turns) is tighter than in open-ended wild sessions (2–10 turns) and omits long-tail dialogues.

#### Capability Discriminability.

Every live multi-turn session discloses 100% of its slices in RR before termination. On joint-failure tasks (Ω−⁣−_{--}), the simulator records 0/4 passes (two repeats per task), matching the 0/6 single-turn unsplit baseline (three repeats) and confirming zero leakage-induced false passes. Across all 10 stratified audit tasks, strong and weak models pass 13/20 (65.0%) vs. 8/20 (40.0%) runs, preserving the capability gap of single-turn unsplit execution (17/30 vs. 12/30).

#### Cross-Policy Fairness.

Cross-policy fairness holds by construction via a fixed third-party generator, masked model and billing metadata, and per-turn CRN synchronization (though because Claude Haiku 4.5 shares the Claude family with the strong model in og and od, residual family-level stylistic affinity cannot be fully ruled out). Simulator LLM calls average just $0.009 per session, adding negligible evaluation overhead.

Table 6: Empirical validation metrics and results for the controlled user simulator.

| Criterion |
| Evaluation Metric |
| Result |
| Reference Baseline & Interpretation |
| Behavioral Fidelity |
| Held-out next-action accuracy |
| 34% |
| 11-way classification; exceeds majority-class prior (26%) and approaches ceiling with ground-truth states (36%) |
| Paired blind identification accuracy |
| 55% ± 7% |
| Distinguishing human vs. simulator replies given identical context; 95% CI covers 50% random baseline |
| User turns per session (p25 / med / p75) |
| 3 / 4 / 5 |
| Median matches SWE-chat logs (2 / 4 / 10); bounded slice count and turn cap yield tighter IQR without long-tail sessions |
| Capability Discriminability |
| Sessions with incomplete slice disclosure |
| 0 |
| Every live benchmark session releases all decomposed slices in RR before termination |
| Passes on joint-failure tasks (Ω−⁣−_{--}) |
| 0 / 4 |
| Zero passes under simulator (2 tasks ×× 2 runs) and single-turn unsplit (2 tasks ×× 3 runs, 0 / 6); no leakage-induced false passes |
| Strong vs. weak passes on audit tasks |
| 13 / 20 vs. 8 / 20 |
| 10 stratified og tasks (2 runs each); preserves strong–weak gap of single-turn unsplit (3 runs each, 17 / 30 vs. 12 / 30) |

### 6 Experimental Evaluation

#### 6.1 Experimental Setup

#### Benchmarks and Execution Harnesses.

Single-agent evaluations use the open-source CLI harness dsh, while cross-harness multi-agent evaluations use Raven [3], which decomposes goals across sub-agents. TwinRouterBench∗ spans 466 tasks (Table 7): we retain 410 routine tasks from TwinRouterBench [4] and replace its legacy SWE subset—where current strong and weak models barely separate—with 56 containerized terminal tasks graded by hidden test suites in isolated Docker environments.

Table 7: Composition and grading protocols of TwinRouterBench∗.

| Category |
| Sources and Composition |
| Tasks |
| Grading Protocol |
| Routine |
| Meeting summarization (QMSum [28], 145), multi-turn retrieval QA (mtRAG [15], 165), and single-turn function calling (BFCL [29], 100) from TwinRouterBench [4] |
| 410 |
| Blind dual-LLM grading against reference answers (tie-broken by a third judge); exact schema match for function calling. |
| Complex |
| Multi-step containerized terminal tasks from SETA (21), Terminal-Bench 2.0 [26] (15), Terminal-Bench Pro (14), and OpenThoughts-TBLite [27] (6) |
| 56 |
| Live execution in isolated Docker containers, graded by built-in hidden test suites. |

#### Model Pairs and Evaluation Protocol.

We evaluate three strong–weak pairs: og (Claude Opus 5.5 / GLM-5.3 Flash; 34.8% single-turn complex-task gap), od (Claude Opus 5.5 / DeepSeek V4.1 Flash; 13.4% gap), and sl (GPT-6.1 Sol / GPT-6 Luna; 19.0% gap, with Sol at 60.7%). All pairs share a single set of fine-tuned 4B router weights. Because the 56-task complex set is compact, no separate validation split is held out: Relay-Router and all baselines calibrate one operating point on single-turn dsh—setting (τ1,τ2)(_{1},_{2}) under an ϵ=3%=3\% complex-task tolerance—and transfer it unchanged to Raven and multi-turn evaluations (exact thresholds and causal retrieval rules appear in Appendices B.1–B.2). All execution models run at low reasoning effort. Actual inference cost follows official provider billing—including prefix-cache writes, cache reads, and handoff rewrites (Cdec≈0C_{dec} 0)—reported as a percentage of Strong Throughout cost within each setting. Overall pass rates are task-count weighted across all 466 tasks; complex tasks average repeated runs per task (Table 8 note), while routine tasks reuse shared single-run logs.

#### Baselines.

Beyond Strong Throughout, Weak Solo, and Cost-Matched Random (linear interpolation between Weak Solo and Strong Throughout at Relay-Router’s relative cost), we compare against eight mainstream routers (ten variants): RouteLLM [31] (MF, BERT, CausalLLM), RouterDC [32], GraphRouter [33], Avengers-Pro [34], R2-Router [35], vLLM Semantic Router [5], OpenSquilla [36], and Switchyard [37] (classifier mode). RouterDC, GraphRouter, Avengers-Pro, and R2-Router are trained on our exact offline training split (disjoint from all test tasks), while the remaining methods run zero-shot with official weights or configurations. Every baseline dispatches a single model upfront from the initial prompt; its threshold is calibrated once on single-turn dsh—maximizing overall pass rate without exceeding Relay-Router’s relative cost—and transferred unchanged. To compare routers at different realized costs, we also report matched-cost net gain over random interpolation at each method’s own cost.

#### 6.2 Main Results

Across all nine settings (three regimes ×× three model pairs), Relay-Router keeps overall pass rates within −2.1%-2.1\% to +0.6%+0.6\% of Strong Throughout while cutting actual inference cost to 38%–87% (saving 13%–62%; Tables 8–10, Figure 1). On the 56 complex tasks, pass rates stay within −1.7%-1.7\% of Strong Throughout on average (−8.0%-8.0\% to +2.4%+2.4\%).

#### Single-Turn Interaction.

On single-turn dsh, Relay-Router stays within −1.7%-1.7\% to +0.5%+0.5\% of Strong Throughout overall (−4.4%-4.4\% to +0.9%+0.9\% on complex tasks) at 50%–80% relative cost (Table 8). While Weak Solo costs just 5%–9%, its complex-task pass rate drops by 13.4%–34.8%. On od, upfront one-shot routers trade one subset against the other: RouteLLM variants preserve 81.0%–84.8% on complex tasks but slip to 82.8%–83.4% on routine tasks, whereas RouterDC and R2-Router reach 87.6%–87.8% on routine tasks but fall to 72.6%–76.8% on complex ones. Pairing Stage-1 offloading with Stage-2 relay lets Relay-Router reach 88.0% on routine and 84.5% on complex tasks simultaneously. On og and sl, where complex-task capability gaps are wider, baselines that conservatively keep complex prompts on MsM_{s} (e.g., RouteLLM-BERT and CausalLLM on og) beat Relay-Router on complex tasks (83.6% vs. 79.2%) but still trail overall (86.2% vs. 86.5%) due to weaker routine offloading.

Table 8: Single-turn routing results on dsh.

| Method |
| og (Opus / GLM) |
| od (Opus / DS) |
| sl (Sol / Luna) |
| All/Cost |
| Comp. |
| Rout. |
| All/Cost |
| Comp. |
| Rout. |
| All/Cost |
| Comp. |
| Rout. |
| Strong Throughout |
| 87.1 / 100 |
| 83.6 |
| 87.6 |
| 87.1 / 100 |
| 83.6 |
| 87.6 |
| 75.5 / 100 |
| 60.7 |
| 77.5 |
| Weak Solo |
| 79.5 / 6 |
| 48.8 |
| 83.7 |
| 78.3 / 9 |
| 70.2 |
| 79.4 |
| 67.6 / 5 |
| 41.7 |
| 71.1 |
| Cost-Matched Random |
| 85.5 / 80 |
| – |
| – |
| 83.8 / 66 |
| – |
| – |
| 71.3 / 50 |
| – |
| – |
| RouteLLM-MF |
| 84.9 / 75 |
| 83.0 |
| 85.1 |
| 83.0 / 60 |
| 84.8 |
| 82.8 |
| 70.7 / 49 |
| 60.7 |
| 72.1 |
| RouteLLM-BERT |
| 86.2 / 80 |
| 83.6 |
| 86.6 |
| 83.2 / 64 |
| 83.0 |
| 83.3 |
| 70.6 / 40 |
| 61.9 |
| 71.8 |
| RouteLLM-CausalLLM |
| 86.2 / 77 |
| 83.6 |
| 86.6 |
| 83.1 / 65 |
| 81.0 |
| 83.4 |
| 70.7 / 44 |
| 59.5 |
| 72.2 |
| RouterDC |
| 86.1 / 75 |
| 73.2 |
| 87.9 |
| 85.8 / 62 |
| 72.6 |
| 87.6 |
| 73.8 / 50 |
| 56.5 |
| 76.2 |
| GraphRouter |
| 84.8 / 67 |
| 72.6 |
| 86.4 |
| 84.5 / 65 |
| 76.2 |
| 85.6 |
| 68.7 / 16 |
| 44.0 |
| 72.1 |
| Avengers-Pro |
| 86.4 / 77 |
| 77.4 |
| 87.6 |
| 85.6 / 64 |
| 75.0 |
| 87.0 |
| 67.6 / 5 |
| 41.7 |
| 71.1 |
| R2-Router |
| 86.0 / 80 |
| 79.2 |
| 86.9 |
| 86.5 / 66 |
| 76.8 |
| 87.8 |
| 74.0 / 48 |
| 51.2 |
| 77.1 |
| vLLM Semantic Router |
| 85.1 / 79 |
| 68.5 |
| 87.4 |
| 85.3 / 64 |
| 81.5 |
| 85.9 |
| 70.6 / 46 |
| 43.5 |
| 74.3 |
| OpenSquilla |
| 85.1 / 80 |
| 76.2 |
| 86.3 |
| 83.8 / 65 |
| 79.8 |
| 84.3 |
| 71.5 / 49 |
| 48.8 |
| 74.6 |
| Switchyard (Classifier) |
| 85.0 / 78 |
| 69.6 |
| 87.1 |
| 83.5 / 65 |
| 74.4 |
| 84.8 |
| 73.5 / 48 |
| 54.2 |
| 76.1 |
| Relay-Router |
| 86.5 / 80 |
| 79.2 |
| 87.5 |
| 87.6 / 66 |
| 84.5 |
| 88.0 |
| 73.8 / 50 |
| 57.1 |
| 76.1 |
Note: Evaluated over 466 tasks (410 routine + 56 complex). All/Cost reports overall pass rate (%) / relative cost (%, Strong Throughout = 100%); Comp. and Rout. report complex and routine pass rates (%). Complex tasks run three times per setting (a few run 1–2 times due to budget limits), averaged within each task first and then equally across tasks.

#### Cross-Harness Multi-Agent Transfer.

Transferred zero-shot to Raven [3] without threshold retuning, Relay-Router achieves the highest overall pass rate among all routers on every pair (−2.1%-2.1\% to +0.5%+0.5\% vs. Strong Throughout) at 38%–87% relative cost (Table 9). In matched-cost net gain (Figure 6), it ranks first on od (+5.3%+5.3\%) and sl (+3.6%+3.6\%), and second on og (+0.8%+0.8\%, just behind RouterDC’s +0.9%+0.9\%). Notably, on od complex tasks, Relay-Router reaches 76.2% (vs. 75.3% for Strong Throughout) at just 45% overall relative cost.

Table 9: Cross-harness multi-agent routing results on Raven.

| Method |
| og (Opus / GLM) |
| od (Opus / DS) |
| sl (Sol / Luna) |
| All/Cost |
| Comp. |
| Rout. |
| All/Cost |
| Comp. |
| Rout. |
| All/Cost |
| Comp. |
| Rout. |
| Strong Throughout |
| 86.1 / 100 |
| 75.3 |
| 87.6 |
| 86.1 / 100 |
| 75.3 |
| 87.6 |
| 75.0 / 100 |
| 57.1 |
| 77.5 |
| Weak Solo |
| 80.0 / 5 |
| 53.6 |
| 83.7 |
| 78.1 / 8 |
| 68.5 |
| 79.4 |
| 66.4 / 6 |
| 31.5 |
| 71.1 |
| Cost-Matched Random |
| 85.3 / 87 |
| – |
| – |
| 81.3 / 45 |
| – |
| – |
| 69.3 / 38 |
| – |
| – |
| RouteLLM-MF |
| 83.9 / 85 |
| 75.3 |
| 85.1 |
| 81.8 / 76 |
| 74.7 |
| 82.8 |
| 70.0 / 65 |
| 54.2 |
| 72.1 |
| RouteLLM-BERT |
| 85.2 / 88 |
| 74.7 |
| 86.6 |
| 82.1 / 77 |
| 73.5 |
| 83.3 |
| 69.3 / 53 |
| 51.2 |
| 71.8 |
| RouteLLM-CausalLLM |
| 85.1 / 86 |
| 74.1 |
| 86.6 |
| 82.3 / 79 |
| 74.1 |
| 83.4 |
| 69.3 / 60 |
| 48.2 |
| 72.2 |
| RouterDC |
| 85.5 / 76 |
| 68.2 |
| 87.9 |
| 85.6 / 48 |
| 71.4 |
| 87.6 |
| 72.4 / 47 |
| 44.6 |
| 76.2 |
| GraphRouter |
| 84.0 / 70 |
| 66.4 |
| 86.4 |
| 83.3 / 65 |
| 66.1 |
| 85.6 |
| 67.9 / 17 |
| 36.9 |
| 72.1 |
| Avengers-Pro |
| 85.4 / 80 |
| 68.8 |
| 87.6 |
| 85.3 / 52 |
| 73.2 |
| 87.0 |
| 66.4 / 6 |
| 31.5 |
| 71.1 |
| R2-Router |
| 85.0 / 83 |
| 70.8 |
| 86.9 |
| 85.8 / 48 |
| 71.4 |
| 87.8 |
| 72.7 / 37 |
| 41.1 |
| 77.1 |
| vLLM Semantic Router |
| 84.4 / 75 |
| 62.8 |
| 87.4 |
| 84.6 / 47 |
| 75.6 |
| 85.9 |
| 69.8 / 39 |
| 36.9 |
| 74.3 |
| OpenSquilla |
| 84.2 / 83 |
| 68.8 |
| 86.3 |
| 83.0 / 71 |
| 73.8 |
| 84.3 |
| 71.0 / 48 |
| 45.2 |
| 74.6 |
| Switchyard (Classifier) |
| 84.6 / 77 |
| 66.7 |
| 87.1 |
| 82.9 / 63 |
| 69.0 |
| 84.8 |
| 71.7 / 38 |
| 39.9 |
| 76.1 |
| Relay-Router |
| 86.1 / 87 |
| 75.9 |
| 87.5 |
| 86.6 / 45 |
| 76.2 |
| 88.0 |
| 72.9 / 38 |
| 49.1 |
| 76.1 |
Note: All methods reuse thresholds calibrated on single-turn dsh; column format and cost accounting match Table 8. Because realized relative costs vary across methods after zero-shot threshold transfer, cross-router comparisons are evaluated via matched-cost net gain in Figure 6.

#### Multi-Turn Interaction.

Under our controlled user simulator (Section 5)—again without threshold retuning—Relay-Router stays within −1.7%-1.7\% to +0.6%+0.6\% of Strong Throughout overall while pushing relative costs even lower than in single-turn runs: 80%→74%80\% 74\% on og, 66%→43%66\% 43\% on od, and 50%→41%50\% 41\% on sl (Table 10). Two effects drive these deeper savings. First, once a session is offloaded at t=0t=0 or relayed at step 4, growing multi-turn prefixes repeatedly hit MwM_{w}’s cheaper cache. Second, progressive interaction narrows standalone complex-task gaps on every pair (34.8%→20.2%34.8\% 20.2\% on og, 13.4%→0.6%13.4\% 0.6\% on od, and 19.0%→16.1%19.0\% 16.1\% on sl), as Opus dips (83.6%→72.6%83.6\% 72.6\%), Sol rises (60.7%→66.7%60.7\% 66.7\%), and all three weak models hold steady or improve (48.8%→52.4%48.8\% 52.4\% for GLM, 70.2%→72.0%70.2\% 72.0\% for DeepSeek, and 41.7%→50.6%41.7\% 50.6\% for Luna).

Table 10: Multi-turn routing results (dsh + controlled user simulator).

| Method |
| og (Opus / GLM) |
| od (Opus / DS) |
| sl (Sol / Luna) |
| All/Cost |
| Comp. |
| Rout. |
| All/Cost |
| Comp. |
| Rout. |
| All/Cost |
| Comp. |
| Rout. |
| Strong Throughout |
| 85.8 / 100 |
| 72.6 |
| 87.6 |
| 85.8 / 100 |
| 72.6 |
| 87.6 |
| 76.2 / 100 |
| 66.7 |
| 77.5 |
| Weak Solo |
| 79.9 / 12 |
| 52.4 |
| 83.7 |
| 78.5 / 9 |
| 72.0 |
| 79.4 |
| 68.7 / 7 |
| 50.6 |
| 71.1 |
| Cost-Matched Random |
| 84.1 / 74 |
| – |
| – |
| 81.2 / 43 |
| – |
| – |
| 71.4 / 41 |
| – |
| – |
| RouteLLM-MF |
| 83.6 / 84 |
| 72.6 |
| 85.1 |
| 81.5 / 76 |
| 72.6 |
| 82.8 |
| 71.2 / 57 |
| 64.3 |
| 72.1 |
| RouteLLM-BERT |
| 84.8 / 88 |
| 71.4 |
| 86.6 |
| 82.2 / 75 |
| 74.4 |
| 83.3 |
| 71.2 / 40 |
| 66.7 |
| 71.8 |
| RouteLLM-CausalLLM |
| 84.8 / 85 |
| 71.4 |
| 86.6 |
| 82.0 / 78 |
| 71.4 |
| 83.4 |
| 71.3 / 50 |
| 64.9 |
| 72.2 |
| RouterDC |
| 85.1 / 76 |
| 64.9 |
| 87.9 |
| 85.9 / 52 |
| 73.8 |
| 87.6 |
| 74.7 / 42 |
| 63.7 |
| 76.2 |
| GraphRouter |
| 83.9 / 66 |
| 65.5 |
| 86.4 |
| 83.5 / 58 |
| 67.9 |
| 85.6 |
| 70.2 / 18 |
| 56.0 |
| 72.1 |
| Avengers-Pro |
| 85.0 / 80 |
| 65.5 |
| 87.6 |
| 85.5 / 56 |
| 74.4 |
| 87.0 |
| 68.7 / 7 |
| 50.6 |
| 71.1 |
| R2-Router |
| 84.5 / 82 |
| 67.3 |
| 86.9 |
| 86.8 / 54 |
| 79.2 |
| 87.8 |
| 75.1 / 45 |
| 60.7 |
| 77.1 |
| vLLM Semantic Router |
| 84.0 / 72 |
| 59.5 |
| 87.4 |
| 84.5 / 57 |
| 74.4 |
| 85.9 |
| 71.8 / 48 |
| 53.6 |
| 74.3 |
| OpenSquilla |
| 84.0 / 83 |
| 67.3 |
| 86.3 |
| 82.5 / 71 |
| 69.6 |
| 84.3 |
| 72.1 / 53 |
| 54.2 |
| 74.6 |
| Switchyard (Classifier) |
| 84.4 / 73 |
| 64.9 |
| 87.1 |
| 83.3 / 52 |
| 72.0 |
| 84.8 |
| 74.2 / 39 |
| 60.7 |
| 76.1 |
| Relay-Router |
| 85.6 / 74 |
| 72.0 |
| 87.5 |
| 86.4 / 43 |
| 75.0 |
| 88.0 |
| 74.5 / 41 |
| 63.1 |
| 76.1 |
Note: All methods reuse thresholds calibrated on single-turn dsh; column format and cost accounting match Table 8.

#### Matched-Cost Net Gain.

In matched-cost net gain, Relay-Router ranks first in five of nine settings and within 0.3%0.3\% of the leader in the other four, averaging +3.0%+3.0\% overall (Figure 6) and beating the runner-up on od by 1.1%1.1\% in both single-turn and Raven runs. Conversely, the closest competitors on average—R2-Router (+2.4%+2.4\%) and RouterDC (+2.3%+2.3\%)—falter in specific regimes: R2-Router drops to −0.1%-0.1\% on multi-turn og (1.6%1.6\% behind Relay-Router), while RouterDC trails Relay-Router by 1.2%1.2\%–1.4%1.4\% across all three od settings. Among the 27 configurations of RouteLLM variants (trained on generic preference data), only BERT and CausalLLM on single-turn og exceed +0.1%+0.1\% (+0.7%+0.7\% and +1.0%+1.0\%); the other 25 score at most +0.1%+0.1\%.

Figure 6: Matched-cost net pass-rate gain of each routing method over Cost-Matched Random (pp). Each row plots a method’s gains across the nine settings, with vertical bars marking the nine-setting mean.

#### 6.3 Per-Pair Capability and Routing Analysis

Weak models show asymmetric strengths across task types, directly shaping routed cost–quality trade-offs: under single-turn Weak Solo, GLM lags DeepSeek sharply on complex terminal tasks (48.8% vs. 70.2%) yet leads by 4.3% on routine tasks (83.7% vs. 79.4%).

#### og: Wide Weak-Model Gap on Long-Horizon Tasks.

Given GLM’s 34.8% single-turn complex-task deficit against Opus, Relay-Router keeps most long-horizon tasks on Opus, resulting in higher relative spend (74%–87%). Complex-task pass rates sit 4.4% below Strong Throughout in single-turn runs and within 0.6% in multi-turn sessions, largely because multi-turn decomposition lowers Strong Throughout by 11.0% (83.6%→72.6%83.6\% 72.6\%) versus 7.2% for Relay-Router (79.2%→72.0%79.2\% 72.0\%).

#### od: Strong Long-Horizon Execution, Larger Routine Gap.

DeepSeek solves 70.2% of complex terminal tasks solo (and 72.0% vs. Opus’s 72.6% in multi-turn runs) while trailing Opus by 8.2% on routine tasks (79.4% vs. 87.6%). Stage-1 routing accordingly keeps error-prone routine prompts on Opus (88.0% routine pass rate), whereas Stage-2 relay offloads cost-dominant terminal trajectories to DeepSeek. Complex-task pass rates thus match or beat Strong Throughout across single-turn, Raven, and multi-turn runs (84.5%, 76.2%, and 75.0%) at 43%–66% overall relative cost. Although od and og share Opus as MsM_{s} and have comparable Weak Solo costs (8%–9% vs. 5%–12%), od cuts routed relative cost far further across all three regimes (66%, 45%, and 43% vs. 80%, 87%, and 74%), as DeepSeek safely absorbs a much larger share of complex work. As analyzed in Section 3.4, this contrasts with DeepSeek’s smaller reference cost space in Section 3.3, which weights all grid points uniformly rather than reflecting competence-gated routing.

#### sl: Lower Complex-Task Ceilings Across Both Models.

In sl, Sol reaches 57.1%–66.7% on complex tasks while Luna reaches 31.5%–50.6%. Operating at 38%–50% relative cost delegates substantial work to Luna; bounded by Luna’s lower long-horizon ceiling—especially 31.5% on Raven—routed complex-task pass rates sit 3.6%–8.0% below Strong Throughout (widest on Raven at 49.1% vs. 57.1%), translating to a 1.7%–2.1% gap in overall pass rate.

### 7 Related Work

Work on LLM routing and multi-model scheduling spans three main threads: upfront predictive routing, model cascades and multi-step dynamic routing, and routing evaluation benchmarks.

#### 7.1 Upfront Request-Level Predictive Routing

Predictive routers estimate model quality or cost from the initial prompt before generation and assign a single model to serve the entire request. Early systems trained lightweight classifiers on fixed model pairs or preference logs: HybridLLM [38] predicts whether a small model matches a larger model’s quality, while RouteLLM [31] trains matrix-factorization and classifier routers on Chatbot Arena preferences to preserve near-frontier performance on MT-Bench, MMLU, and GSM8K with fewer strong-model calls. Follow-up work has expanded both representations and routing objectives: RouterDC [32] aligns query and model embeddings via dual contrastive learning; GraphRouter [33] models tasks, queries, and LLMs in a heterogeneous graph to generalize to unseen models; Avengers-Pro [34] clusters query embeddings along accuracy–efficiency frontiers; R2-Router [35] jointly selects models and output token budgets; and UniRoute [40] onboards new models zero-shot via probe features. In parallel, low-latency discriminative gateways such as vLLM Semantic Router [5] and Jev [2] classify upfront whether a prompt warrants extended reasoning or a frontier model.

Because all of these methods commit to a single model before execution begins, they rely entirely on difficulty signals visible in the initial prompt. While self-contained requests such as summarization or retrieval QA expose such signals upfront, bottlenecks in long-horizon workflows—such as dependency conflicts, repository conventions, or hidden test constraints in terminal tasks—often surface only through environment interaction. Relay-Router instead conditions on paired model cards and retrieved pair-specific outcomes, and complements upfront offloading with a Stage-2 relay check after the strong model’s first three working steps.

#### 7.2 Model Cascades and Multi-Step Dynamic Routing

A second line of work moves beyond prompt-only dispatch through verification cascades or multi-step switching. In stateless QA, FrugalGPT [41] queries models from weak to strong until a confidence score clears a threshold, while AutoMix [42] and Cascade Routing [43] refine escalation via self-verification, POMDP policies, and optimality bounds. Weak-first cascades work well in standalone generation because an escalated strong model can cheaply discard prior drafts and regenerate from scratch. In stateful tool-use workflows, however, flawed early reasoning and tool actions from a weak model pollute dialogue history and mutate the environment, imposing extra context and recovery costs whether the strong model resumes mid-course or restarts. Agent escalation systems such as SWE-Router [6] and Switchyard [37] trigger upgrades from early trajectory signals, LLM-judge checks, or tool errors, yet still expose initial exploration and environment state to the weak model.

Other approaches switch models across steps or sub-agents within a trajectory. Router-R1 [44] uses reinforcement learning to interleave models across reasoning rounds; MasRouter [45] jointly selects collaboration topology, roles, and backbones in multi-agent systems; and Whose Turn [7] routes zero-shot at user-turn boundaries, observing that switching back up to a strong model rarely recoups its cache-rewrite cost. Although trained step-level routers can reduce spend on targeted workloads (e.g., saving ∼53% over unrouted Opus in TwinRouterBench [4]), differentiated prefix-cache pricing penalizes mid-trajectory switching: changing models breaks prefix-cache continuity, and repeated switches trigger full-prefix rewrite charges that erode unit-price savings. Recent systems therefore enforce cache-aware switching constraints—locking models within tool loops [5, 47], switching only at natural context boundaries [48, 51], or penalizing switches by prefix length [46]. Complementing these findings, AgentBaton [49] shows that strong-to-weak handoffs outperform weak-first escalation on long-horizon tasks, and Handoff Curves [50] characterizes how handoff timing shapes cost–quality trade-offs.

Relay-Router builds on strong-then-weak handoffs and cache-aware switching with three distinctions. First, combining upfront offloading with at most one early relay (after three strong working steps, while the prefix is still short) captures initial runtime feedback while strictly bounding cache-rewrite cost. Second, our offline pipeline selects partner models by actual inference cost under itemized prefix-cache billing and usage inflation. Third, conditioning our 4B discriminative router on paired model cards and pair-specific outcomes enables weight sharing across model pairs and parameter-free adaptation to recurring tasks via an external experience store.

#### 7.3 Routing Benchmarks and Evaluation Protocols

Routing benchmarks have evolved from offline QA log replay to live agent execution. Offline suites such as RouterBench [39] and LLMRouterBench [52] replay pre-recorded outputs priced at nominal list rates; even when incorporating agentic datasets such as SWE-Bench or τ2^{2}-Bench, they evaluate static per-query selection without mid-task switching or prefix-cache billing. More recent agent benchmarks—TwinRouterBench [4], PinchBench [30], and Claw-SWE-Bench [53]—run tasks inside live containers or harnesses with native prefix-cache accounting. Meanwhile, independent audits of open-source and commercial routers [54, 1] find that at matched cost or call share, many routers fail to beat random or fixed-share assignment between curated models—motivating our explicit reporting of Strong Throughout, Weak Solo, and Cost-Matched Random baselines.

Current live agent routing benchmarks nevertheless remain restricted to single-turn execution or fixed turn splits, lacking an interactive user whose follow-ups and error feedback adapt to intermediate agent behavior. We retain isolated container execution, native prefix-cache billing, and matched-cost baselines while introducing a controlled user simulator grounded in real coding-session statistics, enabling fair closed-loop evaluation across single-turn, multi-turn, and cross-harness multi-agent settings.

### 8 Conclusion

We presented Relay-Router, a model routing framework built around the prefix-cache economics, weak-model usage inflation, delayed task bottlenecks, and multi-turn dynamics of real-world agentic workflows. Offline, Relay-Router jointly models itemized prefix-cache billing and weak-model usage inflation, decoupling cost-space screening from quadrant-based pass-rate validation to select partner models by actual inference cost. Online, a fine-tuned 4B discriminative router conditions on paired model cards and retrieved pair-specific outcomes to combine upfront offloading with an optional single relay after the strong model’s first three working steps—bounding cache-rewrite overhead while adapting to recurring tasks without retraining. Paired with a controlled user simulator grounded in large-scale real coding-session statistics, evaluations across the 466 routine and containerized terminal tasks of TwinRouterBench∗—spanning three strong–weak model pairs and nine single-turn, multi-turn, and cross-harness multi-agent settings—show that Relay-Router matches Strong Throughout pass rates (−2.1%-2.1\% to +0.6%+0.6\%, −0.5%-0.5\% on average) while cutting actual inference cost by about 42% on average (13%–62%). At matched cost, it outperforms random routing by 3.0% on average, surpassing all eight mainstream baselines.

Two directions remain for future work:

• 
Adaptive handoff timing and signal-driven rerouting. Relay-Router currently fixes its Stage-2 check at k=3k=3 working steps and enforces a strict one-way handoff. Future work can explore adaptive check timing driven by early uncertainty signals, as well as controlled mid-course recovery—switching back to the strong model upon explicit test failures or user corrections when expected quality recovery justifies the cache-rewrite cost.

• 
Larger-scale benchmarks and online closed-loop evolution. Given our compact 56-task complex terminal set, routing thresholds were calibrated once on single-turn dsh before zero-shot transfer to multi-turn and multi-agent settings, and experience reuse was evaluated over causal task streams. Scaling interactive terminal benchmarks and validating continual online experience write-back and staleness management in live production traffic are natural next steps.
