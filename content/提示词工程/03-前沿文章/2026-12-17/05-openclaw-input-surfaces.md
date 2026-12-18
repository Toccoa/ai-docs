# 05｜Agent 系统到底有多少张外部输入面：对 OpenClaw 的污点追踪

> **来源**：arXiv 2612.23098（Chijin Zhou 等 8 位） ｜ **发布**：2026-12-14 ｜ **作者**：Chijin Zhou 等
> **原文**：https://arxiv.org/abs/2612.23098
> **原文存档**：[原文/05-openclaw-input-surfaces.md](原文/05-openclaw-input-surfaces.md)
> **翻译方式**：精译（略去：第 II 节背景综述、第 IX 节讨论的展开论述；第 IV-B 节算法细节与第 VI 节重复段落作了合并压缩）
> **挂接知识点**：P7-01、P7-02、P7-05、P2-04、P8-02

## 为什么今天读这篇

我们习惯把 Agent 的「输入」想成用户那条消息，但这篇对 OpenClaw 的污点分析说：真正被模型读到的上下文里，用户文本只占 0.24%–1.10%，其余 97.84%–99.21% 来自配置、扩展、工具返回的观察与外部内容。全代码库 26,268 个函数里查出 181 个能到达语义汇点的污点源函数，归为八类输入面，其中五类直通「执行控制」——这些路径根本不出现在提示词文本里。风险也不是均匀铺开的：源—汇路径上排名前 20% 的函数占了 85.67% 的缺陷修复提交，已分类的 CVE 里有 63.22% 落在用户交互与网络控制。装配上下文的人读完能立刻改三件事：别只给用户消息做隔离，把配置、扩展、工具返回、持久化状态一起算进注入面；给「会改变控制流」的输入（唤醒钩子、网关心跳、记忆刷新）单独建一张检查清单；按这篇的方法追问「我这段输入是从哪条软件路径进来的、有没有守卫」。同一套方法在 Agent-TARS 上复现了主要结论，不是 OpenClaw 的孤例。

## 三句话摘要

1. 论文用能感知回调的跨过程污点分析扫描 OpenClaw 全代码库（26,268 个函数），识别出 181 个能到达「初始任务输入 / 推理状态 / 执行控制」三类语义汇点的污点源函数，归并为八类外部输入面：用户交互、网络控制、外部内容、配置、扩展、持久化状态、自动触发、运行时观察；其中五类能到达执行控制汇点。
2. 在 23 个 PinchBench 任务与 7 个自建 CustomBench 任务、四个模型、三次重复的实测里，端到端用户交互只占提示词可见上下文的 0.24%–1.10%，其余 97.84%–99.21% 由配置、扩展、工具返回与外部内容提供；执行控制事件则有 88.16%–92.33% 由扩展贡献。
3. 风险与防护都不均匀：源—汇路径上前 20% 的函数占 85.67% 的缺陷修复提交与 75.70% 的代码更新；194 个已披露 CVE 中 174 个可归入八类输入面，其中 63.22% 集中在用户交互与网络控制；防护以 20 个以上零散的局部机制存在，缺乏统一的安全模型。

## 译文

### 摘要

Agent 系统允许用户用自然语言说明目标、由系统跨工具与应用与资源进行规划与行动，正在重塑人机交互。也正因如此，它们获得了真实的权限，也就相应地带来了真实的安全风险。先前工作研究了提示词注入、工具滥用、过度自主等威胁，也探索了访问控制与执行隔离等防御。然而，这些理解大多仍以交互边界为中心，对于不可信的外部输入如何在真实的 Agent 软件中被纳入、又如何变得有效，仍缺乏探究。本文以 OpenClaw 这一代表性 Agent 系统为对象，通过追踪受外部控制或受外部影响的数据如何到达与 Agent 相关的语义汇点，研究外部输入风险。我们设计了一套污点引导的工作流：为 Agent 执行识别语义汇点类别，用定制的跨过程污点分析恢复源到汇的路径，并追踪所发现的输入面在真实运行中如何被用到。研究表明，OpenClaw 暴露的外部输入面比以提示词为中心的视角所设想的更广；这些输入面在执行过程中的贡献并不均衡；与风险相关的路径和防护覆盖的分布也不均匀。更一般地，通过展示不可信输入如何在塑造模型可见上下文、运行时状态或执行控制之前沿着具体的软件路径传播，我们的结果凸显了从立足实现的软件工程视角看待 Agent 安全的必要性。

**索引词**：Agent 系统、污点分析、外部输入面、提示词注入、软件安全。

### I 引言

Agent 系统正日益成为传统应用与操作系统之上的一层交互界面，把人机交互从「执行命令」推向「实现意图」[1, 2]：用户不再规定如何操作软件，而越来越多地说明想要达成什么，系统则跨工具、应用与资源规划并行动来交付结果 [2, 3]。OpenClaw 是个人计算中这种新兴「Agent 层」的代表——基于聊天的界面、跨通信渠道协调、调用有真实效果的工具（文件系统访问、shell 执行）[4]。随着 Agent 获得真实权限，它们也相应引入真实的安全风险：到 2026 年 3 月，OpenClaw 进入公开使用后不久，官方记录的 OpenClaw 相关 CVE 已有数百个 [5]，显示受攻击面分布很广。

**威胁分析中的空白。** 先前工作已开始刻画 Agent 系统中的提示词注入 [6, 7, 8]、工具滥用 [9, 10] 与过度自主 [11, 12]，但往往采取交互边界或「以 I/O 为中心」的视角，把 Agent 视为一个「决策—行动」策略，以其外部输入如何影响可观测结果来评价安全性。这类工作自有价值，却留下一个问题尚未充分探究：输入在真实的 Agent 软件内部究竟如何被纳入、转换并作用于系统。实践中，像 OpenClaw 这样的系统不是单一的「提示词到动作」映射，而是多个组件的编排：从多渠道摄入信息、维护不断演化的运行时状态，并通过软件逻辑协调推理与工具执行 [1, 13]。理解其安全，需要越出边界层交互，说明不可信输入如何在实现内部变得有效。

**防御的前提。** 另一条工作线把访问控制与执行隔离用作使用工具的 Agent 的防御 [14, 15]。它们之所以重要，是因为限制了对敏感资源的访问、约束了危险操作；但要想部署得当，就必须理解风险在系统内部实际如何产生：防护应放在哪里、哪些交互应被中介、哪些操作需要更严格的控制。有害后果并不只来自强大工具的存在，而来自不可信的外部输入被执行链路携带、并最终塑造了有特权的行为 [16, 15]。没有立足实现的视角，基于隔离的防御很难有原则且有效地部署。

**软件层面的执行抽象。** 本质上，Agent 系统是一叠软件组件，其行为可建模为在变化状态上的程序执行，因此 Agent 执行可抽象为三个相连的阶段：① 感知，接收消息或工具输出等外部信息；② 推理，由 LLM 及周边编排逻辑把信息转化为中间状态与决策；③ 行动，通过工具调用、操作系统命令或其他对外可见的操作实现效果。这个抽象把不可信输入类比为「从函数入口经函数体流向有副作用出口」的数据，从而启发了一种信息流视角的分析。

**污点引导的视角。** 我们因此以 OpenClaw 为代表性 Agent 系统，用污点分析的透镜研究其外部输入面。污点分析追踪源自不可信来源的数据如何在程序中传播、是否到达安全关键的使用点 [17, 18]，它提供了一条立足实现的路径，从「Agent 输入」这一交互层视角走到真实 Agent 系统中的具体源—汇路径。与主要关注「对抗性提示词能否改变输出」的先前工作不同，我们追问：外部输入在代码库的何处产生、如何与 Agent 行为相关、又如何与维护、漏洞和防护证据发生联系。

**研究与发现。** 我们的工作流回答三个问题：先通过定义语义汇点识别外部输入面——这些汇点刻画数据如何在初始任务输入、后续推理状态或执行控制中与 Agent 相关——并用能感知回调的跨过程污点分析发现源—汇路径、把源归并成系统分类；再借污点路径引导的插桩执行真实任务，测量哪些输入面被激活及其在不同阶段贡献的提示词可见暴露与执行控制活动；最后用找出的路径考察实现层的风险集中在哪里、防护如何分布。由此得到三项主要发现：

- OpenClaw 暴露的外部输入面比边界层视角所设想的更广：分析识别出 181 个到达语义汇点的污点源函数，归并为八类输入面，横跨用户提供的请求、运行时渠道与内部执行机制；其中五类到达执行控制汇点——这类汇点在以提示词为中心的分析中常被忽视。
- 这些输入面的贡献并不相等：经过三次重复，终端用户交互只占提示词可见上下文平均份额的 0.24%–1.10%，而配置、扩展、工具返回的观察与外部内容合计占 97.84%–99.21%。
- 风险相关路径与防护机制分布不均：源—汇路径上排名前 20% 的函数占了 85.67% 的缺陷修复提交，输入面相关 CVE 中有 63.22% 落在用户交互与网络控制。

更广泛地说，我们的目标不只是编目 OpenClaw 特有的风险，还要为 Agent 安全主张一种软件工程视角：Agent 威胁常被放在提示词、策略或基准结果的层面讨论，但 Agent 终究是作为软件系统实现的，其风险由具体的代码路径、回调机制与运行时状态转换承载。概念上，本文引入一种立足实现的外部输入风险观——受外部影响的输入经由具体软件路径到达初始任务输入、推理状态或执行控制时才与安全相关；方法上，提出一条「定义语义汇点—能感知回调的污点分析—污点路径引导插桩」的工作流；实证上，把该工作流用于 OpenClaw，得到八类输入面、181 个污点源函数与 316 条候选源—汇路径，并把运行时行为、CVE、缺陷修复历史与内置防护映射到这些路径上，进而把工作流用于 Agent-TARS [19]，表明这些发现可以超出 OpenClaw。

### II 背景（节略）

Agent 系统是围绕大语言模型构建的软件栈，它解释用户意图并跨外部工具、应用与系统资源行动 [1, 2, 3, 4]。现代系统通常把语言推理、软件编排与环境交互相结合 [1, 13, 20]：界面接收任务请求与后续交互，LLM 与编排逻辑解释上下文、分发工具调用、协调多步执行 [2, 1, 22, 23]，外部工具与服务则让 Agent 既能观察环境又能产生真实效果 [20, 24, 22]；OpenClaw 正是这种带有聊天界面、LLM 推理与编排、并支持通信渠道与特权操作的组合 [4]。执行过程通常分为感知、推理、行动三阶段 [1, 22]：感知接收用户请求以及执行中遇到的文件、网页、消息、环境反馈与工具输出 [13, 2, 22]，推理更新中间状态、生成计划、选择工具 [22, 21, 23]，行动把决策转化为工具调用、命令、文件修改等外部可见效果 [1, 2, 4]。

污点分析则以源、传播、汇建模程序 [17, 18, 25]：源标记不可信数据进入系统的位置，汇标记它变得与安全相关的位置，源—汇路径刻画外部输入影响安全关键行为的潜在路线。在复杂软件中，仅识别这些点还不够，还要建模污点如何被解释 [26, 27, 28]——数据可能先进入中间状态、影响后续决策，或塑造副作用发生的条件；实现里的跨过程流、回调、框架抽象、间接状态更新与组件边界也不被通用定义覆盖，所以污点分析需按目标系统语义定制 [27, 26, 29, 28]。对 Agent 系统尤其如此：外部输入不只在直接到达最终动作时生效，也常先被纳入中间上下文、运行时状态或执行控制。

*图 1：总体研究工作流。先用污点分析发现 OpenClaw 的外部输入面（RQ1）；再基于污点路径，通过真实任务执行研究各输入面的传播与贡献（RQ2）；最后分析这些路径上的缺陷与防护机制，审视内置防御（RQ3）。*

### III 动机与研究问题

Agent 系统中的外部输入不能被理解为单一的边界对象：OpenClaw 这样的系统是分阶段、有状态的软件栈，外部信息可能在感知、推理、行动之间被接收、转换、存储和再次引入。因此，一个输入是否与安全相关，不仅取决于它从何处进入系统，还取决于它在执行中何处变得与 Agent 相关、如何影响后续行为。研究它涉及三个挑战。第一，实现层的入口并不能干净地映射到研究层的输入面：相似的输入可能散布在不同平台、子系统或处理器中，一个输入又可能同时出现在初始模型可见输入、后续推理上下文，或只影响执行控制而不进入提示词文本。第二，仅有静态可达性不能说明实际重要性：一条源—汇路径可能存在于代码库，但在真实执行中可能频繁也可能罕见、直接也可能间接、可见于提示词也可能偏向控制；许多运行时效果在最终提示词被观察到之前已经过合并或转换。第三，风险与防护都分布在整个实现之中：有些路径集中了修改、缺陷修复与安全相关性，而防护可能表现为局部校验、守卫与隔离检查，而非单一防御。

因此，本研究回答以下研究问题（RQ）：

- RQ1：OpenClaw 中存在哪些外部输入面，它们如何与 Agent 行为相关？
- RQ2：这些输入面在真实运行中如何贡献于 OpenClaw 的执行？
- RQ3：与这些输入面相关的风险如何分布，又如何被 OpenClaw 的防护机制覆盖？

**威胁模型。** 假设对手能控制某个特定角色可获得的输入：用户、发布者与工具提供者可以分别通过消息、外部内容与工具结果影响模型读到什么；先前的用户与工具可以塑造持久化状态；运营者与扩展作者可以通过配置与插件影响提示词与执行；网关客户端可以请求运行，运营者可以调度它们。

### IV 研究工作流

工作流有三步：外部输入面发现、传播与贡献分析、风险与防护分析。我们把「输入面风险」定义为受外部控制或受外部影响的数据在实现层面上的安全相关性，即它们能够到达 Agent 执行的语义：外部数据在到达三类汇点之一时变得与风险相关——初始任务输入、推理状态、执行控制。这个定义有意区别于可利用性：一条识别出的源—汇路径并不证明攻击者在所有条件下都能利用系统，但它指出了一条外部输入影响 Agent 行为的具体路线。

#### IV-A 外部输入面发现

发现分三步：定义外部输入能影响 OpenClaw 行为的语义汇点；用污点分析识别外部输入源并恢复它们到这些汇点的路径；由专家审查路径、按输入角色对源分类，分类标签用于后续分析。

**污点汇点的语义模型。** 有状态 Agent 的标准模型区分表示可用信息的内部状态与选择动作的决策过程，新的感知更新状态并影响后续决策 [30, 31]。据此，我们区分影响推理所用信息的输入与影响执行控制决策的输入，并把初始推理上下文的构造与执行中的更新分开，得到三类汇点：(1) 初始任务输入汇点，外部数据在任务或轮次开始时成为模型可见输入一部分的程序点；(2) 推理状态汇点，外部数据进入后续执行上下文的程序点，例如经工具结果、浏览器观察或其他运行时信号影响后续模型调用；(3) 执行控制汇点，外部数据直接影响 Agent 控制流的程序点，包括路由、唤醒行为以及记忆刷新或压缩决策。我们在 OpenClaw 代码库中标注相应函数作为具体汇点；这三类把第 I 节的「感知/推理/行动」视角接到具体程序点——感知到的输入供应初始或后续推理上下文，执行控制汇点决定运行与动作何时、如何推进。据我们所知，它们合起来覆盖了外部输入影响 Agent 执行的全部方式：改变其推理上下文或执行控制。

**用于输入面发现的污点分析。** 我们实现了一个函数级跨过程污点分析。它使用两点格（untainted ⊑ tainted）与手工标注的汇点函数，自动报告源函数、间接调用候选与源—汇路径。由于许多相关流经回调机制传递，我们用 ts-morph [32] 收集函数及其他可调用单元、解析本地调用目标、识别回调注册点，并把它们与传播图中的已注册处理函数相连：例如函数被传给 app.post(...) 或 ws.on(...) 这类注册点，或注册到 reply、tool、wake、gateway、monitor 分发器时，已注册处理函数被视为可能的间接被调者。每个函数的摘要记录污点能否从参数或源表达式流向语义汇点、能否经返回值传播、参数是否被当作回调调用。分析在读取或物化入口数据的表达式处播种污点，依据文件位置、文本模式以及参数或表达式名称而非函数名，并让污点经由局部数据移动、实参、返回值、对象/属性访问、字符串构造、已解析调用与上述回调边传播；得到的路径是保守的函数级解释，不是字段敏感或路径敏感的轨迹（源播种规则见原文附录 B）。摘要迭代传播并精化到不动点 [33, 34]；收敛后报告包含可到达语义汇点的外部输入读取或物化表达式的函数，并恢复相应路径。之后由两位非作者专家独立审查路径并按输入语义角色分类（附录 A 给出分类标准、标注协议、验证过程与一致性统计）。

#### IV-B 传播与贡献分析

我们用发现的源—汇路径引导运行时插桩、收集基准轨迹并测量贡献。只检查最终提示词不充分，因为有些输入效果在提示词组装前已被合并，另一些只影响执行控制。我们在关键传播点插桩：外部输入被物化为提示词内容的点、通过推理状态重新进入后续模型调用的点，以及影响执行控制逻辑的点；对每次任务运行维护一条贯穿异步执行的任务级轨迹，在这些点触发时追加记录。贡献用三种方式量化：第一次模型调用的提示词份额衡量初始任务输入；后续模型调用的提示词份额衡量推理状态；执行控制则记录带标签的执行控制事件，包括配置驱动的回复分发、扩展触发的工具使用与分发器调用、钩子与唤醒分发、网关钩子处理、心跳触发的运行以及记忆刷新激活。

**运行期收集。** 我们使用 23 个 PinchBench 任务 [35]（覆盖邮件助理、文件操作、市场调研等日常负载）与 CustomBench（为本研究构造的七个任务，覆盖钩子触发的唤醒与记忆刷新控制等未被 PinchBench 触及的路径族）。七个任务中，两个通过钩子与唤醒机制触发运行；一个在一个会话中存储事实、再在全新会话中取回；一个在同一会话中反复追加笔记以制造转录增长与记忆管理；两个需要网络搜索/抓取或直接浏览器交互；最后一个在发送另一条消息以触发记忆刷新前，先扩充共享主会话的转录。明确需要状态的任务保留状态；钩子任务使用了清单 1 中的网络控制 → 执行控制路径。静态分析与运行时实验都使用 OpenClaw 提交 c79c4ff，模型为 Qwen3.5-Plus [36]、Gemini-3-Flash [37]、GLM-5 [38] 与 Kimi-K2.5 [39]，每项任务每个模型运行三次（细节见附录 B）。指标上，提示词份额衡量模型可见暴露，执行控制事件计数衡量控制流活动，两者都不直接衡量可利用性、攻击影响或防御有效性；工作负载份额是求和后的估计 token 之比，而非任务百分比的未加权平均，表报三次重复的均值与样本标准差。

**工作示例。** 我们以一个唤醒钩子为例：算法 1 中 T[x] 记录表达式 x 携带的污点 token，摘要 S[f] 有 return、sinks、callbacks 三个字段；map（如 map({p\_{0}})）用实际参数 token 替换形式参数 token，EmptySummary 初始化空摘要并记录回调下标，SeedTaint 初始化参数 token 并为被 R 匹配的源表达式播种污点。逐行过程不再展开：调用处把形参 token 映射到实参污点并传递被调者的返回与汇点结果，加入回调边，记录到达汇点的污点并沿赋值传播，循环到摘要不再变化，最后恢复源—汇路径。清单 1 是一条恢复出的唤醒钩子路径（不影响传播的鉴权与错误处理略去），标记 [S]、[T1]、[T2]、[K] 分别对应源播种、局部转移、跨过程返回转移与汇点匹配。在 [S] 处，处理函数满足网络控制源规则（文件在 src/gateway/ 下，用 readJsonBody 物化请求数据），于是读表达式得到源 token q；[T1] 把 q 经 body.value 传播到 payload；[T2] 处 normalizeWakePayload 的摘要记录了对第一个参数的返回依赖，q 到达 normalized.value；[K] 处 MatchSink 记录 q 到达带标签的 dispatchWakeHook 执行控制汇点，分析器报告源—汇路径。该函数成为执行控制汇点，是因为它把传入文本作为系统事件排队并可能请求立即心跳；在运行时研究中，我们对入口与唤醒分发位置插桩，CustomBench 调用唤醒钩子时采集的轨迹用于检查由此产生的控制活动。

#### IV-C 风险与防护分析

对 RQ3，我们从三个角度分析路径。第一，研究路径上代码的维护与缺陷修复历史：重建函数修改历史，把提交映射到拉取请求并分为缺陷修复与非缺陷修复，得到更新次数、唯一提交数、路径相关拉取请求与缺陷修复集中度等指标。第二，收集公开发布的 CVE，按输入面分类法人工分类，并检查所描述的脆弱组件或数据/控制流是否对应某条已识别的源—汇路径。第三，人工审查路径，识别应用于外部输入处理的守卫、限制与校验逻辑；我们分析防护覆盖而非防护有效性，检查内置守卫、校验器、授权检查、隔离机制与审计是否布置在风险相关路径上，防护很少集中，许多是输入面或汇点附近的局部守卫。

### V 结果

#### V-A 外部输入面

整个 OpenClaw 代码库共检查 26,268 个函数及其他可调用单元，识别出 181 个能到达至少一个语义汇点的污点源函数，归并为八类外部输入面：**用户交互**（用户通过消息与命令接口直接提供的消息或命令载荷）、**网络控制**（经网络网关接口接收、可到达 Agent 运行时的控制请求）、**外部内容**（经浏览器访问的链接、媒体或网络资源内容）、**配置**（塑造提示词构造或执行行为的系统级与运行时级指引）、**扩展**（技能、插件、扩展或特定应用集成逻辑引入的输入）、**持久化状态**（跨轮次复用或在运行时管理中被查阅的状态）、**自动触发**（无需显式用户请求即可唤醒或启动 Agent 的输入）、**运行时观察**（执行期间产生、作为运行期返回结果回到 Agent 的输入）。表 I 给出各类的代表性例子，表 II 是输入面/汇点矩阵——勾号表示当前分析为该组合识别出至少一条保守的源—汇路径，「–」表示没有观察到路径。这些反复出现且可区分的源—汇关系表明分类反映了 OpenClaw 外部输入空间中有意义的结构。

*表 I：研究中使用的外部输入面分类法。*

```
Category | Taint Source Examples
User Interaction | Discord messages, Telegram message contexts, native command arguments
Network Control | Gateway hook requests, gateway HTTP control requests, authenticated remote control requests
External Content | Link-understanding input, media-understanding input, browser-fetched web content
Configuration | System-prompt material, runtime capability hints, config-driven dispatch settings
Extensions | Skills prompt material, plugin or extension handlers, app-specific monitor handlers
Persistent State | Session-system events, session-log snapshots, persisted reply state, memory-flush snapshots
Automated Triggers | Wake hooks, heartbeat-triggered runs, scheduled runs, agent-hook runs, cron-isolated runs
Runtime Observations | Directory-listing results, file-read content, image-read results
```

*表 II：污点分析中观察到的外部输入面到语义汇点的关系。*

```
Input Surface | Initial Task Input | Reasoning State | Execution Control
User Interaction | \checkmark | \checkmark | –
Network Control | – | – | \checkmark
External Content | – | \checkmark | –
Configuration | \checkmark | \checkmark | \checkmark
Extensions | \checkmark | \checkmark | \checkmark
Persistent State | \checkmark | \checkmark | \checkmark
Automated Triggers | \checkmark | \checkmark | \checkmark
Runtime Observations | – | \checkmark | –
```

**输入面。** 矩阵显示 OpenClaw 的外部输入分布在多个语义不同的执行阶段，而不是集中于单个提示词边界：用户交互、配置、扩展、持久化状态与自动触发都能到达初始任务输入汇点，塑造运行开始时模型可见的上下文；配置、用户交互、外部内容、扩展、持久化状态、自动触发与运行时观察都能到达推理状态汇点，说明外部信息在执行开始后仍可能相关；相比之下，网络控制在当前分析中只在执行控制汇点被观察到，提示其主要作用是调节调用与分发，而非直接贡献文本内容。因此，外部输入不限于提示词内容，也会影响 Agent 的控制流。

**发现 1**：OpenClaw 受八种不同的外部输入面影响，它们横跨执行的多个阶段；其中五类能到达执行控制汇点，而这在以提示词为中心的分析中常被忽视。

**传播概览。** 一条污点路径是静态识别出的函数级源—汇传播链：从读取或物化外部输入的函数开始，沿跨过程传播，终止于某个语义汇点；它是对「某输入面如何影响 Agent」的保守解释，而非语句级路径或完整运行轨迹。按此定义，316 条候选污点路径中有 130 条（41.14%）涉及间接调用，说明很大一部分输入传播并不只沿直接的调用链。下面按三类汇点给出代表性路径。

- **通向初始任务输入**：用户交互的入站监控与消息处理流向 finalizeInboundContext，在推理前把消息平台内容与交互上下文（Telegram/Discord/飞书）组装成任务输入；配置与扩展经 runEmbeddedAttempt、resolveSkillsPromptForRun 等函数汇入系统提示词组装；唤醒或心跳驱动的运行在首次模型调用前注入触发器特有的提示词材料（自动触发）；持久化状态经 runPreparedReply 在任务开始时重新引入已存储会话状态。
- **通向推理状态**：外部内容的浏览器凭证/配置更新逻辑到达 fetchBrowserJson 处的工具观察桥，在执行期间捕捉抓取到的内容；运行时观察经 pi-tools.read.ts::execute 与记忆刷新、文件读取逻辑传播到同一桥，表明工具输出被显式路由回模型可见上下文而非仅作副作用；配置也通过嵌入式 runner 周围的重新注入到达推理状态汇点，用户交互与自动触发则通过后续轮次与保留的提示词状态继续存在。这些路径还因扩展状态经 ensureSkillSnapshot 重新注入、持久化状态经 drainFormattedSystemEvents 重新注入而延伸。
- **通向执行控制**：网络控制的污点到达 server-http.ts 中网关侧的钩子桥，一个 HTTP 请求在那里决定是否把钩子触发的运行桥接进 Agent；配置经 dispatchReplyFromConfig 到达渠道级分发；扩展经监视处理与消息投递逻辑最终调用 dispatchReplyWithDispatcher；持久化状态经 readSessionLogSnapshot 到达记忆刷新控制；自动触发经 dispatchWakeHook 到达钩子分发，表明唤醒信号可以在不贡献模型可见输入的情况下启动执行。

**发现 2**：许多输入面通过隐式的源—汇传播影响 Agent，而不是显式组装成可见的输入结构；316 条已识别污点路径中有 130 条（41.14%）涉及间接调用，说明没有系统的污点分析，这些影响很难被捕捉。

**分析验证。** 全部 316 条报告的路径按函数级汇点语义都被判定为有效。在随机选取的十个模块中，分析器恢复了 38 条人工识别的源—汇关系中的 35 条，漏掉 3 条，关系召回率为 92.11%，假阴性率为 7.89%（附录 A 给出检查协议、评分者间一致性与真值构造）。

*表 III：对 OpenClaw 的污点分析验证。*

```
Metric | Result
Inspection of reported paths
Reported paths checked | 316
Valid paths | 316
Path precision | 100.00%
Manual ground truth in ten randomly selected modules
Ground-truth source–sink relations | 38
Relations recovered | 35
Relation recall | 92.11%
```

#### V-B 运行期贡献

表 IV 与表 V 分别报告提示词份额与执行控制事件总数在工作负载层面的均值 ± 样本标准差。

*表 IV：三次基准重复下 OpenClaw 中各输入面的提示词贡献（均值 ± SD，%）。*

```
Model | Workload/Stage | UI | Cfg. | Ext. | Obs. | Cnt. | Pers. | Auto.
Qwen3.5-Plus | Pinch / Init. | 0.91{\scriptstyle\pm 0.01} | 68.75{\scriptstyle\pm 0.14} | 30.34{\scriptstyle\pm 0.14} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.01{\scriptstyle\pm 0.08} | 53.28{\scriptstyle\pm 0.05} | 23.25{\scriptstyle\pm 0.09} | 20.08{\scriptstyle\pm 0.06} | 2.37{\scriptstyle\pm 0.19} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 0.25{\scriptstyle\pm 0.02} | 68.15{\scriptstyle\pm 2.80} | 29.71{\scriptstyle\pm 2.94} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.47{\scriptstyle\pm 0.03} | 1.43{\scriptstyle\pm 0.18}
 | Custom / Reason. | 0.45{\scriptstyle\pm 0.02} | 56.34{\scriptstyle\pm 0.80} | 24.50{\scriptstyle\pm 1.85} | 1.53{\scriptstyle\pm 0.03} | 16.37{\scriptstyle\pm 1.52} | 0.20{\scriptstyle\pm 0.03} | 0.61{\scriptstyle\pm 0.08}
Gemini-3-Flash | Pinch / Init. | 1.01{\scriptstyle\pm 0.12} | 68.85{\scriptstyle\pm 0.21} | 30.14{\scriptstyle\pm 0.28} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 0.92{\scriptstyle\pm 0.04} | 42.65{\scriptstyle\pm 3.94} | 18.54{\scriptstyle\pm 0.29} | 27.60{\scriptstyle\pm 4.60} | 10.29{\scriptstyle\pm 1.06} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 0.24{\scriptstyle\pm 0.01} | 66.93{\scriptstyle\pm 2.70} | 31.22{\scriptstyle\pm 2.79} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.42{\scriptstyle\pm 0.02} | 1.19{\scriptstyle\pm 0.14}
 | Custom / Reason. | 0.39{\scriptstyle\pm 0.04} | 65.04{\scriptstyle\pm 3.15} | 23.86{\scriptstyle\pm 3.20} | 0.05{\scriptstyle\pm 0.01} | 9.29{\scriptstyle\pm 0.95} | 0.47{\scriptstyle\pm 0.02} | 0.90{\scriptstyle\pm 0.03}
GLM-5 | Pinch / Init. | 0.95{\scriptstyle\pm 0.03} | 69.26{\scriptstyle\pm 0.86} | 29.79{\scriptstyle\pm 0.88} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.02{\scriptstyle\pm 0.06} | 44.63{\scriptstyle\pm 2.16} | 19.52{\scriptstyle\pm 1.51} | 29.40{\scriptstyle\pm 1.19} | 5.42{\scriptstyle\pm 0.49} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 0.26{\scriptstyle\pm 0.02} | 68.31{\scriptstyle\pm 1.02} | 29.53{\scriptstyle\pm 1.10} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.48{\scriptstyle\pm 0.04} | 1.42{\scriptstyle\pm 0.12}
 | Custom / Reason. | 0.39{\scriptstyle\pm 0.02} | 50.27{\scriptstyle\pm 2.47} | 24.25{\scriptstyle\pm 1.31} | 1.99{\scriptstyle\pm 0.14} | 22.41{\scriptstyle\pm 2.36} | 0.13{\scriptstyle\pm 0.02} | 0.56{\scriptstyle\pm 0.01}
Kimi-K2.5 | Pinch / Init. | 0.96{\scriptstyle\pm 0.05} | 68.41{\scriptstyle\pm 0.60} | 30.63{\scriptstyle\pm 0.61} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.10{\scriptstyle\pm 0.07} | 58.01{\scriptstyle\pm 3.16} | 21.79{\scriptstyle\pm 2.23} | 13.63{\scriptstyle\pm 0.40} | 5.46{\scriptstyle\pm 0.66} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 0.26{\scriptstyle\pm 0.01} | 69.40{\scriptstyle\pm 2.10} | 28.48{\scriptstyle\pm 2.21} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.44{\scriptstyle\pm 0.04} | 1.42{\scriptstyle\pm 0.11}
 | Custom / Reason. | 0.64{\scriptstyle\pm 0.05} | 60.08{\scriptstyle\pm 3.63} | 22.94{\scriptstyle\pm 3.46} | 0.42{\scriptstyle\pm 0.02} | 15.78{\scriptstyle\pm 1.02} | 0.03{\scriptstyle\pm 0.00} | 0.12{\scriptstyle\pm 0.01}
```

*图 2：第一次 Qwen3.5-Plus 重复中的任务级提示词贡献（作示意运行展示）。CustomBench 任务在横轴上以 * 标记。*

**初始任务输入的贡献。** 在任务入口，提示词可见上下文由配置与扩展主导，用户交互只贡献很小一部分。这一模式在 Qwen3.5-Plus、Gemini-3-Flash、GLM-5 与 Kimi-K2.5 上、在 PinchBench 与 CustomBench 上都几乎相同，原因在于结构而非模型：推理开始前，OpenClaw 已组装大量系统级指引、能力描述与扩展提供的提示词材料；同时我们的数据集任务描述本身很短，平均每个任务 60.70 个词（不含额外 PDF 文件与网页内容）。因此终端用户的输入只占初始输入的一小部分。

**推理状态的贡献。** 执行开始后，后续模型调用仍保留配置与扩展的大份额，但贡献画像明显变宽：四个模型在 PinchBench 上呈现相同的阶段转换——推理不再只由初始提示词解释，OpenClaw 越来越多地吸收工具返回的观察与外部检索的内容。Agent 一旦开始行动，运行时反馈就成为额外的输入渠道，补充执行前上下文；用户交互仍是较小的直接推理状态渠道，而运行时观察与外部内容变得显著得多。GLM-5 与 Gemini-3-Flash 分别把更大份额分给运行时观察与外部内容，使这一转变尤其明显，但整体转变在模型间稳定；CustomBench 中同一模式持续存在，只是浏览器与网络驱动的重新注入幅度因模型而异。

**发现 3**：用户交互消息在 OpenClaw 中只有有限的直接提示词可见影响。在 PinchBench 上，三次重复的均值份额显示，配置与扩展合计占初始任务输入上下文的 98.99%–99.09%，而配置、扩展、运行时观察与外部内容合计占后续推理上下文的 98.90%–99.08%。

**执行控制的贡献。** 执行控制贡献由每个工作负载内各输入面所影响的执行控制事件总数衡量。表 II 按输入源对路径分组，表 V 按任务轨迹中的标签统计事件。在 CustomBench 的唤醒钩子任务中，网关请求是网络控制输入；表 V 把心跳请求和运行激活计在自动触发下，没有为网关请求单独计数。如表 V 所示，PinchBench 执行期间的控制影响集中在配置，尤其是扩展：配置在四个模型下都产生相近的少量分发事件，而扩展以很大幅度占主导，因为 Agent 的流程被扩展提供的处理函数与监视逻辑大量中介——处理调研类任务时，Agent 依靠浏览器扩展处理网络检索工具的使用，并监视检索到的内容以决定何时进入下一步。

*表 V：OpenClaw 三次基准重复下的执行控制总贡献（均值 ± SD 事件数）。*

```
Model | Workload | Cfg. | Ext. | Auto. | Pers.
Qwen3.5-Plus | PinchBench | 22.33\,{\scriptstyle\pm\,1.15} | 212.33\,{\scriptstyle\pm\,1.15} | 0.00\,{\scriptstyle\pm\,0.00} | 0.00\,{\scriptstyle\pm\,0.00}
 | CustomBench | 8.67\,{\scriptstyle\pm\,0.58} | 38.00\,{\scriptstyle\pm\,0.00} | 16.00\,{\scriptstyle\pm\,0.00} | 1.00\,{\scriptstyle\pm\,0.00}
Gemini-3-Flash | PinchBench | 23.00\,{\scriptstyle\pm\,0.00} | 171.33\,{\scriptstyle\pm\,0.58} | 0.00\,{\scriptstyle\pm\,0.00} | 0.00\,{\scriptstyle\pm\,0.00}
 | CustomBench | 8.67\,{\scriptstyle\pm\,0.58} | 14.00\,{\scriptstyle\pm\,0.00} | 15.67\,{\scriptstyle\pm\,0.58} | 1.00\,{\scriptstyle\pm\,0.00}
GLM-5 | PinchBench | 23.00\,{\scriptstyle\pm\,0.00} | 187.67\,{\scriptstyle\pm\,2.52} | 0.00\,{\scriptstyle\pm\,0.00} | 0.00\,{\scriptstyle\pm\,0.00}
 | CustomBench | 7.67\,{\scriptstyle\pm\,2.31} | 37.33\,{\scriptstyle\pm\,1.15} | 16.33\,{\scriptstyle\pm\,0.58} | 1.00\,{\scriptstyle\pm\,0.00}
Kimi-K2.5 | PinchBench | 22.33\,{\scriptstyle\pm\,1.15} | 268.67\,{\scriptstyle\pm\,1.53} | 0.00\,{\scriptstyle\pm\,0.00} | 0.00\,{\scriptstyle\pm\,0.00}
 | CustomBench | 9.00\,{\scriptstyle\pm\,0.00} | 233.33\,{\scriptstyle\pm\,3.21} | 16.00\,{\scriptstyle\pm\,0.00} | 1.00\,{\scriptstyle\pm\,0.00}
```

CustomBench 暴露出更广的控制面，并表明这些额外控制点在刻意构造任务触发时也可达：四个模型下自动触发平均贡献 15.67–16.33 个事件，持久化状态在每次重复中贡献一个 memory\_flush\_triggered 事件。即使这些机制不由日常基准任务激活，一旦有意构造任务去触发它们，它们仍能影响控制流。检查首次运行的轨迹可发现，扩展事件的差异主要位于网页调研与记忆刷新压力任务；三次重复中 Kimi-K2.5 在 CustomBench 的扩展事件均值最高（233.33±3.21），Gemini-3-Flash 最低（14.00±0.00）。

**发现 4**：扩展主导 OpenClaw 的执行控制活动，按均值事件数计算，在四个模型下占 PinchBench 执行期间控制事件的 88.16%–92.33%；自动触发与持久化状态机制在被触发时也能影响控制流。

#### V-C 风险与防护

**工程风险。** 我们检查自 beta 发布以来 OpenClaw 的完整提交历史，记录所有被开发者标记为缺陷修复的提交，并把它们关联到污点分析识别出的源—汇路径上的函数。图 3 的累积集中度图按缺陷修复提交或代码更新对函数排序，显示排名靠前的函数覆盖了总量的多少：源—汇路径上排名前 20% 的函数占了 85.67% 的缺陷修复提交；对一般的代码更新也是如此，前 20% 的函数占这些路径上全部代码更新的 75.70%。日常缺陷修复并不均匀分布，而是集中在同一小部分函数上。

*图 3：源—汇路径上函数的累积集中度图。横轴是按缺陷修复提交或代码更新降序排列的函数百分比；纵轴是这些函数覆盖的缺陷修复提交或代码更新的累积百分比。*

**安全风险。** 截至 2026 年 3 月，OpenClaw 有 194 个公开发布的 CVE。用输入面分类法人工分类后，其中 174 个可归入八类输入面之一，余下 20 个不在该分类内——例如属于输出侧问题或其他不符合输入面类别的实现问题。表 VI 显示这 174 个输入面相关 CVE 的分布，分布并不均匀：用户交互数量最多，其次是网络控制、配置与外部内容。已披露漏洞集中于外部输入面的一个子集，而非均匀分布。我们按涉及的输入面对每个 CVE 分类，再检查所描述的脆弱组件或数据/控制流是否对应已识别的源—汇路径，下面三个例子展示了这类情形。

*表 VI：按输入面统计的 CVE 数量，以及与各输入面相关的内置防护机制示例。*

```
Input Surface | CVEs | Protections
User Interaction | 62 | Marker Sanitizer, Channel-Specified Authorization, Untrusted Data Isolation, Pre-Channel Policy Validation
User
Interaction
Marker Sanitizer, Channel-Specified Authorization,
Untrusted Data Isolation, Pre-Channel Policy Validation
Network Control | 48 | Session Isolation, Hardened Handshake Browser CSRF Guard, Rate-Abuse Resistance
Network
Control
Session Isolation, Hardened Handshake
Browser CSRF Guard, Rate-Abuse Resistance
Configuration | 27 | Schema Validation, Include-Boundary Protection, Dangerous-Setting Tagging, Config Security Audit
Schema Validation, Include-Boundary Protection,
Dangerous-Setting Tagging, Config Security Audit
External Content | 21 | Marker Sanitizer, Content Formatting, Selective Isolation of Untrusted Data
External
Content
Marker Sanitizer, Content Formatting,
Selective Isolation of Untrusted Data
Persistent State | 8 | Content Formatting, Noise Reduction Filtering, Citation-Based Provenance
Content Formatting, Noise Reduction Filtering,
Citation-Based Provenance
Extensions | 5 | Tool/Skill Security Audit, Skill Security Tiers, Installation Path Boundary Check, Allowlist Hook
Tool/Skill Security Audit, Skill Security Tiers,
Installation Path Boundary Check, Allowlist Hook
Runtime Observations | 3 | Workspace Boundary Protection, Selective Isolation of Untrusted Data
Runtime
Observations
Workspace Boundary Protection,
Selective Isolation of Untrusted Data
Automated Triggers | 0 | Hook Ingress Hardening, Isolated Cron Execution, Isolated Heartbeat Sessions
Automated
Triggers
Hook Ingress Hardening, Isolated Cron Execution,
Isolated Heartbeat Sessions
```

（原文存档中表 VI 被清洗为一组重复片段，此处按原文顺序逐字保留以供核对。）

```
User
Interaction
```

```
Marker Sanitizer, Channel-Specified Authorization,
Untrusted Data Isolation, Pre-Channel Policy Validation
```

```
Network
Control
```

```
Session Isolation, Hardened Handshake
Browser CSRF Guard, Rate-Abuse Resistance
```

```
Schema Validation, Include-Boundary Protection,
Dangerous-Setting Tagging, Config Security Audit
```

```
External
Content
```

```
Marker Sanitizer, Content Formatting,
Selective Isolation of Untrusted Data
```

```
Content Formatting, Noise Reduction Filtering,
Citation-Based Provenance
```

```
Tool/Skill Security Audit, Skill Security Tiers,
Installation Path Boundary Check, Allowlist Hook
```

```
Runtime
Observations
```

```
Workspace Boundary Protection,
Selective Isolation of Untrusted Data
```

```
Automated
Triggers
```

```
Hook Ingress Hardening, Isolated Cron Execution,
Isolated Heartbeat Sessions
```

**CVE-2026-25593**（网络控制失效）：据公开记录，未认证的本地客户端可用网关 WebSocket API 调用 config.apply，写入攻击者控制的配置，并设置不安全的 cliPath 值，这些值之后会在命令发现中被使用。这实质上是一条从缺少认证到命令注入的链路：网络可达的控制接口改变了后续执行行为，并以网关用户身份促成命令注入，与一条网络控制请求到达后续控制与执行逻辑的源—汇路径相符。

**CVE-2026-24764**（用户交互失效）：公开公告指出，启用 Slack 集成时，不可信的 Slack 频道元数据（主题、描述）可能被纳入模型的系统提示词——源自面向用户通信渠道的元数据被提升为更高信任的提示词组件，从而扩大提示词注入面。它对应一条外部交互上下文到达提示词组装的源—汇路径，而不是停留在低信任的用户文本。

**CVE-2026-28452**（扩展失效）：公开公告描述了 extractArchive（src/infra/archive.ts）中的拒绝服务漏洞：安装或更新期间，攻击者控制的 ZIP 或 TAR 归档可能在缺乏有效资源限制的情况下被解压，使高度膨胀的归档耗尽 CPU、内存与磁盘空间，降低服务可用性。这也与一条源—汇路径一致：外部提供的扩展或包制品到达执行安全敏感处理的代码，而缺少足够的资源节流。

**发现 5**：收集到的 194 个 CVE 中有 174 个可归入八类输入面分类法，其中 110/174（63.22%）落在用户交互与网络控制。输入面相关 CVE 的代表性脆弱组件与流程可映射到污点分析识别的源—汇路径，表明这些路径捕捉到了与安全相关的实现区域。

**防护覆盖。** 通过追踪从八类输入面到三类汇点的传播路径，我们人工识别了各输入面相关的内置防护机制（表 VI）。我们分析的是防护覆盖而非有效性：审查追问守卫、校验器、授权检查、隔离机制与审计被放在风险相关路径的何处，但不评估每个机制能否阻止全部攻击。这些防护分三个方面。第一是输入层防护：对用户交互与外部内容中的标记做净化以防标记伪造，对持久化状态做内容格式化与降噪，并用指令分隔符封装不可信文本作为基础的提示词注入防御。第二是面向授权与隔离的架构性保障：用户交互渠道采用多方面的授权协议，网络控制强制严格的会话隔离，文件系统有带守卫的访问检查以缓解路径遍历并维持工作区边界，自动触发被限制在专用的隔离执行会话内以防横向移动。第三是安全审计：OpenClaw 与 VirusTotal 合作对生态中的开源技能做自动化安全审计并打上不同风险标签 [40]，还内置配置审计器，依据关键配置设置（如宽松的网络监听绑定）与扩展的安全态势做风险评估 [41]。从输入面看，用户交互与网络控制有显式的授权与隔离检查，也占我们数据集中已披露 CVE 的很大份额；标记净化、扩展与配置的安全审计则更局部。对外部内容、扩展与配置，研究者正在开发更先进的防护 [42, 6, 43]。

**发现 6**：OpenClaw 在全部八类输入面上共包含 20 个以上的防护机制。防护覆盖因输入面而异：用户交互与网络控制有显式的授权与隔离检查，而扩展、持久化状态与运行时观察由更零散、组件特定的机制覆盖。

### VI 经验教训

**基于污点的 Agent 输入视角。** 静态识别与人工检查表明，八类输入面都能到达至少一个与 Agent 相关的语义汇点；对代表性路径的运行期验证进一步确认这些流出现在具体执行中。重要的是，它们的相关性超出了显式构成 LLM 输入：许多输入面还能到达推理状态或执行控制逻辑。

**防护覆盖不均与统一设计的缺失。** CVE 暴露集中的输入面（用户交互、网络控制）有可识别的访问控制防护；为扩展与持久化状态识别的防护更偏组件特定，如技能审计与存储内容格式化。先前工作展示了涉及扩展供应链与持久化记忆的攻击 [44, 45, 46, 47]，促使对这些输入面做进一步审计——我们的覆盖观察识别出候选对象，但并未确立比较意义上的可利用性或防御有效性。就现有防护而言，OpenClaw 的防御仍然碎片化，缺乏统一的系统级安全模型：机制往往以自底向上、组件特定的方式实现，相似的安全目标由不同子系统分别处理，没有共享抽象来一致地定义信任边界、策略范围与隔离保证。例如，各渠道的访问控制缺乏统一建模；外部内容的提示词注入防御是选择性应用的，未覆盖路径是否可利用需单独测试 [48, 49]；文件系统隔离上，工具的工作区策略也不一致（apply\_patch 限制为仅工作区内写入，而 fs 工具允许超出工作区边界的读写）。结果是有效的安全边界取决于先到达哪个输入面或工具，而不是取决于全系统统一执行的策略。这些不一致促使进行跨输入面的策略审查 [50]，并凸显需要一种自顶向下的统一安全原则来指导所有组件的一致实现 [51]。

### VII 污点引导发现的可迁移性

为检查发现是否适用于其他 Agent 系统，我们把第 IV 节工作流中 RQ1/RQ2 的部分复用到 Agent-TARS [19]。它是字节跳动开发的开源 Agent 框架，截至 2026 年 3 月在 GitHub 上有 35.3k 星，提供 CLI/Web 界面并集成外部工具。工作流大部分无需改动即可复用：分析器自动构建传播图、报告源—汇路径、统计间接调用并测量运行时贡献；唯一针对 Agent-TARS 的工作是标注其语义汇点函数、加入其回调与分发器注册模式，并把报告的源点映射到同一套输入面分类。

Agent-TARS 的静态结果复现了发现 1 与发现 2：它具有与表 II 中 OpenClaw 矩阵相同的输入面到汇点关系模式；分析报告了 474 条候选源—汇路径，其中 213 条（44.94%）涉及经由回调或分发器的间接调用，这与 OpenClaw 的 130/316 条（41.14%）接近，相符于「外部输入常通过隐式传播路径到达语义汇点」这一结论。

Agent-TARS 的运行期结果也复现了发现 3。如表 VII 所示，其初始任务输入由配置与扩展主导，用户交互仍然很小；部分行之和小于 100%，因为模型先前的回复计入总提示词长度却被排除在全部七列之外。在后续推理中，运行时观察与外部内容变得更显著，具体份额因模型与工作负载而异。每个模型三次重复、同样采用工作负载级聚合时，配置、扩展、运行时观察与外部内容四个非用户输入面合计占受测 Agent-TARS 设置下提示词可见上下文平均份额的 95.63%–99.74%。Agent-TARS 呈现出相同的输入面到汇点结构、对回调中介传播的类似依赖，以及非用户输入面主导模型可见上下文的类似模式；这不证明对所有 Agent 架构都普遍适用，但支持我们的方法与发现对类似的、回调密集且使用工具的框架具有适用性。我们没有纳入非污点引导的发现，因为它们依赖于 OpenClaw 特有的 CVE 历史、提交历史与内置防御。

*表 VII：Agent-TARS 三次基准重复下各输入面的提示词贡献（均值 ± SD，%）。*

```
Model | Workload/Stage | UI | Cfg. | Ext. | Obs. | Cnt. | Pers. | Auto.
Qwen3.5-Plus | Pinch / Init. | 1.40{\scriptstyle\pm 0.14} | 33.22{\scriptstyle\pm 2.58} | 65.39{\scriptstyle\pm 2.53} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.29{\scriptstyle\pm 0.08} | 15.81{\scriptstyle\pm 1.18} | 31.12{\scriptstyle\pm 1.42} | 14.76{\scriptstyle\pm 0.37} | 35.94{\scriptstyle\pm 1.37} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 1.44{\scriptstyle\pm 0.05} | 41.64{\scriptstyle\pm 5.16} | 56.72{\scriptstyle\pm 5.13} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.21{\scriptstyle\pm 0.03}
 | Custom / Reason. | 3.90{\scriptstyle\pm 0.29} | 37.40{\scriptstyle\pm 5.07} | 46.22{\scriptstyle\pm 6.00} | 0.76{\scriptstyle\pm 0.05} | 11.25{\scriptstyle\pm 1.19} | 0.10{\scriptstyle\pm 0.01} | 0.08{\scriptstyle\pm 0.01}
Gemini-3-Flash | Pinch / Init. | 1.22{\scriptstyle\pm 0.11} | 36.90{\scriptstyle\pm 1.61} | 61.89{\scriptstyle\pm 1.64} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 0.26{\scriptstyle\pm 0.01} | 5.98{\scriptstyle\pm 0.17} | 10.82{\scriptstyle\pm 0.40} | 82.00{\scriptstyle\pm 0.43} | 0.95{\scriptstyle\pm 0.13} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 1.39{\scriptstyle\pm 0.05} | 39.85{\scriptstyle\pm 3.52} | 58.57{\scriptstyle\pm 3.48} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.20{\scriptstyle\pm 0.01}
 | Custom / Reason. | 2.95{\scriptstyle\pm 0.18} | 38.48{\scriptstyle\pm 5.47} | 56.91{\scriptstyle\pm 5.32} | 1.40{\scriptstyle\pm 0.07} | 0.00{\scriptstyle\pm 0.00} | 0.09{\scriptstyle\pm 0.01} | 0.08{\scriptstyle\pm 0.00}
GLM-5 | Pinch / Init. | 1.52{\scriptstyle\pm 0.12} | 36.47{\scriptstyle\pm 4.48} | 62.01{\scriptstyle\pm 4.39} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.05{\scriptstyle\pm 0.13} | 16.16{\scriptstyle\pm 1.56} | 30.25{\scriptstyle\pm 1.40} | 47.80{\scriptstyle\pm 3.69} | 4.24{\scriptstyle\pm 0.24} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 1.48{\scriptstyle\pm 0.16} | 41.24{\scriptstyle\pm 3.47} | 57.09{\scriptstyle\pm 3.62} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.20{\scriptstyle\pm 0.02}
 | Custom / Reason. | 3.18{\scriptstyle\pm 0.39} | 37.66{\scriptstyle\pm 2.72} | 51.56{\scriptstyle\pm 2.56} | 0.75{\scriptstyle\pm 0.11} | 6.44{\scriptstyle\pm 0.23} | 0.10{\scriptstyle\pm 0.01} | 0.10{\scriptstyle\pm 0.00}
Kimi-K2.5 | Pinch / Init. | 1.47{\scriptstyle\pm 0.03} | 34.00{\scriptstyle\pm 2.24} | 64.53{\scriptstyle\pm 2.26} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Pinch / Reason. | 1.73{\scriptstyle\pm 0.15} | 28.28{\scriptstyle\pm 3.08} | 44.82{\scriptstyle\pm 2.61} | 16.31{\scriptstyle\pm 0.61} | 8.53{\scriptstyle\pm 0.50} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00}
 | Custom / Init. | 1.40{\scriptstyle\pm 0.06} | 39.85{\scriptstyle\pm 0.85} | 58.52{\scriptstyle\pm 0.88} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.00{\scriptstyle\pm 0.00} | 0.23{\scriptstyle\pm 0.04}
 | Custom / Reason. | 2.82{\scriptstyle\pm 0.26} | 35.63{\scriptstyle\pm 1.72} | 55.59{\scriptstyle\pm 2.88} | 1.15{\scriptstyle\pm 0.05} | 4.51{\scriptstyle\pm 1.03} | 0.09{\scriptstyle\pm 0.01} | 0.08{\scriptstyle\pm 0.01}
```

### VIII 效度威胁

**内部效度。** 主要威胁是跨函数调用与回调追踪外部输入时可能过度污染或污染不足。分析采用函数级汇点语义，并不确立语句级的路径可行性或可利用性；遗漏的回调注册或动态构造的处理函数可能隐藏额外的传播路径，改进间接调用建模是未来工作。

**外部效度。** 主要威胁是任务集覆盖有限：运行时贡献结果基于 23 个 PinchBench 任务加 7 个 CustomBench 任务。任务集虽多样并包含非平凡工作负载，却不包含极端场景；研究时 PinchBench 是我们能找到的最全面的开源任务集合，我们还定制任务覆盖难以触及的污点路径（如钩子/唤醒与记忆刷新）。因此结果刻画的是所选工作负载，而不是所有 Agent 任务的代表性分布；未来可用污点路径覆盖作为充分性标准扩展任务集。

### IX 讨论

**运行时贡献的评估。** 运行时贡献难以精确测量，因为它取决于无法被完全观察的模型内部状态与推理过程。提示词份额与执行控制事件应被理解为暴露与路由的测量，而不是可利用性或危害的直接测量：配置或扩展占很大份额，不表示这些输入面的每个 token 都受攻击者控制或危险；用户交互的直接份额很小，也不表示用户输入无害。这些指标有助于定位外部输入在何处变得可见或具有操作性影响，攻击成败与影响需要单独针对具体漏洞分析。

**可推广性与证据限度。** 实证评估限于 OpenClaw 与 Agent-TARS；结果提示对相似的、回调密集且使用工具的框架具有适用性，但不确立对所有 Agent 架构的普适性。缺陷修复与 CVE 的集中度反映维护与披露记录，不是严重性排名；防护审查只识别检查的布置与覆盖，不测试这些检查能否阻止攻击，因此发现提示的是进一步审计的候选对象，而非已被证实的防护改进。此外，污点分析不把 Agent 输出作为单独的分析目标建模：我们只在输出结果通过工具返回或运行时观察重新进入系统时观察其影响。

### X 相关工作（节略）

**能力与基础设施。** Agent 基准评估交互、计算机使用、网页与软件工程能力 [52, 53, 54, 55, 56, 57]，ToolLLM 研究工具与 API 生态 [58]；基础设施研究支持编排、协作、记忆/工具抽象与互操作 [59, 60, 61, 62, 63, 64]。这些工作评估、构建、连接 Agent，而我们追踪外部输入如何进入实现并在执行中变得与安全相关。

**污点分析与实证软件安全。** 污点分析追踪从源到安全相关汇的数据流，应用覆盖动态强制 [17, 18] 到 Android 应用、PHP 程序、浏览器扩展、嵌入式系统与微服务 [26, 27, 28, 25, 29]；我们不提出新的通用求解器，而是定义 Agent 专用语义汇点、建模回调与分发器传播，并把恢复出的路径连接到运行期暴露、缺陷/CVE 证据与防护。

**Agent 安全与提示词注入。** 综述与分类学组织 Agent 威胁与防御 [65, 66]；技术研究考察经外部内容的提示词注入 [67, 68, 7]、记忆/检索/工具/元数据投毒 [45, 69, 47, 70]，以及提示词过滤、上下文隔离、特权限制等防御 [42, 68]。这些工作主要测量攻击成功率或防御鲁棒性，而我们识别实现层的输入入口并追踪它们到初始任务输入、后续推理状态与执行控制的传播。

**针对 OpenClaw 的分析。** 除官方材料 [4, 71] 外，近期研究考察执行轨迹中的安全问题与对工具调用链的攻击 [72, 73]。我们则系统归类外部输入面、重建源—汇路径、测量运行时贡献，并把安全风险与内置防护覆盖映射到这些路径上。

### XI 结论

本研究使用污点分析考察外部输入如何影响 Agent 系统的安全。在 OpenClaw 中，用户提示词之外的输入（如配置设置与工具结果）能够塑造 Agent 的推理与行动方式；缺陷修复、已披露漏洞与防护在各输入面上分布不均。这些差异有助于指导进一步的安全审计。对 Agent-TARS 的分析支持前三条发现。

## 与路线图的挂接

- **P7-01**：间接注入的入口不是一个，而是八个。论文里用户交互只占提示词可见上下文的 0.24%–1.10%，97.84%–99.21% 来自配置、扩展、工具返回的观察与外部内容——只给用户消息加过滤只覆盖了 P7-01 所说「第三方内容冒充指令」的一小角；配置、扩展注入的系统级提示与工具返回的字符串才是大块头。再加上五类输入面能到达执行控制（唤醒钩子、网关心跳可直接启动一次运行而不进入提示词），P7-01 的判断标准要扩成：看它拦不拦所有能到达语义汇点的外部数据。
- **P7-02**：这是对「指令与数据分离」的一次覆盖率审计。OpenClaw 确实有标记净化、内容格式化、指令分隔符封装不可信文本、选择性隔离、基于引用的来源（持久化状态）等手段，但论文数出 20 个以上防护机制，按输入面分布很不均匀，且审查只问「放在哪、不问是否有效」。方法学提醒更值钱：隔离是否到位不能只看提示词里有没有标签，要去代码里找把外部数据变成模型可见上下文的那条路径（如 finalizeInboundContext、runEmbeddedAttempt），路径没被标签或守卫覆盖，格式只是 P7-02 强度链上的纸面等级。
- **P7-05**：权限要按角色能力收，而不是按模型自觉。CVE-2026-25593 是教科书案例：未认证的本地客户端经网关 WebSocket 调用 config.apply，写入不安全 cliPath，最终以网关用户身份触发命令注入——一个网络可达的控制接口改写了后续执行；CVE-2026-28452 则是扩展安装时归档解压无资源上限。对应 P7-05：网络控制面要有认证与会话隔离，扩展要限制安装路径并做审计，文件系统要有工作区边界检查。论文还抓到 OpenClaw 自己的不一致：apply\_patch 只写工作区内，fs 工具却允许越界读写，说明「有效的安全边界取决于先到达哪个工具」。
- **P2-04**：P2-04 关心证据以什么格式进入上下文（编号、来源、时间、可信标记），这篇补上另一半：证据从哪条软件路径进入、占多大份额。作者用提示词 token 份额量化每个输入面的注入强度：PinchBench 初始上下文里配置与扩展合计 98.99%–99.09%，后续推理里配置与扩展加运行时观察与外部内容合计 98.90%–99.08%。一条记录即便带了编号与来源，若来自配置或扩展而非用户，它在上下文里拿到的是系统级信任；在注入点记录输入面类别与来源，才谈得上 P2-04 要的可核对性，OpenClaw 给持久化状态做的「基于引用的来源」正是这个方向。
- **P8-02**：工具使用规范不只写「何时用、何时不用、失败怎么办」，还要交代「工具返回什么、回到哪里」。论文把工具返回归为运行时观察输入面，实测其在 PinchBench 推理阶段的相关份额最高达 29.40（表 IV；13.63–29.40）；这些返回经 pi-tools.read.ts::execute 与 fetchBrowserJson 汇进同一工具观察桥再回到模型可见上下文。工具的输出格式就是下一轮的输入格式：返回里的噪声、失败说明、抓取到的网页文本都会原样进入模型可见部分。写 P8-02 时应把返回结构当成提示词的一部分设计，并在返回进入上下文前做格式化与选择性隔离。

## 三个自测问题

1. 你的 Agent 里，用户那条消息在模型可见上下文中占多大份额？如果从没量过——论文在 OpenClaw 上量出来是 0.24%–1.10%，其余 97.84%–99.21% 来自配置、扩展、工具返回与外部内容——那你为「用户输入」做的安全设计，很可能只覆盖了不到 2% 的上下文。你打算用插桩还是估算，先把这个份额量出来？
2. 论文发现 316 条污点路径里有 130 条（41.14%）要经过回调或分发器才能追踪，且五类输入面能到达「执行控制」汇点（唤醒钩子、网关心跳、记忆刷新等），这类路径根本不产生提示词文本。你的部署里，哪些外部输入能在一次模型调用之前就改变「这次运行要不要发生、怎么路由」？如果只能检查提示词，你漏掉的会是哪几条？
3. OpenClaw 的防护有 20 个以上，但论文的结论是「碎片化、没有统一模型」：apply\_patch 只许写工作区内，fs 工具却允许越界读写；提示词注入防御在某些输入面上选择性应用。对照 P7-05 的顺序（先问工具被完全劫持时最坏能干什么，再决定提示词写什么），你能指出自己系统里一个「安全边界取决于先走到哪个工具」的地方，并把它收窄成一条统一策略吗？
