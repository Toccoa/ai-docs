# 原文存档｜Personal AI Agents in Ride-Hailing Markets: Alignment, Autonomy, and the Price of Anarchy

> 来源：arXiv 2612.41029　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41029
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Personal AI agents can accept or reject ride requests for drivers. We study a ride-hailing market in which each order is offered to one idle driver and is lost if rejected, so that rejections reduce the offers other drivers receive. A driver’s agent weighs the driver’s and the platform’s utilities (its alignment) and decides a share of offers without confirmation (its autonomy). With a proportional commission, welfare is single-peaked in alignment, and the agent that maximizes drivers’ earnings is not fully loyal, although each driver prefers a loyal one. When agents reject orders that people would accept and are at least as selective as a planner, more autonomy lowers welfare and rider surplus, and adopting an agent pays for each driver but lowers the earnings of the fleet. Under other pay rules, drivers and the platform rank orders differently, and alignment decides which orders are rejected. In New York, where pay follows a regulated per-mile and per-minute rule, fully autonomous driver-aligned agents lose 3–15% of first-best welfare and cut fleet earnings by 3–7%; agents that serve the platform’s margin for one driver lose 21–40%, because that margin is negative on 16% of trips. With a proportional commission, both losses would be about 8%. If pickups shorten as more drivers are idle, the losses fall slightly. When rejected orders reach other drivers with different pickup times, the loss of driver-aligned agents almost disappears if riders wait.

#### Keywords:

### 1 Introduction

Drivers on ride-hailing platforms decide, offer by offer, whether to accept a trip. A driver who declines a request may receive a better offer, and in most markets the driver weighs this in a few seconds, with limited attention and a rough sense of which trips pay. Two developments are changing how this decision is made. First, platforms now disclose more about each order before acceptance, such as the pickup location and the destination, and drivers use that information to select more profitable trips [Wang et al., 2019]. Second, general-purpose AI agents can act on a person’s behalf: they read the offer, estimate its value, compare it with the value of waiting, and accept or reject without the person’s confirmation. Recent simulations already populate ride-hailing markets with self-interested language-model driver agents [Wang and Fielbaum, 2026], and the economics and computer science literatures have begun to ask how delegated agents change markets in general [Shahidi et al., 2025, Immorlica et al., 2024, Sukiasyan, 2026].

A personal agent that accepts or rejects ride requests raises two questions that do not arise with human drivers. The first is whose objective the agent pursues. An agent supplied by a third party may serve the driver alone, an agent supplied by the platform may serve the platform, and many designs will mix the two. We index this by an alignment parameter λ∈[0,1][0,1], so that the agent maximizes λ​U~H+(1−λ)​U~P{U}\_{H}+(1-){U}\_{P}, where U~H{U}\_{H} and U~P{U}\_{P} are the normalized utilities of the driver and the platform. The second question is how much decision authority the driver delegates. We index this by an autonomy parameter δ∈[0,1][0,1], the share of offers that the agent decides without the driver’s confirmation. A third ingredient is the information structure: what the decision maker observes about an order before it accepts.

This paper builds an equilibrium model of a ride-hailing market in which drivers delegate acceptance decisions to such agents, and asks how alignment, autonomy, and information shape efficiency. The model is deliberately stylized. A fleet of drivers serves a stream of orders; each order is offered to one idle driver and is lost if rejected; orders differ in fare; and an agent, unlike a human, accepts an order only if its value exceeds the option value of staying idle. That option value is an equilibrium object: when other drivers reject more, there are more idle drivers, each receives fewer offers, and waiting is worth less. The resulting acceptance externality is the source of the efficiency loss we study. A driver who rejects an order does not bear the lost surplus of the rider or the lost commission of the platform, and, when supply is slack, the time the driver saves by waiting has no social value in the base model because other idle drivers could have served the next order anyway. When a larger idle pool shortens pickups [Castillo et al., 2025], waiting does have social value, but in New York data it is worth far less than the orders that selective agents give up (Section 7.8). Romanyuk and Smolin [2019] identify this cream-skimming externality in a matching market with the same dispatch structure and show that a platform can contain it by withholding information, and Chu et al. [2018] show, for a platform that broadcasts trip information to taxi drivers, that it can lower drivers’ earnings, most of all when demand is close to capacity, and that a routing rule can remove it. We study it when the decision is delegated to an agent whose objective and authority are design choices.

Riders can delegate as well. A rider’s agent can look at the assigned driver and the pickup time, cancel a poor match, and request again. Each cancellation costs a driver time and money, and the agents on the two sides react to each other: a selective driver agent makes a new request riskier for the rider’s agent, while frequent cancellations make driver agents more selective. We therefore extend the model to agents on both sides, each with its own alignment and autonomy.

#### Contributions

The over-rejection mechanism, the uniqueness of the equilibrium for fully informed decision makers, and the collective loss to drivers are known from Romanyuk and Smolin [2019] and Chu et al. [2018]. A fully autonomous agent with a given alignment behaves like a fully informed driver with a different cost, so these results apply to it directly. We study what delegation adds: whom the agent serves, how delegating individual offers differs from adoption by a subset of drivers, the exact condition for an equilibrium when agents and people share decisions, and how riders’ agents and re-offers interact with it. The paper makes four contributions.

1. 
A model of delegated acceptance. We formulate a stationary equilibrium model in which drivers delegate accept-or-reject decisions to personal AI agents indexed by alignment λ and autonomy δ, under a general information structure. We distinguish agents that act for one driver each from a platform that coordinates all of them, extend the model to orders that differ in length and pay, to riders whose agents cancel matches and request again, and to rejected orders that are offered to other drivers.

2. 
Shared decisions, alignment, and adoption. When agents and people share decisions, an equilibrium exists if and only if a load condition holds that has no counterpart with full autonomy, and it is then unique. With a commission proportional to the fare, alignment acts through a single reservation value, welfare is single-peaked in alignment, and the welfare-maximizing and driver-optimal alignments satisfy 0≤λ∗≤λD<10≤\^{*}≤\_{D}<1, although each driver, choosing alone, prefers a fully loyal agent. When agents reject orders that people would accept and are at least as selective as the planner, more autonomy lowers welfare and rider surplus, and loyal agents also lower their own drivers’ earnings. Adopting an agent pays for each driver while universal adoption lowers the earnings of the fleet. All of these effects vanish when values are concentrated or load is low enough that agents reject nothing, a condition we give in closed form. Disclosure lowers welfare exactly when the orders it leads agents to reject carry positive social value in aggregate. When pay is not proportional to the fare, drivers and the platform rank orders differently and the ordering of alignments can reverse.

3. 
Evidence from New York. In trip records with recorded driver pay, which follows a regulated per-mile and per-minute rule, fully autonomous driver-aligned agents reject 10–19% of orders and lose 3–15% of first-best welfare across our inputs, and universal adoption cuts fleet earnings by 3–7%. Agents that serve the platform’s margin for one driver lose 21–40%, because the margin is negative on 16% of trips, and welfare is highest at an alignment between 0.80 and 0.95. A commission proportional to the fare would make the two designs alike, at a loss of about 8% with baseline inputs. The pay rule therefore matters more for the loss than alignment does. When pickup times fall with the number of idle drivers, the losses shrink slightly at New York’s load and the first best still serves almost every order; at higher loads, if unassisted drivers keep the observed acceptance rule, selective agents keep pickups short where those drivers cannot.

4. 
Extensions and levers. Rider agents that cancel and request again shift surplus from drivers to riders, and a fee paid to the driver stops them. Offering rejected orders to other drivers leaves the equilibrium unchanged when every driver values an order alike and agents decide every offer. When pickup times differ across drivers, re-offers remove most of the loss of driver-aligned agents in New York as riders become patient, but not that of platform-aligned ones. On the driver side, a per-trip bonus combined with a rejection fee implements the efficient threshold, pay that is uniform per unit of time removes the incentive to reject, and both complement information design [Romanyuk and Smolin, 2019] and routing [Chu et al., 2018, Castro et al., 2021].

#### Organization

Section 2 reviews related work. Section 3 presents the model, Section 4 characterizes the equilibrium, Section 5 studies welfare and the price of anarchy, and Section 6 studies platform responses. Section 7 reports the numerical study and the calibration to New York, including pickup times that depend on the number of idle drivers, Section 8 adds personal agents on the rider side, Section 9 lets rejected orders be offered to other drivers, and Section 10 concludes. Proofs are in A and the numerical verification is documented in B.

### 2 Related literature

This paper connects five streams of work: equilibrium models of ride-hailing markets, studies of drivers’ acceptance decisions and the information platforms disclose, rider cancellations, AI agents in markets, and the efficiency of delegated decisions.

#### Equilibrium models of ride-hailing and taxi markets

Aggregate equilibrium models with matching frictions are standard in transportation research. Yang and Yang [2011] characterize taxi markets with search frictions through a meeting function, Zha et al. [2016] extend this approach to ride-sourcing platforms and study pricing, commission, and regulation, and Ke et al. [2020] add ride-pooling. Xu et al. [2020] show that matching idle drivers with distant riders bends the supply curve of e-hailing systems backward, and Castillo et al. [2025] show that the same “wild goose chase” can trap a market in a low-throughput state that surge pricing avoids. The operations literature studies how a platform prices and pays when drivers and riders respond strategically. Examples include wage and price setting with delay-sensitive customers and independent providers [Taylor, 2018], coordinating supply and demand with impatient customers [Bai et al., 2019], spatial price discrimination [Bimpikis et al., 2019], demand-side admission control and supply-side repositioning control when strategic drivers choose whether to join and where to reposition [Afèche et al., 2023], and incentive-compatible pricing under which drivers prefer to accept every dispatch [Ma et al., 2022, Garg and Nazerzadeh, 2022]. In these models the decision makers are people, or acceptance is assumed or induced by design. We add a decision maker whose objective mixes the driver’s and the platform’s and whose authority is partial, and we study how this design shapes the efficiency loss that individually rational rejections create through the offer rate and the pool of idle drivers.

#### Driver acceptance, cream skimming, and information disclosure

When a hailing app shows the destination before acceptance, taxi drivers in Beijing raise their hourly earnings mainly by selecting longer trips [Wang et al., 2019]. Stated-preference evidence shows that pickup time, guaranteed pay, and experience shape acceptance [Ashkrof et al., 2022], and agent-based simulations show that rejections lengthen waiting times and widen income inequality among drivers [Ashkrof et al., 2025]. A structural study of Singapore’s taxi market finds that switching from driver-accept to auto-accept dispatch raises both driver earnings and consumer surplus, despite the loss of the drivers’ private information [Zhang et al., 2026]; in our terms, this compares the two ends of the autonomy scale with the platform, not an agent, deciding. Several models study drivers who decline requests. Feng and Wang [2023] model strategic acceptance with a rejection penalty when supply exceeds demand, Zhao and Chen [2019] compare showing the destination before and after acceptance, Sun et al. [2020] compare a mode in which drivers choose among broadcast requests with one in which the platform assigns the nearest driver, and Yang et al. [2024] design menus of orders for drivers who may decline. At airport queues, drivers who see trip earnings cherry-pick, and randomizing the order in which declined trips move down the queue restores first-best throughput [Castro et al., 2021]. Platforms offer a rejected request to another driver: dispatch systems predict each driver’s probability of accepting an order [Zhang et al., 2017], recent work compares offering a request to one driver at a time with notifying several drivers at once when drivers may decline [Ekbatani et al., 2026], and drivers who accept the requests that others rejected end up with the trips that others skimmed off [Garg and Nazerzadeh, 2022, Cook et al., 2021]. Two papers are closest to ours. Chu et al. [2018] model a platform that broadcasts each request with its origin and destination to idle taxi drivers, with two rider types, equal service times, and riders who leave when no driver accepts. Drivers idle strategically for the more profitable riders, so that information lowers their equilibrium profit at intermediate load (their Proposition 5), most of all at a load of one (Proposition 6); a fee on profitable trips, informing only some drivers, or sending profitable requests to the driver idle for the shortest time restores the first best (Propositions 7–9). Their equilibrium is the two-type counterpart of our fully autonomous, driver-aligned corner without costs or commission. Romanyuk and Smolin [2019] study a matching market with the same structure. In their matching market, short-lived buyers contact a randomly chosen available seller, a rejected buyer leaves, and an accepted match occupies the seller for a fixed time, which is the dispatch structure we use. They prove that a steady-state equilibrium exists and is essentially unique for any information policy (their Proposition 1), that full disclosure leads to a market failure in which sellers cream-skim and reject too many requests, harming buyers and other sellers (Proposition 2), and that coarse information restores efficiency with homogeneous sellers (Theorem 1), while censorship policies are optimal for broad classes of heterogeneous sellers (Theorem 2). The over-rejection mechanism and the uniqueness argument in our driver-side analysis are therefore theirs. Their Proposition 1 allows sellers with heterogeneous payoffs, and a fully autonomous agent with alignment λ is a seller with payoff z−θλz-_, so for δ=1=1 our existence and uniqueness result is a special case of theirs. Our question is different. The decision maker in our model is an agent whose objective mixes the driver’s and the platform’s and who decides only a share of offers; the levers we study are alignment, autonomy, and transfers, with information held as one primitive; and we extend the analysis to agents on the rider side. On information, we compare only no and full disclosure and characterize when disclosure lowers welfare by the social value of the orders it leads agents to reject; their coarse policies can do better than both. Because a driver-aligned agent prices the option value of waiting exactly, it rejects more orders than a myopic driver would, so the disclosure problem can become more acute as acceptance is delegated.

#### Rider cancellations

Riders cancel confirmed orders. In Didi data from Shanghai, cancelled orders have longer pickup and ride distances than completed ones, and Wang et al. [2020] model the cancellation rate as a function of the pickup time, the chance of meeting a vacant taxi while waiting, and the platform’s penalty. In their numerical examples a moderate penalty raises platform profit, whereas social cost is lowest without a penalty, because a rider who cancels switches to a taxi, and compensating drivers for cancellations raises social cost. He et al. [2018] design pricing and cancellation penalties and compensation for a taxi-hailing platform in a network equilibrium with street hailing. Existing models treat cancellations as a behavioral response of riders. In our extension, cancellations come from riders’ agents that optimize, react to how likely drivers are to accept, and interact with driver agents through the offer rate. This interaction produces the cross-side effects of Section 8, and it yields a closed-form fee that removes cancellations regardless of the agents’ alignment and autonomy.

#### AI agents in markets

A fast-growing literature asks how delegated AI agents change market outcomes. Conceptual work discusses how cheaper search and negotiation by agents may change demand, supply, and market design, and whether agents are brought by users or run by platforms [Shahidi et al., 2025, Immorlica et al., 2024]. Theoretical work shows that delegates whose objective puts weight on welfare face an alignment–candor tradeoff in bilateral trade [Sukiasyan, 2026], that platforms choose between assistance and delegation modes for shopping agents [Guo et al., 2026], that agent-assisted search can lower consumer surplus when the market observes aggregate feedback [Lucier et al., 2026], and that private delegation can create externalities that call for corrective fees [Hasan, 2025]. Simulation and experimental work shows that language-model agents in a marketplace are biased toward the first option they see and lose welfare as markets grow [Bansal et al., 2025], and that personal agents can steer their own users toward more expensive choices [Priyanshu et al., 2026], so alignment with the user cannot be taken for granted. In mobility, Wang and Fielbaum [2026] simulate self-interested language-model driver agents and find that, under one of the two rebalancing policies they study, their gains come largely at the expense of compliant drivers. Our contribution relative to this stream is an analytical equilibrium model of a transportation market with matching externalities, in which alignment and autonomy are continuous design parameters on both sides of the market, with characterizations of the efficient alignment and of the platform instruments that restore the first best.

#### Delegation, alignment, and the price of anarchy

The price of anarchy measures the efficiency loss of equilibrium [Koutsoupias and Papadimitriou, 1999, Roughgarden and Tardos, 2002]. Delegation games separate the alignment and the capability of agents and bound the resulting welfare loss [Sourbut et al., 2024]; users may misreport their preferences to their own learning agents [Kolumbus and Nisan, 2022]; autobidding equilibria lose at most half of the optimal value [Aggarwal et al., 2019]; reliance on a common algorithm can lower welfare [Kleinberg and Raghavan, 2021], with a price of anarchy of at most two in a matching-market version [Kleinberg et al., 2026]; and pricing algorithms can learn to collude [Calvano et al., 2020]. These results bound the loss in general games or in auctions. We instead derive the loss in a specific transportation market, show that, with a proportional commission, it is single-troughed in alignment and vanishes as capacity becomes scarce when values are bounded, and decompose it into an alignment wedge and a coordination wedge. Our acceptance externality is closest in spirit to the classic result that self-interested decisions to join a queue are inefficient and can be corrected by a toll [Naor, 1969, Hassin and Haviv, 2003]. Here the decisions are rejections by servers rather than arrivals of customers, and the toll becomes a bonus–fee scheme.

### 3 Model

#### 3.1 Market and dispatch

A continuum of drivers of mass one serves ride requests (orders). At any time a driver is idle or busy. Orders arrive as a deterministic flow at rate ρ>0>0 per unit of driver time; we call ρ the load. Each order is offered to one idle driver chosen uniformly at random. If the driver accepts, the driver becomes busy for a random service time with mean one (the unit of time), which covers pickup and the trip, and is idle again afterwards. If the driver rejects, the order is lost: the rider turns to an outside option whose value is normalized to zero. This dispatch structure, with random assignment to an idle provider and a single attempt per request, is that of the matching market in Romanyuk and Smolin [2019].11
 1
 
 
 
 Section 9 lets rejected orders be offered to other drivers. The mean service time is one for every order, whatever its value; Section 4.4 relaxes this. Idle drivers receive offers as Poisson streams whose values are independent draws, which is what the renewal argument of Section 4 uses. We study stationary outcomes, in which the mass of idle drivers I∈(0,1]I(0,1] is constant. Each idle driver then receives offers at rate

| μ=ρ/I.=/I. |
| (1) |
This fluid description treats the matching friction through the idle pool only. Section 7.8 lets pickup times depend on the number of idle drivers in the calibrated market, the feedback behind the backward-bending supply of Xu et al. [2020] and the wild goose chase of Castillo et al. [2025].

#### 3.2 Orders and information

An order’s fare ϕ is random. Before the acceptance decision, the decision maker observes a signal about ϕ generated by the platform’s disclosure policy (for example, the destination, the fare, or nothing). Because all payoffs below are linear in the fare, only the posterior mean z=𝔼⁡[ϕ∣signal]z=[] matters. We call zz the order’s value and denote its distribution, induced by the prior and the disclosure policy, by GG, with survival function G¯=1−G{G}=1-G, density gg, mean mm, and support [z¯,z¯][{z},{z}] (z¯≤∞{z}≤fty). A more informative disclosure policy in Blackwell’s sense [Blackwell, 1953] induces a mean-preserving spread of GG; no disclosure induces a point mass at mm and full disclosure induces the prior. We write GιG_ when we index disclosure by ι∈[0,1][0,1]. We use the stop-loss transform

| Π⁡(t)=∫t∞(z−t)​𝑑G​(z)=∫t∞G¯​(u)​𝑑u,(t)=t\_{t}\^{fty}(z-t)dG(z)=t\_{t}\^{fty}{G}(u)du, |
| (2) |
which is convex and decreasing, with Π′​(t)=−G¯​(t)^(t)=-{G}(t).

#### Assumption 1.

GG is continuous with a density gg that is continuous and positive on the interior of its support, and m<∞m<fty.

#### 3.3 Payoffs and welfare

A completed order of value zz generates the following expected payoffs. The platform keeps a commission c​zcz, c∈(0,1)c(0,1), and attaches a private value β≥0≥ 0 to each completed trip (for example, market share), which we do not count in welfare. The driver receives (1−c)​z(1-c)z and bears a direct cost k≥0k≥ 0 per trip (fuel, wear, and the pickup drive). The rider obtains surplus s≥0s≥ 0 relative to the outside option. Fares are transfers, so the social value of a completed order of value zz is z+s−kz+s-k. Two fares will recur:

| θ1=k1−c,t∘=k−s.\_{1}={k}{1-c}, t^=k-s. |
| (3) |
An order covers the driver’s direct cost if and only if z≥θ1z≥\_{1}, and it has positive social value if and only if z>t∘z>t^. Note that t∘≤θ1t^≤\_{1}.

Let α⁡(z)∈[0,1] (z)[0,1] denote the probability that an offered order of value zz is accepted. In a stationary outcome every order is offered, so welfare, aggregate driver earnings, platform utility, and rider surplus per unit of time are

| W W |
| =ρ​∫α⁡(z)​(z+s−k)​𝑑G​(z),=(z)(z+s-k)dG(z), |
| D D |
| =ρ​∫α⁡(z)​((1−c)​z−k)​𝑑G​(z),=(z)((1-c)z-k)dG(z), |
| (4) |
| P P |
| =ρ​∫α⁡(z)​(c​z+β)​𝑑G​(z),=(z)(cz+)dG(z), |
| R R |
| =ρ​s​∫α⁡(z)​𝑑G​(z).=(z)dG(z). |
| (5) |
Until Section 8, riders complete every match that a driver accepts, so ss is the average surplus of a completed trip. Section 8 lets riders’ agents cancel matches.

#### 3.4 Human drivers and personal AI agents

#### Humans

A driver who decides without assistance accepts an order if and only if z≥tHz≥ t\_{H}, where tHt\_{H} is a fixed rule-of-thumb threshold.

#### Assumption 2.

tH≥θ1t\_{H}≥\_{1}: unassisted drivers never accept orders that do not cover their direct cost.

The leading case is tH=θ1t\_{H}=\_{1}, a myopic driver who accepts every order that covers its cost but does not price the option value of waiting. Assumption 2 also allows partially strategic humans with tH>θ1t\_{H}>\_{1}. What distinguishes the agent from the human in our model is that the agent computes the option value of waiting exactly and applies its rule without error.

#### Alignment

Each driver has a personal AI agent that maximizes the long-run average of

| UA=λ​U~H+(1−λ)​U~P,U~H=UH/U¯H,U~P=UP/U¯P,U\_{A}={U}\_{H}+(1-){U}\_{P},{U}\_{H}=U\_{H}/{U}\_{H},{U}\_{P}=U\_{P}/{U}\_{P}, |
| (6) |
where UHU\_{H} is the driver’s earnings rate, UPU\_{P} is the rate of platform utility generated by the driver’s trips, and U¯H,U¯P>0{U}\_{H},{U}\_{P}>0 are normalization constants (in the numerical study, their values in the market without agents). Since a single driver is negligible, the driver’s own trips are the only channel through which the agent’s choices affect the platform. With weights wH=λ/U¯Hw\_{H}=/{U}\_{H} and wP=(1−λ)/U¯Pw\_{P}=(1-)/{U}\_{P}, a completed order of value zz yields the agent the reward

| rλ​(z)=wH​((1−c)​z−k)+wP​(c​z+β)=aλ​(z−θλ),r_(z)=w\_{H}((1-c)z-k)+w\_{P}(cz+)=a_(z-_), |
| (7) |
with aλ=wH​(1−c)+wP​c>0a_=w\_{H}(1-c)+w\_{P}c>0 and the static reservation value

| θλ=wH​k−wP​βwH​(1−c)+wP​c._={w\_{H}k-w\_{P} }{w\_{H}(1-c)+w\_{P}c}. |
| (8) |
The scale aλa_ does not affect any decision, so the agent’s alignment enters the analysis only through θλ_. The value of λ that yields a given θλ_ depends on the normalization constants, so we report θλ_ alongside λ; every result below is a statement about θλ_.

#### Lemma 1.

θ0=−β/c\_{0}=-/c, θ1=k/(1−c)\_{1}=k/(1-c), and θλ≤θ1_≤\_{1} for all λ. If k​c+β⁡(1−c)>0kc+(1-c)>0, θλ_ is continuous and strictly increasing in λ.

#### Agents that act for one driver

The objective (6) counts the platform’s utility from the agent’s own driver only, so even a platform-aligned agent (λ=0=0) values its driver’s idle time as a source of future commission. A platform that runs the agents of all drivers would instead maximize its total utility PP and, as Section 4.5 shows, would not reject an order to keep a driver free for a better one when other drivers are idle. We call the first design an agent aligned with the platform and the second coordinated platform dispatch; when we write λ=0=0 without qualification, we mean the first.

#### Autonomy

Each offer is decided by the agent without confirmation with probability δ∈[0,1][0,1], independently of everything else, and by the human with probability 1−δ1-. The parameter δ can represent the share of decision classes delegated to the agent or the share of offers that arrive while the driver is not attending. It does not describe a fleet in which a share of drivers use agents: there, adopters are idle more often and receive more than their share of offers, and Proposition 4(iii) treats that case. The human ignores the agent when deciding, so the model does not capture a person who sees the agent’s recommendation and then confirms it. The agent’s policy is a measurable acceptance function x:z↦[0,1]x:z[0,1] applied to the offers it decides, so that an offered order of value zz is accepted with probability

| αx(z)=δx(z)+(1−δ) 1{z≥tH}.\_{x}(z)=(z)+(1-){1}\{z≥ t\_{H}\}. |
| (9) |

#### 3.5 Equilibrium

Under a threshold policy x(z)=𝟙{z≥t}x(z)={1}\{z≥ t\}, the acceptance probability of an offer and the expected surplus of accepted offers over the threshold are

| Q⁡(t) Q(t) |
| =∫αt​𝑑G=δ​G¯​(t)+(1−δ)​G¯​(tH),=t\_{t}dG={G}(t)+(1-){G}(t\_{H}), |
| (10) |
| N⁡(t) N(t) |
| =∫αt​(z)​(z−t)​𝑑G​(z)=δ​Π​(t)+(1−δ)​[Π⁡(tH)−(t−tH)​G¯​(tH)].=t\_{t}(z)(z-t)dG(z)=(t)+(1-)[(t\_{H})-(t-t\_{H}){G}(t\_{H})]. |
| (11) |
A driver is idle for an expected time 1/(μ​Q)1/( Q) between acceptances and then busy for one unit of time, so the stationary idle share of drivers is 1/(1+μ​Q)1/(1+ Q). With every driver using threshold tt, I=1/(1+μ​Q​(t))I=1/(1+ Q(t)) and μ=ρ/I=/I give

| I=1−ρ​Q​(t),μ⁡(t)=ρ1−ρ​Q​(t).I=1-(t),(t)={1-(t)}. |
| (12) |

#### Definition 1 (Equilibrium).

A stationary equilibrium is a threshold tt such that (i) ρ​Q​(t)<1 Q(t)<1, and (ii) given the offer rate μ⁡(t)(t) in (12), the threshold policy at tt maximizes the agent’s long-run average objective (6) among all acceptance functions.

Policies that differ only on a set of orders of probability zero lead to the same outcomes, and we identify them. When several thresholds lead to the same actions, for example when all lie below the support of GG, we select the one given by Lemma 2.

To ensure that the market does not saturate when humans decide part of the offers, we assume:

#### Assumption 3.

θλ<z¯_<{z}, and either δ=1=1 or ρ​G¯​(tH)<1{G}(t\_{H})<1.

The second condition says that the market without agents does not saturate. It is stronger than needed: Theorem 1 gives the exact condition.

Finally, we compare equilibrium with the first best, in which a planner chooses the acceptance function directly to maximize WW subject to the stationarity condition ρ​∫α​𝑑G≤1≤ 1. The planner accepts the most valuable orders up to capacity: the first-best threshold is max⁡{t∘,t¯1}\{t^,{t}\_{1}\}, where ρ​G¯​(t¯1)=1{G}({t}\_{1})=1 (and t¯1=−∞{t}\_{1}=-fty if ρ≤1≤ 1). The planner’s constraint allows zero idle mass, which no stationary equilibrium reaches; we read it as the limit of stationary outcomes with a vanishing idle share. We write W∘W^ for first-best welfare and define the price of anarchy as

| PoA⁡(λ,δ)=W∘/WE​(λ,δ),PoA(,)=W^/W\^{E}(,), |
| (13) |
where WEW\^{E} is equilibrium welfare. The ratio is meaningful only when WE>0W\^{E}>0, which we assume whenever we use it; the share of first-best welfare lost is 1−1/PoA1-1/PoA. We call capacity slack if ρ​G¯​(t∘)<1{G}(t^)<1, in which case the first-best threshold is t∘t^.

Table 1 summarizes the notation.

Table 1: Notation.

| Symbol |
| Meaning |
| ρ |
| Load: order arrival rate per unit of driver time (mean service time is one) |
| zz, GG, Π |
| Posterior-mean fare of an order, its distribution, and its stop-loss transform (2) |
| cc, kk, ss, β |
| Commission rate, driver’s direct cost per trip, rider surplus per trip, platform’s private value per trip |
| θ1=k/(1−c)\_{1}=k/(1-c), t∘=k−st^=k-s |
| Driver’s break-even fare; socially efficient threshold |
| tHt\_{H} |
| Threshold used by unassisted drivers, tH≥θ1t\_{H}≥\_{1} |
| λ, θλ_ |
| Alignment of the agent; its static reservation value (8) |
| δ |
| Autonomy: share of offers decided by the agent without confirmation |
| QQ, NN, μ, II |
| Acceptance probability (10), surplus over threshold (11), offer rate and idle mass (12) |
| tEt\^{E}, Φ |
| Equilibrium threshold and the function whose root it is (16) |
| WW, DD, PP, RR |
| Welfare, aggregate driver earnings, platform utility, rider surplus (4)–(5) |
| S⁡(t)S(t) |
| ∫t∞(z+s−k)​𝑑G​(z)t\_{t}\^{fty}(z+s-k)dG(z), welfare per unit of load when all decisions use threshold tt |

### 4 Equilibrium

#### 4.1 The agent’s problem

Fix the offer rate μ. Every return to the idle state is a regeneration point, so by the renewal-reward theorem the long-run average objective of an acceptance function xx equals aλ​Γ​(x)a_(x), where

| Γ⁡(x)=μ​∫αx​(z)​(z−θλ)​𝑑G​(z)1+μ​∫αx​𝑑G.(x)={\_{x}(z)(z-_)dG(z)}{1+\_{x}dG}. |
| (14) |
The numerator is the reward rate while idle and the denominator converts it into a rate per unit of total time.

#### Lemma 2 (Best response).

Let Assumptions 1–2 hold, θλ<z¯_<{z}, and δ>0>0. For every μ>0>0, the policies that maximize (14) coincide almost everywhere with the threshold policy at t∗​(μ)t\^{*}(), the unique solution of

| t−θλ=μ​N​(t).t-_=(t). |
| (15) |
The maximal value is Γ∗=t∗​(μ)−θλ>0\^{*}=t\^{*}()-_>0, and t∗​(μ)t\^{*}() is continuous and strictly increasing in μ.

Equation (15) says that the agent accepts an order exactly when its reward exceeds the opportunity cost of the time it takes, Γ∗\^{*}, which is the agent’s own average reward rate. A human with the myopic threshold tH=θ1t\_{H}=\_{1} ignores this opportunity cost. The agent’s threshold exceeds its static reservation value θλ_ by Γ∗>0\^{*}>0, and the gap grows with the offer rate. Threshold rules of this kind also arise for sellers facing Poisson requests in Romanyuk and Smolin [2019, Lemma 2] and for a single driver facing exogenous trip requests in Garg and Nazerzadeh [2022, Theorem 1].

#### 4.2 Existence and uniqueness

Combining (12) and (15), a threshold tt is an equilibrium if and only if it is a root of

| Φ⁡(t)=(t−θλ)​(1−ρ​Q​(t))−ρ​N​(t)(t)=(t-_)(1-(t))-(t) |
| (16) |
on the admissible set 𝒯={t>θλ:ρ​Q​(t)<1}T=\{t>_:\ Q(t)<1\}, on which the idle mass is positive.

#### Theorem 1 (Existence, uniqueness, and characterization).

Let Assumptions 1–2 hold, θλ<z¯_<{z}, and δ>0>0.

(i) 
Φ has exactly one root t†t^ on (θλ,∞)(_,fty), and

| Φ′​(t)=1+ρ​δ​(t−θλ)​g​(t)≥1on ​(θλ,∞).^(t)=1+(t-_)g(t)≥ 1 (_,fty). |
| (17) |
(ii) 
Let tN=sup{t:N⁡(t)>0}t\_{N}=\{t:N(t)>0\}, so that tN=z¯t\_{N}={z} if δ=1=1. An equilibrium exists if and only if ρ​Q​(tN)<1(t\_{N})<1. It is then unique, its threshold is tE=t†t\^{E}=t^, all drivers use it, and the idle mass is 1−ρ​Q​(tE)>01- Q(t\^{E})>0.

(iii) 
Under Assumption 3, ρ​Q​(tN)<1(t\_{N})<1, so the unique equilibrium exists.

Theorem 1 rules out multiple equilibria. For δ=1=1 it is a special case of Romanyuk and Smolin [2019, Proposition 1], who prove existence and uniqueness for any information policy and heterogeneous sellers; a fully autonomous agent is a seller with payoff z−θλz-_. The new elements are the mix of human and agent decisions and the closed-form slope (17). When agents reject more, the idle pool grows and offers per driver fall, which lowers the opportunity cost of time and pushes thresholds down. This feedback is stabilizing, and (17) shows that it never reverses the sign of Φ′^. Shared decisions, however, create a way for the market to saturate that has no counterpart with full autonomy. The human part of N⁡(t)N(t) counts orders that humans accept below the agent’s threshold, whose value to the agent is negative, so the agent’s threshold never exceeds tNt\_{N}, whatever the offer rate. If at tNt\_{N} drivers would have to be busy more than all of the time, no stationary equilibrium exists. With values uniform on [0,1][0,1], λ=1=1, tH=θ1=0.4t\_{H}=\_{1}=0.4, δ=0.5=0.5, and ρ=3=3, for example, the human part alone keeps drivers busy 90% of the time, yet ρ​Q​(tN)>1 Q(t\_{N})>1 and the market saturates. Assumption 3 rules this out by requiring that the market without agents does not saturate. When δ=0=0 the agent decides nothing, and we define tEt\^{E} as the root of Φ, the threshold the agent would apply to a decision it was given; this threshold is the limit of tEt\^{E} as δ↓0 0 and matters for the deviation analysis of Section 5.3.

#### Example 1 (Uniform values).

Let GG be uniform on [0,1][0,1] and δ=1=1. Then Π⁡(t)=(1−t)2/2(t)=(1-t)\^{2}/2, G¯​(t)=1−t{G}(t)=1-t, and Φ⁡(t)=0(t)=0 is a quadratic in u=1−tu=1-t, whose admissible root is

| tE=1−1+ρ⁡(1−θλ)−(1+ρ⁡(1−θλ))2−2​ρ​(1−θλ)ρt\^{E}=1-{1+(1-_)-{(1+(1-_))\^{2}-2(1-_)} } |
| (18) |
whenever the right-hand side lies in [0,1)[0,1). For ρ=0.8=0.8 and the driver-aligned agent with θ1=0.4\_{1}=0.4, tE=0.537t\^{E}=0.537: the agent rejects more than half of all orders, although every order above 0.40.4 covers the driver’s cost.

#### Lemma 3 (When agents reject nothing).

Let ρ<1<1, tH≤z¯t\_{H}≤{z}, and θλ<z¯_<{z}. Agents accept every order (tE≤z¯t\^{E}≤{z}) if and only if

| θλ+ρ⁡(m−θλ)≤z¯._+(m-_)≤{z}. |
| (19) |
In that case every order is served, and the outcome does not depend on λ or δ.

Delegation is therefore harmless when order values are concentrated, so that the lowest order is close to the mean, or when load is low, so that waiting is worth little. With values uniform on [0.8,1.2][0.8,1.2], ρ=0.5=0.5, c=0.25c=0.25, and k=0.3k=0.3, for example, even the driver-aligned agent accepts every order. Every strict comparison below requires agents to reject orders that people would accept, and we state the condition each time in the form G⁡(tE)>G⁡(tH)G(t\^{E})>G(t\_{H}), which is a condition on primitives through Lemma 3 and Theorem 1.

#### 4.3 Comparative statics

#### Proposition 1 (Comparative statics).

Under the conditions of Theorem 1:

(i) 
∂tE/∂θλ=(1−ρ​Q)/Φ′∈(0,1] t\^{E}/_=(1- Q)/^(0,1]; hence, under Lemma 1, tEt\^{E} is strictly increasing in λ.

(ii) 
∂tE/∂ρ=[(tE−θλ)​Q+N]/Φ′>0 t\^{E}/=[(t\^{E}-_)Q+N]/^>0.

(iii) 
∂tE/∂δ=−ρ∫tHtE(z−θλ)dG(z)/Φ′ t\^{E}/=-\_{t\_{H} }\^{t\^{E} }(z-_)dG(z)/^, where the integral is signed. Hence tEt\^{E} moves toward tHt\_{H} as δ grows.

(iv) 
The sign of tE−tHt\^{E}-t\_{H} does not depend on δ. Agents over-reject relative to humans (tE>tHt\^{E}>t\_{H} for all δ) if and only if

| (tH−θλ)​(1−ρ​G¯​(tH))<ρ​Π​(tH).(t\_{H}-_)(1-{G}(t\_{H}))<(t\_{H}). |
| (20) |
For the driver-aligned agent and myopic humans (λ=1=1, tH=θ1t\_{H}=\_{1}), (20) always holds.

When autonomy rises and agents are more selective than people, more drivers are idle, each receives fewer offers, and the option value of waiting falls, so each agent becomes less selective (part (iii)); when agents are less selective than people, the movement is reversed. Autonomy is therefore partly self-correcting, although Section 5 shows that the correction is never complete. Part (iv) gives a condition that can be checked from primitives: the left side is the agent’s static reason to accept an order at the human threshold and the right side is its option value of waiting in the market without agents.

#### 4.4 Orders that differ in length and pay

So far every order takes one unit of time on average and the driver receives a fixed share of its fare. In practice longer trips pay more, and pay rules need not be proportional to the fare. Let an order now carry a duration x>0x>0, with 𝔼⁡[x]=1[x]=1, a net payoff to the driver rDr\^{D} (pay minus direct cost), a utility to the platform rPr\^{P}, and a social value ww (fare plus rider surplus minus direct cost), all observed before the decision, and let idle drivers receive offers as before. An agent with alignment λ values an order at rλ=wH​rD+wP​rPr_=w\_{H}r\^{D}+w\_{P}r\^{P}. Write α for the acceptance probability of an order and Γ for the agent’s reward per unit of time.

#### Proposition 2 (Orders of different lengths and pay).

Let 𝔼⁡|rλ|<∞|r_|<fty, Pr⁡(rλ>0)>0(r_>0)>0, and let rλ/xr_/x have a continuous distribution.

(i) 
Let δ=1=1. In the unique equilibrium, agents accept an order if and only if rλ≥Γ​xr_≥ x, where Γ>0>0 is the unique positive root of

| Γ=ρ𝔼[rλ 1{rλ≥Γx}],=[r\_{1}\{r_≥ x\}], |
| (21) |
and the idle mass 1−ρ𝔼[x 1{rλ≥Γx}]1-[x{1}\{r_≥ x\}] is positive.

(ii) 
Suppose that pay, cost, rider surplus, and the platform’s private value are proportional to duration: with z=ϕ/xz=/x the fare per unit of time, rD=x⁡((1−c)​z−k)r\^{D}=x((1-c)z-k), rP=x⁡(c​z+β)r\^{P}=x(cz+), and w=x⁡(z+s−k)w=x(z+s-k), and humans accept if and only if z≥tHz≥ t\_{H}. Then for every δ the equilibrium, welfare, driver earnings, platform utility, and the first best coincide with those of the model of Sections 3–4 in which GG is replaced by the duration-weighted distribution G~(A)=𝔼[x 1{z∈A}]{G}(A)=[x{1}\{z A\}]. All results of this paper then apply with G~{G}.

(iii) 
Otherwise rDr\^{D} and rPr\^{P} can rank orders differently, so that agents with different alignments reject different orders rather than nested sets, and the ordering (24) below need not hold.

Part (ii) shows when the base model is the right one: alignment is one-dimensional when pay, costs, and values scale with the time an order takes. The value distribution is then that of the fare per unit of time, weighted by duration, because a long trip occupies a driver for longer and is offered as often as a short one. Part (iii) is not a technicality. In New York, drivers are paid by the mile and the minute while riders pay a fare set by the platform, and on 16% of trips the driver received more than the fare (Section 7.7).

#### 4.5 Coordinated platform dispatch

An agent aligned with the platform counts the platform’s utility from its own driver’s trips and prices its driver’s idle time accordingly. A platform that controls the agents of all drivers maximizes its total utility PP in (5) subject to ρ​∫α​𝑑G≤1≤ 1. Like the planner, it accepts the most valuable orders up to capacity: its threshold is max⁡{θ0,t¯1}\{\_{0},{t}\_{1}\}, where ρ​G¯​(t¯1)=1{G}({t}\_{1})=1. Under slack capacity it therefore accepts every order with c​z+β≥0cz+≥ 0, which with a proportional commission means every order. Coordinated dispatch thus removes the coordination wedge of Section 5.4 but keeps the platform’s view of which orders are worth serving. When the commission is a fixed share of the fare and θ0<t∘\_{0}<t^, it accepts orders that the planner would reject. In the illustrative baseline of Section 7 it accepts every order and gives a price of anarchy of 1.125, worse than the 1.001 of agents aligned with the platform, which reject some low orders. In the calibrated market, where every order is worth serving and pay is proportional, it attains the first best; with recorded pay it rejects the 16% of trips on which its margin is negative (Section 7.7). The comparison between agents aligned with the platform and coordinated dispatch therefore depends on the market, and statements about λ=0=0 below concern the agents.

### 5 Welfare and the price of anarchy

In equilibrium the acceptance function is α(z)=δ𝟙{z≥tE}+(1−δ)𝟙{z≥tH}(z)={1}\{z≥ t\^{E}\}+(1-){1}\{z≥ t\_{H}\}. For any per-trip value that is affine in zz with unit slope, vκ​(z)=z−κv_(z)=z-, define the aggregate

| Vκ=ρ⁡[δ​∫tE∞(z−κ)​𝑑G+(1−δ)​∫tH∞(z−κ)​𝑑G].V_=[\_{t\^{E} }\^{fty}(z-)dG+(1-)t\_{t\_{H} }\^{fty}(z-)dG]. |
| (22) |
Welfare is VκV_ with κ=t∘=t^, driver earnings are (1−c)​Vκ(1-c)V_ with κ=θ1=\_{1}, platform utility is c​VκcV_ with κ=θ0=−β/c=\_{0}=-/c, and rider surplus is the limit of Vκ/|κ|V_/|| as κ→−∞-fty, scaled by ss. Each stakeholder therefore evaluates the agent threshold by a single number κ: if all decisions used threshold tt, it would prefer t=κt= under slack capacity. In this sense

| θ0≤θ1,t∘≤θ1,and riders prefer ​t=−∞,\_{0}≤\_{1}, t^≤\_{1}, riders prefer t=-fty, |
| (23) |
so drivers want agents to accept the least and riders the most. The platform wants agents to accept more than the planner does if θ0≤t∘\_{0}≤ t^, that is, if s≤k+β/cs≤ k+/c; otherwise, as in the calibrated market of Section 7.7, the planner wants agents to accept more than the platform does.

#### 5.1 Alignment

#### Theorem 2 (Alignment).

Let the conditions of Theorem 1 hold, δ>0>0, and k​c+β⁡(1−c)>0kc+(1-c)>0. For each κ, VκV_ is weakly single-peaked in λ (non-decreasing, then non-increasing), maximized at λκ=0^=0 if tE​(0)≥κt\^{E}(0)≥, at the unique λ with tE​(λ)=κt\^{E}()= if tE​(0)<κ<tE​(1)t\^{E}(0)<<t\^{E}(1), and at λκ=1^=1 otherwise. Consequently:

(i) 
The platform-optimal and rider-optimal alignments are λP=λR=0\_{P}=\_{R}=0, and the welfare-maximizing alignment λ∗\^{*} and the driver-optimal alignment λD\_{D} satisfy

| λP=0≤λ∗≤λD≤1,\_{P}=0≤\^{*}≤\_{D}≤ 1, |
| (24) |
and λD<1\_{D}<1 if loyal agents reject orders that cover the driver’s cost, G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}).

(ii) 
Welfare is non-increasing in λ on [λ∗,1][\^{*},1], strictly where tE​(λ)t\^{E}() lies in the interior of the support, and the price of anarchy is weakly single-troughed in λ where equilibrium welfare is positive.

(iii) 
If capacity is slack and tE​(0,1)<t∘t\^{E}(0,1)<t^, then (λ∗,δ)=(λ∗,1)(\^{*},)=(\^{*},1) attains the first best: PoA⁡(λ∗,1)=1PoA(\^{*},1)=1. If G⁡(tH)>G⁡(t∘)G(t\_{H})>G(t^), then PoA⁡(λ,δ)>1PoA(,)>1 for every λ and every δ<1<1.

Two features of Theorem 2 deserve emphasis. First, λD<1\_{D}<1: drivers as a group earn more when their agents are partly aligned with the platform. A fully loyal agent maximizes its own driver’s earnings taking the offer rate as given, but every agent’s rejections lower the offer rate of all others; an agent that puts some weight on the platform’s volume internalizes part of this externality. This is the alignment counterpart of Romanyuk and Smolin [2019, Proposition 2], who show that under full disclosure a strategy profile that accepts more requests would make every seller and the buyers strictly better off; a partly platform-aligned agent is one way to reach such a profile without coordination among drivers. The statement concerns drivers as a group. By Lemma 2, at any offer rate a driver’s own earnings are highest with the loyal agent, so every driver who chooses an agent alone chooses λ=1=1; λD<1\_{D}<1 is what a drivers’ association, a regulator, or a provider that serves all drivers would choose. Second, the welfare-maximizing agent is more platform-aligned than the drivers would choose, because the planner also counts the rider surplus and the commission that a rejection destroys.

#### 5.2 Autonomy

#### Proposition 3 (Autonomy).

Let the conditions of Theorem 1 hold and let agents over-reject, i.e., (20) holds. Then for every κ≤θλ≤_, VκV_ is non-increasing in δ on [0,1][0,1], and strictly decreasing if agents reject orders that humans accept, G⁡(tE​(1))>G⁡(tH)G(t\^{E}(1))>G(t\_{H}). In particular, under this condition:

(i) 
if θλ≥t∘_≥ t^, welfare is strictly decreasing in autonomy;

(ii) 
if s>0s>0, rider surplus is strictly decreasing in autonomy;

(iii) 
if λ=1=1, the drivers’ aggregate earnings are strictly decreasing in autonomy.

The proof balances two effects. More autonomy replaces human decisions with the agent’s stricter rule, which lowers every stakeholder’s value directly; by Proposition 1(iii), it also lowers the agent’s threshold, which helps. The indirect effect is the product of a ratio x/(1+x)<1x/(1+x)<1, where x=ρ​δ​(tE−θλ)​g​(tE)x=(t\^{E}-_)g(t\^{E}), and a term that is bounded by the direct effect whenever κ≤θλ≤_. When agents under-reject relative to humans, or when θλ<t∘_<t^, autonomy can raise welfare; at λ=λ∗=\^{*} it raises welfare all the way to the first best (Theorem 2(iii)). The conditions matter. With values uniform on [0,1][0,1], ρ=0.95=0.95, c=0.1c=0.1, k=0.045k=0.045, s=0.01s=0.01, β=0.2=0.2, tH=0.05t\_{H}=0.05, and λ=0=0, agents over-reject, yet welfare and driver earnings rise slightly as δ goes from 0.70.7 to 11, because θ0<t∘\_{0}<t^ and λ<1<1. Over-rejection alone does not make autonomy harmful.

#### 5.3 Adoption: individually rational, collectively costly

Suppose now that drivers can switch their agent on or off.

#### Proposition 4 (Adoption dilemma).

Let tH=θ1t\_{H}=\_{1}, λ=1=1, capacity be slack at θ1\_{1} (ρ​G¯​(θ1)<1{G}(\_{1})<1), and loyal agents reject orders that cover the driver’s cost, G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}).

(i) 
In the market without agents, a single driver who switches on an agent with any autonomy δ>0>0 strictly increases that driver’s earnings.

(ii) 
If all drivers use agents with autonomy δ>0>0, aggregate driver earnings are strictly lower than in the market without agents, and they decrease in δ.

(iii) 
Suppose a share ω of drivers use fully autonomous agents (δ=1=1) and the rest decide themselves. The offer rate μ and the earnings of non-adopters are strictly decreasing in ω, and adopters earn strictly more than non-adopters for every ω∈[0,1)[0,1).

Adopting an agent is thus a dominant but self-defeating choice for drivers: each adopter gains partly at the expense of non-adopters, who receive fewer offers as adopters idle more, and the fleet as a whole loses. Part (ii) follows the logic of Romanyuk and Smolin [2019, Proposition 2]: drivers as a group lose from the cream skimming that each agent finds individually optimal. Chu et al. [2018, Proposition 5] show the same collective loss for drivers who receive trip information from the platform. Parts (i) and (iii) add the adoption decision and the mixed market of adopters and non-adopters, in which each driver decides whether to delegate. The result resembles the finding of Wang and Fielbaum [2026], under their reactive rebalancing policy, that the gains of self-interested AI drivers come largely at the expense of compliant drivers. In our illustrative baseline (Section 7) a single adopter earns 6.5% more than a human driver, while universal adoption lowers every driver’s earnings by 5.2%; in the market calibrated to New York City with recorded pay (Section 7.7) the figures are 1.6% and 4.7%. Both depend on the human benchmark: if unassisted drivers already declined the least attractive offers, the single adopter’s gain and the fleet’s loss would both be smaller. In all our numerical tests aggregate driver earnings also decrease in ω (B); we have not proved this part.

#### 5.4 Load

For fully autonomous agents (δ=1=1), the price of anarchy combines two wedges. Let θ^λ=max⁡{θλ,t¯}_=\{_,{t}\}, where t¯{t} solves ρ​Q​(t¯)=1 Q({t})=1 (and t¯=−∞{t}=-fty if no solution exists). If agents could coordinate on the threshold that maximizes their common objective in the aggregate, they would use θ^λ_, because the time of an idle driver has no aggregate value when capacity is slack. Hence

| PoA=W∘W⁡(θ^λ)⏟alignment wedge×W⁡(θ^λ)W⁡(tE)⏟coordination wedge,PoA={ {W^}{W(_)} }\_{alignment wedge}×{ {W(_)}{W(t\^{E})} }\_{coordination wedge}, |
| (25) |
where W⁡(t)W(t) denotes welfare when agents use threshold tt. The alignment wedge is the cost of the agent’s objective; the coordination wedge is the cost of each agent pricing the option value of waiting, which is private but not social. The two can offset each other: an agent with θλ<t∘_<t^ has an alignment wedge above one but a coordination wedge below one, which is why λ∗\^{*} can attain the first best.

#### Proposition 5 (Load).

Let the conditions of Theorem 1 hold and S⁡(θλ)>0S(_)>0.

(i) 
As ρ→0 0, tE→θλt\^{E}_, the coordination wedge vanishes, and PoA→S⁡(t∘)/[δ​S​(θλ)+(1−δ)​S​(tH)]PoA S(t^)/[ S(_)+(1-)S(t\_{H})].

(ii) 
Let δ=1=1, z¯<∞{z}<fty, and z¯+s−k>0{z}+s-k>0. As ρ→∞, ρ​G¯​(tE)→1{G}(t\^{E}) 1 and PoA→1PoA 1.

When orders are scarce, waiting has little option value and agents behave almost like their static objective. When orders are abundant, capacity binds, the planner too accepts only the most valuable orders, and selective agents are approximately efficient. The loss from strategic rejection is largest in between, as Chu et al. [2018, Proposition 6] prove for drivers’ profit relative to no information with two order types. Part (ii) needs bounded values. If values have a Pareto tail with index a>1a>1, the share ρ​G¯​(tE){G}(t\^{E}) of capacity that agents use tends to (a−1)/a(a-1)/a, and a short calculation gives PoA→(a/(a−1))(a−1)/aPoA(a/(a-1))\^{(a-1)/a}, for example 1.411.41 for a=2a=2: with heavy tails, agents keep waiting for rare valuable orders however busy the market is. In the baseline of Section 7, the price of anarchy of driver-aligned autonomous agents rises from 1.04 at low load to 1.34 at ρ≈1.7 1.7, close to the load at which capacity starts to bind, and falls back toward one afterwards. In the calibrated market of Section 7.7 it peaks at 1.44 at ρ≈1 1, again where capacity starts to bind.

#### 5.5 Information

#### Proposition 6 (Disclosure).

Let ρ<1<1, m≥tHm≥ t\_{H}, and m>θλm>_. Under no disclosure, the unique equilibrium has every order accepted and welfare ρ⁡(m+s−k)(m+s-k). Under any disclosure policy satisfying the conditions of Theorem 1, welfare is lower than under no disclosure if and only if the orders rejected in equilibrium carry positive social value in aggregate:

| δ​∫−∞tE(z+s−k)​𝑑G​(z)+(1−δ)​∫−∞tH(z+s−k)​𝑑G​(z)>0.\_{-fty}\^{t\^{E} }(z+s-k)dG(z)+(1-)t\_{-fty}\^{t\_{H} }(z+s-k)dG(z)>0. |
| (26) |
In particular, if every order has positive social value (z¯≥t∘{z}≥ t^), any disclosure that leads agents or humans to reject orders lowers welfare.

The proposition is an accounting identity once no disclosure is shown to lead to full acceptance: the welfare difference is the social value of the orders rejected. Its use is to locate the loss. Disclosure helps agents screen out orders that are socially wasteful, but it also lets them reject orders whose social value is positive yet whose private value falls short of the option value of waiting. Which effect dominates depends on where the rejected mass lies. Numerically, under Gaussian posterior means, welfare is U-shaped in the share of fare variance revealed, so within this family a little disclosure can be worse than none or full disclosure (Section 7). Proposition 6 compares only the two extremes. Over all information policies, Romanyuk and Smolin [2019] show that coarse policies can beat both: with homogeneous sellers a policy that only recommends accepting or rejecting implements any Pareto-efficient outcome that leaves sellers a nonnegative surplus (their Theorem 1), and with heterogeneous sellers and log-concave type densities lower-censorship policies are optimal (their Theorem 2).

#### 5.6 Is more alignment, autonomy, or information harmful?

More loyal, more autonomous, or better-informed personal agents can lower system welfare, but only within the boundaries below, and none of the effects arises when agents reject nothing (Lemma 3). (a) Alignment: with a proportional commission, welfare is single-peaked in λ and non-increasing above λ∗\^{*} (Theorem 2); the fully loyal agent is welfare-maximizing only if it rejects nothing that the planner would accept. When pay is not proportional to the fare, alignment changes which orders are rejected (Proposition 2), and in the calibrated market welfare is highest at an interior alignment close to full loyalty. (b) Autonomy: when agents over-reject relative to humans and are at least as selective as the planner in their static objective, autonomy lowers welfare, rider surplus, and (for loyal agents) driver earnings (Proposition 3); it is not harmful in general, because full autonomy with alignment λ∗\^{*} can attain the first best. In the calibrated market agents over-reject at every alignment, and autonomy lowers welfare throughout. (c) Information: disclosure lowers welfare exactly when (26) holds (Proposition 6), in line with the market failure under full disclosure in Romanyuk and Smolin [2019]. (d) Load: with bounded values the efficiency loss vanishes at both ends of the load range (Proposition 5) and, numerically, peaks in between; with heavy tails or with pay that is not proportional to the fare it does not vanish at high load. (e) Agents on both sides: in the illustrative market the losses from the two sides compound but are sub-additive, and loyal rider agents undo most of the gain from platform-aligned driver agents; in the calibrated market selective driver agents deter most cancellations under the assumption that a new request is a fresh order (Section 8).

### 6 Platform responses

Alignment is often outside the platform’s control: a driver may use a third-party agent. We therefore ask which platform levers restore efficiency for given agents. We focus on driver-aligned autonomous agents (λ=δ=1==1), slack capacity at t∘t^, and t∘t^ in the interior of the support. Information design is another lever. Because all agents then share one objective, Romanyuk and Smolin [2019, Theorem 1] suggests that a policy that only recommends accepting orders with z≥t∘z≥ t^ and rejecting the rest could implement the efficient threshold without transfers, provided agents earn a nonnegative expected reward on the recommended orders, 𝔼⁡[z∣z≥t∘]≥θ1[z z≥ t^]≥\_{1}, as in our baseline. We do not pursue this route: it requires the platform to withhold fare information that drivers, agents, or regulators may demand, and it fails if agents can estimate order values from other sources. The instruments below work under full disclosure.

#### 6.1 Acceptance bonus and rejection fee

Let the platform pay a bonus bb for every accepted order and charge a fee pp for every rejected offer. Both are transfers between driver and platform, so welfare is still given by (4). Accepting an order of value zz now yields (1−c)​z−k+b(1-c)z-k+b and rejecting yields −p-p.

#### Proposition 7 (Implementing the first best).

The socially efficient threshold t∘t^ is an equilibrium threshold if and only if

| b⁡(1−ρ​G¯​(t∘))+p⁡(1+ρ​G​(t∘))=K,K=(1−c)​[ρ​∫t∘∞(z−θ1)​𝑑G​(z)−(t∘−θ1)]>0.b(1-{G}(t^))+p(1+(t^))=K, K=(1-c)[\_{t^}\^{fty}(z-\_{1})dG(z)-(t^-\_{1})]>0. |
| (27) |
In particular:

(i) 
The pure bonus (p=0p=0) that implements t∘t^, uniquely, is

| b∗=c​k+(1−c)​s⏟static wedge+(1−c)​ρ​Π​(t∘)1−ρ​G¯​(t∘)⏟option-value wedge.b\^{*}={ck+(1-c)s}\_{static wedge}+{(1-c){(t^)}{1-{G}(t^)} }\_{option-value wedge}. |
| (28) |
(ii) 
The pure fee (b=0b=0) that implements t∘t^ is p∗=K/(1+ρ​G​(t∘))p\^{*}=K/(1+ G(t^)).

(iii) 
Along the line (27), drivers’ earnings increase linearly in bb and platform revenue decreases by the same amount. Hence, if the joint surplus of drivers and platform is weakly higher at t∘t^ than in the agent equilibrium,

| ∫t∘∞(z−k)​𝑑G​(z)≥∫tE∞(z−k)​𝑑G​(z),t\_{t^}\^{fty}(z-k)dG(z)≥t\_{t\^{E} }\^{fty}(z-k)dG(z), |
| (29) |
there is a scheme on the line that leaves drivers and the platform at least as well off as in the agent equilibrium and riders at least as well off, strictly better off if s>0s>0 and G⁡(tE)>G⁡(t∘)G(t\^{E})>G(t^).

The decomposition in (28) parallels (25). The static wedge compensates the driver for the commission and the rider surplus that a rejection destroys; it is all that is needed when load is low. The option-value wedge offsets the private value of waiting, and it dominates at moderate and high load. In the baseline, b∗=0.534b\^{*}=0.534, more than the mean fare, so a pure bonus would turn the platform’s revenue negative; the pure fee p∗=0.178p\^{*}=0.178 raises platform revenue but cuts driver earnings by more than a third. Mixed schemes with b∈[0.056,0.086]b[0.056,0.086] and p≈0.15p 0.15 make all three groups better off (Section 7). Three caveats apply. The line contains schemes with a negative bonus or a negative fee; if both transfers must be nonnegative, only the segment with 0≤b≤K/(1−ρ​G¯​(t∘))0≤ b≤ K/(1-{G}(t^)) is available, and the Pareto-improving band above lies in it. Drivers must also be willing to work at the resulting earnings, which bounds the fee from above. And the proof shows that t∘t^ is an equilibrium threshold; it is the unique one for the pure bonus, which acts like a lower cost. Proposition 7 also assumes that t∘t^ lies inside the support of GG. When every order is socially valuable, as in the calibrated market of Section 7.7, the first best accepts every order and no interior threshold implements it; the same accounting then gives the transfers that make agents accept all but a small share of orders.

#### 6.2 Limits on automated rejection

Consider a rule under which the agent may accept autonomously but may reject only with the driver’s confirmation; the driver confirms a rejection if and only if z<tHz<t\_{H}. Under this rule the agent’s effective threshold is min⁡{t,tH}\{t,t\_{H}\}.

#### Corollary 1 (Rejection confirmation).

Let ρ​G¯​(tH)<1{G}(t\_{H})<1. Under the rejection-confirmation rule, the unique equilibrium threshold is min⁡{tE,tH}\{t\^{E},t\_{H}\}. If agents over-reject (20), the market returns to the outcome without agents for every δ; otherwise the rule does not bind.

The rule neutralizes the harm of over-rejecting agents at no cost to the platform, but also removes any benefit an agent could bring by applying a stricter rule than the planner would want; with myopic humans (tH=θ1t\_{H}=\_{1}) and slack capacity, it places drivers at their collectively optimal threshold. Unlike the bonus–fee schemes, it cannot move the market beyond the human benchmark toward the first best.

#### 6.3 Uniform pay and routing

Agents reject orders because orders differ in what they pay per unit of time. A pay rule that removes this difference removes the incentive.

#### Proposition 8 (Uniform pay).

In the setting of Proposition 2, let the driver’s net payoff be proportional to duration, rD=v​xr\^{D}=vx with v>0v>0, and let capacity be slack, ρ<1<1. Then loyal, fully autonomous agents accept every order in the unique equilibrium.

With unit durations this is a flat payment per trip. Uniform pay moves the variation in fares from drivers to the platform, so it changes what platform-aligned agents do and needs a participation condition for drivers like the bonus–fee schemes. Romanyuk and Smolin [2019] note that Uber combines pay by the mile and the minute with hiding the destination, and Chu et al. [2018] show that a fee on profitable trips that makes drivers indifferent between order types restores the first best. In New York, the regulated minimum pay per mile and per minute brings driver pay close to uniform per unit of time: its coefficient of variation per unit of busy time is 0.33, against 0.44 for the fare (Section 7.7). Routing is a lever that needs neither transfers nor hidden information: Chu et al. [2018] send profitable requests to the driver who has been idle for the shortest time, which removes the reason to wait, and Castro et al. [2021] randomize the order in which declined trips move down an airport queue. Both are proved for drivers who maximize their own earnings and know trip values. Whether they carry over to agents with λ<1<1 or δ<1<1 is open, and we do not analyze routing here.

### 7 Numerical study

#### 7.1 Setup and validation

The baseline normalizes fares so that order values are uniform on [0,1][0,1], with load ρ=0.8=0.8, commission c=0.25c=0.25, direct cost k=0.30k=0.30, rider surplus s=0.05s=0.05, and platform value β=0.10=0.10. Then θ0=−0.4\_{0}=-0.4, θ1=tH=0.4\_{1}=t\_{H}=0.4, t∘=0.25t^=0.25, and capacity is slack at t∘t^. In the market without agents, 48% of drivers are busy, welfare is 0.2160.216, driver earnings are 0.1080.108 per unit of driver time, and the price of anarchy is 1.0421.042, because myopic humans reject orders with values in [0.25,0.4)[0.25,0.4) that are socially valuable but do not cover the driver’s cost. The normalization constants in (6) are the driver earnings and platform utility of this market. This baseline is illustrative. We chose it so that the efficient threshold lies inside the support of order values, which lets every result of Sections 4–6 bind. Section 7.7 calibrates the model to trip data from New York City, where this is not the case.

We tested analytical predictions on randomly drawn markets and compared selected fluid predictions with a discrete-event simulation (B). First, most results of Sections 4–6 were checked on randomly drawn markets with uniform, normal, gamma, and beta value distributions, between 11 and 400 markets per check (Table 9), the conditions added in Sections 4–5 on a second set of markets with loads up to four and value supports away from zero (Table 14), and Proposition 9 on a third (Table 15); no check failed. Lemma 1, Corollary 1, and Propositions 8 and 12 were not checked numerically. Second, a discrete-event simulation of a finite fleet of 1,000 drivers with exponential service times and Poisson orders reproduces the fluid predictions: for the nine combinations of λ∈{0,0.5,1}\{0,0.5,1\} and δ∈{0,0.5,1}\{0,0.5,1\}, simulated welfare, idle share, and driver earnings differ from the fluid values by at most 0.0020.002 (Table 2). The simulation also confirms Lemma 2: tagged drivers who use thresholds above or below tEt\^{E} earn less than those who use tEt\^{E}, and their earnings match the predicted values within simulation error.

Table 2: Fluid model versus discrete-event simulation (1,000 drivers, horizon 2,500 time units after a warm-up of 200). Baseline parameters; each cell reports fluid / simulated values.

| λ |
| δ |
| tEt\^{E} |
| Welfare |
| Idle share |
| Driver earnings |
| 0 |
| 0 |
| 0.128 |
| 0.2160 / 0.2160 |
| 0.520 / 0.520 |
| 0.1080 / 0.1080 |
| 0 |
| 0.5 |
| 0.187 |
| 0.2197 / 0.2196 |
| 0.435 / 0.435 |
| 0.1012 / 0.1011 |
| 0 |
| 1 |
| 0.227 |
| 0.2248 / 0.2246 |
| 0.381 / 0.383 |
| 0.0990 / 0.0989 |
| 0.5 |
| 0 |
| 0.455 |
| 0.2160 / 0.2159 |
| 0.520 / 0.519 |
| 0.1080 / 0.1079 |
| 0.5 |
| 0.5 |
| 0.451 |
| 0.2124 / 0.2125 |
| 0.540 / 0.540 |
| 0.1076 / 0.1077 |
| 0.5 |
| 1 |
| 0.447 |
| 0.2094 / 0.2095 |
| 0.558 / 0.559 |
| 0.1073 / 0.1074 |
| 1 |
| 0 |
| 0.544 |
| 0.2160 / 0.2158 |
| 0.520 / 0.520 |
| 0.1080 / 0.1079 |
| 1 |
| 0.5 |
| 0.540 |
| 0.2037 / 0.2040 |
| 0.576 / 0.574 |
| 0.1051 / 0.1052 |
| 1 |
| 1 |
| 0.537 |
| 0.1922 / 0.1920 |
| 0.629 / 0.629 |
| 0.1024 / 0.1023 |

#### 7.2 Alignment and autonomy

Figure 1(a) shows the equilibrium threshold. Even the platform-aligned agent (θ0=−0.4\_{0}=-0.4) rejects the bottom 13–23% of orders, because it values the driver’s time as a source of future commission. The driver-aligned agent rejects 54% of orders, against 40% for humans. Panel (b) confirms the ordering (24): platform utility and rider surplus are maximized at λ=0=0, welfare at λ∗=0.032\^{*}=0.032 (θλ∗=−0.31\_{\^{*} }=-0.31), and driver earnings at λD=0.34\_{D}=0.34 (θλD=0.12\_{\_{D} }=0.12). The welfare-maximizing agent is thus nearly platform-aligned in this baseline, and drivers as a group would choose an agent that puts two thirds of its normalized weight on the platform. These agents act for one driver each. Coordinated platform dispatch would accept every order, including those below t∘t^, and give a price of anarchy of 1.125 (Section 4.5).

Figure 1: Alignment. (a) Equilibrium threshold tEt\^{E} as a function of λ for three autonomy levels, with the static reservation value θλ_, the efficient threshold t∘=k−st^=k-s, and the human threshold tHt\_{H}. (b) Welfare, aggregate driver earnings, platform utility, and rider surplus at δ=1=1, each relative to its maximum over λ.

Figure 2(a) shows that autonomy amplifies the agent’s alignment. For λ=1=1 and λ=0.5=0.5, agents over-reject and the price of anarchy rises with δ, from 1.0421.042 to 1.1711.171 for λ=1=1, as Proposition 3 predicts. For λ∈{0,λ∗}\{0,\^{*}\}, agents under-reject relative to humans and autonomy lowers the price of anarchy, to exactly one at (λ∗,1)(\^{*},1). Panel (b) maps the price of anarchy over the whole design space; the first best is attained only at the star.

Figure 2: Autonomy. (a) Price of anarchy as a function of δ for four alignments. (b) Price of anarchy over (λ,δ)(,); the star marks (λ∗,1)(\^{*},1), where the first best is attained.

#### 7.3 Load

Figure 3(a) varies the load with λ fixed. For driver-aligned agents the price of anarchy starts at the alignment wedge 1.0441.044 when orders are rare, peaks at 1.341.34 at ρ≈1.7 1.7, and approaches one when orders are abundant, as Proposition 5 predicts. The decomposition in panel (b) shows why: at low load the loss is the alignment wedge, at moderate load the coordination wedge dominates, and once capacity binds near ρ=1/G¯​(t∘)≈1.33=1/{G}(t^) 1.33 the alignment wedge disappears and the coordination wedge shrinks with load. The curve for λ∗\^{*} is tuned to ρ=0.8=0.8; at other loads it is no longer efficient, which shows that the efficient alignment depends on market conditions.

Figure 3: Load. (a) Price of anarchy at δ=1=1 as a function of ρ (log scale) for three alignments. (b) Decomposition (25) for λ=1=1.

#### 7.4 Disclosure

To vary information continuously, let the prior fare be normal with mean 0.50.5 and standard deviation 0.250.25, and let disclosure reveal a share ι of its variance, so that posterior means are normal with variance 0.252​ι0.25\^{2}. At full disclosure 2% of posterior means are negative; every decision maker rejects these orders, and they have no social value at the baseline costs. Figure 4(a) uses the baseline costs. For agents with λ≥0.5≥ 0.5, any disclosure lowers welfare relative to none, and welfare is U-shaped in ι: a little information lets agents reject orders near the mean, most of which are socially valuable, while more information concentrates rejections on low-value orders. For the platform-aligned agent, full disclosure is best. Panel (b) raises the driver’s cost to k=0.35k=0.35 and removes rider surplus, so that a larger share of orders is socially wasteful; full disclosure is then best for every alignment. Across 60 random markets, welfare was maximized at no or full disclosure in every case (B); we have not proved that this holds in general. The family varies only the precision of a Gaussian signal and does not contain the recommendation and censorship policies of Romanyuk and Smolin [2019], which can do better than either extreme.

Figure 4: Disclosure. Welfare at δ=1=1 as a function of the share of fare variance revealed. (a) Baseline costs. (b) Costly trips: ρ=0.5=0.5, c=0.20c=0.20, k=0.35k=0.35, s=0s=0.

#### 7.5 Adoption

Figure 5 shows the mixed market of Proposition 4(iii). The first adopter earns 0.1150.115, 6.5% more than a human driver; as adoption spreads, non-adopters lose offers and earnings, and at full adoption every driver earns 0.1020.102, 5.2% less than in the market without agents.

Figure 5: Adoption dilemma. Earnings of adopters (fully autonomous, driver-aligned agents) and non-adopters, and the fleet average, as functions of the adoption share ω.

#### 7.6 Platform levers

Figure 6(a) shows that a pure acceptance bonus raises welfare toward the first best only at a large cost to the platform: b∗=0.534b\^{*}=0.534 exceeds the mean fare, and platform revenue at b∗b\^{*} is −0.227-0.227. Left to itself, a revenue-maximizing platform facing driver-aligned agents would instead lower driver pay per trip (the revenue-maximizing bonus is −0.17-0.17), which makes agents even more selective. Panel (b) moves along the implementation line (27). The pure fee (b=0b=0, p∗=0.178p\^{*}=0.178) gives the platform 0.1290.129 but drivers only 0.0660.066; the pure bonus reverses the split. Schemes with b∈[0.056,0.086]b[0.056,0.086] and a fee of about 0.150.15 leave drivers and the platform at least as well off as in the agent equilibrium (driver earnings 0.1020.102, platform revenue 0.0710.071) and raise rider surplus from 0.0190.019 to 0.0300.030.

Figure 6: Platform levers for driver-aligned autonomous agents. (a) Welfare, platform revenue, and driver earnings under a pure acceptance bonus bb; the dotted line marks b∗b\^{*}. (b) Driver earnings and platform revenue along the bonus–fee line (27) that implements t∘t^; dashed lines are their values in the agent equilibrium without instruments, and the shaded band marks Pareto-improving schemes.

#### 7.7 A market calibrated to New York City

#### Data

We use the trip records that the New York City Taxi and Limousine Commission publishes for high-volume for-hire services [New York City Taxi and Limousine Commission, 2026], for October 2026, the most recent complete month. The file contains 22.7 million Uber and Lyft trips (72% Uber), each with request, arrival, pickup, and drop-off times, distance, base fare, the other amounts the rider paid, and driver pay. The arrival time is present in all but 54 records, for both companies and for trips with and without a request for a wheelchair-accessible vehicle, although the Commission’s data dictionary describes it as an arrival field for accessible vehicles. The four time stamps are in order in 98.2% of records, and almost all of the rest record the arrival before the request. We drop these records, shared rides, records with nonpositive fares or pay, distances under 0.1 miles, trips shorter than a minute, waits over an hour, and the top 0.1% of fares, distances, and durations, which leaves 22.2 million trips (97.6%). Every record is a completed trip. The data show neither the offers that drivers declined nor the requests that were never served; we return to this below.

#### Orders, durations, and pay

We use the model of Section 4.4. An order’s busy time runs from request to drop-off and consists of the drive to the rider (request to arrival, 4.6 minutes on average), boarding (arrival to pickup, 1.0 minute), and the trip (20.0 minutes). Measured from the request, the drive also includes the time the platform takes to find the driver, so busy time slightly overstates the time a driver is occupied. The time unit is the mean busy time, 25.5 minutes, and an order’s duration xx is its busy time in this unit; the correlation between fare and busy time is 0.79. The driver’s net payoff rDr\^{D} is the recorded pay minus the operating cost of the trip and the drive to the rider. Pay follows the Commission’s minimum pay rule [Parrott, 2025]: 99.8% of trips pay at least $1.283 per mile plus $0.681 per minute, the minimum for trips within the city, to within 1%, and 60% pay that amount to within 1%. Pay is therefore far from a fixed share of the fare. On the 16.9% of trips with the lowest fare per unit of busy time, drivers received 111% of the fare, against 74% on the other trips, and pay per unit of busy time is less dispersed than the fare per unit of busy time (coefficients of variation 0.33 and 0.44). The platform’s utility rPr\^{P} is the base fare minus pay, plus β; it is negative on 16.2% of trips. Across all trips, drivers received 77.3% of base fares.

#### Parameters

Table 3 lists the inputs. The money unit is the mean fare per unit of busy time, $26.71. The load is the request rate per driver per unit of busy time. When humans accept every order, it equals the share of time drivers are busy. The Commission measures utilization as the share of a driver’s online time spent with a passenger, 0.533 in its 2025 proposal and 0.58 in its original pay rule [Parrott, 2025], figures for earlier periods than our data. Busy time is 1.275 times the time with a passenger, so ρ=0.533×1.275=0.68=0.533× 1.275=0.68, or 0.740.74 with the older figure. The driver’s cost is the vehicle’s operating cost, 24.0 cents per mile for fuel, maintenance, and tires [AAA, 2025], times the trip’s miles plus the miles driven to the rider, estimated as the arrival time times the average trip speed (14.1 miles per hour, 1.08 miles on average). The Internal Revenue Service’s standard rate of 76 cents per mile [Internal Revenue Service, 2026], which also covers depreciation and insurance, is our high-cost case. Cohen et al. [2016] estimate about $1.60 of consumer surplus per dollar spent on UberX in four U.S. cities in 2015; we set each trip’s rider surplus to 1.6 times what its rider paid, and as alternatives use the same surplus for every trip ($53.23, the mean) or none. We found no source for the platform’s value beyond its margin, so β=0=0 is an assumption, with β=0.1=0.1 ($2.67 per trip) as an alternative. Unassisted drivers accept every order whose pay covers its cost, which is all but a handful. The normalization constants in (6) are driver earnings and platform utility in this market.

Table 3: Calibrated inputs. Money is measured in units of the mean fare per unit of busy time ($26.71) and time in units of the mean busy time (25.5 minutes). “Data” means the TLC trip records for October 2026.

| Input |
| Baseline |
| Alternatives |
| Source |
| Duration xx |
| busy time, request to drop-off |
| – |
| data |
| Driver pay |
| recorded |
| 77.3% of the fare |
| data |
| Platform utility rPr\^{P} |
| fare minus pay, β=0=0 |
| β=0.1=0.1 |
| data; assumption |
| Driver cost |
| 24.0 cents per mile |
| 76 cents per mile |
| AAA [2025], Internal Revenue Service [2026]; data |
| Rider surplus |
| 1.6 times the rider’s payment |
| constant 1.99; zero |
| Cohen et al. [2016]; data |
| Load ρ |
| 0.68 |
| 0.74 |
| Parrott [2025]; data |
Table 4: Results in the calibrated market. Agents are fully autonomous (δ=1=1). The range is over the 24 combinations of the baseline and alternative inputs in Table 3 with recorded pay. The last column replaces recorded pay by 77.3% of the fare, with all other inputs at baseline.

| Baseline |
| Range |
| Proportional pay |
| Orders rejected, driver-aligned agents (λ=1=1) |
| 13.2% |
| 13.2–18.7% |
| 17.7% |
| Price of anarchy, λ=1=1 |
| 1.054 |
| 1.054–1.181 |
| 1.092 |
| Orders rejected, agents aligned with the platform (λ=0=0) |
| 41.6% |
| 30.3–43.6% |
| 16.8% |
| Price of anarchy, λ=0=0 |
| 1.486 |
| 1.346–1.681 |
| 1.084 |
| Orders rejected, coordinated platform dispatch |
| 16.2% |
| 7.4–16.2% |
| 0 |
| Price of anarchy, coordinated platform dispatch |
| 1.141 |
| 1.062–1.174 |
| 1.000 |
| Price of anarchy, humans only (δ=0=0) |
| 1.000 |
| 1.000–1.000 |
| 1.000 |
| Welfare-maximizing alignment λ∗\^{*} |
| 0.93 |
| 0.88–0.95 |
| 0 |
| Earnings gain of a single adopter (λ=1=1) |
| 1.6% |
| 1.6–3.3% |
| 4.0% |
| Change in driver earnings at full adoption (λ=1=1) |
| −4.7%-4.7\% |
| −6.9-6.9 to −4.7%-4.7\% |
| −8.3%-8.3\% |
Figure 7: Calibrated market. (a) Density of the fare, the driver’s pay net of cost, and the platform’s margin, each per unit of busy time, with the cutoffs of fully autonomous agents. (b) Price of anarchy at δ=1=1 as a function of alignment for the baseline inputs, with the same rider surplus for every trip, with the full vehicle cost, and with a commission proportional to the fare; the dashed line is coordinated platform dispatch at baseline.

#### Results

Table 4 and Figure 7 summarize the results. Every order has positive social value, so the first best serves every order, and capacity is slack.

1. 
The pay rule matters more than alignment. Driver-aligned agents reject 13.2% of orders and lose 5.1% of first-best welfare (price of anarchy 1.054). With a commission proportional to the fare and the same durations, they would reject 17.7% and lose 8.4%. The regulated pay rule pays more than the fare on short, low-fare trips and narrows the differences in pay per unit of time, which is what makes agents selective. With the same rider surplus for every trip, the loss is larger, 10.5%, because the trips that agents reject are the cheap ones, whose riders gain less under the proportional measure.

2. 
Drivers and the platform rank trips differently, and the ranking of designs reverses. The driver ranks orders by pay per unit of time and the platform by margin per unit of time, and the two rankings differ (Proposition 2(iii)). Agents aligned with the platform reject 41.6% of orders, including every trip on which the platform’s margin is negative, and lose 32.7% of welfare. Welfare is highest at λ=0.93=0.93 (price of anarchy 1.049), driver earnings at λ=0.98=0.98, and even the platform’s own utility at λ=0.58=0.58, so λP=0\_{P}=0 fails. With a proportional commission, as in the model of Sections 3–6, the two designs are close (1.092 and 1.084) and the platform-aligned corner is best.

3. 
Coordination does not remove the loss. Coordinated platform dispatch rejects only trips with a negative margin, 16.2% of them, and gives a price of anarchy of 1.141; with β=0.1=0.1 it rejects 7.4% and gives 1.072. Platforms in fact serve these trips, which suggests that they value a completed trip beyond its margin. Humans, who accept every order that covers its cost, are efficient to within 10−410\^{-4}, and autonomy raises the price of anarchy steadily for every alignment, to 1.054 for λ=1=1 and 1.486 for λ=0=0.

4. 
The adoption dilemma is milder. A single adopter earns 1.6% more than a human driver, and universal adoption lowers every driver’s earnings by 4.7%. Both depend on the human benchmark. If unassisted drivers declined the 5% or 10% of offers with the lowest pay per unit of time, with the observed busy share held fixed, a single adopter would gain 0.7% or 0.3% and universal adoption would cost the fleet 4.1% or 3.1%; at 20% the gain is close to zero and the loss is 0.5%. In this range universal adoption never raises fleet earnings.

5. 
The loss grows with load and does not vanish. For driver-aligned agents the price of anarchy is 1.02 at ρ=0.56=0.56, 1.10 at ρ=0.80=0.80, and 1.18 at ρ=0.95=0.95, and it stays near 1.3 for loads between 3 and 200. Unlike Proposition 5(ii), it does not return to one at high load, because drivers and the planner rank orders differently. Because the loss is convex in load around the calibrated value, the price of anarchy at the monthly average load understates the average over busy and quiet hours. We cannot compute it by hour, because the data do not record how many drivers are online. When pickup times depend on the number of idle drivers, the loss at high load is smaller (Section 7.8).

#### Information and pay

Agents that see only what a platform can predict before dispatch, a fitted duration and pay from the trip’s distance, the drive to the rider, and the hour (with R2R\^{2} of 0.73 and 0.84), are less selective: driver-aligned agents reject 8.5% of orders and lose 3.9%, against 13.2% and 5.1% when they know the realized values. Hiding order values from agents would remove the loss, as in Proposition 6, but it would have to hide the pickup location, the destination, and the pay quote, which is hard to reconcile with pay by the mile and minute. Uniform pay per unit of time removes the incentive to reject without hiding anything (Proposition 8), and the regulated rule already moves pay some way in that direction.

#### Limitations

Completed trips omit requests that were never served, which are likely to be low-value ones, so the data understate the dispersion that agents act on. We observe no acceptance decisions: that unassisted drivers accept almost every order follows from the model and the cost estimates, and finding 4 shows how much depends on it. The model treats a rejected order as lost, whereas platforms offer it to another driver; Section 9 quantifies this. Pay in the records is what drivers were paid, which may differ from what the app showed when the trip was offered. Finally, the utilization figures are for earlier periods, and busy time measured from the request overstates the time drivers are occupied; with busy time equal to trip time, the load would be 0.53 and the price of anarchy of driver-aligned agents about 1.02.

#### 7.8 Pickup times that depend on idle drivers

So far the drive to the rider is a fixed property of each order, so when capacity is slack an extra idle driver has no social value. In practice the nearest idle driver is closer when more drivers are idle [Castillo et al., 2025]. A rejection then leaves a driver idle near future riders and shortens their pickups, which gives waiting a social value; and a market in which few drivers are idle can settle into long drives, the wild goose chase of Castillo et al. [2025]. We add this feedback to the calibrated market.

#### Pickup times

We split an order’s busy time into the drive to the rider and the rest, x=x0+T⁡(I)​dx=x\_{0}+T(I)d, where x0x\_{0} is boarding and trip time (20.9 minutes on average), dd is the order’s recorded drive divided by the mean drive, so that 𝔼⁡[d]=1[d]=1, and T⁡(I)T(I) is the mean drive when the idle mass is II. We use T⁡(I)=T0​(I/I0)−ϵT(I)=T\_{0}(I/I\_{0})\^{-}. The data identify one point of this function: without agents, drivers are idle a share I0=0.32I\_{0}=0.32 of the time and the mean drive is T0=4.6T\_{0}=4.6 minutes. They do not identify the elasticity ϵ, because the records do not show how many drivers are online. Straight-line driving in the plane gives ϵ=1/2=1/2, and Castillo et al. [2025] estimate elasticities mostly between 0.25 and 0.45, with a mean of 0.36, from Uber data for Manhattan; we use ϵ∈{0.25,0.5,1}\{0.25,0.5,1\}, and ϵ=0=0 returns the model of Section 7.7. Recorded pay does not depend on the drive: regressing pay on trip miles, trip minutes, and drive minutes gives $0.004 per drive minute, against $0.69 per trip minute. The drive therefore costs the driver its mileage and nothing else is paid for it (kTk\_{T} is the mileage cost per unit of drive time), and riders value it as waiting time at $19 per hour [Goldszmidt et al., 2020] (sTs\_{T}). Rider surplus at the observed drive is as in Section 7.7, and demand does not respond to the wait. Busy time, driver payoffs, social value, and the planner’s problem all use the same function TT. Agents take T⁡(I)T(I) as given, as one driver would, so each steady state satisfies Proposition 2 with durations and payoffs evaluated at T⁡(I)T(I), and the first best maximizes welfare over acceptance rules and over the steady states that each rule admits. Unassisted drivers keep the rule observed in the data.

#### Proposition 9 (Pickup times that depend on idle drivers).

Let an order’s busy time be x=x0+T⁡(I)​dx=x\_{0}+T(I)d, where x0>0x\_{0}>0 is boarding and trip time, d≥0d≥ 0 is the order’s relative drive to the rider with 𝔼⁡[d]=1[d]=1, and the mean drive TT is strictly decreasing, strictly convex, and continuously differentiable on (0,1](0,1] with T⁡(I)→∞T(I)fty as I→0I 0. The drive costs the driver kT≥0k\_{T}≥ 0 and the rider sT≥0s\_{T}≥ 0 per unit of time, so that w=w0−(kT+sT)​T​(I)​dw=w\_{0}-(k\_{T}+s\_{T})T(I)d, and let H⁡(I)=I+ρ​𝔼⁡[α​x]−1H(I)=I+[ x]-1, so that steady states are the zeros of HH in (0,1)(0,1).

(i) 
For a rule α that does not depend on II, with ρ​𝔼⁡[α​d]>0[ d]>0, the market has at most two steady states. If it has two, H′>0H^>0 at the one with more idle drivers and H′<0H^<0 at the other. Moreover H′​(I)>0H^(I)>0 if and only if the ratio of idle drivers to drivers on their way to a rider, I/(ρ​𝔼⁡[α​d]​T​(I))I/([ d]T(I)), exceeds the absolute elasticity of the mean drive, −IT′(I)/T(I)-IT^(I)/T(I).

(ii) 
Let α∘^ be a first-best rule with steady state I∘I^, H′​(I∘)>0H^(I^)>0 for α∘^ held fixed, 𝔼⁡[α∘​d]>0[^d]>0, and kT+sT>0k\_{T}+s\_{T}>0. Then, up to null sets, α∘^ accepts every order with w>ν​xw> x and rejects every order with w<ν​xw< x, where ww and xx are evaluated at T⁡(I∘)T(I^) and

| ν=ρ⁡(kT+sT)​𝔼⁡[α∘​d]​|T′​(I∘)|H′​(I∘)>0.={(k\_{T}+s\_{T})[^d]|T^(I^)|}{H^(I^)}>0. |
| (30) |
Part (i) is the wild goose chase of Castillo et al. [2025] in our dispatch: a rule that does not respond to pickup times can also sustain a steady state with few idle drivers and long drives, in which the ratio of idle drivers to drivers on their way to a rider falls below the elasticity. Part (ii) says that the feedback gives idle time a social value even when capacity is slack, so the first best rejects orders whose social value per unit of busy time is below ν. An agent that takes T⁡(I)T(I) as given counts neither this value nor the riders’ waiting time.

Table 5: Calibrated market with pickup times that depend on the number of idle drivers, T⁡(I)=T0​(I/I0)−ϵT(I)=T\_{0}(I/I\_{0})\^{-}. Agents are fully autonomous (δ=1=1); other inputs are at baseline, and ϵ=0=0 is the model of Table 4. “Humans” are unassisted drivers with the observed acceptance rule; the last row gives their second steady state (idle share, mean drive in minutes, price of anarchy). The welfare-maximizing alignment is computed on a 400,000-trip subsample, the other rows on the 3,000,000-trip sample.

| Elasticity ϵ |
| 0 |
| 0.25 |
| 0.5 |
| 1 |
| Mean drive with λ=1=1 (minutes) |
| 4.6 |
| 4.4 |
| 4.2 |
| 3.8 |
| Orders rejected, λ=1=1 |
| 13.2% |
| 12.4% |
| 11.7% |
| 10.3% |
| Price of anarchy, λ=1=1 |
| 1.054 |
| 1.049 |
| 1.045 |
| 1.036 |
| Orders rejected, λ=0=0 |
| 41.6% |
| 40.7% |
| 39.9% |
| 38.8% |
| Price of anarchy, λ=0=0 |
| 1.486 |
| 1.471 |
| 1.458 |
| 1.437 |
| Price of anarchy, coordinated dispatch |
| 1.141 |
| 1.139 |
| 1.137 |
| 1.133 |
| λ∗\^{*} (price of anarchy at λ∗\^{*}) |
| 0.93 (1.049) |
| 0.93 (1.044) |
| 0.93 (1.040) |
| 0.93 (1.032) |
| Gain of a single adopter, λ=1=1 |
| 1.6% |
| 1.6% |
| 1.6% |
| 1.6% |
| Fleet earnings, full adoption of λ=1=1 |
| −4.7%-4.7\% |
| −4.4%-4.4\% |
| −4.0%-4.0\% |
| −3.3%-3.3\% |
| Multiplier ν in (30) |
| 0 |
| 0.038 |
| 0.084 |
| 0.219 |
| Orders rejected in the first best |
| <<0.01% |
| <<0.01% |
| <<0.01% |
| <<0.01% |
| Steady states: humans; λ=1=1, λ=0=0 |
| 1; 1, 1 |
| 2; 1, 1 |
| 2; 1, 1 |
| 2; 1, 1 |
| Humans’ second state: idle, drive, PoA |
| – |
| 0.2%, 16.6, 1.060 |
| 2.8%, 15.6, 1.055 |
| 12.2%, 12.0, 1.036 |

#### Results

Table 5 reports the outcomes. At ϵ=0=0 the computation returns the numbers of Table 4.

1. 
At New York’s load, the feedback lowers the losses a little and leaves their ranking unchanged. When driver-aligned agents reject orders, more drivers are idle and the mean drive falls, from 4.6 to 4.2 minutes at ϵ=0.5=0.5, which makes some offers worth accepting again. The agents then reject 11.7% of orders instead of 13.2%, and the price of anarchy falls from 1.054 to 1.045, or to 1.036 at ϵ=1=1. Agents aligned with the platform still lose 31% (price of anarchy 1.458 at ϵ=0.5=0.5), coordinated dispatch 1.137, and welfare is still highest at λ=0.93=0.93. Universal adoption lowers fleet earnings by 4.0% instead of 4.7%, and the single adopter’s gain does not change, because one adopter does not move the market.

2. 
Idle time has a social value, but too small to justify the rejections. At ϵ=0.5=0.5 the multiplier (30) is ν=0.084=0.084, about $5.30 per hour of busy time; at ϵ=1=1 it is 0.220.22. Hardly any order has a lower social value per unit of busy time, so the first best still serves every order, and across the 72 combinations of inputs and ϵ>0>0 it rejects at most 2.3%. The orders that driver-aligned agents reject are worth 1.8 per unit of busy time on average, more than twenty times ν at ϵ=0.5=0.5, and they are the ones with long drives (7.3 minutes on average, against 3.8 for accepted orders).

3. 
Agents remove the wild goose chase; people’s fixed rule does not. With the observed acceptance rule there is a second steady state for every ϵ>0>0, with 3% of drivers idle and a mean drive of 16 minutes at ϵ=0.5=0.5 (12 minutes at ϵ=1=1), and the numbers above use the first one. Driver-aligned and platform-aligned agents had a single steady state in every run. An agent that bears the mileage of the drive, or that values orders per unit of busy time, rejects offers with very long drives, which keeps drivers idle, much as the matching radius that Castillo et al. [2025] propose against wild goose chases.

4. 
At high load the feedback changes the comparison with people. With the pickup function fixed at its calibrated values and ϵ=0.5=0.5, drivers who keep the observed rule have no steady state at loads above 0.79 (0.86 at ϵ=0.25=0.25 and 0.72 at ϵ=1=1, against 1.00 with a fixed drive), so a market of people who accept every offer would need the platform to stop dispatching distant drivers. Driver-aligned agents keep a steady state at every load we tried, up to 3, and their price of anarchy is 1.09 at ρ=0.85=0.85 and 1.10 to 1.13 between 1 and 3, against 1.13 and 1.22 to 1.27 with a fixed drive.

Across the 24 combinations of Table 3 and ϵ∈{0,0.25,0.5,1}\{0,0.25,0.5,1\}, the price of anarchy of driver-aligned agents ranges from 1.029 to 1.181, that of agents aligned with the platform from 1.27 to 1.68, the change in fleet earnings at universal adoption from −6.9%-6.9\% to −2.9%-2.9\%, and the welfare-maximizing alignment from 0.80 to 0.95. The upper end of the first range combines the same rider surplus for every trip, the higher load, and the full vehicle cost with a fixed drive; most of it comes from the surplus measure, under which the cheap trips that agents reject count for more. The lower end combines the largest elasticity, the full vehicle cost, and no rider surplus. These numbers rest on two assumptions beyond those of Section 7.7: one pickup function for the whole city and month, whereas Castillo et al. [2025] find wild goose chases concentrated in particular hours and areas; and a fixed rule for unassisted drivers, who in practice may also decline distant pickups.

### 8 Personal agents on both sides

Riders can delegate too. A rider’s agent can look at the assigned driver and the pickup time, cancel a match that is worse than expected, and request again. This section adds such agents and asks what changes when both sides delegate. Proofs are in A, and further numerical results in C.

#### 8.1 Model and equilibrium

After a driver accepts an order, the rider observes a match cost yy, such as the pickup wait, drawn from a distribution HH on [0,y¯][0,{y}] with a positive density, independently of zz and across matches. A completed trip gives the rider s¯−y{s}-y, with y¯≤s¯{y}≤{s}, and s=s¯−𝔼⁡[y]s={s}-[y] is the average rider surplus of Sections 3–7. The driver side observes zz and not yy, the rider side observes yy and not zz, and we hold the planner to the same information. An unassisted rider keeps every match. A rider’s agent decides a match without the rider’s confirmation with probability ν∈[0,1][0,1], the rider autonomy, and may keep it or cancel it and request again. A cancellation costs the driver kc≥0k\_{c}≥ 0 and occupies the driver for τ∈(0,1](0,1] units of time without a fare; it costs the rider a hassle χ>0>0 if the rider requests again, and the platform ξ≥0≥ 0, which we do not count in welfare. A new request is a new order with independent zz and yy, a simplification, since part of zz, such as the destination, would not change. The rider’s agent maximizes η​U~R+(1−η)​U~PR{U}\_{R}+(1-){U}\_{P}\^{R}, where η∈[0,1][0,1] is the rider alignment, URU\_{R} is the rider’s surplus net of hassle, and UPRU\_{P}\^{R} gives the platform ζ>0>0 per completed trip and −ξ- per cancellation. With normalizing constants as in (6), the agent’s weight on the platform in units of rider surplus is ψ=(1−η)​U¯R/(η​U¯PR)∈[0,∞]=(1-){U}\_{R}/({U}\_{P}\^{R})[0,fty], which is decreasing in η. An agent is loyal if it serves only the side that uses it (λ=1=1 or η=1=1).

#### Lemma 4 (Rider agent).

Let Q∈(0,1]Q(0,1] be the probability that a driver accepts an offered order. The rider’s agent keeps a match if and only if

| y≤y^=s¯+ψ⁡(ζ+ξ)−(Ω−χ)+,y≤{y}={s}+(+)-(-)\^{+}, |
| (31) |
where Ω, the agent’s value of a request, is the unique solution of

| Ω=Q⁡[ν​𝔼⁡max⁡{s¯−y+ψ​ζ,(Ω−χ)+−ψ​ξ}+(1−ν)​(s¯−𝔼⁡[y]+ψ​ζ)].=Q[\{ {s}-y+,(-)\^{+}-\}+(1-)({s}-[y]+)]. |
| (32) |
Every cancellation is followed by a new request, and an accepted match is completed with probability π=1−ν⁡(1−H⁡(y^))=1-(1-H({y})). Moreover:

(i) 
y\^{y} is non-increasing in QQ: the more likely drivers are to accept, the more matches the agent cancels;

(ii) 
y\^{y} is non-increasing in η, and a platform-aligned agent (η=0=0) never cancels.

For drivers, a cancellation turns an accepted order into a short, unpaid occupation. If an accepted match is completed with probability π, an accepted order of value zz gives the driver’s agent the expected reward π​aλ​(z−θλ′)_(z-^_) and occupies the driver for the expected time T=π+(1−π)​τT=+(1-), where

| θλ′=θλ+(1−π)​(wH​kc+wP​ξ)π​aλ≥θλ.^_=_+{(1-)(w\_{H}k\_{c}+w\_{P})}{_}≥_. |
| (33) |

#### Lemma 5 (Driver agent under cancellations).

Given the completion probability π and the offer rate μ, the driver’s agent uses a threshold policy, and its threshold t∗t\^{*} is the unique solution of

| t−θλ′=μ​T​N​(t).t-^_=(t). |
| (34) |
Each new request generates 1/(1−Q⁡(1−π))1/(1-Q(1-)) offers in expectation.

When all drivers use threshold tt and riders’ agents respond to Q=Q⁡(t)Q=Q(t), offers arrive at rate ρoff=ρ/(1−Q⁡(1−π))\_{off}=/(1-Q(1-)), the busy mass of drivers is ρ~​QQ with the effective load ρ~=ρoff​T=\_{off}T, and each idle driver receives offers at rate μ=ρoff/(1−ρ~​Q)=\_{off}/(1-Q). An equilibrium is a threshold tt such that rider agents best-respond to Q⁡(t)Q(t), ρ~​Q​(t)<1Q(t)<1, and tt is the drivers’ best response to the resulting π and μ; that is, tt is a root of

| Ψ⁡(t)=(t−θλ′​(t))​(1−ρ~​(t)​Q​(t))−ρ~​(t)​N​(t),(t)=(t-^_(t))(1-(t)Q(t))-(t)N(t), |
| (35) |
which has the form of (16) with θλ_ replaced by θλ′^_ and ρ by ρ~. Welfare per unit of time is

| W=ρoff​[π​∫α⁡(z)​(z−k)​𝑑G+Q⁡(π​s¯−𝔼⁡[y​ 1​{kept}]−(1−π)​(kc+χ))],W=\_{off}[(z)(z-k)dG+Q({s}-[y{1}\{kept\}]-(1-)(k\_{c}+))], |
| (36) |
which reduces to (4) when no match is cancelled. The first best maximizes (36) over a threshold on zz for drivers and one on yy for riders, subject to ρ~​Q≤1Q≤ 1.

#### Assumption 4.

For every acceptance probability qq between (1−δ)​G¯​(tH)(1-){G}(t\_{H}) and δ+(1−δ)​G¯​(tH)+(1-){G}(t\_{H}), the effective load satisfies ρ~​q<1q<1 when rider agents best-respond to qq.

#### Theorem 3 (Equilibrium with agents on both sides).

Let Assumptions 1, 2, and 4 hold and θλ<z¯_<{z}.

(i) 
An equilibrium exists, and the equilibrium thresholds are the roots of Ψ.

(ii) 
If ν=0=0 or η=0=0, no match is cancelled, and the equilibrium is the unique equilibrium of Theorem 1 with s=s¯−𝔼⁡[y]s={s}-[y]; all results of Sections 4–6 apply unchanged.

(iii) 
If only riders have agents (δ=0=0), the equilibrium is unique.

(iv) 
If, at every root of Ψ, Q⁡(t)≥1−τQ(t)≥ 1- (in particular, if τ=1=1), and if δ=1=1 or θλ′≤tH^_≤ t\_{H}, the equilibrium is unique.

Assumption 4 requires that cancellations do not occupy the whole fleet; without cancellations it reduces to ρ⁡[δ+(1−δ)​G¯​(tH)]<1[+(1-){G}(t\_{H})]<1. Uniqueness is not guaranteed in general, but Ψ had exactly one root in each of 150 random markets (B).

#### 8.2 Rider agents, cross-side effects, and a cancellation fee

#### Proposition 10 (Rider agents with unassisted drivers).

Let δ=0=0 and η=1=1. As rider autonomy ν grows:

(i) 
rider surplus is non-decreasing;

(ii) 
aggregate driver earnings decrease, strictly whenever rider agents cancel and either some orders are rejected (G¯​(tH)<1{G}(t\_{H})<1) or cancellations cost drivers something (kc>0k\_{c}>0);

(iii) 
completed trips per new request do not increase, and they decrease strictly whenever rider agents cancel and G¯​(tH)<1{G}(t\_{H})<1.

#### Proposition 11 (Cross-side effects).

(i) 
A lower acceptance probability, for example a higher driver threshold, weakly lowers rider agents’ cancellations.

(ii) 
Rider cancellations raise driver agents’ static reservation value θλ′^_ in (33), and the increase grows with the cancellation probability 1−π1-, the driver’s cancellation cost kck\_{c}, and the platform’s cancellation cost ξ.

(iii) 
Cancellations raise the number of offers per new request, 1/(1−Q⁡(1−π))1/(1-Q(1-)).

#### Corollary 2 (Cancellation fee).

Let the rider pay the driver a fee φ for every cancellation. If

| φ≥φ¯=(y¯−𝔼⁡[y]−χ)+,≥=({y}-[y]-)\^{+}, |
rider agents never cancel, for every (λ,δ,η,ν)(,,,), and the market returns to the equilibrium of Theorem 1 with s=s¯−𝔼⁡[y]s={s}-[y].

Loyal rider agents shift surplus from drivers to riders (Proposition 10); whether welfare falls depends on how much a better match is worth relative to the cost that a cancellation imposes on drivers. Selective driver agents discipline rider agents, because a new request is less attractive when it may be rejected (Proposition 11(i)), while cancellations make driver agents more selective on the static margin and, through the extra requests, raise the value of waiting (parts (ii) and (iii)). The bound φ¯ is the largest gain that a new request can bring, net of hassle. It is sufficient but not necessary, it leaves the driver-side loss untouched, and it is efficient only when the first best involves no cancellations. The welfare case for the fee differs from that in Wang et al. [2020], where a cancelling rider switches to a vacant taxi and social cost is lowest without a penalty; here a cancellation only restarts the search and costs the driver time.

#### 8.3 Illustration and New York

We extend the baseline of Section 7 with match costs uniform on [0,0.2][0,0.2], s¯=0.2{s}=0.2 (so s=0.1s=0.1), kc=0.05k\_{c}=0.05, τ=0.3=0.3, χ=0.01=0.01, ξ=0.02=0.02, and ζ=c​m+β=0.225=cm+=0.225. The first best cancels no match, drivers accept every order above t∘=0.2t^=0.2, and welfare is 0.2560.256. Table 6 compares markets with agents on neither side, on one side, and on both. Assumption 4 fails here at acceptance probabilities close to one, so the results are numerical: we located the roots of Ψ on a fine grid and checked that each has positive idle mass, and a discrete-event simulation reproduces the fluid values within 0.00030.0003 in welfare (B).

Table 6: Agents on one or both sides in the illustrative market. All agents are fully autonomous; loyal agents serve only their own side (λ=1=1 or η=1=1). The driver threshold is tH=0.4t\_{H}=0.4 when drivers decide themselves.

| Agents |
| Driver threshold |
| Cancelled |
| Welfare |
| PoA |
| Driver earnings |
| Rider surplus |
| None |
| 0.400 |
| 0 |
| 0.240 |
| 1.067 |
| 0.108 |
| 0.048 |
| Loyal drivers |
| 0.537 |
| 0 |
| 0.211 |
| 1.215 |
| 0.102 |
| 0.037 |
| Loyal riders |
| 0.400 |
| 27.2% |
| 0.211 |
| 1.215 |
| 0.086 |
| 0.052 |
| Loyal drivers and riders |
| 0.540 |
| 18.8% |
| 0.188 |
| 1.361 |
| 0.087 |
| 0.038 |
| Platform-aligned drivers |
| 0.227 |
| 0 |
| 0.256 |
| 1.001 |
| 0.099 |
| 0.062 |
| Platform-aligned drivers, loyal riders |
| 0.250 |
| 37.9% |
| 0.222 |
| 1.153 |
| 0.072 |
| 0.069 |
Losses compound but partly offset: relative to the market without agents, loyal driver agents alone lower welfare by 0.0290.029, loyal rider agents alone by 0.0290.029, and loyal agents on both sides by 0.0520.052, because selective drivers make new requests riskier and rider agents cancel 18.8% of matches instead of 27.2%. Loyal rider agents undo most of the gain from platform-aligned driver agents, which accept nearly every order and so make new requests cheap: cancellations rise to 37.9% and the price of anarchy from 1.0011.001 to 1.1531.153. With unassisted drivers, loyal rider agents raise rider surplus by 7% and cut driver earnings by 20%. With loyal agents on both sides, a fee of about 0.0360.036, well below φ¯=0.09=0.09, stops all cancellations and raises welfare by 12% and driver earnings by 18%; what remains is the driver-side loss.

In New York we check only whether rider agents would cancel, because the model of this section has orders of unit length and a common rider surplus. We take the mean match cost to be the mean wait from request to pickup, 5.6 minutes at the $19 per hour value of time that Goldszmidt et al. [2020] estimate from ride-hailing choices, so 𝔼⁡[y]=0.066[y]=0.066; the uniform shape, y¯=2​𝔼⁡[y]{y}=2[y], the hassle of one minute, χ=0.012=0.012, and ξ=0=0 are assumptions. The argument of Corollary 2 shows that, with no fee, a loyal rider agent keeps every match if and only if

| (1−q)​s≥y¯−𝔼⁡[y]−χ,(1-q)s≥{y}-[y]-, |
| (37) |
where qq is the probability that a new request is served and ss is the rider’s surplus from the trip. With recorded pay and each rider’s surplus 1.6 times the payment, as in Section 7.7, the condition fails for every trip when drivers accept almost every order, so rider agents alone would cancel. Fully autonomous driver-aligned agents reject 13.2% of requests, and the condition then fails only for the 2.3% of trips whose riders pay less than $6.88; with agents aligned with the platform (41.6% rejected) it holds for virtually every trip, and with coordinated dispatch for all but 0.6%. This deterrence has three limits. It needs enough rejection: with half autonomy driver-aligned agents reject 7.2%, and the riders of 19% of trips would cancel. It needs one offer per order: with re-offers and γ=0.95=0.95 (Section 9), only 2.1% of requests go unserved, and the riders of 77% of trips would cancel. And it needs a new request to be a fresh order; if it kept the trip’s own value, a rider whose trip agents accept would face q=1q=1.

### 9 Re-offers of rejected orders

So far a rejected order is lost. Platforms instead offer a rejected request to another driver, usually the next nearest one, until someone accepts or no driver is left within a search radius [Castillo et al., 2025]. Uber sends a request to one driver at a time, whereas some taxi-hailing platforms broadcast it to several drivers [Zhang et al., 2026]. Sequential re-offers are frequent: on a taxi-hailing platform in Istanbul, 38.7% of the requests that were eventually matched had been rejected at least once [Karabulut et al., 2026]. This section adds re-offers to the model and asks which of our results survive.

#### 9.1 Model with re-offers

An order now has a type vv with distribution G0G\_{0}, which carries what every driver sees alike, such as the fare and the trip. Each time the order is offered, the idle driver who receives it also draws a match component ε, independent across offers and of vv, with distribution FεF_, and the offer’s value is z=z⁡(v,ε)z=z(v,); the time to reach the rider is the leading example. Payoffs are those of Section 3, with zz the value of the offer that is accepted, and each offer is decided by the agent with probability δ and by the human otherwise. After a rejection, the rider waits with probability γ∈[0,1)[0,1), and the order is offered at once to another idle driver chosen at random; otherwise the order is lost. Each re-offer costs the rider ℓ≥0ℓ≥ 0, which counts in rider surplus and welfare. With γ=0=0 this is the model of Section 3, with GG the distribution of zz. We say that values are common when z=vz=v, so that every offer of an order has the same value.

Let At​(v)=𝔼⁡[αt​(z)∣v]A\_{t}(v)=[\_{t}(z) v] be the probability that one offer of a type-vv order is accepted when agents use threshold tt, where αt\_{t} is given by (9). A type-vv order is offered nt​(v)=1/(1−γ⁡(1−At​(v)))n\_{t}(v)=1/(1-(1-A\_{t}(v))) times in expectation and served with probability At​(v)​nt​(v)A\_{t}(v)n\_{t}(v). The idle mass and the equilibrium function become

| Iγ​(t)=1−ρ​∫At​nt​d​G0,Φγ​(t)=(t−θλ)​Iγ​(t)−ρ​∫nt​(v)​𝔼⁡[αt​(z)​(z−t)∣v]​dG0​(v).I_(t)=1- A\_{t}n\_{t}dG\_{0},_(t)=(t-_)I_(t)- n\_{t}(v)[\_{t}(z)(z-t) v]dG\_{0}(v). |
| (38) |
Idle drivers receive offers at rate ρ​∫nt​d​G0/Iγ​(t) n\_{t}dG\_{0}/I_(t), with values distributed in proportion to nt​(v)n\_{t}(v) times the distribution of zz given vv. Because the value of each offer is independent of the driver’s past, Lemma 2 applies to this stream, and tt is an equilibrium threshold if and only if Φγ​(t)=0_(t)=0 and Iγ​(t)>0I_(t)>0. With γ=0=0, nt≡1n\_{t} 1 and Φγ=Φ_=. Welfare is

| Wγ=ρ​∫(nt​(v)​𝔼⁡[αt​(z)​(z+s−k)∣v]−ℓ⁡(nt​(v)−1))​dG0​(v),W_=(n\_{t}(v)[\_{t}(z)(z+s-k) v]-ℓ(n\_{t}(v)-1))dG\_{0}(v), |
| (39) |
and driver earnings and platform utility follow from (4)–(5) in the same way, without the term in ℓℓ. In the first best a planner who sees vv and zz decides each offer.

#### Proposition 12 (Existence with re-offers).

Let ρ<1<1, δ>0>0, 𝔼⁡|z|<∞|z|<fty, and suppose that for every tt the set of types vv for which z⁡(v,ε)=tz(v,)=t with positive probability has G0G\_{0}-measure zero. Then for every γ∈[0,1)[0,1) an equilibrium exists.

#### Proposition 13 (Common values and a single threshold).

Let values be common and δ=1=1, and write L=ℓ​γ/(1−γ)L=ℓ/(1-). For every γ∈[0,1)[0,1) and ℓ≥0ℓ≥ 0:

(i) 
Φγ=Φ_=. The equilibrium thresholds, the orders served, driver earnings, and platform utility are those without re-offers, and under the conditions of Theorem 1 the equilibrium is unique. Every order below tEt\^{E} is offered 1/(1−γ)1/(1-) times in expectation and then lost.

(ii) 
Equilibrium welfare and rider surplus fall by ρ​L​G​(tE)(t\^{E}).

(iii) 
If ρ​G¯​(t∘−L)<1{G}(t^-L)<1, the first best accepts exactly the orders with z≥t∘−Lz≥ t^-L.

(iv) 
Hence equilibrium and first-best welfare equal those of the model without re-offers with s+Ls+L in place of ss, less the constant ρ​L L, and Theorem 2 and Proposition 6 (for δ=1=1) hold with s+Ls+L in place of ss.

(v) 
Each rejected order is offered 1/(1−γ)1/(1-) times in expectation across the market, each time to another idle driver, so a driver who lowers its threshold below tEt\^{E} receives more offers of low orders; yet tEt\^{E} remains every driver’s unique best response. The earnings gain of a single adopter in Proposition 4(i) is unchanged when tH=θ1t\_{H}=\_{1}.

(vi) 
For driver-aligned agents, a threshold tt with ρ​G¯​(t)<1{G}(t)<1 is implemented by an acceptance bonus bb and a rejection fee pp if and only if b⁡(1−ρ​G¯​(t))+p⁡(1+ρ​G​(t)/(1−γ))=K⁡(t)b(1-{G}(t))+p(1+ G(t)/(1-))=K(t), with KK as in (27).

Re-offers therefore change nothing of substance when every driver values an order alike and agents decide every offer: an order that one agent rejects is rejected by every other agent, and the only new cost is the rider’s wait before giving up. The fee needed to implement a threshold falls, because a rejected order comes back to the market and each rejection along the way incurs the fee.

#### Proposition 14 (Re-offers when decisions differ).

(i) 
Let values be common, δ∈(0,1)(0,1), and ℓ=0ℓ=0, and let tγt_ be an equilibrium threshold. As γ→1 1, equilibrium welfare minus ρ​S​(min⁡{tγ,tH})(\{t_,t\_{H}\}) tends to zero. In particular, if agents over-reject (tγ≥tHt_≥ t\_{H}), welfare tends to that of the market without agents.

(ii) 
Let capacity be slack in the first best. The first best accepts an offer of a type-vv order if and only if z≥c⁡(v)=k−s+γ⁡(V⁡(v)−ℓ)z≥ c(v)=k-s+(V(v)-ℓ), where V⁡(v)V(v) is the unique solution of V=𝔼⁡[max⁡{z+s−k,γ⁡(V−ℓ)}∣v]V=[\{z+s-k,\ (V-ℓ)\} v]. A common threshold attains the first best only if c⁡(v)c(v) is the same for almost every type whose conditional support of zz contains its cutoff. In particular, if two sets of types of positive probability have different values of VV and positive conditional densities of zz on an interval that contains both cutoffs, no common threshold attains the first best.

(iii) 
Compared with no disclosure, under which every offer is accepted, disclosure changes welfare by

| −ρ∫(1−σ)(mv+s−k)dG0+ρ∫σ(𝔼[z∣v,accepted]−mv)dG0−ρℓ∫(nt−1)dG0,-(1-)(m\_{v}+s-k)dG\_{0}+([z v,accepted]-m\_{v})dG\_{0}-ℓt(n\_{t}-1)dG\_{0}, |
where mv=𝔼⁡[z∣v]m\_{v}=[z v] and σ=At​nt=A\_{t}n\_{t} is the probability that a type-vv order is served. The first term is the value of lost orders, as in Proposition 6; the second is the gain from passing orders to drivers who value them more, which is zero with common values.

Part (i) shows that re-offers let people rescue the orders that agents reject, so that the loss from autonomy disappears when riders are patient and waiting is free. Different conditional distributions of zz do not suffice for part (ii): two types can have the same continuation value and hence the same cutoff. Parts (ii) and (iii) show the new force that match components bring: a rejection now passes the order to a driver who may value it more, which has social value of its own.

#### Which results survive

Table 7 summarizes. With common values and fully autonomous agents, every result for δ=1=1 survives, with s+Ls+L in place of ss, and the bonus–fee line changes as in Proposition 13(vi). Results that compare different autonomy levels or a mix of adopters do not carry over, because people then rescue some rejected orders. When decisions differ across offers, we have existence but not uniqueness, and we checked the other results numerically on 120 random markets with re-offers (B). Every market had a single equilibrium at every alignment, the equilibrium threshold rose with alignment, λ∗≤λD\^{*}≤\_{D} held, rider surplus was largest at λ=0=0, and a single adopter always gained. Welfare was single-peaked in alignment in 119 of the 120 markets. Four other results failed in some markets, always with match components and, except for the adoption result, only with γ≥0.6≥ 0.6: the platform’s utility was largest at an interior alignment in 9 markets (by up to 6%), drivers preferred fully loyal agents in 12, autonomy raised welfare although agents over-rejected in 9 (by up to 1.6%), and universal adoption raised driver earnings in 36 (by up to 22%). In each case, rejections hand orders to drivers who value them more, so that selective agents destroy less and their selectivity benefits the platform and drivers as a group.

Table 7: Which results survive re-offers. “Common values” means that every offer of an order has the same value and δ=1=1; “Decisions differ” covers δ<1<1 and match components.

| Result |
| Common values |
| Decisions differ |
| Theorem 1 (existence, uniqueness) |
| Holds (Proposition 13) |
| Existence proved; uniqueness in all numerical tests |
| Theorem 2(i)–(ii) |
| Holds with s+Ls+L while welfare is positive |
| λ∗≤λD\^{*}≤\_{D} and λR=0\_{R}=0 numerically; λP=0\_{P}=0 and λD<1\_{D}<1 can fail |
| Theorem 2(iii) |
| Holds with t∘−Lt^-L |
| Fails in general with match components (Proposition 14(ii)) |
| Proposition 3 (autonomy) |
| Not applicable (δ<1<1 means decisions differ) |
| Can fail with match components; with common values, the loss vanishes as γ→1 1 |
| Proposition 4 (adoption) |
| Single-adopter gain unchanged; universal adoption unchanged |
| Single adopter gains numerically; universal adoption can raise driver earnings |
| Proposition 5 (load) |
| Allocations as without re-offers; with ℓ>0ℓ>0, welfare falls by ρ​L​G​(tE) LG(t\^{E}) and can turn negative at high load, so the price of anarchy loses its meaning |
| Not examined |
| Proposition 6 (disclosure) |
| Holds with s+Ls+L |
| New term for better matches (Proposition 14(iii)) |
| Proposition 7 (bonus and fee) |
| Line changes (Proposition 13(vi)) |
| Not examined |

#### 9.2 The calibrated market with re-offers

In the New York data the time a driver takes to reach the rider varies widely across trips (10%, 50%, and 90% quantiles of 1.2, 3.6, and 9.2 minutes), and it is nearly unrelated to the order: its correlation with the fare is 0.06 and with the rest of the busy time 0.10. We therefore treat it as the match component and draw it independently at each offer from its empirical distribution. We use the specification of Section 7.7 with recorded pay, for a random sample of 20,000 orders. Each order keeps its fare, pay, trip miles, rider payment, and busy time net of the drive to the rider; the drawn drive sets the offer’s duration and the driver’s mileage cost. All other inputs are the baseline inputs of Table 3. We found no source for the probability γ that a rider waits after a rejection, so we vary it from 0 to 0.997. One indication is that Cohen et al. [2016], as reported by Romanyuk and Smolin [2019, footnote 18], estimate that a minute of extra waiting lowers the probability of requesting a ride by 1.7%; if a rejection costs the rider ten seconds, this points to values of γ close to one. The cost of a re-offer is 10 seconds of the rider’s time at $19 per hour, based on the mean matching time of 7.9 seconds in Karabulut et al. [2026], or 2 minutes as an alternative that also allows for a more distant second driver; both are assumptions.

Table 8: Calibrated market with re-offers and recorded pay (20,000 orders). Agents are fully autonomous and driver-aligned unless stated; the re-offer cost is 10 seconds of the rider’s time. Fleet earnings is the change in driver earnings when every driver adopts a fully autonomous, driver-aligned agent.

| Common values |
| Pickup times differ across offers |
| γ |
| PoA |
| PoA |
| PoA, λ=0=0 |
| PoA, δ=0.5=0.5 |
| Orders lost |
| Fleet earnings |
| 0 |
| 1.052 |
| 1.064 |
| 1.484 |
| 1.035 |
| 14.8% |
| −5.4%-5.4\% |
| 0.5 |
| 1.052 |
| 1.042 |
| 1.465 |
| 1.020 |
| 10.4% |
| −3.5%-3.5\% |
| 0.8 |
| 1.053 |
| 1.022 |
| 1.449 |
| 1.009 |
| 5.9% |
| −1.8%-1.8\% |
| 0.95 |
| 1.054 |
| 1.007 |
| 1.438 |
| 1.002 |
| 2.1% |
| −0.4%-0.4\% |
| 0.99 |
| 1.062 |
| 1.002 |
| 1.468 |
| 1.000 |
| 0.5% |
| +0.1%+0.1\% |
Table 8 and Figure 8 show the results. With common values, re-offers leave the price of anarchy of driver-aligned agents near 1.05, as Proposition 13 predicts, and the rise at high γ is the riders’ wait for orders that every agent rejects. Without re-offers, independent pickup draws give 1.064 instead of 1.052, because an order now meets a random pickup time rather than its own. When pickup times differ, re-offers remove most of the loss: the price of anarchy falls to 1.022 at γ=0.8=0.8 and 1.007 at γ=0.95=0.95, and the share of orders lost falls from 15% to 2%. With recorded pay, the orders that driver-aligned agents reject are short trips with a long drive to the rider (mean drive 7.9 minutes, against 4.1 for accepted orders, and mean trip 8.7 minutes, against 21.7), which a closer driver accepts. With a re-offer cost of 2 minutes the price of anarchy at γ=0.95=0.95 is 1.010. Agents aligned with the platform are a different matter. They reject orders by the platform’s margin, which does not depend on the driver, so every driver rejects the same orders, they lose 36–42% of orders at every γ, and the price of anarchy stays above 1.43. The single adopter gains 2.1% at every γ, and the harm of universal adoption to drivers shrinks from 5.4% to almost nothing as riders become patient. For very patient riders the planner also starts to re-offer orders to closer drivers: at γ=0.997=0.997 it re-offers 17% of orders, while the price of anarchy of driver-aligned agents is 1.001. These numbers rest on independent pickup draws. When the second driver is farther away than the first, as is likely when the nearest one declines, re-offers help less, and the low values at high γ are best read as a lower bound on the loss.

Figure 8: Calibrated market with re-offers and recorded pay. (a) Price of anarchy of driver-aligned agents as a function of the probability γ that a rider waits for a re-offer, with common values or pickup times that differ across offers, and with full (δ=1=1) or half (δ=0.5=0.5) autonomy. (b) Share of orders lost when pickup times differ, for driver-aligned agents with full or half autonomy and for agents aligned with the platform.

### 10 Discussion and conclusion

Personal AI agents can take over decisions that ride-hailing drivers and riders now make by hand, and they make them with more care for their user’s interest. Under single-offer dispatch, drivers who wait for better trips leave more drivers idle and so lower the rate at which every idle driver receives offers, which lowers drivers’ earnings. The welfare loss comes from the orders themselves: as in matching markets with the same dispatch structure [Romanyuk and Smolin, 2019, Chu et al., 2018], a rejected order is lost, and its value to the rider and the platform does not enter the driver’s calculation, so an agent that prices the option value of waiting exactly rejects more orders than is efficient. We studied what delegation adds to this known loss. When agents and people share decisions, an equilibrium exists exactly when a load condition holds and is then unique. With a commission proportional to the fare, welfare is single-peaked in alignment, and the alignment that maximizes drivers’ earnings is not full loyalty, although every driver choosing alone prefers a loyal agent. When agents reject orders that people would accept and are at least as selective as a planner, more autonomy lowers welfare and rider surplus, and loyal agents also lower their own drivers’ earnings; adopting an agent is individually profitable but collectively harmful for drivers. None of this happens when values are concentrated or load is low enough that agents reject nothing. With agents on both sides, an equilibrium exists, rider agents shift surplus from drivers to riders when drivers decide for themselves, and a large enough cancellation fee removes cancellations. Other findings rest on numerical evidence only: the peak of the loss at intermediate load, the interaction between agents on the two sides, and the uniqueness of the two-sided equilibrium beyond special cases.

The calibration to New York changed our reading of the theory in one respect. Drivers there are paid by the mile and the minute under a regulated minimum, not a share of the fare, and on 16% of trips they received more than the rider’s fare. With recorded pay and trip durations, fully autonomous driver-aligned agents lose 3–15% of first-best welfare across our inputs, 5% with baseline inputs, and lower fleet earnings by 3–7%; a proportional commission would give a loss of about 8% at baseline. Agents that serve the platform’s margin for one driver lose 21–40% of welfare, because they reject every trip on which the margin is negative, and welfare is highest at an alignment close to full loyalty. When pay and the fare rank orders differently, alignment decides which orders are rejected, not only how many. The pay rule thus matters more for the loss than the agent’s alignment, and pay that is nearly uniform per unit of time already removes much of the incentive to reject. Re-offering rejected orders to other drivers with different pickup times removes most of the remaining loss of driver-aligned agents if riders are patient, but not the loss of agents aligned with the platform, which every driver’s agent would share. Letting pickup times fall with the number of idle drivers changes these numbers little at New York’s load, because the shorter pickups that rejections bring are worth far less than the trips rejected; at higher loads it favors agents, which turn down distant pickups, provided unassisted drivers keep the acceptance rule observed in the data.

The results point to several levers. A per-trip acceptance bonus combined with a per-rejection fee implements the efficient threshold, and a suitable split leaves drivers, the platform, and riders better off than the unregulated agent equilibrium; a pure bonus or a pure fee puts almost the whole cost on one side. Pay that is uniform per unit of time removes the incentive to reject without any transfer that depends on the decision. Requiring a person to confirm automated rejections caps agents’ selectivity at the human level. Routing rules [Chu et al., 2018, Castro et al., 2021] and information design [Romanyuk and Smolin, 2019] restore efficiency for self-interested drivers without transfers, and whether they work for agents with other alignments is open. On the rider side, a fee paid to the driver when a rider’s agent cancels removes cancellations whatever the agents’ alignment and autonomy.

For providers of personal agents and for regulators, alignment is a design choice with market-wide consequences, but the right design depends on how drivers are paid. Under a proportional commission, agents aligned with the platform are close to efficient and drivers as a group would prefer them. Under pay by the mile and minute, the same agents are the worst choice. A platform that coordinates all agents behaves differently again: it does not reject an order to keep a driver free, but it does reject orders on which it loses money. Transparency about what personal agents optimize, and about the pay rule they respond to, therefore matters for efficiency, not only for the fairness concerns that motivate current oversight of algorithmic management in platform work.

The model is deliberately stylized, and its limitations suggest further work. Pickup times depend on the number of idle drivers only in the calibrated market, through one function for the whole city whose elasticity we take from other work; prices, demand, and the number of drivers online do not respond to agents. Re-offers are studied with independent pickup draws and a constant probability that the rider waits, and the rider side with new requests that are fresh orders; both assumptions favor the results that re-offers and selective driver agents reduce the loss. Agents know the equilibrium offer rate, and autonomy is a random division of decisions, not a person confirming a recommendation. The calibration uses one month of completed trips in one city and does not observe declined offers, unserved requests, drivers online by hour, or how long riders wait after a rejection; it takes driver costs, rider surplus, and the platform’s value beyond its margin from other studies or from assumptions. Data on offers and acceptance decisions would sharpen it. Finally, we have taken the agents’ objectives as given. How an agent learns its user’s preferences, and how personal agents interact with the platform’s own dispatching agents, are natural next questions.

### Appendix A Proofs

#### Proof of Lemma 1

Substituting λ=0=0 and λ=1=1 in (8) gives θ0\_{0} and θ1\_{1}. Write q=wH/wP=λ​U¯P/((1−λ)​U¯H)q=w\_{H}/w\_{P}={U}\_{P}/((1-){U}\_{H}), which is continuous and strictly increasing in λ∈[0,1)[0,1) and tends to ∞fty as λ→1 1. Then θλ=(q​k−β)/(q⁡(1−c)+c)_=(qk-)/(q(1-c)+c) and

| d​θλd​q=k⁡(q⁡(1−c)+c)−(q​k−β)​(1−c)(q⁡(1−c)+c)2=k​c+β⁡(1−c)(q⁡(1−c)+c)2>0.{d_}{dq}={k(q(1-c)+c)-(qk-)(1-c)}{(q(1-c)+c)\^{2} }={kc+(1-c)}{(q(1-c)+c)\^{2} }>0. |
Since θλ→θ1_\_{1} as q→∞qfty, θλ≤θ1_≤\_{1}. If k​c+β⁡(1−c)=0kc+(1-c)=0, θλ_ is constant and the inequality still holds. □

#### Proof of Lemma 2

Renewal reward. Starting idle, offers arrive at rate μ and each is accepted with probability A=∫αx​𝑑GA=t\_{x}dG, so the expected idle time before an acceptance is 1/(μ​A)1/( A), followed by a service of mean one. The expected reward per cycle, in units of aλa_, is ∫αx​(z)​(z−θλ)​𝑑G/At\_{x}(z)(z-_)dG/A. The renewal-reward theorem gives (14) (and Γ=0=0 if A=0A=0).

Reduction to thresholds. Let xx be any policy and Γ0=Γ⁡(x)\_{0}=(x), so that μ​∫αx​(z)​(z−θλ−Γ0)​𝑑G=Γ0\_{x}(z)(z-_-\_{0})dG=\_{0}. The threshold policy x0(z)=𝟙{z≥θλ+Γ0}x\_{0}(z)={1}\{z≥_+\_{0}\} maximizes ∫δ​x​(z)​(z−θλ−Γ0)​𝑑Gt x(z)(z-_-\_{0})dG pointwise, and the human part of α does not depend on xx, so μ​∫αx0​(z−θλ−Γ0)​𝑑G≥Γ0\_{x\_{0} }(z-_-\_{0})dG≥\_{0}, which is equivalent to Γ⁡(x0)≥Γ0(x\_{0})≥\_{0} (Dinkelbach’s argument, Dinkelbach, 1967). Hence the supremum of Γ over all policies equals the supremum over threshold policies, and a non-threshold policy that differs from the optimal threshold on a set of positive measure is strictly worse.

Optimal threshold. For a threshold tt write Γ⁡(t)(t). Since ∫αt​(z)​(z−θλ)​𝑑G=N⁡(t)+(t−θλ)​Q​(t)t\_{t}(z)(z-_)dG=N(t)+(t-_)Q(t) and Q′​(t)=−δ​g​(t)Q^(t)=- g(t),

| Γ′​(t)=μ​δ​g​(t)1+μ​Q​(t)​[Γ⁡(t)−(t−θλ)]=−μ​δ​g​(t)(1+μ​Q​(t))2​f​(t),f⁡(t)=t−θλ−μ​N​(t).^(t)={(t)}{1+ Q(t)}[(t)-(t-_)]=-{(t)}{(1+ Q(t))\^{2} }f(t), f(t)=t-_- N(t). |
Because N′​(t)=−Q​(t)N^(t)=-Q(t), f′​(t)=1+μ​Q​(t)>0f^(t)=1+ Q(t)>0, and f⁡(t)→±∞f(t) as t→±∞t, so ff has a unique root t∗​(μ)t\^{*}(), and Γ increases before it and decreases after it. Hence t∗​(μ)t\^{*}() is the unique maximizer, and Γ∗=Γ⁡(t∗)=t∗−θλ\^{*}=(t\^{*})=t\^{*}-_. The threshold policy at θλ_ has Γ≥0≥ 0, because the agent’s own acceptances have z≥θλz≥_ and the human’s have z≥tH≥θ1≥θλz≥ t\_{H}≥\_{1}≥_ by Assumption 2 and Lemma 1; it is strictly positive because θλ<z¯_<{z} and g>0g>0. Thus Γ∗>0\^{*}>0 and N⁡(t∗)=Γ∗/μ>0N(t\^{*})=\^{*}/>0. Implicit differentiation of f⁡(t∗,μ)=0f(t\^{*},)=0 gives ∂t∗/∂μ=N⁡(t∗)/(1+μ​Q​(t∗))>0 t\^{*}/=N(t\^{*})/(1+ Q(t\^{*}))>0. □

#### Proof of Theorem 1

By Lemma 2, every driver’s best response to μ is the same threshold, so every equilibrium is symmetric, and tt is an equilibrium if and only if ρ​Q​(t)<1 Q(t)<1 and t=t∗​(μ​(t))t=t\^{*}((t)), i.e., t−θλ=ρ​N​(t)/(1−ρ​Q​(t))t-_= N(t)/(1- Q(t)), i.e., Φ⁡(t)=0(t)=0 with t∈𝒯tT (Lemma 2 gives t>θλt>_).

(i) QQ and NN are continuous with Q′=−δ​gQ^=- g and N′=−QN^=-Q wherever gg is continuous, so differentiating (16) gives (17) on (θλ,∞)(_,fty), and Φ is strictly increasing there. At θλ_, Φ⁡(θλ)=−ρ​N​(θλ)<0(_)=- N(_)<0, because N⁡(θλ)=δ​Π​(θλ)+(1−δ)​∫tH∞(z−θλ)​𝑑G>0N(_)=(_)+(1-)t\_{t\_{H} }\^{fty}(z-_)dG>0 when θλ<z¯_<{z} and tH≥θλt\_{H}≥_. Since Φ′≥1^≥ 1, Φ⁡(t)→∞(t)fty. Hence Φ has exactly one root t†>θλt^>_.

(ii) NN is non-increasing and positive at θλ_, so tN>θλt\_{N}>_ and N>0N>0 exactly on (−∞,tN)(-fty,t\_{N}). At the root, (t†−θλ)​(1−ρ​Q​(t†))=ρ​N​(t†)(t^-_)(1- Q(t^))= N(t^) with t†>θλt^>_, so 1−ρ​Q​(t†)1- Q(t^) has the sign of N⁡(t†)N(t^). Suppose ρ​Q​(tN)<1 Q(t\_{N})<1. If ρ​Q​(t†)≥1 Q(t^)≥ 1, then N⁡(t†)≤0N(t^)≤ 0, so t†≥tNt^≥ t\_{N}, and since QQ is non-increasing, ρ​Q​(t†)≤ρ​Q​(tN)<1 Q(t^)≤ Q(t\_{N})<1, a contradiction. Hence t†∈𝒯t^T is the unique equilibrium. Conversely, suppose ρ​Q​(tN)≥1 Q(t\_{N})≥ 1. Every t∈𝒯tT then satisfies Q⁡(t)<Q⁡(tN)Q(t)<Q(t\_{N}), so t>tNt>t\_{N} and N⁡(t)≤0N(t)≤ 0; hence Φ⁡(t)≥(t−θλ)​(1−ρ​Q​(t))>0(t)≥(t-_)(1- Q(t))>0, and Φ has no root in 𝒯T. If δ=1=1, N=ΠN= is positive below z¯{z} and Q⁡(z¯)=0Q({z})=0.

(iii) If δ=1=1, Q⁡(tN)=0Q(t\_{N})=0. If ρ​G¯​(tH)<1{G}(t\_{H})<1 and tH<z¯t\_{H}<{z}, then N⁡(tH)=Π⁡(tH)>0N(t\_{H})=(t\_{H})>0, so tN>tHt\_{N}>t\_{H} and ρ​Q​(tN)≤ρ​Q​(tH)=ρ​G¯​(tH)<1 Q(t\_{N})≤ Q(t\_{H})={G}(t\_{H})<1; if tH≥z¯t\_{H}≥{z}, the human part of QQ vanishes and Q⁡(tN)=δ​G¯​(tN)=0Q(t\_{N})={G}(t\_{N})=0. □

#### Proof of Lemma 3

With tH≤z¯t\_{H}≤{z}, for t≤z¯t≤{z} we have Q⁡(t)=1Q(t)=1 and N⁡(t)=m−tN(t)=m-t, so Φ⁡(t)=(t−θλ)​(1−ρ)−ρ⁡(m−t)=t−θλ−ρ⁡(m−θλ)(t)=(t-_)(1-)-(m-t)=t-_-(m-_). If (19) holds, then z¯>θλ{z}>_ and Φ⁡(z¯)≥0({z})≥ 0, so by Theorem 1 the root satisfies tE≤z¯t\^{E}≤{z}, with idle mass 1−ρ>01->0; every order is accepted by agents and humans. If (19) fails, either z¯≤θλ<tE{z}≤_<t\^{E}, or Φ⁡(z¯)<0({z})<0 and tE>z¯t\^{E}>{z}. When every order is accepted, the outcome is that of full acceptance whatever λ and δ. □

#### Proof of Proposition 1

Parts (i)–(iii) follow from the implicit function theorem applied to Φ⁡(tE,θλ,ρ,δ)=0(t\^{E};_,,)=0 with Φ′>0^>0. We have ∂Φ/∂θλ=−(1−ρ​Q)/_=-(1- Q) and ∂Φ/∂ρ=−(t−θλ)​Q−N<0/=-(t-_)Q-N<0 (note N⁡(tE)=(tE−θλ)​(1−ρ​Q)/ρ>0N(t\^{E})=(t\^{E}-_)(1- Q)/>0). For δ, ∂Q/∂δ=G¯​(t)−G¯​(tH) Q/={G}(t)-{G}(t\_{H}) and

| ∂N∂δ=Π⁡(t)−Π⁡(tH)+(t−tH)​G¯​(tH)=∫tHt(G¯​(tH)−G¯​(u))​𝑑u=∫tHt(t−z)​𝑑G​(z),{ N}=(t)-(t\_{H})+(t-t\_{H}){G}(t\_{H})=t\_{t\_{H} }\^{t}({G}(t\_{H})-{G}(u))du=t\_{t\_{H} }\^{t}(t-z)dG(z), |
where integrals are signed and the last step exchanges the order of integration. Hence

| ∂Φ∂δ=ρ⁡(t−θλ)​(G¯​(tH)−G¯​(t))−ρ​∫tHt(t−z)​𝑑G=ρ​∫tHt(z−θλ)​𝑑G​(z),=(t-_)({G}(t\_{H})-{G}(t))-\_{t\_{H} }\^{t}(t-z)dG=\_{t\_{H} }\^{t}(z-_)dG(z), |
which gives (iii); its sign is that of t−tHt-t\_{H} because z−θλ≥tH−θλ≥0z-_≥ t\_{H}-_≥ 0 between tHt\_{H} and tt. For (iv), Q⁡(tH)=G¯​(tH)Q(t\_{H})={G}(t\_{H}) and N⁡(tH)=Π⁡(tH)N(t\_{H})=(t\_{H}) for every δ, so Φ⁡(tH)=(tH−θλ)​(1−ρ​G¯​(tH))−ρ​Π​(tH)(t\_{H})=(t\_{H}-_)(1-{G}(t\_{H}))-(t\_{H}) does not depend on δ. If tH>θλt\_{H}>_, the monotonicity of Φ on (θλ,∞)(_,fty) (Theorem 1(i)) gives tE>tHt\^{E}>t\_{H} if and only if Φ⁡(tH)<0(t\_{H})<0, which is (20). If tH=θλt\_{H}=_, then tE>tHt\^{E}>t\_{H}, the left side of (20) is zero, and the right side is positive. With λ=1=1 and tH=θ1t\_{H}=\_{1} the left side is zero. □

#### Proof of Proposition 2

(i) Fix the offer rate μ. By the renewal-reward theorem, a policy that accepts an order with probability α earns Γ⁡(α)=μ​𝔼⁡[α​rλ]/(1+μ​𝔼⁡[α​x])()=[ r_]/(1+[ x]) per unit of time. As in the proof of Lemma 2, for Γ0=Γ⁡(α)\_{0}=() the policy 𝟙{rλ≥Γ0x}{1}\{r_≥\_{0}x\} maximizes 𝔼⁡[α⁡(rλ−Γ0​x)][(r_-\_{0}x)] pointwise and earns at least Γ0\_{0}, so optimal policies accept if and only if rλ≥Γ​xr_≥ x for the optimal rate Γ, which solves Γ=μ​𝔼⁡[(rλ−Γ​x)+]=[(r_- x)\^{+}]; the right side is non-increasing in Γ, so the solution is unique, and since rλ/xr_/x has no atoms, policies that differ from it on a set of positive probability earn less. In a stationary outcome the idle mass is I=1−ρ​𝔼⁡[α​x]I=1-[ x] and μ=ρ/I=/I, so 1+μ​𝔼⁡[α​x]=1/I1+[ x]=1/I and the optimality condition Γ⁡(1+μ​𝔼⁡[α​x])=μ​𝔼⁡[α​rλ](1+[ x])=[ r_] becomes (21). Conversely, a root of (21) with positive idle mass is an equilibrium. Let F(Γ)=Γ−ρ𝔼[rλ𝟙{rλ≥Γx}]F()=-[r\_{1}\{r_≥ x\}]. For 0≤Γ1<Γ20≤\_{1}<\_{2}, F(Γ2)−F(Γ1)=Γ2−Γ1+ρ𝔼[rλ𝟙{Γ1x≤rλ<Γ2x}]≥Γ2−Γ1F(\_{2})-F(\_{1})=\_{2}-\_{1}+[r\_{1}\{\_{1}x≤ r_<\_{2}x\}]≥\_{2}-\_{1}, because rλ≥0r_≥ 0 on that set. Since F⁡(0)=−ρ​𝔼⁡[rλ+]<0F(0)=-[r_\^{+}]<0, FF has exactly one positive root. At the root, the accepted orders satisfy rλ≥Γ​xr_≥ x, so Γ=ρ​𝔼⁡[α​rλ]≥ρ​Γ​𝔼⁡[α​x]=[ r_]≥[ x], with strict inequality because rλ>Γ​xr_> x on accepted orders of positive probability (otherwise Γ=0=0); hence ρ​𝔼⁡[α​x]<1[ x]<1.

(ii) With rλ=aλ​x​(z−θλ)r_=a_x(z-_), the agent accepts if and only if z≥t=θλ+Γ/aλz≥ t=_+/a_, and humans accept if and only if z≥tHz≥ t\_{H}, so the acceptance probability α is a function of zz. Then 𝔼⁡[α​rλ]=aλ​∫α⁡(z)​(z−θλ)​𝑑G~[ r_]=a_t(z)(z-_)d{G}, the busy mass is ρ​𝔼⁡[α​x]=ρ​∫α​𝑑G~[ x]={G}, and welfare, driver earnings, and platform utility are ρ​𝔼⁡[α​x​(⋅)]=ρ​∫α⁡(⋅)​𝑑G~[ x()]=()d{G} with the per-unit-time values of Section 3. The stationarity condition Γ=ρ​𝔼⁡[α​rλ]=[ r_] for general δ (the argument of (i) does not use δ=1=1) becomes t−θλ=ρ⁡[δ​∫t∞(z−θλ)​𝑑G~+(1−δ)​∫tH∞(z−θλ)​𝑑G~]t-_=[\_{t}\^{fty}(z-_)d{G}+(1-)t\_{t\_{H} }\^{fty}(z-_)d{G}], which is Φ⁡(t)=0(t)=0 with G~{G} in place of GG. The planner maximizes ρ​∫α⁡(z+s−k)​𝑑G~(z+s-k)d{G} subject to ρ​∫α​𝑑G~≤1{G}≤ 1, which is the first-best problem with G~{G}. Part (iii) is illustrated in Section 7.7. □

#### Proof of Theorem 2

By (22), ∂Vκ/∂tE=−ρ​δ​(tE−κ)​g​(tE) V_/ t\^{E}=-(t\^{E}-)g(t\^{E}), and by Proposition 1(i) and Lemma 1, tEt\^{E} is continuous and strictly increasing in λ. Hence VκV_ is non-decreasing in λ while tE<κt\^{E}< and non-increasing while tE>κt\^{E}>, strictly where g⁡(tE)>0g(t\^{E})>0, which gives weak single-peakedness and the stated maximizers. Rider surplus is proportional to Q⁡(tE)Q(t\^{E}), which decreases in tEt\^{E}, so λR=0\_{R}=0. Since tE​(λ)>θλ≥θ0t\^{E}()>_≥\_{0} (Theorem 1), λP=0\_{P}=0. The maximizer λκ^ is non-decreasing in κ, and t∘≤θ1t^≤\_{1}, so λ∗≤λD\^{*}≤\_{D}. Driver earnings are (1−c)​Vθ1(1-c)V\_{\_{1} }, and Vθ1​(λ)=Vθ1​(1)+ρ​δ​∫tE​(λ)tE​(1)(z−θ1)​𝑑GV\_{\_{1} }()=V\_{\_{1} }(1)+\_{t\^{E}()}\^{t\^{E}(1)}(z-\_{1})dG for tE​(λ)≥θ1t\^{E}()≥\_{1}; since tE​(1)>θ1t\^{E}(1)>\_{1} and tEt\^{E} is continuous in λ, choosing λ<1<1 with θ1<tE​(λ)<tE​(1)\_{1}<t\^{E}()<t\^{E}(1) raises earnings strictly if G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}), so then λD<1\_{D}<1. This proves (i) and (ii), and the price of anarchy is weakly single-troughed where WE>0W\^{E}>0 because W∘W^ does not depend on λ. For (iii), under slack capacity W∘=ρ​S​(t∘)W^= S(t^); if tE​(0,1)<t∘<tE​(1,1)t\^{E}(0,1)<t^<t\^{E}(1,1), continuity gives λ∗\^{*} with tE​(λ∗,1)=t∘t\^{E}(\^{*},1)=t^ and welfare ρ​S​(t∘) S(t^). For δ<1<1, WE=ρ⁡[δ​S​(tE)+(1−δ)​S​(tH)]≤ρ⁡[δ​S​(t∘)+(1−δ)​S​(tH)]<ρ​S​(t∘)W\^{E}=[ S(t\^{E})+(1-)S(t\_{H})]≤[ S(t^)+(1-)S(t\_{H})]< S(t^), because S⁡(t∘)−S⁡(tH)=∫t∘tH(z−t∘)​𝑑G>0S(t^)-S(t\_{H})=t\_{t^}\^{t\_{H} }(z-t^)dG>0 when G⁡(tH)>G⁡(t∘)G(t\_{H})>G(t^). □

#### Proof of Proposition 3

Write t=tE​(δ)t=t\^{E}(), which is continuously differentiable in δ, and u=ρ​δ​(t−θλ)​g​(t)≥0u=(t-_)g(t)≥ 0, so that Φ′=1+u^=1+u. By (22) and Proposition 1(iii),

| 1ρd​Vκd​δ=−∫tHt(z−κ)dG−δ(t−κ)g(t)d​td​δ=−∫tHt(z−κ)dG+t−κt−θλu1+u∫tHt(z−θλ)dG.{1}{dV_}{d}=-t\_{t\_{H} }\^{t}(z-)dG-(t-)g(t){dt}{d}=-t\_{t\_{H} }\^{t}(z-)dG+{t-}{t-_}{u}{1+u}t\_{t\_{H} }\^{t}(z-_)dG. |
Under (20), t>tH≥θλt>t\_{H}≥_. For κ≤θλ≤_, the function h⁡(z)=(z−κ)/(z−θλ)=1+(θλ−κ)/(z−θλ)h(z)=(z-)/(z-_)=1+(_-)/(z-_) is non-increasing on (θλ,t](_,t], so ∫tHt(z−κ)​𝑑G=∫tHth⁡(z)​(z−θλ)​𝑑G≥h⁡(t)​∫tHt(z−θλ)​𝑑Gt\_{t\_{H} }\^{t}(z-)dG=t\_{t\_{H} }\^{t}h(z)(z-_)dG≥ h(t)t\_{t\_{H} }\^{t}(z-_)dG. Since u/(1+u)<1u/(1+u)<1 and ∫tHt(z−θλ)​𝑑G≥0t\_{t\_{H} }\^{t}(z-_)dG≥ 0, the derivative is non-positive, and it is negative when G⁡(t)>G⁡(tH)G(t)>G(t\_{H}). Under over-rejection tEt\^{E} moves toward tHt\_{H} as δ grows (Proposition 1(iii)), so tE​(δ)≥tE​(1)t\^{E}()≥ t\^{E}(1), and G⁡(tE​(1))>G⁡(tH)G(t\^{E}(1))>G(t\_{H}) makes the derivative negative for every δ. Part (i) takes κ=t∘≤θλ=t^≤_ and part (iii) takes κ=θ1=θλ=\_{1}=_ when λ=1=1. For (ii), rider surplus is ρ​s​Q​(tE) sQ(t\^{E}), and dQ(tE)/dδ=−∫tHtdG+u1+u∫tHtz−θλt−θλdG<0dQ(t\^{E})/d=-t\_{t\_{H} }\^{t}dG+{u}{1+u}t\_{t\_{H} }\^{t}{z-_}{t-_}dG<0 by the same argument, because the fraction in the integrand is at most one. □

#### Proof of Proposition 4

With λ=1=1, θλ=θ1=tH_=\_{1}=t\_{H}, and the agent’s objective is the driver’s earnings divided by (1−c)(1-c). (i) In the market without agents μ0=ρ/(1−ρ​G¯​(θ1))\_{0}=/(1-{G}(\_{1})). A driver with an agent can replicate the human rule, so the driver’s optimal earnings are at least the human’s; they are strictly higher because the unique optimal threshold t∗​(μ0)t\^{*}(\_{0}) solves t−θ1=μ0​N​(t)t-\_{1}=\_{0}N(t) and μ0​N​(θ1)=μ0​Π​(θ1)>0\_{0}N(\_{1})=\_{0}(\_{1})>0, so t∗​(μ0)>θ1=tHt\^{*}(\_{0})>\_{1}=t\_{H}, and t∗​(μ0)≥tE​(1)t\^{*}(\_{0})≥ t\^{E}(1) because μ0\_{0} exceeds the offer rate at tE​(1)t\^{E}(1); by the assumption G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}) the two policies differ on a set of positive probability, and the optimum is unique (Lemma 2). (ii) Aggregate earnings are (1−c)​Vθ1(1-c)V\_{\_{1} }, and Vθ1​(δ)=ρ​∫θ1∞(z−θ1)​𝑑G−ρ​δ​∫θ1tE(z−θ1)​𝑑GV\_{\_{1} }()=\_{\_{1} }\^{fty}(z-\_{1})dG-\_{\_{1} }\^{t\^{E} }(z-\_{1})dG, which is below its value at δ=0=0 because tE​(δ)≥tE​(1)t\^{E}()≥ t\^{E}(1) and G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}); it decreases in δ by Proposition 3(iii). (iii) A driver of type jj with acceptance probability QjQ\_{j} is idle a share 1/(1+μ​Qj)1/(1+ Q\_{j}) of the time, so μ solves F⁡(μ,ω)=μ⁡[ω/(1+μ​QA​(μ))+(1−ω)/(1+μ​QH)]=ρF(,)=[/(1+ Q\_{A}())+(1-)/(1+ Q\_{H})]=, with QA​(μ)=G¯​(t∗​(μ))Q\_{A}()={G}(t\^{*}()) and QH=G¯​(θ1)Q\_{H}={G}(\_{1}). Each term μ/(1+μ​Qj)/(1+ Q\_{j}) is strictly increasing in μ (for adopters because QAQ\_{A} decreases in μ, Lemma 2), F⁡(0,ω)=0F(0,)=0, and F⁡(μ,ω)F(,) exceeds ρ for large μ (if ω>0>0 because QA​(μ)→0Q\_{A}() 0; if ω=0=0 because ρ​G¯​(θ1)<1{G}(\_{1})<1), so μ⁡(ω)() is unique. Since t∗​(μ)≥tE​(1)t\^{*}()≥ t\^{E}(1) for every μ in the relevant range and G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}), QA<QHQ\_{A}<Q\_{H} and ∂F/∂ω>0 F/>0, so μ is strictly decreasing in ω. A non-adopter earns (1−c)​μ​∫θ1∞(z−θ1)​𝑑G/(1+μ​G¯​(θ1))(1-c)\_{\_{1} }\^{fty}(z-\_{1})dG/(1+{G}(\_{1})), which increases in μ and hence decreases in ω. Adopters face the same μ and earn strictly more by the argument in (i). □

#### Proof of Proposition 5

(i) As ρ→0 0, Φ⁡(tE)=0(t\^{E})=0 gives tE−θλ=ρ​N​(tE)/(1−ρ​Q​(tE))→0t\^{E}-_= N(t\^{E})/(1- Q(t\^{E})) 0, capacity is slack, θ^λ=θλ_=_, and W∘=ρ​S​(t∘)W^= S(t^), WE=ρ⁡[δ​S​(tE)+(1−δ)​S​(tH)]W\^{E}=[ S(t\^{E})+(1-)S(t\_{H})]; continuity of SS gives the limit. (ii) Let δ=1=1 and q=ρ​G¯​(tE)∈(0,1)q={G}(t\^{E})(0,1). Since Π⁡(t)=∫tz¯G¯​(u)​𝑑u≤(z¯−t)​G¯​(t)(t)=t\_{t}\^{ {z} }{G}(u)du≤({z}-t){G}(t), Φ⁡(tE)=0(t\^{E})=0 implies (tE−θλ)​(1−q)≤q⁡(z¯−tE)(t\^{E}-_)(1-q)≤ q({z}-t\^{E}). As ρ→∞, t¯1→z¯{t}\_{1}{z} and tE>t¯1t\^{E}>{t}\_{1}, so 1−q≤(z¯−tE)/(tE−θλ)→01-q≤({z}-t\^{E})/(t\^{E}-_) 0. For large ρ the first-best threshold is t¯1{t}\_{1} and W∘/WE=S⁡(t¯1)/S⁡(tE)W^/W\^{E}=S({t}\_{1})/S(t\^{E}). Writing S⁡(t)=G¯​(t)​(e⁡(t)+s−k)S(t)={G}(t)(e(t)+s-k) with e⁡(t)=𝔼⁡[z∣z>t]∈[t,z¯]e(t)=[z z>t][t,{z}], we get W∘/WE=q−1​(e⁡(t¯1)+s−k)/(e⁡(tE)+s−k)→1W^/W\^{E}=q\^{-1}(e({t}\_{1})+s-k)/(e(t\^{E})+s-k) 1 because z¯+s−k>0{z}+s-k>0.

Pareto tails. If G¯​(t)=(tm/t)a{G}(t)=(t\_{m}/t)\^{a} for t≥tmt≥ t\_{m} with a>1a>1, then Π⁡(t)=t​G¯​(t)/(a−1)(t)=t{G}(t)/(a-1) and e⁡(t)=a​t/(a−1)e(t)=at/(a-1). As ρ→∞, tE→∞t\^{E}fty, and Φ⁡(tE)=0(t\^{E})=0 gives (1−q)​(1−θλ/tE)=q/(a−1)(1-q)(1-_/t\^{E})=q/(a-1), so q→(a−1)/aq(a-1)/a. Since G¯​(tE)/G¯​(t¯1)=q=(t¯1/tE)a{G}(t\^{E})/{G}({t}\_{1})=q=({t}\_{1}/t\^{E})\^{a}, W∘/WE→q−1​t¯1/tE=q1/a−1=(a/(a−1))(a−1)/aW^/W\^{E} q\^{-1}{t}\_{1}/t\^{E}=q\^{1/a-1}=(a/(a-1))\^{(a-1)/a}. □

#### Proof of Proposition 6

Under no disclosure every order has value mm. Let the agent accept with probability qq; humans accept since m≥tHm≥ t\_{H}, and Q=δ​q+1−δQ= q+1-. If q=1q=1, μ=ρ/(1−ρ)=/(1-) and the agent’s gain is μ⁡(m−θλ)/(1+μ)=ρ⁡(m−θλ)<m−θλ(m-_)/(1+)=(m-_)<m-_, so accepting is a strict best response. If q<1q<1 in equilibrium, the agent must weakly prefer rejecting, i.e., m−θλ≤Γ=μ​Q​(m−θλ)/(1+μ​Q)<m−θλm-_≤= Q(m-_)/(1+ Q)<m-_, a contradiction. Hence all orders are accepted and welfare is ρ⁡(m+s−k)=ρ​∫(z+s−k)​𝑑G(m+s-k)=(z+s-k)dG for any GG with mean mm. Under disclosure, welfare is ρ⁡[δ​S​(tE)+(1−δ)​S​(tH)][ S(t\^{E})+(1-)S(t\_{H})]; subtracting gives (26). If z¯≥t∘{z}≥ t^ the integrands in (26) are non-negative and positive wherever orders are rejected, so welfare is strictly lower whenever orders of positive probability are rejected. □

#### Proof of Proposition 7

With bonus bb and fee pp, the renewal-reward gain of a threshold tt (in driver currency, δ=1=1) is Γ⁡(t)=μ⁡[A⁡(t)]/(1+μ​G¯​(t))(t)=[A(t)]/(1+{G}(t)) with A⁡(t)=∫t∞((1−c)​z−k+b)​𝑑G−p​G​(t)A(t)=t\_{t}\^{fty}((1-c)z-k+b)dG-pG(t). As in Lemma 2, Γ′​(t)=μ​g​(t)​[Γ⁡(t)−((1−c)​t−k+b+p)]/(1+μ​G¯​(t))^(t)= g(t)[(t)-((1-c)t-k+b+p)]/(1+{G}(t)), and f⁡(t)=(1−c)​t−k+b+p−Γ⁡(t)f(t)=(1-c)t-k+b+p-(t) satisfies f′=1−c>0f^=1-c>0 wherever f=0f=0, so ff has at most one root and the optimal threshold is the unique solution of (1−c)​t−k+b+p=Γ⁡(t)(1-c)t-k+b+p=(t); the Dinkelbach argument again rules out non-threshold policies. In equilibrium μ=ρ/(1−ρ​G¯​(t))=/(1-{G}(t)), so μ/(1+μ​G¯​(t))=ρ/(1+{G}(t))= and the condition at t=t∘t=t^ reads (1−c)​(t∘−θ1)+b+p=ρ⁡(1−c)​∫t∘∞(z−θ1)​𝑑G+b​G¯​(t∘)−p​G​(t∘)](1-c)(t^-\_{1})+b+p=[(1-c)t\_{t^}\^{fty}(z-\_{1})dG+b{G}(t^)-pG(t^)], which rearranges to (27). Since ∫t∘∞(z−θ1)​𝑑G=Π⁡(t∘)−(θ1−t∘)​G¯​(t∘)t\_{t^}\^{fty}(z-\_{1})dG=(t^)-(\_{1}-t^){G}(t^), K≥(1−c)​(θ1−t∘)​(1−ρ​G¯​(t∘))>0K≥(1-c)(\_{1}-t^)(1-{G}(t^))>0. (i) With p=0p=0, b∗=K/(1−ρ​G¯​(t∘))b\^{*}=K/(1-{G}(t^)), and (1−c)​(θ1−t∘)=c​k+(1−c)​s(1-c)(\_{1}-t^)=ck+(1-c)s gives (28); a pure bonus is equivalent to lowering the driver’s cost to k−bk-b, so uniqueness follows from Theorem 1. (ii) is immediate. (iii) At t∘t^, driver earnings are E=ρ⁡(1−c)​∫t∘∞(z−θ1)​𝑑G+b​G¯​(t∘)−p​G​(t∘)]E=[(1-c)t\_{t^}\^{fty}(z-\_{1})dG+b{G}(t^)-pG(t^)] and platform revenue is ρ⁡[c​∫t∘∞z​𝑑G−b​G¯​(t∘)+p​G​(t∘)][ct\_{t^}\^{fty}zdG-b{G}(t^)+pG(t^)]; their sum J⁡(t∘)=ρ​∫t∘∞(z−k)​𝑑GJ(t^)=\_{t^}\^{fty}(z-k)dG does not depend on (b,p)(b,p). Substituting pp from (27), d​E/d​b=ρ⁡[G¯​(t∘)+G⁡(t∘)​(1−ρ​G¯​(t∘))/(1+ρ​G​(t∘))]>0dE/db=[{G}(t^)+G(t^)(1-{G}(t^))/(1+ G(t^))]>0, so EE takes every real value along the line. Choose bb such that EE equals the drivers’ earnings in the agent equilibrium; the platform then receives J⁡(t∘)−E≥J⁡(tE)−EJ(t^)-E≥ J(t\^{E})-E, which is its revenue in the agent equilibrium, by (29). Riders gain because t∘<tEt^<t\^{E}. □

#### Proof of Corollary 1

Under the rule the agent chooses a threshold in (−∞,tH](-fty,t\_{H}]. By the shape of Γ established in Lemma 2, the constrained best response to μ is min⁡{t∗​(μ),tH}\{t\^{*}(),t\_{H}\}. If (20) holds, then at the human threshold μ⁡(tH)=ρ/(1−ρ​G¯​(tH))(t\_{H})=/(1-{G}(t\_{H})) and tH−θλ<μ⁡(tH)​Π​(tH)=μ⁡(tH)​N​(tH)t\_{H}-_<(t\_{H})(t\_{H})=(t\_{H})N(t\_{H}), so t∗​(μ⁡(tH))>tHt\^{*}((t\_{H}))>t\_{H} and tHt\_{H} is an equilibrium, which requires ρ​G¯​(tH)<1{G}(t\_{H})<1; any equilibrium e<tHe<t\_{H} would satisfy e=t∗​(μ​(e))e=t\^{*}((e)), i.e., Φ⁡(e)=0(e)=0, contradicting tE>tHt\^{E}>t\_{H}. If (20) fails, tE≤tHt\^{E}≤ t\_{H} and the constraint does not bind. □

#### Proof of Proposition 8

A loyal agent’s reward is proportional to rD=v​xr\^{D}=vx, and it accepts an order if and only if v​x≥Γ​xvx≥ x, that is, if and only if Γ≤v≤ v, for every order alike. With FF as in the proof of Proposition 2, F⁡(Γ)=Γ−ρ​vF()=- v for Γ≤v≤ v and F⁡(Γ)=ΓF()= for Γ>v>v. Its only root is Γ=ρ​v<v= v<v, at which every order is accepted and the idle mass is 1−ρ>01->0. □

#### Proof of Proposition 9

(i) For a rule α that does not depend on II, H⁡(I)=I−1+ρ​𝔼⁡[α​x0]+ρ​𝔼⁡[α​d]​T​(I)H(I)=I-1+[ x\_{0}]+[ d]T(I) is strictly convex on (0,1](0,1], because ρ​𝔼⁡[α​d]>0[ d]>0 and TT is strictly convex, and H⁡(I)→∞H(I)fty as I→0I 0. A strictly convex function has at most two zeros. If H⁡(I1)=H⁡(I2)=0H(I\_{1})=H(I\_{2})=0 with I1<I2I\_{1}<I\_{2}, strict convexity gives H<0H<0 on (I1,I2)(I\_{1},I\_{2}), so H′​(I1)<0<H′​(I2)H^(I\_{1})<0<H^(I\_{2}). Finally, H′​(I)=1+ρ​𝔼⁡[α​d]​T′​(I)H^(I)=1+[ d]T^(I) is positive if and only if ρ​𝔼⁡[α​d]​|T′​(I)|<1[ d]|T^(I)|<1; multiplying by I/(ρ​𝔼⁡[α​d]​T​(I))I/([ d]T(I)) gives the stated comparison, in which ρ​𝔼⁡[α​d]​T​(I)[ d]T(I) is the mass of drivers on their way to a rider.

(ii) Let η be a bounded function of the order’s characteristics with α∘+t​η∈[0,1]^+t[0,1] for small t>0t>0, and write H⁡(I,t)=I−1+ρ​𝔼⁡[(α∘+t​η)​x​(T⁡(I))]H(I;t)=I-1+[(^+t)x(T(I))]. Since ∂H/∂I=H′​(I∘)>0 H/ I=H^(I^)>0 at (I∘,0)(I^,0), the implicit function theorem gives a steady state I⁡(t)I(t) near I∘I^, differentiable at t=0t=0, with I′(0)=−ρ𝔼[ηx(T(I∘))]/H′(I∘)I^(0)=-[(T(I^))]/H^(I^). Welfare at this steady state is W⁡(t)=ρ​𝔼⁡[(α∘+t​η)​w​(T⁡(I⁡(t)))]W(t)=[(^+t)w(T(I(t)))], and ∂w/∂T=−(kT+sT)​d w/ T=-(k\_{T}+s\_{T})d, so

| W′​(0)=ρ​𝔼​[η​w]+ρ⁡(kT+sT)​𝔼​[α∘​d]|T′​(I∘)|I′​(0)=ρ​𝔼​[η⁡(w−ν​x)],W^(0)=[]+(k\_{T}+s\_{T})[^d]|T^(I^)|I^(0)=[(w- x)], |
with ww and xx evaluated at T⁡(I∘)T(I^) and ν as stated. If α∘^ is a first best, W′​(0)≤0W^(0)≤ 0 for every such η. Taking η=(1−α∘)𝟙{w>νx}=(1-^){1}\{w> x\} shows that α∘=1^=1 almost surely where w>ν​xw> x, and taking η=−α∘𝟙{w<νx}=-\^{1}\{w< x\} shows that α∘=0^=0 almost surely where w<ν​xw< x. The multiplier ν is positive because kT+sT>0k\_{T}+s\_{T}>0, 𝔼⁡[α∘​d]>0[^d]>0, and T′<0T^<0. □

#### Proof of Lemma 4

Write a⁡(y)=s¯−y+ψ​ζ≥ψ​ζ≥0a(y)={s}-y+≥≥ 0 for the agent’s value of keeping a match, and consider a request. It is accepted with probability QQ; otherwise the order is lost and the rider takes the outside option, worth zero. After an acceptance, the agent decides with probability ν. Keeping is worth a⁡(y)a(y); cancelling is worth −ψ​ξ- plus the better of leaving (zero) and requesting again (Ω−χ-). Hence the agent keeps the match if and only if a⁡(y)≥(Ω−χ)+−ψ​ξa(y)≥(-)\^{+}-, which is (31), and Ω solves Ω=F⁡(Ω)=F() with FF the right side of (32). A cancellation requires a⁡(y)<(Ω−χ)+−ψ​ξa(y)<(-)\^{+}-; since a⁡(y)≥0a(y)≥ 0, this implies Ω>χ>, so the rider requests again.

Uniqueness. FF is continuous and non-decreasing, F⁡(0)≥0F(0)≥ 0, and F⁡(Ω)≤max⁡{Ωmax,Ω−χ}F()≤\{_,-\} with Ωmax=s¯+ψ​ζ_={s}+, so every fixed point lies in [0,Ωmax][0,_]. On this interval, y^​(Ω)≥s¯+ψ⁡(ζ+ξ)−(Ωmax−χ)=ψ​ξ+χ>0{y}()≥{s}+(+)-(_-)=+>0, so H⁡(y^)>0H({y})>0, and FF has slope Qν(1−H(y^))𝟙{Ω>χ}<1Q(1-H({y})){1}\{>\}<1 wherever it is differentiable. Hence F⁡(Ω)−ΩF()- is strictly decreasing on [0,Ωmax][0,_], and the fixed point is unique.

(i) The bracket in (32) is non-negative, so FF is non-decreasing in QQ; with slope below one in Ω, the fixed point Ω is non-decreasing in QQ, and y\^{y} is non-increasing in QQ.

(ii) Let pc=1−H⁡(y^)p\_{c}=1-H({y}) be the agent’s cancellation probability. Differentiating the fixed point with respect to ψ where Ω>χ>,

| d​Ωd​ψ=Q⁡[ν⁡((1−pc)​ζ−pc​ξ)+(1−ν)​ζ]1−Q​ν​pc=Q⁡[ζ−ν​pc​(ζ+ξ)]1−Q​ν​pc≤ζ+ξ,{d}{d}={Q[((1-p\_{c})-p\_{c})+(1-)]}{1-Q p\_{c} }={Q[- p\_{c}(+)]}{1-Q p\_{c} }≤+, |
where the inequality is equivalent to Q​ζ≤ζ+ξQ≤+. Hence d​y^/d​ψ=ζ+ξ−d​Ω/d​ψ≥0d{y}/d=+-d/d≥ 0 (and d​y^/d​ψ=ζ+ξd{y}/d=+ where Ω≤χ≤). Since ψ is decreasing in η, y\^{y} is non-increasing in η. For η=0=0 the agent maximizes the platform’s utility alone: keeping yields ζ, while cancelling yields −ξ- plus at most Q​ζQ from a new request, so keeping is optimal for every yy (we break the tie at Q=1Q=1, ξ=0=0 in favor of keeping). The completion probability follows because the agent decides a share ν of matches and the rider keeps the rest. □

#### Proof of Lemma 5

Because yy is independent of zz and the driver side does not observe yy, the completion probability π of an accepted order does not depend on zz. A completed order yields the agent aλ​(z−θλ)a_(z-_) and occupies the driver for a mean time of one; a cancelled one yields −(wH​kc+wP​ξ)-(w\_{H}k\_{c}+w\_{P}) and occupies the driver for time τ. The expected reward of accepting zz is therefore π​aλ​(z−θλ′) a_(z-^_), with θλ′^_ in (33), and the expected occupation is TT. The proof of Lemma 2 applies with these substitutions. The renewal-reward gain of a policy that accepts with probability α⁡(z)(z) is, in units of π​aλ a_,

| Γ^=μ​∫α⁡(z)​(z−θλ′)​𝑑G1+μ​T​∫α​𝑑G,={(z)(z-^_)dG}{1+}, |
an order zz is worth accepting if and only if z−θλ′≥T​Γ^z-^_≥ T, the Dinkelbach argument rules out non-threshold policies, and for a threshold tt the optimality condition t−θλ′=T​Γ^​(t)t-^_=T(t) simplifies to (34). The function f⁡(t)=t−θλ′−μ​T​N​(t)f(t)=t-^_- TN(t) has f′=1+μ​T​Q​(t)>0f^=1+ TQ(t)>0 and tends to ±∞ as t→±∞t, so the root is unique. An order is offered once, and an accepted and cancelled order, which happens with probability Q⁡(1−π)Q(1-), generates a new request with a new offer; the number of offers per new request is geometric with mean 1/(1−Q⁡(1−π))1/(1-Q(1-)). □

#### Proof of Theorem 3

Given tt, the riders’ response to Q⁡(t)Q(t) is unique (Lemma 4), and so are π, TT, ρoff\_{off}, and ρ~. In steady state the rate at which drivers become busy is ρoff​Q\_{off}Q, each busy period lasts TT in expectation, so the busy mass is ρ~​QQ, and idle drivers share offers at rate μ=ρoff/(1−ρ~​Q)=\_{off}/(1-Q), which is well defined under Assumption 4. By Lemma 5, tt is an equilibrium if and only if t−θλ′=μ​T​N​(t)t-^_= TN(t); multiplying by 1−ρ~​Q>01-Q>0 gives Ψ⁡(t)=0(t)=0.

(i) The fixed point Ω depends continuously on QQ (the map FF is continuous in (Ω,Q)(,Q) and F−ΩF- is strictly decreasing in Ω), and HH is continuous, so π, θλ′^_, and ρ~ are continuous in tt, and so is Ψ. Moreover π≥H⁡(ψ​ξ+χ)>0≥ H(+)>0 by the proof of Lemma 4, so θλ′^_ is bounded. At t=θλt=_, t−θλ′≤0t-^_≤ 0 and N⁡(θλ)=δ​Π​(θλ)+(1−δ)​∫tH∞(z−θλ)​𝑑G>0N(_)=(_)+(1-)t\_{t\_{H} }\^{fty}(z-_)dG>0 because θλ≤tH_≤ t\_{H} and θλ<z¯_<{z}; hence Ψ⁡(θλ)<0(_)<0. As t→∞tfty, 1−ρ~​Q1-Q stays bounded away from zero by Assumption 4 and continuity on the compact range of qq, ρ~ is bounded, and N⁡(t)≤δ​Π​(θλ)+(1−δ)​Π​(tH)N(t)≤(_)+(1-)(t\_{H}), so Ψ⁡(t)→∞(t)fty. By the intermediate value theorem Ψ has a root.

(ii) If ν=0=0, or if η=0=0 (Lemma 4(ii)), then π=1=1, T=1T=1, θλ′=θλ^_=_, and ρ~=ρ=, so Ψ=Φ=; every match is completed, and the average rider surplus is s¯−𝔼⁡[y]{s}-[y].

(iii) If δ=0=0, then Q=G¯​(tH)Q={G}(t\_{H}) for every tt, so π, θλ′^_, and ρ~ are constant, and Ψ′​(t)=1−ρ~​Q+ρ~​Q=1^(t)=1-Q+Q=1 because N′=−QN^=-Q. Hence Ψ has exactly one root. (With δ=0=0 the agents’ threshold does not affect any outcome.)

(iv) Write M⁡(t)=(t−θλ′)​Q+N=∫αt​(z)​(z−θλ′)​𝑑GM(t)=(t-^_)Q+N=t\_{t}(z)(z-^_)dG, so that Ψ=(t−θλ′)−ρ~​M=(t-^_)-M. As tt increases, QQ decreases, so by Lemma 4(i) the cancellation probability pc=1−πp\_{c}=1- decreases, and θλ′^_, which is increasing in pcp\_{c}, decreases. Since ρ~=ρ⁡(1−pc​(1−τ))/(1−Q​pc)=(1-p\_{c}(1-))/(1-Qp\_{c}) has ∂ρ~/∂Q≥0/ Q≥ 0 and ∂ρ~/∂pc=ρ⁡(Q−(1−τ))/(1−Q​pc)2/ p\_{c}=(Q-(1-))/(1-Qp\_{c})\^{2}, ρ~ is non-increasing in tt near any root with Q≥1−τQ≥ 1-. Using N′=−QN^=-Q and Q′=−δ​gQ^=- g, the one-sided derivatives of Ψ satisfy

| ∂tΨ=1−∂tθλ′​(1−ρ~​Q)−∂tρ~​M+ρ~​δ​(t−θλ′)​g​(t),\_{t}=1-\_{t}^_(1-Q)-\_{t}M+(t-^_)g(t), |
where ∂t\_{t} denotes a one-sided derivative in tt, ∂tθλ′≤0\_{t}^_≤ 0, and ∂tρ~≤0\_{t}≤ 0. At a root, t−θλ′=ρ~​N/(1−ρ~​Q)t-^_=N/(1-Q) and M=(t−θλ′)/ρ~M=(t-^_)/, so both MM and t−θλ′t-^_ have the sign of N⁡(t)N(t). If δ=1=1, N⁡(t)=Π⁡(t)>0N(t)=(t)>0 for t<z¯t<{z}, and no root lies above z¯{z} because there Ψ=t−θλ′>0=t-^_>0. If θλ′≤tH^_≤ t\_{H}, then N⁡(t)>0N(t)>0 for t≤tHt≤ t\_{H}, and t−θλ′>0t-^_>0 for t>tHt>t\_{H}. In both cases every term of Ψ′^ after the first is non-negative at a root, so ∂tΨ≥1\_{t}≥ 1, and every root is a strict up-crossing. A continuous function whose roots are all strict up-crossings has at most one root. □

#### Proof of Proposition 10

With δ=0=0, Q=q=G¯​(tH)Q=q={G}(t\_{H}) is fixed, and with η=1=1, ψ=0=0. (i) Rider surplus is ρ​Ω, the request rate times the value of a request net of hassle. The bracket in (32) is non-decreasing in ν because the maximum is at least s¯−y{s}-y, so Ω is non-decreasing in ν. (ii) Let X=𝔼⁡[(1−c)​z−k∣z≥tH]>0X=[(1-c)z-k z≥ t\_{H}]>0. Each accepted offer earns XX if completed and −kc-k\_{c} if cancelled, so aggregate driver earnings are

| D=ρ​q​π​X−(1−π)​kc1−q⁡(1−π),∂D∂π=ρ​q​X⁡(1−q)+kc(1−q⁡(1−π))2>0.D={ X-(1-)k\_{c} }{1-q(1-)},{ D}={X(1-q)+k\_{c} }{(1-q(1-))\^{2} }>0. |
Since Ω is non-decreasing in ν, y\^{y} is non-increasing in ν, and d​π/d​ν≤−(1−H⁡(y^))<0d/d≤-(1-H({y}))<0 whenever rider agents cancel. The derivative ∂D/∂π D/ is positive if q<1q<1 or kc>0k\_{c}>0; with q=1q=1 and kc=0k\_{c}=0 it is zero, because every cancelled order comes back and is served at no cost. (iii) Completed trips per new request are q​π/(1−q⁡(1−π))q/(1-q(1-)), whose derivative in π is q⁡(1−q)/(1−q⁡(1−π))2≥0q(1-q)/(1-q(1-))\^{2}≥ 0, and positive if q<1q<1. □

#### Proof of Proposition 11

Part (i) is Lemma 4(i). Part (ii) follows from (33), since (1−π)/π(1-)/ is increasing in 1−π1- and wH,wP≥0w\_{H},w\_{P}≥ 0. Part (iii) is Lemma 5. □

#### Proof of Corollary 2

With the fee, cancelling costs the rider φ in addition to the hassle, and the driver’s cancellation cost becomes kc−φk\_{c}-. Suppose that no match is cancelled. Then (32) gives Ω0=Q⁡(s¯−𝔼⁡[y]+ψ​ζ)≤s¯−𝔼⁡[y]+ψ​ζ\_{0}=Q({s}-[y]+)≤{s}-[y]+, and keeping is optimal for every y≤y¯y≤{y} if s¯−y¯+ψ​ζ≥(Ω0−χ)+−φ−ψ​ξ{s}-{y}+≥(\_{0}-)\^{+}--, which holds whenever φ≥φ¯≥. Hence Ω0\_{0} solves the fixed-point equation, and by uniqueness (Lemma 4) it is the only solution; no match is cancelled and the fee is never paid. Then π=1=1, and the market is that of Theorem 3(ii). □

#### Proof of Proposition 12

Since 𝔼⁡[αt​(z)​(z−t)∣v]=𝔼⁡[αt​(z)​z∣v]−t​At​(v)[\_{t}(z)(z-t) v]=[\_{t}(z)z v]-tA\_{t}(v) and Iγ​(t)+ρ​∫At​nt​d​G0=1I_(t)+ A\_{t}n\_{t}dG\_{0}=1,

| Φγ​(t)=t−θλ​Iγ​(t)−ρ​∫nt​(v)​𝔼⁡[αt​(z)​z∣v]​dG0​(v)._(t)=t-_I_(t)- n\_{t}(v)[\_{t}(z)z v]dG\_{0}(v). |
For G0G\_{0}-almost every vv, zz equals tt with probability zero given vv, so At​(v)A\_{t}(v) and 𝔼⁡[αt​(z)​z∣v][\_{t}(z)z v] are continuous at tt; since 1≤nt≤1/(1−γ)1≤ n\_{t}≤ 1/(1-) and |αt​z|≤|z||\_{t}z|≤|z|, dominated convergence makes IγI_ and Φγ_ continuous. Because At​nt=At/(1−γ+γ​At)≤1A\_{t}n\_{t}=A\_{t}/(1-+ A\_{t})≤ 1, Iγ​(t)≥1−ρ>0I_(t)≥ 1->0 for every tt, and |Φγ​(t)−t|≤|θλ|+ρ​𝔼⁡|z|/(1−γ)|_(t)-t|≤|_|+|z|/(1-). Hence Φγ_ has a root t∗t\^{*}. At t∗t\^{*}, idle drivers receive offers at a constant rate with independent values, and the value distribution of this stream has no atoms. The proof of Lemma 2 uses the value distribution only through the renewal-reward formula and Dinkelbach’s argument, so it applies to this stream: the best response is the threshold that solves t−θλ=μ​N^​(t)t-_={N}(t), where μ​N^​(t)=ρ​∫nt∗​𝔼⁡[αt​(z)​(z−t)∣v]​dG0/Iγ​(t∗){N}(t)= n\_{t\^{*} }[\_{t}(z)(z-t) v]dG\_{0}/I_(t\^{*}) is evaluated with the stream fixed at t∗t\^{*}. At t=t∗t=t\^{*} this equation is Φγ​(t∗)/Iγ​(t∗)=0_(t\^{*})/I_(t\^{*})=0, so t∗t\^{*} is a best response and an equilibrium. □

#### Proof of Proposition 13

With z=vz=v and δ=1=1, At(v)=𝟙{v≥t}A\_{t}(v)={1}\{v≥ t\}, so nt​(v)=1n\_{t}(v)=1 for v≥tv≥ t and nt​(v)=1/(1−γ)n\_{t}(v)=1/(1-) otherwise. (i) ∫At​nt​d​G0=G¯​(t)t A\_{t}n\_{t}dG\_{0}={G}(t), so Iγ=1−ρ​G¯I_=1-{G}; and 𝔼⁡[αt​(z)​(z−t)∣v]=(v−t)+[\_{t}(z)(z-t) v]=(v-t)\^{+} vanishes where nt≠1n\_{t} 1, so the integral in (38) is ρ​Π​(t)=ρ​N​(t)(t)= N(t). Hence Φγ=Φ_=. Served orders, DD, and PP involve only orders with v≥tv≥ t, for which nt=1n\_{t}=1, so they coincide with the model without re-offers. (ii) Orders with v<tv<t generate nt−1=γ/(1−γ)n\_{t}-1=/(1-) re-offers each, at cost ℓℓ, which gives ρ​L​G​(t) LG(t). (iii) Under slack capacity the planner’s choice for one order does not affect the others. Accepting an offer of value zz yields z+s−kz+s-k, and rejecting it yields −ℓγ∑j≥0γj=−L-ℓ\_{j≥ 0}\^{j}=-L, because an order that is rejected once is, by stationarity, rejected at every later offer under an optimal stationary rule. Hence the planner accepts if and only if z+s−k≥−Lz+s-k≥-L. (iv) For a threshold tt, W=ρ⁡[S⁡(t)−L​G​(t)]=ρ⁡[∫t∞(z+s+L−k)​𝑑G−L]W=[S(t)-LG(t)]=[t\_{t}\^{fty}(z+s+L-k)dG-L]. The same holds in the first best, so every comparison of welfare across λ is that of the model with s+Ls+L; Theorem 2 and, for δ=1=1, the criterion (26) follow. (v) Against the stream at tEt\^{E}, a deviator’s threshold equation is x−θλ=μ​∫x∞(z−x)​𝑑G^x-_=\_{x}\^{fty}(z-x)d{G}, where G\^{G} puts weight 1/(1−γ)1/(1-) on orders below tEt\^{E}. The right-hand side is strictly decreasing in xx and equals ρ​Π​(tE)/(1−ρ​G¯​(tE))(t\^{E})/(1-{G}(t\^{E})) at x=tEx=t\^{E}, because orders below tEt\^{E} do not enter ∫tE∞t\_{t\^{E} }\^{fty}; so tEt\^{E} is the unique best response. In a market of humans with tH=θ1t\_{H}=\_{1}, the orders that come around again have z<tHz<t\_{H}, and an adopter’s threshold exceeds θ1\_{1} by Lemma 2, so these offers change neither the adopter’s best response nor its earnings. (vi) With bonus bb and fee pp, a driver-aligned agent accepts if and only if (1−c)​(z−θ1)+b+p≥Γ(1-c)(z-\_{1})+b+p≥, where Γ is its earnings rate. Offers above tt arrive at rate ρ​G¯​(t)/I{G}(t)/I and offers below tt at rate ρ​G​(t)/((1−γ)​I) G(t)/((1-)I), with I=1−ρ​G¯​(t)I=1-{G}(t). The renewal-reward identity for Γ at the threshold tt then reads (1−c)​(t−θ1)+b+p=ρ⁡(1−c)​(Π⁡(t)+(t−θ1)​G¯​(t))+b​G¯​(t)]−p​ρ​G​(t)/(1−γ)(1-c)(t-\_{1})+b+p=[(1-c)((t)+(t-\_{1}){G}(t))+b{G}(t)]-p G(t)/(1-), which rearranges to the stated line. □

#### Proof of Proposition 14

(i) With common values and ℓ=0ℓ=0, Wγ=ρ​∫σ⁡(v)​(v+s−k)​d​G0W_=(v)(v+s-k)dG\_{0} with σ=A/(1−γ+γ​A)=A/(1-+ A). For v≥min⁡{tγ,tH}v≥\{t_,t\_{H}\}, Atγ​(v)≥min⁡{δ,1−δ}>0A\_{t_}(v)≥\{,1-\}>0, so σ≥1−(1−γ)/min⁡{δ,1−δ}≥ 1-(1-)/\{,1-\}, uniformly in vv; for v<min⁡{tγ,tH}v<\{t_,t\_{H}\}, A=0A=0 and σ=0=0. Hence |Wγ−ρ​S​(min⁡{tγ,tH})|≤ρ⁡(1−γ)​𝔼⁡|v+s−k|/min⁡{δ,1−δ}→0|W_- S(\{t_,t\_{H}\})|≤(1-)|v+s-k|/\{,1-\} 0. If tγ≥tHt_≥ t\_{H}, the limit is ρ​S​(tH) S(t\_{H}), the welfare of the market without agents. (ii) Under slack capacity, idle time has no social value and the planner’s decisions for different orders do not interact, so each order is an optimal stopping problem: at each offer the planner takes z+s−kz+s-k or continues, and continuing yields γ⁡(V⁡(v)−ℓ)(V(v)-ℓ). The map V↦𝔼⁡[max⁡{z+s−k,γ⁡(V−ℓ)}∣v]V[\{z+s-k,(V-ℓ)\} v] is a contraction with modulus γ, so V⁡(v)V(v) is unique, and the planner accepts if and only if z+s−k≥γ⁡(V⁡(v)−ℓ)z+s-k≥(V(v)-ℓ). An equilibrium with a common threshold tt accepts z≥tz≥ t for every type, so it coincides with the first best only if tt and c⁡(v)c(v) induce the same decisions for almost every vv, which requires c⁡(v)=tc(v)=t for almost every type whose conditional support contains c⁡(v)c(v). If two sets of types of positive probability have V⁡(v1)≠V⁡(v2)V(v\_{1}) V(v\_{2}), so that c⁡(v1)≠c⁡(v2)c(v\_{1}) c(v\_{2}), and the conditional densities of zz are positive on an interval containing both cutoffs, any common tt differs from at least one of them on a set of positive conditional probability. (iii) Under no disclosure every offer is accepted, and welfare is ρ​∫(mv+s−k)​d​G0(m\_{v}+s-k)dG\_{0}. Subtracting this from (39) and using nt𝔼[αtz∣v]=σ𝔼[z∣v,accepted]n\_{t}[\_{t}z v]=[z v,accepted] and nt​At=σn\_{t}A\_{t}= gives the stated decomposition. □

### Appendix B Numerical verification

The code that produces every number in the paper will be deposited in a public repository with a description of each file. Table 9 lists the checks of Sections 4–6. Each check draws a market at random: a value distribution (uniform on [0,1][0,1]; normal with mean 0.50.5 and standard deviation in [0.1,0.35][0.1,0.35]; gamma; or beta), c∈[0.10,0.35]c[0.10,0.35], kk, ss, and β proportional to the mean value, tH∈{θ1}∪[θ1,θ1+0.2​m]t\_{H}\{\_{1}\}[\_{1},\_{1}+0.2m], and ρ∈[0.2,1.6][0.2,1.6] subject to ρ​G¯​(tH)<0.95{G}(t\_{H})<0.95; and draws λ and δ uniformly. Derivatives are checked by finite differences and optimality by brute-force search over the agent’s own threshold. Every value distribution in these draws has support starting at or near zero, and loads are capped, so these checks do not test the conditions of Theorem 1(ii) or Lemma 3; Table 14 does. Roots are refined to a tolerance of 10−1210\^{-12} in the threshold, and each is checked for positive idle mass.

Table 9: Numerical checks of the analytical results on randomly drawn markets (failures / trials). A trial is counted only when the result’s conditions hold in the drawn market.

| Result |
| Check |
| Failures / trials |
| Theorem 1 |
| Φ changes sign exactly once on 𝒯T (grid of 3,000 points) |
| 0 / 300 |
| tE>θλt\^{E}>_; idle mass positive; Φ′^ equals (17) |
| 0 / 300 (each) |
| Lemma 2 |
| Threshold condition tE−θλ=Γ⁡(tE)t\^{E}-_=(t\^{E}); no own threshold on an 800-point grid earns more |
| 0 / 300 (each) |
| Proposition 1 |
| 0<∂tE/∂θλ≤10< t\^{E}/_≤ 1; ∂tE/∂ρ>0 t\^{E}/>0 |
| 0 / 300 (each) |
| Sign of ∂tE/∂δ t\^{E}/ equals sign of tH−tEt\_{H}-t\^{E}; sign of tE−tHt\^{E}-t\_{H} independent of δ |
| 0 / 299 (each) |
| Theorem 2 |
| tEt\^{E} increasing in λ; λP≤λ∗≤λD\_{P}≤\^{*}≤\_{D}; λD<1\_{D}<1; λR=0\_{R}=0 |
| 0 / 300 (each) |
| (λ∗,1)(\^{*},1) attains the first best when λ∗\^{*} is interior and capacity is slack |
| 0 / 55 |
| Proposition 3 |
| Welfare and rider surplus decreasing in δ under (20) and θλ≥t∘_≥ t^ |
| 0 / 134 (each) |
| Driver earnings decreasing in δ for λ=1=1 under (20) |
| 0 / 295 |
| Proposition 4 |
| Unilateral adoption strictly profitable; universal adoption lowers driver earnings |
| 0 / 148 (each) |
| Mixed market: μ and non-adopter earnings decreasing in ω; adopters earn more; ω=1=1 matches Theorem 1 |
| 0 / 67 (each) |
| Mixed market: aggregate driver earnings decreasing in ω (not proved) |
| 0 / 67 |
| Proposition 5 |
| Limits of the price of anarchy as ρ→0 0 and ρ→∞ (bounded support) |
| 0 / 11 (each) |
| Proposition 6 |
| No disclosure beats full disclosure if and only if (26) holds |
| 0 / 236 |
| Proposition 7 |
| b∗b\^{*} in (28) implements t∘t^ |
| 0 / 230 |
| Every (b,p)(b,p) on (27) makes t∘t^ a best response (brute force) and satisfies the threshold condition |
| 0 / 400 (each) |
| Descriptive |
| Gaussian disclosure: welfare over ι∈[0,1][0,1] maximized at ι=0=0 or ι=1=1 |
| 60 of 60 draws |

#### Agents on both sides

We check Section 8 in the same way. Each check draws a market as above, with a uniform, normal, or beta value distribution, match costs uniform on [0,y¯][0,{y}], and random (s¯,kc,τ,χ,ξ)({s},k\_{c},,,), and draws (λ,δ,η,ν)(,,,) uniformly. Equilibria are located by a grid of 1,500 points followed by root refinement. Table 10 lists the checks; a check of uniqueness is counted only when Assumption 4 holds. Table 11 compares the fluid model with a discrete-event simulation of 1,000 drivers in which rider agents cancel and request again.

Table 10: Numerical checks of the results with agents on both sides (failures / trials).

| Result |
| Check |
| Failures / trials |
| Lemma 4 |
| Keep threshold (31) beats every other keep threshold (brute force) |
| 0 / 3,000 |
| y\^{y} non-increasing in QQ and in η; no cancellations when η=0=0 |
| 0 / 150 (each) |
| Lemma 5 |
| Threshold condition (34); no own threshold earns more (brute force) |
| 0 / 150 (each) |
| Theorem 3 |
| An equilibrium exists; ν=0=0 reproduces Theorem 1 |
| 0 / 150 (each) |
| Unique equilibrium when τ=1=1 |
| 0 / 60 |
| Unique equilibrium when δ=0=0 |
| 0 / 50 |
| Proposition 10 |
| Driver earnings decreasing and rider surplus non-decreasing in ν |
| 0 / 50 (each) |
| Proposition 11 |
| θλ′≥θλ^_≥_, with a gap increasing in the cancellation probability |
| 0 / 150 |
| Corollary 2 |
| φ≥φ¯≥ removes all cancellations and restores Theorem 1 |
| 0 / 60 (each) |
| Descriptive |
| Number of roots of Ψ with random (λ,δ,η,ν)(,,,) and τ∈[0.1,1][0.1,1] |
| 1 root in 150 of 150 |
Table 11: Fluid model versus discrete-event simulation with agents on both sides (1,000 drivers, horizon 2,500 time units after a warm-up of 200; baseline of Section 8, fully autonomous agents). Each cell reports fluid / simulated values.

| Agents |
| Welfare |
| Idle share |
| Cancelled |
| Loyal drivers |
| 0.2107 / 0.2106 |
| 0.629 / 0.629 |
| 0 / 0 |
| Loyal riders |
| 0.2108 / 0.2109 |
| 0.536 / 0.535 |
| 0.272 / 0.272 |
| Loyal drivers and riders |
| 0.1881 / 0.1883 |
| 0.650 / 0.649 |
| 0.188 / 0.188 |
| Platform-aligned drivers, loyal riders |
| 0.2219 / 0.2218 |
| 0.384 / 0.384 |
| 0.379 / 0.379 |

#### Re-offers

We check Section 9 in the same way. Order types are 200 quantiles of a uniform, normal, gamma, or beta distribution, match components are 40 quantiles of a normal distribution with a random standard deviation in [0.05,0.3][0.05,0.3] (or absent, for common values), and (ρ,c,k,s,β,γ,ℓ)(,c,k,s,,,ℓ) are drawn at random with γ∈[0.2,0.95][0.2,0.95]. Equilibria are the roots of Φγ_ on a 200-point grid refined by bisection. Table 12 lists the checks, and Table 13 compares the fluid model with a discrete-event simulation in which a rejected order goes at once to another idle driver.

Table 12: Numerical checks of Section 9 on random markets (failures / trials). Results below the line are not proved; failures there occurred only with match components, and only with γ≥0.6≥ 0.6 except for universal adoption (γ≥0.31≥ 0.31).

| Result |
| Check |
| Failures / trials |
| Proposition 13 |
| Same equilibrium thresholds as without re-offers; DD and PP unchanged; welfare lower by ρ​L​G​(tE) LG(t\^{E}) |
| 0 / 150 (each) |
| tEt\^{E} is a deviating driver’s best response (to grid accuracy) |
| 0 / 150 |
| First best accepts exactly z≥t∘−Lz≥ t^-L under slack capacity |
| 0 / 138 |
| Bonus–fee line of part (vi) implements the target threshold |
| 0 / 98 |
| Proposition 14(i) |
| Welfare within 2×10−32× 10\^{-3} of ρ​S​(min⁡{tγ,tH}) S(\{t_,t\_{H}\}) at γ=0.9999=0.9999 |
| 0 / 150 |
| Proposition 14(iii) |
| Disclosure decomposition |
| 0 / 120 |
| Descriptive |
| One equilibrium at each of 21 alignments |
| 120 of 120 markets |
| Threshold non-decreasing in λ; λ∗≤λD\^{*}≤\_{D}; λR=0\_{R}=0; a single adopter gains |
| 0 / 120 (each) |
| Welfare single-peaked in λ |
| 1 / 120 |
| λP=0\_{P}=0 |
| 9 / 120 |
| λD<1\_{D}<1 |
| 12 / 120 |
| Autonomy lowers welfare when driver-aligned agents over-reject |
| 9 / 120 |
| Universal adoption lowers aggregate driver earnings |
| 36 / 120 |
Table 13: Fluid model versus discrete-event simulation with re-offers (1,000 drivers, horizon 1,500 time units after a warm-up of 150; order types uniform on [0,1][0,1], ρ=0.8=0.8, c=0.25c=0.25, k=0.30k=0.30, s=0.05s=0.05, β=0.10=0.10). σ is the standard deviation of a normal match component. Each cell reports fluid / simulated values.

| σ |
| γ |
| ℓℓ |
| λ |
| δ |
| Welfare |
| Orders served |
| Re-offers |
| 0 |
| 0.8 |
| 0.01 |
| 0 |
| 0.5 |
| 0.2152 / 0.2149 |
| 0.603 / 0.602 |
| 0.787 / 0.787 |
| 0 |
| 0.8 |
| 0.01 |
| 0 |
| 1 |
| 0.2175 / 0.2179 |
| 0.618 / 0.619 |
| 0.728 / 0.726 |
| 0 |
| 0.8 |
| 0.01 |
| 1 |
| 0.5 |
| 0.1982 / 0.1979 |
| 0.461 / 0.460 |
| 1.356 / 1.357 |
| 0 |
| 0.8 |
| 0.01 |
| 1 |
| 1 |
| 0.1747 / 0.1745 |
| 0.370 / 0.370 |
| 1.720 / 1.717 |
| 0.15 |
| 0.8 |
| 0.01 |
| 0 |
| 0.5 |
| 0.2432 / 0.2436 |
| 0.644 / 0.645 |
| 0.622 / 0.620 |
| 0.15 |
| 0.8 |
| 0.01 |
| 0 |
| 1 |
| 0.2433 / 0.2432 |
| 0.672 / 0.672 |
| 0.511 / 0.513 |
| 0.15 |
| 0.8 |
| 0.01 |
| 1 |
| 0.5 |
| 0.2370 / 0.2376 |
| 0.534 / 0.534 |
| 1.062 / 1.057 |
| 0.15 |
| 0.8 |
| 0.01 |
| 1 |
| 1 |
| 0.2243 / 0.2248 |
| 0.449 / 0.450 |
| 1.405 / 1.396 |
| 0.15 |
| 0.5 |
| 0 |
| 0 |
| 0.5 |
| 0.2379 / 0.2381 |
| 0.600 / 0.600 |
| 0.200 / 0.201 |
| 0.15 |
| 0.5 |
| 0 |
| 0 |
| 1 |
| 0.2395 / 0.2399 |
| 0.639 / 0.639 |
| 0.161 / 0.162 |
| 0.15 |
| 0.5 |
| 0 |
| 1 |
| 0.5 |
| 0.2279 / 0.2276 |
| 0.470 / 0.469 |
| 0.330 / 0.330 |
| 0.15 |
| 0.5 |
| 0 |
| 1 |
| 1 |
| 0.2163 / 0.2166 |
| 0.402 / 0.402 |
| 0.398 / 0.397 |

#### Conditions added in this paper

A further set of checks tests the conditions of Theorem 1, Lemma 3, Theorem 2(i), Propositions 3(iii) and 4(i), the Pareto limit after Proposition 5, and Proposition 2, on markets drawn from regions that Table 9 does not cover. Values are uniform, beta, or truncated normal on [a,a+w][a,a+w] with a∈[0,1]a[0,1] and w∈[0.2,1.5]w[0.2,1.5], so that supports start away from zero; c∈[0.1,0.35]c[0.1,0.35]; kk, ss, and β are proportional to the mean value; loads are in [0.1,4][0.1,4]; and δ is one or uniform on [0.05,0.99][0.05,0.99]. Checks of Proposition 2 draw 4,000 orders with lognormal durations and correlated driver and platform payoffs, including negative ones. Table 14 lists the checks.

Table 14: Numerical checks of the conditions added in Sections 4–5 (failures / trials).

| Result |
| Check |
| Failures / trials |
| Theorem 1 |
| An equilibrium exists if and only if ρ​Q​(tN)<1 Q(t\_{N})<1 |
| 0 / 2,000 |
| Assumption 3 implies existence |
| 0 / 1,544 |
| Φ′=1+ρ​δ​(t−θλ)​g​(t)^=1+(t-_)g(t) on (θλ,∞)(_,fty) |
| 0 / 1,992 |
| Lemma 3 |
| Agents reject nothing if and only if (19) holds |
| 0 / 1,000 |
| Proposition 3(iii) |
| Driver earnings non-increasing in δ; strictly decreasing if and only if G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}) |
| 0 / 400 (each) |
| Proposition 4(i) |
| A single adopter gains if and only if G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}) |
| 0 / 400 |
| Theorem 2(i) |
| λD<1\_{D}<1 if and only if G⁡(tE​(1))>G⁡(θ1)G(t\^{E}(1))>G(\_{1}) |
| 0 / 400 |
| Proposition 5 |
| Pareto values: price of anarchy at ρ=109=10\^{9} within 10−310\^{-3} of (a/(a−1))(a−1)/a(a/(a-1))\^{(a-1)/a}, a∈{1.5,2,3,6}a\{1.5,2,3,6\} |
| 0 / 4 |
| Proposition 2(i) |
| One positive root of (21), positive idle mass |
| 0 / 300 |
| Proposition 2(ii) |
| Proportional pay reproduces the base model with duration-weighted values |
| 0 / 300 |

#### Pickup times that depend on idle drivers

A last set of checks tests Proposition 9 on markets of 2,000 orders with lognormal trip and drive times, values per unit of time drawn from a normal distribution (some negative), T⁡(I)=T0​(I/I0)−ϵT(I)=T\_{0}(I/I\_{0})\^{-} with ϵ∈[0.15,1.2][0.15,1.2], I0∈[0.15,0.6]I\_{0}[0.15,0.6], and T0∈[0.05,0.3]T\_{0}[0.05,0.3], a cost of the drive kT+sT∈[0.05,1]k\_{T}+s\_{T}[0.05,1] per unit of time, and loads in [0.3,1.2][0.3,1.2]. Part (i) is checked for random acceptance rules that do not depend on II; steady states are located on a grid of 800 points and refined to 10−1210\^{-12}. Part (ii) is checked in two ways. First, for random rules that accept each order with a probability in [0.05,0.95][0.05,0.95] or zero, and a random feasible direction η, a finite difference of welfare at the steady state with more idle drivers is compared with ρ​𝔼⁡[η⁡(w−ν​x)][(w- x)], with ν from (30), whenever H′>0.05H^>0.05. Second, the best ratio rule, w≥ν​xw≥ x with ν on a grid of 301 points, is compared with the best rule w≥ν​x+κw≥ x+ over a grid of 31 values of ν and 13 values of κ∈[−0.3,0.3][-0.3,0.3]; each rule is evaluated at its own steady states, and the best steady state is kept. Table 15 reports the results.

Table 15: Checks of Proposition 9.

| Result |
| Check |
| Failures / trials |
| Proposition 9(i) |
| At most two steady states for rules that do not depend on II; H′>0H^>0 at the one with more idle drivers and H′<0H^<0 at the other; H′>0H^>0 if and only if slack exceeds the absolute elasticity (871 markets had two) |
| 0 / 1,000 |
| Proposition 9(ii) |
| Derivative of welfare equals ρ​𝔼⁡[η⁡(w−ν​x)][(w- x)] to a relative error of 10−310\^{-3} |
| 0 / 1,000 |
| Proposition 9(ii) |
| No rule w≥ν​x+κw≥ x+ beats the best ratio rule by more than 0.1% |
| 0 / 60 |

### Appendix C Agents on both sides: further results

Figure 9 varies rider autonomy and the two alignments in the illustrative market of Section 8. The price of anarchy over (λ,η)(,) is smallest at λ=η=0==0 (panel (b)): platform-aligned driver agents remain the better choice when riders delegate, but their advantage over loyal ones shrinks as rider autonomy grows (panel (a)). Figure 10(a) shows the cross-side effect of Proposition 11(i): cancellations rise with the autonomy of platform-aligned driver agents and fall with the autonomy of loyal ones. Panel (b) shows welfare, driver earnings, and rider surplus as the cancellation fee rises; with loyal agents on both sides, all cancellations stop at a fee of about 0.0360.036, rider surplus falls by 3%, and the bound φ¯ of Corollary 2 is not needed.

Figure 9: Agents on both sides. (a) Price of anarchy as a function of rider autonomy ν with loyal rider agents, for unassisted drivers, loyal driver agents (λ=δ=1==1), and platform-aligned driver agents (λ=0=0, δ=1=1). (b) Price of anarchy over driver alignment λ and rider alignment η with fully autonomous agents on both sides; the star marks the minimum.

Figure 10: Cross-side effects and the cancellation fee. (a) Share of accepted matches that loyal, fully autonomous rider agents cancel, as a function of driver autonomy, for three driver alignments. (b) Welfare, driver earnings, and rider surplus as functions of the cancellation fee with loyal, fully autonomous agents on both sides, relative to their values without a fee; the dotted line marks the sufficient fee φ¯ of Corollary 2.
