# 原文存档｜Interrogate, Then Read: Selective Observation Access for LLM Agents

> 来源：arXiv 2612.38798（Mahindra University, Hyderabad, India）　｜　日期：2026-12-23　｜　作者：BHVSP Subrahmanyam, SaiAnkit Shankar, Neeraj Choudhary
> 原文链接：https://arxiv.org/abs/2612.38798
> 说明：本文件为 arXiv LaTeXML HTML 清洗（正文、图注、表格文字与公式均保留，截止到参考文献之前，不含参考文献列表；图注以引用块保留，公式转为 LaTeX，表格转为 Markdown 表格文字），供与中文译文对照。

---

\submissionType
Accepted for publication in Findings of AAMAS 2027

## Interrogate, Then Read: Selective Observation Access for LLM Agents

Conference:
26th International Conference on Autonomous Agents and Multiagent Systems; 3–7 May 2027; Hanoi, Vietnam

###### Abstract.

LLM agents often read an entire tool output to make a single next-action decision, even when most of it is irrelevant. In*Interrogate, Then Read*(ITR), the agent first sees a handle for the observation and asks a small set of typed questions about it. An open-weight System 1 decision model reads the observation and returns answer probabilities. A lightweight controller uses these probabilities, observation length and, in one variant, action uncertainty to estimate whether reading the full text is worth its cost. We train the controller on paired decisions made with and without full observations. On web shopping, clinical records and a science simulator, we compare task completion, input tokens, and end-to-end latency against full reading, fixed confidence thresholds, and short summaries. The study examines when typed interrogation saves context and when errors in the System 1 model make direct reading necessary. Code is available athttps://github.com/dr-pandit-69/interrogate-then-read.

###### Keywords:

LLM agents, selective observation access, value of information, metareasoning, System 1 decision models, context efficiency, action grounding

## 1.Introduction

LLM agents struggle with long contexts. They read every tool output in full before choosing their next action(Yao et al., 2023), and many tool outputs are long and machine-formatted: a product page in raw HTML runs to thousands of tokens(Yao et al., 2022), a query to an electronic health record returns up to about 10,000 tokens of codes and metadata(Jiang et al., 2025), and a simulated room lists every object it contains(Wang et al., 2022). The next action usually depends on only a few items in that text, yet the agent pays for all of it, again at every later step that keeps it in the history, and long contexts can make its decisions worse(Liu et al., 2024).

> 图注：Figure 1.Overview of Interrogate, Then Read (ITR).Flow diagram. An observation (a WebShop HTML page, a FHIR JSON response or a ScienceWorld room) goes to a System 1 reader, Decider-2B, which answers typed questions in one pass and produces an affordance card with a handle, affordances copied from the observation, and typed answers with probabilities. A read gate sends either the full text or only the card to the agent LLM, Qwen3.5-9B, which makes one call and issues a command; the full text of a skipped observation stays one call away through read(N). An invalid command goes through a repair ladder (R1 normalise, R2 the reader maps it to the intended command, R3 and R4 lists for one call); valid commands go to the environment, which returns the next observation. A dashed offline box shows that paired decisions, card versus full text, train the gate and that its threshold is chosen on development episodes.

Existing approaches shrink what the agent reads: they mask or summarize past observations(Lindenbauer et al., 2025), compress prompts token by token(Jiang et al., 2023;Pan et al., 2024), learn compression guidelines(Kang et al., 2026), prune web pages with a small model(Deng et al., 2023;Lee et al., 2025), or train the agent to skip redundant observations(Ning et al., 2026)(Section2). Most of them commit to one reduced view, so a detail that a later decision needs can be lost for good.

Yet the value of reading varies from one observation to the next: in our experiments, short previews alone match full reading when the next action depends on a few specific items, such as product options, but fail when the agent must track the state of a simulator. Reading the full text pays off only when it could change what the agent does next(Howard, 1966;Russell and Wefald, 1991).

Addressing these gaps, we introduce*Interrogate, Then Read*(ITR), which lets the agent decide, for each observation, whether to read it (Figure1). Instead of the full text, the agent first sees an*affordance card*: a short handle, exact copies of the items it can act on, such as buttons, product options or record fields, and the answers of a small System 1 decision model, the*reader*, to a few typed questions, returned as probabilities in one forward pass(Almeida, 2026;multimodalart, 2026). A lightweight gate, trained on paired decisions made with and without the full text, uses these answers to choose which observations the agent reads in full. The agent can still read any observation later with one call, and the reader also repairs commands that fail.

On web shopping,ITRraises the success of every agent we test, and for the main agent it does so with about half the input tokens; on clinical records and a science simulator, it saves context without a significant loss of success. Our contributions are:

- •We frame observation access as a value-of-information decision, learn it from paired decisions, and derive when interrogating an observation pays off.
- •We propose ITR, which combines affordance cards, a learned read gate and command repair; it works with any agent and any reader that returns typed probabilities, without training the agent.
- •We show, in a controlled study on three benchmarks with five agents and five readers, that the cards carry most of the gain, that reading remains necessary when the agent must track state, and that a separate small reader is cheaper than letting the agent answer the card questions itself.

## 2.Related Work

Most work on agent context decides in advance what the agent will see. Some methods shorten the history, by masking or summarizing past observations(Lindenbauer et al., 2025)or by keeping a compact learned memory(Zhou et al., 2026). Others shorten each new observation, through learned compression guidelines(Kang et al., 2026), compressors or retention scorers trained to preserve the next action(Chen et al., 2026;Zhang and Sun, 2026), or small models or rules that prune tool outputs and web pages(Kovács, 2026;Wang et al., 2026;Deng et al., 2023;Yang et al., 2025;Lee et al., 2025); some even train the agent to omit redundant observations(Ning et al., 2026). Prompt compression drops tokens that a small model deems uninformative(Li et al., 2023;Jiang et al., 2023); its query-aware variants, closest in spirit to interrogation, keep what matters for a given question(Jiang et al., 2024;Xu et al., 2024). All of these commit to one reduced view, so a detail it drops is lost for good. We instead keep each observation one call away and decide, observation by observation, whether the agent reads it.

Deciding whether to read is an instance of an older question: when is information worth acquiring? It is worth acquiring only if it can change a decision(Howard, 1966), and metareasoning applies the same principle to an agent’s own computation(Russell and Wefald, 1991). For LLMs, adaptive retrieval decides when to fetch more text(Asai et al., 2024;Su et al., 2024), and model cascades decide when to call a larger model(Chen et al., 2024). Reading an observation is a different decision: the text is already at hand, the choice recurs at every step, and its value depends on the agent’s next action, so we learn it from paired decisions made with and without the full text.

To question an observation cheaply, we use a System 1 decision model, which returns probabilities for typed questions in one forward pass(Almeida, 2026); open models of this kind are compared on a public benchmark(multimodalart, 2026). One recent tool already uses such a model to control what an agent sees: winnow replaces low-relevance blocks of a coding agent’s tool results with recallable stubs, using fixed thresholds on the model’s answers(GhalebDweikat, 2026). Decision-Aware Memory Cards instead use LLM judges to compress retrieved context into typed cards ranked by their effect on the next action(Guan et al., 2026). Neither learns when the agent should read, and savings that leave out the reader’s own cost can be overstated several times over(Li, 2026).

ITRbrings these threads together. Like the methods above, it shrinks what the agent reads, and like adaptive retrieval, it acquires text only when it is worth its cost. Unlike them, it keeps every observation within reach, learns the read decision from the agent’s own paired choices, repairs failed commands with the same reader(Huang et al., 2022), and counts both the agent’s and the reader’s costs.

## 3.Problem Formulation

We consider an LLM agent that pursues a goal $g$ over at most $T$ steps. At each step $t$ , the environment returns a text observation $o_{t}$ of $L_{t}$ tokens and, often, a set $\mathcal{A}_{t}$ of admissible commands; a ReAct-style agent then issues a command $a_{t}\sim\pi(\cdot\mid g,h_{t-1},o_{t})$ from the goal, its history and the observation(Yao et al., 2023). We keep the policy $\pi$ fixed and change only what it sees.

Before the agent sees an observation in full, an access policy $\mu$ decides, from the information $\mathcal{I}_{t}$ available at that point, whether the agent reads it in full (read) or sees only a short card $c_{t}$ of $\ell_{t}<L_{t}$ tokens (skip). Whatever the agent sees stays in its history, and a skipped observation can still be read later. We write $a^{R}_{t}$ and $a^{S}_{t}$ for the commands the agent would issue from the same history in the two cases. A good access policy keeps the agent nearly as successful as full reading while making its steps cheaper: with task success $R\in\{0,1\}$ and a step cost $C_{t}$ that counts every agent and reader call, we seek $\min_{\mu}\mathbb{E}_{\mu}[\sum_{t}C_{t}]$ subject to $\mathbb{E}_{\mu}[R]\geq\mathbb{E}_{\mathrm{full}}[R]-\varepsilon$ . In practice, we measure cost in agent input tokens and apply the tolerance $\varepsilon$ on development episodes (Section4), which guides the choice of an operating point but does not guarantee test success.

When does reading help? Intuitively, only when it would change what the agent does. Let $U^{R}_{t}$ and $U^{S}_{t}$ be the agent’s continuation rewards if it reads or skips from the same history, and let $\mathrm{VOR}_{t}=\mathbb{E}[U^{R}_{t}-U^{S}_{t}\mid\mathcal{I}_{t}]$ be the value of reading. If the choice affects the rest of the episode only through the current command, and $\Delta$ bounds how much the continuation can differ between two commands in the same state, then

| (1) |  | VOR t ≤ Δ ⋅ Pr ⁡ [ a t R ≠ a t S ∣ ℐ t ] \mathrm{VOR}_{t}\;\leq\;\Delta\cdot\Pr\!\left[a^{R}_{t}\neq a^{S}_{t}\mid\mathcal{I}_{t}\right] |  |
|---|---|---|---|

(Appendix A, Proposition A.1). If the two commands agree, reading changes nothing; if they differ, it gains at most $\Delta$ . A changed command is necessary for reading to pay but not sufficient, since it need not be a better one, and text kept in the history can still matter later. Eq. (1) therefore motivates our approach rather than guaranteeing it: the gate estimates the probability of a changed command,$p_{t}=\Pr[a^{R}_{t}\neq a^{S}_{t}\mid\phi_{t}]$ , from features $\phi_{t}$ available before reading, and learns it from paired decisions (Section4).

Interrogation itself is not free: the reader processes every carded observation, so it saves compute only if the agent reads rarely enough. Under a simple cost model, in which compute per token is proportional to parameter count, the read decision comes before the agent acts, and ITRand full reading decode the same commands,ITRsaves combined agent and reader compute on observations of $L$ tokens with cards of $\ell$ tokens iff the fraction $r$ of them that the agent reads, forced reads included, satisfies

| (2) |  | r < r ⋆ = 1 − ρ ⁡ ( L + q ) ( 1 + H ) ​ ( L − ℓ ) r\;<\;r^{\star}\;=\;1-\frac{\rho\,(L+q)}{(1+H)\,(L-\ell)} |  |
|---|---|---|---|

(Appendix A, Proposition A.2, which also covers the decide-then-verify variant). Here $\rho=N_{S}/N_{A}$ is the ratio of reader to agent parameters,$q$ counts the reader’s tokens besides the observation, and $H$ is the number of later agent calls that re-process the observation without cache reuse ($H=0$ under perfect prefix caching). For our reader and agent,$\rho\approx 0.21$ (1.88B and 8.95B text-model parameters). With an illustrative $q=100$ and perfect caching, a median WebShop-HTML page ($L\approx 440$ ,$\ell=110$ ) gives $r^{\star}\approx 0.66$ , and a long MedAgentBench record bundle ($L\approx 9{,}900$ ,$\ell=250$ ) gives $r^{\star}\approx 0.78$ ; as observations grow,$r^{\star}$ approaches $1-\rho$ , so interrogation pays most on long observations. Because this model idealizes compute, we report agent input tokens, parameter-weighted token volume and measured latency separately (Table3).

## 4.Interrogate, Then Read

ITRwraps an unmodified agent with three components (Figure1). Two of them implement the access decision of Section3: an*affordance card*, which the agent sees when it skips an observation, and a*read gate*, which decides when it sees the full text instead. The third, a*repair ladder*, recovers commands that the environment rejects. The agent still writes a short thought and one command per call and needs no training; Algorithm1gives one step.

### 4.1.Affordance cards

A card gives the agent what it usually needs to act, without the raw text. It combines what can be copied from the observation with what a small model can judge about it. A short, benchmark-specific extractor copies the*affordances*, the items the agent can act on, exactly as they appear, and adds a*handle*that names the observation (its index, length and type). A System 1 reader $S$ then reads the observation together with the goal and the last command (on MedAgentBench, the task’s context line) and, in one forward pass, answers a few*typed questions*, with a probability for every possible answer(Almeida, 2026). These answers cover what cannot simply be copied, such as whether a product meets the goal or a page shows an error. On a WebShop product page, a card reads (values illustrative):

[obs 5 | L=2914 | item page] size: 6 pack, 12 pack, 24 pack | satisfies all attributes: yes .87 | error: no .99 | buttons: [Back to Search] [Description] [Buy Now] | price < 30: yes .91

The bracket is the handle, the option and button lists are affordances, and items such as error: no .99are typed answers.

To be useful, a card must be much shorter than the observation it replaces: on WebShop-HTML and MedAgentBench it is capped at $\min(B,L_{t}/4)$ tokens ($B=200$ and 250), although its handle is always kept, and on ScienceWorld at 60 tokens. An observation shorter than twice its card gains nothing from one, so the agent simply sees it in full (on ScienceWorld, every observation of up to 58 tokens). Within this budget, what a card holds follows the benchmark (Appendix C). Web-shopping cards list products, prices, option values and buttons, and track which options are still to be chosen; clinical cards list the record’s resources with their key fields, newest first; science-simulator cards need no extractor and hold up to six typed answers about the room.

Skipping an observation never loses it: the observation stays in the history as its card, and the agent can bring back the full text at any time with read(N). Since cards and read observations are never rewritten in the history, prefix caches stay valid and $H\approx 0$ in Eq. (2). Nor is the card tied to one reader: readers plug in through one interface, typed questions in and probabilities out, so they can be swapped without touching the agent; in Self-Reader, the agent even answers the questions itself from its own next-token probabilities(Li and Wagle, 2026).

### 4.2.Read gate

For each card, a logistic regression $g_{\psi}$ estimates $\hat{p}_{t}\approx\Pr[a^{R}_{t}\neq a^{S}_{t}]$ , the probability from Section3that the full text would change the agent’s command. It uses features $\phi_{t}$ available before reading: the reader’s answer probabilities and entropies,$\log L_{t}$ and the page or tool type, the steps since the last read, and whether the last command failed or was repaired. If $\hat{p}_{t}\geq\theta$ , the agent sees $o_{t}$ in full; otherwise it sees $c_{t}$ .

The gate makes this decision before the agent acts (*read-first*), so every step costs one agent call. A*decide-then-verify*variant also uses the confidence of a command proposed from the card; after a read, only the full-text command runs, but both calls count.

Some reads are clearly needed, and for them the gate is bypassed: on the first observation of an episode, after a failed command that was not repaired, and whenever the reader fails or gives an error a probability above 0.5.

The gate learns from the agent’s own choices. At carded states of training or development episodes, never test, we query the agent twice from the same history, once with the card and once with the full text, and label the state $y_{t}=1$ if the two canonicalized commands differ; the episode then continues with the full-text command. Decoding is greedy, so a change reflects the observation rather than sampling. We collected 209, 216 and 44 pairs on WebShop-HTML, ScienceWorld and MedAgentBench (57%, 43% and 25% of them changed; Appendix F) and fit the gate with episode-grouped cross-validation. Offline, the gate ranks changed decisions only weakly: its out-of-fold AUROC is 0.54 on WebShop-HTML and below 0.5 on the other two, which an audit traces to episodes with nearly uniform labels, not to a label error (Appendix F).

Because the offline ranking is weak, we choose the threshold in closed loop. We run read rates of 0%, about 30% and about 60% of carded observations on development episodes and keep the cheapest one whose success stays within tolerance of the better of Fulland Full+R: at most one fewer success per 30 episodes and a mean score at most 3 points lower.Threshgets the same three candidates on its own score, and Randreads at ITR’s realised rate. On MedAgentBench, where we froze the decide-then-verify variant, the rule chose a read rate of 0, so it acts like read-first mode.

### 4.3.Command-repair ladder

Whatever the agent sees, its command can still fail: small agents often issue commands that the environment does not accept, such as a misspelled option or an action whose prerequisite is missing. When a command is not admissible after canonicalization,ITRclimbs a ladder:

R1, normalize::
fix case, whitespace, articles, punctuation, number formats and verb aliases; the command runs if exactly one admissible command matches.

R2, reader repair::
shortlist up to eight admissible commands by word overlap with the failed command and the agent’s thought, always including commands whose arguments are a subset of the failed command’s, which catches missing prerequisites. The reader picks the one that carries out what the agent intends, with “none of these” as an option. The top option runs without an LLM call if its probability is at least 0.7 and it is neither terminal nor irreversible (e.g.click[Buy Now]).

R3, short list::
otherwise, the environment’s error message is followed by the eight commands ranked by the reader, and the agent chooses.

R4, full list::
if the next command also fails, the agent sees the full admissible list (on ScienceWorld, its top 40).

The ladder is kept cheap and conservative. The R3 and R4 lists appear only in the next prompt and are then replaced by a short marker, so later calls do not pay for them again; at most one repair runs per step; and the reader never acts on its own initiative: it only repairs or shortens what the agent asked for. Finally, the ladder is switched on for a benchmark only if Full+Rstays within tolerance of Fullon its development episodes.

> 图注：Algorithm 1One ITRstep in read-first mode.

## 5.Experimental Setup

> Table 1.What each row of the evaluation isolates.

| Row | What it isolates | Closest prior work |
|---|---|---|
| Full | the reference: every observation is read in full, with no repair | ReAct ( Yao et al., 2023 ) |
| Summ | cards versus a short summary of each long observation by a small model | LLM summaries ( Lindenbauer et al., 2025 ) |
| Mask | selective reading versus keeping only the latest observations in full | Complexity Trap ( Lindenbauer et al., 2025 ) |
| Never | cards alone, so the agent never reads |  |
| LLM-Read | the learned gate versus the agent deciding for itself when to read | Self-RAG ( Asai et al., 2024 ) |
| Thresh | the learned gate versus a fixed threshold on the lowest answer confidence | winnow ( GhalebDweikat, 2026 ) |
| Rand | which observations are read, at the read rate that ITR realises |  |
| Full+R | the repair ladder alone, without cards | Huang et al. ( Huang et al., 2022 ) |
| ITR − - R | the repair ladder inside ITR |  |
| Self-Reader | a separate reader versus the agent answering the card questions itself | LLM-as-Jev ( Li and Wagle, 2026 ) |
| Four other readers | the size and quality of the reader, on MedAgentBench | Decision Index ( multimodalart, 2026 ) |
| Four other agents | the family and size of the agent, on WebShop-HTML and MedAgentBench |  |

The experiments answer four questions. Q1 asks whether ITRkeeps the task success of full reading while cutting agent input tokens and latency, and whether the savings grow with observation length. Q2 asks which observations the agent should read, comparing on the same cards the learned gate with a fixed threshold, random reads at the same rate, and the agent deciding for itself. Q3 asks what the repair ladder adds, and Q4 asks who should read: a separate small reader, a larger one, or the agent itself. We fixed the metrics, the tests and the selection rules before any test run of a tuned method (Appendix I).

Since ITRacts on long observations, we chose three benchmarks whose observations are long and machine-formatted. When every observation is short, the length rule shows everything in full and ITRreduces to Fullwith the repair ladder.

- •WebShop-HTML runs WebShop(Yao et al., 2022)in its official raw-HTML observation mode, with 500 test goals and a limit of 15 steps. A goal succeeds when its reward is 1, and we also report the mean score. The median page has about 440 tokens and the 90th percentile about 6,000.
- •MedAgentBench(Jiang et al., 2025)has 300 clinician-written tasks in 10 categories over a FHIR server with 100 patient profiles. The agent issues GET and POST requests, sees the raw FHIR JSON after each GET, and answers with FINISH. We split the tasks into 100 development and 200 test tasks, 10 and 20 per category. The benchmark’s own grader decides success, and the step limit is 8. The median response has about 200 tokens and the 90th percentile about 9,900.
- •ScienceWorld(Wang et al., 2022)contributes 149 test episodes over its 30 tasks, in the easy simplification preset with a limit of 60 steps. An episode succeeds when its score reaches 100, and we also report the mean score. Observations are short, except after look around.

Development and test episodes never overlap (Appendix B).

On all three benchmarks, the agent is Qwen3.5-9B(Qwen Team, 2026), prompted in the ReAct style(Yao et al., 2023)with thinking mode off and served by vLLM(Kwon et al., 2023)with prefix caching on a single 40 GB A100 GPU, which it shares with the reader, a separate prefill-only process. It writes at most 128 new tokens per call, or 512 on MedAgentBench, whose request bodies are longer. The reader is Decider-2B(Mapika, 2026), a System 1 decision model with 1.88B parameters. On MedAgentBench we also try four other readers, Decider-4B, Laya(convaiinnovations, 2026), Intern-Decision-4B(InternLM, 2026)and Kev-0.8B(jaredpalmer, 2026), and let the agent serve as its own reader (Self-Reader). On WebShop-HTML and MedAgentBench we further run four other agents with the configuration frozen for the 9B agent: Qwen3.5-4B, Llama 3.1 8B(Grattafiori and others, 2024), Gemma 3 12B(Gemma Team, 2025)and Phi-4-mini with 3.8B parameters(Microsoft et al., 2025).

We compare ITRwith the rows of Table1, each of which isolates one ingredient. All rows share the agent, the prompts, the step limits and the observation caps.Maskkeeps only the most recent observations in full, the last three on ScienceWorld and the last one elsewhere.Summreplaces each observation with a summary of at most 60 tokens, less than a card’s budget, written by Qwen3.5-2B, and its tokens count toward the cost (Appendix D). Both settings were fixed before testing. Since the card-based rows and Summuse the repair ladder wherever ITRdoes, each differs from ITRonly in what the agent sees or when it reads.

Nothing is tuned on test episodes. The gate is trained on paired decisions from training or development episodes, and every other tuned choice, namely the read rates of ITRand Threshand the switch for the repair ladder, is made on development episodes alone, by the rules of Section4. We froze the configuration together with the code hash before the first test run of a tuned method. Untuned rows could run on the test set earlier, but their results stayed unopened until the freeze.

Our main metric is task success as each benchmark defines it, along with the mean score on WebShop-HTML and ScienceWorld. For cost, we count agent input tokens, in total and uncached, decode tokens, LLM calls and reader tokens, all including the card-view calls that a read discards, and a weighted total that charges reader and summariser tokens at their parameter ratio to the agent. We also report the read rate, the repairs at each rung of the ladder, and the time per episode in a separate batch-1 protocol that runs one episode at a time (Appendix E).

Every difference from Fullcomes with a paired bootstrap 95% confidence interval over episodes, based on 10,000 resamples, and with an exact McNemar test on paired success, Holm-corrected across the rows of each benchmark.Fulland ITRrun three seeds on every benchmark, as do most baselines, and the remaining rows run one. For three-seed rows we average each episode over its seeds before bootstrapping, and for the McNemar test an episode counts as solved when at least two of its seeds succeed. Appendix G lists the seeds of every row.

## 6.Results

> Table 2.Main results on the test sets.

| Method | Seeds | WebShop-HTML | MedAgentBench | ScienceWorld |
|---|---|---|---|---|---|---|---|---|---|
|  |  | Succ ↑ \uparrow | Score ↑ \uparrow | Δ \Delta Tok ↓ \downarrow | Succ ↑ \uparrow | Δ \Delta Tok ↓ \downarrow | Succ ↑ \uparrow | Score ↑ \uparrow | Δ \Delta Tok ↓ \downarrow |
| Reference |
| Full | 3/3/3 | 34.0 ± \pm 3.7 | 56.5 | (102.1k) | 60.5 ± \pm 6.5 | (17.8k) | 31.3 ± \pm 6.4 | 46.6 | (197.9k) |
| Shorten every observation |
| Summ | 3/3/3 | 14.9 - ± \pm 2.5 | 36.8 | − - 72.1 | 19.3 - ± \pm 5.0 | − - 70.2 | 26.0 ± \pm 5.9 | 37.6 | − - 11.2 |
| Mask | 3/3/1 | 31.5 ± \pm 3.7 | 51.9 | − - 71.2 | 43.8 - ± \pm 6.7 | − - 24.5 | 27.5 ± \pm 7.0 | 46.8 | − - 17.8 |
| Same cards, another read decision (repair as in ITR ) |
| Never | 3/3/1 | 34.3 ± \pm 3.7 | 55.4 | − - 85.1 | 58.0 ± \pm 6.8 | − - 32.2 | 10.1 - ± \pm 5.0 | 21.0 | +38.0 |
| LLM-Read | 1/3/1 | 33.6 ± \pm 4.2 | 54.2 | − - 84.6 | 58.0 ± \pm 6.8 | − - 32.4 | 25.5 ± \pm 7.0 | 39.0 | +7.4 |
| Thresh | 3/3/3 | 39.2 + ± \pm 3.9 | 63.3 | − - 55.6 | 61.2 ± \pm 6.6 | − - 16.1 | 30.2 ± \pm 6.4 | 43.9 | − - 7.4 |
| Rand | 3/–/3 | 39.5 + ± \pm 3.8 | 64.2 | − - 34.8 | n/a | n/a | 32.0 ± \pm 5.9 | 46.4 | − - 8.5 |
| Repair ladder on or off |
| Full+R | 1/3/1 | 36.8 ± \pm 4.3 | 61.1 | − - 5.3 | 61.8 ± \pm 6.5 | − - 6.2 | 29.5 ± \pm 7.4 | 45.3 | − - 6.0 |
| ITR − - R | 1/–/1 | 37.8 ± \pm 4.3 | 59.1 | − - 45.1 | n/a | n/a | 25.5 ± \pm 7.0 | 39.3 | +17.1 |
| Ours |
| ITR | 3/3/3 | 40.8 + ± \pm 4.0 | 64.9 | − - 46.9 | 58.5 ± \pm 6.8 | − - 32.8 | 31.1 ± \pm 5.9 | 47.0 | − - 13.2 |

> 图注：Figure 2.Cost and success on the test sets.

> 图注：Figure 3.Savings by length (a) and read policies (b).Panel (a): line plot of tokens saved and read rate, in percent, against mean observation length per bin on a log scale, for WebShop-HTML and ScienceWorld. On WebShop-HTML, pages under 1,000 tokens are read almost always and save almost nothing, while pages of 1,000 to 8,000 tokens are read 39 to 70 percent of the time and save 29 to 55 percent of their tokens. Panel (b): three scatter plots, one per benchmark, of the change in success in points against the change in agent input tokens in percent relative to Full, for Never, LLM-Read, Thresh, Rand and ITR, with confidence bars. On WebShop-HTML, Never and LLM-Read stay level with Full at 85 percent fewer tokens, and Thresh, Rand and ITR gain 5 to 7 points at 56, 35 and 47 percent fewer tokens. On MedAgentBench, Never, LLM-Read and ITR lose about 2 points with a third fewer tokens, and Thresh gains 0.7 points with 16 percent fewer. On ScienceWorld, cards alone (Never) lose 21 points and use 38 percent more tokens, while Thresh, Rand and ITR stay within about 1 point of Full with 7 to 13 percent fewer tokens.

> Table 3.Cost per test episode, in thousands of tokens, counting the reader.

| Method | WebShop-HTML | MedAgentBench | ScienceWorld |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | Tok ↓ \downarrow | Rdr | W.Tot ↓ \downarrow | Read | p50 ↓ \downarrow | Tok ↓ \downarrow | Rdr | W.Tot ↓ \downarrow | Read | p50 ↓ \downarrow | Tok ↓ \downarrow | Rdr | W.Tot ↓ \downarrow | Read | p50 ↓ \downarrow |
| Full | 102.1 | 0 | 102.7 | 100 | 5.5 | 17.8 | 0 | 18.2 | 100 | 5.4 | 197.9 | 0 | 200.2 | 100 | 42.5 |
| Mask | 29.4 | 0 | 30.0 | 100 | 5.7 | 13.5 | 0 | 14.0 | 100 | 5.1 | 162.7 | 0 | 164.9 | 100 | 41.8 |
| Never | 15.2 | 27.9 | 21.6 | 0 | 5.6 | 12.1 | 4.1 | 13.3 | 0 | 4.2 | 273.2 | 12.3 | 279.2 | 0 | 71.2 |
| Thresh | 45.3 | 21.7 | 50.3 | 43 | 4.9 | 15.0 | 7.4 | 16.9 | 83 | 5.7 | 183.2 | 5.9 | 186.5 | 41 | 43.1 |
| ITR | 54.3 | 21.7 | 59.3 | 68 | 7.6 | 12.0 | 7.6 | 13.9 | 54 | 4.4 | 171.8 | 5.1 | 174.9 | 32 | 35.4 |

### 6.1.Savings without a significant loss of success

Table2compares all rows with the main agent and reader. Success carries the half-width of its 95% confidence interval, a raised plus or minus marks a significant difference from Full, and token columns give the change against Full, whose row gives tokens per episode. In Tables2–4, an upward arrow means higher is better and a downward arrow lower is better, and bold marks the best value in a column, where token and time columns count only rows without a significant loss of success. Figure2shows the same rows on the cost–success plane; up and to the left is better.

On WebShop-HTML,ITRsucceeds on 40.8% of goals vs. 34.0% for Full(+6.8 points, 95% CI [+4.0, +9.7]; Holm-adjusted McNemar $p<0.001$ ) with 47% fewer agent input tokens and 14% fewer LLM calls. On MedAgentBench and ScienceWorld it stays within the confidence interval of Full(58.5% vs. 60.5%,$-$ 2.0 [$-$ 5.0, +0.8]; 31.1% vs. 31.3%,$-$ 0.2 [$-$ 5.8, +5.4]) with 33% and 13% fewer agent input tokens. These intervals do not exclude losses larger than 2 points (one-sided 95% lower bounds $-$ 4.5 and $-$ 4.9), so we claim no significant loss, not equivalence.

Fixed reductions trade success for tokens. Keeping only the last observation (Mask) saves 71% of tokens on WebShop-HTML but loses 2.5 points, and on MedAgentBench it loses 16.7 points, because records retrieved earlier drop out of view. Summaries fail outright:Summsolves 14.9% of WebShop-HTML goals and 19.3% of MedAgentBench tasks, because a short summary drops the option values and record fields that the next action needs. Even with the card’s 200-token budget and a prompt that copies ids, options and buttons exactly, summaries stay 16.0 points below Fullon a 200-goal subset (one run, added after the main results; Appendix G).

### 6.2.Which observations to read

Every read policy in Table2sees the same cards, so differences between Never,LLM-Read,Thresh,Randand ITRcome only from which observations the agent reads. Cards alone (Never) show no significant loss against Fullon WebShop-HTML (34.3% vs. 34.0%, with 85% fewer tokens) and on MedAgentBench (58.0% vs. 60.5%, with 32% fewer), but on ScienceWorld they solve only 10.1% of episodes: without reading, the agent loses track of the simulator’s state and its episodes grow longer, so it even spends 38%*more*tokens. Left to decide for itself (LLM-Read), the agent almost never asks to read and behaves like Never.

On WebShop-HTML, simple read policies on the same cards already beat Full:Threshreaches 39.2% and Rand39.5%, so ITR’s gain does not hinge on a finely tuned gate. The learned gate is the most accurate of them (40.8%), but not significantly so: over all three seeds, it is 1.3 points above random reads at a similar rate ([$-$ 0.9, +3.6]), with fewer tokens (47% vs. 35% below Full), because it reads almost every short page and skips more long ones (Section7); and 1.6 points above a fixed threshold ([$-$ 0.6, +3.8]), which reads less and saves more (56%). Which observations are read matters more than how the decision is learned: a length-only gate that reads the long observations, at a similar rate to ITR, loses 6.2 points ([$-$ 10.0,$-$ 2.6]) while spending 61% more.

On ScienceWorld, where cards alone fail,Thresh,Randand ITRall stay within the confidence interval of Full(30.2–32.0%). On MedAgentBench, the development rule chose to read only when a read is forced, so ITRends close to Neverwith a third fewer tokens than Full;Threshreads more and reaches 61.2% ($+$ 0.7 against Full) with 16% fewer, so there it beats ITRby 4.0 points in one run ([+1.0, +7.5]) at 27% more tokens: a different point on the success–token trade-off. The cards carry most of the success, and the read decision sets how much of the observations’ length the agent pays for (Figure3b).

### 6.3.Full cost accounting

Table3counts every cost: agent input tokens (Tok), including card-view calls that reads discard, reader tokens (Rdr), a weighted total (W.Tot) that adds decode tokens and charges reader tokens at the reader’s parameter ratio to the agent, the read rate, and the median seconds per episode at batch 1 (p50). The weighted total falls by 42% on WebShop-HTML, 24% on MedAgentBench and 13% on ScienceWorld. Like the input-token counts, it includes cached prompt tokens and so measures context volume, not compute. Uncached agent tokens fall by 35% and 40% on the first two benchmarks; on ScienceWorld they rise in the main runs, where they depend on how many episodes share the server, while at batch 1 ITRand Fullhit the prefix cache about equally often (90% and 91%).

Median batch-1 episode time falls by 17% on MedAgentBench and ScienceWorld, and rises 1.37-fold on WebShop-HTML, where a page that is both interrogated and read costs a reader prefill and an agent prefill and ITRreads 68% of carded pages;Thresh, which reads 43%, has the lowest median there (12% below Full). With 10–20 paired episodes per benchmark, none of these latency differences is significant (Appendix E), so we claim savings in context, not in time. Fewer tokens do not always mean faster runs(Satish et al., 2026), so we also report calls, steps and re-reads (Appendices E and G).

Which variant to deploy depends on the binding resource.ITRreaches the highest success on WebShop-HTML, with about half of Full’s tokens. When latency binds on pages like WebShop-HTML’s,Threshon the same cards keeps most of the gain (39.2%) and reads less. Where the agent need not track state, cards alone (Never) cut tokens by 32–85% with no significant loss of success.

## 7.When Must the Agent Read?

> 图注：Table 4.Readers and agents on the test sets.

The savings come from long observations. On WebShop-HTML, pages of 1–2k tokens are read 39% of the time and ITRsaves 55% of their tokens; pages of 4–8k tokens are read 49% of the time and it saves half of them. Pages under 1k tokens are almost always read (the first page of every episode by rule, the others by the gate), so they save almost nothing (Figure3a). This is what Eq. (2) predicts: with a capped card, the card’s share $\ell/L$ and the question overhead $\rho q/L$ fall as $L$ grows, so the break-even read rate rises.

The cards and the repair ladder add up. On WebShop-HTML, the ladder alone raises Full’s success by 2.8 points (Full+R), the cards with selective reading alone by 3.8 points (ITR $-$ R), and both together by 6.8 points (Table2). Within the card, the reader’s typed answers mainly save tokens: without them, at the same random read rate, success changes by $-$ 2.2 points ([$-$ 5.4, +1.2]) and agent input rises by 13% (all 500 goals, one run, added after the main results; Appendix G). On ScienceWorld the cards need the ladder: without it,ITRloses 5.8 points against Fulland spends 17% more tokens, while with it ITRis within 0.2 points of Fullwith 13% fewer. The reader’s repairs (R2) yield admissible commands: all 221 on WebShop-HTML and 98% of the 175 on ScienceWorld (Appendix E).

The reader can be swapped with little effect on success, but not on cost. Table4varies the reader and the agent with everything else fixed. On MedAgentBench, every reader’s development rule chose to read only when forced, a read rate of 0 in Table4a, and success varies little with the reader: Decider-2B reaches 58.5%, Decider-4B 58.8%, Laya 60.7%, Intern-Decision-4B 57.8% and Kev-0.8B 58.7%. The readers differ in cost. Laya’s 512-token context cannot hold a long record bundle, so its cards force reads on 99% of observations and save only 7% of tokens, against 31–33% for the other four readers. When the agent answers the card questions itself (Self-Reader), success is 57.8% but agent tokens*rise*by 10% and calls by 44%, because every card question costs a 9B prefill: a separate small reader is the cheaper choice.

The gains also carry over to other agents. Across five agents,ITRshows no significant loss against Fullin 9 of the 10 agent–benchmark pairs, always with fewer agent input tokens, and significant gains in four, all on WebShop-HTML (Table4b, where bold marks the better of Fulland ITRfor each agent). On WebShop-HTML it raises success for every agent: from 30.2% to 33.2% (Qwen3.5-4B), 24.4% to 29.6% (Gemma 3 12B), 9.6% to 23.6% (Llama 3.1 8B) and 2.6% to 13.0% (Phi-4-mini), with 11–54% fewer tokens. The two weakest agents gain most: with Full, 47% (Llama) and 79% (Phi-4-mini) of their actions are invalid or unparsable, against 16% and 39% with ITR. On MedAgentBench, success changes by $-$ 3.0 to +4.0 points for four agents with 14–34% fewer tokens; the exception is Gemma 3 12B, which loses 6.5 points (95% CI [$-$ 11.0,$-$ 2.5]).

Cards are not always enough, however. Against Fullon the same episodes (one run),ITRrescues 70 WebShop-HTML goals and harms 35. Of the harmed goals, 14 fail after an observation seen only as a card, 11 fail after a read, and 10 hit the step limit. On ScienceWorld it rescues 22 episodes and harms 20, 14 of them by running out of steps: there the agent must track the state of many objects across steps, which a short card does not convey, and this is why cards alone fail on ScienceWorld.

These cases answer the question in our abstract: typed interrogation saves context when the next decision rests on a few specific items, such as product options or the latest record values, and direct reading is necessary when the agent must track detailed state over many steps or when the reader cannot see the whole observation.

## 8.Limitations and Broader Impact

We test three text benchmarks and agents of 3.8–12B parameters; larger or proprietary agents, coding agents, live websites and multi-agent settings remain untested. Cards need a small extractor and a few typed questions per benchmark (Appendix C), and ITRshortens only what enters the history. The gate’s labels look only at the next command and come from full-text histories, whereas the deployed gate sees histories with cards. Because we split MedAgentBench into development and test tasks, its success rates are not comparable with published ones. Finally, the reader sees raw pages and records, so injected text could steer cards, reads and repairs, and System 1 models can be misled(Hu et al., 2026)or confidently wrong(Alkhubaizi, 2026). Repairs never run terminal or irreversible commands and reads are forced on errors, but deployments should log both. Cheaper agents widen access to local deployment, but they also make it easier to run many agents with little oversight.

## 9.Conclusion

We treated reading as a decision of the agent. An open System 1 model turns each long observation into a card of exact affordances and typed answers, a gate trained on paired decisions chooses which observations the agent reads in full, and the same model repairs commands that are not admissible. None of it requires training the agent.

On WebShop-HTML,ITRraises success from 34.0% to 40.8% with 47% fewer agent input tokens, and success rises for all five agents we test. On MedAgentBench and ScienceWorld, it stays within the confidence interval of full reading’s success with 33% and 13% fewer input tokens. Cards suffice when the next decision rests on a few specific items, such as product options or the latest record; reading remains necessary when the agent must track detailed state over many steps, as on ScienceWorld.
