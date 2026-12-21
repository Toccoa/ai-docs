# 原文存档｜How we built raven-1 to evaluate million-token agent trajectories

> 来源：LangChain Blog（LangChain Labs）｜ 作者：Nick Hollon、Eugene Yurtsev　｜　日期：2026-12-16
> 原文链接：https://www.langchain.com/blog/how-we-built-raven-1-million-token-trajectories
> 说明：本文件为原文存档（官方工程博客 HTML 清洗；代码块保留原样），供与中文译文对照。

---

Today, we introduced `raven-1`, a model specifically designed to evaluate agent trajectories. It delivers frontier performance for analyzing agent trajectories at a fraction of the cost of existing LLMs and decision models. We call this class of models **Trajectory Models** because they are tuned for the unique requirements of agent trajectory analysis.

Agent trajectories contain enormous amounts of information, making them difficult to analyze accurately and cost-effectively at production scale. Trajectory models manage this information systematically, making it possible to monitor every trace in production.

`raven-1` pushes the Pareto frontier for evaluating agent trajectories. In our internal benchmark, it delivers 90% of Opus 5.5’s accuracy at 450x lower cost and beats the latest decision models on accuracy at roughly equal price. Its advantages become more pronounced on larger trajectories.

To evaluate a trajectory with `raven-1`, send it through the System One API. Pass the full trajectory as `state` along with your questions, and you’ll get structured answers back in one call. raven-1 accepts OpenAI, Anthropic, and ATIF formats, so you don’t have to chunk or convert the trajectory yourself.

In this post, we dive into the technical decisions behind `raven-1`: its architecture, training methodology, inference optimizations, and benchmark results. Three technical advancements made it possible:

- We built a novel two-step process for analyzing trajectories, which allows us to handle trajectories of up to 5 million tokens.
- We distilled a larger open reasoning model into a mixture-of-experts model specifically tuned for making decisions about trajectories.
- We optimized both models to run on a single GPU to achieve a low serving cost.

## Motivation

An agent trajectory is a chronological, conversational view of an agent session. These agent sessions contain tons of valuable information: how users interacted with the agent, what the agent did, what the agent tried and failed to do, and much more. Insights gleaned from these agent sessions can be used to improve the agent, govern the agent, understand the agent, or understand the users of the agent. As agents reach production, having a reliable way to extract signals from these agent trajectories is incredibly valuable.

Extracting meaningful signals from agent trajectory data at production scale remains challenging. These agent trajectories are unstructured data themselves, and so analyzing them properly requires the use of intelligence: LLM-as-a-Judge or decision-model-as-a-judge. Existing models, however, struggle to do this analysis reliably and cost effectively:

- **Length.** Modern agent trajectories routinely span hundreds of thousands or even millions of tokens. Truncation and summarization to fit context windows may discard information critical to an evaluation.
- **Interpretability.** An evaluation result alone is insufficient for debugging. Developers need to identify the specific messages and tool calls that support an evaluation, particularly when trajectories contain thousands of steps.
- **Volume.** The cost of running frontier models over every production trajectory makes comprehensive evaluation impractical. Teams resort to sampling, which risks missing important signals for improving agent behavior.

Our goal in training `raven-1` was to build a new type of model that overcame these challenges and made it easy and cheap to derive useful insights from agent trajectories.

## Model architecture

When designing `raven-1`, one key insight we had is that while agent trajectories contain an enormous amount of information, only a small fraction of each trajectory is typically relevant to any given question. Leveraging this, we can decouple “identifying relevant information” from “reasoning over it”.

Our overall model architecture splits the system into two components:

- A first pass, the *projection step*, that selects parts of the trajectory to consider
- A second pass, the *decision step*, that runs over the selected parts to answer the questions and identify evidence

We evaluated multiple techniques for both processes before ultimately landing on:

- A **projection model** that reads the entire trajectory cheaply alongside the evaluation questions and selects the information relevant to answering them.
- A **decision model** that operates over this compressed representation, answering all evaluation questions at once and identifying supporting evidence.

By using a much smaller model to process the full trajectory and reserving more expensive work for a smaller subset of tokens, `raven-1` significantly reduces the cost of trajectory analysis while maintaining high accuracy in evaluation.

### Projection Step

The goal of the projection step is to select the pieces of the trajectory that are relevant for answering questions. We then assemble these pieces into a “projection” that we pass into the second decision step.

We considered two alternatives before landing on the projection model.

#### Alternative #1: Smart deterministic preprocessing

There are a few simple heuristics you can use to smartly reduce the size of an agent trajectory. The most advanced version of this we considered is an algorithm that does the following:

- Determine the space we have for trajectory tokens, based on the model’s context window, system prompt, and questions.
- Keep short excerpts from the beginning and end of user messages, final assistant replies, tool calls, and tool results
- Iteratively expand those messages to fill the context window

#### Alternative #2: Program writing

Given an evaluation question, we fine-tuned a 0.8B Qwen model to write a small JSON extraction program in a custom language to identify relevant parts of the trajectory given the input questions.

This approach outperformed smart deterministic preprocessing but suffered from the same fundamental limitation: the model had to decide which parts of the trajectory were relevant without being able to inspect the trajectory itself.

#### Projection model

The approach we ended up using is a 70M-parameter model that reads the whole trajectory in 128-token chunks. It scores each chunk against the evaluation questions. We then compile a “projection” of the trajectory using a similar algorithm as the smart deterministic preprocessing:

- Determine the space we have for trajectory tokens, based on the model’s context window, system prompt, and questions
- Select the highest ranked chunks for each question, kept in their original order
- Repeat until those chunks expand to fill the model’s context window

In the trajectory below, the projection model builds a projection that supports two questions: “Was the user frustrated?” and “Did the agent rerun the tests after the fix?” The projection keeps the user’s messages for the first question and the sequence of tool calls and test results for the second. It drops most file contents and edit arguments, cutting the trajectory from **23,300 tokens to 1,400**.

### Decision model

We fine-tuned a decision model to read the result of the projection model and answer each question in a request. It also identifies passages that support those answers, as a form of “evidence”.

This decision model is based on Qwen3.6-35B-A3B, a mixture-of-experts model. We removed eight of its 40 layers, trading some model quality for less compute per token.

Even after the projection step, the reduced trajectory still accounts for most of the input tokens (as opposed to the questions). We exploit this asymmetry in two ways:

- **Spend less compute on the trajectory.** We activate four routed experts per token when processing the trajectory and eight when processing questions in a request.
- **Process the trajectory once.** We reuse the KV cache of the shared trajectory across all questions in a request, amortizing the cost of reading it.

We did this to optimize serving costs, which we cover in more detail later in the post.

#### Training data

Our training corpus for the decision model consisted of 385,200 question/answer pairs:

- 83% about coding and non-coding agent trajectories from NVIDIA’s public Open-SWE-Traces and Nemotron-SFT-Agentic-v4 datasets
- 13% synthetic questions about real and synthetic documents
- 4% from public classification datasets

Even though this decision model is optimized for trajectory analysis, we included non-trajectory data in the training corpus. Trajectories can be across domains, and we wanted to sample diverse data to train on.

#### Evidence

When `raven-1` answers a question, it can also return evidence: excerpts that support the answer. Each excerpt points to content inside the original structured chat history, even though the decision model reads a compressed view.

```
type Evidence = {
  text: string;                 // the cited excerpt
  sources: {
    path: (string | number)[];  // JSONPath relative to state
    start?: number;             // optional offsets into a text field
    end?: number;               // (Unicode code points)
  }[];
};
```

These evidence pieces are very useful for interpretability. In the example below, LangSmith uses these paths to highlight the cited content in the original trajectory.

For the question `refunded_wrong_customer`, raven-1 cites the `issue_refund` call. LangSmith highlights each cited argument in the original trajectory.

## Results

### Overall score and cost

Our evaluation sets consist of trajectories from six internal agents. There were a total of 23,767 different question/answer pairs. The median number of tokens of a trajectory in the evaluation dataset was 72k, with a 5th percentile of 16k and a 95th percentile of 1.6 million.

For each trajectory, we asked questions based on patterns we’d seen in our online evals, such as “Is the user frustrated?” and “Did the agent call a tool that failed?”

`raven-1` scored 77.3 at a modeled cost of **$1.14 per 1,000 trajectories**. Each question's score is macro-averaged over its answer options (balanced accuracy for yes/no, macro-F1 for multiple choice), then averaged across the 27 questions.

When benchmarking other models, we used the “smart deterministic preprocessing” projection step described earlier in this blog. This allowed them to operate on trajectories that exceeded their context window. We think this provides a realistic benchmark of how teams would handle these long trajectories in practice.

We also benchmarked “agent-as-a-judge” techniques. This technique gives the agent an efficient set of tools to explore and read parts of the trajectory.

Standard Jev 1.14 scored 4.9 points lower at nearly the same cost; its long-context variant scored higher than raven-1 at a higher cost. Opus 5.5 had the highest score we measured, 85.3 at **$497 per 1,000 trajectories**. None of the configurations we tested offered a higher score at the same or lower cost than `raven-1`.

`raven-1`’s modeled costs use the launch pricing of $0.00075 per request and $0.0025 per million input tokens with 20 percent of tokens above 200k billed. The other costs were computed using provider list prices and reported input tokens.

### Performance on long trajectories

Aggregate scores obscure an important distinction: some trajectories fit comfortably within a model's context window and others go beyond the context window. We split trajectories by length into small (under 100K tokens), medium (100K–1M), and large (over 1M), and recomputed the macro-averaged score for each question within each slice. This gave us scores for small, medium, and large trajectories.

`raven-1`'s cost-performance advantage becomes more pronounced as trajectories grow longer. While Liquid d1.3-ultra scored 1.0 point higher overall, `raven-1` achieved both higher scores and lower costs on trajectories exceeding one million tokens. Only long-context Jev 1.14 and Opus 5.5 scored higher in this length range, at substantially higher costs.

The cost of fixed-window baselines plateaus once trajectories exceed their context window. In contrast, `raven-1` continues to analyze the full trajectory, so its cost grows with trajectory length. However, because the projection model filters the trajectory before passing it to the more expensive decision model, raven-1 can keep this additional cost low.

### Evidence results

We also measured how well our evidence feature worked. On our internal benchmark, **74.8% of the evidence spans raven-1 returned matched the reference evidence**.

## Serving `raven-1`

Much of `raven-1`'s value comes from making trajectory analysis economically viable at scale. As agents become more widely adopted, the volume of trace data they generate will only grow, making cheap analysis increasingly important. With this in mind, we invested heavily in optimizing `raven-1`'s inference and serving infrastructure.

A single trajectory can contain millions of tokens. For `raven-1`, we keep the model that reads the full trajectory small and reserve more computation for the decision model that reads the selected chunks. To size these models, we work backward from a serving cost target.

Suppose a GPU costs $4/hour, sustains 400 TFLOP/s (400 trillion floating-point operations per second), and we target a GPU compute cost of $0.04 per million input tokens.

To meet this target, we need to average roughly 28,000 tokens per second over billed GPU time. If the GPU is busy only half that time, it needs to process 56,000 tokens per second while working. Both model throughput and incoming traffic matter.

We can translate this throughput requirement into a compute budget. Each active weight contributes approximately two FLOPs per token: one multiplication and one addition. A model with *P* active parameters therefore needs roughly 2*P* FLOPs per token, before accounting for attention. Dividing the available compute by the required throughput gives us:

| GPU busy time | Compute budget per token | Per 10,000-token input | Active parameter ceiling |  |
| 100% | 14.4 billion FLOPs | ~144 TFLOP | 7.2B |  |
| 50% | 7.2 billion FLOPs | ~72 TFLOP | 3.6B |  |
| 25% | 3.6 billion FLOPs | ~36 TFLOP | 1.8B |  |

To see which backbones fit, we made a back-of-the-envelope estimate of the compute each candidate needs to prefill a 10,000-token input. We counted active parameters and added attention; we didn’t measure throughput. If you’re choosing a backbone for your own model, this kind of estimate is a quick first filter.

At 50% GPU busy time, the budget is about 72 TFLOP per input. The dense 27B model needs about seven times that. Qwen3.6-35B-A3B, a mixture-of-experts (MoE) model, fits comfortably: despite storing 35 billion parameters, it activates only about 3 billion per token, and removing 8 layers brings it to about 46 TFLOP.

Numerical precision also changes the economics. A B200 running FP4 may be cheaper per token than an H100 running FP8, despite a higher hourly rate, provided quality and latency remain acceptable.

For `raven-1`, the question is where additional compute improves evaluation quality. Projection costs scale with the full trajectory. The decision model processes the much smaller projection and shares that computation across questions, which gives us room to use a more capable decision backbone.

These compute estimates guide model selection; we still benchmark at representative sequence lengths, batch sizes, and numerical precisions. We scale workers on demand with Modal and use CPU and GPU memory snapshots to reduce startup overhead. Ultimately, we optimize for **cost per completed evaluation**, including preprocessing, startup, and idle time.

## Future Work

We’re actively working to refine `raven-1` on large agent trajectories and push performance on both the accuracy and price axes.

If this work excites you, please reach out! We are hiring!

*Special thanks to our colleagues on the LangChain evals team and gateway team: Winston Huynh, Brian Kim, Sineha Manivannan, Brendan Whiting, and Zach Pearson, for helping us integrate **`raven-1`** and bring it to production. We're also grateful to the Robin team, whose tooling let us build at a remarkable speed.*
