# 原文存档｜Mark Now, Sweep Later: Scheduling Context Edits under Prefix Caching in LLM Agents

> 来源：arXiv 2612.28038（Nanyang Technological University / Peking University / University of Chinese Academy of Sciences 等）　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.28038
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

## Abstract

LLM agents process their full context on each call, and prefix caching makes this affordable: a token behind an unchanged prefix costs 10–50 \times  less than a recomputed one. Agent harnesses still replace old tool results with stubs, but every edit forces the context after it to be recomputed. How often to edit is a hand-set constant, and the evidence conflicts: masking halves a coding agent’s cost in one study and raises it in others. No timing rule has yet been compared with the optimal schedule in hindsight on real sessions. Separating *marking* (what is dead) from *sweeping* (deciding when to remove them), as CADOC does, makes sweeping a rent-or-buy problem with a changing price. A dead token incurs a cache-read rent at every call, and a sweep pays to recompute everything it retains. We compute the exact optimal schedule in hindsight and propose LazySweep, which sweeps once the rent paid reaches the current price. For full sweeps it is  2(1+\eta) -competitive, with  \eta  the price’s rise within a cycle, and in steady state it loses only to second order. Across 7,215 sessions and seven price ratios, LazySweep always stays within 6.8% of the optimum, whereas a fixed schedule tuned to each ratio is up to 13.5% off, and CADOC’s rule costs up to 19.4% more when results die out of order. In five preregistered live runs on SWE-bench Verified, LazySweep solves as many issues as eager masking and overflow-only sweeping to within 2 points, while eager masking pays 1.6–2.3 \times  as much for input.

## 1 Introduction

Figure 1: Sweeping is a rent-or-buy problem. (a) A dead tool result that stays in the prompt is read from the KV cache at every later call: a rent. Replacing it by a stub changes the prefix, so everything after the stub is recomputed once, at  w  instead of  r : a price. (b) A recorded Codex session of median length (30 calls,  M{=}10 , 12.5 \times  prices; the commands in (a) come from it), with the input cost of each call as bar height. Once results die (call 12), eager masking sweeps at almost every call and never sweeping pays rent to the end. LazySweep lets the rent add up to the price and sweeps once, at call 19; the best schedule in hindsight sweeps at call 18.

An LLM agent works in a loop: the model reads the task and everything that has happened so far, emits a tool call, and the result is appended to its context. Because the whole history is re-read at every step, input dwarfs output. Codex sessions on SWE-bench Pro send 131 input tokens per output token [43], and the median call in a week of GitHub Copilot traffic has a 275:1 ratio [27]. *Prefix caching* makes this affordable. The attention keys and values of a prompt prefix are kept and reused by any later prompt that starts with the same tokens [21, 55, 12], and providers charge a tenth of the uncached price for a cached input token, or a fortieth on the newest models [1]. Practitioners treat the cache hit rate as the first metric of a production agent [15, 47].

Contexts still grow, so harnesses edit them. The most common edit replaces tool results older than a few steps by a short stub, either at every step [26, 33] or in batches [50, 37, 1], and heavier edits summarize whole spans [17, 25]. An edit shortens every later prompt, but it also changes the prefix, so the cache must recompute everything retained behind it (Figure 1a). In production, the first call after a compaction loses a median of 66% of its cache hit rate [27].

When to edit is mostly a hand-set constant: at every step, every three steps, once 5,000 tokens can be cleared, or once the context passes 100,000 tokens. Such constants do not move with the price of a cache miss, and the evidence behind them conflicts. A widely cited study finds that masking old observations halves the cost of a coding agent [26], while later work finds sliding windows and trimming more expensive than not editing at all [37, 11].

Two recent systems take the timing from the cache instead. Self-GC commits a planner’s edits once the forecast saving exceeds the cost of invalidating the cache [13], while CADOC commits batched replacements once their waiting cost reaches the cost of rebuilding the cached tail [53]. Both have been compared only against fixed heuristics. How far any timing rule is from the best schedule, and when it fails, is still unknown.

We show that the conflicting reports are one phenomenon seen at different cache prices, and we measure timing rules against the best schedule in hindsight. Dead content that remains in the prompt incurs a cache read at every call, a rent. Removing it costs the recompute premium on everything retained behind it, a price. Deciding when to remove it is therefore a rent-or-buy problem, with two complications. The price moves: it rises as live content arrives behind the dead and falls as later content dies. And because a session ends, the price must cover everything a sweep retains, not only the cached tail following the newest dead segment that CADOC prices for its endless stream. Following CADOC, we separate *marking* (what is dead) from *sweeping* (when it is removed) and focus on the sweeping rule. On a recorded Codex session (Figure 1b), eager masking sweeps 18 times and pays 2.35 \times  the optimal input cost, never sweeping pays 1.11 \times , and LazySweep, our rule, sweeps once and pays 1.01 \times . Our contributions are:

- •

The reversal. Re-pricing the publicly released runs from the masking study shows that its cost advantage reverses once a cache miss costs about ten times a hit (Section 2).

- •

A yardstick and its theory. We split the cost of any sweep schedule into rent and price, exactly also for engine time, and compute the best schedule in hindsight. The break-even rule LazySweep is  2(1+\eta) -competitive for full sweeps, where  \eta  measures how far the price moves within a cycle, a dependence no deterministic rule avoids. In steady state its loss is only second order, while CADOC’s tail price is near optimal there but has no worst-case guarantee (Section 3).

- •

Timing rules against the optimum. On 7,215 recorded sessions from 9 trace sets and seven price ratios, every fixed schedule fails at some ratio, while LazySweep stays within 6.8% of the optimum and, with a session-length prior, within 6.0% under all six marking rules we tested. When rerun commands kill results out of order, as in harnesses that drop superseded file reads, CADOC’s rule costs 7.4–19.4% more. On vLLM, LazySweep shortens sessions while the cache holds them, and counting evicted tokens as rent recovers the decisions of eager masking when it does not (Sections 4 and 5).

- •

Live behaviour. In five preregistered runs on real issues with agents from two model families, LazySweep solves as many issues as eager masking and as sweeping only on overflow within 2 points when pooled, while eager masking pays 1.6–2.3 \times  as much for input (Section 5.4).

## 2 Released Runs, Re-Priced

Lindenbauer et al. [26] ran SWE-agent on the 500 SWE-bench Verified instances with no context management, with observation masking (results older than  M{=}10  turns replaced by a placeholder at every step) and with LLM summarization, and released every trajectory with its prompts and the provider’s cached and uncached token counts. We bill each run as it was executed. A prompt token costs  r  if it lies in the longest common prefix with the previous prompt of the same session and  w  otherwise. We vary  \kappa=w/r  over the price sheets in use since 2024, from no discount ( \kappa{=}1 ) through the 10 \times  of most current APIs to the 12.5 \times , 25 \times  and 50 \times  of one provider’s successive model generations [1]. Both arms are real runs, so differences in agent behaviour are included.

Figure 2: Input cost of the masked arm relative to the unedited arm of the same released runs, as a function of the price ratio between an uncached and a cached token. Masking pays off without a cache discount and costs more from about  w/r=10  on.

Figure 2 shows the result (every arm in Table 8, Appendix C). Without a cache discount, masking cuts input cost to 0.50 \times  for Qwen3-Coder, in line with the original paper’s 52.7% saving. But masking also lowers the cache hit rate, from 98.2% to 53.7% for Gemini and from 97.8% to 48.0% for Qwen3-Coder. At  \kappa{=}10  it no longer saves anything for Gemini (1.00 \times ) and doubles the bill for Qwen3-Coder (2.00 \times ). At 12.5 \times  it costs 1.17–2.32 \times  as much as not editing (1.18–2.33 \times  with the token split the provider reported), and at 50 \times  2.88–4.89 \times , at similar solve rates. The summarization arm, which edits in batches of 21 turns, keeps a 93.0% hit rate and stays cheaper than not editing up to  \kappa{=}50 . The study was right for its prices. What an edit costs depends on *when* it is made, and the right timing moves with  \kappa .

## 3 Sweep Scheduling

Figure 3: Where to cut. One call of a recorded session (SWE-agent with Gemini 2.5 Flash on sympy-13852, rerun marking, 12.5 \times  prices; thousands of uncached tokens). An old file view  c_{1}  is dead, and a large test output  c_{2}  dies now because the test is rerun. LazySweep tries the deepest cut first. Sweeping from  c_{1}  would also recompute the turns between the two, far more than the rent paid, so it keeps  c_{1} . Sweeping from  c_{2}  recomputes only a short tail, which the rent due already exceeds, so it sweeps there, as the best schedule in hindsight does. CADOC prices a sweep by the tail behind the newest dead result, so it sweeps both and pays for the turns in between.

### 3.1 Model

A session has calls  t=1,\dots,T . Its context is an ordered list of *segments*: the system prompt, each assistant message and each tool result. Segment  i  has  s_{i}  tokens and first appears in the prompt of call  a_{i} , and segments are indexed in order of arrival. A *marking rule* gives every segment a death time  d_{i}\in\{a_{i}{+}1,\dots,T\}\cup\{\infty\}  and a stub length  e_{i}<s_{i} . From call  d_{i}  on, the segment may be replaced by its stub, which reclaims  g_{i}=s_{i}-e_{i}  tokens. Rolling-window masking marks a tool result dead  M  calls after it arrives; others mark results that are superseded, large or judged stale.

A dead segment is *unswept* while it is still stored in full. A *sweep*  (t,c)  replaces, before the prompt of call  t  is built, every unswept dead segment with index at least  c  by its stub (Figure 3). We call  c  the *cut* and assume without loss of generality that segment  c  is itself rewritten. A schedule  \sigma  is a set of sweeps with at most one per call. Eager masking sweeps at every death, and an append-only harness never sweeps. Prompts are billed as in Section 2, with  w>r  and  \kappa=w/r , as API prompt caches and the automatic prefix caches of open engines do within a turn, when calls are seconds apart. Section 4 replaces prices by measured time.

### 3.2 Rent and Price

Let  n_{t}  be the tokens of the segments appended at call  t , let  I_{t}=\sum_{i:\,a_{i}<t}(e_{i}\text{ if }d_{i}\leq t\text{ else }s_{i})  be the length the old context would have if dead segments vanished for free, and let

|    |    A_{t}(c)=\sum_{i\geq c,\ a_{i}<t}\bigl(e_{i}\text{ if }d_{i}\leq t\text{ else }s_{i}\bigr)  |    |  |

be the tokens retained from the cut onwards after a sweep  (t,c) . Write  G_{t}(\sigma)  for the reclaimable tokens of segments dead but unswept after the sweep (if any) of call  t .

###### Lemma 1 (Decomposition).

The cost of a schedule  \sigma  is

|    |    \underbrace{\sum_{t}\bigl(rI_{t}+w\,n_{t}\bigr)}_{\text{base}}+\underbrace{r\sum_{t}G_{t}(\sigma)}_{\text{rent}}+\underbrace{(w-r)\!\!\sum_{(t,c)\in\sigma}\!\!A_{t}(c)}_{\text{price}}.  |    |  |

The base cost is the same for every schedule, and CADOC uses the same split. A dead token that stays pays  r  at every call, and a sweep pays  w-r  on every token it retains after the cut, regardless of how few tokens it removes (Figure 3; proofs in Appendix A). A sweep that reclaims  g  tokens therefore pays off only if the session lasts at least  (\kappa-1)A_{t}(c)/g  more calls. Eager masking pays no rent and the highest price, and an append-only harness the reverse. When  w=r  the price vanishes and eager masking is optimal, which is the regime in which it was first evaluated.

### 3.3 Offline Optimum

In hindsight, the best schedule can be computed exactly. Let  x_{1}<\dots<x_{G}  be the segments that die within the session.

###### Theorem 1 (Offline optimum).

The schedule that minimizes rent plus price can be computed in  O(G\,T^{3})  time.

The price  A_{t}(c)  of a sweep depends only on  (t,c)  and not on earlier sweeps, so a dynamic program over time windows and dead segments finds the optimum (Appendix A). The optimum over *full* sweeps, which always cut at the earliest unswept dead segment, takes  O(T^{2})  time and is the comparator for position-blind rules and for engine time.

### 3.4 A Break-Even Rule

A harness does not know how long a session will last or what will die next. Like CADOC’s commit rule, LazySweep (Algorithm 1) keeps, for every unswept dead segment  i , the rent  p_{i}  it has paid so far. Before call  t  it compares, for each unswept dead segment  c , the rent that the suffix from  c  has paid and owes at this call with the price of sweeping it,

|    |    R_{t}(c)=\sum_{i\geq c}\bigl(p_{i}+r\,g_{i}\bigr),\qquad K_{t}(c)=(w-r)\,A_{t}(c),  |    |   (1) |  |

the sum running over unswept dead segments, and it sweeps the deepest suffix with  R_{t}(c)\geq K_{t}(c)  (Figure 3). Counting the rent due makes the rule sweep at once a large result that dies near the end of the context. The rule has no parameter beyond the price sheet. With  w=r  it sweeps at every death, like eager masking; as  \kappa  grows it waits longer, and if the rent never reaches the price it never sweeps.

Algorithm 1  LazySweep (one call)

   0: unswept dead segments  c_{1}<\dots<c_{k}  with rent paid  p_{c_{1}},\dots,p_{c_{k}}    1: for  j=1,\dots,k  do  \triangleright  deepest suffix first    2: if  R_{t}(c_{j})\geq K_{t}(c_{j})  then  \triangleright  Eq. (1)    3: replace  c_{j},\dots,c_{k}  by their stubs; break   4: send the prompt   5:  p_{c}\leftarrow p_{c}+r\,g_{c}  for every dead segment  c  still unswept

### 3.5 Guarantees

The rule applies the ski-rental principle [19] to a suffix, and for full sweeps it inherits a guarantee in the style of the TCP acknowledgment problem [9]. Unlike in the classical setting, the price is not constant. It grows while the rule waits, as live tokens arrive after the dead ones, and it drops when later segments die. We define a cycle as the sequence of calls between two consecutive sweeps performed by the rule. The calls after its last sweep form a final cycle.

###### Theorem 2 (Competitive bound).

Let LazySweep be restricted to full sweeps, and let  1+\eta  be the largest ratio between the highest and the lowest price that the rule faces within one of its cycles, the final one included. Then its rent plus price is at most  2(1+\eta)  times that of the best full-sweep schedule in hindsight. No deterministic online rule has a ratio below  2 .

With a constant price this is the classical factor  2 . The dependence on  \eta  cannot be avoided: if a dead segment pays rent at rate  \rho  while its price grows at rate  \mu , every deterministic rule has ratio at least  2+\mu/\rho , and comparing the rent with the current price, as LazySweep does, gives  2/(1-\mu/\rho)  (Proposition 1). Because  \eta  is measured on the rule’s own cycles, the theorem certifies a run after the fact; with rolling windows and bounded call sizes,  \eta  can also be bounded in advance (Corollary 2). On real sessions the certified factor has a median of 3.5–8.4 across trace sets, yet the ratio actually attained has a median of only 1.00–1.24. A steady-state analysis explains the gap.

#### Steady state.

The factor  2  needs an adversary that ends the session right after a sweep, and a large  \eta  needs a price that climbs within a cycle. Neither is typical of a long session with regular arrivals. In the *uniform session*, every call appends  D  tokens:  b  permanent ones and a tool result that dies  M  calls later, leaving a stub of  e . Let  g=D-b-e ,  \nu=b+e  and  A_{0}=(M-1)D-b . A full sweep after  n  deaths retains  A_{0}+n\nu  tokens, so sweeping every  n  calls costs, per call, the amortized price plus the rent of the garbage that piles up in a cycle,

|    |    \phi(n)=r\Bigl[\frac{(\kappa-1)A_{0}}{n}+\frac{g\,(n-1)}{2}+(\kappa-1)\nu\Bigr].  |    |   (2) |  |

###### Theorem 3 (Steady state).

In the uniform session, as  T\to\infty , the rent plus price per call of the best full-sweep schedule tends to  \Phi^{\star}=\min_{n\geq 1}\phi(n) . LazySweep makes only full sweeps, one every  L  calls,  L  the least integer with  gL(L+1)/2\geq(\kappa-1)(A_{0}+L\nu) . If  (\kappa-1)\nu\geq g/2 , then with  S=\sqrt{2(\kappa-1)A_{0}\,g}  and  \delta=((\kappa-1)\nu-g/2)/S ,

|    |    \frac{\phi(L)}{\Phi^{\star}}\leq\frac{\delta+\sqrt{1+\delta^{2}}}{1+\delta}+\frac{g}{2S}\leq 1+\frac{\delta^{2}}{2}+\frac{g}{2S}.  |    |   (3) |  |

The rule that prices only the tail behind the newest dead segment sweeps every  L_{C}  calls,  L_{C}  the least integer with  gL_{C}(L_{C}+1)/2\geq(\kappa-1)(M-1)D , and  \phi(L_{C})/\Phi^{\star}\leq 1+b/(2A_{0})+g/S .

Test (1) is the classical balance of holding and ordering costs [14], except that it prices the sweep at the end of the cycle,  A_{0}+L\nu . LazySweep therefore waits about  \delta+\sqrt{1+\delta^{2}}  times the optimal period. The extra wait costs only to second order, because a period  x  times the optimal one costs  (x+1/x)/2  times the optimum on the part of Eq. (2) that depends on  n . For  M{=}10 , 40% permanent tokens and  \kappa{=}12.5 , LazySweep is within 5.7% of the optimum in steady state, while Theorem 2 certifies only  4.3  for the same session. Over 980 uniform sessions with  M\leq 20  and  \kappa\leq 50  its median ratio is 1.02; the worst, 1.94, comes with short windows and mostly permanent calls.

#### Relation to CADOC.

For full sweeps, test (1) takes the same form as CADOC’s commit rule [53] but uses a different price. CADOC counts only the cached tokens following the newest dead segment (Figure 3). Theorem 3 shows when this is the right choice. In steady state the tokens retained between dead segments cost  (\kappa-1)\nu  per call whatever the period, so leaving them out picks nearly the optimal period (median ratio 1.00, worst 1.20 over the same sessions), whereas including them makes LazySweep wait longer. A session ends, however, and a schedule that never sweeps never incurs that cost. Leaving it out then removes any guarantee, even at a constant price. With  B  retained tokens between two small dead segments and a cached tail of  H , the tail rule pays about  1+B/H  times the cost of not sweeping if the session ends right after it sweeps (Proposition 2). CADOC’s bound,  2Q_{\max}/Q_{\min}  over its tail prices, covers that cost only when every schedule pays it alike, whereas Theorem 2 includes it. The two prices thus trade a second-order loss in steady state for a worst-case guarantee, and they differ most where sessions are short, ratios high or marks out of order (Section 5).

### 3.6 Extensions

#### A session-length prior.

Not knowing how long a session will last costs in two ways. A sweep made shortly before the end is wasted, and a large result that dies soon after it arrives, cheapest to sweep at its death, is kept for the rest of the session if its price then rises faster than its rent ( \mu\geq\rho ). Given past sessions, LazySweep+ uses only the mean residual life  m(t)=\mathbb{E}[T-t\mid T>t]  and sweeps the deepest suffix with

|    |    \rho_{t}(c)\,m(t)\geq K_{t}(c)\quad\text{and}\quad R_{t}(c)+(w-r)\,n_{t}\geq K_{t}(c),  |    |  |

where  \rho_{t}(c)=r\sum_{i\geq c}g_{i}  is the rent of the suffix per call. The first condition, a gate, skips suffixes whose rent over the expected rest of the session cannot repay the price. The second anticipates the rise in price that one call of waiting brings. A result that dies at the end of the context is then swept at once whenever waiting a call would cost more than the sweep, which is the worst-case optimal decision for a single segment (Proposition 4).

#### When the cache evicts.

The model takes a cached token to stay cached. On a shared engine under memory pressure, or after a provider’s cache expires, part of the prefix that a call expects to hit is recomputed.

###### Corollary 1 (Eviction).

If at every call a share  q  of the tokens that would be read from the cache is recomputed, every schedule costs what Lemma 1 gives with  r  replaced by  r_{q}=r+(w-r)q . A dead token then pays a rent of  r_{q}  and a sweep  (w-r)(1-q)  per retained token, and Theorem 2 holds for LazySweep at the ratio  w/r_{q} , which falls to 1, where eager masking is optimal, as  q\to 1 .

A harness measures  q  as the share of the tokens it expected to hit that the provider reports as uncached. LazySweep q  uses this share over the session’s earlier calls, so it makes the same decisions as LazySweep when no tokens are evicted.

## 4 Engine-Level Cost

Prices summarize what a token costs a provider to serve. An operator who runs the engine pays in time instead, and time is not linear in token counts. We measured vLLM 0.11 serving Qwen3-8B (FP8 weights) with automatic prefix caching on one NVIDIA H20, using 168 requests with cached prefixes of up to 164k tokens (Appendix B). The time of a call with  c  cached,  u  uncached and  o  generated tokens is

|    |    \tau(c,u,o)=\lambda c+\alpha u+\alpha_{2}\,u\bigl(c+\tfrac{u}{2}\bigr)+\bigl(\beta+\gamma(c+u)\bigr)\,o,  |    |   (4) |  |

with  \alpha=0.058  ms,  \alpha_{2}=4.5  ns,  \beta=14.0  ms,  \gamma=87  ns and  \lambda=0.45\,\mu s (median relative error 2.9% on time to first token and 0.2% on decode time per token; Figure 5).

Rent and price carry over exactly.

###### Lemma 2 (Engine decomposition).

Under Eq. (4) the time of a schedule  \sigma  is a base that does not depend on  \sigma  plus  \sum_{t}\bar{r}_{t}\,G_{t}+\sum_{(t,c)\in\sigma}\bar{K}_{t}(c) , where

|    |    \bar{r}_{t}=\lambda+\alpha_{2}u_{t}+\gamma o_{t},\quad\bar{K}_{t}(c)=(\alpha-\lambda)A+\alpha_{2}A\bigl(P+\tfrac{A}{2}\bigr),  |    |  |

 u_{t}  and  o_{t}  are the uncached and generated tokens of call  t ,  A=A_{t}(c) , and  P=I_{t}-A  is the retained context in front of the cut.

A dead token’s rent thus increases with the prefill and output lengths of the call, and a sweep’s price with the depth of the cut. Their exchange rate, which a price sheet fixes at one number, is

|    |    \kappa_{\mathrm{hw}}=\frac{\alpha-\lambda+\alpha_{2}(P+A/2)}{\lambda+\alpha_{2}u+\gamma o}.  |    |  |

At a 70k-token context it ranges from 23 for a 50-token tool call to 2.0 for a 2,000-token answer (12 for the median Codex output), around the 10–12.5 \times  of common price sheets. LazySweep needs no change. It uses the rent and price of Lemma 2, with the mean output length of the session’s earlier calls standing in for that of the coming call, and the full-sweep optimum takes  \tau  as the cost of a call.

## 5 Experiments

### 5.1 Setup

#### Traces.

We use 9 sets of recorded agent sessions, with 7,215 sessions and 311,690 LLM calls in total (Table 9, Appendix D). Seven are coding agents: Codex CLI with GPT-5.4 on SWE-bench Pro [43, CX;]; the unedited and masked arms of SWE-agent with Gemini 2.5 Flash (SG, SG-m) and Qwen3-Coder 480B (SQ, SQ-m) on SWE-bench Verified [26], which show different real behaviour on the same tasks; and OpenHands (OH) and SWE-agent (NS) sessions sampled from two public releases [36]. The other two are deep-research runs on BrowseComp-Plus [5, BR;] and a Claude Sonnet 4.6 assistant on GAIA [45, GA;].

#### Marking and sweeping.

Unless stated otherwise, a tool result dies  M{=}10  calls after it arrives, as in the released study, and leaves a 10-token stub. We compare sweep rules on the same marks: *Eager* masking at every death; *Never*; *Every- n * calls for  n\in\{3,5,10,20,40\} ; *Clear- X *, which sweeps everything once  X\in\{5\text{k},20\text{k},50\text{k},100\text{k}\}  tokens can be reclaimed; *Budget- Y *, which does so once the context exceeds  Y\in\{100\text{k},150\text{k}\}  tokens; LazySweep; and LazySweep+, with a mean residual life estimated leave-one-out per trace set. Every-3 and Clear-5k are the published settings of two systems [50, 1]. We report input cost relative to the offline optimum of Theorem 1 for the same marks.

### 5.2 Price Ratios and Marking Rules

Table 1: Worst input cost relative to the offline optimum over seven price ratios ( M{=}10 ). Best: the fixed rule with the best worst case per trace set, chosen in hindsight among eleven. LS, LS+: LazySweep, LazySweep+. All ratios in Appendix D.

|    |    |    |   fixed schedule |    |   ours |  |
|    |   Eager |   Never |   Ev-5 |   Ev-20 |   Cl-5k |   Cl-50k |   Best |   LS |   LS+ |  |
|   CX |   3.52 |   1.74 |   1.43 |   1.22 |   1.81 |   1.41 |   1.18 |   1.05 |   1.04 |  |
|   SG |   4.19 |   3.40 |   1.58 |   1.29 |   1.33 |   1.89 |   1.24 |   1.04 |   1.03 |  |
|   SG-m |   4.18 |   3.43 |   1.57 |   1.30 |   1.34 |   1.91 |   1.24 |   1.03 |   1.03 |  |
|   SQ |   5.15 |   2.43 |   1.77 |   1.30 |   1.39 |   2.00 |   1.30 |   1.05 |   1.05 |  |
|   SQ-m |   5.14 |   2.53 |   1.76 |   1.31 |   1.37 |   2.05 |   1.31 |   1.05 |   1.05 |  |
|   OH |   4.84 |   1.81 |   1.79 |   1.24 |   1.33 |   1.80 |   1.24 |   1.07 |   1.04 |  |
|   NS |   4.24 |   1.46 |   1.59 |   1.17 |   1.19 |   1.46 |   1.17 |   1.03 |   1.03 |  |
|   BR |   4.99 |   1.37 |   1.80 |   1.28 |   1.29 |   1.37 |   1.28 |   1.03 |   1.02 |  |
|   GA |   2.05 |   1.05 |   1.18 |   1.04 |   1.04 |   1.05 |   1.04 |   1.01 |   1.01 |  |

Figure 4: Worst case over the 9 trace sets at every price ratio ( M{=}10  marking), relative to the best schedule in hindsight; the bottom panel enlarges the shaded band. LazySweep stays within 6.8% at every ratio and CADOC’s commit rule within 11.0%, while the best fixed rule per ratio, chosen in hindsight, is 3.8–11.7% off.

Table 1 and Figure 4 give the main result. Without a cache discount, eager masking is optimal and LazySweep reproduces it exactly. As the ratio grows, eager masking drifts away from the optimum, to 1.74–3.05 \times  at 12.5 \times  and up to 5.15 \times  at 50 \times , while never sweeping approaches it from as far as 3.43 \times . Every fixed rule is good only at some ratios. A harness knows its ratio, so the fair baseline is a fixed rule chosen for each ratio. Picked on the other eight trace sets, it is up to 10.0% off at 12.5 \times  and 13.5% at 50 \times , against 5.3% and 6.3% for LazySweep. LazySweep is within 6.8% of the optimum in all 63 settings (median 2.6%), no single session is more than 24.9% above it at 12.5 \times  (Table 12), and at that ratio it costs 42–66% less than eager masking. Against not editing, the gain depends on session length. It reaches 50% on long coding sessions; on short research sessions, where not editing is within 1.2% of the optimum, LazySweep costs 1.6% more. Under a hard 64k-token window LazySweep remains the cheapest rule (Table 22).

#### Other marking rules.

Table 20 in Appendix D covers rolling windows of 5 and 20 calls, an age-and-size rule in the style of demand paging [33], and two size-aware rules that kill large results early. Under the windows and the age rule, LazySweep stays within 8.3% of the optimum. Under size-aware marking it is up to 13.6% off on the Codex traces, whose tool results are the largest. There the price of sweeping a large result that has just died rises faster than the rent accrues ( \mu\geq\rho ), so a rule that waits for the rent to reach the current price never sweeps it. The session-length prior repairs this: LazySweep+ is within 6.0% of the optimum in all 378 settings of the six marking rules, where every fixed rule is at least 63% off somewhere.

#### A cache-aware commit rule.

As Theorem 3 suggests for marks that die in order, CADOC’s commit rule [53], run on the same marks, is close to LazySweep at 12.5 \times  (0.4–6.1% above the optimum). Over the seven ratios it is up to 11.0% off, against 6.8% for LazySweep. It is better than LazySweep in 13 of 63 settings, by at most 0.3 points, and worse in 21, by up to 6.7 points. The largest gap is on the short research sessions, where the part of the price that CADOC leaves out is what tells a rule to wait (Table 11). When a rerun command kills a result, deaths come out of order and the gap grows. On the 5 sets that record commands, CADOC costs 7.4% more than LazySweep at 12.5 \times  and 19.4% more at 50 \times , and it is up to 29.3% off the optimum against 5.7% (Table 17). Shipping harnesses mark this way; Cline, for instance, drops earlier reads of a file once it is read again [8]. Most of the gap comes from the price, not from the cut: CADOC costs 6.0% more than LazySweep restricted to full sweeps, which costs 1.3% more than LazySweep (Table 16).

### 5.3 Engine Time

We evaluate every rule on all traces under Eq. (4) (Table 4). Ratios are smaller than those for prices because session time includes decoding, which no rule changes. Eager masking makes sessions 1.06–1.57 \times  as long as the optimum and is slower than never sweeping on every trace set, while LazySweep deciding with the engine model is within 1.4% of the optimum. Deciding with a price sheet instead costs up to 3.0% at 12.5 \times  and 7.1% at 50 \times , because this engine’s exchange rate is nearer 10 and moves with the output length.

We then replay 12 recorded Codex sessions of 30–43 calls, 71k–108k tokens at their longest, on the engine itself. Every prompt is rebuilt under each policy and sent with the recorded output length and a salt of its own, and plans use only what is known before each call (Appendix B). The engine’s cache hit rates agree with the simulator within 0.16%, so the accounting of Section 3 is what the engine does, and measured session time agrees with Eq. (4) within 1.1% for every policy (Table 5, Appendix B). As predicted, eager masking is 32% slower than LazySweep, which is 5% faster than never sweeping, and eager masking makes the time to first token, the latency a user feels at every step, 3.66 \times  that of the unedited run. On this workload a well-chosen fixed period comes close to LazySweep (Every-5 differs from it by 3.1%), as Table 4 predicts for Codex.

#### Several sessions at once.

Replayed four at a time (Table 6), the rules keep their order in every batch and both gaps widen: eager masking takes 50% longer than LazySweep, which finishes 12% sooner than never sweeping. Memory pressure changes the picture. With 16 sessions on one A100 whose cache holds at most 0.365 of their peak context, prefixes are evicted before they are reused, and eager masking finishes first, in 0.84–0.86 \times  the time of LazySweep (Appendix B). Counting the misses as rent recovers this. On shared GPUs with a quarter and an eighth of that peak, LazySweep q  sent the prompts of eager masking in 505 and all 527 of 527 calls and, by Eq. (4) under the reported hits, took 0.878–0.881 \times  the time of LazySweep, as simulated.

### 5.4 Behaviour

The replays above hold each session fixed. For cost this matters little: the cost ratios of Table 1 differ by at most 3.7% between the trajectories of the two extremes, which the released study ran live (Table 8). Whether a rule changes what agents solve needs live runs.

#### Live, with edits and tests.

We ran Qwen3-Coder-30B-A3B on 300 Django and SymPy issues of SWE-bench Verified, 5 issues of one repository per session, with results dead  M{=}5  calls after they arrive; every patch is graded by the issue’s own tests (Appendix E.2). All rules see identical prompts and share one trajectory until their sweep decisions first differ, each using its own cache salt (Appendix E.1). The analysis was fixed before grading: LazySweep against eager masking over 5 rounds and, only if that comparison meets the criterion, against sweeping only on overflow over 3 rounds, each with a margin of 5 points.

LazySweep minus eager masking was  - 1.4 points of solve rate (95% interval  - 3.4 to +0.6), which excludes a loss of 5 points, and eager masking paid 1.63 \times  as much for input at 12.5 \times  and 1.39 \times  as much per solved issue. Against sweeping only on overflow the difference was  - 2.8 points ( - 5.5 to  - 0.2), so a loss of 5 points could not be excluded. We found no mechanism for this shortfall (Appendix E.1) and preregistered a confirmation with new seeds and all five rules, which did not reproduce it (+0.7 points,  - 1.5 to +2.7). Three further preregistered runs, with  M{=}10  marking, with gpt-oss-20b from a second model family and with one issue per session, all exclude a loss of 5 points against both rules. Pooled over all five runs, an analysis we did not plan, LazySweep minus sweeping only on overflow is  - 0.8 points ( - 1.8 to +0.2), minus eager masking +0.2 ( - 0.9 to +1.2) and minus CADOC  - 0.8 ( - 1.7 to +0.1), so a loss of more than 2 points is excluded against each.

## 6 Related Work

#### Prefix caching and agent serving.

Prefix caches [12, 55, 21] are managed for agents: retention across tool calls [22], eviction [29], prediction of the next agent [54], reordering of shared context blocks [16] and distributed pools [43]; production studies measure the workload [27, 41, 47]. This line assumes append-only contexts; Liu et al. [27] name prefix-preserving compaction as an open problem.

#### Context editing.

Masking [26], pruning [30], learned compression [17] and editing [39], demand paging [33], compaction [25], structured eviction [44] and memory systems [38, 7] decide *what* to drop. Some edit less often to preserve the cache: TokenPilot every three turns [50], CliffCompaction when a budget is exhausted [37] and Anthropic’s context editing once a minimum can be cleared [1]; others prepare the edited cache in the background [40, 6] or edit only after the cache expires [52]. Their timing is fixed and can be replaced by a sweeping rule.

#### Editing the cache itself.

Engines can drop KV entries without recomputing what is retained, or repair part of the retained suffix [11, 32, 18, 28, 23, 49, 34, 24, 51], which removes or lowers the price of a sweep but needs engine support and leaves states matching no prompt. Our model covers them as a lower price and applies unchanged to APIs and stock engines.

#### Cost models and cache-aware timing.

Lumer et al. [31] measure API caching for agents without editing; Song [46] prices query-aware prompt compression against the cache. The gate of LazySweep+ is Self-GC’s break-even test [13] with a session-length prior; used alone it is up to 49.4% from the optimum (Appendix D). An unpublished draft times whole-history summarization by ski rental [2]. We add the exact optimum on real sessions, failure modes and engine costs. The offline problem is dynamic lot sizing [48] with a cut-dependent setup cost, and online joint replenishment [4] batches orders at fixed setup costs. LazySweep+ resembles ski rental with predictions [42], but unlike for one segment its robust variant is not consistent (Proposition 5). Classical variants [35, 10, 20] keep the price fixed; here it moves.

## 7 Limitations

Most results replay recorded trajectories, and live evidence on behaviour covers two open models on two Python repositories, not frontier models or other languages. Seven of the 9 trace sets are coding agents, and four share one study’s tasks. The price model assumes a cache that lasts the session and bills per token; idle gaps between user turns, where the cache is lost and a sweep is free, are outside our traces. The engine model is calibrated for one GPU and one stream. Under memory pressure, reloads add to the rent and sweeping sooner pays: CADOC is then cheaper on average in simulation, eager masking finishes first on the engine, and live on shared GPUs eager masking paid less by the engine’s count (Appendices B, E.1). LazySweep q  was only replayed, and its running share  q  adapts slowly to changing pressure. Marks are taken as given. We run CADOC’s commit rule without its retrieval cards, capacity guards and eligibility rule. The worst-case bound covers full sweeps, the steady-state analysis uniform sessions, and LazySweep+ has no worst-case guarantee (Proposition 5).

## 8 Conclusion

Under prefix caching, the cost of a context edit depends on when it is made. Treating removal as rent-or-buy explains why masking looked cheap before caches were priced but looks costly now, and it yields the best schedule in hindsight as a yardstick. Measured against it, every fixed schedule performs well only at some prices, while a break-even rule that prices everything a sweep retains stays within a few percent of the optimum at every ratio, with a worst-case guarantee and only a second-order loss in steady state. In practice, at a 10 \times  cache discount or more, do not edit at every step, and leave sessions of a few dozen calls unedited. Otherwise let the rent already paid decide when to edit, add a session-length prior if large results die early, count evicted tokens as rent when the cache is shared, and check solve rates live. Two questions remain open: a guarantee for rules that choose where to cut, and their behaviour in live settings when many sessions share one cache.

## AI Use Statement

This study made partial use of generative artificial intelligence tools. Under the guidance of the authors, Claude (Anthropic) and Codex (OpenAI) were used for literature research, manuscript polishing, and writing.

The authors reviewed the AI-assisted outputs and bear final responsibility for the entire content of the paper and its main innovative contributions. The large language models studied in the live experiments (Qwen3-8B and Qwen3-Coder-30B-A3B) are part of the research methodology, and the relevant descriptions are provided together with the corresponding experiments.

## Impact Statement

This paper studies when an LLM agent should remove dead content from its context when the serving system caches prompt prefixes. The results lower the cost and latency of running agents, which reduces the compute and energy spent per task; in our live runs its solve rate stayed within the preregistered 5-point margin of editing only on overflow, though a smaller loss is not excluded. Cheaper agents are cheaper for every use, including harmful ones; we see no consequence specific to this work beyond those of making LLM inference more efficient. All traces we use are public releases of agent runs, and we collected no data from people.
