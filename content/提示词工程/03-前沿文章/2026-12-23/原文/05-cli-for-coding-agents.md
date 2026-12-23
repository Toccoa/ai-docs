# 原文存档｜Building a CLI for coding agents

> 来源：LangChain Blog（LangSmith）｜ 作者：Marat Gaipov　｜　日期：2026-12-17
> 原文链接：https://www.langchain.com/blog/building-a-cli-for-coding-agents
> 说明：本文件为原文存档（官方工程博客 HTML 清洗；保留标题、表格与代码块），供与中文译文对照。

---

Coding agents now send most of the [LangSmith](https://www.langchain.com/langsmith) CLI's traffic, and that traffic grew almost 4× in five weeks. We built the CLI in March for engineers at a terminal, and watching agents use it showed us where it slowed them down.

Over the last three months we rebuilt the CLI around what an agent needs. The biggest changes were errors that name the fix, and commands like langsmith investigate that do a common debugging job in one call. On the debugging tasks in our benchmark, the named commands used 30–78% fewer tokens than the raw langsmith api command alone.

Most of those changes come down to what an agent needs from a tool that a person doesn't. We landed on five things. An agent needs to:

- Know what went wrong and what to do next
- Retry without breaking anything
- Predict an interface instead of exploring it
- Get common jobs done in one call
- Reach every part of LangSmith

## 1. Say what went wrong and what to run next

A person shrugs off a vague error, but an agent takes every error literally. When an error is vague, the agent guesses, and each guess is another call to the model with the full conversation attached. We rewrote failures so they say what kind of failure it was and which command fixes it.

Exit codes that mean something. Each exit code now maps to one kind of failure, so the agent can tell whether to fix its input, sign in, or retry.

| Code | Meaning | What the agent should do |
| 1 | Bad input | Fix the command |
| 2 | Auth | Ask you to sign in |
| 3 | Not found | Look up the right ID |
| 4 | Conflict | Use the existing resource |
| 5 | Timed out waiting | Wait or check again |
| 6 | Server unavailable | Retry later |
| 7 | Rate limited | Back off |

It's opt-in today and becomes the default in 1.0, because changing exit codes can break existing scripts.

Errors that name the fix. A missing project, dataset, or trace now ends with the command that lists the valid ones. A permissions error on an org-wide key tells the agent to run langsmith workspaces list and pass --workspace. Rate limits and query timeouts say how long to wait and what to narrow.

Aliases for the names agents guess. Our benchmark transcripts showed agents repeatedly trying names that didn't exist, like --start-time instead of --since. Those now work as hidden aliases, and unknown commands get a "did you mean" suggestion.

## 2. Make it safe to retry

An agent reruns a command whenever it isn't sure the first attempt worked, after a timeout for example. That's fine for reads. For writes, a retry can create a duplicate or fail on a conflict.

- Creates are idempotent when you ask. --if-not-exists on datasets create, prompt create, and others returns the existing resource instead of failing on a conflict, so a retry loop doesn't create duplicates or error out
- Deletes need an explicit yes. Every destructive command asks for confirmation. Without a terminal, it refuses and tells the agent to check with you before rerunning with --yes, so an agent can't delete something by piping in a "y"
- Keys stay out of the conversation. Credentials live in your OS keychain, so the agent never sees or pastes them

## 3. Make the interface predictable

An agent that can predict a command skips the call it would otherwise spend looking it up. In our benchmark, input tokens grew roughly with the square of the number of calls, so each extra call costs more the longer a task runs.

- One pagination model. List commands use cursors, so paging never skips or repeats an item
- One output shape. --format json everywhere, and an empty list is [], never null. In 1.0, piped output defaults to JSON
- Only the fields the agent asks for. --jq works on every command, including generated ones. It's compiled before any request, so a typo fails immediately
- Lean by default. traces get returns the tree structure unless the agent asks for inputs and outputs
- Notices when an answer is incomplete. When a list hits its limit, a search only covers the default 7 days, or more than one profile is saved, a JSON notice on stderr says so and stdout stays pure data
- Nothing breaks without warning. Renamed commands and flags keep working for at least three months, and print a JSON deprecation warning on stderr that names the replacement and the version that removes it

## 4. Do common jobs in one call

Each generated command does one API operation, but the questions agents ask usually span several. For the questions they ask most, we wrote commands that do the multi-step work for them.

investigate answers "what broke?" It compares the last 24 hours with the week before, reading run stats, up to 200 failed runs from each window, and open issues in parallel. It strips out IDs and numbers so the same timeout on different runs lands in one group, groups failures by step and error, marks each group new or ongoing, and returns the exact follow-up commands to run.

replay runs your fixed app on the inputs that failed in production. Your app reads each trace's inputs as JSON on stdin and exits 0 on success, so you can write it in any language. Each trace gets a verdict of fixed, still failing, failing differently, or timed out, and --fail-on lets CI gate on the result.

verify checks the failures stopped after the fix shipped. It only reports "fixed" when nothing failed and enough traffic came through that at least 3 failures would have been expected. Otherwise it says inconclusive, so the agent doesn't call a fix done after a quiet stretch.

## 5. Cover all of LangSmith

Our goal is that anything you can do in the LangSmith UI, your agent can do from the CLI.

- Commands come from the API. Most of the CLI's commands are generated from the same API definition as our SDKs and tested against the live API. When we ship an API, the command ships with it
- The most-used parts come first. We look at which parts of the UI people use most and make sure those have named commands. Custom dashboards turned out to be used far more than we'd assumed, so they moved up the list
- langsmith api covers the rest. It calls any endpoint with your credentials, and `api info <operation>` returns the exact request schema. It's one command for an agent to learn, and it's often the fastest route when a named command doesn't exist yet

## Setting up your agent

langsmith setup finds Claude Code, Cursor, and Codex on your machine and installs the LangChain skills and the LangSmith MCP server into each one. The skills tell your agent when to reach for investigate and how to read experiment results. If the CLI detects an agent running it without those skills, it suggests running setup. langsmith docs agents prints a reference generated from the installed version, so it always matches what you have.

## How we know it works

We run the same benchmark on every release. It has 15 tasks people actually do in LangSmith, like debugging a failing project, comparing two experiments, turning failures into a dataset, or setting up an online evaluator. Each run creates its own test data and blocks and counts any write outside it. We then check each task against the real workspace state.

We run every task twice: once with the full CLI and once with only langsmith api, which is the closest thing to calling the HTTP API yourself. We record whether each run succeeded and what it cost, plus any calls that failed or used commands that don't exist.

On the 13 tasks both setups passed, the full CLI was slightly faster but used more tokens on average. The average hides a real split between kinds of task:

- On debugging and analysis tasks, the named commands used 30–78% fewer tokens
- Setting up an online evaluator failed on every api-only attempt and worked with the named commands
- Some setup tasks cost more with the full CLI, up to 9× more for creating an annotation queue

Where the full CLI cost more, the transcripts showed why. The agent hit an error that didn't say what to do next, a command named differently from its neighbors, or a command that didn't exist yet. Each of those is now on our list to fix, and the benchmark will tell us whether each fix worked.

We also run a second benchmark of eight seeded production incidents, which are failures we plant with a known root cause, plus one automation-rule task. On the latest release, Claude Opus and Sonnet, GPT-5.5, and GPT-5.6 Sol passed every task on every attempt. Sonnet 5.5 also needs fewer calls than it did on our October builds and costs about 30% less per task.

## What we'd tell anyone building tools for agents

- Every guess an agent makes is a call you pay for, so pick one way to do pagination, output, and naming, and use it everywhere
- Return the next command along with the answer, so the agent doesn't have to work out what to run next
- Keep a generic escape hatch like langsmith api for whatever your named commands don't cover yet
- Benchmark on real tasks, and read the transcripts where you lose. Several of the fixes in this post came from those transcripts

## Try it

```
curl -fsSL https://cli.langsmith.com/install.sh | sh
langsmith auth login
langsmith setup
```

Then ask your agent "what broke in my-app since yesterday?" The benchmark harness is open source: [langsmith-cli/evals](https://github.com/langchain-ai/langsmith-cli/tree/main/evals).
