# 原文存档｜Teaming Without Capitulation: Measuring How Human-AI Teams Co-Adapt

> 来源：arXiv 2612.29398　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.29398
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

A long-standing goal of human–machine teaming is a team that performs better than its best member. Yet, a meta-analysis of 106 experiments found that human–AI teams, on average, outperform the human alone (Hedges’ g=0.64g=0.64) while underperforming the better of the human and the AI (g=−0.23g=-0.23). We propose a novel mathematical framework for human–machine teaming in which co-adaptation itself can make teaming hard. We model a team as two partners who each adapt to the other through a mental model of the other. We build on a decomposition of game dynamics from the study of learning in multi-agent systems. Our key insight is that the team’s joint update splits into a pull toward equilibrium and a curl, a rotation that appears when the two mental models disagree, even when both partners share the goal. Misaligned goals also create curl when the partners’ models of the task let their actions interact. When the disagreement is large enough, the curl turns the team around its equilibrium on every round, and with large enough steps the team spirals outward. We show that settling, model repair, and continued responsiveness are distinct properties of a team. We derive a correction that the robot alone applies, which lets the team settle at larger step sizes under stated conditions without changing either partner’s model. We also construct two teams whose object settles at the same final position, one in which both partners keep adapting and one in which the human holds a fixed push. These results motivate evaluating how a team adapted alongside its task performance. We propose a model-dependent teaming index and call for experiments that test whether the model describes how people and agents adapt. Connections to over-reliance, sycophancy, and algorithm aversion, the tendency to abandon an algorithm after seeing the algorithm err, remain hypotheses rather than explanations of prior findings.

Keywords: human–AI teaming, human–agent teams, human–robot interaction, co-adaptation, complementarity, learning in games, game dynamics, potential games, curl, teaming metrics, sycophancy, over-reliance, evaluation, mental models, shared mental models.

### 1 Introduction

Is a human–AI team better than its best member? Vaccaro et al. (2024) pooled 106 experiments and found that, on average, the team is not. Teams beat the human working alone, by a standardized mean difference of g=0.64g=0.64 [0.53, 0.74], but fell short of the better of the human and the AI working alone, by g=−0.23g=-0.23 [−0.39-0.39, −0.07-0.07]. Most studies report the first comparison, which Vaccaro et al. call human augmentation. The second comparison, which Vaccaro et al. call human–AI synergy, decides whether forming the team adds value beyond its best member. We note that this criterion matches what Bansal et al. (2021) call complementary performance. In this work, we develop a model of one way in which co-adapting teams can fall short of their best member, and a proposed way to measure how such teams adapt.

The human factors literature defines a team as “a distinguishable set of two or more people who interact dynamically, interdependently, and adaptively toward a common and valued goal/objective/mission” (Salas et al., 1992, p. 4, quoted in Paris et al., 2000). We use a version written so that each clause becomes a term in the model.

#### Definition 1 (Team).

A team is two or more agents who share a goal, whose actions affect each other’s outcomes, and who adapt to each other over time.

We write human–agent team for a person working with any artificial partner, a robot or an AI system, and use human–robot or human–AI team when the kind of partner matters. Our central claim is that a human–AI team is two learners adapting to each other, and that their joint adaptation need not behave like one learner descending one loss. Each learner acts on a mental model of the other, an internal account of how the partner’s actions affect the shared task (Rouse and Morris, 1986). Human factors research has long held that teams coordinate well when their members share accurate mental models of the task and of each other (Cannon-Bowers et al., 1993; Mathieu et al., 2000). We give that idea a dynamical form for teams in which both partners learn. When their models of each other disagree, or when their goals differ and their models of the task let their actions interact, the joint update acquires a rotational component, a curl. When the disagreement is large enough, the team circles around the point where the team would settle, and with large step sizes the circling grows. With small enough steps, such a team settles at an equilibrium set by its two wrong models. With larger step sizes, the circling stops only when something changes: the models, the step sizes, or the update rules. We hypothesize that the change is sometimes that one partner gives something up, which we call capitulation.

#### Definition 2 (Capitulation).

A team capitulates when, in response to an unresolved disagreement, a partner stops adapting (e.g., ηh=0_{h}=0), stops responding to the other (e.g., ρr=0_{r}=0), or abandons its own goal. Settling alone does not show capitulation, and capitulation need not let the team settle at the step sizes it used before. Agreed delegation and negotiated reconciliation are not, by themselves, capitulation.

Capitulation differs from reconciliation. Partners may share a goal intrinsically, or may start with different goals and agree on one goal through negotiation. A team that reconciles its goals while both partners keep adapting, with their models of each other intact, has not capitulated.

Our central hypothesis is that some human–AI teams that appear to have settled might actually have capitulated; how common such capitulation is remains unknown. The argument for this hypothesis has five parts, or theses, each of which concerns one part of the team update derived in Sections 3 and 4, or how that update is evaluated.

1. 
Coupling. Each partner’s best action depends on the other’s. When neither partner’s best action depends on the other’s, the updates contain no reciprocal response and have no curl, although the task itself may still require coordination.

2. 
Adaptation. Each partner adapts in steps whose size and noise are set by human factors on one side and by the learning algorithm on the other.

3. 
Misalignment. When the partners model each other differently, the team update acquires a rotational component, which we call the curl. Enough curl makes the team circle.

4. 
Repair and settling. Model repair, settling, and continued responsiveness are distinct. A correction that the robot alone applies to its update can let a circling team settle at larger step sizes without repairing either model or freezing the human.

5. 
Evaluation. The final object position does not, in general, show whether both partners kept adapting, so evaluation has to measure how the team adapted.

We use the simplest model in which all five parts appear: two partners pushing one physical object along a line, each adjusting its push by gradient descent on its own loss (Section 3). Figure 1 shows this running example. A human and a robot push a block that rests on a spring, and both want the block at the same goal. The robot misreads the human and treats the human’s guiding push as resistance, so the two partners hold different mental models of each other’s push. The model is deliberately minimal: linear, two-player, and with both partners updating at the same time. These three choices make every result exact and every quantity physical, with units. We expect the mechanism these choices expose, curl arising from disagreement between two learners’ models of each other, to persist without these choices, and Section 8 lists what must be shown.

Figure 1: The pushing team, our running example. Left: both partners push along one line; a spring of stiffness, kk, in newtons per meter, turns their total push, in newtons, into a steady-state position, pp, in meters; both want the object at the goal, p⋆p^. Right: when the robot misreads the human, each partner has a different mental model of what the other is doing. Both panels are illustrations drawn with plotting code; neither panel plots data.

The split of a game’s Jacobian into a symmetric and an antisymmetric part comes from the learning-in-games literature (Balduzzi et al., 2018). We apply that split to a human–agent team, trace the antisymmetric part to the partners’ models of each other, and ask what the split implies for how teams settle and how teams are evaluated. Balduzzi et al. (2018) use the split to correct learning in general differentiable games, whose players may cooperate or compete. We go beyond that work in three ways. First, we trace the antisymmetric part to the partners’ mental models of each other in a team whose partners share a goal. Second, because only the robot’s update is under the designer’s control, we analyze a one-sided correction derived from symplectic gradient adjustment and derive when that correction relaxes the condition on the step sizes for settling (Corollary 1). Third, we propose a model-dependent diagnostic that estimates the terms of the split from interaction logs under stated assumptions (Section 7.1). Section 2 places the paper among five bodies of prior work.

This paper makes five contributions.

C1. 
A physical model of a co-adapting human–agent team, with units, built from a definition of a team whose clauses map one to one onto terms of the model (Section 3).

C2. 
A split of the team’s joint update into a pull toward equilibrium and a curl that pushes the team sideways. The curl is zero exactly when the two couplings are equal. In the pushing task, each coupling is that partner’s model weight divided by the stiffness, so the curl is zero exactly when the two partners model each other in the same way. Different goals do not change this result, because the pushes add (Thesis 3). Equal models need not be correct models. The disagreement between their models drops out of the pull, the only term that removes energy. We also give the exact condition under which small step sizes let the team settle, in which the curl helps at small step sizes and hurts at large ones (Sections 4 and 5).

C3. 
Five theses, including a conditional result for a correction that the agent alone applies, which lets a circling team settle at larger step sizes without repairing either model, and a counterexample showing that the final object position does not identify whether both partners kept adapting (Section 6).

C4. 
A proposed teaming index, together with the model and the assumptions under which the index can be estimated from interaction logs; possible connections to published findings; and four questions for experiments with people (Sections 6, 7 and 8).

C5. 
Open-source code, under the MIT license, at https://github.com/CORE-Robotics-Lab/teaming-without-capitulation, that computes the teaming index from an interaction log, reproduces the simulated results of Table 4 and of the categorical example in Appendix G, and regenerates every figure in the paper.

### 2 Related work

Research on multi-agent learning has established that several learners adapting at once need not behave like one learner descending one loss. Candogan et al. (2011) decompose finite games into potential, harmonic, and nonstrategic components. For differentiable games, Balduzzi et al. (2018) and Letcher et al. (2019) split the game Jacobian into a symmetric part and an antisymmetric part. Under the symmetric part, the players act locally as if they shared one objective, and the antisymmetric part makes their updates rotate. Simultaneous learners can cycle indefinitely under specific regularized-learning dynamics (Mertikopoulos et al., 2018), and gradient-based learners can settle at stationary points that are not local Nash equilibria (Mazumdar et al., 2020). Proposed remedies include looking ahead before stepping (Korpelevich, 1976), anticipating how the other learners will respond (Foerster et al., 2018), and adding a correction built from the antisymmetric part of the game Jacobian (Balduzzi et al., 2018). These remedies apply to general differentiable games, including pairings of a learner that applies a correction with a learner that does not (Foerster et al., 2018). Much of this literature studies the rotation in games whose players have conflicting interests. We show that the same rotation arises between partners who share a goal but hold different mental models of each other. We then study a specific human–agent setting in which only the robot’s update is under the designer’s control, and derive when the robot’s one-sided correction relaxes the condition on the step sizes for settling.

Research on human–robot and human–AI coordination has mostly asked how to build an agent that models its human partner well. Robots that learn from people (Bajcsy et al., 2017), plan around their effect on people (Sadigh et al., 2016), identify a person’s control law (Li et al., 2019), train with learned models of human behavior (Carroll et al., 2019), or train with diverse artificial partners and no human data (Strouse et al., 2021) all improve one side of the team. Game-theoretic accounts of physical interaction (Jarrassé et al., 2012) and models of how people adapt to robots (Nikolaidis et al., 2017) recognize that the person adapts as well. Cooperative inverse reinforcement learning goes further and casts the person as a teacher who already knows the objective (Hadfield-Menell et al., 2016). A common simplification is that one partner is either fixed or already right. We study teams in which both partners keep learning while both mental models may be wrong, and we ask how that changes where and how the team settles.

Research on automation has shown that people misuse and disuse automation, that designers can abuse automation (Parasuraman and Riley, 1997), and that trust shapes how much people rely on systems they cannot fully understand (Lee and See, 2004). A human and a machine complement each other only under specific conditions (Steyvers et al., 2022). This literature distinguishes trust, an attitude, from reliance, a behavior, and analyzes how both change through interaction with automation (Lee and See, 2004). We complement those accounts with a two-learner model in which the agent’s response to the human enters the stability analysis as much as the human’s response to the agent (Section 3.5). We also show that the final object position alone does not reveal whether both partners kept adapting (Section 6).

Human factors research has long held that teams coordinate well when their members share accurate mental models, internal accounts of the task and of each other that let each member anticipate the others (Rouse and Morris, 1986; Cannon-Bowers et al., 1993). Empirical work supports this view: convergent mental models predict team process and performance (Mathieu et al., 2000), and the benefit of sharing team mental models depends on the quality of those models (Mathieu et al., 2005). Practices that build shared models, such as cross-training, carry over to human–robot teams (Nikolaidis and Shah, 2013), and established methods measure team knowledge (Cooke et al., 2000). Most of this work measures mental models at a few points in time and relates the measurements to outcomes. We give the construct a dynamical form, in which disagreement between two mental models creates curl and a model that is shared but inaccurate lets the team settle at the wrong place.

A growing literature argues that humans and AI systems shape each other continuously, at the scale of society (Pedreschi et al., 2025) and within a single human–robot pair through two-way communication (Yuan et al., 2022). We study this loop inside one team of two partners, and we ask whether both partners keep adapting as the loop settles.

Existing work models mutual adaptation and interactive control (Jarrassé et al., 2012; Nikolaidis et al., 2017; Li et al., 2019). The mathematics of Sections 4 and 5 is standard for differentiable games. Our contribution is the mapping, in a minimal model, from disagreement between the partners’ models of each other’s action effects to curl, together with the robot-only correction and the consequences for measuring human–agent teams.

### 3 A minimal model of a co-adapting team

The three clauses of Definition 1 map onto the shared goal, p⋆p^ (Section 3.3), the interdependence of the actions, which the physics, 1/k1/k, sets and each partner’s model, ww, represents, so that the coupling, ρ, measures the behavioral response (Section 3.5), and the step sizes, η (Section 3.4). We hold teams to a further standard: a good team does better than its best member alone. We use teaming for a process rather than a finished state: following Edmondson (2012), teaming is a dynamic activity in which partners learn and act at the same time. Ad hoc teamwork, in which an agent must collaborate with unfamiliar teammates without prior coordination (Stone et al., 2010), motivates the case of partners who start with untested models of each other. We study the subclass in which both partners keep adjusting through those models. The analysis covers that start and also established teams whose partners keep adapting.

Prior work studies several kinds of human–agent team, which differ in who adapts to whom. In decision support, people accept or reject an AI’s recommendations (Bansal et al., 2021). In physical collaboration, a robot can identify the person’s control law within a differential-game model of mutual adaptation (Li et al., 2019). A robot can learn the person’s objective from physical corrections (Bajcsy et al., 2017) or from demonstrations combined with natural-language feedback (Chen et al., 2025), and a language model responds to a user’s stated views over a conversation (Sharma et al., 2024).

#### 3.1 Physics

A human and a robot push one object along a line, the ı^ direction (Figure 1). The human pushes with force, uhu_{h}, and the robot pushes with force, uru_{r}, both in newtons. The object rests on a spring whose stiffness, kk, is in newtons per meter. At steady state, when the object has stopped moving, the spring force balances the two pushes, as shown in Equation 1.

| k​p=uh+urkp=u_{h}+u_{r} |
| (1) |
In this equation, the object’s position, pp, is in meters and is measured from the spring’s rest point.

#### 3.2 Models of each other

Each partner predicts where the object will end up with its own model of how the other’s push moves the object, as shown in Equations 2 and 3.

| p^h=uh+wh​urk{p}_{h}={u_{h}+w_{h}u_{r} }{k} |
| (2) |
| p^r=wr​uh+urk{p}_{r}={w_{r}u_{h}+u_{r} }{k} |
| (3) |
In these equations, the human’s weight on the robot’s push, whw_{h}, and the robot’s weight on the human’s push, wrw_{r}, are dimensionless. Correct models have wh=wr=1w_{h}=w_{r}=1. In human factors terms, whw_{h} is the human’s mental model of the robot, and wrw_{r} is the robot’s model of the human (Rouse and Morris, 1986). In this minimal model, we operationalize a shared mental model as agreement of the two weights, wh=wrw_{h}=w_{r}, and an accurate shared mental model as both weights equal to one. This scalar criterion is narrower than the compatible expectations that shared-mental-model research describes (Cannon-Bowers et al., 1993). Within each analysis, the weights stay fixed: we assume that partners revise their models of each other more slowly than they adjust their pushes. The main analysis therefore compares teams with fixed weights, and Section 6 compares changes to the models or to the update rules.

#### 3.3 Losses

Both partners want the object at the goal, p⋆p^, and both pay for effort, as shown in Equations 4 and 5.

| fh=k2​(p^h−p⋆)2+λ2​uh2f_{h}={k}{2}({p}_{h}-p^)^{2}+{2}u_{h}^{2} |
| (4) |
| fr=k2​(p^r−p⋆)2+λ2​ur2f_{r}={k}{2}({p}_{r}-p^)^{2}+{2}u_{r}^{2} |
| (5) |
In these equations, the losses, fhf_{h} and frf_{r}, are in joules, because k​(p^−p⋆)2k({p}-p^)^{2} has units of (N/m) times m2, and the effort cost, λ, is in meters per newton. The partners share the goal, p⋆p^, but not the whole objective: each partner’s loss counts only that partner’s own effort. The two objectives therefore differ even with correct models. The correct-model equilibrium of Section 3.5, 0.476 N per partner, is not the pair of pushes that minimizes the total loss, fh+frf_{h}+f_{r}, which is 0.488 N per partner, because neither partner counts the benefit of its push to the other’s loss. The difference in effort terms creates no curl, because each effort term depends only on that partner’s own push (Thesis 3).

#### 3.4 Strategy

The loss of a partner sets what the partner wants, and the strategy sets how the partner changes its push. Each partner takes one step down the slope of its own loss each round, as shown in Equations 6 and 7.

| Δ​uh=−ηh​∂fh∂uh u_{h}=-_{h}{ f_{h} }{ u_{h} } |
| (6) |
| Δ​ur=−ηr​∂fr∂ur u_{r}=-_{r}{ f_{r} }{ u_{r} } |
| (7) |
In these equations, the slope, ∂f/∂u f/ u, is in meters and the step size, η, is in newtons per meter, so the change in push, Δ​u u, is in newtons. The gradient step is a modeling choice, not a claim that people compute gradients. The gradient step is the simplest form of incremental adjustment, which suits a partner with limited computational ability (Simon, 1955) who corrects a little each round instead of computing a best response. Attention, workload, fatigue, and trust then set the parameters of the human’s update (Section 6.2), and Section 9 states what the results need from this assumption. Neither partner sees the other’s loss; each follows only its own slope.

#### 3.5 The team update

Differentiating each loss with respect to the partner’s own push, with ∂p^h/∂uh=∂p^r/∂ur=1/k{p}_{h}/ u_{h}={p}_{r}/ u_{r}=1/k, gives the two slopes in Equations 8 and 9.

| gh g_{h} |
| ≡∂fh∂uh=(p^h−p⋆)+λ​uh=(1k+λ)​uh+whk​ur−p⋆{ f_{h} }{ u_{h} }=({p}_{h}-p^)+ u_{h}=({1}{k}+)u_{h}+{w_{h} }{k}u_{r}-p^ |
| (8) |
| gr g_{r} |
| ≡∂fr∂ur=(p^r−p⋆)+λ​ur=wrk​uh+(1k+λ)​ur−p⋆{ f_{r} }{ u_{r} }=({p}_{r}-p^)+ u_{r}={w_{r} }{k}u_{h}+({1}{k}+)u_{r}-p^ |
| (9) |
In these equations, each loss is in joules and each push in newtons, so each slope is in joules per newton, which is meters. Each slope is the distance by which the partner expects the object to miss the goal, plus an effort term, λ​u u, also in meters. Collecting the pushes, u→=(uh,ur){u}=(u_{h},u_{r}), and the slopes, g→=(gh,gr){g}=(g_{h},g_{r}), the second derivatives of the two losses form the matrix in Equation 10, and the team update follows in Equations 11 and 12.

| J=[∂2fh∂uh2∂2fh∂uh​∂ur∂2fr∂ur​∂uh∂2fr∂ur2]=[1k+λwhkwrk1k+λ]=[dhρhρrdr]J={bmatrix}{^{2}f_{h} }{ u_{h}^{2} }&{^{2}f_{h} }{ u_{h} u_{r} }\\[10.0pt]
{^{2}f_{r} }{ u_{r} u_{h} }&{^{2}f_{r} }{ u_{r}^{2} }{bmatrix}={bmatrix}{1}{k}+&{w_{h} }{k}\\[4.0pt]
{w_{r} }{k}&{1}{k}+{bmatrix}={bmatrix}d_{h}&_{h}\\[4.0pt]
_{r}&d_{r}{bmatrix} |
| (10) |
In this equation, the middle matrix differentiates Equations 8 and 9 once more, and the right matrix names its entries. The steepness, dh=dr=d=1/k+λd_{h}=d_{r}=d=1/k+, is how fast a partner’s slope grows with its own push. The couplings, ρh=wh/k_{h}=w_{h}/k and ρr=wr/k_{r}=w_{r}/k, are how fast a partner’s slope changes with the other’s push. All four entries are in meters per newton.

| g→=J​u→−p⋆​1→{g}=J{u}-p^{1} |
| (11) |
| Δ​u→=−𝜼​g→{u}=-{g} |
| (12) |
In these equations, JJ is the game Jacobian, the Jacobian of the two slopes with respect to the two pushes; 1→=(1,1){1}=(1,1); and the step-size matrix, 𝜼=diag⁡(ηh,ηr)=diag(_{h},_{r}), holds each partner’s step size. Appendix A checks, one step at a time, that the first row of Equation 11 is the human’s slope, Equation 8.

The equilibrium, u¯=(u¯h,u¯r){u}=({u}_{h},{u}_{r}), is the pair of pushes at which both slopes are zero. Setting both rows of Equation 11 to zero and solving by substitution gives Equations 13 to 15; Appendix A carries out the substitution one step at a time.

| u¯r=p⋆​(dh−ρr)dh​dr−ρh​ρr{u}_{r}={p^(d_{h}-_{r})}{d_{h}d_{r}-_{h}_{r} } |
| (13) |
| u¯h=p⋆​(dr−ρh)dh​dr−ρh​ρr{u}_{h}={p^(d_{r}-_{h})}{d_{h}d_{r}-_{h}_{r} } |
| (14) |
| J​u¯=p⋆​1→J{u}=p^{1} |
| (15) |
In these equations, the shared denominator, dh​dr−ρh​ρrd_{h}d_{r}-_{h}_{r}, must not be zero. If the denominator were zero, the two partners’ zero-slope lines would be parallel, so the team would have either no equilibrium or a whole line of equilibria, and neither push would be pinned down. The third equation, Equation 15, states both zero-slope conditions as one matrix equation. The equilibrium, u¯{u}, is the point at which each partner is satisfied under its own model. With correct models, wh=wr=1w_{h}=w_{r}=1, the equilibrium is the correct-model equilibrium. We write u¯{u} rather than a starred symbol because u¯{u} is where the team stops, right or wrong; the goal, p⋆p^, is not reached even with correct models, because the effort cost holds both partners back.
With correct models, wh=wr=1w_{h}=w_{r}=1, Equations 14 and 13 yield the correct-model equilibrium, u¯h=u¯r=0.476{u}_{h}={u}_{r}=0.476 N. With the robot’s misreading of the human, wr=−2w_{r}=-2, Equations 14 and 13 yield u¯=(0.031,0.966){u}=(0.031,0.966) N, which differs from the correct-model equilibrium.

Substituting p⋆​1→=J​u¯p^{1}=J{u} from Equation 15 into Equation 11 rewrites the slopes in terms of the deviation from equilibrium, u→−u¯{u}-{u}, or deviation for short: how far each push is from its equilibrium value, in newtons. Equation 16 gives the result, and Appendix A shows the steps.

| g→=J⁡(u→−u¯){g}=J({u}-{u}) |
| (16) |
In this equation, the human’s row reads gh=dh​(uh−u¯h)+ρh​(ur−u¯r)g_{h}=d_{h}(u_{h}-{u}_{h})+_{h}(u_{r}-{u}_{r}). Both slopes are zero exactly at u¯{u}. All pushes in this paper are absolute pushes; the deviation appears wherever the distance from equilibrium matters.

Figure 2 shows each partner’s loss over the space of choices, (uh,ur)(u_{h},u_{r}). Each partner controls only one direction, shown by the arrow. The dashed line marks where that partner’s own slope is zero, which is the partner’s best response to the other’s push, and the equilibrium, ⋆, is where the two dashed lines cross. With correct models, simultaneous steps settle at ⋆. When the robot misreads the human, the robot’s loss is tilted differently, and the same steps spiral away from ⋆.

Figure 2: Each partner’s loss over the space of choices, (uh,ur)(u_{h},u_{r}), in absolute pushes, with k=1k=1, λ=0.1=0.1, p⋆=1p^=1, wh=1w_{h}=1, and η=0.8=0.8. Arrows show the direction each partner controls; dashed lines mark each partner’s best response, where that partner’s own slope is zero; ⋆ marks the equilibrium, where the two best responses meet. Top row: the ideal team, in which the robot models the human correctly (wr=1w_{r}=1); simultaneous gradient steps settle. Bottom row: the running example, in which the robot misreads the human (wr=−2w_{r}=-2); the same steps spiral out. The script that generates this figure is available at https://github.com/CORE-Robotics-Lab/teaming-without-capitulation.

### 4 Pull and curl

#### 4.1 Splitting the team update

Every square matrix is the sum of a symmetric part and an antisymmetric part, and Balduzzi et al. (2018) apply this split to the game Jacobian. Balduzzi et al. relate the symmetric component to potential games and the antisymmetric component to what the same authors call Hamiltonian games. The pull and the curl defined below are these two components. In a team, the pull draws the partners toward equilibrium, and the curl pushes the partners sideways. We split the game Jacobian rather than the update, because unequal step sizes change the update’s own rotation; the energy of Section 5 divides by the step sizes to undo that change. For the team, the two parts are given in Equations 17 to 19.

| S S |
| =12​(J+J⊤)=[dhρh+ρr2ρh+ρr2dr]={1}{2}(J+J^{p})={bmatrix}d_{h}&{_{h}+_{r} }{2}\\
{_{h}+_{r} }{2}&d_{r}{bmatrix} |
| (17) |
| A A |
| =12​(J−J⊤)=a​[01−10]={1}{2}(J-J^{p})=a{bmatrix}0&1\\
-1&0{bmatrix} |
| (18) |
| a a |
| =ρh−ρr2=wh−wr2​k={_{h}-_{r} }{2}={w_{h}-w_{r} }{2k} |
| (19) |
In these equations, SS is the pull: a symmetric matrix whose off-diagonal entry is the average of the two couplings, ρ¯=12​(ρh+ρr)={1}{2}(_{h}+_{r}), in meters per newton, and a shared bowl when SS is positive definite (Equation 25). AA is the curl, and its size, aa, in meters per newton, is half the difference between the two couplings. Both SS and AA are in meters per newton, like JJ. The curl pushes at right angles to the direction toward u¯{u}. To see why, multiply the curl part of the slopes, A⁡(u→−u¯)=(a⁡(ur−u¯r),−a⁡(uh−u¯h))A({u}-{u})=(a(u_{r}-{u}_{r}),\ -a(u_{h}-{u}_{h})), by the deviation, as shown in Equation 20.

| (u→−u¯)⊤​A​(u→−u¯)=a⁡(uh−u¯h)​(ur−u¯r)−a⁡(ur−u¯r)​(uh−u¯h)=0({u}-{u})^{p}A({u}-{u})=a(u_{h}-{u}_{h})(u_{r}-{u}_{r})-a(u_{r}-{u}_{r})(u_{h}-{u}_{h})=0 |
| (20) |
In this equation, the two products are equal and opposite, so the curl part of the slopes has no component along the deviation.

To see why we call AA the curl, treat the two slopes as a vector field, g→​(u→)=(gh,gr){g}({u})=(g_{h},g_{r}), over the pushes. The curl of this field is given in Equation 21.

| ∇×g→=∂gr∂uh−∂gh∂ur=ρr−ρh=−2​a×{g}={ g_{r} }{ u_{h} }-{ g_{h} }{ u_{r} }=_{r}-_{h}=-2a |
| (21) |
In this equation, the curl of the slope field, ∇×g→×{g}, in meters per newton, measures how much the field rotates. Equation 21 implies the chain of equivalences in Equation 22.

| A=0⇔∇×g→=0⇔ρh=ρr⇔wh=wrA=0×{g}=0_{h}=_{r} w_{h}=w_{r} |
| (22) |
In this equation, the last equivalence uses ρh=wh/k_{h}=w_{h}/k and ρr=wr/k_{r}=w_{r}/k from Equation 10.

#### 4.2 Curl measures misalignment, not error

Suppose both partners hold the same wrong mental model of each other, wh=wr≠1w_{h}=w_{r} 1; for example, each partner believes that the other’s push has half its true effect. The two couplings are then equal, so A=0A=0 by Equation 19: the two partners descend one shared surface and nothing circles. When that surface is a bowl and the steps are small enough, the partners settle together, but away from the correct-model equilibrium. Human factors research draws the same line between how shared teammates’ mental models are and how accurate the models are (Mathieu et al., 2005); the curl measures how shared the two models are, not how accurate either model is. In the pushing task the partners share the goal, so the curl comes only from their models. Thesis 3 (Section 6) shows that misaligned goals also create curl when the partners’ models of the task let their actions interact. In general, the curl therefore measures misalignment between the partners, in their models of each other or in their goals, and not the error of either partner. Three consequences follow for measuring teams.

1. 
Measure the two models as a pair. How wrong each partner’s model is, measured one partner at a time, does not predict circling; when ηh​dh=ηr​dr_{h}d_{h}=_{r}d_{r}, the signs of the two couplings do (Lemma 2).

2. 
Settling is not evidence of correct models. A team can settle, without circling, at the equilibrium that two equally wrong models produce, which differs from the correct-model equilibrium. Settling alone establishes neither agreement nor accuracy of the partners’ models, because a team whose models disagree also settles when its steps are small enough (Lemma 1). In the pushing task, zero curl establishes equal weights, but settling does not establish zero curl.

3. 
Repairing one side can create curl. Suppose both partners discount the other’s push by half, wh=wr=0.5w_{h}=w_{r}=0.5, so a=0a=0 by Equation 19. If the robot alone repairs its model, so that wr=1w_{r}=1, then a=(0.5−1)/(2k)=−0.25/ka=(0.5-1)/(2k)=-0.25/k. The one-sided repair therefore creates curl where there was none. The repaired team’s two couplings still have the same sign, so the team does not circle (Lemma 2), and the curl shows up only in an estimate of aa from logs, which question Q3 of Section 8 would test.

### 5 When does a team settle?

#### 5.1 The curl never helps the pull

We track the team’s energy, E=(uh−u¯h)2/ηh+(ur−u¯r)2/ηrE=(u_{h}-{u}_{h})^{2}/_{h}+(u_{r}-{u}_{r})^{2}/_{r}, in joules: a weighted squared distance from the equilibrium, u¯{u}, that is, a weighted size of the deviation, u→−u¯{u}-{u}. Each partner has its own step size, because Thesis 2 expects the partners to adapt at different rates, and a prime marks the next round. Appendix B derives, one step at a time, the energy after one round, shown in Equations 23 and 24.

| E′ E^ |
| =E−2​P⏟pull+ηh​gh2+ηr​gr2⏟overshoot=E-{2P}_{ { {[rgb]{0.1211,0.543,0.5898}pull} } }+{_{h}g_{h}^{2}+_{r}g_{r}^{2} }_{ { {[rgb]{0.8516,0.4648,0.168}overshoot} } } |
| (23) |
| P P |
| =dh​(uh−u¯h)2+dr​(ur−u¯r)2+(ρh+ρr)​(uh−u¯h)​(ur−u¯r)=d_{h}(u_{h}-{u}_{h})^{2}+d_{r}(u_{r}-{u}_{r})^{2}+(_{h}+_{r})(u_{h}-{u}_{h})(u_{r}-{u}_{r}) |
| (24) |
In these equations, the pull term, PP, in joules, removes energy wherever PP is positive, and the overshoot, which is never negative and grows with the step sizes, adds energy. Only the sum ρh+ρr_{h}+_{r} appears in PP; the difference, which sets the curl (Equation 19), cancels. A disagreement between the partners therefore never helps the pull: the curl only pushes the team sideways, and the curl alone makes every round add energy (Appendix B).

A simple, sufficient test for settling follows. When the pull matrix, SS, is positive definite, PP is positive for every deviation other than zero, so small enough steps lower the energy on every round. Appendix B shows that SS is positive definite exactly when the condition in Equation 25 holds.

| dh>0anddh​dr−ρ¯2>0d_{h}>0 d_{h}d_{r}-^{2}>0 |
| (25) |
In this equation, the product of the partners’ responses to their own pushes, dh​drd_{h}d_{r}, must outweigh the square of the average response to the other’s push, ρ¯2^{2}; with equal steepness, dd must outweigh |ρ¯|||. The test is sufficient but not necessary, and Section 5.2 gives the exact test.

#### 5.2 Why eigenvalues decide whether a team settles

Equations 12 and 16 combine into one round of the team update, as shown in Equations 26 to 29.

| Team update |
| u→′−u→{u}^-{u} |
| =−𝜼​g→=-{g} |
| (26) |
| write Δ​u→{u} in (12) as the new pushes minus the old |
| Substitute the slopes |
| u→′−u→{u}^-{u} |
| =−𝜼​J​(u→−u¯)=-J({u}-{u}) |
| (27) |
| substitute (16) into (26) |
| Add the deviation |
| u→′−u¯{u}^-{u} |
| =(u→−u¯)−𝜼​J​(u→−u¯)=({u}-{u})-J({u}-{u}) |
| (28) |
| add u→−u¯{u}-{u} to both sides of (27) |
| Factor |
| u→′−u¯{u}^-{u} |
| =(I−𝜼​J)​(u→−u¯)=(I-J)({u}-{u}) |
| (29) |
| factor u→−u¯{u}-{u} out of the right side of (28) |
In these equations, u→′{u}^ is the pair of pushes after the round, in newtons, and II is the 2×22× 2 identity matrix. Equation 30 names the matrix in Equation 29.

| R=I−𝜼​JR=I-J |
| (30) |
In this equation, RR is the one-round matrix, which has no units: every round multiplies the deviation, u→−u¯{u}-{u}, by RR. The multiplication is exact, not an approximation near equilibrium, because the quadratic losses of Section 3 make every slope a linear function of the pushes. For a general smooth update that depends only on the current pushes, u→′=𝒰⁡(u→){u}^=U({u}), the matrix that describes the team near the equilibrium is the derivative of the update, D​𝒰​(u¯)DU({u}) (Mazumdar et al., 2020). For the simultaneous gradient steps of Equation 12 with other smooth losses, D​𝒰​(u¯)=I−𝜼​JDU({u})=I-J, with JJ evaluated at the equilibrium. If every eigenvalue of D​𝒰​(u¯)DU({u}), defined in step (a) below, has size below one, a team that starts close enough to the equilibrium settles; an eigenvalue of size exactly one leaves the question open.

Every round multiplies the deviation by the same matrix, so whether the team settles depends only on what RR does to a deviation when applied again and again. The steps below build the answer one idea at a time; Appendix D quotes verbatim the textbook facts that the steps and the proofs below use. The rule of step (c) holds for any number of partners; the geometric discussion in steps (b) and (e), and Lemmas 1, 2 and 3, specialize to two partners, where the trace and the determinant of a 2×22× 2 matrix make the conditions explicit.

(a) 
A matrix stretches and turns. Multiplying a deviation by RR can change both its length and its direction. A direction that RR does not turn is called an eigenvector: a deviation along an eigenvector only grows, shrinks, or flips to the opposite side of u¯{u} (Margalit and Rabinoff, 2019, Section 5.1). The factor by which the deviation grows or shrinks is the eigenvalue, μ, which has no units.

(b) 
Three cases. Because RR has real entries, each eigenvalue is either a real number or one of a conjugate pair, ξ+i​ζ+i and ξ−i​ζ-i: two complex numbers with the same real part, ξ, and opposite imaginary parts, ±ζ (Margalit and Rabinoff, 2019, Section 5.5). A real eigenvalue belongs to a direction that RR does not turn, as in step (a). A conjugate pair means that RR turns every deviation on every round: in suitable coordinates, RR rotates by an angle, θ, and scales by the size of the pair, |μ|=ξ2+ζ2||={^{2}+^{2} } (Margalit and Rabinoff, 2019, Section 5.5). In the team’s own coordinates, the turn and the change in length can vary from round to round, but the size of the pair still sets the growth or decay over many rounds; this turning is circling. With two partners, RR has either two real eigenvalues or one conjugate pair, which gives the three rows of Table 1.

(c) 
The rule. If a deviation lies along a real eigenvector, then after nn rounds the deviation is exactly μn^{n} times its starting value, so the deviation shrinks to zero when |μ|<1||<1. The same rule covers every deviation and complex eigenvalues: repeated multiplication by a matrix drives every vector to zero exactly when every eigenvalue of the matrix has size below one (MIT OpenCourseWare, 2011). The rule also holds when RR has only one direction that RR does not turn; Appendix D gives the two-line argument. The team therefore settles from every starting point exactly when every eigenvalue of RR has size below one.

(d) 
From RR back to JJ. Write J𝜼=𝜼​JJ_{}=J, the game Jacobian with the human’s row multiplied by ηh_{h} and the robot’s row multiplied by ηr_{r}; J𝜼J_{} has no units, and R=I−J𝜼R=I-J_{} by Equation 30. We write μ for an eigenvalue of RR and ν for an eigenvalue of J𝜼J_{}. If v→{v} is an eigenvector of J𝜼J_{} with eigenvalue ν, then R​v→=v→−J𝜼​v→=(1−ν)​v→R{v}={v}-J_{}{v}=(1-){v}. The matrices RR and J𝜼J_{} therefore share their eigenvectors, each eigenvalue of RR is μ=1−ν=1-, and RR turns every deviation exactly when J𝜼J_{} has complex eigenvalues. With equal step sizes, J𝜼J_{} reduces to the scalar multiple η​J J.

(e) 
Small step sizes. The matrix J𝜼J_{} has two eigenvalues, ν1_{1} and ν2_{2}, so RR has two, μ1=1−ν1_{1}=1-_{1} and μ2=1−ν2_{2}=1-_{2}. The argument below applies to each pair separately, so we drop the subscript. Write ν=ξ+i​ζ=+i, with real part ξ=Re⁡(ν)=Re() and imaginary part ζ, both without units. The squared size of a complex number is the square of its real part plus the square of its imaginary part, which gives Equations 31 to 33.

| Substitute |
| μ |
| =(1−ξ)−i​ζ=(1-)-i |
| (31) |
| substitute ν=ξ+i​ζ=+i into μ=1−ν=1- |
| Squared size |
| |μ|2||^{2} |
| =(1−ξ)2+ζ2=(1-)^{2}+^{2} |
| (32) |
| square the real part and the imaginary part of (31), and add |
| Expand |
| |μ|2||^{2} |
| =1−2​ξ+(ξ2+ζ2)=1-2+(^{2}+^{2}) |
| (33) |
| multiply out (1−ξ)2(1-)^{2} in (32) |
In these equations, shrinking both step sizes in the same proportion shrinks ξ and ζ in that proportion, so ξ2+ζ2^{2}+^{2} shrinks faster than 2​ξ2. For small enough step sizes, |μ|<1||<1 exactly when ξ=Re⁡(ν)>0=Re()>0, so small step sizes let the team settle exactly when every eigenvalue of J𝜼J_{} has a positive real part.

Table 1: What a real 2×22× 2 matrix, RR, can do to a deviation, and when repeated rounds settle. In suitable coordinates, a complex pair rotates and scales; in the team’s own coordinates, a single round can lengthen or shorten a deviation even when the pair has size one.

| Eigenvalues of RR |
| Directions not turned |
| Settles when |
| Two real numbers |
| two, or, if the two are equal, one or every direction |
| both sizes are below one |
| Complex pair of size one |
| none |
| never: a deviation other than zero keeps circling |
| Complex pair of another size |
| none |
| the size is below one: an inward spiral |

#### Lemma 1 (When small step sizes let the team settle).

Let dh>0d_{h}>0 and dr>0d_{r}>0. When both step sizes are small enough, whatever the ratio between them, the team settles at u¯{u} from every starting point, that is, the deviation, u→−u¯{u}-{u}, shrinks to zero, exactly when the condition in Equation 34 holds (proof below).

| dh​dr−ρh​ρr>0d_{h}d_{r}-_{h}_{r}>0 |
| (34) |
In this equation, the left side is the determinant of the game Jacobian, det(J)(J), in square meters per square newton. Proof of Lemma 1. By step (e), small step sizes let the team settle exactly when both eigenvalues of J𝜼J_{}, ν1_{1} and ν2_{2}, have positive real parts. For a 2×22× 2 matrix, the trace equals the sum of the two eigenvalues, and the determinant equals the product of those two eigenvalues (Miller et al., 2013). By step (b), ν1_{1} and ν2_{2} are either both real or a conjugate pair, which gives the two cases in Equations 35 to 44.

| Sum |
| ν1+ν2_{1}+_{2} |
| =tr⁡(J𝜼)=ηh​dh+ηr​dr>0=tr(J_{})=_{h}d_{h}+_{r}d_{r}>0 |
| (35) |
| trace = sum of eigenvalues; add the diagonal of 𝜼​JJ, with ηi>0_{i}>0 and di>0d_{i}>0 |
| Product |
| ν1​ν2_{1}_{2} |
| =det(J𝜼)=ηh​ηr​(dh​dr−ρh​ρr)=(J_{})=_{h}_{r}(d_{h}d_{r}-_{h}_{r}) |
| (36) |
| determinant = product of eigenvalues; det(𝜼​J)=ηh​ηr​det(J)(J)=_{h}_{r}(J) |
| Case I: both real |
| det(J𝜼)>0(J_{})>0 |
| ⟹ν1​ν2>0⟹ν1>0​and​ν2>0_{1}_{2}>0_{1}>0\ and\ _{2}>0 |
| (37) |
| by (36), the two share a sign; both negative would make the sum (35) negative |
| det(J𝜼)≤0(J_{})≤ 0 |
| ⟹ν1​ν2≤0⟹ν1≤0​or​ν2≤0_{1}_{2}≤ 0_{1}≤ 0\ or\ _{2}≤ 0 |
| (38) |
| by (36), a product that is not positive has a factor that is not positive |
| Case I result |
| ν1>0​and​ν2>0⇔det(J𝜼)>0_{1}>0\ and\ _{2}>0(J_{})>0 |
| (39) |
| combine (37) and (38) |
| Case II: conjugate pair |
| ν1+ν2_{1}+_{2} |
| =2​ξ=tr⁡(J𝜼)>0=2=tr(J_{})>0 |
| (40) |
| substitute ν1=ξ+i​ζ_{1}=+i and ν2=ξ−i​ζ_{2}=-i into (35) |
| ν1​ν2_{1}_{2} |
| =ξ2+ζ2=det(J𝜼)>0=^{2}+^{2}=(J_{})>0 |
| (41) |
| multiply (ξ+i​ζ)​(ξ−i​ζ)(+i)(-i) in (36) |
| Case II result |
| Re⁡(ν1)=Re⁡(ν2)=ξ>0​and​det(J𝜼)>0Re(_{1})=Re(_{2})=>0\ and\ (J_{})>0 |
| (42) |
| (40) and (41) both hold for every conjugate pair |
| Both cases |
| Re⁡(ν1)>0​and​Re​(ν2)>0⇔det(J𝜼)>0Re(_{1})>0\ and\ Re(_{2})>0(J_{})>0 |
| (43) |
| (39) for a real pair; (42) for a conjugate pair |
| Settles |
| settles at small steps |
| ⇔ηhηrdet(J)>0⇔det(J)>0□_{h}_{r}(J)>0(J)>0 |
| (44) |
| step (e) and (43); substitute (36); ηh​ηr>0_{h}_{r}>0 |
Because ρh=ρ¯+a_{h}=+a and ρr=ρ¯−a_{r}=-a, the product of the couplings is ρh​ρr=ρ¯2−a2_{h}_{r}=^{2}-a^{2}, and Equation 45 follows.

| det(J)=(dh​dr−ρ¯2)+a2(J)=(d_{h}d_{r}-^{2})+a^{2} |
| (45) |
In this equation, the first term, dh​dr−ρ¯2d_{h}d_{r}-^{2}, is positive whenever SS is positive definite (Equation 25), and the curl adds a2≥0a^{2}≥ 0. Positive definite SS therefore implies the test of Lemma 1, and the curl can make up a shortfall in the first term, as in the worse misread of Table 2, so the curl helps a team with small step sizes settle.

#### Lemma 2 (When the team circles).

Let the partners use step sizes ηh>0_{h}>0 and ηr>0_{r}>0. The deviation turns around u¯{u} on every round, which we call circling (in suitable coordinates, the deviation follows an elliptical spiral, inward when the eigenvalues of RR have size below one and outward when the size is above one; at size exactly one, the deviation stays on an invariant ellipse without decaying, and the path closes only when the angle of rotation is a rational multiple of 2​π2), exactly when the condition in Equation 46 holds (proof below).

| (ηh​dh−ηr​dr)2+4​ηh​ηr​ρh​ρr<0(_{h}d_{h}-_{r}d_{r})^{2}+4_{h}_{r}_{h}_{r}<0 |
| (46) |
In this equation, the condition can hold only when ρh​ρr<0_{h}_{r}<0, so a team circles only when the two couplings have opposite signs: one partner reads the other’s push as helping, and the other reads the reverse. With equal step sizes, the condition becomes (dh−dr)2+4​ρh​ρr<0(d_{h}-d_{r})^{2}+4_{h}_{r}<0, which does not depend on the step size. Proof of Lemma 2. By step (d), the eigenvalues of RR are a conjugate pair exactly when the eigenvalues of J𝜼J_{} are. By step (b), a conjugate pair is exactly the case in which RR turns every deviation, and the eigenvalues ν1_{1} and ν2_{2} are either two real numbers or a conjugate pair, ξ±i​ζ i with ζ≠0 0. Equations 47 to 50, which reuse the sum and product in Equations 35 and 36, derive the condition.

| Difference squared |
| (ν1−ν2)2(_{1}-_{2})^{2} |
| =(ν1+ν2)2−4​ν1​ν2=tr​(J𝜼)2−4​det(J𝜼)=(_{1}+_{2})^{2}-4_{1}_{2}=tr(J_{})^{2}-4(J_{}) |
| (47) |
| expand both squares; substitute (35) and (36) |
| Case I: real pair |
| (ν1−ν2)2(_{1}-_{2})^{2} |
| ≥0≥ 0 |
| (48) |
| a real number squared is not negative |
| Case II: conjugate pair |
| (ν1−ν2)2(_{1}-_{2})^{2} |
| =(2​i​ζ)2=−4​ζ2<0=(2i)^{2}=-4^{2}<0 |
| (49) |
| ν1−ν2=2​i​ζ_{1}-_{2}=2i with ζ≠0 0 |
| Circling |
| circles |
| ⇔tr​(J𝜼)2−4​det(J𝜼)<0(J_{})^{2}-4(J_{})<0 |
| ⇔(ηhdh−ηrdr)2+4ηhηrρhρr<0□(_{h}d_{h}-_{r}d_{r})^{2}+4_{h}_{r}_{h}_{r}<0 |
| (50) |
| only Case II makes (47) negative; expand with (35) and (36) |
Substituting ρh​ρr=ρ¯2−a2_{h}_{r}=^{2}-a^{2} into Equation 46 shows that the team circles exactly when Equation 51 holds.

| a2>ρ¯2+(ηh​dh−ηr​dr)24​ηh​ηra^{2}>^{2}+{(_{h}d_{h}-_{r}d_{r})^{2} }{4_{h}_{r} } |
| (51) |
In this equation, the size of the curl, |a||a|, must outweigh the average coupling, |ρ¯|||, so curl is necessary for circling but not sufficient. With equal step sizes and equal steepness, as in the pushing task, the team circles exactly when |a|>|ρ¯||a|>||, that is, when the couplings have opposite signs.

#### Lemma 3 (How large a step a circling team can take).

Let the partners use step sizes ηh>0_{h}>0 and ηr>0_{r}>0, and let the team circle (Lemma 2). The team settles from every starting point exactly when the step sizes satisfy Equation 52 (proof below).

| ηh​ηr​(dh​dr−ρh​ρr)<ηh​dh+ηr​dr_{h}_{r}(d_{h}d_{r}-_{h}_{r})<_{h}d_{h}+_{r}d_{r} |
| (52) |
In this equation, the left side is det(J𝜼)(J_{}) and the right side is tr⁡(J𝜼)tr(J_{}). With equal step sizes, dividing by η​det(J)(J) gives the bound in Equation 53.

| η<dh+drdh​dr−ρh​ρr<{d_{h}+d_{r} }{d_{h}d_{r}-_{h}_{r} } |
| (53) |
In this equation, the numerator is the trace of JJ and the denominator is det(J)(J), which is positive for a circling team. The curl leaves the trace unchanged and adds a2a^{2} to the determinant, so more curl lowers the bound. Proof of Lemma 3. A circling team has a conjugate pair of eigenvalues of RR, and by step (c) the team settles exactly when the size of the pair is below one. Equations 54 to 56 solve this condition.

| Size of the pair |
| |μ1|2=|μ2|2|_{1}|^{2}=|_{2}|^{2} |
| =μ1​μ2=det(R)=_{1}_{2}=(R) |
| (54) |
| μ2_{2} is the conjugate of μ1_{1}; determinant = product of eigenvalues |
| Determinant of RR |
| det(R)(R) |
| =det(I−J𝜼)=1−tr⁡(J𝜼)+det(J𝜼)=(I-J_{})=1-tr(J_{})+(J_{}) |
| (55) |
| expand the 2×22× 2 determinant of I−J𝜼I-J_{} |
| Settling |
| det(R)<1(R)<1 |
| ⇔det(J𝜼)<tr⁡(J𝜼)(J_{})<tr(J_{}) |
| ⇔ηhηr(dhdr−ρhρr)<ηhdh+ηrdr□_{h}_{r}(d_{h}d_{r}-_{h}_{r})<_{h}d_{h}+_{r}d_{r} |
| (56) |
| subtract one in (55); substitute (35) and (36) |
The test of Equation 25 asks 1.21>ρ¯21.21>^{2}, and Lemma 1 asks 1.21>ρh​ρr1.21>_{h}_{r}.

Table 2: Four teams against the conditions of Section 5, with k=1k=1 N/m, λ=0.1=0.1 m/N, and d=1.1d=1.1 m/N. The last column gives the equal step sizes, η, in newtons per meter, at which the team settles from every starting point: below 2 divided by the larger eigenvalue of JJ for a team that does not circle and has two positive eigenvalues (step (c) of Section 5.2), and below tr⁡(J)/det(J)tr(J)/(J) for a team that circles (Equation 53). The inequality is strict, because at the bound the team does not settle. “None” means that no positive step sizes, equal or unequal, settle: det(𝜼​J)=ηh​ηr​det(J)<0(J)=_{h}_{r}(J)<0, so 𝜼​JJ has a negative real eigenvalue, ν, and RR has the eigenvalue 1−ν>11->1.

| Team |
| (wh,wr)(w_{h},w_{r}) |
| ρ¯ |
| d2−ρ¯2d^{2}-^{2} |
| det(J)(J) |
| Circles |
| Equal step sizes that settle |
| Correct models |
| (1,1)(1,1) |
| 11 |
| 0.210.21 |
| 0.210.21 |
| no |
| η<2/2.1=0.952<2/2.1=0.952 |
| Misread (running example) |
| (1,−2)(1,-2) |
| −0.5-0.5 |
| 0.960.96 |
| 3.213.21 |
| yes |
| η<2.2/3.21=0.685<2.2/3.21=0.685 |
| Worse misread |
| (1,−4)(1,-4) |
| −1.5-1.5 |
| −1.04-1.04 |
| 5.215.21 |
| yes |
| η<2.2/5.21=0.422<2.2/5.21=0.422 |
| Same misread on both sides |
| (−2,−2)(-2,-2) |
| −2-2 |
| −2.79-2.79 |
| −2.79-2.79 |
| no |
| none |
In the misread team, the eigenvalues of JJ are 1.1±1.41​i1.1 1.41i, so at the step of Figure 2, η=0.8=0.8 N/m, both eigenvalues of RR have size 1.29=1.14{1.29}=1.14, and the deviation grows without bound. In the worse misread, SS is not positive definite: at the deviation (1,1)(1,1) N, P=−0.8P=-0.8 J, so the energy rises on that round at every step size. Even so, det(J)>0(J)>0, so small step sizes let the team settle by Lemma 1. In the same misread on both sides, the curl is zero and no step size settles, because the shared surface is a saddle.

### 6 The five theses, formally

Each thesis below concerns one ingredient of the team update, Equation 12: the step sizes, 𝜼, the pull, SS, or the curl, AA.

#### 6.1 Thesis 1: Coupling

#### Thesis 1.

A team requires ρ≠0 0: each partner’s slope must depend on the other’s push.

With ρh=ρr=0_{h}=_{r}=0, the update separates into Δ​uh=−ηh​(dh​uh−p⋆) u_{h}=-_{h}(d_{h}u_{h}-p^) and Δ​ur=−ηr​(dr​ur−p⋆) u_{r}=-_{r}(d_{r}u_{r}-p^).

• 
ρ=0=0 because the task is split. Each outcome depends only on its own push. There is nothing to coordinate, so there is no team and no curl.

• 
ρ=0=0 because the partners ignore each other in a shared task (wh=wr=0w_{h}=w_{r}=0). Their learning decouples, but the physics does not. Each partner settles at u=k​p⋆/(1+k​λ)u=kp^/(1+k) as if alone, so the object settles at p=2​p⋆/(1+k​λ)p=2p^/(1+k), which overshoots a positive goal when k​λ<1k<1 and approaches 2​p⋆2p^ when effort is cheap. The partners fail to coordinate a task that still requires coordination.

• 
ρh=ρr≠0_{h}=_{r} 0. With equal couplings, both partners descend the same function, so the team behaves like one learner on one shared loss surface (Section 4), tilted by the coupling. When Equation 25 holds, that surface is bowl-shaped with its lowest point at u¯{u}, and with small enough steps the team settles there jointly.

• 
ρh≠ρr_{h}_{r}. The coupling that makes teaming possible also makes curl possible. When the two couplings also have opposite signs, the two steepnesses are equal, and both partners use the same step size, as in the pushing task, the team circles (Lemma 2), inward or outward depending on the step size (Lemma 3).

#### 6.2 Thesis 2: Adaptation

#### Thesis 2.

Human factors set the parameters of the human’s line of the team update, and the learning algorithm sets the robot’s.

The human’s line is Δ​uh=−ηh​(dh​uh+ρh​ur−p⋆)+noise u_{h}=-_{h}(d_{h}u_{h}+_{h}u_{r}-p^)+noise. We hypothesize that established human factors constructs move the terms of this line. Fatigue and workload may shrink the human’s steps and add noise. Multiple-resource theory predicts interference when explanations and control compete for the same resources (Wickens, 2002), which may add noise. Interpersonal expectancy effects, through which an experimenter’s expectations influence participants (Rosenthal and Rubin, 1978), may shift whw_{h} and ηh_{h}. Following Lee and See (2004), we keep three constructs apart. Trust is an attitude, which Lee and See (2004) define as “the attitude that an agent will help achieve an individual’s goals in a situation characterized by uncertainty and vulnerability.” Reliance is a behavior, which Lee and See (2004) distinguish from trust: how much the human’s actions depend on the robot’s, which in the model is the coupling, ρh_{h}. The mental model is the human’s understanding of how the robot’s push affects the task (Rouse and Morris, 1986), which in the model is the weight, whw_{h}. In the pushing task, ρh=wh/k_{h}=w_{h}/k, so reliance follows from the mental model and the physics. Trust guides reliance without determining reliance (Lee and See, 2004), so trust enters the model upstream, through how trust shapes whw_{h}; over-trust that leads the human to overweight the robot’s push appears as wh>1w_{h}>1. Situation awareness (SA), the perception, comprehension, and projection of the current situation, is distinct from the mental models used to form SA (Endsley, 1995). We hypothesize that SA affects how accurately the human tracks the robot’s push, and so ρh_{h}.

#### 6.3 Thesis 3: Misalignment

#### Thesis 3.

Curl arises when the partners’ couplings differ, ρh≠ρr_{h}_{r}. Different models can create curl on any task; different goals create curl only when the partners’ models of the task let their pushes interact.

Let the human’s model be any function, p^h​(uh,ur){p}_{h}(u_{h},u_{r}), its goal be ph⋆p^_{h}, and its loss be fh=k2​(p^h−ph⋆)2+λ2​uh2f_{h}={k}{2}({p}_{h}-p^_{h})^{2}+{2}u_{h}^{2}. Differentiating by uhu_{h} gives ∂fh/∂uh=k⁡(p^h−ph⋆)​∂p^h/∂uh+λ​uh f_{h}/ u_{h}=k({p}_{h}-p^_{h}){p}_{h}/ u_{h}+ u_{h}. Differentiating again by uru_{r}, with the product rule, gives the coupling in Equation 57.

| ρh=∂2fh∂uh​∂ur=k⁡[∂p^h∂uh​∂p^h∂ur⏟(i) mental model+(p^h−ph⋆)⏟(ii) goal gap​∂2p^h∂uh​∂ur⏟(iii) modeled interaction]_{h}={^{2}f_{h} }{ u_{h} u_{r} }=k[{ { {p}_{h} }{ u_{h} }{ {p}_{h} }{ u_{r} } }_{(i) mental model}+{({p}_{h}-p^_{h})}_{(ii) goal gap}{ {^{2}{p}_{h} }{ u_{h} u_{r} } }_{(iii) modeled interaction}] |
| (57) |
In this equation, term (i) is the mental model: for the pushing team, p^h=(uh+wh​ur)/k{p}_{h}=(u_{h}+w_{h}u_{r})/k gives ρh=wh/k_{h}=w_{h}/k, as in Equation 10. Term (ii) is what we call the goal gap: where the object is predicted to go relative to where this partner wants the object. Term (iii) is the modeled interaction: whether, in this partner’s model, one partner’s push changes the effect of the other’s. Term (iii) describes the task when the model describes the task correctly. Pushing against a spring makes term (iii) zero, because each newton moves the object the same amount whatever the other partner does. A task in which one push changes the effect of the other makes term (iii) nonzero. For example, if the predicted position is p^h=(uh+ur)/k+χ​uh​ur{p}_{h}=(u_{h}+u_{r})/k+_{h}u_{r}, with an interaction coefficient, χ, in meters per square newton, then term (iii) equals χ. Sliding a heavy box past static friction is a nonsmooth version of such an interaction, which Equation 57 does not cover directly.

#### 6.4 Thesis 4: Model repair and settling

#### Thesis 4.

Model repair, settling, and continued responsiveness are distinct. Under the conditions of Corollary 1, a correction that the robot alone applies lets a circling team settle at larger step sizes without repairing either model or freezing the human.

#### Definition 3 (Full model repair).

Full model repair sets both weights to their correct values, wh=wr=1w_{h}=w_{r}=1, while both partners keep their own goals and positive step sizes.

Repair specifies the models, not whether the team settles. Repair fixes where the team would settle: with correct models, Equations 14 and 13 give u¯h=u¯r=k​p⋆/(2+k​λ){u}_{h}={u}_{r}=kp^/(2+k), so the object settles at prepair=2​p⋆/(2+k​λ)p_{repair}=2p^/(2+k), 0.952 m in the running example, short of the goal because effort is penalized. Repair does not fix how large a step the team can take: a repaired team settles only for equal step sizes below 2/2.1=0.9522/2.1=0.952 N/m (Table 2), and above that bound the deviation overshoots and grows.

The converse also holds: a team can settle at larger step sizes without repair if the robot keeps its wrong model but takes the disagreement into account when the robot steps. Equations 58 and 59 describe this correction, not a repair. The correction draws on a limited theory of mind, the ability to impute mental states to others (Premack and Woodruff, 1978), which robotics has long sought to build (Scassellati, 2002). The robot needs the curl size, a=(wh−wr)/(2​k)a=(w_{h}-w_{r})/(2k), which measures how the human’s model differs from its own, but not which model is correct. The curl-aware teammate is a one-sided version of symplectic gradient adjustment (Balduzzi et al., 2018; Letcher et al., 2019), which applies the correction to every player. Here only the robot applies the correction: before stepping, the robot adds γ​a​gh_{h} to its slope, its own component of γ​A⊤​g→ A^{p}{g}, scaled by a correction strength, γ, in newtons per meter. The corrected slopes and their Jacobian are shown in Equations 58 and 59.

| g→γ{g}^ |
| =Tγ​g→,Tγ=[10γ​a1]=T_{g}, T_={bmatrix}1&0\\
 a&1{bmatrix} |
| (58) |
| Jγ J_ |
| =Tγ​J=[dhρhρr+γ​a​dhdr+γ​a​ρh]=T_J={bmatrix}d_{h}&_{h}\\
_{r}+ ad_{h}&d_{r}+ a_{h}{bmatrix} |
| (59) |
In these equations, TγT_ has no units. Because TγT_ is lower triangular with ones on its diagonal, det(Tγ)=1(T_)=1, so TγT_ is invertible for every γ, and the corrected slopes are zero exactly where the original slopes are zero, so the correction leaves the equilibrium, u¯{u}, unchanged. The correction acts on the whole slope field, g→γ=Jγ​u→−(p⋆,(1+γ​a)​p⋆){g}^=J_{u}-(p^,\ (1+ a)p^); changing JJ alone would move the equilibrium.
Balduzzi et al. (2018) and Letcher et al. (2019) apply the adjustment to every player at once and analyze that joint correction; to our knowledge, prior work does not give the effect of a one-sided adjustment on the condition on the step sizes for settling, which Corollary 1 states.

#### Corollary 1 (Curl-aware teammate; corollary of Lemma 3).

Let the partners use step sizes ηh>0_{h}>0 and ηr>0_{r}>0, with dh>0d_{h}>0 and dr>0d_{r}>0, and let the robot add γ​a​gh_{h} to its slope, with a correction strength, γ>0>0, in newtons per meter. The correction leaves the equilibrium and det(J)(J) unchanged and changes the trace of JJ by γ​a​ρh_{h} and the trace of 𝜼​JJ by ηr​γ​a​ρh_{r}_{h}. If the uncorrected team circles, then a​ρh>0a_{h}>0 and the trace rises. If, in addition, the corrected team still circles, so that both 𝜼​JJ and 𝜼​JγJ_ have a conjugate pair of eigenvalues, the condition for settling relaxes from ηh​ηr​det(J)<ηh​dh+ηr​dr_{h}_{r}(J)<_{h}d_{h}+_{r}d_{r} to ηh​ηr​det(J)<ηh​dh+ηr​(dr+γ​a​ρh)_{h}_{r}(J)<_{h}d_{h}+_{r}(d_{r}+ a_{h}). With equal step sizes, the strict upper bound on the step size rises from (dh+dr)/det(J)(d_{h}+d_{r})/(J) to (dh+dr+γ​a​ρh)/det(J)(d_{h}+d_{r}+ a_{h})/(J) (proof in Appendix E).

Where 𝜼​JγJ_ has real eigenvalues, Corollary 1 does not apply, and the test is whether every eigenvalue of I−𝜼​JγI-J_ has size below one. The three conditions of Appendix G, with JγJ_ in place of JJ, give that test. With equal step sizes, 𝜼​JγJ_ has real eigenvalues exactly when JγJ_ does.
In the running example, with γ=0.6=0.6 N/m and a=1.5a=1.5 m/N, Equation 59 gives JγJ_ with rows (1.1,1)(1.1,1) and (−1.01,2.0)(-1.01,2.0) m/N. The bound rises from 0.685 to 0.966 N/m, and at η=0.8=0.8 N/m the size of the eigenvalues of RR falls from 1.14 to 0.76, while both partners’ updates still depend on the other. The correction keeps both weights but changes the robot’s effective coupling from ρr_{r} to ρr+γ​a​dh_{r}+ ad_{h}, here from −2-2 to −1.01-1.01 m/N. The correction does not remove the curl, the circling, or the misread equilibrium, u¯=(0.031,0.966){u}=(0.031,0.966) N; the angle by which RR turns in suitable coordinates even grows, from 1.47 to 1.89 radians. A real robot must estimate aa and the human’s slope, ghg_{h}; whether the person’s own updates stay the same is question Q2 of Section 8.

Many other changes can also make a team settle, and Table 3 lists six that the model and the literature suggest. The list is not exhaustive, and the changes do not all let the team settle at the step sizes it used before. Slowing down is enough on its own: in the running example, both partners stepping at η=0.6=0.6 N/m settle without repair or freezing (Table 2).

Table 3: Illustrative changes to a co-adapting team. The changes are not an exhaustive classification, and they do not all let the team settle at unchanged step sizes. The last column pairs each change with a published behavior that resembles the change; none of the studies estimated the terms of the team update, so each pairing is our interpretation, not an identified mechanism.

| Change |
| What changes in the model |
| What the change does not establish |
| Related finding |
| Hold one partner’s push fixed (e.g., the human’s) |
| That partner stops updating and responding (e.g., ηh=0_{h}=0). |
| The other partner settles only under its own step-size condition; the final position can match repair (Thesis 5). |
| Some participants kept their own strategy while a robot adapted to them (Nikolaidis et al., 2017). |
| Remove one partner’s response to the other (e.g., the robot’s) |
| One coupling becomes zero (e.g., ρr=0_{r}=0). |
| The curl need not become zero, and the team has lost reciprocal responsiveness. |
| People avoided an algorithm after seeing the algorithm err (Dietvorst et al., 2015). Self-play agents overfit to their training partners (Strouse et al., 2021), and learned teaming agents decoupled from the human (Paleja et al., 2024). |
| Adopt the partner’s goal or model (e.g., the human adopts the robot’s) |
| That partner’s loss, and generally its whole row of JJ, changes (e.g., the human’s row). |
| A shared loss does not guarantee settling at the previous step sizes. |
| Explanations raised acceptance of AI recommendations regardless of correctness (Bansal et al., 2021). Language models matched a user’s stated beliefs over the truthful answer (Sharma et al., 2024). |
| Reduce both step sizes, keeping them positive |
| Adaptation slows (e.g., ηh_{h} and ηr_{r} halve), and both partners still respond. |
| Neither model becomes correct; settling still needs Lemmas 1 and 3. |
| People recalibrated reaching more slowly when their feedback was less certain (Burge et al., 2008). |
| Repair the models |
| Both weights equal one, wh=wr=1w_{h}=w_{r}=1. |
| Step-size limits remain, and the effort cost keeps the object short of the goal. Repairing one model alone can create curl (Section 4). |
| A robot identified the person’s control law within a differential-game model, yielding stable physical interaction (Li et al., 2019). Cross-training improved mental-model convergence and team performance (Nikolaidis and Shah, 2013). An AI update that raised AI accuracy could lower team performance (Bansal et al., 2019). |
| Robot-only correction |
| The robot’s update rule changes (e.g., Equation 58); both weights stay fixed. |
| The equilibrium is not repaired; Corollary 1 gives a conditional relaxation of the step-size condition. |
| Not yet tested with people; proposed as question Q2 of Section 8. |

#### 6.5 Thesis 5: Evaluation

#### Thesis 5.

The final object position does not, in general, identify whether both partners remained responsive during adaptation.

Suppose that the human stops updating at a fixed push, uh=cu_{h}=c, so that ηh=0_{h}=0 from then on, while the robot keeps its original update, shown in Equation 60.

| ur′=ur−ηr​(ρr​c+dr​ur−p⋆)u_{r}^=u_{r}-_{r}(_{r}c+d_{r}u_{r}-p^) |
| (60) |
In this equation, the robot’s slope, ρr​c+dr​ur−p⋆_{r}c+d_{r}u_{r}-p^, is Equation 9 with the human’s push fixed at cc. Proposition 1 states where the object then settles.

#### Proposition 1 (Final object position does not identify reciprocal adaptation).

Let dr>0d_{r}>0 and 0<ηr<2/dr0<_{r}<2/d_{r}. The robot settles at ur=(p⋆−ρr​c)/dru_{r}=(p^-_{r}c)/d_{r}, and the object settles at p=[c⁡(1−ρr/dr)+p⋆/dr]/kp=[c(1-_{r}/d_{r})+p^/d_{r}]/k. If ρr≠dr_{r} d_{r}, that position is a straight-line function of cc that is not constant, so a fixed human push can produce any final position, including the position reached by a team whose models are both correct (proof in Appendix E).

In the running example at η=0.8=0.8 N/m, the correct-model team settles with pushes of 0.476 N each, and a human fixed at 0.015 N, with the misread robot settling at 0.937 N, puts the object at the same 0.952 m.

Both teams settle at η=0.8=0.8 N/m, whereas the original misread team spirals out at that step (Table 2). The two teams’ final pushes differ, so the separate pushes tell these two teams apart; in general, telling whether both partners stayed responsive can need the team’s response to a perturbation. The construction assumes unconstrained pushes and excludes ρr=dr_{r}=d_{r}. That a suitable fixed push exists does not show how often people choose one, and a delegated fixed push is not automatically capitulation; the counterexample establishes a loss of reciprocal adaptation, not a motive.

A study of decision support for coordinating patient care (Gombolay et al., 2018) shows the same point with people. Clinicians accepted high-quality recommendations at a 90% rate, a rate that fits both calibrated reliance and acceptance of whatever the system proposes. Changing the quality of the recommendations separates the two.

### 7 Measuring teams as they co-adapt

The theory suggests three practices for evaluating human–agent teams. First, report how each partner responded to the other, with its uncertainty, next to the task score, because the final object position does not show whether both partners kept adapting (Proposition 1). Second, evaluate both partners as learners and report the disagreement between their models. Holding one partner fixed (e.g., the robot) can help identify the other’s response, but the curl depends on both couplings, and averaging over the two models removes the quantity that predicts circling (Equation 21). Robot learning can repair wrw_{r}. Legible motion can communicate the robot’s intended goal (Dragan et al., 2013). Whether explanations or legible motion also repair the human’s estimate of the robot’s action effect, whw_{h}, needs a direct probe. Third, measure the partners’ mental models directly (Mathieu et al., 2000; Cooke et al., 2000). In the model, whw_{h} is the human’s predicted effect of a known robot push on the object, not a prediction of the robot’s next action, so a direct probe asks the human where the object will end up under specified pushes of both partners.

#### 7.1 The teaming index

The final object position does not show whether both partners kept adapting (Thesis 5), so we propose a model-dependent index of how the partners responded to each other. The index needs a log of each partner’s actions, a shared outcome, yty_{t}, that both partners’ actions move, and the calibration inputs of Appendix F: a baseline, a correct reference slope, and enough variation. The recipe of Appendix F turns each action into its contribution to yty_{t} and averages each partner’s contributions over windows; Xi,nX_{i,n} is partner ii’s average contribution in window nn, and Δ​Xi,n X_{i,n} is the change to the next window. Each window must hold exactly one adaptation step of each partner (Appendix F). The recipe then regresses each partner’s change on the partner’s own level and on the other partner’s level, as shown for the human in Equation 61; the robot’s regression swaps the roles.

| Δ​Xh,n=β0,h+β1,h​Xh,n+β2,h​Xr,n+εn X_{h,n}=_{0,h}+_{1,h}X_{h,n}+_{2,h}X_{r,n}+_{n} |
| (61) |
In this equation, β0,h_{0,h} is the intercept, in the units of the contributions, β1,h_{1,h} is the human’s response to the human’s own level, β2,h_{2,h} is the response to the robot’s level, both without units, and εn_{n} is noise; ordinary least squares gives the estimates. To see what the coefficients estimate, write the human’s line of the team update in contributions, x=u/kx=u/k, and match its terms to Equation 61, as shown in Equations 62 to 64.

| Team update |
| Δ​Xh,n X_{h,n} |
| =ηh​p⋆/k−ηh​dh​Xh,n−ηh​ρh​Xr,n=_{h}p^/k-_{h}d_{h}X_{h,n}-_{h}_{h}X_{r,n} |
| (62) |
| substitute (8) into (6); divide by kk |
| Match coefficients |
| β1,h_{1,h} |
| =−ηh​dh,β2,h=−ηh​ρh=-_{h}d_{h},_{2,h}=-_{h}_{h} |
| (63) |
| compare (62) with (61) |
| Divide |
| −β2,h/β1,h-_{2,h}/_{1,h} |
| =−ρh/dh=-_{h}/d_{h} |
| (64) |
| the step size, ηh_{h}, cancels |
In these equations, the step size cancels, so the ratio of the two coefficients is the slope of the human’s best response, uh=(p⋆−ρh​ur)/dhu_{h}=(p^-_{h}u_{r})/d_{h}: the change in the human’s settled level per unit change in the robot’s level. Equations 65 and 66 estimate that slope for each partner, i∈{h,r}i\{h,r\}, and compare the estimated slope with the slope of a correct model, bi∗b_{i}^{*}.

| Best-response slope |
| b^i{b}_{i} |
| =−β^2,i/β^1,i=-_{2,i}/_{1,i} |
| (65) |
| equals −ρi/di-_{i}/d_{i}; ηi_{i} cancels |
| Fraction of correct |
| ωi_{i} |
| =b^i/bi∗={b}_{i}/b_{i}^{*} |
| (66) |
| bi∗b_{i}^{*}: slope with a correct model |
In these equations, ωi_{i}, the fraction of correct, has no units and equals one when partner ii’s model is correct; in the pushing task, bi∗=−1/(1+kλ)=−0.909b_{i}^{*}=-1/(1+k)=-0.909. The solo coefficient, β^1,isolo_{1,i}^{solo}, comes from the same regression in a block in which partner ii adapts while the other holds still. Equations 67 to 72 define four parts, each between zero and one, a gate, and the index.

| C C |
| =mini⁡min⁡(1,|b^i|)=_{i}(1,\ |{b}_{i}|) |
| (67) |
| L L |
| =mini⁡min⁡(1,|β^1,i|/|β^1,isolo|)=_{i}(1,\ |_{1,i}|/|_{1,i}^{solo}|) |
| (68) |
| M M |
| =1−|ωh−ωr||ωh|+|ωr|=1-{|_{h}-_{r}|}{|_{h}|+|_{r}|} |
| (69) |
| Q Q |
| =mini⁡(1−|ωi−1||ωi|+1)=_{i}(1-{|_{i}-1|}{|_{i}|+1}) |
| (70) |
| G G |
| =𝕀⁡[β^1,h<0,β^1,r<0,b^h​b^r<1]={I}[_{1,h}<0,\ _{1,r}<0,\ {b}_{h}{b}_{r}<1] |
| (71) |
| I I |
| =G​(C​L​M​Q)1/4=G(CLMQ)^{1/4} |
| (72) |
In these equations, the coupling part, CC, checks that each partner responds to the other (Thesis 1), and the adaptation part, written LL for continued learning to keep it apart from the curl, AA, checks that both partners still adapt as much as alone (Thesis 2). The ratio in Equation 68 compares ηi​di_{i}d_{i} during teaming with ηi​di_{i}d_{i} alone, so a change in steepness also moves LL. The agreement part, MM, compares the two slopes, each divided by its own correct reference slope (Thesis 3); in the base pushing model, ωi=wi_{i}=w_{i}, so, when MM is defined, M=1M=1 exactly when wh=wrw_{h}=w_{r}, but with other references M=1M=1 does not imply zero curl. The accuracy part, QQ, checks that both divided slopes equal one (Thesis 4). The indicator, 𝕀⁡[⋅]{I}[], is one when every condition inside holds and zero otherwise, so the gate, GG, tests the small-step condition of Lemma 1 under the declared model, not whether the logged team settles at its actual step sizes. The geometric mean makes any zero part a zero index, so a high score on one part cannot hide a zero on another.

### 8 Open problems and call for experiments

The Jacobian decomposition and the mixed-derivative calculation extend to twice continuously differentiable losses. Our exact global convergence and coefficient-identification results concern the fixed affine update of the two-scalar-action model; for nonlinear gradient updates, the Jacobian gives a local stability analysis near an equilibrium, not a global guarantee without further assumptions. Whether the model describes how people and agents actually adapt is an empirical question. We call on the community to test four predictions, in any task in which both partners’ actions move a shared outcome.

Q1. 
Curl predicts circling. Does curl estimated from interaction logs predict circling, or a failure to settle, at the step sizes that the partners actually use? Answering the question needs varied logs, coefficients that stay fixed over the period analyzed, and a measurement model for noisy actions (Appendices F and G).

Q2. 
Accounting for the curl. Does an agent that applies the correction of Corollary 1 let teams settle at larger step sizes without the human slowing down or disengaging? Measuring the human’s own step size and coupling separates the two explanations.

Q3. 
One-sided repair. Does repairing only one partner’s model create curl that repairing both partners’ models together does not (Section 4)? Agents that learn a model of the human (Schrum et al., 2022), with or without teaching the human (Schrum et al., 2023), motivate the two conditions; a test must also measure both partners’ initial models and how those models change.

Q4. 
Goals and interaction. Is the curl that differing goals create mediated by the modeled interaction (Thesis 3), and, with correct shared models, does it appear only in tasks whose actions interact?

Appendix H lists further open questions.

### 9 Limitations

The model is linear and quadratic, has two players, and uses simultaneous gradient steps. The claim that some settled teams capitulated is a hypothesis that the findings in Table 3 illustrate but do not establish. The teaming index is exact only for the noiseless base model (Section 7.1), and its behavioral validity is untested. The experiments in Section 8 are designed to test these claims.

### 10 Conclusion

We modeled a human–AI team as two learners and split the team’s joint update into a pull toward equilibrium and a curl, which measures misalignment between the partners rather than how accurate either partner is. In the model, settling need not imply correct or matching mental models, and the same final object position can arise with or without reciprocal adaptation. A correction that the robot alone applies can let a circling team settle without repairing either model. These distinctions motivate evaluating adaptation alongside task performance, for example with the teaming index of Section 7.1.

### Statement on the use of AI tools

Claude (Anthropic) assisted with drafting, revision, derivation checking, and figure scripts; Gemini (Google) and ChatGPT (OpenAI) reviewed drafts.
