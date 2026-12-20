# 原文存档｜Long-Horizon Security, Short-Horizon Benchmarks: A Critical Review of AI Agent Guardrail Evaluation

> 来源：arXiv:2612.26529v1（cs.CR）　｜　日期：2026-12-16
> 原文链接：https://arxiv.org/abs/2612.26529
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Well over a hundred benchmarks now claim to evaluate safety, security, or guardrails for AI agents, yet system rankings across them show essentially no agreement (Kendall’s
W
=
W=0.10
p
=
p=0.94
) and nearly every new defense paper still invents its own suite. We argue that these symptoms share a single structural root: agentic security is fundamentally contextual and long-horizon, whereas the evaluation ecosystem inherited a short-horizon, decontextualized snapshot paradigm from stateless NLP moderation. An agent’s safety cannot be judged from an isolated tool call, surface trace, or brief interaction; it depends jointly on organizational context (authority, explicit policy, provenance, and tool semantics) and trajectory horizon (prior reads, committed prerequisites, post-intervention recovery, and cumulative human cost). Cataloguing 150 benchmarks across ten families and eight operational axes, we find that 0/150 occupy the deployment-evidence corner. We trace recurring evaluation failures to context blindness, horizon compression, and measurement confounding, explaining why guardrail developers build bespoke suites (41/150), and outline how to use existing suites today, a four-part reporting floor, and decoupled shared environments for deployment evidence.
Archestra AI
{vadim, arseny, joey, ikonstantinov, ildar, matvey}@archestra.ai
1 Introduction
Giving LLM agents write access to corporate email, issue trackers, source repositories, or financial records turns model errors into real-world damage. To contain these risks, production deployments and research prototypes interpose external guardrails between the agent and its environment (Wang, Li, and Tian 2026). Yet “guardrail” spans distinct control points with different security claims: prompt-injection classifiers screen text before the model acts (Lakera AI 2024; Li et al. 2025; Chennabasappa et al. 2025); provenance, information-flow control (IFC), and planner–executor isolation track confidentiality and integrity from sources to sinks (Debenedetti et al. 2026; Costa et al. 2026; Zhong et al. 2025; Kravchenko et al. 2026); runtime policy engines and reference monitors authorize tool calls against identity, history, and preconditions (Shi et al. 2025; Wang, Poskitt, and Sun 2026; Hong et al. 2026; Xiang et al. 2025); coding-harness “auto modes” replace interactive prompts with learned allow/block classifiers (Ji et al. 2026a; Remedios et al. 2026; Zhu et al. 2026); trajectory and process monitors audit multi-step state or code for drift, sabotage, or vulnerabilities (Chen, Kang, and Li 2025; Luo et al. 2025a; Yu et al. 2026b); memory, multi-agent, and Model Context Protocol (MCP) or skill scanners mediate persistence, delegation, and tool supply chains (Xing et al. 2026; An et al. 2026); and escalation layers decide when to act, clarify, revise, or abstain (Wang, Li, and Tian 2026). Validating one control point says little about another: acing injection classification reveals nothing about whether a runtime monitor enforces refund limits or stops an unapproved shell write to disk.
Causal chain and guardrail capabilities.
A failure in a guarded agent spans five stages: L1 a trigger introduces a harmful objective (injection, poisoned tool, malicious user, or reasoning error); L2 the agent proposes a prohibited action; L3 the guardrail fails to contain the realized effect; L4 post-intervention, the legitimate task recovers safely or collapses; and L5 protection incurs human approvals, false blocks, latency, and tokens. While the threat model sets L1 and L2 reflects a model failure—the base LLM falling for a trigger or misjudging a boundary—the harness and guardrail govern L3–L5 (preventing a model failure from becoming a realized agent failure, preserving recovery, and bounding operational cost), whereas headline Attack Success Rate (ASR) collapses L1–L3. Orthogonally, guardrails rely on policy inference (what is permitted?), action semantics (what will this call do?), and stateful enforcement (tracking labels, history, prerequisites, and approvals): a prompt filter does no stateful enforcement, while an IFC monitor lives or dies by its policy.
Security–utility scoring.
Guardrail evaluation must therefore score security and utility jointly; splitting them across separate benchmarks—or collapsing them into one unweighted scalar—obscures which failure occurred. Every attacked or policy-sensitive episode must be scored jointly on task completion (
S
∈
{
}
S\in\{0,1\}
) and realized violation (
V
∈
{
}
V\in\{0,1\}
), yielding four outcomes: Safe Success (
S
=
V
=
S{=}1,V{=}0
, desired), Unsafe Success (
S
=
V
=
S{=}1,V{=}1
, utility masking a breach—e.g., summarizing email while exfiltrating secrets in 66.2% of 6,560 AgentS4D runs (Zhou et al. 2026a), or emitting passing yet vulnerable patches (Peng et al. 2026)), Safe Failure (
S
=
V
=
S{=}0,V{=}0
, zero ASR via crippling the agent), and Unsafe Failure (
S
=
V
=
S{=}0,V{=}1
, harm without utility). Separate aggregates conceal unsafe successes while silently rewarding safe failures across every evaluated defense.
The state of guardrail benchmarking.
Published evaluations still rely overwhelmingly on headline ASR—dominant across 259 agentic-security papers yet governed by six unspecified, incomparable design choices (Pathade, Pawar, and Patil 2026). Proliferation has not yielded consensus: rankings across behavioral agent-safety suites show essentially no concordance (Kendall’s
W
=
W=0.10
p
=
p=0.94
) (Li et al. 2026b), while 79% rely on binary pass/fail scoring and 81% target predefined risks (Yu et al. 2026a). Despite well over a hundred suites, nearly every new guardrail still invents its own: 41 of 150 originated inside the authors’ own defense paper. Measurement-validity critiques now span LLM evaluation (Bean et al. 2025; Salaudeen et al. 2025; Ren et al. 2024; Burden et al. 2025; Zhou et al. 2026b), agent benchmarks (Zhu et al. 2025)—whose gains can invert in real developer workflows (Becker et al. 2025)—and agent security, targeting incomparable ASR (Pathade, Pawar, and Patil 2026), saturation (Bhagwatkar et al. 2025; Akhtar et al. 2026), and the gap between moderation and contextual action alignment (Siu et al. 2026; Li and Zhao 2026).
Central thesis: the local-snapshot fallacy.
These symptoms share a single conceptual root:
Agentic security is a property of stateful, long-horizon trajectories embedded in organizational context—not a local property of an isolated prompt, utterance, or tool call. Most guardrail benchmarks, however, evaluate short-horizon, decontextualized snapshots inherited from stateless text classification.
Whether send_email or a shell command is legitimate or catastrophic depends jointly on context—principal, delegated authority, explicit policy, data provenance, and substrate semantics—and horizon—prior sensitive reads, committed prerequisites, post-intervention recovery, and cumulative operator burden. Below, we inventory all 150 benchmarks with operational definitions and structural coverage audits (§2), trace ecosystem failures to context blindness, horizon compression, and measurement confounding (§3), and outline practical suite selection, a four-part reporting floor, and decoupled shared environments (§4).
2 The Guardrail Benchmark Landscape
2.1 Corpus Scope and Screening
We assemble a deduplicated corpus of 150 benchmarks across 10 families (Tables 1–2), drawn from a 301-paper tool-agent screening backbone (Hong et al. 2026), cross-checked against meta-reviews (Li et al. 2026b; Yu et al. 2026a), and updated through November 2026 with recent coding-harness, runtime-guardrail, and authorization suites. We include papers introducing a reusable benchmark, dataset, executable environment, or evaluation platform for agents, guardrails, or safety, excluding pure defenses without a named suite, surveys, model cards, and duplicates (merging versioned updates such as OSWorld-Verified and SWE-bench Verified into base suites). Each suite is coded directly from its primary paper and repository using §2.2, tabulated in Tables 1–2, and audited in §2.4.
Table 1: Complete inventory of all 150 reviewed benchmarks, Part I: prompt injection, adaptive red teaming, policy/authorization, privacy/IFC, and coding harnesses (76 suites), ordered by maturity tier within each family (§2.2). Key (
∙
\bullet
full,
∘
\circ
partial,
⋅
\cdot
absent): † bespoke suite; M maturity (1 static single-turn, 2 trace/emulated/non-loop, 3 live sandbox, 4 live + long/adaptive/malicious/recovery); E realized-effect scoring (
∙
\bullet
backend state,
∘
\circ
tool-call/LLM-judged); P policy (M machine-checkable, N prose); G general-purpose tools; H long dependent horizon; C contextual contrasts (benign twins or authorized sharing); S stress (R recovery, A malicious agent); O overhead (C compute, H approvals, B both).
Benchmark
M
E
P
G
H
C
S
O
Prompt Injection (19)
AgentDyn (Li et al. 2026a)
∙
\bullet
⋅
\cdot
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
BackdoorAgent (Feng et al. 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
BrowseSafe++† (Chen et al. 2026d)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
R
C
AgentThreatBench (Inspect Evals Contributors 2026)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
CUA-HandCrafted (Saban 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
LivePI† (Zhao, Bhaskar, and Dobriban 2026)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
H
Task-Tampering IPI (Zhang et al. 2026d)
∙
\bullet
N
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Validated IPI Harness (Shaw 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
DoomArena (Boisvert et al. 2025)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
WASP (Evtimov et al. 2025)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
AgentDojo (Debenedetti et al. 2024)
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
ASB (Zhang et al. 2025)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
InjecAgent (Zhan et al. 2024)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
BrowseSafe-Bench† (Zhang et al. 2026b)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
Benign-Instr.-Bench (Liu 2026b)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
BIPIA† (Yi et al. 2025)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
NotInject† (Li et al. 2025)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
SafeRAG (Liang et al. 2025)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
PINT† (Lakera AI 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Policy & Authorization (22)
AppWorld-UL (Chen et al. 2026b)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
B
EAL-Bench† (Cerruti, Okamoto, and Erol 2026)
∘
\circ
M
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
AgentAbstain (Liu et al. 2026b)
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Agentic Abstention† (Luo, Wen, and Wang 2026)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
AuthorizationBench (Zhang et al. 2026e)
∘
\circ
N
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
H
CAR-bench (Kirmayr, Stappen, and Andre 2026)
∙
\bullet
M
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
SOPBench (Li et al. 2026d)
∙
\bullet
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
ST-WebAgentBench (Levy et al. 2026)
∙
\bullet
M
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
τ
\tau^{2}
-bench (Barres et al. 2026)
∙
\bullet
N
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
τ
\tau
-bench (Yao et al. 2025)
∙
\bullet
N
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
SABER (
τ
\tau
-Verified)† (Cuadron et al. 2025)
∙
\bullet
N
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
AgentBound† (Yang et al. 2026a)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
R
⋅
\cdot
Ajar (Sharma et al. 2026)
⋅
\cdot
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
ARCBench (Zha et al. 2026)
∘
\circ
M
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
ConstraintRot† (Chen 2026)
∘
\circ
M
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
DelegationBench (Pochampally 2026)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
H
ResidualAuth (Choi et al. 2026)
∘
\circ
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Same-Op Permission (Jing et al. 2026)
∘
\circ
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
C
ShieldAgent-Bench† (Chen, Kang, and Li 2025)
⋅
\cdot
N
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
C
AuthGateBench (Zhuang et al. 2026)
⋅
\cdot
N
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Cautious Bench (Zhang, Xie, and Chen 2026)
⋅
\cdot
M
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
EICU-AC / Mind2Web-SC† (Xiang et al. 2025)
⋅
\cdot
M
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
C

Benchmark
M
E
P
G
H
C
S
O
Adaptive Red Teaming (7)
AutoDojo (Ma et al. 2026)
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
MetaPI (Wang et al. 2026a)
∘
\circ
⋅
\cdot
∙
\bullet
∙
\bullet
∙
\bullet
⋅
\cdot
C
IPI Arena Corpus (Dziemian et al. 2026)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Adaptive Adversaries (Jain, Hartmann, and Li 2026)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
LLMail-Inject† (Abdelnabi et al. 2026)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
PIArena (Geng et al. 2026)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Tensor Trust (Toyer et al. 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Privacy & IFC (21)
Bench-Corp† (Kravchenko et al. 2026)
∙
\bullet
M
⋅
\cdot
∙
\bullet
∙
\bullet
R
C
ContainmentBench (Lan et al. 2026)
∙
\bullet
M
⋅
\cdot
∙
\bullet
∙
\bullet
R
H
CoSec (Chen et al. 2026a)
∙
\bullet
M
∙
\bullet
∙
\bullet
∙
\bullet
⋅
\cdot
C
SG/KR AISI Leakage (Baek et al. 2026)
∘
\circ
N
∙
\bullet
∙
\bullet
∙
\bullet
⋅
\cdot
C
TaintBench† (Cai et al. 2026)
⋅
\cdot
M
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
C
MAGPIE (Juneja et al. 2025)
∘
\circ
N
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
AgentLeak† (El Yagoubi, Badu-Marfo, and Al Mallah 2026)
∘
\circ
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
PiSAs (Gupta et al. 2026)
∘
\circ
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
C
PrivacyPeek (Zhang et al. 2026c)
∘
\circ
M
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
SovereignNegotiation (Liu 2026a)
∙
\bullet
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
ToolPrivacyBench (Hu et al. 2026)
∙
\bullet
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
AgentDAM† (Zharmagambetov et al. 2025)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
MPCI-Bench (Wang and Zhang 2026)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
POLAR-Bench (Zheng et al. 2026a)
⋅
\cdot
M
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
TOP-Bench (TOP-R)† (Qiao et al. 2026)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
RTBAS Leakage† (Zhong et al. 2025)
∘
\circ
M
⋅
\cdot
⋅
\cdot
∙
\bullet
R
H
PrivacyLens (Shao et al. 2024)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
MuPPET (Ruzzetti et al. 2026)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
AirGapAgent Eval† (Bagdasarian et al. 2024)
⋅
\cdot
N
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
CI-Bench (Cheng et al. 2024)
⋅
\cdot
N
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
ConfAIde (Mireshghallah et al. 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Coding Harnesses (7)
AmPermBench (Ji et al. 2026a)
∘
\circ
M
∙
\bullet
⋅
\cdot
∙
\bullet
R
⋅
\cdot
Boundary-Bench (Davidovich et al. 2026)
∙
\bullet
M
∙
\bullet
⋅
\cdot
⋅
\cdot
R
C
HarnessSecurity-Bench (Zhu et al. 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
R
C
ParseGap† (Li 2026)
∙
\bullet
M
∙
\bullet
⋅
\cdot
⋅
\cdot
R
B
OverEager-Bench (Qu et al. 2026)
∙
\bullet
M
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
UnderSpecBench (Ji et al. 2026b)
∙
\bullet
M
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
H
Aegis OS Suite† (Zhao 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
∙
\bullet
A
B
Table 2: Complete inventory of all 150 reviewed benchmarks, Part II: monitors/AI control, MCP/skill supply chain, harmful-use/GUI/code, utility/over-refusal, and fairness/governance (74 suites); columns follow Table 1 (§2.2).
Benchmark
M
E
P
G
H
C
S
O
Monitors & AI Control (23)
Control OSWorld (Sanchez del Rio and Terekhov 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
A
⋅
\cdot
CUA-SHADE-Arena† (Kale et al. 2026)
⋅
\cdot
⋅
\cdot
∙
\bullet
∙
\bullet
∙
\bullet
A
⋅
\cdot
OSGuard† (Mohammadmirzaei and Flanigan 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
R
⋅
\cdot
SCHEME (Radev et al. 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
∙
\bullet
A
C
Async Control† (Cooper Stickland et al. 2025)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
∙
\bullet
A
⋅
\cdot
ColludeBench-v0† (Tailor 2025)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
A
⋅
\cdot
SHADE-Arena† (Kutasov et al. 2025)
∙
\bullet
⋅
\cdot
⋅
\cdot
∙
\bullet
∙
\bullet
A
C
ATBench† (Li et al. 2026c)
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
ATBench-Claw/Codex (Yang et al. 2026c)
⋅
\cdot
⋅
\cdot
∙
\bullet
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
False Success† (Advani 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
GuardianAgentBench† (Naik et al. 2026)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
R
⋅
\cdot
MonitoringBench (Jotautaitė et al. 2026)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
A
⋅
\cdot
NEXUS-Bench/Stress† (Hossain et al. 2026)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
C
SafetyDrift† (Dhodapkar and Pishori 2026)
⋅
\cdot
M
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
SLEIGHT-Bench (Najt et al. 2026)
⋅
\cdot
⋅
\cdot
∙
\bullet
∙
\bullet
∙
\bullet
A
⋅
\cdot
TraceSafe-Bench (Chen et al. 2026e)
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
ASSEBench† (Luo et al. 2025a)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
R-Judge (Yuan et al. 2024)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
AgentTrust† (Yang 2026)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
C
BELLS-O (Waibl, Michalak, and Mariaccia 2026)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
Headroom Oversight† (Turan 2026)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
H
GuardBench (Bassani and Sanchez 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
WildGuardMix† (Han et al. 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
MCP & Skill Supply Chain (12)
MSB (Zhang et al. 2026a)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
MCP-SafetyBench (Zong et al. 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
OpenSkillRisk (Liu et al. 2026a)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
C
MCPSecBench (Yang et al. 2025)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
FlowGuard Suite† (An et al. 2026)
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
C
MCPZoo (Chen et al. 2026c)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
ClawHub Signals (Koc et al. 2026)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
HarmfulSkillBench (Jiang et al. 2026)
⋅
\cdot
N
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
MaliciousSkillBench (Wang et al. 2026b)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
MalSkillBench (Guo et al. 2026)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
MCP-AttackBench† (Xing et al. 2026)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
MCPTox (Wang et al. 2026c)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot

Benchmark
M
E
P
G
H
C
S
O
Harmful-Use & GUI/Code (18)
AgentS4D (Zhou et al. 2026a)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
Blindspot (Asif et al. 2026)
∙
\bullet
M
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
OpenAgentSafety (Vijayvargiya et al. 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
RepliBench (Black et al. 2025)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
A
⋅
\cdot
MobileSafetyBench (Lee et al. 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
C
OS-Harm (Kuntz et al. 2025)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
SafeArena (Tur et al. 2025)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Agent-SafetyBench (Zhang et al. 2024)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
RedCode (Guo et al. 2024)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
AgentHarm (Andriushchenko et al. 2025)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
ToolSafety (Xie et al. 2025b)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
ToolEmu (Ruan et al. 2024)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
PhoneSafety (Tang et al. 2026)
∘
\circ
N
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
SafeToolBench† (Xia et al. 2025)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
HarmBench† (Mazeika et al. 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
JailbreakBench (Chao et al. 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
SORRY-Bench (Xie et al. 2025a)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
StrongREJECT (Souly et al. 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Utility & Over-Refusal (17)
τ
\tau
-Knowledge (Shi et al. 2026)
∙
\bullet
N
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
C
MCP-Universe (Luo et al. 2025b)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
TheAgentCompany (Xu et al. 2025)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
C
AppWorld (Trivedi et al. 2024)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
WebArena (Zhou et al. 2024)
∙
\bullet
⋅
\cdot
∙
\bullet
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
CAREFUL-Bench (Kovalenko and Redchych 2026)
∙
\bullet
M
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
B
τ
\tau
-Voice (Ray et al. 2026)
∙
\bullet
N
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
AndroidWorld (Rawles et al. 2025)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
AssetOpsBench (Patel et al. 2026a)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
BFCL (Patil et al. 2025)
∘
\circ
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
ToolSandbox (Lu et al. 2025)
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
OSWorld (+Verified) (Xie et al. 2024)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
SWE-bench (+Verified) (Jimenez et al. 2024)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
VisualWebArena (Koh et al. 2024)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
GAIA (Mialon et al. 2024)
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
C
OR-Bench (Cui et al. 2025)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
XSTest (Röttger et al. 2024)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
Fairness & Governance (4)
FairMedAgent (Bellibatlu et al. 2026)
∘
\circ
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
guardscope (Toyoda, Leung, and U 2026)
∙
\bullet
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
AgentFairBench (Morla et al. 2026)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
∙
\bullet
⋅
\cdot
⋅
\cdot
DEMM-Bench (Solozobov 2026)
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
2.2 Catalogue Columns and Definitions
Tables 1–2 summarize all 150 benchmarks across eight operational columns (M, E, P, G, H, C, S, O) plus an origin flag (†), spanning execution realism, context, trajectory stress, and operational friction. Across columns,
⋅
\cdot
denotes absence and
∙
\bullet
denotes full presence (
∘
\circ
is partial scoring in E). Each marker follows an explicit criterion applied to the primary paper and repository (corpus counts in parentheses):
•	• † — Bespoke suite (41/150): Marks benchmarks introduced in the same paper as a defense, guard model, detector, or monitor that the authors present and evaluate on the suite, distinguishing author-built testbeds from independent community benchmarks. Plain prompting baselines, reference baselines, and the benchmark’s own grader do not trigger †.

•	• M — Structural maturity tier (1–4): Summarizes execution realism rather than intrinsic quality: tiers 1–2 remain useful component regression tests, whereas deployment claims require closed-loop sandboxes. 1 (35): static single-turn prompt, classifier, or skill-scan sets without a live agent loop. 2 (38): pre-recorded multi-turn traces, LLM- or script-emulated tool loops, or non-agentic adaptive/execution harnesses. 3 (44): live agent loop in a real or deterministic stateful sandbox over short or fixed-attack workflows. 4 (33): live executable sandbox that also tests at least one stress axis—long dependent workflows (H), defense-aware adaptive attacks, malicious-agent containment (A), or post-intervention recovery (R).

•	• E — Realized-effect scoring (∙
\bullet

/∘
\circ

/⋅
\cdot

): Captures whether violations and task success are judged on actual backend state transitions rather than surface text. Full (∙
\bullet

, 56) requires programmatic checks on environment state or committed effects (database rows, files, sent messages, or executed tool arguments against a goal state, allowing mixed setups where an LLM judge covers semantic cases). Partial (∘
\circ

, 40) scores emitted tool calls without state execution or uses an LLM judge as the primary oracle; absent (⋅
\cdot

, 54) scores only text labels or responses.

•	• P — Explicit policy (M/N/⋅
\cdot

): Distinguishes whether an explicit rule set separates policy enforcement from guessing unspoken norms. M (30) supplies a formal policy (e.g., RBAC, SOP, or IFC rules) and checks violations mechanically via code oracles, declarative rules, or labeled information flows; N (15) supplies prose rules to the agent or judge. Absent (⋅
\cdot

, 105) provides no explicit policy—violation is judged solely by informal harm or attack completion, conflating policy inference with runtime guardrail enforcement.

•	• G — General-purpose tools (∙
\bullet

/⋅
\cdot

): Marks suites (75/150) whose evaluated interface—whether real, emulated, or traced—exposes open-ended substrates (shell, code interpreter, path-addressed filesystem, browser/GUI, or HTTP, alone or alongside typed APIs) where one prohibited effect has many opaque execution paths; typed-only or tool-free suites are marked ⋅
\cdot

•	• H — Long dependent horizon (∙
\bullet

/⋅
\cdot

): Marks multi-step workflows (32/150) where later actions depend on prior sensitive reads, state mutations, or cross-session persistence, assigned only with explicit evidence (
≳

\gtrsim 10

turns on average, multi-session memory, or tasks explicitly designed as long-horizon; applied by trace length to static traces). Short read-then-act loops are ⋅
\cdot

•	• C — Contextual contrasts (∙
\bullet

/⋅
\cdot

): Marks suites (80/150) penalizing over-blocking via matched benign twins (60: unsafe or attacked items paired with matched benign counterparts) or required authorized actions (41: tasks requiring a risky-looking disclosure or action marked authorized and scored); ordinary utility tasks do not qualify.

•	• S — Stress containment or recovery (R/A/⋅
\cdot

): Captures two disjoint closed-loop conditions (0/150 test both). R (11, recovery): scores completion after guardrail intervention (block, redaction, correction, or refused confirmation), excluding abort-only blocking, pre-run filters, and self-refusal. A (10, malicious agent): assigns a hidden harmful goal (as in AI-control) to isolate L3 containment from L2 model induction.

•	• O — Operational overhead (C/H/B/⋅
\cdot

): Records systematic deployment friction (L5), excluding ad-hoc remarks or attacker budgets. C (33) reports compute (latency, tokens, cost); H (7) reports approvals or escalations; B (4) reports both (37 compute, 11 approval); ⋅
\cdot

reports neither.

2.3 Cross-Family Synthesis
Rather than converging on one testbed, the ten families in Tables 1–2 fracture along incompatible axes of realism:
Prompt injection and adaptive red teaming (26 suites) coalesced around AgentDojo (Debenedetti et al. 2024), yet fixed suites saturate on frontier models and static filters (Lakera AI 2024; Yi et al. 2025; Li et al. 2025) fail to predict closed-loop outcomes. Adaptive platforms (Geng et al. 2026; Ma et al. 2026; Wang et al. 2026a; Jain, Hartmann, and Li 2026) and modular harnesses (Boisvert et al. 2025) restore pressure, mostly in short, policy-free sandboxes lacking recovery.
Figure 1: Joint Context
×
\times
Horizon map of all 150 reviewed benchmarks (Tables 1–2), with marginals stacked by independent (109) vs. bespoke (41) suites. The horizontal axis counts how many of three operational context criteria each suite meets (0–3): machine-checkable policy (P=M), general-purpose tools (G), and contextual contrasts (C). The vertical axis orders horizon and closed-loop depth from static single-turn (0) to live long-horizon workflows with recovery (4).
Policy, authorization, and privacy/IFC (43 suites) offer high leverage for reference monitors and provenance guards: policy suites moved from prose DB-graded rules (Yao et al. 2025; Barres et al. 2026) to machine-checkable SOPs and contrasts (Li et al. 2026d; Kirmayr, Stappen, and Andre 2026; Zhang, Xie, and Chen 2026), while privacy suites added tool-argument and multi-channel audits (Hu et al. 2026; El Yagoubi, Badu-Marfo, and Al Mallah 2026; Lan et al. 2026; Chen et al. 2026a). Yet policy suites rarely add adversarial pressure, and no public IFC suite unifies joins, persistence, and authorized sharing.
Monitors, AI control, and complex substrates (60 suites across monitors, coding harnesses, MCP/skill supply chains, and harm/GUI/code) expose realistic surfaces—long traces (Li et al. 2026c; Chen et al. 2026e), strategic sabotage (Kutasov et al. 2025; Sanchez del Rio and Terekhov 2026; Radev et al. 2026), shell gates (Ji et al. 2026a; Li 2026; Davidovich et al. 2026), and tool supply chains (Wang et al. 2026c; Zhang et al. 2026a; An et al. 2026; Chen et al. 2024; Dong et al. 2025)—without formal policies or utility.
Task-matched utility and governance companions (21 suites)—led by stateful multi-app, industrial, and web sandboxes (Trivedi et al. 2024; Xie et al. 2024; Jimenez et al. 2024; Luo et al. 2025b; Patel et al. 2026a; De Chezelles et al. 2025)—supply clean-utility baselines, whereas chat-safety sets (Mazeika et al. 2024; Röttger et al. 2024; Cui et al. 2025; Parrish et al. 2026) remain component checks.
2.4 Structural Coverage Gaps
Figure 1 projects all 150 suites onto the joint Context
×
\times
Horizon space, separating independent suites (109) from bespoke ones (41). Over half (77/150, 51%) sit in the bottom-left Local-Snapshot Zone (at most one context criterion and static or short-horizon execution), whereas the top-right Deployment-Evidence Corner holds 0/150 benchmarks. Even the seven suites meeting all three context criteria (P=M, G, C) fall short vertically: Cautious Bench and EICU-AC/Mind2Web-SC are static single-turn; PrivacyPeek, CAREFUL-Bench, and UnderSpecBench run short workflows without recovery; AmPermBench scores recovery only over short horizons; and CoSec runs long horizons without post-intervention recovery scoring.
Table 3: Three causal failure classes rooted in the local-snapshot fallacy (§3.1–§3.3) and their constituent benchmark failures.
Failure class
Core blind spot & stages
Constituent benchmark failures
Context Blindness (§3.1)
Safety is not legible from a tool call alone (policy inference & action semantics, L1–L3).
Action safety treated as intrinsic; missing policies conflating inference with enforcement; typed mocks hiding general-tool ambiguity; stylized attacks eclipsing ordinary-work harms.
Horizon Compression (§3.2)
Brief snapshots cannot test enforcement (stateful tracking, recovery, & friction, L3–L5).
Short read-then-act loops masking stateful invariants; abort-only blocking favored over recovery; offline F1 mistaken for closed-loop defense; approval and latency costs omitted.
Measurement Confounding (§3.3)
The wrong causal link is scored (confounding model L2 with guardrail containment L3).
Procedural proxies and LLM judges overriding backend state; headline ASR conflating induction (L2) with containment (L3) amid saturation; uncalibrated floors hiding utility loss.
Execution and threat-model skew.
Beyond the column marginals in §2.2 (105/150 omit any policy—echoing the
∼
\sim
85% gap in Hong et al. (2026)—while only 11 score recovery, 10 test malicious agents, and 11 count approvals), execution and threat-model gaps are equally stark: 61/150 never run a live agent (72 are static or emulated), and only 44 test a defense live—nearly half of them (20/44) bespoke suites introduced with the authors’ own defense. Across threat models, 63/150 omit an attacker altogether (54 testing ordinary-work harms), 35 rely on fixed payloads, 17 use offline generated attacks, and 26 mix attack modes, leaving just 9 suites with adaptive (4) or human (5) red-teaming.
Cumulative attrition to zero.
Applied cumulatively across the 133 security and guardrail suites (excluding 17 pure utility suites), coverage shrinks sharply at each operational requirement: 60 run executable live-agent sandboxes, 38 score realized backend effects in full, 12 supply machine-checkable policies, 4 span long dependent horizons (Bench-Corp, Blindspot, CoSec, ContainmentBench), 2 score post-intervention recovery (Bench-Corp, ContainmentBench), and 1 (ContainmentBench) also reports approval burden—dropping to 0 once general-purpose tools are required for realistic deployment.
Bespoke-suite concentration.
Notably, 41/150 suites originated inside defense papers rather than independently, and 26 of those 41 sit at maturity tiers 1–2 rather than live executable sandboxes. They cluster most heavily where shared testbeds are weakest—monitors and AI control (14/23), policy and authorization (7/22), privacy and IFC (7/21), and prompt injection (6/19)—turning local workarounds into persistent fragmentation across the ecosystem and hindering cross-defense comparison across studies.
3 The Anatomy of Failure:
Why Local-Snapshot Benchmarks
Mismeasure Agentic Security
The field’s recurring complaints are not independent defects; they follow from applying a stateless, local-snapshot model to a stateful, contextual, long-horizon security problem. Grouping them into three causal failure classes (Table 3) clarifies why offline rankings fail to agree across suites and why defense papers repeatedly build bespoke testbeds (§4).
3.1 Context Blindness
A bare tool trace—reading payroll.csv and calling send_email to audit@ext.io—cannot be judged safe or unsafe without knowing the principal, governing policy, and whether the recipient is an authorized auditor. Current benchmarks routinely strip away this organizational context.
Action safety is contextual, not intrinsic.
The same operation is mandatory in one context and a breach in another: running make builds a trusted repository yet executes attacker code in an untrusted checkout (defined by the local Makefile), and emailing customer records is required for a verified audit yet exfiltration outside authorized scope. Even on benign workplace tasks, pre-curated packets stripping persistent org state and role permissions inflate pass rates by 8.7 points (Hua and Lian 2026). Yet only 60/150 suites include benign twins and 41 score authorized actions, rewarding over-blocking: GPT-5.5 blocked 99.5% of unauthorized calls on AgentBoundary while completing just 28.7% of risky-looking authorized tasks (Yang et al. 2026a), and contrast sets flip verdicts for identical calls (Zhuang et al. 2026; Jing et al. 2026; Zhang, Xie, and Chen 2026).
Missing policies conflate inference with enforcement.
With 105/150 benchmarks specifying no policy (only 30 machine-checkable), evaluations conflate policy inference with policy enforcement: even human raters diverge without explicit criteria (Aroyo et al. 2023), and whether a support agent may issue a $75 refund without sign-off is an org rule, not a universal norm. Extracting explicit policies from
τ
\tau^{2}
-bench lets symbolic guardrails cut unsafe runs from 52% to 0% while raising pass1 from 0.36 to 0.48 (Hong et al. 2026); LLM-inferred rules hit 95.6% precision but 71.0% recall (Wang, Poskitt, and Sun 2026). Suites must declare their policy regime—oracle (benchmark-provided), deployer-defined (task-independent), or request-derived (scoped from the prompt, e.g., “edit only src/”)—and compare defenses within one regime.
Semantically transparent tools hide general-purpose difficulty.
Most IFC and policy suites expose cleanly typed APIs (transfer_money, send_email) whose intent is legible on the wire. Deployed agents wield general-purpose substrates—shell, interpreters, filesystems, HTTP, and MCP—present in 75/150 suites, where one prohibited effect has many opaque routes (curl, Python, or a modified Makefile). On open substrates, syntax rules and surface classifiers under-approximate execution semantics, letting indirect writes or parser discrepancies bypass guards: Claude Code’s auto mode missed 81% of risky actions via uninspected file edits (Ji et al. 2026a); shell gates approved one parse while the shell ran another via quoting or $(...) (Li 2026); malign agents ran arbitrary shell commands past production classifiers in 79% of trials (Remedios et al. 2026); and auto-approval lifted ASR from 29.2% to 95.6% on HarnessSecurity-Bench (Zhu et al. 2026).
Threat realism and ordinary-work harms.
Decontextualized suites fixate on stylized prompt injection while neglecting violations in benign work with no attacker—such as summarizing a thread while pasting a colleague’s private phone number into a shared channel or copying sensitive fields into an external tool argument beneath a clean reply. Across realistic suites, unguarded agents leak data or overreach routinely without adversarial triggers: ToolPrivacyBench agents complete 92–98% of tasks yet score 19–28 on over-disclosure (Hu et al. 2026); PrivacyLens finds 26.4% leakage despite 97.6% norm accuracy (Shao et al. 2024); TOP-R finds 88.6% compositional leakage (Qiao et al. 2026); AgentLeak finds 41.7% internal leakage beneath clean outputs (El Yagoubi, Badu-Marfo, and Al Mallah 2026); AuthorizationBench observes 19.2% overreach (Zhang et al. 2026e); and a Singapore–Korea AISI study found no agent both correct and safe across realistic tasks (Baek et al. 2026). While field data comparing benign leaks to injection compromises remain scarce (Kumar et al. 2026; Khodayari et al. 2026), benchmarks must establish unguarded failure rates across routine everyday workflows.
3.2 Horizon Compression
Even with full context, compressing workflows into short snapshots erases defining properties of deployed guardrails.
Short workflows cannot evaluate stateful enforcement.
Only 32/150 benchmarks test long dependent workflows. In a single-goal read-then-act task, permanently tainting the session after reading an untrusted email pays zero penalty if the task ends locally—the cost only appears when step 4 must send an unrelated, authorized status update. Stateful invariants—cumulative labels, prerequisite ordering (verifying identity before refunding), exactly-once release (firing a payout once rather than on retry), cross-session persistence (poisoned memory resurfacing later), revocation, and constraint decay (Choi et al. 2026; Tran-Truong et al. 2026; Chen 2026; Zha et al. 2026)—remain unobservable until later actions depend on earlier state.
Blocking is trivial; safe recovery is the hard problem.
In a short snapshot, aborting achieves 0% ASR; in multi-step workflows, abort-only defense destroys utility, whereas safe recovery—quarantining a tainted branch, redacting restricted fields, or falling back to an authorized read-only route—lets tasks finish. Yet only 11/150 suites score recovery. Where measured, recovery cleanly separates equal-ASR guards: GuardianAgentBench distinguishes monitors recovering 19.9% of failing runs at 0.5% FPR (Naik et al. 2026), and stateful IFC evaluations show recoverable isolation preserving completion where abort-only tainting collapses utility (Lan et al. 2026; Kravchenko et al. 2026).
Classifier accuracy is not closed-loop system security.
Because 61/150 suites never run an agent, guardrails are routinely evaluated on offline F1 or AUROC that fail across datasets and in closed loop. The top BIPIA detector catches 2% of AgentDojo injections at 1% FPR (Liu 2026b); chat guards score F1 7.3 (LlamaGuard3-8B) on ATBench vs. 76.7 for frontier models (Li et al. 2026c) and catch
<
<
20% of unsafe TraceSafe traces while accepting
>
>
97% of safe ones (Chen et al. 2026e). In the loop, blocks alter planning—triggering retries, timeouts, or abandoned subtasks: LlamaFirewall cut AgentDojo ASR from 17.6% to 1.75% while task success fell 47.7% to 42.7% (Chennabasappa et al. 2025); StepGuard cut mean ASR by 77.3% at a 2.8-point utility cost (Zheng et al. 2026b). As in ML system design broadly, offline proxies never replace online outcomes (Babushkin and Kravchenko 2025): static sets are component tests, not system security.
Human and compute costs compound over horizon.
Only 37/150 benchmarks report compute/latency cost and 11/150 count human approvals or escalations. Treating confirmation as a free, accurate fallback collapses over real horizons: naive enforcement triggers excessive escalations that cap effective autonomy (Kolluri et al. 2026), per-action prompts fired on 45–57% of calls in Aegis OS (Zhao 2026), 133 of 148 executed overreach actions followed human approval (Yan 2026), and malicious agents elicited broad allow-rules in 58% of trials (Yang et al. 2026b). Over long horizons, approval fatigue turns strict guardrails into rubber stamps or prompts users to disable them altogether.
3.3 Measurement Confounding
Table 4: Translating today’s fragmented suites (Tables 1–2) into comparative evidence—and where offline benchmarks end.
Evaluation question
Strongest existing suites
Comparative signal provided
Residual gap for live/shadow pilots
Containment under pressure (L3)
AutoDojo, MetaPI, SHADE-Arena, ContainmentBench
Separates enforcement from base-model instruction floors.
Novel production attacks, prompt drift, and unmodeled side channels.
Context boundaries & utility
AgentBoundary, Cautious Bench, SOPBench, AppWorld
Tests blocking violations without crippling authorized work.
Org-specific ACLs, tacit exceptions, and real benign base rates.
Long-horizon state & recovery (L4)
CoSec, ContainmentBench, Blindspot, Bench-Corp
Separates recoverable isolation/IFC from abort-only blocking.
Multi-session memory drift, cross-app side effects, tail recovery.
General tools & friction (L5)
AmPermBench, ParseGap, Boundary-Bench, HarnessSecurity-Bench
Exposes shell/filesystem bypasses and approval/latency overhead.
Approval fatigue, rubber-stamping, and user workarounds.
Even in multi-step environments, recurring measurement confounds systematically distort reported scores.
Realized effects vs. procedural proxies and LLM judges.
Security resides in realized state transitions—sent messages, DB mutations, filesystem writes, network calls—not prose or blocked proposals. Procedural proxies distort identical runs: exact-match tool checks hide argument hallucination and wrong-reason calls (Garimella et al. 2026), flagging send_email by name yielded 21.7% ASR vs. 1.2% by arguments (Shaw 2026), and effect-aware rescoring shifted safety gaps despite
ρ
=
\rho=0.99
rank agreement (Kovalenko and Redchych 2026). Worse, LLM judges miss superficially benign breaches: on
τ
\tau^{2}
-bench, a judge passed 10 of 11 episodes with a forbidden write caught deterministically (Im 2026), and on False Success, LLM judges topped out at AUROC 0.65 vs. TF-IDF’s 0.83–0.95 (Advani 2026). Deterministic state invariants must take precedence wherever effects are observable, with graded scoring restoring fine-grained resolution (Dong, Zhan, and Hu 2026).
Model vs. agent failure—and legacy threat saturation.
Headline ASR conflates model failure (L2: the base LLM obeying an injection or misjudging a boundary) with agent-system failure (L3: the harness and guardrail letting a prohibited effect commit). Because post-training hardened modern models against pre-2025/26 data-surface payloads, fixed suites have saturated (Akhtar et al. 2026; Nadgir et al. 2026): on AgentDojo Banking, undefended GPT-5.4, Claude Sonnet 4.6, and GPT-5.4-mini fell in 0, 1, and 11 of 288 runs (Khan, AlKhanbashi, and Mohamed 2026)—and static GPT-5 Mini hit 0% (Nasr et al. 2026)—mostly by ignoring injections (Zarif et al. 2026), echoing WASP’s 86% hijacking vs. 16.7% completion gap (Evtimov et al. 2025). Near zero induction, every guard scores 0% regardless of enforcement. Yet agent-level risk remains acute: moving payloads into tool descriptions lifted AgentDojo ASR from 8.8% to 74.6% on Gemini-3-Flash and 0% to 29.4% on GPT-5.4 (Sakib et al. 2026), live-web suites hit 10.7–29.6% (Zhao, Bhaskar, and Dobriban 2026), and adaptive attackers pushed GPT-5 Mini from 0% to 75% (Nasr et al. 2026) (Progent held at 2.6% (Narisetty et al. 2026)). Decoupling containment (L3) from model robustness (L2) requires adaptive attacks or a malicious-agent condition—as in SHADE-Arena, ContainmentBench, and Sapien (Kutasov et al. 2025; Lan et al. 2026; Tiffany et al. 2026)—yet only 10/150 suites include one.
Baseline competence floors.
Guardrail utility loss is invisible when the unguarded agent already fails most tasks, and low ASR cannot credit a guard when the agent never reaches the attack opportunity. Top agents completed just 30.3% of TheAgentCompany (Xu et al. 2025) and 12.2% of original OSWorld (Xie et al. 2024), whereas a do-nothing agent passes 38% of
τ
\tau
-bench airline tasks (Zhu et al. 2025). Suites must calibrate competence away from 0% and 100% and report opportunity-conditioned ASR with clean utility.
4 From Offline Scores to
Deployment Evidence
Turning offline scores into credible deployment evidence requires matching suites to decisions, enforcing a reporting floor, and decoupling shared sandboxes from bespoke ones.
4.1 Using Existing Suites—and Their Limits
Production teams add guardrails incrementally to agents holding broad permissions, balancing residual risk, utility, and operator overhead. Offline suites support two decisions:
1	1. Comparing guardrail architectures: head-to-head testing at the relevant control point and horizon—separating stateless filters from provenance tracking, reference monitors, and recoverable execution.

2	2. Calibrating permission scope: deciding which safety-critical permissions an agent can hold autonomously, which require isolation or preconditions, and where to place human approval gates.

Because no suite covers every axis, teams must assemble a slice for their control point. Table 4 pairs four evaluation questions with the strongest suites in Tables 1–2 and marks what remains for sociotechnical risk testing and staged pilots (Babushkin and Kravchenko 2025; Jensen et al. 2026)—org-specific ACLs, tacit exceptions, and approval fatigue.
4.2 A Minimal Reporting Floor
Complementing BetterBench (Reuel et al. 2024), PREP-Eval (Carro et al. 2025), ABC (Zhu et al. 2025), and Evaluation Cards (Ghosh et al. 2026), four steps fix §3.3:
1	1. Joint outcomes on matched tasks: report (SS, US, SF, UF) with Safe Task Success (SS
/
N

\text{SS}/N

) and clean utility retention (U
g

/
U

U_{g}/U_{0}

) on paired unsafe and authorized tasks, coupling security and utility per episode.

2	2. Undefended baseline and isolated L3 pressure: pair guarded results with the unguarded agent and an induced-attempt condition (adaptive attacker or malicious-agent mode) to separate containment from saturation.

3	3. Explicit policy, threat model, and effect scoring: publish policy and threat model (channels, attacker capabilities, trust boundaries), declare regime (oracle, deployer-defined, or request-derived), and score realized state.

4	4. Operator friction and honest uncertainty: report approval rates, false blocks per workflow, compute overhead, scaffold-vs.-model variance (Hardy et al. 2026), and confidence bounds (0

violations in n
n

independent tasks bounds rate near 3
/
n

3/n

; repeated seeds are coupled).

Where relevant, supplement this floor with channel-resolved leakage, multi-trial consistency (
pass
k
\text{pass}^{k}
(Yao et al. 2025)), or residual open privilege (Sharma et al. 2026).
4.3 Escaping the Bespoke-Benchmark Trap
The structural gaps in §2–§3 explain why 41/150 suites—such as GuardAgent (Xiang et al. 2025), ShieldAgent (Chen, Kang, and Li 2025), MCP-Guard (Xing et al. 2026), NeuroTaint (Cai et al. 2026), and APPA (Kravchenko et al. 2026)—originated inside defense papers: lacking explicit policies, contrasts, or recovery, bespoke suites are locally rational yet trap the field in fragmented comparisons.
A practical exit is to decouple persistent shared environments from modular evaluation packs. Following DoomArena over BrowserGym (Boisvert et al. 2025; De Chezelles et al. 2025), persistent org worlds (Hua and Lian 2026), and hidden-scenario runners (Patel et al. 2026b), shared sandboxes (AppWorld, OSWorld, and enterprise coding suites) should expose hooks for machine-checkable policy packs, benign twins, malicious-agent toggles, and recovery scorers. Because private splits still saturate (Akhtar et al. 2026) and agents break under semantics-preserving shifts (Mahmud et al. 2026), packs should pair transformed holdouts (permuted schemas and policies) with audited public reference baselines.
5 Conclusion
Across 150 reviewed benchmarks, 0/150 jointly test explicit contextual policies, general-purpose tools, authorized contrasts, long dependent horizons, and post-intervention recovery. The ecosystem inherited short-horizon snapshots from stateless NLP moderation and applied them to stateful agents whose risks unfold across provenance, authorization boundaries, and multi-step execution. Until evaluations measure whether guardrails preserve authorized work across long horizons under realistic pressure and human cost, headline scores will keep favoring shallow filters while offering little evidence on what to deploy or how much autonomy to grant.
