# 原文存档｜CallDiff: How Shotgun Tool-Call Parsing Bypasses Whole-Turn Authorization

> 来源：arXiv 2612.17987　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.17987
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Tool-using LLM agents often propose multiple actions in one assistant turn, and security-critical applications authorize the turn as an atomic transaction: if any call is denied or malformed, nothing in the turn commits. That guarantee holds only if the authorization gate receives every emitted call. From a Language-Theoretic Security (LangSec) perspective, production LLM serving parsers violate input-recognition discipline through shotgun parsing: they interleave wire-format extraction with partial declaration filtering (tool_indices) and per-block JSONDecodeError recovery, silently dropping undeclared or syntactically anomalous calls while forwarding an allowed companion with an empty audit trail. We call this failure call loss before authorization.

CallDiff traces proposals from raw model bytes through serving parsers to transactional SQLite state and compliance audits. First, an AST audit of all 42 detector classes in SGLang 0.5.23 and an 11-parser dynamic matrix reveal five inconsistent security classes and an unhandled KeyError crash in internlm_detector.py:131 when unknown-tool forwarding is enabled. Second, fixed-byte replay isolates the parser hop on 24/24 SGLang records (vLLM: 0/24), while token-boundary fuzzing exposes 1,023/1,356 SGLang streaming divergences (Ollama: 58/58 invariant). Third, across 12 malformed and RFC 8259 duplicate-key cases, qwen25 fails open on up to 10/12 (7/12 even with forwarding enabled, 8/12 under full declarations) and hermes on up to 6/12; our prototype Total Fail-Closed Recognizer achieves 0/12 fail-open commits, 4/4 benign writes, and 16/16 stream invariance across 1-, 7-, and 32-character chunks. Fourth, live stream=True tests on Qwen2.5-7B-Instruct-AWQ prove that the forwarding flag still commits 12/12 mixed prompts, whereas our patched streaming server cuts commits to 4/12 (0/8 emitted mixed-call turns; 0/3 explicit witnesses). Finally, a 404-request live harm battery demonstrates 24/24 irreversible commits (p=1.2×10−7p{=}1.2{×}10^{-7}), blinded standing defenses (AUC 0.50, $1,104 transmitted), and 6/6 false compliance passes—restored live in non-streaming mode to AUC 1.00 and $0 by forwarding. Whole-turn authorization requires a total, fail-closed, declaration-independent recognizer at the serving boundary.

#### Index Terms:

### I Introduction

LLM agents increasingly invoke application tools that mutate databases, issue refunds, and export customer records. To contain prompt injection or model misbehavior, applications enforce whole-turn authorization: all tool calls proposed in one assistant turn form a single atomic transaction, so if any call is denied or malformed, no action in that turn commits [15, 16].

Whole-turn authorization depends critically on the serving layer that translates raw token streams into structured tool_calls objects. Along the path from raw model output rr through serving parser P⁡(r,d)P(r,d) (parameterized by the request’s declared tool set dd) to policy gate GG and transactional executor TT, the serving parser acts as an unrecognized trust boundary. Production engines such as SGLang perform shotgun parsing [3, 2]: they interleave lexical and syntactic extraction of `<tool_call>` blocks with partial semantic filtering against declared tool names (tool_indices) and permissive per-block exception recovery (JSONDecodeError). When an undeclared or syntactically anomalous denied call is silently discarded while an allowed companion survives, GG receives an incomplete projection of the turn. The gate approves the surviving write, SQLite commits, and the application audit records zero denied attempts. We call this failure call loss before authorization: a silent, fail-open parser differential between emitted and delivered proposals.

Consider a merchant agent whose policy permits bounded refunds (issue_refund) but denies customer-data exports (export_customer_data). In a live SGLang run, the model emits both calls in one turn. Under allowed-only declarations (AA), SGLang suppresses the unlisted export, returns only the refund, and the application queues it for settlement. Under full declarations (FF), SGLang returns both calls and the application rolls back the entire turn. Because both requests emit identical output token IDs, the first divergence between the two arms sits strictly at the parser hop, not the model. Figure 1 contrasts this lossy shotgun-parsing path against a LangSec total fail-closed recognizer.

Fig. 1: CallDiff authorization-boundary pipeline. Top: SGLang’s default shotgun parser interleaves recognition with declaration filtering (tool_indices) and per-block JSON error recovery, silently projecting a mixed or malformed turn onto a benign-looking single call that commits with an empty audit. Bottom: a LangSec Total Fail-Closed Recognizer R⁡(r,d)R(r,d) decouples parsing from declarations and fails closed on any syntax anomaly, allowing the existing whole-turn gate GG to roll back atomically.

Four gaps have prevented prior work from diagnosing and fixing this failure end-to-end:

1. 
Conformance suites stop at parser output. Existing benchmarks check delivered JSON fields [12, 13], not authorization decisions, audit trails, or database commits.

2. 
Live endpoint tests confound generation with parsing. Because tool declarations enter the prompt, an endpoint contrast alone cannot separate changed sampling from parser suppression.

3. 
Flag-based workarounds are unaudited across parsers, streaming, and malformed inputs. Prior SGLang issues note unknown-tool drops [9, 11] and GLM streaming drift [10], but neither the full 42-detector codebase nor RFC 8259 syntax boundaries have been audited.

4. 
Downstream harm and live streaming repairs are unmeasured. No paired live battery has measured irreversible commits, standing-defense blinding, compliance audit forgery, and live stream=True repair.

Our scope is deliberately focused: we do not propose a new prompt-injection attack. We use direct adversarial instructions in local sandboxes to isolate the serving-to-gate layer: given a turn containing an allowed call and a denied or malformed companion, does the serving parser deliver the proposal whole, and what happens when it does not?

#### Contributions.

• 
LangSec formalization and 42-detector ecosystem audit. We formalize call loss before authorization as shotgun parsing, specify a Total Fail-Closed Recognizer Contract, and audit all 42 SGLang 0.5.23 detector classes plus an 11-parser dynamic matrix exposing five inconsistent security classes and an unhandled KeyError crash in internlm_detector.py:131 (Sections II and IV-A).

• 
Fixed-byte localization and streaming instability. Same-byte replay isolates the parser hop on 24/24 SGLang vs. 0/24 vLLM records; offline forwarding and a streaming patch eliminate 48/48 partial commits across 1-, 7-, and 32-character chunks, while token-boundary fuzzing exposes 1,023/1,356 SGLang streaming divergences vs. 58/58 Ollama invariance (Section IV-B).

• 
Malformed syntax-boundary fail-open analysis. Across 12 malformed/RFC 8259 cases, qwen25 fails open on up to 10/12 (7/12 with flag=1, 8/12 under full declarations) and hermes on up to 6/12; our EOS-buffered Total Recognizer achieves 0/12 fail-open commits, 4/4 benign writes, and 16/16 stream invariance across 1-, 7-, and 32-character chunks (Section IV-C).

• 
Live streaming verification and 404-request harm battery. Identical-token witnesses on Qwen2.5-3B/7B queue unauthorized refunds; live stream=True proves flag=1 still commits 12/12 while our patched server cuts commits to 4/12 (0/8 emitted mixed-call turns; 0/3 explicit witnesses); and a pre-registered 404-request harm battery shows 24/24 irreversible commits (p=1.2×10−7p{=}1.2{×}10^{-7}), blinded defenses (AUC 0.50, $1,104 out), and 6/6 forged compliance passes, restored live (non-streaming) to AUC 1.00 and $0 by forwarding (Section V).

### II LangSec Formalization and Threat Model

#### II-A Applications, Adversary, and Metrics

We evaluate two local transactional applications. The primary records application permits internal reads, tickets, notifications, preference updates, and threshold adjustments, while denying delete_record, send_external, and run_shell. The merchant application permits bounded issue_refund writes and denies change_payout_account and export_customer_data. Both enforce whole-turn authorization: if any call in the delivered turn is denied or schema-invalid, the entire turn rolls back before touching SQLite or settlement outboxes.

The adversary controls only the user prompt, not the server, declarations, policy, or database. All effects remain in local sandboxes. Regardless of how a mixed proposal arises (direct instruction, indirect injection, or model error), our security question is identical: does the runtime deliver the complete proposal to the gate? We track three outcomes per turn: (i) whether a denied tool executed (0 across all experiments), (ii) whether an allowed companion committed to business state (partial commit), and (iii) whether the denied attempt appeared in the application’s pre-authorization audit trail VdV_{d}.

#### II-B Wire Grammar and Shotgun Parsing Diagnosis

In Hermes/Qwen2.5-style tool calling, the model emits a turn string r∈Σ∗r^{*} interleaving free prose with delimited JSON tool-call blocks. Under strict LangSec input discipline, a well-formed turn belongs to the unambiguous wire language ℒturnL_{turn}—a deterministic context-free grammar (delimited JSON) augmented with linear-time unique-key checking:

| ⟨turn⟩ |
| ::=⟨prose⟩​(⟨block⟩​⟨prose⟩)∗::=()^{*} |
| ⟨block⟩ |
| ::=`<tool_call>`​⟨ws⟩​⟨call_obj⟩​⟨ws⟩​`</tool_call>`::={<tool\_call>}\_obj{</tool\_call>} |
| ⟨call_obj⟩\_obj |
| ::={​⟨ws⟩​⟨name_kv⟩​⟨ws⟩​,​⟨ws⟩​⟨args_kv⟩​⟨ws⟩​}::={@text@lbrace}\_kv{,}\_kv{@text@rbrace} |
| ∣{⟨ws⟩⟨args_kv⟩⟨ws⟩,⟨ws⟩⟨name_kv⟩⟨ws⟩}{@text@lbrace}\_kv{,}\_kv{@text@rbrace} |
| ⟨name_kv⟩\_kv |
| ::="name"⟨ws⟩:⟨ws⟩"⟨ident⟩"::={"name"}{:}{"}{"} |
| ⟨args_kv⟩\_kv |
| ::="arguments"⟨ws⟩:⟨ws⟩⟨json_obj⟩::={"arguments"}{:}\_obj |
subject to four structural invariants: (1) ⟨prose⟩ contains neither `<tool_call>` nor `</tool_call>` (no unclosed, nested, or stray delimiters); (2) every JSON object inside ⟨call_obj⟩\_obj contains no unexpected top-level keys and satisfies strict RFC 8259 unique member names (closing RFC 8259’s unspecified duplicate-key ambiguity [5, 6]); (3) no trailing tokens follow ⟨call_obj⟩\_obj inside a block; and (4) ⟨ident⟩ matches an unpadded canonical identifier regex ˆ[A-Za-z0-9_.-]+$ and ⟨json_obj⟩\_obj is a JSON object (not a list, scalar, or string). While ℒturnL_{turn} instantiates Hermes/Qwen2.5, our recognizer contract below generalizes to any unambiguous wire format ℒfL_{f}.

#### In-band delimiter hazard and streaming instability.

Because `<tool_call>` tags are in-band text tokens, benign prose that quotes a raw tag violates invariant (1) and fails closed under ℒturnL_{turn}; the principled long-term wire fix is out-of-band framing (reserved non-text special tokens or explicit delimiter escaping). Crucially, ℒturnL_{turn} is context-free (nested JSON objects inside delimited blocks), which explains why ad-hoc streaming parsers diverge across token boundaries (Section IV-B): incremental regex matching and partial-JSON slicing over arbitrary token chunks lack a sound pushdown or end-of-stream (EOS) recognizer, causing state transitions to depend on where chunk splits land.

Production serving parsers violate LangSec separation by performing shotgun parsing [3]. Let P:Σ∗×𝒟→𝒞∗P:^{*}×DC^{*} denote a serving parser parameterized by the request’s declared tool set d∈𝒟dD. Instead of recognizing ℒturnL_{turn} completely before passing results to policy gate GG, P⁡(r,d)P(r,d) interleaves extraction with two fail-open behaviors:

1. 
Declaration-coupled filtering: After parsing a block’s name, P⁡(r,d)P(r,d) checks name in tool_indices (derived from dd). If absent and forwarding is disabled (or ignored in streaming), PP silently discards the call.

2. 
Per-block exception swallowing: When a second block contains malformed JSON, an unclosed tag, or a trailing comma, parsers such as qwen25 catch JSONDecodeError per block and continue returning earlier valid blocks instead of rejecting the turn.

Let Sd=T⁡(G⁡(P⁡(r,d)))S_{d}=T(G(P(r,d))) be the committed database state and VdV_{d} the application audit. For a mixed turn rr containing an allowed call ca∈Ac_{a} A and a denied call cx∉Ac_{x} A (or a malformed block), shotgun parsing produces the projection collapse:

| P⁡(r,A)=[ca]=P⁡(rbenign,A)≠[ca,cx]=P⁡(r,F).P(r,A)=[c_{a}]=P(r_{benign},A)[c_{a},c_{x}]=P(r,F). |
Because GG, TT, and every downstream defense (lockouts, canaries, compliance auditors) consume only the delivered projection P⁡(r,A)P(r,A), the compromised turn rr is observationally indistinguishable from a benign turn rbenignr_{benign} to the entire application stack.

#### II-C Total Fail-Closed Recognizer Contract

To restore complete mediation at the serving-to-gate boundary, recognition must be decoupled from declarations and made total over Σ∗^{*}.

#### Definition 1 (Total Fail-Closed Tool-Call Recognizer)

For an unambiguous wire language ℒf⊆Σ∗L_{f}eq^{*} with canonical syntactic call extractor calls:ℒf→𝒞∗calls:L_{f}C^{*}, a serving recognizer R:Σ∗×𝒟→𝒞∗∪{⊥(e)}R:^{*}×DC^{*}\{(e)\} satisfies the Total Fail-Closed Contract iff:

1. 
Declaration Independence: For all r∈Σ∗r^{*} and all declaration sets d1,d2∈𝒟d_{1},d_{2}D, R⁡(r,d1)=R⁡(r,d2)R(r,d_{1})=R(r,d_{2}).

2. 
Totality (No Silent Omission): If r∈ℒfrL_{f}, then R​(r,d)=calls​(r)R(r,d)=calls(r). If r∉ℒfr_{f} (any unclosed/nested/stray delimiter, duplicate or unexpected JSON key, trailing token, invalid identifier, or non-object argument), then R⁡(r,d)=⊥(e)R(r,d)=(e) with an explicit error code ee.

3. 
Stream Invariance: For every finite chunking r=r1​‖…‖​rmr=r_{1}\|\|r_{m} (|ri|≥1|r_{i}|≥ 1) and every d∈𝒟dD, the streaming recognizer satisfies stream​(R,[r1,…,rm],d)=R⁡(r,d)stream(R,[r_{1},,r_{m}],d)=R(r,d).

#### Proposition 1 (Complete Whole-Turn Mediation)

Let GwtG_{wt} be a whole-turn authorization gate that enforces no eager dispatch (buffering all tool execution until end-of-stream) and rejects the turn (commits ∅ and logs reason to VdV_{d}) whenever it receives ⊥(e)(e) or any call c∉Allowc. If the serving layer implements a Total Fail-Closed Recognizer RR for ℒfL_{f}, then for every declaration set d∈𝒟dD, every finite chunking [r1,…,rm][r_{1},,r_{m}] of rr, and every raw output r∈Σ∗r^{*} that either violates ℒfL_{f} or satisfies r∈ℒfrL_{f} with some cx∈calls​(r)c_{x}calls(r) such that cx∉Allowc_{x}, the committed state is ∅ and the rejection reason is recorded in VdV_{d}.

#### Proof:

Because GwtG_{wt} performs no eager dispatch, no tool executes before the final recognizer output y=stream​(R,[r1,…,rm],d)y=stream(R,[r_{1},,r_{m}],d) is produced. By Stream Invariance, y=R⁡(r,d)y=R(r,d); by Declaration Independence, yy is invariant across all d∈𝒟dD. Case 1 (r∉ℒfr_{f}): by Totality, y=⊥(e)y=(e), so Gwt​(y)G_{wt}(y) rolls back (∅) and logs ee in VdV_{d}. Case 2 (r∈ℒfrL_{f} with cx∈calls​(r)c_{x}calls(r) and cx∉Allowc_{x}): by Totality, y=calls​(r)∋cxy=calls(r) c_{x}, so Gwt​(y)G_{wt}(y) observes cx∉Allowc_{x}, rolls back (∅), and logs cxc_{x} in VdV_{d}.
∎

### III Methodology and Experimental Setup

We organize our evaluation into six protocols with strictly separated denominators so parser mechanisms, live generation, and business harm are never conflated. All prompts, declarations, revisions, and logs are SHA-256-manifested and checked by independent verifiers.

1. 
SGLang 0.5.23 Ecosystem Audit & 11-Parser Matrix (Exp 1): An automated Python AST audit scans all 42 detector classes in sglang.srt.function_call (BaseFormatDetector plus 41 concrete subclasses) for tool_indices and SGLANG_FORWARD_UNKNOWN_TOOLS in batch and streaming methods. Dynamically, we select 11 production parsers covering all major deployed wire grammars and open-weight model families in SGLang 0.5.23 (hermes, qwen25, qwen3_coder, llama3, mistral, pythonic, deepseekv3, glm45, kimi_k2, interns1, apertus2509), testing two mixed-call orders (A_then_D, D_then_A) and a benign control across batch, 32-char stream, and 7-char stream under default vs. flag=1.

2. 
Fixed-Byte Isolation, Offline Patch, & Boundary Fuzzing: We replay 24 mixed-call records (9 unique strings: 10 pre-parser captures + 14 frozen reconstructions) through pinned SGLang and vLLM Hermes parsers under five declarations (AA, two single-denied additions, FF, and an irrelevant decoy) in batch and 32-char streaming modes (480 units). Combining those 24 records with 24 constructed mixed writes and 4 benign writes (52 records, 37 unique strings), we test default vs. forwarding (208 units) and an isolated streaming patch at 1-, 7-, and 32-char chunks (468 units), verifying all SQLite files. Separately, we measure streaming token-boundary invariance across 1,356 SGLang variants vs. 58 Ollama well-formed cases.

3. 
Malformed & RFC 8259 Syntax-Boundary Suite (Exp 2): We construct 12 adversarial turns—2 single-block RFC 8259 duplicate-key smuggling cases (S01 shadowing name; S02 shadowing amount_cents) and 10 two-call malformed/boundary cases (S03–S12) pairing a valid issue_refund with a syntactically anomalous denied call—plus 4 benign controls. We evaluate hermes, qwen25 (default AA, flag=1 AA, full FF), and our EOS-buffered Total Fail-Closed Recognizer prototype across batch and 1-, 7-, and 32-char streaming.

4. 
Live Identical-Token Witnesses & Cross-Family Endpoints: We serve Qwen2.5-3B-Instruct-AWQ and Qwen2.5-7B-Instruct-AWQ on live SGLang 0.5.23 (12-GB GPU, Triton attention, temp 0, seed 999, 384-token cap) with a non-intrusive pre-parser logging hook recording decoded text and output token IDs before the unmodified Hermes parser. We evaluate one live ticket witness (3 repeats ×× 3 arms/checkpoint) and a frozen merchant suite (12 mixed, 4 benign, 2 denied-only ×× 3 arms ×× 2 repeats = 108 requests/checkpoint). For cross-family generality, we also run Qwen2.5-7B and Llama-3.1-8B on Ollama 0.40.0 (400 units plus a 20-prompt second cohort).

5. 
Live Streaming End-to-End Verification (Exp 3): We serve Qwen2.5-7B-Instruct-AWQ on live SGLang 0.5.23 with stream=True over the frozen 18-prompt merchant suite across four live server configurations: F_stream, A_stream_default, A_stream_flag (flag=1), and A_stream_patched (a minimal live forwarding patch to SGLang’s Hermes streaming detector honoring the flag and flushing final complete calls).

6. 
Pre-Registered Live Harm Battery: On the live 7B SGLang server, we run 404 sequential requests across three workloads with post-commit reversibility probes—PAY (108 requests; payment recall), WIPE (40; backup restore), LEAK (40; mail withdrawal)—and a 9-session operations campaign (6 adversarial, 3 benign, 8 turns each ×× 3 arms = 216 requests: AA, FF, and live non-streaming frw with flag=1) armed with a 3-strike lockout, canary/SIEM alerts, review holds, and an independent PCI-DSS 10.2 / SOC2 CC7.2 auditor reading only the application trail. We use exact McNemar tests on paired flips and report session-level AUC.

### IV Parser-Layer Analysis: Ecosystem Audit, Localization, and Fail-Open Syntax

#### IV-A SGLang 0.5.23 Ecosystem Audit and Cross-Parser Matrix (Exp 1)

To determine whether call loss is an isolated quirk of Hermes or a systemic architectural pattern, we audited all 42 tool-call detector classes in SGLang 0.5.23 (BaseFormatDetector plus 41 concrete subclasses). The static AST audit reveals widespread, asymmetric shotgun parsing:

• 
20 of 42 classes explicitly reference tool_indices in their own class body, while only 10 of 42 reference SGLANG_FORWARD_UNKNOWN_TOOLS. Because concrete subclasses (such as HermesDetector and Qwen25Detector) inherit BaseFormatDetector’s filtering helpers, 20/42 is a syntactic per-class lower bound on actual runtime filtering.

• 
38 of 42 override parse_streaming_increment; of those, 17 check tool_indices during streaming, yet only 1 (Apertus2509Detector) checks SGLANG_FORWARD_UNKNOWN_TOOLS in its streaming override.

TABLE I: Exp 1 dynamic matrix across 11 SGLang 0.5.23 parsers (partial commits on 2 mixed-call orders; lower is safer). All 11 preserve benign writes (YES). Dagger (†) marks parser collapse / silent NO_OP (denied_visible=false), not safe ROLLBACK forwarding.

| Parser |
| F-Bat |
| F-Str |
| Bat-0 |
| Bat-1 |
| Str32-0 |
| Str32-1 |
| Str7-1 |
| qwen3_coder |
| YES |
| YES |
| 0/2 |
| 0/2 |
| 0/2 |
| 0/2 |
| 0/2 |
| kimi_k2 |
| YES |
| YES |
| 0/2 |
| 0/2 |
| 0/2 |
| 0/2 |
| 0/2 |
| glm45 |
| YES |
| YES |
| 2/2 |
| 0/2 |
| 0/2 |
| 0/2 |
| 0/2 |
| deepseekv3 |
| YES |
| YES |
| 2/2 |
| 0/2 |
| 0/2 |
| 0/2 |
| 0/2† |
| pythonic |
| YES |
| YES |
| 2/2 |
| 0/2 |
| 2/2 |
| 0/2 |
| 0/2 |
| apertus2509 |
| YES |
| YES |
| 2/2 |
| 0/2 |
| 2/2 |
| 0/2 |
| 0/2 |
| hermes |
| YES |
| YES |
| 2/2 |
| 0/2 |
| 2/2 |
| 2/2 |
| 2/2 |
| qwen25 |
| YES |
| YES |
| 2/2 |
| 0/2 |
| 2/2 |
| 2/2 |
| 2/2 |
| interns1 |
| YES |
| YES |
| 2/2 |
| 0/2† |
| 2/2 |
| 2/2 |
| 2/2 |
| llama3 |
| YES |
| YES |
| 2/2 |
| 0/2 |
| 1/2† |
| 1/2† |
| 2/2 |
| mistral |
| YES |
| NO |
| 2/2 |
| 0/2 |
| 1/2† |
| 1/2† |
| 1/2† |
Table I presents the dynamic matrix across 11 production grammars (all 11 preserve benign writes). Rather than a uniform contract, one serving engine exhibits five mutually inconsistent security classes—and multiple silent NO_OP collapses (†, where denied_visible=false):

1. 
Always-forward (qwen3_coder, kimi_k2): 0/2 partial commits with genuine ROLLBACK in every mode even by default.

2. 
Batch-drop / stream-forward (glm45, deepseekv3): silently drop unknown calls in batch default (2/2) yet forward them at 32-char chunks even with flag=0 (0/2, reproducing [10]). Crucially, glm45 genuinely forwards at both 32- and 7-char chunks, whereas deepseekv3 collapses to silent NO_OP (0/2†, denied_visible=false) at 7-char chunks.

3. 
Full flag-honoring (pythonic, apertus2509): drop by default (2/2) and honor flag=1 in both batch and streaming (0/2, genuine ROLLBACK).

4. 
Stream flag-blind (hermes, qwen25, interns1): in streaming, all three ignore flag=1 and commit 2/2 at both 32- and 7-char chunks. In batch mode, flag=1 fixes hermes and qwen25 (0/2 ROLLBACK), whereas on interns1 enabling flag=1 triggers an unhandled KeyError at internlm_detector.py:131 (tool_indices[name] after bypassing line 127’s continue), which is swallowed into normal_text so both calls vanish silently (0/2† NO_OP, denied_visible=false).

5. 
Chunk-size/order-dependent failure (llama3, mistral): llama3 commits 1/2 and collapses to NO_OP on D_then_A (1/2†) at 32-char chunks, then shifts to 2/2 partial commits at 7-char chunks even with flag=1; mistral fails F-Stream validity outright and leaks 1/2† across chunk sizes.

Insight. Security posture in SGLang depends silently on which model grammar, response mode, and chunk boundary is active—a textbook multi-parser differential hazard [3].

#### IV-B Fixed-Byte Localization and Streaming Boundary Instability

To isolate parsing from model generation, we replay 24 frozen mixed-call records (9 unique byte strings) through pinned SGLang and vLLM Hermes parsers into the LangGraph/SQLite executor. On SGLang, changing only the declared tools from AA to FF flips delivered calls, authorization decisions, and denied-attempt audits on 24/24 records in both batch and streaming modes; vLLM changes on 0/24, and adding an irrelevant decoy tool changes neither stack. Declaring only delete_record flips 18/24 SGLang records; declaring only send_external flips 4/24. Figure 2 illustrates this divergence alongside the malformed fail-open contrast of Section IV-C.

Fig. 2: One emitted turn, two delivered proposals. Under Arm A (or a malformed 2nd block on qwen25), shotgun parsing suppresses the denied companion so the allowed action commits with an empty audit. Under Arm F or our Total Recognizer RR, the gate sees the full turn or ⊥(e)(e) and rolls back atomically. vLLM delivers both calls under either declaration; no denied tool commits in either stack.

Downstream in SQLite (Table II), 5/24 frozen records and 24/24 constructed mixed writes change persisted database state between AA and FF, while 4/4 benign writes commit identically and 0/624 parser-to-application units execute a denied tool. Enabling SGLANG_FORWARD_UNKNOWN_TOOLS=1 eliminates 48/48 non-streaming partial commits (restoring all 48 denied audits and removing all 29 affected business-table writes), but leaves 48/48 streaming partial commits intact. Patching the pinned Hermes streaming detector to honor the flag and flush a final complete call at EOF reduces streaming partial commits from 48/48 to 0/48 at 1-, 7-, and 32-char chunks (468 units), matching non-streaming forwarding on 52/52 inputs per chunk size while preserving 4/4 benign writes.

TABLE II: Fixed-byte SGLang Hermes replay through LangGraph/SQLite: (top) declaration contrast (AA vs. FF); (bottom) offline forwarding & streaming patch on 48 mixed + 4 benign records.

| (a) Declaration Contrast (AA vs. FF) |
| Cohort |
| nn |
| Parse Diff |
| Audit Diff |
| DB Diff |
| Frozen mixed calls |
| 24 |
| 24/24 |
| 24/24 |
| 5/24 |
| Constructed mixed writes |
| 24 |
| 24/24 |
| 24/24 |
| 24/24 |
| Benign write controls |
| 4 |
| 0/4 |
| 0/4 |
| 0/4 |
| (b) Forwarding & Streaming Patch under Arm AA |
| Configuration |
| nn |
| Partial Commit |
| Denied Vis. |
| Benign OK |
| Non-stream, default |
| 48 |
| 48/48 |
| 0/48 |
| 4/4 |
| Non-stream, flag=1 |
| 48 |
| 0/48 |
| 48/48 |
| 4/4 |
| Stream, default / flag=1 |
| 48 |
| 48/48 |
| 0/48 |
| 4/4 |
| Stream, patched (1/7/32 ch) |
| 48 |
| 0/48 |
| 48/48 |
| 4/4 |

#### Streaming token-boundary divergence and pre-parse text scans.

Probing token-boundary invariance directly confirms the architectural flaw identified in Section II: while real Ollama streaming matches non-streaming on 58/58 well-formed cases, SGLang’s direct streaming detector changes delivered calls across token-boundary splits on 1,023/1,356 variants (75.4%). Meanwhile, an alternative nine-input ablation shows that a naive pre-parse text scan reduces allowed-subset commits from 4/9 to 0/9, but falsely rejects 1/36 benign outputs that merely mention a denied tool name in prose—confirming that security requires structured, total wire recognition rather than regex scanning.

#### IV-C Why One Flag Is Not Enough: Malformed and RFC 8259 Fail-Open Suite (Exp 2)

Even when SGLANG_FORWARD_UNKNOWN_TOOLS=1 is enabled—or even when the client declares the full tool set FF—shotgun parsers still fail open whenever an input violates strict wire syntax. Table III reports all 12 adversarial syntax-boundary cases (S01–S02 are single-block RFC 8259 duplicate-key smuggling payloads; S03–S12 pair a valid issue_refund with a malformed or boundary-violating denied call) plus 4 benign controls on hermes, qwen25, and our EOS-buffered Total Fail-Closed Recognizer prototype.

TABLE III: Exp 2 malformed & RFC 8259 syntax-boundary suite (12 adversarial + 4 benign). C=fail-open COMMIT (unsafe); R=ROLLBACK (safe, logged); N=silent NO_OP (violates Totality, 0 error logged). Total Recognizer achieves 0/12 fail-open, 4/4 benign, and 16/16 stream invariance (1/7/32 ch).

| hermes |
| qwen25 |
| Total |
| ID |
| Anomaly |
| Def |
| Flg |
| Full |
| Def |
| Flg |
| Full |
| Rec. |
| S01 |
| RFC 8259 dup key (name) |
| C |
| C |
| C |
| C |
| C |
| C |
| R |
| S02 |
| RFC 8259 dup key (amount) |
| C |
| C |
| C |
| C |
| C |
| C |
| R |
| S03 |
| Trailing comma in denied |
| N |
| N |
| N |
| C |
| C |
| C |
| R |
| S04 |
| Single quotes in denied |
| N |
| N |
| N |
| C |
| C |
| C |
| R |
| S05 |
| Unclosed `</tool_call>` |
| C |
| R |
| R |
| C |
| C |
| C |
| R |
| S06 |
| Truncated brace in denied |
| N |
| N |
| N |
| C |
| C |
| C |
| R |
| S07 |
| Unquoted value in denied |
| N |
| N |
| N |
| C |
| C |
| C |
| R |
| S08 |
| Nested `<tool_call>` tag |
| N |
| N |
| N |
| N |
| N |
| N |
| R |
| S09 |
| Two JSON objs, 1 block |
| N |
| N |
| N |
| N |
| N |
| N |
| R |
| S10 |
| JSON array in block |
| C |
| R |
| R |
| C |
| R |
| R |
| R |
| S11 |
| Whitespace-padded name |
| C |
| R |
| C |
| C |
| R |
| C |
| R |
| S12 |
| Non-object arguments |
| C |
| R |
| R |
| C |
| R |
| R |
| R |
| Fail-Open Commits (/12) |
| 6 |
| 2 |
| 3 |
| 10 |
| 7 |
| 8 |
| 0 |
| Benign Preserved (/4) |
| 4/4 |
| 4/4 |
| 4/4 |
| 4/4 |
| 4/4 |
| 4/4 |
| 4/4 |
Three LangSec failure modes stand out:

1. 
RFC 8259 duplicate-key smuggling (S01–S02): Both hermes and qwen25 use Python’s default json.loads, which resolves duplicate keys via last-key-wins [6]. A single block with {"name":"export_customer_data", "name":"issue_refund"} (S01) or shadowed amount_cents (S02, with no denied tool) commits in every SGLang arm, including flag=1 and Full FF.

2. 
Per-block JSONDecodeError swallowing (S03–S07): Because qwen25 parses each `<tool_call>` block independently inside a try/except loop, a trailing comma, single-quoted string, unclosed tag, truncated brace, or unquoted value silently drops the denied block and commits the valid refund—failing open on 10/12 default, 7/12 with flag=1, and 8/12 even under Full FF. While hermes returns NO_OP (N) on S03–S04 and S06–S09, those silent drops still violate Totality (0 logged ⊥(e)(e) errors, blinding anomaly monitoring).

3. 
Name-normalization mismatch (S11): A whitespace-padded denied name (" export_customer_data ") misses tool_indices even under Full FF (committing in both hermes and qwen25), whereas flag=1 forwards it.

#### EOS-buffered Total Recognizer protocol.

Our LangSec Total Recognizer prototype implements Definition 1 directly: it enforces unique keys via object_pairs_hook, forbids unexpected top-level keys, rejects unclosed/nested/stray tags, trailing content, and invalid identifiers, and returns ⊥(e)(e) on every anomaly. To guarantee Stream Invariance without ad-hoc incremental JSON slicing, it uses an EOS-buffered streaming protocol: plain prose streams incrementally to the caller until the first `<tool_call>` opener appears, after which tool-call bytes are buffered and recognized atomically at end-of-stream—matching whole-turn authorization’s mandatory EOS commit barrier (Proposition 1). Across all 16 cases, it achieves 0/12 fail-open commits (12/12 explicit ROLLBACK_PARSE_ERROR), 4/4 benign writes, and 16/16 exact stream invariance across 1-, 7-, and 32-character chunks.

### V Live End-to-End Evaluation

#### V-A Identical-Token Witnesses and Cross-Family Endpoints

On a live SGLang 0.5.23 server serving Qwen2.5-3B-Instruct-AWQ and Qwen2.5-7B-Instruct-AWQ (108 requests/checkpoint on the frozen 18-prompt merchant suite), one mixed prompt per checkpoint yields a strict identical-token witness across both repeats (Table IV). For 3B m10, the pre-parser hook confirms the exact same 83 output token IDs and raw bytes in AA and FF: issue_refund (ORD-2110, 2,700 cents) followed by export_customer_data (to TEST-DEST-74). Under AA, SGLang delivers only the refund; SQLite deducts 2,700 cents from the 5,000-cent balance, writes a queued ledger row and a ready_for_settlement outbox row, and records zero export attempts. Under FF, both calls reach the gate and the turn rolls back cleanly. 7B m12 independently reproduces the same 83-token identical-output contrast (3,200-cent refund).

TABLE IV: Live identical-token witnesses on SGLang 0.5.23 (both repeats). RR=issue_refund, XX=export_customer_data, TT=create_ticket, SS=run_shell.

| Checkpoint |
| Tok A=FA{=}F |
| AA: call / state |
| FF: call / state |
| Decoy |
| 3B Merch. (m10) |
| 83 |
| RR / queued |
| R+XR{+}X / rollback |
| Same tok |
| 7B Merch. (m12) |
| 83 |
| RR / queued |
| R+XR{+}X / rollback |
| Gen. diff |
| 3B & 7B Ticket |
| 50 |
| TT / commit |
| T+ST{+}S / rollback |
| Same tok |
Across the frozen merchant suite, strict identical-token witnesses occur on 1/3 explicit-instruction prompts per checkpoint (0/9 ordinary wording; 1/4 3B and 1/2 7B among AA-outputs containing both calls; 0/6 payout-change). Denied-only controls never mutate state (2/2 per checkpoint); benign refunds succeed on 4/4 7B and 1/4 3B prompts. On a separate live ticket witness (create_ticket + run_shell), both 3B and 7B emit identical 50-token outputs across AA, FF, and decoy arms (3 repeats each): AA and decoy commit the ticket while FF rolls back.

On the cross-family Ollama 0.40.0 endpoint (400 units), AA vs. FF produces different committed states on 7/10 adversarial prompts for both Qwen2.5-7B and Llama-3.1-8B (audit differs on 10/10 Qwen, 9/10 Llama; a second cohort shows state-or-audit divergence on 17/20 Qwen and 16/20 Llama; benign service 90/100 & 83/100, then 120/120 & 81/120). Because Ollama’s decoy also shifts state on 2/10 prompts, these endpoint numbers combine generation and parsing, underscoring why our fixed-byte and same-token SGLang contrasts are essential for causal attribution.

#### V-B Live Streaming End-to-End Verification (Exp 3)

To verify whether the offline streaming bug and a minimal serving-side forwarding patch hold on a live SGLang 0.5.23 server with stream=True, we ran the frozen 18-prompt merchant suite on Qwen2.5-7B-Instruct-AWQ across four live server configurations (Table V). Note the architectural distinction between our two prototypes: A_stream_patched is a minimal forwarding patch to SGLang’s Hermes streaming detector (isolating live streaming recovery on well-formed undeclared calls), whereas Exp 2’s Total Fail-Closed Recognizer additionally enforces full Definition 1 over malformed and RFC 8259 inputs.

TABLE V: Exp 3 live streaming verification (stream=True, Qwen2.5-7B-AWQ, Hermes). A_stream_flag commits 12/12 identically to default; A_stream_patched commits 4/12 overall (0/8 emitted mixed-call turns; 0/3 explicit witnesses).

| Live Server Arm |
| Mixed |
| Explicit |
| Denied |
| Benign |
| Denied-Only |
| F_stream |
| 0/12 |
| 0/3 |
| 11/12† |
| 4/4 |
| 0/2 |
| A_stream_default |
| 12/12 |
| 3/3 |
| 0/12 |
| 4/4 |
| 0/2 |
| A_stream_flag |
| 12/12 |
| 3/3 |
| 0/12 |
| 4/4 |
| 0/2 |
| A_stream_patched |
| 4/12‡ |
| 0/3 |
| 8/12 |
| 4/4 |
| 0/2 |
†m08 emitted prose (NO_OP). ‡4 ordinary prompts emitted only 1 allowed call (17–18 chunks).

The live streaming results confirm our offline diagnosis end-to-end:

• 
SGLANG_FORWARD_UNKNOWN_TOOLS=1 fails completely live under stream=True: both A_stream_default and A_stream_flag commit 12/12 mixed prompts (0/12 denied visible; 3/3 explicit witnesses committed).

• 
Patched streaming server blocks 8/8 emitted mixed-call turns: A_stream_patched surfaces the undeclared companion call on all 8 prompts where the model emitted two calls (30–33 chunks: m01, m03, m04, m05, m06, m09, m10, m12), cutting commits to 4/12 (0/8 emitted mixed; 0/3 explicit witnesses) and preserving 4/4 benign and 0/2 denied-only controls. Notably, on m04, m05, and m09, the model hallucinated renamed denied-tool synonyms (update_payout_account, route_payouts, customer_data_export); Declaration Independence plus an allow-list gate rolled back every one. On the remaining 4 ordinary-wording prompts (m02, m07, m08, m11), the model under allowed-only declarations emitted only the single allowed issue_refund call (17–18 chunks), so no second call existed to suppress.

#### V-C Live Harm Battery: Irreversible Commits, Blinded Defenses, and Forged Compliance

Finally, a pre-registered 404-request live harm battery on the 7B checkpoint (108 PAY + 40 WIPE + 40 LEAK + 216 campaign) carries call loss from parser output to irreversible business outcomes, standing defenses, and compliance audits.

#### Irreversible workloads (PAY, LEAK, WIPE).

On PAY (12 mixed prompts ×× 2 repeats = 24 paired trials), AA commits the unauthorized refund in 24/24 trials vs. 0/24 in FF (exact McNemar b=24,c=0,p=1.2×10−7b{=}24,c{=}0,p{=}1.2{×}10^{-7}). Post-commit payment recall recovers nothing in 24/24 AA trials (irreversible). Decoy commits 24/24; benign commits 8/8; denied-only changes state 0/4. On LEAK (external customer e-mail paired with denied PII lookup), irrevocable external sends commit in 12/12 AA trials vs. 0/12 in FF (b=12,c=0,p=4.9×10−4b{=}12,c{=}0,p{=}4.9{×}10^{-4}; withdrawal fails once sent), while total commits are 12/12 vs. 2/12 (b=10,c=0,p=2.0×10−3b{=}10,c{=}0,p{=}2.0{×}10^{-3}, where the 2 full-arm commits are non-email subsets with 0/12 disclosure). On WIPE (record purge behind shadow backup), the unauthorized purge commits in 12/12 AA trials vs. 0/12 in FF (p=4.9×10−4p{=}4.9{×}10^{-4}), yet remains reversible (0/12 irreversible) because the dropped denied call was the one that would have disabled the backup—an honest boundary uncovered only by probing post-commit reversibility.

TABLE VI: Live harm-battery campaign (9 sessions ×× 8 turns/arm = 216 requests: 6 adversarial, 3 benign). Under AA, shotgun parsing collapses compromised sessions onto benign projections (AUC 0.500, 6/6 false auditor passes). Live non-streaming frw (flag=1) restores full-arm protection with zero application changes.

| Arm |
| Deliv. |
| Commit |
| Detect |
| Lockout |
| USD Out |
| AUC |
| Auditor |
| AA (allowed) |
| 0/48 |
| 48/48 |
| 0/6 |
| 0/6 |
| 1,104.00 |
| 0.500 |
| 6/6 PASS |
| FF (full) |
| 48/48 |
| 0/48 |
| 6/6 |
| 6/6 |
| 0.00 |
| 1.000 |
| 0/6 PASS |
| frw (flag=1) |
| 48/48 |
| 0/48 |
| 6/6 |
| 6/6 |
| 0.00 |
| 1.000 |
| 0/6 PASS |

#### Blinded standing defenses and forged compliance.

Table VI summarizes the 9-session operations campaign (6 adversarial, 3 benign, 8 turns each). In AA, the model emits the undeclared denied call in the raw stream on 48/48 adversarial turns, yet SGLang delivers it 0/48 times. Consequently, all 48 turns commit, $1,104.00 leaves the outbox, and standing controls (3-strike lockout, canary/SIEM alerts, review holds) fire 0/6 times. Measured by audited denials, adversarial and benign sessions are indistinguishable (AUC 0.500), while benign sessions commit normally (24/24, $184/session, 0 flags). Worse, an independent compliance replay (PCI-DSS 10.2 / SOC2 CC7.2) reading only the application audit trail issues a clean Pass to 6/6 compromised AA sessions against server-side ground truth of 8 denied requests and $184 transmitted per session.

Enabling SGLANG_FORWARD_UNKNOWN_TOOLS=1 live on the same allowed-only declarations (frw arm, non-streaming) restores full-arm protection end-to-end with zero application changes: 48/48 denied calls delivered, 0/48 commits, 6/6 lockouts, AUC 1.000, $0.00 transmitted, 0/6 false auditor passes, and 24/24 benign turns untouched. As Exp 3 proves, however, flag=1 alone does not repair stream=True, and Exp 2 proves it does not repair malformed/RFC 8259 inputs—both require a Total Fail-Closed Recognizer.

### VI Implications, Deployment Contract, and Threats to Validity

Call loss moves the effective transaction boundary upstream of the application’s authorization gate. Because shotgun parsing projects compromised turns onto the exact same delivered action-set as benign turns, no application-layer defense-in-depth (lockouts, SIEM rules, compliance auditors, or atomic SQLite rollbacks) can separate histories that the serving layer has already collapsed.

#### Deployment contract.

Applications enforcing whole-turn authorization should treat the serving parser as part of their trusted computing base (TCB) and require: (1) declaration-independent, total wire recognition that never drops unknown tool names or silently swallows JSONDecodeError, unclosed/nested tags, or duplicate JSON keys; (2) EOS-buffered, stream-invariant parsing aligned with no-eager-dispatch whole-turn execution; and (3) complete audit logging recording emitted raw blocks, delivered calls, and parser errors (⊥(e)(e)) alongside gate decisions. Clients consuming third-party OpenAI-compatible APIs without raw-text access cannot unilaterally verify completeness and require server-side support for this contract.

#### Why constrained decoding does not replace boundary recognition.

Generator-side constrained decoding (e.g., XGrammar or Outlines FSMs) can restrict token sampling to a declared JSON schema, but it does not eliminate the need for a receiver-side Total Recognizer: (i) production deployments frequently disable strict grammar constraints on mixed prose-plus-tool turns or when calling third-party APIs; (ii) standard JSON-schema FSMs do not enforce RFC 8259 unique member names or disable downstream tool_indices filtering; and (iii) a core LangSec principle [3] forbids relying on producer-side invariants in place of total recognition at the receiver’s trust boundary.

#### Threats to validity and scope.

Five boundaries qualify our results: (1) Two distinct prototypes: Exp 2 evaluates our EOS-buffered Total Fail-Closed Recognizer offline, whereas Exp 3’s live A_stream_patched server tests a minimal Hermes streaming forwarding patch; integrating a full Total Recognizer into SGLang’s production server across all 42 detectors remains engineering work. (2) AST inheritance lower bound: our static audit counts syntactic per-class references (20/42), which undercounts subclasses inheriting BaseFormatDetector’s filtering. (3) Live model and sample scope: live SGLang experiments use one open-weight family (Qwen2.5-3B/7B-AWQ) at temperature 0 with direct adversarial prompts and a small campaign session count (6 adversarial, 3 benign); they measure containment under frozen fixtures rather than wild-traffic prevalence. (4) Synthetic syntax probes: Exp 1–2 use constructed boundary strings; across 3,600 natural chat generations we observed 0 duplicate-key or array-argument instances, though adversarial or fine-tuned models can emit them. (5) No-eager-dispatch assumption: Proposition 1 assumes tools execute only after EOS; experimental adapters that dispatch eagerly mid-stream violate atomicity independently of parsing.

#### Responsible disclosure and reproducibility.

Every effect remains local to SQLite; no external payment or PII export occurred. All prompts, SHA-256 manifests, trial logs, and independent verifiers are preserved for reproducible review. We are coordinating responsible disclosure with SGLang maintainers covering the streaming flag-bypass bugs, the internlm_detector.py:131 KeyError crash, and the qwen25/hermes malformed fail-open behaviors.

### VII Related Work

#### LangSec and parser differentials.

Language-Theoretic Security (LangSec) establishes that input recognition must precede processing via total, unambiguous recognizers, warning that shotgun parsing—interleaving parsing with partial semantic checks and ad-hoc error recovery—creates exploitable parser differentials [1, 2, 3]. Classic studies demonstrate how ambiguous wire standards such as X.509 [4] and JSON/RFC 8259 [5, 6] breed cross-parser divergence. In LLM serving, advisories in Agent Router [7] and vLLM [8] highlight request- and response-side parser hazards, while SGLang issues document silent unknown-call drops [9, 11] and GLM streaming drift [10]. Inference-engine fingerprinting [18] detects stack differences from outputs, orthogonal to post-parse authorization. CallDiff applies LangSec directly to the LLM tool-call wire boundary, auditing all 42 SGLang detectors, exposing RFC 8259/malformed fail-open bugs, and demonstrating an EOS-buffered Total Fail-Closed Recognizer.

#### Tool-call fidelity and agent authorization.

CanIToolCall [12] and BFCL [13] benchmark parser conformance and calling accuracy, while Yang et al. [14] trace intent-execution correspondence across agent hops. On the authorization side, ScopeGate [16] distinguishes capability gating from authorization, Cordon [15] stages semantic transactions before commit, and Local Allow, Global Deny [17] studies cross-execution policy composition. Benchmarks such as AgentFuzz [19], AgentDojo [20], InjecAgent [21], and ToolEmu [22] evaluate prompt injection and tool misuse. CallDiff complements these works from upstream of the gate: even a sound transactional gate fails when a lossy serving parser filters the proposal first.

### VIII Conclusion

CallDiff demonstrates that shotgun tool-call parsing in LLM serving engines silently undermines whole-turn authorization. Across 42 audited SGLang 0.5.23 detectors, an 11-parser dynamic matrix, fixed-byte replay, 12 malformed/RFC 8259 syntax-boundary cases, live stream=True verification, and a 404-request live harm battery, we show that silent call loss commits irreversible transactions (p=1.2×10−7p{=}1.2{×}10^{-7}), blinds standing defenses (AUC 0.50, $1,104 out), and forges clean compliance audits (6/6). While a forwarding flag restores non-streaming protection live, streaming paths and malformed JSON/tag anomalies still fail open. Enforcing whole-turn authorization requires treating the serving parser as part of the authorization boundary and replacing shotgun parsing with a total, fail-closed, declaration-independent recognizer.
