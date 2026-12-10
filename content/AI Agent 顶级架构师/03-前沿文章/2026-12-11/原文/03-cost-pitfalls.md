# 原文存档｜Six Pitfalls in Measuring the Cost of Coding Agents

> 来源：arXiv 2612.15434　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15434
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Agent benchmarks now report dollars beside accuracy, but cost is usually estimated from
token counts and a single provider’s price list, on one task suite, in one run, in one execution
order. We ran a study of code mode—a harness’s programmatic tool-calling mode against its native
tool calling—across six models from five providers, alongside four other open-source harnesses, on
two task suites (8,520 planned cells). The protocol was pre-registered, with 23 documented amendments
(Appendix A); a replication criterion and a counterbalanced re-run plan were filed
before those data existed. We metered every request at a gateway that records each provider’s usage
and cache accounting, validated to 0.023% on one 62-run Anthropic development pilot whose raw logs
are not in the checksummed artifact.
On the second suite, code mode (PTC against native) was cheaper for DeepSeek and gpt-6-luna:
−21.8% [−37.46, −9.38] and −16.6% [−24.35, −8.55] per task
(both intervals exclude zero and both survive Holm), and −22.64% [−39.77, −9.19] and
−18.01% [−25.14, −10.61] on cells both modes solved. A counterbalanced re-run
reproduced the per-task savings (−16.8% [−29.8, −6.3] and −19.0% [−29.0, −9.4]).
Neither saving appears on batch 1. We use the study to quantify six
pitfalls. (1) Token volume is not cost: pricing tokens without cache accounting reverses the
point-estimate sign of the code-mode effect for three of six models, whose billed intervals include zero; after Holm correction only Haiku survives on batch 1. (2) Cache configuration is part of the
treatment: where the cache breakpoint sat decided whether code mode was cached at all, and moving it
made the same matrix 3.4 times cheaper. (3) Accounting can be missing: on one provider’s
compatibility endpoint 128.1M input tokens arrived without a cache split, and the study’s own cost tool
reported more money than was spent. (4) Execution order carries cost: one configuration’s cost
varied 1.75–3.82-fold with its slot; the order effect was significant in 1 of 9 re-run rows, and a
counterbalanced re-run did not bring the reversed GLM saving back (within the −8.1% to +8.0% native-arm drift).
(5) Cost without quality misleads: on one model, code mode looked 54% dearer per task but was
101% dearer per solved task, because it also solved fewer tasks (46 against 60 of 62), and the re-run
reproduced the gap (48 against 62). (6) One suite is not enough: two interleaved collections of
identical requests differed by −5.3%, with an interval half-width of 11.6% at 31 tasks, and our
own pre-registered replication on a second suite failed for all four providers. On Claude Haiku 4.5, code mode
is dearer and less reliable on batch 1 (the same per-solved direction appears on the second suite, but those intervals include zero). We give a checklist for cost measurement and release the gateway,
logs and analysis code.

### 1 Introduction

Cost has become a first-class outcome in agent evaluation. Accuracy-only leaderboards reward
needlessly expensive agents (Kapoor et al., 2024); cost-of-pass combines price and success
(Erol et al., 2025); leaderboards now log per-task cost across tens of thousands of rollouts
(Kapoor et al., 2025); and coding-agent papers report dollar cost on SWE-bench
(Jimenez et al., 2024; Xia et al., 2025; Zhang et al., 2024) (about $0.43 per Lite task for AutoCodeRover). Agentic coding consumes orders of magnitude more
tokens than code chat, and runs of the same task vary widely (Bai et al., 2026), so the stakes
are real.

How cost is measured, however, has received far less scrutiny than how accuracy is measured.
A typical cost figure multiplies token counts by one provider’s list prices, sometimes assuming no
prompt caching (Xu et al., 2024), on one task suite, from one run per configuration, with
configurations run in a fixed order. Each of these choices can bias a cost comparison, and none is
usually tested.

We tested them in the course of a study of code mode, a design in which an
agent writes a program that calls its tools instead of issuing one tool call per model request
(Wang et al., 2024). Vendors report large token savings from code mode
(Anthropic, 2025a; Anthropic, 2025b; Cloudflare, 2026), while
academic work finds the saving depends on workload (Patel et al., 2026). We compared the
programmatic tool-calling mode of an open-source harness with its native mode, on six models from five
providers, alongside four other harnesses, on two task suites. A gateway between every harness and
every provider recorded each provider’s own usage block, including the cache split, for every
request.

The study’s answer about code mode is mixed. On batch 1 no model was significantly cheaper under
code mode; on the second suite DeepSeek and gpt-6-luna showed a saving that a counterbalanced re-run
reproduced (§9). The filed replication of the batch-1 pattern failed. The more general result
is what it took to reach that answer. At six points a standard measurement practice would have
changed the conclusion or mis-sized it, and we can quantify each one with the study’s own data.

#### Contributions.

1. 
Six pitfalls in measuring agent cost, each quantified on a real study
(§5–§8): three in cost accounting, one in experimental
design, one in the outcome measure, and one in inference.

2. 
A checklist that addresses each one (§10).

3. 
A gateway-metered, cross-provider measurement of code mode’s billed cost, validated against
provider billing, with a pre-registered replication reported although it failed, and a pre-registered
re-run of the central contrast under counterbalanced order (§6.1, §9).

4. 
The gateway, run records, logs and analysis code, with every reported number re-derivable
(Appendix F). Unlike the largest public agentic trace set, which records
anonymised providers and cached-token counts from human-driven sessions
(Nixon et al., 2026), our logs come from controlled matrices, name each provider, keep the
cache-write count where the provider reports one, and were checked against the provider’s bill where
its balance could be read.

### 2 Related work

#### Cost in agent evaluation.

Beyond the work above, Efficient Agents decomposes framework
design into cost-of-pass (Wang et al., 2025). The closest work, a preregistered
benchmark, treats prompt wording, inference effort and harness policy as interacting factors and
measures cost per successful task, including runs on DSH (Weinberger and Hozez, 2026). We share
its outcome measure but study the measurement itself: billed against priced cost, execution order, a
noise floor and replication. An enterprise router study argues that a harness’s defaults, caching
among them, set the bill (Kwartler et al., 2026). Production gateway data report per-agent
cache hit rates across coding agents (Jaigu, 2026), and an independent CLI
benchmark finds that several agents do not cache at all (Kalelioğlu and Dilmegani, 2026). A cheaper
list price does not guarantee a cheaper run (Chen et al., 2026), and routers exploit price
differences between models (Ong et al., 2025; Chen et al., 2024; Ding et al., 2024; Yang et al., 2026b).

#### Validity of agent evaluation.

Harness choice alone can change tokens per solved task
40-fold (Vats and Golev, 2026), and changing only a harness’s context handling, with model and
task fixed, changes solve rates (Lewis, 2026); harness gains are comparable to model
gains and harness effects are heterogeneous across models (Han and Sun, 2026); harness-induced
variance can exceed model variance (Zhang et al., 2026b); a controlled pairing study finds
resolve rates moving by up to 44 points and charged tokens per resolved task by more than
20-fold across harnesses for the same model (Zhao et al., 2026); a factorial harness-design
study varies planning, action space and context management with cost effects
(Fan et al., 2026); and leading SWE-bench entries are statistically inseparable
(Liu et al., 2026). One study finds rankings stable under scaffold shift
(Ndzomga, 2026). Nominally deterministic agent runs vary by several points of pass@1
(Bjarnason et al., 2026), and run-count guidance exists for accuracy but not for cost
(Blackwell et al., 2024; Potamitis et al., 2025); a survey finds that no prominent agent
benchmark reports a complete standardised cost record (Nageshwaran et al., 2026). Repeated
configurations vary in per-cell cost with coefficients of variation of 2.4–8.4%
(Hu et al., 2026), and A/A designs have been proposed for accuracy
(Kaliyev and Maryanskyy, 2026). Failed replications of LLM evaluation claims are published
(Schaeffer et al., 2023; Mirzadeh et al., 2025; Xu and Wu, 2026).

#### Caching and its measurement.

Claw-SWE-Bench v1 reports per-harness billed cost from
provider billing logs together with per-harness cache hit rates (Zheng et al., 2026a), and a
gateway benchmark publishes per-arm hit rates from spend logs (LiteLLM team, 2026).
Caching cuts agent cost by 41–80% across sessions (Lumer et al., 2026); identical
runs on open-weight models show harness-dependent cache regimes (de la Rubia and Pafka, 2026); and a
preregistered benchmark reports that hits are probabilistic and that one provider route returned no
cached tokens for days (Weinberger and Hozez, 2026). An empirical study of 120 prompt-caching
pull requests finds that mis-integrations are common, often silent, and provider-API heterogeneous
(Zhang et al., 2026a). Anthropic documents that its OpenAI-compatible layer does not support
prompt caching (Anthropic, 2025c), and issue reports observed the effect in harnesses
(cline, 2026; NousResearch, 2026); other routers forward cache markers
(OpenRouter, 2026). Code minification can cut state-in-context agent input tokens
substantially on SWE-bench Verified, with a corresponding drop in resolve rate
(Hrubec and Cito, 2026). Serving-side prompt reuse is well studied
(Gim et al., 2024; Yao et al., 2025; Jiang et al., 2024).

#### Code mode and tool interfaces.

Executable code as an action space was introduced by
CodeAct (Wang et al., 2024). A synthetic study finds a token crossover near a fan-out of 26
calls (Patel et al., 2026); a five-interface study places programmatic calling between typed
calls and bash (Mak et al., 2026); restricting coding agents to one code-execution tool
holds pass rates while costs swing 20–40% (Yang et al., 2026a). Vendor
demonstrations report order-of-magnitude token savings when the alternative is stuffing large MCP
catalogs into context (150,000→2,000 tokens, 98.7%; or ∼99.9% fewer input tokens for a
2,500-endpoint API) (Anthropic, 2025a; Cloudflare, 2026); those figures
measure progressive disclosure of huge HTTP APIs, not billed cost of programmatic versus native
calling inside a coding harness with a small tool catalog. The closest published head-to-head, on
six short deterministic workflows and eight models, finds Code Mode cut mean tokens by 37.6% and
mean cost by 40.7% versus native MCP, with regressions on weaker and Gemini-family models
(Mbat et al., 2026); that average saving is larger than ours, but the capability-dependent sign
matches, and their workloads are not multi-file coding tasks metered at a multi-provider gateway.
E-Bench reports tool-call and turn cuts across eleven models on synthetic product tasks (MCP calls
−73.8%-73.8\%, turns −33.6%-33.6\%), not cache-aware cross-provider billed dollars
(Zheng et al., 2026b); a vendor CodeAct agent likewise reports fewer input and output tokens on an
in-house benchmark without a published cache-aware bill reconciliation
(Strands Agents team, 2026). Large-scale tool-use work studies retrieval over many APIs
(Qin et al., 2024), and a Seal-Tools baseline shows retrieval accuracy falling as the tool set
grows (Lumer et al., 2025); interface design affects success
(Yang et al., 2024; SWE-agent team, 2025). Concurrent work reprices three harnesses under
two vendors’ price lists (Liu and Han, 2026).

What is new here is not that cost can be measured at a gateway or that caching matters, both of
which are established, but a quantification of how standard measurement choices change a cost
conclusion, on one cross-provider study with a living, amended protocol.

### 3 The study

#### 3.1 Harnesses and arms

An arm is a harness in a fixed configuration; ten arms ran on every model. Six are conditions
of DeepSeek Harness (DSH, version 0.1.7-rc.2), DeepSeek’s open-source coding harness. In its
native mode the model sees 24 tool schemas and calls one tool per request. In its PTC
(programmatic tool calling) mode the tools are presented as a generated TypeScript SDK behind a single
run_code tool, and the model writes a program that calls them. The archived requests
confirm 24 and 1 schemas. The six DSH arms cross native/PTC with a context policy (shipped, or
optimized with a tool-result pruner) and a terseness instruction. The central contrast is
dsh:ptc against dsh:native. The other four arms are OpenCode 1.18.30, Cline 3.0.65,
OpenHands 1.16.0 and Goose 1.52.0, run with their own defaults. No harness was patched. We did not
develop DSH and are not affiliated with DeepSeek, but we wrote the DSH study conditions and use DSH
daily, an asymmetry against the external harnesses that we cannot remove.

#### 3.2 Models, providers and cache regimes

Six models from five providers (Table 1) each form one matrix of
10 arms ×× tasks ×× 2 seeds. Four providers contribute one model each, so model and provider
are confounded except within Anthropic. The cache regime differs by provider: DeepSeek and Z.ai cache
automatically; Qwen, served through Alibaba Cloud’s Anthropic-compatible endpoint, receives a
gateway-injected breakpoint on the last tool; on gpt-6-luna the requests travel the OpenAI Responses
path, where configured breakpoints are inert; and on Anthropic the gateway injects static breakpoints
plus the top-level cache field (§5.2). Reasoning effort was forced to high for DeepSeek and
GLM and left unset for the others.

Table 1: Models, price cards (USD per million tokens) and cache regimes.

| model |
| provider |
| miss |
| hit |
| output |
| out:in |
| discount |
| cache regime |
| DeepSeek V4.1 Flash |
| DeepSeek |
| 0.15 |
| 0.003 |
| 0.60 |
| 4.00 |
| 50×× |
| automatic |
| GLM-5.3-Flash |
| Z.ai |
| 0.15 |
| 0.03 |
| 0.50 |
| 3.33 |
| 5×× |
| automatic |
| Qwen3.8-Flash |
| Alibaba Cloud |
| 0.15 |
| 0.016 |
| 0.47 |
| 3.13 |
| 9.4×× |
| breakpoint on last tool |
| gpt-6-luna |
| OpenAI |
| 0.10 |
| 0.01 |
| 0.50 |
| 5.00 |
| 10×× |
| automatic |
| Claude Haiku 4.5 |
| Anthropic |
| 1.00 |
| 0.10 |
| 5.00 |
| 5.00 |
| 10×× |
| static + top-level |
| Claude Sonnet 5.5 |
| Anthropic |
| 2.00 |
| 0.20 |
| 10.00 |
| 5.00 |
| 10×× |
| static + top-level |

#### 3.3 Task suites and population

Batch 1 has 31 tasks in five strata (single-step, multi-file, repo-wide, long-horizon,
fetch-heavy) plus a smoke task. Each task is a repository with a prompt and a test suite that fails
on the untouched fixture and is deterministic. A run is solved if the harness exits 0 and the
suite passes. The suite runs in the agent’s workdir, so an agent can weaken the tests it is graded by
(§7.1). Tasks-b has 40 tasks, ten in each of four strata. It was written after the
batch-1 results were known, as a replication suite, and is graded by a hidden suite that the agent
cannot read or edit.

Batch 1 has 3,720 planned cells (6 models ×× 31 tasks ×× 10 arms ×× 2 seeds).
The Qwen log contains 621 records because one cell (multi-file-feature-flags, dsh:native, seed 2)
was written twice (an infrastructure failure plus its retry); that failed record is one of two
pre-registered exclusions. The other exclusion drops one luna cell. After both exclusions there are
3,719 analysed cells (Qwen 620, luna 619, the other four models 620). Tasks-b has 4,800 planned cells.
Luna lost one cell, and Haiku lost 447 when the Anthropic account reached its monthly limit mid-matrix,
so Haiku’s tasks-b row uses the 353 analysed cells from the 18 tasks that ran first (7 of the 360 cells
those tasks would have produced are missing).

#### 3.4 Measurement

Each harness talks to the provider through an HTTP gateway and holds only a synthetic credential that
encodes the run identifier, so every request’s usage joins to its run by construction. The gateway
substitutes the real key, enforces the model, logs every rewrite it applies, and records the
provider’s usage block. Per run,

| cost_billed=fresh⋅pmiss+created⋅pwrite+hit⋅phit+output⋅pout,cost\_billed=fresh p_{miss}+created p_{write}+hit p_{hit}+output p_{out}, |
re-derived from the archived token counts. cost_cold prices every input token at the miss
rate. Runs execute in a fresh fixture copy, four at a time, with a 20-minute timeout.

#### Validation against the bill.

On one 62-run Anthropic development pilot we read the account’s credit
balance before and after and computed the pilot’s cost from its own gateway log: $35.5718 computed
against a $35.58 credit delta, a ratio of 1.00023 (0.023% relative). The pilot’s raw logs are not in
the checksummed artifact (Appendix F). For the main Anthropic matrices the same ledger
bounds the cost from outside (§5.3). The re-run’s Haiku matrix, on DSH only, agreed with
the balance to the cent (Appendix D).

#### Design and analysis.

Within each (task, seed) block the ten arms run in an order fixed by
a seeded shuffle (§6.1). Hypotheses were filed before the six-model matrices ran
(Appendix A), and a replication criterion for tasks-b was filed before any tasks-b data
existed. The unit is the run, and tasks block. Contrasts are paired by task, with a percentile
bootstrap over tasks (B=200,000B=200{,}000) on the absolute difference, expressed as a percentage of the
native mean. A contrast is positive or negative if its 95% interval excludes zero, and
null otherwise. Tests use sign-flip permutation (cost) or exact McNemar (solve rate), with Holm
correction across the filed family.

### 4 A first reading

Table 2 is the result a standard analysis would report: the paired, raw, per-task cost of
PTC against native on batch 1. Read at face value, it says that code mode is significantly dearer on
two models (Qwen +30.7%, Haiku +53.8%), significantly cheaper on one (GLM −20.8%), and neutral
on three. It also suggests a story: the three cases where code mode costs most or least differ in the
provider’s output:input price ratio. The rest of this paper shows how each of six measurement choices
bears on that reading.

Table 2: The first reading: PTC against native on batch 1, raw paired per-task cost, percent
of the native mean, with 95% task-clustered bootstrap intervals.

| model |
| out:in ratio |
| PTC vs native |
| 95% CI |
| GLM-5.3-Flash |
| 3.33 |
| −20.75% |
| [−44.30, −2.79] |
| DeepSeek V4.1 Flash |
| 4.00 |
| +0.13% |
| [−8.90, +9.76] |
| gpt-6-luna |
| 5.00 |
| +1.20% |
| [−8.42, +11.29] |
| Claude Sonnet 5.5 |
| 5.00 |
| +9.51% |
| [−0.08, +18.01] |
| Qwen3.8-Flash |
| 3.13 |
| +30.67% |
| [+10.02, +53.79] |
| Claude Haiku 4.5 |
| 5.00 |
| +53.84% |
| [+31.25, +76.73] |

### 5 Pitfalls in cost accounting

#### 5.1 Pitfall 1: token volume is not cost

Pitfall 1. A token count priced at list rates, without the provider’s cache
accounting, can give the wrong sign for a cost difference.

Providers discount cached input by factors from 5 to 50 (Table 1), and agent loops
re-send most of their input. Table 3 compares the billed effect of PTC with its
cold-cache counterpart, which prices every input token at the miss rate, as a token-count analysis
without caching would. For three of six models (DeepSeek, gpt-6-luna, Sonnet) the point estimates have opposite
signs. A token-volume analysis would report code mode as 10–21% cheaper on these models; their billed
estimates are null (intervals include zero). After Holm correction of the billed family, only Haiku
survives on batch 1. On Haiku both readings agree on the sign but differ by a factor
of nearly three (+18.7% against +53.8%).

Table 3: PTC against native on batch 1, billed (with the provider’s cache accounting) and
cold (every input token at the miss rate). Point estimates, percent of native mean.

| model |
| billed |
| cold |
| same sign? |
| Qwen3.8-Flash |
| +30.67% |
| +20.98% |
| yes |
| GLM-5.3-Flash |
| −20.75% |
| −20.55% |
| yes |
| gpt-6-luna |
| +1.20% |
| −21.17% |
| no |
| DeepSeek V4.1 Flash |
| +0.13% |
| −9.76% |
| no |
| Claude Haiku 4.5 |
| +53.84% |
| +18.67% |
| yes |
| Claude Sonnet 5.5 |
| +9.51% |
| −15.11% |
| no |
The reason is that code mode saves input volume, and on providers with deep cache discounts input
volume is cheap, so the saving is small in dollars while any extra output is paid in full. Token
volume and billed cost answer different questions, and both should be reported.

#### 5.2 Pitfall 2: cache configuration is part of the treatment

Pitfall 2. Where a provider requires the client to declare cache boundaries, the
declaration decides what gets cached, and it can favour one arm over another.

Anthropic caches only prefixes the client marks, above a minimum length. Our gateway first marked the
end of the tool list. PTC presents one tool, so its marked prefix fell under Haiku’s 4,096-token
minimum and was never cached, while native’s 24-tool prefix was. Table 4 shows a
pilot A/B on the same 31 tasks and two arms that changed only the cache declaration. With static
breakpoints PTC’s hit rate was 0.0% against native’s 27.6%, and PTC cost 92% more. With the
top-level cache field both arms cached 99.9%, PTC cost 80% more, and the 62 runs became 3.4 times
cheaper. Under static breakpoints PTC cost $23.00 against native’s $11.96. Moving the breakpoint
cut the 62-run total from $34.96 to $10.42 (3.4××) and left PTC +79.5% dearer; PTC alone fell
from $23.00 to $6.69.

Table 4: Pilot A/B on Claude Haiku 4.5 (31 tasks, dsh:native and dsh:ptc,
one seed), changing only the cache declaration. From the development pilots; not part of the
checksummed artifact.

| static breakpoints |
| + top-level cache field |
| PTC cache hit rate |
| 0.0% |
| 99.9% |
| native cache hit rate |
| 27.6% |
| 99.9% |
| PTC cost per run |
| $0.74186 |
| $0.21593 |
| native cost per run |
| $0.38580 |
| $0.12026 |
| PTC against native |
| +92.3% |
| +79.5% |
| 62-run total |
| $34.96 |
| $10.42 |
The main matrices use the second condition. The same issue appears elsewhere in the design. On Qwen
the gateway’s breakpoint sits on the last tool, the very block PTC redefines, so cache loss under PTC
there (retention 0.674 against 0.743) cannot be separated from breakpoint placement
(§9). On luna the configured breakpoints are inert because the Responses API path
ignores them. And the injected condition cannot be used with a client that declares its own
breakpoints. In a later pilot with OpenCode on Anthropic’s native API, the combined declarations
exceeded Anthropic’s limit of four and every request was refused. What looks like one treatment
across providers is in fact four cache regimes, and each regime belongs to the experimental condition
and should be reported with it.

#### 5.3 Pitfall 3: accounting can be missing, and meters fail silently

Pitfall 3. A usage record without a cache split cannot be priced, and a cost tool
that silently fills the gap with a default reports a number that is not a measurement.

The four external harnesses reach Anthropic through its OpenAI-compatible endpoint, which does not
report a cache split. In the two batch-1 Anthropic matrices, 6,669 requests carrying 128.1M input
tokens have no recorded cache state: a third of Haiku’s input and half of Sonnet’s. Two of the study’s
own tools filled the gap in opposite directions. One priced the tokens at zero. The shipped cost panel
priced them at the miss rate and reported $266.87 for the pair, more than the $144.33 the
account was actually charged for both matrices plus a pilot ($143.35 for Haiku alone). Only the outside
ledger exposed this. Reconciled against it, the pair cost between $114.80 and $144.33, and the
ledger implies that only about 19% of the unrecorded input was read from cache, against 93% for the
DSH arms. Table 5 reports per-model brackets. We quote no standalone external-harness cost on
Anthropic. The rankings and Figure 3 still include those arms, priced at the miss-rate
default for unsplit input, and should be read with that caveat. A ten-cell pilot that ran OpenCode on Anthropic’s native API, where the split is reported,
measured a prefix retention of 0.873 [0.818, 0.930], below the DSH arms’ 0.994–1.000.

Table 5: Cost per run and solve rate on batch 1 (all ten arms). For the four cheaper providers
the USD totals and per-run figures are gateway-log totals, a slight upper bound because they include
preflight requests, and are not recomputed from analysed-cell sums. Solve counts use analysed cells
(luna 619, Qwen 620, the others 620). For
Anthropic it is a bracket: each model’s lower bound, and as upper bound the ledger minus the other
model’s lower bound.

| model |
| total (USD) |
| per run (USD) |
| solved |
| gpt-6-luna |
| 3.89 |
| 0.0063 |
| 589/619 (95.2%) |
| GLM-5.3-Flash |
| 4.88 |
| 0.0079 |
| 617/620 (99.5%) |
| DeepSeek V4.1 Flash |
| 4.95 |
| 0.0080 |
| 619/620 (99.8%) |
| Qwen3.8-Flash |
| 12.44 |
| 0.0201 |
| 605/620 (97.6%) |
| Claude Sonnet 5.5 |
| 50.03–79.56 |
| 0.0807–0.1283 |
| 618/620 (99.7%) |
| Claude Haiku 4.5 |
| 64.77–94.30 |
| 0.1045–0.1521 |
| 519/620 (83.7%) |
The study’s development record contains three more silent failures of the same kind, all caught
before the main matrices and fixed with tests. These come from the development record rather than
the artifact. First, the gateway wrote Anthropic model names with hyphens where the price table used
dots. The lookup fell back to the DeepSeek price card, and the pipeline reported $5.1523 for a pilot
that cost $35.5718, a 6.90-fold undercount; at that factor the pipeline’s 90% abort ($32.40) would
have allowed about $220 of real spend.
Second, the DeepSeek price card, copied from a third-party blog, was wrong in every cell. Correcting
it moved DeepSeek’s output:input ratio from 2.00 to 4.00 and its cache discount from 5×× to
50××, which reversed the direction of the study’s primary hypothesis on the data then available.
Third, a regular expression that split run identifiers misattributed the usage of 632 records in one
session, which then measured zero cost and looked plausible. The common feature is that each default
produced a number, not an error.

### 6 Pitfall in experimental design

#### 6.1 Pitfall 4: execution order carries cost

Pitfall 4. When configurations run in a fixed order, the order can carry a cost effect
as large as the treatment, and a shared order turns it into bias.

Within each (task, seed) block the ten arms ran in an order set by a seeded shuffle. The seed depended
on task and seed only, so every matrix, including the replication suite, used the same
permutation. The assignment is balanced across blocks, but it is not randomised independently per
matrix, and it is not balanced for any one contrast: dsh:ptc occupied the first slot in 2 of
62 blocks. Execution order turned out to matter. Within a single arm, mean cost varied by a factor of
1.75 to 3.82 across the ten slots, and the first slot was cheapest in three of six models. We do
not know why. Provider-side caching shared between arms, rate limiting and drift over the collection
window are all candidates. A warming account alone does not predict a cheap first slot.

To estimate the contrast net of slot, we model the within-block difference as
d=cptc−cnative=α+f⁡(pptc)−f⁡(pnative)d=c_{ptc}-c_{native}=+f(p_{ptc})-f(p_{native}), with ff a
step function over slots, on the log and the additive scale (task-clustered bootstrap,
B=20,000B=20{,}000). Table 6 sets the result beside the first reading. Two
classifications move. GLM’s significant −20.8% becomes null on both scales, so after adjustment no
model is significantly cheaper under code mode. Sonnet becomes positive on the log scale and stays
null on the additive one. Haiku and Qwen are essentially unchanged. The adjustment is itself an
assumption. It requires one slot effect for both arms, and because every matrix shares the
permutation it cannot separate a model-specific slot effect from a model effect. An arm-specific
version is estimable but useless here, with standard errors of 0.145–0.710 log units.

Table 6: PTC against native on batch 1, raw (the first reading) and adjusted for execution
order on the log and the additive scale, percent of native mean with 95% intervals.

| raw |
| adjusted, log |
| adjusted, additive |
| model |
| est. |
| 95% CI |
| est. |
| 95% CI |
| est. |
| 95% CI |
| GLM-5.3-Flash |
| −20.75 |
| [−44.30, −2.79] |
| −8.92 |
| [−19.97, +1.80] |
| −17.27 |
| [−42.55, +0.41] |
| DeepSeek V4.1 Flash |
| +0.13 |
| [−8.90, +9.76] |
| −0.78 |
| [−10.02, +9.63] |
| +0.34 |
| [−11.37, +11.59] |
| gpt-6-luna |
| +1.20 |
| [−8.42, +11.29] |
| +6.65 |
| [−6.47, +23.03] |
| +2.35 |
| [−9.90, +15.98] |
| Claude Sonnet 5.5 |
| +9.51 |
| [−0.08, +18.01] |
| +17.02 |
| [+5.05, +28.41] |
| +6.85 |
| [−5.07, +16.82] |
| Qwen3.8-Flash |
| +30.67 |
| [+10.02, +53.79] |
| +35.35 |
| [+15.61, +58.32] |
| +32.39 |
| [+12.94, +54.79] |
| Claude Haiku 4.5 |
| +53.84 |
| [+31.25, +76.73] |
| +66.13 |
| [+39.06, +99.13] |
| +51.79 |
| [+28.44, +75.63] |
The remedy is cheap if applied before collection: randomise the order independently for every matrix
and configuration, record the slot so it can be modelled, and for a two-arm contrast counterbalance
which arm leads. Applied afterwards it costs a second collection.

#### A counterbalanced re-run.

To test whether the shared order had biased the contrast, rather
than only adjusting for it, we re-collected the central pair (dsh:native against
dsh:ptc) on the four cheaper models on both suites and on Claude Haiku 4.5 on batch 1, 1,260
cells in all. In every matrix each arm led in exactly half of the (task, seed) blocks, under an
assignment shuffled per matrix. The plan, its five questions and the decision rule below were filed
before any re-run record existed. Its design and analysis were not amended; three tooling defects
found during collection were fixed and recorded (Appendix D). The prediction was
that, if the shared order had biased the raw contrasts, the re-run would lie closer to the
order-adjusted estimate than to the raw one in at least 5 of the 8 pre-registered (model, suite) rows
(at most 3 would refute it). It does in exactly 5 (Table 7), so the prediction holds,
narrowly. In two of the five rows the margin is under 1.3 points, while in the row the plan singled out
it is decisive: GLM’s significant batch-1 saving of −20.8%, null after adjustment, did
not return. The re-run puts GLM’s batch-1 contrast at +15.4% [+1.0, +32.9]. Of the nine
classifications, seven agree with the original raw reading and seven with the adjusted one. The order
effect itself, measured as the contrast in PTC-first blocks minus the contrast in native-first blocks,
has an interval that includes zero for eight of the nine rows. For Haiku it is −49.0% of native
cost [−97.1, −3.2], which counterbalancing cancels from the contrast.

Table 7: The counterbalanced re-run of PTC against native, percent of native mean with 95%
intervals: the filed raw and order-adjusted (log) estimates, the re-run’s raw estimate, the row’s
verdict in the pre-registered test (which estimate the re-run lies closer to; Haiku was not one of the
8 rows), and the order effect (PTC-first minus native-first blocks).

| suite |
| model |
| filed raw |
| filed adj. |
| re-run [95% CI] |
| closer to |
| order effect [95% CI] |
| batch 1 |
| DeepSeek V4.1 Flash |
| +0.1 |
| −0.8 |
| +0.9 [−10.0, +12.7] |
| raw |
| +6.2 [−9.2, +22.2] |
| GLM-5.3-Flash |
| −20.8 |
| −8.9 |
| +15.4 [+1.0, +32.9] |
| adjusted |
| −10.8 [−49.4, +22.4] |
| Qwen3.8-Flash |
| +30.7 |
| +35.3 |
| +33.1 [+23.3, +42.5] |
| adjusted |
| −4.8 [−32.7, +20.4] |
| gpt-6-luna |
| +1.2 |
| +6.7 |
| −2.1 [−13.5, +8.6] |
| raw |
| −2.5 [−25.7, +19.9] |
| Claude Haiku 4.5 |
| +53.8 |
| +66.1 |
| +78.4 [+56.9, +102.3] |
| (adjusted) |
| −49.0 [−97.1, −3.2] |
| tasks-b |
| DeepSeek V4.1 Flash |
| −21.8 |
| −17.0 |
| −16.8 [−29.8, −6.3] |
| adjusted |
| −15.8 [−38.8, +2.9] |
| GLM-5.3-Flash |
| −10.1 |
| −6.2 |
| −3.8 [−16.4, +9.3] |
| adjusted |
| +1.0 [−16.1, +18.4] |
| Qwen3.8-Flash |
| +5.7 |
| +7.0 |
| +12.9 [+0.6, +28.2] |
| adjusted |
| +18.0 [−9.6, +53.0] |
| gpt-6-luna |
| −16.6 |
| −16.2 |
| −19.0 [−29.0, −9.4] |
| raw |
| −0.4 [−20.0, +19.0] |
Two classifications change. GLM on batch 1 moves from negative to positive, and Qwen on tasks-b from
null to positive. Both new intervals clear zero by about one point and both point estimates lie near
the noise floor of Pitfall 6, so we read them as not negative and not null respectively,
not as new effects. Native-arm cost per cell itself drifted by −8.1% to +8.0% between the
collections. GLM’s reversal from −20.8% to +15.4% is at least as consistent with that drift as
with a shared slot effect. All other analyses in this paper use the original data with the shared order.

### 7 Pitfall in the outcome measure

#### 7.1 Pitfall 5: cost without quality misleads

Pitfall 5. A cost difference between two configurations is a cost difference at equal
quality only if they solve the same tasks, and this has to be tested, not assumed.

The pre-registered solve-rate tests covered the terseness contrasts, not code mode against native, so
the central cost contrast carried no quality check. Table 8 adds it. On five models
the two modes solve nearly the same cells. On Claude Haiku 4.5 they do not. Native solved 60 of 62
cells and PTC 46, with 16 cells solved by native only and 2 by PTC only (exact McNemar p=0.0013p=0.0013).
The first reading’s +53.8% per task becomes +100.7% per solved task. On the 44 cells both modes
solved, PTC still costs +67.8% [+36.7, +99.7]. So the cost penalty is not an artefact of failed
runs, and the per-task figure hides a reliability loss altogether. On tasks-b the direction is the same (Haiku +6.2% per task, +62.4% per solved;
Appendix C), but the per-task interval [−7.35, +19.67] and the both-solved
interval (+8.52% [−11.27, +27.22]) both include zero. The
counterbalanced re-run of Pitfall 4 reproduces it on batch 1 and sharpens it. Native solved 62 of 62
and PTC 48, with 14 cells solved by native only and none by PTC only (p=0.00012p=0.00012). PTC costs
+78.4% per task, +130.5% per solved task, and +107.1% [+72.7, +146.2] on the 48 cells both modes
solved. Of the re-run’s other eight rows, one shows a solve gap: GLM on tasks-b, 78 against 71
(p=0.039p=0.039), which a Holm correction over the nine rows would not keep.

Table 8: Quality check on the central contrast: cells solved by native/PTC (of 62 per arm on
batch 1 and 80 on tasks-b; 36 for Haiku on tasks-b), discordant (task, seed) pairs (native only : PTC
only) with the exact McNemar test, and the raw contrast on cells both modes solved (95%
task-clustered bootstrap, B=200,000B=200{,}000).

| suite |
| model |
| solved |
| discordant |
| McNemar pp |
| cells |
| both-solved contrast |
| batch 1 |
| DeepSeek V4.1 Flash |
| 62/62 |
| 0 : 0 |
| 1.00 |
| 62 |
| +0.13% [−8.90, +9.76] |
| GLM-5.3-Flash |
| 61/62 |
| 0 : 1 |
| 1.00 |
| 61 |
| −16.03% [−30.47, −2.20] |
| Qwen3.8-Flash |
| 62/61 |
| 1 : 0 |
| 1.00 |
| 61 |
| +32.32% [+12.55, +54.99] |
| gpt-6-luna |
| 60/61 |
| 1 : 2 |
| 1.00 |
| 59 |
| −3.68% [−13.32, +5.54] |
| Claude Sonnet 5.5 |
| 62/62 |
| 0 : 0 |
| 1.00 |
| 62 |
| +9.51% [−0.08, +18.01] |
| Claude Haiku 4.5 |
| 60/46 |
| 16 : 2 |
| 0.0013 |
| 44 |
| +67.77% [+36.67, +99.66] |
| tasks-b |
| DeepSeek V4.1 Flash |
| 74/77 |
| 0 : 3 |
| 0.25 |
| 74 |
| −22.64% [−39.77, −9.19] |
| GLM-5.3-Flash |
| 72/74 |
| 5 : 7 |
| 0.77 |
| 67 |
| −13.87% [−32.60, +0.82] |
| Qwen3.8-Flash |
| 75/78 |
| 1 : 4 |
| 0.38 |
| 74 |
| +7.41% [−1.36, +16.29] |
| gpt-6-luna |
| 74/77 |
| 1 : 4 |
| 0.38 |
| 73 |
| −18.01% [−25.14, −10.61] |
| Claude Sonnet 5.5 |
| 78/77 |
| 1 : 0 |
| 1.00 |
| 77 |
| −0.54% [−8.20, +6.18] |
| Claude Haiku 4.5 |
| 26/17 |
| 10 : 1 |
| 0.012 |
| 16 |
| +8.52% [−11.27, +27.22] |

#### Graded on edited tests.

Quality itself can be mismeasured. Batch 1 grades in the agent’s
workdir, and agents edit the tests they are graded by. On batch 1, gpt-6-luna did so in 81 of 619 analysed runs
(13.1%), Haiku in 5, GLM in 2, Qwen in 1 and Sonnet in none. DeepSeek’s records lack the field, so
its rate is unmeasured rather than zero. Removing luna’s edited runs moves its solve rate from 95.2%
to 94.8% (510/538), and the worst case, in which every edited solve is treated as a fail, is 82.4% (510/619). On
tasks-b, where grading uses a hidden suite and editing the visible tests cannot help, luna still
edited them in 56.9% of runs. Grading against a suite the agent cannot touch removes this problem
by construction.

### 8 Pitfall in inference

#### 8.1 Pitfall 6: one suite, one sample, one resolution

Pitfall 6. A cost difference from one suite of about thirty tasks, without a measured
noise floor or a replication, can be a property of that suite and that run.

#### The noise floor.

We pre-declared an A/A design: one arm (dsh:native on DeepSeek)
collected twice over all 31 tasks and both seeds, with byte-identical requests (verified for all 62
pairs). The two collections differ by −5.75% of per-cell cost, 95% CI [−15.6%, +3.4%]: an
interval half-width of 9.5% (sd of per-task differences 26.8%). That half-width is the resolution of
a two-arm cost contrast at this sample size. We suspected that part of the −5.75% was
carry-over rather than noise: the passes ran back to back on a provider that caches automatically,
and the second drew more input from cache (95.7% against 93.3%, with 34% fewer uncached tokens).

The re-run of Pitfall 4 included the interleaved A/A that separates the two: the same arm and an
identical copy, run block by block inside one matrix, with which copy leads counterbalanced, again
byte-identical in all 62 pairs. We predicted, in the filed plan, that the copies would differ by less
than ±2% and that their cache-hit shares would differ by less than one point. The second part
holds (95.5% against 95.2%), and carry-over, now measured directly as the second copy minus the
first, is +1.7% [−7.9, +13.7]. The first part fails. The copies differ by −5.3%
[−17.7, +5.6], an interval half-width of 11.6%. The earlier floor was not inflated by
carry-over; it was, if anything, narrow. The variation is run to run, and the cache accounting does
not explain it. Scaling the interval by 1/n1/{n}, resolving ±5% would take about 170 paired tasks
and ±3% about 470. Three of the six adjusted batch-1 effects lie inside either band
(Figure 1).

Figure 1: The batch-1 effects adjusted on the log scale (percent of native mean, 95% intervals;
n=31n=31 tasks per model) against the back-to-back A/A
half-width of 9.5% (shaded) and the interleaved A/A half-width of 11.6% (dashed); grey diamonds are
the raw estimates. Negative values mean PTC is cheaper than native. GLM’s adjusted −8.9% lies inside both, and Sonnet’s raw +9.5% on the edge of
the first and inside the second (ringed). Both floors are measured on DeepSeek only.

#### Resolution of the interval itself.

The study’s first analyses used B=5,000B=5{,}000
bootstrap resamples. At that resolution Sonnet’s lower bound sat at +0.28%, a significant result, but
it fell below zero in 25 of 40 reseeds. At B=200,000B=200{,}000 it is −0.08%. A classification that
depends on the random seed of the bootstrap is not a finding.

#### The replication.

After seeing the batch-1 results we filed a replication criterion on a
second suite before any of its data existed. R1: each of four providers keeps its batch-1 raw
classification (Qwen positive, GLM negative, luna null, DeepSeek null). R2: at least one
provider is positive and one negative. Replication requires R1 for all four plus R2. Neither holds
(Table 9). R1 is 0 of 4 and stays 0 of 4 across 20 bootstrap seeds. R2 fails because no
provider is positive. Luna and DeepSeek moved from null to significantly negative, Qwen lost its
positive result, and GLM’s interval crossed zero by 0.14 points. The quality check leaves every
tasks-b classification unchanged. On the log-adjusted scale the six-model spread fell from 75.1
points to 28.8; among the four pre-registered providers plotted in Figure 2 it is 24.0. Adjusting both suites for execution order does not
repair the failure: R1 becomes 1 of 4 and R2 still fails. No single divergence survives every analysis
convention, since on the additive scale all four pairs of intervals overlap. The pattern, however,
does not reproduce under any of them. Nor is the suite dependence an artefact of the shared order: in
the counterbalanced re-run (Table 7), as in the original, DeepSeek and luna are null on
batch 1 and significantly negative on tasks-b.

Table 9: Pre-registered replication criterion R1: filed batch-1 classification against the
tasks-b classification (raw contrast, 95% interval).

| provider |
| batch 1 (filed) |
| tasks-b |
| tasks-b 95% CI |
| R1 |
| Qwen3.8-Flash |
| positive |
| null |
| [−3.93, +15.01] |
| differs |
| GLM-5.3-Flash |
| negative |
| null |
| [−21.12, +0.14] |
| differs |
| gpt-6-luna |
| null |
| negative |
| [−24.35, −8.55] |
| differs |
| DeepSeek V4.1 Flash |
| null |
| negative |
| [−37.46, −9.38] |
| differs |
Figure 2: The replication: tasks-b against batch 1 for the four pre-registered providers, both adjusted
for execution order on the log scale, with 95% intervals (batch 1: n=31n=31 tasks; tasks-b: n=40n=40).
Negative values mean PTC is cheaper than native. On tasks-b the four providers span 24.0 points
(Qwen +6.96+6.96 to DeepSeek −17.04-17.04).

Both Anthropic models, collected on tasks-b as an extension, also move from positive to null (Haiku
+6.2% over 18 tasks, Sonnet −0.5% over 40). Three of the six pitfalls feed into this failure:
the first reading’s significant GLM result was partly an execution-order effect (Pitfall 4), Haiku’s
penalty is entangled with its failures (Pitfall 5), and most effects sit near the noise floor.
Without the second suite, the first reading would have stood.

### 9 What survives: code mode after the corrections

With the six pitfalls addressed as far as the data allow, the following can be said about code mode.

#### The cost effect depends on the model and the suite.

After adjusting for execution order,
code mode’s effect on batch 1 ranges from −8.9% to +66.1% (Appendix Figure 4), and the
pattern did not replicate. The counterbalanced re-run agrees: on batch 1 no model is significantly
cheaper under code mode, while on tasks-b DeepSeek (−16.8%) and luna (−19.0%) are, as in the
original collection. Those two savings are the only ones the study reproduces, and only on one suite.
The one robust case is Claude Haiku 4.5 on batch 1, on which code mode is dearer per solved task
and less reliable, in both collections (+78.4% per task and 48 against 62 solved in
the re-run). On tasks-b the per-solved direction is the same (+62.4%) but the per-task and both-solved
intervals include zero.

#### The price ratio does not explain it.

The study was motivated by the idea that code mode
shifts cost toward output, so its penalty should grow with the output:input price ratio. The
pre-registered primary test (H1) is inconclusive: the slope of the penalty on output share is
b1=+0.00467b_{1}=+0.00467 [−0.00566, +0.01579], and on tasks-b it is negative. The pre-registered secondary,
a gap of more than 5 points between the mean penalty at ratio 5.00 and at 3.33, is nominally met
(42.3 points). But ratio 3.33 is one model, and the three models sharing ratio 5.00 differ among
themselves by 59.5 of the 75.1-point adjusted spread (79.2%; Appendix Figure 4). The ratio is read off the provider
cells, not manipulated, and is confounded with model and cache regime. These data neither establish
nor exclude a ratio effect.

#### Code mode reduces requests, but that is not a cost saving.

Native mode made more model
requests per run than PTC on both suites, +2.228 [+1.228, +3.360] on batch 1 and +8.378 [+7.244,
+9.606] on tasks-b, as pre-registered (H3). The batch-1 effect rests largely on gpt-6-luna (20.4
against 12.1 requests per run). Without it the interval includes zero, and Qwen and Haiku show no
difference. Because native and PTC differ in whether calls can be batched as well as in tool count, we
read H3 as “PTC reduces request count”, not as an effect of schema count. Request savings did not
predict cost savings: the two models with the largest savings on batch 1 have null cost effects.

#### Caching explains at most one model.

Prefix retention, the share of a cached prefix the
provider still serves from cache, falls under PTC only on Qwen (−0.065 [−0.078, −0.052]),
and there it is confounded with breakpoint placement (Pitfall 2). On Haiku the retention loss is
−0.005, far too small to explain its penalty. Elsewhere retention is flat at 0.99–1.00.

#### Harness rankings are only weakly shared across models.

Over the eight non-terse arms, the
median Spearman correlation between two models’ cost rankings is 0.238 on batch 1. That is more than
independent random rankings would give (p=0.047p=0.047), but on tasks-b the median is 0.024. Within a
model, 74% of adjacent pairs in the cost ranking are statistically indistinguishable on batch 1 and
61% on tasks-b (54 pairs across all six models, including Anthropic external arms priced at the
miss-rate default of Pitfall 3, §5.3). Pairs of DSH arms tie in 18 of 24 on both suites, pairs of two external harnesses in
half (Figure 3). Adjusting for execution order changes these figures by at most two
points. A ranking measured with one model is a weak guide to another, and most steps between harnesses
are not resolved at this sample size.

Figure 3: Adjacent arm pairs in each model’s cost ranking that are statistically indistinguishable, raw
and adjusted for execution order (ties out of 54 adjacent pairs). The 54 pairs include Anthropic
external arms priced at the miss-rate default used when the cache split is missing.

### 10 A checklist for measuring agent cost

Table 10 collects one practice per pitfall. None is expensive if planned before
collection. Several are expensive to repair afterwards, which is the situation this study was in.

Table 10: Practices for measuring the cost of agents, one per pitfall.

| pitfall |
| practice |
| 1 |
| Token volume is not cost |
| Price from the provider’s own usage block, including the cache split; report billed and cold-cache cost side by side. |
| 2 |
| Cache configuration is part of the treatment |
| Report each condition’s cache regime (automatic, declared, where the breakpoints sit); check that no arm falls under a provider’s minimum cacheable length; never inject declarations into a client that declares its own. |
| 3 |
| Accounting can be missing; meters fail silently |
| Reconcile computed cost against the provider’s ledger; make cost tools fail on unknown models or missing cache splits instead of defaulting; report brackets where accounting is missing. |
| 4 |
| Execution order carries cost |
| Randomise the run order independently per configuration and matrix; counterbalance which arm leads in a paired contrast; record the slot; check for order effects before analysing. |
| 5 |
| Cost without quality misleads |
| Test whether arms solve the same tasks; report cost per solved task and the contrast on commonly solved tasks; grade against suites the agent cannot edit. |
| 6 |
| One suite, one sample, one resolution |
| Run an interleaved A/A to measure the noise floor and size the task set from it; use enough bootstrap resamples to make classifications seed-stable; replicate on a second suite before claiming a direction. |

### 11 Use of AI tools

The authors used large language model (LLM) assistants extensively in this work. They helped
design and set up the experiments and guided their execution; they also helped build the
surrounding infrastructure, including tooling and the measurement harness. The first author wrote
an initial rough draft of the manuscript, which LLM assistants substantially rewrote and expanded
into the present text. The authors directed the project and chose the research questions;
Alexander Feurer contributed substantially to the initial research idea; Max Reischl ran and
oversaw the experiments. Both authors reviewed the final manuscript and take full responsibility
for all content, numbers and citations. LLM assistants are not authors of this paper.

### 12 Limitations

#### One harness carries the code-mode contrast.

Code mode was tested inside DSH only, so the
code-mode findings concern DSH’s implementation, and we wrote its study conditions. The pitfalls do not
depend on this, but the code-mode results would be stronger with a second harness that offers a code
mode.

#### Model, provider and cache regime are confounded.

Each model comes from one provider with
one cache regime and wire protocol. Only within Anthropic can model be separated from provider, and
there the adjusted effect still differs by 49 points.

#### The study carries its own pitfalls.

The shared execution order affects both suites, and the
adjustment for it rests on an assumption the design cannot test. The counterbalanced re-run removes
this for the central contrast on five models, but not for Sonnet, the eight other arms or the
harness rankings, which still rest on the adjustment. The re-run is a later collection, so it also
carries drift (native cost per cell moved by up to 8%). The sample
is below what the measured noise floor calls for, and both floors are measured on one model. Haiku’s tasks-b row covers 353 analysed cells from 18 of 40 tasks that are not a random subset. The
pre-registration was amended 23 times, so its freeze is nominal (Appendix A). Several
figures circulated during the study were later withdrawn (Appendix E). The pilots
behind Pitfall 2 and the incidents in Pitfall 3 come from the development record and are not part of
the checksummed artifact.

#### Lost data.

An earlier, larger panel, including a seventh model, was destroyed on 2026-10-02
together with its logs. Nothing here depends on it.

### 13 Conclusion

A careful study of whether code mode makes coding agents cheaper—protocol pre-registered, with 23
documented amendments (Appendix A)—reached a mixed
answer. No model was significantly cheaper on batch 1; on the second suite DeepSeek and gpt-6-luna were, and a counterbalanced re-run reproduced both savings. The batch-1 pattern did not replicate. Reaching
even that answer required avoiding six pitfalls, and at each of them a standard measurement practice
would have changed the conclusion or mis-sized it. Priced without cache accounting, code mode looks cheaper on 4 of 6
models (Table 3); the point-estimate sign flips on half, and those three billed intervals include zero (only Haiku survives Holm on batch 1). Under one cache declaration it is never cached. Without an outside ledger, the cost tool
reports more than was spent. With a shared run order, a significant saving appears that neither the
adjustment nor a counterbalanced re-run supports (the order effect itself is significant in 1 of 9 re-run rows; GLM’s reversal sits within native-arm drift).
Without a quality check, a doubling of cost per solved task looks like +54%. Without a second suite,
the first suite’s pattern would have stood. Cost is now routinely reported for agents. It should be
measured with the same care as accuracy.
