# 原文存档｜SandWeaver: A Workload-aware Sandbox Service for Post-training Coding Agents

> 来源：arXiv 2612.11230　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.11230
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Post-training coding agents using reinforcement learning with verifiable rewards (RLVR) relies on CPU sandboxes to execute agent commands and verify solutions. At scale, provisioning these sandboxes is critical to training efficiency: insufficient CPU and memory capacity stalls expensive GPU-based model execution, while overprovisioning wastes resources. Existing sandbox systems rely on manual configuration or general-purpose resource management that does not account for the dynamic demands of RLVR workloads. We characterize RLVR coding workloads and identify a key scheduling opportunity: each rollout alternates between LLM inference and latency-sensitive interactive commands, followed by resource-intensive verification tasks that can be executed independently and deferred until their rewards are needed for training. We present SandWeaver, a workload-aware sandbox service that exploits this distinction by decoupling interactive execution from verification, prioritizing latency-sensitive commands, and dynamically adapting sandbox resource allocation and CPU capacity to rollout demand. On live asynchronous SWE-bench Pro rollouts, SandWeaver improves end-to-end throughput per dollar by 34% over AgentEnv and 78% over Kubernetes with Vertical Pod Scaling (VPA).

### 1 Introduction

Reinforcement learning with verifiable rewards (RLVR) has become a widely-used approach for post-training coding agents to solve complex software engineering tasks. During RLVR post-training, a model learns through repeated interactions with execution environments, receiving rewards based on the correctness of their solutions. Each training rollout consists of multiple turns, in which the model issues commands (e.g. bash commands, editing files), observes outputs, and continues interacting with the environment until task completion Yao et al. (2023); Yang et al. (2024). At the end of each rollout, a verifier executes task-specific tests to evaluate the model’s solution and compute a reward used to update the model.

Sandboxes (e.g., Firecracker Agache et al. (2020), Docker containers, gVisor Google LLC (2018)) are essential for RLVR as they provide isolated execution environments with the necessary code and dependencies, while preserving filesystem and runtime state across turns. Sandbox isolation ensures that concurrently executing rollouts do not interfere with one another, while also enabling multiple rollouts to share physical machines.

Recent state-of-the-art model training efforts highlight the importance and scale of sandbox execution: Kimi-K3 reports executing more than 50 million sandbox instances constructed from over one million environment images Team et al. (2026), DeepSeek reports scaling their sandbox infrastructure to support over 380,000 concurrent sandboxes and sustain 5,000 creations per second Huang et al. (2026), and Modal reports scaling sandbox infrastructure to one million concurrent environments Weld and Adams (2026). At this scale, even modest per-sandbox memory footprints translate into substantial aggregate memory demand. For example, DeepSeek reports that a single unit of their sandbox service uses over 250 TB of DRAM Huang et al. (2026).

Given RLVR deployments at such large scale, it is important to optimize the sandbox infrastructure to maximize RLVR throughput in a cost efficient manner.
This requires carefully balancing CPU and memory capacity for sandbox execution with the model inference rate on GPUs. Insufficient sandbox capacity or aggressively over-committing resources can restrict rollout concurrency or delay command execution. Capacity constrained sandbox execution can leave the inference engine with too little work and slow the delivery of usable rollouts to the trainer. Adding sandbox workers can alleviate these constraints, but increases infrastructure cost and may provide little benefit when sandbox execution is no longer the bottleneck. The appropriate capacity depends on the balance between model inference throughput, sandbox execution work (and its resource footprint) which is workload-dependent and evolves over training, making it difficult to determine the required sandbox capacity a priori.

Existing sandbox frameworks, such as AgentEnv KVCache.ai and Moonshot AI (2026), provide sandbox orchestration mechanisms, but leave important resource provisioning and scheduling decisions to users or general-purpose cluster managers, such as Kubernetes Kubernetes (). Determining how much CPU and memory to allocate to each sandbox, how many sandboxes can execute concurrently, and how many worker machines to provision is non-trivial. General-purpose approaches, such as Kubernetes horizontal and vertical pod autoscaling Kubernetes (); Kubernetes (), base their decisions on generic CPU and memory utilization signals.
These signals do not capture RLVR’s unique workload characteristics and can frequently over-allocate resources, leading to sub-optimal resource utilization for sandbox environments.

We identify a key property of coding agent RLVR workloads that enables more efficient sandbox resource management: interactive execution and verification can be decoupled, allowing them to be scheduled and managed independently. During rollout generation, agents execute interactive commands, such as inspecting files or navigating codebases. These commands in the interactive phase often have modest CPU and memory requirements (Figure 5) but are latency-sensitive, as the agent must observe their results before continuing inference.
In contrast, verification tasks execute tests to evaluate completed solutions. These tasks are often more CPU- and memory-intensive, but are primarily throughput-oriented: their individual latency is less important than the time required to complete verification across a batch of rollouts. Crucially, for many coding tasks (e.g., SWEBench Jimenez et al. (2024); Deng et al. (2025); Yang et al. (2026)), verification depends only on
the final state of the rollout (e.g., code changes captured in a Git patch), allowing it to execute in a separate sandbox and be deferred until the trainer requires the reward. This separation enables phase-aware resource allocation and scheduling, allowing the sandbox system to prioritize latency-sensitive interactions while scheduling verification tasks according to their resource demands and reward deadlines.

We present SandWeaver, an RLVR workload-aware sandbox controller, which optimizes throughput per $ by jointly managing sandbox capacity and task scheduling for coding agent RLVR. SandWeaver leverages the distinct resource demands and performance requirements of interactive and verification coding tasks through three complementary mechanisms. First, it automatically scales sandbox worker capacity according to the demand generated by active rollouts, provisioning additional workers when sandbox capacity limits progress and releasing capacity when demand subsides. Second, SandWeaver decouples interactive commands from verification tasks and prioritizes latency-sensitive interactive commands to maintain a steady supply of inference requests to the GPUs, while identifying and prioritizing verification tasks that would otherwise delay batch completion. We call this Verification-as-a-Service (Vaas). Third, SandWeaver dynamically controls sandbox concurrency by overcommitting resources based on predicted CPU and memory requirements from prior rollouts, limiting the risk of memory exhaustion. Together, these mechanisms adapt the sandbox cluster to the changing demands of RLVR execution, improving training throughput without overprovisioning the sandbox cluster, which is particularly important in the era of memory scarcity Moore (2026); Ledford (2026).

We evaluate SandWeaver with live coding agent rollouts. For asynchronous rollouts on SWE-bench Pro, SandWeaver improves throughput by 16% over AgentEnv and 54% over K8s + VPA policy, with corresponding improvements of 34% and 78% in throughput per dollar, accounting for both CPU and GPU costs. For synchronous rollouts, SandWeaver achieves comparable throughput to the baselines while improving overall throughput per dollar by 16% by releasing CPU workers earlier as demand declines.

### 2 Background

Figure 1: An example of RLVR training iteration involving sandbox execution. Multiple rollouts are generated for each prompt, with each rollout alternating between LLM inference and sandbox execution across multiple turns. Execution outcomes are verified on clean sandboxes to produce rewards used for model training.

In RLVR for code generation, models are trained on rewards derived from verified execution outcomes (Figure 1). Group-based methods such as GRPO Guo et al. (2025) sample a batch of BB distinct training prompts and generate a group of GG rollouts for each input by sampling repeatedly from the model, typically at elevated temperature, so that rollouts within a group differ in their sampled actions. Concurrency is a parameter that users need to specify when training agentic RLVR models, which determines the number of rollouts that can be executed in parallel. Each rollout (also called a trajectory) is a multi-turn interaction between the model, which generates actions (code edits or shell commands), and a sandbox, which executes them; the execution result (compiler output, test results, command output) is appended to the context for the next turn. The sandbox preserves its filesystem and process state across turns within the interactive phase of the rollout. A rollout ends when the model emits a final answer or exhausts its turn budget, at which point the final answer (an executable coding artifact such as a patch) is verified on a clean sandbox during the verification phase. The trainer then aggregates these results across the B×GB{×}G rollouts and updates the model weights by backpropagation of the resulting loss.

#### System deployment.

A large-scale RLVR run is staged across three resource pools: a trainer on GPUs computing weight updates, an inference engine on GPUs serving the current weights for model inference using well-established frameworks like vLLM Kwon et al. (2023) or SGLang Zheng et al. (2024), and a sandbox cluster of CPU/memory machines executing actions and verifying outcomes. Frameworks such as veRL Sheng et al. (2025), SkyRL Cao et al. (2025), AReaL Fu et al. (2025), or Uni-Agent Ding et al. (2026) orchestrate all three. Trainer and inference engines are typically separated from the sandbox service: workloads run on the sandbox are CPU- and memory-bound, untrusted code must be isolated from GPU hosts, and the service must sustain thousands of concurrent rollouts (BB prompts ×× GG rollouts per group) with sandbox stated persisted across its turns. Rollout generation is often the bottleneck of the training loop Shao et al. (2026); Gao et al. (2026a); Hu et al. (2026).

#### Synchronous and asynchronous RLVR.

RLVR training loops come in two regimes. In synchronous (sync) training, all B×GB{×}G rollouts of a step complete and are verified before the trainer applies its update, and rollout generation for the next step waits until the updated weights have been transmitted to the inference engine. Because GRPO’s advantage is computed relative to the group, training steps can only proceed once the slowest rollout has finished. This means that stragglers control the pace of training, and GPUs idle at step boundaries. In asynchronous (async) training Fu et al. (2025), rollout workers generate trajectories concurrently with the trainer, and weight updates are applied by the rollout workers as they arrive. To bound the resulting model weight error between the trainers and rollout workers, deployments typically enforce a staleness bound KK: the maximum number of trainer steps by which a rollout’s model weight version may lag Fu et al. (2025). From the rollout service’s perspective, however, the two regimes look the same: every rollout group carries a strict deadline by which all of its rollout signals must be verified and delivered; therefore sync’s step barrier and async’s staleness bound simply set that deadline differently.

#### Sandbox Execution Model.

There are two key properties influence a sandbox’s resource usage. First, we see that any turn’s action cannot be generated until the result of the previous turn is available, so we have turn alternation between inference and execution. Second, each turn consumes state produced by its predecessor, so the sandbox holds its filesystem and process state in host memory across the next turn’s inference latency, meaning we have a resident state while the sandbox is not executing anything. A result of these two properties is that CPU is consumed only in execution bursts, but memory is occupied for as long as the sandbox is resident.
This makes it attractive to consider overcommitting resources allocated for sandboxes.

Stateful sandbox services, including E2B E2B (), Daytona Daytona (), Modal Modal Labs (), and AWS Lambda MicroVMs Amazon Web Services (), provide isolated execution environments with mechanisms for preserving state across interactions.
Typically, large-scale RL runs self-host their own sandbox infrastructure to run sandboxes at high resource overcommit limits Huang et al. (2026); Team et al. (2026), disabling snapshotting or checkpointing techniques as they impose resume latency and CPU pressure, stress I/O with large disk transfers, and elongate execution when guest pages are evicted from the page cache.

The Provisioning Challenge.
Provisioning the sandbox service poses a fundamental dilemma. If we under-provision, it can lead to throttling rollout generation and verification, leaving expensive GPUs used by the trainer and inference engine idle. If we over-provision, the CPU and memory allocated can be underutilized, an important concern given the high price of memory Moore (2026); Ledford (2026).

### 3 Characterization

We characterize the execution patterns and CPU and memory demands of agentic RLVR while varying tasks and sandbox cluster configurations. For this purpose, we use Uni-Agent and VeRL Ding et al. (2026); Sheng et al. (2025) to train a Qwen-3.5 9B model on two representative tasks, SWEBench-Pro Deng et al. (2025) and SWEBench-Verified Jimenez et al. (2024). We use AgentEnv KVCache.ai and Moonshot AI (2026)’s sandbox on 1 to 4 m5d.metal bare-metal machines (each with 96 vCPUs and 384 GiB of memory) for the sandbox service.

O1: Different classes of sandbox tasks.
Figure 2 illustrates the lifecycle of representative sandbox trajectories during RLVR training. Each trajectory alternates between short bursts of sandbox interaction and substantially longer periods waiting for the LLM, reflecting the multi-turn structure of agentic rollouts. Setup and cold-start overheads occur primarily near the beginning of a trajectory, while verification appears near its completion. We also observe that the sandbox remains alive throughout the long LLM-wait periods even though little or no sandbox computation is performed. The four rollouts shown within each group also progress at different rates and complete at different times, exposing substantial temporal heterogeneity and straggler behavior. This effect becomes particularly pronounced for larger models or models with longer thinking budget, whose longer inference delays extend sandbox lifetimes to several hundred seconds, but with only a smaller fraction of that time spent actively executing commands.

Figure 2: Sandbox lifecycles for representative RLVR rollout groups using Qwen3.5-9B model. Sandboxes alternate between short periods of active interaction and long LLM-wait intervals, while remaining logically alive throughout the trajectory.

Another important aspect we can see is that even during active execution, sandbox task durations vary substantially. Figure 3 shows that interactive commands are generally short, with a median duration on the order of tens of milliseconds, whereas verification commands commonly run for several seconds or longer. The characteristic execution times of these two classes differ by roughly three orders of magnitude. The resource requirements also vary across tasks as we discuss next.

Figure 3: Distribution of sandbox execution latency (left) and task throughput as we scale sandboxes (right). Interactive commands are mostly short-lived, while verifier executions operate at a much longer timescale, motivating separate treatment of the two execution classes in resource management.

O2: Dynamically varying memory demands.
While the intermittent nature of sandboxes commands can make overcommitting resources attractive, determining how aggressively to overcommit is nontrivial because memory demand is dynamic and depends on the tasks being executed by the agent.
Figure 4 (left) shows that a sandbox may initially consume little memory but rapidly increase its footprint when executing a memory-intensive command, such as installing dependencies.
Provisioning each sandbox for such peak demand wastes memory during most of its lifetime, whereas provisioning based on typical demand risks exhausting memory when multiple sandboxes experience overlapping increases in demand.
As shown in Figure 4 (right), increasing the concurrency limit initially reduces overall execution time. At higher concurrency, however, the available memory headroom becomes insufficient. Failures first occur during sandbox execution and can even occur during sandbox startup.

Figure 4: Dynamic sandbox memory demand and the effect of increasing concurrency. A sandbox’s memory footprint can change substantially during execution (left). Increasing the concurrency limit initially reduces execution time, but eventually exhausts available memory and causes OOM failures (right).

We also observe differences in memory usage between interactive and verification tasks. As shown in Figure 5, during the interactive phase, the memory demand is often very low, but during the verification phase, the memory demand is substantially higher and grows over time as the verification process progresses.

Figure 5: Memory demand of a sandbox can change substantially during execution, particularly from interactive commands that do not often request large amounts of memory, to verification commands that requires substantially more memory.

O3: Sandbox Capacity and Rollout Throughput.
Higher rollout concurrency can improve GPU utilization and thus end-to-end throughput, but also increases the number of active sandboxes and their CPU and memory demands. When the sandbox service is under-provisioned, contention delays command execution and verification, slowing the generation of new inference requests and the delivery of rewards to the trainer.
Figure 6 shows that increasing the number of CPU hosts, while keeping the GPU fleet fixed, improves the throughput of output tokens and thus end-to-end throughput under high concurrency, but the improvement diminishes as the number of hosts increases. This suggests that in a practical deployment, the number of CPU and memory resources need to be carefully provisioned in order to avoid stalling the expensive GPU resources and to maximize the overall throughput and resource efficiency.

Figure 6: Impact of number of CPU hosts on throughput and output tokens. Increasing the number of CPU hosts improves throughput and output tokens, but the improvement diminishes as the number of hosts increases. The effective cost increase is sub-linear as rollouts complete sooner without contention, GPUs and CPUs both stay active for less time.

Takeaway: Together, these observations highlight the importance of optimizing sandbox systems: more concurrent sandboxes can increase the GPU utilization and thus end-to-end training throughput, but choosing the right number of concurrent sandboxes is important to appropriately utilize CPU and memory resources. However, the memory and compute demand of sandboxes is dynamic and significantly varies between interactive and verification tasks, making it challenging to provision the right amount of resources for sandboxes.

### 4 SandWeaver System Design

To maximize RLVR training throughput per dollar, a sandbox service needs to keep the inference engine and the trainer (which both execute on GPU nodes) busy with as few CPU hosts as possible. While the inference engine decides how many rollouts are in flight, the sandbox service needs to determine how large its CPU fleet should be to serve this demand, and how much to overcommit its resources without adding latency or OOM failures that are visible to the inference engine and the trainer.
Since a sandbox occupies memory for as long as it is resident (including during long LLM-wait periods), memory limits how many sandboxes can fit on a host safely (§3).

We propose SandWeaver, a sandbox service that jointly manages sandbox admission, resource allocation, and worker auto-scaling for coding agent post-training. Our design exploits the distinct resource demands and execution characteristics of RLVR workloads to improve resource efficiency. Specifically, SandWeaver provisions CPU resources according to GPU-driven rollout concurrency, decouples latency-sensitive interactive execution from deferrable verification, and dynamically reserves memory based on sandbox execution stages. We first describe the system architecture, followed by the scheduling principles and mechanisms to coordinate resource management decisions.

#### 4.1 System Architecture

Figure 7: System architecture of SandWeaver. The inference engine generates concurrent agent rollouts, and each rollout requires an agent sandbox to execute. SandWeaver splits the agent sandbox into interactive and verification sandboxes, which it schedules separately (P1), reserves memory for each sandbox (P2), and dynamically sizes the sandbox fleet (P3).

Figure 7 shows the system architecture of SandWeaver. The Control Plane manages the scaling of the CPU fleet, coordinates the lifecycle of sandboxes, and tracks resource usage across CPU workers. SandWeaver executes each logical sandbox as two distinct physical sandboxes: an interactive sandbox where the agent interacts with the environment (e.g., git patches), and a verification sandbox that verifies completed rollouts and saves their rewards. SandWeaver is agnostic to the sandbox execution backend, supporting multiple implementations through adapters, see Appendix A for further implementation details.

#### 4.2 Scheduling Principles

Inspired by the insights from our characterization study (§3), we design the sandbox service scheduling policy around three principles and show where each executes in Figure 7.

P1: Decouple latency-sensitive interactive execution from deferrable verification (§4.3).
We leverage the insight that interactive commands lie on the rollout’s critical path and are often memory-light, while verification is memory- and compute-heavy, but can be deferred until the trainer is ready to consume the rewards. When a rollout submits its patch (we refer to this as the handoff), SandWeaver releases the memory of the interactive sandbox, applies the patch in a separate sandbox and schedules it for verification. This enables SandWeaver to 1) free memory for other rollouts immediately after the interactive phase ends, 2) load-balance verification across workers and minimize contention with other rollouts, and 3) deduplicate patches and skip empty ones. We call this Verification-as-a-Service (VaaS).

P2: Reserve memory according to demand at different stages (§4.4). A sandbox’s memory footprint depends on its phase (interactive vs. verification). An interactive sandbox starts with a small footprint and grows as the rollout installs dependencies and builds code, while a verification has a large memory footprint as it runs the test. Instead of wasting memory by imposing a static limit sized for the rollout’s peak memory requirement, SandWeaver learns online the memory requirements for the interactive and verification phases to determine safe overcommit ratios for CPU and memory resources.

P3: Provision CPU workers to support the inference engine’s concurrency (§4.5).
As discussed in §3, appropriately sizing the number of CPU workers is important for cost efficiency. Thus, in a scenario where users configure the inference engine of their RLVR deployment with a concurrency target of CC, SandWeaver automatically adjusts the number of CPU workers to ensure that the inference engine reaches its optimal throughput.

Algorithm 1 Scheduling in SandWeaver. Plan runs every planning interval; OnHandoff runs when a rollout ends; Admit runs whenever a request arrives or memory is freed.

Algorithm 1 shows how we integrate these principles into an end-to-end scheduling policy. Plan runs periodically to manage fleet-sizing (see §4.5). OnHandoff calls Verification-as-a-Service at the end of each rollout (see §4.3). Reserve determines memory overcommitment whenever a sandbox needs to be admitted (§4.4).

#### 4.3 Verification-as-a-Service

To realize the benefits of decoupling latency-sensitive interactive execution from deferrable verification, we have to tackle several challenges. First, the deadline for a verification task is not known when it is scheduled. Deferring a verification is safe only if it still finishes before the trainer consumes its group, but this deadline is set by the trainer: under asynchronous training it is the update at which the group exceeds the staleness bound, and under synchronous training it is the step barrier, which the step’s own groups determine Zhu et al. (2026). The verification’s duration is likewise not known when a task is scheduled until a sibling in the same group has finished.

Second, we need to anticipate the verification resource demand. If the verifiers start as soon as the patches arrive, they can take the memory that new rollouts might need, while verifiers started late risk missing their deadlines. The service therefore needs to know how many resources the verifiers will need before the handoffs happen, and then scale out the CPU fleet to accommodate them.

Third, rollouts and verifiers compete for the same memory with different urgency. Rollouts are on the GPU’s critical path, while a verification is due minutes later. A fixed priority either keeps the verifiers of nearly finished groups waiting behind a stream of new rollouts, or delays the rollouts and idles the GPU. Moreover, verifier sandboxes are typically more memory-intensive than interactive sandboxes, so small interactive sandboxes can repeatedly take the memory that a waiting verifier needs.

However, with the particular structure of RLVR workloads, we observe opportunities to address these challenges:

(1) The slack of a verification can be estimated. The trainer cannot use a reward before every rollout of the group is done, so a patch’s reward is needed when the slowest sibling’s reward is projected to arrive, but no later than the deadline of the group. We call this its need-by time (line 1). Siblings still interacting are projected to finish no earlier than the slowest rollout of the group that has already finished, or the fleet-wide 90th percentile of rollout durations if that is longer. A verification’s duration t^{t} is estimated as the 90th percentile of its group’s completed verifications, falling back to the fleet-wide percentile or a fixed prior. Its latest start is the need-by time minus t^{t}: until then, it can let rollouts go first. Both statistics are re-evaluated every planning interval, so errors are corrected as siblings finish and updates begin.

(2) The demand for verifiers can be anticipated. The outstanding work counts both handed-off verifications (with their remaining time) and the rollouts still interacting, each counted as one verification of length t^{t} due by its group’s deadline (line 1). SizePool turns this work into the number of verifiers that may run in parallel, and the tightest deadline sets it (line 1): if 20 minutes of verification are due in 5 minutes, four verifiers must run in parallel.

(3) Verifications can wait for rollouts, but only until their latest start. A verification only produces a reward, which is needed when the trainer consumes its group. Admit therefore orders the requests of rollouts and verifiers in one queue (line 1). A verification task whose latest start has passed goes first. Then requests of older weight versions are chosen as their groups go stale sooner and a group that misses its deadline wastes all of its rollouts. Within the same version, rollouts go before verifiers. Verification tasks are admitted only up to the SizePool limit. Finally, if the highest ranked request fits on no worker, the lower-ranked requests behind it are held in queue (line 1). Otherwise a large verification task could wait indefinitely while smaller interactive sandboxes take every slot that frees. The delay is typically short as queued requests makes Plan add workers.

#### 4.4 Memory Reservation

Every sandbox requests a default amount of memory for a given task. Reserving the requested amount of memory is often a waste, as sandboxes use far less memory for most of their lifetime. However, admitting a new sandbox based on current usage is unsafe, since sandbox memory used grows over time and many sandboxes may peak together (§3). Systems such as DSec carefully tune over-commit ratios offline across workloads Huang et al. (2026).
SandWeaver instead learns them online: it records each sandbox’s memory usage statistics over time by phase (interactive or verification), task, and age, and reserves what a similar sandbox is likely to use from its current age onwards. For a sandbox of task TT, it uses TT’s own profile (typically from earlier groups for the same repository, or from the sandbox’s siblings within the group). If TT has not been observed before, aggregate usage across all tasks for the phase is used, and if nothing as been observed yet, we allocate the requested memory. Each reservation adds a margin that shrinks as more sandboxes share a worker (Appendix B). A worker stops admitting sandboxes once it is approaching its memory limit. Combined with scaling, each worker can maintain high but safe memory overcommit ratios without risking an OOM.

#### 4.5 Fleet sizing and scaling

SandWeaver periodically (every 5 seconds) invokes Plan to determine the number of CPU workers needed to serve the inference engine’s rollout concurrency. It first identifies unmet demand, including queued sandbox requests and requests that have been placed but remain delayed beyond their expected start time (line 1). If such requests exist, SandWeaver scales out by adding workers to accommodate their combined memory reservations (line 1). SandWeaver scales out ahead of demand when memory is nearly fully reserved or CPU contention sustains, as long as the inference engine is not saturated (line 1). We detect if the inference engine is saturated by checking the number of waiting requests in the rollout service, which is a proxy for the GPU’s utilization.
Conversely, when the existing reservations can fit on fewer workers over a period, the planner drains unused workers to scale in and reduce consumption (line 1).

#### 4.6 Limitations and Future Work

SandWeaver’s scheduling policy has several limitations. First, it takes rollout concurrency as an input and assumes that it keeps inference near its throughput knee. Although SandWeaver introduces a simple feedback loop to adjust the concurrency, it may not be optimal and require manual tuning. Second, VaaS assumes that the artifact produced by the agent can be verified independently of the state in the interactive sandbox, which may not hold for other tasks. In principle, SandWeaver can fork the interactive sandbox for verification, but this introduces additional overhead that we have not evaluated. We plan to explore this in future work as a way to extend SandWeaver to other tasks that require stateful verification. Third, verification scheduling depends on estimation of the verification times and when the trainer consumes the rewards. Stragglers and provisioning delays can exhaust the predicted slack, and SandWeaver cannot guarantee that verification will complete before the trainer consumes the rewards. Furthermore, SandWeaver does not currently consider memory compression, hibernation, or other techniques in the policy to reduce memory usage, which we leave to future work. Finally, SandWeaver works best when the memory usage of sandboxes vary across their lifetime. If the memory usage is constant, then the memory reservation mechanisms SandWeaver introduces will not provide any benefit.

### 5 Evaluation

#### 5.1 Experimental Setup

Baselines. We compare SandWeaver to sandbox orchestration with Kubernetes (K8s). K8s Horizontal Pod Autoscaler (HPA) scales out sandoxes based on CPU and memory utilization, while its Vertical Pod Autoscaler (VPA) dynamically adjusts the size of sandboxes. We compare SandWeaver to a well-tuned K8s+VPA policy, which recommends the 90th percentile (P90) plus a 15% static safety margin Pramono et al. (2026); Karthikeyan et al. (2023).
We do not include naive static allocation as it is strictly worse than K8s+VPA as it will provision based on nominal peak demand, which is often much higher than the actual demand.
We also compare to AgentEnv KVCache.ai and Moonshot AI (2026), which does not include memory reservation and tries to admit as many sandboxes as possible using round-robin across workers with no CPU-side concurrency limit.

TestBed and Cluster Setup. We conduct our experiments on multiple AWS m5d.metal instances with 96 vCPU, 384 GiB of memory and 3.6 TB of SSD storage. The host runs Ubuntu 24.04. In order to exercise the auto-scaling policies, we divide the baremetal machines into smaller virtual workers, each with 8 vCPUs through cgroups Menage (2026). We use 8 GH200 GPUs for model inference, and 30 CPU workers for sandbox execution unless otherwise specified. We use Firecracker MicroVMs Agache et al. (2020) as the sandbox execution backend, and VeRL Sheng et al. (2025) and Uni-Agent Ding et al. (2026) as the RLVR framework, and vLLM Kwon et al. (2023) as the inference engine.

Workload. We evaluate SandWeaver using both synchronous and asynchronous RLVR workloads.
In addition to live rollout experiments, we also capture traces of RLVR training and replay them offline with a staleness bound of one step to eliminate the randomness of LLM inference, for fair comparison with baselines. We use SWEBench Pro Deng et al. (2025) as the training dataset throughout this section and show similar results on SWEBench Multilingual Yang et al. (2026) in Appendix C. We use VeRL and Uni-Agent as the training framework Sheng et al. (2025); Ding et al. (2026). We use a group size of 8, and a maximum concurrency of 16 concurrent groups (128 concurrent rollouts) unless otherwise specified.

Metrics. We report throughput (number of usable rollouts per minute), cost-efficiency (throughput per dollar of the entire fleet, including both GPU and CPU costs), and throughput per CPU dollar (throughput per dollar of the CPU workers only). A rollout is considered usable if it completes verification and receives a valid reward, regardless of whether its solution is correct.
We also measure the number of active LLM requests to understand how well we utilize the GPU fleet, as well as the number of CPU workers we use over time.

#### 5.2 Live Rollout Experiments

Asynchronous Rollouts. We first evaluate the performance of SandWeaver under live rollouts, with baseline scheduling policies, by running asynchronous RLVR rollouts on SWEBench-Pro Deng et al. (2025) dataset under different concurrency levels and 30 CPU workers in total.

Figure 8: Asynchronous SWEBench-Pro RLVR training.

Figure 8 shows the throughput (rollouts per minute), throughput per dollar of the entire fleet (including both GPU and CPU costs), and throughput per dollar of the CPU fleet (CPU cost only), using AgentEnv and SandWeaver with different scheduling policies, under a concurrency of 128 concurrent trajectories. SandWeaver achieves 16% higher throughput compared with AgentEnv using the entire 30 workers, and 54% higher throughput compared with using SandWeaver but with K8s + VPA baseline policy.
In addition, SandWeaver achieves 34% and 78% higher throughput per dollar on the entire fleet comparing to AgentEnv and K8s + VPA baseline policy, respectively. Such improvements are mainly due to the better GPU utilization (as shown by the number of LLM Requests) achieved by SandWeaver, which allows more rollouts to be executed concurrently. The better GPU utilization is enabled by the better CPU-side scheduling policy, which allows more sandboxes to be admitted and thus more rollouts to be executed concurrently. AgentEnv tries to admit all sandboxes, but risks running out of memory.

Synchronous Rollouts. In addition, we run the synchronous RLVR training jobs.
Figure 9 shows the same metrics as the asynchronous training jobs. In synchronous training, SandWeaver and the baselines have several long-tail rollouts that limit training throughput to a similar extent. However, our policy still achieves 16% higher throughput per dollar overall, and particularly improves cost-efficiency of the CPU fleet by finishing more interactive tasks in the early stage of the rollout, and scaling down the CPU fleet earlier.

Figure 9: Synchronous SWEBench Pro RLVR training.

We also sweep the maximum concurrency for AgentEnv to see if it achieves higher throughput when admitting more sandboxes. Counter-intuitively, we find the throughput and cost-efficiency drops when we increase the maximum concurrency from 128 rollouts to 256 rollouts, due to the increased GPU contention and KV cache pressure. This highlights the importance of our scheduling policy, which provisions and coordinates the CPU-side scaling with the GPU-side concurrency, to achieve better throughput and cost-efficiency.

#### 5.3 Trace Replay and Ablation Studies

In addition to online experiments, we also conduct trace replay experiments to eliminate the variance from online LLM inference.

End-to-End Replay.
Figure 10 shows the throughput per dollar of the entire fleet (including both GPU and CPU costs) when replaying the traces of asynchronous RLVR training, under different loads and hardware configurations. Overall, when the load is light or the memory capacity is high, the throughput per dollar of our system matches the baseline, which is expected since the baseline system can admit all sandboxes. However, when the load is heavy or the memory capacity is low, our system achieves 12% to 18% higher throughput per dollar compared with the baseline system, demonstrating the effectiveness of our proposed scheduling policy in improving cost-efficiency under resource-constrained scenarios.

Figure 10: Cost-efficiency comparison of the original AgentEnv system, SandWeaver with baseline scheduling policy, and SandWeaver with our proposed scheduling policy when replaying the traces of asynchronous RLVR training. We consider two worker sizes corresponding to CPU:memory ratios of c5d.metal and m5d.metal instances at 384 (1x) and 1,152 (3x) concurrent rollouts.

VaaS and Memory-Booking by Role.
We setup two additional scheduling policies to understand the effect of VaaS and memory-booking by role. The first policy, w/o memory-by-role does not book memory differently for verifiers and interactive commands. The second policy, w/o VaaS does not decouple verification from interactive commands, and instead runs verification in the same sandbox as the interactive commands. This policy also reserves memory for both verification and interactive phases, since they run in the same sandbox, but additionally, the sandbox is not released until both phases are complete, which lead to even less space for newly arriving sandboxes. We compare these two policies with a baseline policy, as well as our proposed policy. For this experiment and below, we use up to 10 workers for each policy and replay the same traces as before.

Figure 11: Throughput and cost-efficiency comparison of different scheduling policies when replaying the traces of asynchronous RLVR training.

Figure 11 shows the throughput and cost-efficiency of different scheduling policies. When removing memory-booking by different roles, the throughput and cost-efficiency drops by 26%. In this case, even if we enable verification-as-a-service, each sandboxes reserve a higher amount of memory, which leads to less sandboxes being able to run concurrently and thus lower throughput. When removing verification-as-a-service, the throughput and cost-efficiency drops even more, by 44%. In this case, each sandbox reserves memory for both interactive and verification phases, and the sandboxes are not released until both phases are complete, which blocks the admission of new sandboxes even more and thus leads to even lower throughput. This experiment shows that both verification-as-a-service and memory-booking by role are important for achieving high throughput and cost-efficiency in the sandbox system.

Comparison with managed sandbox offerings.
To ensure performance parity and derive a cost comparison of self-hosted VM offerings against cloud offerings, we replay our trace from §5.3 on Modal after pre-caching all images once for parity and validating replay parity via matching command outputs. We use on-demand AWS pricing for both AgentENV and SandWeaver for the underlying bare-metal instances, and use Modal Sandbox pricing for the trace replay. The results in Table §1 show that on average, each trial has similar cold start and tool call latencies, whereas the managed offering has ∼5× 5× the cost.

| System |
| Cost / |
| Cold start (s) |
| Tool call |
| trial ($) |
| p50 / p90 |
| p50 (s) |
| SandWeaver |
| 0.0040 |
| 0.51 / 1.08 |
| 0.04 |
| AgentENV |
| 0.0042 |
| 0.32 / 1.44 |
| 0.14 |
| Modal |
| 0.0205 |
| 1.83 / 1.84 |
| 1.60 |
Table 1: Cost and latency of SandWeaver, AgentENV, and Modal on the same RLVR trace with 384 concurrent rollouts (1 vCPU / 4 GiB sandboxes). Cold start is the time to create a sandbox once a worker is available. Tool call is the median latency over all recorded tool calls.

### 6 Related Work

Sandboxing and Isolated Code Execution. Sandboxes are widely deployed and studied in cloud and serverless computing: Firecracker Agache et al. (2020) provides lightweight, hardware-based isolation at low virtualization overhead, Catalyzer Du et al. (2020) and REAP Ustiugov et al. (2021) accelerate sandbox startup through on-demand restoration and forking and by recording and prefetching function working sets, and Medes Saxena et al. (2022) trades memory consumption against invocation latency by deduplicating sandbox state and jointly managing warm and deduplicated instances. Dandelion Kuchler et al. (2025) separates pure compute from communication functions to enable lightweight sandbox creation and adaptive CPU allocation, while Dirigent Cvetković et al. (2024) keeps persistence of recoverable state off the invocation critical path to handle orchestration overhead under high sandbox churn.

Sandbox for Agents. Recent work also studies the sandbox lifecycle for agentic workloads: Crab Wu et al. (2026) selects checkpoint granularity from each turn’s OS-visible effects and overlaps checkpointing with LLM generation, while DeltaBox Dong et al. (2026) pairs filesystem layering with process templates for efficient checkpointing and rollback. SpecBox Zhang et al. (2026b) predicts sandbox demand from streaming model output to overlap provisioning with inference, and AgentZip Li et al. (2026) compresses sandbox memory to reduce the footprint of high-fanout agent sandboxes. Building on these advances, SandWeaver jointly manages admission, CPU allocation, and memory residency for stateful RLVR sandboxes.

Agentic RL systems. Recent agentic RL systems embed isolated execution environments into multi-turn rollout pipelines: SkyRL-Agent Cao et al. (2025) dispatches trajectories asynchronously with tool integration, ProRL Agent Zhang et al. (2026a) decouples sandboxed rollout from training via rollout-as-a-service, and RollArt Gao et al. (2026b) disaggregates generation, environments, reward evaluation, and training across resource pools, identifying sandbox initialization and failures as major latency sources. RollPacker Gao et al. (2026a) mitigates long-tail rollouts via tail batching, overlapped reward evaluation, and adaptive timeouts, and ARL-Tangram Xiao et al. (2026) pools resources at action granularity with elastic CPU allocation, though it retains container memory throughout each trajectory. DistRS Zhu et al. (2026) provides rewards-as-a-service with history-based scaling for single-turn GPU kernel generation, while TV-Cache Kumar et al. (2026) deduplicates trajectories by cumulative state to save in-flight sandboxes and tool calls; neither reuses rewards nor short-circuits verification based on final trajectory state. HetRL He et al. (2026) targets heterogeneous GPU training. These systems orchestrate the RL pipeline and are orthogonal to our work, which manages the sandbox fleet itself by jointly adapting admission, CPU allocation, and memory residency to maximize usable rollout throughput.

### 7 Conclusion

We propose SandWeaver, a sandbox system that jointly manages admission, CPU allocation, and auto-scaling of stateful RLVR sandboxes. SandWeaver provisions CPU resources according to GPU-driven rollout demand, decouples latency-sensitive interactive execution from deferrable verification, and uses phase-aware memory reservations to improve resource utilization. By coordinating these decisions across the sandbox fleet, SandWeaver achieves 34% higher throughput per dollar compared to a state-of-the-art system.
