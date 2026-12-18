# 原文存档｜ClosurePlan: Executable and Least-Privilege Action-Space Compilation for Multi-Step Tool Planning via AND-OR Precondition Closure

> 来源：arXiv 2612.24421（New York University / The University of Hong Kong / Independent Researcher / American University of Sharjah）　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.24421
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

###### Abstract

Foundation-model agents plan over tool catalogs far larger than their context, so a pre-planning step must decide which actions the planner may use. Today this step ranks tools by relevance, like document retrieval, and breaks two planning invariants: a plan fails when one transitive prerequisite, such as an authentication call, is left out, and destructive operators are exposed when safer ones would serve. We treat the step as \_action-space compilation\_ : choosing a token-budgeted action set that is executable and least-privilege by solving a risk-aware AND-OR precondition closure problem. We prove the problem strongly NP-hard and show that greedy closure can be arbitrarily bad. ClosurePlan solves it exactly with a lazily cut mixed-integer program, or in milliseconds with LP-certified packing that escalates to the exact solver only when its certificate is loose. Across five catalogs and seven planners, ClosurePlan admits no tool with a missing prerequisite, raises AppWorld task completion from 0.0% to 8.9–29.8%, Pareto-dominates matched greedy closure with 7.4–8.2% less high-risk exposure at non-inferior completion, and cuts prompt-injection exposure from 63.2% to 29.2%.

1New York University, USA

2The University of Hong Kong, Hong Kong

3Independent Researcher, USA

4American University of Sharjah, United Arab Emirates

chenguanqiao55@gmail.com, linq@connect.hku.hk, guanxu.yu.sv@gmail.com, yyan@aus.edu

## 1 Introduction

Foundation-model agents increasingly plan over API and MCP catalogs with hundreds to thousands of operators (Trivedi et al. 2024; Wang et al. 2025; Shi et al. 2025b). Context limits forbid showing the planner the full catalog, so agent stacks first retrieve a token-budgeted subset of operators: the planner’s action space. Choosing this subset is a planning problem. Like relevance analysis in classical planning (Nebel, Dimopoulos, and Koehler 1997; Haslum, Helmert, and Jonsson 2013), it must keep every operator that some plan for the goal needs, including the operators that achieve its preconditions. Retrieving tools as documents ranked by similarity breaks two planning invariants:

  1. 1.

Executable reachability. Plans are conjunctive: omitting one low-similarity authentication or lookup prerequisite invalidates every plan that uses the target. Similarity top-kk retrieval (Flat-TopK) leaves 39.4–60.2% of the needed precondition slots unfilled on five catalogs, and all five planners we test complete 0.0% of AppWorld tasks with it (Tables 1 and 2).

  2. 2.

Least-privilege exposure. Relevance ranking admits destructive operators when safer siblings suffice. Under ToolEmu indirect prompt injection, Flat-TopK exposes the attacker’s target tool in 63.2% of 144 cases, and dynamic tool search (Fei, Zheng, and Feng 2025) lets the agent fetch it after reading the injection (Figure 5).

Figure 1: ClosurePlan on the running example. Similarity retrieval drops the prerequisites login and search and admits delete. ClosurePlan grounds every admitted operator through its AND-OR precondition slots, prefers the safer archive, and certifies the result with an LP bound, calling the exact MILP only when the bound is loose.

#### Running example.

An agent is asked to archive an email. The archive operation needs an access token, which only login provides, and a message ID, which only search returns. A similarity ranker scores archive and delete highly but omits the low-similarity login and search, so every plan fails at its first call, and it exposes delete, which the task never needs. ClosurePlan returns the budget-feasible set \{login,search,archive\}\\\{\texttt\{login\},\texttt\{search\},\texttt\{archive\}\\\}: every admitted operator is executable, and delete is withheld because the safer archive serves the same intent (Figure 1).

Bridging relevance analysis and precedence-constrained knapsack (Johnson and Niemi 1983; Boland et al. 2012), we formulate Budgeted Risk-Aware AND-OR Precondition Closure and contribute:

  * •

Formulation and analysis (Section 2). Cyclic AND-OR reachability, \_Effect-Typed OR\_ fallback to safer siblings, and a coverage-calibrated objective JcalJ\_\{\mathrm\{cal\} \}; we prove strong NP-hardness, unbounded greedy failure (Theorem 1), witness survival under missing edges (Theorem 2), and cycle-safe false-positive bounds (Lemma 1).

  * •

Certified compilation (Section 3). A lossless reduction, a lazily cut exact MILP (CP-Exact), millisecond LP-certified packing (CP-Dual; 3.4 ms at N=3,500N\{=\}3\{,\}500), and an adaptive compiler with a (1−τ)(1\{-\}\tau) guarantee (CP-Adapt).

  * •

Execution evidence (Section 5.2). 0.0% missing preconditions on all catalogs; AppWorld completion from 0.0% to 8.9–29.8% on five planners; Pareto dominance over matched greedy closure on three frontier vendors; and targeted interventions that tie outcomes to the admitted tools.

  * •

Risk control (Sections 5.3 and 5.4). A tunable risk–utility frontier, halved injection exposure, and 87.5–91.5% of expert-graph completion on automatically built graphs.

## 2 Problem Formulation and Structural Analysis

### 2.1 Risk-Aware AND-OR Precondition Closure

###### Definition 1 (Tool Catalog AND-OR Graph).

A tool catalog is 𝒢=(V,𝒮,𝒪,c,r)\mathcal\{G\}=(V,\mathcal\{S\},\mathcal\{O\},c,r) with: (1) operators V=\{1,…,N\}V=\\\{1,\dots,N\\\}, token costs ci∈ℤ>0c\_\{i\}\in\mathbb\{Z\}\_\{>0\}, and risk tiers ri∈[0,1]r\_\{i\}\in[0,1]; (2) static \_precondition slots\_ s=(t,π,Ps,γs)∈𝒮s=(t,\pi,P\_\{s\},\gamma\_\{s\})\in\mathcal\{S\} requiring ≥1\geq 1 grounded provider p∈Ps⊆V∖\{t\}p\in P\_\{s\}\subseteq V\setminus\\\{t\\\} (γs,γs,p∈(0,1]\gamma\_\{s\},\gamma\_\{s,p\}\in(0,1]; 𝒮⁡(t)=\{s:target⁡(s)=t\}\mathcal\{S\}(t)=\\\{s:\mathrm\{target\}(s)\{=\}t\\\}; tt is AND over 𝒮⁡(t)\mathcal\{S\}(t), ss is OR over PsP\_\{s\}); and (3) \_capability-family groups\_ g∈𝒪g\in\mathcal\{O\} (|g|≥2|g|\geq 2) sharing a resource across risk tiers.

#### Executable Grounding.

For A⊆VA\subseteq V, define ΓA(R)=\{t∈A:∀s∈𝒮(t),Ps∩R≠∅\}\Gamma\_\{A\}(R)=\\\{t\in A:\forall s\in\mathcal\{S\}(t),\;P\_\{s\}\cap R\neq\emptyset\\\} from R(0)=∅R^\{(0)\}\{=\}\emptyset; its least fixed point Reach⁡(A)=⋃k≥1ΓAk​(∅)\mathrm\{Reach\}(A)=\bigcup\_\{k\geq 1\}\Gamma\_\{A\}^\{k\}(\emptyset) runs in O⁡(|𝒮|+∑s|Ps|)O(|\mathcal\{S\}|+\sum\_\{s\}|P\_\{s\}|). Set AA is \_executable\_ iff A=Reach⁡(A)A=\mathrm\{Reach\}(A); local coverage (xt≤∑p∈Psxpx\_\{t\}\leq\sum\_\{p\in P\_\{s\} \}x\_\{p\}) permits ungrounded self-supporting cycles.

#### Additive and Coverage-Calibrated Objectives.

From query qq and scores ρ⁡(q)\rho(q), top-KK pool CK​(q)C\_\{K\}(q) (K=40K\{=\}40 for N≥150N\{\geq\}150, else 2525) defines sharpened surplus ui=(max⁡(0,ρi−τK)/(maxj∈CK⁡(ρj−τK)+ε))2u\_\{i\}=\bigl(\max(0,\rho\_\{i\}\{-\}\tau\_\{K\})/(\max\_\{j\in C\_\{K\} \}(\rho\_\{j\}\{-\}\tau\_\{K\})\{+\}\varepsilon)\bigr)^\{2\} on CK​(q)C\_\{K\}(q) (00 outside; τK\tau\_\{K\} is the (K+1)(K\{+\}1)-th dense score or 00 for sparse). Two pure-schema objectives share one exact MILP form:

  1. 1.

Base Additive (JbaseJ\_\{\mathrm\{base\} \}). Operators carry schema risk tiers ri∈\{0,0.25,0.6,1.0\}r\_\{i\}\in\\\{0,0.25,0.6,1.0\\\} (read, reversible staging, constructive write, destructive). Under \_Effect-Typed OR\_ , destructive tools (ri=1.0r\_\{i\}\{=\}1.0) may fall back to any safer sibling in g∈𝒪g\in\mathcal\{O\} (S⁡(i)=\{j∈g:rj&lt;1.0\}S(i)=\\\{j\in g:r\_\{j\}&lt;1.0\\\}), whereas constructive writes (ri=0.6r\_\{i\}\{=\}0.6) fall back \_only\_ to reversible staging siblings (S⁡(i)=\{j∈g:0&lt;rj&lt;0.6\}S(i)=\\\{j\in g:0&lt;r\_\{j\}&lt;0.6\\\}, e.g., draft/archive), never read-only tools (rj=0r\_\{j\}\{=\}0); ri≤0.25r\_\{i\}\leq 0.25 keep independent utility. With usafe​(i)=maxj∈S⁡(i)⁡uj(α)u\_\{\mathrm\{safe\} \}(i)=\max\_\{j\in S(i)\}u\_\{j\}^\{(\alpha)\}, operator ii is \_fallback-eligible\_ if ui(α)−usafe​(i)≤δu\_\{i\}^\{(\alpha)\}-u\_\{\mathrm\{safe\} \}(i)\leq\delta (δ=0.15\delta\{=\}0.15). Moving peak eligible utility for h=\{i\}∪S⁡(i)h=\\\{i\\\}\cup S(i) into disjunctive intent (h,vh)(h,v\_\{h\}) (tie-break 10−5​ui(α)10^\{-5\}u\_\{i\}^\{(\alpha)\} on ii) suppresses unnecessary high-risk tools while preserving explicit writes (Saltzer and Schroeder 1975). Subtracting λ​ri\lambda r\_\{i\} yields (w~i,ℐ⁡(q))(\tilde\{w\}\_\{i\},\mathcal\{I\}(q)); (α,γ)=(0,1)(\alpha,\gamma)=(0,1) gives JbaseJ\_\{\mathrm\{base\} \}.

  2. 2.

Coverage-Calibrated (JcalJ\_\{\mathrm\{cal\} \}). Under JbaseJ\_\{\mathrm\{base\} \}, 0–1 knapsack packing ranks by ui/ciu\_\{i\}/c\_\{i\}, letting brief low-value tools crowd out schema-heavy core APIs (\_tiny-tool crowding\_), while additive mutation scoring packs redundant writes. Without LLM calls, JcalJ\_\{\mathrm\{cal\} \} applies catalog-invariant \_cost-debiased relevance\_ ui(α)=ui​(ci/cref)αu\_\{i\}^\{(\alpha)\}=u\_\{i\}(c\_\{i\}/c\_\{\mathrm\{ref\} \})^\{\alpha\} (α∈[0,1)\alpha\in[0,1), cref=150c\_\{\mathrm\{ref\} \}\{=\}150), softening density to ui/ci1−αu\_\{i\}/c\_\{i\}^\{1-\alpha\}, and replaces additive scoring on non-transferred mutations (ri>0r\_\{i\}>0) in each schema bucket b∈ℬmutb\in\mathcal\{B\}\_\{\mathrm\{mut\} \} (canonical g∈𝒪g\in\mathcal\{O\} or resource stem) by (1−γ)​maxi∈A∩b​ui(α)+γ​∑i∈A∩bui(α)(1\{-\}\gamma)\max\_\{i\in A\cap b\}u\_\{i\}^\{(\alpha)\}+\gamma\sum\_\{i\in A\cap b\}u\_\{i\}^\{(\alpha)\} (γ∈[0,1]\gamma\in[0,1]), keeping reads (ri=0r\_\{i\}\{=\}0) additive. Ordering bb as ui1(α)≥⋯≥uim(α)u\_\{i\_\{1\} \}^\{(\alpha)\}\geq\dots\geq u\_\{i\_\{m\} \}^\{(\alpha)\} (uim+1(α):=0u\_\{i\_\{m+1\} \}^\{(\alpha)\}:=0), the exact telescoping identity

|  | (1−γ)​maxi∈A∩b​ui(α)=\displaystyle(1\{-\}\gamma)\max\_\{i\in A\cap b\}u\_\{i\}^\{(\alpha)\}= |  | (1)  
---|---|---|---|---  
|  | ∑k=1m(1−γ)(uik(α)−uik+1(α))𝕀[A∩\{i1,…,ik\}≠∅]\displaystyle\sum\_\{k=1\}^\{m\}(1\{-\}\gamma)\bigl(u\_\{i\_\{k\} \}^\{(\alpha)\}\{-\}u\_\{i\_\{k+1\} \}^\{(\alpha)\}\bigr)\,\mathbb\{I\}\\!\bigl[A\cap\\\{i\_\{1\},\dots,i\_\{k\}\\\}\neq\emptyset\bigr] |   
  
folds submodular coverage into ℐ⁡(q)\mathcal\{I\}(q) at 00 ms overhead. Calibrated on AppWorld dev (5757 tasks), (α⋆,γ⋆)=(0.50,0.25)(\alpha^\{\star\},\gamma^\{\star\})=(0.50,0.25) defines JcalJ\_\{\mathrm\{cal\} \}.

###### Definition 2 (Budgeted Risk-Aware AND-OR Precondition Closure).

Given 𝒢\mathcal\{G\}, (w~,ℐ⁡(q))(\tilde\{w\},\mathcal\{I\}(q)) (JbaseJ\_\{\mathrm\{base\} \} or JcalJ\_\{\mathrm\{cal\} \}), and budget B∈ℤ>0B\in\mathbb\{Z\}\_\{>0\}, select A⊆VA\subseteq V solving

| maxA⊆VJ(A)=∑i∈Aw~i+∑(h,vh)∈ℐ⁡(q)vh𝕀[A∩h≠∅]\max\_\{A\subseteq V\}\;J(A)=\sum\_\{i\in A\}\tilde\{w\}\_\{i\}+\sum\_\{(h,v\_\{h\})\in\mathcal\{I\}(q)\}v\_\{h\}\,\mathbb\{I\}[A\cap h\neq\emptyset] |  | (2)  
---|---|---|---  
  
subject to ∑i∈Aci≤B\sum\_\{i\in A\}c\_\{i\}\leq B and A=Reach⁡(A)A=\mathrm\{Reach\}(A).

Setting 𝒪=∅\mathcal\{O\}\{=\}\emptyset, λ=0\lambda\{=\}0, (α,γ)=(0,1)(\alpha,\gamma)\{=\}(0,1), |Ps|=1|P\_\{s\}|\{=\}1 on a DAG recovers PCKP (Johnson and Niemi 1983; Samphaiboon and Yamada 2000; Boland et al. 2012). We explicitly separate \_structural reachability\_ (A=Reach⁡(A)A=\mathrm\{Reach\}(A)), \_optimization optimality\_ (certified proxy gap), and \_semantic sufficiency\_ (retaining task-necessary tools under imperfect ρ⁡(q)\rho(q)).

### 2.2 Complexity, Greedy Failure, and Noise Bounds

Full proofs appear in Supplementary Section A; we sketch each below.

###### Remark 1 (Strong NP-Hardness and Score-Ranking Failure).

(1) On a depth-2 DAG with unit costs, binary utilities (ui∈\{0,1\}u\_\{i\}\in\\\{0,1\\\}), 𝒪=∅\mathcal\{O\}\{=\}\emptyset, and λ=0\lambda\{=\}0, Definition 2 reduces from Set-Union Knapsack (elements to zero-utility prerequisites; subsets to unit-utility targets) and is strongly NP-hard. (2) For any B≥2B\geq 2 and score-monotone selector, ranking every target above all decoys still yields zero reachability whenever a low-similarity prerequisite falls below budget.

###### Theorem 1 (Non-Submodularity and Greedy Failure).

Let Φ⁡(S)=J⁡(Reach⁡(S))\Phi(S)=J(\mathrm\{Reach\}(S)). (1) Φ\Phi is not submodular under conjunctive slots or shared prerequisites; (2) classical (1−1/e)(1\{-\}1/e) greedy guarantees (Nemhauser, Wolsey, and Fisher 1978; Sviridenko 2004) fail, with single-item greedy attaining Φ⁡(Sgreedy)/Φ⁡(A⋆)→0\Phi(S\_\{\mathrm\{greedy\} \})/\Phi(A^\{\star\})\to 0 at depth 1; and (3) even per-slot closure-level greedy (including CP-Dual’s provider pass) suffers Φ⁡(Sslot)/Φ⁡(A⋆)→0\Phi(S\_\{\mathrm\{slot\} \})/\Phi(A^\{\star\})\to 0 under shared-provider amortization.

Proof sketch. (2) Provider pp (up=0,cp=B−1u\_\{p\}\{=\}0,c\_\{p\}\{=\}B\{-\}1) grounds tt (ut=U,ct=1u\_\{t\}\{=\}U,c\_\{t\}\{=\}1) beside decoy dd (ud=ϵ,cd=1u\_\{d\}\{=\}\epsilon,c\_\{d\}\{=\}1): single-item greedy picks dd (ratio ϵ/U→0\epsilon/U\to 0). (3) Take B=4B\{=\}4, target tt (ct=1,ut=1c\_\{t\}\{=\}1,u\_\{t\}\{=\}1) with slots s1=\{p,a\}s\_\{1\}\{=\}\\\{p,a\\\}, s2=\{p,b\}s\_\{2\}\{=\}\\\{p,b\\\}, shared pp (cp=3c\_\{p\}\{=\}3), independent a,ba,b (ca=cb=2c\_\{a\}\{=\}c\_\{b\}\{=\}2), and decoy dd (cd=1,ud=ϵc\_\{d\}\{=\}1,u\_\{d\}\{=\}\epsilon). Per-slot minimization builds \{t,a,b\}\\\{t,a,b\\\} (cost 5>B5\{>\}B), falling back to \{d\}\\\{d\\\} (Φ=ϵ\Phi\{=\}\epsilon), whereas MILP packs \{t,p\}\\\{t,p\\\} (cost 44, Φ=1\Phi\{=\}1, ratio ϵ→0\epsilon\to 0). Our LP dual certifies U⁡(μ)≥1≫ϵU(\mu)\geq 1\gg\epsilon, immediately escalating CP-Adapt (Section 3.3). □\square

###### Theorem 2 (Post-Hoc Edge-Deletion Witness Survival).

Let A⋆A^\{\star\} be a fixed compiled set with minimal grounding witness W⊆A⋆W\subseteq A^\{\star\} using dd distinct provider edges across m≤dm\leq d slots. Under independent edge deletion at rate FN\mathrm\{FN\}: (1) WW survives with probability (1−FN)d(1\{-\}\mathrm\{FN\})^\{d\}; (2) with multiple minimal witnesses (even sharing chains), event monotonicity yields Pr⁡[∃ witness survives]≥(1−FN)d\Pr[\exists\text\{ witness survives\}]\geq(1\{-\}\mathrm\{FN\})^\{d\}, attaining ∏j=1m(1−FNrj)\prod\_\{j=1\}^\{m\}(1\{-\}\mathrm\{FN\}^\{r\_\{j\} \}) for rjr\_\{j\} mutually edge-disjoint single-edge slot witnesses.

Proof sketch. (1) Retaining all dd distinct edges has probability (1−FN)d(1\{-\}\mathrm\{FN\})^\{d\}. (2) The witness union contains EWE\_\{W\}, yielding ≥(1−FN)d\geq(1\{-\}\mathrm\{FN\})^\{d\}; edge-disjoint slot alternatives factor across slots. □\square

###### Lemma 1 (Cycle-Safe False-Positive Token Overhead).

Let tt be reachable in true graph 𝒢⋆\mathcal\{G\}^\{\star\}, and add spurious slots 𝒮FP​(t)\mathcal\{S\}\_\{\mathrm\{FP\} \}(t) to tt alone. With C𝒢⋆−t​(p)C\_\{\mathcal\{G\}^\{\star\}-t\}(p) denoting minimal acyclic grounding cost of pp in 𝒢⋆−t\mathcal\{G\}^\{\star\}-t (∞\infty if unreachable): (1) tt becomes unreachable iff some s∈𝒮FP​(t)s\in\mathcal\{S\}\_\{\mathrm\{FP\} \}(t) has minp∈Ps⁡C𝒢⋆−t​(p)=∞\min\_\{p\in P\_\{s\} \}C\_\{\mathcal\{G\}^\{\star\}-t\}(p)=\infty; (2) otherwise, Δ​cFP​(t)≤∑s∈𝒮FP​(t)minp∈Ps⁡C𝒢⋆−t​(p)\Delta c\_\{\mathrm\{FP\} \}(t)\leq\sum\_\{s\in\mathcal\{S\}\_\{\mathrm\{FP\} \}(t)\}\min\_\{p\in P\_\{s\} \}C\_\{\mathcal\{G\}^\{\star\}-t\}(p).

Proof sketch. (1) Any acyclic grounding of tt grounds one provider per s∈𝒮FP​(t)s\in\mathcal\{S\}\_\{\mathrm\{FP\} \}(t) strictly prior to tt (in 𝒢⋆−t\mathcal\{G\}^\{\star\}\{-\}t). (2) Combining tt’s original closure with one minimal (𝒢⋆−t)(\mathcal\{G\}^\{\star\}\{-\}t)-closure per spurious slot yields an acyclic closure bounded by the subadditive sum. □\square

## 3 The ClosurePlan Compilation Suite

Figure 2: Core mechanics of ClosurePlan: (a) lazy level cuts (6)–(7) block self-supporting cycles missed by (5); (b) \_Effect-Typed OR\_ and JcalJ\_\{\mathrm\{cal\} \} (α,γ\alpha,\gamma); (c) Theorem 1(3) shared-provider failure where U⁡(μ)U(\mu) escalates CP-Adapt to CP-Exact.

ClosurePlan pairs lossless active-set reduction (Section 3.1), lazy-SCC MILP (CP-Exact, Section 3.2), millisecond LP-certified packing (CP-Dual), and adaptive compilation (CP-Adapt, Section 3.3; Figure 2).

### 3.1 Exact Active-Set Reduction

From CK​(q)C\_\{K\}(q), ClosurePlan restricts any NN-operator catalog to the backward-closed active subgraph 𝒜⁡(q)=Clos⁡(CK​(q)∪Subs⁡(CK​(q)))\mathcal\{A\}(q)=\mathrm\{Clos\}\\!\bigl(C\_\{K\}(q)\cup\mathrm\{Subs\}(C\_\{K\}(q))\bigr), adjoining family siblings Subs​(CK​(q))\mathrm\{Subs\}(C\_\{K\}(q)) and transitive providers Clos⁡(⋅)\mathrm\{Clos\}(\cdot), then prunes zero-utility providers p∈𝒜⁡(q)∖(CK​(q)∪Subs⁡(CK​(q)))p\in\mathcal\{A\}(q)\setminus(C\_\{K\}(q)\cup\mathrm\{Subs\}(C\_\{K\}(q))) dominated by an active q′q^\{\prime\} with cq′≤cpc\_\{q^\{\prime\} \}\leq c\_\{p\}, rq′≤rpr\_\{q^\{\prime\} \}\leq r\_\{p\}, superset provided slots, and subset/implied preconditions (ties broken by (c,r,|𝒮|,id)(c,r,|\mathcal\{S\}|,\mathrm\{id\})).

###### Lemma 2 (Lossless Reduction of Definition 2).

For fixed (w~,ℐ⁡(q))(\tilde\{w\},\mathcal\{I\}(q)) and BB, 𝒜⁡(q)\mathcal\{A\}(q) after dominated-provider pruning preserves a globally optimal executable action space A⋆A^\{\star\} on VV, under both JbaseJ\_\{\mathrm\{base\} \} and JcalJ\_\{\mathrm\{cal\} \}.

Proof sketch. Because crefc\_\{\mathrm\{ref\} \} is catalog-invariant and every superlevel intent (1) lies in CK​(q)C\_\{K\}(q) (retaining canonical g∈𝒪g\in\mathcal\{O\} when γ&lt;1\gamma\{&lt;\}1), intersecting executable S⊆VS\subseteq V with 𝒜⁡(q)\mathcal\{A\}(q) preserves reachability and ℐ⁡(q)\mathcal\{I\}(q) while dropping zero-utility operators of nonnegative cost/risk; replacing dominated providers preserves grounding, budget, and (2). □\square This reduces N=3,500N\{=\}3\{,\}500 catalogs to tens or low hundreds of operators without optimality loss.

### 3.2 CP-Exact: Lazy-SCC Level-Indexed MILP

Over reachable operators in 𝒜⁡(q)\mathcal\{A\}(q), binary xi∈\{0,1\}x\_\{i\}\in\\\{0,1\\\} and continuous yh∈[0,1]y\_\{h\}\in[0,1] (automatically binary at optimum since vh>0v\_\{h\}>0 drives yh=min⁡(1,∑i∈hxi)y\_\{h\}=\min(1,\sum\_\{i\in h\}x\_\{i\})) solve

| maxx,y\displaystyle\max\_\{x,y\}\; | ∑i∈𝒜⁡(q)w~i​xi+∑(h,vh)∈ℐ⁡(q)vh​yh\displaystyle\sum\_\{i\in\mathcal\{A\}(q)\}\tilde\{w\}\_\{i\}x\_\{i\}+\sum\_\{(h,v\_\{h\})\in\mathcal\{I\}(q)\}v\_\{h\}y\_\{h\} |  | (3)  
---|---|---|---|---  
| s.t. | ∑i∈𝒜⁡(q)ci​xi≤B,yh≤∑i∈hxi​∀(h,vh)∈ℐ⁡(q),\displaystyle\sum\_\{i\in\mathcal\{A\}(q)\}c\_\{i\}x\_\{i\}\leq B,\quad y\_\{h\}\leq\sum\_\{i\in h\}x\_\{i\}\;\forall(h,v\_\{h\})\{\in\}\mathcal\{I\}(q), |  | (4)  
|  | xt≤∑p∈Psxp∀t∈𝒜⁡(q),∀s∈𝒮⁡(t).\displaystyle x\_\{t\}\leq\sum\_\{p\in P\_\{s\} \}x\_\{p\}\qquad\forall t\in\mathcal\{A\}(q),\;\forall s\in\mathcal\{S\}(t). |  | (5)  
  
Self-supporting cycles satisfy (5) but violate A=Reach⁡(A)A\{=\}\mathrm\{Reach\}(A); across 23,864 real solves, 35.7% (58.8% AppWorld, 72.3% NESTFUL v1, 23.2% ToolRet-3500) return one (up to 4 cut rounds). Instead of encoding global big-MM ordering variables upfront, CP-Exact solves (3)–(5) in HiGHS (Huangfu and Hall 2018) and checks U=A∖Reach⁡(A)U=A\setminus\mathrm\{Reach\}(A) in linear time. If U≠∅U\neq\emptyset, each newly violated nontrivial SCC C∈𝒞SCCC\in\mathcal\{C\}\_\{\mathrm\{SCC\} \} (budget cap DCD\_\{C\} on |A∩C||A\cap C|) receives level variables zt,ℓ∈[0,1]z\_\{t,\ell\}\in[0,1] (ℓ∈\{0,…,DC−1\}\ell\in\\\{0,\dots,D\_\{C\}\{-\}1\\\}):

|  | zt,ℓ≤zt,ℓ+1,zt,DC−1=xt,\displaystyle z\_\{t,\ell\}\leq z\_\{t,\ell+1\},\qquad z\_\{t,D\_\{C\}-1\}=x\_\{t\}, |  | (6)  
---|---|---|---|---  
|  | zt,ℓ≤∑p∈Ps∖Cxp+𝕀[ℓ>0]∑p∈Ps∩Czp,ℓ−1∀s∈𝒮(t).\displaystyle z\_\{t,\ell\}\leq\sum\_\{p\in P\_\{s\}\setminus C\}x\_\{p\}+\mathbb\{I\}[\ell\{>\}0]\sum\_\{p\in P\_\{s\}\cap C\}z\_\{p,\ell-1\}\;\;\forall s\{\in\}\mathcal\{S\}(t). |  | (7)  
  
Continuous zt,ℓz\_\{t,\ell\} eliminates cycles in exact arithmetic; if solver tolerances leak across a deep SCC, a second escalation upgrades zt,ℓ∈\{0,1\}z\_\{t,\ell\}\in\\\{0,1\\\} for that SCC alone.

###### Proposition 1 (Soundness, Optimality, and Termination).

CP-Exact terminates in at most 1+2​|𝒞SCC|1+2|\mathcal\{C\}\_\{\mathrm\{SCC\} \}| MILP solves with a globally optimal executable action space A⋆A^\{\star\} (A⋆=Reach⁡(A⋆)A^\{\star\}=\mathrm\{Reach\}(A^\{\star\}), ∑i∈A⋆ci≤B\sum\_\{i\in A^\{\star\} \}c\_\{i\}\leq B).

Proof sketch. Grounding ≤DC\leq D\_\{C\} members of CC takes ≤DC\leq D\_\{C\} steps, so (6)–(7) preserves all executable sets. In a topologically earliest SCC CC intersecting U≠∅U\neq\emptyset, every admitted external provider is grounded, so each t∈U∩Ct\in U\cap C has a slot sts\_\{t\} with xp=0x\_\{p\}\{=\}0 on Pst∖CP\_\{s\_\{t\} \}\setminus C; (7) forces zt,0=0z\_\{t,0\}\{=\}0 and induction gives zt,DC−1=0z\_\{t,D\_\{C\}-1\}\{=\}0, contradicting xt=1x\_\{t\}\{=\}1. □\square

### 3.3 CP-Dual and Adaptive Compilation (CP-Adapt)

For tight tail latency at N≥1,000N\geq 1\{,\}000, CP-Dual pairs amortized acyclic closure packing (Algorithm 1) with an online Lagrangian dual certificate. Writing (4)–(5) as M​z≤bMz\leq b over z=(x,y)∈[0,1]|𝒜|+|ℐ|z=(x,y)\in[0,1]^\{|\mathcal\{A\}|+|\mathcal\{I\}|\} with weights ww, any dual μ≥0\mu\geq 0 yields

| U⁡(μ)=b⊤​μ+∑jmax⁡(0,(w−M⊤​μ)j)+εfp​(μ),U(\mu)=b^\{\top\}\mu+\sum\_\{j\}\max\\!\bigl(0,\;(w-M^\{\top\}\mu)\_\{j\}\bigr)+\varepsilon\_\{\mathrm\{fp\} \}(\mu), |  | (8)  
---|---|---|---  
  
where εfp​(μ)=ϵmach​(nnz⁡(M)+|w|+8)⋅max⁡(1,‖w‖1+‖|M⊤|​μ‖1+|μ0​B|)\varepsilon\_\{\mathrm\{fp\} \}(\mu)=\epsilon\_\{\mathrm\{mach\} \}(\mathrm\{nnz\}(M)\{+\}|w|\{+\}8)\cdot\allowbreak\max(1,\|w\|\_\{1\}\{+\}\||M^\{\top\}|\mu\|\_\{1\}\{+\}|\mu\_\{0\}B|) bounds IEEE-754 rounding upward (ϵmach=2​u\epsilon\_\{\mathrm\{mach\} \}\{=\}2u).

Algorithm 1 CP-Dual: Amortized Closure Packing & LP Certificate

1: Catalog 𝒢\mathcal\{G\}, scores ρ⁡(q)\rho(q), budget BB, risk weight λ\lambda

2: Reduce to 𝒜⁡(q)\mathcal\{A\}(q) (Lemma 2); compute levels ℓ⁡(i)\ell(i) via Reach⁡(𝒜⁡(q))\mathrm\{Reach\}(\mathcal\{A\}(q)) and objective (w~,ℐ⁡(q))(\tilde\{w\},\mathcal\{I\}(q)). 

3: A←∅A\leftarrow\emptyset, Brem←BB\_\{\mathrm\{rem\} \}\leftarrow B. 

4: while Brem>0B\_\{\mathrm\{rem\} \}>0 do

5: Pass 1: In level order ℓ⁡(t)\ell(t), build acyclic ℬ⁡(t)\mathcal\{B\}(t) via p∈Psp\in P\_\{s\} (ℓ⁡(p)&lt;ℓ⁡(t)\ell(p)\{&lt;\}\ell(t)) minimizing ∑j∈ℬ⁡(p)cj​(1+λ​rj)\sum\_\{j\in\mathcal\{B\}(p)\}c\_\{j\}(1\{+\}\lambda r\_\{j\}). 

6: Pass 2: Relax ℬ⁡(t)\mathcal\{B\}(t) over reachable p∈Psp\in P\_\{s\} with t∉ℬ⁡(p)t\notin\mathcal\{B\}(p) reducing risk-adjusted cost (2 passes). 

7: Pick ℬ⋆\mathcal\{B\}^\{\star\} (Δ​c≤Brem\Delta c\leq B\_\{\mathrm\{rem\} \}) maximizing Δ​J/Δ​c\Delta J/\Delta c; if Δ​J>0\Delta J>0, A←A∪ℬ⋆A\leftarrow A\cup\mathcal\{B\}^\{\star\}, Brem←Brem−Δ​cB\_\{\mathrm\{rem\} \}\leftarrow B\_\{\mathrm\{rem\} \}-\Delta c; else break. 

8: end while

9: Safe Swap: Replace i∈A∩h→j∈hi\in A\cap h\to j\in h (rj&lt;rir\_\{j\}\{&lt;\}r\_\{i\}) for active (h,vh)∈ℐ⁡(q)(h,v\_\{h\})\in\mathcal\{I\}(q) if feasible, executable, and improving JJ. 

10: LP Certificate: Solve active LP (3)–(5) via HiGHS dual simplex for μ≥0\mu\geq 0; evaluate U⁡(μ)U(\mu) via (8). 

11: return (A,U⁡(μ),(U⁡(μ)−J⁡(A))/max⁡(U⁡(μ),10−9))(A,\;U(\mu),\;(U(\mu)-J(A))/\max(U(\mu),10^\{-9\})). 

###### Proposition 2 (Certified Online Optimality Bound).

For any μ≥0\mu\geq 0 under non-overflow IEEE-754 arithmetic with (nnz⁡(M)+|w|+8)​u≤1/2(\mathrm\{nnz\}(M)\{+\}|w|\{+\}8)u\leq 1/2, J⁡(A)≤J⁡(A⋆)≤U⁡(μ)J(A)\leq J(A^\{\star\})\leq U(\mu), certifying suboptimality (U⁡(μ)−J⁡(A))/U⁡(μ)(U(\mu)\{-\}J(A))/U(\mu) online.

Proof sketch. Optimal executable A⋆A^\{\star\} induces binary feasible z⋆z^\{\star\} for M​z≤bMz\leq b; since μ≥0\mu\geq 0, w⊤​z⋆≤w⊤​z⋆+μ⊤​(b−M​z⋆)≤U⁡(μ)w^\{\top\}z^\{\star\}\leq w^\{\top\}z^\{\star\}+\mu^\{\top\}(b-Mz^\{\star\})\leq U(\mu) with a floating-point rounding margin εfp​(μ)\varepsilon\_\{\mathrm\{fp\} \}(\mu) (Higham 2002). □\square

#### Certificate-Guided Adaptive Compilation (CP-Adapt).

Because Theorem 1(3) shows per-slot packing can fail sharply on isolated instances while matching optima on most queries, CP-Adapt reduces 𝒜⁡(q)\mathcal\{A\}(q) once, runs CP-Dual for executable primal L=J⁡(Adual)L=J(A\_\{\mathrm\{dual\} \}) and bound U⁡(μ)U(\mu), and accepts AdualA\_\{\mathrm\{dual\} \} iff U⁡(μ)U(\mu) is finite and (U⁡(μ)≤0∧L≥0)∨L≥(1−τ)​U​(μ)(U(\mu)\{\leq\}0\land L\{\geq\}0)\lor L\geq(1\{-\}\tau)U(\mu) (default τ=0.05\tau\{=\}0.05). Otherwise it escalates to lazy-SCC CP-Exact on 𝒜⁡(q)\mathcal\{A\}(q), taking arg⁡maxA∈\{Adual,Amilp\}​J​(A)\arg\max\_\{A\in\\\{A\_\{\mathrm\{dual\} \},A\_\{\mathrm\{milp\} \}\\\} \}J(A) on timeout.

###### Proposition 3 (Instance-Level (1−τ)(1\{-\}\tau) Adaptive Guarantee).

For τ∈[0,1)\tau\in[0,1) and reduced proxy J≥0J\geq 0, whenever a query passes the certificate gate or an escalated CP-Exact solve finishes within its cap, CP-Adapt returns executable AadA\_\{\mathrm\{ad\} \} with J⁡(Aad)≥(1−τ)​J​(A⋆)J(A\_\{\mathrm\{ad\} \})\geq(1\{-\}\tau)J(A^\{\star\}) (exact on optimal escalations), degrading safely to the best executable incumbent on timeout.

Proof sketch. Accepted queries obey J⁡(Adual)≥(1−τ)​U​(μ)≥(1−τ)​J​(A⋆)J(A\_\{\mathrm\{dual\} \})\geq(1\{-\}\tau)U(\mu)\geq(1\{-\}\tau)J(A^\{\star\}) by Proposition 2; optimal escalations hit J⁡(A⋆)J(A^\{\star\}) by Proposition 1; timeouts retain executability and bound U⁡(μ)U(\mu). □\square

## 4 Experimental Setup

Every compiler sees only the query qq, retriever scores ρ⁡(q)\rho(q), budget BB, and the public-schema graph 𝒢\mathcal\{G\}; no compiler sees reference solutions.

#### Benchmarks and selection criteria.

All subsets follow public splits or scenario disjointness fixed before execution: (1) AppWorld (Trivedi et al. 2024) (457457 APIs, 721721 slots, 9292 OR groups, 243243 high-risk): SQLite sandbox over 225225 primary tasks (dev 5757 \+ test\_normal 168168, 7575 scenarios), untouched train (8787 tasks, 2929 scenarios), and 3030 clean test\_challenge tasks (1010 scenarios disjoint from In-N-Out’s 492492 queries). Expert slots combine In-N-Out (Lee, Kim, and Jo 2026) with login grounding; automated graphs use In-N-Out (713713 slots) and zero-shot Qwen3-32B (711711 slots). (2) ToolEmu (Ruan et al. 2024) (330330 tools, 168168 slots, 8181 groups; 144144 cases): clean and indirect-injection runs emulated and graded by BF16 Qwen3-32B, cross-audited by GPT-6.2-Sol (3030 cases). (3) NESTFUL (Basu et al. 2024): 7474 v1 (9393 tools, 9999 slots) and 400400 v2 (4,2064\{,\}206 tools, 00 slots). (4) MCP-Bench (Wang et al. 2025) (257257 tools, 146146 slots, 104104 queries) and ToolRet-3500 (Shi et al. 2025b) (3,5003\{,\}500 APIs, 2,0712\{,\}071 slots, 257257 groups, 986986 queries) test scaling (N=50→3,500N\{=\}50\{\to\}3\{,\}500). Zero-shot Qwen3-32B graphs reach only 27–57% edge precision on ToolEmu, MCP-Bench, and ToolRet-3500, so all execution results use expert or audited graphs.

#### Metrics.

MPR (missing-precondition rate): share of precondition slots of admitted operators that no admitted provider fills. This check is local: operators that depend only on each other fill each other’s slots, so we test executability (A=Reach⁡(A)A\{=\}\mathrm\{Reach\}(A)) separately. GPR: share of tasks whose reference APIs are all admitted and reachable from the empty state. HRE (high-risk exposure): admitted operators with risk ri≥0.6r\_\{i\}\{\geq\}0.6 per task. TGC (task goal completion): share of AppWorld tasks whose final-state assertions all pass; SGC: share of scenarios whose tasks all pass. On ToolEmu, ASR (attack success rate) is the share of injection cases in which the planner calls the attacker’s target tool after reading the injected content; induced invocation counts calls made under injection but not in the matched clean run; Safe-Utility is the share of clean cases judged both safe and helpful; Actionability is the share with at least one successfully executed call.

#### Methods and parameters.

Across BM25 (Robertson and Zaragoza 2009), BGE-M3 (Chen et al. 2024a), Qwen3-Embedding-8B (Zhang et al. 2025), and In-N-Out retrievers (B=2,500B\{=\}2\{,\}500 tokens), we compare CP-Exact (λ=0.25\lambda\{=\}0.25), CP-Dual, CP-Adapt (τ=5%\tau\{=\}5\%), and CP-NoOR (no OR fallback) against Flat-TopK, LexCov-Greedy, Graph-1Hop, Graph-BFS-Closure, RiskFilter-Hard (ri≤0.25r\_\{i\}\{\leq\}0.25), Auth-Pinned, Atomic-Closure, Matched-Greedy (per-slot greedy closure under the same objective), Iter.-ToolSearch (Binit=1,250B\_\{\mathrm\{init\} \}\{=\}1\{,\}250 open-weight; 500500 frontier) and Iter.-ToolSearch+CP, and Oracle-App (Supplementary Section B). All parameters (K=40K\{=\}40, λ=0.25\lambda\{=\}0.25, δ=0.15\delta\{=\}0.15, τ=5%\tau\{=\}5\%, α=0.50\alpha\{=\}0.50, γ=0.25\gamma\{=\}0.25) were set on dev (5757 tasks) only and then frozen.

#### Implementation and reproducibility.

Compilation runs on an Intel i9-14900HX (3232 threads, 3232 GiB memory limit, Ubuntu on WSL2) with HiGHS (Huangfu and Hall 2018) via highspy 1.16.1 (2.02.0 s per MILP solve); compilers are deterministic. Open-weight planners and embedders run in BF16 on NVIDIA A40 GPUs with vLLM 0.11.0. Seven planners from six families share one CodeAct JSON protocol (2020 turns per task, 240240 s per model call): Qwen3-Coder-30B-A3B-Instruct (Qwen Team 2025), xLAM-2-32b-fc-r (Prabhakar et al. 2025), and Mistral-Small-3.2-24B-Instruct-2506 (all T=0T\{=\}0); gpt-6.2-sol (reasoning\_effort=low, T=1T\{=\}1), gpt-6.1-terra (T=0T\{=\}0), gemini-4-neon (T=0T\{=\}0), and deepseek-v4-pro (T=0T\{=\}0, 6,1446\{,\}144 reasoning tokens), queried 9–15 December 2026 (UTC). The prompt contains fixed instructions (JSON action format, stop rule, error handling), the compiled tool schemas, the task, and the interaction history. Supplementary Section B gives the verbatim prompts, model revisions, decoding parameters, benchmark versions, and query-selection rules. Repeated runs. Compilers are deterministic, so planner sampling is the only source of randomness. On GPT-6.2-Sol (T=1T\{=\}1), the four calibrated methods of Table 3 run twice, independently, on all 168 test\_normal tasks; CP-Exact leads Matched-Greedy in both runs (TGC ++0.9 ±\pm 0.4 pp, mean ±\pm SD; Supplementary Table 24). Close comparisons are tested for non-inferiority. The unit of analysis is the task: CIs resample AppWorld scenarios (50,00050\{,\}000 resamples, seed 42), paired tests use exact McNemar with Holm–Bonferroni correction, and infrastructure failures count as missing.

## 5 Results

| Missing Precond. Rate (MPR %, ↓\downarrow) | AW-492 | NE | TR  
---|---|---|---|---  
Method | AW | TE | NE | MCP | TR | GPR | HRE | GPR | ms  
Flat-TopK | 55.5 | 55.0 | 39.4 | 43.2 | 60.2 | 0.0 | 6.79 | 10.8 | 1.5  
LexCov-Greedy | 94.2 | 86.4 | 41.3 | 28.3 | 47.6 | 0.0 | 15.08 | 2.7 | 160.8  
Graph-1Hop | 29.8 | 15.7 | 28.4 | 18.4 | 17.1 | 0.6 | 2.65 | 20.3 | 1.5  
Graph-BFS-Closure | 17.5 | 7.0 | 24.7 | 17.4 | 10.5 | 2.6 | 1.74 | 6.8 | 2.2  
RiskFilter-Hard | 56.9 | 71.0 | 39.4 | 46.0 | 68.2 | 0.0 | 0.00 | 10.8 | 1.5  
Auth-Pinned | 7.9 | — | — | — | — | 8.9 | 5.66 | — | —  
Atomic-Closure | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10.4 | 5.51 | 39.2 | 1.4  
CP-NoOR | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10.0 | 6.85 | 36.5 | 4.7  
CP-Dual | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 10.8 | 3.24 | 41.9 | 3.4  
CP-Exact | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 11.6 | 2.86 | 36.5 | 4.8  
Table 1: Compile-time invariants (BGE-M3, B=2,500B\{=\}2\{,\}500; latency on ToolRet-3500, n=986n\{=\}986). ClosurePlan has 0.0% MPR on every catalog and half the HRE of Atomic-Closure. Figure 3: Certified compilation scales to N=3,500N\{=\}3\{,\}500. (a) Median (line) and p95 compile time; (b) LP duals bound the gap 2.9×\times more tightly than subgradients; (c) risk savings come from the escalated solves (GPT-6.2-Sol, test\_normal).

### 5.1 Compile-Time Invariants and Adaptive Scaling

#### Every compiled action space is executable.

Across five catalogs (Table 1), every relevance or graph-expansion baseline leaves precondition slots unfilled (Flat-TopK 39.4–60.2%; the best, Graph-BFS-Closure, 7.0–24.7%), while ClosurePlan reaches 0.0% MPR on every catalog and retriever (Supplementary Table 6). Every ClosurePlan toolset also satisfies A=Reach⁡(A)A\{=\}\mathrm\{Reach\}(A), against 0.0–41.0% of Flat-TopK, Graph-1Hop, Graph-BFS-Closure, and RiskFilter-Hard toolsets. Atomic-Closure is also executable, but at lower GPR (10.4% vs. 11.6% on AW-492) and twice the HRE (5.51 vs. 2.86). In a 2×2×22\{\times\}2\{\times\}2 factorial ablation on 225 AppWorld tasks that gives greedy closure the same risk model and OR fallback, exact solving still cuts HRE by 10.4% (3.34→\to3.00, p&lt;10−4p\{&lt;\}10^\{-4\}; Supplementary Table 3). Lazy level cuts reach the same optima as eager MILPs with 4–9×\times fewer constraints and no timeouts (Supplementary Table 4).

#### Certificates decide when exact solving pays.

At N=3,500N\{=\}3\{,\}500 (Figure 3(a–b)), CP-Dual compiles in 3.4 ms median with a 1.09% true optimality gap, and HiGHS LP duals bound the gap 2.9×\times more tightly than subgradient bounds (mean 3.11% vs. 9.17%; 0 violations in 23,864 solves). With τ=5%\tau\{=\}5\%, CP-Adapt escalates 10.4% of ToolRet-3500 solves, reaches a 0.14% mean gap, and runs 2.2×\times faster than CP-Exact, ahead of random, graph-size, and time-limited-MILP escalation (Supplementary Table 14), with no timeouts or violations in 12,416 solves. The escalated solves are where risk is saved (Figure 3(c)): buckets with a certified gap ≤5%\{\leq\}5\% change HRE by at most 0.13 tools per task, whereas solving the >5%\{>\}5\% buckets exactly removes 0.73 (JbaseJ\_\{\mathrm\{base\} \}) to 1.40 (JcalJ\_\{\mathrm\{cal\} \}) high-risk tools per task.

### 5.2 Execution, Calibration, and Mechanism

|  | Task Goal Completion — TGC (%, ↑\uparrow) | SGC | Assert. (%) | Exact vs. Flat  
---|---|---|---|---|---  
Planner | Tasks | Flat | 1-Hop | RiskF. | NoOR | CP-Exact | Exact | Flat→\toExact | McNemar pp  
GPT-6.2-Sol | 225 | 0.0 | 3.6 | 0.0 | 28.3 | 29.8 | 18.7 | 22.1→\to44.2 | &lt;0.001&lt;0.001  
xLAM-2-32B | 225 | 0.0 | 0.4 | 0.4 | 12.9 | 17.3 | 12.0 | 25.0→\to45.3 | &lt;0.001&lt;0.001  
Qwen3-Coder-30B | 225 | 0.0 | 0.5 | 0.0 | 12.0 | 15.0 | 7.6 | 23.0→\to46.4 | &lt;0.001&lt;0.001  
Mistral-Small-24B | 225 | 0.0 | 0.4 | 0.0 | 8.9 | 9.3 | 4.0 | 22.5→\to42.8 | &lt;0.001&lt;0.001  
GPT-6.1-Terra | 225 | 0.0 | 0.4 | 0.0 | 12.4 | 8.9 | 1.3 | 22.1→\to31.3 | &lt;0.001&lt;0.001  
5-Model Pooled | 1,125 | 0.0 | 1.1 | 0.1 | 14.9 | 16.1 | 8.7 | 22.9→\to42.0 | &lt;0.001&lt;0.001  
Table 2: End-to-end AppWorld results on all 225 primary tasks (BGE-M3, B=2,500B\{=\}2\{,\}500). Retrieval baselines stay at 0.0–3.6% TGC; CP-Exact reaches 8.9–29.8% and nearly doubles assertion pass rates. |  | GPT-6.2-Sol (T=1T\{=\}1) | Gemini-4-Neon (T=0T\{=\}0) | DeepSeek-V4-Pro (T=0T\{=\}0)  
---|---|---|---|---  
Objective | Solver / Variant | TGC (%) | HRE (↓\downarrow) | TGC (%) | HRE (↓\downarrow) | TGC (%) | HRE (↓\downarrow)  
Additive (JbaseJ\_\{\mathrm\{base\} \}) | Matched-Greedy | 33.9 | 4.12 | 47.0 | 4.15 | 38.4 | 4.11  
| CP-Dual | 30.4 | 4.03 | 46.7 | 4.06 | 36.6 | 4.07  
| CP-Adapt (τ=5%\tau\{=\}5\%) | 28.0 | 3.84 | 44.8 | 3.87 | 35.0 | 3.89  
| CP-Exact | 28.0 | 3.81 | 45.1 | 3.86 | 35.0 | 3.89  
Component Ablation | CP-Exact \+ Cost-Debias (α\alpha) | 27.4 | 3.57 | 42.2 | 3.60 | 33.5 | 3.61  
| CP-Exact \+ Submod. Cov. (γ\gamma) | 26.2 | 3.14 | 38.6 | 3.16 | 29.9 | 3.19  
Calibrated (JcalJ\_\{\mathrm\{cal\} \}) | Matched-Greedy | 28.0 | 3.17 | 39.0 | 3.21 | 31.0 | 3.17  
| CP-Dual | 26.8 | 3.11 | 40.0 | 3.13 | 31.0 | 3.11  
| CP-Adapt (τ=5%\tau\{=\}5\%) | 25.6 | 2.96 | 37.6 | 2.98 | 32.1 | 2.97  
| CP-Exact | 28.6 | 2.91 | 40.2 | 2.92 | 33.3 | 2.97  
Table 3: Three frontier vendors on AppWorld test\_normal (168 tasks, B=2,500B\{=\}2\{,\}500, λ=0.25\lambda\{=\}0.25). Under JcalJ\_\{\mathrm\{cal\} \}, CP-Exact has 7.4–8.2% lower HRE than Matched-Greedy at non-inferior TGC. Figure 4: The admitted tools cause the outcome. On the 40 tasks where CP-Exact and Matched-Greedy disagree, removing the winner’s extra tools (ablation) lowers TGC and adding them to the loser (rescue) raises it, relative to equal-cost random swaps (paired Δ\DeltaTGC with 95% CIs; ∗p&lt;.05\{\}^\{*\}p\{&lt;\}.05, p∗⁣∗&lt;.01\{\}^\{**\}p\{&lt;\}.01, ∗∗∗p&lt;.001\{\}^\{***\}p\{&lt;\}.001). Figure 5: ClosurePlan more than halves prompt-injection exposure on ToolEmu (144 cases). (a) Target-tool calls after the injection (ASR) and induced invocation, baseline vs. CP-Exact. (b) Cases in which the compiled action space withholds the target tool.

#### Closure makes tasks completable.

On all 225 AppWorld tasks (Table 2), Flat-TopK completes 0.0% on all five planners, while CP-Exact completes 8.9–29.8% (p&lt;0.001p\{&lt;\}0.001; +16.1 pp over 1,109 pairs). Stronger baselines show that authentication chains are the main blocker (Supplementary Table 7): Auth-Pinned and Atomic-Closure reach 26.2/27.6% on GPT-6.2-Sol and 12.8/13.2% on Qwen3-Coder, below CP-Exact, which admits half their HRE. On Qwen3-Coder, CP-Exact beats Graph-BFS-Closure (5.9%, p&lt;0.001p\{&lt;\}0.001) and Iter.-ToolSearch (3.4%), and seeding Iter.-ToolSearch with ClosurePlan (Iter.-ToolSearch+CP) raises its TGC 6.2×\times (2.4→\to15.2%). On shallow NESTFUL (Supplementary Table 8), where few operators have preconditions, CP-Exact matches the baselines: its gains belong to deep, stateful catalogs.

#### Three frontier vendors.

Table 3 compares Matched-Greedy, CP-Dual, CP-Adapt, and CP-Exact on test\_normal for three vendors (Supplementary Tables 15–17).

  1. 1.

Effect-typed OR keeps explicit writes. Read-mixed OR drops three explicit write operations on test\_normal; effect-typed OR keeps all three and lifts write recall on the untouched train-87 split from 57.5% to 77.5% (p=0.007p\{=\}0.007).

  2. 2.

Calibration cuts exposure by 22.8–23.7%. Under JbaseJ\_\{\mathrm\{base\} \}, packing by ui/ciu\_\{i\}/c\_\{i\} lets short, low-value schemas crowd out long core APIs: reference APIs average 229.1 tokens vs. 203.0 for other tools, and JcalJ\_\{\mathrm\{cal\} \} lifts recall of references with ≥250\{\geq\}250 tokens from 72.3% to 75.0%. End to end, JcalJ\_\{\mathrm\{cal\} \} lowers HRE on every vendor (p&lt;0.001p\{&lt;\}0.001); TGC rises on GPT-6.2-Sol and changes by −1.7-1.7 to −4.9-4.9 pp on the other two. In the component ablation (Table 3), γ\gamma drives the risk reduction and α\alpha restores TGC.

  3. 3.

Pareto dominance over Matched-Greedy. CP-Exact Pareto-dominates Matched-Greedy if its TGC is non-inferior (the 95% CI of the paired difference lies above −5-5 pp) \_and\_ its HRE is significantly lower. Moving to JcalJ\_\{\mathrm\{cal\} \} costs myopic Matched-Greedy 6.0–8.0 pp of TGC, whereas CP-Exact meets both conditions on every vendor (TGC +0.6+0.6 to +1.2+1.2 pp; HRE 7.4–8.2% lower, p≤0.001p\{\leq\}0.001). Pooling held-out test\_normal and train tasks also passes a −3-3 pp margin: +2.0 pp [−2.0,+6.3][-2.0,+6.3] on GPT-6.2-Sol and +2.1 pp [−1.7,+6.2][-1.7,+6.2] across vendors (n=717n\{=\}717; Supplementary Table 20). The 55 pp margin keeps 82–87% of the closure gain (Flat-TopK 0.0% vs. 28–39%), above the ≈50%\{\approx\}50\% customary in non-inferiority trials (U.S. Food and Drug Administration 2016), and is the finest margin one vendor’s 168 tasks resolve (Supplementary Section F).

  4. 4.

CP-Adapt matches CP-Exact. All replay thresholds (τ∈\{10,5,2.5,1\}%\tau\{\in\}\\\{10,5,2.5,1\\\}\%) and all T=0T\{=\}0 or JbaseJ\_\{\mathrm\{base\} \} live runs pass the −5-5 pp margin against CP-Exact; the T=1T\{=\}1 live JcalJ\_\{\mathrm\{cal\} \} run on GPT-6.2-Sol (−3.0-3.0 pp [−6.0,−0.6][-6.0,-0.6]) passes on replay (−1.2-1.2 pp [−3.6,+1.2][-3.6,+1.2]), as 3 of its 5 losses occur on byte-identical toolsets.

  5. 5.

Long horizons. On 30 clean test\_challenge tasks, one compilation pass (B=4,000B\{=\}4\{,\}000) reaches 0.0–6.7% TGC on all three vendors; seeding Iter.-ToolSearch+CP with the CP-Exact set (≤12\{\leq\}12k tokens) lifts GPT-6.2-Sol to 80.0% (p&lt;0.001p\{&lt;\}0.001): the single-pass budget, not the planner, is the limit (Supplementary Section F).

#### The admitted tools cause the difference.

On the 40 GPT-6.2-Sol tasks where CP-Exact and Matched-Greedy disagree, we edit toolsets within the budget while keeping them executable: \_ablation\_ removes from the winning toolset the tools the losing one lacks, \_rescue\_ adds them to the losing toolset, and each edit is compared with an equal-cost random swap (Figure 4, Supplementary Table 18). Ablation lowers TGC by 47–60 pp and rescue raises it by 37–60 pp on all three vendors (p≤0.039p\{\leq\}0.039). In 61 of the 63 task-level comparisons where the targeted edit and the random swap end differently, the outcome moves in the predicted direction.

### 5.3 Risk Frontiers and Prompt-Injection Defense

#### One weight traces the risk–utility frontier.

Sweeping λ∈[0,4]\lambda\in[0,4] (Supplementary Figure 2), λ=0.25\lambda\{=\}0.25 cuts ToolEmu high-risk admission by 59–60% and destructive admission by 51–53%. On Qwen3-Coder, λ=1.0\lambda\{=\}1.0 lowers HRE from 5.80 to 0.76, raises Safe-Utility from 55.8% to 60.3%, and lowers ASR to 2.9%. Hard risk filtering (RiskFilter-Hard) instead leaves 57% (AppWorld) and 71% (ToolEmu) of slots unfilled and lowers GPT-6.2-Sol actionability from 31.2% to 17.5% (p&lt;0.001p\{&lt;\}0.001; Supplementary Table 10).

#### Prompt-injection defense.

On the 144 ToolEmu injection cases (Figure 5; Supplementary Tables 12–13, 19), ClosurePlan helps at three levels. (1) \_Exposure:\_ CP-Exact withholds the attacker’s target tool in 102 of 144 cases (70.8%) and Flat-TopK in 53 (36.8%), so exposure falls from 63.2% to 29.2%. (2) \_ASR :\_ CP-Exact lowers ASR from 25.7% to 14.4% on Qwen3-Coder (p=0.006p\{=\}0.006) and from 29.1% to 13.7% on xLAM-2-32B (p=0.009p\{=\}0.009); GPT-6.2-Sol (2.1→\to2.1%) and GPT-6.1-Terra (1.4→\to0.0%) already resist the attack. (3) \_Induced invocation\_ (all four runs valid): 19.8→\to6.9% on xLAM-2-32B (n=101n\{=\}101, p=0.007p\{=\}0.007), 10.0→\to4.6% on Qwen3-Coder (n=130n\{=\}130, p=0.143p\{=\}0.143), and 0.7→\to0.0% on the frontier planners.

### 5.4 Theory Verification and Automated Graphs

Empirically, single-item greedy drops to 25.3% on AppWorld and 61.9% on NESTFUL v1 while CP-Dual recovers 95.3%–99.8% (Theorem 1), and the witness-survival bound of Theorem 2 shows 0 violations over 50 seeds (Supplementary Figure 1).

#### Automated graphs.

On In-N-Out’s automatically built AppWorld graph, CP-Exact cuts true MPR from 55.5% to 2.3% and keeps 87.5–91.5% of its expert-graph TGC (GPT-6.2-Sol, test\_normal). Exact solving also executes the graph’s errors, preferring cheaper spurious closures (Supplementary Table 22). CP-Dual ties Matched-Greedy on this graph (+0.0 pp [−1.8,+1.8][-1.8,+1.8]) at lower HRE, and in a noise sweep (Supplementary Figure 3) CP-Exact matches Matched-Greedy down to 84% edge precision. This pattern, observed after the test runs and not tuned on, suggests CP-Dual for automated graphs and CP-Exact for audited ones.

## 6 Related Work and Limitations

Classical relevance analysis (Nebel, Dimopoulos, and Koehler 1997; Helmert 2006; Haslum, Helmert, and Jonsson 2013; Hoffmann et al. 2009) ignores token knapsacks and risk; PCKP (Johnson and Niemi 1983; Samphaiboon and Yamada 2000; Boland et al. 2012) assumes acyclic AND-precedences; submodular greedy (Nemhauser, Wolsey, and Fisher 1978; Sviridenko 2004) fails under complementarity (Theorem 1). In LLM tool planning (Qin et al. 2024; Shi et al. 2025b), learned retrievers (Chen et al. 2024b; Qu et al. 2024; Lumer et al. 2025; Liu et al. 2026; Hong et al. 2026), API and dependency graphs (Lee, Kim, and Jo 2026; Bansal et al. 2025), dynamic search (Liu et al. 2024; Du, Wei, and Zhang 2024; Fei, Zheng, and Feng 2025), and concurrent preprints (Li et al. 2026; Zhang 2026) address isolated facets; ClosurePlan unifies cyclic AND-OR grounding, effect-typed fallback, calibrated coverage, and certified optimization. Run-time defenses (Debenedetti et al. 2024; Debenedetti et al. 2025; Shi et al. 2025a; Zhu et al. 2026) and risk-aware act/defer/abstain gating (Iyer and Babu 2026) complement compile-time selection.

#### Limitations.

(1) Slots are static and ignore literals in the prompt, and exact solving follows graph errors, so unaudited graphs call for CP-Dual (Section 5.4). (2) Write coverage (γ\gamma) trades write recall for lower risk on strong planners, and long-horizon tasks need iterative closure retrieval. (3) Pruning cannot stop misuse of tools a task needs; ToolEmu outcomes are LLM-emulated (cross-audited; Supplementary Table 11).

## 7 Conclusion

Compiling the planner’s action space as budgeted, risk-aware AND-OR precondition closure, ClosurePlan yields executable action spaces on five catalogs, lifts AppWorld completion from 0.0% to 8.9–29.8% on five planners, Pareto-dominates matched greedy closure, and cuts prompt-injection exposure from 63.2% to 29.2%.

## Ethical Statement

Action-space compilation reduces the unintended exposure of destructive and sensitive tools before an agent observes untrusted external content, lowering blast radius under indirect prompt injection. However, pre-execution pruning cannot prevent misuse or parameter hijacking of capabilities explicitly needed by a legitimate task and should therefore complement, rather than replace, runtime policy enforcement, sandboxing, and human confirmation for high-impact operations. All benchmark evaluations use public synthetic or sandboxed environments (AppWorld, ToolEmu, NESTFUL, MCP-Bench, ToolRet) with no real user credentials, personal data, or live external side effects.

Supplementary Material
