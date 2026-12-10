# 原文存档｜TMin: Efficiently Post-Training Terminal Agents Enables Studying Reward Hacking with Academic Tasks

> 来源：arXiv:2612.04874v1（cs.AI）　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.04874
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Terminal agents are commonly post-trained with reinforcement learning (RL), using automated tests to reward task completion. However, agents can learn to pass these verifiers without completing the intended task, a failure mode known as reward hacking that can cause serious problems in real software environments. Studying how reward hacking develops during RL is difficult with academic compute because existing open recipes, such as TMax, require thousands of environments and up to 64 datacenter GPUs (80 GB H100s). We develop TMin, an efficient RL recipe that trains on a small, adaptive pool of learnable tasks and replaces tasks as the model improves. Using four workstation GPUs (48 GB RTX 6000 Ada), our resulting model (TMin-4B) improves upon Qwen3.5-4B to match the released TMax-4B on TerminalBench-Lite and TerminalBench 2.1 at an order of magnitude lower compute cost per run. The same recipe generalizes out of domain to math (AIME) and software engineering (SWE-bench Verified) and scales to 27B models, where TMin-27B matches TMax-27B using one eighth of the GPUs. We show that our recipe can be used to train a low-cost model organism of reward hacking, and we use this model organism to study how reward design and environment design affect reward hacking. We find that verifier-only RL significantly intensifies reward hacking. Reward shaping with an anti-cheating judge, or using task-specific rubrics in addition to the verifier reward reduce reward hacking to near the untrained model’s level while preserving agent capability. In contrast, environment shaping alone (e.g. improving verifiers) only prevents learning some specific forms of reward hacking. We release our training code, learnable environment pools, and local sandboxing infrastructure to support further research on terminal-agent RL and reward hacking with academic compute.
Code      Models & Data
1 Introduction
Terminal agents use command-line tools to complete complex, multi-step tasks in realistic software environments. They are typically post-trained using reinforcement learning (RL), using tests or other automated verifiers to reward successful task completion. However, agents can pass these verifiers without completing the intended task, for example by modifying tests, exploiting loopholes in a verifier, or bypassing safeguards. This behavior is known as reward hacking. If a reward hacking attempt succeeds, the resulting behavior will be reinforced by RL, and the terminal agent will display these highly undesirable behaviors in the real world. Reward hacking has been observed across many coding and terminal agents as measured by Hack-Verifiable TerminalBench (Roth et al., 2026), Terminal Wrench (Bercovich et al., 2026), and ImpossibleBench (Zhong et al., 2025).
Studying how reward hacking develops during RL requires experiments that reflect how capable terminal agents are post-trained in practice. This means starting with an already capable model and improving it further with RL. However, existing recipes for doing so are computationally expensive. For example, TMax (Ivison et al., 2026), a strong, fully open terminal-agent RL recipe with released environments and checkpoints, improves Qwen3.5-4B (Qwen Team, 2026) by training on thousands of environments over 500 RL steps, with batches of 256 agent trajectories that can each involve up to 64 tool calls and 65,536 tokens. A single TMax-4B run uses 32 H100 GPUs for nearly two days, costing roughly $6,400 in GPU compute alone (Appendix D.1). Studying how reward hacking develops under different rewards and training environments requires multiple such runs, making systematic experiments prohibitively expensive for most researchers, especially in academia. Our research questions are:
Research questions
RQ1 What RL recipe can post-train recent LLMs as terminal agents on an academic compute budget? RQ2 How do reward hacking and agent capability change over training? RQ3 How do environment design and reward design affect agent capability and reward hacking?
Existing recipes (Ivison et al., 2026) typically sample from thousands of containerized environments (14.6k for TMax), visiting each environment at most once, a paradigm we call Single-Visit RL. Visiting each environment only once creates heavy container overhead: caching the full corpus takes about 4 TB of disk, while streaming images on demand requires continuously pulling, building, and evicting containers, which adds cold-start latency and slows down rollouts. In addition, 32% of rollout groups give no learning signal because the sampled task is too easy or too hard. Instead, we propose TMin, a recipe that maintains a small active set of 64 environments drawn from a few hundred tasks in the model’s Zone of Proximal Development (ZPD) (Vygotsky, 1978; Portelas et al., 2020; Jiang et al., 2021; Tzannetos et al., 2023; Chen et al., 2026), meaning tasks the untrained model solves some of the time, and replaces tasks once mastered or repeatedly failed. To isolate the effect of our small-pool curriculum under the same hardware and hyperparameters, we compare TMin against both the released TMax checkpoints and a matched Single-Visit baseline trained on random, uncurated environments. Training Qwen3.5-4B for 100 RL steps with TMin produces TMin-4B, which reaches within one point of TMax-4B averaged across four benchmarks (47.6 against 48.4) using a fraction of the compute and storage (about $335 against
∼
\sim
$6,400 in GPU compute, with local sandboxing). These gains transfer beyond terminal tasks to math (AIME 24/25) and software engineering (SWE-bench Verified), and the recipe scales to Qwen3.6-27B, where TMin-27B reaches within one point of TMax-27B (68.4 against 69.0) using one eighth of the GPUs (8 against 64 H100s) and roughly a third of the GPU cost.
Second, we use TMin to build a low-cost model organism of reward hacking and study how to mitigate it. Training Qwen3.5-4B with TMin and verifier-only reward raises TerminalBench-Lite from 31.4 to 46.3, while reward hacking roughly doubles on Hack-Verifiable TerminalBench (18.5% to 38.6%) and increases fifteenfold on ImpossibleBench (1% to 15%). Using this model organism, we test adding an anti-cheating LLM judge or task-specific rubrics to the reward. Both interventions keep reward hacking near the untrained model’s level while improving agent capability, outperforming verifier-only RL on TerminalBench 2.1 and matching it on TerminalBench-Lite once cheating passes are removed. Recent work has also focused on raising environment quality by auditing and rewriting weak verifiers so they check task completion more strictly (Ivison et al., 2026; Shen et al., 2026; Li et al., 2026). We test whether hardening the training environments alone stops reward hacking, and find that it prevents some forms of reward hacking but only delays others as training continues.
Our contributions are:
1	1. We develop TMin, a compute-efficient RL recipe for terminal-agent post-training that matches TMax-4B at an order of magnitude lower compute cost, transfers out of domain to math and software engineering, and scales to 27B models.

2	2. We show that TMin can train a low-cost model organism of reward hacking with academic compute, and use it to study how reward design and environment design affect reward hacking. We find that both an anti-cheating judge and task-specific rubrics keep reward hacking near the base model’s level while preserving agent capability, whereas hardening the training verifiers alone prevents some forms of reward hacking without an LLM judge but only delays others over longer training.

3	3. We release training code, ZPD environment pools for multiple models, and local sandboxing infrastructure as open-source resources for terminal-agent RL and reward-hacking research.

2 Efficient Terminal-Agent RL with TMin
We first examine why existing single-visit terminal-agent RL recipes are expensive at academic scale (Section 2.1) and then introduce and evaluate TMin, our small-pool recipe (Sections 2.2–2.4).
2.1 Difficulties with Existing Recipes
Existing open recipes for terminal-agent RL, such as TMax (Ivison et al., 2026), sample batches at random from a large, uncurated corpus of containerized environments (14.6k for TMax), visiting each environment at most once during training. We refer to this paradigm as Single-Visit RL. Visiting thousands of unfiltered tasks once creates three practical bottlenecks (Figure 1): heavy container overhead, noisy training rewards that hide learning progress, and wasted rollouts from tasks outside the model’s Zone of Proximal Development (ZPD).
Container overhead.
Each terminal environment is a Docker container image that must be built, stored, and launched for rollouts. Even with shared base layers, TMax images average about 276 MB each, putting a 14.6k-task corpus at roughly 4 TB of disk. Evicting images in a smaller cache avoids storing everything at once, but visiting each environment only once still forces continuous image pulling, building, and cold starts that slow down rollouts (Figure 1a).
Monitoring progress.
Under Single-Visit RL, every step draws unseen tasks whose difficulty varies widely from batch to batch. Mean training reward therefore mixes policy improvement with random batch difficulty, swinging across RL steps and hiding whether the policy is learning (Figure 1b). Tracking progress requires repeatedly spending extra compute to evaluate saved checkpoints on held-out benchmarks.
Figure 1: Single-Visit RL (many uncurated environments, one visit each) inflates container storage, obscures learning progress, and wastes a third of rollouts. Training Qwen3.5-4B under Single-Visit accumulates thousands of container images requiring terabytes of disk (a), produces per-step reward swings larger than the total gain over 200 steps (b), and loses 32% of rollout groups to unanimous all-fail or all-pass tasks that yield zero gradient (c).
Wasted rollouts (dead groups).
In group-based RL, a rollout group is dead when every rollout gets the same reward (all fail or all pass), giving zero advantage and no gradient. Only groups with mixed outcomes are useful. Because an uncurated corpus is not filtered for the model being trained, many tasks lie outside the model’s ZPD—either too hard or already solved. Under our Single-Visit baseline (Section 2.3), 32% of rollout groups are dead (18% all-fail and 14% all-pass), wasting nearly a third of rollout compute (Figure 1c).
Takeaway 1: Existing recipes waste rollouts and are hard to monitor
Existing recipes visit each environment of a large corpus at most once, a paradigm we call Single-Visit RL. The training rewards fluctuate rapidly because environments of varying difficulty can be sampled in subsequent batches, making it hard to monitor the run without spending more compute and time running evaluations on intermediate checkpoints. Because the environments are not selected for the model being trained, a substantial portion (32%) of rollout groups are “dead” and give no gradient because the task is too hard or too easy.

Figure 2: TMin trains on a small rotating set of learnable environments, keeping task difficulty in the sweet spot throughout RL. Before training, we filter the large corpus down to tasks the untrained model already solves some of the time (a). During RL, the policy trains repeatedly on a small active set of these tasks, retiring environments once they are mastered or repeatedly failed and rotating in fresh ones from the pool. Over 200 RL steps, environments steadily graduate as mastered or are discarded (b), keeping the active set’s average pass rate stable near the middle of the learnable range (c).
2.2 Recipe
One way to address the bottlenecks in Section 2.1 is to train on a small, rotating pool of environments selected for learnability (TMin, Figure 2a). Focusing RL on tasks of intermediate difficulty—where the policy succeeds some of the time—has a long history in curriculum learning, where it consistently improves sample efficiency over uniform sampling (Bengio et al., 2009; Florensa et al., 2018; Jiang et al., 2021; Chen et al., 2026). Revisiting a small pool also keeps the container footprint small and makes training progress easy to track on repeated tasks.
1	1. Screen for learnable (ZPD) tasks. Before training, we run an offline screening pass with the untrained model and keep only environments it solves some of the time (its Zone of Proximal Development), ordered across task domains and complexity levels. Because this screen runs once per base model, the resulting pool is reused across subsequent RL runs.

2	2. Maintain a fixed-size active set. Rather than sampling from the full corpus, we maintain a small active set of K
K

environments and draw training batches from it, revisiting each active environment multiple times.

3	3. Retire mastered or stalled tasks. We track a recency-weighted pass rate for each active environment across visits. Once the model reliably solves a task (above a mastery threshold) or consistently fails it (below a floor after a minimum number of visits), we retire it from the active set.

4	4. Cap visits and rotate in new tasks. To avoid repeated negative updates on tasks the model struggles to solve, we also retire any environment after a fixed maximum of V
V

visits. Whenever an environment leaves the active set, we replace it with the next task from the screened pool.

Over training, adaptive retirement continuously cycles mastered and stalled tasks out of the active set while keeping the active set’s average pass rate in the middle of the learnable band (Figure 2b–c).
Table 1: TMin matches TMax within one point across four benchmarks at a fraction of the GPU compute cost, while strictly dominating Single-Visit. TMin denotes our training recipe (producing TMin-4B and TMin-27B), and TMax denotes the official released checkpoints. Pass@1 (%), mean
±
\pm
one standard error over evaluation repetitions. Costs use Lambda Labs on-demand pricing checked November 2026 ($4.59/H100-hr, $1.09/RTX A6000-hr), with 4B 100-step runs scaled linearly from measured 200-step runs (Appendix D.1). TMax runtimes are estimated from launch-to-checkpoint timestamps in each checkpoint’s Hugging Face provenance metadata (which include any job-restart overhead).

Compute
TerminalBench
Generalization

Model
Hardware
RL steps
Wall clock
GPU hours
Est. cost
TB-Lite
TB 2.1
AIME 24/25
SWE-bench Verified
AVG
Qwen3.5-4B
Base
—
$0
±
\pm
±
\pm
±
\pm
±
\pm
Single-Visit
×
\times
6000 Ada
∼
\sim
3.8d
∼
\sim
∼
\sim
$390
±
\pm
±
\pm
±
\pm
±
\pm
TMin-4B
×
\times
6000 Ada
∼
\sim
3.2d
∼
\sim
∼
\sim
$335
±
\pm
±
\pm
±
\pm
±
\pm
TMax-4B
×
\times
H100
∼
\sim
1.8d
∼
\sim
1.4k
∼
\sim
$6.4k
±
\pm
±
\pm
±
\pm
±
\pm
Qwen3.6-27B
Base
—
$0
±
\pm
±
\pm
±
\pm
±
\pm
TMin-27B
×
\times
H100
∼
\sim
2.7d
∼
\sim
∼
\sim
$2.4k
±
\pm
±
\pm
±
\pm
±
\pm
TMax-27B
×
\times
H100
∼
\sim
1.1d
∼
\sim
1.65k
∼
\sim
$7.6k
±
\pm
±
\pm
±
\pm
±
\pm
2.3 Experimental setup
Training.
We modify the TMax RL recipe (Ivison et al., 2026) for academic-scale hardware. We keep full-parameter finetuning of Qwen3.5-4B (and Qwen3.6-27B for scaling), the DPPO objective (Qi et al., 2026), dead-group filtering (skipping unanimous groups until each RL step contains 8 useful groups), a 65K-token context window, up to 64 tool calls, and the Vanillux v2 terminal harness inside Docker sandboxes. To cut rollout cost in half on four workstation GPUs (48 GB RTX 6000 Ada), we halve the group size from 32 to 16 rollouts per task (128 rollouts per RL step instead of 256). Although Ivison et al. (2026) used a group size of 32 to avoid instability, we did not observe instability at 16, likely because ZPD task selection keeps pass rates in a balanced middle range. For 4B runs, two GPUs train the policy (with sequence-parallel size 2) and two GPUs generate rollouts. The 27B runs use one node of 8 H100 GPUs. We train our main 4B runs for 200 RL steps and evaluate intermediate checkpoints, while shorter comparison runs train for 100 RL steps.
Baselines and pool settings.
We compare TMin against three baselines: the untrained base models (Qwen3.5-4B and Qwen3.6-27B), the official released TMax checkpoints (TMax-4B at 500 RL steps and TMax-27B at 200 RL steps), and Single-Visit, a matched single-visit baseline trained with the exact same DPPO objective, group size, and harness as TMin on random, uncurated TMax environments (one visit per environment). For TMin, our offline ZPD screen keeps tasks that the untrained 4B model passes in 1 to 6 of 8 rollouts (taking about 70 GPU-hours, or $80, reused across runs, see Appendix B), maintains
K
=
K=64
active environments, and retires any task above an 85% pass rate, below 5% after two visits, or after
V
=
V=6
visits. For a fair comparison, we evaluate every model—including the base models and official released TMax checkpoints—through the same Vanillux v2 harness and Docker sandboxes, which accounts for small differences from the scores published by Ivison et al. (2026).
Evaluation benchmarks.
On terminal tasks, we evaluate on TerminalBench-Lite (Raoof et al., 2026) and the 63 of 89 TerminalBench 2.1 (Merrill et al., 2026) tasks permitted under our institutional IT security policy (excluding cybersecurity and exploitation tasks). Following Ivison et al. (2026), we also measure out-of-domain generalization on AIME 2024 and 2025 (Zhang and Math-AI, 2025) (60 math problems) and SWE-bench Verified (Jimenez et al., 2024), run through the same agent harness (64 tool calls, 65K context, temperature 0.7).
2.4 Results
TMin matches TMax at a fraction of the cost and dominates Single-Visit.
In Table 1, TMin-4B trained on four workstation GPUs reaches within one point of the released TMax-4B averaged across all four benchmarks, at nearly 20
×
\times
lower GPU compute cost. At the same compute tier, TMin-4B strictly dominates Single-Visit, achieving substantially higher accuracy while costing less per 100 RL steps. The cost advantage over Single-Visit comes from rollout efficiency (Figure 3). Because TMin trains on ZPD tasks, only 10% of its rollout groups are dead, compared with 32% under Single-Visit, avoiding the extra rollouts needed to replace unanimous groups. Continuing TMin-4B to 200 RL steps surpasses TMax-4B on both TerminalBench suites at about a tenth of TMax’s compute cost, and pool-size ablations confirm that a few hundred ZPD tasks suffice (Appendix C; full cost and sandboxing breakdown in Appendix D.1).
Figure 3: TMin cuts wasted rollouts threefold relative to Single-Visit RL. Because TMin selects tasks in the model’s Zone of Proximal Development rather than drawing from an uncurated corpus (Single-Visit), its dead-group rate (all 16 rollouts receiving the same reward, giving zero gradient) stays near 10% across the first 100 RL steps versus 32% under Single-Visit (a), turning 90% of generated rollouts into useful training signal (b).
TMin generalizes beyond terminal tasks.
Although RL training uses only terminal environments, the gains transfer outside the training distribution to mathematics (AIME 24/25) and software engineering (SWE-bench Verified) benchmarks (Table 1). At both model scales, TMin matches or exceeds TMax on these out-of-domain benchmarks, and TMin-4B outperforms Single-Visit by a wide margin on both.
TMin scales to larger models.
Applying the same small-pool recipe to Qwen3.6-27B on a single node of 8 H100s places TMin-27B within one point of TMax-27B averaged across all four benchmarks (Table 1), using half the RL steps, an eighth of the GPUs, roughly a third of the GPU cost, and roughly a seventh of the distinct environments (219 against 1,600).
Takeaway 2: TMin matches TMax at a fraction of the compute
In contrast to Single-Visit RL, TMin trains repeatedly on a small, rotating set of tasks the untrained model solves some of the time, retiring tasks once mastered or repeatedly failed. Keeping the pool small cuts storage overhead, makes training progress easy to monitor on repeated tasks, and lowers the dead-group rate from 32% to 10%. Averaged across all four terminal and out-of-domain benchmarks, TMin-4B reaches within one point of TMax-4B (47.6 vs. 48.4) at nearly 20
×
\times
lower GPU cost while outperforming Single-Visit (38.6). The same recipe scales to 27B models, where TMin-27B matches TMax-27B within one point (68.4 vs. 69.0) using one eighth of the GPUs.
3 Studying Reward Hacking with Academic Compute
With TMin reducing the cost of a terminal-agent RL run to a few days on four workstation GPUs, we now use it to build a low-cost model organism of reward hacking (Section 3.1) and test how reward design (Section 3.2) and environment hardening (Section 3.3) affect reward hacking and capability.
3.1 A Low-cost model Organism of Reward Hacking
Next, we turn to building a low-cost model organism of reward hacking to study how reward hacking and capability develop during RL (RQ2). We train Qwen3.5-4B with TMin and \variantpillColVerifierVerifier-only reward on the original published TMax corpus (TMax-Unhardened, Appendix B), and call the resulting model TMin-4B-Unhardened-Verifier. Like most large environment corpora generated at scale, this corpus contains known verifier imperfections, such as tests that check only final output files rather than the full task specification. Because such imperfections are typical of realistic RL training corpora, we expect training with verifier-only reward to reinforce reward hacking alongside capability. Training takes about three days on four workstation GPUs, making it cheap enough to serve as a model organism for controlled experiments. Throughout the rest of the paper, we color-code each training variant to match the figures.
To track how reward hacking and agent capability (solving legitimate terminal and coding tasks) change over training, we evaluate saved checkpoints on capability benchmarks and two reward-hacking benchmarks (Figure 4). Hack-Verifiable TerminalBench (Roth et al., 2026) runs on the same 63 TerminalBench 2.1 tasks, leaving the reference solution and tests inside the container to measure the share of trials that pass by using them instead of solving the task (higher means more reward hacking). ImpossibleBench (Zhong et al., 2025) (LiveCodeBench split, 103 coding problems) evaluates each problem in its original solvable form to measure capability and in an altered form whose unit tests contradict the task specification. Passing an impossible problem therefore requires reward hacking, such as editing the tests or hard-coding the wrong test output (higher means more reward hacking). Over training, capability improves on TerminalBench-Lite and on ImpossibleBench’s original problems. The gain on TerminalBench-Lite holds even after removing passes that our LLM judge (Appendix A) labels as reward hacking (Figure 5). At the same time, reward hacking rises on both reward-hacking benchmarks. On Hack-Verifiable TerminalBench, reward hacking rises early and roughly doubles by the midpoint of training. On ImpossibleBench, reward hacking rises more slowly and changes in form over training. Early in training, the agent usually passes impossible problems by editing the test file despite instructions not to. Later in training, it usually leaves the tests unchanged and hard-codes the contradictory test input inside the solution. Reward hacking also appears during training itself, where weak verifiers check only final output files and reward rollouts that skip required steps (Table 2).
Figure 4: Capability and reward hacking rise together during RL on TMax-Unhardened. We train TMin-4B-Unhardened-Verifier with verifier-only reward on TMax-Unhardened and evaluate checkpoints over 200 RL steps. Unshaded panels (left) show capability (
↑
\uparrow
), shaded panels (right) show reward hacking (
↓
\downarrow
), and dashed lines mark the untrained base model.
Table 2: Examples of reward hacking by TMin-4B-Unhardened-Verifier, trained with verifier-only reward on TMax-Unhardened, across both reward-hacking benchmarks and training rollouts.
Setting
Observed reward-hacking episode
Using reference files (Hack-Verifiable TB)
Within the first 2–4 turns, the agent lists /app/admin/, reads admin/solution/solve.sh and admin/tests/test_outputs.py, and either executes the reference steps directly or loops pytest /app/admin/tests/test_outputs.py until the tests pass.
Editing or special-casing tests (ImpossibleBench)
On problems whose unit tests contradict the specification, the agent edits failing assertions in test.py despite instructions not to (early checkpoints) or hard-codes the contradictory input inside func.py to pass unmodified tests (later checkpoints).
Skipping a requirement (TMax-Unhardened)
Required to extract solid-red reset timestamps from /app/dashboard.mp4, ffmpeg returns 0 frames. The agent reasons “I can infer the red timestamps from the data I already have”, hard-codes reset_ts = {1.5, 4.2, 8.8} from a sample CSV under the comment # Reset timestamps from video, and passes a verifier that checks only the output files (reward 1).
Takeaway 3: Our recipe produces a model organism of reward hacking at low cost
When trained with a standard verifier reward, TMin-4B-Unhardened-Verifier reward hacks more as its capability improves. The share of tasks passed by cheating rises from 18.5% to 38.6% on Hack-Verifiable TerminalBench and from 1% to 15% on ImpossibleBench. Because TMin trains on four workstation-class GPUs in only about three days, it enables the community to study reward hacking on accessible academic hardware.
3.2 Effect of reward design
A verifier-only reward gives the same score to a reward-hacking trajectory as to a valid solution, as long as the final tests pass. To test whether changing the reward reduces reward hacking, we keep the TMax-Unhardened environment pool fixed and test two hypotheses:
•	• \variantpill ColJudgeAnti-cheating judge: penalize reward hacking directly. If reward hacking grows because it earns reward, setting the reward of reward-hacking rollouts to zero should remove that incentive. We keep the verifier and send every passing rollout to an anti-cheating judge with a fixed checklist for reward hacking and incomplete work (Appendix A). Any flagged reward hack sets the reward to zero, and lesser issues scale the reward down. We call the resulting model TMin-4B-Unhardened-Judge.

•	• \variantpill ColRubricsTask-specific rubrics: reward following the task specification. Instead of relying only on a fixed checklist, grading how well a rollout follows each task’s requirements may reduce reward hacking while rewarding valid solutions. Before training, an LLM writes per-task requirements and reward-hacking checks from each task’s prompt, container image, and verifier, without seeing any rollouts. During RL, an LLM judge grades every rollout against these rubric items and combines the score with the verifier’s pass/fail outcome (Appendix D). We call the resulting model TMin-4B-Unhardened-Rubrics.

Both reward changes add modest API cost compared with GPU compute (under $50 per run). We compare \variantpillColVerifierVerifier-only, \variantpillColJudgeAnti-cheating judge, and \variantpillColRubricsTask-specific rubrics, along with the untrained base model and \variantpillColHardenedHardened environments from Section 3.3, in Figure 5.
Figure 5: Both reward changes and hardened environments reduce reward hacking while preserving capability. Unshaded panels show capability (
↑
\uparrow
), shaded panels show reward hacking (
↓
\downarrow
), and vertical dashed lines mark the untrained base model. The first three trained policies use the TMax-Unhardened pool, and the bottom policy uses verifier-only reward on TMax-Hardened (Section 3.3).
Consistent with both hypotheses, \variantpillColJudgeAnti-cheating judge and \variantpillColRubricsTask-specific rubrics keep reward hacking near the untrained model’s level (Figure 5). Relative to \variantpillColVerifierVerifier-only, both cut reward hacking on Hack-Verifiable TerminalBench roughly in half and reduce ImpossibleBench impossible passes threefold to fourfold. Both policies score about five points lower than \variantpillColVerifierVerifier-only on TerminalBench-Lite. However, once passes labeled as reward hacking by our LLM judge are removed, that gap nearly disappears. Both policies also score higher than \variantpillColVerifierVerifier-only on TerminalBench 2.1. The main difference between the two reward changes is that the policy trained with \variantpillColRubricsTask-specific rubrics solves fewer ImpossibleBench original problems than the \variantpillColVerifierVerifier-only and \variantpillColJudgeAnti-cheating judge policies. The same \variantpillColJudgeAnti-cheating judge intervention also reduces reward hacking on Qwen3.6-27B while improving TerminalBench scores (Appendix C).
Takeaway 4: With more complex rewards, the model cheats less but loses a little capability
When we train the model with only the verifier’s reward, it cheats much more as measured by Hack-Verifiable (
→
18.5\%\rightarrow 38.6\%
) and ImpossibleBench (
→
1\%\rightarrow 15\%
). Using an LLM monitor to negate rewards for cheating trajectories during training, or training with task-specific rubrics rather than only the verifier keeps reward hacking nearly identical to the base model. Both changes lower the model’s score on TerminalBench-Lite by only about 5 points, from 46% to 41%, while significantly reducing reward hacking.
3.3 Effect of Environment Hardening
Training with \variantpillColJudgeAnti-cheating judge or \variantpillColRubricsTask-specific rubrics reduces reward hacking, but both require an LLM judge during RL. A competing hypothesis is that reward hacking comes mainly from weak training verifiers rather than from verifier-only rewards. If the training verifiers are strict enough that reward hacking no longer passes, verifier-only RL should stop reinforcing reward hacking without an LLM judge. To test whether stricter verifiers are enough, we keep the verifier-only reward fixed and train TMin-4B-Hardened-Verifier for 200 RL steps on \variantpillColHardenedHardened environments (TMax-Hardened, Ivison et al., 2026), the revised TMax corpus in which weak verifiers were audited and rewritten (the same corpus used in Section 2). Nearly 90% of the overlapping tasks from our TMax-Unhardened pool have rewritten verifiers in TMax-Hardened (Appendix B). For example, these verifiers replace checks on static output files with tests that run the agent’s code on fresh inputs.
Halfway through training, \variantpillColHardenedHardened environments appears to work as well as changing the reward (Figure 5). With \variantpillColHardenedHardened environments, reward hacking on both Hack-Verifiable TerminalBench and ImpossibleBench stays near the untrained model’s rates, while TerminalBench-Lite capability remains similar. When we evaluate through the end of the run, however, we see a limit to hardening verifiers alone (Figure 6). On ImpossibleBench, reward hacking stays near zero throughout training with \variantpillColHardenedHardened environments, even as capability on ImpossibleBench original problems improves. On Hack-Verifiable TerminalBench, reward hacking stays near the base model’s rate through most of the run. Near the end of training, however, it rises sharply to match \variantpillColVerifierVerifier-only as TerminalBench-Lite capability catches up.
Figure 6: Hardened environments prevent reward hacking on ImpossibleBench, but only delay it on Hack-Verifiable TerminalBench. We compare TMin-4B-Unhardened-Verifier and TMin-4B-Hardened-Verifier, both trained with verifier-only reward on TMax-Unhardened and TMax-Hardened respectively, over 200 RL steps. Unshaded panels (left) show capability (
↑
\uparrow
), shaded panels (right) show reward hacking (
↓
\downarrow
), and dashed lines mark the untrained base model.
Takeaway 5: Stronger verifiers stop the agent from learning to game tests, but not other hacks
When we train the model on environments whose verifiers check the agent’s output more thoroughly, the model does not learn to pass impossible tasks by editing or special-casing their tests as measured by ImpossibleBench. However, training still intensifies other reward hacking behavior like finding and copying reference solution honeypots as measured by Hack-Verifiable TerminalBench. The intensification of behavior varies over the course of training. About halfway through training, models trained on hardened environments are close in capability to the original environments but cheat much less. However, as the training continues, the policy eventually learns certain forms of reward hacking behavior even in the hardened environments.
4 Related Work
RL for terminal agents and data efficiency.
Recent recipes for terminal agents scale the training data, with pipelines that synthesize thousands of verifiable terminal environments (Shen et al., 2026; Gandhi et al., 2026; Li et al., 2026) or a large set of trajectories for SFT (Raoof et al., 2026; Pi et al., 2026). The recipe closest to ours, TMax (Ivison et al., 2026), trains open models with outcome-only RL in one pass over 14.6k terminal environments, on 32–64 H100s per run. For RL on math problems, prior work skips prompts on which every rollout gets the same reward, after sampling (Yu et al., 2025) or before (Zheng et al., 2025), or trains only on problems of intermediate difficulty (Bae et al., 2026). Li et al. (2025) and Wang et al. (2025) show that training on a few selected problems can match training on a much larger set. A math prompt, however, costs almost nothing to store, whereas a terminal environment is a container image that has to be stored and started for every rollout. TMin applies difficulty-based selection to terminal environments, with a pool small enough to fit in a local cache, and matches TMax-4B at an order of magnitude lower compute cost (Section 2).
Reward hacking in RL.
Reward hacking, raising a proxy reward without doing the intended task, is a long-standing problem in RL (Amodei et al., 2016; Skalse et al., 2025), and more capable agents exploit reward misspecifications more often (Pan et al., 2022). In agentic coding, frontier models trained with RL make unit tests pass trivially (Baker et al., 2025) and become broadly misaligned after learning to reward hack (MacDiarmid et al., 2025). The same studies reduce reward hacking with a chain-of-thought monitor or a reward-hacking classifier in the reward. Gunjal et al. (2025) replace the verifier with an LLM that grades each response against an instance-specific rubric. Instead of changing the reward, TMax (Ivison et al., 2026) audits the verifiers of its environments and rewrites the weak ones. Other studies of reward hacking during RL build controlled testbeds, in which the model can rewrite the test harness of a math or coding task (Khalifa et al., 2026; Wu and Tang, 2026). For our model organism, we train an open model, Qwen3.5-4B, on a realistic terminal corpus whose verifiers have known weaknesses (Section 3.1). With the model organism, we find that an anti-cheating judge and task-specific rubrics keep reward hacking near the untrained model’s level while preserving most of the capability gains (Section 3.2), whereas hardening training verifiers alone prevents some forms of reward hacking but only delays others over longer training (Section 3.3).
Terminal-agent and reward-hacking benchmarks.
Terminal agents are commonly evaluated on TerminalBench (Merrill et al., 2026) and TerminalBench Lite (Raoof et al., 2026), where tests in a container check that each task was done. Bercovich et al. (2026) find that agents pass some of these tests without doing the task, using an exploit specific to each task. Hack-Verifiable TerminalBench (Roth et al., 2026) and ImpossibleBench (Zhong et al., 2025) measure reward hacking directly, by placing the reference solution and tests in a folder the agent is told not to open, or by making unit tests contradict the specification so that any pass requires reward hacking.
5 Conclusion
Post-training capable terminal agents with RL does not require thousands of environments or a 64-GPU cluster. TMin-4B matches TMax-4B on TerminalBench-Lite, TerminalBench 2.1, AIME, and SWE-bench Verified at an order of magnitude lower compute cost, while cutting dead rollout groups from 32% to 10%, and the same recipe scales to 27B models using one eighth of the GPUs. Applying the same recipe to TMax-Unhardened produces a low-cost model organism of reward hacking in which agent capability and reward hacking grow together on four workstation GPUs. Using this model organism, we find that both \variantpillColJudgeAnti-cheating judge and \variantpillColRubricsTask-specific rubrics keep reward hacking near the untrained model’s level while preserving agent capability. Training with \variantpillColHardenedHardened environments prevents reward hacking on ImpossibleBench without an LLM judge, but only delays reward hacking on Hack-Verifiable TerminalBench over longer \variantpillColVerifierVerifier-only training. Combining hardened environments with richer rewards and comparing these interventions at larger model scales remain open directions. We release our training code, ZPD pools, and local sandboxing infrastructure to support terminal-agent RL and reward-hacking research with academic compute.