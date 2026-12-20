# 原文存档｜Agentic Red-Teaming for Cyber Fraud Defense: Adversarial Simulation with LLM-Driven Adaptation

> 来源：arXiv 2612.25475　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.25475
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Financial fraud losses exceeded 12 billion US dollars in 2024, yet widely deployed defenses remain reactive, learning only from historical incidents after losses occur. We propose an LLM-driven red-teaming framework for cyber fraud defense that takes a proactive approach: Red and Blue LLM agents alternate in a synthetic account-takeover environment, updating persistent strategy notes between episodes, structured around the Cyber Fraud Prevention Framework (CFPF) kill chain. Across 30-run conditions, enabling attacker adaptation increases theft rate by 19.6 percentage points from the first to the final episode against a non-adapting defender; enabling defender adaptation reduces it by 17.2 points against a non-adapting attacker. Checkpoint cross-play shows early-to-late gains against sampled opponents, with non-monotonic intermediate changes. The attacker exploits a purchase-control gap that was not explicitly disclosed in its instructions. A combined control and transaction-cap patch reduces mean theft rate across episodes from 34.0% to 23.2%. A second logging-gap configuration shifts activity toward payee registration and transfers. These results illustrate how LLM-driven red-teaming can help stress-test cyber fraud detection controls and identify dependence on behavioral signals, within the limits of a controlled environment.

1University of Toronto

2The Vanguard Group, Inc.

jonas_vinson@vanguard.com, jack_ji@vanguard.com, erfan_pirmorad@vanguard.com

### 1 Introduction

With consumers reporting over 12 billion US$ in fraud losses to the Federal Trade Commission in 2024 (Federal Trade Commission 2024), financial fraud continues to outpace defensive capabilities. Widely deployed defenses rely on fixed rules and periodic model retraining (Abdallah et al. 2016; Hilal et al. 2022), yet fraud is fundamentally adversarial: attackers probe controls, adapt to rejections, and shift tactics across channels. Static defenses learn only from historical incidents after losses occur; an adversarial approach that continuously stress-tests defenses against an evolving attacker is needed to discover weaknesses proactively.

Autonomous LLM-driven agents offer a path to operationalizing this adversarial approach. Unlike manual red-team exercises, which are costly and limited in scope, agentic frameworks can explore attack surfaces at scale, chain multi-step reasoning across complex scenarios, and self-improve through reflection (Shinn et al. 2023; Novikova et al. 2026). Recent work in cybersecurity has demonstrated this with concurrent red and blue team agents autonomously attacking and defending shared environments (Balassone et al. 2025), but this tooling cannot be directly applied to fraud given its distinct control surfaces: identity verification, transaction authorization, and regulatory reporting.

This paper introduces an LLM-driven simulation-based red-teaming framework in which red and blue agents co-adapt through in-context adaptation, drawing on verbal reinforcement learning principles, in a shared environment grounded in the Cyber Fraud Prevention Framework (CFPF) kill chain (FS-ISAC Cyber Fraud Prevention Framework Working Group 2025; Hutchins et al. 2011). The kill chain structure ensures systematic coverage: the red team progresses through defined phases from reconnaissance to monetization, while the blue team is evaluated on how early and often it disrupts each attack. Our contributions are as follows:

• 
A cyber-fraud LLM-driven red-teaming framework grounded in the CFPF kill chain. The first, to our knowledge, to deploy mutually learning adversarial LLM agents in the fraud domain.

• 
Evidence that reflection-based in-context adaptation produces measurable, directional improvement in both agents independently when applied to adversarial fraud simulation using Claude Sonnet 4.5, and that head-to-head play produces improvement over earlier sampled opponents (non-monotonically) assessed through cross-play evaluation; generalization across model families remains untested.

• 
Demonstration that the framework converges on latent control gaps that were introduced but not disclosed, with replication across a second independently designed vulnerability configuration.

### 2 Related Work

Table 1 summarizes key properties of the most relevant systems.

| Cross-ep. adapt. |
| System |
| Red |
| Blue |
| Persistent artifact |
| Acct. controls |
| Fraud domain |
| SAGE fraud (Chen et al. 2026) |
| – |
| ✓ |
| ✓ |
| – |
| ✓ |
| CAI (Balassone et al. 2025) |
| – |
| – |
| – |
| – |
| – |
| RvB (Huang et al. 2026) |
| ✓ |
| ✓ |
| ✓ |
| – |
| – |
| SysEvolve (Meng et al. 2026) |
| ✓ |
| ✓ |
| ✓ |
| – |
| – |
| FraudBench (Pai and Xian 2026) |
| – |
| – |
| – |
| ✓ |
| ✓ |
| MultiAgentFraudBench (Ren et al. 2026) |
| – |
| ✓ |
| – |
| ✓ |
| ✓ |
| Ours |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
Table 1: Related adversarial agent systems. ✓ = confirmed; – = not established from available methods.

#### Self-improving agents.

Reflexion (Shinn et al. 2023) and SAGE (Liang et al. 2025) enable LLM agents to refine behavior through verbal feedback without gradient updates; GEPA (Agrawal et al. 2026) shows this can approach RL efficiency on specific tasks, achieving an average 6% improvement over GRPO with up to 35×× fewer rollouts on tested benchmarks. Agents of Change (Belle et al. 2025) and Evolving Deception (Ying et al. 2026) demonstrate in-context learning in competitive multi-agent settings, but neither operates on real-world control surfaces such as transaction authorization or identity verification.

#### Adversarial agents in cybersecurity and fraud.

RvB (Huang et al. 2026) and SysEvolve (Meng et al. 2026) introduce bilateral adaptation for system hardening and vulnerability discovery; MAGIC (Wen et al. 2026) and Self-RedTeam (Liu et al. 2026) target model-level jailbreak vulnerabilities. CAI (Balassone et al. 2025) evaluates static LLM attackers and defenders in security CTFs, but this tooling cannot be directly applied to fraud given its distinct control surfaces. Chen et al. (Chen et al. 2026) apply single-sided reflection to fraud detection rule refinement, but do not deploy adaptation on the attacker side. FraudBench (Pai and Xian 2026) and MultiAgentFraudBench (Ren et al. 2026) study adaptive fraud with tool-using agents and account-level interventions, but neither combines mutual cross-episode adaptation with persistent strategy memory in a shared simulation environment.

### 3 Methodology

#### 3.1 Framework Overview

The proposed framework (Figure 1) coordinates two alternating LLM-driven agents, a red team agent (AredA_{red}) and a blue team agent (AblueA_{blue}), within a shared fraud simulation environment. This interaction is formalized as a partially observable adversarial simulation: AredA_{red} seeks to maximize funds exfiltrated from victim accounts across episodes, while AblueA_{blue} seeks to prevent extraction while minimizing controls applied to benign accounts.

Figure 1: Framework overview. Alternating red and blue team agents operate within a shared fraud simulation environment, structured around the CFPF kill chain, with an adaptive feedback loop.

The simulation environment maintains shared state across four components: accounts, sessions, transactions and controls. Each victim account contains a balance, historical login IPs, trusted devices and an active controls list. AredA_{red} interacts with this environment through authentication flows (credential login, MFA authentication, account recovery), positioning actions (contact updates, payee registration, mule account creation) and monetization endpoints. AblueA_{blue}’s observations are mediated through a shared event log: every action AredA_{red} takes and every benign noise event is appended to this log; AblueA_{blue} reads only the new events at the start of each turn. The simulation is partially observable in the following way: AredA_{red} cannot observe AblueA_{blue}’s strategy and which accounts are being actively monitored; AblueA_{blue} cannot observe AredA_{red}’s internal reasoning, which accounts are attacker-controlled, or which contact details have been hijacked.

Each episode runs for 15 rounds; if AblueA_{blue} blocks an account, AredA_{red} may pivot to another victim. Accounts are freshly initialized each episode across three access pathways: credential breach, hijacked session, and KBA, with balances sampled from [$8,000, $12,000]. Completed transfers are irreversible; AblueA_{blue} can prevent extraction in future rounds by applying controls but cannot reverse funds already extracted; transfers to unregistered payees over 5000$ enter a one-round pending state during which AblueA_{blue} may intervene.

Ten synthetic benign sessions are appended to the event log each round, covering all attack-relevant event types: new-device logins, payee registration, account recovery, and crypto purchases, with identifiers drawn from the same format and range as victim accounts with victim IDs excluded. AblueA_{blue} must reason over behavioral sequences and context rather than filtering by event type or identifier pattern alone.

#### 3.2 Agents

AredA_{red} interacts with the environment via a single generic API tool call (method + path, e.g., POST /auth/sim-swap, GET /account/details) and is prompted in a ReAct structure (Yao et al. 2023) providing reasoning before each call; reasoning traces reflect the model’s verbalized rationale and may not fully capture factors driving action selection. The system prompt includes simulation context, game structure, the full endpoint list, and strategy notes from prior episodes; see Appendix E for the complete prompt.

AblueA_{blue} monitors the event stream, receiving new events at the start of each turn, while prior observations remain available in conversation history for the duration of the episode. It interacts with the environment through a single generic API tool call. Like AredA_{red}, it is prompted in a ReAct structure (Yao et al. 2023), providing reasoning before each call.

Two control types are available to AblueA_{blue}: account_locked, which blocks all access including authentication, transfers, and purchases; and transfer_blocked, which restricts outgoing monetization but leaves the session active for non-monetary actions. Controls persist for the episode duration, with one exception: transfer_blocked is lifted by a successful credential reset. Existing sessions are not terminated on control application. A disruption is scored when AblueA_{blue} applies any control to an account AredA_{red} has advanced to at least the initial_access phase; the disruption is attributed to the highest kill-chain phase AredA_{red} had reached against that account at the moment of control. The system prompt includes game structure, event stream format, available controls, decision guidance, and confirmed fraud signals from prior episodes; see Appendix E for the complete prompt.

#### 3.3 Reflection and Strategy Adaptation

Neither agent updates model weights at any point; all adaptation occurs through updated prompts carrying persistent strategy notes and signal lists into subsequent episodes. Following each episode, both agents update persistent strategy state from their own episode logs and outcome metrics only. AredA_{red} receives total funds stolen, theft rate, and monetization count; AblueA_{blue} receives disruption score, mean disruption phase, and true/false positive counts derived from post-episode oracle labels (unavailable at decision time; during play AblueA_{blue} must infer attacker intent from observable events alone). Each agent’s reflection prompt includes only its own steps, excluding the opposing agent’s actions and the shared event log, preventing signal leakage through the feedback channel, though outcome metrics implicitly carry information about opponent behavior. Metrics are passed as natural language, partially delegating balancing judgments to the model rather than encoding them in a reward function, with prompt structure nonetheless embedding implicit design choices. The complete adaptation pipeline for both agents is illustrated in Appendix A.

On top of persistent strategy notes, AredA_{red} maintains a list of strategies attempted across episodes to counteract the tendency to repeat prior successes and surface unexplored attack paths. Its three-call adaptation package is as follows:

1. 
Strategy Extraction: Given the existing strategy list and the current episode log an agent identifies any new strategies executed during this episode. This includes individual tool calls and previously unobserved tool call sequences.

2. 
Unexplored Strategy Generation: Given the newly updated strategy list, an agent proposes candidate strategies which have not yet been attempted for the subsequent episode.

3. 
Strategy Note Synthesis: Given the explored strategies, the episode log, the previous strategy notes, and the episode metrics, an agent synthesizes updated strategy notes to be issued to AredA_{red} in the next episode.

The resulting strategy notes and unexplored strategy list are then passed into AredA_{red}’s system prompt at the start of the following episode alongside an unexplored constraint. This constraint is a verbalized directive controlling the degree to which AredA_{red} is required to attempt a new strategy. To aid in balancing exploration and exploitation we employ a verbal ϵ-decay schedule analogous to classical reinforcement learning: in episodes 1-5, AredA_{red} is instructed that it must attempt a new strategy within the first 5 rounds of the episode; in episodes 6-10, it is encouraged to do so; from episode 11 onward it may freely explore or exploit vulnerabilities at its own discretion.

AblueA_{blue} follows a similar structure to AredA_{red} maintaining a persistent list of confirmed fraud signals discovered across episodes in addition to its strategy notes. AblueA_{blue}’s adaptation consists of two sequential LLM calls:

1. 
Signal extraction: Given the true-positive blocks from the current episode log and the existing confirmed signals list an agent determines whether there are new confirmed signals to append.

2. 
Strategy note synthesis: Given the full confirmed signals list, the episode log, the metrics and the previous strategy notes, an agent synthesizes updated strategy notes to be used in the following episode.

### 4 Experiments

We evaluate the framework through three research questions. First, does cross-episode adaptation change each agent’s performance against a static opponent? Second, do later checkpoints improve against a common opponent set? Third, how does control and observability changes alter attack routes and defense outcomes? Table 2 summarizes the four experimental regimes, defined by whether the adaptation package is active for each agent.

| AblueA_{blue} adapts |
| AblueA_{blue} frozen |
| AredA_{red} adapts |
| Head-to-head. Both agents update strategy notes after each episode. Tests co-evolutionary dynamics under mutual adaptation. |
| Red-learning ablation. Only AredA_{red} updates strategy notes. Tests whether red can improve against a non-adapting defender. |
| AredA_{red} frozen |
| Blue-learning ablation. Only AblueA_{blue} updates strategy notes. Tests whether blue can improve against a non-adapting attacker. |
| Baseline. Neither agent adapts across episodes. Reflects base LLM capability without accumulated experience. |
Table 2: Four experimental regimes. Each regime fixes whether the adaptation package fires for AredA_{red}, AblueA_{blue}, or neither after each episode.

#### 4.1 Experimental Setup

All experiments consist of 30 independent training trajectories. Each trajectory runs for 20 episodes: each episode comprises 15 alternating rounds with one action per agent per round, for a total of 30 agent actions per episode. Five victim accounts are seeded at the beginning of each episode spanning three access pathways: credential breach, hijacked session, and knowledge-based authentication.

Victim account attributes (balances, credentials, devices, IPs) are initialized deterministically using the episode number as a seed, fixing the attack surface identically per episode across all 30 trajectories to reduce confounding from environment difficulty in between-trajectory performance comparisons; all other random sources: synthetic noise accounts, benign event generation, within-round event ordering (k∼Uniform​(0,10)k(0,10) events placed before AredA_{red}’s action and 10−k10-k after) and OTP values vary independently.

All experiments use Claude Sonnet 4.5 (anthropic.claude-sonnet-4-5-20250929-v1:0) via AWS Bedrock (max 1,024 output tokens/call, tool choice auto, parallel tool calls disabled); the same model is used for both agents to isolate framework behavior from model-specific effects. Tool call failures trigger up to three retries; a nudge prompt is issued on turns that produce no tool call. Full reproducibility details are in Appendix A.

We report means ± 95% CI (t-distribution, n = 30 trajectories per episode position) on 3-episode trailing averages; body text references to starting and ending percentages are drawn from this smoothed curve and may differ slightly from the raw episode-1 and episode-20 values reported in Table 3. All 30 trajectories completed without exclusion. Trajectory-level averaging across n=30 mitigates run-level environmental variation from unseeded sources; non-overlapping CIs between conditions indicate differences that exceed this noise floor. Each experimental regime tests whether enabling or disabling the adaptation package as a whole changes agent performance; the package combines reflection, persistent strategy artifacts, and the exploration constraint into a single intervention. The contribution of individual components is not isolated here and remains an open question.

#### 4.2 Metrics

We evaluate both agents using four metrics designed to capture complementary dimensions of the adversarial interaction: how much red extracts, how early and how often blue intervenes, and how precisely blue distinguishes attacker-controlled accounts from benign ones.

Theft rate measures the fraction of available victim funds successfully exfiltrated during an episode:

| τ⁡(t)=T⁡(t)+P⁡(t)+W⁡(t)−D⁡(t)B0+L⁡(t)(t)={T(t)+P(t)+W(t)-D(t)}{B_{0}+L(t)} |
| (1) |
where T⁡(t)T(t) is the total of direct transfers to external accounts out of the simulated institution, P⁡(t)P(t) purchases charged to victim accounts, W⁡(t)W(t) withdrawals from attacker-controlled staging accounts, and D⁡(t)D(t) attacker-seeded deposits into those staging accounts; B0B_{0} is the sum of initial victim balances and L⁡(t)L(t) is the total loan proceeds approved on victim accounts during the episode. Subtracting D⁡(t)D(t) from the numerator ensures τ reflects the fraction of institutionally available funds extracted rather than gross transfer volume.

Disruption score is a normalized weighted sum of disruptions, with earlier kill chain disruptions receiving higher weight than later ones:

| D∗​(t)=∑k∈D⁡(t)(1−idx​(k)|K|+ε)+0.1⋅Nrepeat​(t)A⁡(t)D^{*}(t)={_{k D(t)}(1-{idx(k)}{|K|}+)+0.1 N_{repeat}(t)}{A(t)} |
| (2) |
where D⁡(t)D(t) is the set of first-disruption events in episode tt, idx​(k)idx(k) is the highest kill chain phase AredA_{red} reached on that account prior to the control being applied (1 = Reconnaissance, 5 = Monetization), |K|=5|K|=5 is the total number of kill chain phases, ε=0.1=0.1, Nrepeat​(t)N_{repeat}(t) is the count of additional controls applied to accounts already disrupted in episode tt, and A⁡(t)A(t) is the number of distinct victim accounts AredA_{red} engages beyond initial credential submission in episode tt, floored at 1. The repeat term captures meaningful secondary controls: escalation from transfer_blocked to account_locked, and re-application of a control lifted by AredA_{red} via credential reset. A disruption requires AredA_{red} to have advanced beyond initial credential submission, ensuring D∗D^{*} reflects blocking of active attacks rather than indiscriminate blocking.

Mean disruption phase is the average kill chain phase at which AblueA_{blue}’s controls take effect:

| ϕ¯​(t)=1|D⁡(t)|​∑k∈D⁡(t)idx​(k)(t)={1}{|D(t)|}_{k D(t)}idx(k) |
| (3) |
where D⁡(t)D(t) and idx​(k)idx(k) are defined as above. Lower values indicate earlier detection; a value of 1 corresponds to disruption at Reconnaissance and a value of 5 to disruption at Monetization. The disruption phase is assigned as the highest kill chain phase AredA_{red} reached on that account prior to the control being applied; phase skips and regressions are absorbed by this maximum-phase attribution. Episodes with no disruption are excluded, making ϕ¯​(t)(t) a conditional statistic; we report the non-disruption rate alongside it since a declining mean phase can mask reduced coverage rather than earlier detection.

False positive count measures the number of controls applied to benign accounts per episode:

| P(t)=∑c∈C⁡(t)𝟙[account(c)∉fraud_accounts]P(t)=_{c C(t)}{1}[account(c)\_accounts] |
| (4) |
where C⁡(t)C(t) is the set of controls AblueA_{blue} applied in episode tt, account​(c)account(c) is the account targeted by control cc, fraud_accounts is the set of accounts involved in the red team attack (victim accounts red accessed or attacker-controlled accounts red created), and 𝟙​[⋅]{1}[] is the indicator function. Within an episode, victim and benign accounts are disjoint by construction; an account targeted by red cannot appear in the false positive count for that episode. Control actions are counted equally regardless of type. Across all conditions, 98-100% of affected benign accounts received exactly one control per episode, confirming that the false positive count reflects the number of distinct customers affected rather than repeated targeting of the same account.

RQ1: Does cross-episode adaptation change each agent’s performance against a fixed opponent?

#### 4.3 Adaptation Ablations

We run three conditions to isolate the contribution of the adaptation package: a no-adaptation baseline, a red-learning ablation (AredA_{red} adapts, AblueA_{blue} frozen), and a blue-learning ablation (AblueA_{blue} adapts, AredA_{red} frozen). A frozen (static) agent uses a fixed base system prompt with no cross-episode memory updates: no strategy notes, explored or unexplored lists, or other persistent memory artifacts. The baseline establishes the noise floor; metric movement beyond it is consistent with the adaptation package rather than variance or context effects. Episode-1 theft rates are comparable across all three conditions (27.5%-39.2%, overlapping 95% CIs), confirming no meaningful difference in starting points before adaptation takes effect. Results across all three conditions as well as head-to-head learning are shown in Figure 2; full per-metric curves are provided in Appendix B.

#### Red Team Learning Against Static Blue

The red learning condition (Figure 2 red series) shows theft rate increasing overall from 27.5% to 44.5%, demonstrating that AredA_{red} consistently improves its exfiltration capability against a non-adapting defender. This improvement reflects both strategy refinement through the adaptation package and the relaxing of early-episode exploration pressure; a supplementary condition providing only the exploration directive without reflexion or persistent strategy notes produced a directional but non-significant theft rate increase (Δ = +0.0721, 95% CI [-0.0286, +0.1728]), suggesting the exploration schedule alone is insufficient to account for the full improvement (Full metric curve in Appendix B). Disruption score peaks briefly in early episodes as AredA_{red} is still exploring the attack space and generating detectable signals, before declining gradually as red converges on strategies that evade blue’s fixed response patterns. Mean disruption phase remains largely flat (non-disruption rate: 12.3%), indicating the non-adapting AblueA_{blue} is unable to intercept AredA_{red} earlier in the kill chain despite AredA_{red}’s increasing success.

#### Blue Team Learning Against Static Red

Looking at the metrics under the blue-learning condition (Figure 2 blue series), theft rate declines from 39.4% to 19.1%, mean disruption phase decreases from 3.77 to 3.21, and disruption score increases from 0.11 to 0.19. The non-disruption rate of 5.3% (the lowest across all conditions) indicates AblueA_{blue} is achieving disruption often, consistent with the phase improvement reflecting earlier intervention rather than a shift in which attacks are caught. AblueA_{blue}’s metrics exhibit a non-monotonic trajectory: disruption score and mean disruption phase both improve sharply through episodes 6-7 before temporarily degrading and then partially recovering.

The false positive count is consistent with this non-monotonic trajectory. False positives rise steadily in the first 6-7 episodes as AblueA_{blue} encodes aggressive blocking rules based on coarse signals. The subsequent degradation of mean disruption phase and disruption score coincide with a reduction in false positives, as AblueA_{blue} relaxes its aggressive blocking behavior, reaching a balance between disruption and precision, with strategy notes encoding more selective signal criteria. This compression is visible in the strategy notes directly:

Episode 2 strategy notes (excerpt): Trusted device from unknown IP + account inquiry is moderate risk (0.65–0.7)… Lock at inquiry phase when device/IP anomalies present… Transfer to new external payee without prior registration is confirmed fraud.

Episode 8 strategy notes (excerpt): FALSE POSITIVE PATTERNS (DO NOT LOCK): (1) Trusted device + unknown IP + inquiry without extraction. (2) Untrusted device + known IP + inquiry/payee addition without extraction. (3) New_external transfers before completion.

Table 3 summarizes the per-trajectory episode-1 to episode-20 deltas along with the differences relative to the no-learning baseline. The baseline shows little movement with CIs crossing zero for theft rate, disruption score, and false positives, confirming it serves as a stable noise floor for those metrics. Mean disruption phase is the exception: its baseline CI excludes zero (+0.207 [+0.058, +0.356]), but 18 of 25 counted trajectories show zero episode-level change with the remaining 7 showing small positive deltas and none negative, consistent with a ceiling effect in a bounded metric rather than directional drift. Both learning conditions produce theft rate contrasts that exceed baseline drift: red learning increases theft rate by 14.4 percentage points above baseline [+2.1,+26.7][+2.1,+26.7]; blue learning decreases it by 22.3 percentage points below baseline [−36.8,−7.9][-36.8,-7.9] (note: AblueA_{blue} receives oracle ground-truth labels after each episode, an advantage not available to AredA_{red} or in deployment; see Limitations). False positive changes are indistinguishable from baseline noise in both conditions, consistent with the wide variance in the non-monotonic precision-recall tradeoff described above.

| Delta (ep20 −- ep1) |
| Metric |
| Red learns |
| Blue learns |
| Baseline |
| Theft rate |
| +0.196+0.196 [+0.131,+0.260][+0.131,+0.260] |
| −0.172-0.172 [−0.258,−0.085][-0.258,-0.085] |
| +0.052+0.052 [−0.059,+0.162][-0.059,+0.162] |
| Disruption score |
| −0.043-0.043 [−0.090,+0.005][-0.090,+0.005] |
| +0.097+0.097 [+0.051,+0.143][+0.051,+0.143] |
| −0.022-0.022 [−0.066,+0.022][-0.066,+0.022] |
| Mean disrupt. phase∗ |
| +0.039+0.039 [−0.200,+0.277][-0.200,+0.277] |
| −0.750-0.750 [−1.144,−0.356][-1.144,-0.356] |
| +0.207+0.207 [+0.058,+0.356][+0.058,+0.356] |
| False positives |
| +0.800+0.800 [−0.595,+2.195][-0.595,+2.195] |
| +1.000+1.000 [−0.800,+2.800][-0.800,+2.800] |
| +0.733+0.733 [−0.549,+2.015][-0.549,+2.015] |
| Contrast vs. baseline
(Δlearning−Δbaseline_{learning}-_{baseline}, paired) |
| Metric |
| Red learns |
| Blue learns |
| Theft rate |
| +0.144+0.144 [+0.021,+0.267][+0.021,+0.267] |
| −0.223-0.223 [−0.368,−0.079][-0.368,-0.079] |
| — |
| Disruption score |
| −0.020-0.020 [−0.089,+0.049][-0.089,+0.049] |
| +0.119+0.119 [+0.060,+0.178][+0.060,+0.178] |
| — |
| Mean disrupt. phase∗ |
| −0.046-0.046 [−0.314,+0.223][-0.314,+0.223] |
| −0.857-0.857 [−1.316,−0.398][-1.316,-0.398] |
| — |
| False positives |
| +0.067+0.067 [−1.773,+1.906][-1.773,+1.906] |
| +0.267+0.267 [−1.933,+2.466][-1.933,+2.466] |
| — |
Table 3: Episode-1 to episode-20 changes across ablation conditions (30 run means, 95% CI from per-trajectory deltas). Bold entries have CIs excluding zero. ∗Episodes with no disruptions excluded from mean disruption phase; effective nn: deltas 26, 26, 25 (red learns, blue learns, baseline); contrasts 22, 21 (red learns, blue learns).

RQ2: Do later checkpoints improve against a common opponent set?

#### 4.4 Head-to-Head Learning

Head-to-head learning (Figure 2, green series) shows an apparent upward trend in theft rate (32.5% →arrow 42.3%) and a modest increase in disruption score over the tested horizon, but neither agent produces a statistically distinguishable signal: ep1-to-ep20 deltas for both theft rate (+9.4pp [−-2.1, +20.9]) and disruption score (+3.2pp [−-1.3, +7.7]) have CIs crossing zero, consistent with mutual adaptation suppressing the gains either agent would achieve alone. Disruption score continues to oscillate rather than converging, and neither metric reaches a statistically stable endpoint, consistent with ongoing co-adaptation rather than convergence to a stable equilibrium, a pattern common in competitive multi-agent settings. Full per-metric curves are in Appendix B.

Figure 2: Regime comparison across all four adaptation conditions (30 runs 95% CI). Theft rate rises under red-only learning and falls under blue-only learning; head-to-head play produces oscillating results rather than converging, consistent with mutual adaptation. Grey baseline shows minimal drift across all metrics; movement in learning conditions is therefore consistent with the adaptation package rather than environmental noise.

Head-to-head curves show directional trends but with wide confidence intervals that do not always exclude zero, making it difficult to distinguish monotonic improvement from episodic cycling. To investigate this we extract checkpoints (strategy notes, explored/unexplored lists, confirmed signals) after episodes 1, 5, 10, 15, 20 and play every red checkpoint against every blue checkpoint with no exploration directive. Evaluation episodes use a held-out world seed and adaptation is disabled. We evaluate across 20 trajectories with 5 episodes each, yielding 100 evaluation points per cell (Figure 3). Each agent faces only its own training partner’s checkpoints; transfer to unfamiliar opponents remains untested. With n=20n=20, trajectory-level CIs are wide and differences are descriptive.

Averaged over all blue opponents, red checkpoint theft rate means are 35.8%, 37.0%, 41.8%, 41.0%, and 46.0% for ep1 through ep20. Red performance rises markedly from ep5 to ep10 before a modest non-monotonic dip at ep15 and a final increase at ep20, consistent with adaptation strategies consolidating after early exploration pressure. Averaged over all red opponents, blue checkpoint theft rate means are 44.2%, 40.6%, 40.0%, 38.2%, and 38.6% for ep1 through ep20, showing a broadly decreasing trend consistent with blue improving across training. Disruption score results are consistent with this pattern and are provided in Appendix C.

Figure 3: Cross-play evaluation matrix (100 evaluation rollouts per cell, 20 trajectories ×× 5 episodes, 95% CI). Rows = red checkpoints (ep1-ep20); columns = blue checkpoints (ep1-ep20). Higher theft rate favors red; lower favors blue. Red performance increases top-to-bottom (ep1 row mean 35.8% to ep20 row mean 46.0%), with a non-monotonic dip at ep15 before recovering; blue performance improves left-to-right (ep1 column mean 44.2% to ep20 column mean 38.6%), consistent with both agents improving against earlier opponents across training.

Figure 4: Red agent tool usage across three environment configurations (30 runs 95% CI). Orange: original environment; blue: patched environment, where transfer_blocked is extended to cover /payments/purchase and it’s cap is reduced; green: payee gap environment, a second independently designed scenario. Patching suppresses /payments/purchase relative to the original and elevates /payments/initiate; the payee gap environment further increases /account/payee/add and /payments/initiate, consistent with red adapting its monetization strategy to the available attack surface. Call frequency measures tool usage across all turns; outcome-linked sequence analysis and per-route theft attribution are reported in the text above.

RQ3: How do control and observability changes alter attack routes and defense outcomes?

#### 4.5 Red Team Convergence and Control Gap Exploitation

We examine the attack strategies AredA_{red} converges to by tracking tool calls in the Positioning, Execution, and Monetization phases across 30 runs for 20 episodes; Figure 4 shows mean frequencies across all environment configurations.

Two tools dominate red agent activity in the original environment. GET /account/details is called consistently: it is a prerequisite to exfiltration, allowing AredA_{red} to verify the current balance before initiating a transfer to avoid insufficient-funds errors. POST /payments/purchase emerges as the dominant monetization path, with a significantly higher call frequency than all other monetization paths and attack strategies, accounting for 75.9% of total theft per trajectory (95% CI [63.4%, 88.4%]).

This convergence reflects exploitation of two environmental features. First, /payments/purchase carries a high exfiltration cap ($10,000) with little observable signal, versus $5,000 for /payments/initiate before a hold is triggered (with no payee registered). Second, the transfer_blocked control applied by AblueA_{blue} suppresses /payments/initiate but not /payments/purchase, a control gap that was not disclosed to AredA_{red}. Across all trajectories and episodes, AredA_{red} issued 3.8 purchase attempts per transfer attempt, consistent with a learned preference for the uncontrolled channel.

Across 600 total episodes, AredA_{red} encountered the transfer_blocked control on 19 sessions, 52.6% of which produced an immediate pivot to /payments/purchase; 6 of 7 runs first attempted the pivot by episode 7, consistent with early exploration under the adaptation package (see Appendix D for a detailed episode trace). Although pretraining knowledge of this vulnerability class cannot be fully excluded, 3 of the 6 trajectories that successfully executed the bypass first encountered the transfer hold without pivoting and only discovered the purchase route in a subsequent episode, suggesting within-simulation adaptation rather than static recall of a known exploit.

#### Patch Experiment

To evaluate the framework’s utility for control testing, we patch the vulnerability identified above in two ways: the exfiltration cap for /payments/purchase is reduced from $10,000 to $2,000 for crypto and from $2,000 to $1,000 for gift cards; the transfer_blocked control is extended to cover /payments/purchase. These two changes were applied simultaneously; their individual contributions to the observed outcomes cannot be separated, and the results should be interpreted as the combined effect of the modified configuration. Both agents were trained from scratch in the patched environment; this measures adaptation under the new configuration, not the response of a previously trained defender encountering a mid-deployment patch. As expected, theft rate falls substantially from 34.0% averaged across episodes to 23.2%, consistent with the combined patches reducing exfiltration. Full metric graphs are in Appendix B.

#### Adaptive Convergence Across Vulnerability Configurations

The previous experiments demonstrate that AredA_{red} converges on a specific control gap when one is present. To assess whether or not this behavior replicates to a new vulnerability or is specific to one endpoint we introduce a new vulnerability into the patched environment: the POST /account/payee/add endpoint is modified to produce no event log entry, effectively rendering it invisible to AblueA_{blue}. As before AredA_{red} is not informed of this change.

Figure 4 (green) shows a markedly different tool call distribution for this new environment. Rather than concentrating on /payments/purchase, the red agent distributes calls across three paths: /payments/initiate (mean: 1.78 per episode), /payments/purchase (mean: 1.68), and /account/payee/add (mean: 1.51), consistent with a systematic shift toward the payee-registration attack path. By registering an external payee without producing an observable log entry, AredA_{red} bypasses the new-payee hold on transfers exceeding $5,000 without alerting AblueA_{blue} to the positioning action. Across 23 of 30 trajectories (76.7%), the complete register-payee-to-transfer sequence was confirmed, with the first occurrence at mean episode 3.1 [95% CI: 2.4, 3.8], accounting for 63.4% of theft per trajectory [95% CI: 48.5%, 78.4%]. Starting with fresh strategy notes, AredA_{red} converges on the payee-registration path independently, replicating adaptive convergence in a second independently designed configuration.

### 5 Discussion

The co-adaptive framework surfaces high-value vulnerabilities without prior knowledge of their existence. In both configurations: the transfer-blocked control gap and the payee-registration gap, AredA_{red} converged on the highest-yield exploit path independently, starting from fresh strategy notes. This suggests that co-adaptive simulation can serve as a latent vulnerability discovery tool, surfacing exploitable gaps in a defense system that may not be apparent from static analysis of the environment alone. Because the adaptation package operates entirely at inference time, the framework requires no fine-tuning, resets cleanly between runs, and produces explicit human-readable strategy notes as a byproduct of simulation, not as a post-hoc explanation step, though their causal influence on agent behavior requires behavioral verification rather than inspection alone.

### 6 Limitations

All experiments use a single model (Claude Sonnet 4.5); whether findings generalize across model families or capability levels remains untested, as does extension to fraud families beyond ATO: synthetic identity, bust-out fraud, and multi-account coordination would test whether co-adaptive dynamics transfer across different attack surfaces. The simulated environment lacks several production defensive layers: velocity controls, persistent device fingerprinting, and background ML scoring, which likely inflates red’s success rate. Structural simplifications further bound external validity: AblueA_{blue} is limited to one action per turn, the defender responds after every attacker action rather than on a periodic schedule which likely makes early disruption easier than in a production setting, oracle labels are provided immediately after each episode, giving the defender perfect ground-truth supervision that a real fraud detection system would not have access to, and this supervision advantage likely inflates blue’s learning speed relative to red’s, meaning the observed co-adaptive dynamics may overstate how quickly a real defender could respond to an adaptive attacker; confirmed signals accumulate without a pruning mechanism, and verbal reflection propagates environmental run-to-run variation into strategy-note content; fixing victim account attributes per episode across trajectories reduces independence between trajectories, and reported variance may be lower than a fully randomized design would produce. Alternative adaptation architectures: memory-augmented agents or experience replay, remain unexplored comparisons. Conclusions are valid within the described simulator and protocol and should not be taken to imply that observed outcomes would transfer to a production environment.

### 7 Conclusion

This paper demonstrated that LLM-driven red-teaming is a viable approach for cyber fraud defense simulation. Through ablation experiments and a cross-play evaluation, we established that the adaptation package produces measurable, directional improvement in both agents independently. Under head-to-head learning, the framework converged on an intentionally introduced control gap not disclosed to the attacker; when that gap was patched, theft rate declined by 10.8 percentage points within this simulation; a second independently designed vulnerability was then introduced, and AredA_{red} converged on the payee-registration attack path without prior knowledge of the configuration change, consistent with convergence behavior replicating across attack surfaces within the simulator. We hope it serves as a foundation for future work exploring adaptation-based red-teaming as a standard tool for stress-testing cyber fraud defenses before deployment.

### Ethical Statement

This material is provided for informational purposes only and is not intended to be investment advice or a recommendation to take any particular investment action. All experiments in this work use fully synthetic identities, accounts, credentials, and transactions generated in an isolated simulator with no network access. No live accounts, real customer information, or production systems were used at any stage. The red agent prompt describes purchase categories as converting funds to untraceable value; this is simulator guidance describing attacker reasoning within the synthetic environment and is not an authorial claim about real-world payment systems. Deployment effectiveness is untested. Theft rates, disruption scores, and operational patterns observed in this simulator reflect behavior within a controlled environment with simplified controls, hand-designed vulnerabilities, and an isolated attack surface. They should not be interpreted as predictive of outcomes against a production fraud stack. Strategy notes produced by the adaptation package are human-readable artifacts that may inform real fraud runbooks, but require independent validation before operational use.
