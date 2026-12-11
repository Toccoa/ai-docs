# 原文存档｜Jamming in Multi-agent Systems: A Necessary and Sufficient Condition and Minimum Repair

> 来源：arXiv 2612.16591　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16591
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Consensus is a fundamental prerequisite for coordinated operation in networked multi-agent systems, in which agents rely on local interactions to achieve agreement. Stronger coupling between interacting agents is generally expected to accelerate consensus convergence. In directed multi-agent systems, however, strengthening selected interactions can slow consensus or even drive its convergence rate to zero—a failure mode called jamming. Indiscriminate coupling increases can therefore render coordination unattainable. The key issue is not whether coupling helps but when it becomes counterproductive. In this paper, we establish a necessary and sufficient condition for jamming: a set of strengthened interactions induces jamming if and only if its maximum actual receiver count is insufficient to match the potential receiver count associated with those interactions. Building on this condition, we develop two edge-addition control strategies and constructive algorithms for minimum repair. Numerical simulations confirm our theoretical predictions and, notably, show that strengthening a single interaction can induce jamming in an empirical network, whereas adding one new interaction eliminates it. The proposed condition and repair strategies provide rigorous tools for diagnosing and eliminating jamming, enabling reliable coordination in multi-agent systems.

#### Index Terms:

### I Introduction

Networked multi-agent systems (MASs) consist of agents that interact
locally [1, 2] to accomplish collective tasks, including regulating vehicle motion in platoons [3], coordinating robotic teams [4], tracking spacecraft attitudes during formation flight [5] and addressing other control tasks [6, 7, 8]. Individual agent performance depends on local learning mechanisms, such as the highly effective automatic mechanism for discovering optimal reward functions that substantially enhances the adaptability of embodied reinforcement learning agents across diverse tasks [9]. Coordinated performance depends on local interactions, such as the powerful framework for network predictability that significantly deepened our understanding of how local coupling shape collective behavior [10]. Even under the same local interaction rule, the rate at which agents reach collective behavior or consensus can vary markedly across networks. For standard continuous-time consensus dynamics in a directed network containing a spanning tree, the consensus convergence rate is characterized by the directed Fiedler value [11, 12], defined as the smallest real part among the nonzero eigenvalues of the network Laplacian. A larger value indicates faster convergence.

Intuitively, introducing new interactions through edge additions or strengthening existing coupling by increasing edge weights should accelerate consensus. However, in directed multi-agent systems, these changes can slow convergence instead. A series of studies has shown an intriguing result that reverse edge additions may hinder consensus convergence in directed acyclic graph networks (DAG networks), including chains and grids [11]. Subsequent work examined reverse edges across a stem [13] and revealed a necessary and sufficient condition for a reverse edge to slow convergence in a general DAG [14]. Further studies examined the effects of edge additions and weight
adjustments on convergence rates
in leader–follower networks [15, 16, 17] and explored the role of directed cycles in more general directed networks [18]. The results can guide cooperative control in MASs. For example, experiments with 17 unmanned surface vehicles showed that adding a reverse communication edge increased the heading synchronization time from 7.5 s to 18 s [19].

A more severe outcome is that increasing the weights of
certain edges can drive the consensus convergence rate toward zero, making convergence arbitrarily slow. This dynamical phenomenon is called jamming and also occurs in multiplex networks [20]. In engineering systems, this makes state differences among agents difficult to eliminate, leading to severe coordination breakdowns. For instance, in unmanned vehicle swarms, jamming can make it difficult for individual vehicles to align their headings, ultimately causing collisions or mission failures. To prevent such catastrophic outcomes, it is essential to identify which edge sets can trigger jamming and determine how to design control strategies to repair it.

In this paper, we first show that jam-inducing edge sets can exist only in networks containing directed cycles. We then establish a necessary and sufficient topological characterization of such edge sets. An edge set is jam-inducing if and only if d<rd<r,
where rr and dd denote the potential receiver count and the maximum actual receiver count associated with the enhanced edges, respectively. Further, we develop two control
strategies to eliminate jamming: including more existing edges for weight enhancement
or adding new edges to the original graph. For each strategy, we determine the minimum number of
edge additions and provide a constructive algorithm
that attains this minimum. Simulations on an empirical network with 2129 edges show that a single edge can induce jamming, while adding one new edge eliminates it.

Section II introduces the preliminaries needed for the analysis. Section III establishes the necessary and sufficient condition for jamming. Section IV develops two control
strategies to eliminate jamming. Section V presents numerical examples.

### II Preliminaries

A directed graph is represented as G=(V,E)G=(V,E), where V={1,…,n}V=\{1,,n\} is the node set with n≥2n≥ 2, and EE is the set of directed edges. Each node of GG represents an agent. A directed edge from node ii to node jj is denoted by ei​j=(i,j)e_{ij}=(i,j) and is assigned an initial weight of 11. It represents the influence of ii on jj and is also written as i→ji j. Throughout this paper, GG is assumed to contain a spanning tree.

Let F⊆EFeq E be a set of edges selected for weight enhancement. The spanning subgraph induced by FF, denoted by GF=(V,F)G_{F}=(V,F), includes all nodes in VV and the edges in FF.

Consider a multi-agent system of nn nodes with dynamics

| x˙i(t)=ui(t),i=1,…,n,{x}_{i}(t)=u_{i}(t), i=1,,n, |
where xi​(t)∈ℝx_{i}(t){R} and ui​(t)∈ℝu_{i}(t){R} denote the state and control input of node ii, respectively. The control input for each node is specified by the distributed consensus protocol [1]

| ui​(t)=∑j=1nAi​j​(xj​(t)−xi​(t)).u_{i}(t)=_{j=1}^{n}A_{ij}(x_{j}(t)-x_{i}(t)). |
These equations can be written in matrix form as

| x˙​(t)=−L​x​(t).{x}(t)=-Lx(t). |
| (1) |
Here x⁡(t)=[x1​(t),…,xn​(t)]T∈ℝnx(t)=[x_{1}(t),,x_{n}(t)]^{T}{R}^{n} is the vector of node states, and L=Din−AL=D_{in}-A is the Laplacian matrix. The adjacency matrix AA is defined such that Ai​j=1A_{ij}=1 if ej​i∈Ee_{ji} E and Ai​j=0A_{ij}=0 otherwise. The diagonal indegree matrix is Din=diag⁡(A​𝟏n)D_{in}={diag}(A1_{n}), where 𝟏n1_{n} is the vector whose entries are all 11. Since GG contains a spanning tree, LL has a simple zero eigenvalue and the real parts of its nonzero eigenvalues are all positive. Order the eigenvalues by increasing real part: 0<Re⁡(λ2)≤Re⁡(λ3)≤⋯≤Re⁡(λn)0<{Re}(_{2})≤{Re}(_{3})≤s≤{Re}(_{n}). The consensus convergence rate is characterized by the Fiedler value Re⁡λ2​(L){Re}_{2}(L) [11].

When the weight of each edge in FF is increased by ω, the resulting Laplacian matrix is

| L⁡(ω)=L0+ω​B,ω≥0,L()=L_{0}+ B,≥ 0, |
| (2) |
where L0L_{0} is the Laplacian matrix of the original graph and BB is the Laplacian matrix of the spanning subgraph GF=(V,F)G_{F}=(V,F). The consensus convergence rate after adding weights is denoted by

| γ⁡(ω)=Re⁡λ2​[L⁡(ω)].()={Re}_{2}[L()]. |
| (3) |

#### Definition 1.

An edge set FF is termed a jam-inducing edge set if limω→∞γ⁡(ω)=0_()=0.

This definition characterizes jamming in terms of the asymptotic behavior of the convergence rate as the selected edge weights increase. Specifically, jamming occurs when the convergence rate approaches zero, making convergence arbitrarily slow.

We first introduce some graph concepts used to describe
the subgraph GFG_{F}, which may be disconnected.

#### Definition 2.

(Reach  [21])
The reachable set CF​(v)C_{F}(v) of a node vv is defined as the set containing vv and all nodes reachable from vv along directed paths in GFG_{F}. A subset RR is termed a reach if it is a maximal reachable set; that is, R=CF​(v)R=C_{F}(v) for some vv, and no CF​(u)C_{F}(u) strictly contains it. Denote the distinct reaches of GFG_{F} by R1,…,RkR_{1},,R_{k}.

The number kk is the minimum number of information sources needed to reach all nodes in GFG_{F}. Different reaches may overlap, and an isolated node forms a reach by itself.

#### Definition 3.

(Tree and forest[22])
A tree is a directed graph with a root, which
can reach every other node along directed paths.
The root has no incoming edge, and every other node
has exactly one incoming edge. It is a spanning tree if it contains all nodes of the graph. A spanning forest consists of node-disjoint trees covering all nodes, with isolated nodes counted as trees. A maximum forest contains the maximum possible number of edges among all spanning forests. For GFG_{F}, denote this number of edges by rr.

Since GFG_{F} has kk reaches, a maximum forest of GFG_{F}
consists of kk node-disjoint trees [22].
Hence, the number of edges in this maximum forest is

| r=n−k.r=n-k. |
| (4) |
From the perspective of information propagation, tree roots serve as sources, and other nodes serve as receivers, each with one incoming edge. A maximum forest of GFG_{F} has kk sources and r=n−kr=n-k receivers. We therefore refer to rr as the potential receiver count associated with FF.

Fig. 1: Illustration of reaches and the quantities rr and dd. (a) The original graph GG, with selected edges in red. (b) The spanning subgraph GFG_{F}, including the isolated node 6. (c) A maximum forest of GFG_{F}, with r=3r=3. (d) A spanning tree of GG retaining the maximum number d=2d=2 of selected edges.

Consider the six node network in Fig. 1(a), where F={1→3,1→4,2→3,2→5}F=\{1 3,1 4,2 3,2 5\} consists of the red edges. The spanning subgraph GFG_{F} in Fig. 1(b) has three reaches: R1={1,3,4}R_{1}=\{1,3,4\}, R2={2,3,5}R_{2}=\{2,3,5\}, and R3={6}R_{3}=\{6\}. Figure 1(c) shows a maximum forest of GFG_{F} with edges 1→31 3, 1→41 4, and 2→52 5. Hence r=n−k=6−3=3r=n-k=6-3=3.

We now consider spanning trees of the original graph GG,
which may contain edges both in and outside FF.

#### Definition 4.

Let 𝒯⁡(G)T(G) be the set of all spanning trees of GG. The maximum number of selected edges contained in a spanning tree is defined as

| d=maxT∈𝒯⁡(G)⁡|E⁡(T)∩F|.d=_{TT(G)}|E(T) F|. |
| (5) |
We refer to dd as the maximum actual receiver count over all spanning trees of GG, counting only nodes whose incoming edges belong to FF.

In Fig. 1(a), every spanning tree of GG must be rooted at node 6 and contain 6→36 3, the only edge leaving the root. Therefore, the maximum number of selected edges contained in a spanning tree of GG is two, as shown in Fig. 1(d), giving d=2d=2.

A spanning tree of GG can retain at most
rr receivers with incoming edges in FF, so d≤rd≤ r.
We use these quantities to identify jam-inducing edge sets and determine how jamming can be eliminated through edge addition.

The following lemmas on spanning trees and eigenvalue perturbation will be used to prove Theorem 1.

#### Lemma 1 (Matrix-tree identity [23]).

Let GG be a directed graph on nn nodes with edge weights wu​vw_{uv} and a spanning tree. Let λ1=0,λ2,…,λn_{1}=0,_{2},,_{n} be the eigenvalues of its Laplacian matrix. Then

| ∑T∈𝒯⁡(G)∏eu​v∈E⁡(T)wu​v=∏j=2nλj,_{TT(G)}_{e_{uv} E(T)}w_{uv}=_{j=2}^{n}_{j}, |
| (6) |
where 𝒯⁡(G)T(G) contains all directed spanning trees of GG.

We next introduce two results on the zero eigenvalue of a graph Laplacian and its perturbation.

#### Lemma 2 ([22]).

Let GG be a directed graph with kk reaches R1,…,RkR_{1},,R_{k}. Then 00 is an eigenvalue of its Laplacian matrix with both algebraic and geometric multiplicity kk.

An eigenvalue is called semisimple if its algebraic and geometric multiplicities are equal.

#### Lemma 3 (Perturbation of multiple eigenvalues [24]).

Let λ∈ℂ{C} be a semisimple eigenvalue of a non-symmetric matrix AA with multiplicity kk. The columns of Y=(u1,u2,…,uk)∈ℂN×kY=(u_{1},u_{2},,u_{k}){C}^{N× k} and X=(v1,v2,…,vk)∈ℂN×kX=(v_{1},v_{2},,v_{k}){C}^{N× k} are the corresponding left and right eigenvectors, respectively, satisfying YT​A=λ​YTY^{T}A= Y^{T}, A​X=λ​XAX= X, and YT​X=IkY^{T}X=I_{k}. By perturbing AA with a non-symmetric matrix BB, the kk eigenvalue branches λi​(t)_{i}(t), i=1,2,…,ki=1,2,,k, of A+t​BA+tB that split from λ admit the first-order expansion

| λi(t)=λ+tηi+o(t),i=1,2,…,k,_{i}(t)=+t_{i}+o(t), i=1,2,,k, |
where ηi_{i}, i=1,2,…,ki=1,2,,k, are the eigenvalues of C=YT​B​XC=Y^{T}BX.

### III A Necessary and Sufficient Condition for Jamming

We first show that jam-inducing edge sets can exist only in networks containing directed cycles.

#### Proposition 1.

Let G=(V,E)G=(V,E) be a directed acyclic graph containing a spanning tree.
For any selected edge set F⊆EFeq E, the convergence rate
γ⁡(ω)() is nondecreasing in ω.
Consequently, no edge set of GG is jam-inducing.

#### Proof.

After a topological ordering of the nodes, L⁡(ω)L() can become lower triangular, so its eigenvalues are given by its diagonal entries. Since GG is acyclic and contains a spanning tree, exactly one diagonal entry is zero and all the others are positive. Each diagonal entry is a sum of incoming edge weights and is therefore nondecreasing in ω. Consequently, the minimum positive diagonal entry is γ⁡(ω)(), which is also nondecreasing and it follows that γ⁡(ω)≥γ⁡(0)>0()≥(0)>0.
∎

Fig. 2: (a) The ordinary edges form a chain, and the selected edge set F={6→2,6→4}F=\{6 2,6 4\} yields d=0<r=2d=0<r=2. (b) Enhancing the existing edges 1→21 2 and 3→43 4 additionally eliminates jamming. (c) Adding the ordinary edge 1→61 6 eliminates jamming. Gold marks the adjusted edges. (d) Convergence rates versus enhanced edge weights Ω=1+ω=1+. The unrepaired rate tends to zero, whereas the two repaired rates approach positive limits. Insets show (b) and (c) over 1≤Ω≤101≤≤ 10 on separate linear scales.

We now establish a necessary and sufficient condition to identify jam-inducing edge sets in general directed networks.

#### Theorem 1.

Let G=(V,E)G=(V,E) be a directed graph containing a spanning tree, and let F⊆EFeq E be a selected edge set. Then FF is jam-inducing if and only if

| d<r,d<r, |
| (7) |
where rr is the maximum number of edges in a spanning
forest of (V,F)(V,F), and dd is the maximum number of
edges from FF in a spanning tree of GG
(see Definitions 3 and 4).

#### Proof.

We first relate jamming to the presence of an additional zero eigenvalue in a reduced Laplacian matrix SS.

For ω>0>0, set ϵ=1/ω=1/. Then ω→∞ corresponds to ϵ→0+ 0^{+}, and

| L⁡(ω)=L0+ω​B=ω⁡(B+ω−1​L0)=1ϵ​(B+ϵ​L0).L()=L_{0}+ B=(B+^{-1}L_{0})={1}(B+ L_{0}). |
We therefore study B+ϵ​L0B+ L_{0} as ϵ→0+ 0^{+}, treating ϵ​L0 L_{0} as a small perturbation of BB.

Since GFG_{F} has kk reaches, Lemma 2 implies that the zero eigenvalue of BB is semisimple with multiplicity kk. To describe the effect of L0L_{0} on this eigenspace, choose matrices Φ,Ψ∈ℝn×k,{R}^{n× k} whose columns are nonnegative bases of the right and left null spaces of BB, respectively, normalized by ΨT​Φ=Ik^{T}=I_{k}. The corresponding reduced matrix is

| S=ΨT​L0​Φ.S=^{T}L_{0}. |
| (8) |
It has nonpositive off-diagonal entries and satisfies S​𝟏k=0S1_{k}=0, so it is also a Laplacian matrix. Denote the eigenvalues of SS by σ1=0,σ2,…,σk_{1}=0,_{2},,_{k}.

Denote the r=n−kr=n-k nonzero eigenvalues of BB by μ1,…,μr_{1},,_{r}. As ϵ→0+ 0^{+}, the eigenvalues of B+ϵ​L0B+ L_{0} approach those of BB. Thus rr eigenvalues converge to μ1,…,μr_{1},,_{r}, while the other kk converge to zero.

Applying Lemma 3 to B+ϵ​L0B+ L_{0}, we obtain

| limϵ→0+λi​(B+ϵ​L0)ϵ=σi,i=1,…,k._{ 0^{+} }{_{i}(B+ L_{0})}=_{i}, i=1,,k. |
The remaining rr eigenvalues satisfy

| limϵ→0+λk+j(B+ϵL0)=μj,j=1,…,r._{ 0^{+} }_{k+j}(B+ L_{0})=_{j}, j=1,,r. |
Since L⁡(ω)=ϵ−1​(B+ϵ​L0)L()=^{-1}(B+ L_{0})
with ϵ=1/ω=1/, the corresponding
eigenvalues satisfy

| λℓ​(ω)=ϵ−1​λℓ​(B+ϵ​L0)._{ℓ}()=^{-1}_{ℓ}(B+ L_{0}). |
Therefore,

| limω→∞λi​(ω)__{i}() |
| =σi,=_{i}, |
| i=1,…,k, i=1,,k, |
| (9) |
| limω→∞λk+j​(ω)ω_{_{k+j}()} |
| =μj,=_{j}, |
| j=1,…,r. j=1,,r. |
kk eigenvalues of L⁡(ω)L() converge to σi,i=1,…,k_{i},i=1,,k, where σ1=0_{1}=0, while the other rr diverge as ω→∞. The network convergence rate is determined by the
bounded eigenvalues other than λ1​(ω)=0_{1}()=0.
Hence

| limω→∞γ⁡(ω)=limω→∞Re⁡λ2​(ω)=Re⁡σ2._()=_{Re}_{2}()={Re}_{2}. |
Thus, FF is jam-inducing if and only if SS has
an additional zero eigenvalue.

We now use the spanning trees of GG to determine whether SS has an additional zero eigenvalue. Let τ⁡(ω)() denote the sum of the weights of all spanning trees of GG. Applying Lemma 1 to L⁡(ω)L() gives

| τ⁡(ω)=∏l=2nλl​(ω).()=_{l=2}^{n}_{l}(). |
| (10) |
Dividing by ωr^{r} removes the growth of the rr diverging eigenvalues. Applying (9) then gives

| limω→∞τ⁡(ω)ωr=(∏i=2kσi)​(∏j=1rμj)._{()}{^{r} }=(_{i=2}^{k}_{i})(_{j=1}^{r}_{j}). |
| (11) |
Since ∏j=1rμj≠0_{j=1}^{r}_{j} 0, FF is jam-inducing if and only if limω→∞τ⁡(ω)/ωr=0_()/^{r}=0.

We now determine when this condition holds for the selected set FF. Each spanning tree TT contains |E⁡(T)∩F||E(T) F| selected edges of weight 1+ω1+, while its ordinary edges have weight 11. Hence

| τ⁡(ω)=∑T∈𝒯⁡(G)(1+ω)|E⁡(T)∩F|.()=_{TT(G)}(1+)^{|E(T) F|}. |
| (12) |
By the definition of dd, τ⁡(ω)() is a polynomial of degree dd with a positive leading coefficient. Thus

| τ⁡(ω)=td​ωd+⋯,td>0.()=t_{d}^{d}+s, t_{d}>0. |
| (13) |
Sufficiency. Suppose that d<rd<r, then limω→∞τ⁡(ω)/ωr=0_()/^{r}=0, so FF is jam-inducing.

Necessity. Suppose that FF is jam-inducing. Then SS has an additional zero eigenvalue, so (11) gives

| limω→∞τ⁡(ω)ωr=0._{()}{^{r} }=0. |
If d=rd=r, limω→∞τ⁡(ω)/ωr=td>0_()/^{r}=t_{d}>0, yielding a contradiction. Thus we get d<rd<r.

∎

#### Remark 1.

We provide an intuitive interpretation of Theorem 1. Recall that kk is the minimum number of sources needed to reach all nodes using only edges in FF. Relative to these kk sources, the remaining r=n−kr=n-k nodes serve as potential receivers in GFG_{F}. In GG, dd is the maximum actual receiver count over all spanning trees, counting only nodes whose incoming tree edges belong to FF. When d=rd=r, the potential receiver count matches the maximum actual receiver count, and FF is not jam-inducing. When d<rd<r, the maximum actual receiver count falls short of the potential receiver count, and FF is jam-inducing.

#### Remark 2.

For a jam-inducing edge set FF, the convergence rate γ⁡(ω)() approaches zero at least as fast as 1/ω1/, in the sense that

| γ⁡(ω)=O⁡(ω−1),ω→∞.()=O(^{-1}),. |
Following the perturbation argument in the proof, a further reduction at the semisimple zero eigenvalue of SS yields this bound. This is an upper bound, and faster decay is possible.

Fig. 3: Interfering reverse edges yielding different jamming outcomes. (a) Original network containing both colored edges. (b) Node consensus errors |xi​(t)−x1​(0)||x_{i}(t)-x_{1}(0)| from the same initial states. From left to right: all edge weights equal to 1, the green edge set to Ω=100=100, and the red edge set to Ω=100=100. In the latter two cases, all other edge weights remain 1. The inset compares the maximum consensus errors maxi⁡|xi​(t)−x1​(0)|_{i}|x_{i}(t)-x_{1}(0)| in the original network and in the network with the green edge enhanced.

For example, consider the three six-node networks in Figs. 2(a)–2(c). We determine whether each selected edge set induces jamming by comparing rr and dd.

In Fig. 2(a), F={6→2,6→4}F=\{6 2,6 4\}, and the remaining edges form the chain 1→2→3→4→5→61 2 3 4 5 6. In GFG_{F}, nodes 1, 3, 5, and 6 must act as sources, while nodes 2 and 4 are potential receivers through 6→26 2 and 6→46 4. Hence k=4k=4, and the potential receiver count is r=2r=2. The graph GG has a unique spanning tree, namely the chain 1→2→3→4→5→61 2 3 4 5 6. This tree contains neither selected edge, so the maximum actual receiver count is d=0d=0. Therefore, d=0<r=2d=0<r=2, and FF is jam-inducing.

In Fig. 2(b), the selected edge set is expanded to F={6→2,6→4,1→2,3→4}F=\{6 2,6 4,1 2,3 4\}. In GFG_{F}, nodes 1, 3, 5, and 6 remain sources, while nodes 2 and 4 remain potential receivers. Thus the potential receiver count remains r=2r=2. The chain remains the unique spanning tree but now contains two selected edges, 1→21 2 and 3→43 4. The maximum actual receiver count is therefore d=2d=2. Hence d=r=2d=r=2, and FF is not jam-inducing.

In Fig. 2(c), the edge 1→61 6 is added to GG, while F={6→2,6→4}F=\{6 2,6 4\} remains unchanged from Fig. 2(a). The potential receiver count is therefore still r=2r=2. The graph now contains a spanning tree with edge set {1→6,6→2,2→3,6→4,4→5}\{1 6,6 2,2 3,6 4,4 5\}. In this tree, nodes 2 and 4 are actual receivers through FF. The actual receiver count equals the potential receiver count, giving d=r=2d=r=2, and FF is not jam-inducing.

Figure 2(d) shows the convergence rates for all three cases. As the selected edge weight Ω=1+ω=1+ increases,
with all other edge weights fixed at 11, the convergence
rate for Fig. 2(a) tends to zero, indicating the occurrence of
jamming and arbitrarily slow convergence.
In contrast, the rates for Figs. 2(b)
and 2(c) approach positive limits,
so jamming does not occur.

### IV Minimum Edge Additions for Jamming Repair

In this section, we consider two control strategies for eliminating jamming: including existing edges from E∖FE F in FF, and adding new edges to GG while keeping FF fixed.

#### IV-A Including existing edges in FF

We keep GG fixed and include a set H⊆E∖FHeq E F in FF, so these existing edges are also enhanced. Enlarging FF may change both the potential receiver count rr and the maximum actual receiver count dd. We denote the resulting counts by r⁡(F∪H)r(F H) and d⁡(F∪H)d(F H), respectively.

For each reach RiR_{i} in GFG_{F}, we define a subset Bi⊆RiB_{i}eq R_{i}. A node belongs to BiB_{i} if and only if it can reach every node in RiR_{i} within GFG_{F}. Note that each BiB_{i} may contain more than one node and its inner structure is strongly connected in GFG_{F}. Furthermore, no edge of FF enters it from outside. We denote the union of these source candidate sets by

| ℬ=⋃i=1kBi.B=_{i=1}^{k}B_{i}. |
| (14) |
For example, in Fig. 2(a),
F={6→2,6→4}F=\{6 2,6 4\}. Node 6 can reach all nodes of the reach
{6,2,4}\{6,2,4\}, while nodes 2 and 4 can reach only themselves in
GFG_{F}. Hence, the corresponding set is Bi={6}B_{i}=\{6\}. Each isolated node, 1, 3, or 5,
forms its own reach and is its only possible source. Therefore,
ℬ={1,3,5,6}B=\{1,3,5,6\}.

#### Theorem 2 (Minimum edge inclusions in FF).

For a selected edge set F⊆EFeq E, the minimum number of existing edges that must be included in FF to eliminate jamming is

| qenh=r−d.q_{enh}=r-d. |
| (15) |
This minimum is always attainable.

#### Proof.

For any H⊆E∖FHeq E F,

| r⁡(F∪H)≥r,d⁡(F∪H)≤d+|H|.r(F H)≥ r, d(F H)≤ d+|H|. |
| (16) |
Thus eliminating jamming requires |H|≥r−d|H|≥ r-d.

To minimize the number of edge inclusions in FF, we aim to
keep rr fixed while increasing dd to rr. Given the established lower bound |H|≥r−d|H|≥ r-d, we now construct a specific set HH of r−dr-d existing edges to eliminate jamming. Therefore, HH is required to satisfy two conditions:

(i) 
r⁡(F∪H)=rr(F H)=r;

(ii) 
there exists a spanning tree in GG containing rr edges of F∪HF H.

Specifically, we choose a spanning tree TT in GG containing dd edges of FF, and define HH as the set of edges in TT outside FF whose target nodes lie outside ℬB:

| H={eu​v∈E⁡(T)∖F:v∉ℬ}.H=\{e_{uv} E(T) F:v\}. |
| (17) |
Including these edges ensures each BiB_{i} remains a source component, and preserves the reachability of all nodes from these components. Consequently, the number of reaches kk remains invariant, which in turn keeps r=n−kr=n-k unchanged. Thus,

| r⁡(F∪H)=r.r(F H)=r. |
We next show that HH contains exactly r−dr-d edges.
Since the spanning tree TT consists of n−1n-1 edges and exactly dd of them belong to FF, there are n−1−dn-1-d edges in E⁡(T)∖FE(T) F.
To determine |H||H|, we must exclude those whose target nodes
lie in ℬB. Among the kk source components BiB_{i}, exactly one contains the root of TT and has no incoming edge in TT, while the remaining k−1k-1 components each have exactly one. Furthermore, since no edge of FF enters any BiB_{i} from outside, these k−1k-1 edges necessarily belong to E⁡(T)∖FE(T) F. Consequently, exactly k−1k-1 edges in E⁡(T)∖FE(T) F
have target nodes in ℬB and are excluded from HH.
Hence,

| |H|=(n−1−d)−(k−1)=r−d.|H|=(n-1-d)-(k-1)=r-d. |
| (18) |
Since H⊆E⁡(T)∖FHeq E(T) F, the spanning tree
TT contains d+|H|=rd+|H|=r edges of F∪HF H, verifying
condition (ii). Hence,

| d⁡(F∪H)=r⁡(F∪H)=r.d(F H)=r(F H)=r. |
Thus HH eliminates jamming by
Theorem 1.
Our construction attains the lower bound, so
qenh=r−dq_{enh}=r-d.
∎

Algorithm 1 constructs a minimum repair.

Algorithm 1: Minimum Repair by Additional Enhancement

For the network in Fig. 2(a), F={6→2,6→4}F=\{6 2,6 4\}, r=2r=2, d=0d=0, and ℬ={1,3,5,6}B=\{1,3,5,6\}. The maximum-score tree in Algorithm 1 is 0→1→2→3→4→5→60 1 2 3 4 5 6, with score −6-6. Removing node 00 yields TT, whose edges entering nodes outside ℬB form H={1→2,3→4}H=\{1 2,3 4\}. Thus qenh=2=r−dq_{enh}=2=r-d. Enhancing these edges yields d=r=2d=r=2, eliminating jamming, as shown in Fig. 2(b).

#### IV-B Adding new edges to GG

We keep FF fixed and add a set QQ of new edges to GG,
where Q∩E=∅Q E=. The potential receiver
count rr remains unchanged; the aim is to increase
dd to rr.
Let cc be the minimum number of trees in a spanning forest
of GG containing rr edges of FF, with isolated nodes counted
as trees.

For example, in Fig. 2(a), a forest containing
both selected edges consists of two trees. One consists of
node 1 alone; the other is rooted at node 6, with branches
6→2→36 2 3 and 6→4→56 4 5.
Since no spanning tree contains both selected edges,
this forest has the minimum number of trees, so c=2c=2.

#### Theorem 3 (Minimum number of edge additions to GG).

With FF held fixed, the minimum number of new edges that must be added to GG
to eliminate jamming is

| qadd=c−1.q_{add}=c-1. |
| (19) |
This minimum is always attainable.

#### Proof.

Choose a spanning forest of GG containing
rr edges of FF and consisting of cc trees, with
roots a1,…,aca_{1},,a_{c}.
To connect these trees, consider the edges
a1→aja_{1} a_{j} for j=2,…,cj=2,,c. We get

| Q={ea1​aj:j=2,…,c}.Q=\{e_{a_{1}a_{j} }:j=2,,c\}. |
| (20) |
Adding QQ to this forest gives a spanning tree
rooted at a1a_{1} and containing all rr selected edges.
Since FF is unchanged, rr is unchanged,
so these c−1c-1 additions eliminate jamming.

To validate minimality, consider a spanning tree
containing rr edges of FF in any repaired graph.
Deleting its new edges leaves a spanning forest of GG
containing the same rr edges of FF.
By the definition of cc, this forest has at least
cc trees.
Thus at least c−1c-1 new edges must have been deleted
from this spanning tree, so any repair requires at
least c−1c-1 new edges. Our construction attains this
bound, hence qadd=c−1q_{add}=c-1.
∎

Fig. 4: Single edge jamming and repair in a neuronal communication network. (a) The largest connected subgraph containing 269 nodes, extracted from the original dataset containing 279 nodes. (b) Local structure, with the remaining 266 nodes grouped together for visualization. The selected edge is 2→32 3, and the dashed green arrow indicates the edge 1→21 2 to be added for repair. (c) Convergence rates as the weight of 2→32 3 increases, without repair (red) and with 1→21 2 added at weight 1 (green). All other edge weights remain 1. The dotted line shows the original convergence rate with all edge weights equal to 1. (d)–(f) Consensus errors |xi​(t)−x1​(0)||x_{i}(t)-x_{1}(0)| for the same initial states: original weights, selected edge weight Ω=100=100, and the same weight with 1→21 2 added.

We illustrate the minimum repair procedure in Algorithm 2 using the network in Fig. 2(a), where F={6→2,6→4}F=\{6 2,6 4\}, with r=2r=2. One maximum-score tree in Algorithm 2 has edge set {0→1, 0→6, 6→2, 2→3, 6→4, 4→5}\{0 1,0 6,6 2,2 3,6 4,4 5\}, with total score 1616. Removing node 00 leaves two trees rooted at a1=1a_{1}=1 and a2=6a_{2}=6, so c=2c=2. Thus Q={1→6}Q=\{1 6\} and qadd=c−1=1q_{add}=c-1=1. Adding this edge joins the two trees into a spanning tree containing FF, giving d=r=2d=r=2 and eliminating jamming, as shown in Fig. 2(c).

Algorithm 2: Minimum Repair by Edge Addition

Each algorithm requires one maximum-score directed spanning tree computation on an auxiliary graph with n+1n+1 nodes and at most m+nm+n edges, where n=|V|n=|V| and m=|E|m=|E| are the numbers of nodes and edges in GG, respectively. Using the standard implementation of Edmonds’ algorithm [25], each algorithm has a time complexity of O⁡(n​m)O(nm).

### V Numerical Examples

Two numerical examples distinguish jamming from mere slowdown and demonstrate single-edge jamming and repair in an empirical network.

#### V-A Consensus slowdown versus jamming

Consider the network in Fig. 3(a), where both colored edges belong to the original graph and all edge weights are initially 1. We compare the effects of the green and red edges.

The green edge 10→410 4 is an interfering reverse edge but does not induce jamming. For F={10→4}F=\{10 4\}, node 4 is the only potential receiver, so r=1r=1. Replacing 2→42 4 in the blue spanning tree with 10→410 4 gives a spanning tree containing FF. Thus d=r=1d=r=1. Increasing its weight to Ω=100=100 slows convergence but preserves consensus, as shown in the green panel and inset in Fig. 3(b).

The red edge 8→28 2 is both an interfering reverse edge and a jam-inducing edge. For F={8→2}F=\{8 2\}, node 2 is the only potential receiver, giving r=1r=1. The graph has only the two spanning trees described above, neither of which contains 8→28 2. Hence d=0<r=1d=0<r=1. The red panel in Fig. 3(b) shows severe slowdown at Ω=100=100. As the edge weight increases, the convergence rate tends to zero.

#### V-B Jamming and repair in a neuronal communication network

We next focus on a neuronal communication network with a topology extracted from the C. elegans chemical synapse data [26]. The network in Fig. 4(a) has 269 nodes and 2129 directed edges. Node 1 is the unique root.

For F={2→3}F=\{2 3\}, node 3 is the only potential receiver, so r=1r=1. Node 2 has only one incoming edge, 3→23 2, as shown in Fig. 4(b). Every spanning tree must therefore contain this edge and exclude 2→32 3. Hence d=0<r=1d=0<r=1, showing that strengthening just one of the 2129 directed edges can induce jamming and make consensus arbitrarily slow. Adding 1→21 2 allows a spanning tree to contain FF, giving d=r=1d=r=1. Thus adding just one new edge eliminates jamming.

Figure 4(c) shows that the convergence rate tends to zero before repair and approaches a positive limit afterward. With the same initial states, Figs.  4(d)– 4(f) show that increasing the selected edge weight to Ω=100=100 severely slows convergence, while adding 1→21 2 restores fast convergence. This example shows that even a minor change in network topology can lead to a substantial difference in consensus performance.

### VI Conclusion

This paper has established a necessary and sufficient condition for jamming in directed multi-agent systems. Specifically, an edge set induces jamming if and only if d<rd<r, meaning that the maximum actual receiver count is insufficient to match the potential receiver count. Furthermore, we have quantified the minimum number of edge additions required to eliminate jamming through two distinct strategies: enhancing existing edges (requiring r−dr-d additions) and introducing new directed edges into the original graph (requiring c−1c-1 additions). Finally, we have provided constructive algorithms for designing these minimum repairs, offering practical and low cost guidelines for network regulation.

The numerical results illustrate how strengthening a local interaction can severely degrade network consensus performance. For example, in a network with 2129 edges, increasing the weight of just one edge can make consensus arbitrarily slow. In the same example, adding a single edge eliminates jamming. Together, the criterion and repair algorithms allow designers to assess the risk of weight adjustment before implementation and, when necessary, construct a minimum repair to eliminate jamming.
